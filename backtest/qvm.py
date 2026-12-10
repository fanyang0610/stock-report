"""The history run (docs/PLAN.md, "The history run"; stage 1, again in stage 3 and its redo): the app's own score and
list (stockreport.score, stockreport.lists) on every month-end snapshot (backtest/run.py), each month's 20-name portfolio
and its 10 and 5 highest scores held 12 months after a round trip of costs against the index fund with dividends (SPY,
2800.HK, 510300.SS), and each family's top fifth against its bottom fifth. It fills the report's 预期 line
(data/history/expect.json) and catches bugs; it decides nothing else. Stage 5: each month's Hold and Sell 10 too
(lists.holds, lists.sells: the live rules), held the same way, with how far each stays from the fund. Stage 7: each
held year's own largest fall. Stage 45: each rating against its basket (the same sector places, every name its list
could be drawn from), the broad group its names come from, and the fund, with intervals (stockreport/baskets.py, which
the live scorecard shares), and the score's rank correlation with the next 12 months. Stage 17: each month's lists keep the month before's names within the buffer (lists.buffered), and Sell is
the live rule's expensive, low-quality names (lists.junk; the history has no distress inputs, so its safety part sits
at the middle; stage 29: CN's Sell is E/P and abnormal turnover, from Baostock's daily turn, backtest/turn.py).
Stage 30: quality's net share issuance from the counts each market's live build reads (US SEC's year-end counts, HK
the EPS denominator, history.issuance; CN Eastmoney's month-end totals less the bonus shares, cn_issuance).
Stage 17d: the same rule keeps momentum's top fifth off Sell (lists.sells; the history's momentum
family has no revisions). Stage 27: the names a survivor-only history leaves out (backtest/dead.py): CN's delisted
A-shares and HK's delisted names the free sources keep enter the snapshots; the US lists' bankruptcies are put back at
Shumway's delisting returns (expect.json's `dead`), as no free source keeps delisted US prices.
- Portfolios: the Buy rule's history each month (stage 51, backtest/buys.py: research's 买入 can't be rebuilt, so the
  value family's top share stands in for it, the two cases on the annual tables, the case's strength, the sector limit;
  until stage 50 lists.positions' sector places by free-float value, filled by the best scores) on the whole snapshot
  (the 800 largest; HK all that pass the floors), ten names, equal amounts only as a list is measured. Free float then: CN market value × today's CSI 300 float factor (the median outside it; float_factors), HK
  market value × today's HK-listed share of all shares, US market value. Held 12 months; a cohort's 12 months run month
  end to month end (CN: month-end trading days). The snapshots have no consensus estimates (CN's only from 2026) and
  Yahoo keeps no history of EBIT, debt, cash and accruals, so the score has no forward E/P or revisions here and the
  screen doesn't run; the long-run components come from the annual reports public by each date. Stage 44: the US's
  EBIT/EV comes from SEC filings as filed (backtest/fetch.py sec-balance; CN and HK have none).
- The largest fall: the Jegadeesh-Titman portfolio, 1/12 of the money in each of the last 12 cohorts, each month's
  return the cohorts' average (cost spread as 1/12 of a round trip a month), against the fund over the same months.
  And each held year's own: a cohort's largest fall from a peak within its 12 months at month-end marks, before costs,
  against the fund's over the same months (what one buyer of that month's list saw; the 预期 line's figure).
- The snapshots carry no dividends, so the history's dividend yield is missing (skipped like any missing component),
  not 0: a 0 for every stock made its percentile one value per sector, which sorted sectors by their size.
- Snapshots built before stage 1 carry inputs winsorized at 2/98% (ROE, debt, 12-1 momentum, growth: ties at the
  extremes) and dropped stocks without growth figures; US gross profit has no Yahoo fill here; all three hold today's
  listings (Eastmoney drops delisted A-shares; stage 27 adds them back from Baostock, and HK's from Tencent), and CN
  扣非 figures are Eastmoney's latest (restated) ones under the first notice date. The score's financials are set by today's definitions (stockreport.universe) on each snapshot.

  uv run python -m backtest.qvm frame cn|us|hk   # the score on every snapshot: data/backtest/qvm_<market>.pkl
  uv run python -m backtest.qvm run cn|us|hk     # portfolios and families; writes data/history/expect.json
"""

import json
import sys
import warnings
from datetime import timedelta

