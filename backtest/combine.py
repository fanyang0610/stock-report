"""Stage 41: each method's error in its group, the evidence behind the combination's weights (BACKTEST.md section 40).
Run with the data root at the bench's frozen inputs, spelled in full:

    STOCKREPORT_DATA=$PWD/data/backtest/bench/frozen uv run python -m backtest.combine errors|spreads|own_growth|margins|steps

Development companies only (no held-out company, no spot check, no outcome after bench.OUTCOME_END). Each method's
error is ln(value / price) on the same date, in the groups the regression's are measured in (relative.size_group), the
ten largest joined to the next forty (combine.size: a group of ten members, a third of them held out, never has ten):
- discounted: each member's main discounted value over its price (market.values, the code that values a researched
  company), today; until stage 47 over its group's (market.worth), the view against the market the rating then read;
- closest P/E and EV/Sales: each member against its ten closest in its sector (and, in Hong Kong, its home), leaving it
  out, as relative.multiple prices a company, today;
- own P/E and P/B: the median of its own month-end multiples over the 5 years before, on trailing profit and today's
  book, at the past Junes the bench's past panel measured (bench.measures); since stage 42b the own P/E's group is the
  fifth of its profit now over the median profit of the same months (combine.window_ratio; the fifths' bounds, CUTS,
  from these rows), its size group no longer (`own_growth` shows both).
A group is kept under stage 40's limits (backtest/relative.py `allowed`): ten companies, a median value over price within
Morningstar's narrowest band and a middle half no wider than its widest."""

import json
import sys

import numpy as np
import pandas as pd

from backtest import bench, rules
from backtest import relative as measured
from stockreport.research import market as markets
from stockreport.research import combine, relative

TODAY = rules.TODAY
MARKETS = rules.MARKETS
# Stage 42b's bounds between the fifths of the profit now over its window's median (combine.window_ratio), on the
# development rows of each market, both forms, the slowest first: the own P/E's groups until stage 48 (gap fifths since).
CUTS = {"cn": (0.99, 1.17, 1.4, 1.78), "hk": (0.82, 1.04, 1.25, 1.63), "us": (0.95, 1.11, 1.32, 1.74)}


def fifth(market: str, ratio: float | None) -> int | None:
    """Its fifth of CUTS (1 the slowest growth)."""
    return None if ratio is None or market not in CUTS else 1 + sum(ratio > c for c in CUTS[market])


FLOOR = 0.01  # a discounted value of 0 (the debt above the operations' worth) counts as 1% of the price: far below


def group_table(m: str) -> pd.DataFrame:
    """Each member's form and group today, as relative.implied places a company: its rank by market value among its form's
    members, or a loss."""
    out = []
    s = relative.members(m, TODAY)
    for fin in (False, True):
        g = measured.of_form(s, fin)
        rank, z = g["mcap"].rank(ascending=False, method="first").astype(int), relative.accounts(g)
        out.append(pd.DataFrame({"financial": fin, "group": [relative.size_group(rank[c], z.at[c, "loss"] < 0) for c in g.index],
                                 "margin": g["ebit"] / g["revenue_ttm"].where(g["revenue_ttm"] > 0)}, index=g.index))
    return pd.concat(out)


def discounted(m: str, spots: set) -> pd.DataFrame:
    t = markets.values(m, TODAY)
    t = t[t["ratio"].notna()].set_index("code")
    keep = measured.development(m, t.index, spots)
    t = t[keep]
    return pd.DataFrame({"method": "discounted", "e": np.log(np.maximum(t["ratio"].astype(float), FLOOR)),
                         "type": t["type"], "main": t["main"]}, index=t.index)


