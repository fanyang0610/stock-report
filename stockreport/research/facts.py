"""The fact sheet (`research CODE --facts`): every figure the report's words may cite, computed by code under a key and
saved as data/research/<market>/<code>/facts.json. From the gathered tables (gather.py): Damodaran's industry, the
issuer's other listings, the history, valuation, accounting checks, the skills' tests, peers, the screening's view and the
two-source check."""

import logging
import math
import re
from datetime import date

import pandas as pd

from stockreport.fetch import sec, yahoo
from stockreport.research import (NoAnnual, accounts, checks, clean, damodaran, folder, fresh, gather, kinds, listings, save,
                                  sheet, sources, stamp, timing)
from stockreport.valuation import company

log = logging.getLogger(__name__)
QUOTE = {"cn": "CNY", "hk": "HKD", "us": "USD"}
ROLE = r"董事|总经理|總經理|总裁|總裁|行政總裁|主席|董事会秘书|財務總監|财务总监|首席"
MANAGEMENT = (rf"(辞职|辞任|辭任|辭職|聘任|委任|选举|選舉|变更|變更|更換|更换).{{0,12}}({ROLE})|({ROLE}).{{0,8}}(辞职|辞任|辭任|辭職|"
              r"变更|變更)|Director or officer change")
AUDITOR = r"(变更|更换|改聘|更換|辞任|辭任|辞职).{0,8}(会计师事务所|會計師事務所|核數師|审计机构)|(核數師|会计师事务所).{0,4}(变更|更換|辭任)|Auditor change"


def market_of(code: str) -> str:
    return "cn" if re.fullmatch(r"\d{6}", code) else "hk" if re.fullmatch(r"\d{1,5}", code) else "us"


def normal(market: str, code: str) -> str:
    return code.zfill(5) if market == "hk" else code.upper()


def yahoo_progress(last: dict, year_end: str, year_revenue) -> dict | None:
    """What a 20-F filer has reported of its current fiscal year, from Yahoo's quarters after its last year end (every
    one of them there, about 91 days apart, else None)."""
    q = [(date.fromisoformat(d), v) for d, v in last.get("quarters") or [] if d > year_end and v]
    start, end = date.fromisoformat(year_end), date.fromisoformat(last["period"])
    m = round((end - start).days / 91.25) * 3
    q = [(d, v) for d, v in q if (d - start).days > 20]
    if not 0 < m < 12 or len(q) != m // 3 or abs((q[-1][0] - end).days) > 20:
        return None
    prior = [v for d, v in last["quarters"] if any(abs((x - date.fromisoformat(d)).days - 365) <= 20 for x, _ in q)]
    return {"period": last["period"], "months": m, "revenue": sum(v for _, v in q), "ni": None, "step": q[-1][1],
            "step_months": 3, "prior": sum(prior) if len(prior) == len(q) else None, "year": year_revenue}


def progress(market: str, g: dict, st: pd.DataFrame) -> dict | None:
    """The reported part of the current fiscal year (US: its quarters since the last annual report)."""
    if market != "us":
        return accounts.progress(st)
    last, a = g["latest"], st[st["months"] == 12]
    if last.get("quarters") and len(a):
        return yahoo_progress(last, a["period"].iloc[-1], checks.val(a.iloc[-1], "revenue"))
    return last.get("progress")


def results_day(last: dict, filings_: list[dict] | None, released: dict | None, notices: dict | None = None) -> str | None:
    """The day of the latest results: those released after the statements (timing.release), else the statements' own
    notice; HK's carry none: their A line's for the same period (inputs: both exchanges get one issuer's results the
    same evening), else the first results filing after the period's end."""
    if released:
        return released["date"]
    if isinstance(last.get("notice"), str) and last["notice"]:
        return last["notice"]
    if (notices or {}).get(last["period"]):
        return notices[last["period"]]
    days_ = sorted(x["date"] for x in filings_ or [] if x.get("kind") == "earnings" and x["date"] > last["period"]
                   and not timing.NOT_RESULTS.search(x.get("title") or ""))
    return days_[0] if days_ else None


