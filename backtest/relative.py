"""Stage 40's measurements (PLAN.md "Valuation and target price"; docs/BACKTEST.md section 39): the market regression and
the closest companies' multiples (research/relative.py). Every error is a company's price against a value from companies
other than itself, and only companies that aren't held out, nor spot checks, are predicted (the others count as market
facts, as in growth.py and rules.py). Today's cross-section is the frozen snapshot's; the past ones are the history
frames' Junes to 2023, from the figures known then. Only `published` reads returns, of development companies to 2023-06;
the test of the shipped regression is the bench's (`bench past`).

  STOCKREPORT_DATA=$PWD/data/backtest/bench/frozen uv run python -m backtest.relative forms      # which form of the regression
  STOCKREPORT_DATA=$PWD/data/backtest/bench/frozen uv run python -m backtest.relative groups     # its error by group: relative.ERRORS
  STOCKREPORT_DATA=$PWD/data/backtest/bench/frozen uv run python -m backtest.relative multiples  # which closest companies
  STOCKREPORT_DATA=$PWD/data/backtest/bench/frozen uv run python -m backtest.relative classes    # by whose industries
  STOCKREPORT_DATA=$PWD/data/backtest/bench/frozen uv run python -m backtest.relative sheets     # fact sheets against daily tables
  uv run python -m backtest.relative published  # Bartram and Grinblatt's test as built, then one change at a time (months to 2023-06)
"""

import hashlib
import pickle
import sys
from datetime import date
from functools import lru_cache

import numpy as np
import pandas as pd

from backtest import bench, dead, panel, rules
from stockreport import history
from stockreport.research import damodaran, judge, market, rating, relative
from stockreport.research.checks import FINANCIAL

TODAY, MARKETS = date.fromisoformat(bench.FREEZE), ("us", "cn", "hk")
HISTORY = bench.ROOT / "data" / "backtest"
LABEL = "stage48"  # the tables `groups` writes (42b's: stage42b_*) (stage 40's: stage40_errors.csv.gz, stage40_groups.md)
NARROW = (1 - judge.LEVELS[0][1], 1 + judge.LEVELS[0][2])  # Morningstar's narrowest band: value over price 0.80-1.25
WIDEST = judge.LEVELS[-1][1]  # its widest: half the range over the value


def spot() -> set:
    s = bench.sample()
    return set(zip(s.loc[s["spot"].astype(bool), "market"], s.loc[s["spot"].astype(bool), "code"]))


def development(m: str, codes, spots: set = None) -> np.ndarray:
    spots = spot() if spots is None else spots
    return np.array([not bench.held(m, c) and (m, c) not in spots for c in codes])


def frames(m: str) -> list[tuple[str, pd.DataFrame]]:
    """(date, frame) for today and each June from 2018 to 2023, with the columns relative.gaps reads. Past frames take
    today's Damodaran industry (the kind), and his country and today's reporting currency (Hong Kong's home)."""
    with open(HISTORY / f"snap_{m}.pkl", "rb") as fh:
        snaps = pickle.load(fh)
    out = [("today", relative.members(m, TODAY))]
    for d in bench.year_dates(m, snaps):
        if not "2018" <= d[:4] <= bench.OUTCOME_END[:4] or bench.months_after(d, 0) > bench.OUTCOME_END:
            continue
        out.append((d, past_frame(m, snaps[d]["snap"], d)))
    return out


@lru_cache
def balances(m: str) -> pd.DataFrame:
    """Every reported total assets and the day it was public, in CNY: CN's quarterly (panel.cn_balance), Hong Kong's by period
    (90 days after it ends, as the history takes it)."""
    if m == "cn":
        panel.BT = HISTORY  # the past's tables, the delisted names' too, whatever the data root
        dead.CN_DAILY, dead.CN_RESULTS, dead.CN_NAMES = (HISTORY / f"cn_dead_{x}.csv.gz" for x in ("daily", "results", "names"))
        t = panel.cn_balance().rename(columns={"avail": "public"})
    else:
        t = pd.read_csv(bench.FROZEN / "history" / "hk_results.csv.gz", dtype={"code": str, "period": str})
        t["public"] = (pd.to_datetime(t["period"]) + history.LAG).dt.strftime("%Y-%m-%d")
    return t.loc[t["assets"] > 0, ["code", "period", "public", "assets"]].sort_values("period")


