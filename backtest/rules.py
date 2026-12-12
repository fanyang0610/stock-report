"""Stage 39's measurements (PLAN.md "Rating" and "Forecast"; docs/BACKTEST.md section 38): how a member valued from the daily
tables (backtest/light.py) compares with its fact sheet, and what each cash-flow rule adds to a market's value at the
standard rate. Everything is read from the bench's frozen inputs, with the network blocked; no held-out company is
valued on its own.

  STOCKREPORT_DATA=data/backtest/bench/frozen uv run python -m backtest.rules sheets   # fact sheets against daily tables
  STOCKREPORT_DATA=data/backtest/bench/frozen uv run python -m backtest.rules effects  # each rule switched, by market
  STOCKREPORT_DATA=data/backtest/bench/frozen uv run python -m backtest.rules persist  # how long high returns last
  STOCKREPORT_DATA=data/backtest/bench/frozen uv run python -m backtest.rules rates    # what the rate's choices rest on
  STOCKREPORT_DATA=data/backtest/bench/frozen uv run python -m backtest.rules slopes [before40 after40]  # two runs' slopes (before39 and after39's)
"""

import logging
import sys
from datetime import date

import httpx
import numpy as np
import pandas as pd

from backtest import bench, light
from stockreport.config import CONFIG
from stockreport.research import comparables, damodaran, dcf, facts, fade, growth, market, rating, sheet, value
from stockreport.research.checks import FINANCIAL

TODAY = date.fromisoformat(bench.FREEZE)
MARKETS = ("us", "cn", "hk")


def offline() -> None:
    logging.disable(logging.WARNING)
    market.SAVED = None  # today's code on the frozen tables, never a saved result
    light.frozen()

    def refuse(*a, **k):
        raise bench.Stop("network in a frozen run")
    httpx.Client.send = refuse

    def frozen(m: str, c: str, *a, **k) -> dict:
        path = bench.FROZEN / "research" / m / facts.normal(m, c) / "facts.json"
        if not path.exists():
            raise RuntimeError(f"{m} {c}: not frozen")
        return bench.upgraded(path)
    facts.build = frozen


def ratio(f: dict, drop: bool = False) -> tuple[float | None, str, str | None]:
    """A fact sheet's main discounted method's value over the price, its type and the method. `drop`: without the
    revenue forecasts, as a member has none (a margin needs both, so its profit forecasts go unused too)."""
    if drop:
        f = f | {"consensus": f["consensus"] | {"yahoo_years": {}, "revenue": {}, "revenue_second": {}}}
    day = date.fromisoformat(f["built"][:10])
    got = market.value_member(f, day)
    return got["ratio"], got["type"], got["main"]


def development() -> list[tuple[str, str, float]]:
    s = bench.sample()
    s = s[(s["split"] == "dev") & ~s["spot"].astype(bool) & (s["group"] == "scored")]
    return [(r.market, r.code, r.weight) for r in s.itertuples()]


def compare_sheets() -> pd.DataFrame:
    rows = []
    for m in MARKETS:
        snap = sheet.snapshot(m, TODAY)
        src, by = light.tables(m, TODAY, snap), {r["code"]: r for r in snap.to_dict("records")}
        for mk, code, weight in development():
            path = bench.FROZEN / "research" / m / code / "facts.json"
            if mk != m or code not in by or not path.exists():
                continue
            f = bench.upgraded(path)
            row = {"market": m, "code": code, "weight": weight * by[code]["mcap"], "kind": f["kind"],
                   "has_revenue": bool(f["consensus"].get("yahoo_years") or f["consensus"].get("revenue"))}
            try:
                row["full"], row["type_full"], row["main_full"] = ratio(f)
                row["no_revenue"], _, _ = ratio(f, drop=True)
                f_light = light.member(m, by[code], src, TODAY)
                row["light"], row["type_light"], row["main_light"] = ratio(f_light) if f_light else (None, None, None)
            except Exception as e:
                row["error"] = f"{type(e).__name__}: {e}"[:120]
            rows.append(row)
    return pd.DataFrame(rows)


