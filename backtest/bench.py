"""The valuation bench (stage 36, PLAN.md entry 36; docs/BACKTEST.md section 35). It measures the research valuation the
same way before and after each later change (stages 37-41) and decides nothing by itself. Tables in data/backtest/bench/.

  uv run python -m backtest.bench sample              # the companies and their split (drawn once; --force redraws)
  uv run python -m backtest.bench facts [--max N]     # their fact sheets, built once and frozen (network, paced, resumable)
  uv run python -m backtest.bench values [--label L]  # today's values on the development companies (frozen inputs)
  uv run python -m backtest.bench inputs37 [--market M] [--part i/n]  # stage 37's inputs added once beside the frozen fact sheets
  uv run python -m backtest.bench inputs39 [--market cn]  # stage 39's, once: the US members' statements, CN's revenue forecasts
  uv run python -m backtest.bench past [--label L]    # the yearly past tests on development companies and years
Stage 42 adds --heldout to `values` and `past`, once. No other run reads the held-out companies or years.
"""

import hashlib
import json
import shutil
import subprocess
import sys
import time
from datetime import date

import httpx
import numpy as np
import pandas as pd

from stockreport.config import DATA, ROOT

SEED = 36
BENCH = ROOT / "data" / "backtest" / "bench"  # the checkout's, also when a child reads FROZEN as its data root
FROZEN = BENCH / "frozen"  # the inputs every run values from: a data root (config.STOCKREPORT_DATA)
FREEZE = "2026-11-30"  # the screening snapshot the sample is drawn from
HELD = 1 / 3  # the share of companies held out, by code
OUTCOME_END = "2023-06-30"  # development results read no price after this day; later outcome windows are held out
BUCKETS = {"loss": 12, "fast": 12, "other": 36}  # scored companies per market: losses and fast growers oversampled
FAST = 0.20  # the type line's growth (value.FAST), here only to draw the sample
UNSCORED = 10
FUNDS = r"\bETF\b|\bfund\b|\btrust\b|\bportfolio\b|bitcoin|ether|\bnotes?\b|acquisition|\bshares\b"
PAUSE = 2.0  # seconds between two companies' fact sheets (each source's client paces its own requests too)
SHARED = ["rates.csv", "fx.csv", "fx_cny.csv.gz", "history", "fundamentals", "research/damodaran", "research/listings.csv.gz",
          "research/gdp.csv"]
MONTH = "06"  # the yearly date: June, after every market's annual reports are out


class Stop(BaseException):
    """A 403 or 501 from any source: the run stops there (the sources block for days after)."""


def held(market: str, code: str) -> bool:
    """Held out or not, from the code alone: stable across runs, samples and values."""
    h = hashlib.sha256(f"{SEED}:{market}:{code}".encode()).hexdigest()
    return int(h[:12], 16) / 16 ** 12 < HELD


def held_company(market: str, code: str) -> bool:
    """Held out as a company: the line is held out and so is every other line of its issuer (the official listings'
    ORG_CODE). The split is by line (held), drawn before any value was seen, so an A+H issuer can have a line on each
    side; such a company counts as development, and stage 42 leaves it out of the held-out set."""
    if not held(market, code):
        return False
    lst = issuers()
    org = lst.get((market, code))
    return org is None or all(held(m, c) for (m, c), o in lst.items() if o == org)


def issuers() -> dict:
    if not hasattr(issuers, "map"):
        l = pd.read_csv(FROZEN / "research" / "listings.csv.gz", dtype={"code": str}).dropna(subset=["org_code"])  # the
        # frozen ones (entry 42): a live build refreshes the checkout's (34 new issuers on 2026-11-30; none of the 62)
        issuers.map = dict(zip(zip(l["market"], l["code"]), l["org_code"]))
    return issuers.map


def split_of(market: str, code: str) -> str:
    return "held" if held(market, code) else "dev"


# ---------------------------------------------------------------- (a) the companies

def systematic(rows: pd.DataFrame, n: int, rng: np.random.Generator) -> pd.DataFrame:
    """n rows at equal steps through rows (already sorted by sector and size) from a random start: each row has the
    same chance and every sector and size is reached in proportion."""
    if len(rows) <= n:
        return rows
    step = len(rows) / n
    return rows.iloc[[int(rng.uniform(0, step) + i * step) for i in range(n)]]


def draw(market: str, snap: pd.DataFrame, listed: pd.DataFrame, spot: list[str]) -> pd.DataFrame:
    rng = np.random.default_rng([SEED, ["cn", "us", "hk"].index(market)])
    s = snap.copy().assign(margin=snap["np_ttm"] / snap["revenue_ttm"])
    s["bucket"] = np.where(s["np_ttm"] < 0, "loss", np.where(s["rev_growth"] >= FAST, "fast", "other"))
    parts = []
    for b, n in BUCKETS.items():
        rows = s[s["bucket"] == b].sort_values(["sector", "mcap"], ascending=[True, False])
        parts.append(systematic(rows, n, rng).assign(group="scored", weight=len(rows) / min(n, len(rows))))
    out = pd.concat(parts)
    others = listed[(listed["market"] == market) & ~listed["code"].isin(snap["code"])]
    if market == "us":  # SEC's ticker file also lists funds, units, warrants and notes, which research doesn't value
        others = others[~others["name_en"].fillna("").str.contains(FUNDS, case=False)
                        & ~others["code"].str.match(r"^[A-Z]{4}[UWRZ]$|.*[^A-Z]")]
    pick = others.iloc[sorted(rng.choice(len(others), UNSCORED, replace=False))]
    out = pd.concat([out, pick.assign(group="unscored", bucket="unscored", weight=np.nan)])
    out = pd.concat([out, pd.DataFrame({"code": [c for c in spot if c not in set(out["code"])], "group": "spot"})])
    out = out.assign(market=market, spot=out["code"].isin(spot), split=[split_of(market, c) for c in out["code"]])
    return out[["market", "code", "name", "group", "bucket", "sector", "mcap", "rev_growth", "margin", "weight", "spot", "split"]]


