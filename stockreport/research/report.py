"""The company report (`research CODE`; docs/PLAN.md, "The company report"). In order: the fact sheet (facts.py), the
source lines (texts.py), the report's own results review (the review's prompt and rules on 90 days of filings, 30 of
headlines and the latest periodic report's passages, so a hard red flag stops the rating as for a listed name), the
valuation, the sentences code writes (compare.py), the words (words.py), then the Chinese PDF (render/research.html.j2
through headless Chrome) at reports/<date>/research_<code>.pdf, and the WeChat text summary (at most 4,000 bytes).
report.json beside the fact sheet keeps the words, the timings and DeepSeek's usage, so a report can be rendered again
from saved data (render())."""

import logging
import time
from collections import Counter
from datetime import date, timedelta

import httpx
from dotenv import dotenv_values

from stockreport import passages, review
from stockreport import report as lists_report
from stockreport.config import CONFIG, REPORTS, ROOT
from stockreport.fetch import profiles
from stockreport.render import _env, fit_bytes, html_to_pdf
from stockreport.research import (CUR, charts, compare, folder, load, money, names, number, pct, price, prompts, rating,
                                  record, save, sources, stamp, texts, times, words)
from stockreport.research import facts as fact_sheet

log = logging.getLogger(__name__)
TYPES = {"bank": "银行", "insurer": "保险", "broker": "券商 / 资管", "reit": "房地产信托（REIT）"}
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
    row = {"code": code, "name": f["name"], "rank": None, "sector": f.get("industry"), "points": sc.get("why"), "risk": sc.get("weak")}
    row |= {k: sc.get(k) if sc.get(k) else float("nan") for k in ("g_value", "g_quality", "g_momentum")}
    client = httpx.Client(base_url=CONFIG["notes"]["base_url"], timeout=review.CFG["timeout"],
                          headers={"Authorization": f"Bearer {key}"})
    try:
        return review.review_one(client, market, row, "research", lines, today, report_read=cut is not None)
    except Exception as e:
        log.warning("%s research review: %s", code, e)
        return None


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
    # what its review read in the periodic report, which the words would not see otherwise: quotes, checked
    lines += [{"type": "定期报告", "doc": x["type"], "date": x["date"], "text": x["quote"]}
              for x in (flags or {}).get("findings") or [] if x["type"] not in ("公告", "新闻")]
    v = rating.build(market, code, today)
    lines += [{"type": "定期报告", "doc": x["doc"], "date": x["date"], "text": x["quote"]}  # page 1's major risks, from an earlier review; a
              for x in v.get("risks") or [] if x["doc"] not in ("公告", "新闻") and x["quote"] not in {y["text"] for y in lines}]  # title is a source already
    try:  # its Chinese name and what it does, as on the lists
        profiles.update(market, [code], today)
    except Exception as e:
        log.warning("%s profile: %s", code, e)
    others = other_lines(f, today)
    t["valuation"] = time.monotonic() - started - sum(t.values())
    w = words.write(f | {"name": called(f, v)[0]}, v, lines, model)
    t["words"] = time.monotonic() - started - sum(t.values())
    doc = {"code": code, "market": market, "name": called(f, v)[0], "date": today.isoformat(), "built": stamp(), "lines": lines,
           "sections": {k: sec.get(k) for k in ("doc", "date", "url", "market", "note", "vie")} | {"parts": list((sec.get("parts") or {}))},
           "words": w, "review": flags, "others": others, "timings": t}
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


def called(f: dict, v: dict) -> tuple[str, str, str]:
    """(its name, its English one under a US Chinese one, what it does), as the lists show them; a line in English is left out."""
    table = profiles.load(f["market"])
    name, english, _ = lists_report.names(f["market"], f["code"], v.get("name") or f["name"], table)
    line = lists_report.business(f["market"], f["code"], table)
    return name, english, line if lists_report.CJK.search(line) else ""


def called_all(f: dict) -> dict:
    """{code: name} of its peers, as the lists show them."""
    table = profiles.load(f["market"])
    return {x["code"]: lists_report.names(f["market"], x["code"], x["name"], table)[0] for x in (f.get("peers") or {}).get("peers") or []}


