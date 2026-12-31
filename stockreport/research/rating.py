"""One company's value, 12-month target and rating for its report (`research CODE --value`), by the function the daily
lists use (stockreport/valuation, single.value) on its fact sheet; saved as data/research/<market>/<code>/valuation.json.
No rating (flags): a price that can't be trusted, forecasts missing because their source is down, a non-standard audit
opinion, or a hard red flag that puts the accounts or the listing in doubt; a pending takeover suspends the rating. An
investigation or a sanction beside accounts that stand leaves the value, the target and the rating, and is the first
thing the report says (risks)."""

import math
import os
import time
from datetime import date

import numpy as np
import pandas as pd

from stockreport import expectations, lists, reasons, research, review
from stockreport.research import facts as fact_sheet
from stockreport.research import folder, load, save, sheet, stamp, timing
from stockreport.signals import MIN_ANALYSTS
from stockreport.valuation import BOOMS, CLOSES, NORMAL, PAID, SIDES, company, ours, pulls, single
from stockreport.valuation import around as beside

SHEET_MINUTES = 10
LAG = 0.20
# red flags that leave the accounts usable. The target follows from the value, so where the one can be given the other can:
# brokers rate a company under investigation too, and so does this report (NVIDIA: its 10-Q says the matter
# "did not result in a misstatement"). Withheld, with the value shown: a delisting (no market to reach a target in) and
# the CSRC's 立案, a formal case that is mostly about the company's own disclosures. A non-standard audit opinion, a doubt
# about going on, or a finding of false accounts says the figures under any value can't be relied on
RISKS = {"investigation": "监管或司法调查", "sanctions": "制裁或禁令", "control": "内部控制有重大缺陷"}
HELD = ("investigation", "sanctions", "delisting")


def flags(f: dict) -> tuple[str | None, str | None, bool]:
    """(status, reason, held) when no rating can be given: 不评级 or 评级暂停; held: a red flag withholds the rating only,
    and the value is still worked out."""
    if (f.get("quote") or {}).get("problem"):  # a price that conflicts or is old (facts' price_choice)
        return "不评级", f["quote"]["problem"], False
    if f.get("unavailable"):  # an input of the value only Yahoo gives, missing or too old
        return "不评级", f"缺少估值所需的{'、'.join(f['unavailable'])}：不给目标价和评级", False
    op = f.get("audit_opinion")
    if op and "标准无保留" not in op and "unqualified" not in op.lower():
        return "不评级", f"审计意见不是标准无保留: {op}", False
    hard = {kind for kind, spec in review.KINDS.items() if spec[1]}
    red = [x for x in (review.cached(f["market"], f["code"]) or {}).get("findings") or [] if x.get("hard") and x.get("kind") in hard]
    held = lambda x: x["kind"] in HELD and not review.FALSE_ACCOUNTS.search(x.get("quote") or "")
    for x in sorted((x for x in red if not review.rated(x)), key=held):  # one that voids the figures first
        if x["kind"] == "takeover":
            return "评级暂停", f"有未完成的收购: {x.get('quote')}", False
        return "不评级", f"{x.get('words')}: {x.get('quote')}", held(x)
    return None, None, False


def risks(market: str, code: str) -> list[dict]:
    """The red flags beside a rating, one of each kind, quoted: an investigation, a sanction, and controls over the accounts
    that the company or its auditor found wanting."""
    out = {}
    for x in (review.cached(market, code) or {}).get("findings") or []:
        if x.get("kind") == "control" or x.get("hard") and x.get("kind") in RISKS and review.rated(x):
            out.setdefault(x["kind"], {"words": RISKS[x["kind"]], "quote": x["quote"], "doc": x["type"], "date": x["date"]})
    return [out[k] for k in RISKS if k in out]


