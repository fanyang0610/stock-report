"""Research stage 10, part 2 (stage 15's rating): each method's value and 12-month target, the main method's fair value,
bear / base / bull, the rating (judge.py), what today's price assumes (reverse DCF, with base rates, and the return it
implies), the sensitivity grid and the comparison with the street; saved as data/research/<market>/<code>/valuation.json
(`research CODE --value`).
- Fair value a year from now: the type's main method (value.METHODS, the first that runs), an absolute method's value
  today rolled forward 12 months at the cost of equity less the dividend yield; the other methods are cross-checks
  (its own history's multiple on the next 12 months' consensus: a normal trailing multiple a year from now; the closest
  companies' multiple, worth today on one basis and rolled forward the same way: stage 40, relative.py).
- Rates (stage 39): value.inputs's, from published figures, never solved from prices. Each value is shown as it is (the
  absolute view) and against the market's own value over price (market.py: every member valued by these rules). The
  rating reads the second: a fair value over that ratio (against), so a stock priced like its market comes out at its
  price. The multiples are prices already, so they aren't moved. So is the regression on the accounts (relative.py),
  shown beside them without a part in the main method, the range, the votes or the rating (combining them: stage 41).
- The 12-month target: the price a year on if it earns its cost of equity and closes a third of its (log) gap to the
  fair value, as the gap closes over about three years (CONVERGE); bear and bull the same way.
- Bear and bull (judge.scenarios): the first forecast year's analysts' low and high (Yahoo; CN: the brokers' reports)
  and the moat off and on; with a DCF, the comparable paths' quartiles (growth and the long-run margin together, stage
  38: one rule for every type); else the margin's or ROE's, the book's growth's and a stand-in multiple's quartiles.
- 不评级 / 评级暂停: pre-revenue; a non-standard audit opinion or a hard red flag of the results review (investigation,
  going concern: no target); a pending takeover suspends the rating."""

import logging
from datetime import date

import numpy as np

from stockreport import review
from stockreport.signals import MIN_ANALYSTS
from stockreport.fetch import yahoo
from stockreport.research import comparables, dcf, fade, folder, forecasts, growth, judge, load, peers, relative, save, sheet, stamp, texts, value
from stockreport.research import market as markets
from stockreport.research.checks import FINANCIAL, cagr

log = logging.getLogger(__name__)
ABSOLUTE = {"dcf", "dcf_normal", "excess_return", "pb_roe", "ddm"}  # the methods that read a discount rate
CONVERGE = 3  # years for the price to reach fair value: Morningstar's "generally within three years" (Equity Research
# Methodology, 2020); value-to-price predicts abnormal returns for up to three years (Ali, Hwang and Trombley 2003)
TABLE_CURRENCY = {"cn": "CNY", "us": "USD", "hk": "CNY"}  # Eastmoney's HK amounts are CNY (stage 9)
NAMES = {"dcf": "DCF (FCFF, 10 years)", "dcf_normal": "DCF, normalized on capital", "pe_own": "P/E against own history",
         "pe_peers": "P/E of the closest companies", "pe_normal": "own P/E on normalized EPS", "pb_own": "P/B against own history",
         "pb_roe": "excess-return model on average ROE", "evs_peers": "EV/Sales of the closest companies",
         "ddm": "dividend discount (two-stage)", "yield_own": "yield against own 5-year average",
         "excess_return": "excess-return model on book equity"}


