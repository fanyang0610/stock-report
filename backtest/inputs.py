"""Stage 37's measurements (docs/BACKTEST.md section 36): what the forecast inputs' rules rest on. Development companies
only (bench.held); the bench's frozen inputs (STOCKREPORT_DATA=data/backtest/bench/frozen for `peers` and `fade`).

  uv run python -m backtest.inputs remaining   # the rest of a year's revenue against its pace and pattern (forecasts.REMAINING)
  STOCKREPORT_DATA=data/backtest/bench/frozen uv run python -m backtest.inputs peers   # which peers predict a margin (research/peers.py)
  uv run python -m backtest.inputs recovered   # the same on past loss-makers that settled into profit
  STOCKREPORT_DATA=data/backtest/bench/frozen uv run python -m backtest.inputs fade    # how a margin gap closes (fade.margin_fade)
"""

import sys
from datetime import date

import numpy as np
import pandas as pd

from backtest.bench import FREEZE, held
from stockreport.config import DATA


def remaining() -> pd.DataFrame:
    """Per market and months reported: the 5th and 95th percentile of the rest of the year's revenue over the lower, and
    over the higher, of the last quarter's pace and last year's rest grown as the year so far (forecasts.remaining)."""
    cn = pd.read_csv(DATA / "backtest" / "cn_results.csv.gz", dtype={"code": str}, usecols=["code", "period", "revenue"])
    cn = cn.assign(market="cn", code=cn["code"].str.zfill(6), months=cn["period"].str[5:7].astype(int), fy=cn["period"].str[:4] + "-01-01")
    hk = pd.read_csv(DATA / "history" / "hk_results.csv.gz", dtype={"code": str}, usecols=["code", "period", "start", "date_type", "revenue"])
    hk = hk.assign(market="hk", months=hk["date_type"].map({1: 12, 2: 6, 3: 3, 4: 9}), fy=hk["start"])
    x = pd.concat([cn[cn["months"].isin([3, 6, 9, 12])], hk])
    p = x[x["revenue"] > 0].pivot_table(index=["market", "code", "fy"], columns="months", values="revenue", aggfunc="last").reset_index()
    p["year"] = p["fy"].str[:4].astype(int)
    before = p.assign(year=p["year"] + 1)[["market", "code", "year", 3, 6, 9, 12]].rename(columns={n: f"p{n}" for n in (3, 6, 9, 12)})
    p = p.merge(before, on=["market", "code", "year"])
    p = p[(p["year"] < date.today().year) & np.array([not held(m, c) for m, c in zip(p["market"], p["code"])])]
    rows = []
    for (market, g), m in ((x, m) for x in p.groupby("market") for m in (3, 6, 9)):
        z = g.dropna(subset=[m, 12, f"p{m}", "p12"])
        z = z[(z[12] > z[m]) & (z["p12"] > z[f"p{m}"])]
        earlier = {3: None, 6: 3, 9: 6}[m]
        known = z[earlier].notna() if earlier else pd.Series(False, z.index)  # else a half-year reporter's one step
        step, length = z[m] - (z[earlier].where(known, 0.0) if earlier else 0.0), np.where(known, 3, m)
        pace, pattern, rest = step / length * (12 - m), z[m] * (z["p12"] - z[f"p{m}"]) / z[f"p{m}"], z[12] - z[m]
        ok = pace > 0
        low, high = (rest / np.minimum(pace, pattern))[ok], (rest / np.maximum(pace, pattern))[ok]
        rows.append({"market": market, "months": m, "company-years": int(ok.sum()), "low 5%": low.quantile(0.05),
                     "high 95%": high.quantile(0.95), "low 1%": low.quantile(0.01), "high 99%": high.quantile(0.99)})
    return pd.DataFrame(rows).round(2)


