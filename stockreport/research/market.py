"""What a market is worth under a company's own rules (stage 39; PLAN.md "Rating"): every member of the day's snapshot is
valued by the code that values a researched company (rating.setup, rating.methods, rating.appraise), and the market's
centre is the value-weighted median of its members' value over price (stage 49: half the index's value sits in members
valued below it; the ratio of sums, also kept, is pulled up by the few valued far above their price). There is no
second, simpler set of rules, and the discount rate is never solved from prices. The intrinsic value stays absolute
(stage 47); the rating reads it against this centre (stage 49, combine.py).
- A member's fact sheet is a research report's own (member: facts.build), composed from the same tables, which the daily
  build keeps for every member (keep.py), at the snapshot's price: one appraisal, so the lists and a report rate one
  company one way (stage 49d; until then a lighter sheet from the daily tables typed and rated many differently). It is
  rated by the report's own function too (rated: judge.verdict). Valuing a market takes no request.
- A sample of fact sheets can't stand in for the members: on the bench's, the 90% range of the value-weighted ratio is
  0.69-0.97 for the US's non-financials, 0.96-2.75 for HK's and 0.88-5.33 for CN's.
- A stock is set against its group (worth): the members valued in its form (banks, insurers and brokers on book; the
  rest), by its main method and, in Hong Kong, of its home (China-based or not). A member without a value (a REIT without a dividend, no
  profit figures, before revenue) is left out of both sums, and `covered` says what share of the group's market value
  is left."""

import logging
from datetime import date
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from stockreport.config import CONFIG, DATA, ROOT
from stockreport.fetch import write, yahoo
from stockreport.research import combine, damodaran, folder, keep, kept, load, sheet, value
from stockreport.research.forecasts import convert

log = logging.getLogger(__name__)
QUOTE = {"us": "USD", "cn": "CNY", "hk": "HKD"}
SAVED: str | None = str(DATA / "research" / "members_{}.csv.gz")  # each market's values on its latest snapshot (None: no file)


def china(snap: pd.DataFrame, market: str) -> pd.Series:
    """China-based members (value.group_of's test on each): Damodaran's country (his company list) is China, or
    they report in CNY: red chips such as CNOOC, CITIC and China Resources Land are incorporated in Hong Kong, where
    he lists them, but their business and cash flows are the mainland's."""
    co = damodaran.load("companies").query("market == @market").drop_duplicates("code").set_index("code")["country"]
    ccy = snap["report_currency"] if "report_currency" in snap else snap["currency"] if "currency" in snap else None
    cny = ccy.eq("CNY") if ccy is not None else pd.Series(market == "cn", index=snap.index)
    return snap["code"].map(co).eq("China") | cny


def form(market: str, dam: dict, row: dict, lends: bool = False) -> str:
    """The member's kind by the fact sheet's rule (facts.kind_of): `dam` its Damodaran industry and sector, `row` its
    snapshot row (the market's own class: facts.official; whether it reports an operating income, taken as reported
    where the row doesn't say, as in the past snapshots)."""
    from stockreport.research import facts
    lines = [row[k] for k in ("ebit", "op_ttm") if k in row]
    return facts.kind_of(market, dam.get("industry") or "", dam.get("sector"), facts.official(market, row), None,
                         not lines or any(number(x) is not None for x in lines), lends)


def number(x) -> float | None:
    return float(x) if x is not None and x == x and np.isfinite(float(x)) else None


@lru_cache(maxsize=2)
def rows(market: str, today: date) -> dict[str, dict]:
    """The latest snapshot's rows by code."""
    snap = sheet.snapshot(market, today)
    return {r["code"]: r for r in snap.to_dict("records")}


@lru_cache(maxsize=16)
def member(market: str, code: str, today: date) -> dict:
    """A member's fact sheet (facts.build), composed from the tables the daily build keeps for it (keep.refresh) at the
    latest snapshot's price: no request. An A+H issuer's line outside the snapshot too, for its history."""
    from stockreport.research import facts
    with kept():
        return facts.build(market, code, today, rows(market, today).get(code))