def methods(f: dict, k: dict, kind: str, cons: dict, today: date, eps_factor: float = 1.0, shift: int = 0,
            only: set | None = None) -> dict:
    """Each method of the type's playbook (or `only` these): {name: {value (today), target (12 months), ...}} per
    share, quote currency."""
    v, t, own, w = f["valuation"], f["valuation"]["ttm"], f["valuation"]["own_history"], value.applies(k, kind) & (only or set(value.METHODS[kind]))
    shares, fx, coe, g = k["shares"], k["fx"], k["cost_equity"], k["g"]
    dps = value.next_dividend(f, k, cons) * eps_factor
    roll = 1 + coe - dps / v["price"]
    eps = [e * eps_factor for e in cons["eps"]]
    eps_ntm = (cons["ntm_eps"] or (t["ni"] or 0) / shares) * eps_factor
    book, payout, out = v["book_common"], value.payout_5y(f) or f["checks"]["income"].get("payout") or 0.0, {}
    fwd_book = book + eps_ntm * shares * (1 - payout) if book else None
    per = lambda total: max(total, 0.0) / shares / fx
    window = "median" if kind == "cyclical" else "median_5y"  # a full cycle for a cyclical; else brokers' latest 5 years
    q = k.get("quantile")  # a scenario: the multiples' quartile in place of their median (stage 18)
    pick = lambda key, at: own[key].get(at.replace("median", f"q{round(q * 100)}") if q else at)
    multiple = lambda key: pick(key, window) or pick(key, "median")
    near = lambda kind: relative.multiple(f, k, cons, kind, today, q or 0.5)
    case = lambda m: value.moat_case(m, k.get("moat_case"))  # a scenario: the moat off or on
    quartiles = lambda h: (h.quantile(0.75) - h.quantile(0.25)) / 2  # half the interquartile range: a quartile's move
    if {"dcf", "dcf_normal"} & set(w):
        roic = case(value.moat(value.line_rows(f, k, "roic", 10).dropna(), k["wacc"], k["stable_wacc"], k["excess_keep"]))
        g_dcf = dcf.tested_growth(lambda x: dcf.terminal(1.0, x, k["stable_wacc"], roic["ronic"]), k["g"])
        m, peers_q = value.line_rows(f, k, "ebit_margin", 10).dropna(), k.get("mature_quartiles")
        def part(as_kind: str, share: float, c: dict | None) -> dict:
            path = value.paths(f, k, as_kind, cons | {"eps": eps}, g_dcf, c)
            own = quartiles(m) if len(m) >= 3 else 0.0  # the long-run margin's quartile move: its own 10 years', or the
            theirs = (peers_q[1] - peers_q[0]) / 2 if peers_q else own  # mature peers' for the part it takes from them (a
            step = min((1 - path["young"]) * own + path["young"] * theirs, abs(path["target_margin"]))  # young firm's losses say how
            # it got here, not where it settles: Damodaran)
            if shift and step:  # a scenario: the long-run margin at its source's 25th / 75th percentile
                path["margin"] = [x + step * shift * min(i + 1, value.CONVERGENCE) / value.CONVERGENCE for i, x in enumerate(path["margin"])]
            s2c, source = (path["sales_to_capital"], "normal: new capital earns the cycle's average return") \
                if path.get("sales_to_capital") else value.sales_to_capital(f, k, path["young"])
            return {"share": share, "path": path, "s2c": s2c, "s2c_source": source, "step": float(step), "group": c}
        cs, turning = k.get("comparables") or {}, (k.get("cycle_share") or 0.0) if kind == "cyclical" else 0.0
        parts = [part(kind, 1 - turning, cs.get("main"))] + ([part("ordinary", turning, cs.get("growing"))] if turning else [])
        path, s2c, s2c_source = parts[0]["path"], parts[0]["s2c"], parts[0]["s2c_source"]
        runs = [value.dcf_value(f, k, p["path"], p["s2c"], roic["ronic"], g_term=g_dcf) for p in parts]
        x, res = sum(p["share"] * max(v, 0.0) for p, (v, _) in zip(parts, runs)), runs[0][1]
        over = comparables.spread(f, k, parts, roic["ronic"], g_dcf) if all(p["group"] for p in parts) else None  # the mean
        worth = over["mean"] if over else x  # over the comparable companies' revenue paths, else the one path
        out["dcf_normal" if kind == "cyclical" else "dcf"] = {
            "value": worth, "target": worth * roll, "one_path": x, "paths": over, "parts": parts, "path": path,
            "sales_to_capital": s2c, "s2c_source": s2c_source,
            **year10_return(f, k, res),
            "moat": roic, "g": g_dcf, "terminal_multiple": dcf.terminal(1.0, g_dcf, k["stable_wacc"], roic["ronic"]),
            "years": {key: res[key] for key in ("revenue", "ebit", "nopat", "reinvestment", "fcff")},
            "pv_terminal_share": res["pv_terminal"] / res["operating"] if res["operating"] > 0 else None}
    if "pe_own" in w and multiple("pe") and eps_ntm > 0:
        out["pe_own"] = {"multiple": multiple("pe"), "target": multiple("pe") * eps_ntm / fx}
    if "pe_peers" in w and eps_ntm > 0 and (x := near("pe")):  # worth today, on one basis (stage 40), then a year on
        worth = x["multiple"] * (eps_ntm if x["forward"] else (t["ni"] or 0) / shares * eps_factor) / fx
        if worth > 0:
            out["pe_peers"] = x | {"value": worth, "target": worth * roll}
    if "pb_own" in w and multiple("pb") and fwd_book:
        out["pb_own"] = {"multiple": multiple("pb"), "target": multiple("pb") * fwd_book / shares / fx}
    if "evs_peers" in w and (x := near("evs")):
        rev = cons["ntm_revenue"] if x["forward"] else (value.one_off(f) or {}).get("revenue") or t["revenue"]
        worth = per(x["multiple"] * rev * eps_factor - k["debt"] - k["minority"] - k["pref"] + k["cash"])
        out["evs_peers"] = x | {"value": worth, "target": worth * roll}
    income = f["checks"]["income"]
    if "yield_own" in w and income.get("yield_avg_5y") and dps:
        out["yield_own"] = {"yield": income["yield_avg_5y"], "dividend": dps, "target": dps / income["yield_avg_5y"]}
    if "ddm" in w and dps:
        g1 = cagr(eps[-1], eps[0], len(eps) - 1) if len(eps) > 1 else income.get("dps_cagr_5y")
        g1 = g1 if g1 is not None else 0.0
        gt = min(dcf.tested_growth(lambda x: 1 / (coe - x), g), max(g1, 0.0))  # a fixed payout: r - g >= 5 points
        cover = None if kind == "reit" else judge.cover(f)  # income-investment: the dividend free cash flow pays
        paid = dps * min(max(cover, 0.0), 1.0) if cover is not None else dps
        x = dcf.ddm(paid * fx / (1 + g1), g1, 5, coe, gt) / fx  # next year's dividend, then growing at g1 to year 5
        out["ddm"] = {"value": x, "target": x * roll, "dividend": paid, "dividend_consensus": dps, "fcf_cover": cover,
                      "growth_5y": g1, "growth_stable": gt}
    roe_hist = value.history(f, "roe", 10)
    def book_growth(g_end: float) -> list[float]:
        """The book's growth: its economy's growth ahead (growth.books) to year 5, then in equal steps to stable growth
        by year 10; the profit it doesn't need is paid out."""
        b0 = k.get("base_growth") if k.get("base_growth") is not None else g_end
        return [b0] * value.CONVERGENCE + [b0 + (g_end - b0) * j / (dcf.YEARS - value.CONVERGENCE)
                                            for j in range(1, dcf.YEARS - value.CONVERGENCE + 1)]
    def on_book(roes: list[float], moat: dict, d: float, n: int) -> dict:
        """Book equity plus its excess returns: the ROE path to year 10, then the book in place at the year-10 ROE and
        new capital at the graded moat's return, then the cost. The bear / bull case moves the long-run ROE by d, from
        the last of the n given years (none: every year)."""
        roes = [r + d * min(max(i + 1 - n, 0) / (dcf.YEARS - n), 1.0) if n else r + d for i, r in enumerate(roes)]
        fade_ = [r + d for r in moat["ronic"]]
        g_er = dcf.tested_growth(lambda x: dcf.terminal(1.0, x, k["stable_cost"], fade_), g)
        growth = book_growth(g_er)
        res = dcf.excess_return(book, roes, growth, dcf.steps(coe, k["stable_cost"]), fade_, k["stable_cost"], g_er)
        x = per(res["value"])
        return {"value": x, "target": x * roll, "roe": roes, "roe_term": roes[-1], "fade": fade_, "moat": moat, "g": g_er,
                "growth": growth, "payout": [y["payout"] for y in res["years"]],
                "pv_terminal_share": res["pv_terminal"] / res["value"] if res["value"] else None}
    spread = lambda base: min(quartiles(roe_hist), abs(base)) * shift if shift and len(roe_hist) >= 3 else 0.0
    if "excess_return" in w and book and eps:
        moat = case(value.moat(roe_hist, coe, k["stable_cost"], k["excess_keep"]))  # graded, as the DCF's return on capital
        roes, b = [], book
        for e, gb in zip(eps, book_growth(g)):
            roes.append(e * shares / b)
            b *= 1 + gb
        n, own = len(roes), value.history(f, "roe", 8)  # then toward its own 8-year median at the market's measured
        target = float(own.median()) if len(own) >= value.MOAT_YEARS else roes[-1]  # keep, as a margin past its
        keep = k["margin_keep"]["above" if roes[-1] > target else "below"]  # group's measured years (value.paths)
        roes += [target + (roes[-1] - target) * keep ** (i - n) for i in range(n + 1, dcf.YEARS + 1)]
        out["excess_return"] = on_book(roes, moat, spread(target), n)
    if "pb_roe" in w and book:  # the same model on the cycle's average ROE in place of the consensus (stage 15: it
        # capitalized the average for ever before; stage 20: the average is kept, as the DCF keeps a normal year's)
        hist = value.history(f, "roe", 10 if kind == "cyclical" else 8)
        if len(hist):
            roe, moat = float(hist.mean()), case(value.moat(hist, coe, k["stable_cost"], k["excess_keep"]))
            x = on_book([roe] * dcf.YEARS, moat, spread(roe), 0)  # the cycle's average, as a normal year's return
            extra = excess(eps, roe * book / shares, coe, 1)  # the consensus years' earnings above (below) the average
            x["value"] = max(x["value"] + extra / fx, 0.0)
            out["pb_roe"] = x | {"roe_avg": roe, "excess_earnings": extra / fx, "target": x["value"] * roll}
    if "pe_normal" in w and multiple("pe"):
        nm = value.history(f, "net_margin", 10).mean()
        year = value.normal(f, k)  # the normal year's revenue (stage 18; the trailing revenue carries the cycle)
        if not np.isnan(nm) and nm > 0:
            e = (year["revenue"] if year else t["revenue"]) * nm / shares * eps_factor
            extra = excess(eps, e, coe, 0)
            out["pe_normal"] = {"multiple": multiple("pe"), "eps": e, "net_margin": nm, "excess_earnings": extra / fx,
                                "target": max(multiple("pe") * e + extra, 0.0) / fx}
    return out