def street_target(f: dict) -> tuple[float | None, dict | None]:
    """The street's target, a consensus only when at least MIN_ANALYSTS analysts stand behind it (the screening's
    rule): (the target, None), or (None, {target, analysts, date}) with fewer, named as theirs and not compared. The
    count is the target's own source's: the consensus source's when it gives a mean (Nasdaq; Yahoo for HK), else
    Yahoo's."""
    c = f["consensus"]
    target, n = (c["target_mean"], c.get("analysts")) if c.get("target_mean") else (c.get("target_yahoo"), c.get("analysts_yahoo"))
    if not target or (n or 0) >= MIN_ANALYSTS:
        return target or None, None
    moves = [m for m in (f.get("street") or {}).get("target_moves_6m") or [] if m.get("target") and abs(m["target"] / target - 1) < 0.005]
    return None, {"target": target, "analysts": n, "date": max((m["date"] for m in moves), default=None)}


def street_range(f: dict) -> list[float] | None:
    """The lowest and the highest of the targets behind the street's (street_target's source)."""
    c = f["consensus"]
    low, high = (c.get("target_low"), c.get("target_high")) if c.get("target_mean") else c.get("target_yahoo_range") or (None, None)
    return [low, high] if low and high else None


def fact_sheet_of(market: str, code: str, today: date) -> dict:
    """The fact sheet: the one saved in the last SHEET_MINUTES (a report's steps read one set of figures) when its price
    is sound, else built, which takes under a second from the day's tables. After a price problem its quotes are asked
    for again: read as saved earlier in the day they would give the same problem."""
    path = folder(market, fact_sheet.normal(market, code)) / "facts.json"
    f = load(path) if path.exists() and path.stat().st_mtime > time.time() - 60 * SHEET_MINUTES else None
    problem = f and (f.get("quote") or {}).get("problem")
    for name in ("tencent.json", "daily.csv.gz", "valuation.csv.gz") if problem else ():
        if (quotes := path.with_name(name)).exists():
            os.utime(quotes, (0, 0))  # out of date, and still there if its source doesn't answer
    if not f or f["built"][:10] != today.isoformat() or problem:
        f = fact_sheet.build(market, code, today)
    return f


def bought(g: dict) -> float | None:
    """The analysts' growth of sales into the second year, where a deal makes it another than the company's own (`g`: company.forecast)."""
    told = g["sales"][1] / g["sales"][0] - 1 if g.get("deal") is not None and g["sales"] else None
    return told if told is not None and abs(told - g["growth"]) > 0.02 else None


def forecast_years(f: dict, x: dict, today: date) -> list[dict]:
    """The three fiscal years, in the reporting currency: what the value counts on, by the rule that makes it of the analysts' for the twelve
    months ahead (valuation.ours; a year already over is as they say), and theirs (`said_*`). `eps`: our profit a share. `own`, `own_sales`:
    no analyst's profit, or sales, the year before's growth slowed by a fifth (company.ahead). After a deal the first year's sales are those
    of the same company as the second's."""
    fx, found, out = company.currencies()[f["valuation"]["report_currency"]], x.get("forecast"), []
    shares = x["cap0"] * company.currencies()[f["valuation"]["quote_currency"]] / x["price"] if found else None
    told = list(found["sales"]) if found and found["sales"] else [math.nan] * 3
    if found and bought(found) is not None:
        told[0] = told[1] / (1 + found["growth"])
    for i in range(3) if found else []:
        end = found["year"] + i * company.YEAR
        ahead, boom = (end - pd.Timestamp(today)).days / 365, x["boom0"] if x["boom0"] == x["boom0"] else 0.0
        count = lambda base, said, lost: said if ahead <= 0 else float(ours(base, said, lost))
        profit, sales = count(x["earned0"], found["profit"][i], boom * np.interp(ahead, (0, 1, 2), (0, *BOOMS))), count(x["sold0"], told[i], 0.0)
        end = timing.fiscal(end.date().isoformat())
        out.append({"year": end.year, "end": end.isoformat(), "profit": profit * fx, "eps": profit * fx / shares, "sales": sales * fx if sales == sales else None,
                    "said_profit": found["profit"][i] * fx, "said_sales": told[i] * fx if told[i] == told[i] else None, "own": i == 2 and found["own"], "own_sales": i == 2 and found["own_sales"]})
    return out


