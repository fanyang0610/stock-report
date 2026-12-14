"""The lighter member's sheet stages 39-49c valued a market's members from, kept for the frozen test sets only (stage 49d):
the bench's and the fresh sets' frozen days hold the daily tables, not every member's own statements, so their markets
are still valued from these (bench.market_members puts member() in market.member's place). The live table is composed
from a report's own inputs (research/keep.py, market.member).
A member's fact sheet comes from the daily build's tables. A US member's fiscal years and balance sheet are its own
statements (us.parse_statements, frozen by stage 39). Where the tables lack a figure the sheet stands in for it:
  - invested capital in past years: today's share of total assets (equity + debt - cash) times each year's assets;
  - operating margins before today where the history table has no operating income (CN, HK, and a US filer that doesn't
    report one): a year's net profit is taken back to operating profit through the trailing year's own bridge, as a
    consensus year's is (value.consensus_ebit): grossed up at its effective tax rate, plus its operating profit less
    pretax profit as a share of revenue;
  - a US company's pretax profit: its profit before the marginal rate's tax, and its interest isn't known;
  - none for: long-term stakes valued apart, a source's own basis of its EPS, how the year's revenue falls by month,
    and an A+H issuer's other line."""

from datetime import date
from functools import lru_cache

import numpy as np
import pandas as pd

from stockreport import history
from stockreport.config import DATA
from stockreport.fetch import eastmoney, yahoo
from stockreport.research import damodaran, fade, sheet, value
from stockreport.research import market as markets
from stockreport.research.forecasts import convert
from stockreport.research.market import number

YEARS = 11
CN_REVENUE, STATEMENTS = (DATA / "fundamentals" / f"{n}.csv.gz" for n in ("cn_revenue", "us_statements"))


@lru_cache(maxsize=4)
def source(market: str, today: date) -> dict:
    return tables(market, today, sheet.snapshot(market, today))


def of_day(market: str, code: str, today: date) -> dict:
    """market.member's stand-in on a frozen day."""
    f = member(market, markets.rows(market, today)[code], source(market, today), today)
    if f is None:
        raise RuntimeError(f"{code}: no price, share count or revenue")
    return f


def frozen() -> None:
    """The members of a frozen day valued from this sheet: their own inputs aren't there, only the daily tables."""
    from stockreport.research import keep
    markets.member, keep.share = of_day, lambda *a: 1.0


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
    path = {"us": yahoo.US_TREND, "hk": yahoo.CONSENSUS, "cn": CN_REVENUE}[market]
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
    st = pd.read_csv(STATEMENTS, dtype={"code": str}) if market == "us" and STATEMENTS.exists() else pd.DataFrame(columns=["code"])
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


def member(market: str, r: dict, t: dict, today: date) -> dict | None:
    """A member's fact sheet from the daily tables, in its reporting currency, with the fields the valuation reads (the
    module's docstring has the stand-ins). None without a price, a share count or revenue."""
    quote, code = markets.QUOTE[market], r["code"]
    cur = next((c for c in (r.get("report_currency"), r.get("currency")) if isinstance(c, str)), quote)
    fx, dam, b = t["fx"], t["dam"].get(code) or {}, t["balance"].get(code) or {}
    rate = number(convert(fx, 1.0, quote, cur))
    if not rate or not number(r.get("price")) or not number(r.get("mcap")) or number(r.get("revenue_ttm")) is None:
        return None
    of = lambda key: None if number(r.get(key)) is None else number(r[key]) * rate  # the snapshot's amounts: quote currency
    held = lambda key: None if number(b.get(key)) is None else convert(fx, number(b[key]), b.get("currency"), cur)
    kind, shares = markets.form(market, dam, r), r["mcap"] / r["price"]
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
    if kind == "general" and facts.lender({"revenue": of("revenue_ttm"), "interest": interest}):  # a lender (stage 49c), as a fact sheet types it
        kind = markets.form(market, dam, r, True)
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
                      "dps_12m": dps, "dps_rate": dps, "own_history": {"pe": {}, "pb": {}}, "eps_growth_consensus": number(r.get("fwd_growth")),
                      "balance": balance | {"period": rows[-1]["period"] if st is not None else str(r.get("period")),
                                            "float_in_business": False}},
        "summary": {"rev_cagr_3y": pace(3), "rev_cagr_5y": pace(5), "fy_latest": rows[-1]["period"], "roe_latest": rows[-1].get("roe")},
        "latest": {"period": str(r.get("period")), "revenue": rev, "revenue_prior": rev / (1 + growth) if growth is not None and growth > -1 else None,
                   "gp": gross * rev if gross is not None else None, "notice": None},
        "history": rows, "peers": t["peers"].get(code) or {}, "progress": None, "checks": {"income": {}},
        "consensus": {"source": "Eastmoney 研报一致预期 (the snapshot's)" if market == "cn" else "snapshot", "eps": {y: e for y, e in eps.items() if e is not None}, "currency": quote,
                      "yahoo_years": ahead.get("years") or {}, "revenue_currency": ahead.get("currency")}}