def excess(eps: list[float], normal: float, cost: float, start: int) -> float:
    """The consensus years' earnings per share above (or below) normal, discounted from `start` years: residual
    income that accrues to holders, so a normalized value of a cyclical at a peak (a trough) adds (subtracts) it."""
    return sum((e - normal) / (1 + cost) ** (i + start) for i, e in enumerate(eps))


def converge(fair: float, carry: float) -> float:
    """The price a year from now: `carry` (today's price earning its cost of equity, less the dividend) closing a third
    of its log gap to the fair value a year from now, as the gap closes over CONVERGE years. Fair values are never
    negative (each method's floor is 0), and a bear value of 0 stays 0, the limit of the log gap."""
    return carry * (fair / carry) ** (1 / CONVERGE) if fair > 0 and carry > 0 else fair


def against(found: dict, ratio: float) -> dict:
    """Each discounted method's 12-month value over the market's own value over price, beside the value as it is
    (`absolute`): what the stock would be worth if its whole market sold at the value these rules give it. The
    multiples (a peer's, its own history's) are market prices already."""
    return {m: x | ({"absolute": x["target"], "target": x["target"] / ratio} if m in ABSOLUTE else {}) for m, x in found.items()}


def regression(f: dict, today: date, roll: float) -> dict:
    """What the market pays for accounts like its own (relative.implied), today and a year on. Shown beside the methods
    and left out of the main method, the range, the cross-checks' votes and the rating: combining them is stage 41's. A
    market price, so never over the market's ratio. It is display only: if it can't be worked out, the report goes out
    without it and says so."""
    try:
        x = relative.implied(f, today)
    except Exception as e:
        log.warning("%s: the regression on accounts failed: %s: %s", f.get("code"), type(e).__name__, e)
        return {"reason": "failed"}
    return x | {f"{key}_12m": x[key] * roll for key in ("value", "low", "high") if x.get(key) is not None}


def flags(f: dict) -> tuple[str | None, str | None]:
    """(status, reason) when no rating can be given: 不评级 or 评级暂停."""
    if (f.get("quote") or {}).get("problem"):  # a price that conflicts or is old (facts' price_choice)
        return "不评级", f["quote"]["problem"]
    if f.get("unavailable"):  # an input of the value only Yahoo gives, missing or too old (stage 33)
        return "不评级", f"缺少估值所需的{'、'.join(f['unavailable'])}：不给目标价和评级"
    op = f.get("audit_opinion")
    if op and "标准无保留" not in op and "unqualified" not in op.lower():
        return "不评级", f"audit opinion: {op}"
    hard = {kind for kind, spec in review.KINDS.items() if spec[1]}
    for x in (review.cached(f["market"], f["code"]) or {}).get("findings") or []:
        if x.get("hard") and x.get("kind") == "takeover":
            return "评级暂停", f"pending takeover: {x.get('quote')}"
        if x.get("hard") and x.get("kind") in hard:
            return "不评级", f"{x.get('words')}: {x.get('quote')}"
    return None, None