def units(price: float, shares: float, quote: dict, listed: float | None, row: dict | None = None) -> float:
    """Ordinary shares per unit a US line trades in: 1, unless the filing's count is more than 20% off the line's own
    (its market value over its price): an ADR (TSMC's is 5 shares, Alibaba's 8) or a share class (BRK.B). The line's
    count is the screening's for a stock in the latest snapshot (`row`), which the daily build checked against SEC's
    counts (crosscheck.us_shares), so a report and the members' table read one count; else Tencent's market value,
    else Nasdaq's screener's, over today's price. Per-share figures then match the price and the consensus (per ADR)."""
    if row and all(pd.notna(row.get(k)) and row[k] > 0 for k in ("mcap", "price")):
        line = row["mcap"] / row["price"]
    else:
        line = ((quote or {}).get("mcap") or listed or 0) / price if price else 0
    if not (line and shares):
        return 1.0
    r = shares / line
    return r if abs(r - 1) > 0.2 else 1.0


def second_in_usd(a: pd.DataFrame, second: pd.DataFrame, label: str, fx: pd.Series) -> bool:
    """Yahoo's statements and estimates in US dollars under another currency's label: every figure the cross-check
    compares in the latest year both report is ours over the label's rate to the dollar, within 15% (each year's
    statements are translated at that year's rates, not today's). 中芯国际's A line: Yahoo's figures are its HK line's
    USD, labelled CNY (ours 6.3-7.4 times them at 6.67 to the dollar), so the cross-check left its 2025 out and its
    revenue estimates read 84% below its trailing revenue."""
    if label == "USD" or second is None or not len(second) or label not in fx:
        return False
    s = second.assign(day=pd.to_datetime(second["period"]))
    for i in range(len(a) - 1, -1, -1):
        near = s[(s["day"] - pd.Timestamp(a.iloc[i]["period"])).abs() <= pd.Timedelta(days=10)]
        if len(near):
            ours, other = a.iloc[i], near.iloc[-1]
            ratios = [ours[k] / other[k] for k in sheet.CHECK if k in other and pd.notna(ours.get(k)) and pd.notna(other[k])
                      and ours[k] > 0 and other[k] > 0]
            r = float(fx[label] / fx["USD"])
            return len(ratios) >= 3 and all(r / 1.15 <= x <= r * 1.15 for x in ratios)
    return False


def us_classes(code: str) -> list[str]:
    """The issuer's other US lines: the tickers SEC files under the same CIK (BRK.A beside BRK.B)."""
    ciks = sec.load_ciks() if sec.CIKS.exists() else pd.Series(dtype=float)
    return [c for c, k in ciks.items() if k == ciks.get(code) and c != code] if code in ciks else []


def consensus(market: str, g: dict, last_fy: int) -> dict:
    """EPS by fiscal year from the market's consensus source, Yahoo's beside it, and the street's targets and ratings."""
    street, c = g["street"], g["consensus"] or {}
    yahoo_eps = sources.eps_years(street.get("estimates") or {})
    stood = c.get("stood_in")  # Nasdaq is silent (us.standing): its forecasts or none, never Yahoo's on another basis
    eps = {y: v for y, v in (c.get("eps") or ({} if stood else yahoo_eps)).items() if int(y) > last_fy and v is not None}
    eastmoney = c.get("source", "").startswith("Eastmoney")  # CN, and an A+H issuer's H line (its A line's)
    main = c if c and market != "hk" and not stood else street  # HK: Yahoo's targets and ratings are its own line's (an A line's
    # target is on the A price); CN and US: Eastmoney's and Nasdaq's, Yahoo beside them
    out = {"source": c.get("source", "Yahoo"), "eps": eps, "currency": "CNY" if eastmoney else
           street.get("est_currency") if market == "hk" else "USD", "analysts": main.get("analysts"),
           "eps_yahoo": {y: v for y, v in yahoo_eps.items() if int(y) > last_fy}, "ratings": main.get("ratings"),
           "target_mean": main.get("target_mean"), "target_high": main.get("target_high"), "target_low": main.get("target_low"),
           "target_yahoo": street.get("target_mean"), "target_yahoo_range": [street.get("target_low"), street.get("target_high")],
           "analysts_yahoo": street.get("analysts"),  # the count behind Yahoo's target (rating.street_target)
           "ratings_yahoo": street.get("ratings"), "upgrades_6m": street.get("upgrades_6m"),
           "downgrades_6m": street.get("downgrades_6m"), "next_earnings": street.get("next_earnings"),
           "estimates": {y: n for y, n in (c.get("estimates") or {}).items() if y in eps}}  # Nasdaq's count by year
    y0 = min(set(eps) & set(out["eps_yahoo"]), default=None)
    same = out["currency"] == (street.get("est_currency") or out["currency"])  # Novo's: Nasdaq in USD, Yahoo in DKK
    out["basis_gap_yahoo"] = abs(eps[y0] - out["eps_yahoo"][y0]) / abs(out["eps_yahoo"][y0]) if same and y0 and out["eps_yahoo"][y0] else None
    if eastmoney:
        out["brokers"] = c.get("brokers") or []
        out["reports"] = c.get("reports", [])
    return out