import numpy as np
import pandas as pd

from backtest import dead, panel, run, turn
from backtest.funnel import COST, PERIODS
from backtest.stage1 import ETF
from stockreport import baskets, cycle, history, lists, signals, universe
from stockreport.config import CONFIG, DATA
from stockreport.fetch import eastmoney, sec, swclass, yahoo
from stockreport.score import score

SIZES, HOLD = (10, 5), 12
FAMILY_COLS = [f"f_{f}" for f in signals.FAMILIES]
KEEP = ["name", "sector", "peers", "financial", "country", "mcap_rank", "mcap", "float_value", "price", "score", "distress",
        "vol_1y", "abturn", "c_ep", "c_ep8"] + FAMILY_COLS
EXPECT = history.HISTORY / "expect.json"


def float_factors(market: str) -> pd.Series:
    """Today's free-float factor per stock (CN: the CSI 300 file's, relative, as the build's universe.cn_float; HK: its
    HK-listed shares over all its shares), from the newest snapshot; US none (market value)."""
    snap = pd.read_csv(sorted((DATA / "snapshots").glob(f"*/{market}.csv.gz"))[-1], dtype={"code": str}).set_index("code")
    if market == "hk":
        listed = pd.read_csv(yahoo.HK_SHARES, dtype={"code": str}).drop_duplicates("code").set_index("code")["shares_class"]
        return (listed / snap["shares"]).dropna().clip(upper=1)
    if market == "cn":
        return snap["float_value"] / snap["mcap"]  # universe.cn_float, the members' value at the weights' date
    return pd.Series(dtype=float)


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
    s["div_yield"] = np.nan  # no dividend history: missing, not 0 (snapshots cached before stage 7 hold 0)
    return s


def frame(market: str) -> pd.DataFrame:
    warnings.simplefilter("ignore")
    panel.setup_history(market)
    snaps, rows, ytd, deduct, factor = run.load(market), [], None, None, float_factors(market)
    if market == "cn":
        ytd = panel.cn_results().drop_duplicates(["code", "period"]).set_index(["code", "period"])
        deduct = pd.read_csv(eastmoney.CN_DEDUCT, dtype={"code": str, "period": str, "notice_date": str})
    if market == "hk":
        ytd = history.hk_results().sort_values("date_type").drop_duplicates(["code", "period"]).set_index(["code", "period"])
    years = history.YEARS[market]()
    fx_month = panel.Monthly(market).close if market == "us" else None
    surge = turn.Abnormal() if market == "cn" else None  # CN Sell's abnormal turnover (stage 29; backtest/turn.py)
    counts = cn_counts() if market == "cn" else None  # CN's month-end totals and bonus shares (stage 30)
    names = pd.concat([d["snap"]["name"] for d in snaps.values()])
    ind = cycle.industries(market, pd.Index(names.index.unique()), names[~names.index.duplicated(keep="last")])
    for m, d in snaps.items():
        if m < run.START.get(market, ""):
            continue
        s = prepare(d["snap"], market, m, ytd)
        s["float_value"] = s["mcap"] * (factor.reindex(s.index).fillna(factor.median()) if len(factor) else 1.0)
        day = run.day_of(market, m)
        if surge is not None:
            s["abturn"] = surge.at(day.isoformat(), s.index)
        s = s.join(signals.long_run(years, day.isoformat(), quote_per(market, m, day, fx_month)))
        s["iss"] = (cn_issuance(*counts, m) if market == "cn" else history.issuance(market, day.isoformat())).reindex(s.index)
        s["cyclical"] = s.index.isin(cycle.cyclicals(years, day.isoformat(), ind))  # the type then (stage 50)
        cn = signals.cn_deduct(deduct, (day - timedelta(days=1)).isoformat()) if market == "cn" else None  # public before
        sc = score(s, market, cn, lines=False)
        rows.append(sc.reindex(columns=KEEP + [c for c in sc if c.startswith("p_")]).join(d["fwd"]).assign(date=m))
    f = pd.concat(rows).rename_axis("code").reset_index()
    f.to_pickle(panel.BT / f"qvm_{market}.pkl")
    print(f"{market}: {f['date'].nunique()} dates, {len(f)} rows, components present "
          + str({c[2:]: round(f[c].notna().mean(), 2) for c in f if c.startswith("p_")}))
    return f