def summary(t: pd.DataFrame) -> pd.DataFrame:
    out = []
    for (m, fin), g in t.assign(financial=t["kind"].isin(FINANCIAL)).groupby(["market", "financial"]):
        for other in ("no_revenue", "light"):
            ok = g[(g["full"] > 0.05) & (g[other] > 0.05)]
            if len(ok) < 3:
                continue
            log = np.log(ok[other] / ok["full"])
            rng = np.random.default_rng(39)
            boot = [((w := ok.sample(len(ok), replace=True, random_state=rng.integers(1 << 31)))[other] * w["weight"]).sum() /
                    (w["full"] * w["weight"]).sum() for _ in range(1000)]
            out.append({"market": m, "form": "financial" if fin else "other", "against_full": other, "n": len(ok),
                        "median_ratio": float(np.exp(log.median())), "p10": float(np.exp(log.quantile(0.1))),
                        "p90": float(np.exp(log.quantile(0.9))), "weighted": float((ok[other] * ok["weight"]).sum() / (ok["full"] * ok["weight"]).sum()),
                        "weighted_90%": f"{np.quantile(boot, 0.05):.2f}-{np.quantile(boot, 0.95):.2f}",
                        "same_type": float((ok["type_full"] == ok["type_light"]).mean()) if other == "light" else np.nan})
    return pd.DataFrame(out)


LARGE = 100  # the largest members of each market that aren't financials and aren't held out
RD_LIVES = (3, 5, 10)  # years an R&D outlay lasts: a span to size the effect (no source read, no choice rests on one)


def switched(name: str):
    """(a patch of the module attribute it changes, that attribute's home) for one cash-flow rule, undone by effects()."""
    base = rating.setup

    def inputs(**change):
        def setup(f, today):
            k, *rest = base(f, today)
            return (k | {x: v(k) if callable(v) else v for x, v in change.items()}, *rest)
        return [(rating, "setup", setup)]
    return {
        "as it is": [],
        "no excess return on new capital after year 10": inputs(moat_case="off"),
        "excess return lasts 15 years after year 10 (its odds come true)": inputs(moat_case="on"),
        "margins never fade to their own median": [(fade, "kept", lambda f, gap, spell, years: [1.0] * years)],
        "no growth after year 10": inputs(g=0.0),
        "growth after year 10 at the government yield (until stage 39)": inputs(g=lambda k: k["yield"]),
        "stakes valued apart left out": inputs(nonop=0.0),
        "excess return on new capital never ends (where there is one)": [(dcf, "terminal", forever)],
        "one path instead of the mean over comparable companies'": [(comparables, "spread", lambda *a, **k: None)],
    }[name]


def forever(nopat: float, g: float, cost: float, ronic: list[float]) -> float:
    """dcf.terminal with the first excess year's return on new capital kept for ever: what an index model that holds
    today's payout and growth assumes of new capital. The same where there is no excess."""
    if not ronic or g <= 0 or cost - g < 0.005:
        return TERMINAL(nopat, g, cost, ronic)
    return nopat * (1 - g / ronic[0]) / (cost - g)


TERMINAL = dcf.terminal


SWITCHES = ["as it is", "no excess return on new capital after year 10",
            "excess return lasts 15 years after year 10 (its odds come true)", "margins never fade to their own median",
            "excess return on new capital never ends (where there is one)", "no growth after year 10",
            "growth after year 10 at the government yield (until stage 39)",
            "one path instead of the mean over comparable companies'", "stakes valued apart left out"]


def rd_stock(life: int, g: float) -> float:
    """The R&D still in use, as a multiple of the latest year's outlay: straight-line over `life` years, the outlay
    having grown at g a year."""
    return sum((1 - i / life) / (1 + g) ** i for i in range(life))


def index_value(yield_: float, payout: float, growth_: float, roe: float, rate: float, stable: float, forever: bool) -> float:
    """A market's value over its price as one firm, in the way an implied premium is solved (Damodaran's page: the trailing
    cash flows with adjusted payout; his spreadsheet wasn't read): earnings (`yield_` of the price) grow at `growth_` for
    5 years while the payout moves to what stable growth needs at today's ROE, then grow at `stable` for ever with
    that payout. `forever` False: new capital earns its cost after year 5, so that growth adds nothing."""
    end, pv, e = 1 - stable / roe, 0.0, yield_
    for t in range(1, 6):
        e *= 1 + growth_
        pv += e * (payout + (end - payout) * t / 5) / (1 + rate) ** t
    e *= 1 + stable
    return pv + (e * end / (rate - stable) if forever else e / rate) / (1 + rate) ** 5


