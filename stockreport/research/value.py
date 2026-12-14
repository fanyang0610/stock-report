"""Research stage 10, part 1: the company's type (its playbook), the discount rates, the forecast paths and each
valuation method's value per share, from the fact sheet and Damodaran's data (PLAN.md "The method"). rating.py weighs
them into the target, the scenarios and the rating. Every choice below is a published default, cited where it is made:
- Rates are in the reporting currency (the cash flows' currency, so r and g are in one currency): its government's
  10-year yield (ChinaBond, US Treasury, HK government bond, the OECD's series for the currencies FRED carries; a
  currency with none: the US yield, said).
- Cost of equity (stage 39; PLAN.md "Valuation and target price"): the riskless rate in the reporting currency (the
  government's 10-year yield less its default spread) + Damodaran's current premium of a market without default risk
  (damodaran.mature) + his country risk premium for the company's country. He measures his US premium against the
  Treasury yield net of the US default spread, so a full yield beside it counts that spread twice. The rate is never
  solved from prices: a stock is compared with its market in the value (market.py).
- The company's own risk: an equity beta of 1 for every company. Industry betas have almost no power to predict a
  stock's own (an R2 of 4% against about 50% for its own past beta), the own ones have to be pulled in by about 40% over
  10 years in the US and by about two thirds over 5 in China, and Levi and Welch (2017, read in full) end by treating
  factor exposures as indistinguishable for a cost of equity "given projects and leverage". High-beta stocks haven't
  earned more, and valuations that use the CAPM's full slope overvalue low-beta companies against the market
  (Dessaint, Olivier, Otto and Thesmar, 2018 working paper, read but for its tables and appendix). Nor does more debt
  go with a riskier equity: across Damodaran's operating industries (January 2026) the levered beta falls as debt rises
  (rank correlation -0.40 in the US, -0.57 globally, -0.42 in China), and one equity beta for all fits them better than
  one business beta relevered for each industry's debt (mean error 0.20 against 0.26, 0.23 against 0.31, 0.27 against
  0.45), most of all where debt is highest: safer businesses borrow more. So what differs between companies is their
  country and their debt, whose weight and cost set the cost of capital.
- The range: those industries' debt reaches 53% (US) or 55% (global) of debt and equity, and nothing shows that the
  equity of a company with more stays as safe, so its debt weighs at most that much (damodaran.debt_limit): at 84% China
  State Construction's cost of capital was 2.6%. No development company's is below its riskless rate.
- Debt cost: the riskless rate + the company's country's default spread + the spread of the synthetic rating from
  interest cover (his large-firm table above USD 5bn of market value, else the smaller-firm one), at most the cost of
  equity: lenders are paid first, and a rating's spread is the promised yield, whose expected losses the failed paths
  count already. Failure, like a void VIE, is in the paths or the tail, never in the rate a second time.
- Stable period (the simple Ginzu's defaults, stage 14's three stages): the same cost of capital; growth at the riskless
  rate (Damodaran's cap), at most the economy's growth ahead where the IMF's is on file (a company can't outgrow its
  economy for ever: stage 39), lower still where the terminal value fails the sensitivity test (dcf.tested_growth); the
  return on new capital above its cost for the years a graded moat gives (moat: how long and how far the return beat
  its cost, the market's measured fade, at most Morningstar's 15-year stage II), then equal to it."""

import math
import re
from datetime import date

import numpy as np
import pandas as pd

from stockreport.config import DATA
from stockreport.fetch import yahoo
from stockreport.research import damodaran, dcf, fade, growth as growth_model, sheet
from stockreport.research import forecasts
from stockreport.research.forecasts import convert
from stockreport.research.checks import FINANCIAL
from stockreport.signals import MIN_ANALYSTS

RATE_OF = {"CNY": "cn", "USD": "us", "HKD": "hk"}
ISSUER = {"CNY": "China", "USD": "United States", "HKD": "Hong Kong", "EUR": "Germany", "AUD": "Australia",  # the
          "CAD": "Canada", "CHF": "Switzerland", "CLP": "Chile", "DKK": "Denmark", "GBP": "United Kingdom",  # government
          "JPY": "Japan", "KRW": "Korea", "MXN": "Mexico", "SEK": "Sweden", "ZAR": "South Africa"}  # behind each yield
ECONOMY = {"USD": "USA", "CNY": "CHN"}  # the currencies whose economy's growth ahead is on file (config.toml [gdp])
COUNTRY = {"cn": "China", "hk": "Hong Kong", "us": "United States"}
MARGINAL_TAX = {"China": 0.25, "Hong Kong": 0.165, "United States": 0.25}  # CN EIT, HK profits tax, US federal + state
TYPICAL = "Baa2/BBB"  # behind Damodaran's most common industry cost of debt (47 of the US's 96 in January 2026)
LARGE_USD = 5e9  # Damodaran's cut between his large-firm and smaller-firm rating tables
FAST, FULL = 0.20, 0.25  # Lynch's fast growers grow 20-25% a year ("One Up on Wall Street", 1989)
MOAT_YEARS = 5  # the plan's minimum for a company's own history (as for its margin)
STAGE2 = 15  # Morningstar's longest stage II (excess returns fading to the cost of capital): 10-15 years for a wide moat
CONVERGENCE = dcf.MOVED
CYCLICAL_SECTORS = {"Materials", "Energy"}  # with these industries: the plan's materials, energy, chemicals, shipping, memory
PIPELINES = "Oil/Gas Distribution"  # Damodaran's industry for them: the interstate ones' rates are FERC's, by cost of service
CYCLICAL_INDUSTRIES = {"Semiconductor", "Semiconductor Equip", "Shipbuilding & Marine", "Transportation", PIPELINES}
DDM_LOW = 0.8  # dividends under 80% of FCFE over 5 years: the FCFE model, the DCF standing in (Damodaran; judge.main_order)
PRE_REVENUE = re.compile(r"-[A-Z]*[UB][A-Z]*$")  # HKEX "-B" (chapter 18A biotech), STAR "-U" where a name keeps it (CNINFO drops it)
OPERATING = ["dcf", "pe_own", "pe_peers", "evs_peers"]  # one playbook (stage 38): the three names describe the company on
# the page and set nothing. A P/E needs a profit and takes its weight with the operating margin (combine.share, stage 41)
METHODS = {  # PLAN.md's type table: the main method first (the fair value), then the cross-checks
    "ordinary": OPERATING, "fast_grower": OPERATING, "loss_making": OPERATING,
    "cyclical": ["dcf_normal", "pe_normal", "pb_roe"],
    "income": ["ddm", "dcf", "yield_own"],
    "reit": ["ddm", "yield_own"],
    "bank": ["excess_return", "pb_own"],
    "insurer": ["excess_return", "pb_own"],
    "broker": ["pb_roe", "pb_own"],
    "holding": ["dcf", "pb_own"],
    "pre_revenue": [],
}


def growing(g: float | None) -> float:
    """How far a company's growth is through Lynch's fast growers' 20-25% a year (0 at FAST or below, 1 at FULL or
    above): what was a step at 20% is in proportion (stage 38). Nothing changes below 20%: a range from the market's
    norm, tried first, had no source, and good years lasted no longer in faster-growing cyclicals (BACKTEST.md section
    37: few companies, wide intervals). Unknown growth counts as slow."""
    return 0.0 if g is None else min(max((g - FAST) / (FULL - FAST), 0.0), 1.0)


def labelled(f: dict) -> bool:
    """The exchange's pre-profit label (-B, -U) on the name. It types nothing: a company is pre-revenue by its figures
    (no revenue, or operating costs over twice the revenue); a labelled one with revenue is typed as any other, and
    page 1 says its pipeline isn't valued (compare.basis)."""
    return f.get("market") != "us" and f.get("kind") not in FINANCIAL | {"reit"} and bool(PRE_REVENUE.search(str(f.get("name")).upper()))


def rate(market: str) -> tuple[float, str]:
    r = pd.read_csv(DATA / "rates.csv").query("market == @market").dropna(subset=["y10"]).sort_values("date")
    return float(r["y10"].iloc[-1]) / 100, r["date"].iloc[-1]