def reverse(f: dict, k: dict, kind: str, cons: dict, found: dict, price: float | None = None, margin: bool | None = None) -> dict:
    """What today's price (or another absolute value per share today: the street's target brought back, build) assumes:
    the revenue growth in years 1-5 (then fading as in the base case) at which the DCF equals it, and the cost of
    capital; a loss-maker's long-run margin (with `margin`, any DCF's); for financials the ROE it implies at our cost of
    equity, and the cost of equity it implies at the next year's ROE; for dividend payers the 5-year dividend growth."""
    v, out = f["valuation"], {}
    price, margin = price or v["price"], kind == "loss_making" if margin is None else margin
    d = found.get("dcf") or found.get("dcf_normal")
    if d:
        ronic, g = d["moat"]["ronic"], d["g"]
        def at(g5):
            path = d["path"] | {"growth": dcf.steps(g5, g)}
            return value.dcf_value(f, k, path, d["sales_to_capital"], ronic, g_term=g)[0]
        if at(-0.3) <= at(1.0):
            out["implied_growth_5y"] = dcf.solve(at, price, -0.3, 1.0)
        else:  # growth destroys value when the return on new capital is below its cost
            out["implied_growth_5y"] = dcf.solve(lambda g5: -at(g5), -price, -0.3, 1.0)
            out["note"] = "the return on new capital is below its cost: faster growth lowers the value"
        at_cost = lambda c: value.dcf_value(f, k, d["path"], d["sales_to_capital"], ronic, c, g)[0]
        shift = dcf.solve(lambda c: -at_cost(c), -price, -0.045, 0.25)  # the cost of capital the price implies
        out["implied_wacc"] = None if shift is None else k["wacc"] + shift
        if margin:  # the long-run margin the price assumes, the base case's growth
            def margin_at(m):
                p = d["path"]
                return value.dcf_value(f, k, p | {"margin": [x + (m - p["target_margin"]) * min(i + 1, value.CONVERGENCE)
                                                             / value.CONVERGENCE for i, x in enumerate(p["margin"])]},
                                       d["sales_to_capital"], ronic, g_term=g)[0]
            out["implied_margin"] = dcf.solve(margin_at, price, -0.5, 0.9)
    if kind in FINANCIAL and v["pb"]:
        roe = cons["eps"][0] * k["shares"] / v["book_common"] if cons["eps"] else f["summary"].get("roe_latest")
        pb = v["pb"] * price / v["price"]
        g = (found.get("excess_return") or found.get("pb_roe") or {}).get("g", k["g"])  # the method's stable growth
        if roe:
            out["implied_roe"] = g + pb * (k["cost_equity"] - g)
            out["implied_cost_equity"] = dcf.implied_cost_equity(roe, pb, g)
            out["roe_next"] = roe
    if found.get("ddm"):
        gt, d1 = found["ddm"]["growth_stable"], found["ddm"]["dividend"] * k["fx"]
        out["implied_dividend_growth_5y"] = dcf.solve(lambda g1: dcf.ddm(d1 / (1 + g1), g1, 5, k["cost_equity"], gt) / k["fx"],
                                                      price, -0.5, 1.0)
    return out


def sensitivity(f: dict, k: dict, found: dict) -> dict:
    """The absolute method's value per share across the cost of capital (-1, 0, +1 point) and its stable growth (-0.5,
    0, +0.5 point)."""
    costs, around = [-0.01, 0.0, 0.01], lambda g: [g - 0.005, g, g + 0.005]
    d = found.get("dcf") or found.get("dcf_normal")
    if d:
        fn = lambda c, g: value.dcf_value(f, k, d["path"], d["sales_to_capital"], d["moat"]["ronic"], c, g)[0]
        if d.get("paths"):  # the grid around the fair value: the mean over the same paths
            fn = lambda c, g: comparables.spread(f, k, d["parts"], d["moat"]["ronic"], g, c)["mean"]
        return {"method": "dcf", "cost_shift": costs, "growth": around(d["g"]), "values": dcf.grid(fn, costs, around(d["g"]))}
    if found.get("ddm"):
        x = found["ddm"]
        growths = around(x["growth_stable"])
        d0 = x["dividend"] * k["fx"] / (1 + x["growth_5y"])
        fn = lambda c, g: dcf.ddm(d0, x["growth_5y"], 5, k["cost_equity"] + c, g) / k["fx"]
        return {"method": "ddm", "cost_shift": costs, "growth": growths, "values": dcf.grid(fn, costs, growths)}
    return {}


def main_of(found: dict, order: list[str]) -> str | None:
    """The type's first method with a value: a DCF worth 0 on every path (a negative equity value counts as 0: limited
    liability) can't give a fair value, so the next method stands in (the report names the one skipped). Since stage 38
    every type has paths, so a few good outcomes keep a near-zero DCF as the main method (entry 41)."""
    return next((m for m in order if ((found.get(m) or {}).get("target") or 0) > 0), None)


def at_cost(k: dict, r: float) -> dict:
    """The rates at an equity return r (a beta of 1, as the rating's): the stable cost too, the WACC on the same debt in
    every year."""
    kd = k["cost_debt"]
    wacc = r if k["wacc"] == k["cost_equity"] or kd is None else \
        dcf.wacc(1 - k["debt_weight"], k["debt_weight"], r, kd, k["tax_marginal"])
    wacc = None if k["wacc"] is None else wacc
    return k | {"cost_equity": r, "stable_cost": r, "wacc": wacc, "stable_wacc": wacc}


def implied(f: dict, k: dict, kind: str, cons: dict, today: date, main: str) -> float | None:
    """The return today's price implies under the main method: the equity return at which its value today equals the
    price, every rule that reads the cost (the moat's hurdle, the tested growth, the WACC) at that return. None when the price is above the value even at 1%, or when a
    multiple stands in as the main method (it reads no rate)."""
    if main not in ABSOLUTE:
        return None
    worth = lambda r: (methods(f, at_cost(k, r), kind, cons, today, only={main}).get(main) or {}).get("value") or 0.0
    r = dcf.solve(lambda x: -worth(x), -f["valuation"]["price"], 0.01, 0.40, tol=1e-5)
    return r


def typed(f: dict) -> tuple[str, str]:
    """The type (value.kind_of) on the fact sheet's figures and its market's norm, the last 5-year window's median
    growth (fade.base_rates), and why."""
    market, t = f["market"], f["valuation"]["ttm"]
    rev = forecasts.convert(yahoo.load_fx(), t["revenue"], f["valuation"]["report_currency"], TABLE_CURRENCY[market]) if t["revenue"] else None
    rates = fade.base_rates(market, rev, {}) if rev else {}
    return value.kind_of(f, {"ebit": sheet.ebit(market, t)}, rates.get("recent_median"))