def bonus_since(rows: list[dict], i: int) -> float:
    """The shares one share has become by the bonus issues (送转) with and after payment `i` of a company's 分红, oldest first."""
    return math.prod(1 + (x["bonus"] or 0) for x in rows[i:])


def dividends(market: str, g: dict, last_fy: str, today: date, quote: str, report: str) -> tuple[dict[str, float], dict[str, float]]:
    """Regular dividends per share by year in the reporting currency, complete years only, and the one-off ones: CN (and an A+H issuer's H line, from
    its A line) by the fiscal year they are paid for (分红's report period, up to the last reported year), on today's
    share basis; else Yahoo's by the calendar year they went ex (before this year), each at its ex-date's rate."""
    if market == "cn" or g.get("a_dividends"):  # undone for the bonus shares (送转) issued after each
        source = g["flows"].get("dividends") if market == "cn" else g["a_dividends"]
        out, rows = [], sorted((d for d in source or [] if d.get("progress") == "实施分配" and d["ex_date"]),
                               key=lambda d: d["ex_date"])
        for i, d in enumerate(rows):
            if d["period"] and d["dps"] and d["period"][:4] <= last_fy:
                out.append((d["period"][:4], d["dps"] / bonus_since(rows, i)))
        paid = pd.DataFrame(out, columns=["year", "dps"])
        special = sources.once(paid["year"], paid["dps"])
        return tuple(paid[x].groupby("year")["dps"].sum().to_dict() for x in (~special, special))
    divs = g["prices"]["dividends"]
    if not len(divs):
        return {}, {}
    if quote != report:
        rate = yahoo.cny_per(pd.Series(quote, index=divs.index), divs["ex_date"]) / \
            yahoo.cny_per(pd.Series(report, index=divs.index), divs["ex_date"])
        fx = yahoo.load_fx()
        divs = divs.assign(dps=divs["dps"] * rate.fillna(fx.get(report, math.nan) / fx.get(quote, math.nan)))
    special = divs[sources.once(divs["ex_date"].str[:4], divs["dps"])]
    return {y: v for y, v in sources.dividend_years(divs).items() if y < str(today.year)}, \
        special.groupby(special["ex_date"].str[:4])["dps"].sum().to_dict()


def price_of(market: str, code: str, g: dict) -> tuple[dict, dict, str | None]:
    """A report's price: (the bars' price facts on the price's basis, the choice among the sources (sheet.price_choice),
    the date of Tencent's quote)."""
    daily, val_cn, t = g["prices"]["daily"], g.get("valuation"), g["tencent"] or {}
    px = sources.price_facts(daily, code, sources.INDEX[market][1])
    t_date = t["date"] if "date" in t else sources.quote_date(t.get("time"), market)  # else only its time
    bars = "Tencent bars" if "source" in daily and (daily["source"] == "Tencent").any() else "Yahoo"
    found = [{"source": bars, "price": px["close"], "date": px["date"]},
             {"source": "Tencent", "price": t.get("price"), "date": t_date,
              "traded": not (t.get("volume") == 0 and t.get("price") == t.get("prev"))}]
    if market == "cn" and val_cn is not None and len(val_cn):
        found.insert(0, {"source": "Eastmoney", "price": float(val_cn.iloc[-1]["close"]), "date": val_cn.iloc[-1]["date"]})
    splits = [(r["date"], r["ratio"]) for r in g["prices"]["splits"].to_dict("records")] if len(g["prices"]["splits"]) else []
    splits += [(d["ex_date"], 1 + d["bonus"]) for d in (g["flows"].get("dividends") or []) if market == "cn" and d.get("bonus")
               and d.get("ex_date")]
    quote = sheet.price_choice(found, sources.market_day(market), splits, px["date"])
    if quote["split"] != 1:  # the bars' price levels on the price's basis
        px |= {k: px[k] / quote["split"] for k in ("close", "high_52w", "low_52w")}
    return px, quote, t_date


