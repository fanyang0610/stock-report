"""Stage 48 (PLAN.md entry 48; BACKTEST.md section 48): the own multiples against the outlook, one-offs, the type from
forecast and past growth, and peers by Damodaran's industry. Each measurement decides one rule and is written beside it.

  STOCKREPORT_DATA=$PWD/data/backtest/bench/frozen uv run python -m backtest.outlook own      # (a) own P/E and P/B
  STOCKREPORT_DATA=$PWD/data/backtest/bench/frozen uv run python -m backtest.outlook oneoffs  # (b) how often each case fires

(c) and (d) are read from the bench before and after (backtest.bench values --label before48 / after48): who changes
type and whose closest companies and regression move; the peers' errors from backtest.combine errors / spreads and
backtest.relative groups (LABEL stage48).

(a) The own multiple's error, e = ln(its 5-year median multiple / today's: what combine.SPREADS measures), against the
gap between the consensus's growth and the growth over the multiple's own months:
- forecast growth: ln(the second forecast year's consensus EPS / the trailing EPS), a year, over the years from the
  trailing period's end to that fiscal year's end (signals.MIN_ANALYSTS or more estimates, both EPS above 0);
- window growth: ln(stage 42b's window ratio: the profit now over the median of the positive profits in the 60 months
  the median multiple reads) / 2.5, the years from that median to now.
Rows: CN at each month end with the broker archive's forecasts in the history frames (2026-04 to 2026-09; March's are
partial) and the frozen snapshot (2026-11-30); the US and Hong Kong at the frozen snapshot only (no dated forecasts
before October 2026). Development companies only. No later return can be read for any of them: whether the error
predicts anything can't be tested; only whether the outlook explains it."""

import json
import pickle
import sys

import numpy as np
import pandas as pd

from backtest import bench
from backtest.combine import fifth
from backtest import relative as measured
from stockreport.research import combine
from stockreport.signals import MIN_ANALYSTS

FROZEN_DAY = bench.FREEZE


def history(m: str) -> dict:
    with open(measured.HISTORY / f"snap_{m}.pkl", "rb") as fh:
        return pickle.load(fh)


def frozen(m: str) -> pd.DataFrame:
    s = pd.read_csv(bench.FROZEN / "snapshots" / FROZEN_DAY / f"{m}.csv.gz", dtype={"code": str})
    return s.drop_duplicates("code").set_index("code")


def rows_at(m: str, day: str, snap: pd.DataFrame, past: dict, e1_year=None) -> pd.DataFrame:
    """One date's development rows: own P/E and P/B errors, the window ratio and the forecast and window growth."""
    keys = sorted(k for k in past if k[:7] <= day[:7])
    months = [past[k]["snap"] for k in keys[-combine.WINDOW:]]
    if day[:7] != keys[-1][:7]:  # the frozen day isn't in the frames: today's own figures count as its month
        months = months[-(combine.WINDOW - 1):] + [snap]
    code = snap.index[measured.development(m, snap.index)]
    snap = snap.loc[code]
    pe = pd.concat([x["pe"].rename(i) for i, x in enumerate(months)], axis=1).reindex(code)
    pb = pd.concat([x["pb"].rename(i) for i, x in enumerate(months)], axis=1).reindex(code)
    ni = pd.concat([x["np_ttm"].rename(i) for i, x in enumerate(months)], axis=1).reindex(code)
    med = lambda t: t.where(t > 0).median(axis=1).where((t > 0).sum(axis=1) >= combine.LEAST)
    ratio = pd.Series([combine.window_ratio(snap.at[c, "np_ttm"], list(ni.loc[c])) for c in code], index=code, dtype=float)
    out = pd.DataFrame({"market": m, "date": day, "financial": snap["financial"].fillna(False).astype(bool),
                        "e_pe": np.log(med(pe) / snap["pe"].where(snap["pe"] > 0)),
                        "e_pb": np.log(med(pb) / snap["pb"].where(snap["pb"] > 0)), "ratio": ratio}, index=code)
    rows = snap.assign(e1_year=snap["e1_year"] if "e1_year" in snap else e1_year)
    got = [combine.outlook(r, x if x == x else None) for r, x in zip(rows.to_dict("records"), ratio)]
    out["forecast"], out["window"], out["gap"] = ([g[k] for g in got] for k in ("forecast", "window", "gap"))
    out[["forecast", "window", "gap"]] = out[["forecast", "window", "gap"]].astype(float)
    out["fifth"] = [fifth(m, r) if r == r else None for r in out["ratio"]]
    return out.rename_axis("code").reset_index()


def own_rows() -> pd.DataFrame:
    out = []
    for m in ("cn", "us", "hk"):
        past = history(m)
        out.append(rows_at(m, FROZEN_DAY, frozen(m), past))
        if m == "cn":  # the months the broker archive's forecasts are in the frames, FY2026 their first year
            for k in sorted(past):
                if "2026-04" <= k[:7] <= "2026-09":
                    out.append(rows_at(m, k, past[k]["snap"], past, e1_year=2026))
    return pd.concat(out, ignore_index=True)


