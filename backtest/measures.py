"""Stage 50: the score's measures (docs/PLAN.md entry 50; findings R6, S3 and S4 of docs/reviews/REVIEW-2026-12-06.md;
docs/BACKTEST.md section 50). Each change is measured alone; this module decides nothing by itself.

- `sectors`: which classification places companies with their real peers, by Bhojraj, Lee and Oler's (2003, "What's
  my line?") test: the share of the cross-section's variation that the groups explain (adjusted R² of a regression on
  group dummies, each month), for the next month's return (co-movement) and the valuation and profitability ratios the
  score ranks within peers. US: Nasdaq's sectors (the build's), Damodaran's (damodaran.sectors) and Fama and French's 12
  SIC industries (Ken French's Siccodes12.txt, data/backtest/ff12_siccodes.txt); CN 申万 level 1 and HK Eastmoney's
  sectors against Damodaran's. Compared on the listings every scheme classifies.

  uv run python -m backtest.measures sectors|ev|tax|cyclical
"""

import re
import sys
import warnings

import numpy as np
import pandas as pd

from backtest import panel, qvm, run
from stockreport import cycle, history, signals, universe
from stockreport.fetch import sec, swclass
from stockreport.research import damodaran

FF12 = panel.BT / "ff12_siccodes.txt"
RATIOS = ["pb", "ps", "ey", "roe", "gross_margin", "debt_ratio"]  # the snapshots' value, profitability and leverage


def ff12() -> list[tuple[int, int, str]]:
    """(low SIC, high SIC, industry) from Ken French's file; a code in no range is "Other"."""
    out, name = [], None
    for line in FF12.read_text().splitlines():
        if m := re.match(r"\s*\d+\s+(\w+)", line):
            name = m[1]
        elif m := re.match(r"\s*(\d{4})-(\d{4})", line):
            out.append((int(m[1]), int(m[2]), name))
    return out


def ff_of(sic: pd.Series) -> pd.Series:
    ranges = ff12()
    pick = lambda s: next((n for lo, hi, n in ranges if lo <= s <= hi), "Other") if pd.notna(s) else np.nan
    return sic.map(pick)


def r2(y: pd.Series, g: pd.Series) -> float:
    """Adjusted R² of y (winsorized at 1/99%) on group dummies: the share of its cross-sectional variance between the
    groups, adjusted for their number (k groups, n names)."""
    ok = y.notna() & g.notna() & np.isfinite(y)
    y, g = y[ok].clip(*y[ok].quantile([0.01, 0.99])), g[ok]
    n, k = len(y), g.nunique()
    if n < 3 * k or k < 2:
        return np.nan
    within = ((y - y.groupby(g).transform("mean")) ** 2).sum()
    total = ((y - y.mean()) ** 2).sum()
    return 1 - (within / (n - k)) / (total / (n - 1))


def schemes(market: str, snaps: dict) -> pd.DataFrame:
    """code -> each scheme's group, for every listing in the history (today's classification applied to every month,
    as the history's sectors already are)."""
    names = pd.concat([d["snap"][["name"]] for d in snaps.values()])
    names = names[~names.index.duplicated(keep="last")]
    if market == "cn":
        cur = pd.concat([d["snap"]["industry"].str[2:4] for d in snaps.values()])
        cur = cur[~cur.index.duplicated(keep="last")].map(swclass.L1)
    elif market == "hk":
        cur = pd.concat([d["snap"]["industry_type"].fillna("").str.split("-").str[0] for d in snaps.values()])
        cur = cur[~cur.index.duplicated(keep="last")].replace("", np.nan)
    else:
        cur = pd.concat([d["snap"]["sector"] for d in snaps.values()])
        cur = cur[~cur.index.duplicated(keep="last")].replace("", np.nan)
    out = pd.DataFrame({"current": cur.reindex(names.index)})
    sic = universe.us_sic(sec.load_ciks().reindex(names.index)) if market == "us" else None
    out["damodaran"] = damodaran.sectors(market, names, sic)
    if market == "us":
        out["ff12"] = ff_of(sic)
    return out