def yield_of(cur: str) -> tuple[float, str, str | None]:
    """The reporting currency's own 10-year government yield, its date and a note: ChinaBond, US Treasury and the HK
    government bond under their markets, the other currencies under their lowercase code (fetch/fred.py: the OECD's
    series). A currency with none takes the US yield, said (Damodaran's rule is the currency's own riskless rate: a
    TWD or DKK cash flow discounted at a dollar yield carries the dollar's inflation)."""
    key = RATE_OF.get(cur, cur.lower())
    if (pd.read_csv(DATA / "rates.csv")["market"] == key).any():
        return *rate(key), None
    return *rate("us"), f"{cur}：没有免费的本币 10 年国债收益率，用美国 10 年国债"


def riskless(cur: str) -> tuple[float, float, str, str | None]:
    """The riskless rate in a currency, the government yield it starts from, the yield's date and a note: the yield less
    the default spread of the government behind it (Damodaran's definition, which his premiums are measured
    against)."""
    gov, day, note = yield_of(cur)
    return gov - damodaran.country(ISSUER["USD" if note else cur])["default_spread"], gov, day, note


def stable_growth(cur: str, rf: float) -> float:
    """Growth for ever: the riskless rate (Damodaran's cap), at most the economy's growth ahead. Until stage 39 a US
    company grew at the IMF's 4.1% a year and then faster, at the yield."""
    return min(rf, growth_model.economy(ECONOMY[cur])["ahead"]) if cur in ECONOMY else rf


def industry(dam: dict, kind: str) -> dict:
    region = "US" if dam.get("region") == "US" else "Global"
    t = damodaran.load(f"industries_{region}")
    name = dam.get("industry") or ("Total Market" if kind in FINANCIAL else "Total Market (without financials)")
    return t[t["industry"] == name].iloc[0].to_dict() | {"region": region, "name": name}


def country_of(f: dict) -> str:
    """Damodaran's country for the company (his company list); without a match a 20-F or 40-F filer's home (Yahoo's
    profile: a foreign private issuer's business is abroad, and his list carries its home listing, not the ADR: TSMC
    is Taiwan's, Novo Nordisk Denmark's), else a CNY reporter is China-based, else the listing market's country."""
    dam = f.get("damodaran") or {}
    for name in (dam.get("country"), f.get("home")):
        if damodaran.country(name or ""):
            return name
    return "China" if f["valuation"]["report_currency"] == "CNY" else COUNTRY[f["market"]]


def priced_in(f: dict) -> str:
    """The market that prices the stock, which it is compared with: its listing market, but Hong Kong for a China-based issuer
    listed in the US (offshore Chinese equity is priced there: ADRs convert into their HK lines; the HK market's members
    are 81% mainland companies by value)."""
    return "hk" if f["market"] == "us" and country_of(f) in ("China", "Hong Kong") else f["market"]


def group_of(f: dict) -> tuple[bool, bool | None]:
    """The members a stock is set against (stage 18; market.py): those of the market that prices it valued in its
    form (banks, insurers and brokers on book; the rest), and in Hong Kong those of its home (China-based or not), so
    Link isn't set against mainland issuers nor 茅台 against banks priced at 0.8 times book. China-based:
    Damodaran's country is China or the cash flows are CNY (a red chip incorporated in Hong Kong), as for the members."""
    return f["kind"] in FINANCIAL, china_based(f) if priced_in(f) == "hk" else None


def china_based(f: dict) -> bool:
    """Its home is China: Damodaran's country, or the accounts are in CNY (a red chip incorporated in Hong Kong)."""
    return country_of(f) == "China" or f["valuation"]["report_currency"] == "CNY"


def inputs(f: dict) -> dict:
    """The discount rates (the sources above) and the balance-sheet bridge, in the reporting currency."""
    v, market, kind = f["valuation"], f["market"], f["kind"]
    dam, home_market = f["damodaran"] or {}, priced_in(f)
    cur, fin, t, b = v["report_currency"], kind in FINANCIAL, v["ttm"], v["balance"]
    rf, gov, rf_date, rf_note = riskless(cur)
    premium, country = damodaran.mature(), country_of(f)
    c = damodaran.country(country)
    home = damodaran.country("China" if group_of(f)[1] else COUNTRY[home_market])  # the home of the stock's group
    erp = premium["erp"] + c["crp"]
    coe = rf + erp
    ind, tax_m = industry(dam, kind), 0.0 if kind == "reit" else MARGINAL_TAX.get(country, 0.25)
    mcap, debt = v["market_cap_report"], 0.0 if fin else (b["debt"] or 0.0)
    cash, nonop = (0.0, 0.0) if fin or b.get("float_in_business") else sheet.backing(b, b["cash"] or 0.0, b.get("nonop") or 0.0)
    ebit, bought = sheet.ebit(market, t), t.get("bought") or 0.0
    down = forecasts.one_time(f) + bought  # what the trailing year's profit bears for companies already bought
    cover = (ebit + down) / t["interest"] if ebit is not None and (t["interest"] or 0) > 0 else None
    fx = yahoo.load_fx()
    table = "financial" if fin else "large" if convert(fx, mcap, cur, "USD") >= LARGE_USD else "smaller"
    rows = damodaran.load("ratings").query("table == @table").to_dict("records")
    rating, spread = dcf.spread(cover, rows)
    if cover is None and debt > 0:  # its interest isn't reported (5 of the US's 33 scored development companies): not none
        rating, spread = TYPICAL, next(x["spread"] for x in rows if x["rating"] == TYPICAL)
    outside = 0.0 if fin else minorities(f, coe)
    record = 0.0 if kind == "reit" else f["summary"].get("tax_record") or 0.0
    paid = t.get("tax")  # the tax line; without one (Yahoo's trailing year), what the profit lacks, the other owners' part
    if paid is None and t["pretax"] and t["ni"] is not None:  # of it added back (value.minorities). Until stage 53 always
        paid = t["pretax"] - t["ni"] / (1 - outside)  # that: a business sold in the year, whose gain is in the net profit
    # alone, read as no tax (Fidelity National's Worldpay, Martin Marietta's cement)
    tax_eff = min(max((paid + down * tax_m) / (t["pretax"] + down), 0.0), max(0.5, record)) \
        if t["pretax"] and t["pretax"] + down > 0 and paid is not None else 0.0
    if kind == "reit":  # its profit carries property revaluations: no interest cover, rating or debt cost from it
        rating, spread = None, None
    cost_debt = None if spread is None else min(rf + c["default_spread"] + spread, coe)
    group = mcap / (1 - outside)  # the debt is the whole group's, so is the equity beside it: the other owners' too
    weight = min(debt / (group + debt), damodaran.debt_limit(ind["region"])) if debt else 0.0
    wacc = coe if fin else None if cost_debt is None else dcf.wacc(1 - weight, weight, coe, cost_debt, tax_m)
    return {"currency": cur, "yield": gov, "rf": rf, "rf_date": rf_date, "rf_note": rf_note,
            "country": country, "priced_in": home_market, "premium": premium, "erp": erp, "crp": c["crp"], "industry": ind["name"],
            "cost_range": [rf + c["crp"] + premium[x] for x in ("low", "high")] if premium["low"] is not None else None,
            "region": ind["region"], "debt_to_equity": debt / group, "debt_weight": weight, "cost_equity": coe, "rating": rating, "cost_debt": cost_debt,
            "interest_cover": None if kind == "reit" else cover, "tax_effective": tax_eff, "tax_marginal": tax_m,
            # the rate the first years' fades to: the statutory one, a deferral doesn't last (Damodaran), or what ten years
            "tax_stable": max(tax_m, record),  # of its own taxes came to, where that is more (sheet.tax_record, stage 51)
            "wacc": wacc, "stable_cost": coe, "stable_wacc": wacc,  # one cost in every year, as a beta of 1 gives
            "g": stable_growth(cur, rf), "market_return": rf + premium["erp"] + home["crp"],
            "ind_margin": ind.get("op_margin"), "ind_sales_to_capital": ind.get("sales_to_capital"),
            "debt": debt, "cash": cash, "minority": b["minority"] or 0.0,
            "outside": outside,
            "pref": 0.0 if fin else b.get("pref") or 0.0,  # ahead of common holders (facts: the statements' pref line)
            "nonop": nonop,
            "shares": v["shares"], "fx": v["fx_quote_to_report"],
            "ebit": sheet.operating(market, t), "bought": bought}