def build(market: str, code: str, today: date | None = None) -> dict:
    """The fact sheet, saved as facts.json."""
    today, code = today or date.today(), normal(market, code)
    g = gather.gather(market, code, today)
    new = gather.results(market, g, today)
    if new and not fresh(folder(market, code) / "statements.csv.gz", 0):  # once a day while the source lacks them
        log.info("%s: results of %s after the statements' %s: statements, consensus and street refetched", code,
                 new["date"], new["period"])
        g = gather.gather(market, code, today, renew=True)
    g["released"] = gather.latest_results(market, code, g, new, today)
    if g["released"]:  # the released quarter's trailing figures; the balance sheet and cash flows stay the filed period's
        g["latest"] = g["latest"] | g["released"]["values"] | {"revenue_prior": None, "ni_prior": None}  # no year-ago twelve
        # months to this quarter: a 15-month span otherwise
    st = g["statements"].sort_values("period").reset_index(drop=True)
    a = st[st["months"] == 12].tail(11).reset_index(drop=True)
    if a.empty:
        raise NoAnnual(market, code)
    snap = sheet.snapshot(market, today)
    try:
        damodaran.update(today)
        dam = damodaran.industry_of(market, code)
        for _, o in listings.issuer(market, code).iterrows():  # an A+H issuer may be classified under its other line
            dam = dam or damodaran.industry_of(o["market"], o["code"])
        for other in us_classes(code) if market == "us" else []:  # another share class's line (Berkshire's BRK.A)
            dam = dam or damodaran.industry_of("us", other)
        if market == "us" and not dam:  # an ADR he lists only at home (Novo Nordisk: CPSE:NOVO B), by its name
            dam = damodaran.industry_abroad(kinds.us_name(code), g["street"].get("country"))
        dam = dam or damodaran.industry_like(market, code, snap)
    except Exception as e:
        log.warning("damodaran: %s", e)
        dam = {}
    lst = listings.issuer(market, code)
    me = lst[(lst["market"] == market) & (lst["code"] == code)]
    floats = kinds.carrier(market, code, snap)
    row = snap[snap["code"] == code].iloc[0].to_dict() if len(snap) and (snap["code"] == code).any() else {}
    template = st["org_type"].iloc[-1] if market == "cn" and "org_type" in st else None
    his = {} if dam.get("inferred") else dam  # his own class only, as the members' rule reads (an industry inferred from
    # similar companies would make Cboe, SIC 6200, a broker)
    kind = kinds.kind_of(market, his.get("industry", ""), his.get("sector"), kinds.official(market, row, template),
                   me["kind"].iloc[0] if len(me) else None,
                   market != "us" or g["latest"].get("op_income") is not None or a["op_income"].notna().iloc[-1],
                   kinds.lender(a.iloc[-1], his.get("sector")))
    if kind in checks.FINANCIAL:  # investments and their income are a bank's or insurer's business, not set apart
        st, a = (x.assign(**{c: float("nan") for c in ("invest_income", "fv_change", "interest_income", "nonop")})
                 for x in (st, a))
    # an operating business holding float: its cash and investments back its claims and their income is in its
    # operating income (Article 7), so they are operating assets, in its capital and not added in the bridge (Damodaran:
    # an asset whose income is in EBIT is not valued apart); shown as they are (its net debt is still net of its cash)
    held = floats and kind not in checks.FINANCIAL
    street, report_cur = g["street"], a["currency"].dropna().iloc[-1] if a["currency"].notna().any() else QUOTE[market]
    quote_cur = street.get("currency") or QUOTE[market]
    fx = yahoo.load_fx()
    rate = float(fx.get(report_cur, math.nan) / fx.get(quote_cur, math.nan)) if report_cur != quote_cur else 1.0
    dps, special = dividends(market, g, a.iloc[-1]["period"][:4], today, quote_cur, report_cur)
    if st["shares"].isna().all():  # rule 5: no count, no per-share figure
        raise RuntimeError(f"{code}: no share count in its statements")
    shares = st.dropna(subset=["shares"])["shares"].iloc[-1]
    if market == "us" and g["latest"].get("shares"):  # the latest filing's cover count
        shares = g["latest"]["shares"] * sheet.split_since(g["prices"]["splits"], g["latest"].get("notice"))
    if market == "hk" and "issued" in st and st["issued"].notna().any():  # issued, not the period's weighted average
        shares = st["issued"].dropna().iloc[-1]
    val_cn, t = g.get("valuation"), g["tencent"] or {}
    if val_cn is not None and len(val_cn):
        shares = float(val_cn.iloc[-1]["shares"])
    px, quote, t_date = price_of(market, code, g)
    price = quote["price"]
    if checks.val(row, "vol_1y") is not None:
        px["vol_1y"] = float(row["vol_1y"])  # the lists' own figure: a card and a report are equally sure
    # every year's share count on today's basis, so dilution, payouts and per-share history aren't split or bonus effects
    if market == "cn":
        bonuses = [(d["ex_date"], d["bonus"]) for d in g["flows"].get("dividends") or [] if d["bonus"] and d["ex_date"]]
        a["shares"] = sheet.cn_shares(a, st.dropna(subset=["share_capital"]).iloc[-1], shares, bonuses).values
        a["div_paid"] = a["period"].str[:4].map(lambda y: dps[y] + special.get(y, 0.0) if y in dps else math.nan) * a["shares"]  # the cash flow lumps interest paid in
    else:
        a["shares"] = sheet.split_basis(a, g["prices"]["splits"]).values
    then = None
    if market == "us":  # an ADR or another share class: shares in the line's own units
        if row:  # the snapshot's count on the basis of today's price: a split since its own
            since = math.prod(company.issued(x["ratio"]) for x in g["prices"]["splits"].to_dict("records")
                              if str(row.get("price_date")) < x["date"] <= str(quote["date"]))
            row |= {k: row[k] / since for k in ("price", "dps_ttm", "dps_next") if row.get(k) is not None}
        per = units(price, shares, g["tencent"], gather.listed_value(code), row)
        closed = company.deal(market, code)
        if closed is not None and f"{closed:%Y-%m-%d}" > (g["latest"].get("period") or a["period"].iloc[-1]):  # shares issued for a company bought since the
            then, shares, per = shares, shares / per, 1.0  # last report: more of the same shares, not another unit (Kimberly-Clark's, November 2026)
        shares, a["shares"] = shares / per, a["shares"] / per
    then = then or shares  # the shares the trailing accounts belong to: the multiples set a share's price against its own part of them
    fin = kind in checks.FINANCIAL  # banks', insurers' and brokers' debt, cash and operating cash flow are their business
    usd = not g["single"] and second_in_usd(a, g["second"], report_cur, fx)  # Yahoo's figures in its US dollars: none to
    # compare at one rate (each year's translation differs)
    check, a = sheet.crosscheck(a, None if g["single"] or usd else g["second"], fin)  # a figure > 5% off is left out
    if usd:
        check = {"second_in_usd": "Yahoo's figures are in US dollars under a CNY label: not compared"}
    mcap, cap_then = price * shares, price * then * rate
    t12 = ({"revenue": g["latest"].get("revenue"), "ni": g["latest"].get("ni"), "ocf": g["latest"].get("ocf")} if market == "us"
           else {k: accounts.ttm(st, k) for k in ("revenue", "ni", "ocf")})
    for k in ["capex", "da", "tax"] + accounts.EBIT_KEYS:
        t12[k] = accounts.ttm(st, k, sparse=k in accounts.SPARSE) if market != "us" else g["latest"].get(k)
    if market == "us":  # a trailing year without the line (Yahoo's) has its last annual report's
        part = accounts.bought_share(a)
        t12["bought"] = (g["latest"].get("amortized") or accounts.amortized(a).iloc[-1]) * part if part else 0.0
        charge = (g["latest"].get("restructuring") or 0.0) - accounts.usual_restructuring(a) * (t12["revenue"] or 0.0)
        t12["uneven"] = max(charge, 0.0)  # accounts.uneven, the trailing year's
    bal = st.iloc[-1].copy()  # the latest balance sheet (US: the latest 10-Q's equity on the last 10-K's layout)
    if market == "us" and g["latest"].get("equity"):
        bal["equity"] = g["latest"]["equity"]
    apart = 0.0 if held else (checks.val(bal, "cash") or 0) + (checks.val(bal, "nonop") or 0)
    ev = None if fin else cap_then + sum(checks.val(bal, c) or 0 for c in ("debt", "minority", "pref")) - apart  # the
    # operating assets', as EBIT is: the claims ahead of common holders (preferred stock and perpetual securities at
    # carrying value, which book_common below leaves out of the equity) are part of it
    ebit = accounts.ebit(market, t12)
    common = None if checks.val(bal, "equity") is None else checks.val(bal, "equity") - (checks.val(bal, "pref") or 0)
    last = g["latest"] if market == "us" else accounts.latest_vs_prior(st)
    cons = timing.fresh(consensus(market, g, timing.fiscal(a.iloc[-1]["period"]).year),
                           results_day(last, timing.own(g["filings"], market, "notices" in g), gather.results(market, g, today), g.get("notices")), shares, today)
    eps_years = sorted(cons["eps"])
    est_rate = float(fx.get(quote_cur, math.nan) / fx.get(cons["currency"], math.nan)) if cons["currency"] not in (None, quote_cur) else 1.0
    next_eps = cons["eps"][eps_years[0]] * est_rate if eps_years else None
    pe_fwd = checks.div(price, next_eps) if next_eps and next_eps > 0 else None  # a forecast loss: no forward P/E
    flows = sorted((d for d in g["flows"].get("dividends") or [] if d["ex_date"]), key=lambda d: d["ex_date"])
    divs = pd.DataFrame([(d["ex_date"], (d["dps"] or 0) / bonus_since(flows, i)) for i, d in enumerate(flows)], columns=["ex_date", "dps"]) \
        if market == "cn" else g["prices"]["dividends"]
    dps_12m = float(row["dps_ttm"]) if checks.val(row, "dps_ttm") is not None else \
        float(company.a_year(divs, pd.Timestamp(today))["dps"].sum()) if len(divs) else 0.0
    eps_now = next_eps if next_eps is not None else checks.div(t12["ni"], shares * rate)
    dps_next = row["dps_next"] if checks.val(row, "dps_next") is not None else \
        company.lasting(market, code, pd.Timestamp(today), dps_12m, math.nan if eps_now is None else eps_now, price)
    balance = {k: None if fin and k in ("debt", "cash", "nonop") else checks.val(bal, k) for k in ("debt", "cash", "minority", "nonop", "pref")}
    valuation = {"price": price, "quote_currency": quote_cur, "report_currency": report_cur, "fx_quote_to_report": rate,
                 "balance": balance | {"period": bal["period"]},
                 "shares": shares, "market_cap": mcap, "ev": ev, "ttm": t12,
                 "pe_ttm": checks.div(cap_then, t12["ni"]) if (t12["ni"] or 0) > 0 else None,
                 "pb": checks.div(cap_then, common), "ps": checks.div(cap_then, t12["revenue"]),
                 "ev_ebit": checks.div(ev, ebit) if (ebit or 0) > 0 and ev is not None else None,
                 "fcf_yield": checks.div(t12["ocf"] - t12["capex"], cap_then) if None not in (t12["ocf"], t12["capex"]) and not fin else None,
                 "div_yield": checks.div(dps_next, price), "dps_12m": dps_12m, "dps_next": dps_next,  # the valuation's own: one dividend everywhere
                 "pe_fwd": pe_fwd, "eps_growth_consensus": timing.eps_growth(cons["eps"])}
    valuation["released"] = g["released"]  # which trailing figures come from a release
    if market != "us" and check.get("left_out"):
        valuation["ttm_note"] = ("the latest fiscal year's figures more than 5% off the annual report's are left out "
                                 "(Eastmoney's restated comparatives); trailing figures may mix restated quarters with the year as filed")
    if market == "cn" and val_cn is not None:
        own = val_cn.assign(month=val_cn["date"].str[:7])
    else:
        known = sheet.twelve(a, g.get("quarters") if market == "us" else st, {**t12, **{k: last.get(k) for k in ("period", "notice")}, "shares": then,
                             "equity": checks.val(bal, "equity")} | ({"period": g["released"]["period"], "notice": g["released"]["date"]} if g["released"] else {}))
        own = sheet.own_multiples(g["prices"]["monthly"], known, quote_cur, report_cur, g["prices"]["splits"])  # a: today's basis
    own = own.tail(120)
    valuation["own_history"] = {k: {"median_5y": sheet.usual(own[k], valuation[now])} for k, now in (("pe", "pe_ttm"), ("pb", "pb"))}
    series = {"month": list(own["month"]), "pe": list(own["pe"]), "pb": list(own["pb"])}  # the report's band chart
    if len(own) and series["month"][-1] < today.strftime("%Y-%m"):  # the bars' last month end: today's own figure ends the line
        series = {k: v + [now] for (k, v), now in zip(series.items(), (today.strftime("%Y-%m"), valuation["pe_ttm"], valuation["pb"]))}
    valuation["own_series"] = series | {"yearly": bool(g.get("foreign"))}
    monthly = g["prices"]["monthly"]
    listed = monthly["listed"].iloc[0] if len(monthly) and "listed" in monthly else None
    listed_years = (today - date.fromisoformat(listed)).days / 365.25 if listed else None
    yields = {}
    if len(monthly):  # each year's dividends over its average price, both in the quote currency
        avg_px = monthly.groupby(monthly["month"].str[:4])["close"].mean()
        quoted = dps if market == "cn" else sources.dividend_years(g["prices"]["dividends"]) if len(g["prices"]["dividends"]) else {}
        yields = {y: quoted[y] / avg_px[y] for y in sorted(quoted) if y in avg_px and avg_px[y] > 0 and y < str(today.year)}
    acct = {"beneish": None if fin else checks.beneish(a), "piotroski": None if fin else checks.piotroski(a),
            "altman": None if fin else checks.altman(a), "accruals": checks.accruals(a),
            "quality_screen": checks.quality_screen(a, kind, listed_years), "checklist": checks.checklist(a, kind),
            "income": checks.income(a, dps, yields) | {"special": special},
            "earnings_signals": checks.earnings_signals(a)}
    if kind == "reit":  # its profit carries property revaluations: no payout on it (FFO isn't free)
        acct["income"]["payout"] = None
    if market == "cn":
        acct["cn_flags"] = checks.cn_flags(a, g["flows"])
    industry = (val_cn.iloc[-1]["industry"] if market == "cn" and val_cn is not None else
                snap.loc[snap["code"] == code, "industry"].iloc[0] if len(snap) and (snap["code"] == code).any() else street.get("industry"))
    titles = g["filings"] or []
    others = []  # the issuer's other listings (A+H): price and this listing's premium over it in one currency; none
    for _, o in lst[(lst["market"] != market) | (lst["code"] != code)].iterrows():  # with a US line (an ADR's ratio
        q = sources.tencent(o["market"], o["code"])  # or a share class isn't 1:1)
        to_quote = float(fx.get(quote_cur, math.nan) / fx.get(QUOTE[o["market"]], math.nan))
        others.append({"market": o["market"], "code": o["code"], "price": q.get("price"), "currency": QUOTE[o["market"]],
                       "premium": price / (q["price"] * to_quote) - 1 if q.get("price") and "us" not in (market, o["market"]) else None})
    facts = {
        "code": code, "market": market, "built": stamp(), "kind": kind, "lender": kind == "bank" and kinds.official(market, row, template) != "bank" and not his.get("industry", "").startswith("Bank"), "listed": listed,
        "name": (me["name"].iloc[0] if len(me) and pd.notna(me["name"].iloc[0]) else None) or (me["name_en"].iloc[0] if len(me) else code),
        "listings": lst.replace({float("nan"): None}).to_dict("records"), "other_listings": others, "industry": industry, "sector": street.get("sector"),
        "damodaran": dam,
        "price": px, "quote": quote, "valuation": valuation, "summary": accounts.summary(a, kind, market), "history": accounts.history(a, dps, kind, market, held),
        "latest": last, "progress": progress(market, g, st),
        "audit_opinion": op if isinstance(op := a.iloc[-1].get("opinion"), str) else None,  # NaN from a cache: none
        "checks": acct, "consensus": cons, "flows": g["flows"], "street": {k: street.get(k) for k in (
            "short_float", "insider_buys_6m", "insider_sells_6m", "target_moves_6m", "ex_dividend")},
        "segments": g["segments"].replace({float("nan"): None}).to_dict("records") if g.get("segments") is not None else [],
        "peers": sheet.peers(snap, code, industry, mcap), "industry_history": sheet.industry_history(industry) if market == "cn" and industry else [],
        "screening": sheet.screening(market, code, snap, today, listed, kind),
        "filings_12m": {"management": [t for t in titles if re.search(MANAGEMENT, t["title"])][:10],
                        "auditor": [t for t in titles if re.search(AUDITOR, t["title"])][:5]},
        "crosscheck": {"single_source": g["single"], "years_from_second": g.get("from_second") or [],
                       "from_second_lines": g.get("from_second_lines") or {},
                       "profit_from_second": g.get("profit_from_second") or [],
                       "ttm_from_second": (g.get("latest") or {}).get("basis") == "TTM (Yahoo)",
                       "shares_per_unit": None if market != "us" or per == 1.0 else per} | check |
                      sheet.quote_check({"price": price, "mcap": mcap, "date": quote["date"]}, t | {"date": t_date}),
        "as_of": {p.name: date.fromtimestamp(p.stat().st_mtime).isoformat() for p in folder(market, code).iterdir()
                  if p.name != "facts.json"}}  # each input's date: a failed refresh keeps an older cache
    facts |= {"unavailable": gather.unavailable(market, code, g, cons), "data_notes": gather.left_out(g)}
    facts = clean(facts)  # as it is read back: a year without revenue leaves an infinite margin, which is missing
    save(folder(market, code) / "facts.json", facts)
    return facts