def sample(force: bool = False) -> pd.DataFrame:
    path = BENCH / "sample.csv"
    if path.exists() and not force:
        return pd.read_csv(path, dtype={"code": str})
    listed = pd.read_csv(DATA / "research" / "listings.csv.gz", dtype={"code": str})
    parts = []
    for m in ("cn", "us", "hk"):
        snap = pd.read_csv(DATA / "snapshots" / FREEZE / f"{m}.csv.gz", dtype={"code": str})
        spot = sorted(p.name for p in (DATA / "research" / m).iterdir() if p.is_dir())
        parts.append(draw(m, snap[snap["score"].notna()], listed, spot))
    out = pd.concat(parts, ignore_index=True)
    BENCH.mkdir(parents=True, exist_ok=True)
    out.to_csv(path, index=False)
    return out


# ---------------------------------------------------------------- the fact sheets, frozen

def guard() -> None:
    """Every request of this process stops the run at a refusal (401, 403 or 501)."""
    send = httpx.Client.send

    def checked(self, request, **kw):
        resp = send(self, request, **kw)
        if resp.status_code in (401, 403, 501):
            raise Stop(f"HTTP {resp.status_code} from {request.url.host}")
        return resp
    httpx.Client.send = checked


def other_lines() -> pd.DataFrame:
    """The other A or H line of each frozen CN or HK company, when not frozen itself."""
    rows = []
    for m in ("cn", "hk"):
        for p in sorted((FROZEN / "research" / m).glob("*/facts.json")):
            rows += [{"market": o["market"], "code": o["code"]} for o in json.loads(p.read_text()).get("other_listings") or []
                     if o["market"] in ("cn", "hk") and not (FROZEN / "research" / o["market"] / o["code"] / "facts.json").exists()]
    return pd.DataFrame(rows, columns=["market", "code"]).drop_duplicates().reset_index(drop=True)


def facts_log(others: bool = False) -> pd.DataFrame:
    """Every run's log of the fact sheets (one file per market and part, so the parts can run at once); `others`: the
    other lines' logs."""
    parts = [pd.read_csv(p, dtype={"code": str}) for p in sorted(BENCH.glob("facts_log*.csv"))
             if p.name.startswith("facts_log_others") == others]
    return pd.concat(parts, ignore_index=True).drop_duplicates(["market", "code"], keep="last") if parts else pd.DataFrame(columns=["market", "code", "status", "built", "reason"])


def facts(limit: int | None = None, retry: bool = False, market: str | None = None, part: str = "0/1",
          others: bool = False) -> None:
    """Each sampled company's fact sheet, built with today's code and copied with its caches into FROZEN, once.
    `market` and `part` (i/n: every n-th company from the i-th) let markets and parts run side by side: each market's
    sources pace themselves per process. `others`: the A+H issuers' other lines that rating.other_lines reads (their
    margins, peers and history), frozen beside them but not in the sample."""
    from stockreport.research import facts as fact_sheet, folder
    guard()
    i, n_parts = map(int, part.split("/"))
    s = other_lines() if others else sample()
    s = s[s["market"] == market] if market else s
    s = s.iloc[i::n_parts]
    log_path = BENCH / f"facts_log_{'others_' if others else ''}{market or 'all'}_{i}.csv"
    done = facts_log(others)
    if retry:
        done = done[done["status"] == "ok"]
    mine = pd.read_csv(log_path, dtype={"code": str}).to_dict("records") if log_path.exists() else []  # this part's earlier runs
    seen, n = set(zip(done["market"], done["code"])), 0
    for _, r in s.iterrows():
        if (r["market"], r["code"]) in seen or (limit is not None and n >= limit):
            continue
        n += 1
        try:
            f = fact_sheet.build(r["market"], r["code"])
            dst = FROZEN / "research" / r["market"] / f["code"]
            shutil.rmtree(dst, ignore_errors=True)
            shutil.copytree(folder(r["market"], f["code"]), dst)
            row = {"status": "ok", "built": f["built"][:10], "reason": ""}
        except Stop as e:
            print(f"stopped at {r['market']} {r['code']}: {e}")
            break
        except Exception as e:
            row = {"status": "failed", "built": date.today().isoformat(), "reason": f"{type(e).__name__}: {e}"[:300]}
        mine = [x for x in mine if (x["market"], x["code"]) != (r["market"], r["code"])] + [{"market": r["market"], "code": r["code"]} | row]
        pd.DataFrame(mine).to_csv(log_path, index=False)
        print(r["market"], r["code"], row["status"], row["reason"][:120], flush=True)
        time.sleep(PAUSE)
    freeze(facts_log())


def freeze(done: pd.DataFrame) -> None:
    """The inputs shared by every company, as they were on the days the fact sheets were built."""
    for name in SHARED:
        src, dst = DATA / name, FROZEN / name
        if src.exists() and not dst.exists():
            (shutil.copytree if src.is_dir() else shutil.copy2)(src, dst)
    for day in done.loc[done["status"] == "ok", "built"].dropna().unique():
        if (DATA / "snapshots" / day).exists() and not (FROZEN / "snapshots" / day).exists():
            shutil.copytree(DATA / "snapshots" / day, FROZEN / "snapshots" / day)


