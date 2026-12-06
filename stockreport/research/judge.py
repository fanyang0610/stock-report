"""Research stages 15, 18 and 41: the rating's table, levels, checks and blocks (PLAN.md "Rating"), the skills' checks
acting on the rating, and discrete risks as a scenario, never in the discount rate. Since stage 41 the table reads the
combined value and range of every method measured for the company's group (combine.py), not one main method with
cross-checks voting.
- The gap: (value - price + next year's dividend) / price - the market's expected return, the market's being its
  group's required return (value.inputs) and a discounted value standing over the group's own value over price
  (market.py, stage 39), so a stock priced like its group comes out at 0.
- The rating (stage 18): Morningstar's two-sided table on price over value (Uncertainty Rating Methodology Update FAQ,
  2022): 5 stars at a 20 / 30 / 40 / 50 / 75% discount, 1 star at a 25 / 35 / 55 / 75 / 300% premium at low / medium /
  high / very high / extreme uncertainty. Price over value is today's price against the 12-month value plus its
  dividend brought back a year at the market's return, (1 + m) / (1 + m + gap): 买入 at or below 1 - the discount, 卖出
  at or above 1 + the premium, else 持有.
- The level: Morningstar's "the distance between the bull and bear cases in relation to the fair value estimate was used
  to assign an uncertainty rating": the lowest level whose 5-star discount covers the range's half-width (Morningstar
  publishes no cut-offs: code's reading); an earnings red flag moves it one level up. A discounted method's scenarios
  (scenarios: each input at its own quartile, combined as independent, the root of the sum of squares) are part of its
  range (combine.py).
- Blocks: a failed quality screen (quality-screen's purpose is to drop the inferior before buying; Asness, Frazzini and
  Pedersen 2019: low-quality stocks earn less), the checklist's quick veto (3 straight years of negative free cash flow)
  or a recurring uncovered dividend (income-investment's blocking gate, for the income type: a REIT's free cash flow
  isn't measured) turns 买入 into 持有.
- The tail (investment-research's terminal-value tool: delisting or a VIE's failure is a yearly hazard, which a higher
  rate would misplace in time): a China-based issuer listed in the US or HK whose annual report describes a VIE /
  contractual-arrangement structure, and a China-based issuer listed in the US (the HFCAA). The value if it happens
  (0 for a void VIE: the accounts don't separate what isn't run through it; a delisted ADR with an HK line converts
  into it) and the chance of it over the year at which the rating would fall a step."""

import calendar
import math
import re
from datetime import date, timedelta

from stockreport import events
from stockreport.research import forecasts, value
from stockreport.research.checks import FINANCIAL

LEVELS = [("low", 0.20, 0.25), ("medium", 0.30, 0.35), ("high", 0.40, 0.55), ("very high", 0.50, 0.75),
          ("extreme", 0.75, 3.00)]  # Morningstar's Uncertainty Ratings: the discount for 5 stars, the premium for 1 star
QUALITY_TYPES = {"ordinary", "fast_grower", "cyclical", "income", "holding"}  # established businesses: the screen's
# indicators apply (financials skip them; a REIT's profit carries revaluations and it grows on new equity; a loss-maker
# fails them by construction: quality-screen asks other measures of the immature)
UNCOVERED = 3  # dividends above free cash flow in most of the last 5 years: "recurring" (code's reading of the gate)
CHINA = {"China", "Hong Kong"}


def view(gap: float, u: dict, market_return: float) -> str:
    """买入 / 持有 / 卖出 from price over fair value (today's: the 12-month value and dividend a year back at the
    market's return) against the level's discount and premium."""
    worth = 1 + market_return + gap  # (fair value + dividend) / price
    ratio = (1 + market_return) / worth if worth > 0 else math.inf
    return "买入" if ratio <= 1 - u["discount"] + 1e-12 else "卖出" if ratio >= 1 + u["premium"] - 1e-12 else "持有"


def gap(value: float, price: float, dividend: float, market_return: float) -> float:
    return (value - price + dividend) / price - market_return


