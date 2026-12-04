"""Stage 43 (a): Liu, Stambaugh and Yuan's (2019, "Size and value in China", JFE; NBER w24458, read in full) value and
turnover factors, VMG and PMO, rebuilt on our data and set beside the authors' published CH-4 series
(data/backtest/published/CH_4_fac_update_20211231.csv, Stambaugh's page, monthly 2000-01..2021-12).

As built (the paper's section 5.1, 7.1 and appendix A): every A-share of the main boards and the GEM (codes 60, 00, 30);
out are those listed under six months, with under 120 trading days in the last 250 or under 15 in the last 20, and the
smallest 30% by market value at the month end (shell value); the rest split at their median value (small, big) and,
separately, at the 30th and 70th percentiles of the sort (E/P: top 30% value, bottom 30% growth; abnormal turnover:
bottom 30% pessimistic, top 30% optimistic); six value-weighted portfolios (weight: price × total shares), held one
month. VMG = ½(S/V + B/V) − ½(S/G + B/G); PMO = ½(S/P + B/P) − ½(S/O + B/O); SMB the average of the two sorts' size
legs; MKT the universe's value-weighted return less the published one-year deposit rate. E/P: the latest 扣非 profit
public by the month end over price × total shares, losses included in the sort (a loss is the lowest E/P, so growth);
abnormal turnover: the last 20 trading days' average daily volume over total shares, over the last 250 days'.
Not as built: our shares are Eastmoney's total (A, B and H) for the weights as well as the ratios (the paper weights by
A shares only); delisted names' last month ends at their last trade; the years are 2018-2026 (the paper's 2000-2016
come from the published series). "The latest 扣非 profit" is read three ways (trailing 12 months, the year to date as
reported, the latest quarter): the latest quarter alone matches the published VMG (correlation 0.994 over 35 months,
against 0.972 and 0.955), so that is the paper's E/P (EP_PAPER).

  uv run python -m backtest.lsy panel     # the month-end panel of every A-share: data/backtest/lsy_cn.pkl (~5 min)
  uv run python -m backtest.lsy factors   # the rebuilt factors against the published ones, and by year
"""

import sys
import warnings

import numpy as np
import pandas as pd

from backtest import dead, panel, turn
from stockreport import history, signals

PANEL, PUBLISHED = panel.BT / "lsy_cn.pkl", panel.BT / "published" / "CH_4_fac_update_20211231.csv"
PAPER_CODES, EP_PAPER = r"^(60|00|30)", "ep_q"
LISTED_DAYS, YEAR_DAYS, MONTH_DAYS, YEAR_MIN, MONTH_MIN = 125, 250, 20, 120, 15  # six months ~ 125 trading days


def volumes(days: np.ndarray, codes: np.ndarray) -> np.ndarray:
    """Daily share volume (trading day × code): Baostock's for the frame's names (cn_turn) and the others to the 通达信
    packages' start (cn_turn_rest), the packages' after, the delisted names' own rows."""
    start = (panel.BT / "tdx_start.txt").read_text().strip()
    parts = [turn.load()[["date", "code", "volume"]],
             pd.read_csv(turn.REST, dtype={"code": str, "date": str}, usecols=["date", "code", "volume"])]
    tdx = pd.concat([pd.read_csv(p, dtype={"code": str}, usecols=["date", "code", "volume"])
                     for p in sorted((panel.BT / "tdx").glob("*.csv.gz"))])
    parts.append(tdx[tdx["date"] >= start])
    if t := dead.cn_tables():
        parts.append(t["daily"][["date", "code", "volume"]])
    v = pd.concat(parts)
    v = v[v["code"].isin(set(codes)) & v["date"].isin(set(days)) & (v["volume"] > 0)]
    v = v.drop_duplicates(["date", "code"], keep="last")  # the packages' day wins over Baostock's (the same shares)
    out = np.full((len(days), len(codes)), np.nan, dtype=np.float32)
    out[np.searchsorted(days, v["date"].to_numpy()), np.searchsorted(codes, v["code"].to_numpy())] = v["volume"].to_numpy()
    return out


def earnings(deduct: pd.DataFrame, day: str) -> pd.DataFrame:
    """Per stock, its 扣非 profit public by `day` three ways: trailing 12 months, the latest report's year to date, and
    the latest quarter alone (the year to date less the report before it; a first quarter is its own)."""
    public = deduct[(deduct["notice_date"] <= day) & deduct["deduct"].notna()]
    ytd = public.pivot_table(index="code", columns="period", values="deduct", aggfunc="last")
    span = pd.period_range(ytd.columns.min(), ytd.columns.max(), freq="Q")
    ytd = ytd.reindex(columns=[q.end_time.strftime("%Y-%m-%d") for q in span])
    single = ytd - ytd.shift(1, axis=1)
    first = [c.endswith("-03-31") for c in ytd.columns]
    single.loc[:, first] = ytd.loc[:, first]
    ttm = single.T.rolling(4, min_periods=4).sum().T
    latest = public.groupby("code")["period"].max()
    rows, cols = ytd.index.get_indexer(latest.index), ytd.columns.get_indexer(latest.to_numpy())
    pick = lambda m: m.to_numpy()[rows, cols]
    return pd.DataFrame({"e_ttm": pick(ttm), "e_ytd": pick(ytd), "e_q": pick(single)}, index=latest.index)