def total_assets(m: str, s: pd.DataFrame, d: str) -> pd.Series:
    """Total assets as known at date `d`, in the quote currency (the US frames have them)."""
    if m == "us":
        return s["assets"]
    day, t = bench.months_after(d, 0) if len(d) == 7 else d, balances(m)
    got = t[t["public"] <= day].groupby("code")["assets"].last().reindex(s.index)
    if m == "cn":
        return got
    fx = pd.read_csv(bench.FROZEN / "fx_cny.csv.gz", parse_dates=["date"]).query("currency == 'HKD'").sort_values("date")
    return got / fx.loc[fx["date"] <= day, "close"].iloc[-1]


@lru_cache
def known(m: str) -> pd.DataFrame:
    """His industry, sector and country, Hong Kong's reporting currency and a US company's CIK (its SIC, the market's own
    class: facts.official; the past snapshots don't carry it), from the frozen files whatever the data root."""
    co = pd.read_csv(bench.FROZEN / "research" / "damodaran" / "companies.csv.gz", dtype={"code": str})
    co = co[co["market"] == m].drop_duplicates("code").set_index("code")[["industry", "sector", "country"]]
    now = pd.read_csv(bench.FROZEN / "snapshots" / bench.FREEZE / f"{m}.csv.gz", dtype={"code": str}).set_index("code")
    if m == "us":
        return co.join(now["cik"], how="outer").assign(currency=None)
    if m != "hk":
        return co.assign(currency=None, cik=None)
    return co.join(now["report_currency"].rename("currency"), how="outer").assign(cik=None)


def past_frame(m: str, s: pd.DataFrame, d: str) -> pd.DataFrame:
    sector, _ = bench.group_of(m, s)
    at = known(m).reindex(s.index)
    his, home = at["industry"], at["country"].eq("China") | at["currency"].eq("CNY")
    word = lambda x: x if isinstance(x, str) else None
    rows = [r | ({"cik": c} if m == "us" and "cik" not in r else {}) for r, c in zip(s.to_dict("records"), at["cik"])]
    return s.assign(total_assets=total_assets(m, s, d), sector=sector.astype(str), home=home if m == "hk" else False,
                    his_industry=his, his_sector=at["sector"],
                    kind=[market.form(m, {"industry": word(i) or "", "sector": word(x)}, r)
                          for i, x, r in zip(his, at["sector"], rows)])


def of_form(s: pd.DataFrame, financial: bool) -> pd.DataFrame:
    return s[s["kind"].isin(FINANCIAL)] if financial else s[s["kind"] == "general"]


def errors() -> pd.DataFrame:
    """The shipped regression's ln(value / price) for every development company and date, with its groups."""
    rows, spots = [], spot()
    for m in MARKETS:
        for d, s in frames(m):
            for fin in (False, True):
                g = of_form(s, fin)
                e = relative.gaps(g, fin, g.index[development(m, g.index, spots)])
                z, rank = relative.accounts(g), g["mcap"].rank(ascending=False, method="first").astype(int)
                for c, x in e.items():
                    loss = z.at[c, "loss"] < 0
                    grown = z.at[c, "sales"] / z.at[c, "prior"] - 1
                    rows.append({"market": m, "financial": fin, "date": d, "when": "today" if d == "today" else "past", "code": c, "e": x,
                                 "group": relative.size_group(rank[c], loss), "size": relative.size_group(rank[c], False),
                                 "sales": relative.size_group(int((g["mcap"] * z["sales"]).rank(ascending=False, method="first")[c]), False)
                                 if z.at[c, "sales"] > 0 else None, "loss": loss, "growth": grown, "fifth": relative.fifth(g.drop(index=c), grown)})
    return pd.DataFrame(rows)


def spread(e: pd.Series) -> dict:
    q = e.quantile([0.25, 0.5, 0.75]).to_numpy() if len(e) else [np.nan] * 3
    half = (np.exp(-q[0]) - np.exp(-q[2])) / 2  # half the middle half of prices, over the value
    return {"median_error": e.abs().median(), "p90_error": e.abs().quantile(0.9), "value_over_price": float(np.exp(q[1])),
            "half_range": float(half)}