def sectors(market: str) -> pd.DataFrame:
    warnings.simplefilter("ignore")
    snaps = run.load(market)
    groups = schemes(market, snaps)
    common = groups.dropna().index
    rows = []
    for m, d in snaps.items():
        s = d["snap"].reindex(common.intersection(d["snap"].index))
        if len(s) < 100:
            continue
        y = {"ret_1m": d["fwd"]["ret_1m"].reindex(s.index)} | {
            c: (np.log(s[c].where(s[c] > 0)) if c in ("pb", "ps") else s[c]) for c in RATIOS if c in s}
        fin = s["financial"].astype(bool).map({True: "|fin", False: ""})  # the score's peers: financials apart
        for name, g in groups.loc[s.index].items():
            g = g + fin
            rows.append({"month": m, "scheme": name} | {k: r2(v, g) for k, v in y.items()} | {"groups": g.nunique(), "n": len(s)})
    t = pd.DataFrame(rows)
    out = t.groupby("scheme").mean(numeric_only=True).round(3)
    print(f"{market}: {len(common)} listings classified by every scheme, {t['month'].nunique()} months "
          f"(adjusted R² of the cross-section on the groups, mean over months)")
    print(out.to_string())
    wide = t.set_index(["month", "scheme"])[list(y)].unstack("scheme")
    base = "current"
    for other in [c for c in groups if c != base]:
        print(f"months {other} > {base}: " + ", ".join(
            f"{k} {(wide[(k, other)] > wide[(k, base)]).mean():.0%}" for k in y))
    return out


# ---------------------------------------------------------------- (c) tax: SEC's yearly frames

TAX = panel.BT / "us_tax.csv.gz"
TAX_CONCEPTS = {"tax": ["IncomeTaxExpenseBenefit"],
                "pretax": ["IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
                           "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments"]}


def fetch_tax(first: int = 2009, last: int = 2025) -> pd.DataFrame:
    """Each US filer's income tax and pretax profit per calendar year from SEC's frames (us-gaap, USD; the first pretax
    concept tagged), kept as data/backtest/us_tax.csv.gz (cik, year, tax, pretax)."""
    from stockreport.fetch import frames
    http, out = sec.make_http(), {}
    for year in range(first, last + 1):
        for field, names in TAX_CONCEPTS.items():
            for name in names:
                resp = http.get(frames.FRAME.format(concept=name, year=year, instant=""), ok=(200, 404))
                for d in resp.json().get("data", []) if resp.status_code == 200 else []:
                    out.setdefault((d["cik"], year), {"cik": d["cik"], "year": year}).setdefault(field, d["val"])
        print(year, len(out), flush=True)
    t = pd.DataFrame(list(out.values()))
    t.to_csv(TAX, index=False, compression="gzip")
    return t


TAX_YEARS, TAX_MIN = 5, 3  # the normal rate: tax over pretax profit summed over the last 5 calendar years, at least 3


def normal_tax(t: pd.DataFrame, year: int) -> pd.Series:
    """cik -> the normal tax rate from the years up to `year`, NaN where their pretax sum isn't positive."""
    w = t[(t["year"] <= year) & (t["year"] > year - TAX_YEARS)].dropna(subset=["tax", "pretax"])
    g = w.groupby("cik")
    rate = (g["tax"].sum() / g["pretax"].sum()).where((g["pretax"].sum() > 0) & (g.size() >= TAX_MIN))
    return rate.clip(0, 0.9)


