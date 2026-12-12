"""Stage 42b: the fresh held-out check, run once (PLAN.md entry 42b (d); BACKTEST.md section 42). Stage 42's held-out
companies and the held-out third of the members had been seen, so new companies are drawn by code from today's
held-out listings outside bench.sample, their fact sheets built and frozen on the day (2026-12-03), and valued once by
each code: stage 36's (dc0c61e, "before36"), stage 42's (691898b, "before42b": 36-42 without 42b's rules) and this
stage's ("after42b"). The values runner imports whichever checkout is first on PYTHONPATH, so every code runs the same
companies the same way (bench.values_child's loop):

    uv run python -m backtest.fresh draw                     # once: data/backtest/bench/sample_fresh42b.csv
    uv run python -m backtest.fresh draw --seed 47           # stage 47's untouched sample, unopened until stage 49
    STOCKREPORT_DATA=<checkout>/data/backtest/bench/frozen PYTHONPATH=<checkout> uv run python <this file> values --label L
    STOCKREPORT_DATA=$PWD/data/backtest/bench/frozen uv run python -m backtest.fresh table

(`members`, stage 42b's check of the combination's constants on the fresh day, went with them in stage 49.)

Stage 49 reran these companies with its code, as a check ("after49"), and ran stage 47's untouched sample (seed 47) once:
its CN and HK sheets built on 2026-12-07 into the data root (the US needs SEC_USER_AGENT from .env, which stage 49 could
not read), then valued by each checkout ("before49": stage 48's, "after49"):

    uv run python -m backtest.fresh build --seed 47          # network, paced, stops at the first 403
    PYTHONPATH=<checkout> uv run python -m backtest.fresh values --seed 47 --label L
    uv run python -m backtest.fresh table --seed 47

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
LABELS = ("before36", "before42b", "after42b", "after49")
UNTOUCHED = bench.BENCH / "untouched47"
BUILT = {"cn": date(2026, 12, 7), "hk": date(2026, 12, 7),  # the days the untouched sample's sheets were built: CN and
         "us": date(2026, 12, 8)}  # HK by stage 49, the US by stage 49b (SEC_USER_AGENT read from .env)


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
                  for p in (bench.DATA / "research" / m).iterdir() if (p / "facts.json").exists()}  # (every member has
        # a folder since stage 49d; a report leaves its fact sheet)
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
    text = heldout.values(OUT, LABELS, LABELS[-1]) + "\n\n" + relative(OUT, LABELS)
    v = {lab: pd.read_csv(OUT / f"values_{lab}.csv", dtype={"code": str}).set_index(["market", "code"]) for lab in LABELS}
    rated = lambda x: x["fair_value"].where(x["fair_value"] > 0)
    common = pd.concat([rated(v[lab]).rename(lab) for lab in LABELS], axis=1).dropna()
    rows = []
    for m, x in common.groupby(level=0):
        p = v[LABELS[-1]]["price"].reindex(x.index)
        row = {"market": m, "companies": len(x)}
        for lab in LABELS:
            lp = np.log(x[lab] / p)
            row |= {f"{lab} median": lp.median(), f"{lab} median_abs": lp.abs().median(), f"{lab} max_abs": lp.abs().max()}
        rows.append(row)
    text += "\n\nLike for like (companies every code values):\n\n" + bench.md(pd.DataFrame(rows))
    (lb, b), (la, a) = [(lab, v[lab]) for lab in LABELS[-2:]]
    both = pd.DataFrame({"name": a.get("name"), "type": a["type"], lb: b["rating"].reindex(a.index), la: a["rating"],
                         "price": a["price"], f"value_{lb}": b["fair_value"].reindex(a.index), f"value_{la}": a["fair_value"],
                         "state": a.get("state"), "confidence": a.get("confidence")})
    text += f"\n\nEvery fresh company, {lb} against {la}:\n\n" + bench.md(both.reset_index())
    (OUT / "values.md").write_text(text)
    return text


def relative(folder, labels: tuple) -> str:
    """Stage 49's rated number: the price over the intrinsic value against its group's centre (fair_relative), per label
    and market, for the codes that have it."""
    rows = []
    for lab in labels:
        v = pd.read_csv(folder / f"values_{lab}.csv", dtype={"code": str})
        if "fair_relative" not in v:
            continue
        for m, x in v.groupby("market"):
            pf = np.log(x["price"] / x["fair_relative"].where(x["fair_relative"] > 0)).dropna()
            rows.append({"label": lab, "market": m, "with_relative": len(pf), "median ln(price / relative)": pf.median(),
                         "q25": pf.quantile(.25), "q75": pf.quantile(.75), "alarm": x["alarm"].astype(float).mean() if "alarm" in x else np.nan})
    return "The rated number, price over the value against its group:\n\n" + bench.md(pd.DataFrame(rows))


def build47() -> None:
    """The untouched sample's fact sheets, built once into the data root (UNTOUCHED/built.csv logs each): CN and HK by
    stage 49, the US by stage 49b."""
    from stockreport.research import facts
    UNTOUCHED.mkdir(parents=True, exist_ok=True)
    log = UNTOUCHED / "built.csv"
    rows = pd.read_csv(log, dtype={"code": str}).to_dict("records") if log.exists() else []
    ok = {(r["market"], r["code"]) for r in rows if r["status"] == "ok"}
    s = pd.read_csv(bench.BENCH / "sample_fresh47.csv", dtype={"code": str})
    for _, r in s.iterrows():
        if (r["market"], r["code"]) in ok:
            continue
        try:
            row = {"status": "ok", "reason": facts.build(r["market"], r["code"], BUILT[r["market"]])["built"]}
        except Exception as e:
            row = {"status": "failed", "reason": f"{type(e).__name__}: {e}"[:300]}
        rows = [x for x in rows if (x["market"], x["code"]) != (r["market"], r["code"])] + [{"market": r["market"], "code": r["code"]} | row]
        pd.DataFrame(rows).to_csv(log, index=False)
        print(r["market"], r["code"], row["status"], row["reason"][:120], flush=True)
        if "403" in row["reason"]:
            print("stopped at the first 403")
            break
        time.sleep(2.0)


def values47(label: str) -> None:
    """The untouched sample valued by the checkout on PYTHONPATH on the day its sheets were built (no network)."""
    import logging
    logging.disable(logging.WARNING)
    from stockreport.research import rating
    httpx.Client.send = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network in a valuation run"))
    built = pd.read_csv(UNTOUCHED / "built.csv", dtype={"code": str})
    rows = []
    for _, r in built[built["status"] == "ok"].iterrows():
        try:
            v = rating.build(r["market"], r["code"], BUILT[r["market"]])
            u = v.get("uncertainty") or {}
            rows.append({"market": r["market"], "code": r["code"], "type": v.get("type"), "main": v.get("main"), "price": v["price"],
                         "rating": v.get("rating"), "state": v.get("state"), "reason": v.get("reason"),
                         "fair_value": v.get("fair_value"), "fair_relative": v.get("fair_relative"), "target": v.get("target"),
                         "low": v.get("bear"), "high": v.get("bull"), "level": u.get("level"), "confidence": v.get("confidence"),
                         "alarm": bool(v.get("alarm")), "group": v.get("group"), "widened": ",".join(v.get("widened") or [])})
        except Exception as e:
            rows.append({"market": r["market"], "code": r["code"], "error": f"{type(e).__name__}: {e}"[:300]})
        print(rows[-1]["market"], rows[-1]["code"], rows[-1].get("rating"), rows[-1].get("error", ""), flush=True)
    pd.DataFrame(rows).to_csv(UNTOUCHED / f"values_{label}.csv", index=False)


def table47() -> str:
    """Stage 42b (d)'s tables on the untouched sample, stage 48's code against stage 49's."""
    from backtest import heldout
    labels = ("before49", "after49")
    text = heldout.values(UNTOUCHED, labels, "after49") + "\n\n" + relative(UNTOUCHED, labels)
    (UNTOUCHED / "values.md").write_text(text)
    return text


def main(argv: list[str]) -> None:
    cmd = argv[0]
    seed = argv[argv.index("--seed") + 1] if "--seed" in argv else "42b"
    if cmd == "draw":
        print(draw(seed)[["market", "code", "name", "sector", "mcap"]].to_string())
    elif cmd == "build" and seed == "47":
        build47()
    elif cmd == "values":
        (values47 if seed == "47" else values)(argv[argv.index("--label") + 1])
    elif cmd == "table":
        print(table47() if seed == "47" else table())
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