def pct(x) -> str:
    return "-" if x is None else f"{x:.1%}"


def show(f: dict) -> str:
    """A short console view of the fact sheet (the full sheet is the JSON)."""
    v, s, c, sc = f["valuation"], f["summary"], f["checks"], f["screening"]
    x = lambda d, k, fmt="{:.2f}": "-" if (d or {}).get(k) is None else fmt.format(d[k])
    lines = [f"{f['name']} {f['code']} ({f['market'].upper()}, {f['kind']}; {f['industry']}; Damodaran: {f['damodaran'].get('industry', '-')})",
             f"price {v['price']:.2f} {v['quote_currency']}  value {v['market_cap'] / 1e9:,.1f}bn  P/E {x(v, 'pe_ttm', '{:.1f}')}"
             f"  fwd P/E {x(v, 'pe_fwd', '{:.1f}')}  P/B {x(v, 'pb')}  P/S {x(v, 'ps')}  EV/EBIT {x(v, 'ev_ebit', '{:.1f}')}"
             f"  yield {pct(v['div_yield'])}  FCF yield {pct(v['fcf_yield'])}",
             f"{s['years']} years to {s['fy_latest']}: revenue CAGR 5y {pct(s.get('rev_cagr_5y'))}, profit {pct(s.get('ni_cagr_5y'))};"
             f" ROE 5y {pct(s['roe_avg_5y'])}; gross margin {pct(s['gross_margin_avg_5y'])}; net {pct(s['net_margin_avg_5y'])};"
             f" OCF/profit {x(s, 'ocf_to_profit_5y')}; net debt/EBITDA {x(s, 'net_debt_to_ebitda')}"]
    if c["beneish"]:
        lines.append(f"Beneish M {x(c['beneish'], 'm_score')}  Piotroski F {c['piotroski'].get('f_score')}"
                     f"/{c['piotroski'].get('signals_known')}  Altman Z'' {x(c['altman'], 'z2')} ({c['altman'].get('z2_zone', '-')})"
                     f"  accruals {pct(c['accruals']['accruals'])}")
    q = c["quality_screen"]
    lines.append(f"quality-screen: {q['result']} {q['failed'] or ''}; checklist {c['checklist']['stars']} stars;"
                 f" dividends raised {c['income']['raises']} / cut {c['income']['cuts']}")
    cs = f["consensus"]
    lines.append(f"consensus EPS {cs['eps']} ({cs['source']}, {cs['analysts']} analysts); target {cs['target_mean']}"
                 f" [{cs['target_low']}-{cs['target_high']}]")
    lines.append("screening: " + (f"{sc.get('rating', 'on no list')} (score rank {sc.get('score_rank')} of {sc.get('universe')};"
                                  f" value {sc.get('g_value')} quality {sc.get('g_quality')}"
                                  f" momentum {sc.get('g_momentum')})" if sc.get("in_universe") else sc["reason"]))
    cc = f["crosscheck"]
    lines.append("second source: " + ("single source; " if cc["single_source"] else "") + ", ".join(
        f"{k} {d['status']}" + (f" {d['gap']:.1%}" if d.get("gap") is not None and d["status"] != "agree" else "")
        for k, d in cc.items() if isinstance(d, dict) and "status" in d))
    for o in f["other_listings"]:
        lines.append(f"other listing {o['market'].upper()} {o['code']}: {o['price']} {o['currency']}, this one's premium {pct(o['premium'])}")
    return "\n".join(lines)
