"""Stage 41: each method's error in its group (BACKTEST.md section 40): until stage 49 the evidence behind the
combination's weights; since, the margin's taper (`margins`) and the intrinsic value's error against its market
(`relative`, combine.IV_ERRORS), the multiples being shown beside the value and counted in nothing.
Run with the data root at the bench's frozen inputs, spelled in full:

    STOCKREPORT_DATA=$PWD/data/backtest/bench/frozen uv run python -m backtest.combine errors|own_growth|margins|steps|relative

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

import calendar
import json
import math
import sys
from datetime import date

import numpy as np
import pandas as pd

from backtest import bench, rules
from backtest import relative as measured
from stockreport.research import market as markets
from stockreport.research import combine, relative
from stockreport.signals import MIN_ANALYSTS

TODAY = rules.TODAY
MARKETS = rules.MARKETS
# Stage 42b's bounds between the fifths of the profit now over its window's median (combine.window_ratio), on the
# development rows of each market, both forms, the slowest first: the own P/E's groups until stage 48 (gap fifths since).
CUTS = {"cn": (0.99, 1.17, 1.4, 1.78), "hk": (0.82, 1.04, 1.25, 1.63), "us": (0.95, 1.11, 1.32, 1.74)}


def fifth(market: str, ratio: float | None) -> int | None:
    """Its fifth of CUTS (1 the slowest growth)."""
    return None if ratio is None or market not in CUTS else 1 + sum(ratio > c for c in CUTS[market])


# The own P/E's window (stages 42b and 48: measurement helpers since stage 49, when the own P/E became context only):
WINDOW, LEAST = 60, 36  # months, as the own multiples' median
PAST_YEARS = 2.5  # the window's median profit sits about 30 months before its date: the window's growth is a year over that


def window_ratio(now: float | None, profits: list) -> float | None:
    """The profit now over the median of the positive profits in its window (at least LEAST of them), else None."""
    pos = [x for x in profits if x is not None and x == x and x > 0]
    if now is None or not now == now or now <= 0 or len(pos) < LEAST:
        return None
    pos.sort()
    mid = len(pos) // 2
    return now / (pos[mid] if len(pos) % 2 else (pos[mid - 1] + pos[mid]) / 2)


def fiscal_end(e1_year, offset: int) -> date | None:
    """The fiscal year end of the forecast `offset` years after the snapshot's first (`e1_year`: a year, a December end,
    in CN's tables; YYYY-MM in the US's and Hong Kong's)."""
    text = str(e1_year or "")
    if not text or text == "nan":
        return None
    year, month = (int(float(text)), 12) if "-" not in text else (int(text[:4]), int(text[5:7]))
    return date(year + offset, month, calendar.monthrange(year + offset, month)[1])


def outlook(row: dict, ratio: float | None) -> dict:
    """The gap between the consensus's growth and the growth over its own P/E's window, from a snapshot row: the
    forecast, ln(the second forecast year's consensus EPS / the trailing EPS) a year over the years from the trailing
    period's end to that fiscal year's end (signals.MIN_ANALYSTS or more estimates, both above 0); the window's,
    ln(window_ratio) / PAST_YEARS. Nones where either can't be read."""
    out = {"forecast": None, "window": math.log(ratio) / PAST_YEARS if ratio else None, "gap": None}
    end, period = fiscal_end(row.get("e1_year"), 1), str(row.get("period") or "")[:10]
    ttm, e2 = row.get("eps_ttm"), row.get("eps_e2")
    if end is None or len(period) < 10 or not (row.get("analysts") or 0) >= MIN_ANALYSTS or not (ttm or 0) > 0 or not (e2 or 0) > 0:
        return out
    years = (end - date.fromisoformat(period)).days / 365.25
    if years > 0.5:
        out["forecast"] = math.log(e2 / ttm) / years
        out["gap"] = out["forecast"] - out["window"] if out["window"] is not None else None
    return out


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
        months = [snaps[key[str(at - i)]]["snap"]["np_ttm"] for i in range(WINDOW) if str(at - i) in key]
        e = pd.concat(months, axis=1).reindex(y["code"])
        out.append(pd.Series([window_ratio(r.iloc[0], list(r)) for _, r in e.iterrows()], index=y.index))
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