def minorities(f: dict, coe: float) -> float:
    """The part of the group's equity value and of its profit that belongs to the other owners of its subsidiaries
    (stage 51). The DCF values the whole group, so their part of that value comes off. Their book equity came
    off until then, whatever the group was worth, and the share of profit they take was read as a tax that faded away:
    a group with large minorities came out at several times its price (天齐锂业 H 14.0, whose partners own 58% of its
    profit; 联想控股 17.5, 90%; KKR 3.6, 54%). Damodaran (his valuation lecture notes, cross holdings) values the
    other owners' stake as the subsidiary itself, or their book at the price to book of its sector; the subsidiaries'
    own accounts aren't in free data, so each side is worth its book equity plus its profit of the last 5 years
    capitalised at the cost of equity, a loss as none: what they own and what they earn, with equal say. Not the split
    of the profits alone: a year or two of the parent's losses leaves it with nearly none (温氏股份: 5% of five
    years' profit, 98% of the equity)."""
    v = f["valuation"]
    book = v["balance"].get("minority") or 0.0
    if book <= 0:
        return 0.0
    h = [x for x in f["history"][-5:] if x.get("minority_profit") is not None and x.get("ni") is not None]
    ours, theirs = (sum(x[key] for x in h) / len(h) if h else 0.0 for key in ("ni", "minority_profit"))
    worth = lambda equity, profit: max(equity, 0.0) + max(profit, 0.0) / coe
    other = worth(book, theirs)
    return min(other / (other + worth(v["book_common"] or 0.0, ours)), 0.95)  # a parent with neither equity nor profit
    # left (碧桂园): nearly all of it


def capital(f: dict, x: dict) -> float:
    """Invested capital: equity, the minorities' included, + debt - cash - the stakes the bridge values apart
    (sheet.history's); a float's cash and investments stay in it (facts: an insurance carrier in an operating sector)."""
    apart = 0.0 if f["valuation"]["balance"].get("float_in_business") else sum(sheet.backing(x, x.get("cash") or 0, x.get("nonop") or 0))
    return x["equity"] + (x.get("minority") or 0) + (x.get("debt") or 0) - apart


def organic(f: dict, x: dict) -> float:
    """The capital organic growth takes (stage 49b): invested capital less acquired goodwill. Damodaran ("Return on
    Capital, ROIC and ROE", 2007, pp. 40-45): goodwill pays for the acquired firm's growth assets, its synergy and any
    overpayment, and "a company cannot be asked to generate a return on investments it has not thought about yet"; the
    return on new investment is the marginal one (p. 51). The explicit years grow on the consensus's revenue, which
    forecasts the business the company has, not deals it hasn't announced, so new revenue takes the capital a unit of
    revenue takes without acquisition premiums (Smucker's 5-year median 0.64 with Hostess's goodwill, 1.2 without)."""
    return capital(f, x) - (x.get("goodwill") or 0.0) - (x.get("bought_net") or 0.0)


def history(f: dict, key: str, n: int) -> pd.Series:
    return pd.Series([h.get(key) for h in f["history"]][-n:], dtype=float).dropna()


def organic_returns(f: dict) -> list[float | None]:
    """Each history year's return on capital without acquired goodwill (stage 49c), the moat's series: the year's
    return on capital (sheet.history: after-tax operating profit over invested capital) times its capital over its
    capital less goodwill, as the DCF's own sales to capital reads capital since stage 49b (organic). Damodaran
    ("Return on Capital, ROIC and ROE", 2007, pp. 40-45): goodwill pays for an acquired firm's growth assets, its
    synergy and any overpayment, and practitioners net all of it or none; a moat is the business's own return, so an
    acquirer isn't failed on the premium it paid. A year whose capital less goodwill isn't positive keeps its return
    with goodwill (own_s2c's fallback: a business run on its customers' money)."""
    out = []
    for x in f["history"]:
        r = x.get("roic")
        if r is None or x.get("equity") is None or not (x.get("goodwill") or x.get("bought_net")):
            out.append(r)
            continue
        ic, net = capital(f, x), organic(f, x)
        out.append(r * ic / net if ic > 0 and net > 0 else r)
    return out


def line_rows(f: dict, k: dict, key: str, n: int) -> pd.Series:
    """The last `n` years of a history line as reported (NaN where missing; the return on capital without acquired
    goodwill, organic_returns): the issuer's other line's when this line has under 5 years of margins (k["long_line"],
    rating.long_line)."""
    line = k.get("long_line")
    own = organic_returns(f) if key == "roic" else [h.get(key) for h in f["history"]]
    return pd.Series(line[key][-n:] if line else own[-n:], dtype=float)


def forecast_growth(f: dict) -> float | None:
    """The consensus's revenue growth a year over the next two fiscal years after the last reported one
    (forecasts.revenue_years: the EPS panel's brokers', else Yahoo's, else Equibles'), with signals.MIN_ANALYSTS or more
    analysts behind the consensus; None without both years or the analysts."""
    c, h = f.get("consensus") or {}, [x for x in f.get("history") or [] if x.get("revenue")]
    if not (c.get("analysts") or 0) >= MIN_ANALYSTS or not h or not f.get("summary", {}).get("fy_latest"):
        return None
    end = forecasts.fiscal(f["summary"]["fy_latest"])
    try:
        rev, _, _ = forecasts.revenue_years(f, {"currency": f["valuation"]["report_currency"]}, end.month)
    except (KeyError, TypeError):
        return None
    r0, r2 = h[-1]["revenue"], rev.get(str(end.year + 2))
    return (r2 / r0) ** 0.5 - 1 if r0 > 0 and (r2 or 0) > 0 else None


def typing_growth(past: float | None, f: dict) -> tuple[float | None, str]:
    """The growth the type's tests read (stage 48): the lower of the past's and the consensus's next two years'
    (forecast_growth), and how it reads. A type names a rate the company keeps up (Lynch's fast growers grow 20-25% a
    year, and a fast grower that slows becomes another kind of company: "One Up on Wall Street", ch. 7); only the
    record and the outlook together show a rate kept up. The lower one means a turned outlook (Novo Nordisk: 20% a year
    over 3 years, the consensus -3% a year) and a past spike the analysts don't carry forward stop the name, while an
    upturn not yet in the record waits for it: the DCF reads the forecasts year by year whatever the type (stage 47),
    the type only names the company and chooses a cyclical's normalization. Without the consensus (fewer than
    MIN_ANALYSTS), the past alone, as before."""
    ahead = forecast_growth(f)
    if ahead is None or past is None:
        return past, ""
    return min(past, ahead), f" (the consensus's next two years: {ahead:.0%} a year)"


def priced_by_market(f: dict) -> bool:
    """A commodity producer, whose revenue is its price: Damodaran's Materials and Energy sectors less his pipelines and
    gatherers (stage 53). Those sell the passage by contract and pass the commodity's price through, so a margin that
    halves as the price and the revenue rise is no cycle (Targa: 3% in 2017 on revenue up 31%, its return on capital
    2% to 17% since); they are cyclical where their margin falls in a year of falling business, as an economy-driven
    industry is (downturn; the tankers Damodaran files with them: 中远海能's -37% in 2021)."""
    dam = f["damodaran"] or {}
    return dam.get("sector") in CYCLICAL_SECTORS and dam.get("industry") != PIPELINES