def inputs37(market: str | None = None, part: str = "0/1") -> None:
    """Stage 37's inputs, which the fact sheets frozen at stage 36 lack, saved once as stage37.json beside each (the
    sheet itself stays, so older code still reproduces its values): the brokers' dated forecasts (CN, and an A+H
    issuer's A line's), the reported part of the fiscal year and the day of the latest results; and the R&D table.
    A sheet stage 36's code couldn't value for a missing profit (PHM) is built again (its first one kept as
    facts_before37.json). Network, paced; a 403 or 501 stops it."""
    from stockreport.fetch import rd, sec
    from stockreport.research import cn, facts as fs, folder, judge, load, save, sheet, sources, us
    guard()
    i, n = map(int, part.split("/"))
    for m in [market] if market else ["cn", "us", "hk"]:
        rd.update(m, date.today())
        dst = FROZEN / "fundamentals" / rd.path(m).name
        if not dst.exists():
            shutil.copy2(rd.path(m), dst)
        for p in sorted((FROZEN / "research" / m).glob("*/facts.json"))[i::n]:
            out, f = p.with_name("stage37.json"), json.loads(p.read_text())
            if out.exists():
                continue
            code, last, x = f["code"], f["latest"], {}
            filings = load(p.with_name("filings.json")) if p.with_name("filings.json").exists() else []
            x["since"] = fs.results_day(last, filings, judge.release(f, filings, date.fromisoformat(f["built"][:10])))
            if f["consensus"]["source"].startswith("Eastmoney"):
                a = code if m == "cn" else next(l["code"] for l in f["listings"] if l["market"] == "cn")
                x["brokers"] = cn.profit_forecasts(a, f["consensus"]["eps"])["brokers"]
            if m != "us":
                st = pd.read_csv(p.with_name("statements.csv.gz"))  # empty for a REIT: its sheet reads Yahoo's fiscal years
                x["progress"] = sheet.progress(st.sort_values("period").reset_index(drop=True)) if len(st) else None
            elif last["basis"] == "TTM":
                got = us.latest(code, us.companyfacts(code), date.fromisoformat(f["built"][:10]))
                x["progress"] = got.get("progress") if got.get("period") == last["period"] else None
            elif last["basis"].startswith("TTM"):
                t = sources.trailing(m, code)
                y = [h for h in f["history"] if h.get("revenue")][-1]
                x["progress"] = fs.yahoo_progress(t, y["period"], y["revenue"]) if t.get("period") == last["period"] else None
            if m == "us" and sheet.ebit(m, f["valuation"]["ttm"]) is None:
                shutil.copy2(p, p.with_name("facts_before37.json"))
                fs.build(m, code)
                shutil.copytree(folder(m, code), p.parent, dirs_exist_ok=True)
            save(out, x)
            print(m, code, x.get("since"), len(x.get("brokers") or []), (x.get("progress") or {}).get("months"), flush=True)


def inputs39_cn() -> None:
    """Stage 39's other input: the revenue forecasts the daily build now keeps for CN (eastmoney.CN_REVENUE), of the
    frozen snapshot's non-financial members. One request a stock, one after another, stopping at a refusal; resumable."""
    from stockreport.fetch import Http, eastmoney, merge
    from stockreport.research import cn  # noqa: F401  (eastmoney.revenue_row imports it late)
    guard()
    out = FROZEN / "fundamentals" / "cn_revenue.csv.gz"
    snap = pd.read_csv(FROZEN / "snapshots" / FREEZE / "cn.csv.gz", dtype={"code": str})
    done = set(pd.read_csv(out, dtype={"code": str}, usecols=["code"])["code"]) if out.exists() else set()
    todo = [c for c, fin in zip(snap["code"], snap["financial"].astype(bool)) if not fin and c not in done and c[0] in "036"]
    http, rows, none = Http(min_interval=1.2, headers={"Referer": "https://emweb.securities.eastmoney.com/"}), [], 0
    for i, code in enumerate(todo, 1):
        row = eastmoney.revenue_row(code, http.get(eastmoney.F10, params={"code": ("SH" if code[0] in "69" else "SZ") + code}).json())
        rows.append(row | {"fetched": FREEZE})
        none += "rev_year" not in row
        if i % 50 == 0 or i == len(todo):
            merge(out, pd.DataFrame(rows), ["code"])
            rows = []
            print(f"{i} of {len(todo)}; without revenue forecasts: {none}", flush=True)


def inputs39() -> None:
    """Stage 39's input, added once beside the frozen ones: the statements the weekly SEC step now keeps for valuing the
    market's members (sec.STATEMENTS), of the frozen snapshot's US non-financial members. One request a company (its
    companyfacts, parsed and not kept), one after another, stopping at a refusal; resumable."""
    from stockreport.fetch import merge, sec
    from stockreport.research import sheet, us  # noqa: F401  (sec.statements imports it late: loaded before any request)
    guard()
    out, today = FROZEN / "fundamentals" / "us_statements.csv.gz", date.fromisoformat(FREEZE)
    snap = pd.read_csv(FROZEN / "snapshots" / FREEZE / "us.csv.gz", dtype={"code": str})
    cik = pd.read_csv(FROZEN / "fundamentals" / "us_cik.csv.gz", dtype={"code": str}).drop_duplicates("code").set_index("code")["cik"]
    done = set(pd.read_csv(out, dtype={"code": str}, usecols=["code"])["code"]) if out.exists() else set()
    todo = [c for c, fin in zip(snap["code"], snap["financial"].astype(bool)) if not fin and c in cik.index and c not in done]
    http, rows, none = sec.make_http(), [], []
    for i, code in enumerate(todo, 1):
        got = sec.facts(http, (code, int(cik[code]), today))[2]
        rows += [r | {"fetched": today.isoformat()} for r in got]
        none += [] if got else [code]
        if rows and (i % 25 == 0 or i == len(todo)):
            merge(out, pd.DataFrame(rows), ["code", "period"], whole="code")
            rows = []
            print(f"{i} of {len(todo)}; without statements: {len(none)}", flush=True)
        time.sleep(0.5)
    print("no statements:", " ".join(none) or "none")


def upgraded(path) -> dict:
    """A frozen fact sheet with stage 37's inputs (inputs37), stage 47's (each EPS year's number of estimates, from
    the frozen consensus.json), stage 49b's (an ADR's industry from its home line) and stage 49c's (a US utility's
    ASC 980 answer, from FROZEN/regulated.json: SEC's companyfacts read 2026-12-09 for the frozen sheets in Damodaran's
    Utilities sector), as facts.build makes one now."""
    from stockreport.research import damodaran, forecasts
    f, extra, raw = json.loads(path.read_text()), path.with_name("stage37.json"), path.with_name("consensus.json")
    if f["market"] == "us" and not f.get("damodaran"):  # an ADR he lists only at home, as facts.build now (stage 49b)
        f["damodaran"] = damodaran.industry_abroad(f.get("name"), f.get("home"))
    if f["market"] == "us" and "regulated" not in f and (FROZEN / "regulated.json").exists():
        f["regulated"] = json.loads((FROZEN / "regulated.json").read_text())["regulated"].get(f["code"])
    if "estimates" not in f["consensus"] and raw.exists():
        n = json.loads(raw.read_text()).get("estimates") or {}
        f["consensus"]["estimates"] = {y: x for y, x in n.items() if y in (f["consensus"].get("eps") or {})}
    if f.get("progress") is not None or "freshness" in f["consensus"] or not extra.exists():
        return f
    x = json.loads(extra.read_text())
    f["progress"] = x.get("progress")
    c, last = f["consensus"] | {"brokers": x.get("brokers") or []}, forecasts.fiscal(f["summary"]["fy_latest"]).year
    if last < int(f["summary"]["fy_latest"][:4]) and path.with_name("consensus.json").exists():  # a year end in early
        raw = json.loads(path.with_name("consensus.json").read_text())["eps"]  # January: stage 36's sheets left its next
        c["eps"] = {y: e for y, e in raw.items() if int(y) > last and e is not None}  # year's forecast out (Trimble)
    f["consensus"] = forecasts.fresh(c, x["since"], f["valuation"]["shares"], date.fromisoformat(f["built"][:10]))
    f["valuation"]["eps_growth_consensus"] = forecasts.eps_growth(f["consensus"]["eps"])
    return f