# ---------------------------------------------------------------- portfolios

class Paths:
    """Growth of each stock from a formation date to each of the next 12 month ends, and the fund's."""

    def __init__(self, market: str, dates: list[str]):
        self.market = market
        e = pd.read_csv(panel.BT / "index_etf.csv.gz")
        self.fund = e[e["symbol"] == ETF[market]].set_index("date")["adjclose"].sort_index()
        if market == "cn":
            self.px = panel.CNPrices()
            ends = self.px.days[self.px.eom]
            self.ends = {d: [str(x) for x in ends[ends > d][:HOLD]] for d in dates}
        else:
            self.mon = panel.Monthly(market)
            months = list(self.mon.ret.index)
            self.ends = {d: months[months.index(d) + 1: months.index(d) + 1 + HOLD] for d in dates}

    def fund_level(self, day: str) -> float:
        if self.market != "cn":
            day = pd.Period(day, "M").end_time.strftime("%Y-%m-%d")
        i = self.fund.index.searchsorted(day, side="right") - 1
        return self.fund.iloc[i] if i >= 0 and day <= self.fund.index[-1] else np.nan

    def growth(self, d: str, weights: pd.Series) -> tuple[list[str], np.ndarray, np.ndarray]:
        """(month keys, the portfolio's growth since d at its weights, the fund's) at each month end after d."""
        ends = self.ends[d]
        if self.market == "cn":
            held = [c for c in weights.index if c in self.px.col]
            cols, w = [self.px.col[c] for c in held], weights[held].to_numpy()
            t = self.px.at(d)
            lv = self.px.level[[self.px.at(e) for e in ends]][:, cols] / self.px.level[t, cols]
            port = lv @ (w / w.sum())
        else:
            r = self.mon.ret.loc[ends].reindex(columns=weights.index).fillna(0)
            port = (1 + r).cumprod().to_numpy() @ (weights / weights.sum()).to_numpy()
        fund = np.array([self.fund_level(e) for e in ends]) / self.fund_level(d)
        return [e[:7] for e in ends], np.asarray(port, float), fund

    def names(self, d: str, codes: pd.Index) -> pd.Series:
        """Each name's growth over the 12 months after d (growth() is their average at its weights); a name without a
        price is left out."""
        ends = self.ends[d]
        if self.market == "cn":
            held = [c for c in codes if c in self.px.col]
            cols = [self.px.col[c] for c in held]
            return pd.Series(self.px.level[self.px.at(ends[-1]), cols] / self.px.level[self.px.at(d), cols], held)
        return (1 + self.mon.ret.loc[ends].reindex(columns=codes).fillna(0)).prod()


def month_lists(f: pd.DataFrame, market: str) -> dict[str, dict[str, pd.Series]]:
    """Each month's three ratings: the Buy rule's history (backtest/buys.py, at the market's sector limit), and Hold and
    Sell by the live rules (lists.sells, lists.holds; a name has one rating), the buffer keeping the month before's
    names, as the build keeps the newest earlier report's: rating -> month -> code -> weight (equal; the buys in the
    case's order). "group": month -> the Buy's candidates (the names with a case), its broad group. "taken": month ->
    rating -> the other ratings' names its broad group leaves out (baskets.group), as track has them."""
    from backtest import buys as buy_rule
    cfg = CONFIG["lists"]
    out, current = {"buy": {}, "hold": {}, "sell": {}, "taken": {}, "group": {}}, lists.NONE
    out["buy"], out["group"] = buy_rule.month_lists(f, market, cfg["buy_cap"].get(market) or None, True)
    for d, g in f.groupby("date"):
        g = g.set_index("code")
        taken = out["buy"].get(d, pd.Series(dtype=float)).index
        sell = lists.sells(g, cfg["sells"], taken, current["sell"], market)
        held = lists.holds(g, cfg["holds"], taken.union(sell.index), current["hold"], market).iloc[:cfg["holds"]]
        out["taken"][d] = {"hold": taken.union(sell.index), "sell": taken}
        for kind, names in (("hold", held), ("sell", sell)):
            out[kind][d] = pd.Series(1 / max(len(names), 1), index=names.index)
        current = {"buy": taken, "hold": held.index, "sell": sell.index}
    return out