def kind_of(f: dict, k: dict, norm: float | None) -> tuple[str, str]:
    """The type and why (PLAN.md's type table; the tests' sources are cited at the constants)."""
    kind, s, t, dam = f["kind"], f["summary"], f["valuation"]["ttm"], f["damodaran"] or {}
    if kind in FINANCIAL or kind == "reit":
        return kind, f"listing type and industry: {kind}"
    rev, ebit = t["revenue"], k["ebit"]
    if rev and ebit is None:  # no profit to test: rated 不评级 (facts.unavailable)
        return "ordinary", "no operating profit in its sources: the type's tests can't run"
    if rev is None and f.get("revenue_gap"):  # unknown, not none (facts.unavailable: 不评级)
        return "ordinary", "an operating profit and no revenue in its sources: the type's tests can't run"
    if not rev or rev <= 0 or (ebit is not None and -ebit > rev):
        return "pre_revenue", "no revenue, or operating costs over twice the revenue"
    m, growing = history(f, "ebit_margin", 10), ""
    commodity = priced_by_market(f)
    cycle = (commodity or dam.get("industry") in CYCLICAL_INDUSTRIES) and len(m) >= 5 and m.min() < m.median() / 2 \
        and (commodity or downturn(f, norm or 0.0))
    if odd := one_off(f):  # one year's deal: its normal year is what the tests read
        if -odd["margin"] > 1:
            return "pre_revenue", "one year's deal after losses in every year on record; in a normal year operating costs are over twice the revenue"
        return "loss_making", "a trailing profit after losses in every year on record, on revenue that wasn't growing: one year's deal, not yet a business"
    if ebit is None or ebit <= 0:  # a cyclical at its trough: the normal year is the cycle's average margin, if positive
        if cycle and m.mean() > 0 and (commodity or (typing_growth(cycle_growth(f), f)[0] or 0.0) < FULL):
            return "cyclical", (f"a cyclical industry and a margin that fell below half its median (low {m.min():.0%}, median "
                                f"{m.median():.0%}); the trailing year is a loss, its normal year the 10-year average margin")
        return "loss_making", "an operating loss over the last twelve months"
    if dam.get("industry") == "Diversified":
        return "holding", "Damodaran's industry: diversified holding"
    if cycle:
        g, ahead = typing_growth(cycle_growth(f), f)
        if commodity or g is None or g < FULL:  # from FAST, valued in part as the growing business it is turning into
            return "cyclical", f"a cyclical industry and a margin that fell below half its median (low {m.min():.0%}, median {m.median():.0%})"
        growing = f"a cyclical industry, but revenue up {cycle_growth(f):.0%} a year across the cycle{ahead} (a growth firm, not a mature cyclical); "
    payout = payout_5y(f)  # before growth: a dividend payer's economics differ, and a fast grower is only a name (stage 38)
    if dam.get("sector") == "Utilities" or (payout and payout >= 0.6 and norm is not None and (s.get("rev_cagr_5y") or 0) < norm):
        return "income", (f"utility" if dam.get("sector") == "Utilities" else
                          f"5-year payout {payout:.0%} and revenue growth below the market's median ({norm:.1%})")
    g, ahead = typing_growth(s.get("rev_cagr_3y"), f)
    if (g or 0) >= FAST:
        return "fast_grower", growing + f"revenue up {s['rev_cagr_3y']:.0%} a year over 3 years{ahead} (Lynch's fast growers: 20-25%)"
    if ahead and (s.get("rev_cagr_3y") or 0) >= FAST:
        return "ordinary", f"revenue up {s['rev_cagr_3y']:.0%} a year over 3 years, but not ahead{ahead}: a profitable business without a special type"
    return "ordinary", "a profitable business without a special type"


def one_off(f: dict) -> dict | None:
    """A trailing year that isn't the business: an operating profit after a loss in every fiscal year on record (3 at
    least), revenue at 3 times or more its last 3 years' median, those years not growing, and no analyst forecasting a
    profit in the last year they cover (a licence fee booked at once: 加科思's 739m against 54-156m, its two analysts
    back to a loss in 2027). Damodaran normalizes a year that isn't normal ("Investment Valuation", ch. 22): its revenue
    and margin are the last 3 fiscal years' medians, and the forecast starts there. The 3 times is code's reading of a
    year out of line."""
    t, h = f["valuation"]["ttm"], [x for x in f["history"] if x.get("revenue") and x.get("ebit_margin") is not None]
    eps = (f.get("consensus") or {}).get("eps") or {}
    if len(h) < 3 or any(x["ebit_margin"] >= 0 for x in h) or (eps and (eps[max(eps)] or 0) > 0):
        return None
    ebit = sheet.operating(f["market"], t)
    rev = float(np.median([x["revenue"] for x in h[-3:]]))
    if ebit is None or ebit <= 0 or not t["revenue"] or t["revenue"] < 3 * rev or (f["summary"].get("rev_cagr_3y") or 0) > 0:
        return None
    return {"revenue": rev, "margin": float(np.median([x["ebit_margin"] for x in h[-3:]]))}


def downturn(f: dict, norm: float) -> bool:
    """A margin that fell below half its 10-year median in a year whose revenue grew less than the market's median
    company's over 5 years (`norm`, the fast-grower test's): the downturn the cyclical test looks for. Damodaran's
    cyclical firms are those whose revenues and earnings move with the economy, falling in its downturns ("Investment
    Valuation", ch. 22); a halving in a year of fast-rising revenue is a merger's accounting or a young firm's ramp
    (Broadcom's -3% in FY2016, the Avago-Broadcom merger year, revenue +94%), not the cycle (NVIDIA's FY2023, revenue
    flat, and Micron's FY2023, -49%, are). For the economy-driven industries only: a commodity producer's margin also
    halves when its input's price rises (a refiner's squeeze), its cycle all the same."""
    h = [(x.get("revenue"), x.get("ebit_margin")) for x in f["history"]][-11:]
    half = history(f, "ebit_margin", 10).median() / 2
    return any(r is not None and p and e is not None and e < half and r / p - 1 < norm for (p, _), (r, e) in zip(h, h[1:]))


def cycle_growth(f: dict) -> float | None:
    """Revenue growth across a cycle: the last 5 fiscal years' average revenue over the 5 before's, a year (Damodaran:
    a cycle is "between 5 and 10 years"; averages, so one year's price spike doesn't set it: Micron's FY2026 revenue,
    4 times FY2025's, gives 15% a year, NVIDIA's 52%). Normalizing is "most appropriate for cyclical firms in mature
    businesses" ("Investment Valuation", ch. 22): a company in an economy-driven cyclical industry growing as fast as
    Lynch's fast growers across the cycle is typed by its growth (its own margin median then carries the cycle, as
    Damodaran values NVIDIA). A commodity producer's revenue is its price ("Ups and Downs", 2009: commodity companies
    are normalized on the price), so Materials and Energy stay cyclical whatever their revenue did (lithium's 2021-23
    price put 赣锋锂业 at 41% a year). With 6-9 years, the two halves of them (3 or 4 years each, a year apart from the
    centre of one to the other's per year counted: a young chip maker isn't a mature business either); None with
    fewer than 6."""
    r = history(f, "revenue", 10)
    half = len(r) // 2
    if half < 3 or not r.head(half).mean() > 0:
        return None
    return float((r.tail(half).mean() / r.head(half).mean()) ** (1 / (len(r) - half)) - 1)


def cycle_share(f: dict) -> float:
    """How much of a cyclical is valued as the growing business it is turning into (the rest on its normal year):
    `growing` of its revenue growth across the cycle, so nothing steps where kind_of stops normalizing it (FULL).
    Damodaran normalizes "cyclical firms in mature businesses" (ch. 22). 0 for a commodity producer, whose revenue is its
    price."""
    return 0.0 if priced_by_market(f) else growing(typing_growth(cycle_growth(f), f)[0])


def payout_5y(f: dict) -> float | None:
    """Dividends over profit across the last 5 fiscal years (dividends per share on today's basis x shares)."""
    h = f["history"][-5:]
    paid, ni = [x["dps"] * x["shares"] for x in h if x.get("dps") is not None and x.get("shares")], sum(x["ni"] or 0 for x in h)
    return sum(paid) / ni if len(paid) == 5 and ni > 0 else None