def closest(m: str, spots: set) -> pd.DataFrame:
    """The closest companies' P/E (an operating profit) and EV/Sales (every company) for each development member, itself
    left out: forward where it and the pool have the forecasts, else trailing, the same home first in Hong Kong."""
    s = measured.of_form(relative.members(m, TODAY), False)
    s = s[s["his_sector"].notna()].assign(industry=lambda d: d["his_industry"], sector=lambda d: d["his_sector"])  # stage 48:
    # Damodaran's industry first, then his sector, as relative.multiple pools (the members he doesn't class aren't peers)
    rows = []
    for kind in ("pe", "evs"):
        fwd = relative.yields(s, m, kind, True, relative.ahead(m, TODAY) if kind == "evs" else None)
        trl = relative.yields(s, m, kind, False)
        codes = trl.index.union(fwd.index)
        for c in codes[measured.development(m, codes, spots)]:
            if kind == "pe" and not s.at[c, "ebit"] > 0:
                continue
            for t, forward in ((fwd, True), (trl, False)):
                if c not in t.index:
                    continue
                me, rest = t.loc[c], t.drop(index=c)
                pool = rest[rest["sector"] == me["sector"]]
                near = relative.closest(relative.first_industry(pool[pool["home"] == me["home"]], me["industry"]), me.to_dict())
                if not len(near) and m == "hk":
                    near = relative.closest(relative.first_industry(pool, me["industry"]), me.to_dict())
                if len(near):
                    rows.append({"code": c, "method": f"{kind}_peers", "forward": forward,
                                 "e": float(np.log(me["yield"] * (1 / near["yield"]).median()))})
                    break
    return pd.DataFrame(rows).set_index("code")


LABEL = "stage48"  # the tables this code writes (stage 41's: stage41_*, 42b's: stage42b_*, 47's: stage47_*)


def window_ratios(m: str, p: pd.DataFrame) -> pd.Series:
    """Each row's profit now over the median of its positive trailing profits in the 60 months to its date (the months
    its own P/E's median is taken from; combine.window_ratio), from the snapshots as they were."""
    import pickle
    with open(measured.HISTORY / f"snap_{m}.pkl", "rb") as fh:
        snaps = pickle.load(fh)
    key, out = {k[:7]: k for k in snaps}, []
    for d, y in p.groupby("date"):
        at = pd.Period(d[:7], "M")
        months = [snaps[key[str(at - i)]]["snap"]["np_ttm"] for i in range(combine.WINDOW) if str(at - i) in key]
        e = pd.concat(months, axis=1).reindex(y["code"])
        out.append(pd.Series([combine.window_ratio(r.iloc[0], list(r)) for _, r in e.iterrows()], index=y.index))
    return pd.concat(out).reindex(p.index) if out else pd.Series(np.nan, index=p.index)


def own(m: str) -> pd.DataFrame:
    """Own P/E and P/B at the past Junes (the past panel's development rows, 12 months), with each company's group that
    day from the regression's table (backtest.relative `groups`, stage 42b's forms) and, for the own P/E, its profit's fifth (window_ratios, in the
    fifths of combine.CUTS)."""
    p = pd.read_csv(bench.BENCH / "past_stage40.csv.gz", dtype={"code": str})
    p = p[(p["market"] == m) & (p["horizon"] == 12)]
    p = p.assign(ratio=window_ratios(m, p))
    g = pd.read_csv(bench.BENCH / f"{measured.LABEL}_regression_errors.csv.gz", dtype={"code": str})  # its forms
    g = g[(g["market"] == m) & (g["when"] == "past")].assign(month=lambda d: d["date"].str[:7])
    g = g.drop_duplicates(["code", "month"]).set_index(["code", "month"])["group"]
    rows = []
    for method in ("pe_own", "pb_own"):
        x = p[p[method] > 0]
        grp = g.reindex(list(zip(x["code"], x["date"].str[:7]))).to_numpy()
        size = pd.Series(grp, index=x.index)
        if method == "pe_own":
            grp = [None if pd.isna(r) else str(fifth(m, r)) for r in x["ratio"]]
        rows.append(pd.DataFrame({"code": x["code"], "date": x["date"], "method": method, "e": np.log(x[method]),
                                  "financial": x["financial"].astype(bool), "group": grp, "size": size, "ratio": x["ratio"]}))
    return pd.concat(rows)


def errors() -> pd.DataFrame:
    spots, out = measured.spot(), []
    for m in MARKETS:
        gt = group_table(m)
        today = pd.concat([discounted(m, spots), closest(m, spots)])
        today = today.join(gt, how="left").assign(market=m, date="today").rename_axis("code").reset_index()
        out += [today, own(m).assign(market=m)]
    t = pd.concat(out, ignore_index=True)
    t.to_csv(bench.BENCH / f"{LABEL}_errors.csv.gz", index=False)
    return t