def own_growth() -> str:
    """Stage 42b: the own P/E's error by the fifth of its profit now over its window's median profit (the bounds CUTS:
    the fifths of these development rows in each market, both forms), and its size groups beside, on the same rows."""
    t = pd.read_csv(bench.BENCH / f"{LABEL}_errors.csv.gz", dtype={"code": str, "group": str})
    t = t[t["method"] == "pe_own"].assign(size=lambda d: d["size"].map(size))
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
                         "group": size(g), "companies": n, "rows": len(x), "q25": q[0], "median": q[1], "q75": q[2],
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
    binary = lambda market, profit, revenue, kind=None: 1.0 if profit is None or profit < 0 else 0.0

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


def relative_errors() -> str:
    """Stage 49: the intrinsic value's error against its market, ln((value / price) / the centre the rating reads: the
    value-weighted median of the value over price of its members valued by the same main method, in Hong Kong its home,
    and its error group, combine.group, thinner groups falling back as market.worth does), for the development members in
    each market, main method and group (the loss group included), with stage 40's limits. A group that fails them
    widens the uncertainty one level (combine.IV_ERRORS); nothing switches off. The first run read the form's centre
    alone, the second the form's group (BACKTEST.md section 49)."""
    spots, rows, constants = measured.spot(), [], {}
    for m in MARKETS:
        t = markets.values(m, TODAY)
        t = t[t["ratio"].notna()].set_index("code")
        t = t[measured.development(m, t.index, spots)].dropna(subset=["group"])
        base = {(fin, home, g, mn): (markets.worth(m, TODAY, fin, home, g, mn) or {}).get("centre")
                for fin, home, g, mn in {(bool(f), bool(h), g, mn) for f, h, g, mn in zip(t["financial"], t["china"], t["group"], t["main"])}}
        t["e"] = [np.log(max(float(r), FLOOR) / base[(bool(f), bool(h), g, mn)])
                  for r, f, h, g, mn in zip(t["ratio"], t["financial"], t["china"], t["group"], t["main"])]
        for (fin, mn, g), x in t.groupby(["financial", "main", "group"]):
            q, s = x["e"].quantile([0.25, 0.5, 0.75]).to_numpy(), measured.spread(x["e"])
            ok = ("fewer than 10" if len(x) < 10 else "biased" if not measured.NARROW[0] <= s["value_over_price"] <= measured.NARROW[1]
                  else "too wide" if s["half_range"] > measured.WIDEST else "yes")
            rows.append({"market": m, "form": "financial" if fin else "other", "method": mn, "group": g, "companies": len(x), "q25": q[0],
                         "median": q[1], "q75": q[2], "value_over_price": s["value_over_price"], "half_range": s["half_range"], "allowed": ok})
            constants.setdefault(f"{m}|{mn}", {})[g] = ok == "yes"
    r = pd.DataFrame(rows)
    text = bench.md(r) + "\n\nIV_ERRORS (passes stage 40's limits) = " + json.dumps(constants, sort_keys=True)
    (bench.BENCH / "stage49_iv_errors.md").write_text(text)
    return text


SIZES = ["1-50", "51-200", "201+", "loss"]


def size(group: str | None) -> str | None:
    """The regression's group (relative.size_group) as the other methods are measured: the ten largest of a form with
    the next forty, since ten members, a third of them held out, never make the ten companies a group needs."""
    return "1-50" if group in ("1-10", "11-50") else group


def main(argv: list[str]) -> None:
    bench.check_hooks()  # the data root is FROZEN, spelled as bench spells it
    rules.offline()
    print({"errors": lambda: f"{len(errors())} rows", "margins": margins, "steps": steps,
           "own_growth": own_growth, "relative": relative_errors}[argv[0]]())


if __name__ == "__main__":
    main(sys.argv[1:])
