"""How long a company's advantages last, measured in the screening's history tables (today's listings, so survivors:
persistence above the median and recovery below it are overstated; CN's tables also hold the delisted A-shares since
stage 27, cn_dead): margins against their own median, revenue growth above its size fifth's, returns above their cost.
backtest/persistence.py prints the full measurement; value.py uses the rates PLAN.md's rules name (margin_fade,
margin_keep, excess_keep). Only that script reads growth_shares now: growth is growth.py's, for a company (stage 38) and
so for each member of its market (stage 39)."""

import os
from functools import lru_cache

import numpy as np
import pandas as pd

from stockreport.config import CONFIG, DATA
from stockreport.research import damodaran

MIN_GAP = 0.03  # a margin 3 points or more from its median: smaller gaps are noise around it
MARGIN_NAME = {"us": "operating margin", "cn": "扣非 net margin", "hk": "net margin"}
COUNTRY = {"cn": "China", "hk": "Hong Kong", "us": "United States"}


def complete(p: pd.DataFrame) -> pd.DataFrame:
    """Years with at least half the previous year's companies (the newest year is partial until reports are in)."""
    n = p.notna().sum()
    return p.loc[:, [c for i, c in enumerate(p.columns) if i == 0 or n[c] >= n.iloc[i - 1] / 2]]


def wide(t: pd.DataFrame, col: str) -> pd.DataFrame:
    return complete(t.drop_duplicates(["code", "year"], keep="last").pivot(index="code", columns="year", values=col).sort_index(axis=1))


@lru_cache(maxsize=1)
def cn_dead() -> pd.DataFrame | None:
    """The delisted A-shares' yearly revenue, net profit and ROE (backtest/dead.py cn-annual, from Baostock; stage 27),
    which the survivors-only tables leave out; None when not fetched. Baostock has no 扣非 profit: net profit stands in
    for it on the margin table."""
    path = DATA / "history" / "cn_dead_annual.csv.gz"
    return pd.read_csv(path, dtype={"code": str}) if path.exists() and os.environ.get("SURVIVORS_ONLY") != "1" else None


@lru_cache(maxsize=3)
def margin_table(market: str) -> pd.DataFrame:
    """Margin per company and fiscal year: US operating income over revenue; CN 扣非 profit over revenue and HK profit
    over revenue (the CN and HK tables carry no operating profit)."""
    h = DATA / "history"
    if market == "us":
        t = pd.read_csv(h / "us_annual.csv.gz", dtype={"code": str}, usecols=["code", "fy_end", "revenue", "op_income"])
        t = t.assign(year=t["fy_end"].str[:4], m=t["op_income"] / t["revenue"].where(t["revenue"] > 0))
    elif market == "cn":
        a = pd.read_csv(h / "cn_annual.csv.gz", dtype={"code": str}, usecols=["code", "period", "revenue"])
        d = pd.read_csv(h / "cn_deduct.csv.gz", dtype={"code": str}, usecols=["code", "period", "deduct"])
        if (dead := cn_dead()) is not None:
            a, d = pd.concat([a, dead[["code", "period", "revenue"]]]), pd.concat([d, dead.rename(columns={"np": "deduct"})[["code", "period", "deduct"]]])
        t = a.merge(d[d["period"].str.endswith("12-31")], on=["code", "period"])
        t = t.assign(year=t["period"].str[:4], m=t["deduct"] / t["revenue"].where(t["revenue"] > 0))
    else:
        t = pd.read_csv(h / "hk_results.csv.gz", dtype={"code": str}, usecols=["code", "period", "date_type", "revenue", "np"])
        t = t[t["date_type"] == 1]
        t = t.assign(year=t["period"].str[:4], m=t["np"] / t["revenue"].where(t["revenue"] > 0))
    return wide(t.assign(m=t["m"].clip(-1, 1)), "m")


