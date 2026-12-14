"""Research stages 15, 18, 41, 49 and 51: the rating, the value's range and level, the skills' checks, the 12-month base
case, and discrete risks as a scenario, never in the discount rate (PLAN.md "Rating").
- The rating (stage 51): a rank within the company's market by one estimate of its expected return over the year held,
  against its market (estimate): each part times the share of it prices realized within a year on our history
  (config [rating]; backtest/rank.py). 买入 the top `buy_share` of the market's members, 卖出 the bottom `sell_share`,
  持有 between: J.P. Morgan's definitions against its coverage's average return and its published distribution. No
  pass-or-fail line moves it: the level, the checks, the alarm and the base case are evidence on the report. Until stage 51 it was Morningstar's two-sided table on the value against its market, with blocks, the
  alarm's demotion and the year's check, which left 89% of the members 持有.
- The level: Morningstar's "the distance between the bull and bear cases in relation to the fair value estimate was used
  to assign an uncertainty rating": the lowest level whose 5-star discount covers the range's half-width (Morningstar
  publishes no cut-offs: code's reading); an earnings red flag moves it one level up, and so does a group whose error
  against the market failed its limits (combine.failed). The scenarios (each input at its own quartile, combined as
  independent, the root of the sum of squares) are the value's range. It says how sure the value is (Hold's list
  reads the narrowest).
- The checks (checks): a failed quality screen, the checklist's quick veto (3 straight years of negative free cash
  flow) and a recurring uncovered dividend, shown with the report; until stage 51 they turned 买入 into 持有.
- The tail (investment-research's terminal-value tool: delisting or a VIE's failure is a yearly hazard, which a higher
  rate would misplace in time): a China-based issuer listed in the US or HK whose annual report describes a VIE /
  contractual-arrangement structure, and a China-based issuer listed in the US (the HFCAA). The value if it happens
  (0 for a void VIE: the accounts don't separate what isn't run through it; a delisted ADR with an HK line converts
  into it) and the chance of it over the year at which the rating would fall a step."""

import calendar
import math
import re
from datetime import date, timedelta

import numpy as np

from stockreport import events
from stockreport.config import CONFIG
from stockreport.research import forecasts, value
from stockreport.research.checks import FINANCIAL

LEVELS = [("low", 0.20, 0.25), ("medium", 0.30, 0.35), ("high", 0.40, 0.55), ("very high", 0.50, 0.75),
          ("extreme", 0.75, 3.00)]  # Morningstar's Uncertainty Ratings: the discount for 5 stars, the premium for 1 star
QUALITY_TYPES = {"ordinary", "fast_grower", "cyclical", "income", "holding"}  # established businesses: the screen's
# indicators apply (financials skip them; a REIT's profit carries revaluations and it grows on new equity; a loss-maker
# fails them by construction: quality-screen asks other measures of the immature)
UNCOVERED = 3  # dividends above free cash flow in most of the last 5 years: "recurring" (code's reading of the gate)
CHINA = {"China", "Hong Kong"}


def share_below(x: float, sorted_: np.ndarray) -> float:
    """x's place among a market's members, sorted: the share below it, ties counted half (a member's own place is the
    same read from the table or from its report)."""
    return float((np.searchsorted(sorted_, x, "left") + np.searchsorted(sorted_, x, "right")) / 2 / len(sorted_))


def estimate(market: str, score_pct: float | None, gap_pct: float | None) -> dict:
    """A company's expected return over the year held against its market (stage 51), in return units: the score's
    percentile among its market's scored snapshot and the value model's gap's (its value against its group's centre
    over the price) among the members', each centred (none, as for a company outside the snapshot: the middle) and
    times its weight (config [rating]): the slope of the 12-month log return on it on our history, the gap's given the
    score's (backtest/rank.py). Ranks, not the gap itself: a value of 0 or 20 times the price counts as the end of the
    range, never as a figure the history never saw."""
    cfg = CONFIG["rating"]
    w = {"score": cfg["score_slope"][market], "gap": cfg["gap_slope"][market]}
    at = {"score": 0.5 if score_pct is None else score_pct, "gap": 0.5 if gap_pct is None else gap_pct}
    parts = {k: w[k] * (at[k] - 0.5) for k in w}
    return {"total": round(sum(parts.values()), 12), "parts": parts, "at": at, "weights": w, "scored": score_pct is not None}


