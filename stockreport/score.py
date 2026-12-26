"""The score (docs/PLAN.md, "The score"): a family is the percentile rank among the stock's peers (its sector,
financials apart; signals.peers) of the mean of its components' percentiles, a missing component counted at the middle
(signals.MIDDLE), so a stock with few components doesn't land in the tails more often than one with all of them. The
score is the mean of the three. Grades A-E are fifths of each family among the peers. The valuation
reads quality and momentum as the strength of the business; reasons.py puts the components in words."""

import pandas as pd

from stockreport.signals import FAMILIES, MIDDLE, components, peer_rank, peers, percentiles

NAMES = {"value": "估值", "quality": "质量", "momentum": "动量"}
DIGITS = 12  # a score's float noise is ~1e-16; real differences are at least 1/(4 × peers)


def ranked(df: pd.DataFrame) -> pd.DataFrame:
    """Best score first. An exact tie (common: each family is a percentile among a sector's few dozen peers) goes to the
    larger company, then the lower code, so the same data always gives the same order and lists. Scores are
    compared at DIGITS decimals: equal means can differ in the last bit of a float (25/29 as 26,28,20,26 and as
    29,16,28,27), and a snapshot read back from CSV can too."""
    value = df["mcap"] if "mcap" in df else pd.Series(0.0, index=df.index)
    key = pd.DataFrame({"score": df["score"].round(DIGITS).to_numpy(), "value": value.to_numpy(),
                        "code": df.index.astype(str)})
    return df.iloc[key.sort_values(["score", "value", "code"], ascending=[False, False, True], kind="stable").index]


def grade(pct: pd.Series) -> pd.Series:
    """A for the top fifth of a family's percentile ranks among the peers, E for the bottom."""
    return pd.cut(pct, [0, 0.2, 0.4, 0.6, 0.8, 1], labels=list("EDCBA"), include_lowest=True).astype(str)


def score(df: pd.DataFrame, market: str, cn: pd.DataFrame | None = None) -> pd.DataFrame:
    """The universe plus each component (c_), its percentile (p_), the families (f_), grades (g_), the score and its
    rank in the market."""
    comp = components(df, market, cn)
    pct, group = percentiles(comp, df, market), peers(df)
    out = pd.concat([df, comp.add_prefix("c_"), pct.add_prefix("p_")], axis=1).assign(peers=group)
    for fam, parts in FAMILIES.items():
        out[f"f_{fam}"] = peer_rank(pct[parts[market]].fillna(MIDDLE).mean(axis=1), group)
        out[f"g_{fam}"] = grade(out[f"f_{fam}"])
    out["score"] = out[[f"f_{fam}" for fam in FAMILIES]].mean(axis=1).round(DIGITS)  # equal means compare equal
    out["score_rank"] = pd.Series(range(1, len(out) + 1), index=ranked(out).index)
    return out