def margin_gaps(m: pd.DataFrame, window: int, current: bool, h: int, side: str, net: bool = True,
                among: pd.DataFrame | None = None) -> pd.DataFrame:
    """Each company-year's gap to its own median over `window` years (ending with the year, or the year before), the
    two years before it against the same median (`prev1`, `prev2`: grouped) and the margin's distance from that
    median `h` years on; `net`: less the market's drift (the median company's distance from its own median h years on:
    CN margins fell through 2010-2025, US margins rose, a trend of the decade a forecast shouldn't carry); `among`:
    the companies counted in each start year (the drift stays the whole table's)."""
    cols, rows = list(m.columns), []
    for i in range(window - (0 if current else -1) - 1, len(cols) - h):
        hist = m[cols[i - window + 1:i + 1] if current else cols[i - window:i]]
        med = hist.median(axis=1).where(hist.notna().all(axis=1))
        gap, later = m[cols[i]] - med, m[cols[i + h]] - med
        drift = later.where(gap.notna()).median() if net else 0.0
        ok = later.notna() & (gap >= MIN_GAP if side == "above" else gap <= -MIN_GAP)
        if among is not None:
            ok &= among[cols[i]].reindex(m.index, fill_value=False)
        rows.append(pd.DataFrame({"gap": gap[ok], "later": later[ok] - drift, "start": cols[i],
                                  "prev1": (m[cols[i - 1]] - med)[ok], "prev2": (m[cols[i - 2]] - med)[ok]}))
    return pd.concat(rows) if rows else pd.DataFrame(columns=["gap", "later", "start", "prev1", "prev2"])


def margin_kept(m: pd.DataFrame, window: int, current: bool, h: int, side: str, net: bool = True) -> dict:
    d = margin_gaps(m, window, current, h, side, net)
    if d.empty:
        return {"median": float("nan"), "n": 0, "cohorts": 0}
    return {"median": float((d["later"] / d["gap"]).median()), "n": len(d), "cohorts": d["start"].nunique()}


def slope(x: pd.Series, y: pd.Series) -> float:
    """y's slope on x across the deciles of x (their medians, robust to the tails), between 0 and 1."""
    t = pd.DataFrame({"x": x, "y": y}).groupby(pd.qcut(x, 10, labels=False, duplicates="drop")).median()
    return float(min(max(np.polyfit(t["x"], t["y"], 1)[0], 0.0), 1.0)) if len(t) > 2 else 0.0


@lru_cache(maxsize=3)
def revenue_table(market: str) -> pd.DataFrame:
    """Annual revenue per company and fiscal year (USD filers in the US, so growth isn't a currency move)."""
    h = DATA / "history"
    if market == "cn":
        t = pd.read_csv(h / "cn_annual.csv.gz", dtype={"code": str}, usecols=["code", "period", "revenue"])
        if (dead := cn_dead()) is not None:
            t = pd.concat([t, dead[["code", "period", "revenue"]]])
        t = t.assign(year=t["period"].astype(str).str[:4])
    elif market == "us":
        t = pd.read_csv(h / "us_annual.csv.gz", dtype={"code": str}, usecols=["code", "fy_end", "revenue", "currency"])
        t = t[t["currency"] == "USD"].assign(year=lambda d: d["fy_end"].str[:4])
    else:
        t = pd.read_csv(h / "hk_results.csv.gz", dtype={"code": str}, usecols=["code", "period", "date_type", "revenue"])
        t = t[t["date_type"] == 1].assign(year=lambda d: d["period"].str[:4])
    return t.drop_duplicates(["code", "year"], keep="last").pivot(index="code", columns="year", values="revenue").sort_index(axis=1)


