"""Stage 44: where the US score's missing skill is, and why (docs/PLAN.md entry 44; finding S4 of
docs/reviews/REVIEW-2026-11-29.md; BACKTEST.md section 44). It decides nothing by itself: a fault found is fixed where it
is, and the method changes only under rule 12.

- `where`: for each component, family and the score, on the history frame (backtest/qvm.py frame us): the mean rank
  correlation with the next 12 months' return (the return less its peer group's mean), and the top fifth minus the
  bottom fifth within peer groups (each name's percentile among its peers, as the score ranks), equal- and
  value-weighted; by formation year, peer group and size, and without each date's largest winners.
- `published`: value, momentum, low volatility and quality beside published US series for the same months: French's HML
  (the 5-factor file stage 30 kept), his momentum factor where its file is kept, and six published index funds' returns
  less their pair's (funds), as stage 30 put quality beside AQR's QMJ and French's RMW (backtest/published.py).

  uv run python -m backtest.us_score where|published [frame.pkl]
"""

import sys
import warnings

import numpy as np
import pandas as pd

from backtest import panel, published

COLS = ["p_ep", "p_bp", "p_sp", "p_ev", "p_ep8", "f_value", "p_gpa", "p_cash", "p_prof8", "p_vol", "p_iss", "f_quality",
        "p_mom", "p_pg", "p_rg", "f_momentum", "score"]
EARLY, LATE = ("2018-01", "2021-10"), ("2021-11", "2025-09")  # stage 43's halves of the formation months


def nw(x: pd.Series, lags: int) -> float:
    """Newey-West t of a series' mean (Bartlett weights); overlapping 12-month windows need lags 12 and still flatter."""
    x = np.asarray(x.dropna(), float)
    n = len(x)
    if n < 3:
        return np.nan
    e = x - x.mean()
    s = e @ e / n + sum(2 * (1 - k / (lags + 1)) * (e[k:] @ e[:-k]) / n for k in range(1, min(lags, n - 1) + 1))
    return x.mean() / np.sqrt(s / n)


def prepared(f: pd.DataFrame, ret: str = "ret_12m") -> pd.DataFrame:
    g = f[f[ret].notna()].copy()
    g["x"] = g[ret] - g.groupby(["date", "peers"])[ret].transform("mean")  # the return against its peers'
    g["sz"] = np.where(g["mcap_rank"] <= g.groupby("date")["mcap_rank"].transform("median"), "larger half", "smaller half")
    g["half"] = np.select([g["date"].between(*EARLY), g["date"].between(*LATE)], ["earlier", "later"], "")
    return g


def spread(g: pd.DataFrame, col: str, value: bool = False) -> pd.Series:
    """Per date: the top fifth's mean return against its peers less the bottom fifth's, each name's percentile taken
    among its peers (p_ columns already are); value: weighted by market value."""
    pct = g[col] if col.startswith("p_") else g.groupby(["date", "peers"])[col].rank(pct=True)
    w = g["mcap"] if value else pd.Series(1.0, g.index)
    leg = lambda m: (g["x"] * w)[m].groupby(g["date"][m]).sum() / w[m].groupby(g["date"][m]).sum()
    return (leg(pct > 0.8) - leg(pct <= 0.2)).dropna()


def ic(g: pd.DataFrame, col: str) -> pd.Series:
    ok = g[col].notna()
    return g[ok].groupby("date").apply(lambda d: d[col].rank().corr(d["x"].rank()) if len(d) > 20 else np.nan).dropna()


def row(g: pd.DataFrame, col: str, lags: int = 12) -> dict:
    s, v, r = spread(g, col), spread(g, col, True), ic(g, col)
    return {"equal": 100 * s.mean(), "t": nw(s, lags), "value": 100 * v.mean(), "t v": nw(v, lags),
            "rank corr": r.mean(), "t rc": nw(r, lags), "dates": len(s)}


def where(f: pd.DataFrame) -> None:
    g = prepared(f)
    print(f"US frame: {g['date'].min()}..{g['date'].max()}, {g['date'].nunique()} formation months with 12 months, "
          f"{len(g)} rows. Points of 12-month return a year, top fifth − bottom fifth within peers; t Newey-West (12).")
    print("\n-- all names\n" + pd.DataFrame({c: row(g, c) for c in COLS}).T.round(2).to_string())
    one = prepared(f, "ret_1m")
    print("\n-- 1 month, a year (×12)\n" + pd.DataFrame({c: {k: v * (12 if k in ("equal", "value") else 1)
                                                              for k, v in row(one, c, 1).items()} for c in COLS}).T.round(2).to_string())
    for cut in (0.01, 0.05):
        top = g.groupby("date")["ret_12m"].transform(lambda r: r >= r.quantile(1 - cut))
        print(f"\n-- without each date's top {cut:.0%} of 12-month returns\n"
              + pd.DataFrame({c: row(g[~top], c) for c in COLS}).T.round(2).to_string())
        fifth = np.ceil(5 * g.groupby(["date", "peers"])["score"].rank(pct=True)).clip(1, 5)
        print("   share of those winners in each fifth of the score among its peers (bottom..top): "
              + str((fifth[top].value_counts(normalize=True).sort_index()).round(2).to_list()))
    for key, label in (("half", "halves"), ("sz", "size"), ("year", "formation year"), ("peers", "peer group")):
        if key == "year":
            g["year"] = g["date"].str[:4]
        print(f"\n-- by {label}: equal spread (t) | value spread | rank corr")
        out = {}
        for k, d in g.groupby(key):
            if k == "" or d["date"].nunique() < 6:
                continue
            out[k] = {c: f"{row(d, c)['equal']:+.1f} ({row(d, c)['t']:+.1f}) | {row(d, c)['value']:+.1f} | {row(d, c)['rank corr']:+.3f}"
                      for c in ("f_value", "f_quality", "f_momentum", "score")} | {"rows": len(d)}
        print(pd.DataFrame(out).T.to_string())