def peers_test() -> pd.DataFrame:
    """The error of a profitable company's operating margin, itself left out, read from different peers."""
    from stockreport.research import peers
    today = date.fromisoformat(FREEZE)
    p = peers.pool(today).dropna(subset=["rd", "industry"]).reset_index(drop=True)
    rows = []
    for i, r in p[[not held(m, c) for m, c in zip(p["market"], p["code"])]].iterrows():
        rest = p.drop(index=i)
        mine, sector = rest[rest["market"] == r["market"]], rest[rest["sector"] == r["sector"]]
        g = mine[mine["own_industry"] == r["own_industry"]]
        at = {"market industry's median (before)": g if len(g) >= 10 else mine[mine["own_sector"] == r["own_sector"]]}
        pools = {"industry": sector[sector["industry"] == r["industry"]], "sector": sector, "every company": rest}
        for name, q in pools.items():
            for measures in (["gross"], ["gross", "rd"]):
                d = sum(peers.gaps(q[c], r[c]) ** 2 for c in measures)
                for n in (5, 10, 20):
                    at[f"{name}, {'+'.join(measures)}, {n}"] = q.loc[d.sort_values(kind="stable").index[:n]]
        d = sum(peers.gaps(sector[c], r[c]) ** 2 for c in ("gross", "rd"))
        for least in (10, 20, 30, 60):  # the home market's companies of the sector first, all three when it has fewer
            q = sector[sector["market"] == r["market"]]
            q = q if len(q) >= least else sector
            e = sum(peers.gaps(q[c], r[c]) ** 2 for c in ("gross", "rd")) + (q["industry"] != r["industry"]) * peers.OTHER_INDUSTRY ** 2
            at[f"home market if {least} or more, sector + industry 0.2, gross+rd, 10"] = q.loc[e.sort_values(kind="stable").index[:10]]
        for w in (0.1, 0.2, 0.3):
            near = (d + (sector["industry"] != r["industry"]) * w ** 2).sort_values(kind="stable").index
            for n in (5, 10, 20):
                at[f"sector + industry {w}, gross+rd, {n}"] = sector.loc[near[:n]]
        if any(len(q) < 10 for q in pools.values()) or len(at["market industry's median (before)"]) < 5:
            continue
        for name, q in at.items():
            rows.append({"rule": name, "error": q["margin"].median() - r["margin"], "rd10": r["rd"] >= 0.1,
                         "inside": q["margin"].quantile(0.25) <= r["margin"] <= q["margin"].quantile(0.75)})
    x = pd.DataFrame(rows).assign(size=lambda d: d["error"].abs())
    by, rd = x.groupby("rule", sort=False), x[x["rd10"]].groupby("rule", sort=False)
    return pd.DataFrame({"companies": by.size(), "mean error": by["size"].mean(), "median error": by["size"].median(),
                         "bias (median)": by["error"].median(), "inside the quartiles": by["inside"].mean(),
                         "mean error, R&D 10%+": rd["size"].mean()}).round(4).reset_index()


