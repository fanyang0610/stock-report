"""The history's tables: the app's own score (stockreport.score) on every month-end snapshot (backtest/run.py), with each
stock's return over the next month and the next twelve and the index fund's. backtest/lists.py reads them for what the three
lists would have returned (docs/PLAN.md, "What to expect").

- Quality's net share issuance comes from the counts each market's live build reads (US SEC's year-end counts, HK the EPS
  denominator, history.issuance; CN Eastmoney's month-end totals less the bonus shares, cn_issuance).
- The names a survivor-only history leaves out (backtest/dead.py): CN's delisted A-shares and HK's delisted names the free
  sources keep enter the snapshots; no free source keeps delisted US prices.
- Free float then: CN market value × today's CSI 300 float factor (the median outside it; float_factors), HK market value ×
  today's HK-listed share of all shares, US market value. Months run month end to month end (CN: trading days).
- The snapshots have no consensus estimates (CN's only from 2026) and Yahoo keeps no history of EBIT, debt, cash and accruals,
  so the score has no forward E/P or revisions here; the long-run components come from the annual reports public by each
  date. The US's EBIT/EV comes from SEC filings as filed (backtest/fetch.py sec-balance; CN and HK have none).
- They carry no dividends, so the history's dividend yield is missing (skipped like any missing component), not 0: a 0 for
  every stock made its percentile one value per sector, which sorted sectors by their size.
- CN 扣非 figures are Eastmoney's latest (restated) ones under the first notice date. The score's financials are set by today's definitions
  (stockreport.universe) on each snapshot.

  uv run python -m backtest.qvm cn|us|hk   # the score on every snapshot: data/backtest/qvm_<market>.pkl
"""

import sys
import warnings
from datetime import timedelta

import numpy as np
import pandas as pd

from backtest import panel, run
from stockreport import cycle, history, signals, universe
from stockreport.config import CONFIG
from stockreport.fetch import eastmoney, sec, swclass, yahoo
from stockreport.score import score

FAMILY_COLS = [f"f_{f}" for f in signals.FAMILIES]
KEEP = ["name", "sector", "peers", "financial", "country", "mcap_rank", "mcap", "price", "score",
        "vol_1y", "c_ep", "c_ep8"] + FAMILY_COLS


# ---------------------------------------------------------------- the score on each snapshot

def quote_per(market: str, m: str, day, fx_month: pd.DataFrame | None) -> pd.Series | None:
    """Quote-currency units per unit of each reporting currency on the snapshot's day, for the years' average profit
    (signals.long_run; the live build takes today's rates, history.quote_per): US that month's Yahoo FX, as the
    snapshot's own figures (panel.us_snapshot); HK Yahoo's daily <CUR>CNY=X (yahoo.cny_per); CN None."""
    if market == "cn":
        return None
    if market == "us":
        fx = pd.Series({c[:3]: fx_month.at[m, c] for c in fx_month.columns if c.endswith("=X")})  # units per US dollar
        return 1 / pd.concat([fx, pd.Series({"USD": 1.0})])
    cur = pd.Series(sorted(set(pd.read_csv(yahoo.FX_CNY)["currency"]) | {"CNY"}))
    per = yahoo.cny_per(cur, pd.Series([day.isoformat()] * len(cur)))
    return pd.Series((per / per[cur == "HKD"].iloc[0]).to_numpy(), index=cur)


def cn_counts() -> tuple[pd.DataFrame, pd.DataFrame]:
    """CN net issuance's inputs: every A-share's total shares at each month end (Eastmoney's, as of the day, delisted
    names too: panel.cn_valuations) and the bonus shares since 2017 (backtest/fetch.py bonus) as signals.issuance's
    splits."""
    v = panel.cn_valuations()
    v = v.assign(month=v["date"].str[:7]).sort_values("date").drop_duplicates(["month", "code"], keep="last")
    b = pd.read_csv(panel.BT / "cn_bonus.csv.gz", dtype={"code": str, "ex_date": str})
    return v, pd.DataFrame({"code": b["code"], "date": b["ex_date"], "ratio": 1 + b["bonus"]})


def cn_issuance(v: pd.DataFrame, bonus: pd.DataFrame, m: str) -> pd.Series:
    """The month end's total shares against those 12 month ends earlier, less the bonus shares between (exact: the
    counts are as of their days), as the live build's universe.cn_issuance."""
    now, then = (v[v["month"] == k].set_index("code") for k in (m[:7], str(pd.Period(m[:7], "M") - 12)))
    counts = pd.DataFrame({"shares": now["shares"], "before": then["shares"].reindex(now.index),
                           "since": then["date"].reindex(now.index)})
    return signals.issuance(counts, bonus[bonus["date"] <= now["date"].max()], exact=True)