def value_member(f: dict, today: date) -> dict:
    """One member as a research report reads it before its market (rating.read, the same code): its type, its main method,
    its intrinsic value over the price, its range's ends, its 12-month base case over the price, the dividend, the
    market's required return, the checks that act (`widen`, `block`), a report announced late, and the revenue of its
    next 12 months in its quote currency (relative.ahead), and its main method's graded moat (value.moat: the share of years
    beaten, the median's edge over the stable cost, the years read; stage 51's moat case)."""
    from stockreport.research import judge, rating
    with kept():  # an A+H issuer's other line is read from its kept tables too
        x = rating.read(f, today, only=rating.ABSOLUTE)
    v, main, dividend = x["f"]["valuation"], x["main"], x["dividend"]
    price, ntm = v["price"], x["cons"].get("ntm_revenue")
    out = {"type": x["kind"], "main": main, "ratio": None, "status": x["status"], "near": x["near"],
           "ntm_revenue": ntm / v["fx_quote_to_report"] if ntm else None}
    if main:
        a, b, acts = x["appraisal"], x["base"], x["acts"]
        moat = x["found"][main].get("moat") or {}
        out |= {"ratio": a["value"] / price, "bear": a["bear"] / price, "bull": a["bull"] / price,
                "target": None if b["target"] is None else b["target"] / price, "dividend": dividend / price,
                "widen": ",".join(w["check"] for w in acts["widen"]) or None,
                "block": ",".join(w["check"] for w in acts["block"]) or None,
                "track": moat.get("track"), "edge": moat.get("edge"), "moat_years": moat.get("n")}
    filings = folder(f["market"], f["code"]) / "filings.json"
    if f["market"] == "us" and filings.exists():  # kept for the US only (facts.inputs)
        out["late"] = bool(judge.late(f, load(filings), today))
    return out


def rules_changed() -> float:
    """When the rules on disk last changed: this package's modules and config.toml (the growth ahead)."""
    return max(p.stat().st_mtime for p in [ROOT / "config.toml", *Path(__file__).parent.glob("*.py")])


LEAST_KEPT = 0.9  # the members whose inputs are kept, at least, for a market to be valued
COLUMNS = ["code", "name", "mcap", "financial", "china", "type", "main", "ratio", "bear", "bull", "target", "dividend",
           "near", "snapshot", "premium", "priced", "home", "status", "widen", "block", "late", "ntm_revenue",
           "track", "edge", "moat_years"]


@lru_cache(maxsize=6)
def values(market: str, today: date, anew: bool = False) -> pd.DataFrame:
    """Every member of the latest snapshot as a research report reads it (value_member), and its rating (rated). Read from
    the saved table when it is of that snapshot, that premium and these rules (a stock and its market are valued at one
    rate and by one set of rules, on the day the code changes too), else valued and saved. Until the inputs of
    LEAST_KEPT of the members are kept (the first days of a new installation: keep.refresh), the last saved table
    stands, or none does: the centres of a few members aren't the market's. `anew`: valued whatever is saved (the
    inputs were just refreshed: keep.work)."""
    snap = sheet.snapshot(market, today)
    if snap.empty:
        return pd.DataFrame()
    day, path, at, t = snap["snap_date"].iloc[0], SAVED.format(market) if SAVED else None, damodaran.mature()["date"], None
    if path and Path(path).exists():
        t = pd.read_csv(path, dtype={"code": str, "premium": str})
        if (t["snapshot"].iloc[0], t["premium"].iloc[0]) == (day, at) and Path(path).stat().st_mtime > rules_changed() and not anew:
            return t
    have = keep.share(market, snap["code"])
    if have < LEAST_KEPT:
        log.warning("%s: the inputs of %.0f%% of the members are kept: %s", market, 100 * have,
                    "no members' values yet" if t is None else f"the last members' values stand ({t['snapshot'].iloc[0]})")
        return pd.DataFrame() if t is None else t
    out, failed, placed = [], 0, {}
    for r in snap.to_dict("records"):
        row = dict.fromkeys(COLUMNS) | {"code": r["code"], "name": r.get("name"), "mcap": number(r.get("mcap")),
                                        "financial": False, "china": False, "snapshot": day, "premium": at}
        try:
            f = member(market, r["code"], today)
            financial, home = value.group_of(f)
            row |= {"financial": financial, "china": value.china_based(f), "home": home, "priced": value.priced_in(f)} \
                | value_member(f, today)
            if row["priced"] != market:  # an ADR of a Chinese company: its size group is Hong Kong's (place)
                placed[r["code"]] = place(f, today, row["near"])
        except Exception as e:  # a member whose figures don't fit a method is left out, as a stock of the lists is
            failed += 1
            log.debug("%s %s: %s: %s", market, r["code"], type(e).__name__, e)
        out.append(row)
    if failed:
        log.warning("%s: %d of %d members couldn't be valued", market, failed, len(out))
    t = pd.DataFrame(out)
    rank = t.groupby("financial")["mcap"].rank(ascending=False, method="first")  # by market value in its form
    t["group"] = [combine.group(r, n) for r, n in zip(rank, t["near"])]  # its size, or near a loss: how well values like
    t["place"] = [placed.get(c, g) for c, g in zip(t["code"], t["group"])]  # its own are known (combine.failed)
    t = rated(market, today, t)
    if path and t["ratio"].notna().any():  # never save a day on which every member failed (a missing table)
        write(t, Path(path))  # whole or not at all: a research report may be reading it
    return t