def excess_growth(p: pd.DataFrame, past: int, h: int) -> pd.DataFrame:
    """Each company-year's revenue growth over the past `past` years and in year t+h, both above the median of the
    company's size fifth (its revenue rank in year t), complete years only."""
    cols, rows = list(complete(p).columns), []
    for i in range(past, len(cols) - h):
        s0, s, a, b = p[cols[i - past]], p[cols[i]], p[cols[i + h - 1]], p[cols[i + h]]
        ok = (s0 > 0) & (s > 0) & (a > 0) & (b > 0)
        d = pd.DataFrame({"past": (s[ok] / s0[ok]) ** (1 / past) - 1, "next": b[ok] / a[ok] - 1,
                          "fifth": (s.rank(pct=True)[ok] * 5).clip(upper=4.999).astype(int)})
        d = d[d["past"].between(-0.5, 1.0) & d["next"].between(-0.5, 1.0)]
        rows.append(d[["past", "next"]] - d.groupby("fifth")[["past", "next"]].transform("median"))
    return pd.concat(rows) if rows else pd.DataFrame(columns=["past", "next"])


def growth_profile(market: str, past: int, years: int = 5) -> dict[int, tuple[float, int]]:
    """The share of the past years' excess growth kept in each of the next `years` years: {h: (slope, observations)}."""
    p, out = revenue_table(market), {}
    for h in range(1, years + 1):
        d = excess_growth(p, past, h)
        out[h] = (slope(d["past"], d["next"]), len(d))
    return out


@lru_cache(maxsize=3)
def return_table(market: str) -> pd.DataFrame:
    """Return on equity per company and fiscal year (CN and HK: the tables' ROE; US: profit over year-end equity)."""
    h = DATA / "history"
    if market == "us":
        t = pd.read_csv(h / "us_annual.csv.gz", dtype={"code": str}, usecols=["code", "fy_end", "ni", "equity"])
        t = t.assign(year=t["fy_end"].str[:4], r=t["ni"] / t["equity"].where(t["equity"] > 0))
    elif market == "cn":
        t = pd.read_csv(h / "cn_annual.csv.gz", dtype={"code": str}, usecols=["code", "period", "roe"])
        if (dead := cn_dead()) is not None:
            t = pd.concat([t, dead[["code", "period", "roe"]]])
        t = t.assign(year=t["period"].str[:4], r=t["roe"] / 100)
    else:
        t = pd.read_csv(h / "hk_results.csv.gz", dtype={"code": str}, usecols=["code", "period", "date_type", "roe"])
        t = t[t["date_type"] == 1].assign(year=lambda d: d["period"].str[:4], r=lambda d: d["roe"] / 100)
    return wide(t.assign(r=t["r"].clip(-2, 2)), "r")


def hurdle(market: str) -> float:
    """Today's cost of equity of the market's companies, at the rate that values them (value.inputs): the riskless rate,
    Damodaran's current premium and the market's home's country risk."""
    from stockreport.research import value
    cur = {"us": "USD", "cn": "CNY", "hk": "HKD"}[market]
    return value.riskless(cur)[0] + damodaran.mature()["erp"] + damodaran.country(COUNTRY[market])["crp"]


def pav(x: list[float]) -> list[float]:
    """The closest non-increasing sequence (least squares; pool-adjacent-violators): a share kept can't rise with
    time, and the US's thinner years otherwise give growth that falls and rises again."""
    blocks = []
    for v in x:
        blocks.append([v, 1])
        while len(blocks) > 1 and blocks[-2][0] < blocks[-1][0]:
            (a, n), (b, k) = blocks[-2], blocks.pop()
            blocks[-1] = [(a * n + b * k) / (n + k), n + k]
    return [v for v, n in blocks for _ in range(n)]


KEPT_YEARS = 3  # the general rate's horizon where the history has fewer measured years (HK's tables start in 2015)
MIN_STARTS = 5  # a horizon counts with 5 start years or more: fewer (stage 26's years 6 and 7) are one episode of the cycle
SIZES = (0.06, 0.12)  # the gap's size groups, each twice the last: 3-6, 6-12 and 12 points or more
SPELLS = 3  # how long it has lasted: 1 year (or not yet a reported one), 2, and 3 or more
NOISE = 1.645  # a later share above an earlier one by more than this many standard errors isn't a fade
ANCHOR = {"cn": (8, True), "us": (8, True), "hk": (5, False)}  # the 8-year median the forecast anchors on; HK's history
# gives it 3 start years for one year on, so HK reads the 5 years' median before


