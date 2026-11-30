"""Stage 38's measurements (docs/BACKTEST.md section 37): what the growth model's choices rest on (research/growth.py).
A past company-year stands in for a company; its outcome is compared with what its comparable companies did, its own
rows left out. Only development companies are predicted (bench.held; a dead US filer has no listing to hold out); every
company can be a comparable one, as a market fact. The start years are the same for both, so their shared luck isn't
tested. On the bench's frozen inputs:

  STOCKREPORT_DATA=data/backtest/bench/frozen uv run python -m backtest.growth compare  # the weights' choices, and the old bands
  STOCKREPORT_DATA=data/backtest/bench/frozen uv run python -m backtest.growth average  # mean, trimmed mean or median; the size reach
  STOCKREPORT_DATA=data/backtest/bench/frozen uv run python -m backtest.growth cycle    # do a growing cyclical's good years last?
  STOCKREPORT_DATA=data/backtest/bench/frozen uv run python -m backtest.growth losses   # after a loss, whose margin: its own or its peers'?
"""

import sys
from contextlib import contextmanager

import numpy as np
import pandas as pd

from backtest.bench import ROOT, held, md, sample
from stockreport.config import DATA
from stockreport.research import damodaran, fade, value
from stockreport.research import growth as gr

FAILED_AT = 0.1  # a failed company's multiple in the scores (their logs)
BANDS = [-np.inf, 0.0, 0.20, 0.50, np.inf]  # stage 25's 3-year growth bands, with its size fifths and 30 companies


def filers() -> dict[str, str]:
    """US ticker -> SEC's filer number, as the panel writes it (the frozen listings: a live build refreshes the others, and
    which companies are held out would change)."""
    t = pd.read_csv(DATA / "research" / "listings.csv.gz", dtype=str)
    t = t[(t["market"] == "us") & t["cik"].notna()]
    return dict(zip(t["code"], t["cik"].astype(float).astype(int).astype(str)))


def development(market: str, codes) -> np.ndarray:
    out = {n for c, n in filers().items() if held("us", c)} if market == "us" else {c for c in set(codes) if held(market, c)}
    return np.array([c not in out for c in codes])


def history(market: str, past: int) -> tuple[pd.DataFrame, int]:
    """growth.windows' rows with `past` years before each start (growth over GDP in the last 1 to `past` of them, a
    year) and the multiple of revenue over GDP after 1..h years (0: failed)."""
    p, e = gr.panel(market), gr.economy(gr.AREA[market])
    cols, h, out = list(p.columns), gr.windows(market)["years"], []
    share = p.where(p > 0).div(pd.Series({c: e["level"][int(c)] for c in cols}), axis=1)
    for i in range(past, len(cols) - h):
        ok = share[cols[i - past:i + 1]].notna().all(axis=1)
        raw, rel = (x.loc[ok, cols[i - past:i + h + 1]].to_numpy() for x in (p.where(p > 0), share))
        every, r = raw[:, 1:] / raw[:, :-1], raw[:, past:]
        seen = ~np.isnan(r)
        ended, gap = ~seen.all(axis=1), (np.diff(seen.astype(int), axis=1) > 0).any(axis=1)
        fault = np.nanmax(np.maximum(every, 1 / every), axis=1, initial=1.0) >= gr.FAULT
        last = np.array([x[~np.isnan(x)][-1] for x in r])
        failed = ended & (last < gr.FALLEN * np.nanmax(r, axis=1))
        d = pd.DataFrame({"code": share.index[ok], "year": cols[i], "size": np.log(rel[:, past] * e["level"][e["now"]]), "failed": failed,
                          **{f"g{n}": np.log(rel[:, past] / rel[:, past - n]) / n for n in range(1, past + 1)},
                          **{f"m{t}": np.where(failed, 0.0, rel[:, past + t] / rel[:, past]) for t in range(1, h + 1)},
                          "raw3": (raw[:, past] / raw[:, 0]) ** (1 / past) - 1})
        out.append(d[~gap & ~fault & (~ended | failed)])
    d = pd.concat(out, ignore_index=True)
    return d.assign(dev=development(market, d["code"])), h


@contextmanager
def setting(**kw):
    """growth.py's constants changed for one measurement."""
    old = {k: getattr(gr, k) for k in kw}
    try:
        for k, v in kw.items():
            setattr(gr, k, v)
        yield
    finally:
        for k, v in old.items():
            setattr(gr, k, v)


