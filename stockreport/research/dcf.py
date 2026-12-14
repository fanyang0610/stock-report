"""The valuation math (PLAN.md "Valuation and target price"), plain functions on numbers so pytest checks them against
published examples: the cost of capital (debt cost from the interest-cover rating table), Damodaran's 10-year FCFF model in the structure of his "simple Ginzu" spreadsheet,
its reverse (the growth today's price assumes), the excess-return model and justified P/B for financial firms, the
two-stage dividend discount model, and the sensitivity grid."""

import math

YEARS = 10
MOVED = 5  # the year a long-run level is reached: the simple Ginzu's default year of margin convergence


def wacc(equity: float, debt: float, cost_equity: float, cost_debt: float, tax: float) -> float:
    total = equity + max(debt, 0)
    return (equity * cost_equity + max(debt, 0) * cost_debt * (1 - tax)) / total


def spread(cover: float | None, table: list[dict]) -> tuple[str, float]:
    """The synthetic rating and default spread for an interest cover (EBIT / interest expense), Damodaran's table
    (rows with low, high, rating, spread). No interest expense: the top row."""
    if cover is None:
        best = max(table, key=lambda r: r["high"])
        return best["rating"], best["spread"]
    below = [r for r in table if r["low"] <= cover]  # the bands' bounds leave gaps (4.249999 / 4.25): the band started
    row = max(below, key=lambda r: r["low"]) if below else min(table, key=lambda r: r["low"])
    return row["rating"], row["spread"]


def steps(start: float, end: float) -> list[float]:
    """Years 1-5 at start, then equal steps to end in year 10 (the simple Ginzu's path for growth after year 5, the
    tax rate and the cost of capital)."""
    return [start] * 5 + [start + (end - start) / 5 * k for k in range(1, 6)]


def fcff(revenue0: float, growth: list[float], margin: list[float], tax: list[float], sales_to_capital: list[float],
         cost: list[float], g_term: float, wacc_term: float, ronic: list[float], tax_term: float, nol: float = 0.0,
         earned: list[tuple[float, float]] | None = None, record: list[float] | None = None, start: float | None = None) -> dict:
    """Value of the operating assets: ten years of free cash flow to the firm, then the stable period growing at
    g_term (terminal). Reinvestment is next year's revenue change over the sales-to-capital ratio (one year's lag,
    Ginzu's default); in the stable period it is g / the return on new capital of NOPAT: `ronic` for the years excess
    returns last, then the cost of capital (growth adds no value). A tax loss carried forward shields operating income
    until used. `earned`: the first years' (revenue, operating income) as forecast, while the paths describe a normal
    year (a cyclical's consensus years: their income above or below normal is residual income, Damodaran's
    normalization; the reinvestment and the later years follow the normal path, so a price-driven peak takes no
    capital it won't keep). From the last of them (`start`, the trailing year's, without any) the operating income moves to
    the normal path's in equal steps by year MOVED (stage 53: until then in one, 兖矿能源's from 42bn to 55bn and Baker
    Hughes' from 4.0bn to 1.1bn in a year). `record`: the share of each year's revenue its
    own record says it goes on investing (value.released); the reinvestment is then the mean of it and the
    sales-to-capital rule's, two forecasts of one figure (stage 53; which of them is nearer isn't known beforehand:
    Bates and Granger, 1969). Measured on what companies went on to invest (backtest/forecast.py `invested`), the mean's
    median miss is the smallest in CN and the US (HK's is the record's alone);
    `rule`: the sales-to-capital rule's reinvestment beside it."""
    rev = [revenue0]
    for g in growth:
        rev.append(rev[-1] * (1 + g))
    rev_term = rev[YEARS] * (1 + g_term)
    ebit = [rev[t] * margin[t - 1] for t in range(1, YEARS + 1)]
    nopat, left = [], nol
    for e, t in zip(ebit, tax):
        nopat.append(e if e <= 0 or e < left else e - (e - left) * t)
        left = left - e if e < 0 else max(left - e, 0)
    nxt = rev[2:] + [rev_term]
    rule = [(nxt[t] - rev[t + 1]) / sales_to_capital[t] for t in range(YEARS)]
    reinvest = [(r + x * v) / 2 for r, x, v in zip(rule, record, rev[1:])] if record else list(rule)
    shown = rev[1:]
    for t, (r, e) in enumerate(earned or []):
        shown[t], ebit[t] = r, e
    n = len(earned or [])
    last = ebit[n - 1] if n else start
    for t in range(n if earned is not None and last is not None else MOVED, MOVED - 1):
        ebit[t] = last + (ebit[MOVED - 1] - last) * (t + 1 - n) / (MOVED - n)
    for t in range(MOVED - 1 if earned is not None else 0):
        nopat[t] = ebit[t] if ebit[t] <= 0 else ebit[t] * (1 - tax[t])
    flows = [n - r for n, r in zip(nopat, reinvest)]
    factor, disc = 1.0, []
    for c in cost:
        factor /= 1 + c
        disc.append(factor)
    tv = terminal(rev_term * margin[-1] * (1 - tax_term), g_term, wacc_term, ronic)
    pv = sum(f * d for f, d in zip(flows, disc))
    return {"revenue": shown, "ebit": ebit, "nopat": nopat, "reinvestment": reinvest, "rule": rule, "fcff": flows, "discount": disc,
            "terminal_value": tv, "pv_terminal": tv * disc[-1], "pv_flows": pv, "operating": pv + tv * disc[-1]}