def tax(label: str = "b") -> pd.DataFrame:
    """(c) on the US history: EBIT/EV against EBIT × (1 − the normal tax rate)/EV, each as a percentile among its peers
    (the frame's), on the next 12 months' return less its peers' mean: the rank correlation and the top fifth less the
    bottom fifth (us_score.row), for every name and for the names whose rate is furthest from their peers' median. A
    calendar year's frames are read from the April after it (10-Ks filed by March)."""
    from backtest import us_score
    warnings.simplefilter("ignore")
    t, snaps = pd.read_csv(TAX), run.load("us")
    f = pd.read_pickle(panel.BT / f"qvm_us_{label}.pkl").set_index(["date", "code"])
    ciks, rows = sec.load_ciks(), []
    for m, d in snaps.items():
        if m not in f.index.get_level_values(0):
            continue
        s = d["snap"]
        year = int(m[:4]) - (1 if int(m[5:7]) >= 4 else 2)
        rate = normal_tax(t, year).reindex(ciks.reindex(s.index).to_numpy()).set_axis(s.index)
        g = f.loc[m].reindex(s.index)
        ok = (~g["financial"].astype(bool)) & (s["ev"] > 0) & s["ebit"].notna() & g["peers"].notna()
        x = pd.DataFrame({"date": m, "peers": g["peers"], "mcap": g["mcap"], "mcap_rank": g["mcap_rank"],
                          "ret_12m": g["ret_12m"], "rate": rate, "pre": s["ebit"] / s["ev"]}, index=s.index)[ok]
        x["rate_f"] = x["rate"].fillna(x.groupby("peers")["rate"].transform("median"))
        x["post"] = x["pre"] * (1 - x["rate_f"].where(x["pre"] > 0, 0))  # a loss isn't taxed
        rows.append(x)
    x = pd.concat(rows).rename_axis("code").reset_index()
    x["p_pre"] = x.groupby(["date", "peers"])["pre"].rank(pct=True)
    x["p_post"] = x.groupby(["date", "peers"])["post"].rank(pct=True)
    gap = (x["rate_f"] - x.groupby(["date", "peers"])["rate_f"].transform("median")).abs()
    g = us_score.prepared(x)
    out = {"all": {c: us_score.row(g, c) for c in ("p_pre", "p_post")}}
    far = g[gap.reindex(g.index) >= 0.10]
    out["rate 10+ points from peers' median"] = {c: us_score.row(far, c) for c in ("p_pre", "p_post")}
    moved = (x["p_pre"] - x["p_post"]).abs()
    print(f"US: {x['date'].nunique()} months, {len(x)} rows, rate known for {x['rate'].notna().mean():.0%}; "
          f"rate 10+ points from the peers' median {(gap >= 0.10).mean():.0%}; percentile moved by 0.1 or more {(moved >= 0.1).mean():.0%}")
    for k, v in out.items():
        print(f"-- {k}\n" + pd.DataFrame(v).T.round(3).to_string())
    return x


# ---------------------------------------------------------------- (d) cyclicals at a peak

