"""Stage 41 (PLAN.md "Rating"): one range, one rating and one 12-month target from every method whose error was measured
for the company's group (findings V7 and V8).
- Each method's 12-month value: what the next 12 months' figures support a year from now (a value today rolled forward
  at the cost of equity less the dividend yield, Morningstar's convention; rating.methods); a discounted one over the
  market's own value over price (stage 39), a multiple as the market price it is. A value below 0 counts as 0 (limited
  liability).
- Its range: the middle half of its measured error in its group (ln(value / price) of the development companies like it,
  backtest/combine.py; the regression's since stage 40): value x e^-q75 to value x e^-q25. A discounted method's range
  also takes in its own scenarios (the comparable paths, the analysts' range, the moat): the wider of the two each side.
  A method whose group's error wasn't measured, or failed stage 40's limits (fewer than 10 companies, a median outside
  Morningstar's narrowest band, a middle half wider than its widest), is shown and doesn't count.
- Its estimate: value x e^-q50, its measured median bias in its group taken out (2026-12-04, the live test of 腾讯's own
  P/E: 532 shown against its own range of 329-511, its group's median +22%). Bates and Granger's combination is of
  unbiased estimates, and a bias the range already allows for would otherwise stay in the target alone. The method's
  own figure is kept as `uncorrected` and the report shows both.
- Families: methods that share an estimate are one source of evidence, not two. Discounted (one discount rate, one
  forecast and one market ratio: only the type's main discounted method counts, the one each member was measured on),
  the market today (the closest companies' multiple and the regression: other companies' prices on the same day) and
  its own history (its own past multiples). The reported figures every method reads (the trailing profit, the book) are
  facts, not estimates.
- Weights: each counting method's the inverse of its measured variance (the middle half over 1.349, a normal sigma: Bates
  and Granger's combination of independent estimates); a family weighs as its best member (methods that move together
  add no information: as if perfectly correlated), shared by its members in proportion to theirs.
- The combination: the weighted average of the values and of the ranges' ends, in levels, so a method falling toward 0
  moves the result smoothly and nothing switches on or off at a line (a near-zero DCF counts at its value and its weight).
  Averaging the ends is exact when the methods' errors move together and wider than needed when they don't: never
  narrower than the evidence.
- Lines: a P/E needs a profit and EV/Sales doesn't, so P/E methods take their weight in proportion to the margin up to
  TAPER and EV/Sales the rest: the operating margin, as measured, or the margin of the profit the P/E reads where that is
  lower (the trailing net profit for its own history's; the trailing or the forward one for the closest companies'); the group its errors are read in moves from
  its size group to the loss group over the same net margin (loss_share), as the regression's loss flag does; a cyclical turning into a growth company (value.cycle_share) takes the operating
  methods' weight in proportion as its DCF takes the growing business's path.
- The rating: Morningstar's two-sided table on the combined value (judge.uncertainty and view: the level from the range,
  an earnings red flag one level up) and the price outside the combined range, both against the market's return. 买入
  and 卖出 also need two families or more and every one on the same side of its own value: else 持有, said. 不评级
  without a counting method or when the range is wider than the table's widest level (half of it over WIDEST of the
  value: no row of the table fits).
- Confidence: 高 when every family's own range gives the same rating, 低 when they disagree or only one family counts,
  中 otherwise.
- Near a profit of 0 a method's weight moves with its groups' shares, but whether the company is rated and which
  families agree is decided by the methods measured for at least COVER of its groups, so a family of 0.1% weight
  doesn't decide either."""

import math

from stockreport.research import judge, relative

FAMILY = {"dcf": "discounted", "dcf_normal": "discounted", "excess_return": "discounted", "pb_roe": "discounted",
          "ddm": "discounted", "pe_peers": "market", "evs_peers": "market", "regression": "market",
          "pe_own": "own", "pb_own": "own", "pe_normal": "own", "yield_own": "own"}