def allowed(now: pd.DataFrame, past: pd.DataFrame) -> str:
    """"yes", or the first limit it fails on either side (today, the past)."""
    if min(now["code"].nunique(), past["code"].nunique()) < damodaran.MIN_FIRMS:
        return "fewer than 10"
    sides = [spread(now["e"]), spread(past["e"])]
    if any(not NARROW[0] <= x["value_over_price"] <= NARROW[1] for x in sides):
        return "biased"
    return "too wide" if any(x["half_range"] > WIDEST for x in sides) else "yes"


ORDER = ["1-10", "11-50", "51-200", "201+", "loss"]


def groups() -> str:
    t = errors()
    t.to_csv(bench.BENCH / f"{LABEL}_regression_errors.csv.gz", index=False)
    out, constants, fifths = [], [], {}
    for by, title in (("group", "profitable companies by market value, and loss-makers (the groups the limits are for)"),
                      ("fifth", "by growth: each date's fifths, the slowest first"), ("sales", "every company by sales, which the price can't move"),
                      ("size", "every company by market value")):
        rows = []
        for (m, fin, g), x in t.dropna(subset=[by]).groupby(["market", "financial", by], sort=True):
            a, b = x[x["when"] == "today"], x[x["when"] == "past"]
            row = {"market": m, "form": "financial" if fin else "other", by: g}
            for name, side in (("today", a), ("past", b)):
                row |= {f"{name}_companies": side["code"].nunique()} | {f"{name}_{k}": v for k, v in spread(side["e"]).items()}
            rows.append(row | {"allowed": allowed(a, b)})
            if by == "group" and rows[-1]["allowed"] == "yes":
                q = x["e"].quantile([0.25, 0.5, 0.75])
                constants.append((m, fin, g, *[round(float(v), 2) for v in q], x["code"].nunique()))
            if by == "fifth" and rows[-1]["allowed"] == "yes":
                fifths.setdefault((m, fin), set()).add(int(g))
        r = pd.DataFrame(rows)
        r = r.sort_values(["market", "form", by], key=lambda c: c.map(ORDER.index) if c.name == by and by != "fifth" else c)
        out += [f"\n#### Error of the regression, {title}\n", bench.md(r)]
    errors_, text = {}, ""  # a group counts only where some fifth of growth passes too
    for m, fin, g, *q in constants:
        if fifths.get((m, fin)):
            errors_.setdefault((m, fin), {})[g] = tuple(q)
    text = f"ERRORS = {errors_}\nGROWTH = { {k: fifths[k] for k in errors_} }"
    (bench.BENCH / f"{LABEL}_groups.md").write_text("\n".join(out) + "\n\n" + text)
    return "\n".join(out) + "\n\n" + text


# ---------------------------------------------------------------- the forms

USE = ["book", "gain", "loss", "sales", "prior", "assets"]


def fold(code: str) -> int:
    return int(hashlib.sha256(f"40:{code}".encode()).hexdigest()[:8], 16) % 10


def held_to(z: pd.DataFrame, ref: pd.DataFrame) -> pd.DataFrame:
    """Bartram and Grinblatt's outlier rule: each account over total assets, held to the 5th and 95th percentile."""
    q = ref.div(ref["assets"], axis=0)
    return z.div(z["assets"], axis=0).clip(q.quantile(0.05), q.quantile(0.95), axis=1).mul(z["assets"], axis=0)


