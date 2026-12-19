"""Research stage 11, part 4: the report (`research CODE`; PLAN.md "What it delivers"). In order: the fact sheet (stage
9), the source lines (texts.py), the report's own results review (the review's prompt and rules on 90 days of filings,
30 of headlines and the latest periodic report's passages, so a hard red flag stops the rating as for a listed name),
the valuation (stage 10), the comparisons (compare.py), the words (words.py), then the Chinese PDF (render/research.html.j2
through headless Chrome) at reports/<date>/research_<code>.pdf, and the WeChat text summary (at most 4,000 bytes).
report.json beside the fact sheet keeps the words, the timings and DeepSeek's usage, so a report can be rendered again
from saved data (render())."""

import json
import logging
import time
from datetime import date, timedelta

import httpx
import pandas as pd
from dotenv import dotenv_values

from stockreport import passages, review
from stockreport.config import CONFIG, REPORTS, ROOT
from stockreport.render import _env, fit_bytes, html_to_pdf
from stockreport.research import (CUR, charts, compare, folder, load, money, number, pct, price, rating, record, save,
                                  sheet, sources, stamp, texts, times, words)
from stockreport.research import facts as fact_sheet
from stockreport.research import market as markets

log = logging.getLogger(__name__)
NAMES_CN = {"dcf": "现金流折现（DCF）", "dcf_normal": "现金流折现（正常化利润）", "pe_own": "市盈率 × 自身历史",
            "pe_peers": "市盈率 × 最接近的公司", "pe_normal": "自身市盈率 × 正常化盈利", "pb_own": "市净率 × 自身历史",
            "pb_roe": "超额收益模型（平均 ROE）", "evs_peers": "企业价值/销售额 × 最接近的公司",
            "ddm": "股息折现（两阶段）", "yield_own": "股息率 × 自身 5 年均值", "excess_return": "超额收益模型（账面权益）",
            "regression": "账面数字回归（同市场）"}
CONFIDENCE = {"高": "分析师、历史、区间宽度、倍数一致四项都达标", "中": "四项里有一项不达标", "低": "四项里两项以上不达标"}
LATE_NOTE = "定期报告未按期披露，报告提交前不进每日名单"
TYPES = {"ordinary": "普通盈利企业", "fast_grower": "快速成长企业", "loss_making": "亏损但有收入", "pre_revenue": "尚无收入（未盈利生物科技等）",
         "bank": "银行", "insurer": "保险", "broker": "券商 / 资管", "cyclical": "周期性企业", "income": "高股息成熟企业 / 公用事业",
         "reit": "房地产信托（REIT）", "holding": "控股公司 / 多元集团"}
INDEX_NAME = {"cn": "沪深300ETF", "us": "标普500", "hk": "恒生指数"}
MARKET_NAME = {"cn": "A股", "hk": "港股", "us": "美股"}


def red_flags(f: dict, today: date) -> dict | None:
    """The report's own results review: the review's checklist and quote checks on this stock's sources, cached as the
    daily review's are (data/review/<market>/<code>.json), so rating.flags() reads it."""
    market, code = f["market"], f["code"]
    since90, since30 = (today - timedelta(days=90)).isoformat(), (today - timedelta(days=30)).isoformat()
    titles = load(folder(market, code) / "filings.json") if (folder(market, code) / "filings.json").exists() else []
    try:
        heads = texts.headlines(market, code, today)
    except Exception as e:
        log.warning("%s headlines: %s", code, e)
        heads = None
    try:
        cut = passages.latest(market, code, today)
    except Exception as e:
        log.warning("%s passages: %s", code, e)
        cut = None
    src = {"filings": [t for t in titles if t["kind"] != "routine" and t["date"] >= since90],
           "headlines": None if heads is None else [h for h in heads if h["date"] >= since30], "passages": cut}
    lines = review.lines_of(src)
    entry = review.cached(market, code)
    if entry and set(review.ids_of(lines)) <= set(entry["sources"]) and \
            (today - date.fromisoformat(entry["date"])).days <= review.CFG["keep_days"]:
        return entry
    key = dotenv_values(ROOT / ".env").get("DEEPSEEK_API_KEY")
    if not key:
        return None
    sc = f["screening"]
    row = {"code": code, "name": f["name"], "rank": None, "sector": f.get("industry"), "why": sc.get("why"), "risk": sc.get("risk")}
    row |= {k: sc.get(k) if sc.get(k) else float("nan") for k in ("g_value", "g_quality", "g_momentum")}
    client = httpx.Client(base_url=CONFIG["notes"]["base_url"], timeout=review.CFG["timeout"],
                          headers={"Authorization": f"Bearer {key}"})
    try:
        return review.review_one(client, market, row, "research", lines, today)
    except Exception as e:
        log.warning("%s research review: %s", code, e)
        return None


