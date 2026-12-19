"""Research stages 10 and 49: the intrinsic value and its range, the rating against the market, the 12-month base case,
the multiples beside the value, what today's price assumes (reverse DCF, with base rates, and the return it implies),
the sensitivity grid and the comparison with the street; saved as data/research/<market>/<code>/valuation.json
(`research CODE --value`).
- The intrinsic value (内在价值, stage 49 (a)): the present value of what the business can pay its holders, by the
  type's main discounted method (value.METHODS, judge.main_order): stage 47's DCF, the excess-return model for banks
  and insurers, the dividend model or the FCFE rule for income stocks. Rates from published figures (value.inputs),
  never solved from prices. Its range: its own scenarios (judge.scenarios: the analysts' low and high, the moat off and
  on; with a DCF the comparable paths' quartiles, else the margin's or ROE's and the book's growth's), today.
- The rating reads it against its market (combine.py): (value / price) over the market's value over price by these
  rules (market.py), Morningstar's table at its uncertainty level (judge.py). The multiples (the closest companies',
  the regression, the own history's) are shown beside it and averaged into nothing.
- The 12-month target (12 个月目标价): the base case, next year's driver at today's multiple (judge.base).
- 不评级 / 评级暂停: pre-revenue; a non-standard audit opinion or a hard red flag of the results review (investigation,
  going concern); an investigation, a sanction or a delisting risk withholds the rating and the target, and the value
  is still worked out and shown (flags); a pending takeover suspends the rating; no discounted value computed; the market's value by the same
  rules missing (no snapshot)."""

import logging
import os
import re
import time
from datetime import date

import numpy as np

from stockreport import research, review
from stockreport.config import CONFIG
from stockreport.signals import MIN_ANALYSTS
from stockreport.fetch import yahoo
from stockreport.research import combine, comparables, damodaran, dcf, fade, folder, forecasts, growth, judge, load, oneoff, peers, relative, save, sheet, stamp, texts, value
from stockreport.research import market as markets
from stockreport.research.checks import FINANCIAL, cagr

log = logging.getLogger(__name__)
ABSOLUTE = {"dcf", "dcf_normal", "excess_return", "pb_roe", "ddm"}  # the methods that read a discount rate
LEAST = 36  # months of a positive multiple in the last 60 for its own history's median (bench.own_multiples' least)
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
    v, t, own, w = f["valuation"], f["valuation"]["ttm"], f["valuation"]["own_history"], set(value.METHODS[kind]) & (only or set(value.METHODS[kind]))
    shares, fx, coe, g = k["shares"], k["fx"], k["cost_equity"], k["g"]
    dps = value.next_dividend(f, k, cons) * eps_factor
    roll = 1 + coe - dps / v["price"]
    eps = [e * eps_factor for e in cons["eps"]]
    eps_ntm = (cons["ntm_eps"] or (t["ni"] or 0) / shares) * eps_factor
    book, out = v["book_common"], {}
    per = lambda total: max(total, 0.0) / shares / fx
    # a full cycle for a cyclical (its normal P/E, not measured: shown); else its latest 5 years, with at least LEAST months
    # of a positive multiple in them, as its error was measured (bench.own_multiples); a sheet built before stage 41 has
    # the months of its whole history only, of which at most the last 60 are in the window
    recent = lambda x: x.get("months_5y", min(x.get("months") or 0, 60))
    multiple = lambda key: None if not own_basis(v) else own[key].get("median") if kind == "cyclical" else \
        own[key].get("median_5y") if recent(own[key]) >= LEAST else None
    near = lambda kind: relative.multiple(f, k, cons, kind, today)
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
            reg = None if path.get("sales_to_capital") else value.regulated(f, k, path)
            s2c, source = (path["sales_to_capital"], "normal: new capital earns the cycle's average return") \
                if path.get("sales_to_capital") else (reg, "regulated: new capital earns the cost of capital") \
                if reg else value.sales_to_capital(f, k, path["young"])
            if reg:  # a regulated utility's capital spending enters its rate base
                path["released"] = None  # and earns the allowed return, its cost: the record's share would
                # count the outflow without the return (Unitil: 0.17bn a year against a 0.09bn NOPAT, its value 0)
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
            "years": {key: res[key] for key in ("revenue", "ebit", "nopat", "reinvestment", "rule", "fcff")}
            | ({"revenue": path["revenue_ahead"]} if path.get("revenue_ahead") else {}),  # a cyclical's: its forecasts'
            "pv_terminal_share": res["pv_terminal"] / res["operating"] if res["operating"] > 0 else None}
    eps_ttm = (t["ni"] or 0) / shares * eps_factor
    if "pe_own" in w and multiple("pe") and eps_ttm > 0:  # its own trailing multiple on the trailing profit, as its error
        worth = multiple("pe") * eps_ttm / fx  # was measured (on next year's, a trailing multiple counts growth twice)
        out["pe_own"] = {"multiple": multiple("pe"), "value": worth, "target": worth * roll}
    if "pe_peers" in w and eps_ntm > 0 and (x := near("pe")):  # worth today, on one basis (stage 40), then a year on
        worth = x["multiple"] * (eps_ntm if x["forward"] else (t["ni"] or 0) / shares * eps_factor) / fx
        if worth > 0:
            scale = worth / x["multiple"]
            out["pe_peers"] = x | {"value": worth, "target": worth * roll,
                                   "range": (x["low"] * scale, x["high"] * scale) if x.get("low") is not None else None}
    if "pb_own" in w and multiple("pb") and book:  # on today's book, as measured, then a year on
        worth = multiple("pb") * book / shares / fx
        out["pb_own"] = {"multiple": multiple("pb"), "value": worth, "target": worth * roll}
    if "evs_peers" in w and (x := near("evs")):
        rev = cons["ntm_revenue"] if x["forward"] else (value.one_off(f) or {}).get("revenue") or t["revenue"]
        at = lambda mult: per(dcf.equity_value(mult * rev * eps_factor, k["debt"], k["cash"], pref=k["pref"], outside=k["outside"]))
        worth = at(x["multiple"])
        out["evs_peers"] = x | {"value": worth, "target": worth * roll,
                                "range": (at(x["low"]), at(x["high"])) if x.get("low") is not None else None}
    income = f["checks"]["income"]
    if "yield_own" in w and income.get("yield_avg_5y") and dps:
        out["yield_own"] = {"yield": income["yield_avg_5y"], "dividend": dps, "target": dps / income["yield_avg_5y"]}
    if "ddm" in w and (usual := value.usual_dividend(f, k, cons) * eps_factor):
        cover = None if kind == "reit" else judge.cover(f)  # the dividend the FCFE covers (stage 49c)
        paid = usual * min(max(cover, 0.0), 1.0) if cover is not None else usual
        gt = dcf.tested_growth(lambda x: 1 / (coe - x), g)  # a fixed payout: r - g >= 5 points
        path = value.dividends(paid * fx, eps, value.book_growth(k, gt))
        x = dcf.ddm(path, coe, gt) / fx
        out["ddm"] = {"value": x, "target": x * roll, "dividend": paid, "dividend_consensus": usual, "fcf_cover": cover,
                      "dividends": path, "growth_stable": gt}
    roe_hist = value.history(f, "roe", 10)
    def on_book(roes: list[float], moat: dict, d: float, n: int) -> dict:
        """Book equity plus its excess returns: the ROE path to year 10, then the book in place at the year-10 ROE and
        new capital at the graded moat's return, then the cost. The bear / bull case moves the long-run ROE by d, from
        the last of the n given years (none: every year)."""
        roes = [r + d * min(max(i + 1 - n, 0) / (dcf.YEARS - n), 1.0) if n else r + d for i, r in enumerate(roes)]
        fade_ = [r + d for r in moat["ronic"]]
        g_er = dcf.tested_growth(lambda x: dcf.terminal(1.0, x, k["stable_cost"], fade_), g)
        growth = value.book_growth(k, g_er)
        res = dcf.excess_return(book, roes, growth, dcf.steps(coe, k["stable_cost"]), fade_, k["stable_cost"], g_er)
        x = per(res["value"])
        return {"value": x, "target": x * roll, "roe": roes, "roe_term": roes[-1], "fade": fade_, "moat": moat, "g": g_er,
                "growth": growth, "payout": [y["payout"] for y in res["years"]],
                "pv_terminal_share": res["pv_terminal"] / res["value"] if res["value"] else None}
    spread = lambda base: min(quartiles(roe_hist), abs(base)) * shift if shift and len(roe_hist) >= 3 else 0.0
    if "excess_return" in w and book and eps:
        moat = case(value.moat(roe_hist, coe, k["stable_cost"], k["excess_keep"]))  # graded, as the DCF's return on capital
        roes, b = [], book
        for e, gb in zip(eps, value.book_growth(k, g)):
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