def scenarios(target: float, inputs: dict[str, tuple[float, float]]) -> tuple[float, float]:
    """Bear and bull from each input's value at its 25th and 75th percentile, combined as independent effects."""
    down = math.sqrt(sum(max(target - min(v), 0.0) ** 2 for v in inputs.values()))
    up = math.sqrt(sum(max(max(v) - target, 0.0) ** 2 for v in inputs.values()))
    return max(target - down, 0.0), target + up


def uncertainty(target: float, bear: float, bull: float, widen: bool, market_return: float) -> dict:
    """The level from the bear-to-bull half-range, a red flag one level up; with the gaps at which it is 买入 and 卖出
    at the market's return (for the report: +buy or more, -sell or worse)."""
    half = (max(bull, target, bear) - min(bull, target, bear)) / 2 / target if target > 0 else math.inf
    i = next((n for n, (_, d, _p) in enumerate(LEVELS) if half <= d + 1e-9), len(LEVELS) - 1)
    name, d, p = LEVELS[min(i + bool(widen), len(LEVELS) - 1)]
    m = 1 + market_return
    return {"level": name, "level_scenarios": LEVELS[i][0], "discount": d, "premium": p, "scenario_half_range": half,
            "buy": m / (1 - d) - m, "sell": m - m / (1 + p)}


def checks(f: dict, kind: str) -> dict:
    """The skills' checks that act: {block: [...], widen: [...]}, each {check, why}."""
    c, block, widen = f["checks"], [], []
    q = c.get("quality_screen") or {}
    if kind in QUALITY_TYPES and q.get("result") == "exclude":
        block.append({"check": "quality_screen", "why": "failed: " + ", ".join(q["failed"])})
    if (c.get("checklist") or {}).get("fcf_negative_3y"):
        block.append({"check": "checklist_veto", "why": "free cash flow negative 3 years running"})
    inc = c.get("income") or {}
    if kind == "income" and (inc.get("uncovered_years_5y") or 0) >= UNCOVERED:  # a REIT's free cash flow isn't measured
        block.append({"check": "dividend_uncovered", "why": f"dividends above free cash flow in {inc['uncovered_years_5y']} of 5 years"})
    m, e = (c.get("beneish") or {}).get("m_score"), c.get("earnings_signals") or {}
    signals = [k for k in ("receivables_faster", "inventory_faster", "cash_below_profit_widening") if e.get(k)]
    if kind not in FINANCIAL and m is not None and m > -1.78:
        widen.append({"check": "beneish", "why": f"M-score {m:.2f} above -1.78"})
    if kind not in FINANCIAL and len(signals) >= 2:
        widen.append({"check": "earnings_signals", "why": ", ".join(signals)})
    return {"block": block, "widen": widen}


def cover(f: dict) -> float | None:
    """Free cash flow over dividends paid across the last 5 fiscal years (income-investment's coverage); None when
    either isn't reported (a REIT's property purchases aren't capex)."""
    h = [x for x in f["history"][-5:] if x.get("fcf") is not None and x.get("div_paid")]
    paid = sum(abs(x["div_paid"]) for x in h)
    return sum(x["fcf"] for x in h) / paid if len(h) == 5 and paid > 0 else None


def fcfe_payout(f: dict) -> float | None:
    """Dividends paid over free cash flow to equity across the last 5 fiscal years (FCFE: operating cash flow less
    capex plus the debt raised over them, when the debt is reported at both ends); None when either isn't reported (a
    REIT's property purchases aren't capex), infinity when the FCFE isn't positive."""
    h = f["history"][-6:]
    five = [x for x in h[-5:] if x.get("fcf") is not None and x.get("div_paid")]
    if len(five) < 5:
        return None
    fcfe = sum(x["fcf"] for x in five)
    if len(h) == 6 and h[0].get("debt") is not None and h[-1].get("debt") is not None:
        fcfe += h[-1]["debt"] - h[0]["debt"]
    return sum(abs(x["div_paid"]) for x in five) / fcfe if fcfe > 0 else math.inf