@lru_cache(maxsize=1)
def frames_margins() -> tuple[pd.DataFrame, pd.DataFrame]:
    """US net margin per filer and year from SEC's frames (2009 on, dead filers kept), and which filers are among the
    largest by revenue that year, as many as the screening's US candidates. The US's margin gaps are read here: the
    operating-margin table has 3 start years, all 2020-22, and today's listings only."""
    t = pd.read_csv(DATA / "history" / "us_frames.csv.gz", dtype={"cik": str}, usecols=["year", "cik", "revenue", "ni"])
    t = t.assign(code=t["cik"], year=t["year"].astype(str), m=(t["ni"] / t["revenue"].where(t["revenue"] > 0)).clip(-1, 1))
    m = wide(t, "m")
    return m, wide(t, "revenue").reindex(columns=m.columns).rank(ascending=False) <= CONFIG["universe"]["us_candidates"]


def margin_panel(market: str) -> tuple[pd.DataFrame, pd.DataFrame | None]:
    return frames_margins() if market == "us" else (margin_table(market), None)


def grouped(d: pd.DataFrame, side: str) -> pd.DataFrame:
    """margin_gaps' rows with the share kept, the size group and how many years the gap has lasted (1, 2, 3 or more)."""
    s = 1 if side == "above" else -1
    one, two = s * d["prev1"] >= MIN_GAP, s * d["prev2"] >= MIN_GAP
    return d.assign(kept=d["later"] / d["gap"], size=np.digitize(s * d["gap"], SIZES), spell=1 + one + (one & two))


def median_error(x: pd.DataFrame) -> tuple[float, float]:
    """The median share kept and its standard error (a normal sample's 1.253 x sd / sqrt(n), the sd from the quartiles),
    each company counted once: its years overlap."""
    n = x.index.nunique()
    if n < 2:
        return float("nan"), float("inf")
    return float(x["kept"].median()), float(0.929 * (x["kept"].quantile(0.75) - x["kept"].quantile(0.25)) / n ** 0.5)


def is_fade(shares: list[float], errors: list[float]) -> bool:
    """No later share stands above an earlier one by more than sampling noise: a share that falls and then rises isn't
    a fade (stage 26's US gaps above the median: 0.90, 0.79, then 0.97)."""
    return not any(shares[j] - shares[i] > NOISE * (errors[i] ** 2 + errors[j] ** 2) ** 0.5
                   for j in range(len(shares)) for i in range(j))


