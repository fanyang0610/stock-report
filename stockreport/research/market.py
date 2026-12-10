"""What a market is worth under a company's own rules (stage 39; PLAN.md "Rating"): every member of the day's snapshot is
valued by the code that values a researched company (rating.setup, rating.methods, rating.appraise), and the market's
centre is the value-weighted median of its members' value over price (stage 49: half the index's value sits in members
valued below it; the ratio of sums, also kept, is pulled up by the few valued far above their price). There is no
second, simpler set of rules, and the discount rate is never solved from prices. The intrinsic value stays absolute
(stage 47); the rating reads it against this centre (stage 49, combine.py).
- A member's fact sheet (member) comes from the daily build's tables, so valuing a market takes no request. A US member's
  fiscal years and balance sheet are its own statements as a research report reads them (us.parse_statements, kept by
  the weekly SEC step: sec.STATEMENTS), through the report's own function (sheet.history). The others, and a US filer
  without those, have the trailing figures, Yahoo's debt, cash and minorities, and up to ten fiscal years. All have the
  analysts' profit forecasts (and revenue ones, where the build has them). Where the tables lack a figure the sheet
  stands in for it:
  - invested capital in past years: today's share of total assets (equity + debt - cash) times each year's assets;
  - operating margins before today where the history table has no operating income (CN, HK, and a US filer that doesn't
    report one): a year's net profit is taken back to operating profit through the trailing year's own bridge, as a
    consensus year's is (value.consensus_ebit): grossed up at its effective tax rate, plus its operating profit less
    pretax profit as a share of revenue;
  - a US company's pretax profit: its profit before the marginal rate's tax, and its interest isn't known;
  - none for: long-term stakes valued apart (their income is out of EBIT), a source's own basis of its EPS, how the
    year's revenue falls by month, and an A+H issuer's other line.
  How far these move the total is measured on the bench's fact sheets (backtest/rules.py; BACKTEST.md section 38).
- A sample of fact sheets can't stand in for the members: on the bench's, the 90% range of the value-weighted ratio is
  0.69-0.97 for the US's non-financials, 0.96-2.75 for HK's and 0.88-5.33 for CN's.
- A stock is set against its group (worth): the members valued in its form (banks, insurers and brokers on book; the
  rest) and, in Hong Kong, of its home (China-based or not). A member without a value (a REIT without a dividend, no
  profit figures, before revenue) is left out of both sums, and `covered` says what share of the group's market value
  is left."""

import logging
from datetime import date
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

from stockreport import history
from stockreport.config import DATA, ROOT
from stockreport.fetch import eastmoney, sec, yahoo
from stockreport.research import combine, damodaran, fade, sheet, value
from stockreport.research.checks import FINANCIAL
from stockreport.research.forecasts import convert

log = logging.getLogger(__name__)
QUOTE = {"us": "USD", "cn": "CNY", "hk": "HKD"}
SAVED: str | None = str(DATA / "research" / "members_{}.csv.gz")  # each market's values on its latest snapshot (None: no file)
YEARS = 11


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


def income_lines(market: str, snap: pd.DataFrame) -> pd.DataFrame:
    """CN and HK members' trailing pretax profit and interest in the quote currency, from the statements behind their
    operating profit (op_ttm) and scaled as it is (Eastmoney's HK amounts are in CNY). None for a member whose operating
    profit is another source's."""
    from stockreport import universe
    rows = universe.load_results("ebit") if market == "cn" else \
        pd.read_csv(eastmoney.HK_EBIT, dtype={"code": str, "period": str, "start": str, "date_type": str})
    if "start" in rows:
        rows = rows.sort_values("start").drop_duplicates(["code", "period"], keep="last")
    rows = rows.assign(ebit=sheet.ebit(market, rows), interest=rows["interest"].fillna(0.0))
    t = universe.ttm(rows, ["ebit", "pretax", "interest"]).reindex(snap["code"])
    scale = snap.set_index("code")["op_ttm"] / t["ebit_ttm"].where(t["ebit_ttm"] != 0)
    return pd.DataFrame({"pretax": t["pretax_ttm"] * scale, "interest": t["interest_ttm"] * scale})


