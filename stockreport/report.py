"""The report (docs/PLAN.md, "The keyword reply"): page 1 has each market's three lists by name, what changed and what to
watch; then per market (CN → US → HK) the cards of the 10 Buy, 10 Hold and 10 Sell names and the ten largest companies, from
each market's lists CSV (a market without one for the day shows its newest earlier lists, with their date); past results,
method and terms at the back -> reports/<date>/report.pdf and summary.txt; the day's lists go to data/picks.csv.
On request (fresh()) the results review runs first and build() applies it (review.apply)."""

import json
import logging
import re
import time
from collections import Counter
from datetime import date
from pathlib import Path

import pandas as pd

from stockreport import deliver, expectations, review, track, verdicts
from stockreport.cleanup import size_of
from stockreport.config import CONFIG, DATA, REPORTS
from stockreport.fetch import abroad, nasdaq, profiles
from stockreport.guide import COMMON, GUIDE, METHOD
from stockreport.lists import KINDS
from stockreport.notes import SHORT, shorten
from stockreport.render import html_to_pdf, render_html, text_summary
from stockreport.research import record
from stockreport.score import NAMES
from stockreport.valuation import BUY, SELL

log = logging.getLogger(__name__)

MARKETS = {"cn": ("A股 CN", "CNY", "元", "沪深300ETF"), "us": ("美股 US", "USD", "美元", "标普500基金"),
           "hk": ("港股 HK", "HKD", "港元", "盈富基金")}
FIELD = {"cn": "A 股市值前 800 只", "us": "美股市值前 800 只", "hk": "成交够活跃的港股"}  # the scored market
SUFFIX = re.compile(r"(,?\s+(Inc\.?|Corp\.?|Corporation|Company|Co\.?|Ltd\.?|Limited|plc|PLC|N\.V\.|S\.A\.B\.? de C\.V\.?|"
                    r"S\.A\.?|AG|SE|PBC|Class [A-C]|Common Stock|Holdings?|Group|\(The\)|ADR|&|and)|-[A-C])+$")
CJK = re.compile(r"[一-鿿]")
SECTOR_ZH = {"Information Technology": "信息技术", "Consumer Discretionary": "可选消费", "Consumer Staples": "必需消费",
             "Industrials": "工业", "Financials": "金融", "Health Care": "医疗", "Utilities": "公用事业", "Energy": "能源",
             "Materials": "原材料", "Real Estate": "房地产", "Communication Services": "通信服务", "Other": "其他"}  # US: Damodaran's sectors


def cluster(buys: list[dict], market: str) -> str:
    """The shared bets, computed: four or more 买入 names in one sector, or three in one industry, often move together (US
    industries are named by their companies: Nasdaq's English labels)."""
    top = lambda key: (Counter(b[key] for b in buys if b.get(key)).most_common(1) or [("", 0)])[0]
    (sector, k), (industry, n) = top("sector"), top("industry")
    group = "、".join(b["short"] for b in buys if b.get("industry") == industry)
    parts = [f"{k} 只是{SECTOR_ZH.get(sector, sector)}"] * (k >= 4) + \
        [f"{n} 只在同一细分行业（{'' if market == 'us' else industry + '：'}{group}）"] * (n >= 3)
    return f"买入里 {'，'.join(parts)}，股价走势关联度较高" if parts else ""


def business(market: str, code: str, table: pd.DataFrame) -> str:
    """What the company does, in one line: the review's line (notes.line: a US text, or a long CN/HK one), else the
    source's first sentence (CN/HK as written, cut with … past notes.SHORT; US in English, cut past 150 characters)."""
    if code not in table.index:
        return ""
    line, text = table.at[code, "line"], profiles.first(table.at[code, "source"])
    if isinstance(line, str) and line != "-":
        return line.rstrip("；;。") + "。"
    if market == "us":
        return text if len(text) <= 150 else text[:text.rfind(", ", 0, 150) if ", " in text[:150] else 150] + "…"
    cut = shorten(text.replace(",", "，"), SHORT)
    return cut.rstrip("；;。") + ("。" if cut == text.replace(",", "，") else "…") if cut else ""


