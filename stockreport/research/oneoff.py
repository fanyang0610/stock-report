"""Stage 48 (b), PLAN.md "Valuation and target price" (one-offs): a trailing year above the year's forecast, investigated
from what the filings tag, never assumed (finding R5: Novo Nordisk's trailing revenue DKK 333.7bn against a full-year
forecast of 311bn; its nine-month report reversed DKK 26.8bn of rebate provisions).
- The trigger: the trailing revenue or profit runs above the forecast for the fiscal year under way (the first one
  after the last annual report) by more than the forecasts' own spread: Yahoo's high EPS over its mean for that year (the
  only spread the free sources give; revenue's is taken as the same share). It starts an investigation; it substitutes
  nothing. The gap alone can't tell a one-off from deterioration, seasonality or currency.
- What code reads, in this order:
  - the currency: a forecast in another currency than the report is compared at today's rate, and the line says so;
  - CN's 非经常性损益, reported by rule: the trailing profit less the trailing 扣非 profit (the statements' cumulative
    periods, as the trailing profit is made);
  - the unusual items a US 10-Q or 10-K tags (us.UNUSUAL): gains on sales of assets and businesses and on equity stakes
    marked up (listed, or unlisted on a priced round) over the trailing twelve months, net, after the marginal tax rate
    (restructuring charges and impairments are named; they lower the profit, so they can't explain a profit above the
    forecast and aren't restated);
  - the quarters' pattern (the US's Yahoo quarters; CN's statements' single quarters): a quarter of the trailing four
    whose revenue is above the median of the others by more than the spread, where the same quarter a year before is
    listed and wasn't (else it is the season, or can't be told from it: Yahoo's five quarters test only the latest): its excess over that median is the item, its profit at the trailing gross
    margin after the marginal tax rate (the costs that move with sales; a rebate reversal or a licence fee has none, so
    this leaves part of such an item in the profit rather than take out more than the quarter shows).
- What follows: where an item is found, the trailing figures are restated without it and page 1 names it; where none is
  found, page 1 shows the gap and the methods on trailing figures carry it in their range (rating.build: their low end
  falls by the gap).
Checked on the bench (backtest/outlook.py `oneoffs`; BACKTEST.md section 48)."""

import logging
import math

import numpy as np
import pandas as pd

from stockreport.fetch import yahoo
from stockreport.research import folder, forecasts, value

log = logging.getLogger(__name__)

GAINS = ("gains", "marks", "marks_private")  # us.UNUSUAL's gains: sales of assets and businesses, stakes marked up


def year_under_way(f: dict) -> str | None:
    """The fiscal year after the last annual report: the one the trailing months fall in."""
    last = (f.get("summary") or {}).get("fy_latest")
    return str(forecasts.fiscal(last).year + 1) if last else None


def spread(f: dict, year: str) -> float | None:
    """Yahoo's high EPS over its mean for the year, less 1: the forecasts' own spread upward."""
    y = ((f.get("consensus") or {}).get("yahoo_years") or {}).get(year) or {}
    mean = ((f.get("consensus") or {}).get("eps_yahoo") or {}).get(year)
    return y["eps_high"] / mean - 1 if mean and mean > 0 and (y.get("eps_high") or 0) > mean else None


def gaps(f: dict) -> dict | None:
    """The trailing revenue and profit over the year's forecast (report currency), the spread and which of them fired."""
    year, v, c = year_under_way(f), f["valuation"], f.get("consensus") or {}
    width = spread(f, year) if year else None
    if width is None:
        return None
    fx, cur = yahoo.load_fx(), v["report_currency"]
    rev, _, _ = forecasts.revenue_years(f, {"currency": cur}, forecasts.fiscal(f["summary"]["fy_latest"]).month)
    eps = forecasts.convert(fx, (c.get("eps") or {}).get(year), c.get("currency"), cur) if (c.get("eps") or {}).get(year) else None
    t, shares = v["ttm"], v.get("shares")
    out = {"year": year, "spread": width, "revenue": None, "profit": None,
           "currencies": sorted({x for x in (c.get("currency"), c.get("revenue_currency")) if x and x != cur}), "report": cur}
    if rev.get(year) and (t.get("revenue") or 0) > 0:
        out["revenue"] = t["revenue"] / rev[year] - 1
    if eps and eps > 0 and shares and (t.get("ni") or 0) > 0:
        out["profit"] = t["ni"] / shares / eps - 1
    out["fired"] = [k for k in ("revenue", "profit") if out[k] is not None and out[k] > width]
    return out


def cn_core(f: dict) -> float | None:
    """CN's trailing 扣非 profit (its statements' cumulative periods, as sheet.ttm makes the trailing profit)."""
    from stockreport.research import load, sheet
    path = folder(f["market"], f["code"]) / "statements.csv.gz"
    st = load(path) if path.exists() else None
    return sheet.ttm(st.sort_values("period"), "ni_core") if st is not None and len(st) and "ni_core" in st else None