def revenue_forecasts(market: str) -> dict:
    """Each member's revenue forecasts, by code: their currency and {fiscal year: {"revenue"}}, from what the weekly
    requests bring (the US and HK: Yahoo's estimate trend; CN: Eastmoney's panel). None from a table fetched before
    they were kept (stage 39)."""
    path = {"us": yahoo.US_TREND, "hk": yahoo.CONSENSUS, "cn": eastmoney.CN_REVENUE}[market]
    t = pd.read_csv(path, dtype={"code": str}).drop_duplicates("code", keep="last") if path.exists() else pd.DataFrame()
    if not {"rev_e1", "rev_year"} <= set(t.columns):
        return {}
    out = {}
    for r in t[t["rev_year"].notna()].to_dict("records"):
        years = {str(int(r["rev_year"]) + i): {"revenue": v} for i in range(3) if (v := number(r.get(f"rev_e{i + 1}"))) and v > 0}
        out[r["code"]] = {"years": years, "currency": r["rev_currency"] if isinstance(r.get("rev_currency"), str) else None}
    return out


def tables(market: str, today: date, snap: pd.DataFrame) -> dict:
    """What member() reads beside the snapshot's row, by code."""
    y = pd.read_csv(yahoo.gaps_path(market), dtype={"code": str}).drop_duplicates("code", keep="last").set_index("code")
    past = history.YEARS[market]().sort_values(["code", "year"])
    if market == "us":
        a = history.us_annual(today)
        past = past.merge(a[["code", "year", "op_income", "capex", "div"]], on=["code", "year"], how="left")
    past = past[past["code"].isin(snap["code"])]
    crowd = snap["industry"].map(snap["industry"].value_counts()) >= 3  # sheet.peers: the industry, else the sector
    st = pd.read_csv(sec.STATEMENTS, dtype={"code": str}) if market == "us" and sec.STATEMENTS.exists() else pd.DataFrame(columns=["code"])
    st = st[st["code"].isin(snap["code"])]
    return {"statements": {c: g.sort_values("period").tail(YEARS).reset_index(drop=True) for c, g in st.groupby("code")},
            "peers": {c: {"by": "industry" if n else "sector", "group": i if n else x}
                      for c, n, i, x in zip(snap["code"], crowd, snap["industry"], snap["sector"])},
            "balance": y.to_dict("index"), "roe": fade.return_table(market).to_dict("index"), "fx": yahoo.load_fx(),
            "past": {c: g.tail(YEARS).to_dict("records") for c, g in past.groupby("code")},
            "lines": income_lines(market, snap).to_dict("index") if market != "us" else {},
            "revenue": revenue_forecasts(market),
            "dam": {c: damodaran.industry_of(market, c) or (damodaran.industry_abroad(n, None) if market == "us" and
                                                              isinstance(n, str) else {})
                    for c, n in zip(snap["code"], snap["name"] if "name" in snap else [None] * len(snap))}}  # ADRs: stage 49b


def number(x) -> float | None:
    return float(x) if x is not None and x == x and np.isfinite(float(x)) else None