def band(total: float, cuts: dict) -> tuple[str, float]:
    """The rating of an estimate against its market's cut-offs (market.cuts_of) and its place among the members'."""
    rating = "买入" if total >= cuts["buy"] else "卖出" if total <= cuts["sell"] else "持有"
    return rating, share_below(total, cuts["estimates"])


def scenarios(target: float, inputs: dict[str, tuple[float, float]]) -> tuple[float, float]:
    """Bear and bull from each input's value at its 25th and 75th percentile, combined as independent effects."""
    down = math.sqrt(sum(max(target - min(v), 0.0) ** 2 for v in inputs.values()))
    up = math.sqrt(sum(max(max(v) - target, 0.0) ** 2 for v in inputs.values()))
    return max(target - down, 0.0), target + up


def uncertainty(value: float, bear: float, bull: float, widen: int = 0) -> dict:
    """The level from the bear-to-bull half-range over the value, `widen` levels up (an earnings red flag, a group whose
    error failed its limits)."""
    half = (max(bull, value, bear) - min(bull, value, bear)) / 2 / value if value > 0 else math.inf
    i = next((n for n, (_, d, _p) in enumerate(LEVELS) if half <= d + 1e-9), len(LEVELS) - 1)
    name = LEVELS[min(i + int(widen), len(LEVELS) - 1)][0]
    return {"level": name, "level_scenarios": LEVELS[i][0], "scenario_half_range": half}


def checks(f: dict, kind: str) -> dict:
    """The skills' checks that act: {block: [...], widen: [...]}, each {check, why}."""
    c, block, widen = f["checks"], [], []
    q, own = c.get("quality_screen") or {}, regulated_cash(f)
    failed = q.get("failed") or []
    veto, uncovered = (c.get("checklist") or {}).get("fcf_negative_3y"), (c.get("income") or {}).get("uncovered_years_5y")
    if own is not None:  # a rate-regulated company's cash checks read its own cash, as its dividend model does (stage
        # 49c): the rate base's growth beyond depreciation, with the debt and new shares that fund it, earns its cost,
        # so free cash flow after it isn't the cash its holders lose (Southern, Con Edison, Dominion, PSEG and Duke
        # failed the screen on their 5-year free cash flow alone)
        paid = [abs(x["div_paid"]) for x in f["history"][-5:]]
        failed = [x for x in failed if x != "fcf_5y"] + (["fcf_5y"] if sum(own) < 0 else [])
        veto, uncovered = all(x < 0 for x in own[-3:]), sum(x < d for x, d in zip(own, paid))
    if kind in QUALITY_TYPES and q.get("result") == "exclude" and failed:
        block.append({"check": "quality_screen", "why": "failed: " + ", ".join(failed)})
    if veto:
        block.append({"check": "checklist_veto", "why": "free cash flow negative 3 years running"})
    if kind == "income" and (uncovered or 0) >= UNCOVERED:  # a REIT's free cash flow isn't measured
        block.append({"check": "dividend_uncovered", "why": f"dividends above free cash flow in {uncovered} of 5 years"})
    m, e = (c.get("beneish") or {}).get("m_score"), c.get("earnings_signals") or {}
    signals = [k for k in ("receivables_faster", "inventory_faster", "cash_below_profit_widening") if e.get(k)]
    if kind not in FINANCIAL and m is not None and m > -1.78:
        widen.append({"check": "beneish", "why": f"M-score {m:.2f} above -1.78"})
    if kind not in FINANCIAL and len(signals) >= 2:
        widen.append({"check": "earnings_signals", "why": ", ".join(signals)})
    return {"block": block, "widen": widen}


def regulated_cash(f: dict) -> list[float] | None:
    """A rate-regulated company's own cash per year over the last 5 (value.rate_regulated): operating cash flow less
    depreciation, with dividends paid in each year; None otherwise or with a figure missing (NextEra's capex isn't in
    SEC's standard data, its depreciation is: capex isn't needed here)."""
    five = (f.get("history") or [])[-5:]
    if len(five) < 5 or not value.rate_regulated(f) or \
            not all(x.get("ocf") is not None and x.get("da") is not None and x.get("div_paid") for x in five):
        return None
    return [x["ocf"] - x["da"] for x in five]