def main_order(f: dict, kind: str) -> tuple[list[str], float | None]:
    """The type's methods, main first (value.METHODS), and for the income type the dividends' share of FCFE when it
    moves the main method: Damodaran's rule of thumb, "if dividends are less than 80% of FCFE or dividends are greater
    than 110% of FCFE over a 5-year period, use the FCFE model" (valuation lectures, "Given cash flows to equity,
    should I discount dividends or FCFE?"): the dividend model "understates the value because dividends are less than
    FCFE" (his S&P 500 example), the cash kept being the holders' too. The DCF stands in for the FCFE model: the same
    free cash flow, with the cash kept at book in the bridge (五粮液 paid 60% of its FCFE over 2021-25 and holds
    ¥28.8 a share of net cash the dividend model never pays out)."""
    order, ratio = value.METHODS[kind], fcfe_payout(f) if kind == "income" else None
    if ratio is None or value.DDM_FIT[0] <= ratio <= value.DDM_FIT[1]:
        return order, None
    return ["dcf"] + [m for m in order if m != "dcf"], ratio


LAG = 0.20  # a divergence this large could move a rating by itself (the low level's 20% discount): page 1 says so


def lag(f: dict) -> dict | None:
    """The price's move over 3 months against the revision of next year's consensus over the same 90 days (Yahoo's
    trend, the one free revision history in every market), when the price moved by LAG or more and the consensus
    didn't follow (they diverge by LAG or more the price's way: a price held while forecasts fell isn't this case). An implied return
    reads today's price against forecasts that adjust slowly: analysts' forecasts lag the information in past
    returns, a predictable error in implied costs of capital (Guay, Kothari and Shu 2011, as their abstract states
    it), so after a fall the implied return rises before the consensus moves (NVIDIA -28% in 3 months while its next
    year's consensus rose 24%). Lee, So and Wang find implied-cost-of-capital proxies best in the time series and
    characteristic proxies best in the cross-section, the use the rating makes of them."""
    c, ret = f["consensus"], (f.get("price") or {}).get("ret_3m")
    years = [y for y, d in (c.get("yahoo_years") or {}).items() if d.get("eps_90d") and (c.get("eps_yahoo") or {}).get(y)]
    if ret is None or not years:
        return None
    y = max(years)
    before, now = c["yahoo_years"][y]["eps_90d"], c["eps_yahoo"][y]
    if before <= 0 or now <= 0:
        return None
    gap = (1 + ret) / (now / before) - 1
    far = abs(ret) >= LAG and abs(gap) >= LAG and (gap < 0) == (ret < 0)
    return {"year": y, "price_3m": ret, "revision_3m": now / before - 1, "gap": gap} if far else None


NOT_RESULTS = re.compile(r"说明会|說明會|董事會|董事会|会议|會議|利润分配|利潤分配|股息|派息|年報|中期報告|延期披露|推迟披露|无法按期|未能按期|延遲|押後")  # an 'earnings'
# filing that isn't new results: a results meeting's notice, a board meeting's date, a dividend (events.py's earnings
# patterns are broad), and HK's annual and interim report documents, which follow the period's results announcement
# (腾讯's 2025 年報 of 04-09 after its 業績公佈 of 03-18; an HK quarterly report, 比亚迪's 季度報告, is the release itself)


