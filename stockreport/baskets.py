"""Fair comparisons for the three lists' live record (track.py; docs/PLAN.md, "Checks").

For each list: its **basket** (对照组合), the same sector places, every rated company of the market, equal amounts within
a sector; the **broad group**, every company with that rating, at the same sector places; and the index fund. So
basket → group is what the rating does, group → list what drawing ten names from it adds, and no figure mixes two
benchmarks.

A figure is a monthly series of 12-month results: its mean, the share of periods above zero, and a 95% interval from a
circular block bootstrap in blocks of BLOCK months. Neighbouring 12-month windows share up to 11 months, so blocks of
12 would give about two thirds of such a series' variance and blocks of 24 about five sixths: the interval is still on
the narrow side. One that includes zero is 还没有证明."""

import math

import numpy as np
import pandas as pd

from stockreport.lists import KINDS

BLOCK, DRAWS, SEED = 24, 10_000, 45


def field(df: pd.DataFrame) -> pd.Index:
    """The companies a list could be drawn from: the snapshot's rated ones (all of a snapshot without ratings)."""
    return df.index[df["rating"].isin(list(KINDS.values()))] if "rating" in df else df.index


def group(df: pd.DataFrame, kind: str) -> pd.Index:
    """Every company of the snapshot with the list's rating; none in a snapshot without ratings."""
    return df.index[df["rating"] == KINDS[kind]] if "rating" in df else df.index[:0]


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