def prepare(s: pd.DataFrame, market: str, m: str, ytd: pd.DataFrame | None) -> pd.DataFrame:
    """The live universe's extra columns for one snapshot: sector, year-to-date figures for the cash backing, and the
    US preferred-equity shares."""
    s = s.copy()
    day = run.day_of(market, m)
    if market == "cn":
        s["sector"] = s["industry"].str[2:4].map(swclass.L1).fillna("未分类")
        s["financial"] = s["sector"].isin(universe.CN_FINANCIAL)
        key = pd.MultiIndex.from_arrays([s.index, s["period"]])
        s["revenue_ytd"], s["np_ytd"] = (ytd[c].reindex(key).to_numpy() for c in ("revenue", "np"))
        s["ocf_ytd"] = s["ocfps"] * s["shares"]
    elif market == "hk":
        s["sector"] = s["industry_type"].fillna("").str.split("-").str[0].replace("", "未分类")
        s["financial"] = s["industry_type"].fillna("").str.split("-").str[-1].isin(CONFIG["peers"]["financial_industries_hk"])
        s["revenue_ytd"] = ytd["revenue"].reindex(pd.MultiIndex.from_arrays([s.index, s["period"]])).to_numpy()
        s["np_ytd"], s["ocf_ytd"] = s["np"], s["ocf"]  # CNY, as the revenue
    else:
        s["cik"] = sec.load_ciks().reindex(s.index)
        s["sector"] = universe.us_sector(s)
        s["financial"] = universe.us_financial(s["industry_raw"], s["cik"])
        pref = history.us_preferred(s, day)[["pref_share", "pref_div_share"]]
        s = s.join(pref).fillna({"pref_share": 0.0, "pref_div_share": 0.0})
    s["fin_sector"] = universe.fin_sector(s, market)
    s["div_yield"] = np.nan  # no dividend history: missing, not 0 (old cached snapshots hold 0)
    return s


def frame(market: str) -> pd.DataFrame:
    warnings.simplefilter("ignore")
    panel.setup_history(market)
    snaps, rows, ytd, deduct = run.load(market), [], None, None
    if market == "cn":
        ytd = panel.cn_results().drop_duplicates(["code", "period"]).set_index(["code", "period"])
        deduct = pd.read_csv(eastmoney.CN_DEDUCT, dtype={"code": str, "period": str, "notice_date": str})
    if market == "hk":
        ytd = history.hk_results().sort_values("date_type").drop_duplicates(["code", "period"]).set_index(["code", "period"])
    years = history.YEARS[market]()
    fx_month = panel.Monthly(market).close if market == "us" else None
    counts = cn_counts() if market == "cn" else None  # CN's month-end totals and bonus shares
    names = pd.concat([d["snap"]["name"] for d in snaps.values()])
    ind = cycle.industries(market, pd.Index(names.index.unique()), names[~names.index.duplicated(keep="last")])
    for m, d in snaps.items():
        if m < run.START.get(market, ""):
            continue
        s = prepare(d["snap"], market, m, ytd)
        day = run.day_of(market, m)
        s = s.join(signals.long_run(years, day.isoformat(), quote_per(market, m, day, fx_month)))
        s["iss"] = (cn_issuance(*counts, m) if market == "cn" else history.issuance(market, day.isoformat())).reindex(s.index)
        s["cyclical"] = s.index.isin(cycle.cyclicals(years, day.isoformat(), ind))  # the type then
        cn = signals.cn_deduct(deduct, (day - timedelta(days=1)).isoformat()) if market == "cn" else None  # public before
        sc = score(s, market, cn)
        rows.append(sc.reindex(columns=KEEP + [c for c in sc if c.startswith("p_")]).join(d["fwd"]).assign(date=m))
    f = pd.concat(rows).rename_axis("code").reset_index()
    f.to_pickle(panel.BT / f"qvm_{market}.pkl")
    print(f"{market}: {f['date'].nunique()} dates, {len(f)} rows, components present "
          + str({c[2:]: round(f[c].notna().mean(), 2) for c in f if c.startswith("p_")}))
    return f


if __name__ == "__main__":
    frame(sys.argv[1])