def rated(market: str, today: date, t: pd.DataFrame) -> pd.DataFrame:
    """The table with each member's rating by a research report's own rule (judge.verdict; stage 51: a rank by its
    estimate within the market) and what it rests on: its group's centre, its value against the centre over the
    price (gap), the level, the estimate and its two parts, its place among the members (rank_pct) and the
    rating (stage 49d: the lists and the reports read one appraisal). The market's cut-offs come from every rated
    member's gap and estimate first (cuts_of)."""
    from stockreport.research import judge
    out, centres, pct = [], {}, score_place(market, today)
    records = t.astype(object).where(t.notna(), None).to_dict("records")
    for r in records:
        row = dict.fromkeys(("centre", "gap", "level", "rating", "estimate", "e_score", "e_gap", "rank_pct"))
        out.append(row)
        if r["type"] is None or r["main"] and r["ratio"] is None:  # its figures don't fit a method (values)
            continue
        key = (r["priced"], r["financial"], r["home"], r["main"])
        if key not in centres:
            centres[key] = (worth(r["priced"], today, *key[1:], t=t if r["priced"] == market else None) or {}) if r["main"] else {}
        w = centres[key]
        if r["status"] or not w.get("centre"):
            row["rating"] = r["status"] or "不评级"
            continue
        row |= {"centre": w["centre"], "gap": r["ratio"] / w["centre"]}
    gaps = np.sort([x["gap"] for x in out if x["gap"] is not None])
    estimates = [judge.estimate(market, pct.get(r["code"]), judge.share_below(x["gap"], gaps))["total"]
                 for r, x in zip(records, out) if x["gap"] is not None]
    cuts = cuts_of(estimates, gaps)
    for r, row in zip(records, out):
        if row["gap"] is None:
            continue
        widen = (len(r["widen"].split(",")) if r["widen"] else 0) + combine.failed(r["priced"], r["main"], r["place"])
        v = judge.verdict(market, pct.get(r["code"]), 1.0, r["ratio"], r["bear"], r["bull"], row["centre"], widen,
                          {"target": r["target"]}, r["dividend"], cuts)
        row |= {"level": v["uncertainty"]["level"], "rating": v["rating"], "estimate": v["estimate"]["total"],
                "e_score": v["estimate"]["parts"]["score"], "e_gap": v["estimate"]["parts"]["gap"], "rank_pct": v["place"]}
    return t.assign(**pd.DataFrame(out, index=t.index, dtype=object).to_dict("series"))


def cuts_of(estimates, gaps) -> dict:
    """A market's cut-offs from its rated members (config [rating]): 买入 at or above the top `buy_share`'s lowest
    estimate, 卖出 at or below the bottom `sell_share`'s highest; the sorted estimates and gaps, for a company's place."""
    cfg, e = CONFIG["rating"], np.sort(np.asarray(estimates, float))
    if not len(e):
        return {"buy": np.inf, "sell": -np.inf, "estimates": e, "gaps": np.sort(np.asarray(gaps, float))}
    return {"buy": float(np.quantile(e, 1 - cfg["buy_share"])), "sell": float(np.quantile(e, cfg["sell_share"])),
            "estimates": e, "gaps": np.sort(np.asarray(gaps, float))}