def crps(x: np.ndarray, w: np.ndarray, y: float) -> float:
    """The continuous ranked probability score of weighted outcomes: lower is better, and a whole distribution's, not a
    point's (Gneiting and Raftery 2007's formula for an ensemble, from memory)."""
    o = np.argsort(x)
    x, w = x[o], w[o]
    c = np.cumsum(w)
    return float(w @ np.abs(x - y) - (c[:-1] * (1 - c[:-1])) @ np.diff(x))


RULES = {"chosen": {}, "60 companies": {"COMPANIES": 60}, "200 companies": {"COMPANIES": 200}, "400 companies": {"COMPANIES": 400},
         "speed 1": {"SPEED": 1.0}, "speed 2": {"SPEED": 2.0}, "speed 10": {"SPEED": 10.0}, "no size reach": {"REACH": 1e6},
         "size alone": "size", "growth alone": "growth", "2 years' growth": "g2", "3 years' growth": "g3", "bands (stage 25)": "bands"}


def compare(market: str) -> pd.DataFrame:
    """Each rule's score on log revenue multiples 5 and 10 (HK 7) years on, less the chosen rule's: the mean over
    companies and its standard error, and the share of outcomes inside the middle half (it should be 0.5)."""
    d, h = history(market, 3)
    code, size, rng = pd.factorize(d["code"])[0], d["size"].to_numpy(), np.random.default_rng(380)
    y = {t: np.log(np.maximum(d[f"m{t}"].to_numpy(), FAILED_AT)) for t in (5, h)}
    fifth = d.groupby("year")["size"].transform(lambda x: (x.rank(pct=True) * 5).clip(upper=4.999)).astype(int).to_numpy()
    band = np.digitize(d["raw3"], BANDS) - 1

    def weights(rule, others: np.ndarray, j: int) -> tuple[np.ndarray, np.ndarray] | None:
        if rule == "bands":
            for near in (0, 1, 4):
                at = others[(band[others] == band[j]) & (np.abs(fifth[others] - fifth[j]) <= near)]
                _, who, n = np.unique(code[at], return_inverse=True, return_counts=True)
                if len(n) >= 30:
                    return at, (1 / n[who]) / len(n)
            return None
        growth = d[rule if rule in ("g2", "g3") else "g1"].to_numpy()
        with setting(**(rule if isinstance(rule, dict) else {})):
            w = gr.weigh(np.zeros(len(others)) if rule == "growth" else size[others] - size[j],
                         None if rule == "size" else growth[others] - growth[j], code[others])[0]
        return others[w > 0], w[w > 0]

    out = []
    for name, at in {"all": d["dev"], "largest tenth": d["dev"] & (d["size"] >= d["size"].quantile(0.9)),
                     "20%+ over GDP": d["dev"] & (d["g1"] >= np.log(1.2))}.items():
        ids = rng.choice(d.index[at], min(1000 if name == "all" else 300, int(at.sum())), replace=False)
        score = {r: {t: np.full(len(ids), np.nan) for t in y} for r in RULES}
        inside = {r: np.full(len(ids), np.nan) for r in RULES}
        for a, j in enumerate(ids):
            others = np.flatnonzero(code != code[j])
            for r, rule in RULES.items():
                if (got := weights(rule, others, j)) is None:
                    continue
                for t in y:
                    score[r][t][a] = crps(y[t][got[0]], got[1], y[t][j])
                x = y[h][got[0]]
                below = got[1] @ (x < y[h][j]) + 0.5 * got[1] @ (x == y[h][j])
                inside[r][a] = 0.25 < below < 0.75
        for r in RULES:
            row = {"market": market, "companies predicted": name, "n": len(np.unique(code[ids])), "rule": r}
            for t in y:
                diff = pd.Series(score[r][t] - score["chosen"][t]).groupby(code[ids]).mean().dropna()
                row |= {f"score, {t if t == 5 else 'last'} years": np.nanmean(score[r][t]), f"less the chosen's ({t if t == 5 else 'last'})":
                        f"{diff.mean():+.4f} ({diff.std() / len(diff) ** 0.5:.4f})"}
            out.append(row | {"inside the middle half": np.nanmean(inside[r])})
    return pd.DataFrame(out)