def regression(f: dict, today: date, roll: float, near: float | None = None) -> dict:
    """What the market pays for accounts like its own (relative.implied), today and a year on: one of the market family's
    methods (combine.py). A market price. If it can't be worked out, the report goes
    out without it and says so."""
    try:
        x = relative.implied(f, today, near)
    except Exception as e:
        log.warning("%s: the regression on accounts failed: %s: %s", f.get("code"), type(e).__name__, e)
        return {"reason": "failed"}
    return x | {f"{key}_12m": x[key] * roll for key in ("value", "low", "high") if x.get(key) is not None}


# red flags that leave the accounts usable: the rating is withheld, the value is not (stage 53). A non-standard audit
# opinion, a doubt about going on, or a finding of false accounts says the figures under any value can't be relied on
HELD = ("investigation", "sanctions", "delisting")
FALSE_ACCOUNTS = re.compile(r"造假|虚假记载|虛假記載|虚增|虛增|欺诈发行|欺詐發行|accounting fraud|fraudulent (financial|accounting)|"
                            r"financial (statement |reporting )?fraud", re.I)


def flags(f: dict) -> tuple[str | None, str | None, bool]:
    """(status, reason, held) when no rating can be given: 不评级 or 评级暂停; held: a red flag withholds the rating only,
    and the value is still worked out: NVIDIA's report of 2026-12-14, with a subpoena, said it had none."""
    if (f.get("quote") or {}).get("problem"):  # a price that conflicts or is old (facts' price_choice)
        return "不评级", f["quote"]["problem"], False
    if f.get("unavailable"):  # an input of the value only Yahoo gives, missing or too old (stage 33)
        return "不评级", f"缺少估值所需的{'、'.join(f['unavailable'])}：不给目标价和评级", False
    op = f.get("audit_opinion")
    if op and "标准无保留" not in op and "unqualified" not in op.lower():
        return "不评级", f"audit opinion: {op}", False
    hard = {kind for kind, spec in review.KINDS.items() if spec[1]}
    red = [x for x in (review.cached(f["market"], f["code"]) or {}).get("findings") or [] if x.get("hard") and x.get("kind") in hard]
    held = lambda x: x["kind"] in HELD and not FALSE_ACCOUNTS.search(x.get("quote") or "")
    for x in sorted(red, key=held):  # one that voids the figures first
        if x["kind"] == "takeover":
            return "评级暂停", f"pending takeover: {x.get('quote')}", False
        return "不评级", f"{x.get('words')}: {x.get('quote')}", held(x)
    return None, None, False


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
        if d["path"].get("normal"):  # a cyclical: its growth is a normal year's, which the trailing revenue's isn't set
            margin = True  # against (兖矿能源's read 11.9% a year): the normal year's margin the price assumes
            out["note"] = "valued on a normal year: the margin the price assumes"
        elif d.get("s2c_source", "").startswith("regulated"):  # new capital earns its cost (value.regulated): growth
            out["note"] = "a regulated utility's new capital earns its cost: growth doesn't move the value"  # moves
            # nothing but the first year's, unpaid (Dominion's price had solved at +57.6% a year)
        elif at(-0.3) <= at(1.0):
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
        out["implied_dividend_growth_5y"] = dcf.solve(
            lambda g1: dcf.ddm(dcf.grown(d1, [g1] * 4), k["cost_equity"], gt) / k["fx"], price, -0.5, 1.0)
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
        fn = lambda c, g: dcf.ddm(x["dividends"], k["cost_equity"] + c, g) / k["fx"]
        return {"method": "ddm", "cost_shift": costs, "growth": growths, "values": dcf.grid(fn, costs, growths)}
    return {}