def market_pe(market: str, today: date) -> float | None:
    snap = sheet.snapshot(market, today)
    return float(snap["pe"][snap["pe"] > 0].median()) if len(snap) and "pe" in snap else None


def ranked(market: str, code: str, today: date) -> str | None:
    """The member's rating in the members' table, the ranking the lists are drawn from (None: not a member)."""
    t = markets.values(market, today)
    hit = t.loc[t["code"] == code, "rating"] if len(t) else t
    return hit.iloc[0] if len(hit) else None


def build(market: str, code: str, today: date | None = None, model: str | None = None) -> dict:
    """The whole report from today's data: report.json, the PDF and the text summary."""
    today, code, t = today or date.today(), fact_sheet.normal(market, code), {}
    started = time.monotonic()
    f = rating.fact_sheet_of(market, code, today)
    t["data"] = time.monotonic() - started
    lines, sec = texts.bundle(f, today)
    t["sources"] = time.monotonic() - started - t["data"]
    flags = red_flags(f, today)
    t["review"] = time.monotonic() - started - t["data"] - t["sources"]
    # what its review read in the periodic report, which the words would not see otherwise (stage 53): quotes, checked
    lines += [{"type": "定期报告", "doc": x["type"], "date": x["date"], "text": x["quote"]}
              for x in (flags or {}).get("findings") or [] if x["type"] not in ("公告", "新闻")]
    v = rating.build(market, code, today)
    others = other_lines(f, today)
    t["valuation"] = time.monotonic() - started - sum(t.values())
    screen = compare.screening(f, v, market_pe(market, today), (flags or {}).get("findings"), ranked(market, code, today))
    street = compare.street(f, v)
    w = words.write(f, v, lines, screen["keys"], street, screen, model)
    t["words"] = time.monotonic() - started - sum(t.values())
    doc = {"code": code, "market": market, "name": f["name"], "date": today.isoformat(), "built": stamp(), "lines": lines,
           "sections": {k: sec.get(k) for k in ("doc", "date", "url", "market", "note")} | {"parts": list((sec.get("parts") or {}))},
           "words": w, "screen": screen | {"keys": None}, "review": flags, "others": others, "timings": t}
    save(folder(market, code) / "report.json", doc)
    pdf = render(market, code)
    t["pdf"] = time.monotonic() - started - sum(t.values())
    t["total"] = time.monotonic() - started
    doc["timings"] = {k: round(x, 1) for k, x in t.items()}
    save(folder(market, code) / "report.json", doc)
    for x in [v] + others:  # the record: each listing's rating and target, once its report exists
        record.add(x, today)
    log.info("%s research report %s in %.0fs (%s); DeepSeek %s", code, pdf, t["total"], doc["timings"], w.get("usage"))
    return doc | {"pdf": str(pdf), "summary": summary(f, v, doc)}


def built_today(market: str, code: str, today: date) -> dict | None:
    """Today's report when it was built already, so a repeat request is answered in seconds from the saved words."""
    path = folder(market, code) / "report.json"
    doc = load(path) if path.exists() else None
    pdf = REPORTS / today.isoformat() / f"research_{code}.pdf"
    if not doc or doc["date"] != today.isoformat() or "total" not in doc["timings"] or not pdf.exists():
        return None
    f, v = (load(folder(market, code) / n) for n in ("facts.json", "valuation.json"))
    return doc | {"pdf": str(pdf), "summary": summary(f, v, doc)}


def other_lines(f: dict, today: date) -> list[dict]:
    """The issuer's other A or H line, valued from its own fact sheet (PLAN.md "What it delivers": one report on the
    company with a price, target and rating per listing, and the A/H premium). A US line (an ADR, a share class) shows
    its price only."""
    out = []
    for o in f["other_listings"]:
        if "us" in (o["market"], f["market"]):
            continue
        try:
            ov = rating.build(o["market"], o["code"], today)
        except Exception as e:
            log.warning("%s: its %s line %s couldn't be valued: %s", f["code"], o["market"].upper(), o["code"], e)
            continue
        out.append({k: ov.get(k) for k in ("market", "code", "name", "rating", "target", "price", "currency",
                                           "expected_return", "market_return")} |
                   {"premium": o["premium"]})
    return out


