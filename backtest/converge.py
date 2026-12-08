"""Stage 49 (b): how fast prices move toward a value that reads no price, on our panel (BACKTEST.md section 49).

    uv run python -m backtest.converge

Frankel and Lee (1998) value a company from its book and its return on equity (their V_h: the historical ROE held for
three years, then the third year's residual income for ever) and find that V/P predicts returns, more over 36 months
than over 12. Lee, Myers and Swaminathan (1999) find the same of the Dow's V/P through time. Our panel has no dated
forecasts before 2026-01, so V_h is the value it can rebuild; it has no dividends either (dps_ttm is empty at every
June), so V_h is taken at the payout's two bounds: 0 (the book grows at ROE) and 1 (the residual income stays flat:
V = E / r, which ranks as E/P on a date). r is the date's 10-year rate plus 5 points (Hong Kong: the US's).

On each yearly date of the development panel (bench.panel_rows' rows, saved as past_before.csv.gz), the cross-section's
slope of the sector-relative log return (12 and 36 months) on ln(V/P) less its date-and-sector median, both winsorized
at 1% and 99%: the share of a company's gap to its peers' V/P that its price closes over the horizon, were V known
without error. The mean over dates, with bench.block_interval's 90% interval. B/P and E/P beside it, as context.
The rule written before it ran (the shared notes, stage-49-candidates.md): the 12-month target's multiple moves toward
the intrinsic value's at r = the lower of the two bounds' 12-month lower 90% ends where that is above 0, else 0."""

import pickle

import numpy as np
import pandas as pd

from backtest import bench

PREMIUM = 0.05  # the equity premium over the 10-year rate (a constant: on one date it only scales r)
METHODS = ["vh_kept", "vh_paid", "bp", "ep"]


def rates() -> pd.Series:
    r = pd.read_csv(bench.DATA / "backtest" / "rates.csv")
    return r.assign(date=r["date"].str[:7]).groupby(["market", "date"])["y10"].last() / 100


def v_over_p(by: pd.Series, roe: pd.Series, r: float, payout: float) -> pd.Series:
    """Frankel and Lee's V_h over the price: B (1 + (ROE - r)/(1+r) + (ROE - r)(1+g)/(1+r)^2 + (ROE - r)(1+g)^2/((1+r)^2 r))
    with g = ROE (1 - payout). None where the book or V isn't above 0."""
    g = roe * (1 - payout)
    excess = roe - r
    vb = 1 + excess / (1 + r) + excess * (1 + g) / (1 + r) ** 2 + excess * (1 + g) ** 2 / ((1 + r) ** 2 * r)
    v = by * vb
    return v.where((by > 0) & (v > 0))


def inputs(market: str) -> pd.DataFrame:
    """Each development row's V_h at both bounds, B/P and E/P, from the snapshot of its date."""
    p = pd.read_csv(bench.BENCH / "past_before.csv.gz", dtype={"code": str})
    p = p[p["market"] == market]
    with open(bench.DATA / "backtest" / f"snap_{market}.pkl", "rb") as fh:
        snaps = pickle.load(fh)
    y10, out = rates(), []
    for d in bench.year_dates(market, snaps):
        day = bench.months_after(d, 0) if market != "cn" else d
        rows = p[p["date"] == day]
        if rows.empty:
            continue
        s = snaps[d]["snap"].reindex(rows["code"])
        ys = y10.loc["us" if market == "hk" else market]
        r = float(ys[ys.index <= d[:7]].iloc[-1]) + PREMIUM
        roe, by = s["roe"].to_numpy(float), s["by"].to_numpy(float)
        x = rows.assign(vh_kept=v_over_p(pd.Series(by), pd.Series(roe), r, 0.0).to_numpy(),
                        vh_paid=v_over_p(pd.Series(by), pd.Series(roe), r, 1.0).to_numpy(), rate=r)
        out.append(x)
    return pd.concat(out, ignore_index=True)


def clip(x: pd.Series) -> pd.Series:
    lo, hi = x.quantile([0.01, 0.99])
    return x.clip(lo, hi)


def slopes(t: pd.DataFrame, method: str, horizon: int) -> pd.DataFrame:
    """Per date: the slope of the sector-relative log return on the sector-relative ln(value / price)."""
    g0 = t[(t["horizon"] == horizon) & (t[method] > 0) & t["ret"].notna()].copy()
    g0["y"] = np.log1p(g0["ret"].clip(lower=-0.99))
    per = []
    for d, g in g0.groupby("date"):
        x = np.log(g[method])
        x = clip(x - x.groupby(g["sector"]).transform("median"))
        y = clip(g["y"] - g["y"].groupby(g["sector"]).transform("mean"))
        if len(g) < 30 or x.var() == 0:
            continue
        per.append({"date": d, "n": len(g), "slope": float(np.cov(x, y)[0, 1] / x.var()),
                    "rank_corr": float(x.rank().corr(y.rank()))})
    return pd.DataFrame(per)


def table() -> str:
    rows = []
    for m in ("cn", "us", "hk"):
        t = inputs(m)
        for h in (12, 36):
            for method in METHODS:
                s = slopes(t, method, h)
                if s.empty:
                    continue
                lo, hi = bench.block_interval(s["slope"].to_numpy(), h // 12)
                rows.append({"market": m, "horizon": f"{h}m", "value": method, "dates": len(s), "names/date": s["n"].mean(),
                             "slope": s["slope"].mean(), "slope_90%": f"{lo:+.3f}..{hi:+.3f}" if np.isfinite(lo) else "",
                             "low": lo, "rank_corr": s["rank_corr"].mean(),
                             "by date": " ".join(f"{d[:4]}:{x:+.2f}" for d, x in zip(s["date"], s["slope"]))})
    r = pd.DataFrame(rows)
    rule = {}
    for m, x in r[r["horizon"] == "12m"].groupby("market"):
        lows = x[x["value"].isin(["vh_kept", "vh_paid"])]["low"]
        low = float(lows.min()) if lows.notna().all() and len(lows) == 2 else np.nan
        rule[m] = round(low, 3) if np.isfinite(low) and low > 0 else 0.0
    text = bench.md(r.drop(columns="low"), 3) + "\n\nThe rule's rate by market (the lower of V_h's two 12-month lower ends, if above 0): " + \
        ", ".join(f"{m} {x}" for m, x in rule.items())
    (bench.BENCH / "stage49_converge.md").write_text(text)
    return text


if __name__ == "__main__":
    print(table())