def at_cost(k: dict, r: float) -> dict:
    """The rates at an equity return r (a beta of 1, as the rating's): the stable cost too, the WACC on the same debt in
    every year."""
    kd = k["cost_debt"]
    wacc = r if k["wacc"] == k["cost_equity"] or kd is None else \
        dcf.wacc(1 - k["debt_weight"], k["debt_weight"], r, kd, k["tax_marginal"])
    wacc = None if k["wacc"] is None else wacc
    return k | {"cost_equity": r, "stable_cost": r, "wacc": wacc, "stable_wacc": wacc}


RETURNS = (0.01, 0.40)  # the equity returns the price's own is searched between (implied); compare.implied words each end


def implied(f: dict, k: dict, kind: str, cons: dict, today: date, main: str) -> float | None:
    """The return today's price implies under the main method: the equity return at which its value today equals the
    price, every rule that reads the cost (the moat's hurdle, the tested growth, the WACC) at that return. The search's
    top when the value is above the price even there (中国化学, most of whose price is its net cash); None when the price
    is above the value even at its bottom, or when a multiple stands in as the main method (it reads no rate)."""
    if main not in ABSOLUTE:
        return None
    worth = lambda r: (methods(f, at_cost(k, r), kind, cons, today, only={main}).get(main) or {}).get("value") or 0.0
    (low, high), now = RETURNS, f["valuation"]["price"]
    return high if worth(high) >= now else dcf.solve(lambda x: -worth(x), -now, low, high, tol=1e-5)


BASIS = 2.0  # the most today's P/B may differ from its own history's last month before that history is set aside


def own_basis(v: dict) -> bool:
    """The own history is on today's basis: its last month's P/B within a factor BASIS of today's. The book moves little
    in a few months, so a larger gap says the history's share count or book isn't today's (Credicorp's fiscal years
    carry 15 million shares against 79 million listed: an own P/B of 0.3 against 2.5); both own multiples are set aside
    then, as inconsistent data is (rule 5). A history without a P/B, or no P/B today, isn't tested."""
    last = next((x for x in reversed((v.get("own_series") or {}).get("pb") or []) if x and x > 0), None)
    now = v.get("pb")
    return not (last and now and now > 0 and max(now / last, last / now) > BASIS)


def typed(f: dict) -> tuple[str, str]:
    """The type (value.kind_of) on the fact sheet's figures and its market's norm, the last 5-year window's median
    growth (fade.base_rates), and why."""
    market, t = f["market"], f["valuation"]["ttm"]
    rev = forecasts.convert(yahoo.load_fx(), t["revenue"], f["valuation"]["report_currency"], TABLE_CURRENCY[market]) if t["revenue"] else None
    rates = fade.base_rates(market, rev, {}) if rev else {}
    return value.kind_of(f, {"ebit": sheet.operating(market, t)}, rates.get("recent_median"))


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
            if research.KEPT.get():  # the market's members are being valued: composed from its kept tables too
                yield o, markets.member(o["market"], o["code"], today)
                continue
            path = folder(o["market"], fact_sheet.normal(o["market"], o["code"])) / "facts.json"
            yield o, load(path) if path.exists() and load(path)["built"][:10] == today.isoformat() else \
                fact_sheet.build(o["market"], o["code"], today)
        except Exception as e:
            log.log(research.level(), "%s: its %s line %s couldn't be read: %s", f["code"], o["market"].upper(), o["code"], e)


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
                       "roic": value.organic_returns(of)[-10:]}
    return best[1] if best else None


def path_groups(f: dict, k: dict, kind: str, cons: dict, today: date) -> dict:
    """The comparable companies whose revenue paths value it (growth.group), from where its own forecast ends
    (value.handover): `main`; `growing` for the part of a cyclical valued as a growing business (value.cycle_share); and
    `today`, from today's revenue and latest trend, for the base rates of the next 5 years. An A+H issuer is one
    business on one set of paths: the A market's, whose table is the longer (10-year windows against Hong Kong's 7).
    Empty for the types without a DCF of their own."""
    if kind in FINANCIAL | {"reit", "pre_revenue"} or f.get("revenue_gap"):  # no revenue to start a path from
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
    return weighed(f, k, kind, cons, today), kind, why, cons