def levels(z, v, zp, vp, constant: bool, draws: int = 0) -> np.ndarray:
    """Their form: market value on the accounts, in amounts (`z` is over value, `v` the value); predicted value over price.
    `draws`: Theil-Sen, the median prediction over that many fits to 100 random companies."""
    x, xp = z.mul(v, axis=0).to_numpy(), zp.mul(vp, axis=0).to_numpy()
    if constant:
        x, xp = np.c_[np.ones(len(x)), x], np.c_[np.ones(len(xp)), xp]
    scale = np.abs(x).mean(0)
    scale[scale == 0] = 1
    x, xp, y = x / scale, xp / scale, v.to_numpy()
    if not draws or len(x) <= 100:  # with fewer companies their Theil-Sen is least squares too
        return xp @ np.linalg.lstsq(x, y, rcond=None)[0] / vp.to_numpy()
    rng, out = np.random.default_rng(40), []
    for _ in range(draws // 500):
        i = np.argsort(rng.random((500, len(x))), axis=1)[:, :100]
        out.append((np.linalg.pinv(x[i]) @ y[i][..., None])[..., 0] @ xp.T)
    return np.median(np.concatenate(out), axis=0) / vp.to_numpy()


def price_scaled(z: pd.DataFrame, zp: pd.DataFrame) -> np.ndarray:
    """Liu, Nissim and Thomas's: 1 on the accounts over price, the mean error zero and its variance least (their equation
    7 for several accounts, without a constant), each account over price within its 1st and 99th percentile."""
    k = z[((z >= z.quantile(0.01)) & (z <= z.quantile(0.99))).all(axis=1)]
    k = k.loc[:, k.std() > 0]
    b = np.linalg.solve(np.cov(k.to_numpy().T).reshape(k.shape[1], -1), k.mean().to_numpy())
    return zp[k.columns].to_numpy() @ (b / (k.mean().to_numpy() @ b))


def prototype(s, z, tr, te, size: bool) -> np.ndarray:
    """The review's: a ridge of log value over sales (it used EV) on margins, growth, size and sector."""
    def x(i):
        mg = ((z["gain"] + z["loss"]) / z["sales"])[i].clip(-0.5, 0.6)
        d = {"margin": mg, "loss": (mg < 0) * 1.0, "growth": (z["sales"] / z["prior"] - 1)[i].clip(-0.4, 1.0),
             "book": np.log((z["book"] / z["sales"])[i].clip(lower=0.02)), "gross": s.loc[i, "gross_margin"].clip(0, 1)}
        return pd.DataFrame(d | ({"size": np.log(s.loc[i, "mcap"] * z.loc[i, "sales"])} if size else {}))
    a, b = x(tr), x(te)
    mean, sd = a.mean(), a.std().replace(0, 1)
    a, b = (a - mean) / sd, (b - mean) / sd
    for g in sorted(s.loc[tr, "sector"].unique()):
        a[g], b[g] = (s.loc[tr, "sector"] == g) * 1.0, (s.loc[te, "sector"] == g) * 1.0
    y = -np.log(z.loc[tr, "sales"])
    beta = np.linalg.solve(a.T.to_numpy() @ a.to_numpy() + np.eye(a.shape[1]), a.T.to_numpy() @ (y - y.mean()).to_numpy())
    return np.exp(b.to_numpy() @ beta + y.mean()) * z.loc[te, "sales"].to_numpy()


def industry(s, z, tr, te, col: str) -> np.ndarray:
    """The company's industry (10 members or more, else its sector) at its harmonic mean multiple."""
    out, t = [], s.loc[tr]
    for c in te:
        g = t[t["industry"] == s.at[c, "industry"]]
        g = g if len(g) >= 10 else t[t["sector"] == s.at[c, "sector"]]
        x = z.loc[g.index, col]
        x = x[x > 0]
        out.append(z.at[c, col] / x.mean() if len(x) >= 5 and z.at[c, col] > 0 else np.nan)
    return np.array(out)


def forms() -> str:
    rows, spots = [], spot()
    for m in MARKETS:
        for d, s in frames(m):
            for fin in (False, True):
                g = of_form(s, fin)
                z = relative.accounts(g)
                need = z[["book", "gain", "loss", "assets"] if fin else USE]
                ok = need.notna().all(axis=1) & np.isfinite(need).all(axis=1) & ((z["book"] > 0) if fin else g["gross_margin"].notna())
                z = z.assign(gross_margin=g["gross_margin"])
                g, z, cols = g[ok], z[ok], list(need)
                part, dev, v = np.array([fold(c) for c in g.index]), development(m, g.index, spots), g["mcap"] / g["mcap"].median()
                rank = g["mcap"].rank(ascending=False)
                for k in range(10):
                    tr, te = g.index[part != k], g.index[(part == k) & dev]
                    if not len(te):
                        continue
                    w, at = held_to(z[cols], z.loc[tr, cols]), {}
                    lv = lambda constant, draws=0: levels(w.loc[tr], v[tr], w.loc[te], v[te], constant, draws)
                    at["levels, constant (as published)"], at["levels, no constant"] = lv(True), lv(False)
                    at["levels, constant, Theil-Sen"], at["levels, no constant, Theil-Sen"] = lv(True, 1000), lv(False, 1000)
                    at["price-scaled, no constant"] = price_scaled(z.loc[tr, cols], z.loc[te, cols])
                    for col, name in (("gain", "P/E"), ("book", "P/B"), ("sales", "P/S")):
                        at[f"industry {name}, harmonic mean"] = industry(g, z, tr, te, col)
                    x, base = relative.explain(z, fin)
                    y, home = -np.log(base), g["home"].reindex(x.index)
                    t2, e2 = x.index.intersection(tr), x.index.intersection(te)
                    def shipped(sector, with_home=True, gross=False, share=relative.WINSOR, draws=0):
                        u = x.assign(gross=(z["gross_margin"] * z["sales"] / z["assets"]).reindex(x.index)) if gross else x
                        sec, at_home = None if sector is None else g["sector"].reindex(x.index), home if with_home else None
                        q = lambda s, i: None if s is None else s[i]
                        kept, relative.WINSOR = relative.WINSOR, share
                        try:
                            fitted = relative.fit(u.loc[t2], y[t2], q(sec, t2), q(at_home, t2))
                        finally:
                            relative.WINSOR = kept
                        if fitted is None:
                            return np.full(len(te), np.nan)
                        a, b = (relative.design(fitted, u.loc[i], q(sec, i), q(at_home, i)) for i in (t2, e2))
                        if draws:  # Theil-Sen: the median prediction over fits to 100 random companies
                            rng = np.random.default_rng(40)
                            i = np.argsort(rng.random((draws, len(a))), axis=1)[:, :100]
                            fits = (np.linalg.pinv(a[i]) @ y[t2].to_numpy()[i][..., None])[..., 0]
                            log = np.median(fits @ b.T, axis=0)
                        else:
                            log = b @ fitted["beta"]
                        return pd.Series(np.exp(log - y[e2].to_numpy()), e2).reindex(te).to_numpy()
                    if fin:
                        at["log P/B on the return on book (shipped)"] = shipped(None)
                        if m == "hk":
                            at["the same, no home"] = shipped(None, with_home=False)
                        at["price-scaled, book and profit"] = price_scaled(z.loc[tr, ["book", "gain", "loss"]], z.loc[te, ["book", "gain", "loss"]])
                    else:
                        at["logs, no size (shipped)"], at["the same, no sector"] = shipped("sector"), shipped(None)
                        at["the same, Theil-Sen"] = shipped("sector", draws=500)
                        at["the same, with gross profit"] = shipped("sector", gross=True)
                        at["the same, held to the 1st and 99th percentile"] = shipped("sector", share=0.01)
                        if m == "hk":
                            at["the same, no home"] = shipped("sector", with_home=False)
                        at["review's prototype"], at["review's prototype, no size"] = prototype(g, z, tr, te, True), prototype(g, z, tr, te, False)
                    for name, p in at.items():
                        rows += [(m, fin, "today" if d == "today" else "past", name, c, float(q), int(rank[c])) for c, q in zip(te, p)]
    t = pd.DataFrame(rows, columns=["market", "financial", "when", "form", "code", "ratio", "rank"])
    t["e"] = np.log(t["ratio"].where(t["ratio"] > 0))
    out = []
    for (m, fin, when, f), x in t.groupby(["market", "financial", "when", "form"], sort=True):
        e = x["e"]
        row = {"market": m, "form": "financial" if fin else "other", "when": when, "regression": f, "predictions": int(x["ratio"].notna().sum()),
               "at_or_below_0": float((x["ratio"] <= 0).mean()), "median_error": e.abs().median(), "p90_error": e.abs().quantile(0.9),
               "bias": e.median()}
        for low, high in ((1, 10), (11, 50), (51, 200), (201, 10 ** 6)):
            row[f"bias_{low}+"] = e[x["rank"].between(low, high)].median()
        out.append(row)
    text = bench.md(pd.DataFrame(out))
    (bench.BENCH / "stage40_forms.md").write_text(text)
    return text


# ---------------------------------------------------------------- the closest companies

def paired(a: pd.Series, b: pd.Series, reps: int = 4000) -> str:
    """The mean of a - b over companies, with its 90% range over resamples of the companies."""
    d = (a - b).dropna().to_numpy()
    means = d[np.random.default_rng(40).integers(0, len(d), (reps, len(d)))].mean(axis=1)
    return f"{d.mean():+.3f} ({np.quantile(means, 0.05):+.3f} to {np.quantile(means, 0.95):+.3f})"


def multiples() -> str:
    spots, tables_, pairs = spot(), [], []
    for m in MARKETS:
        s = of_form(relative.members(m, TODAY), False)
        for kind, forward in (("pe", True), ("evs", False), ("evs", True)):
            t = relative.yields(s, m, kind, forward, relative.ahead(m, TODAY) if kind == "evs" and forward else None)
            t = t.join(s[["ebit", "mcap"]])
            if len(t) < 50:  # no revenue forecasts in the frozen US and HK tables
                continue
            rows = {}
            for c in t.index[development(m, t.index, spots)]:
                me, rest = t.loc[c], t.drop(index=c)
                if kind == "evs" and me["ebit"] > 0:
                    continue
                pool = rest[rest["home"] == me["home"]]
                sector, both = pool[pool["sector"] == me["sector"]], rest[rest["sector"] == me["sector"]]
                own = rest[rest["industry"] == me["industry"]]
                own = own if len(own) >= 10 else both
                at = {"industry, median (P/E: forward)": own, "industry, harmonic mean": own}
                for n in (5, 10, 20):
                    near = relative.closest(sector, me.to_dict(), n)
                    at |= {f"closest {n}, median": near, f"closest {n}, harmonic mean": near}
                only = relative.closest(sector, {"industry": me["industry"], "growth": me["growth"]}, 10)
                at["closest 10 by business and growth, median"] = only
                at["closest 10 by business, growth and margin, median"] = relative.closest(sector, {x: me[x] for x in ("industry", "growth", "margin")}, 10)
                if m == "hk":
                    at["closest 10 of both homes, median"] = relative.closest(both, me.to_dict(), 10)
                if any(len(g) < 5 for g in at.values()):
                    continue
                rows[c] = {name: me["yield"] * ((1 / g["yield"]).median() if "median" in name else 1 / g["yield"].mean()) for name, g in at.items()}
            p = pd.DataFrame(rows).T  # value over price
            e, share = np.log(p), 1 - p  # the papers' error: (price - value) / price
            label = {"pe": "P/E", "evs": "EV/Sales, operating loss"}[kind] + (", forward" if forward else ", trailing")
            tables_.append(pd.DataFrame({"market": m, "multiple": label, "companies": len(p), "median_error": e.abs().median(),
                                         "mean_error": e.abs().mean(), "p90_error": e.abs().quantile(0.9), "bias": e.median(),
                                         "papers_mean": share.mean(), "papers_iqr": share.quantile(0.75) - share.quantile(0.25),
                                         "papers_mad": share.abs().mean()}).rename_axis("peers").reset_index())
            for a, b in (("closest 5, median", "closest 10, median"), ("closest 20, median", "closest 10, median"),
                         ("closest 10, median", "closest 10, harmonic mean"), ("closest 10, median", "industry, median (P/E: forward)"),
                         ("closest 10 by business and growth, median", "closest 10, median")):
                pairs.append({"market": m, "multiple": label, "mean size of the log error: of": a, "less that of": b, "difference (90% range)": paired(e[a].abs(), e[b].abs())})
    text = bench.md(pd.concat(tables_)) + "\n\n" + bench.md(pd.DataFrame(pairs))
    (bench.BENCH / "stage40_multiples.md").write_text(text)
    return text


def classes() -> str:
    """Whose industries say what is close (forward P/E, ten companies): the market's own or Damodaran's, on the companies he
    classes. Run after a spot check (Novo Nordisk, which he doesn't class) was set beside tobacco companies, which the
    US source calls health care."""
    out, spots = [], spot()
    for m in MARKETS:
        s = of_form(relative.members(m, TODAY), False)
        t = relative.yields(s, m, "pe", True).join(s[["his_industry", "his_sector"]])
        both = t[t["his_sector"].notna()]
        rows = {}
        for c in both.index[development(m, both.index, spots)]:
            me, rest = t.loc[c], t.drop(index=c)
            rest = rest[rest["home"] == me["home"]]
            own = relative.closest(rest[rest["sector"] == me["sector"]], me.to_dict())
            his = relative.closest(rest[rest["his_sector"] == me["his_sector"]].assign(industry=lambda d: d["his_industry"]),
                                   me.to_dict() | {"industry": me["his_industry"]})
            rows[c] = {k: me["yield"] * (1 / g["yield"]).median() if len(g) else np.nan for k, g in (("own", own), ("his", his))}
        e = np.log(pd.DataFrame(rows).T).abs()
        e = e.dropna()
        out.append({"market": m, "companies": len(e), "own: median error": e["own"].median(), "his: median error": e["his"].median(),
                    "own: mean error": e["own"].mean(), "his: mean error": e["his"].mean(),
                    "his less own, mean (90% range)": paired(e["his"], e["own"]), "members he doesn't class": f"{int(s['his_sector'].isna().sum())} of {len(s)}"})
    text = bench.md(pd.DataFrame(out), 3)
    (bench.BENCH / "stage40_classes.md").write_text(text)
    return text


# ---------------------------------------------------------------- fact sheets against the daily tables

def next_year(f: dict, s: pd.DataFrame, code: str) -> float:
    """The next 12 months' profit a report puts the multiple on (its fact sheet's: fresh brokers, the reported part), over
    the daily table's, on which the multiples' error is measured."""
    if f["kind"] != "general" or code not in s.index:
        return np.nan
    k, _, _, cons = rating.setup(f, TODAY)
    row = s.at[code, "eps_ntm"] * k["fx"]
    return cons["ntm_eps"] / row if cons.get("ntm_eps") and cons["ntm_eps"] > 0 and row > 0 else np.nan


def sheets() -> str:
    """The regression on a development company's own fact sheet (as the app gives it, without the limits) against its
    value from the daily tables: how far a researched company's figures move it."""
    rows, kept = [], (relative.ERRORS, relative.GROWTH)
    anything = {g: (0.0, 0.0, 0.0, 0) for g in ORDER}
    relative.ERRORS = {(m, fin): anything for m in MARKETS for fin in (False, True)}
    relative.GROWTH = {key: {None, 1, 2, 3, 4, 5} for key in relative.ERRORS}
    try:
        for m, code, _ in rules.development():
            path = bench.FROZEN / "research" / m / code / "facts.json"
            if not path.exists():
                continue
            f = bench.upgraded(path)
            if relative.value.priced_in(f) != m:  # a China-based issuer's US line is valued against Hong Kong's members
                continue
            got, fin = relative.implied(f, TODAY), f["kind"] in FINANCIAL
            s = of_form(relative.members(m, TODAY), fin)
            table = relative.gaps(s, fin, [code])
            rows.append({"market": m, "code": code, "form": "financial" if fin else "other", "reason": got.get("reason"),
                         "sheet": got.get("value", np.nan) / f["valuation"]["price"], "table": float(np.exp(table[code])) if code in table else np.nan,
                         "eps": next_year(f, s, code)})
    finally:
        relative.ERRORS, relative.GROWTH = kept
    t = pd.DataFrame(rows)
    t.to_csv(bench.BENCH / "stage40_sheets.csv", index=False)
    out = []
    for (m, form), g in t.groupby(["market", "form"]):
        log = np.log(g["sheet"] / g["table"]).dropna()
        out.append({"market": m, "form": form, "companies": len(log), "median sheet over table": float(np.exp(log.median())),
                    "p10": float(np.exp(log.quantile(0.1))), "p90": float(np.exp(log.quantile(0.9))), "largest": float(np.exp(log.abs().max())),
                    "no value": int(g["sheet"].isna().sum())})
    eps = [{"market": m, "companies": int(x.notna().sum()), "next year's profit, sheet over table: p5": x.quantile(0.05),
            "median": x.median(), "p95": x.quantile(0.95)} for m, x in t[t["form"] == "other"].groupby("market")["eps"]]
    text = bench.md(pd.DataFrame(out)) + "\n\n" + bench.md(t[t["sheet"].isna()][["market", "code", "reason"]]) + "\n\n" + bench.md(pd.DataFrame(eps))
    (bench.BENCH / "stage40_sheets.md").write_text(text)
    return text


# ---------------------------------------------------------------- their return test, as built and then step by step

def signals(m: str, s: pd.DataFrame) -> dict[str, pd.Series]:
    """Value over price on one date's non-financials, every company in the fit, as they built it; then one change each."""
    g = of_form(s, False)
    z = relative.accounts(g)
    z = z[z[USE].notna().all(axis=1) & np.isfinite(z[USE]).all(axis=1)]
    g, v = g.loc[z.index], g.loc[z.index, "mcap"] / g.loc[z.index, "mcap"].median()
    w = held_to(z[USE], z[USE])
    few = ["book", "gain", "loss", "sales"]
    fit = lambda cols, constant, draws=0: pd.Series(levels(w[cols], v, w[cols], v, constant, draws), z.index)
    x, base = relative.explain(z, False)
    y, sector, home = -np.log(base), g["sector"].reindex(x.index), g["home"].reindex(x.index)
    fitted = relative.fit(x, y, sector, home)
    shipped = np.exp(relative.predict(fitted, x, sector, home) - y) if fitted else pd.Series(np.nan, x.index)
    return {"as built: levels, a constant, least squares": fit(USE, True), "Theil-Sen instead of least squares": fit(USE, True, 2000),
            "only book, profit and sales (their footnote 40)": fit(few, True), "no constant": fit(USE, False),
            "this stage's regression": shipped, "book over price, the same companies": z["book"],
            "profit over price, the same companies": z["gain"] + z["loss"]}


def spread_of(sig: pd.Series, ret: pd.Series, weights: pd.Series | None = None, parts: int = 5) -> float:
    """The cheapest part's return less the dearest's."""
    ok = sig.notna() & ret.reindex(sig.index).notna()
    sig, ret = sig[ok], ret.reindex(sig.index)[ok]
    if len(sig) < 10 * parts:
        return np.nan
    part = pd.qcut(sig.rank(method="first"), parts, labels=False)
    mean = lambda i: np.average(ret[part == i], weights=None if weights is None else weights.reindex(sig.index)[part == i])
    return mean(parts - 1) - mean(0)


def published() -> str:
    """Development companies' returns only, ending by 2023-06-30; every company of the date is in its fit."""
    rows = []
    for m in MARKETS:
        with open(HISTORY / f"snap_{m}.pkl", "rb") as fh:
            snaps = pickle.load(fh)
        oc, spots = bench.Outcomes(m), spot()
        for d in snaps:
            day = bench.months_after(d, 0) if m != "cn" else d
            if d[:4] < "2018" or bench.months_after(day, 1) > bench.OUTCOME_END:
                continue
            s = past_frame(m, snaps[d]["snap"], d)
            dev, sector = s.index[development(m, s.index, spots)], s["sector"]
            month = oc.total(day, dev, 1)
            year = oc.total(day, dev, 12) if bench.months_after(day, 12) <= bench.OUTCOME_END else None
            inside = lambda r: r - r.groupby(sector.reindex(r.index)).transform("mean")
            for name, sig in signals(m, s).items():
                sig = sig.reindex(dev)
                got = {"fifths, next month": spread_of(sig, month), "the same by value": spread_of(sig, month, s["mcap"]),
                       "against the sector": spread_of(sig, inside(month)), "thirds": spread_of(sig, month, parts=3),
                       "companies": int((sig.notna() & month.notna()).sum()),
                       "by value, without the 50 largest": spread_of(sig[s.loc[dev, "mcap"].rank(ascending=False) > 50], month, s["mcap"])}
                if year is not None:
                    got |= {"thirds, 12 months, against the sector": spread_of(sig, inside(year), parts=3)}
                rows.append({"market": m, "date": d, "signal": name} | got)
    t = pd.DataFrame(rows)
    t.to_csv(bench.BENCH / "stage40_published.csv", index=False)
    out = []
    for (m, name), g in t.groupby(["market", "signal"], sort=False):
        row = {"market": m, "signal": name, "months": len(g), "companies": g["companies"].mean()}
        early = g["date"].str[:4] <= "2020"
        g = g.assign(**{f"{c}, {when}": g[c].where(half) for c in ("fifths, next month", "the same by value")
                        for when, half in (("to 2020", early), ("from 2021", ~early))})
        for c in ("fifths, next month", "the same by value", "against the sector", "thirds", "thirds, 12 months, against the sector",
                  "by value, without the 50 largest", "fifths, next month, to 2020", "fifths, next month, from 2021",
                  "the same by value, to 2020", "the same by value, from 2021"):
            x = g[c].dropna().to_numpy() * 100
            low, high = bench.block_interval(x, 12)
            row[c + ", %"] = f"{x.mean():+.2f} ({low:+.2f} to {high:+.2f})"
        out.append(row)
    text = bench.md(pd.DataFrame(out))
    (bench.BENCH / "stage40_published.md").write_text(text)
    return text


if __name__ == "__main__":
    run = {"forms": forms, "groups": groups, "multiples": multiples, "classes": classes, "sheets": sheets, "published": published}.get(
        sys.argv[1] if len(sys.argv) > 1 else "")
    if run is None:
        raise SystemExit(__doc__)
    rules.offline()
    print(run())