def largest(picks: dict[str, pd.Series], n: int) -> dict[str, pd.Series]:
    """The n highest scores of each list (the lists are in score order; equal amounts, scaled in Paths.growth)."""
    return {d: w.iloc[:n] for d, w in picks.items()}


def comparisons(paths: Paths, f: pd.DataFrame, market: str, rated: dict, cost: float) -> dict[str, pd.DataFrame]:
    """Per rating, each formation month with 12 months: the list's, its basket's and its broad group's 12-month return
    after a round trip of costs (and each one's typical name), and the fund's."""
    rows = {kind: {} for kind in baskets.KINDS}
    for d, g in f.groupby("date"):
        g = g.set_index("code")
        keys, _, fund = paths.growth(d, rated["hold"][d])
        if len(keys) < HOLD or not np.isfinite(fund[-1]):
            continue
        for kind in baskets.KINDS:
            if d not in rated[kind]:  # no Buy list before the history has its years (backtest/buys.py)
                continue
            names = rated[kind][d].index
            at = baskets.places(g, names)
            taken = rated["taken"][d].get(kind, pd.Index([]))
            group = rated["group"][d] if kind == "buy" else baskets.group(g, kind, market, taken)
            parts = {"list": pd.Series(1 / len(names), names),
                     "basket": baskets.weights(g, baskets.field(g, kind, market), at),
                     "group": baskets.weights(g, group, at)}
            ret = paths.names(d, parts["basket"].index.union(parts["group"].index).union(names)) * (1 - cost) - 1
            row = {"fund": fund[-1] - 1}
            for part, w in parts.items():
                have = w[ret.reindex(w.index).notna()]
                row[part] = float((ret[have.index] * have).sum() / have.sum())
                row[f"{part}_mid"] = baskets.median(ret, have)
            rows[kind][d] = row
    return {kind: pd.DataFrame(r).T for kind, r in rows.items()}


def compared(kind: str, c: dict) -> str:
    """One rating's comparisons in a line each, for the history run's output."""
    out = [f"-- {kind}: 12 months, mean [95% interval], share of windows above"]
    for name, x in c.items():
        ci = "" if x["lo"] is None else f" [{x['lo']:+.1%}, {x['hi']:+.1%}]"
        out.append(f"   {name:14s} {x['mean']:+.1%}{ci}  above {x['ahead']:.0%}  ({baskets.verdict(x)}, {x['n']} windows)")
    return "\n".join(out)


def drawdown(monthly: pd.Series) -> float:
    curve = (1 + monthly).cumprod()
    return float((curve / curve.cummax() - 1).min())


def fall(path: np.ndarray) -> float:
    """The largest fall from a peak of a growth path from 1 (month-end marks)."""
    curve = np.r_[1.0, path]
    return float((curve / np.maximum.accumulate(curve) - 1).min())


def falls(w: pd.DataFrame) -> dict:
    """Each held year's own largest fall: the median year's and the fund's median, the worst year's and the fund's over
    the same months."""
    worst = w["fall"].idxmin()
    return {"fall_median": w["fall"].median(), "fall_fund_median": w["fund_fall"].median(),
            "fall_worst": w.at[worst, "fall"], "fall_worst_fund": w.at[worst, "fund_fall"], "fall_worst_start": worst}


def evaluate(paths: Paths, picks: dict[str, pd.Series], cost: float) -> tuple[pd.DataFrame, pd.Series, pd.Series]:
    """Per cohort with 12 months: its return and the fund's, its own largest fall and the fund's over the same months;
    the overlapping portfolio's monthly returns and the fund's."""
    windows, cohort_ret, fund_ret = [], {}, {}
    for d, weights in picks.items():
        keys, port, fund = paths.growth(d, weights)
        if not keys:
            continue
        if len(keys) == HOLD and np.isfinite(fund[-1]):
            windows.append({"date": d, "ret": port[-1] * (1 - cost) - 1, "fund": fund[-1] - 1, "fall": fall(port),
                            "fund_fall": fall(fund)})
        port = port * (1 - cost)
        prev_p, prev_f = np.r_[1 - cost, port[:-1]], np.r_[1.0, fund[:-1]]
        cohort_ret[d] = pd.Series(port / prev_p - 1, keys)
        fund_ret[d] = pd.Series(fund / prev_f - 1, keys)
    by_month = pd.DataFrame(cohort_ret)  # month key × cohort
    first = sorted(picks)[HOLD - 1][:7]  # from the month all 12 cohorts are held
    active = by_month.notna().sum(axis=1) >= HOLD
    monthly = by_month[active & (by_month.index > first)].mean(axis=1) - cost / HOLD
    fund = pd.DataFrame(fund_ret).loc[monthly.index].mean(axis=1)  # every cohort's fund month is the same month
    return pd.DataFrame(windows).set_index("date"), monthly, fund