CLOSE = 0.005  # the debt's weight is found when the value it gives has it within half a point


def weighed(f: dict, k: dict, kind: str, cons: dict, today: date) -> dict:
    """The inputs with the debt weighed beside the DCF's own equity value, not the share price's (stage 53): the weight
    whose value has that weight, by repeating the valuation ("use the estimated values of debt and equity ... and
    iterate": Damodaran, "Market Value Weights and the Iterative Process"). At the price's weights a value that is to be
    compared with the price had read it: with one cost of equity for every company, the lower the price of a company
    with debt, the more its debt weighed, the lower its cost of capital and the higher its value (兖矿能源 H: 50% debt and
    a 4.0% cost at its price). He keeps the price's weights where he takes the price as fair; here it is the question."""
    method = next((m for m in ("dcf", "dcf_normal") if m in value.METHODS[kind]), None)
    if not method or not k["debt"] > 0 or k["cost_debt"] is None or f.get("revenue_gap") or not f["valuation"]["ttm"]["revenue"]:
        return k
    limit = damodaran.debt_limit(k["region"])
    def at(w: float) -> dict:
        wacc = dcf.wacc(1 - w, w, k["cost_equity"], k["cost_debt"], k["tax_marginal"])
        return k | {"debt_weight": w, "wacc": wacc, "stable_wacc": wacc}
    def gap(w: float) -> float:  # falls as w rises: a lower cost, a higher value, less weight
        worth = (methods(f, at(w), kind, cons, today, only={method}).get(method) or {}).get("value") or 0.0
        group = max(worth, 0.0) * k["shares"] * k["fx"] / (1 - k["outside"])
        return min(k["debt"] / (group + k["debt"]), limit) - w
    low, high, w = 0.0, limit, k["debt_weight"]
    for _ in range(8):  # by halves, the price's weight first, then where the value itself points
        g = gap(w)
        if abs(g) <= CLOSE:
            break
        low, high = (w, high) if g > 0 else (low, w)
        w = w + g if low < w + g < high and abs(g) < (high - low) / 2 else (low + high) / 2
    return at(w)


def appraise(f: dict, k: dict, kind: str, cons: dict, today: date, found: dict, main: str) -> dict:
    """The intrinsic value today and its range: the main method with one input moved at a time, combined as independent
    effects (judge.scenarios)."""
    iv = found[main]["value"]
    def at(e: float = 1.0, s: int = 0, **scenario) -> float:  # a case it can't value: the base (a value of 0 stands)
        x = methods(f, k | scenario, kind, cons, today, e, s, only={main}).get(main) or {}
        return iv if x.get("value") is None else x["value"]
    lo, hi = cons["range"] or (1.0, 1.0)
    half = growth.books(f["market"])["half"]
    q = [k["base_growth"] - half, k["base_growth"] + half] if half else None
    over, cases = found[main].get("paths"), {"analysts": (at(lo), at(hi)), "moat": (at(moat_case="off"), at(moat_case="on"))}
    if over:  # growth and the margin: the comparable paths' quartiles
        cases["paths"] = (over["p25"], over["p75"])
    else:
        cases |= {"margin": (at(s=-1), at(s=+1)),
                  "growth": (at(base_growth=q[0]), at(base_growth=q[1])) if q else (iv, iv)}
    bear, bull = judge.scenarios(iv, cases)  # one rule for every type since stage 38
    return {"value": iv, "bear": bear, "bull": bull, "cases": cases}


DISPUTE = {"growth": "增长能持续多久、多快", "margin": "长期利润率", "roe": "超额回报（长期 ROE）能否持续",
           "dividend": "股息的增长", "multiple": "投资者愿意付的倍数", "assets": "资产的价值"}


def disputed(kind: str, main: str, need: dict, ours: dict) -> dict:
    """The assumption in dispute (entry 49 (a)) when the multiples land outside the value's range: what the main method
    would need to reach them, against what it uses; for a DCF the larger move in percentage points of the 5-year
    revenue growth and the long-run margin; for the book models the long-run ROE; for the dividend model its growth;
    where none can be solved, the multiple investors pay."""
    if main in ("dcf", "dcf_normal"):
        moves = {key: abs(need[n] - ours[key]) for key, n in (("growth", "implied_growth_5y"), ("margin", "implied_margin"))
                 if need.get(n) is not None and ours.get(key) is not None}
        key = max(moves, key=moves.get) if moves else "multiple"
    elif main in ("excess_return", "pb_roe"):
        key = "roe" if need.get("implied_roe") is not None else "multiple"
    elif main == "ddm":
        key = "dividend" if need.get("implied_dividend_growth_5y") is not None else "multiple"
    else:
        key = "assets"
    return {"assumption": key, "words": DISPUTE[key], "ours": ours}