def names(market: str, code: str, name, table: pd.DataFrame) -> tuple[str, str, str]:
    """The card's name, the English name under a US Chinese one (美光科技 / Micron Technology Inc), and the summary's
    short name (US: the ticker and the Chinese name, else the English one without Inc, Corp...)."""
    name, zh = name if isinstance(name, str) and name else code, table["name_cn"].get(code)
    if market != "us":
        return name, "", name
    name = SUFFIX.sub("", name)
    if isinstance(zh, str) and CJK.search(zh):
        zh = re.sub(r"\(.*?\)|（.*?）|-[A-Z]$", "", zh).strip()
        zh = zh.removeprefix(code) or zh  # IBM国际商业机器
        return zh, name, f"{code} {zh}"
    return name, "", f"{code} {name}"


def card(r: dict, market: str, table: pd.DataFrame) -> dict:
    unit, lot = MARKETS[market][2], r.get("lot")
    lot_text = "未知" if pd.isna(lot) else (f"1 股约 {r['lot_cost']:,.0f} {unit}" if lot == 1 else f"{lot:,.0f} 股约 {r['lot_cost']:,.0f} {unit}")
    name, name_en, short = names(market, r["code"], r["name"], table)
    review_text, reason, old = r.get("review") or "", r.get("reason") or "", "points" not in r  # old: lists from before step 2
    up = r["target"] / r["price"] - 1 if r.get("target") and r.get("price") else None
    dup = reason and (review_text in reason or reason in review_text)  # a removed name's reason is the finding
    return r | {k: int(r[k]) for k in ("rank", "place", "of") if r.get(k) is not None} | {  # floats after the CSV
        "ticker": r["code"], "name": name, "name_en": name_en, "short": short, "lot_text": lot_text, "business": business(market, r["code"], table),
        "sector": SECTOR_ZH.get(r.get("sector"), r.get("sector")), "foreign": abroad.line(r), "grades": {NAMES[f]: r.get(f"g_{f}") for f in NAMES},
        "why": reason if old else r.get("why"),  # old: the value and the target in words, and a 卖出's risks, which prove it right
        "risk": "" if old and (r.get("list") == "sell" or str(r.get("risk") or "").startswith("无")) else r.get("risk"),
        "above": r["value"] / r["price"] - 1 if r.get("value") and r.get("price") else None, "up": up,
        "dividend": r["expected"] - up if up is not None and r.get("expected") is not None else None,
        "review_kind": ("hard" if review_text.startswith(("审核：", "数据存疑")) else "event" if review_text.startswith("近期事件：")
                        else "soft" if review_text.startswith("市场可能在担心")
                        else "ok" if review_text.endswith("未见重大风险") else "wait" if review_text else ""),
        "review_shown": "" if dup else review_text.removeprefix("近期事件：")}


def whereabouts(p: dict, cards: dict) -> str:
    """Why one of the market's largest companies is, or isn't, in a list (after the review)."""
    for kind, word in KINDS.items():
        if n := next((x["rank"] for x in cards[kind] if x["ticker"] == p["ticker"]), None):
            return f"在{word}名单，第 {n}"
    if any(x["ticker"] == p["ticker"] for x in cards["veto"]):
        return "已被你否决，未入选"
    if any(x["ticker"] == p["ticker"] for x in cards["removed"]):
        return "审核剔除"
    if not p.get("place"):
        return "暂无分析师利润预测，未入选"
    if p["place"] <= CONFIG["lists"]["names"]:
        return "市值已达前 10，本月名单已确定，下月重选"
    return f"在评为{p['rating']}的 {p['of']} 家公司中市值排第 {p['place']}，名单取前 10"


def lines(rows: list[dict]) -> dict[str, str]:
    """Each list's return in its heading: the day's lines (valuation.lines), and where one was moved to fill a list, that it was."""
    buy, sell = next(((r["buy_at"], r["sell_at"]) for r in rows if r.get("buy_at") is not None), (BUY, SELL))
    few = lambda moved: "（达标不足十家，取最接近标准的）" if moved else ""
    return {"buy": f" {buy:.1%} 以上{few(buy < BUY - 1e-6)}", "hold": f"在 {sell:.1%} 和 {buy:.1%} 之间，或目标价仍高于现价",
            "sell": f" {sell:.1%} 以下，目标价不高于现价{few(sell > SELL + 1e-6)}"}


def alerts(cards: dict) -> list[str]:
    """What the review found that a reader must know at once, with what the figures show of the same name: a hard finding of any
    name, an event at a 买入's company."""
    return [f"{p['short']}：" + "，".join(x for x in (p["alert"], p.get("flags")) if x) for k in KINDS for p in cards[k] if urgent(p, k)]