def index_rows(m: str, members: list, snap: pd.DataFrame, paid_share: float, ours: float, rf: float, rate: float, stable: float) -> list[dict]:
    """index_value with the analysts' growth and with the DCFs' own (`ours`), new capital at today's return and at its
    cost. `paid_share`: dividends and buybacks over profit, from the statements."""
    by = snap.set_index("code")
    codes = [f["code"] for _, f in members if by.loc[f["code"], "ey"] > 0]
    x = by.loc[codes]
    cap, earn = x["mcap"].sum(), (x["mcap"] * x["ey"]).sum()
    book = (x["mcap"] * x["by"]).where(x["by"] > 0)
    ok = x["fwd_growth"].notna()
    analysts = float((x["fwd_growth"].clip(-0.2, 0.5) * x["mcap"] * x["ey"])[ok].sum() / (x["mcap"] * x["ey"])[ok].sum())
    roe = float((x["mcap"] * x["ey"])[book.notna()].sum() / book.sum())
    at = lambda g, f: index_value(earn / cap, paid_share, g, roe, rate, stable, f)
    return [{"market": m, "index model": n, "growth, 5 years": g, "value_over_price": at(g, f)} for n, g, f in (
        ("analysts' growth, then today's return on new capital for ever", analysts, True),
        ("our DCFs' growth, then today's return on new capital for ever", ours, True),
        ("analysts' growth, then new capital earns its cost", analysts, False),
        ("our DCFs' growth, then new capital earns its cost", ours, False))] + [
        {"market": m, "index model": f"inputs: earnings yield {earn / cap:.1%}, ROE {roe:.0%}, payout {paid_share:.0%}, rate {rate:.2%}, "
                                     f"riskless {rf:.2%}, stable growth {stable:.2%}"}]