def release(f: dict, filings: list[dict], today: date) -> dict | None:
    """Results released after the fact sheet's figures (stage 23): a results filing (events.py's 'earnings' kind: an
    8-K item 2.02, a 10-Q or 10-K, a periodic report, 业绩预告 or 快报, 業績公佈) dated after the latest figures' own
    filing, or the next earnings date (Yahoo's) passed since. Without that filing's date (HK), a release dated after
    the next quarter's end, the earliest a later period can be reported. Until the next build reads its filing, the
    figures predate it and the rating is provisional (暂定); releases aren't parsed (rule 2: numbers from tables)."""
    x = f.get("latest") or {}
    if not x.get("period"):
        return None
    notice = x.get("notice") if isinstance(x.get("notice"), str) else None  # HK's statements have none (NaN)
    after = date.fromisoformat(notice) if notice else forecasts.month_end(x["period"]) + timedelta(days=91)
    found = [(date.fromisoformat(r["date"]), r["title"]) for r in filings or [] if r.get("kind") == "earnings"
             and not NOT_RESULTS.search(r.get("title") or "")]
    found += [(date.fromisoformat(d), None) for d in (f["consensus"].get("next_earnings") or []) if d]
    found = sorted(((d, t) for d, t in found if after < d <= today), key=lambda z: (z[0], z[1] is None))
    return {"date": found[0][0].isoformat(), "title": found[0][1], "period": x["period"]} if found else None


# The alarm (stage 46). A 12-month target at least twice or at most half the price is no central estimate. The
# threshold is the user's words (2026-12-06: a target that doubles or halves the price in a year should trigger the
# alarm), and how rare such a move is: of the 400 largest companies in each market's history frames
# (data/backtest/qvm_<market>.pkl, ret_12m, mcap_rank <= 400, measured 2026-12-06) the share that rose 100% or more /
# fell 50% or more in the next 12 months was US 2.2% / 1.8%, CN 4.6% / 2.9%, HK 4.6% / 4.7% (HK has survivors only). A
# central estimate should be extreme less often than outcomes are. The street's consensus is shown beside ours and
# triggers nothing: it can be slow to see an impairment, and a threshold on it would be an invented rule.
# The alarm challenges the forecast: the move is split into what the business does (the driver a year on) and what the
# multiple is asked to do, and the base case carries the multiple unchanged. Stage 49 decides whether it stays.
ALARM_PRICE = 2.0   # target / price at or above this, or at or below its inverse
LOSS_KINDS = ("loss_making", "pre_revenue")


def alarm(kind: str, target: float, price: float, street: float | None, rows: list[dict], val: dict, cons: dict,
          dividend: float) -> dict | None:
    """The alarm's findings, or None below the threshold. The decomposition by type, and the base case: today's
    trailing multiple applied to the driver a year on.
    - profitable operating companies: the trailing P/E on the next 12 months' consensus EPS; next year's EPS against the
      trailing EPS is the business's part; the forward P/E now and at the target is the multiple's.
    - banks and insurers: book value a year on (the trailing ROE less the payout); P/B now and at the target.
    - loss-makers: the next 12 months' consensus revenue against the trailing revenue; EV/sales now and at the target.
    - no such driver (an asset holder valued on its assets): no base case.
    Also each method's share of the gap between target and price (its weight times its distance from the price, over
    the target's)."""
    ratio = target / price
    if not (ratio >= ALARM_PRICE or ratio <= 1 / ALARM_PRICE):
        return None
    ttm, shares, rate = val["ttm"], val["shares"], val.get("fx_quote_to_report") or 1.0
    ni, revenue = ttm.get("ni"), ttm.get("revenue")
    gap, base, d = target - price, None, {}
    if kind in FINANCIAL and (val.get("book_common") or 0) > 0 and ni is not None:
        roe = ni / val["book_common"]
        payout = min(val["div_yield"] * val["market_cap_report"] / ni, 1.0) if ni > 0 and val.get("div_yield") else 0.0
        growth = roe - payout
        d = {"driver": "book", "growth": growth, "roe": roe, "payout": payout, "now": val.get("pb"),
             "at_target": val["pb"] * ratio if val.get("pb") else None}
        base = price * (1 + growth)
    elif kind not in LOSS_KINDS and (ni or 0) > 0 and (cons.get("ntm_eps") or 0) > 0:
        eps = cons.get("eps0") or ni / shares  # the consensus's own trailing basis (adjusted EPS: stock pay, amortization)
        growth = cons["ntm_eps"] / eps - 1
        d = {"driver": "earnings", "growth": growth, "now": val.get("pe_ttm"), "forward_now": val.get("pe_fwd"),
             "forward_at_target": val["pe_fwd"] * ratio if val.get("pe_fwd") else None,
             "at_target": val["pe_ttm"] * ratio if val.get("pe_ttm") else None}
        base = price * (1 + growth)
    elif (revenue or 0) > 0 and (cons.get("ntm_revenue") or 0) > 0 and val.get("ev") and val["ev"] > 0:
        growth = cons["ntm_revenue"] / revenue - 1
        ev_target = val["ev"] + gap * shares * rate
        d = {"driver": "sales", "growth": growth, "now": val["ev"] / revenue, "at_target": ev_target / revenue}
        base = price + val["ev"] * growth / (shares * rate)
    share = {r["method"]: r["weight"] * (r["target"] - price) / gap for r in rows if r["weight"] > 0}
    return {"target_over_price": ratio, "street": street, "ours_vs_street": target / street - 1 if street else None,
            "dividend_yield": dividend / price, "full": target, "role": "bull" if ratio > 1 else "bear",
            "base": base if base is None or base > 0 else 0.0, "base_extreme": base is not None and not (1 / ALARM_PRICE < base / price < ALARM_PRICE),
            "methods": sorted(share.items(), key=lambda kv: -abs(kv[1])), **d}