def member(market: str, r: dict, t: dict, today: date) -> dict | None:
    """A member's fact sheet from the daily tables, in its reporting currency, with the fields the valuation reads (the
    module's docstring has the stand-ins). None without a price, a share count or revenue."""
    quote, code = QUOTE[market], r["code"]
    cur = next((c for c in (r.get("report_currency"), r.get("currency")) if isinstance(c, str)), quote)
    fx, dam, b = t["fx"], t["dam"].get(code) or {}, t["balance"].get(code) or {}
    rate = number(convert(fx, 1.0, quote, cur))
    if not rate or not number(r.get("price")) or not number(r.get("mcap")) or number(r.get("revenue_ttm")) is None:
        return None
    of = lambda key: None if number(r.get(key)) is None else number(r[key]) * rate  # the snapshot's amounts: quote currency
    held = lambda key: None if number(b.get(key)) is None else convert(fx, number(b[key]), b.get("currency"), cur)
    kind, shares = form(market, dam, r), r["mcap"] / r["price"]
    country = dam.get("country") or (r.get("country") if market == "us" else None)
    tax = value.MARGINAL_TAX.get(country or value.COUNTRY[market], 0.25)
    ebit, ni, line = of("ebit"), of("np_ttm"), t["lines"].get(code) or {}
    pretax, interest = (None if number(line.get(x)) is None else number(line[x]) * rate for x in ("pretax", "interest"))
    st = t["statements"].get(code)
    st = st if st is not None and kind == "general" and (st["currency"] == cur).all() and pd.notna(st["revenue"].iloc[-1]) else None
    if st is not None:
        pretax, interest = (number(st[x].iloc[-1]) for x in ("ttm_pretax", "ttm_interest"))
    if market == "us" and pretax is None and ni is not None:
        pretax = ni / (1 - tax) if ni > 0 else ni
    from stockreport.research import facts
    if kind == "general" and facts.lender(of("revenue_ttm"), interest):  # a lender (stage 49c), as a fact sheet types it
        kind = form(market, dam, r, True)
        st = st if kind == "general" else None
    ttm = {"revenue": of("revenue_ttm"), "ni": ni, "pretax": pretax, "interest": interest}
    if ebit is not None:  # the lines sheet.ebit adds up, so that it gives this EBIT back
        ttm |= {"op_income": ebit} if market == "us" else {"op_income": ebit - (interest or 0.0)} if market == "cn" else \
            {"pretax": pretax if pretax is not None else ebit - (interest or 0.0),
             "invest_income": (pretax if pretax is not None else ebit - (interest or 0.0)) + (interest or 0.0) - ebit}
    taken = min(max(1 - ni / pretax, 0.0), 0.5) if pretax and pretax > 0 and ni is not None else tax  # as value.inputs
    bridge = (ebit - pretax) / ttm["revenue"] if None not in (ebit, pretax) and ttm["revenue"] > 0 else 0.0
    operating = lambda net: (net / (1 - taken) if net > 0 else net) + bridge  # a net margin back to an operating one
    debt, cash = held("debt") or 0.0, held("cash") or 0.0
    share = None  # invested capital's share of total assets, on Yahoo's one balance sheet
    if all(number(b.get(x)) is not None for x in ("equity", "assets")) and b["assets"] > 0:
        share = (b["equity"] + (number(b.get("debt")) or 0.0) - (number(b.get("cash")) or 0.0)) / b["assets"]
    end = str(r.get("fy_period") or "")[:10] if market == "hk" else None
    rows = []
    for x in t["past"].get(code) or []:
        rev, profit, assets = number(x.get("rev")), number(x.get("core")), number(x.get("assets"))
        margin = number(x["op_income"]) / rev if market == "us" and rev and number(x.get("op_income")) is not None else None
        if margin is None and rev and profit is not None:
            margin = operating(profit / rev)
        capital = assets * share if assets and share and share > 0 else None
        fcf, paid = (number(x.get(c)) for c in ("fcf", "div")) if market == "us" else (None, None)
        rows.append({"period": f"{int(x['year'])}{end[4:] if end else '-12-31'}", "revenue": rev, "ni": number(x.get("ni")),
                     "ebit_margin": margin, "net_margin": profit / rev if rev and profit is not None else None,
                     "roe": number((t["roe"].get(code) or {}).get(str(int(x["year"])))),
                     "roic": margin * rev * (1 - tax) / capital if margin is not None and capital else None,
                     "equity": capital, "debt": 0.0, "cash": 0.0, "fcf": fcf,
                     "div_paid": paid, "dps": abs(paid) if paid is not None else None,  # the year's dividends as one
                     "shares": 1.0 if paid is not None else None})  # share's: value.payout_5y multiplies the two
    if market == "us" and rows:  # the fiscal year end, from the snapshot's next one
        rows = [x | {"period": x["period"][:4] + str(r.get("e1_year"))[4:7] + "-28"} if isinstance(r.get("e1_year"), str) else x
                for x in rows]
    balance = {"debt": debt, "cash": cash, "minority": held("minority"), "pref": held("pref"), "nonop": 0.0}
    if st is not None:  # as facts.build: the latest fiscal year's balance sheet, and dividends as declared
        rows = sheet.history(st, {}, kind, market)
        rows = [x | {"dps": abs(x["div_paid"]) / x["shares"] if x.get("div_paid") is not None and x.get("shares") else None} for x in rows]
        balance = {x: number(st[x].iloc[-1]) for x in balance}
    rows = [{c: None if isinstance(v, float) and not np.isfinite(v) else v for c, v in x.items()} for x in rows]  # a year
    if not rows:  # without revenue has no margin
        return None
    revs = [x.get("revenue") for x in rows]
    pace = lambda n: (revs[-1] / revs[-1 - n]) ** (1 / n) - 1 if len(revs) > n and (revs[-1] or 0) > 0 and (revs[-1 - n] or 0) > 0 else None
    growth, rev = number(r.get("rev_growth")), ttm["revenue"]
    first = str(r.get("e1_year") or "")[:4].split(".")[0]
    eps = {str(int(first) + i): number(r.get(f"eps_e{i + 1}")) for i in range(3)} if first.isdigit() else {}
    ahead = t["revenue"].get(code) or {}
    gross = number(r.get("gross_margin"))
    dps = number(r.get("dps_ttm")) or 0.0
    return {
        "code": code, "market": market, "name": r.get("name"), "kind": kind, "damodaran": dam,
        "home": country if market == "us" else None, "built": today.isoformat(), "other_listings": [], "listings": [],
        "valuation": {"price": r["price"], "quote_currency": quote, "report_currency": cur, "fx_quote_to_report": rate,
                      "shares": shares, "market_cap": r["mcap"], "market_cap_report": r["mcap"] * rate, "ttm": ttm,
                      "book_common": of("mcap") * r["by"] if number(r.get("by")) else None, "pb": number(r.get("pb")),
                      "dps_12m": dps, "own_history": {"pe": {}, "pb": {}}, "eps_growth_consensus": number(r.get("fwd_growth")),
                      "balance": balance | {"period": rows[-1]["period"] if st is not None else str(r.get("period")),
                                            "float_in_business": False}},
        "summary": {"rev_cagr_3y": pace(3), "rev_cagr_5y": pace(5), "fy_latest": rows[-1]["period"], "roe_latest": rows[-1].get("roe")},
        "latest": {"period": str(r.get("period")), "revenue": rev, "revenue_prior": rev / (1 + growth) if growth is not None and growth > -1 else None,
                   "gp": gross * rev if gross is not None else None, "notice": None},
        "history": rows, "peers": t["peers"].get(code) or {}, "progress": None, "checks": {"income": {}},
        "consensus": {"source": "Eastmoney 研报一致预期 (the snapshot's)" if market == "cn" else "snapshot", "eps": {y: e for y, e in eps.items() if e is not None}, "currency": quote,
                      "yahoo_years": ahead.get("years") or {}, "revenue_currency": ahead.get("currency")}}