PAID = {"cn": 0.64, "us": 0.07, "hk": 0.41}  # how much of the gap between a company's dividend and its usual share of
# the year's profit it closes in a year: the medians of 2,074, 1,993 and 820 company-years (backtest/forecast.py `dividends`)


def usual_dividend(f: dict, k: dict, cons: dict) -> float:
    """The next 12 months' consensus EPS x the 5-year payout (at most all of it; Damodaran's expected dividends), per share
    in the quote currency: the dividend the dividend model values, as what a company keeps beyond it is the holder's too.
    What it pays now (facts.indicated in the US, else the trailing year's) where there is no such share: a REIT (its payout of GAAP profit is meaningless; its consensus
    is FFO), no forecast or no payout."""
    payout = payout_5y(f)
    if f["kind"] == "reit" or not cons.get("ntm_eps") or payout is None:
        return f["valuation"]["dps_rate"] or 0.0
    return max(cons["ntm_eps"], 0.0) * min(payout, 1.0) / k["fx"]


def next_dividend(f: dict, k: dict, cons: dict) -> float:
    """The dividend a holder can expect over the next 12 months: the last one, moved toward the usual one by what
    companies on its market move in a year (PAID). Companies smooth their dividends (Lintner 1956); until stage 53 the
    whole gap was closed at once, so CVS, paying 2.66, read 4.92. The last one is the last fiscal year's on an A share
    (its interim and final move around the year), as measured; in the US what it pays now (facts.indicated), else the
    trailing year's."""
    last = f["valuation"]["dps_rate"] or 0.0
    if f["kind"] == "reit" or not cons.get("ntm_eps") or payout_5y(f) is None:
        return last
    last = f["history"][-1]["dps"] if f["market"] == "cn" else last
    return last + PAID[f["market"]] * (usual_dividend(f, k, cons) - last)


def book_growth(k: dict, g_end: float) -> list[float]:
    """What a business grows by without a forecast of its own, year by year: its economy's growth ahead (growth.books)
    to year 5, then in equal steps to stable growth by year 10."""
    b0 = k.get("base_growth") if k.get("base_growth") is not None else g_end
    return [b0] * CONVERGENCE + [b0 + (g_end - b0) * j / (dcf.YEARS - CONVERGENCE) for j in range(1, dcf.YEARS - CONVERGENCE + 1)]


def dividends(paid: float, eps: list[float], growth: list[float]) -> list[float]:
    """Ten years' dividends per share (stage 51): in the consensus years the same share of each year's forecast profit
    as next year's dividend is of next year's, and after them growing as the book model's equity does (`growth`:
    book_growth). A dividend above next year's profit stays flat until the profit covers it, and falls with it. The
    consensus's growth rate had been carried on to year 5, so one year's rebound was counted five times: Weyerhaeuser's
    profit of 0.24 a share forecast at 0.69 a year later grew its 0.84 dividend 182% a year, 35 times its price."""
    ahead = []
    for e in eps:
        if not e > 0:  # no profit to pay it from in a later forecast year: the years before it are the forecast
            break
        ahead.append(e)
    if not ahead:
        return dcf.grown(paid, growth[1:])
    share = min(paid / ahead[0], 1.0)
    out = [paid] + [max(share * e, paid * min(e / ahead[0], 1.0)) for e in ahead[1:]]
    return out[:-1] + dcf.grown(out[-1], growth[len(out):])


def normal(f: dict, k: dict) -> dict | None:
    """A cyclical's normal year (stage 18), Damodaran's normalization by scaled averages ("Investment Valuation", ch.
    22): "average the firm's return on investment or profit margins over prior periods ... a firm with an average
    return on capital of 12 percent over prior periods and a current capital invested of $1,000 million would have
    normalized operating income of $120 million". The margin variant applies it to today's revenue, which for a firm
    whose revenue moves with its price (his commodity companies, normalized on the price first; memory makers) is
    itself the cycle: Micron's FY2027 consensus revenue is 7 times FY2025's. So capital, which a price spike doesn't
    inflate: the 10-year average pre-tax return on operating capital (equity + debt - cash - the non-operating assets
    the bridge values apart) x that capital today. Its revenue is that profit at the 10-year
    average margin, so new capital earns the normal return (sales to capital = normal revenue / capital: "we also have
    to normalize return on capital, reinvestment", Damodaran, "Ups and Downs", 2009). The average is the cycle's whole
    operating profit over its whole capital (stage 51), as his industry averages are totals over totals, so a year
    counts by the capital it was earned on: the mean of ten yearly ratios gave 兖矿能源's 2019 (a return of 114% on
    14bn of capital, its debt barely recorded) the weight of 2025's 11% on 159bn, and its normal year came out above
    its best year on record. The capital is without acquired goodwill on both sides (organic, stage 53), as the moat and
    every other company's sales to capital read it since stage 49b: Baker Hughes' return on the goodwill of its merger
    with GE's oil business set the growth of a business that buys none. Without 5 years' returns or with no capital today, the margin variant on the trailing
    revenue. None when the cycle's average margin is a loss."""
    margin, rev0 = history(f, "ebit_margin", 10).mean(), f["valuation"]["ttm"]["revenue"]
    if not margin > 0:
        return None
    seen = [x for x in f["history"][-10:] if x.get("ebit_margin") is not None and x.get("revenue") and x.get("equity") is not None]
    whole = capital_now(f, k)
    net = whole - (f["history"][-1].get("goodwill") or 0.0) - (f["history"][-1].get("bought_net") or 0.0) if f["history"] else whole
    for capital_of, now in ((organic, net), (capital, whole)):
        years = [(x["ebit_margin"] * x["revenue"], c) for x in seen if (c := capital_of(f, x)) > 0]
        roc = sum(e for e, _ in years) / sum(c for _, c in years) if years else 0.0
        if len(years) >= MOAT_YEARS and now > 0 and roc > 0:
            break
    if len(years) < MOAT_YEARS or now <= 0 or roc <= 0:
        return {"source": "10-year average margin x trailing revenue", "margin": float(margin), "revenue": rev0,
                "ebit": rev0 * margin, "roc": None, "capital": None, "years": len(years)}
    ebit = roc * now
    return {"source": "10-year average return on capital x today's capital", "margin": float(margin),
            "revenue": ebit / margin, "ebit": ebit, "roc": roc, "capital": now, "years": len(years)}


def latest_growth(f: dict) -> float | None:
    """The latest trend: the latest period's revenue on the same months a year before (the US: the last twelve
    months'), else the last fiscal year's growth. Not the past three years' (V4: Novo Nordisk, 20% a year over three
    and 6% in the latest)."""
    x, r = f.get("latest") or {}, [h.get("revenue") for h in f["history"][-2:]]
    if (x.get("revenue") or 0) > 0 and (x.get("revenue_prior") or 0) > 0:
        return x["revenue"] / x["revenue_prior"] - 1
    return r[1] / r[0] - 1 if len(r) == 2 and all((v or 0) > 0 for v in r) else None


def consensus_growth(f: dict, cons: dict) -> list[float]:
    """Revenue growth in each 12-month window both the revenue and the profit consensus cover: a margin needs both, so
    a window past the revenue forecasts ends them (NVIDIA's second year put 50% more profit on base-rate revenue, a 79%
    margin)."""
    out, last = [], f["valuation"]["ttm"]["revenue"]
    for _, r in zip(cons["eps"], cons["revenue"]):
        if not r or last <= 0:
            break
        out.append(r / last - 1)
        last = r
    return out