def families(f: pd.DataFrame) -> pd.DataFrame:
    """Each family's (and the score's) top fifth minus bottom fifth on the mean 12-month return, within each peer group
    (signals.peers: the sector, financials apart; the small sectors' "全市场" group as one) and date, as the score
    ranks; the groups averaged with fixed weights, each its share of the date's stocks (a group with no top or bottom
    fifth for a family, rare, drops out of that family's mean), so no sector's size or level of return enters the
    spread; then per sub-period."""
    f = f[f["ret_12m"].notna()]
    per = np.select([f["date"].between(*p) for p in PERIODS.values()], list(PERIODS), "")
    by, rows = [f["date"], f["peers"]], {}
    size = f.groupby(by).size()
    for col in FAMILY_COLS + ["score"]:
        pct = f.groupby(by)[col].rank(pct=True)
        top, bottom = (f[m].groupby([f["date"][m], f["peers"][m]])["ret_12m"].mean() for m in (pct > 0.8, pct <= 0.2))
        gap = (top - bottom).dropna()
        weight = size.reindex(gap.index)
        spread = (gap * weight).groupby(level=0).sum() / weight.groupby(level=0).sum()
        p = pd.Series(per, f.index).groupby(f["date"]).first().reindex(spread.index)
        rows[col] = {"all": spread.mean()} | {k: spread[p == k].mean() for k in PERIODS}
    t = pd.DataFrame(rows).T
    t["sub-periods positive"] = (t[list(PERIODS)] > 0).sum(axis=1)
    return t


def said(r: dict) -> str:
    return (f"held year's own largest fall: median {r['fall_median']:.1%} (fund {r['fall_fund_median']:.1%}), worst "
            f"{r['fall_worst']:.1%} from {r['fall_worst_start']} (fund {r['fall_worst_fund']:.1%} over the same months)")


