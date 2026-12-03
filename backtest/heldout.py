"""Stage 42: the held-out check (PLAN.md entry 42; BACKTEST.md section 41). It reads what `bench values --heldout` and
`bench past --heldout` wrote, and measures each method's error on the held-out members of every market with the code
that measured the development ones (backtest/combine.py, backtest/relative.py), the selection flipped. Run once, after
those two, with the data root at the bench's frozen inputs spelled in full:

    STOCKREPORT_DATA=$PWD/data/backtest/bench/frozen uv run python -m backtest.heldout members|families|values|growth|own_growth

Nothing here changes the method; nothing is run again after a change made because of what it shows."""

import pickle
import sys

import numpy as np
import pandas as pd

from backtest import bench, combine as measured_combine, relative as measured, rules
from stockreport.research import combine, relative

OUT = bench.BENCH / "heldout"


def held_members(m: str, codes, spots: set | None = None) -> np.ndarray:
    """A held-out member: its line held out and none of its issuer's lines in development, not a spot check."""
    spots = measured.spot() if spots is None else spots
    return np.array([bench.held_company(m, c) and (m, c) not in spots for c in codes])


def members() -> pd.DataFrame:
    """Each method's ln(value / price) for the held-out members, as backtest.combine.errors (discounted, closest P/E and
    EV/Sales today) and backtest.relative.errors (the regression, today and the Junes to 2023) measure the development
    ones; the own P/E and P/B from the held-out past panel, each row's group from its June's frame."""
    measured.development = measured_combine.measured.development = held_members
    spots, out = measured.spot(), []
    for m in rules.MARKETS:
        gt = measured_combine.group_table(m)
        today = pd.concat([measured_combine.discounted(m, spots), measured_combine.closest(m, spots)])
        out.append(today.join(gt, how="left").assign(market=m, date="today").rename_axis("code").reset_index())
    reg = measured.errors().assign(method="regression")
    out.append(reg.drop(columns="when"))  # with its size by sales, growth fifth and loss flag
    out.append(own())
    t = pd.concat(out, ignore_index=True)
    OUT.mkdir(parents=True, exist_ok=True)
    t.to_csv(OUT / "members.csv.gz", index=False)
    return t


def june_groups(m: str, d: str, snap: pd.DataFrame) -> pd.Series:
    """Each member's group at a past June, as relative.errors places it: its rank by market value in its form, or a loss."""
    s, out = measured.past_frame(m, snap, d), {}
    for fin in (False, True):
        g = measured.of_form(s, fin)
        z, rank = relative.accounts(g), g["mcap"].rank(ascending=False, method="first").astype(int)
        out |= {c: relative.size_group(rank[c], z.at[c, "loss"] < 0) for c in g.index}
    return pd.Series(out)


def own() -> pd.DataFrame:
    """The own P/E and P/B at the held-out past panel's Junes (12 months): held-out companies at the Junes the development
    ones were measured at ("same Junes"), and every company at the later Junes ("later Junes")."""
    p = pd.read_csv(OUT / "past_after41.csv.gz", dtype={"code": str})
    p = p[p["horizon"] == 12]
    rows = []
    for m, x in p.groupby("market"):
        with open(measured.HISTORY / f"snap_{m}.pkl", "rb") as fh:
            snaps = pickle.load(fh)
        key = {k[:7]: k for k in snaps}
        first = "2022" if m == "cn" else "2020"
        for d, y in x.groupby("date"):
            if d[:4] < first:
                continue
            grp = june_groups(m, key[d[:7]], snaps[key[d[:7]]]["snap"]).reindex(y["code"]).to_numpy()
            when = "same Junes" if d[:4] <= "2022" else "later Junes"  # before: held-out companies only
            for method in ("pe_own", "pb_own"):
                ok = (y[method] > 0).to_numpy()
                rows.append(pd.DataFrame({"market": m, "financial": y["financial"].astype(bool).to_numpy()[ok], "date": d,
                                          "code": y["code"].to_numpy()[ok], "e": np.log(y[method].to_numpy()[ok]),
                                          "group": grp[ok], "method": method, "when": when}))
    return pd.concat(rows, ignore_index=True)


def constant(method: str, m: str, fin: bool, group: str):
    if method == "regression":
        return relative.ERRORS.get((m, fin), {}).get(group)
    return combine.SPREADS.get(method, {}).get(f"{m}|{int(fin)}", {}).get(combine.size(group))