def follow(a: dict, was: str, price: float, dividend: float, market_return: float, u: dict, blocked: bool) -> tuple[str, float]:
    """The rating after the alarm, and the base case's gap. The base case goes through the rating table (view: the same
    level's discount and premium, the checks' blocks still acting on a 买入) and can only confirm or demote the rating
    the full target gave: a 买入 or 卖出 the forecast itself carries stays, one that rested on the multiple's move
    becomes 持有, and a 持有 stays 持有 (the full target's other gates, the price inside the range or the families in
    disagreement, are not the base case's to lift; the alarm challenges the forecast, it promotes nothing)."""
    gap_ = gap(a["base"], price, dividend, market_return)
    seen = view(gap_, u, market_return)
    seen = "持有" if seen == "买入" and blocked else seen
    return (was if seen == was else "持有"), gap_


def alarm_line(a: dict) -> str:
    """The alarm's decomposition on one line, for the log and `research --value`."""
    pct = lambda x: "-" if x is None else f"{x:+.0%}"
    x = lambda v: "-" if v is None else f"{v:.1f}x"
    what = {"earnings": f"next-12-month EPS vs trailing {pct(a.get('growth'))}; P/E trailing {x(a.get('now'))}, forward {x(a.get('forward_now'))} "
                        f"now and {x(a.get('forward_at_target'))} at the target",
            "book": f"book growth {pct(a.get('growth'))} (ROE {pct(a.get('roe'))} less payout {pct(a.get('payout'))}); P/B {x(a.get('now'))} now "
                    f"and {x(a.get('at_target'))} at the target",
            "sales": f"next-12-month revenue vs trailing {pct(a.get('growth'))}; EV/sales {x(a.get('now'))} now and {x(a.get('at_target'))} at the target",
            None: "no driver to carry forward"}[a.get("driver")]
    return (f"target {a['target_over_price']:.2f}x the price (street {pct(a['ours_vs_street'])}); {what}; dividend {a['dividend_yield']:.1%}; "
            f"base case {'-' if a['base'] is None else f'{a['base']:.2f}'}; the gap by method: "
            + ", ".join(f"{m} {s:.0%}" for m, s in a["methods"] if abs(s) >= 0.05))