def cyclical(market: str, label: str = "b") -> None:
    """(d) on the history: among the names typed cyclical on each date, the value family as built and with the normal
    year in place of the trailing and forward profit (their percentiles among the peers set to ep8's), against the next
    12 months' return less the peers' mean: rank correlation and top fifth less bottom fifth (us_score.row, among the
    cyclicals); and the later return of cyclicals at a peak (trailing E/P at least 1.5 times the normal year's)."""
    from backtest import us_score
    from stockreport import history
    from stockreport.signals import FAMILIES, MIDDLE, peer_rank
    warnings.simplefilter("ignore")
    f = pd.read_pickle(panel.BT / f"qvm_{market}_{label}.pkl")
    years = history.YEARS[market]()
    ind = cycle.industries(market, pd.Index(f["code"].unique()), f.drop_duplicates("code").set_index("code")["name"])
    f["cyc"] = False
    for m in f["date"].unique():
        on = f["date"] == m
        f.loc[on, "cyc"] = f.loc[on, "code"].isin(cycle.cyclicals(years, run.day_of(market, m).isoformat(), ind))
    parts = FAMILIES["value"][market]
    pct = f[[f"p_{c}" for c in parts]].copy()
    cyc = f["cyc"]
    for c in signals.NORMAL_FOR:
        if f"p_{c}" in pct:
            pct.loc[cyc, f"p_{c}"] = f.loc[cyc, "p_ep8"]
    f["f_value_norm"] = peer_rank(pct.fillna(MIDDLE).mean(axis=1), f["peers"] + "|" + f["date"])
    f["peak"] = (f["c_ep"] > 0) & (f["c_ep8"] > 0) & (f["c_ep"] >= 1.5 * f["c_ep8"])
    g = us_score.prepared(f)
    c = g[g["cyc"]]
    print(f"{market}: {g['date'].nunique()} months with 12 months after; cyclicals {cyc.mean():.1%} of rows "
          f"({c['code'].nunique()} companies), at a peak {c['peak'].mean():.0%} of their rows")
    print("-- among cyclicals (percentiles among all peers; x = 12-month return less the peers' mean)")
    print(pd.DataFrame({k: us_score.row(c.assign(p_v=c[k]), "p_v") for k in ("f_value", "f_value_norm")}).T.round(3).to_string())
    print("-- cyclicals at a peak vs the rest: mean x per date, then averaged: "
          f"{c[c['peak']].groupby('date')['x'].mean().mean():+.3f} vs {c[~c['peak']].groupby('date')['x'].mean().mean():+.3f}; "
          f"their value family as built {c.loc[c['peak'], 'f_value'].mean():.2f}, normal {c.loc[c['peak'], 'f_value_norm'].mean():.2f}")
    print("-- every name: value family as built vs with the change\n" + pd.DataFrame(
        {k: us_score.row(g.assign(p_v=g[k]), "p_v") for k in ("f_value", "f_value_norm")}).T.round(3).to_string())


# ---------------------------------------------------------------- the history, before and after one change

PATCHES = {  # label -> (module, attribute, the stand-in that undoes the change)
    "nasdaq": (universe, "us_sector", lambda s: s["sector"].replace("", np.nan).fillna("Miscellaneous")),
    "ev": (signals, "ev_read", lambda df: ~df["financial"].astype(bool)),  # (b): EV/EBIT read outside the score's financials
    "normal": (signals, "normal_year", lambda pct, df: pct),  # (d): a cyclical's trailing profit read as it stands
}


def frame(market: str, label: str, undo: list[str]) -> pd.DataFrame:
    """The history's score on every snapshot (qvm.frame) with the named changes undone; kept as qvm_<market>_<label>.pkl
    (qvm_<market>.pkl is left as the current code builds it)."""
    with undone(undo):
        f = qvm.frame(market)
    f.to_pickle(panel.BT / f"qvm_{market}_{label}.pkl")
    return f


from contextlib import contextmanager


@contextmanager
def undone(undo: list[str]):
    """The named changes undone (PATCHES) inside the block."""
    saved = [(mod, attr, getattr(mod, attr)) for mod, attr, _ in (PATCHES[u] for u in undo)]
    try:
        for u in undo:
            mod, attr, stand_in = PATCHES[u]
            setattr(mod, attr, stand_in)
        yield
    finally:
        for mod, attr, old in saved:
            setattr(mod, attr, old)


SNAPSHOT_DAY = "2026-12-08"  # the newest daily build copied from the main checkout


def rescored(market: str, undo: list[str], day: str = SNAPSHOT_DAY) -> pd.DataFrame:
    """The day's snapshot scored again by the current code with the named changes undone (its inputs as the build
    stored them; US sectors set again by universe.us_sector)."""
    from stockreport import score as scoring
    from stockreport.config import DATA
    s = pd.read_csv(DATA / "snapshots" / day / f"{market}.csv.gz", dtype={"code": str}).set_index("code")
    raw = s[[c for c in s.columns if not c.startswith(("c_", "p_", "f_", "g_")) and c not in (
        "score", "score_rank", "distress", "why", "weak", "risk", "peers")]].copy()
    with undone(undo):
        if market == "us":
            raw["sector"] = universe.us_sector(raw)
            raw["fin_sector"] = universe.fin_sector(raw, "us")
        raw["cyclical"] = cycle.flags(market, raw, history.YEARS[market](), day)
        cn = raw[["deduct_ttm", "sue"]] if market == "cn" else None
        return scoring.score(raw, market, cn, lines=False)