@lru_cache(maxsize=3)
def margin_fade(market: str) -> dict:
    """How a margin's gap to its own median closes, above and below apart, by the gap's size and how long it has lasted
    together (stage 37; net of the market's drift, gaps of 3+ points). Fama and French (2000) find profitability
    reverting faster the further it is from its expected level, so size matters; a gap that has lasted is partly a
    moved level (stage 26), so its duration matters.
    - The years measured are those with MIN_STARTS start years (CN and the US 5, HK 1).
    - A group's median share kept each year is pulled towards that of every gap by its sampling error: weight t2 / (t2 +
      se2), t2 the groups' true variance (DerSimonian and Laird 1986's moments), so a thin group takes the general share.
    - A group whose shares aren't a fade (is_fade) takes the general ones.
    - After the years measured the general rate applies (kept), `rate`: the general share at the last one as an annual
      rate (HK: the 3-year share, stage 14's).
    {side: {"years", "general": [...], "rate", "sizes": [each size group's median gap], "groups": [size][spell - 1] ->
    [share kept by year], "counts": [size][spell - 1] -> companies, "used": [size][spell - 1]}}"""
    (m, among), (window, current), out = margin_panel(market), ANCHOR[market], {}
    for side in ("above", "below"):
        by_year = []
        for h in range(1, len(m.columns)):
            d = grouped(margin_gaps(m, window, current, h, side, among=among), side)
            if d["start"].nunique() < MIN_STARTS:
                break
            by_year.append(d)
        general = pav([min(max(float(d["kept"].median()), 0.0), 1.0) for d in by_year])
        if len(by_year) >= KEPT_YEARS:
            rate = general[-1] ** (1 / len(by_year))
        else:
            d = margin_gaps(m, 5, False, KEPT_YEARS, side, among=among)
            rate = min(max(float((d["later"] / d["gap"]).median()), 0.0), 1.0) ** (1 / KEPT_YEARS) if len(d) else float("nan")
        cells = [(z, sp) for z in range(len(SIZES) + 1) for sp in range(1, SPELLS + 1)]
        raw = {c: [median_error(d[(d["size"] == c[0]) & (d["spell"] == c[1])]) for d in by_year] for c in cells}
        pulled = {c: [] for c in cells}
        for h, g in enumerate(general):
            known = [(raw[c][h][0] - g) ** 2 - raw[c][h][1] ** 2 for c in cells if np.isfinite(raw[c][h][1])]
            t2 = max(float(np.mean(known)), 0.0) if known else 0.0
            for c in cells:
                x, se = raw[c][h]
                w = t2 / (t2 + se ** 2) if np.isfinite(se) and t2 > 0 else 0.0
                pulled[c].append(g + w * (x - g) if w else g)
        used = {c: all(np.isfinite(e) for _, e in raw[c]) and is_fade(*map(list, zip(*raw[c]))) if by_year else False for c in cells}
        curve = {c: pav([min(max(x, 0.0), 1.0) for x in pulled[c]]) if used[c] else general for c in cells}
        s, first = 1 if side == "above" else -1, by_year[0] if by_year else None
        rows = lambda t: [[t(z, sp) for sp in range(1, SPELLS + 1)] for z in range(len(SIZES) + 1)]
        out[side] = {"years": len(by_year), "general": general, "rate": float(rate),
                     "sizes": [float((s * first.loc[first["size"] == z, "gap"]).median()) if first is not None and (first["size"] == z).any()
                               else x for z, x in enumerate((MIN_GAP * 1.5, MIN_GAP * 3, MIN_GAP * 6))],
                     "groups": rows(lambda z, sp: curve[(z, sp)]), "used": rows(lambda z, sp: used[(z, sp)]),
                     "counts": rows(lambda z, sp: int(first[(first["size"] == z) & (first["spell"] == sp)].index.nunique())
                                    if first is not None else 0)}
    return out


def spell(rows: pd.Series, target: float, side: str) -> int:
    """How many of the last reported years the margin was 3 points or more on this side of its long-run target, one
    after another: at least 1 (a gap the forecast opens is new) and at most SPELLS."""
    n = 0
    for x in reversed(list(rows)):
        if not (x - target) * (1 if side == "above" else -1) >= MIN_GAP:  # NaN stops it too
            break
        n += 1
    return min(max(n, 1), SPELLS)


HELD = 5  # years: the share of a margin gap kept 5 years on is the share kept 10 years on (stage 47, BACKTEST.md section 47)


def kept(f: dict, gap: float, years_on_side: int, years: int) -> list[float]:
    """The share of a margin gap kept in each of the next `years` years (f: margin_fade's side): the groups' shares for
    its duration, between the size groups' median gaps in logs so no step opens at a size line; past the years measured
    the general rate, to year HELD; then held. Measured (backtest/forecast.py `margins`): a gap of 6 points or more kept
    a median 0.48 of itself 5 years on and 0.48 10 years on in CN (below the median 0.45 and 0.47), the US 0.45 and 0.38
    to 0.47 (below 0.10 and 0.09): what is left after 5 years is a moved level, not a gap still closing."""
    size = float(np.log(max(abs(gap), 1e-6)))
    at = [float(np.interp(size, np.log(f["sizes"]), [g[years_on_side - 1][h] for g in f["groups"]])) for h in range(f["years"])]
    last = at[-1] if at else 1.0
    return [at[t] if t < len(at) else last * f["rate"] ** (min(t + 1, max(HELD, len(at))) - len(at)) for t in range(years)]