def read(f: dict, today: date, only: set | None = None) -> dict:
    """All a fact sheet says before any market: its one-offs restated (stage 48), the inputs, type and consensus, its
    methods (or `only` these), the main one's value and range, the 12-month base case and the skills' checks. One
    function for a researched company (build) and for every member of its market (market.value_member), so the lists and
    a research report read one company one way (stage 49d)."""
    f = oneoff.restate(f)  # a trailing year above the year's forecast, investigated
    (k, kind, why, cons), v = setup(f, today), f["valuation"]
    near = combine.loss_share(value.priced_in(f), v["ttm"].get("ni"), v["ttm"].get("revenue"), kind)  # how far a loss-
    # maker: no step at 0
    status, reason, held = flags(f) if kind != "pre_revenue" else ("不评级", why, False)
    found = {} if status == "不评级" and not held else methods(f, k, kind, cons, today, only=only)
    order, fcfe_payout = judge.main_order(f, kind)  # an income stock paying far from its FCFE: the FCFE model
    main = next((m for m in order if m in ABSOLUTE and m in found and np.isfinite(found[m]["value"])), None)  # the
    # intrinsic value's method; one whose figures gave no number has no value to rate (it read as 卖出)
    out = {"f": f, "k": k, "kind": kind, "why": why, "cons": cons, "near": near, "status": status, "reason": reason, "held": held,
           "found": found, "fcfe_payout": fcfe_payout, "main": main, "dividend": value.next_dividend(f, k, cons)}
    if main:
        out |= {"appraisal": appraise(f, k, kind, cons, today, found, main), "acts": judge.checks(f, kind),
                "base": judge.base(kind, v["price"], v, cons, out["dividend"])}
    return out


SHEET_MINUTES = 10


def fact_sheet_of(market: str, code: str, today: date) -> dict:
    """The fact sheet: the one saved in the last SHEET_MINUTES by these rules (a report's steps, and a build's after it, read
    one set of figures) when its price is sound, else built, which takes under a second from the day's tables: a sheet of
    the morning held the morning's price all day (until stage 53). After a
    price problem its quotes are asked for again: read as saved earlier in the day they would give the same problem."""
    from stockreport.research import facts as fact_sheet
    path = folder(market, fact_sheet.normal(market, code)) / "facts.json"
    f = load(path) if path.exists() and path.stat().st_mtime > max(markets.rules_changed(), time.time() - 60 * SHEET_MINUTES) else None
    problem = f and (f.get("quote") or {}).get("problem")
    for name in ("tencent.json", "daily.csv.gz", "valuation.csv.gz") if problem else ():
        if (quotes := path.with_name(name)).exists():
            os.utime(quotes, (0, 0))  # out of date, and still there if its source doesn't answer
    if not f or f["built"][:10] != today.isoformat() or problem:
        f = fact_sheet.build(market, code, today)
    return f