def ff(name: str, col: int) -> pd.Series:
    """A Kenneth French monthly series (the first block of a CSV in data/backtest/published/), decimals."""
    lines = (published.SRC / name).read_text(errors="ignore").splitlines()
    out, started = {}, False
    for x in lines:
        p = [v.strip() for v in x.split(",")]
        if len(p[0]) == 6 and p[0].isdigit():
            started = True
            out[f"{p[0][:4]}-{p[0][4:]}"] = float(p[col]) / 100
        elif started and p[0] == "":
            break
    return pd.Series(out)


def monthly(f: pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    """Return month × (column, weighting): the top fifth less the bottom fifth of the next month's return (stage 30's
    published.spreads, the raw return: French's factors aren't sector-neutral)."""
    g = f[f["ret_1m"].notna()].copy()
    g["month"] = (pd.PeriodIndex(g["date"], freq="M") + 1).astype(str)
    out = {}
    for c in cols:
        pct = g[c] if c.startswith("p_") else g.groupby(["date", "peers"])[c].rank(pct=True)
        for w in ("equal", "value"):
            weight = pd.Series(1.0, g.index) if w == "equal" else g["mcap"]
            leg = lambda m: (g["ret_1m"] * weight)[m].groupby(g["month"][m]).sum() / weight[m].groupby(g["month"][m]).sum()
            out[(c, w)] = leg(pct > 0.8) - leg(pct <= 0.2)
    return pd.DataFrame(out).sort_index()


FUNDS = {"value": ("VLUE", "SPY"), "value (Russell)": ("IWD", "IWF"), "momentum": ("MTUM", "SPY"),
         "low volatility": ("SPLV", "SPY"), "minimum volatility": ("USMV", "SPY"), "quality": ("QUAL", "SPY")}
PAIRS = {"p_bp": "French HML", "p_ep": "French HML", "p_sp": "French HML", "p_ev": "French HML", "f_value": "French HML", "p_mom": "momentum",
         "f_momentum": "momentum", "p_vol": "low volatility", "f_quality": "quality", "score": "French HML"}


def funds() -> dict[str, pd.Series]:
    """Each published index fund's monthly total return less its pair's (data/backtest/published/us_factor_etfs.csv.gz,
    Yahoo's monthly adjusted closes): MSCI USA Enhanced Value (VLUE), Russell 1000 Value less Growth (IWD, IWF), MSCI
    USA Momentum (MTUM), S&P 500 Low Volatility (SPLV), MSCI USA Minimum Volatility (USMV), MSCI USA Sector Neutral
    Quality (QUAL), each against SPY. Long-only tilts, not long-short factors: their correlation with a spread says
    whether the two move together, their level is the published tilt's own result over the months."""
    e = pd.read_csv(published.SRC / "us_factor_etfs.csv.gz").pivot(index="month", columns="code", values="ret")
    return {k: (e[a] - e[b]).dropna() for k, (a, b) in FUNDS.items()}


def compare(f: pd.DataFrame) -> None:
    series = {"French HML": ff("F-F_Research_Data_5_Factors_2x3.csv", 3)}
    if (published.SRC / "F-F_Momentum_Factor.csv").exists():
        series["French Mom"] = ff("F-F_Momentum_Factor.csv", 1)
    series |= funds()
    s = monthly(f, list(PAIRS))
    months = s.index[s.index.isin(series["French HML"].index)]
    rows = {}
    for k in list(s) + list(series):
        x = (s[k] if k in s else series[k]).reindex(months).dropna()
        ref = PAIRS[k[0]] if k in s else k
        r = {"months": len(x), "a year": 12 * x.mean(), "t": nw(x, 1), "published": ref,
             "corr": x.corr(series[ref].reindex(x.index)) if k in s else 1.0,
             "corr HML": x.corr(series["French HML"].reindex(x.index))}
        for p, (a, b) in (("earlier", EARLY), ("later", LATE)):
            y = x[(x.index > a) & (x.index <= str(pd.Period(b, "M") + 1))]
            r[p] = 12 * y.mean()
        rows[" ".join(k) if isinstance(k, tuple) else k] = r
    pd.set_option("display.width", 250)
    print(f"US components and families, top fifth − bottom fifth (within peers), next month's return, {months[0]}..{months[-1]};"
          " published series over the same months ('a year' = 12 × the monthly mean)")
    print(pd.DataFrame(rows).T.round(3).to_string())


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    pd.set_option("display.width", 250)
    frame = pd.read_pickle(sys.argv[2] if len(sys.argv) > 2 else panel.BT / "qvm_us.pkl")
    {"where": where, "published": compare}[sys.argv[1]](frame)