def years(f: dict) -> int:
    """The fact sheet's history in years: its latest unbroken run of fiscal years with revenue (a row a year after the
    last, from the latest back), so a gap (中国移动's A line: 2010-11, then 2018-25) or a year whose revenue reads 0 (百济神州
    A's 2025, 中国石油 H's 2017) doesn't count as history the type's tests can read."""
    n, last = 0, None
    for x in reversed(f["history"]):
        y = int(x["period"][:4])
        if not (x.get("revenue") or 0) > 0 or (last is not None and y != last - 1):
            break
        n, last = n + 1, y
    return n


def other_lines(f: dict, today: date):
    """An A+H issuer's other line(s) and their fact sheets (built today if needed; one that can't be is skipped)."""
    from stockreport.research import facts as fact_sheet
    if f["market"] not in ("cn", "hk"):
        return
    for o in f.get("other_listings") or []:
        if o["market"] not in ("cn", "hk"):
            continue
        try:
            path = folder(o["market"], fact_sheet.normal(o["market"], o["code"])) / "facts.json"
            yield o, load(path) if path.exists() and load(path)["built"][:10] == today.isoformat() else \
                fact_sheet.build(o["market"], o["code"], today)
        except Exception as e:
            log.warning("%s: its %s line %s couldn't be read: %s", f["code"], o["market"].upper(), o["code"], e)


def shared_peers(f: dict, today: date) -> dict:
    """The profitable companies closest in business whose margin a young company moves towards (peers.mature): for an
    A+H issuer, one business, its A line's, else the line's that has them, so its two lines settle on one margin."""
    lines = [(f["market"], f)] + [(o["market"], of) for o, of in other_lines(f, today) if of["kind"] == f["kind"]]
    found = [peers.mature(x, today) for _, x in sorted(lines, key=lambda l: l[0] != "cn")]
    return next((p for p in found if p["mature_margin"] is not None), found[0])


def long_line(f: dict, today: date) -> dict | None:
    """A line with under 5 years of margins reads its issuer's other line that has them, the longest: one business
    with one history (恒瑞's H line, listed in 2025, was young beside its A line's decades). Its margins set the young
    test and the 8-year median, its capital the sales to capital, its return on capital the moat. None for a line with
    its own 5 years."""
    if len(value.history(f, "ebit_margin", 8)) >= 5:
        return None
    best = None
    for o, of in other_lines(f, today):
        n = len(value.history(of, "ebit_margin", 8))
        if of["kind"] == f["kind"] and n >= 5 and (best is None or n > best[0]):
            best = n, {"market": o["market"], "code": o["code"], "s2c": value.own_s2c(of),
                       "ebit_margin": [x.get("ebit_margin") for x in of["history"]][-10:],
                       "roic": [x.get("roic") for x in of["history"]][-10:]}
    return best[1] if best else None


def path_groups(f: dict, k: dict, kind: str, cons: dict, today: date) -> dict:
    """The comparable companies whose revenue paths value it (growth.group), from where its own forecast ends
    (value.handover): `main`; `growing` for the part of a cyclical valued as a growing business (value.cycle_share); and
    `today`, from today's revenue and latest trend, for the base rates of the next 5 years. An A+H issuer is one
    business on one set of paths: the A market's, whose table is the longer (10-year windows against Hong Kong's 7).
    Empty for the types without a DCF of their own."""
    if kind in FINANCIAL | {"reit", "pre_revenue"}:
        return {}
    market = "cn" if "cn" in {f["market"], *(o["market"] for o, _ in other_lines(f, today))} else f["market"]
    fx, cur = yahoo.load_fx(), f["valuation"]["report_currency"]
    at = lambda rev, g, n: growth.group(market, forecasts.convert(fx, rev, cur, TABLE_CURRENCY[market]), g, n,
                                        forecasts.convert(fx, rev, cur, "USD"))
    return {"main": at(*value.handover(f, k, kind, cons)),
            "today": at(f["valuation"]["ttm"]["revenue"], value.latest_growth(f), 0),
            **({"growing": at(*value.handover(f, k, "ordinary", cons))} if kind == "cyclical" and k.get("cycle_share") else {})}


def one_type(f: dict, today: date) -> tuple[str, str, dict] | None:
    """An A+H issuer's type from the line whose fact sheet has the longer history (years()), typed as that line is:
    one company with one set of accounts is one type (Damodaran's playbook types the business, not the listing).
    中国海油's A line, listed in 2022, has 8 years from 2018 and was ordinary; its H line's 10 years carry 2016's loss
    year, the cycle's low, and type it cyclical: its two fair values were 2.4 times apart. At equal length the A line's:
    the type's tests read the operating margin, and the A line's statements (Eastmoney's CN template) give each line the
    operating profit leaves out its own row (investment income, fair-value changes: "Valuation and target price"),
    where the HK template has no row for fair-value changes, so its profit keeps them; its consensus and dividends
    stand for both lines since stage 19. With the line's fact sheet (its cycle's growth, value.cycle_share). None
    when no other line's history is longer (or the line is the A line at equal length), or its fact sheet is of another
    kind (a financial, a REIT) or can't be built."""
    for o, of in other_lines(f, today):
        n, mine = years(of), years(f)
        if of["kind"] == f["kind"] and (n > mine or n == mine and o["market"] == "cn"):
            kind, why = typed(of)
            return kind, (f"its {o['market'].upper()} line's " + ("longer history" if n > mine else "type at equal history") +
                          f" ({n} years): {why}"), of
    return None