def spreads() -> str:
    """Each method's quartiles of ln(value / price) by market, form and group, the limits each group passes, and the
    constants (stockreport/research/combine.py SPREADS) for the groups that pass."""
    t = pd.read_csv(bench.BENCH / f"{LABEL}_errors.csv.gz", dtype={"code": str, "group": str}).dropna(subset=["group", "e"])
    t["group"] = t["group"].map(combine.size)
    rows, constants = [], {}
    order = combine.SIZES + [str(i) for i in range(1, 6)]
    for (method, m, fin, g), x in t.groupby(["method", "market", "financial", "group"]):
        q = x["e"].quantile([0.25, 0.5, 0.75]).to_numpy()
        n = x["code"].nunique()
        s = measured.spread(x["e"])
        ok = ("fewer than 10" if n < 10 else "biased" if not measured.NARROW[0] <= s["value_over_price"] <= measured.NARROW[1]
              else "too wide" if s["half_range"] > measured.WIDEST else "yes")
        rows.append({"method": method, "market": m, "form": "financial" if fin else "other", "group": g, "companies": n,
                     "q25": q[0], "median": q[1], "q75": q[2], "sigma": (q[2] - q[0]) / 1.349, "value_over_price": s["value_over_price"],
                     "half_range": s["half_range"], "allowed": ok})
        if ok == "yes":
            constants.setdefault(method, {}).setdefault(f"{m}|{int(fin)}", {})[g] = [round(float(v), 2) for v in q] + [n]
    r = pd.DataFrame(rows)
    r = r.sort_values(["method", "market", "form", "group"], key=lambda c: c.map(order.index) if c.name == "group" else c)
    text = bench.md(r) + "\n\nSPREADS = " + json.dumps(constants, sort_keys=True)
    (bench.BENCH / f"{LABEL}_spreads.md").write_text(text)
    return text


def own_growth() -> str:
    """Stage 42b: the own P/E's error by the fifth of its profit now over its window's median profit (the bounds CUTS:
    the fifths of these development rows in each market, both forms), and its size groups beside, on the same rows."""
    t = pd.read_csv(bench.BENCH / f"{LABEL}_errors.csv.gz", dtype={"code": str, "group": str})
    t = t[t["method"] == "pe_own"].assign(size=lambda d: d["size"].map(combine.size))
    cuts = {m: [round(float(v), 2) for v in x["ratio"].dropna().quantile([0.2, 0.4, 0.6, 0.8])] for m, x in t.groupby("market")}
    rank = lambda a, b: a.rank().corr(b.rank())
    links = bench.md(pd.DataFrame([{"market": m, "rows": len(x), "companies": x["code"].nunique(), "with a ratio": x["ratio"].notna().sum(),
                                    "rank corr (ratio, error)": rank(x["ratio"], x["e"])} for m, x in t.groupby("market")]))
    rows = []
    for by in ("group", "size"):
        for (m, fin, g), x in t.dropna(subset=[by]).groupby(["market", "financial", by]):
            s = measured.spread(x["e"])
            q = x["e"].quantile([0.25, 0.5, 0.75]).to_numpy()
            n = x["code"].nunique()
            ok = ("fewer than 10" if n < 10 else "biased" if not measured.NARROW[0] <= s["value_over_price"] <= measured.NARROW[1]
                  else "too wide" if s["half_range"] > measured.WIDEST else "yes")
            rows.append({"by": "profit fifth" if by == "group" else "size", "market": m, "form": "financial" if fin else "other",
                         "group": combine.size(g), "companies": n, "rows": len(x), "q25": q[0], "median": q[1], "q75": q[2],
                         "value_over_price": s["value_over_price"], "half_range": s["half_range"], "allowed": ok})
    text = f"CUTS = {cuts}\n\n{links}\n\n" + bench.md(pd.DataFrame(rows))
    (bench.BENCH / f"{LABEL}_own_growth.md").write_text(text)
    return text


def margins() -> str:
    """Where a P/E stops pricing a company better than EV/Sales: both closest-company errors by fifth of the operating
    margin among the profitable development members, today (the spread: the middle half over 1.349, a normal sigma)."""
    t = pd.read_csv(bench.BENCH / f"{LABEL}_errors.csv.gz", dtype={"code": str})
    t = t[(t["date"] == "today") & t["method"].isin(["pe_peers", "evs_peers"]) & (t["margin"] > 0)]
    rows = []
    for m, x in t.groupby("market"):
        both = x.pivot_table(index="code", columns="method", values="e").dropna()
        both = both.join(x.drop_duplicates("code").set_index("code")["margin"])
        both["fifth"] = pd.qcut(both["margin"], 5, labels=False) + 1
        for f, y in both.groupby("fifth"):
            sig = lambda e: (e.quantile(0.75) - e.quantile(0.25)) / 1.349
            rows.append({"market": m, "fifth": f, "companies": len(y), "margin_from": y["margin"].min(), "margin_to": y["margin"].max(),
                         "sigma_pe": sig(y["pe_peers"]), "sigma_evs": sig(y["evs_peers"]),
                         "mean_abs_pe": y["pe_peers"].abs().mean(), "mean_abs_evs": y["evs_peers"].abs().mean()})
    text = bench.md(pd.DataFrame(rows), 3)
    (bench.BENCH / "stage41_margins.md").write_text(text)
    return text


