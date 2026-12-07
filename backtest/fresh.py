"""Stage 42b: the fresh held-out check, run once (PLAN.md entry 42b (d); BACKTEST.md section 42). Stage 42's held-out
companies and the held-out third of the members had been seen, so new companies are drawn by code from today's
held-out listings outside bench.sample, their fact sheets built and frozen on the day (2026-12-03), and valued once by
each code: stage 36's (dc0c61e, "before36"), stage 42's (691898b, "before42b": 36-42 without 42b's rules) and this
stage's ("after42b"). The values runner imports whichever checkout is first on PYTHONPATH, so every code runs the same
companies the same way (bench.values_child's loop):

    uv run python -m backtest.fresh draw                     # once: data/backtest/bench/sample_fresh42b.csv
    uv run python -m backtest.fresh draw --seed 47           # stage 47's untouched sample, unopened until stage 49
    STOCKREPORT_DATA=<checkout>/data/backtest/bench/frozen PYTHONPATH=<checkout> uv run python <this file> values --label L
    STOCKREPORT_DATA=$PWD/data/backtest/bench/frozen uv run python -m backtest.fresh table|members

Nothing is run again after a change made because of what it shows."""

import hashlib
import sys
import time
from datetime import date

import httpx
import numpy as np
import pandas as pd

from backtest import bench

DAY = "2026-12-03"  # the day the fresh sheets were built and the members' snapshot
PER_MARKET = 20
OUT = bench.BENCH / "fresh42b"
LABELS = ("before36", "before42b", "after42b")


DRAWS = {"42b": "2026-12-03", "47": "2026-12-06"}  # seed: the day of the members' snapshot it draws from


def draw(seed: str = "42b") -> pd.DataFrame:
    """Today's scored members held out as companies (bench.held_company), with no line in bench.sample or an earlier
    draw and no issuer of one, the first PER_MARKET of each market by sha256("<seed>:<market>:<code>"). From stage 47's
    draw on, a company with a research report on file (data/research/<market>/<code>, anyone's request) is left out too:
    it has been looked at (PLAN.md entry 47)."""
    day, earlier = DRAWS[seed], list(DRAWS)[:list(DRAWS).index(seed)]
    s = pd.concat([bench.sample()] + [pd.read_csv(bench.BENCH / f"sample_fresh{e}.csv", dtype={"code": str}) for e in earlier])
    org = bench.issuers()
    taken = set(zip(s["market"], s["code"]))
    if seed != "42b":
        taken |= {(p.parent.name, p.name) for m in ("cn", "hk", "us") if (bench.DATA / "research" / m).exists()
                  for p in (bench.DATA / "research" / m).iterdir() if p.is_dir()}
    orgs = {org[k] for k in taken if k in org}
    rows = []
    for m in ("cn", "hk", "us"):
        snap = pd.read_csv(bench.DATA / "snapshots" / day / f"{m}.csv.gz", dtype={"code": str})
        snap = snap[snap["score"].notna()].set_index("code")
        ok = [c for c in snap.index if (m, c) not in taken and org.get((m, c)) not in orgs and bench.held_company(m, c)]
        ok = sorted(ok, key=lambda c: hashlib.sha256(f"{seed}:{m}:{c}".encode()).hexdigest())[:PER_MARKET]
        x = snap.loc[ok]
        rows.append(pd.DataFrame({"market": m, "code": ok, "name": x["name"].values, "group": "fresh", "bucket": "fresh",
                                  "sector": x["sector"].values if "sector" in x else None, "mcap": x["mcap"].values,
                                  "rev_growth": x["rev_growth"].values, "margin": (x["np_ttm"] / x["revenue_ttm"]).values,
                                  "weight": np.nan, "spot": False, "split": "held"}))
    out = pd.concat(rows, ignore_index=True)
    out.to_csv(bench.BENCH / f"sample_fresh{seed}.csv", index=False)
    return out


def values(label: str) -> None:
    """The fresh companies valued by the checkout on PYTHONPATH, as bench.values_child values the held-out ones."""
    import logging
    logging.disable(logging.WARNING)
    for step in ("check_hooks", "market_members"):  # stage 36's bench has neither (its market had no members' values)
        getattr(bench, step, lambda: None)()
    bench.guard()
    httpx.Client.send = lambda *a, **k: (_ for _ in ()).throw(bench.Stop("network in a frozen run"))
    s = pd.read_csv(bench.BENCH / "sample_fresh42b.csv", dtype={"code": str})
    rows = []
    for _, r in s.iterrows():  # a company whose sheet couldn't be built on the day isn't valued (2026-12-03: every
        t0 = time.monotonic()  # A-share, Eastmoney's statements answering 9701 "busy" all day)
        if not (bench.FROZEN / "research" / r["market"] / r["code"] / "facts.json").exists():
            continue
        try:
            row = bench.value_one(r["market"], r["code"])
        except Exception as e:
            row = {"error": f"{type(e).__name__}: {e}"[:300]}
        rows.append({"market": r["market"], "code": r["code"], "group": "fresh", "spot": False, "split": "held",
                     "weight": np.nan, "seconds": round(time.monotonic() - t0, 1)} | row)
        print(r["market"], r["code"], row.get("type"), row.get("fair_value"), row.get("rating"), row.get("error", ""), flush=True)
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT / f"values_{label}.csv", index=False)