def street_target(f: dict) -> tuple[float | None, dict | None]:
    """The street's target, a consensus only when at least MIN_ANALYSTS analysts stand behind it (the screening's
    rule): (the target, None), or (None, {target, analysts, date}) with fewer, named as theirs and not compared
    (688795 on 2026-11-29: Yahoo's 904.48 was one analyst's, mean = high = low). The count is the target's own
    source's: the consensus source's when it gives a mean (Nasdaq; Yahoo for HK), else Yahoo's."""
    c = f["consensus"]
    target, n = (c["target_mean"], c.get("analysts")) if c.get("target_mean") else (c.get("target_yahoo"), c.get("analysts_yahoo"))
    if not target or (n or 0) >= MIN_ANALYSTS:
        return target or None, None
    moves = [m for m in (f.get("street") or {}).get("target_moves_6m") or [] if m.get("target") and abs(m["target"] / target - 1) < 0.005]
    return None, {"target": target, "analysts": n, "date": max((m["date"] for m in moves), default=None)}


def setup(f: dict, today: date) -> tuple[dict, str, str, dict]:
    """Everything the methods read: (the inputs, the type, why, the consensus windows). One place for a
    researched company and for each member of its market (market.py), so both are valued by the same rules."""
    k = value.inputs(f)
    k |= shared_peers(f, today)  # the young's target margin (value.paths) and its quartiles (the scenarios)
    kind, why = typed(f)
    kind, why, typed_by = one_type(f, today) or (kind, why, f)
    k["long_line"] = long_line(f, today)  # a line too short to read its own margins reads its issuer's other line
    k["base_growth"] = growth.books(f["market"])["base"]  # the book's growth (financials): its economy's, at any size
    k |= {"margin_keep": fade.margin_keep(f["market"]), "margin_fade": fade.margin_fade(f["market"]),  # stage 37's, measured
          "excess_keep": fade.excess_keep(f["market"]),  # stage 14's
          "cycle_share": value.cycle_share(typed_by)}  # stage 38: in proportion, no step at 20%
    cons = forecasts.consensus_years(f, k, today)
    k["comparables"] = path_groups(f, k, kind, cons, today)  # stage 38: every type valued by a DCF
    return k, kind, why, cons


def build(market: str, code: str, today: date | None = None) -> dict:
    from stockreport.research import facts as fact_sheet
    today = today or date.today()
    path = folder(market, fact_sheet.normal(market, code)) / "facts.json"
    f = load(path) if path.exists() else None
    if not f or f["built"][:10] != today.isoformat() or (f.get("quote") or {}).get("problem"):  # a price problem: try again
        f = fact_sheet.build(market, code, today)
    (k, kind, why, cons), v = setup(f, today), f["valuation"]
    priced, (fin, home) = value.priced_in(f), value.group_of(f)
    k["market"] = markets.worth(priced, today, fin, home)  # the market's own value over price: the rating's yardstick
    k["groups"] = {key: (markets.worth(priced, today, key == "financial", home) or {}).get("ratio")  # page 1: the gap
                   for key in ("financial", "other")}  # between the forms, so the sector view is said, not hidden
    ratio = k["market"]["ratio"] if k["market"] else 1.0  # none: the absolute value is the only view, said
    status, reason = flags(f) if kind != "pre_revenue" else ("不评级", why)
    out = {"code": f["code"], "market": market, "name": f["name"], "built": stamp(), "price": v["price"],
           "currency": v["quote_currency"], "type": kind, "type_reason": why, "inputs": k, "consensus": cons}
    found = {} if status == "不评级" else against(methods(f, k, kind, cons, today), ratio)
    order, fcfe_payout = judge.main_order(f, kind)  # an income stock paying far from its FCFE: the FCFE model
    main = main_of(found, order)
    if main is None or status:
        return finish(out | {"rating": status or "不评级", "reason": reason or "no method could value it", "methods": found})
    target, price = found[main]["target"], v["price"]
    def at(e: float = 1.0, s: int = 0, **scenario) -> float:  # the main method with one input moved; a case it can't
        x = against(methods(f, k | scenario, kind, cons, today, e, s, only={main}), ratio).get(main) or {}  # value: the
        return target if x.get("target") is None else x["target"]  # base (a value of 0 stands)
    lo, hi = cons["range"] or (1.0, 1.0)
    half = growth.books(market)["half"]
    q = [k["base_growth"] - half, k["base_growth"] + half] if half else None
    over, cases = found[main].get("paths"), {"analysts": (at(lo), at(hi)), "moat": (at(moat_case="off"), at(moat_case="on"))}
    if over:  # growth and the margin: the comparable paths' quartiles, a year on as the value is
        step = target / found[main]["value"]
        cases["paths"] = (over["p25"] * step, over["p75"] * step)
    else:
        cases |= {"margin": (at(s=-1), at(s=+1)), "growth": (at(base_growth=q[0]), at(base_growth=q[1])) if q else (target, target),
                  "multiple": (at(quantile=0.25), at(quantile=0.75)) if main not in ABSOLUTE else (target, target)}
    bear, bull = judge.scenarios(target, cases)  # one rule for every type since stage 38: a label no longer sets the range
    dividend = value.next_dividend(f, k, cons)
    acts = judge.checks(f, kind)
    u = judge.uncertainty(target, bear, bull, bool(acts["widen"]), k["market_return"])
    j = judge.judge(main, found, order, price, dividend, k["market_return"], u, acts)
    carry = price * (1 + k["cost_equity"]) - dividend  # the price a year on, earning its cost of equity
    move = lambda x: converge(x, carry)
    target12 = move(target)
    expected = (target12 - price + dividend) / price
    d = found.get("dcf") or found.get("dcf_normal")
    ours = cagr(d["years"]["revenue"][4], v["ttm"]["revenue"], 5) if d else None
    rev = reverse(f, k, kind, cons, found) | {"implied_return": implied(f, k, kind, cons, today, main),
                                              "needs": comparables.needs(f, k, d, price, k["comparables"].get("main")) if d else []}
    # a value a year on, as the rating reads it, back to today's absolute value (what reverse solves for): the absolute
    # methods' targets roll forward and are set against the market, so what is compared with them comes back both ways
    back = (ratio if main in ABSOLUTE else 1.0) / (1 + k["cost_equity"] - dividend / price)
    for x in j["cross"]:  # what the main method would need to reach a cross-check that rates it differently
        if x["view"] != j["main_view"]:
            x["needs"] = reverse(f, k, kind, cons, found, x["target"] * back, margin=True)
    c = f["consensus"]
    street, few = street_target(f)
    needs = reverse(f, k, kind, cons, found, street * back, margin=True) if street else {}  # what our value would need to
    # reach the street's target, which it is compared with
    absolute = found[main].get("absolute")  # the value as it is, not set against the market's; none for a multiple
    absolute_gap = None if absolute is None else judge.gap(absolute, price, dividend, k["market_return"])
    sections = None
    if judge.exposed(f):  # China-based and listed abroad: the annual report says whether it runs through a VIE
        try:
            sections = texts.sections(market, f["code"], today)
        except Exception as e:
            log.warning("%s sections for the tail scenario: %s", code, e)
    skipped = [m for m in order[:order.index(main)] if m in found]
    filings = folder(market, f["code"]) / "filings.json"
    out |= {"provisional": judge.release(f, load(filings) if filings.exists() else [], today),  # 暂定: results since
            "rating": j["rating"], "state": j["state"], "main": main, "main_skipped": skipped, "fcfe_payout": fcfe_payout, "main_view": j["main_view"], "checks_view": j["checks_view"],
            "cross": j["cross"], "acts": acts, "uncertainty": u, "scenarios": cases, "target": target12, "fair_value": target,
            "price_to_fair": (1 + k["market_return"]) / (1 + k["market_return"] + j["fair_excess"]) if 1 + k["market_return"] + j["fair_excess"] > 0 else None,
            "fair_excess": j["fair_excess"], "expected_return": expected, "excess_return": expected - k["market_return"],
            "methods": found, "regression": regression(f, today, 1 + k["cost_equity"] - dividend / price), "bear": move(bear), "bull": move(bull), "fair_bear": bear, "fair_bull": bull,
            "market_return": k["market_return"], "dividend_next": dividend, "reverse": rev, "sensitivity": sensitivity(f, k, found),
            "absolute": {"fair_value": absolute, "ratio": ratio if main in ABSOLUTE and k["market"] else None, "gap": absolute_gap,
                         "view": None if absolute is None else judge.view(absolute_gap, u, k["market_return"])},
            "tail": judge.tail(f, sections, target, price, dividend, k["market_return"], u, j["rating"]),
            "forecast_lag": judge.lag(f),  # the price far from where the consensus moved: page 1 says the implied
            # return may move with the forecasts (sluggish forecasts)
            "base_rates": base_rates(k["comparables"].get("today"), {"forecast": ours, "implied": rev.get("implied_growth_5y"),
                                                                     "street": needs.get("implied_growth_5y")} |
                                     {x["method"]: (x.get("needs") or {}).get("implied_growth_5y") for x in j["cross"]}),
            "forecast_growth_5y": ours,
            "street": {"target": street, "upside": street / price - 1 if street else None, "ours_vs_street":
                       target / street - 1 if street else None, "target_vs_street": target12 / street - 1 if street else None, "ratings": c.get("ratings") or c.get("ratings_yahoo"),
                       "analysts": c.get("analysts"), "implied": needs, "few": few},
            "screening": {kk: f["screening"].get(kk) for kk in ("rating", "fifth", "score_rank", "universe", "in_universe", "reason")}}
    return finish(out)