def urgent(p: dict, kind: str) -> bool:
    return bool(p.get("alert")) and (p["review_kind"] == "hard" or kind == "buy" and p["review_kind"] == "event")


def watch(cards: dict, market: str) -> list[str]:
    """Then what the figures show: the shared bets, and the risks serious enough for the message (reasons.risks' short names)."""
    shared = cluster(cards["buy"], market)
    return [shared] * bool(shared) + [f"{p['short']}{p['flags']}" for k in ("buy", "hold") for p in cards[k]
                                      if p.get("flags") and not urgent(p, k)]


def live(market: str) -> str:
    """The live scorecard in one line (track.py), or "" if it fails: it never stops the report."""
    try:
        return live_line(market, track.load_cohorts(), *track.standing(track.load_marks(), market))
    except Exception:
        log.exception("%s scorecard line failed", market.upper())
        return ""


def live_line(market: str, cohorts: pd.DataFrame, t: pd.DataFrame, gone: int, held: dict[str, float] | None = None) -> str:
    """Each cohort's newest month-end mark, as the 预期 table compares them: each rating against its 对照组合 first, then
    against the fund (the average over the cohorts with both figures), and the names without a trade, kept at their
    last close, with their share of each rating (`held`, track.standing; None: marks that left them out); before the
    first mark, when it comes."""
    fund, mine = MARKETS[market][3], cohorts.loc[cohorts["market"] == market, "cohort"]
    if mine.empty:
        return ""
    if t.empty:
        return (f"实盘记录：从 {mine.min()} 起，每月第一份报告的名单各持有 12 个月，按月末收盘价（含股息，未扣交易成本）和对照组合、{fund}比，"
                f"第一个月末之后有数字。")

    def vs(a: str, b: str, name: str, word: str = "领先", note: str = "") -> str:
        d = (t[a] - t[b]).dropna() if {a, b} <= set(t.columns) else pd.Series(dtype=float)
        if d.empty:
            return ""
        count = f"{len(d)} 批中 {int((d < 0 if word == '跑输' else d > 0).sum())} 批{word}" if len(d) > 1 else ""
        why = "；".join(x for x in (count, note) if x)
        return f"{name}{'领先' if d.mean() >= 0 else '落后'} {abs(d.mean()):.1%}" + (f"（{why}）" if why else "")

    months = f"{t['months'].min():.1f}" + (f"-{t['months'].max():.1f}" if len(t) > 1 else "")
    word = dict(buy="买入", hold="持有", sell="卖出")
    said = lambda base, note: "，".join(p for p in (vs(g, base(g), word[g], *(("跑输", note) if g == "sell" else ()))
                                                    for g in track.RATINGS) if p)
    basket, index = said(track.BASKET.get, "卖出跑输才算判断对"), said(lambda g: "fund", "")
    text = (f"实盘记录（每月的名单，含旧版规则选的；月末收盘价，含股息，未扣交易成本）：{len(t)} 批名单，已持有 {months} 个月"
            + (f"；比对照组合：{basket}" if basket else "") + (f"；比{fund}：{index}" if index else "") + "。")
    shares = "、".join(f"{dict(buy='买入', hold='持有', sell='卖出')[g]} {x:.0%}" for g, x in (held or {}).items())
    kept = f"停牌或退市的 {gone} 只按最后收盘价计" + (f"（占{shares}）" if shares else "") + "。"
    out = "" if not gone else kept if held is not None else f"停牌或退市的 {gone} 只未计入。"  # marks without the unresolved share
    return (text + out + ("各批平均。" if len(t) > 1 else "")) if basket or index else ""


def save_failed(today: date, market: str, failed: list[str], backups: list[str] | None = None) -> None:
    """Remember a market's failed fetch steps and what its backups gave for the day's report (empty lists clear them)."""
    path = REPORTS / today.isoformat() / "fetch_failed.json"
    state = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state | {market: failed, f"{market}_backup": backups or []}, ensure_ascii=False),
                    encoding="utf-8")