def fcfe(f: dict) -> tuple[float, float] | None:
    """Free cash flow to equity and the dividends paid across the last 5 fiscal years: free cash flow plus the debt
    raised over them, when the debt is reported at both ends (Damodaran, Investment Valuation ch. 14: FCFE = net income
    - net capital spending - the change in working capital + new debt - repayments). None when either isn't reported (a
    REIT's property purchases aren't capex). A rate-regulated company's (value.rate_regulated, stage 49c): the
    operating cash flow less depreciation, no debt added: its rate base's growth earns its cost (Hope, Bluefield, as
    its DCF's sales to capital), so the capex beyond depreciation, with the debt and the new shares that fund it at the
    regulated structure, adds no value and is no cash lost (Damodaran: capex equals depreciation where nothing grows).
    Dominion's FCFE with its debt was -12.0bn over 2021-25, the rest funded by new shares and asset sales; its
    operating cash flow less depreciation 12.8bn against 11.0bn of dividends. A year that reports no dividend counts
    (stage 51): read as not reported, Constellation's 2021, before its spin-off, left its five years unmeasured and the
    company on the dividend model, at 3 times its earnings for paying 13% of them."""
    h = f["history"][-6:]
    own = regulated_cash(f)
    if own is not None:
        return sum(own), sum(abs(x["div_paid"]) for x in h[-5:])
    five = [x for x in h[-5:] if x.get("fcf") is not None and x.get("div_paid") is not None]  # a year of none is reported
    if len(five) < 5:
        return None
    total = sum(x["fcf"] for x in five)
    if len(h) == 6 and h[0].get("debt") is not None and h[-1].get("debt") is not None:
        total += h[-1]["debt"] - h[0]["debt"]
    return total, sum(abs(x["div_paid"]) for x in five)


def cover(f: dict) -> float | None:
    """FCFE over the dividends paid across the last 5 fiscal years: the share of the dividend the cash left to the
    holders pays (stage 49c; until then free cash flow before borrowing). Damodaran values Con Ed on its dividends
    because they were 92% of its FCFE (Investment Valuation ch. 13): a utility funds its new capital partly with debt at
    its regulated structure, so free cash flow before that debt counted the capital as cash lost (Southern: -45%,
    its dividend model 0; with the debt raised, 95%). None when either isn't reported."""
    x = fcfe(f)
    return x[0] / x[1] if x and x[1] > 0 else None


def fcfe_payout(f: dict) -> float | None:
    """Dividends paid over FCFE across the last 5 fiscal years (fcfe); infinity when the FCFE isn't positive."""
    x = fcfe(f)
    if x is None or not x[1] > 0:
        return None
    return x[1] / x[0] if x[0] > 0 else math.inf


def main_order(f: dict, kind: str) -> tuple[list[str], float | None]:
    """The type's methods, main first (value.METHODS), and for the income type the dividends' share of FCFE when it
    moves the main method: Damodaran's rule of thumb, "if dividends are less than 80% of FCFE or dividends are greater
    than 110% of FCFE over a 5-year period, use the FCFE model" (valuation lectures, "Given cash flows to equity,
    should I discount dividends or FCFE?"). Under 80%, the dividend model "understates the value because dividends are
    less than FCFE" (his S&P 500 example), the cash kept being the holders' too: the DCF stands in for the FCFE model,
    the same free cash flow with the cash kept at book in the bridge (五粮液 paid 60% of its FCFE over 2021-25 and holds
    ¥28.8 a share of net cash the dividend model never pays out). Over 110%, the dividend model pays only the dividend
    the FCFE covers (cover), which is the FCFE: it is the FCFE model, valued on the equity at the cost of equity as he
    values a regulated utility (Con Ed, Investment Valuation ch. 13), so it stays main (stage 49c; until then the DCF,
    whose equity is the operations less the debt: PSEG's at 0.26 of its price). An FCFE that isn't positive pays
    nothing: the DCF. A rate-regulated company (regulated_cash) stays on its dividend model whatever the share: what it
    doesn't pay goes into its rate base at its cost, not into cash kept, so there is no cash the dividend model misses
    (NextEra paid under 80% of its operating cash flow less depreciation; its DCF, valuing the operations at our cost
    of capital against its debt, read 8.16 against 85.39)."""
    order, ratio = value.METHODS[kind], fcfe_payout(f) if kind == "income" else None
    if ratio is None or value.DDM_LOW <= ratio < math.inf or (ratio < value.DDM_LOW and regulated_cash(f) is not None):
        return order, None
    return ["dcf"] + [m for m in order if m != "dcf"], ratio


LAG = 0.20  # a divergence this large is said on page 1 (as wide as the low level's discount)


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