def recovered() -> pd.DataFrame:
    """The companies the rule is for: past loss-makers (a net loss in year t) that settled into profit (a positive median
    net margin over the years around t + h). The error of the margin read at t, from the companies profitable then,
    against the one earned. Net margins and gross margins as first kept in the results tables (restatements aren't);
    Damodaran's sector and industry are today's; no R&D history, so gross margin alone; CN and HK (the US tables start
    in 2015 and hold today's largest)."""
    from stockreport.research import damodaran, peers
    co, rows = damodaran.load("companies").set_index(["market", "code"]), []
    for market in ("cn", "hk"):
        if market == "cn":
            d = pd.read_csv(DATA / "backtest" / "cn_results.csv.gz", dtype={"code": str}, usecols=["code", "period", "revenue", "np", "gross_margin"])
            d = d[d["period"].str.endswith("12-31")].assign(code=lambda x: x["code"].str.zfill(6))
        else:
            d = pd.read_csv(DATA / "history" / "hk_results.csv.gz", dtype={"code": str},
                            usecols=["code", "period", "date_type", "revenue", "np", "gross_margin"]).query("date_type == 1")
        d = d[d["revenue"] > 0].assign(year=d["period"].str[:4].astype(int), gross=d["gross_margin"] / 100, net=(d["np"] / d["revenue"]).clip(-1, 1))
        d = d.drop_duplicates(["code", "year"], keep="last")
        key = pd.MultiIndex.from_arrays([[market] * len(d), d["code"]])
        d = d.assign(sector=co["sector"].reindex(key).to_numpy(), industry=co["industry"].reindex(key).to_numpy())
        d = d[d["sector"].notna() & (d["sector"] != "Financials")]
        gross, net = (d.pivot(index="code", columns="year", values=c) for c in ("gross", "net"))
        kind = d.drop_duplicates("code").set_index("code")[["sector", "industry"]]
        for h, t in ((h, t) for h in (3, 5) for t in net.columns if t + h in net.columns):
            later = net[[y for y in range(t + h - 1, t + h + 2) if y in net.columns]]
            then = pd.DataFrame({"net": net[t], "gross": gross[t]}).join(kind)
            then = then[(then["net"] > 0) & then["gross"].between(0, 1)]
            past = [y for y in range(t - 4, t + 1) if y in gross.columns]
            for code in (c for c in net.index[net[t] < 0] if not held(market, c)):
                got, own, (sector, industry) = later.loc[code].dropna(), gross.loc[code, past].dropna(), kind.loc[code]
                pool = then[(then["sector"] == sector) & (then.index != code)]
                if len(got) < 2 or got.median() <= 0 or len(pool) < 30 or pd.isna(gross.loc[code, t]):
                    continue
                same = pool[pool["industry"] == industry]
                at = {"industry's median": (same if len(same) >= 10 else pool)["net"].median()}
                for name, v in (("today's", gross.loc[code, t]), ("5-year median", own.median()), ("5-year best", own.max())):
                    dist = peers.gaps(pool["gross"], v) ** 2 + (pool["industry"] != industry) * peers.OTHER_INDUSTRY ** 2
                    at[f"10 closest, {name} gross margin"] = pool.loc[dist.sort_values(kind="stable").index[:10], "net"].median()
                low = len(own) >= 3 and gross.loc[code, t] < own.median() - 0.03
                rows += [{"market": market, "years on": h, "rule": r, "error": v - got.median(), "low": low, "code": code} for r, v in at.items()]
    x = pd.DataFrame(rows).assign(size=lambda d: d["error"].abs())
    by, low = x.groupby(["market", "years on", "rule"], sort=False), x[x["low"]].groupby(["market", "years on", "rule"], sort=False)
    return pd.DataFrame({"cases": by.size(), "companies": by["code"].nunique(), "mean error": by["size"].mean(), "median error": by["size"].median(),
                         "bias (median)": by["error"].median(), "cases with a low gross margin": low.size(),
                         "their mean error": low["size"].mean(), "their bias": low["error"].median()}).round(4).reset_index()


def fade_table() -> pd.DataFrame:
    from stockreport.research import fade
    rows = []
    for m in ("cn", "us", "hk"):
        for side, f in fade.margin_fade(m).items():
            show = lambda xs: " / ".join(f"{x:.2f}" for x in xs)
            rows.append({"market": m, "side": side, "group": "every gap", "companies": "", "kept each year": show(f["general"]),
                         "then a year": f"{f['rate']:.3f}", "used": ""})
            for z, size in enumerate(("3-6", "6-12", "12+")):
                for s in range(3):
                    rows.append({"market": m, "side": side, "group": f"{size} points, {s + 1}{'+' if s == 2 else ''} years",
                                 "companies": f["counts"][z][s], "kept each year": show(f["groups"][z][s]), "then a year": "",
                                 "used": "yes" if f["used"][z][s] else "general"})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    from backtest.bench import md
    run = {"remaining": remaining, "peers": peers_test, "recovered": recovered, "fade": fade_table}.get(sys.argv[1] if len(sys.argv) > 1 else "")
    if run is None:
        raise SystemExit(__doc__)
    print(md(run(), 4))