def stale_line(day: str, today: date, failed: list[str], backups: list[str]) -> str:
    """The market's data note: old lists, the backups used (Yahoo blocked, Nasdaq silent), the steps whose cache was used."""
    if day != today.isoformat():
        return f"今日未能更新，沿用 {day} 的名单"
    silent = [b.removeprefix(nasdaq.AHEAD) for b in backups if b.startswith(nasdaq.AHEAD)]
    yahoo = [b for b in backups if not b.startswith(nasdaq.AHEAD)]
    parts = ([f"Yahoo 受阻，{'；'.join(yahoo)}"] if yahoo else []) + ([nasdaq.AHEAD + "；".join(silent)] if silent else []) + \
        ([f"部分数据获取失败（{'、'.join(failed)}），沿用上次的缓存数据"] if failed else [])
    text = "；".join(parts)
    return f"今日{' ' if text[:1].isascii() else ''}{text}" if text else ""


def latest_lists(market: str, today: date) -> Path | None:
    """Today's lists CSV for the market, else the newest earlier one."""
    found = [p for p in sorted(REPORTS.glob(f"????-??-??/{market}_lists.csv")) if p.parent.name <= today.isoformat()]
    return found[-1] if found else None


def changes(market: str, day: str, buys: list[dict], log: pd.DataFrame, table: pd.DataFrame) -> dict:
    """The buys new since the last report sent to you before `day` (data/sent.csv), and the names gone from it."""
    past = log[(log["market"] == market) & (log["date"] < day)]
    if past.empty:
        return {}
    last = past[past["date"] == past["date"].max()]
    now = {b["ticker"] for b in buys}
    return {"since": last["date"].iloc[0], "new": [b for b in buys if b["ticker"] not in set(last["ticker"])],
            "gone": [names(market, t, n, table)[2] for t, n in zip(last["ticker"], last["name"]) if t not in now]}


def section(market: str, rows: pd.DataFrame, day: str, today: date, failed: list[str], log: pd.DataFrame,
            backups: list[str] | None = None) -> dict:
    name, currency, unit, fund = MARKETS[market]
    rows, table = rows.astype(object).where(rows.notna(), None), profiles.load(market)
    cards = {k: [card(r, market, table) for r in rows[rows["list"] == k].to_dict("records")]
             for k in ("buy", "hold", "sell", "veto", "removed", "large")}
    for p in cards["removed"]:  # the name that took its place, as the cards name it
        p["replaced_by"] = next((b["short"] for b in cards[p.get("from") or "buy"] if b.get("replaces") == p["ticker"]), "")
    try:  # a research report of the last 30 days that disagrees: one line on the card (never stops the report)
        recent = record.recent(market, today, CONFIG["router"]["recent_days"])
    except Exception:
        log.exception("%s research log unreadable", market.upper())
        recent = {}
    for kind, word in KINDS.items():
        for p in cards[kind]:
            r = recent.get(p["ticker"])
            if r and r["rating"] in ("买入", "持有", "卖出") and r["rating"] != word:
                p["research"] = f"个股报告（{r['date'][5:]}）当时评为{r['rating']}，按最新数据评为{word}"
    for p in cards["large"]:
        p["where"] = whereabouts(p, cards)
    first = next((c for k in KINDS for c in cards[k]), {})
    return {"code": market.upper(), "name": name, "short": name.split()[0], "currency": currency, "unit": unit, "day": day,
            "expect": expectations.expect(market, fund), "live": live(market), "field": FIELD[market], "lines": lines([r for k in KINDS for r in cards[k]]),
            "data_date": max((c["price_date"] for c in cards["buy"] if c["price_date"]), default=day), "rated": first.get("rated") or "",
            "stale": stale_line(day, today, failed, backups or []), "cluster": cluster(cards["buy"], market), "alerts": alerts(cards), "watch": watch(cards, market),
            "recheck": cards["buy"][0]["recheck"] if cards["buy"] else "",
            "buys": cards["buy"], "holds": cards["hold"], "sells": cards["sell"], "vetoes": cards["veto"], "removed": cards["removed"],
            "large": cards["large"], "changes": changes(market, today.isoformat(), cards["buy"], log, table), "review": review_status(cards)}


def review_status(cards: dict) -> str:
    """The section's line on the review when not every name was reviewed (empty when all were, or no review ran)."""
    lines = [c["review"] for k in ("buy", "hold", "sell") for c in cards[k] if c.get("review")]
    counts = {s: sum(x.startswith(s) for x in lines) for s in ("审核进行中", "审核暂不可用")}
    return "；".join(f"{s} {n} 只" for s, n in counts.items() if n) + ("（完成后下次请求即可看到）" if counts["审核进行中"] else "")