def families() -> str:
    """Per method, market, form and group that counts in the live code: the held-out companies' quartiles against the
    constant's, the share of them inside the constant's middle half (half would be, if the constant is right), and the
    limits on the held-out side alone."""
    t = pd.read_csv(OUT / "members.csv.gz", dtype={"code": str}).dropna(subset=["e", "group"])
    t["when"] = t["when"].fillna(pd.Series(np.where(t["date"] == "today", "today", "same Junes"), t.index))
    rows = []
    t["group"] = np.where(t["method"] == "regression", t["group"], t["group"].map(combine.size))  # ERRORS keeps 11-50
    for (method, m, fin, g, when), x in t.groupby(["method", "market", "financial", "group", "when"]):
        c = constant(method, m, bool(fin), g)
        if c is None:
            continue
        rows.append({"method": method, "market": m, "form": "financial" if fin else "other", "group": g, "when": when,
                     "held": x["code"].nunique(), "rows": len(x), "q25": x["e"].quantile(.25), "median": x["e"].median(),
                     "q75": x["e"].quantile(.75), "median_90%": interval(x["e"], np.median), "c_q25": c[0], "c_median": c[1], "c_q75": c[2], "c_n": c[3],
                     "inside": ((x["e"] >= c[0]) & (x["e"] <= c[2])).mean(),
                     "limits": ("fewer than 10" if x["code"].nunique() < 10 else
                                "biased" if not measured.NARROW[0] <= np.exp(x["e"].median()) <= measured.NARROW[1] else
                                "too wide" if measured.spread(x["e"])["half_range"] > measured.WIDEST else "yes")})
    r = pd.DataFrame(rows)
    r.to_csv(OUT / "families.csv", index=False)
    pooled = r.assign(n_in=r["inside"] * r["rows"]).groupby(["method", "market", "when"])[["rows", "n_in"]].sum()
    pooled = pooled.assign(inside=pooled["n_in"] / pooled["rows"]).drop(columns="n_in").reset_index()
    text = bench.md(r) + "\n\nEvery counting group together (rows inside the constant's middle half):\n\n" + bench.md(pooled)
    (OUT / "families.md").write_text(text)
    return text


def interval(x: pd.Series, f, reps: int = 2000) -> str:
    """A 90% bootstrap interval over companies."""
    x = x.dropna().to_numpy()
    if len(x) < 5:
        return ""
    rng = np.random.default_rng(bench.SEED)
    s = [f(x[rng.integers(0, len(x), len(x))]) for _ in range(reps)]
    return f"{np.quantile(s, .05):+.2f}..{np.quantile(s, .95):+.2f}"


def values(folder=None, labels: tuple = ("before", "after41"), after: str = "after41") -> str:
    """The held-out companies' values, the method before stage 36 and stage 41's, per market: what was valued, the
    ratings, why each stands, the bias and spread of ln(value / price), the coverage of the price carried a year, and
    the size tilt. Stage 42b's fresh check (backtest/fresh.py) reads its own folder and codes; the last crosstab sets
    the label before `after` against it."""
    folder = folder or OUT
    parts = []
    for label in labels:
        v = pd.read_csv(folder / f"values_{label}.csv", dtype={"code": str})
        for col in ("error", "low", "high"):  # a run with no failure has no error column; before stage 41, no range
            v[col] = v[col] if col in v else np.nan
        v["vp"] = np.log(v["fair_value"] / v["price"]).where(v["fair_value"] > 0)
        rows = []
        for m, x in v.groupby("market"):
            ok, lp = x[x["vp"].notna()], x["vp"].dropna()
            carried = x["price"] * (1 + x["cost_equity"])
            rng = x["low"].notna() & x["high"].notna()
            rows.append({"label": label, "market": m, "companies": len(x), "error": int(x["error"].notna().sum()),
                         "valued": len(ok), "median": lp.median(), "median_90%": interval(lp, np.median),
                         "q25": lp.quantile(.25), "q75": lp.quantile(.75), "median_abs": lp.abs().median(),
                         "under_1/3": (lp < np.log(1 / 3)).mean(), "over_3": (lp > np.log(3)).mean(),
                         "with_range": int(rng.sum()),
                         "inside": ((carried >= x["low"]) & (carried <= x["high"]))[rng].mean() if rng.any() else np.nan,
                         "inside_90%": interval(((carried >= x["low"]) & (carried <= x["high"]))[rng].astype(float), np.mean),
                         "target_carried": np.log(x["fair_value"] / carried)[rng].median() if rng.any() else np.nan,
                         "half_range": ((x["high"] - x["low"]) / 2 / x["fair_value"])[rng].median() if rng.any() else np.nan,
                         "size_rank_corr": ok["vp"].rank().corr(np.log(ok["mcap_usd"]).rank())})
        parts.append(pd.DataFrame(rows))
    text = bench.md(pd.concat(parts, ignore_index=True))
    v = pd.read_csv(folder / f"values_{after}.csv", dtype={"code": str})
    text += "\n\n" + bench.md(pd.crosstab([v["market"]], v["rating"].fillna("error")).reset_index())
    text += "\n\n" + bench.md(pd.crosstab([v["market"]], v["state"].fillna("none")).reset_index())
    text += "\n\n" + bench.md(pd.crosstab([v["market"]], v["confidence"].fillna("none")).reset_index())
    base = labels[labels.index(after) - 1]
    b = pd.read_csv(folder / f"values_{base}.csv", dtype={"code": str}).set_index(["market", "code"])
    a = v.set_index(["market", "code"])
    text += "\n\n" + bench.md(pd.crosstab([a.index.get_level_values(0), b["rating"].reindex(a.index).fillna("error")],
                                          a["rating"].fillna("error")).reset_index())
    if folder == OUT:
        (OUT / "values.md").write_text(text)
    return text