def table() -> str:
    """Stage 42's table (heldout.values) for each code on the fresh companies, then like for like on the companies every
    code rates, the ratings each gives, and before against after."""
    from backtest import heldout
    text = heldout.values(OUT, LABELS, "after42b")
    v = {lab: pd.read_csv(OUT / f"values_{lab}.csv", dtype={"code": str}).set_index(["market", "code"]) for lab in LABELS}
    rated = lambda x: x["fair_value"].where(x["fair_value"] > 0)
    common = pd.concat([rated(v[lab]).rename(lab) for lab in LABELS], axis=1).dropna()
    rows = []
    for m, x in common.groupby(level=0):
        p = v["after42b"]["price"].reindex(x.index)
        row = {"market": m, "companies": len(x)}
        for lab in LABELS:
            lp = np.log(x[lab] / p)
            row |= {f"{lab} median": lp.median(), f"{lab} median_abs": lp.abs().median(), f"{lab} max_abs": lp.abs().max()}
        rows.append(row)
    text += "\n\nLike for like (companies every code values):\n\n" + bench.md(pd.DataFrame(rows))
    a, b = v["after42b"], v["before42b"]
    both = pd.DataFrame({"name": a.get("name"), "type": a["type"], "before42b": b["rating"].reindex(a.index), "after42b": a["rating"],
                         "price": a["price"], "target_before42b": b["fair_value"].reindex(a.index), "target_after42b": a["fair_value"],
                         "state": a.get("state"), "confidence": a.get("confidence")})
    text += "\n\nEvery fresh company, stage 42's code against this stage's:\n\n" + bench.md(both.reset_index())
    (OUT / "values.md").write_text(text)
    return text


def members() -> str:
    """The members' check (stage 42's heldout.members and families) on the fresh day's snapshot: the methods measured
    today (the discounted, the closest P/E and EV/Sales, the regression), held-out members, against the constants. It
    says how the constants travel over three days and a new snapshot: the members are mostly the same companies."""
    from backtest import combine as measured_combine, heldout, relative as measured, rules
    rules.offline()
    day = date.fromisoformat(DAY)
    measured_combine.TODAY = rules.TODAY = day
    measured.development = measured_combine.measured.development = heldout.held_members
    spots, out = measured.spot(), []
    for m in rules.MARKETS:
        gt = measured_combine.group_table(m)
        today = pd.concat([measured_combine.discounted(m, spots), measured_combine.closest(m, spots)])
        out.append(today.join(gt, how="left").assign(market=m, date="today").rename_axis("code").reset_index())
        from stockreport.research import relative
        s = relative.members(m, day)
        for fin in (False, True):
            g = measured.of_form(s, fin)
            codes = g.index[heldout.held_members(m, g.index, spots)]
            e = relative.gaps(g, fin, codes)
            z, rank = relative.accounts(g), g["mcap"].rank(ascending=False, method="first").astype(int)
            out.append(pd.DataFrame({"code": e.index, "e": e.values, "method": "regression", "market": m, "financial": fin,
                                     "date": "today", "group": [relative.size_group(rank[c], z.at[c, "loss"] < 0) for c in e.index]}))
    t = pd.concat(out, ignore_index=True).assign(when="today")
    OUT.mkdir(parents=True, exist_ok=True)
    t.to_csv(OUT / "members.csv.gz", index=False)
    heldout.OUT = OUT  # families() reads members.csv.gz there and writes families.md beside it
    return heldout.families()


def main(argv: list[str]) -> None:
    cmd = argv[0]
    if cmd == "draw":
        seed = argv[argv.index("--seed") + 1] if "--seed" in argv else "42b"
        print(draw(seed)[["market", "code", "name", "sector", "mcap"]].to_string())
    elif cmd == "values":
        values(argv[argv.index("--label") + 1])
    elif cmd == "table":
        print(table())
    elif cmd == "members":
        bench.check_hooks()
        print(members())
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