def handover(f: dict, k: dict, kind: str, cons: dict) -> tuple[float, float | None, int]:
    """Where the comparable companies' paths take over (growth.group): the revenue there, its growth that year and how
    many years ahead that is. After the consensus years, at their last one's growth; without any, today at the latest
    trend. A cyclical starts from its normal year and a one-off year from the business's own (one_off), matched on size
    alone: their latest growth is the cycle's or the deal's ("double counting growth, once by normalizing earnings and
    again by using a higher growth rate", Damodaran, "Ups and Downs")."""
    if kind == "cyclical" and (nm := normal(f, k)):
        return nm["revenue"], None, 0
    if kind == "loss_making" and (odd := one_off(f)):
        return odd["revenue"], None, 0
    rev, growth = f["valuation"]["ttm"]["revenue"], consensus_growth(f, cons)
    if not growth:
        return rev, latest_growth(f), 0
    return rev * math.prod(1 + g for g in growth), growth[-1], len(growth)


def growth_path(f: dict, cons: dict, rev0: float, g_term: float, start: float | None, windows: list[float] = ()) -> tuple[list[float], dict]:
    """The ten years' revenue growth (PLAN.md "Forecast"): every forecast fiscal year (forecasts.revenue_years,
    profit_years), then the economy's growth, in equal steps to the stable rate by the tenth fiscal year from the
    trailing figures' end, plus what is left of the last forecast year's gap over it: the share companies whose growth
    had lasted as long kept 1, 2... years on (growth.persistence, spell; stage 51: equal steps from that year's growth
    had put a fast grower's revenue eight years on at 2.7-4 times what such companies reached). Read off in 12-month
    windows by their months (forecasts.forward), so a fiscal year that covers part of a window counts. Without a
    forecast of the year in progress, from `start` (the latest trend; a normal year's: its economy's growth) in the
    windows themselves, after the consensus `windows` where there are any."""
    fy, years = cons.get("fiscal") or {}, {y: v for y, v in (cons.get("revenue_years") or {}).items() if v and v > 0}
    area, a, run, y = growth_model.AREA[f["market"]], ahead(f), [], fy.get("first")
    while y is not None and str(y) in years:
        run.append(str(y))
        y += 1
    rows = [x for x in f["history"] if x.get("revenue") and x.get("period")]
    month = fy.get("month") or (int(rows[-1]["period"][5:7]) if rows else 12)
    known = {forecasts.label(forecasts.fiscal(x["period"]), month): x["revenue"] for x in rows}  # reported fiscal years

    def later(g0: float, n: int, last: int) -> tuple[list[float], int]:
        spell = growth_model.spell(area, known | {int(x): years[x] for x in run}, last)
        left = growth_model.persistence(area)["above" if g0 >= a else "below"][spell - 1]
        steps, gap = max(dcf.YEARS - n, 1), math.log1p(max(g0, -0.95)) - math.log1p(a)
        return [(1 + a + (g_term - a) * min(t / steps, 1.0)) * math.exp(left[min(t, len(left)) - 1] * gap) - 1
                for t in range(1, dcf.YEARS + 2)], spell

    g0 = (years[run[-1]] / years[run[-2]] - 1) if len(run) >= 2 else fy.get("growth") if run else None
    if g0 is None:
        n = len(windows)
        g = windows[-1] if windows else g_term if start is None else start
        rest, spell = later(g, n, max(known, default=0))
        return list(windows) + rest[:dcf.YEARS - n], {"from": "windows" if windows else "trend", "start": g, "years": {}, "spell": spell}
    table, last, n = {x: years[x] for x in run}, int(run[-1]), len(run)
    rest, spell = later(g0, n, last)
    for x in range(last + 1, fy["first"] + dcf.YEARS + 1):  # the tenth window ends in the eleventh fiscal year at most
        table[str(x)] = table[str(x - 1)] * (1 + rest[x - last - 1])
    base = date.fromisoformat(cons["from"])
    rows = [rev0] + [forecasts.forward(table, fy["month"], base, 12 * i, fy["shape"]) for i in range(dcf.YEARS)]
    return [b / a_ - 1 for a_, b in zip(rows, rows[1:])], {"from": "forecast", "start": g0, "years": {x: table[x] for x in run},
                                                           "fiscal_years": n, "spell": spell}


def capped(growth: list[float], fixed: int, most: list[float] | None) -> list[float]:
    """The growth after the consensus windows held so revenue never outgrows the limits (growth.limits: the fastest
    company that large over those years, the largest share of world output on file; `most` from where the windows end).
    A path the analysts' own years took past a limit grows from there no faster than the limit's line, never cut back
    to it: Amazon, the record holder, forecast past its own record share, would otherwise shrink 30% in a year."""
    out, grown = list(growth), 1.0
    for j, t in enumerate(range(fixed, dcf.YEARS)):
        if not most or j >= len(most):
            break
        i = max(j, 1) if len(most) > 1 else 0  # the line's own growth over the year (its first year's: the next one's)
        line = most[i] / most[i - 1] if i else 1.0
        new = min(grown * (1 + out[t]), max(most[j], grown * line))
        out[t], grown = new / grown - 1, new
    return out


RELEASED = (0.68, 0.60, 0.53, 0.50, 0.44, 0.41, 0.37, 0.36, 0.35, 0.35)  # net investment's share of revenue 1-10 years
# on, over its typical year's, where growth came in slower than the record's: the medians of 696 A-share companies from 29
# start years (backtest/forecast.py `invested`; the US 0.60, 0.44, 0.37, 0.24 and HK 0.59, 0.56, 0.52, 0.45, 0.45, the
# years their statements measure)


def released(f: dict) -> dict | None:
    """What its own record says it goes on investing: net investment, the change in invested capital without goodwill
    (organic: capital spending less depreciation, working capital, and acquisitions' assets other than goodwill, as
    booked; stage 49b) over revenue, in each of its last MOAT_YEARS fiscal years; `start`, their median, as the sales to
    capital beside it (stage 51: what a typical year takes, so a purchase counts where it recurs); `record`, the share of
    revenue in each forecast year: `start` times the share companies' records kept (RELEASED; stage 53), nothing
    after a record of shrinking capital (such companies went on to invest 3% of revenue in CN and HK and 1.5% in the US,
    the medians: 速腾聚创's was its preferred shares before its listing). The DCF reinvests the mean of it and of what
    the growth needs (dcf.fcff).
    Spending goes on after growth slows (stage 47: US capital spending over revenue stayed at 1.0 to 1.15 times the year
    before's), and the depreciation on what it built catches up with it, so net investment falls. Stage 47 held the net
    share itself up, less the company's own largest one-year fall, which says nothing about the years after: companies
    without a fall on record kept 0.77, 0.62, 0.53 and 0.50 too, and were forecast to put a typical year's share into new
    capital for ever (联影医疗 18% of revenue at 1% growth, its cash flow negative in every year). None with fewer years."""
    h = [x for x in f["history"][-(MOAT_YEARS + 2):] if x.get("revenue") and x.get("equity") is not None and x.get("period")]
    rows = [(int(b["period"][:4]), (organic(f, b) - organic(f, a)) / b["revenue"]) for a, b in zip(h, h[1:])
            if int(b["period"][:4]) - int(a["period"][:4]) == 1]
    if len(rows) < MOAT_YEARS:
        return None
    years, share = zip(*rows[-MOAT_YEARS:])
    start = float(np.median(share))
    return {"start": start, "record": [max(start, 0.0) * x for x in RELEASED], "shares": list(share), "years": list(years)}


def young_share(own: pd.Series, m0: float) -> float:
    """How much of the long-run margin is its closest profitable companies' rather than its own 8-year median's: all of
    it with under 5 reported years or a median of 0 or less; a trailing loss in proportion, all of it at fade.MIN_GAP (3
    points: less is noise). Until stage 38 the type names did this in steps: any trailing loss, and any loss year on
    record from 20% growth. Measured (backtest/growth.py `losses`, CN and HK): after a loss of 3 points or more the peers'
    margin predicts the later one better, after a smaller one the company's own does, and after a past loss year its own
    does at every growth rate in CN (HK doesn't settle it), so growth no longer counts."""
    if len(own) < MOAT_YEARS or own.median() <= 0:
        return 1.0
    return min(max(-m0 / fade.MIN_GAP, 0.0), 1.0)