FAMILY_NAMES = {"discounted": "折现估值", "market": "同类公司今天的价格", "own": "自身历史倍数"}
PE = {"pe_peers", "pe_own"}
SIGMA = 1.349  # a normal distribution's middle half over its standard deviation
WIDEST = judge.LEVELS[-1][1]  # Morningstar's widest level: a 75% discount for 5 stars
# ln(value / price) of the development companies in each group the limits leave (backtest/combine.py `spreads`; the
# regression's are relative.ERRORS): the 25th, 50th and 75th percentile and the number of companies.
SPREADS = {
    "discounted": {
        "cn|0": {"1-50": (-0.47, -0.12, 0.53, 24)},
        "cn|1": {"1-50": (-0.43, 0.0, 0.28, 26)},
        "hk|0": {"1-50": (-0.6, -0.11, 0.25, 30), "51-200": (-0.52, 0.06, 0.61, 92)},
        "hk|1": {"1-50": (-0.33, -0.1, 0.08, 20)},
        "us|0": {"51-200": (-0.37, 0.03, 0.53, 97), "201+": (-0.63, -0.02, 0.43, 280)},
        "us|1": {"1-50": (-0.13, 0.09, 0.15, 28), "51-200": (-0.17, -0.01, 0.26, 21)},
    },
    "evs_peers": {
        "cn|0": {"1-50": (-0.58, -0.11, 0.22, 24), "51-200": (-0.44, -0.18, 0.25, 84), "201+": (-0.26, 0.1, 0.49, 282)},
        "hk|0": {"51-200": (-0.53, 0.04, 0.53, 91)},
        "us|0": {"51-200": (-0.53, -0.18, 0.25, 94), "201+": (-0.25, 0.08, 0.44, 276)},
    },
    "pb_own": {
        "cn|0": {"1-50": (-0.09, 0.1, 0.37, 20), "51-200": (-0.33, 0.0, 0.25, 58), "201+": (0.01, 0.16, 0.36, 145), "loss": (-0.37, -0.17, 0.03, 15)},
        "hk|0": {"1-50": (-0.17, 0.22, 0.39, 32), "51-200": (-0.08, 0.22, 0.46, 105), "loss": (-0.23, 0.1, 0.47, 36)},
        "us|0": {"1-50": (-0.38, -0.17, -0.0, 30), "51-200": (-0.24, -0.07, 0.08, 95), "201+": (-0.19, -0.0, 0.19, 181), "loss": (-0.24, -0.01, 0.14, 31)},
        "us|1": {"1-50": (-0.05, 0.04, 0.24, 24), "51-200": (-0.07, 0.12, 0.22, 20)},
    },
    "pe_own": {  # by the fifth of its profit now over its window's (CUTS), not by size: stage 42b
        "cn|0": {"1": (-0.48, -0.15, -0.04, 45), "2": (-0.12, 0.06, 0.2, 38), "3": (-0.03, 0.16, 0.3, 40), "4": (-0.05, 0.1, 0.36, 41)},
        "hk|0": {"2": (-0.04, 0.18, 0.37, 64), "3": (0.04, 0.22, 0.48, 58)},
        "hk|1": {"1": (-0.38, -0.18, 0.05, 10), "2": (0.12, 0.22, 0.34, 12)},
        "us|0": {"2": (-0.19, -0.03, 0.08, 107), "3": (-0.17, 0.0, 0.14, 100), "4": (-0.07, 0.14, 0.34, 112)},
        "us|1": {"1": (-0.32, -0.16, 0.12, 15), "2": (-0.06, 0.02, 0.27, 20)},
    },
    "pe_peers": {
        "cn|0": {"1-50": (-0.29, 0.02, 0.36, 24), "51-200": (-0.3, 0.02, 0.19, 82), "201+": (-0.34, 0.02, 0.27, 272)},
        "hk|0": {"1-50": (-0.5, -0.11, 0.12, 26), "51-200": (-0.34, -0.06, 0.24, 87), "201+": (-0.34, 0.02, 0.32, 66)},
        "us|0": {"51-200": (-0.28, -0.08, 0.16, 94), "201+": (-0.17, 0.04, 0.34, 277), "loss": (-0.44, -0.09, 0.23, 11)},
    },
}
# The own P/E's error grows with the profit's growth over the months its median is taken from (stage 42, rank +0.5): the
# past multiple priced growth that is now in the profit. Its error is measured by the fifth of the profit now over the
# median of the positive trailing profits in those months (WINDOW, at least LEAST of them; backtest/combine.py `own_growth`):
# the bounds between the fifths on the development rows of each market, both forms, the slowest first.
CUTS = {"cn": (0.99, 1.17, 1.4, 1.78), "hk": (0.82, 1.04, 1.25, 1.63), "us": (0.95, 1.11, 1.32, 1.74)}
WINDOW, LEAST = 60, 36  # months, as the own multiples' median (rating.LEAST)
TAPER = {"cn": 0.05, "hk": 0.06, "us": 0.09}  # the operating margin from which a P/E takes its full weight: the top of the
# lowest fifth, where the closest P/E's error is EV/Sales' and above which it is lower (backtest/combine.py `margins`)