def average(market: str) -> tuple[pd.DataFrame, dict]:
    """The comparable companies' mean, trimmed means and median revenue multiple over the last measured year, summed
    over the companies predicted, against what those did (1 is right; 90% of resampled companies), and how far down in
    size the weights reach without a limit."""
    d, h = history(market, 1)
    code, size, g, m = pd.factorize(d["code"])[0], d["size"].to_numpy(), d["g1"].to_numpy(), d[f"m{h}"].to_numpy()
    rng, rows = np.random.default_rng(381), []
    ids = rng.choice(d.index[d["dev"]], min(6000, int(d["dev"].sum())), replace=False)
    for j in ids:
        o = np.flatnonzero(code != code[j])
        w = gr.weigh(size[o] - size[j], g[o] - g[j], code[o])[0]
        with setting(REACH=1e6):
            free = gr.weigh(size[o] - size[j], g[o] - g[j], code[o])[0]
        x, w = m[o][w > 0], w[w > 0]
        at = np.argsort(x)
        x, w = x[at], w[at]
        c = np.cumsum(w)
        cut = lambda low, high: np.clip(np.minimum(c, high) - np.maximum(c - w, low), 0.0, None)  # the weight between two ranks
        mean = lambda k: float(x @ k / k.sum())
        rows.append({"co": code[j], "size": size[j], "g": g[j], "actual": m[j], "mean": mean(w), "trimmed 10% each side": mean(cut(0.1, 0.9)),
                     "trimmed top 10%": mean(cut(0.0, 0.9)), "median": float(x[np.searchsorted(c, 0.5)]),
                     "down": float(np.exp(size[j] - size[o][free > 0].min()))})
    r = pd.DataFrame(rows)
    third = r["size"].quantile([1 / 3, 2 / 3]).to_numpy()
    groups = {"all": r, "small third": r[r["size"] <= third[0]], "middle third": r[r["size"].between(*third, inclusive="right")],
              "large third": r[r["size"] > third[1]], "largest tenth": r[r["size"] >= d["size"].quantile(0.9)],
              "20%+ over GDP": r[r["g"] >= np.log(1.2)], "0-20% over GDP": r[r["g"].between(0, np.log(1.2), inclusive="left")],
              "below GDP": r[r["g"] < 0]}
    if market == "us":  # shells and start-ups apart: their multiples run to over 1,000
        big = r[r["size"] >= np.log(300e6)]
        groups |= {"$50m revenue or more": r[r["size"] >= np.log(50e6)], "$300m or more, below GDP": big[big["g"] < 0],
                   "$300m or more, 0-20% over GDP": big[big["g"].between(0, np.log(1.2), inclusive="left")],
                   "$300m or more, 20%+ over GDP": big[big["g"] >= np.log(1.2)]}
    out = []
    for name, x in groups.items():
        row = {"market": market, "companies predicted": name, "n": x["co"].nunique()}
        for e in ("mean", "trimmed 10% each side", "trimmed top 10%", "median"):
            a = x.groupby("co")[["actual", e]].sum().to_numpy()
            boot = [z[1] / z[0] for z in (a[rng.integers(0, len(a), len(a))].sum(axis=0) for _ in range(400))]
            row[e] = f"{x[e].sum() / x['actual'].sum():.2f} ({np.quantile(boot, 0.05):.2f}-{np.quantile(boot, 0.95):.2f})"
        out.append(row)
    middle = r.loc[r["size"].between(*d["size"].quantile([0.1, 0.9])), "down"]
    return pd.DataFrame(out), {"market": market, "median": middle.median(), "90th percentile": middle.quantile(0.9), "95th": middle.quantile(0.95)}