def effects() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """(each rule's effect on the group's value over price; what the statements say of reinvestment, payouts and R&D in
    the same members; what an index model says where the statements give a payout). The members: each market's LARGE largest non-financials, and its financials, never held out."""
    from stockreport.fetch import rd
    shares_rd, rows, flows, index = rd.load(), [], [], []
    for m in MARKETS:
        snap = sheet.snapshot(m, TODAY)
        src = light.tables(m, TODAY, snap)
        group = {True: [], False: []}
        for r in snap.sort_values("mcap", ascending=False).to_dict("records"):
            if bench.held(m, r["code"]):
                continue
            f = light.member(m, r, src, TODAY)
            if f is not None and (f["kind"] in FINANCIAL or len(group[False]) < LARGE):
                group[f["kind"] in FINANCIAL].append((r["mcap"], f))
        for fin, members in group.items():
            base = None
            for name in SWITCHES:
                if fin and name.startswith(("margins", "stakes", "one path")):
                    continue  # a bank's model reads neither
                undo = []
                for mod, attr, new in switched(name):
                    undo.append((mod, attr, getattr(mod, attr)))
                    setattr(mod, attr, new)
                got = {}
                for cap, f in members:
                    try:
                        x = market.value_member(f, TODAY)["ratio"]
                    except Exception:
                        x = None
                    if x is not None:
                        got[f["code"]] = (cap, x)
                for mod, attr, old in undo:
                    setattr(mod, attr, old)
                if base is None:
                    base = got
                both = [c for c in got if c in base]
                cap = sum(base[c][0] for c in both)
                at = lambda t: sum(t[c][0] * t[c][1] for c in both) / cap
                rows.append({"market": m, "form": "financial" if fin else "other", "rule": name, "members": len(both),
                             "value_over_price": at(got), "effect": at(got) - at(base), "share_of_value": at(got) / at(base) - 1})
            if fin:
                continue
            sales = [0.0, 0.0]
            tot = dict.fromkeys(("nopat", "reinvest", "ni", "paid", "bought", "net_capex", "rd", "value"), 0.0)
            tot |= {f"rd_{n}": 0.0 for n in RD_LIVES}
            known = {"paid": 0.0, "capex": 0.0}
            for cap, f in members:
                k, kind, _, cons = rating.setup(f, TODAY)
                d = rating.methods(f, k, kind, cons, TODAY, only={"dcf", "dcf_normal"})
                d = d.get("dcf") or d.get("dcf_normal")
                if not d or not d["value"] > 0:
                    continue
                fx = f["valuation"]["fx_quote_to_report"]
                tot["value"] += d["value"] * k["shares"]
                sales = [sales[0] + (d["path"].get("revenue0") or f["valuation"]["ttm"]["revenue"]) / fx, sales[1] + d["years"]["revenue"][4] / fx]
                tot["nopat"] += sum(d["years"]["nopat"][:3]) / fx
                tot["reinvest"] += sum(d["years"]["reinvestment"][:3]) / fx
                st = src["statements"].get(f["code"])
                if st is not None:
                    last = st.iloc[-1]
                    if all(pd.notna(last[x]) for x in ("ni", "div_paid", "buyback")):
                        known["paid"] += last["ni"] / fx
                        tot["paid"] += abs(last["div_paid"]) / fx
                        tot["bought"] += abs(last["buyback"]) / fx
                    if pd.notna(last["capex"]) and pd.notna(last["da"]) and k["ebit"]:
                        known["capex"] += k["ebit"] * (1 - k["tax_marginal"]) / fx
                        tot["net_capex"] += (abs(last["capex"]) - last["da"]) / fx
                share = shares_rd.get((m, f["code"]))
                if share is not None and share == share and share > 0:  # what year 11 on charges twice: growth's R&D
                    g, cost = d["g"], k["stable_wacc"]
                    rev = d["years"]["revenue"][-1] * (1 + g)
                    for n in RD_LIVES:
                        tot[f"rd_{n}"] += g * rd_stock(n, g) * share * rev / cost / (1 + cost) ** dcf.YEARS / fx
            flows.append({"market": m, "members": len(members), "model reinvestment / NOPAT, years 1-3": tot["reinvest"] / tot["nopat"],
                          "reported (capex - depreciation) / NOPAT": tot["net_capex"] / known["capex"] if known["capex"] else np.nan,
                          "reported dividends / profit": tot["paid"] / known["paid"] if known["paid"] else np.nan,
                          "reported buybacks / profit": tot["bought"] / known["paid"] if known["paid"] else np.nan} |
                         {f"R&D growth charged twice, {n}-year life / value": tot[f"rd_{n}"] / tot["value"] for n in RD_LIVES})
            if known["paid"]:
                k = rating.setup(members[0][1], TODAY)[0]  # the largest member's rate is its market's
                index += index_rows(m, members, snap, (tot["paid"] + tot["bought"]) / known["paid"], (sales[1] / sales[0]) ** 0.2 - 1,
                                    k["rf"], k["market_return"], k["g"])
    return pd.DataFrame(rows), pd.DataFrame(flows), pd.DataFrame(index)


def return_panels(m: str) -> list[tuple[str, pd.DataFrame, pd.DataFrame | None]]:
    """(what it is, return on equity by company and year, which companies count each year: None all). The US: SEC's
    frames (dead filers kept), every filer and the largest each year by revenue (as many as the screening's
    candidates, fade.frames_margins' rule), and today's listings (fade.return_table, what fade.excess_keep reads)."""
    table = fade.return_table(m)
    if m != "us":
        return [("the history table", table, None)]
    t = pd.read_csv(fade.DATA / "history" / "us_frames.csv.gz", dtype={"cik": str}, usecols=["year", "cik", "ni", "equity", "revenue"])
    t = t.assign(code=t["cik"].str.removesuffix(".0"), year=t["year"].astype(str),
                 r=(t["ni"] / t["equity"].where(t["equity"] > 0)).clip(-2, 2))
    frames = fade.wide(t, "r")
    large = fade.wide(t, "revenue").reindex(index=frames.index, columns=frames.columns).rank(ascending=False) <= \
        CONFIG["universe"]["us_candidates"]
    return [("SEC frames, every filer", frames, None), ("SEC frames, the largest each year", frames, large),
            ("today's listings (by ticker, so with financials)", table, None)]