SIZES = ["1-50", "51-200", "201+", "loss"]


def size(group: str | None) -> str | None:
    """The regression's group (relative.size_group) as the other methods are measured: the ten largest of a form with
    the next forty, since ten members, a third of them held out, never make the ten companies a group needs."""
    return "1-50" if group in ("1-10", "11-50") else group


def window_ratio(now: float | None, profits: list) -> float | None:
    """The profit now over the median of the positive profits in its window (at least LEAST of them), else None."""
    pos = [x for x in profits if x is not None and x == x and x > 0]
    if now is None or not now == now or now <= 0 or len(pos) < LEAST:
        return None
    pos.sort()
    mid = len(pos) // 2
    return now / (pos[mid] if len(pos) % 2 else (pos[mid - 1] + pos[mid]) / 2)


def fifth(market: str, ratio: float | None) -> int | None:
    """Its fifth of CUTS (1 the slowest growth)."""
    return None if ratio is None or market not in CUTS else 1 + sum(ratio > c for c in CUTS[market])


def measured(method: str, market: str, financial: bool, group: str | None, fifth: int | None = None) -> tuple | None:
    if method == "regression":
        return relative.ERRORS.get((market, financial), {}).get(group)
    key = "discounted" if FAMILY.get(method) == "discounted" else method
    if method == "pe_own":  # its profit's fifth, where it has a profit (the loss group stays a group)
        group = group if group == "loss" else str(fifth) if fifth else None
    return SPREADS.get(key, {}).get(f"{market}|{int(financial)}", {}).get(size(group))


def loss_share(market: str, profit: float | None, revenue: float | None) -> float:
    """How far a company is a loss-maker, 0 to 1: 1 with a loss (or no profit figure), falling to 0 as its net margin
    rises to TAPER, so the group its errors are read in and the regression's loss flag move together with the P/E's
    weight and nothing steps where the profit crosses 0."""
    if profit is None or profit < 0:
        return 1.0
    return min(max(1 - profit / revenue / TAPER.get(market, math.inf), 0.0), 1.0) if revenue and revenue > 0 else 0.0


def share(method: str, market: str, margin: float | None) -> float:
    """The part of its weight a multiple keeps at this operating margin: a P/E fades to 0 as the margin falls to 0."""
    if method not in PE and method != "evs_peers":
        return 1.0
    s = min(max((margin or 0.0) / TAPER.get(market, math.inf), 0.0), 1.0) if margin is not None else 0.0
    return s if method in PE else 1 - s