def render(market: str, code: str) -> "Path":
    """The PDF from the saved fact sheet, valuation and report.json (no fetch, no DeepSeek call)."""
    f, v = (load(folder(market, code) / n) for n in ("facts.json", "valuation.json"))
    doc = load(folder(market, code) / "report.json")
    ctx = context(f, v, doc)
    out = REPORTS / doc["date"] / f"research_{code}.pdf"
    out.parent.mkdir(parents=True, exist_ok=True)
    html = out.with_suffix(".html")
    html.write_text(_env.get_template("research.html.j2").render(r=ctx), encoding="utf-8")
    html_to_pdf(html, out)
    html.unlink()
    return out


def context(f: dict, v: dict, doc: dict) -> dict:
    """Everything the template shows, formatted by code."""
    q, val, w = v["currency"], f["valuation"], doc["words"]
    k = v.get("inputs") or {}
    rc = k.get("currency") or val["report_currency"]
    daily = load(folder(f["market"], f["code"]) / "daily.csv.gz") if (folder(f["market"], f["code"]) / "daily.csv.gz").exists() else None
    index_code = sources.INDEX[f["market"]][1]
    ok = w.get("status") == "done"
    st = v.get("street") or {}
    sec = doc["sections"]
    used = sorted({i for x in _items(w) for i in x.get("src") or []})
    cited = [{"n": i, **doc["lines"][i - 1]} for i in used]
    finds = (doc.get("review") or {}).get("findings") or []
    return {
        "f": f, "v": v, "w": w, "ok": ok, "doc": doc, "q": q, "rc": rc, "cur": CUR.get(q, q), "rcur": CUR.get(rc, rc),
        "market_name": MARKET_NAME[f["market"]], "market_names": MARKET_NAME, "type_name": TYPES.get(v.get("type"), v.get("type")),
        "methods": [(v["methods"].get(x["method"]) or {}) | x | {"own": v["methods"].get(x["method"]) or {},  # its own figures (the
                     # closest companies' quartile multiples) beside the row's range in prices
                     "name": compare.NAME[x["method"]], "basis": compare.method_basis(v, x["method"]), "main": x["method"] == v.get("main")}
                    for x in ([{"method": v["main"], "family": "discounted", "value": v["fair_value"], "low": v["bear"], "high": v["bull"]}]
                              if v.get("fair_value") is not None else []) + (v.get("rows") or [])],
        "regression": compare.regression(v),
        "forecast": compare.forecast(f, v), "screen": doc["screen"], "basis": compare.basis(f, v, INDEX_NAME[(v.get("inputs") or {}).get("priced_in") or f["market"]]),
        "charts": {"price": charts.price(daily, f["code"], index_code, INDEX_NAME[f["market"]]) if daily is not None else "",
                   "history": charts.history(f["history"], f["kind"]),
                   "football": charts.football(v, NAMES_CN) if v.get("fair_value") is not None else "",
                   "band": charts.band(val.get("own_series") or {}, "pb" if v.get("type") in ("bank", "insurer", "broker") else "pe",
                                       None)},
        "rating_why": compare.rating_why(v), "target_line": compare.target_line(v),
        "confidence_note": LATE_NOTE if v.get("late") else CONFIDENCE.get(v.get("confidence"), ""),
        "street": st, "few_name": few_name(st.get("few")), "lead": compare.lead(v) + f.get("data_notes", []), "price_date": compare.price_date(f),
        "bars_note": compare.bars_note(f), "long_margin": compare.long_margin, "closest": compare.closest, "cited": cited, "findings": finds, "sections": sec,
        "fmt": {"pct": pct, "money": money, "price": price, "times": times},
        "review_status": "已读" if doc.get("review") else "暂不可用", "reliability": compare.RELIABILITY,
        "record": record.back_page(date.fromisoformat(doc["date"])),
    }


def _items(w: dict) -> list[dict]:
    out = []
    for x in w.values():
        if isinstance(x, dict) and "src" in x:
            out.append(x)
        elif isinstance(x, list):
            out += [y for y in x if isinstance(y, dict) and "src" in y]
    return out


def few_name(few: dict | None) -> str:
    """Fewer than 3 analysts' target, named as theirs (D4)."""
    n = (few or {}).get("analysts")
    return {1: "一位分析师", 2: "两位分析师"}.get(int(n), "分析师") if n else "人数不明的分析师"


