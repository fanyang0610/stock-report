"""The US history's quality measurement beside the published factors (docs/archive/STAGES-1-30.md, stage 30 (a); BACKTEST.md 33):
each quality component's top fifth minus bottom fifth on the next month's return, from the history run's frame
(backtest/qvm.py: each component a percentile within its peer group, so the fifths are taken over the pooled
percentiles), equal- and value-weighted (the month end's market value), all names and those headquartered in the US,
beside AQR's US quality-minus-junk factor and Kenneth French's RMW (robust minus weak profitability) for the same
months. It checks the measurement, not the method: a component running opposite the published factor where that factor
was strong (2021-22) is a sign of a fault to trace. Nothing is chosen on it.

Files (downloaded by hand, the user's OK of 2026-11-29; kept in data/backtest/published/):
- AQR, "Quality Minus Junk: Factors, Monthly", https://www.aqr.com/insights/datasets/quality-minus-junk-factors-monthly
  (Quality-Minus-Junk-Factors-Monthly.xlsx, sheet "QMJ Factors", column USA; excess returns, decimals).
- Kenneth French's data library, F-F_Research_Data_5_Factors_2x3_CSV.zip (monthly RMW, in percent).

Stage 30 ran it on the stage 29 frame (kept as data/backtest/qvm_us_s29.pkl: the three ingredients that left,
margin stability, debt and the 5-year growth, and the old family as "quality s29") joined to the stage 30 frame (net
issuance and the new family); without the old frame, the current one alone.

  uv run --group backtest python -m backtest.published
"""

import numpy as np
import pandas as pd

from backtest import panel
from backtest.funnel import PERIODS

SRC = panel.BT / "published"
COMPONENTS = ["gpa", "cash", "debt", "prof8", "gm8", "vol", "roa5", "iss"]
START = "2018-01"


def qmj() -> pd.Series:
    """AQR's US QMJ by month ('YYYY-MM'), decimals."""
    raw = pd.read_excel(SRC / "qmj_monthly.xlsx", sheet_name="QMJ Factors", header=None)
    head = raw.index[raw.iloc[:, 0].astype(str).str.strip() == "DATE"][0]
    t = raw.iloc[head + 1:].set_axis(raw.iloc[head].astype(str).str.strip(), axis=1)
    month = pd.to_datetime(t["DATE"], format="%m/%d/%Y", errors="coerce").dt.strftime("%Y-%m")
    return pd.to_numeric(t["USA"], errors="coerce").set_axis(month).dropna()


def rmw() -> pd.Series:
    """French's RMW by month, decimals (the monthly block before the annual one)."""
    lines = (SRC / "F-F_Research_Data_5_Factors_2x3.csv").read_text().splitlines()
    rows = [x.split(",") for x in lines if x[:6].isdigit() and len(x.split(",")[0].strip()) == 6]
    return pd.Series({f"{r[0][:4]}-{r[0][4:6]}": float(r[4]) / 100 for r in rows})


def spreads(f: pd.DataFrame) -> pd.DataFrame:
    """Month (the return's month, 'YYYY-MM') × (component, weighting, names): top fifth minus bottom fifth of the next
    month's return. A month end's portfolio earns the following month."""
    f = f[f["ret_1m"].notna() & (f["date"] >= START)].copy()
    f["month"] = (pd.PeriodIndex(f["date"], freq="M") + 1).astype(str)
    out = {}
    for names, g0 in (("all", f), ("US", f[f["country"] == "United States"])):
        for c in COMPONENTS + ["quality", "quality_s29"]:
            col = f"f_{c}" if c.startswith("quality") else f"p_{c}"
            if col not in g0:
                continue
            pct = g0.groupby(["date", "peers"])[col].rank(pct=True) if c.startswith("quality") else g0[col]
            for w in ("equal", "value"):
                weight = pd.Series(1.0, g0.index) if w == "equal" else g0["mcap"]
                leg = lambda m: (g0["ret_1m"] * weight)[m].groupby(g0["month"][m]).sum() / weight[m].groupby(g0["month"][m]).sum()
                out[(c, w, names)] = leg(pct > 0.8) - leg(pct <= 0.2)
    return pd.DataFrame(out).sort_index()


def table(s: pd.DataFrame, q: pd.Series, r: pd.Series) -> pd.DataFrame:
    """Per series: the mean a year (12 × the monthly mean), its correlation with QMJ and RMW, the share of months with
    QMJ's sign, and the mean a year by sub-period; the published factors' own rows on the same months."""
    months = s.index[s.index.isin(q.index)]
    cols = {k: s.loc[months, k] for k in s} | {("AQR QMJ (US)", "", ""): q.reindex(months),
                                               ("French RMW", "", ""): r.reindex(months)}
    rows = {}
    for k, x in cols.items():
        x = x.dropna()
        row = {"months": len(x), "a year": 12 * x.mean(), "corr QMJ": x.corr(q.reindex(x.index)),
               "corr RMW": x.corr(r.reindex(x.index)), "QMJ's sign": (np.sign(x) == np.sign(q.reindex(x.index))).mean()}
        for p, (a, b) in PERIODS.items():
            y = x[(x.index >= a[:7]) & (x.index <= b[:7])]
            row[p] = 12 * y.mean() if len(y) else np.nan
        rows[" ".join(v for v in k if v)] = row
    return pd.DataFrame(rows).T


def main() -> None:
    f = pd.read_pickle(panel.BT / "qvm_us.pkl")
    if (old := panel.BT / "qvm_us_s29.pkl").exists():
        o = pd.read_pickle(old).set_index(["date", "code"])
        o = o[[c for c in ("p_gm8", "p_debt", "p_roa5") if c in o]].assign(f_quality_s29=o["f_quality"])
        f = f.join(o, on=["date", "code"])
    q, r = qmj(), rmw()
    s = spreads(f)
    t = table(s, q, r)
    pd.set_option("display.width", 250)
    print(f"US quality components, top fifth − bottom fifth, next month's return, {s.index[0]}..{s.index[-1]} "
          f"(QMJ to {q.index[-1]}, RMW to {r.index[-1]})")
    print(t.round(3).to_string())


if __name__ == "__main__":
    main()