# ---------------------------------------------------------------- (b) today's values

def absolute(out: dict) -> float | None:
    """The main discounted method's 12-month value: since stage 47 never set against the market (until then the
    rating's `absolute` held it, beside the value divided by its group's ratio)."""
    return ((out.get("methods") or {}).get(out.get("main")) or {}).get("target")


def value_one(market: str, code: str) -> dict:
    """Today's code on one frozen company (run with the data root at FROZEN, no network): the value, the methods and
    each input moved by its own error, as the measurement of entry 36(b)."""
    from stockreport.research import load, rating, value
    from stockreport.research import facts as fact_sheet
    from stockreport.research import market as markets
    from stockreport.fetch import yahoo
    path = FROZEN / "research" / market / code / "facts.json"
    base = upgraded(path)
    today = date.fromisoformat(base["built"][:10])
    sheet = {"f": base}

    def frozen(m: str, c: str, *a, **kw) -> dict:  # never rebuilt: the company's own sheet (a price problem is rated
        if (m, fact_sheet.normal(m, c)) == (market, code):  # as the code rates it); an A+H issuer's other line as
            return sheet["f"]  # frozen (facts --others), else skipped as a line that can't be built
        other = FROZEN / "research" / m / fact_sheet.normal(m, c) / "facts.json"
        if not other.exists():
            raise RuntimeError(f"{m} {c}: not frozen")
        return upgraded(other)
    fact_sheet.build = frozen
    rating.load = lambda p: sheet["f"] if p == path else load(p)
    rating.save = lambda *a, **kw: None  # the frozen folder stays as it was built (no valuation.json from a moved run)
    texts = FROZEN / "research" / market / code / "sections.json"  # the annual report's text (rating.tail's VIE test):
    rating.texts.sections = lambda *a: load(texts) if texts.exists() else (_ for _ in ()).throw(  # frozen when it was
        RuntimeError("sections not frozen"))  # fetched; else as a failed fetch is (no tail scenario, the value unmoved)
    kept = {}
    finish = rating.finish
    rating.finish = lambda out: (kept.update(k=out["inputs"]), finish(out))[1]  # the inputs before the arrays are dropped

    def run(f: dict) -> dict:
        sheet["f"], kept["k"] = f, None
        return rating.build(market, code, today)
    out = run(base)
    k = kept["k"]
    row = {"type": out["type"], "rating": out["rating"], "reason": out.get("reason"), "price": out["price"],
           "main": out.get("main"), "fair_value": out.get("fair_value"), "cost_equity": k.get("cost_equity"),
           "mcap_usd": base["valuation"]["market_cap"] / yahoo.load_fx().get(out["currency"], np.nan),
           "currency": out["currency"], "growth": base["summary"].get("rev_cagr_3y"),
           "margin": (k.get("ebit") or np.nan) / base["valuation"]["ttm"]["revenue"] if base["valuation"]["ttm"].get("revenue") else np.nan,
           "methods": json.dumps({m: x.get("target") for m, x in (out.get("methods") or {}).items()}),
           "absolute": absolute(out), "wacc": k.get("wacc"),
           "market_ratio": (k.get("market") or {}).get("centre"), "price_in_market": k.get("priced_in"),
           "fair_relative": out.get("fair_relative"), "target": out.get("target"), "level": (out.get("uncertainty") or {}).get("level"),
           "widened": ",".join(out.get("widened") or []), "alarm": bool(out.get("alarm")),
           "dispute": (out.get("dispute") or {}).get("assumption"), "voice": (out.get("voice") or {}).get("value"),
           "low": out.get("bear"), "high": out.get("bull"), "confidence": out.get("confidence"), "state": out.get("state"),
           "group_41": out.get("group")}
    r, near = out.get("regression") or {}, (out.get("methods") or {}).get("pe_peers") or (out.get("methods") or {}).get("evs_peers") or {}
    row |= {"regression": r.get("value_12m"), "regression_low": r.get("low_12m"), "regression_high": r.get("high_12m"),  # a market
            "regression_group": r.get("group"), "regression_none": r.get("reason"),  # price: never over the market's ratio
            "closest": near.get("target"), "closest_forward": near.get("forward")}
    main, cons = out.get("main"), out.get("consensus")
    if row["fair_value"] is None or main is None:
        return row
    fair = out["fair_value"]
    at = lambda **kw: (rating.methods(base, k, out["type"], cons, today, **kw, only={main}).get(main) or {}).get("target")
    one = at()  # the main method alone, as methods() gives it: the scale of its moves
    lo, hi = cons.get("range") or (None, None)
    row |= {"forecast_range": json.dumps([lo, hi]) if lo else None}
    for name, kw in {"eps_lo": {"eps_factor": lo}, "eps_hi": {"eps_factor": hi}, "margin_lo": {"shift": -1},
                     "margin_hi": {"shift": +1}}.items():
        if "eps_factor" in kw and kw["eps_factor"] is None:
            continue
        x = at(**kw)
        row[name] = x / one - 1 if x is not None and one else None
    rate = value.rate
    value.rate = lambda m: (rate(m)[0] + 0.01, rate(m)[1])  # every 10-year yield one point higher, the market's members
    MEMBERS["shift"] = 0.01  # valued again at it (market_members)
    try:
        moved = run(base)
        row["rate_up"] = moved["fair_value"] / fair - 1 if moved.get("fair_value") else None
        row["rate_up_absolute"] = absolute(moved) / row["absolute"] - 1 if row["absolute"] and absolute(moved) else None
        row["rate_up_market"] = ((kept["k"].get("market") or {}).get("centre") or np.nan) / row["market_ratio"] - 1 \
            if row["market_ratio"] and kept["k"] else None
    finally:
        value.rate, MEMBERS["shift"] = rate, 0.0
    if out["type"] not in {"bank", "insurer", "broker", "reit", "pre_revenue"}:  # every type that reads revenue growth
        at_g = {}
        for g in (0.19, 0.21):  # either side of the fast grower's line
            f = upgraded(path)
            f["summary"]["rev_cagr_3y"] = g
            r = run(f)
            at_g[g] = (r["type"], r.get("fair_value"))
        row |= {"type_19": at_g[0.19][0], "type_21": at_g[0.21][0],
                "line_jump": at_g[0.21][1] / at_g[0.19][1] - 1 if at_g[0.19][1] and at_g[0.21][1] else None}
    return row