def snapshot(market: str, before: list[str], after: list[str]) -> None:
    """Today's lists (the live rules without the buffer, as a review builds them: qvm.month_lists) before and after:
    the names that enter and leave each rating, with their score rank and sector."""
    warnings.simplefilter("ignore")
    out = {}
    for tag, undo in (("before", before), ("after", after)):
        sc = rescored(market, undo)
        lists = qvm.month_lists(sc.rename_axis("code").reset_index().assign(date=SNAPSHOT_DAY), market)
        out[tag] = (sc, {k: lists[k][SNAPSHOT_DAY].index for k in ("buy", "hold", "sell")})
    (b, lb), (a, la) = out["before"], out["after"]
    print(f"{market} {SNAPSHOT_DAY}: before undoes {before or 'nothing'}, after undoes {after or 'nothing'}")
    for k in ("buy", "hold", "sell"):
        gone, new = lb[k].difference(la[k]), la[k].difference(lb[k])
        line = lambda c, x: f"{c} {str(x.at[c, 'name'])[:28]} (#{int(x.at[c, 'score_rank'])}, {x.at[c, 'sector']})"
        print(f"  {k}: {len(new)} in, {len(gone)} out")
        for c in new:
            print("    + " + line(c, a) + f" was #{int(b.at[c, 'score_rank'])}")
        for c in gone:
            print("    - " + line(c, b) + f" now #{int(a.at[c, 'score_rank'])}")


def effect(market: str, labels: list[str]) -> pd.DataFrame:
    """Each frame's family spreads within peers (qvm.families), the score's mean rank correlation with the next 12
    months' return, and the 20-name buy list's mean 12-month excess over the fund and share of windows ahead (the live
    rule, qvm.month_lists and qvm.evaluate)."""
    warnings.simplefilter("ignore")
    out = {}
    for label in labels:
        f = pd.read_pickle(panel.BT / f"qvm_{market}_{label}.pkl")
        fam = qvm.families(f)["all"]
        rc = f[f["ret_12m"].notna()].groupby("date")[["score", "ret_12m"]].corr("spearman").unstack()[("score", "ret_12m")]
        dates = sorted(f["date"].unique())
        w, _, _ = qvm.evaluate(qvm.Paths(market, dates), qvm.month_lists(f, market)["buy"], qvm.COST[market])
        ex = w["ret"] - w["fund"]
        out[label] = fam.rename(lambda c: "spread " + c.removeprefix("f_")).to_dict() | {
            "rank corr": rc.mean(), "buy20 excess": ex.mean(), "buy20 ahead": (ex > 0).mean(), "windows": len(w)}
    t = pd.DataFrame(out).T
    print(f"{market}: the history before and after\n" + t.round(4).to_string())
    return t


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "sectors":
        for mk in sys.argv[2:] or ["us", "cn", "hk"]:
            sectors(mk)
    elif cmd == "cyclical":
        for mk in sys.argv[2:] or ["us", "cn", "hk"]:
            cyclical(mk, "b")
    elif cmd == "tax":
        tax()
    elif cmd == "fetch-tax":
        fetch_tax()
    elif cmd == "frame":  # frame <market> <label> [undo ...]
        frame(sys.argv[2], sys.argv[3], sys.argv[4:])
    elif cmd == "snapshot":  # snapshot <market> <undo before, comma-separated> <undo after>
        split = lambda x: [u for u in x.split(",") if u and u != "-"]
        snapshot(sys.argv[2], split(sys.argv[3]), split(sys.argv[4] if len(sys.argv) > 4 else "-"))
    elif cmd == "effect":  # effect <market> <label> ...
        effect(sys.argv[2], sys.argv[3:])