def cycle() -> pd.DataFrame:
    """Economy-driven cyclicals (value.CYCLICAL_INDUSTRIES, today's listings, spot checks left out) in a year whose
    margin was 3 points or more above its average of up to 10 years, by revenue growth across the cycle: how much of
    that gap, and of that year's profit and revenue over GDP, was there 3 and 5 years on (median; 90% of resampled
    companies). Net margins; value.downturn's test needs figures the tables lack."""
    spot = sample()
    spot = set(zip(spot.loc[spot["spot"].astype(bool), "market"], spot.loc[spot["spot"].astype(bool), "code"]))
    co, cik, rows = damodaran.load("companies").drop_duplicates(["market", "code"]), filers(), []
    for market in ("us", "cn", "hk"):
        p, e = gr.panel(market), gr.economy(gr.AREA[market])["level"]
        margin = fade.frames_margins()[0].rename(index=lambda x: x.removesuffix(".0")) if market == "us" else fade.margin_table(market)
        years = [y for y in p.columns if y in margin.columns]
        out_of = {n for c, n in cik.items() if held("us", c)} if market == "us" else set()  # a filer with one held-out ticker
        for c in co.loc[(co["market"] == market) & co["industry"].isin(value.CYCLICAL_INDUSTRIES) & ~co["sector"].isin(value.CYCLICAL_SECTORS), "code"]:
            key = cik.get(c) if market == "us" else c
            if held(market, c) or key in out_of or (market, c) in spot or key not in p.index or key not in margin.index:
                continue
            r, m = p.loc[key, years].astype(float), margin.loc[key, years].astype(float)
            for h in (3, 5):
                for i in range(5, len(years) - h):
                    a, b, now, then = r.iloc[max(0, i - 9):i + 1], m.iloc[max(0, i - 9):i + 1], years[i], years[i + h]
                    if a.isna().any() or b.isna().any() or not (a > 0).all() or not b.median() > 0 or b.min() >= b.median() / 2 \
                            or pd.isna(r[then]) or pd.isna(m[then]) or b.iloc[-1] - b.mean() < fade.MIN_GAP or b.mean() <= 0:
                        continue
                    half = len(a) // 2
                    g = (a.tail(half).mean() / a.head(half).mean()) ** (1 / (len(a) - half)) - 1
                    economy = e[int(then)] / e[int(now)]
                    rows.append({"co": f"{market}{c}", "years on": h, "g": g, "gap kept": (m[then] - b.mean()) / (b.iloc[-1] - b.mean()),
                                 "profit": r[then] * m[then] / (r[now] * m[now]) / economy, "revenue": r[then] / r[now] / economy})
    d, rng, out = pd.DataFrame(rows), np.random.default_rng(39), []
    d["growth across the cycle"] = pd.cut(d["g"], [-9, 0.06, 0.12, 0.20, 0.25, 9], labels=["up to 6%", "6-12%", "12-20%", "20-25%", "25% or more"])
    for (h, name), x in d.groupby(["years on", "growth across the cycle"], observed=True):
        by, row = [g for _, g in x.groupby("co")], {"years on": h, "growth across the cycle": name, "good years": len(x), "companies": x["co"].nunique()}
        for col in ("gap kept", "profit", "revenue"):
            boot = [np.median(np.concatenate([by[k][col].to_numpy() for k in rng.integers(0, len(by), len(by))])) for _ in range(500)]
            row[col] = f"{x[col].median():.2f} ({np.quantile(boot, 0.05):.2f}-{np.quantile(boot, 0.95):.2f})"
        out.append(row)
    return pd.DataFrame(out)