MEMBERS = {"shift": 0.0}  # what value.rate adds to every yield now; with each market's members' values at it, kept


def market_members() -> None:
    """Each market's members valued by today's code from the frozen tables, once for each shift of the yields (a minute
    or two a market): never read from a saved file nor saved."""
    from stockreport.research import market as markets
    from stockreport.research import sheet
    markets.SAVED, plain = None, markets.values.__wrapped__

    def values(m: str, today):
        snap = sheet.snapshot(m, today)
        key = (m, snap["snap_date"].iloc[0] if len(snap) else None, MEMBERS["shift"])
        if key not in MEMBERS:
            MEMBERS[key] = plain(m, today)
        return MEMBERS[key]
    markets.values = values


HOOKS = {"rating": ["build", "finish", "methods", "load", "save", "texts"], "value": ["rate"], "market": ["values", "worth", "SAVED"],
         "facts": ["build", "normal"]}  # what value_one patches or calls: a later stage that renames one fails here


def check_hooks() -> None:
    from stockreport.config import DATA
    from stockreport.research import facts, market, rating, value
    if str(DATA) != str(FROZEN):  # value_one knows a company's sheet by its path: under another spelling of the folder
        raise SystemExit(f"bench: STOCKREPORT_DATA must be {FROZEN}, not {DATA}")  # (a relative one, a link) the sheet
        # as stage 36 built it would be read instead, without stage 37's inputs (NVIDIA 138.55 for 134.29)
    mods = {"rating": rating, "value": value, "market": market, "facts": facts}
    missing = [f"{m}.{h}" for m, hs in HOOKS.items() for h in hs if not hasattr(mods[m], h)]
    if missing:
        raise SystemExit(f"bench: value_one's hooks are gone ({', '.join(missing)}): update backtest/bench.py first")


def values_child(heldout: bool, label: str) -> None:
    import logging
    logging.disable(logging.WARNING)
    check_hooks()
    market_members()
    guard()
    httpx.Client.send = lambda *a, **k: (_ for _ in ()).throw(Stop("network in a frozen run"))
    s = sample()
    if heldout:  # held out: a held-out company none of whose listings is in development (A+H lines split apart)
        s = s[(s["split"] == "held") & ~s["spot"] & np.array([held_company(m, c) for m, c in zip(s["market"], s["code"])])]
    else:
        s = s[(s["split"] == "dev") | s["spot"]]  # spot checks: both runs, never in the tables
    logged = facts_log().set_index(["market", "code"])
    rows = []
    for _, r in s.iterrows():
        t0 = time.monotonic()
        if not (FROZEN / "research" / r["market"] / r["code"] / "facts.json").exists():
            why = logged["reason"].get((r["market"], r["code"]), "not built")
            row = {"error": f"no fact sheet: {why}"[:300]}  # stays in the count, with its reason
        else:
            try:
                row = value_one(r["market"], r["code"])
            except Exception as e:
                row = {"error": f"{type(e).__name__}: {e}"[:300]}
        rows.append({"market": r["market"], "code": r["code"], "group": r["group"], "spot": r["spot"], "split": r["split"],
                     "weight": r["weight"], "seconds": round(time.monotonic() - t0, 1)} | row)
        print(r["market"], r["code"], row.get("type"), row.get("fair_value"), row.get("error", ""), flush=True)
    out = BENCH / ("heldout" if heldout else "") / f"values_{label}.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(out, index=False)


def values(heldout: bool = False, label: str = "before") -> None:
    """Run in a child process whose data root is FROZEN, so every module reads the frozen inputs."""
    import os
    cmd = [sys.executable, "-m", "backtest.bench", "values-child", "--label", label] + (["--heldout"] if heldout else [])
    subprocess.run(cmd, check=True, env=os.environ | {"STOCKREPORT_DATA": str(FROZEN)})
    if not heldout:
        v = pd.read_csv(BENCH / f"values_{label}.csv", dtype={"code": str})
        text = today_tables(v) + absolute_tables(v) + "\n\n### Spot checks (already in data/research; not in the tables)\n\n" + spot_table(v)
        (BENCH / f"values_{label}.md").write_text(text)
        print(text)

def terciles(x: pd.Series) -> pd.Series:
    return pd.qcut(x.rank(method="first"), 3, labels=["low", "mid", "high"]) if x.notna().sum() >= 3 else pd.Series(np.nan, x.index)


def spread_row(vp: pd.Series) -> dict:
    """Value over price: count, median, the middle half, and the shares under a third and over three times the price."""
    vp = vp.dropna()
    if vp.empty:
        return {"n": 0}
    return {"n": len(vp), "median": vp.median(), "p25": vp.quantile(0.25), "p75": vp.quantile(0.75),
            "under_1/3": (vp < 1 / 3).mean(), "over_3": (vp > 3).mean()}


def slope(x: pd.Series, y: pd.Series) -> tuple[float, int]:
    ok = x.notna() & y.notna() & np.isfinite(x) & np.isfinite(y)
    return (float(np.polyfit(x[ok], y[ok], 1)[0]) if ok.sum() >= 5 else np.nan), int(ok.sum())