def growth() -> str:
    """Stage 38's growth model on held-out companies: backtest.growth `average` (the comparable companies' mean revenue
    multiple against what happened) with its selection flipped, so the companies predicted are the held-out ones."""
    from backtest import growth as measured_growth
    keep = measured_growth.development
    measured_growth.development = lambda market, codes: ~keep(market, codes)
    t = pd.concat([measured_growth.average(m)[0] for m in ("cn", "us", "hk")])
    text = bench.md(t)
    (OUT / "growth.md").write_text(text)
    return text


def own_growth() -> str:
    """Does the own P/E's error (ln of its value over the price, the error combine.SPREADS measures) grow with the
    profit's growth over the years before (np_ttm now over 60 months before, else 48 or 36: CN's snapshots start in
    2019)? And do later 12-month returns follow it? Development rows (past_stage40) first, then held-out ones; the own
    P/B against the book's growth beside it."""
    text = []
    for label, path in (("development", bench.BENCH / "past_stage40.csv.gz"), ("held out", OUT / "past_after41.csv.gz")):
        p = pd.read_csv(path, dtype={"code": str})
        for method, col in (("pe_own", "np_ttm"), ("pb_own", "bps")):
            rows = []
            for m, x in p[(p["horizon"] == 12) & (p[method] > 0)].groupby("market"):
                with open(measured.HISTORY / f"snap_{m}.pkl", "rb") as fh:
                    snaps = pickle.load(fh)
                key = {k[:7]: k for k in snaps}
                for d, y in x.groupby("date"):
                    now = snaps[key[d[:7]]]["snap"][col]
                    back = next(((snaps[key[k]]["snap"][col], n) for n in (60, 48, 36)
                                 if (k := str(pd.Period(d[:7], "M") - n)) in key), None)
                    if back is None:
                        continue
                    b = back[0].reindex(now.index)
                    g = (now / b).where((now > 0) & (b > 0)) ** (12 / back[1]) - 1
                    rows.append(y.assign(growth=g.reindex(y["code"]).to_numpy(), e=np.log(y[method])))
            t = pd.concat(rows).dropna(subset=["growth"])
            for m, x in t.groupby("market"):
                x = x.assign(fifth=pd.qcut(x["growth"].rank(method="first"), 5, labels=False) + 1)
                rank = lambda a, b: a.rank().corr(b.rank())
                med = x.groupby("fifth").agg(growth=("growth", "median"), e=("e", "median"), excess=("excess", "median"))
                text.append({"rows": label, "method": method, "market": m, "n": len(x),
                             "Junes": ", ".join(sorted(x["date"].str[:4].unique())), "rank corr (growth, error)": rank(x["growth"], x["e"]),
                             **{f"error, fifth {i}": med.at[i, "e"] for i in (1, 3, 5)},
                             **{f"growth, fifth {i}": med.at[i, "growth"] for i in (1, 5)},
                             "excess 12m, fifth 5": med.at[5, "excess"],
                             "rank corr (error, excess), fifth 5": rank(x.loc[x["fifth"] == 5, "e"], x.loc[x["fifth"] == 5, "excess"])})
    out = bench.md(pd.DataFrame(text))
    (OUT / "own_growth.md").write_text(out)
    return out


def main(argv: list[str]) -> None:
    bench.check_hooks()
    rules.offline()
    print({"members": lambda: f"{len(members())} rows", "families": families, "values": values, "growth": growth,
           "own_growth": own_growth}[argv[0]]())


if __name__ == "__main__":
    main(sys.argv[1:])