def terminal(nopat: float, g: float, cost: float, ronic: list[float]) -> float:
    """The stable period's value a year before `nopat` (year 11's) is earned, in Morningstar's last two stages: the
    years excess returns last, each new unit of capital earning that year's `ronic` (growth g takes g / RONIC of
    NOPAT), then a return on new capital equal to the cost of capital, whose value is NOPAT / cost at any growth
    (Koller's value-driver formula, RONIC = WACC). With no excess years it is the Ginzu's NOPAT (1 - g / WACC) / (WACC -
    g) for g > 0."""
    pv, n, factor = 0.0, nopat, 1.0
    for r in ronic:
        factor /= 1 + cost
        pv += n * (1 - g / r if g > 0 else 1.0) * factor
        n *= 1 + g
    return pv + (n / cost if g > 0 else n / (cost - g)) * factor


STEP, LIMIT = 0.005, 1 / 9  # stable growth +0.5 point may raise the terminal value by at most 1/9: the investment-
# research skill's tools/terminal_value.py check ("g 只要再加 0.5pct", its 5-point r - g floor) for a perpetuity of
# a fixed payout, where 0.005 / (r - g - 0.005) <= 1/9 is r - g >= 5 points


def tested_growth(tv, g_max: float, g_min: float = 0.0) -> float:
    """The highest stable growth up to `g_max` (the riskless rate: Damodaran's cap) at which `tv(g)`, a terminal value
    as a function of growth, passes the sensitivity test; `g_min` when none does."""
    def ok(g):
        a, b = tv(g), tv(g + STEP)
        return a > 0 and b > 0 and b / a - 1 <= LIMIT
    if ok(g_max):
        return g_max
    if not ok(g_min):
        return g_min
    lo, hi = g_min, g_max
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if ok(mid) else (lo, mid)
    return lo


def equity_value(operating: float, debt: float, cash: float, nonop: float = 0.0, options: float = 0.0, pref: float = 0.0,
                 outside: float = 0.0) -> float:
    """The operating assets' value plus cash and the stakes valued apart, less the claims ahead of common holders: debt,
    preferred stock and perpetual securities booked as equity (`pref`, at carrying value), then the part of the
    group's equity that other owners of its subsidiaries hold (`outside`, value.minorities)."""
    return (operating - debt - pref + cash + nonop) * (1 - outside) - options


def solve(f, target: float, low: float, high: float, tol: float = 1e-7) -> float | None:
    """x in [low, high] with f(x) = target for an increasing f, by bisection; None when the target is outside."""
    if not f(low) <= target <= f(high):
        return None
    for _ in range(200):
        mid = (low + high) / 2
        if f(mid) < target:
            low = mid
        else:
            high = mid
        if high - low < tol:
            break
    return (low + high) / 2


def justified_pb(roe: float, cost_equity: float, g: float) -> float:
    """Gordon growth on book equity: P/B = (ROE - g) / (COE - g)."""
    return (roe - g) / (cost_equity - g)


def implied_cost_equity(roe, pb, g):
    """The cost of equity a price implies, the justified P/B solved for COE: g + (ROE - g) / (P/B) (works on numbers
    and pandas Series)."""
    return g + (roe - g) / pb


def excess_return(book0: float, roe: list[float], growth: list[float], cost: list[float], fade: list[float],
                  cost_term: float, g_term: float) -> dict:
    """Equity value = book + the present value of each year's excess return (ROE - COE) x opening book (Damodaran,
    "Investment Valuation", ch. 21), the book growing at `growth` with the rest of the profit paid out; then the stable
    period. Stage 20, one rule for both forms (a test values it as plain cash flows to equity too): the book grows on the growth path, as capital follows revenue in fcff, and the year-10 ROE stays on
    the book in place, new capital earning `fade` (the moat's returns on new capital), then the cost (terminal)."""
    book, factor, pv, rows = book0, 1.0, 0.0, []
    for r, g, c in zip(roe, growth, cost):
        excess = (r - c) * book
        factor /= 1 + c
        pv += excess * factor
        rows.append({"book": book, "roe": r, "excess": excess, "payout": 1 - g / r if r > 0 else None})
        book *= 1 + g
    term = terminal(roe[-1] * book, g_term, cost_term, fade) - book
    return {"value": book0 + pv + term * factor, "pv_excess": pv, "pv_terminal": term * factor, "book_end": book, "years": rows}


def ddm(dividends: list[float], cost: float, g_term: float) -> float:
    """Dividend discount: the dividends of the years given, then growing at g_term for ever."""
    years = len(dividends)
    return sum(d / (1 + cost) ** (t + 1) for t, d in enumerate(dividends)) + \
        dividends[-1] * (1 + g_term) / (cost - g_term) / (1 + cost) ** years


def grown(first: float, growth: list[float]) -> list[float]:
    """A first year's amount, then each later year's at its growth."""
    out = [first]
    for g in growth:
        out.append(out[-1] * (1 + g))
    return out


def grid(value, costs: list[float], growths: list[float]) -> list[list[float | None]]:
    """value(cost shift, growth shift) over a grid; None where the cost doesn't exceed the growth."""
    out = []
    for c in costs:
        row = []
        for g in growths:
            try:
                v = value(c, g)
            except ZeroDivisionError:
                v = None
            row.append(v if v is not None and math.isfinite(v) else None)
        out.append(row)
    return out