def md(t: pd.DataFrame, digits: int = 2) -> str:
    """A markdown table (no tabulate dependency)."""
    if not len(t):
        return "(none)"
    cell = lambda x: f"{x:.{digits}f}" if isinstance(x, (float, np.floating)) and np.isfinite(x) else "" if \
        isinstance(x, (float, np.floating)) else str(x)
    t = t.reset_index() if t.index.name or isinstance(t.index, pd.MultiIndex) else t
    head = "| " + " | ".join(map(str, t.columns)) + " |\n|" + "---|" * len(t.columns)
    return head + "".join("\n| " + " | ".join(cell(x) for x in r) + " |" for r in t.itertuples(index=False))


def over_price(v: pd.DataFrame) -> list[str]:
    """Value over price by type, size, growth and margin, and each market's spread, slopes and total."""
    out = []
    for by in ("type", "size", "growth", "margin"):
        rows = []
        for m, g in v.groupby("market"):
            g = g.assign(size=terciles(g["mcap_usd"]), growth=terciles(g["growth"]), margin=terciles(g["margin"]))
            rows += [{"market": m, by: k} | spread_row(x["vp"]) for k, x in g.groupby(by, observed=True)]
        out += [f"\n### Value over price by {by}" + (" (thirds of the market's development sample)" if by != "type" else "")
                + "\n", md(pd.DataFrame(rows))]
    rows = []
    for m, g in v.groupby("market"):
        r = {"market": m} | spread_row(g["vp"])
        for name, x, scale in (("size", np.log10(g["mcap_usd"]), 1), ("growth", g["growth"], 0.1), ("margin", g["margin"], 0.1)):
            b, n = slope(x, g["log_vp"])
            r[f"slope_{name}"] = b * scale
        s = g[(g["group"] == "scored") & g["vp"].notna()]
        r["vw_total"] = (s["weight"] * s["mcap_usd"] * s["vp"]).sum() / (s["weight"] * s["mcap_usd"]).sum()
        r["vw_unweighted"] = (s["mcap_usd"] * s["vp"]).sum() / s["mcap_usd"].sum()
        rows.append(r)
    out += ["\n### Per market: spread, slopes of log value over price (per tenfold size, per 10 points of growth and of "
            "margin) and the value-weighted total against the price (with the sampling weights, and without)\n",
            md(pd.DataFrame(rows))]
    return out


def absolute_tables(v: pd.DataFrame) -> str:
    """The same tables for the absolute value (not set against the market's own), where a method reads a rate, and each
    group's own value over price, which the rating divides by (stage 39)."""
    if "market_ratio" not in v:
        return ""
    d = v[(v["split"] == "dev") & ~v["spot"].astype(bool)].assign(fair_value=lambda x: x["absolute"])
    d["vp"] = d["fair_value"] / d["price"]
    d["log_vp"] = np.log(d["vp"].where(d["vp"] > 0))
    groups = d.dropna(subset=["market_ratio"]).groupby(["price_in_market", "market_ratio"]).size().rename("companies").reset_index()
    return "\n\n## The absolute value (12 months ahead, not set against the market's own)\n" + "\n".join(over_price(d)) + \
        "\n\n### Each group's own value over price (the rating's divisor) and the development companies set against it\n\n" + md(groups)


def today_tables(v: pd.DataFrame) -> str:
    """Entry 36(b) on the development companies: closeness to the price is reported, not aimed at."""
    v = v[(v["split"] == "dev") & ~v["spot"].astype(bool)].copy()
    v["vp"] = v["fair_value"] / v["price"]
    v["log_vp"] = np.log(v["vp"].where(v["vp"] > 0))
    out = ["### What was valued (development companies)\n"]
    status = np.where(v.get("error", pd.Series(index=v.index)).notna(), "error",
                      np.where(v["vp"].notna(), "valued", "no value: " + v["rating"].fillna("?")))
    out.append(md(v.assign(status=status).groupby(["market", "group", "status"]).size().unstack(fill_value=0)))
    out += over_price(v)
    sens = ["rate_up", "rate_up_absolute", "rate_up_market", "eps_lo", "eps_hi", "margin_lo", "margin_hi", "line_jump"]
    rows = []
    for m, g in v.groupby("market"):
        for c in sens:
            x = g[c].dropna() if c in g else pd.Series(dtype=float)
            rows.append({"market": m, "change": c, "n": len(x), "median": x.median(), "p10": x.quantile(0.1),
                         "p90": x.quantile(0.9), "abs_median": x.abs().median()})
        if "type_19" in g:
            t = g.dropna(subset=["type_19"])
            rows.append({"market": m, "change": "share whose type flips (19% to 21%)", "n": len(t),
                         "median": (t["type_19"] != t["type_21"]).mean()})
    out += ["\n### Sensitivity of the value (share change): the 10-year yield +1 point (the value the rating uses, "
            "the absolute value, and the market's own value over price), EPS forecasts at the analysts' own low and high, the "
            "long-run margin at its source's quartiles, and revenue growth 21% against 19% (the type line)\n",
            md(pd.DataFrame(rows))]
    rows = []
    for m, g in v.groupby("market"):
        ratio = []
        for js in g["methods"].dropna():
            t = [x for x in json.loads(js).values() if x and x > 0]
            if len(t) >= 2:
                ratio.append(max(t) / min(t))
        ratio, rated = pd.Series(ratio, dtype=float), g[g["fair_value"].notna()]
        rows.append({"market": m, "with_2+_methods": len(ratio), "max/min_median": ratio.median(),
                     "max/min_p90": ratio.quantile(0.9), "over_2x": (ratio > 2).mean(),
                     "multiples_outside_range": rated["dispute"].notna().mean() if "dispute" in g and len(rated) else np.nan})
    out += ["\n### How far the methods disagree (each company's highest method value over its lowest; since stage 49 the "
            "share whose multiples, as one voice, land outside the intrinsic value's range against its market)\n", md(pd.DataFrame(rows))]
    return "\n".join(out)


def spot_table(v: pd.DataFrame) -> str:
    """The companies already in data/research: spot checks, never in the tables (rule 12)."""
    s = v[v["spot"].astype(bool)].assign(vp=lambda x: x["fair_value"] / x["price"])
    return md(s[["market", "code", "split", "type", "main", "rating", "price", "fair_value", "vp"]].sort_values(["market", "code"]))


# ---------------------------------------------------------------- (c) the past

def year_dates(market: str, snaps: dict) -> list[str]:
    first = {"us": "2018"}.get(market, "")  # the US scores start in 2018 (backtest/run.START)
    return [d for d in snaps if d[5:7] == MONTH and d[:4] >= first]


