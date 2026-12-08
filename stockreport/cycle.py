"""Which names the score types cyclical on a date (stage 50 (d); docs/PLAN.md, "A cyclical's normal year"): research's
cyclical test (research/value.kind_of) on the annual history, the same in the daily build and the backtest, so a
cyclical's value family reads its normal year (signals.normal_year) as the history measured it."""

import numpy as np
import pandas as pd

from stockreport.research import damodaran

CYCLE_YEARS, CYCLE_MIN = 10, 5  # research's test: the last 10 fiscal years' margins, at least 5 (value.kind_of)


def industries(market: str, codes: pd.Index, names: pd.Series, snap: pd.DataFrame | None = None) -> pd.DataFrame:
    """Damodaran's industry and sector per code, today's: his classification; a US ADR by its home line's name; a CN or
    HK listing he files under its other line (dual-listed SOEs: 中煤能源's A share) by industry_like on `snap` (a
    snapshot with its `code` column; the latest stored one when None), as research does."""
    co = damodaran.load("companies")
    t = co[co["market"] == market].drop_duplicates("code").set_index("code")[["industry", "sector"]].reindex(codes)
    if market != "us" and snap is None:  # as research's facts: the majority of the classified members of its snapshot industry
        from stockreport.config import DATA
        snap = pd.read_csv(sorted((DATA / "snapshots").glob(f"*/{market}.csv.gz"))[-1], dtype={"code": str})
    for c in t.index[t["industry"].isna()]:
        hit = damodaran.industry_abroad(names.get(c), None) if market == "us" else \
            damodaran.industry_like(market, c, snap, None)
        t.loc[c] = [hit.get("industry"), hit.get("sector")]
    return t


def cyclicals(years: pd.DataFrame, day: str, ind: pd.DataFrame) -> pd.Index:
    """Research's cyclical test (research/value.kind_of) as it stood on `day`, on the annual history (history.YEARS:
    profit to shareholders over revenue, the screening's tables having no yearly operating profit in CN and HK): a
    commodity sector (value.CYCLICAL_SECTORS) or an economy-driven cyclical industry (value.CYCLICAL_INDUSTRIES), whose
    margin over its last 10 fiscal years public by the day (at least 5) fell below half its median; the industry's,
    not a commodity's, also growing less than value.FULL a year across the cycle where 10 years are known (cycle_growth).
    Research's downturn test (the halving in a year of slow revenue), its trough branch and its precedence for the other
    types are left out here: the type a research report shows can differ."""
    from stockreport.research import value
    y = years[(years["avail"] != "") & (years["avail"] <= day) & (years["rev"] > 0)].sort_values(["code", "year"])
    y = y.groupby("code").tail(CYCLE_YEARS).assign(m=lambda d: d["core"] / d["rev"])
    g = y.groupby("code")
    med, low, n = g["m"].median(), g["m"].min(), g.size()
    halved = (n >= CYCLE_MIN) & (med > 0) & (low < med / 2)
    rev = y.groupby("code")["rev"].agg(lambda r: (r.iloc[-5:].mean() / r.iloc[:5].mean()) ** 0.2 - 1 if len(r) == 10 else np.nan)
    ind = ind.reindex(halved.index)
    commodity = ind["sector"].isin(value.CYCLICAL_SECTORS)
    economy = ind["industry"].isin(value.CYCLICAL_INDUSTRIES) & ~(rev >= value.FULL)
    return halved.index[halved & (commodity | economy)]


def flags(market: str, snap: pd.DataFrame, years: pd.DataFrame, day: str) -> pd.Series:
    """The day's cyclicals among a scored snapshot (index: code; `name` and its industry field) -> bool per code."""
    ind = industries(market, snap.index, snap["name"], snap.rename_axis("code").reset_index())
    return pd.Series(snap.index.isin(cyclicals(years, day, ind)), index=snap.index)