def steps() -> str:
    """The lines where a value used to step, on the development companies (bench.value_one, frozen inputs): the net profit
    just above and just below 0 (the trailing profit set to +-0.01% of revenue, the rest of the sheet as it is), with the
    group and the regression's loss flag switching at 0 as before stage 41 and moving with the net margin as now
    (combine.loss_share); and a cyclical in an economy-driven industry with its growth across the cycle just under and
    just over 25%, where it stops being typed a cyclical (value.FULL)."""
    from stockreport.research import value
    bench.market_members()
    bench.guard()
    v = pd.read_csv(bench.BENCH / "values_after41.csv", dtype={"code": str})
    v = v[(v["split"] == "dev") & ~v["spot"].astype(bool) & v["error"].isna()]
    upgraded, share, growth = bench.upgraded, combine.loss_share, value.cycle_growth
    binary = lambda market, profit, revenue: 1.0 if profit is None or profit < 0 else 0.0

    def at(m: str, c: str, profit: float | None = None, smooth: bool = True, g: float | None = None) -> dict:
        def sheet(path):
            f = upgraded(path)
            if profit is not None:
                f["valuation"]["ttm"]["ni"] = profit * f["valuation"]["ttm"]["revenue"]
            return f
        bench.upgraded, combine.loss_share = sheet, share if smooth else binary
        value.cycle_growth = (lambda f: g) if g is not None else growth
        try:
            r = bench.value_one(m, c)
        except Exception as e:  # counted, with no value
            r = {"error": f"{type(e).__name__}: {e}"}
        finally:
            bench.upgraded, combine.loss_share, value.cycle_growth = upgraded, share, growth
        return {"type": r.get("type"), "value": r.get("fair_value"), "rating": r.get("rating")}
    rows = []
    for r in v.itertuples():
        if r.type in ("bank", "insurer", "broker", "reit", "pre_revenue") or not r.margin == r.margin:
            continue
        for smooth in (False, True):
            up, down = at(r.market, r.code, 1e-4, smooth), at(r.market, r.code, -1e-4, smooth)
            rows.append({"line": "net profit 0", "how": "taper (stage 41)" if smooth else "switch (before)", "market": r.market,
                         "code": r.code, "below": down["value"], "above": up["value"],
                         "rating_below": down["rating"], "rating_above": up["rating"]})
        if r.type == "cyclical":
            lo, hi = at(r.market, r.code, g=value.FULL - 1e-4), at(r.market, r.code, g=value.FULL + 1e-4)
            rows.append({"line": "cycle growth 25%", "how": "stage 38's share", "market": r.market, "code": r.code,
                         "below": lo["value"], "above": hi["value"], "rating_below": lo["rating"], "rating_above": hi["rating"],
                         "type_below": lo["type"], "type_above": hi["type"]})
    t = pd.DataFrame(rows)
    t.to_csv(bench.BENCH / "stage41_steps.csv", index=False)
    t["step"] = np.log(t["above"] / t["below"])
    g = t.groupby(["line", "how", "market"])
    out = pd.DataFrame({"companies": g.size(), "valued_both": g["step"].count(),
                        "median_abs_step": g["step"].apply(lambda x: x.abs().median()),
                        "p90_abs_step": g["step"].apply(lambda x: x.abs().quantile(0.9)),
                        "over_5pct": g["step"].apply(lambda x: (x.abs() > 0.05).sum()),
                        "rating_changes": g.apply(lambda x: (x["rating_below"] != x["rating_above"]).sum())}).reset_index()
    text = bench.md(out, 3)
    (bench.BENCH / "stage41_steps.md").write_text(text)
    return text


def main(argv: list[str]) -> None:
    bench.check_hooks()  # the data root is FROZEN, spelled as bench spells it
    rules.offline()
    print({"errors": lambda: f"{len(errors())} rows", "spreads": spreads, "margins": margins, "steps": steps,
           "own_growth": own_growth}[argv[0]]())


if __name__ == "__main__":
    main(sys.argv[1:])