def estimates(x: dict) -> dict:
    """The estimates per share (value: none where there is none) and each one's share in the value; for the cash flow the
    yearly return today's price gives (`now`) beside the one it is discounted at (`usual`)."""
    out = {k: {"value": x[k] * x["price"], "share": x[f"share_{k}"]} for k in SIDES}
    return out | {"cash": out["cash"] | {"now": x["rate_now"], "usual": x["rate"]}}


def multiples(x: dict) -> dict:
    """What the usual multiple is read from: of sales, book and profit, today's and the one the market usually pays (`own`: the
    company's own of the last six month ends, else its industry's; none of a profit it hadn't half a year ago), and the share at that multiple (`value`). Their average, less
    what the industry's multiples have done since (`industry`), is the first estimate."""
    known = lambda k: x[f"{k}0"] > 0 and x[f"usual_{k}"] > 0
    out = {k: {"now": x["cap0"] / x[f"{k}0"] if known(k) else None, "usual": x[f"usual_{k}"] if known(k) else None,
               "value": x[f"usual_{k}"] * x[f"{k}0"] / x["cap0"] * x["price"] if known(k) else None,
               "own": bool((reasons.moves(x, k) or {}).get("own"))} for k in PAID}
    return out | {"industry": math.expm1(-x["shared"]), "average": x["multiple"] * math.exp(x["shared"]) * x["price"]}


def walk(x: dict) -> dict:
    """From today's price to the value, and on to the target, per share, each step adding up: what the two estimates and the
    business's strength put on the price (valuation.pulls, in money); then a normal year, a part of the gap, less the dividend."""
    p, v = x["price"], x["value"]
    unit = (v - p) / math.log(v / p) if abs(v / p - 1) > 1e-9 else p  # the average is in logs: money for one unit of them
    return {"value": {k: a * unit for k, a in pulls(x).items()}, "target": {"normal": NORMAL * p, "gap": CLOSES * (v - p), "dividend": -x["dividend"]}}


def card(x: dict, f: dict, today: date) -> dict:
    """The words of its card (reasons.card): the lists' own, whether or not it is on one. A company outside the members has no
    scores, only what its fact sheet knows."""
    snap = sheet.snapshot(f["market"], today)
    r = snap[snap["code"] == f["code"]] if len(snap) else snap
    known = r.iloc[0].to_dict() if len(r) else {}
    own = {} if len(r) else {k: f["price"].get(k) for k in ("ret_6m", "vol_1y")}
    kind = {word: k for k, word in lists.KINDS.items()}[x["rating"]]
    return {"kind": kind} | {k: v for k, v in reasons.card(known | {k: v for k, v in x.items() if k not in ("forecast", "around")} | own, kind, f["market"]).items() if k != "flags"}


def bridge(x: dict, street: float) -> dict | None:
    """From the brokers' average target to ours, per share, in four steps that add up to the gap exactly:
    - forecast: from the profit analysts forecast for the twelve months that start a year from now to ours, at their target's multiple;
    - multiple: from that multiple to the one the market usually pays;
    - value: from that profit at that multiple to all our estimates of today's value;
    - pace: from today's value to where the price stands in twelve months: a normal year, a part of the gap, less the dividend.
    On sales where the multiple of the profit doesn't speak for the company (reasons.driver)."""
    per, m = x["price"] / x["cap0"], reasons.driver(x)
    on = "profit" if m and m["name"] == "profit" and x["profit_next0"] > 0 else "sales"
    ahead, said, usual = x[f"{on}_next0"] * per, x[f"said_{on}_next0"] * per, x[f"usual_{on}"]
    if not (ahead > 0 and said > 0 and usual > 0 and x[f"{on}0"] > 0):
        return None
    theirs = street / said
    fall = said < x[f"{'earned' if on == 'profit' else 'sold'}0"] * per  # counted in full (valuation.ours)
    return {"on": on, "fall": bool(fall), "theirs": theirs, "usual": usual, "now": x["cap0"] / x[f"{on}0"], "ahead": ahead, "said": said, "coming": x[f"{on}0"] * per,
            "steps": {"forecast": theirs * (ahead - said), "multiple": (usual - theirs) * ahead, "value": x["value"] - usual * ahead, "pace": x["target"] - x["value"]}}