def allowed(e: pd.Series, n: int) -> tuple[dict, str]:
    s = measured.spread(e)
    ok = ("fewer than 10" if n < 10 else "biased" if not measured.NARROW[0] <= s["value_over_price"] <= measured.NARROW[1]
          else "too wide" if s["half_range"] > measured.WIDEST else "yes")
    return s, ok


def rank(a: pd.Series, b: pd.Series) -> float:
    ok = a.notna() & b.notna()
    return float(a[ok].rank().corr(b[ok].rank())) if ok.sum() >= 10 else np.nan


def own() -> str:
    """(a): links, the error within stage 42b's fifths by the gap, and the error by fifth of the gap with the limits."""
    t = own_rows()
    t.to_csv(bench.BENCH / "stage48_own.csv.gz", index=False)
    links, within, groups, constants = [], [], [], {}
    for (method, m), x in ((mm, t[t["market"] == mm[1]]) for mm in [(a, b) for a in ("e_pe", "e_pb") for b in ("cn", "us", "hk")]):
        x = x[x[method].notna()]
        f = x[x["gap"].notna()]
        resid = f[method] - f.groupby("fifth")[method].transform("median")  # what the fifths leave
        links.append({"method": method[2:] + "_own", "market": m, "rows": len(x), "companies": x["code"].nunique(),
                      "with a forecast": len(f), "rank (window ratio, error)": rank(x["ratio"], x[method]),
                      "rank (forecast growth, error)": rank(f["forecast"], f[method]), "rank (gap, error)": rank(f["gap"], f[method]),
                      "rank (gap, error) within the fifths": rank(f["gap"], resid)})
        for k, y in f.groupby("fifth"):
            within.append({"method": method[2:] + "_own", "market": m, "fifth": int(k), "rows": len(y),
                           "rank (gap, error)": rank(y["gap"], y[method]), "median error": y[method].median()})
        if len(f) >= 50:  # the bounds from today's rows, the errors from every date's (CN's seven months, the
            cuts = f.loc[f["date"] == FROZEN_DAY, "gap"].quantile([0.2, 0.4, 0.6, 0.8]).to_numpy()  # same companies
            for fin, y in f.groupby("financial"):  # counted once each in the limits)
                for k, z in y.groupby(np.searchsorted(cuts, y["gap"].to_numpy()) + 1):
                    n = z["code"].nunique()
                    s, ok = allowed(z[method], n)
                    q = z[method].quantile([0.25, 0.5, 0.75]).to_numpy()
                    groups.append({"method": method[2:] + "_own", "market": m, "form": "financial" if fin else "other",
                                   "gap fifth": int(k), "gap from": cuts[k - 2] if k > 1 else -np.inf, "gap to": cuts[k - 1] if k < 5 else np.inf,
                                   "companies": n, "rows": len(z), "q25": q[0], "median": q[1], "q75": q[2],
                                   "value_over_price": s["value_over_price"], "half_range": s["half_range"], "allowed": ok})
                    if ok == "yes" and method == "e_pe":
                        constants.setdefault(f"{m}|{int(fin)}", {})[str(int(k))] = [round(float(v), 2) for v in q] + [n]
    text = ("### Links\n\n" + bench.md(pd.DataFrame(links)) + "\n\n### Within stage 42b's fifths\n\n" + bench.md(pd.DataFrame(within))
            + "\n\n### By fifth of the gap (today's rows set the bounds; every date's rows the errors)\n\n" + bench.md(pd.DataFrame(groups))
            + "\n\npe_own passing (only CN counts, combine.CONTEXT): " + json.dumps({k: v for k, v in constants.items()}))
    (bench.BENCH / "stage48_own.md").write_text(text)
    return text


def oneoffs() -> str:
    """(b): how often the one-off investigation (oneoff.investigate) fires on the bench's frozen sheets (development
    companies and spot checks, every market) and what it finds."""
    from stockreport.research import oneoff
    s, rows = bench.sample(), []
    for r in s[(s["split"] == "dev") | s["spot"]].itertuples():
        path = bench.FROZEN / "research" / r.market / r.code / "facts.json"
        if not path.exists():
            continue
        f = bench.upgraded(path)
        try:
            g = oneoff.investigate(f)
        except (KeyError, TypeError, ValueError) as e:
            g = {"case": f"error: {e}"}
        g = g or {"case": "no forecast or spread"}
        rows.append({"market": r.market, "code": r.code, "name": f["name"], "spot": r.spot, "case": g["case"],
                     "fired": ", ".join(g.get("fired") or []), "revenue gap": g.get("revenue"), "profit gap": g.get("profit"),
                     "spread": g.get("spread"), "found": "; ".join(f"{x['item']} {x['amount']:.4g}" for x in g.get("found") or []),
                     "currencies": ", ".join(g.get("currencies") or [])})
    t = pd.DataFrame(rows)
    count = t.groupby(["market", "case"]).size().unstack(fill_value=0)
    text = bench.md(count.reset_index()) + "\n\n" + bench.md(t[~t["case"].isin(["none", "no forecast or spread"])])
    (bench.BENCH / "stage48_oneoffs.md").write_text(text)
    return text


def main(argv: list[str]) -> None:
    what = argv[0] if argv else "own"
    print({"own": own, "oneoffs": oneoffs}[what]())


if __name__ == "__main__":
    main(sys.argv[1:])