def paths(f: dict, k: dict, kind: str, cons: dict, g_term: float, c: dict | None = None) -> dict:
    """Ten years of revenue growth and margins: the consensus years first (consensus_growth), their operating income
    from the consensus profit (consensus_ebit). Then (PLAN.md "Forecast"):
    - Growth (stage 38): the comparable companies' mean revenue by year (`c`: growth.group, from handover), the centre of
      the paths the value is the mean over (comparables.spread).
    - Margin: towards the company's own 8-year median as the market's history says gaps of this size that have lasted
      this long close, above and below the median apart (k["margin_fade"], stage 37: fade.margin_fade, fade.kept; its
      size after the marginal tax, as the history's are net margins; the years it has lasted are reported ones), or to
      the closest profitable companies' by year 5 (the Ginzu's default), or both in proportion (young_share). A
      cyclical's is its 10-year average (normalized earnings after the years the consensus sees); where that is a loss,
      the rule above (stage 51: Uber's -21%, its years as a young firm, had stood for ever)."""
    t = f["valuation"]["ttm"]
    rev0, ebit0, eps0 = t["revenue"], k["ebit"], cons.get("eps0")
    m0, odd = ebit0 / rev0, one_off(f) if kind == "loss_making" else None
    if odd:  # the trailing year was a one-off: the forecast starts from the normal year's revenue and margin
        rev0, m0 = odd["revenue"], odd["margin"]
    growth = [] if odd else consensus_growth(f, cons)
    windows = list(zip(cons["eps"], cons["revenue"]))[:len(growth)]
    margin = [consensus_ebit(f, k, cons, e) / r for e, r in windows]
    check = [ebit0 * e / eps0 / r if eps0 and eps0 > 0 and e > 0 else None for e, r in windows]  # EPS growth's: a check
    fixed = len(growth)
    nm = normal(f, k) if kind == "cyclical" else None
    if nm:  # the consensus years as earned, then the normal year on the comparable companies' growth
        earned, r = [], rev0
        for g_, m_ in zip(growth, margin):
            r *= 1 + g_
            earned.append((r, r * m_))
        g, how = growth_path(f, {}, nm["revenue"], g_term, ahead(f))
        shown, _ = growth_path(f, cons, rev0, g_term, latest_growth(f), growth)  # the revenue ahead as any other company's:
        # the normal year's is what its profit comes to at the average margin, no forecast (stage 53: 兖矿能源's page read
        # it as 11.9% a year)
        return {"growth": capped(g, 0, (c or {}).get("most")), "growth_how": how, "ebit0": ebit0,
                "revenue_ahead": dcf.grown(rev0 * (1 + shown[0]), shown[1:]), "margin": [nm["margin"]] * dcf.YEARS, "target_margin": nm["margin"],
                "consensus_years": fixed, "revenue0": nm["revenue"], "earned": earned, "normal": nm, "margin_source": "10-year average",
                "eps_check": check, "young": 0.0, "sales_to_capital": nm["revenue"] / nm["capital"] if nm["capital"] else None}
    rows = line_rows(f, k, "ebit_margin", 8)
    own, n = rows.dropna(), len(margin)
    if not margin:  # no consensus: the trailing margin is year 1's, as the fade's first
        margin, n = [m0], 1
    last = margin[-1]
    linear = lambda to: [to if t_ >= CONVERGENCE else last + (to - last) * (t_ - n) / (CONVERGENCE - n)
                         for t_ in range(n + 1, dcf.YEARS + 1)]  # n stays under CONVERGENCE: 4 fiscal years at most
    young = young_share(own, m0)  # a cyclical whose cycle averages a loss too: it has no normal year of its own (stage 51)
    peers, gap, spell = k.get("mature_margin") or k["ind_margin"], None, None
    if young >= 1:
        target, rest = peers, linear(peers)
    else:
        target, net = float(own.median()), 1 - (k.get("tax_marginal") or 0.0)  # the history's gaps are net margins': this
        side, gap = "above" if last > target else "below", last - target  # one's size after tax
        spell = fade.spell(rows * net, target * net, side)
        rest = [target + gap * x for x in fade.kept(k["margin_fade"][side], gap * net, spell, dcf.YEARS - n)]
        if young:
            rest = [(1 - young) * mine + young * theirs for mine, theirs in zip(rest, linear(peers))]
            target = (1 - young) * target + young * peers
    g, how = growth_path(f, {} if odd else cons, rev0, g_term, ahead(f) if odd else latest_growth(f), growth)
    return {"growth": capped(g, fixed, (c or {}).get("most")), "growth_how": how, "released": released(f),
            "margin": margin + rest, "target_margin": target, "margin_gap": gap, "margin_spell": spell,
            "margin_peers": k.get("peers") if young and k.get("mature_margin") is not None else None,
            "margin_quartiles": k.get("mature_quartiles") if young else None, "consensus_years": fixed,
            "fixed_years": fixed, "eps_check": check, "young": young, "margin_source": margin_source(k, young),
            **({"revenue0": rev0, "one_off": True} if odd else {})}


def ahead(f: dict) -> float:
    """A normal year's growth (a cyclical's, a one-off year's business): its economy's growth ahead (the IMF's, as the
    comparable paths' today's money), as a mature business grows; normalizing and then adding the cycle's growth counts it
    twice (Damodaran, "Ups and Downs")."""
    return growth_model.economy(growth_model.AREA[f["market"]])["ahead"]


def margin_source(k: dict, young: float) -> str:
    if young >= 1:
        return "closest profitable companies' median" if k.get("mature_margin") else "industry"
    return BLEND if young else "other line's 8-year median" if k.get("long_line") else "own 8-year median"


def consensus_ebit(f: dict, k: dict, cons: dict, eps: float) -> float:
    """A consensus window's operating income from its profit (stage 23; Damodaran: operating growth from revenue and
    margin, not from EPS, which buybacks, interest and investment gains move): net income = the consensus EPS x
    today's shares, less the basis gap (an adjusted consensus back to reported terms, consensus_years), taken back to
    operating income through the trailing year's own bridge: grossed up for the minorities' part of the profit and at
    its effective tax rate (as the DCF's first years tax it; a loss isn't grossed up) and its net interest and non-operating income (EBIT less pretax profit)
    held at their amounts. A turn to profit is kept whatever the trailing EPS (摩尔线程: trailing -0.51, the first
    window's 1.05)."""
    t = f["valuation"]["ttm"]
    ni = eps * k["shares"] - (cons.get("basis_gap") or 0.0)
    bought = k.get("bought") or 0.0
    bridge = k["ebit"] - bought - t["pretax"] if t.get("pretax") is not None else 0.0
    ours = ni / (1 - k.get("outside", 0.0)) if ni > 0 else ni
    before = ours + bought * (1 - (k.get("tax_marginal") or 0.0))  # the profit before it, and tax_effective before it too
    return (before / (1 - (k.get("tax_effective") or 0.0)) if before > 0 else before) + bridge


def capital_now(f: dict, k: dict) -> float:
    """Today's invested capital on one balance sheet: a US filer's equity is its latest 10-Q's, its cash, debt and
    stakes its 10-K's, whose year end then gives the equity too (NVIDIA's cash earned since counted as capital). The
    equity is the parent's, with its preferred stock and perpetuals, as each history year's is (book_common leaves them
    out)."""
    v = f["valuation"]
    equity = (v["book_common"] or 0.0) + k.get("pref", 0.0)  # the preferred stock and perpetuals fund the assets too
    if (f.get("latest") or {}).get("period") != v["balance"].get("period"):
        equity = next((x["equity"] for x in f["history"] if x["period"] == v["balance"]["period"] and x.get("equity")), equity)
    return capital(f, {"equity": equity, "minority": k["minority"], "debt": k["debt"], "cash": k["cash"], "nonop": k["nonop"]})


BLEND = "own 8-year median and closest companies, in proportion"  # paths' margin source between the two