def fifths(t: pd.DataFrame, among: pd.DataFrame | None, start: str, h: int) -> tuple[float, int] | None:
    """Mauboussin and Callahan's (2023) measure: companies in fifths by one year's return; how much of the top fifth's
    mean less the bottom's is left h years on, and the number of companies."""
    now, later = t[start], t[str(int(start) + h)]
    ok = now.notna() & later.notna()
    if among is not None:
        ok &= among[start]
    if ok.sum() < 50:
        return None
    fifth = pd.qcut(now[ok].rank(method="first"), 5, labels=False)
    lead = lambda x: x[ok][fifth == 4].mean() - x[ok][fifth == 0].mean()
    return float(lead(later) / lead(now)), int(ok.sum())


def leaders(t: pd.DataFrame, among: pd.DataFrame | None, hurdle: float, h: int, lasted: bool, drift: bool) -> pd.Series:
    """The share of its return above the hurdle each leader keeps h years on (by company): 2 points or more over it in
    one year, or (lasted) over it in each of the last 5 with that median; net of the market's drift (fade.excess_kept's
    rule, with both)."""
    cols, out = list(t.columns), []
    for i in range(4, len(cols) - h):
        last = t[cols[i - 4:i + 1]]
        ok = last.notna().all(axis=1) & t[cols[i + h]].notna()
        if among is not None:
            ok &= among[cols[i]]
        now, later = (last[ok].median(axis=1) if lasted else last.loc[ok, cols[i]]), t.loc[ok, cols[i + h]]
        move = (later - now).median() if drift else 0.0
        sel = ((last[ok] > hurdle).all(axis=1) if lasted else now > hurdle) & (now - hurdle >= 0.02)
        out.append(((later[sel] - hurdle - move) / (now[sel] - hurdle)).rename(cols[i]).to_frame("kept").assign(start=cols[i]))
    return pd.concat(out)


def persistence(h: int = 5) -> pd.DataFrame:
    """How much of a lead is left h years on, without financials: as the study measures it, over its own window and every
    start year, then one thing changed at a time to the rule value.moat reads (fade.excess_keep, with financials).
    Today's US listings are keyed by ticker, so their financials stay in."""
    rows = []
    for m in MARKETS:
        hurdle = fade.hurdle(m)
        for what, table, among in return_panels(m):
            t = table[~table.index.isin(growth.financials(m))]
            keep = None if among is None else among.reindex(t.index)
            add = lambda name, kept, n, starts: rows.append({"market": m, "companies": what, "measure": name, f"kept_{h}y": kept,
                                                             "a_year": max(kept, 0.0) ** (1 / h), "n": n, "start_years": starts})
            if m == "us" and (x := fifths(t, keep, "2017", h)):
                add("one year's fifths, 2017 to 2022 (the study: 0.43, adjusted ROIC)", x[0], x[1], 1)
            every = [x for c in t.columns if str(int(c) + h) in t.columns and (x := fifths(t, keep, c, h))]
            if every:
                add("one year's fifths, every start year", float(np.mean([x[0] for x in every])), sum(x[1] for x in every), len(every))
            for name, lasted, drift in (("2 points over the hurdle in one year", False, False), ("over it in each of the last 5 years", True, False),
                                        ("the same, net of the market's drift: the rule", True, True)):
                d = leaders(t, keep, hurdle, h, lasted, drift)
                if len(d):
                    add(name, float(d["kept"].median()), d.index.nunique(), d["start"].nunique())
        rows.append({"market": m, "companies": "fade.excess_keep, with financials", "measure": "the rule as it runs",
                     f"kept_{h}y": fade.excess_keep(m) ** h, "a_year": fade.excess_keep(m)})
    return pd.DataFrame(rows)