def months_after(d: str, n: int) -> str:
    """The month end n months after date d (YYYY-MM or YYYY-MM-DD), as YYYY-MM-DD."""
    return (pd.Period(d[:7], "M") + n).end_time.strftime("%Y-%m-%d")


def in_dev(market: str, code: str, d: str, horizon: int) -> bool:
    """A development row: its company isn't held out and its outcome window ends by OUTCOME_END."""
    return not held(market, code) and months_after(d, horizon) <= OUTCOME_END


def own_multiples(hist: pd.DataFrame, d: str, months: int = 60, least: int = 36) -> pd.DataFrame:
    """Each company's median and quartiles of its month-end P/E and P/B over the `months` before d, d included, from
    the snapshots as they were (positive multiples only; `least` months of them): nothing after d."""
    h = hist[(hist["date"] <= d) & (hist["date"] > months_after(d, -months))]
    out = {}
    for col in ("pe", "pb"):
        x = h[h[col] > 0].groupby("code")[col]
        q = x.quantile([0.25, 0.5, 0.75]).unstack()
        out |= {f"{col}_q25": q[0.25], f"{col}_med": q[0.5], f"{col}_q75": q[0.75], f"{col}_n": x.size()}
    t = pd.DataFrame(out)
    for col in ("pe", "pb"):
        t.loc[t[f"{col}_n"] < least, [f"{col}_q25", f"{col}_med", f"{col}_q75"]] = np.nan
    return t


class Outcomes:
    """Total returns over the months after a date, and whether a name traded then: US and HK month-end returns, CN daily
    levels at month ends (backtest/panel)."""

    def __init__(self, market: str):
        from backtest import panel
        self.market = market
        if market == "cn":
            self.px = panel.CNPrices()
        else:
            self.ret = panel.Monthly(market).ret

    def total(self, d: str, codes, n: int) -> pd.Series:
        codes = list(codes)
        if self.market == "cn":
            days = self.px.days
            t = int(np.searchsorted(days, d[:10], side="right")) - 1
            end = int(np.searchsorted(days, months_after(d, n), side="right")) - 1
            if end >= len(days) - 1 and days[-1] < months_after(d, n):
                return pd.Series(np.nan, codes)
            cols = [self.px.col.get(c) for c in codes]
            lv = np.array([self.px.level[end, i] / self.px.level[t, i] - 1 if i is not None else np.nan for i in cols])
            return pd.Series(lv, codes)
        months = [str(p) for p in pd.period_range(pd.Period(d[:7], "M") + 1, periods=n, freq="M")]
        if months[-1] not in self.ret.index:
            return pd.Series(np.nan, codes)
        r = self.ret.loc[months].reindex(columns=codes)
        return ((1 + r.fillna(0)).prod() - 1).where(r.notna().any())  # a name that stopped trading holds its cash