def read_lists(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype={"code": str, "price_date": str, "recheck": str, "period": str})


def fresh(today: date, budget: float | None) -> tuple[Path, str, pd.DataFrame]:
    """The report on request: each market's newest lists reviewed (within `budget` seconds; None: until done), then
    built with the review applied."""
    started, lists_, sources = time.monotonic(), {}, {}
    for market in MARKETS:
        if path := latest_lists(market, today):
            lists_[market], sources[market] = read_lists(path), review.load_sources(market, path.parent.name)
    out = build(today, review.run(lists_, sources, today, budget))
    log.info("reviewed report built in %.1fs", time.monotonic() - started)
    return out


def words(markets: dict[str, str]) -> dict:
    """The fixed words with the measured figures filled in (`markets`: code -> name)."""
    said, table = expectations.misses(markets)
    return {"guide": [g.replace("{sure}", said) for g in GUIDE], "method": [(t, x.replace("{sure_table}", table)) for t, x in METHOD],
            "how": expectations.HOW, "common": COMMON}


def build(today: date, states: dict | None = None) -> tuple[Path, str, pd.DataFrame]:
    """Write report.html/.pdf and summary.txt for the day, with the results review applied when given (states: market
    -> code -> review state); returns the PDF path, the summary and the buys it names (market, ticker, name, listed:
    the lists' date), which the sender logs once the text has gone out (track.log_sent)."""
    out = REPORTS / today.isoformat()
    status = out / "fetch_failed.json"
    failed = json.loads(status.read_text(encoding="utf-8")) if status.exists() else {}
    markets, logged, sent = [], {}, track.load_sent()
    for market in MARKETS:
        path = latest_lists(market, today)
        if not path:
            continue
        rows = read_lists(path)
        period = rows.drop_duplicates("code").set_index("code")["period"] if "period" in rows else pd.Series(dtype=str)
        confirmed = {c: v for c, v in verdicts.active(market, today, period).items() if v["verdict"] == "confirm"}
        rows = review.apply(rows, market, None if states is None else states.get(market, {}), confirmed)
        if path.parent.name == today.isoformat():  # the scoreboard follows removed names against their replacements
            replacing = rows[rows["list"].isin(["buy", "hold"]) & rows["replaces"].notna()].assign(list="replacement")
            logged[market] = pd.concat([rows[rows["list"].isin(["buy", "hold", "sell", "removed"])], replacing]).rename(
                columns={"list": "bucket"})
        markets.append(section(market, rows, path.parent.name, today, failed.get(market, []), sent,
                               failed.get(f"{market}_backup", [])))
    if not markets:
        raise SystemExit(f"no lists CSV in {REPORTS}; run `run` first")
    if logged and today == date.today():  # a past day's record isn't rewritten by re-rendering its report
        track.log_picks(today, logged)
    size_gb = (size_of(DATA) + size_of(REPORTS)) / 1e9
    report = {"title": "股票报告", "date": today.isoformat(), "markets": markets, **words({m["code"].lower(): m["short"] for m in markets}),
              "storage_warning": (f"注意：data/ + reports/ 已占用 {size_gb:.1f} GB，超过 {CONFIG['storage']['warn_gb']} GB 上限。"
                                  if size_gb > CONFIG["storage"]["warn_gb"] else "")}
    out.mkdir(parents=True, exist_ok=True)
    pdf = html_to_pdf(render_html(report, out / "report.html"), out / "report.tmp.pdf").replace(out / "report.pdf")
    buys = pd.DataFrame([{"market": m["code"].lower(), "ticker": b["ticker"], "name": b["name"], "listed": m["day"]}
                         for m in markets for b in m["buys"]], columns=["market", "ticker", "name", "listed"])
    summary = text_summary(report, deliver.MAX_TEXT_BYTES)
    (out / "summary.tmp").write_text(summary, encoding="utf-8")
    (out / "summary.tmp").replace(out / "summary.txt")  # the listener may send the report at any moment
    return pdf, summary, buys


def newest() -> tuple[str, Path, str] | None:
    """(date, PDF, summary) of the newest complete report, or None."""
    for folder in sorted(REPORTS.glob("????-??-??"), reverse=True):
        pdf, summary = folder / "report.pdf", folder / "summary.txt"
        if pdf.exists() and summary.exists():
            return folder.name, pdf, summary.read_text(encoding="utf-8")
    return None