def losses() -> pd.DataFrame:
    """Whose margin does a company with a loss year on record settle on: its own 8-year median's, or its 10 closest
    profitable companies' (value.young_share)? Company-years with 5 years' net margins or more of the last 8 and a
    positive median: those with a profit that year and a worst year 3 points or more below 0, by revenue growth over the
    3 years before, and those with a loss that year, by its size: each rule's error against the median margin around 3 and 5 years on (losses counted), and the peers' less its own
    (above 0: its own is closer; the standard error, each company counted once). CN from 2009 and HK from 2015, as
    inputs.recovered: net margins, gross margin alone for the peers, today's sectors; only companies not held out."""
    from stockreport.research import peers
    co, rows = damodaran.load("companies").set_index(["market", "code"]), []
    for market in ("cn", "hk"):
        if market == "cn":
            d = pd.read_csv(ROOT / "data" / "backtest" / "cn_results.csv.gz", dtype={"code": str}, usecols=["code", "period", "revenue", "np", "gross_margin"])
            d = d[d["period"].str.endswith("12-31")].assign(code=lambda x: x["code"].str.zfill(6))
        else:
            d = pd.read_csv(DATA / "history" / "hk_results.csv.gz", dtype={"code": str},
                            usecols=["code", "period", "date_type", "revenue", "np", "gross_margin"]).query("date_type == 1")
        d = d[d["revenue"] > 0].assign(year=d["period"].str[:4].astype(int), gross=d["gross_margin"] / 100, net=(d["np"] / d["revenue"]).clip(-1, 1))
        d = d.drop_duplicates(["code", "year"], keep="last")
        key = pd.MultiIndex.from_arrays([[market] * len(d), d["code"]])
        d = d.assign(sector=co["sector"].reindex(key).to_numpy(), industry=co["industry"].reindex(key).to_numpy())
        d = d[d["sector"].notna() & (d["sector"] != "Financials")]
        gross, net, revenue = (d.pivot(index="code", columns="year", values=c) for c in ("gross", "net", "revenue"))
        kind = d.drop_duplicates("code").set_index("code")[["sector", "industry"]]
        for h, t in ((h, t) for h in (3, 5) for t in net.columns if t + h in net.columns and t - 3 in net.columns):
            past = net[[y for y in range(t - 7, t + 1) if y in net.columns]]
            later = net[[y for y in range(t + h - 1, t + h + 2) if y in net.columns]]
            ok = (past.notna().sum(axis=1) >= value.MOAT_YEARS) & (past.median(axis=1) > 0) & ((net[t] < 0) | (past.min(axis=1) <= -fade.MIN_GAP)) \
                & (later.notna().sum(axis=1) >= 2) & (revenue[t - 3] > 0) & gross[t].between(0, 1)
            then = pd.DataFrame({"net": net[t], "gross": gross[t]}).join(kind)
            then = then[(then["net"] > 0) & then["gross"].between(0, 1)]
            for code in (c for c in net.index[ok] if not held(market, c)):
                sector, industry = kind.loc[code]
                pool = then[(then["sector"] == sector) & (then.index != code)]
                if len(pool) < 30:
                    continue
                dist = peers.gaps(pool["gross"], gross.loc[code, t]) ** 2 + (pool["industry"] != industry) * peers.OTHER_INDUSTRY ** 2
                theirs = pool.loc[dist.sort_values(kind="stable").index[:10], "net"].median()
                got, own = later.loc[code].median(), past.loc[code].median()
                rows.append({"market": market, "years on": h, "co": code, "own": abs(own - got), "peers": abs(theirs - got), "now": net.loc[code, t],
                             "g": (revenue.loc[code, t] / revenue.loc[code, t - 3]) ** (1 / 3) - 1})
    d, out = pd.DataFrame(rows), []
    past = pd.cut(d["g"], [-9, 0, 0.10, 0.20, 0.25, 99], right=False, labels=["below 0", "0-10%", "10-20%", "20-25%", "25% or more"])
    d["group"] = np.where(d["now"] >= 0, "a past loss, grew " + past.astype(str),
                          np.where(d["now"] > -fade.MIN_GAP, "a loss now, under 3 points", "a loss now, 3 points or more"))
    for (market, h, name), x in [*d.groupby(["market", "years on", "group"]),
                                 *(((m, h, "a past loss, all"), x) for (m, h), x in d[d["now"] >= 0].groupby(["market", "years on"]))]:
        diff = (x["peers"] - x["own"]).groupby(x["co"]).mean()
        out.append({"market": market, "years on": h, "group": name, "company-years": len(x), "companies": len(diff),
                    "its own median's error": x["own"].mean(), "its peers' error": x["peers"].mean(),
                    "peers' less its own (standard error)": f"{diff.mean():+.4f} ({diff.std() / len(diff) ** 0.5:.4f})"})
    return pd.DataFrame(out)


def show(t: pd.DataFrame, digits: int = 4) -> None:
    if t.empty:
        raise SystemExit("an empty table")  # stage 37: a blank table reached the document
    print(md(t, digits) + f"\n\n({len(t)} rows)\n")


def main(argv: list[str]) -> None:
    if argv[0] == "compare":
        show(pd.concat([compare(m) for m in ("cn", "us", "hk")]))
    elif argv[0] == "average":
        done = [average(m) for m in ("cn", "us", "hk")]
        show(pd.concat([t for t, _ in done]))
        show(pd.DataFrame([r for _, r in done]), 2)
    elif argv[0] == "cycle":
        show(cycle())
    elif argv[0] == "losses":
        show(losses())
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