def run_market(market: str) -> None:
    warnings.simplefilter("ignore")
    f = pd.read_pickle(panel.BT / f"qvm_{market}.pkl")
    dates = sorted(f["date"].unique())
    paths, cost, result = Paths(market, dates), COST[market], {}
    print(f"\n==== {market.upper()}: {len(dates)} month ends {dates[0]}..{dates[-1]}, fund {ETF[market]}, round trip {cost:.1%}")
    t = families(f)
    print("-- top fifth − bottom fifth, mean 12-month return\n" + t.round(3).to_string())
    every = month_lists(f, market)
    windows = comparisons(paths, f, market, every, cost)
    rated = {k: every[k] for k in ("hold", "sell")}
    lists10 = every["buy"]
    for n in SIZES:
        w, monthly, fund = evaluate(paths, largest(lists10, n), cost)
        ex = w["ret"] - w["fund"]
        worst = w["ret"].idxmin()
        r = {"excess": ex.mean(), "beat": (ex > 0).mean(), "worst": w.at[worst, "ret"], "worst_fund": w.at[worst, "fund"],
             "worst_excess": ex.min(), "best_excess": ex.max(), "p10": ex.quantile(0.1), "p90": ex.quantile(0.9),
             "drawdown": drawdown(monthly), "mean": w["ret"].mean(), "fund_mean": w["fund"].mean()} | falls(w)
        per = pd.Series(np.select([pd.Series(w.index).between(*p) for p in PERIODS.values()], list(PERIODS), ""), w.index)
        r["periods"] = {k: ex[per == k].mean() for k in PERIODS if (per == k).any()}
        result[str(n)] = r
        print(f"-- {n} names: {len(w)} windows ({w.index[0]}..{w.index[-1]}); 12-month return {r['mean']:+.1%} vs fund "
              f"{r['fund_mean']:+.1%}: excess {r['excess']:+.1%}, beat {r['beat']:.0%}, 10th/90th pct {r['p10']:+.1%}/"
              f"{r['p90']:+.1%}, worst excess {r['worst_excess']:+.1%}; worst 12 months {r['worst']:+.1%} (fund {r['worst_fund']:+.1%}, "
              f"{worst}); largest fall {r['drawdown']:.1%} (fund {drawdown(fund):.1%}, {monthly.index[0]}..{monthly.index[-1]}); "
              "by sub-period " + ", ".join(f"{k} {v:+.1%}" for k, v in r["periods"].items()) + "; " + said(r))
        if n == SIZES[0]:
            first, last_month, fund_dd, n_windows, w10 = w.index[0][:7], w.index[-1][:7], drawdown(fund), len(w), w
    comp = {kind: baskets.compare(t) for kind, t in windows.items()}
    for kind, c in comp.items():
        print(compared(kind, c))
    ranks = f[f["ret_12m"].notna()].groupby("date")[["score", "ret_12m"]].corr("spearman").unstack()[("score", "ret_12m")]
    rank_corr = baskets.figure(ranks)
    print(f"-- the score's rank correlation with the next 12 months: {rank_corr['mean']:+.3f} "
          f"[{rank_corr['lo']:+.3f}, {rank_corr['hi']:+.3f}]")
    result_ratings, wins = {}, {"buy": w10}
    for kind, picks in rated.items():
        w, monthly, fund = evaluate(paths, picks, cost)
        wins[kind] = w
        ex = w["ret"] - w["fund"]
        r = {"excess": ex.mean(), "beat": (ex > 0).mean(), "half": ex.abs().median(), "p10": ex.quantile(0.1),
             "p90": ex.quantile(0.9), "worst": w["ret"].min(), "mean": w["ret"].mean(), "fund_mean": w["fund"].mean(),
             "vol": monthly.std() * np.sqrt(12), "fund_vol": fund.std() * np.sqrt(12), "drawdown": drawdown(monthly)} | falls(w)
        result_ratings[kind] = r
        print(f"-- {kind} 10: {len(w)} windows; 12-month return {r['mean']:+.1%} vs fund {r['fund_mean']:+.1%}: excess "
              f"{r['excess']:+.1%}, ahead {r['beat']:.0%}, half within {r['half']:.1%} of the fund, 10th/90th pct "
              f"{r['p10']:+.1%}/{r['p90']:+.1%}; worst 12 months {r['worst']:+.1%}; volatility {r['vol']:.1%} (fund "
              f"{r['fund_vol']:.1%}); largest fall {r['drawdown']:.1%} (fund {drawdown(fund):.1%}); {said(r)}")
    last = lists10[dates[-1]]
    names = f[f["date"] == dates[-1]].set_index("code")["name"]
    print(f"-- {dates[-1]} portfolio: " + ", ".join(f"{c} {names[c]} {x:.1%}" for c, x in last.items()))
    held = {d: x.index for d, x in lists10.items()}
    top = {d: f.loc[f["date"] == d].nsmallest(10, "mcap_rank")["code"] for d in held}
    print(f"-- the 10 largest companies held, average per list: {np.mean([len(set(held[d]) & set(top[d])) for d in held]):.1f}; "
          f"weight in them {np.mean([lists10[d][lists10[d].index.isin(top[d])].sum() for d in held]):.0%}")
    runs = json.loads(EXPECT.read_text(encoding="utf-8")) if EXPECT.exists() else {}
    runs[market] = {k: v for k, v in runs.get(market, {}).items() if k == "buys"} | {"first": first, "last": last_month, "windows": n_windows, "fund_drawdown": fund_dd, "portfolios": result,
                    "ratings": result_ratings, "compare": comp, "rank_corr": rank_corr,
                    "families": {k: v["all"] for k, v in t.T.to_dict().items()}}
    runs[market]["dead_names"] = dead.entered(market, f["code"])  # delisted names in the history (stage 27)
    if market == "us":  # no free price source keeps delisted US names: the bankruptcies put back analytically (stage 27)
        runs[market]["dead"] = dead.us_correction({"buy": lists10} | rated, wins)
        print("-- bankruptcies put back (backtest/dead.py us_correction): " + json.dumps(runs[market]["dead"], default=float)[:1500])
    EXPECT.write_text(json.dumps(runs, ensure_ascii=False, indent=1, default=float), encoding="utf-8")


if __name__ == "__main__":
    pd.set_option("display.width", 250)
    {"frame": frame, "run": run_market}[sys.argv[1]](sys.argv[2])