def value_member(f: dict, today: date, full: bool = True) -> dict:
    """One member by a company's rules (rating.appraise and judge.base, the code a research report runs): its type, its
    main method, its intrinsic value over the price, its graded moat (value.moat: the share of years beaten, the median's
    edge over the stable cost, the years read) and, in full, its range's ends, its 12-month base case over the price
    and the market's required return the base case is checked against (stage 49 (f): what stage 51's lists read). None
    where no discounted method gives a value."""
    from stockreport.research import judge, rating
    k, kind, _, cons = rating.setup(f, today)
    found = rating.methods(f, k, kind, cons, today, only=rating.ABSOLUTE)
    main = next((m for m in judge.main_order(f, kind)[0] if m in rating.ABSOLUTE and m in found), None)
    price = f["valuation"]["price"]
    moat = (found[main].get("moat") or {}) if main else {}  # the main method's graded moat: stage 51's moat case
    out = {"type": kind, "main": main, "ratio": found[main]["value"] / price if main else None,
           "track": moat.get("track"), "edge": moat.get("edge"), "moat_years": moat.get("n")}
    if full and main:
        a = rating.appraise(f, k, kind, cons, today, found, main)
        b = judge.base(kind, price, f["valuation"], cons, value.next_dividend(f, k, cons))
        out |= {"bear": a["bear"] / price, "bull": a["bull"] / price, "target": None if b["target"] is None else b["target"] / price,
                "dividend": b["dividend_yield"], "required": k["market_return"]}  # the year's check (rating.build)
    return out


def rules_changed() -> float:
    """When the rules on disk last changed: this package's modules and config.toml (the growth ahead)."""
    return max(p.stat().st_mtime for p in [ROOT / "config.toml", *Path(__file__).parent.glob("*.py")])


@lru_cache(maxsize=6)
def values(market: str, today: date) -> pd.DataFrame:
    """Every member of the latest snapshot: its market value, form, home, type, main method, value over price, its range's
    ends and 12-month base case over price (value_member: every member, a tenth more time than the value alone,
    measured 2026-12-07: about 3.3 minutes for the three markets). Read
    from the saved table when it is of that snapshot, that premium and these rules (a stock and its market are valued at
    one rate and by one set of rules, on the day the code changes too), else valued (a minute or two a market) and saved."""
    snap = sheet.snapshot(market, today)
    if snap.empty:
        return pd.DataFrame()
    day, path, at = snap["snap_date"].iloc[0], SAVED.format(market) if SAVED else None, damodaran.mature()["date"]
    if path:
        try:
            t = pd.read_csv(path, dtype={"code": str, "premium": str})
            if len(t) and (t["snapshot"].iloc[0], t["premium"].iloc[0]) == (day, at) and Path(path).stat().st_mtime > rules_changed():
                return t
        except FileNotFoundError:
            pass
    source, home, rows, failed = tables(market, today, snap), china(snap, market), [], 0
    for (_, r), cn in zip(snap.iterrows(), home):
        r = r.to_dict()
        row = {"code": r["code"], "name": r.get("name"), "mcap": number(r.get("mcap")), "financial": False, "china": bool(cn),
               "industry": (source["dam"].get(r["code"]) or {}).get("industry"),  # Damodaran's: the year's group (49c)
               "type": None, "main": None, "ratio": None, "bear": None, "bull": None, "target": None, "dividend": None,
               "required": None, "track": None, "edge": None, "moat_years": None,
               "near": None, "snapshot": day, "premium": at}
        try:
            if f := member(market, r, source, today):
                row["financial"] = f["kind"] in FINANCIAL
                row["near"] = combine.loss_share(market, f["valuation"]["ttm"].get("ni"), f["valuation"]["ttm"].get("revenue"), f["kind"])
                row |= value_member(f, today)
        except Exception as e:  # a member whose figures don't fit a method is left out, as a stock of the lists is
            failed += 1
            log.debug("%s %s: %s: %s", market, r["code"], type(e).__name__, e)
        rows.append(row)
    if failed:
        log.warning("%s: %d of %d members couldn't be valued", market, failed, len(rows))
    t = pd.DataFrame(rows)
    rank = t.groupby("financial")["mcap"].rank(ascending=False, method="first")  # by market value in its form
    t["group"] = [combine.group(r, n) for r, n in zip(rank, t["near"])]
    if path and t["ratio"].notna().any():  # never save a day on which every member failed (a missing table)
        t.to_csv(path, index=False)
    return t