def industries() -> tuple[pd.DataFrame, list[str]]:
    """Damodaran's tables (January 2026), operating industries of MIN_FIRMS companies or more: how the equity's beta goes
    with debt, and whether one equity beta for all or one business beta relevered for each industry's debt is closer to
    its own (mean absolute error). And the riskless rate and premium his cost of equity is made of (a line through every
    US industry's beta and cost of equity), and his most common industry cost of debt."""
    us, rows = damodaran.load("industries_US"), []
    slope, level = np.polyfit(us["beta"], us["cost_of_equity"], 1)
    miss = (level + slope * us["beta"] - us["cost_of_equity"]).abs().max()
    c, debt = damodaran.country("United States"), float(us["cost_of_debt"].round(6).mode()[0])
    notes = [f"US cost of equity = {level:.4%} + beta x {slope:.4%} in all {len(us)} industries (largest miss {miss:.0e}); his US premium is "
             f"{c['erp']:.2%} and the US default spread {c['default_spread']:.2%}, so the Treasury yield behind it is {level + c['default_spread']:.2%}",
             f"the most common US industry cost of debt, {debt:.4%} ({int((us['cost_of_debt'].round(6) == debt).sum())} of {len(us)}), is that "
             f"riskless rate + {c['default_spread']:.2%} + {debt - level - c['default_spread']:.2%}"]
    for region in ("US", "Global", "China"):
        t = damodaran.load(f"industries_{region}")
        t = t[~t["industry"].str.contains(damodaran.NOT_OPERATING) & (t["firms"] >= damodaran.MIN_FIRMS)].dropna(subset=["beta", "de", "unlevered_beta"])
        rank = lambda col: float(t[col].rank().corr(t["de"].rank()))
        one, levered = (t["beta"] - t["beta"].mean()).abs(), (t["beta"] - t["unlevered_beta"].mean() * (1 + 0.75 * t["de"])).abs()
        most = t["de"].rank(pct=True) > 2 / 3
        rows.append({"table": region, "industries": len(t), "beta and D/E (rank corr.)": rank("beta"), "unlevered beta and D/E": rank("unlevered_beta"),
                     "error, one equity beta": one.mean(), "error, one business beta": levered.mean(),
                     "most debt: one equity beta": one[most].mean(), "most debt: one business beta": levered[most].mean(),
                     "largest debt share": float(t["debt_weight"].max())})
    return pd.DataFrame(rows), notes


def debts() -> pd.DataFrame:
    """The development companies (scored) with a cost of capital: how many each rule on debt reaches, and the lowest cost
    of capital over the riskless rate without and with the limit on debt's weight."""
    rows = []
    for m, code, _ in development():
        path = bench.FROZEN / "research" / m / code / "facts.json"
        if not path.exists():
            continue
        f = bench.upgraded(path)
        if f["kind"] in FINANCIAL | {"reit"}:
            continue
        k = value.inputs(f)
        if k["wacc"] is None:
            continue
        w = k["debt_to_equity"] / (1 + k["debt_to_equity"])
        rows.append({"market": m, "over": w > k["debt_weight"] + 1e-12, "capped": k["cost_debt"] >= k["cost_equity"] - 1e-12,
                     "no_interest": k["debt"] > 0 and not f["valuation"]["ttm"].get("interest"),
                     "big": k["debt_to_equity"] > 0.1 and not f["valuation"]["ttm"].get("interest"),
                     "free": dcf.wacc(1 - w, w, k["cost_equity"], k["cost_debt"], k["tax_marginal"]) - k["rf"], "held": k["wacc"] - k["rf"]})
    t = pd.DataFrame(rows)
    return t.groupby("market").agg(companies=("over", "size"), debt_over_the_limit=("over", "sum"), debt_cost_capped=("capped", "sum"),
                                   debt_without_interest=("no_interest", "sum"), of_those_D_E_over_10=("big", "sum"),
                                   lowest_over_riskless_unlimited=("free", "min"), lowest_over_riskless=("held", "min")).reset_index()