def rows(values: dict[str, float], market: str, financial: bool, groups: dict[str | None, float],
         margins: dict[str, float | None], discounted: str | None, cases: tuple[float, float] | None,
         blend: dict[str, float] | None = None, fifths: dict[str, int | None] | None = None) -> list[dict]:
    """Each method's 12-month value, range, family and weight (0: shown, not counted, with why). `groups`: the groups its
    errors are read in with their shares (its size group and the loss group, loss_share): each group's inverse variance
    and range, in proportion to its share, from the groups where the method was measured; the own P/E's, its profit's
    fifth (`fifths`) in place of the size group. `margins`: the operating margin ("operating") and, for a P/E, the
    margin it reads where that is lower."""
    out, fifths = [], fifths or {}
    for m, target in values.items():
        x, fam = max(target, 0.0), FAMILY.get(m)
        es = [(w, e) for g, w in groups.items() if w > 0 and (e := measured(m, market, financial, g, fifths.get(m)))]
        part = share(m, market, margins.get(m, margins.get("operating"))) * (blend or {}).get(m, 1.0)
        at = sum(w for w, _ in es)
        low, high = (sum(w * x * math.exp(-e[2]) for w, e in es) / at, sum(w * x * math.exp(-e[0]) for w, e in es) / at) if es else (None, None)
        mid = sum(w * x * math.exp(-e[1]) for w, e in es) / at if es else x  # its median bias out: inside its own range
        if m == discounted and cases:
            low, high = (min(low, cases[0]), max(high, cases[1])) if es else cases
        why = None if es else "growth" if fifths.get(m) else "group"  # its error wasn't measured for companies like this
        # one, or failed the limits (the own P/E: for its profit's fifth)
        if fam == "discounted" and m != discounted:
            why = "shared"  # the same rate, forecasts and market ratio as the main discounted method
        elif es and part <= 0:
            why = "margin" if m in PE else "margin_high" if m == "evs_peers" else "type"  # a P/E at a margin too low, EV/Sales at one high enough for a P/E
        precision = sum(w * SIGMA ** 2 / (e[2] - e[0]) ** 2 for w, e in es if e[2] > e[0])  # a group it wasn't measured in adds none
        out.append({"method": m, "family": fam, "target": mid, "uncorrected": x, "low": low, "high": high,
                    "sigma": (at / precision) ** 0.5 if precision else None, "share": part, "cover": at,
                    "raw": part * precision if not why else 0.0, "why": why})
    best = {}
    for r in out:
        if r["raw"] > 0:
            best.setdefault(r["family"], []).append(r["raw"])
    total = sum(max(w) for w in best.values())
    for r in out:
        ws = best.get(r["family"])
        r["weight"] = max(ws) * r["raw"] / sum(ws) / total if r["raw"] > 0 else 0.0
    return out


def mean(rs: list[dict]) -> dict | None:
    w = sum(r["weight"] for r in rs)
    if not w > 0:
        return None
    avg = lambda key: sum(r["weight"] * r[key] for r in rs) / w
    return {"value": avg("target"), "low": avg("low"), "high": avg("high"), "weight": w}


COVER = 0.5  # a method decides (whether the company is rated, which families agree) where it is measured for more of
# the company's groups than not: near a profit of 0 a method of the size group alone weighs in the value with its share
# but, with a share near 0, doesn't rate the company alone nor make a second family


def rate(rs: list[dict], price: float, dividend: float, market_return: float, widen: bool) -> dict:
    """The combined value and range, the rating before the blocks, its state and confidence, and each family's view."""
    counting = [r for r in rs if r["weight"] > 0]
    deciding = [r for r in counting if r.get("cover", 1.0) >= COVER]
    total = mean(counting)
    if total is None or not deciding:
        return (total or {}) | {"rating": "不评级", "state": "no_method"}
    v, m = total["value"], market_return
    u = judge.uncertainty(v, total["low"], total["high"], widen, m)
    out = total | {"uncertainty": u, "gap": judge.gap(v, price, dividend, m) if v > 0 else -math.inf}
    if u["scenario_half_range"] > WIDEST:
        return out | {"rating": "不评级", "state": "too_wide"}
    fams = {}
    for name in dict.fromkeys(r["family"] for r in deciding):
        x = mean([r for r in deciding if r["family"] == name])
        g = judge.gap(x["value"], price, dividend, m)
        own = judge.uncertainty(x["value"], x["low"], x["high"], widen, m) if x["value"] > 0 else None
        fams[name] = x | {"gap": g, "view": judge.view(g, own, m) if own else "卖出",
                          "side": "买入" if g > 0 else "卖出"}
    first = judge.view(out["gap"], u, m) if v > 0 else "卖出"
    outside = {"买入": judge.gap(total["low"], price, dividend, m) > 0, "卖出": judge.gap(total["high"], price, dividend, m) < 0}
    rating, state = first, "resolved"
    if first in outside and not outside[first]:
        rating, state = "持有", "inside"  # the table's margin reached, the price still inside the range
    elif first in outside and len(fams) < 2:
        rating, state = "持有", "one_family"  # one family alone would buy or sell: no target (rating.build)
    elif first in outside and any(x["side"] != first for x in fams.values()):
        rating, state = "持有", "unresolved"
    views = {x["view"] for x in fams.values()}
    confidence = "低" if state in ("one_family", "unresolved") or len(fams) < 2 else "高" if views == {rating} else "中"
    return out | {"rating": rating, "first": first, "state": state, "confidence": confidence, "families": fams}