def build() -> pd.DataFrame:
    """The month-end panel: every A-share with a value on that day, its filters, its E/P three ways, its E/P on the
    normal year's profit (signals.long_run's norm8: stage 43 (c)), abnormal turnover, and its next month's and next 12
    months' return (month-end to month-end; a name that stopped trading stays flat)."""
    warnings.simplefilter("ignore")
    px = panel.CNPrices()
    days, codes = px.days, px.codes
    ends = [i for i in np.nonzero(px.eom)[0] if i < len(days) - 1]  # the last day is a partial month
    vol = volumes(days, codes)
    val = panel.cn_valuations()
    val = val[val["code"].isin(set(codes))]
    shares = val.pivot_table(index="date", columns="code", values="shares", aggfunc="last").reindex(columns=codes)
    shares = shares.reindex(days).ffill().bfill().to_numpy(dtype=np.float32)  # month-end counts, carried to each day
    turnover = np.where(px.traded, vol / shares, np.nan)
    first = px.traded.argmax(axis=0)
    deduct = pd.read_csv(history.HISTORY / "cn_deduct.csv.gz", dtype={"code": str, "period": str, "notice_date": str})
    years = history.YEARS["cn"]()
    rows = []
    for k, i in enumerate(ends):
        day = str(days[i])
        if i < YEAR_DAYS - 1:
            continue
        v = val[val["date"] == day].set_index("code")
        if v.empty:
            continue
        c = np.array([px.col[x] for x in v.index])
        nxt = ends[k + 1: k + 13]
        g = pd.DataFrame({"date": day, "mcap": v["mcap"].to_numpy(), "board": v["board"].to_numpy()}, index=v.index)
        g["age"] = i - first[c]
        g["n250"] = px.traded[i - YEAR_DAYS + 1: i + 1, c].sum(axis=0)
        g["n20"] = px.traded[i - MONTH_DAYS + 1: i + 1, c].sum(axis=0)
        g["abturn"] = (np.nanmean(turnover[i - MONTH_DAYS + 1: i + 1, c], axis=0)
                       / np.nanmean(turnover[i - YEAR_DAYS + 1: i + 1, c], axis=0))
        g["r1"] = px.level[nxt[0], c] / px.level[i, c] - 1 if nxt else np.nan
        g["r12"] = px.level[nxt[11], c] / px.level[i, c] - 1 if len(nxt) == 12 else np.nan
        e = earnings(deduct, day).reindex(g.index)
        for col in e:
            g["ep_" + col[2:]] = e[col] / g["mcap"]
        g["ep8"] = signals.long_run(years, day)["norm8"].reindex(g.index) / g["mcap"]
        rows.append(g)
        print(day, len(g), flush=True)
    out = pd.concat(rows).rename_axis("code").reset_index()
    out.to_pickle(PANEL)
    return out


# ---------------------------------------------------------------- the factors

def universe(p: pd.DataFrame) -> pd.DataFrame:
    """The paper's universe at each month end: its boards, its filters, the smallest 30% out."""
    p = p[p["code"].str.match(PAPER_CODES) & (p["age"] >= LISTED_DAYS) & (p["n250"] >= YEAR_MIN)
          & (p["n20"] >= MONTH_MIN) & p["mcap"].gt(0) & p["r1"].notna()]
    return p[p.groupby("date")["mcap"].rank(pct=True) > 0.3]


def vw(g: pd.DataFrame, ret: str = "r1", weight: str | None = "mcap") -> float:
    return float(np.average(g[ret], weights=g[weight])) if weight else float(g[ret].mean())


def legs(g: pd.DataFrame, col: str, high_long: bool, ret: str = "r1", weight: str | None = "mcap",
         size: bool = True, cut: float = 0.3) -> dict:
    """One month's 2×3 (or, `size` False, one-way) sort on `col`: the long and short legs' returns and the field's
    (with the size split, each the average of the small and big halves' value-weighted returns, as the paper's)."""
    g = g[g[col].notna()]
    halves = [g[g["mcap"] < g["mcap"].median()], g[g["mcap"] >= g["mcap"].median()]] if size else [g]
    lo, hi = g[col].quantile(cut), g[col].quantile(1 - cut)  # breakpoints over the whole universe (NYSE-style: all)
    out = {"low": [], "high": [], "field": []}
    for h in halves:
        out["low"].append(vw(h[h[col] <= lo], ret, weight))
        out["high"].append(vw(h[h[col] >= hi], ret, weight))
        out["field"].append(vw(h, ret, weight))
    m = {k: np.mean(v) for k, v in out.items()}
    long, short = ("high", "low") if high_long else ("low", "high")
    return {"long": m[long], "short": m[short], "field": m["field"], "spread": m[long] - m[short],
            "small": out["field"][0] if size else np.nan, "big": out["field"][-1]}