def books() -> pd.DataFrame:
    """Financials' book growth over nominal GDP by size third: what growth.books rests on (the US: equity, SEC's frames,
    dead filers kept; CN and HK: total assets, today's companies). Held-out CN and HK companies are left out; the US's
    filers, known by SEC's number, are market facts."""
    h, rows = fade.DATA / "history", []
    for m in MARKETS:
        if m == "us":
            t = pd.read_csv(h / "us_frames.csv.gz", dtype={"cik": str}, usecols=["cik", "year", "equity"])
            t = t.assign(code=t["cik"].str.removesuffix(".0"), size=t["equity"])
        elif m == "cn":
            t = pd.read_csv(h / "cn_deduct.csv.gz", dtype={"code": str}, usecols=["code", "period", "assets"])
            t = t[t["period"].str.endswith("12-31")].assign(year=lambda d: d["period"].str[:4], size=lambda d: d["assets"])
        else:
            t = pd.read_csv(h / "hk_results.csv.gz", dtype={"code": str}, usecols=["code", "period", "date_type", "assets"])
            t = t[t["date_type"] == 1].assign(year=lambda d: d["period"].str[:4], size=lambda d: d["assets"])
        p = t.drop_duplicates(["code", "year"], keep="last").pivot(index="code", columns="year", values="size")
        p.columns = [int(c) for c in p.columns]
        p, gdp, parts = p[p.index.isin(growth.financials(m))], growth.economy(growth.AREA[m])["level"], []
        n = growth.BOOK_YEARS
        for y in p.columns:
            if y + n in p.columns and {y, y + n} <= set(gdp):
                ok = (p[y] > 0) & (p[y + n] > 0)
                over = (p.loc[ok, y + n] / p.loc[ok, y]) ** (1 / n) - (gdp[y + n] / gdp[y]) ** (1 / n)
                parts.append(pd.DataFrame({"over": over, "size": p.loc[ok, y].rank(pct=True), "start": y}))
        d = pd.concat(parts)
        d = d[d["over"].abs() < 1]
        if m != "us":
            d = d[[not bench.held(m, c) for c in d.index]]
        one = d.groupby(level=0).median()
        thirds = one["over"].groupby(pd.qcut(one["size"].rank(method="first"), 3, labels=["small", "mid", "large"]), observed=True).median()
        rows.append({"market": m, "companies": len(one), "start_years": f"{d['start'].min()}-{d['start'].max()}",
                     "q25": one["over"].quantile(0.25), "median": one["over"].median(), "q75": one["over"].quantile(0.75),
                     **{f"median, {k} third": v for k, v in thirds.items()}})
    return pd.DataFrame(rows)


def largest() -> pd.DataFrame:
    """The US history's growth over 5 years by size, in today's money and nominal terms (a failure counts as 0): what
    the largest companies' growth rests on (growth.group, stage 38)."""
    w, rows = growth.windows("us"), []
    size, grown = np.exp(w["size"]), np.where(w["failed"], 0.0, np.prod(1 + w["growth"][:, :5], axis=1))
    for low, high in ((1, 5), (5, 20), (20, 50), (50, 100), (100, 1e4)):
        ok = (size >= low * 1e9) & (size < high * 1e9)
        rows.append({"revenue, $bn": f"{low}-{high:.0f}" if high < 1e4 else f"{low}+", "companies": len(np.unique(w["code"][ok])), "windows": int(ok.sum()),
                     "total revenue, a year": (size[ok] * grown[ok]).sum() ** 0.2 / size[ok].sum() ** 0.2 - 1,
                     "median company, a year": float(np.median(grown[ok])) ** 0.2 - 1})
    return pd.DataFrame(rows)


def by_size() -> pd.DataFrame:
    """Each market's non-financials (HK: mainland) by size: the groups' value over price, every member in the totals."""
    rows = []
    for m, home in (("us", None), ("cn", None), ("hk", True)):
        t = market.values(m, TODAY)
        t = t[~t["financial"].astype(bool) & t["ratio"].notna() & (t["china"].astype(bool) if home else True)]
        t = t.sort_values("mcap", ascending=False)
        for a, b in ((0, 10), (10, 50), (50, 200), (200, len(t))):
            g = t.iloc[a:b]
            rows.append({"market": m, "by market value": f"{a + 1}-{min(b, len(t))}", "share of value": g["mcap"].sum() / t["mcap"].sum(),
                         "value_over_price": (g["ratio"] * g["mcap"]).sum() / g["mcap"].sum(), "median": g["ratio"].median()})
    return pd.DataFrame(rows)


def noise(label: str = "before39") -> pd.DataFrame:
    """How far a market's value over price is known from the bench's sample alone: the value-weighted total of the
    development companies (their sampling weights) and its 90% range over resamples of the companies."""
    v, rows, rng = pd.read_csv(bench.BENCH / f"values_{label}.csv", dtype={"code": str}), [], np.random.default_rng(bench.SEED + 3)
    v = v[(v["split"] == "dev") & ~v["spot"].astype(bool) & (v["group"] == "scored") & v["fair_value"].notna()]
    fin = v["type"].isin(FINANCIAL)
    for m in MARKETS:
        for name, keep in (("other", ~fin), ("financial", fin)):
            g = v[(v["market"] == m) & keep]
            w, x = (g["weight"] * g["mcap_usd"]).to_numpy(), (g["fair_value"] / g["price"]).to_numpy()
            got = [(w[i] * x[i]).sum() / w[i].sum() for i in rng.integers(0, len(g), (2000, len(g)))]
            rows.append({"market": m, "form": name, "companies": len(g), "total": (w * x).sum() / w.sum(),
                         "low": float(np.quantile(got, 0.05)), "high": float(np.quantile(got, 0.95))})
    return pd.DataFrame(rows)