def around(x: dict, f: dict) -> dict:
    """What stands around the value (valuation/around.py) per share, with what its level of confidence was worth in the
    past, the analysts' spread, and `lag`: the price moved by over LAG in three months more than the profit forecast did, so
    what changed is mostly the multiple."""
    a, p = x["around"], x["price"]
    grid, needed, pe = a["grid"], a["needed"], x["usual_profit"]
    fx, street = company.currencies()[f["valuation"]["report_currency"]], company.stored(f["market"], f["code"], "street.json")
    out = {"bear": a["bear"] * p, "bull": a["bull"] * p, "ranges": {k: [lo * p, hi * p] for k, (lo, hi) in a["sides"].items()},
           "spread": a["spread"], "confidence": a["sure"] | expectations.miss(f["market"], a["sure"]["level"]),
           "grid": grid and grid | {"values": [[v * p for v in row] for row in grid["values"]]}, "needed": needed, "rates": a["rates"],
           "years": a["years"] and {"rows": [y | {k: y[k] * p for k in ("profit", "paid", "today")} for y in a["years"]["rows"]], "after": a["years"]["after"] * p},
           "profit_ahead": x["profit0"] * fx, "profit_needed": x["cap0"] / pe * fx if x["profit0"] > 0 and pe > 0 else None}
    years = [y for y in (street.get("estimates") or {}).values() if (y.get("eps") or 0) > 0 and (y.get("eps_90d") or 0) > 0]
    moved, priced = years[-1]["eps"] / years[-1]["eps_90d"] - 1 if years else None, f["price"].get("ret_3m")
    if moved is not None and priced is not None and abs(math.log((1 + priced) / (1 + moved))) > LAG:
        out["lag"] = {"price": priced, "forecast": moved, "year": years[-1]["end"][:4]}
    return out


def build(market: str, code: str, today: date | None = None) -> dict:
    today = today or date.today()
    f = fact_sheet_of(market, code, today)
    v, (status, reason, held) = f["valuation"], flags(f)
    filings = folder(market, f["code"]) / "filings.json"
    filings = load(filings) if filings.exists() else []
    x = {} if status and not held else single.value(f, today)
    if x and math.isnan(x["over"]):
        status, reason, held = "不评级", reason or "没有盈利预测，也没有收入或净资产可以对照，算不出价值", False
    years = forecast_years(f, x, today)
    target, few = street_target(f)
    out = {"code": f["code"], "market": market, "name": x.get("name") or f["name"], "built": stamp(), "price": v["price"], "currency": v["quote_currency"],
           "kind": f["kind"], "rating": status or x["rating"], "reason": reason, "held": held,
           "risks": risks(market, f["code"]), "released": v.get("released"),
           "provisional": timing.release(f, timing.own(filings, market, any(x["market"] == "cn" for x in f["listings"])), today), "late": timing.late(f, filings, today), "forecast": years,
           "forecast_year": timing.forecast_year(f, {str(y["year"]): y["said_sales"] for y in years if y["said_sales"]}),
           "street": {"target": target, "upside": target / v["price"] - 1 if target else None, "few": few, "range": street_range(f) if target else None, "analysts": f["consensus"].get("analysts"),
                      "ratings": f["consensus"].get("ratings") or f["consensus"].get("ratings_yahoo")}}
    if not status or held:
        out |= {"fair_value": x["value"], "estimates": estimates(x), "multiples": multiples(x), "walk": walk(x), "card": card(x, f, today), "strong": x["strong"], "tilt": math.expm1(x["tilt"]), "normal": NORMAL,
                "dividend": x["dividend"], "analysts": x["analysts"], "buy_at": x["buy_at"], "sell_at": x["sell_at"], "around": around(x, f)}
        g, fx = x["forecast"], company.currencies()[v["report_currency"]]
        if g:
            out["counted"] = {"base": x["earned0"] * fx, "lost": [b * x["boom0"] if x["boom0"] == x["boom0"] else 0.0 for b in BOOMS], "within": g.get("within"), "newest": f"{g['newest']:%Y-%m-%d}" if g.get("newest") else None}
        if (told := bought(g)) is not None:
            out["deal"] = {"date": f"{g['deal']:%Y-%m-%d}", "told": told, "own": g["growth"], "first": g["sales"][0] * fx}
    if not status:
        out |= {"target": x["target"], "expected_return": x["expected"]}
        if target:
            usual = x["around"]["brokers"]
            out["street"] |= {"ours_vs_street": x["target"] / target - 1, "bridge": bridge(x, target), "usual": usual,
                              "beyond": beside.beyond(target / x["price"] - 1, x["target"] / x["price"] - 1, usual) if usual else None}
    out = research.clean(out)
    save(folder(market, f["code"]) / "valuation.json", out)
    return out