def year(ok: pd.DataFrame) -> float | None:
    """The group's year (stage 49b (c)): the value-weighted median of its members' 12-month base case return, the dividend
    in (target / price - 1 + the dividend yield). The base case is the consensus's growth at today's multiple, and the
    consensus is optimistic (CN: FY2026 forecasts of February-April cut by a median 8.7% by December; the US: Easton and
    Sommers 2007), more so for companies few analysts follow; a stock's year read against its group's cancels the
    share they have in common. None with fewer than ten base cases."""
    if "target" not in ok:
        return None
    y = ok[ok["target"].notna()]
    if len(y) < damodaran.MIN_FIRMS:
        return None
    r = (y["target"] - 1 + y["dividend"].fillna(0.0)).rename("r")
    by = pd.concat([r, y["mcap"]], axis=1).sort_values("r")
    return float(by["r"][by["mcap"].cumsum() >= by["mcap"].sum() / 2].iloc[0])


def industry_year(market: str, today: date, industry: str | None) -> float | None:
    """The year of a stock's industry (stage 49c): its Damodaran industry's members in its market, by year() (at least
    ten base cases). The base case is the consensus's growth at today's multiple: what an industry's companies share,
    their outlook and their analysts' optimism, cancels within it, where the DCF group set a utility's +15% against
    megacaps' growth. None without the industry or ten base cases (rating.build then reads the group's)."""
    t = values(market, today)
    if not industry or t.empty or "industry" not in t:
        return None
    return year(t[(t["industry"] == industry) & t["mcap"].notna()])


def worth(market: str, today: date, financial: bool | None = None, home: bool | None = None, group: str | None = None,
          main: str | None = None) -> dict | None:
    """The value over price of a stock's group: its members' values over their market values. A group with fewer than
    ten members with a value (Damodaran's floor for an average) takes its home's across forms, then the market's: in
    Hong Kong where a company is based moves the ratio more than how it is valued (2026-11-30: 1.97 for mainland
    non-financials, 0.89 for the others; until stage 39 a thin group took its form's, which set HSBC against mainland
    banks). Stage 49: `main`, the members valued by the same main method (each method has its own gap to prices: US
    members' DCF 0.38 of their price, the dividend model 0.72), and `group`, its error group (combine.group); thin, the
    method's across groups, then the form's group, then the form's. None without a snapshot or a value."""
    t = values(market, today)
    if t.empty:
        return None
    tries = [(financial, home, group, main), (financial, home, None, main)] if main is not None else []
    tries += [(financial, home, group, None), (financial, home, None, None)]
    tries += [(None, home, None, None)] if None not in (financial, home) else []
    for fin, hm, grp, mn in [*dict.fromkeys(tries), (None, None, None, None)]:
        keep = pd.Series(True, index=t.index)
        for col, want in (("financial", fin), ("china", hm)):
            if want is not None:
                keep &= t[col].astype(bool) == want
        for col, want in (("group", grp), ("main", mn)):
            if want is not None:
                keep &= t[col] == want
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
            "centre": float(by["ratio"][half].iloc[0]), "year": year(ok), "members": len(g), "valued": len(ok),
            "covered": float(ok["mcap"].sum() / g["mcap"].sum()), "financial": fin, "china": hm, "group": grp, "main": mn,
            "snapshot": g["snapshot"].iloc[0]}