def margin_keep(market: str) -> dict:
    """The general rate: the share of any margin gap kept each year, above and below apart (margin_fade). Financials' ROE fades at it, and a
    company's margin past the years its group is measured."""
    return {side: f["rate"] for side, f in margin_fade(market).items()}


@lru_cache(maxsize=6)
def growth_shares(market: str, past: int = 1) -> list[float]:
    """The share of the past `past` years' excess revenue growth (over the size fifth's median) kept in each of the
    next 5 years, non-increasing."""
    return pav([b for b, _ in growth_profile(market, past).values()])


def excess_kept(t: pd.DataFrame, hurdle: float, h: int, edge_min: float = 0.02) -> tuple[float, int]:
    """Of company-years whose return beat `hurdle` in each of the last 5 years by a median of `edge_min` or more, the
    median share of that excess kept `h` years on, net of the market's drift (the median company's return h years on
    against its own 5-year median: CN returns fell through the period)."""
    cols, kept = list(t.columns), []
    for i in range(4, len(cols) - h):
        last = t[cols[i - 4:i + 1]]
        ok = last.notna().all(axis=1) & t[cols[i + h]].notna()
        med, later = last[ok].median(axis=1), t.loc[ok, cols[i + h]]
        drift = (later - med).median()
        sel = (last[ok] > hurdle).all(axis=1) & (med - hurdle >= edge_min)
        kept.append((later[sel] - hurdle - drift) / (med[sel] - hurdle))
    k = pd.concat(kept) if kept else pd.Series(dtype=float)
    return (float(k.median()) if len(k) else float("nan")), len(k)


EXCESS_YEARS = 5


@lru_cache(maxsize=3)
def excess_keep(market: str) -> float:
    """The share of a sustained excess return kept each year: the median share kept 5 years on (excess_kept), as an
    annual rate (the fade of CFROI towards the market's in Credit Suisse HOLT's model, measured here)."""
    kept, _ = excess_kept(return_table(market), hurdle(market), EXCESS_YEARS)
    return float(min(max(kept, 0.0), 1.0) ** (1 / EXCESS_YEARS))


def base_rates(market: str, revenue_now: float, rates: dict[str, float | None], years: int = 5) -> dict:
    """Mauboussin and Callahan's base rates: of the companies in the same fifth by revenue (its rank in each start
    year), how many grew revenue at least as fast over `years`; and the median company's growth (the market's norm)."""
    p = revenue_table(market)
    cols, rows = sorted(p.columns), []
    for a, b in zip(cols, cols[years:]):
        start, end = p[a], p[b]
        ok = (start > 0) & (end > 0)
        rows.append(pd.DataFrame({"g": (end[ok] / start[ok]) ** (1 / years) - 1, "end": b,
                                  "fifth": (start.rank(pct=True)[ok] * 5).clip(upper=4.999).astype(int)}))
    if not rows:
        return {}
    d, latest = pd.concat(rows), p[cols[-2]].dropna()  # the last full year's cross-section (the newest may be partial)
    fifth = min(int((latest < revenue_now).mean() * 5), 4)
    same = d[d["fifth"] == fifth]["g"]
    return {"years": f"{cols[0]}-{cols[-1]}", "fifth": fifth + 1, "count": len(same), "median": float(same.median()),
            "market_median": float(d["g"].median()), "recent_median": float(rows[-1]["g"].median()),
            "share_at_least": {name: float((same >= x).mean()) if x is not None else None for name, x in rates.items()}}