def base_rates(c: dict | None, rates: dict[str, float | None]) -> dict:
    """How often companies like it today (growth.group: the same model as the value) grew revenue this fast over the
    next 5 years."""
    return {"starts": c["starts"], "firms": c["firms"], "thin": c["thin"],
            "share_at_least": {name: growth.share_at_least(c, x) for name, x in rates.items()}} if c else {}


def year10_return(f: dict, k: dict, res: dict) -> dict:
    """The DCF's return on capital in year 10 (its NOPAT over today's invested capital plus the reinvestment of years
    1-9), beside the industry's (Damodaran's pre-tax operating margin x sales to capital, after the marginal tax): the
    Ginzu's check that the forecast's growth and margin are consistent with the capital it takes (stage 23)."""
    ic = value.capital_now(f, k) + sum(res["reinvestment"][:dcf.YEARS - 1])
    m, s2c = k.get("ind_margin"), k.get("ind_sales_to_capital")
    return {"roic10": res["nopat"][-1] / ic if ic > 0 else None,
            "roic_industry": m * s2c * (1 - k["tax_marginal"]) if m is not None and s2c else None}


def finish(out: dict) -> dict:
    out["inputs"] = {key: x for key, x in out["inputs"].items() if key != "comparables"}  # the windows' arrays
    out["methods"] = {m: {key: x for key, x in d.items() if key != "parts"} for m, d in (out.get("methods") or {}).items()}
    save(folder(out["market"], out["code"]) / "valuation.json", out)
    return out