def factors(p: pd.DataFrame, ep: str = EP_PAPER) -> pd.DataFrame:
    """The rebuilt monthly factors (in %, dated by the month they are earned in, as the published file)."""
    rows = []
    for d, g in universe(p).groupby("date"):
        v, t = legs(g, ep, True), legs(g.dropna(subset=["abturn"]), "abturn", False)
        rows.append({"month": (pd.Period(d[:7], "M") + 1).strftime("%Y-%m"), "mkt": 100 * vw(g), "VMG": 100 * v["spread"],
                     "PMO": 100 * t["spread"], "SMB": 50 * ((v["small"] - v["big"]) + (t["small"] - t["big"]))})
    return pd.DataFrame(rows).set_index("month")


def published() -> pd.DataFrame:
    x = pd.read_csv(PUBLISHED, skiprows=9)
    x["month"] = x["mnthdt"].astype(str).str[:4] + "-" + x["mnthdt"].astype(str).str[4:6]
    return x.set_index("month")[["rf_mon", "mktrf", "VMG", "SMB", "PMO"]].astype(float)


def nw_t(x: pd.Series, lags: int = 0) -> float:
    """The mean's t-statistic, Newey-West with `lags` (0: the plain one)."""
    x = np.asarray(pd.Series(x).dropna(), float)
    n, e = len(x), x - x.mean()
    v = e @ e / n
    for lag in range(1, lags + 1):
        v += 2 * (1 - lag / (lags + 1)) * (e[lag:] @ e[:-lag]) / n
    return float(x.mean() / np.sqrt(v / n))


def by_year(s: pd.Series) -> pd.DataFrame:
    """A monthly series (%) by calendar year: the year's sum (points a year), its months' mean, a 95% interval for the
    year's sum from the months' spread (±1.96 × sd × √n)."""
    g = s.groupby(s.index.str[:4])
    t = pd.DataFrame({"year": g.sum(), "months": g.size(), "sd": g.std()})
    t["lo"], t["hi"] = t["year"] - 1.96 * t["sd"] * np.sqrt(t["months"]), t["year"] + 1.96 * t["sd"] * np.sqrt(t["months"])
    return t.drop(columns="sd").round(1)


def compare(p: pd.DataFrame) -> None:
    pub = published()
    for ep in ("ep_ttm", "ep_ytd", "ep_q"):
        ours = factors(p, ep)
        both = ours.join(pub, rsuffix="_pub", how="inner")
        both["MKT"] = both["mkt"] - both["rf_mon"]
        print(f"\n-- E/P on {ep[3:]}: {len(both)} months in both ({both.index[0]}..{both.index[-1]}); PMO's "
              f"{both['PMO'].notna().sum()}")
        for c, pc in (("MKT", "mktrf"), ("SMB", "SMB_pub"), ("VMG", "VMG_pub"), ("PMO", "PMO_pub")):
            x = both[[c, pc]].dropna()
            print(f"   {c:5s} correlation {x[c].corr(x[pc]):.3f}; mean a month ours {x[c].mean():+.2f}%, published "
                  f"{x[pc].mean():+.2f}%; tracking sd {(x[c] - x[pc]).std():.2f}%")
    ours = factors(p)
    print("\n-- published, the paper's years (2000-2016) and after (2017-2021), mean a month (t):")
    for name, part in (("2000-2016", pub.loc["2000-01":"2016-12"]), ("2017-2021", pub.loc["2017-01":"2021-12"])):
        print("   " + name + ": " + ", ".join(f"{c} {part[c].mean():+.2f}% ({nw_t(part[c]):+.1f})" for c in ("VMG", "PMO", "SMB")))
    print(f"   rebuilt {ours.index[0]}..{ours.index[-1]}: " + ", ".join(f"{c} {ours[c].mean():+.2f}% ({nw_t(ours[c]):+.1f}, {ours[c].notna().sum()} months)"
                                          for c in ("VMG", "PMO", "SMB")))
    joined = pd.concat([pub[["VMG", "PMO"]].loc[:"2018-12"], ours[["VMG", "PMO"]].loc["2019-01":]])
    for c in ("VMG", "PMO"):
        print(f"\n-- {c} by year (published to 2018, rebuilt from 2019; points a year, 95% interval)\n"
              + by_year(joined[c]).to_string())


if __name__ == "__main__":
    pd.set_option("display.width", 200)
    if sys.argv[1] == "panel":
        build()
    else:
        compare(pd.read_pickle(PANEL))