def show(r: dict) -> str:
    pct = lambda x: "-" if x is None else f"{x:+.1%}"
    lines = [f"{r['name']} {r['code']}: {r['rating']}  price {r['price']:.2f} {r['currency']}"]
    if r["provisional"]:
        lines.append(f"  provisional (暂定): results {r['provisional']['date']} ({r['provisional']['title'] or 'next earnings date'}) after the figures of {r['provisional']['period']}")
    if r["late"]:
        lines.append(f"  LATE FILING: {r['late']['title']} ({r['late']['date']}), the report isn't filed")
    if r["reason"]:
        lines.append(f"  {r['reason']}")
    if r.get("fair_value") is not None:
        e = r["estimates"]
        lines.append(f"  value {r['fair_value']:.2f} ({pct(r['fair_value'] / r['price'] - 1)}), the average of: " + ", ".join(
            f"{k} {e[k]['value']:.2f} at {e[k]['share']:.0%}" + (f" ({e[k]['usual']:.1%} a year)" if k == "cash" else "") for k in SIDES if e[k]["value"] is not None)
                     + f"; the first two {pct(r['tilt'])} for the business's strength")
        lines.append("  usual multiples (now): " + ", ".join(f"{k} {m['usual']:.2f}x ({m['now']:.2f}x)" for k in ("sales", "book", "profit") if (m := r["multiples"][k])["now"]))
        a = r["around"]
        lines.append(f"  bear {a['bear']:.2f}, bull {a['bull']:.2f}; confidence {a['confidence']['level']} (typical miss {a['confidence']['miss']:.0%})")
        for y in r["forecast"]:
            lines.append(f"  {y['end']}: profit {y['profit'] / 1e9:,.2f}bn (analysts {y['said_profit'] / 1e9:,.2f}bn), sales {'-' if y['sales'] is None else f'{y['sales'] / 1e9:,.2f}bn'}{' (extended)' if y['own'] else ''}")
    if r.get("target") is not None:
        lines.append(f"  target {r['target']:.2f}; return in a year {pct(r['expected_return'])} with {r['dividend']:.2f} of dividends; a normal year "
                     f"{r['normal']:.1%}; 买入 from {r['buy_at']:.1%}, 卖出 to {r['sell_at']:.1%} with a target no higher than the price")
    s = r["street"]
    lines.append(f"  street: target {'-' if s['target'] is None else f'{s['target']:.2f} ({pct(s['upside'])}); ours against it {pct(s.get('ours_vs_street'))}'}")
    return "\n".join(lines)