def show(r: dict) -> str:
    pct = lambda x: "-" if x is None else f"{x:+.1%}"
    k, mk, pm = r["inputs"], r["inputs"].get("market") or {}, r["inputs"]["premium"]
    lines = [f"{r['name']} {r['code']}: {r['rating']}  price {r['price']:.2f} {r['currency']}  type {r['type']} ({r['type_reason']})",
             f"  rates ({k['currency']}): yield {k['yield']:.2%}, riskless {k['rf']:.2%}  premium {pm['erp']:.2%} ({pm['date']}; his "
             f"measures {'-' if pm['low'] is None else f"{pm['low']:.2%}-{pm['high']:.2%}"})  country {k['crp']:.2%} ({k['country']})  "
             f"COE {k['cost_equity']:.2%}  debt {'-' if k['cost_debt'] is None else f"{k['cost_debt']:.2%}"} ({k['rating']})  "
             f"WACC {'-' if k['wacc'] is None else f"{k['wacc']:.2%}"}  g {k['g']:.2%}"]
    if mk.get("ratio"):
        lines.append(f"  market: value over price {mk['ratio']:.2f} ({mk['valued']} of {mk['members']} members, {mk['covered']:.0%} of "
                     f"their value, snapshot {mk['snapshot']}); the rating sets the stock against it")
    if r.get("target") is None:
        return "\n".join(lines + [f"  {r.get('reason')}"])
    for m in [r["main"]] + [x["method"] for x in r["cross"]]:
        x = r["methods"][m]
        extra = f"  (x{x['multiple']:.2f})" if x.get("multiple") else ""
        lines.append(f"  {NAMES[m]:<36} {'main' if m == r['main'] else 'check':>5}  target {x['target']:>9.2f}" +
                     (f"  value {x['value']:.2f}" if x.get("value") is not None else "") + extra)
    s, u, a = r["street"], r["uncertainty"], r["absolute"]
    lines.append(f"  fair value {r['fair_value']:.2f} (bear {r['fair_bear']:.2f} / bull {r['fair_bull']:.2f}): excess {pct(r['fair_excess'])}"
                 f", price/fair {r['price_to_fair'] or 0:.2f} against {1 - u['discount']:.2f} / {1 + u['premium']:.2f} ({u['level']}; {r['state']}; main {r['main_view']}, checks {r['checks_view']}); 12-month target "
                 f"{r['target']:.2f}, expected {pct(r['expected_return'])} vs market {r['market_return']:.1%}")
    rv = r["reverse"]
    lines.append(f"  implied return {'-' if rv.get('implied_return') is None else f"{rv['implied_return']:.2%}"} against a required "
                 f"{k['cost_equity']:.2%}; absolute view: fair value "
                 f"{'-' if a['fair_value'] is None else f"{a['fair_value']:.2f}"}, excess {pct(a['gap'])} ({a['view']})")
    d, c = r["methods"].get("dcf") or r["methods"].get("dcf_normal"), r["consensus"]
    if d:
        p, f2 = d["path"], lambda xs: "/".join("-" if x is None else f"{x:.1%}" for x in xs)
        lines.append(f"  forecast: {p['consensus_years']} consensus years (revenue {c.get('revenue_source')}), margins "
                     f"{f2(p['margin'][:p['consensus_years']])} (EPS-growth check {f2(p.get('eps_check') or [])}); long-run "
                     f"{p['margin'][-1]:.1%} from year 10, moving towards {p['target_margin']:.1%} ({p['margin_source']}); sales to capital {d['sales_to_capital']:.2f} ({d['s2c_source']});"
                     f" year-10 ROIC {'-' if d.get('roic10') is None else f'{d['roic10']:.1%}'} (industry "
                     f"{'-' if d.get('roic_industry') is None else f'{d['roic_industry']:.1%}'})")
        if d.get("paths"):
            o = d["paths"]
            lines.append(f"  paths: mean {o['mean']:.2f}, median {o['median']:.2f}, quartiles {o['p25']:.2f} / {o['p75']:.2f}, one path {d['one_path']:.2f}, "
                         f"top {comparables.TOP:.0%} of paths {'-' if o['top_part'] is None else f'{o['top_part']:.0%}'} of the mean; {o['firms']} companies "
                         f"({o['effective']:.0f} effective{', THIN' if o['thin'] else ''}; {o['smallest']:.2f}-{o['largest']:.2f} times its size, {o['larger']} as large), {o['years']} years "
                         f"from {o['starts'][0]}-{o['starts'][1]}, failed {o['failed_share']:.1%} at {o['distress']:.2f}; at most {o['limit']:.1f}x ({o['limited']:.1%} held to it)")
            if o.get("growing"):
                lines.append(f"  turning: {o['growing']['share']:.0%} as a growing business ({o['growing']['mean']:.2f}), the rest on its normal year ({o['growing']['normal']:.2f})")
    for x in rv.get("needs") or []:
        lines.append(f"  price needs: margin {x['margin']:.1%}, year-10 revenue {'-' if x['multiple'] is None else f"{x['multiple']:.1f}x"}, reached by "
                     f"{'-' if x['share'] is None else f"{x['share']:.1%}"} of comparable companies")
    fr, rm = c.get("freshness") or {}, c.get("remaining") or {}
    lines.append(f"  consensus: {fr.get('status')} ({fr.get('fresh')} of {fr.get('brokers')} dated brokers since {fr.get('since')}); "
                 f"window split {c.get('split')} (profit {c.get('split_profit')})" + (f"; FY{rm['year']} leaves {rm['rest']:,.0f} for "
                 f"{12 - rm['months']} months (pace {rm['pace'] or 0:,.0f}, pattern {rm['pattern'] or 0:,.0f}): {'OLD' if rm['old'] else 'fits'}" if rm else ""))
    for x in c.get("revenue_rejected") or []:
        lines.append(f"  rejected: {x['source']}'s FY{x['year']} revenue {x['revenue']:,.0f} below the {x['reported']:,.0f} already reported")
    if r.get("provisional"):
        lines.append(f"  provisional (暂定): results {r['provisional']['date']} ({r['provisional']['title'] or 'next earnings date'}) after the figures of {r['provisional']['period']}")
    for x in r["acts"]["block"] + r["acts"]["widen"]:
        lines.append(f"  check: {x['check']}: {x['why']}")
    for x in r["tail"]:
        lines.append(f"  tail: {x['risk']} value {x['value']} breakeven {x['breakeven']}")
    lines.append(f"  reverse: growth {pct(rv.get('implied_growth_5y'))}" + (f", WACC {rv['implied_wacc']:.1%}" if rv.get("implied_wacc") else "") + (f", margin {rv['implied_margin']:.1%}" if rv.get("implied_margin") is not None else "") + (f"; implied ROE {rv['implied_roe']:.1%}, implied COE "
                 f"{rv['implied_cost_equity']:.1%}" if rv.get("implied_roe") else "") + (f"; dividend growth {pct(rv['implied_dividend_growth_5y'])}"
                 if rv.get("implied_dividend_growth_5y") is not None else "") + f"; base rates {r['base_rates'].get('share_at_least')}")
    lines.append(f"  street: target {s['target']} ({pct(s['upside'])}), ours vs street {pct(s['ours_vs_street'])}, {s['ratings']};"
                 f" screening {r['screening'].get('rating') or r['screening'].get('fifth') or r['screening'].get('reason')}")
    return "\n".join(lines)