def late(f: dict, filings: list[dict], today: date) -> dict | None:
    """A periodic report announced as late and not filed yet (stage 46), read from a filing's type or title
    (events.is_late), never its text: the notice's date and title. Filed since: a periodic report dated on or after the
    notice (events.is_report), or the fact sheet's own statements filed on or after it. Until then the figures are the
    last period's and the company can't be read on its latest results: no 买入, confidence 低.
    The evidence: companies that file a notice of late filing (Form 12b-25) are weaker. Bartov and Konchitchki (2017,
    Accounting Horizons 31(4): 2,115 first-time late filers; read at its abstract and introduction) find returns of
    -2.93% around NT 10-Q notices and -1.96% around NT 10-K notices, a larger fall for firms that then miss the grace
    period, weak operating performance, and abnormal returns that keep drifting down after the filing: the delay signals
    poor performance not fully in the price at the announcement. 86% of their notices say the report will come inside
    the grace period (5 days for a 10-Q, 15 for a 10-K), which is why the rule is no more than 'not 买入, low
    confidence'. Alford, Jones and Zmijewski (1994, Journal of Accounting and Economics 17: 229-254, 'Extensions and
    violations of the statutory SEC form 10-K filing requirements', 1978-85) is the earlier study of the same notices;
    its abstract couldn't be read here (the page was blocked), so it is cited and not relied on. The HK and CN
    notices have no study read here: the same rule is applied to them for the same reason, a periodic report that
    isn't out."""
    market, rows = f["market"], filings or []
    notices = [r for r in rows if events.is_late(market, r.get("title"))]
    if not notices:
        return None
    n = max(notices, key=lambda r: r["date"])
    filed = (f.get("latest") or {}).get("notice")
    if isinstance(filed, str) and filed >= n["date"]:
        return None
    if any(r["date"] >= n["date"] and events.is_report(market, r.get("title")) for r in rows):
        return None
    return {"date": n["date"], "title": n["title"], "days": (today - date.fromisoformat(n["date"])).days}


def forecast_year(f: dict, cons: dict) -> dict | None:
    """The first fiscal year the fact sheet has no reported figures for and the consensus covers (fiscal years are named
    by the year they end in, as Nasdaq and Eastmoney name them): its consensus EPS and revenue and their currencies, for
    the research record to score against the filed figures (record.py). The revenue is None where no source has it."""
    c, last = f["consensus"], int((f["history"] or [{"period": "0"}])[-1]["period"][:4])
    eps = {int(y): e for y, e in (c.get("eps") or c.get("eps_yahoo") or {}).items() if e is not None}
    revenue = {int(y): r for y, r in (cons.get("revenue_years") or {}).items() if r is not None}
    year = next((y for y in sorted(eps) if y > last), None)  # revenue where a source has it for the year (CN's: none)
    month = int((f["history"] or [{"period": "0000-12"}])[-1]["period"][5:7])
    return None if year is None else {
        "year": year, "end": date(year, month, calendar.monthrange(year, month)[1]).isoformat(), "eps": eps[year], "eps_currency": c.get("currency") if c.get("eps") else f["valuation"]["report_currency"],
        "revenue": revenue.get(year), "revenue_currency": f["valuation"]["report_currency"]}  # revenue_years is in the report currency already


def exposed(f: dict) -> bool:
    """A China-based issuer (value.country_of) listed in the US or HK."""
    return value.country_of(f) in CHINA and f["market"] != "cn"


def tail(f: dict, sections: dict | None, fair: float, price: float, dividend: float, market_return: float, b: dict,
         rating: str) -> list[dict]:
    """The discrete risks that apply, each with its value if it happens and the yearly chance at which the rating
    would fall a step (the fair value's gap with that chance of the tail's value, against the band)."""
    if not exposed(f):
        return []
    out, hk = [], [o for o in f.get("other_listings") or [] if o["market"] == "hk"]
    if (sections or {}).get("vie"):
        out.append({"risk": "vie", "value": 0.0})
    if f["market"] == "us":
        out.append({"risk": "delisting", "value": None if hk else 0.0, "line": hk[0]["code"] if hk else None})
    floor = {"买入": b["buy"], "持有": -b["sell"]}.get(rating)  # the gap at which it falls a step
    for x in out:
        x["breakeven"] = None
        if x["value"] is not None and floor is not None:
            # (1 - p) (fair + dividend) / price + p (value / price) - 1 - market = floor
            p = 1 - ((1 + market_return + floor) * price - x["value"]) / (fair + dividend - x["value"])
            x["breakeven"] = min(max(p, 0.0), 1.0)
    return out