def quarters(f: dict) -> list[tuple[str, float]]:
    """The single quarters' revenue the fact sheet has: the US's Yahoo quarters, CN's from its cumulative statements."""
    q = (f.get("latest") or {}).get("quarters")
    if q:
        return [(d, float(x)) for d, x in q if x is not None]
    if f["market"] != "cn":
        return []
    from stockreport.research import load
    path = folder(f["market"], f["code"]) / "statements.csv.gz"
    if not path.exists():
        return []
    st = load(path).dropna(subset=["revenue"]).sort_values("period")
    out, prev = [], {}
    for r in st.itertuples():
        year = r.period[:4]
        if r.months == 3:
            out.append((r.period, float(r.revenue)))
        elif prev.get(year) and prev[year][0] == r.months - 3:
            out.append((r.period, float(r.revenue) - prev[year][1]))
        prev[year] = (r.months, float(r.revenue))
    return out[-8:]


def odd_quarter(q: list[tuple[str, float]], width: float) -> dict | None:
    """A quarter of the last four out of pattern: its revenue over the median of the other listed quarters above 1 +
    width, and the same quarter a year before listed and not; the largest such."""
    if len(q) < 4:
        return None
    best = None
    for i in range(len(q) - 4, len(q)):
        d, x = q[i]
        others = [y for j, (_, y) in enumerate(q) if j != i and y > 0]
        mid = float(np.median(others)) if len(others) >= 3 else None
        if not mid or x / mid - 1 <= width:
            continue
        ago = next((j for j, (e, _) in enumerate(q) if e[:7] == (pd.Timestamp(d) - pd.DateOffset(years=1)).strftime("%Y-%m")), None)
        rest = [y for j, (_, y) in enumerate(q) if j not in (ago, i) and y > 0] if ago is not None else []
        if not rest or q[ago][1] / float(np.median(rest)) - 1 > width:
            continue  # the season (the same quarter stood out a year before too), or no year before to tell
        if best is None or x - mid > best["excess"]:
            best = {"quarter": d, "revenue": x, "others": mid, "excess": x - mid}
    return best


def investigate(f: dict) -> dict | None:
    """The trigger and what the filings show: {gap..., "found": [items], "restated": {figure: value}, "case"}; None when
    the year's forecast or its spread is missing; "case" none when nothing fired."""
    g = gaps(f)
    if g is None:
        return None
    if not g["fired"]:
        return g | {"case": "none", "found": [], "restated": {}}
    t, latest = f["valuation"]["ttm"], f.get("latest") or {}
    tax = value.MARGINAL_TAX.get(value.country_of(f), 0.25)
    found, restated = [], {}
    if "profit" in g["fired"] and f["market"] == "cn" and (core := cn_core(f)) is not None and t.get("ni") and t["ni"] - core > 0:
        found.append({"item": "非经常性损益", "amount": t["ni"] - core, "source": "statements"})
        restated["ni"] = core
    gains = sum((latest.get("unusual") or {}).get(k) or 0.0 for k in GAINS)
    if "profit" in g["fired"] and gains > 0 and "ni" not in restated:
        found.append({"item": "gains", "amount": gains, "source": "10-Q/10-K tags"})
        restated["ni"] = t["ni"] - gains * (1 - tax)
    for name in ("restructuring", "impairments"):
        if (latest.get("unusual") or {}).get(name):
            found.append({"item": name, "amount": -latest["unusual"][name], "source": "10-Q/10-K tags", "named_only": True})
    odd = odd_quarter(quarters(f), g["spread"]) if "revenue" in g["fired"] else None
    if odd:
        gross = (latest.get("gp") or 0) / t["revenue"] if (latest.get("gp") or 0) > 0 and t.get("revenue") else 1.0
        found.append({"item": "quarter out of pattern", "amount": odd["excess"], "source": "quarters", **odd})
        restated["revenue"] = t["revenue"] - odd["excess"]
        if t.get("ni") is not None:  # after any gain or 非经常性损益 taken out above: the items are apart
            restated["ni"] = restated.get("ni", t["ni"]) - odd["excess"] * gross * (1 - tax)
        if t.get("op_income") is not None:
            restated["op_income"] = t["op_income"] - odd["excess"] * gross
    case = "restated" if restated else "currency" if g["currencies"] else "unexplained"
    return g | {"case": case, "found": found, "restated": restated, "tax": tax}


def restate(f: dict) -> dict:
    """The fact sheet with its trailing figures restated where an item was found (the reported ones kept under
    `ttm_reported`), and `one_off` with the investigation; the sheet as it was when nothing fired."""
    try:
        got = investigate(f)
    except (KeyError, TypeError, ValueError) as e:  # a sheet whose consensus doesn't fit: nothing to investigate
        log.warning("%s %s: one-off check skipped (%s: %s)", f.get("market"), f.get("code"), type(e).__name__, e)
        got = None
    if not got or got["case"] == "none":
        return f | {"one_off": got}
    v = f["valuation"]
    ttm = v["ttm"] | got["restated"]
    return f | {"one_off": got, "valuation": v | {"ttm": ttm, "ttm_reported": v["ttm"]}}


def widen(rows: list[dict], one_off: dict | None, forward: dict[str, bool]) -> None:
    """Where the gap wasn't explained, the methods on trailing figures carry it: their low end falls by it (the
    trailing figure over the year's forecast). `forward`: which closest-company multiples read forecasts."""
    if not one_off or one_off.get("case") not in ("unexplained", "currency"):
        return
    over = max(one_off.get(k) or 0.0 for k in one_off["fired"])
    trailing = {"pe_own", "regression"} | {m for m, fwd in forward.items() if not fwd}  # the book (pb_own) moves
    # little with one year's revenue or profit
    for r in rows:
        if r["method"] in trailing and r.get("low") is not None and math.isfinite(over):
            r["low"] /= 1 + over