NOT_RESULTS = re.compile(r"说明会|說明會|董事會|董事会|会议|會議|利润分配|利潤分配|股息|派息|年報|中期報告|延期披露|推迟披露|无法按期|未能按期|延遲|押後|"
                         r"业绩承诺|业绩补偿")
# An 'earnings' filing that isn't new results: a results meeting's notice, a board meeting's date, a dividend (events.py's
# earnings patterns are broad), what the seller of a business acquired promised or pays back (业绩承诺, 业绩补偿), and HK's
# annual and interim report documents, which follow the period's results announcement (腾讯's 2025 年報 of 04-09 after its
# 業績公佈 of 03-18; an HK quarterly report, 比亚迪's 季度報告, is the release itself)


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


LOSS_KINDS = ("loss_making", "pre_revenue")


def base(kind: str, price: float, val: dict, cons: dict, dividend: float) -> dict:
    """The 12-month target, a conditional base case (stage 49 (b)): next year's driver at today's multiple, the dividend in
    the expected return. The multiple stays at today's: on our panel prices closed no measurable share of the gap to a
    value that reads no price within a year (backtest/converge.py; BACKTEST.md section 49), so the intrinsic value's gap
    is the long-run case, not part of the year's target. By type:
    - profitable operating companies: today's forward P/E held, on the consensus's next 12 months a year on (stage
      49c's second amendment: no trailing figure, so nothing on another basis and no depressed year: Merck's FY2026
      consensus carries an acquired-research charge, and today's P/E on it, held on FY2027, read +220%; CN's trailing
      year carries last year's fourth-quarter write-downs the forecasts leave out). Where the consensus doesn't reach a
      year past the next 12 months (Hong Kong's Yahoo: two years), the trailing P/E on the next 12 months, the trailing
      EPS on the consensus's own basis or, without one, the consensus's own step from this fiscal year to the next
      (forecasts.consensus_years); neither, no base case;
    - banks and insurers: book value a year on (the trailing ROE on the part not paid out; until stage 49 the payout
      ratio was taken off the ROE, a fault: Ping An's book fell 40% a year) at today's P/B;
    - loss-makers: the next 12 months' consensus revenue at today's EV/sales;
    - no such driver (an asset holder valued on its assets): no target."""
    ttm, shares, rate = val["ttm"], val["shares"], val.get("fx_quote_to_report") or 1.0
    ni, revenue = ttm.get("ni"), ttm.get("revenue")
    d, target = {"driver": None}, None
    if kind in FINANCIAL and (val.get("book_common") or 0) > 0 and ni is not None:
        roe = ni / val["book_common"]
        payout = min(val["div_yield"] * val["market_cap_report"] / ni, 1.0) if ni > 0 and val.get("div_yield") else 0.0
        d = {"driver": "book", "growth": roe * (1 - payout), "roe": roe, "payout": payout, "now": val.get("pb")}
        target = price * (1 + d["growth"])
    elif kind not in LOSS_KINDS and (ni or 0) > 0 and (cons.get("ntm_eps") or 0) > 0:
        ntm, ahead, eps = cons["ntm_eps"], cons.get("ntm12_eps"), cons.get("eps0")
        if (ahead or 0) > 0:
            d = {"driver": "earnings", "step": "forward", "growth": ahead / ntm - 1, "now": price * rate / ntm,
                 "forward_now": val.get("pe_fwd")}
        elif (eps or 0) > 0:  # today's P/E on the growth's own basis (Amazon's ex its stakes' gains)
            pe = val.get("pe_ttm") and val["pe_ttm"] * (ni / shares) / eps
            step = "fiscal" if cons.get("eps0_basis", "").startswith("the consensus's own") else "trailing"
            d = {"driver": "earnings", "step": step, "growth": ntm / eps - 1, "now": pe, "forward_now": val.get("pe_fwd")}
        else:  # on the consensus's own basis or not at all: no base case
            return d | {"target": None, "dividend_yield": dividend / price}
        target = price * (1 + d["growth"])
    elif (revenue or 0) > 0 and (cons.get("ntm_revenue") or 0) > 0 and val.get("ev") and val["ev"] > 0:
        d = {"driver": "sales", "growth": cons["ntm_revenue"] / revenue - 1, "now": val["ev"] / revenue}
        target = price + val["ev"] * d["growth"] / (shares * rate)
    return d | {"target": None if target is None else max(target, 0.0), "dividend_yield": dividend / price}