def build(market: str, code: str, today: date | None = None) -> dict:
    today = today or date.today()
    f = fact_sheet_of(market, code, today)
    x = read(f, today)
    f, k, kind, why, cons, near, found, main = (x[key] for key in ("f", "k", "kind", "why", "cons", "near", "found", "main"))
    v, status, reason, held = f["valuation"], x["status"], x["reason"], x["held"]
    priced, (fin, home) = value.priced_in(f), value.group_of(f)
    group = markets.place(f, today, near)  # its error group (combine.failed): its size in its form, or near a loss
    k["groups"] = {key: (markets.worth(priced, today, key == "financial", home) or {}).get("centre")  # the forms' centres:
                   for key in ("financial", "other")}  # page 1 says the gap between them
    filings = folder(market, f["code"]) / "filings.json"
    filings = load(filings) if filings.exists() else []
    out = {"code": f["code"], "market": market, "name": f["name"], "built": stamp(), "price": v["price"],
           "currency": v["quote_currency"], "type": kind, "type_reason": why, "inputs": k, "consensus": cons,
           "provisional": judge.release(f, filings, today),  # 暂定: results since the figures; on every path, whatever the rating
           "late": judge.late(f, filings, today), "released": v.get("released"),  # late: a periodic report announced late, not filed
           "forecast_year": judge.forecast_year(f, cons),  # the year the record scores against its filing
           "cash_flows": {key: v["ttm"].get(key) for key in ("ocf", "capex", "da")},  # the trailing year's: profit to cash
           "one_off": f.get("one_off")}
    turning = (k.get("cycle_share") or 0.0) if kind == "cyclical" else 0.0
    if turning and found:  # a cyclical turning into a growth company: its operating multiples beside its value too
        found |= methods(f, k, "ordinary", cons, today, only={"pe_own", "pe_peers", "evs_peers"})
    # its group's centre (stage 49): members valued by the same method, in its market, form and home
    k["market"] = markets.worth(priced, today, fin, home, main) if main else None
    price, dividend = v["price"], x["dividend"]
    reg = regression(f, today, 1 + k["cost_equity"] - dividend / price, near) if not status or held else {}
    ratio = (k["market"] or {}).get("centre")  # its market's centre: the value-weighted median value over price
    if status and not held or main is None or not ratio:  # 不评级: what can't be valued at all, or no market to set it against
        why = reason or ("没有一种折现方法算得出内在价值" if main is None else "同一套规则下大盘的估值没有算出（缺少当天的市场数据），无法对照")
        return finish(out | {"rating": status or "不评级", "reason": why, "methods": found, "regression": reg})
    a, b, acts = x["appraisal"], x["base"], x["acts"]
    iv, bear, bull, target = a["value"], a["bear"], a["bull"], b["target"]
    widened = [w["check"] for w in acts["widen"]] + (["group"] if combine.failed(priced, main, group) else [])
    cuts = markets.cuts(market, today)  # its market's ranking (stage 51): the members' estimates
    if cuts is None:
        return finish(out | {"rating": "不评级", "reason": reason or "同一套规则下大盘的排名没有算出（缺少当天的市场数据），无法对照",
                             "methods": found, "regression": reg})
    score_pct = markets.score_place(market, today).get(f["code"])  # outside the scored snapshot: the middle
    vd = judge.verdict(market, score_pct, price, iv, bear, bull, ratio, len(widened), b, dividend, cuts)
    fair, over, u, rating = vd["fair_relative"], vd["price_to_fair"], vd["uncertainty"], vd["rating"]
    if held:  # the value stands without the case's outcome; what the price does within the year turns on it
        rating, target, b, vd = status, None, b | {"target": None}, vd | {"expected_return": None}
    # the multiples beside the value (stage 49 (a)): computed, shown, averaged into nothing
    revenue = v["ttm"].get("revenue") or 0.0
    margin = k["ebit"] / revenue if k.get("ebit") is not None and revenue > 0 else None
    rows = [{"method": m, "family": "discounted" if m in ABSOLUTE else "market" if m in combine.MARKET_TODAY else "own",
             "value": x.get("value", x.get("target")), "low": (x.get("range") or (None, None))[0], "high": (x.get("range") or (None, None))[1]}
            for m, x in found.items() if m != main and x.get("value", x.get("target")) is not None]
    if reg.get("value") is not None:
        rows.append({"method": "regression", "family": "market", "value": reg["value"], "low": reg.get("low"), "high": reg.get("high")})
    oneoff.widen(rows, f.get("one_off"), {m: bool((found.get(m) or {}).get("forward")) for m in ("pe_peers", "evs_peers")})
    vo = combine.voice({r["method"]: r["value"] for r in rows if r["method"] in combine.MARKET_TODAY}, priced, margin)
    agree = vo is not None and bear / ratio <= vo["value"] <= bull / ratio
    d = found.get("dcf") or found.get("dcf_normal")
    ours = cagr(d["years"]["revenue"][4], v["ttm"]["revenue"], 5) if d else None
    rev = reverse(f, k, kind, cons, found, price) | {  # what the price a buyer pays assumes (R3: on the real price)
        "implied_return": implied(f, k, kind, cons, today, main),
        "needs": comparables.needs(f, k, d, price, k["comparables"].get("main")) if d else []}
    dispute = None
    if vo is not None and not agree:  # what the intrinsic value's model would need to reach the multiples' value
        need = reverse(f, k, kind, cons, found, vo["value"] * ratio, margin=True)
        dispute = disputed(kind, main, need, {"growth": ours, "margin": (d or {}).get("path", {}).get("margin", [None])[-1],
                                             "roe": (found.get(main) or {}).get("roe_term")}) | {"needs": need, "voice": vo}
    c_ = f["consensus"]
    street, few = street_target(f)
    lo, hi = cons.get("range") or (None, None)
    analysts = c_.get("analysts") or 0
    spread = (hi - lo) / 2 if lo is not None and hi is not None else None
    items = {"analysts": {"ok": analysts >= MIN_ANALYSTS and (spread is None or spread <= judge.LEVELS[0][1]), "analysts": analysts, "spread": spread},
             "history": {"ok": years(f) >= value.MOAT_YEARS, "years": years(f)},
             "range": {"ok": u["level_scenarios"] in ("low", "medium", "high"), "level": u["level_scenarios"]},
             "agreement": {"ok": agree, "voice": vo["value"] if vo else None}}
    fails = sum(not x["ok"] for x in items.values())
    confidence = "低" if fails >= 2 or out["late"] else "高" if fails == 0 else "中"
    sections = None
    if judge.exposed(f):  # China-based and listed abroad: the annual report says whether it runs through a VIE
        try:
            sections = texts.sections(market, f["code"], today)
        except Exception as e:
            log.warning("%s sections for the tail scenario: %s", code, e)
    seen = {"target": street, "upside": street / price - 1 if street else None, "ratings": c_.get("ratings") or c_.get("ratings_yahoo"),
            "analysts": c_.get("analysts"), "few": few, "ours_vs_street": target / street - 1 if street and target is not None else None,
            "implied": reverse(f, k, kind, cons, found, street, margin=True) if street and d else {}}  # what our DCF needs to
    # reach the street's 12-month target, brought back a year at the cost of equity less the dividend
    if seen["implied"] and street:
        seen["implied"] = reverse(f, k, kind, cons, found, street / (1 + k["cost_equity"] - dividend / price), margin=True)
    out |= {"main": main, "methods": found, "rows": rows, "group": group, "margin": margin, "regression": reg,
            "fcfe_payout": x["fcfe_payout"], "acts": acts, "scenarios": a["cases"], "widened": widened,
            "rating": rating, "reason": reason, "held": held, "confidence": confidence, "confidence_items": items, "uncertainty": u,
            "estimate": vd["estimate"], "place": vd["place"], "gap": vd["gap"], "members": vd["members"],
            "bands": {k_: CONFIG["rating"][k_] for k_ in ("buy_share", "sell_share")}, "dispute": dispute, "voice": vo,
            "fair_value": iv, "fair_relative": fair, "bear": bear, "bull": bull, "price_to_fair": over,
            "fair_excess": fair / price - 1, "market_view": {"company": iv / price, "market": ratio, "method": main},
            "target": target, "base": b, "expected_return": vd["expected_return"],
            "market_return": k["market_return"], "dividend_next": dividend, "reverse": rev, "sensitivity": sensitivity(f, k, found),
            "tail": [] if held else judge.tail(f, sections, fair, lambda x: judge.band(judge.estimate(market, score_pct, judge.share_below(
                x / price, cuts["gaps"]))["total"], cuts)[0], rating),
            "forecast_lag": judge.lag(f),  # the price far from where the consensus moved: page 1 says the implied
            # return may move with the forecasts (sluggish forecasts)
            "base_rates": base_rates(k["comparables"].get("today"), {"forecast": ours, "implied": rev.get("implied_growth_5y"),
                                                                     "street": seen["implied"].get("implied_growth_5y"),
                                                                     "multiples": ((dispute or {}).get("needs") or {}).get("implied_growth_5y")}),
            "forecast_growth_5y": ours, "street": seen, "drug": value.drug_maker(f),
            "screening": {kk: f["screening"].get(kk) for kk in ("rating", "fifth", "score_rank", "universe", "in_universe", "reason")}}
    return finish(out)