def cuts(market: str, today: date) -> dict | None:
    """The market's cut-offs from its members' table (values); None without a rated one."""
    t = values(market, today)
    if not len(t) or "estimate" not in t or t["estimate"].isna().all():
        return None
    return cuts_of(t["estimate"].dropna().astype(float), t["gap"].dropna().astype(float))


@lru_cache(maxsize=4)
def score_place(market: str, today: date) -> dict[str, float]:
    """Each scored company's percentile of the score among its market's latest snapshot (the score's own ranking,
    score.py): what the estimate's score part reads."""
    snap = sheet.snapshot(market, today)
    if snap.empty or "score" not in snap:
        return {}
    return dict(zip(snap["code"], snap["score"].rank(pct=True)))


def place(f: dict, today: date, near: float) -> str | None:
    """A stock's error group (combine.group) as the table gives its members': its place by market value in its form, a
    member's own or, for an issuer whose line here is another (an ADR's Hong Kong line), that line's; else where its
    market value would stand."""
    from stockreport.research import relative
    market = value.priced_in(f)
    t = values(market, today)
    if t.empty:
        return combine.group(None, near)
    form = t[t["financial"].astype(bool) == value.group_of(f)[0]]
    own = form[form["code"].isin(relative.lines(f, market))]
    v = f["valuation"]
    mcap = own["mcap"].max() if len(own) else convert(yahoo.load_fx(), v["market_cap"], v["quote_currency"], QUOTE[market])
    return combine.group(1 + int((form["mcap"] > mcap).sum()), near)


def worth(market: str, today: date, financial: bool | None = None, home: bool | None = None, main: str | None = None,
          t: pd.DataFrame | None = None) -> dict | None:
    """The value over price of a stock's group: its members' values over their market values, by form (financials
    apart), home (Hong Kong: mainland or not) and, since stage 49, main method (`main`: each method has its own gap to
    prices: US members' DCF 0.38 of their price, the dividend model 0.72). A group with fewer than ten members with a
    value (Damodaran's floor for an average) takes its form's, then its home's across forms, then the market's: in
    Hong Kong where a company is based moves the ratio more than how it is valued (2026-11-30: 1.97 for mainland
    non-financials, 0.89 for the others; until stage 39 a thin group took its form's, which set HSBC against mainland
    banks). Stage 51 took the size and near-loss groups out of it: the method already says what kind of value it is, the
    gap's weight was measured on the form's centre (backtest/rank.py), and a company earning 1-3% on its sales (SAIC,
    Cigna, the builders) counted as near a loss and was read against loss-makers worth a quarter of their price, which
    put the thinnest margins at the top of every market. `t`: the members' table while it is being made (rated). None
    without a snapshot or a value."""
    t = values(market, today) if t is None else t
    if t.empty:
        return None
    tries = [(financial, home, main)] if main is not None else []
    tries += [(financial, home, None)] + ([(None, home, None)] if None not in (financial, home) else [])
    for fin, hm, mn in [*dict.fromkeys(tries), (None, None, None)]:
        keep = pd.Series(True, index=t.index)
        for col, want in (("financial", fin), ("china", hm)):
            if want is not None:
                keep &= t[col].astype(bool) == want
        if mn is not None:
            keep &= t["main"] == mn
        g = t[keep]
        ok = g[g["ratio"].notna() & g["mcap"].notna()]
        if len(ok) >= damodaran.MIN_FIRMS:
            break
    total = float((ok["ratio"] * ok["mcap"]).sum())
    if not total > 0:
        return None
    by = ok.sort_values("ratio")
    half = by["mcap"].cumsum() >= by["mcap"].sum() / 2
    return {"ratio": total / float(ok["mcap"].sum()), "median": float(ok["ratio"].median()),
            "centre": float(by["ratio"][half].iloc[0]), "members": len(g), "valued": len(ok),
            "covered": float(ok["mcap"].sum() / g["mcap"].sum()), "financial": fin, "china": hm, "main": mn,
            "snapshot": g["snapshot"].iloc[0]}