def sales_to_capital(f: dict, k: dict, young: float = 0.0) -> tuple[float, str]:
    """Revenue over invested capital less goodwill (organic, stage 49b: equity + debt - cash - the stakes valued apart,
    whose revenue isn't in revenue, - goodwill), its 5-year median when invested capital is positive in at least 3 of
    them; else the industry's. The part of a company's long-run margin that is mature peers' (`young`, young_share)
    takes its industry's (stage 23: Damodaran's young-firm default, the Ginzu's and "Valuing Young, Start-up and Growth
    Companies", 2009): capital built while revenue was small doesn't set a mature firm's needs, and own capital beside
    peers' margin made growth destroy value (摩尔线程: own 0.32 x 18.1% x 75% = 4.3% on new capital against a 6.8%
    cost). In between, the capital a unit of revenue takes is in proportion."""
    ind, line = k.get("ind_sales_to_capital"), k.get("long_line") or {}
    if young >= 1 and ind:
        return ind, "industry (its long-run margin is mature peers')"
    own = line.get("s2c") or own_s2c(f)
    if not own:
        return ind, "industry"
    source = f"its {line['market'].upper()} line's 5-year median" if line.get("s2c") else "own 5-year median"
    if young and ind:
        return 1 / ((1 - young) / own + young / ind), f"{source} and the industry's, in proportion"
    return own, source


REGULATED = ("Utility (General)", "Utility (Water)")  # Damodaran's rate-regulated industries: the rule without SEC's tag


def rate_regulated(f: dict) -> bool:
    """A US company whose rates are rate-of-return regulated (stage 49c): in Damodaran's Utilities sector, or one of his
    gas pipelines (stage 51: Hope, the case behind the rule, was a natural-gas company's; Williams' DCF read 0.01 of its
    price beside Kinder Morgan's dividend model at 0.89), and, where the fact sheet has SEC's answer (facts: us.rate_regulated, ASC 980's balances in its 10-K), by that answer; without it
    (a sheet built before stage 49c, a 20-F filer), his two regulated industries (stage 49b's rule). His Power mixes
    rate-regulated utilities (Southern, Duke, Edison) with merchant generators (Constellation, Vistra, NRG, Talen) whose
    prices are the market's: ASC 980 tells them apart (the generators tag no regulatory balance). US only: China's
    generators sell at benchmark tariffs, not an allowed return, and Hong Kong's Scheme of Control permits a return on
    fixed assets that isn't a cost of capital; their own record is kept."""
    dam = f.get("damodaran") or {}
    if (dam.get("sector") != "Utilities" and dam.get("industry") != PIPELINES) or country_of(f) != "United States":
        return False
    return bool(f["regulated"]) if f.get("regulated") is not None else dam.get("industry") in REGULATED


def regulated(f: dict, k: dict, path: dict) -> float | None:
    """A rate-regulated utility's sales to capital (stage 49b; which utilities: rate_regulated): the one at which new
    capital earns the cost of capital, margin x sales to capital x (1 - tax) = WACC, at the path's long-run margin.
    Rate-of-return regulation sets the allowed return at the cost of capital (Bluefield 1923, Hope Natural Gas 1944: a
    return "commensurate with returns on investments in other enterprises having corresponding risks"), so a regulated
    utility's growth neither adds value nor destroys it. Its own record can't say this: Dominion's 0.225 at a 23.5% margin
    gives new capital 4.2% against a 7.2% cost, and growth made the operations worth less than the debt. None for a
    margin of 0 or less."""
    margin = path["margin"][-1]
    if not rate_regulated(f) or not margin > 0:
        return None
    return k["wacc"] / (margin * (1 - k["tax_stable"]))


def own_s2c(f: dict) -> float | None:
    """The 5-year median of revenue over invested capital without goodwill (organic, stage 49b), with at least 3 years
    of positive capital; else with goodwill (stage 47's measure): a business whose capital without goodwill is negative
    runs on its customers' money and needs little capital, which the industry's average misreads (Live Nation: its
    prepaid tickets, the industry's 1.39 at its 3% margin made growth destroy value)."""
    for capital_of in (organic, capital):
        s2c = [x["revenue"] / ic for x in f["history"][-5:] if x.get("revenue") and x.get("equity") is not None
               and (ic := capital_of(f, x)) > 0]
        if len(s2c) >= 3:
            return float(np.median(s2c))
    return None


def moat(series: pd.Series, cost: float, stable: float, keep: float) -> dict:
    """The graded moat (Morningstar's excess-return period, measured): how long the return (on capital; financials:
    on equity) beat the company's cost (`track`: the share of its last 10 years, at least 5 needed) and how far (`edge`:
    its median over the stable cost) give the expected excess today, track x edge (a track is the frequency of excess
    years, the odds they go on); it fades by the market's measured annual share kept (`keep`, fade.excess_keep), so the
    return on new capital in stable year j (year 10 + j) is stable + track x edge x keep^(10 + j), for at most
    Morningstar's 15-year stage II, then the cost of capital (its stage III). `start`: the return in year 10, where the
    explicit years end."""
    if len(series) < MOAT_YEARS or series.median() <= stable or not (series > cost).any():
        return {"track": float((series > cost).mean()) if len(series) else None, "edge": None, "keep": keep,
                "start": stable, "ronic": [], "years": 0, "moat": False, "n": len(series)}
    track, edge = float((series > cost).mean()), float(series.median() - stable)
    return faded(track, edge, keep, stable) | {"n": len(series)}  # n: the years read (the Buy case, stage 51)


def faded(track: float, edge: float, keep: float, stable: float) -> dict:
    ronic = [stable + track * edge * keep ** (dcf.YEARS + j) for j in range(1, STAGE2 + 1)]
    return {"track": track, "edge": edge, "keep": keep, "start": stable + track * edge * keep ** dcf.YEARS,
            "ronic": ronic, "years": STAGE2, "moat": True, "stable": stable}


def moat_case(m: dict, case: str | None) -> dict:
    """The moat in a scenario (stage 18): "off", the excess returns end with the explicit years (Morningstar's no-moat
    stage II of about a year); "on", they last as long as the edge allows (a track of 1: the odds that they go on
    come true); else as graded."""
    if case == "off" and m["moat"]:
        return m | {"start": m["stable"], "ronic": [], "years": 0, "moat": False}
    if case == "on" and m["moat"]:
        return faded(1.0, m["edge"], m["keep"], m["stable"])
    return m


def dcf_value(f: dict, k: dict, path: dict, s2c: float, ronic: list[float], cost_shift=0.0, g_term=None) -> tuple[float, dict]:
    g = k["g"] if g_term is None else g_term
    cost = dcf.steps(k["wacc"] + cost_shift, k["stable_wacc"] + cost_shift)
    x = path.get("released")
    res = dcf.fcff(path.get("revenue0") or f["valuation"]["ttm"]["revenue"], path["growth"], path["margin"],
                   dcf.steps(k["tax_effective"], k["tax_stable"]), [s2c] * dcf.YEARS, cost, g,
                   k["stable_wacc"] + cost_shift, [r + cost_shift for r in ronic], k["tax_stable"], earned=path.get("earned"),
                   record=x["record"] if x else None, start=path.get("ebit0"))
    equity = dcf.equity_value(res["operating"], k["debt"], k["cash"], k["nonop"], pref=k["pref"], outside=k["outside"])
    return equity / k["shares"] / k["fx"], res


DRUGS = ("Drugs (Pharmaceutical)", "Drugs (Biotechnology)")  # Damodaran's industries for drug makers (stage 49 (i))
DRUG_WORDS = ("Pharmaceutical", "Biological Products", "制药", "中药", "生物制品", "药品")  # the sheet's own industry's


def drug_maker(f: dict) -> bool:
    """A drug maker by Damodaran's industry, or for a listing he doesn't classify (an ADR he lists under its home ticker:
    Novo Nordisk) by the sheet's own industry (Nasdaq's SIC names, Eastmoney's): page 1 says what the general model can't
    see until stage 54 (a drug's volume against its price, its exclusivity, the pipeline; PLAN.md "Data sources", "Drug
    makers")."""
    dam = (f.get("damodaran") or {}).get("industry")
    return dam in DRUGS if dam else any(w in (f.get("industry") or "") for w in DRUG_WORDS)
