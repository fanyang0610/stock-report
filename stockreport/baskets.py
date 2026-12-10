"""Fair comparisons for the three ratings (stage 45, docs/PLAN.md "What to expect"), shared by the history run
(backtest/qvm.py, the 预期 table) and the live scorecard (track.py), so the two can be read side by side.

For each rating: the list; its **basket** (对照组合), the same sector places, every name the list could be drawn from,
equal amounts within a sector (Buy: every name that can be bought; Hold and Sell: the large companies); the **broad
group** the names come from, at the same sector places (Buy: the review's names with an investment case, buys.group,
stage 51; before it each sector's top fifth by score, group() below; Hold: the large names in
the score's middle fifth; Sell: the rule's weakest tenth of the large companies); and the index fund. So basket → group
is what the measure does, group → list what drawing the 10 or 20 names adds, and no figure mixes two benchmarks.

A figure is a monthly series of 12-month results: its mean, the share of periods above zero, and a 95% interval from a
circular block bootstrap (Politis and Romano 1992) in blocks of BLOCK months. Neighbouring 12-month windows share up to
11 months, so blocks of 12 would give about two thirds of such a series' variance and blocks of 24 about five sixths:
the interval is still on the narrow side. One that includes zero is 还没有证明."""

import math

import numpy as np
import pandas as pd

from stockreport import lists
from stockreport.config import CONFIG
from stockreport.score import ranked

KINDS = ("buy", "hold", "sell")
BLOCK, DRAWS, SEED = 24, 10_000, 45
TOP, TENTH = 0.2, 0.1  # Buy's broad group: each sector's top fifth; Sell's: the weakest tenth


def field(df: pd.DataFrame, kind: str, market: str) -> pd.Index:
    """The names a rating's list could be drawn from: Buy, every name that can be bought; Hold and Sell, the large
    companies (lists.biggest)."""
    mask = lists.buyable(df, market) if kind == "buy" else lists.biggest(df, market, lists.NONE[kind])
    return df.index[mask]


def group(df: pd.DataFrame, kind: str, market: str, taken: pd.Index = pd.Index([])) -> pd.Index:
    """The broad group a list's names come from, by the live rules without the buffer; `taken`: the names the rules
    leave out before this rating (lists.holds, lists.sells)."""
    if kind == "buy":
        g = ranked(df.loc[field(df, "buy", market)])
        count = g.groupby("sector")["sector"].transform("size")
        return g.index[g.groupby("sector").cumcount() < np.ceil(count * TOP)]
    big = pd.Series(lists.biggest(df, market, lists.NONE[kind]), df.index) & ~df.index.isin(taken)
    if kind == "hold":
        lo, hi = CONFIG["lists"]["middle"]
        at = lists.position(df)
        return df.index[big & (at >= lo) & (at < hi) & ~lists.screened(df) & df["vol_1y"].notna()]
    open_ = df.index[big & (lists.grade(df["f_momentum"]) != "A")]
    key = lists.junk(df, market)[open_]
    return open_[key.rank(pct=True) <= TENTH]


def places(df: pd.DataFrame, names: pd.Index) -> pd.Series:
    """A list's sector places: how many of its names each sector holds."""
    return df["sector"].reindex(names).dropna().value_counts()


def weights(df: pd.DataFrame, names: pd.Index, at: pd.Series) -> pd.Series:
    """`names` at the sector places `at`: each sector's share of the money spread equally over its names among them; a
    sector with none of them is left out and the rest rescaled."""
    sector = df["sector"].reindex(names)
    w = sector.map(at / sector.value_counts()).dropna()
    return w / w.sum()


def median(values: pd.Series, w: pd.Series) -> float:
    """The typical name: the median of `values` at weights `w`, the value at which half the money is reached (exactly at
    a boundary, the middle of the two beside it; equal weights: pandas' median)."""
    v = values.reindex(w.index).dropna()
    if v.empty:
        return float("nan")
    x = v.to_numpy(float)
    order = np.argsort(x, kind="stable")
    share = w[v.index].to_numpy(float)[order]  # a freshly concatenated cohort's weights are objects
    share = share / share.sum()
    reached = share.cumsum()
    i = int(np.searchsorted(reached, 0.5 - 1e-9))
    return float(x[order][i:i + 2].mean() if reached[i] < 0.5 + 1e-9 else x[order][i])


def interval(x: pd.Series, block: int = BLOCK, draws: int = DRAWS) -> tuple[float, float] | None:
    """The 95% interval of the mean of a monthly series in time order (circular block bootstrap); None with under two
    blocks of months."""
    v = x.dropna().to_numpy()
    if len(v) < 2 * block:
        return None
    starts = np.random.default_rng(SEED).integers(0, len(v), size=(draws, math.ceil(len(v) / block)))
    at = (starts[:, :, None] + np.arange(block)).reshape(draws, -1)[:, :len(v)] % len(v)
    lo, hi = np.quantile(v[at].mean(axis=1), [0.025, 0.975])
    return float(lo), float(hi)


def figure(x: pd.Series) -> dict:
    """Mean, interval, share of periods above zero and their number, of a series of differences."""
    x = x.dropna().sort_index()
    ci = interval(x)
    return {"mean": float(x.mean()) if len(x) else None, "lo": ci and ci[0], "hi": ci and ci[1],
            "ahead": float((x > 0).mean()) if len(x) else None, "n": int(len(x))}


def verdict(f: dict) -> str:
    """"above" or "below" when the interval lies wholly on one side of zero, else "unproven"."""
    if f.get("lo") is None:
        return "unproven"
    return "above" if f["lo"] > 0 else "below" if f["hi"] < 0 else "unproven"


def compare(t: pd.DataFrame) -> dict:
    """One rating's comparisons from its periods (index: formation date; columns: list, basket, group and fund returns,
    and list_mid, basket_mid, group_mid, each one's typical name): the list against its basket first, then the fund; the
    typical name against the basket's; the broad group beside them; and the basket against the fund."""
    col = lambda c: t[c] if c in t else pd.Series(np.nan, index=t.index)
    pairs = {"basket": ("list", "basket"), "fund": ("list", "fund"), "typical": ("list_mid", "basket_mid"),
             "typical_fund": ("list_mid", "fund"), "group": ("group", "basket"), "group_fund": ("group", "fund"),
             "group_typical": ("group_mid", "basket_mid"), "basket_fund": ("basket", "fund")}
    return {name: figure(col(a) - col(b)) for name, (a, b) in pairs.items()}