def slopes(labels: tuple[str, str] = ("before39", "after39"), floor: float = 0.1) -> pd.DataFrame:
    """The bench's slopes of log value over price (per tenfold size, per 10 points of growth and of margin) on the
    development companies, before and after: all of them, and those worth over `floor` of the price both times (a log
    of a value near 0 can set a slope alone), with the rank correlations."""
    tables = [pd.read_csv(bench.BENCH / f"values_{x}.csv", dtype={"code": str}) for x in labels]
    m = tables[0].merge(tables[1], on=["market", "code"], suffixes=("_0", "_1"), validate="one_to_one")
    m = m[(m["split_0"] == "dev") & ~m["spot_0"].astype(bool)]
    for i in (0, 1):
        m[f"vp{i}"] = m[f"fair_value_{i}"] / m[f"price_{i}"]
    rows = []
    for market_, g in m.groupby("market"):
        for name, x, scale in (("size", np.log10(g["mcap_usd_1"]), 1.0), ("growth", g["growth_1"], 0.1), ("margin", g["margin_1"], 0.1)):
            for which, keep in (("all", (g["vp0"] > 0) & (g["vp1"] > 0)), (f"over {floor} both times", (g["vp0"] > floor) & (g["vp1"] > floor))):
                ok = keep & x.notna() & np.isfinite(x)
                row = {"market": market_, "slope on": name, "companies": which, "n": int(ok.sum())}
                for i, when in enumerate(("before", "after")):
                    y = np.log(g.loc[ok, f"vp{i}"])
                    row[when] = float(np.polyfit(x[ok], y, 1)[0]) * scale
                    row[f"rank corr. {when}"] = float(x[ok].rank().corr(y.rank()))
                rows.append(row)
    return pd.DataFrame(rows)


def main(argv: list[str]) -> None:
    if not argv or argv[0] not in ("sheets", "effects", "persist", "rates", "slopes"):
        raise SystemExit(__doc__)
    offline()
    if argv[0] == "sheets":
        t = compare_sheets()
        t.to_csv(bench.BENCH / "stage39_sheets.csv", index=False)
        text = [f"{len(t)} development companies with a fact sheet and a snapshot row; errors: "
                f"{t['error'].value_counts().to_dict() if 'error' in t else 'none'}\n", bench.md(summary(t))]
        (bench.BENCH / "stage39_sheets.md").write_text("\n".join(text))
        print("\n".join(text))
    elif argv[0] == "rates":
        table, notes = industries()
        parts = [("Damodaran's industries", table), ("The development companies' debt", debts()), ("Financials' books over GDP", books()),
                 ("US revenue growth over 5 years by size", largest()), ("Value over price by size (every member)", by_size()),
                 ("A sample's total (before39)", noise())]
        text = "\n".join(f"- {x}" for x in notes) + "".join(f"\n\n{title}\n\n{bench.md(t, 3)}" for title, t in parts)
        (bench.BENCH / "stage39_rates.md").write_text(text)
        print(text)
    elif argv[0] == "slopes":
        labels = tuple(argv[1:3]) if len(argv) > 2 else ("before39", "after39")
        t = slopes(labels)
        (bench.BENCH / f"stage{labels[1][-2:]}_slopes.md").write_text(bench.md(t))
        print(bench.md(t))
    elif argv[0] == "persist":
        t = persistence()
        t.to_csv(bench.BENCH / "stage39_persist.csv", index=False)
        (bench.BENCH / "stage39_persist.md").write_text(bench.md(t))
        print(bench.md(t))
    else:
        rules, flows, index = effects()
        rules.to_csv(bench.BENCH / "stage39_effects.csv", index=False)
        text = [bench.md(rules, 3), "\n", bench.md(flows.set_index("market").T.reset_index(names="measure"), 3), "\n",
                bench.md(index, 3)]
        (bench.BENCH / "stage39_effects.md").write_text("\n".join(text))
        print("\n".join(text))


if __name__ == "__main__":
    main(sys.argv[1:])