def verdict(market: str, score_pct: float | None, price: float, worth: float, bear: float, bull: float, centre: float,
            widen: int, b: dict, dividend: float, cuts: dict) -> dict:
    """The rating from a company's own figures and its market's (one function for a research report, rating.build, and
    the members' table the lists read, market.rated): the estimate, from its score's place and its value against its
    group's `centre` over the price (`gap`), set against the market's members (`cuts`). Beside it, moving nothing: the
    value's level (`widen` steps up) and the base case's return over the year, the dividend in."""
    fair, target = worth / centre, b["target"]  # a stock priced like its market comes out at its price
    est = estimate(market, score_pct, share_below(fair / price, cuts["gaps"]) if len(cuts["gaps"]) else None)
    rating, place = band(est["total"], cuts)
    expected = (target - price + dividend) / price if target is not None else None
    return {"rating": rating, "estimate": est, "place": place, "gap": fair / price, "members": len(cuts["estimates"]),
            "uncertainty": uncertainty(worth, bear, bull, widen), "fair_relative": fair,
            "price_to_fair": price / fair if fair > 0 else math.inf, "expected_return": expected}


def base_line(b: dict) -> str:
    """The base case on one line, for the log and `research --value`."""
    pct = lambda x: "-" if x is None else f"{x:+.0%}"
    x = lambda v: "-" if v is None else f"{v:.1f}x"
    step = {"forward": "next-12-month EPS a year on vs now", "fiscal": "next fiscal year's EPS vs this one's (consensus)"}.get(
        b.get("step"), "next-12-month EPS vs trailing")
    what = {"earnings": f"{step} {pct(b.get('growth'))} at P/E {x(b.get('now'))} (forward {x(b.get('forward_now'))})",
            "book": f"book {pct(b.get('growth'))} (ROE {pct(b.get('roe'))}, payout {pct(b.get('payout'))} of it) at P/B {x(b.get('now'))}",
            "sales": f"next-12-month revenue vs trailing {pct(b.get('growth'))} at EV/sales {x(b.get('now'))}",
            None: "no driver to carry forward"}[b.get("driver")]
    return f"base case {'-' if b['target'] is None else f'{b['target']:.2f}'}: {what}; dividend {b['dividend_yield']:.1%}; today's multiple"


def late(f: dict, filings: list[dict], today: date) -> dict | None:
    """A periodic report announced as late and not filed yet (stage 46), read from a filing's type or title
    (events.is_late), never its text: the notice's date and title. Filed since: a periodic report dated on or after the
    notice (events.is_report), or the fact sheet's own statements filed on or after it. Until then the figures are the
    last period's and the company can't be read on its latest results: off the lists, confidence 低 (stage 51).
    The evidence: companies that file a notice of late filing (Form 12b-25) are weaker. Bartov and Konchitchki (2017,
    Accounting Horizons 31(4): 2,115 first-time late filers; read at its abstract and introduction) find returns of
    -2.93% around NT 10-Q notices and -1.96% around NT 10-K notices, a larger fall for firms that then miss the grace
    period, weak operating performance, and abnormal returns that keep drifting down after the filing: the delay signals
    poor performance not fully in the price at the announcement. 86% of their notices say the report will come inside
    the grace period (5 days for a 10-Q, 15 for a 10-K), which is why the rule is no more than 'off the lists, low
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


def tail(f: dict, sections: dict | None, fair: float, rate, rating: str) -> list[dict]:
    """The discrete risks that apply, each with its value if it happens and the yearly chance at which the rating
    would fall a step (`fair`: the value against its market; `rate`: the rating at another such value, its place in
    the ranking moving with it; none: it doesn't fall even if the risk happens)."""
    if not exposed(f):
        return []
    out, hk = [], [o for o in f.get("other_listings") or [] if o["market"] == "hk"]
    if (sections or {}).get("vie"):
        out.append({"risk": "vie", "value": 0.0})
    if f["market"] == "us":
        out.append({"risk": "delisting", "value": None if hk else 0.0, "line": hk[0]["code"] if hk else None})
    step = {"买入": 0, "持有": 1, "卖出": 2}
    falls = lambda p: step[rate((1 - p) * fair + p * x["value"])] > step[rating]
    for x in out:
        x["breakeven"] = None
        if x["value"] is not None and rating in ("买入", "持有") and fair > x["value"] and falls(1.0):
            lo, hi = 0.0, 1.0  # the chance at which it first falls a step
            for _ in range(30):
                lo, hi = (lo, (lo + hi) / 2) if falls((lo + hi) / 2) else ((lo + hi) / 2, hi)
            x["breakeven"] = hi
    return out