def base_rates(c: dict | None, rates: dict[str, float | None]) -> dict:
    """How often companies like it today (growth.group: the same model as the value) grew revenue this fast over the
    next 5 years."""
    return {"starts": c["starts"], "firms": c["firms"], "thin": c["thin"],
            "share_at_least": {name: growth.share_at_least(c, x) for name, x in rates.items()}} if c else {}


def year10_return(f: dict, k: dict, res: dict) -> dict:
    """The DCF's return on capital in year 10 (its NOPAT over today's invested capital plus the reinvestment of years
    1-9), beside the industry's (Damodaran's pre-tax operating margin x sales to capital, after the long-run tax): the
    Ginzu's check that the forecast's growth and margin are consistent with the capital it takes (stage 23)."""
    ic = value.capital_now(f, k) + sum(res["reinvestment"][:dcf.YEARS - 1])
    m, s2c = k.get("ind_margin"), k.get("ind_sales_to_capital")
    return {"roic10": res["nopat"][-1] / ic if ic > 0 else None,
            "roic_industry": m * s2c * (1 - k["tax_stable"]) if m is not None and s2c else None}


def forecast_lines(r: dict) -> list[str]:
    """The DCF's forecast as `research CODE --value` prints it (stage 47): every fiscal year of the consensus used and its
    source, the windows, the fade, the margins and the profit-to-cash reconciliation."""
    d, c, k = (r.get("methods") or {}).get("dcf") or (r.get("methods") or {}).get("dcf_normal"), r["consensus"], r["inputs"]
    if not d:
        return []
    p, f2, bn = d["path"], lambda xs: "/".join("-" if x is None else f"{x:.1%}" for x in xs), lambda x: "-" if x is None else f"{x / 1e9:,.2f}bn"
    how, est = p.get("growth_how") or {}, c.get("estimates") or {}
    years = "; ".join(f"FY{y} revenue {bn(x)} ({(c.get('revenue_source') or {}).get(y, '-')}), EPS {'-' if (c.get('eps_years') or {}).get(y) is None else f'{c['eps_years'][y]:.2f}'}"
                      + (f" ({est[y]:.0f} estimates)" if est.get(y) else "") for y, x in sorted((c.get("revenue_years") or {}).items()))
    out = [f"  forecast years: {years or 'none'}",
           f"  windows from {c.get('from')}: {p['consensus_years']} with revenue and profit forecasts, margins {f2(p['margin'][:p['consensus_years']])} "
           f"(EPS-growth check {f2(p.get('eps_check') or [])})"]
    if how.get("from") == "forecast":
        out.append(f"  after the forecasts: the economy's growth, to {d['g']:.2%} by the tenth fiscal year, and what companies kept of a gap like the last "
                   f"forecast fiscal year's growth ({how['start']:.1%}, {how['spell']} years running) over it; growth by year {f2(p['growth'])}")
    else:
        out.append(f"  no forecast of the year in progress: from {how.get('start', 0):.1%} (latest trend, or a normal year's economy), its gap over the "
                   f"economy's growth faded as companies' have, to {d['g']:.2%} by year 10; growth by year {f2(p['growth'])}")
    out.append(f"  margins {f2(p['margin'])}: towards {p['target_margin']:.1%} ({p['margin_source']}), the share of the gap kept 5 years on held to "
               f"year 10; sales to capital {d['sales_to_capital']:.2f} ({d['s2c_source']}); year-10 ROIC "
               f"{'-' if d.get('roic10') is None else f'{d['roic10']:.1%}'} (industry {'-' if d.get('roic_industry') is None else f'{d['roic_industry']:.1%}'})")
    y, x, cf = d["years"], p.get("released"), r.get("cash_flows") or {}
    per = lambda v: v / k["shares"] / k["fx"]
    out.append("  profit to cash (year: revenue, operating profit, after tax, reinvestment [sales-to-capital rule], free cash flow, per share): "
               + "; ".join(f"{t + 1}: {bn(y['revenue'][t])}, {bn(y['ebit'][t])}, {bn(y['nopat'][t])}, {bn(y['reinvestment'][t])} [{bn(y['rule'][t])}], "
                           f"{bn(y['fcff'][t])}, {per(y['fcff'][t]):.2f}" for t in (0, 1, 2, 4, 9)))
    out.append(f"  trailing year: operating cash flow {bn(cf.get('ocf'))}, capital spending {bn(cf.get('capex'))} against depreciation {bn(cf.get('da'))}; "
               + (f"own record of net investment over revenue {f2(x['shares'])} ({x['years'][0]}-{x['years'][-1]}): reinvestment the mean of the rule's and its last 5 years' median "
                  f"{x['start']:.1%} of revenue times the share companies kept after growth slowed, {f2(x['record'])} by year" if x else
                  "under 5 years of invested capital: the sales-to-capital rule alone"))
    out.append("  capacity and pipeline: plants, working capital and businesses bought enter as invested capital (sales to capital "
               "and the record above); research, research bought outright (expensed when bought) and share-based pay are "
               "inside operating profit on the reported basis, so none is counted twice and pay's dilution isn't taken again")
    return out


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
        own = (r.get("market_view") or {}).get("company")
        lines.append(f"  market: value over price, centre {mk.get('centre') or 0:.2f} (value-weighted median; ratio of sums {mk['ratio']:.2f}; "
                     f"{mk['valued']} of {mk['members']} members, {mk['covered']:.0%} of their value, snapshot {mk['snapshot']}); this stock "
                     f"{'-' if own is None else f'{own:.2f}'}")
    if r.get("provisional"):
        lines.append(f"  provisional (暂定): results {r['provisional']['date']} ({r['provisional']['title'] or 'next earnings date'}) after the figures of {r['provisional']['period']}")
    if r.get("released"):
        x = r["released"]
        lines.append(f"  latest results ({x['source']}, released {x['date']}, quarter to {x['period']}): trailing {', '.join(x['figures'])} "
                     f"from the release; {', '.join(x['doubt'])} stay the filed {x['filed']}'s")
    if r.get("late"):
        lines.append(f"  LATE FILING: {r['late']['title']} ({r['late']['date']}), the report isn't filed: off the lists, confidence 低")
    if r.get("fair_value") is None:
        return "\n".join(lines + [f"  {r.get('reason')}"] + forecast_lines(r))
    u, main = r["uncertainty"], r["main"]
    lines.append(f"  intrinsic value ({NAMES.get(main, main)}) {r['fair_value']:.2f} (range {r['bear']:.2f} / {r['bull']:.2f}), "
                 f"against its market {r['fair_relative']:.2f} ({r['gap']:.2f}x the price; {u['level']}, scenarios {u['level_scenarios']}, "
                 f"widened by {r['widened'] or 'nothing'}; group {r['group']})")
    e = r["estimate"]
    lines.append(f"  ranked {r['place']:.0%} of {r['members']} members up: estimate {e['total']:+.2%} = score at {e['at']['score']:.0%} x "
                 f"{e['weights']['score']:.3f} ({e['parts']['score']:+.2%}) + value gap at {e['at']['gap']:.0%} x {e['weights']['gap']:.3f} "
                 f"({e['parts']['gap']:+.2%}); 买入 the top {r['bands']['buy_share']:.0%}, 卖出 the bottom {r['bands']['sell_share']:.0%}")
    ci = r["confidence_items"]
    lines.append(f"  confidence {r['confidence']}: " + ", ".join(f"{key} {'ok' if x['ok'] else 'NO'}" for key, x in ci.items())
                 + f" (analysts {ci['analysts']['analysts']}, spread {pct(ci['analysts']['spread'])}, {ci['history']['years']} years)")
    for x in r["rows"]:
        span = f"{x['low']:.2f}-{x['high']:.2f}" if x.get("low") is not None and x.get("high") is not None else "-"
        lines.append(f"  beside: {NAMES.get(x['method'], x['method']):<36} {x['family']:<10} {x['value']:>9.2f}  range {span}")
    vo, dp = r.get("voice"), r.get("dispute")
    if vo:
        two = lambda x: "-" if x is None else f"{x:.2f}"
        lines.append(f"  multiples as one voice {vo['value']:.2f} (closest {two(vo['peers'])}, regression {two(vo['regression'])}): "
                     + ("inside the value's range" if not dp else f"outside: in dispute {dp['assumption']}"))
    t = r.get("target")
    lines.append(f"  12-month target {'-' if t is None else f'{t:.2f}'}: {judge.base_line(r['base'])}; expected {pct(r['expected_return'])} "
                 f"vs market {r['market_return']:.1%}")
    rv = r["reverse"]
    lines.append(f"  implied return {'-' if rv.get('implied_return') is None else f"{rv['implied_return']:.2%}"} against a required "
                 f"{k['cost_equity']:.2%}")
    d, c = r["methods"].get("dcf") or r["methods"].get("dcf_normal"), r["consensus"]
    lines += forecast_lines(r)
    if d:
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
    for x in r["acts"]["block"] + r["acts"]["widen"]:
        lines.append(f"  check: {x['check']}: {x['why']}")
    for x in r["tail"]:
        lines.append(f"  tail: {x['risk']} value {x['value']} breakeven {x['breakeven']}")
    lines.append(f"  reverse: growth {pct(rv.get('implied_growth_5y'))}" + (f", WACC {rv['implied_wacc']:.1%}" if rv.get("implied_wacc") else "") + (f", margin {rv['implied_margin']:.1%}" if rv.get("implied_margin") is not None else "") + (f"; implied ROE {rv['implied_roe']:.1%}, implied COE "
                 f"{rv['implied_cost_equity']:.1%}" if rv.get("implied_roe") else "") + (f"; dividend growth {pct(rv['implied_dividend_growth_5y'])}"
                 if rv.get("implied_dividend_growth_5y") is not None else "") + f"; base rates {r['base_rates'].get('share_at_least')}")
    s = r["street"]
    lines.append(f"  street: target {s['target']} ({pct(s['upside'])}), ours vs street {pct(s['ours_vs_street'])}, {s['ratings']};"
                 f" screening {r['screening'].get('rating') or r['screening'].get('fifth') or r['screening'].get('reason')}")
    return "\n".join(lines)
