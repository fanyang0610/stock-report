"""Stage 51: what each part of a company's expected return has earned in a year on our history (BACKTEST.md section 51,
"The ranking's weights"). Each part's weight in the estimate is the share of its signal prices realized over the next
12 months: the slope of the 12-month log return (less its date's mean) on the part, per date, averaged over dates, with
baskets.figure's interval (the stage's rule, PLAN.md entry 51, written before this ran; Grinold and Kahn's alpha =
IC x volatility x score in return units).

    uv run python -m backtest.rank

- The score: its percentile in the market's scored snapshot (backtest/qvm.py's frames, every month-end).
- The value model's gap: converge.py's stand-in (Frankel and Lee's V_h, the one value that reads no price our panel can
  rebuild; no dated DCF exists before 2026), over its form's median (financials apart) as the live gap is over its
  group's centre, by its percentile among the date's companies.
- Together: the two percentiles correlate about 0.5, so each slope alone holds part of the other's. The weights solve both
  equations at once (alone = own + correlation x the other's): the score's slope alone from its long record, the gap's
  from each of its dates. One gap weight for the three markets, the mean over all their dates: 4-6 a market can't tell
  markets apart (the first version read each market's regression on its own dates, where the US score had happened to
  lose 5% a year, and gave the gap its largest weight in the US, where alone it earned least).
- The 12-month base case and the case's strength have no history to measure here (no dated consensus before 2026;
  stage 51's stand-ins showed no consistent gain from the strength): they get no weight until the research record
  measures them."""

import numpy as np
import pandas as pd

from backtest import converge
from stockreport import baskets
from stockreport.config import DATA


def clip(x: pd.Series) -> pd.Series:
    lo, hi = x.quantile([0.01, 0.99])
    return x.clip(lo, hi)


def score_slopes(market: str) -> pd.DataFrame:
    """Per month-end: the slope of the 12-month log return less its mean on the score's percentile, the rank
    correlation, the return's spread (standard deviation) and the count."""
    f = pd.read_pickle(DATA / "backtest" / f"qvm_{market}.pkl")
    f = f[f["ret_12m"].notna() & f["score"].notna()]
    rows = []
    for d, g in f.groupby("date"):
        if len(g) < 30:
            continue
        y = clip(np.log1p(g["ret_12m"].clip(lower=-0.99)))
        y = y - y.mean()
        x = g["score"].rank(pct=True) - 0.5
        rows.append({"date": d, "n": len(g), "slope": float(np.cov(x, y)[0, 1] / x.var()), "spread": float(y.std()),
                     "ic": float(g["score"].rank().corr(g["ret_12m"].rank()))})
    return pd.DataFrame(rows).set_index("date")


def gap_slopes(market: str, score_alone: float) -> pd.DataFrame:
    """Per yearly date of converge.py's rows (12 months on): the gap percentile's slope alone, its correlation with the
    score's percentile that month-end, and its own slope beside a score that earns `score_alone`."""
    t = converge.inputs(market)
    t = t[(t["horizon"] == 12) & t["ret"].notna()]
    q = pd.read_pickle(DATA / "backtest" / f"qvm_{market}.pkl")[["date", "code", "score"]]
    q = q.assign(month=q["date"].astype(str).str[:7], sp=q.groupby("date")["score"].rank(pct=True) - 0.5)
    rows = []
    for d, g in t.groupby("date"):
        v = (g["vh_kept"] + g["vh_paid"]) / 2
        g = g.assign(gp=(v / v.groupby(g["financial"].astype(bool)).transform("median")).rank(pct=True) - 0.5,
                     y=clip(np.log1p(g["ret"].clip(lower=-0.99))),
                     sp=g["code"].map(q[q["month"] == str(d)[:7]].set_index("code")["sp"])).dropna(subset=["gp", "y"])
        corr, alone = g["sp"].corr(g["gp"]), float(np.cov(g["gp"], g["y"])[0, 1] / g["gp"].var())
        if g["sp"].notna().sum() >= 30:
            rows.append({"market": market, "date": str(d)[:7], "n": len(g), "alone": alone, "corr": corr,
                         "own": (alone - corr * score_alone) / (1 - corr ** 2)})
    return pd.DataFrame(rows)


def table() -> str:
    out, alone, gaps = [], {}, []
    for m in ("cn", "us", "hk"):
        s = score_slopes(m)
        b, ic = baskets.figure(s["slope"]), baskets.figure(s["ic"])
        alone[m] = b["mean"]
        gaps.append(gap_slopes(m, b["mean"]))
        out.append(f"{m}: the score alone {b['mean']:+.3f} [{b['lo']:+.3f}, {b['hi']:+.3f}] over {b['n']} month-ends; rank IC "
                   f"{ic['mean']:+.3f} [{ic['lo']:+.3f}, {ic['hi']:+.3f}]; the 12-month log return's spread {s['spread'].mean():.3f}")
    g = pd.concat(gaps)
    own = g["own"].mean()
    by = g.groupby("market", sort=False)[["alone", "corr", "own"]].mean()
    years = g.groupby(g["date"].str[:4])["own"].mean()  # the markets share their years: the spread between years
    out += [g.round(3).to_string(index=False), by.round(3).to_string(),
            f"the gap's weight, every market: {own:+.3f} over {len(g)} dates ({(g['own'] > 0).sum()} above 0; by year "
            f"{', '.join(f'{y} {x:+.3f}' for y, x in years.items())}; standard error over the years {years.sem():.3f})",
            "the score's weight beside it: " + ", ".join(f"{m} {alone[m] - by['corr'][m] * own:+.3f}" for m in alone)]
    return "\n".join(out)


if __name__ == "__main__":
    print(table())