def group_of(market: str, snap: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
    """(the sector for outcomes, the peer group for multiples: the industry with 10 members, else the sector)."""
    if market == "us":
        sector, industry = snap["sector"], snap["industry"]
    elif market == "cn":
        sector, industry = snap["industry"].str[:4], snap["industry"]
    else:
        sector, industry = snap["industry_type"].str.split("-").str[0], snap["industry"]
    big = industry.map(industry.value_counts()) >= 10
    return sector, industry.where(big, sector)


def regression(market: str, snap: pd.DataFrame, codes, d: str) -> pd.Series:
    """Stage 40's regression at a past date as it ships (relative.gaps): value over price for `codes`, each from a fit
    without it, in every group (the app's limits are a separate test: `groups` in backtest/relative.py)."""
    from backtest import relative as measured
    from stockreport.research import relative
    s = measured.past_frame(market, snap, d)
    return pd.concat([np.exp(relative.gaps(g, fin, codes)) for fin in (False, True)
                      for g in [measured.of_form(s, fin)]]).reindex(snap.index)


def measures(market: str, snap: pd.DataFrame, own: pd.DataFrame, codes=None, d: str | None = None) -> pd.DataFrame:
    """Each method testable at a past date, as value over price (E/P, B/P and S/P are the measures themselves); the
    regression for `codes` only (none of them: left out)."""
    sector, peers = group_of(market, snap)
    s = snap.assign(sector=sector, peers=peers, sp=1 / snap["ps"].where(snap["ps"] > 0))
    fin = s["financial"].fillna(False).astype(bool)
    med = lambda col, keep: s[col].where(keep & (s[col] > 0)).groupby(s["peers"]).transform("median")
    out = pd.DataFrame({"sector": s["sector"], "financial": fin, "ep": s["ey"], "bp": s["by"], "sp": s["sp"].where(~fin)}, index=s.index)
    out["regression"] = regression(market, snap, codes, d) if codes is not None and len(codes) else np.nan
    out["pe_peers"] = s["ey"].where(s["ey"] > 0) * med("pe", s["pe"].notna())
    out["pb_peers"] = s["by"].where(s["by"] > 0) * med("pb", s["pb"].notna())
    out["ps_peers"] = s["sp"].where(~fin) * med("ps", ~fin)
    logs = np.log(out[["pe_peers", "pb_peers", "ps_peers"]].where(lambda x: x > 0))
    out["peers_combined"] = np.exp(logs.mean(axis=1, skipna=True))  # the sector multiples together (geometric mean)
    o = own.reindex(s.index)
    out["pe_own"] = s["ey"].where(s["ey"] > 0) * o["pe_med"]  # today's P/E against own history, on trailing EPS
    out["pb_own"] = s["by"].where(s["by"] > 0) * o["pb_med"]  # P/B against own history, on today's book
    for col, key in (("pe", "ey"), ("pb", "by")):  # the range: the own multiple's quartiles (rating's multiple scenarios)
        out[f"{col}_own_lo"], out[f"{col}_own_hi"] = s[key] * o[f"{col}_q25"], s[key] * o[f"{col}_q75"]
    return out


METHODS = ["ep", "bp", "sp", "regression", "pe_peers", "pb_peers", "ps_peers", "peers_combined", "pe_own", "pb_own"]


def panel_rows(market: str, heldout: bool = False) -> pd.DataFrame:
    """The yearly rows: measures as known at each date and the total returns 12 and 36 months later against the same
    sector's equal-weight average (all of that date's names with an outcome). Development rows only, unless heldout."""
    import pickle
    with open(DATA / "backtest" / f"snap_{market}.pkl", "rb") as fh:
        snaps = pickle.load(fh)
    hist = pd.concat([d["snap"][["pe", "pb"]].assign(date=months_after(m, 0) if market != "cn" else m)
                      for m, d in snaps.items()]).rename_axis("code").reset_index()
    oc, rows = Outcomes(market), []
    for d in year_dates(market, snaps):
        snap = snaps[d]["snap"]
        day = months_after(d, 0) if market != "cn" else d
        codes = list(snap.index) if heldout else [c for c in snap.index if in_dev(market, c, day, 12)]
        x = measures(market, snap, own_multiples(hist, day), codes, d)
        for h in (12, 36):
            r = oc.total(day, x.index, h)
            if r.isna().all():
                continue
            ex = r - r.groupby(x["sector"]).transform("mean")
            keep = np.array([in_dev(market, c, day, h) for c in x.index])
            if heldout:  # held out: a held-out company with no line in development, or a window ending after OUTCOME_END
                keep = np.array([not k and (held_company(market, c) or not held(market, c))
                                 for k, c in zip(keep, x.index)])
            rows.append(x[keep].assign(date=day, horizon=h, ret=r[keep], excess=ex[keep]).rename_axis("code").reset_index())
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()


def block_interval(stats: np.ndarray, block: int, reps: int = 2000, seed: int = SEED, q=(0.05, 0.95)) -> tuple[float, float]:
    """A moving-block bootstrap of the mean of per-date statistics: whole runs of `block` consecutive dates are
    resampled, so years that overlap or move together stay together. None (nan) with fewer than two blocks' dates."""
    stats = np.asarray([x for x in stats if np.isfinite(x)], float)
    n, b = len(stats), max(block, 1)
    if n < 2 * b:
        return (np.nan, np.nan)
    rng = np.random.default_rng(seed)
    starts = rng.integers(0, n - b + 1, size=(reps, -(-n // b)))
    idx = (starts[:, :, None] + np.arange(b)).reshape(reps, -1)[:, :n]
    means = stats[idx].mean(axis=1)
    return float(np.quantile(means, q[0])), float(np.quantile(means, q[1]))


def past_stats(p: pd.DataFrame) -> pd.DataFrame:
    """Per method and horizon: the rank correlation with the excess return, the cheapest third minus the dearest, the
    thirds' typical (median) and mean excess returns, the share of later prices inside the method's range, each the
    mean over dates with a block-resampled 90% interval."""
    out = []
    for h, method in ((h, m) for h in (12, 36) for m in METHODS):
        g0 = p[p["horizon"] == h].dropna(subset=[method, "excess"])
        per = []
        for d, g in g0.groupby("date"):
            if len(g) < 15:
                continue
            third = pd.qcut(g[method].rank(method="first"), 3, labels=[0, 1, 2])
            e = g["excess"]
            row = {"date": d, "n": len(g), "rank_corr": g[method].rank().corr(e.rank()),
                   "cheap_minus_dear": e[third == 2].mean() - e[third == 0].mean(),
                   "cheap_median": e[third == 2].median(), "dear_median": e[third == 0].median(),
                   "cheap_mean": e[third == 2].mean(), "dear_mean": e[third == 0].mean()}
            if h == 12 and method in ("pe_own", "pb_own"):
                later = 1 + g["ret"]  # the price a year on over today's (with dividends): inside the multiple's quartiles?
                lo, hi = g[f"{method}_lo"], g[f"{method}_hi"]
                ok = lo.notna() & hi.notna()
                row["in_range"] = ((later >= lo) & (later <= hi))[ok].mean() if ok.any() else np.nan
            per.append(row)
        if not per:
            continue
        t, block = pd.DataFrame(per), h // 12
        r = {"horizon": f"{h}m", "method": method, "dates": len(t), "names/date": t["n"].mean()}
        for c in ("rank_corr", "cheap_minus_dear", "cheap_median", "dear_median", "cheap_mean", "dear_mean", "in_range"):
            if c in t:
                r[c] = t[c].mean()
                if c in ("rank_corr", "cheap_minus_dear", "in_range"):
                    lo, hi = block_interval(t[c].to_numpy(), block)
                    r[f"{c}_90%"] = f"{lo:+.3f}..{hi:+.3f}" if np.isfinite(lo) else ""
        out.append(r)
    return pd.DataFrame(out)


def past(heldout: bool = False, label: str = "before") -> None:
    parts, text = [], []
    for m in ("cn", "us", "hk"):
        p = panel_rows(m, heldout)
        parts.append(p.assign(market=m))
        t = past_stats(p)
        text += [f"\n### {m.upper()}: {p['date'].nunique()} dates ({', '.join(sorted(p['date'].str[:4].unique()))}), "
                 f"{p['code'].nunique()} companies\n", md(t, 3)]
    folder = BENCH / ("heldout" if heldout else "")
    folder.mkdir(parents=True, exist_ok=True)
    pd.concat(parts, ignore_index=True).to_csv(folder / f"past_{label}.csv.gz", index=False)
    (folder / f"past_{label}.md").write_text("\n".join(text))
    if not heldout:
        print("\n".join(text))



def main(argv: list[str]) -> None:
    cmd, flag = argv[0], lambda name: name in argv
    opt = lambda name, default=None: argv[argv.index(name) + 1] if name in argv else default
    if cmd == "sample":
        s = sample(force=flag("--force"))
        print(s.groupby(["market", "group", "split"]).size().to_string())
    elif cmd == "facts":
        facts(int(opt("--max")) if opt("--max") else None, flag("--retry"), opt("--market"), opt("--part", "0/1"), flag("--others"))
    elif cmd == "inputs37":
        inputs37(opt("--market"), opt("--part", "0/1"))
    elif cmd == "inputs39":
        (inputs39_cn if opt("--market") == "cn" else inputs39)()
    elif cmd == "values":
        values(flag("--heldout"), opt("--label", "before"))
    elif cmd == "values-child":
        values_child(flag("--heldout"), opt("--label", "before"))
    elif cmd == "past":
        past(flag("--heldout"), opt("--label", "before"))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