def summary(f: dict, v: dict, doc: dict, limit: int = 4000) -> str:
    """The WeChat message: the decision first, then the points, the risks, the two comparisons and a pointer to the PDF."""
    q, w, st, sc = v["currency"], doc["words"], v.get("street") or {}, doc["screen"]
    ok = w.get("status") == "done"
    lines = [f"【个股研究】{f['name']} {f['code']}（{MARKET_NAME[f['market']]}）{doc['date']}"]
    lines += ["注意：" + x for x in compare.lead(v) + f.get("data_notes", [])]
    day = compare.price_date(f)
    if v.get("fair_value") is None:
        lines.append(f"评级：{v['rating']}{'（暂定）' if v.get('provisional') else ''}（{v.get('reason') or '无法估值'}），现价 {price(v['price'], q)}（{day}）")
    else:
        t = v.get("target")
        lines.append(f"评级：{v['rating']}{'（暂定）' if v.get('provisional') else ''}{'' if v.get('held') else f'，置信度{v["confidence"]}'}　内在价值 {price(v['fair_value'], q)}"
                     f"（区间 {price(v['bear'], q)} 至 {price(v['bull'], q)}；对照大盘 {price(v['fair_relative'], q)}）；现价 {price(v['price'], q)}（{day}）"
                     + (f"；12 个月目标价 {price(t, q)}（{pct(t / v['price'] - 1, True, 0)}，今天的倍数不变；含股息 {pct(v['expected_return'], True)}）"
                        if t is not None else "；不给 12 个月目标价" if v.get("held") else "；没有 12 个月目标价（按资产估值）"))
        # the reason in one line; the full basis is page 1's (the live test of 2026-12-04: the basis took most of the 4,000
        # bytes and 00700's text lost its risks, the comparisons and the disclaimer)
        lines += [f"评级原因：{x}" for x in (compare.rating_why(v),) if x] + [x for x in (compare.target_line(v),) if x]
        lines += [f"分歧：{v['dispute']['words']}（倍数在内在价值区间之外）"] if v.get("dispute") else []
    for o in doc.get("others") or []:  # the issuer's other line (A+H)
        x = (f"{MARKET_NAME[o['market']]} {o['code']}：{o['rating']}" + (
            f"，目标价 {price(o['target'], o['currency'])}（现价 {price(o['price'], o['currency'])}，"
            f"{pct(o['target'] / o['price'] - 1, True, 0)}）" if number(o.get("target")) else ""))
        if number(o.get("premium")):
            x += f"；{MARKET_NAME[f['market']]}股价比{MARKET_NAME[o['market']]}{'高' if o['premium'] >= 0 else '低'} {abs(o['premium']):.0%}（按汇率折算）"
        lines.append(x)
    for title, field in (("要点", "points"), ("风险", "risks")):
        items = w.get(field) or []
        if ok and items:
            lines.append(f"{title}：")
            lines += [f"{i}. {x['title']}：{x['text']}" if x.get("title") else f"{i}. {x['text']}" for i, x in enumerate(items, 1)]
    if not ok:
        lines.append("文字分析暂不可用（DeepSeek 未响应），数字部分见 PDF。")
    if sc.get("agreement"):
        lines.append(f"与每日筛选：{sc['agreement']}（筛选：{sc['view']}）" + (f"。{w['vs_screening']['text']}" if ok and w.get("vs_screening") else ""))
    elif sc.get("reason"):
        lines.append("每日筛选：不在筛选范围")
    if st.get("few"):
        lines.append(f"{few_name(st['few'])}的目标价 {price(st['few']['target'], q)}，不足 3 位，不是一致预期")
    if st.get("target"):
        ours = f"，我们{pct(st['ours_vs_street'], True, 0)}" if st.get("ours_vs_street") is not None else ""
        lines.append(f"市场一致目标价 {price(st['target'], q)}（{pct(st['upside'], True, 0)}）{ours}"
                     + (f"。{w['vs_street']['text']}" if ok and w.get("vs_street") else ""))
    tail = "\n\n完整报告见 PDF：评级依据、估值方法、三年预测、财务质量、催化剂和风险。程序生成，仅供参考，不构成投资建议。"
    return fit_bytes(lines, limit - len(tail.encode("utf-8"))) + tail  # the disclaimer is never the line cut