def built_today(market: str, code: str, today: date) -> dict | None:
    """Today's report when it was built already, so a repeat request is answered in seconds from the saved words; one
    built before the program last changed is built anew, as its saved figures may lack what this version reads."""
    path = folder(market, code) / "report.json"
    doc = load(path) if path.exists() else None
    pdf = REPORTS / today.isoformat() / f"research_{code}.pdf"
    if not doc or doc["date"] != today.isoformat() or "total" not in doc["timings"] or not pdf.exists():
        return None
    if path.stat().st_mtime < max(p.stat().st_mtime for p in (ROOT / "stockreport").rglob("*.py")):
        return None
    f, v = (load(folder(market, code) / n) for n in ("facts.json", "valuation.json"))
    return doc | {"pdf": str(pdf), "summary": summary(f, v, doc)}


def other_lines(f: dict, today: date) -> list[dict]:
    """The issuer's other A or H line, valued from its own fact sheet (one report on the company with a price, target
    and rating per listing, and the A/H premium). A US line (an ADR, a share class) shows its price only."""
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
                                           "expected_return", "fair_value")} | {"premium": o["premium"]})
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
    name, name_en, business = called(f, v)
    rc = val["report_currency"]
    daily = load(folder(f["market"], f["code"]) / "daily.csv.gz") if (folder(f["market"], f["code"]) / "daily.csv.gz").exists() else None
    index_code = sources.INDEX[f["market"]][1]
    ok = w.get("status") == "done"
    st = v.get("street") or {}
    sec = doc["sections"]
    used = {i for x in _items(w) for i in x.get("src") or []}
    count = Counter(doc["lines"][i - 1]["type"] for i in used)
    rests = [f"{name}的{'和'.join(x for x in ('年报', '定期报告') if x in count)}"] if count["年报"] + count["定期报告"] else []
    rests += [f"{n} 条{prompts.SOURCE_NAMES[kind]}" for kind, n in count.items() if kind not in ("年报", "定期报告")]
    raw, finds, filings = (doc.get("review") or {}).get("findings") or [], {}, {}
    for x in sorted(raw, key=lambda x: not x["hard"]):  # one line a kind, the hard ones first; a quote inside a longer one of its kind says nothing more
        if not any(y is not x and y["words"] == x["words"] and x["quote"].strip("….") in y["quote"] and len(y["quote"]) > len(x["quote"]) for y in raw):
            finds.setdefault((x["hard"], x["words"]), []).append(x | {"type": names.filing(x["type"])})
    for x in f["filings_12m"].get("management", []) + f["filings_12m"].get("auditor", []):
        filings.setdefault(names.filing(x["title"]), []).append(x["date"])
    sides = [(compare.SIDE[k], x, v["around"]["ranges"][k], k) for k in compare.SIDE if (x := (v.get("estimates") or {}).get(k) or {}).get("value") is not None] if v.get("fair_value") else []
    years = v["around"]["years"] if sides else None
    return {
        "name": name, "name_en": name_en, "peer_names": called_all(f), "business": business, "points": compare.points(v), "risks": compare.risks(v),
        "steps": compare.steps(v) if sides else None, "value_rows": compare.value_rows(v) if sides else [], "rates": compare.rates(v) if sides else None,
        "cash": compare.cents(v["estimates"]["cash"]["value"], {"ten": sum(y["today"] for y in years["rows"]), "after": years["after"]}) if years else None,
        "f": f, "v": v, "w": w, "ok": ok, "doc": doc, "q": q, "rc": rc, "cur": CUR.get(q, q), "rcur": "人民币元" if rc == "CNY" != q else CUR.get(rc, rc),
        "market_name": MARKET_NAME[f["market"]], "market_names": MARKET_NAME, "type_name": "按金融公司分析（以利息和存款为主业）" if f.get("lender") else kind if (kind := TYPES.get(f["kind"])) != names.industry(f["industry"], f.get("sector")) else None,
        "sides": sides, "around": compare.around(v), "scenarios": compare.scenarios(v) if sides else None, "confidence": compare.confidence(v) if sides else None,
        "forecast": compare.forecast(f, v), "basis": compare.basis(v), "assumes": compare.assumes(v, rc), "turns": compare.turns(v), "gap": compare.street(v), "dividend": compare.dividend(f),
        "charts": {"comparison": charts.comparison(v, [x[:3] for x in sides], (f["price"].get("low_52w"), f["price"].get("high_52w")) if f["price"].get("low_52w") else None) if sides else "",
                   "price": charts.price(daily, f["code"], index_code, INDEX_NAME[f["market"]]) if daily is not None else "",
                   "history": charts.history(f["history"], f["kind"]),
                   "band": charts.band(val.get("own_series") or {}, "pb" if f["kind"] in ("bank", "insurer", "broker") else "pe")},
        "street": st, "few_name": few_name(st.get("few")), "lead": compare.lead(v), "price_date": compare.price_date(f),
        "bars_note": compare.bars_note(f), "as_of": names.as_of(f["as_of"]), "rests": "、".join(rests), "filings": list(filings.items()), "findings": list(finds.items()), "sections": sec,
        "fmt": {"pct": pct, "money": money, "price": price, "times": times, "industry": names.industry, "filing": names.filing},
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
    """Fewer than 3 analysts' target, named as theirs."""
    n = (few or {}).get("analysts")
    return {1: "一位分析师", 2: "两位分析师"}.get(int(n), "分析师") if n else "人数不明的分析师"


def summary(f: dict, v: dict, doc: dict, limit: int = 4000) -> str:
    """The WeChat message: the decision first, then the points, the risks, the brokers and a pointer to the PDF."""
    q, w, st = v["currency"], doc["words"], v.get("street") or {}
    ok = w.get("status") == "done"
    lines = [f"【个股研究】{called(f, v)[0]} {f['code']}（{MARKET_NAME[f['market']]}）{doc['date']}"]
    lines += [x if x.startswith("重大风险") else "提示：" + x for x in compare.lead(v)] + ["数据说明：" + x for x in f.get("data_notes", [])]
    day = compare.price_date(f)
    if v.get("fair_value") is None:
        lines.append(f"评级：{v['rating']}{'（暂定）' if v.get('provisional') else ''}（{v.get('reason') or '无法估值'}），现价 {price(v['price'], q)}（{day}）")
    else:
        t = v.get("target")
        lines.append(f"评级：{v['rating']}{'（暂定）' if v.get('provisional') else ''}　现价 {price(v['price'], q)}（{day}）；内在价值 {price(v['fair_value'], q)}"
                     f"（{compare.gap(v['fair_value'] / v['price'] - 1)}）" + (f"；12 个月目标价 {price(t, q)}（{pct(t / v['price'] - 1, True, 0)}）" if t is not None else ""))
        lines.append(f"评级依据：{compare.rating_why(v)}")
        lines.append(f"估值依据：{v['card']['why']}")
        lines.append(f"情景区间：{compare.around(v)}")
        if gap := compare.street(v):
            lines.append(f"与券商比较：{gap['line']}")
    for o in doc.get("others") or []:  # the issuer's other line (A+H)
        x = (f"{MARKET_NAME[o['market']]} {o['code']}：{o['rating']}" + (
            f"，目标价 {price(o['target'], o['currency'])}（现价 {price(o['price'], o['currency'])}，"
            f"{pct(o['target'] / o['price'] - 1, True, 0)}）" if number(o.get("target")) else ""))
        if number(o.get("premium")):
            x += f"；{MARKET_NAME[f['market']]}股价比{MARKET_NAME[o['market']]}{'高' if o['premium'] >= 0 else '低'} {abs(o['premium']):.0%}（按汇率折算）"
        lines.append(x)
    for title, field, own in (("投资要点", "points", compare.points(v)), ("主要风险", "risks", compare.risks(v))):
        items = own + [(x.get("title"), x["text"]) for x in (w.get(field) or [] if ok else [])]
        if items:
            lines.append(f"{title}：")
            lines += [f"{i}. {head}：{text}" if head else f"{i}. {text}" for i, (head, text) in enumerate(items, 1)]
    if not ok:
        lines.append("文字分析暂不可用（DeepSeek 未响应），估值和财务数据见 PDF。")
    if st.get("few"):
        lines.append(f"{few_name(st['few'])}的目标价 {price(st['few']['target'], q)}，不足 3 位，非一致预期")
    lines += [f"{x['title']}：{x['text']}" for x in (w.get("brokers") or [])[:2]]
    if st.get("target") and v.get("target") is None:
        lines.append(f"券商平均目标价 {price(st['target'], q)}（{pct(st['upside'], True, 0)}）")
    tail = "\n\n完整报告见 PDF：估值推导、盈利预测、现金流测算与敏感性、现价隐含的预期、与券商的差异、财务分析、催化剂与风险。程序生成，仅供参考，不构成投资建议。"
    return fit_bytes(lines, limit - len(tail.encode("utf-8"))) + tail  # the disclaimer is never the line cut
