"""Stage 39: the discount rate from published figures, its published range, and a stock against its market (PLAN.md
"Valuation and target price" and "Rating"; research/value.py, damodaran.py, market.py)."""

import json
import os
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from stockreport.fetch import eastmoney
from stockreport.research import compare, damodaran, dcf, fade, growth, judge, market, rating, value

DAY = date(2026, 12, 1)
PAGE = """<p><strong>Implied ERP on December 1, 2026 </strong>= 4.62<span class="x">% (Trailing 12 month, with adjusted payout);
 3.97% (Trailing 12 month cash yield); 6.08% (Average CF yield last 10 years); 3.58% (Net cash yield); 3.55% (Normalized
 Earnings &amp; Payout)</span> (with the US treasury rate of 4.96% used as the riskfree rate in US dollars)</p>
<p><strong>Implied ERP in previous month</strong> = 4.41% (Trailing 12 month, with adjusted payout); 3.79% (Trailing 12 month
 cash yield) (with the US treasury rate of 4.94% used as the riskfree rate in US dollars)</p>"""
COUNTRIES = {"United States": {"default_spread": 0.0023, "erp": 0.0446, "crp": 0.0023},
             "China": {"default_spread": 0.0060, "erp": 0.0514, "crp": 0.0091},
             "Hong Kong": {"default_spread": 0.0051, "erp": 0.0501, "crp": 0.0078},
             "Taiwan": {"default_spread": 0.0051, "erp": 0.0501, "crp": 0.0078}}
SPREADS = [{"low": -1e5, "high": 0.2, "rating": "D2/D", "spread": 0.19}, {"low": 2.5, "high": 3.0, "rating": "Baa2/BBB", "spread": 0.0111},
           {"low": 8.5, "high": 1e5, "rating": "Aaa/AAA", "spread": 0.004}]


# ---------------------------------------------------------------- the premium

def test_the_home_pages_premium_is_this_months_with_its_range():
    got = damodaran.premium(PAGE)
    assert got["date"] == "2026-12-01" and got["erp"] == pytest.approx(0.0462)  # not last month's 4.41%
    assert got["low"] == pytest.approx(0.0355) and got["high"] == pytest.approx(0.0608)  # the five measures he gives
    assert got["treasury"] == pytest.approx(0.0496) and got["low"] <= got["erp"] <= got["high"]
    for broken in ("", PAGE.replace("Implied ERP on", "ERP on"), PAGE.replace("Trailing 12 month, with adjusted payout", "other", 1),
                   PAGE.replace("= 4.62", "= 46.2")):  # a page that changed gives an error, never a guess
        with pytest.raises(ValueError):
            damodaran.premium(broken)


@pytest.fixture
def folder(tmp_path, monkeypatch):
    monkeypatch.setattr(damodaran, "FOLDER", tmp_path)
    monkeypatch.setattr(damodaran, "PREMIUM", tmp_path / "premium.csv")
    monkeypatch.setattr(damodaran, "country", lambda name: COUNTRIES.get(name, {}))
    (tmp_path / "fetched.txt").write_text("2026-11-08")
    return tmp_path


def test_the_premium_is_read_once_a_month_and_at_most_once_a_day(folder, monkeypatch):
    calls = []

    class Http:
        def __init__(self, **kw): ...

        def get(self, url):
            calls.append(url)
            return type("R", (), {"text": PAGE})()
    monkeypatch.setattr(damodaran, "Http", Http)
    assert damodaran.mature() == {"erp": pytest.approx(0.0423), "low": None, "high": None, "date": "2026-01", "monthly": False}
    assert damodaran.update_premium(DAY) and calls == [damodaran.HOME]
    assert damodaran.mature()["erp"] == pytest.approx(0.0462) and damodaran.mature()["monthly"]
    assert not damodaran.update_premium(date(2026, 12, 20)) and len(calls) == 1  # this month's is saved
    assert not damodaran.update_premium(date(2027, 1, 2)) and len(calls) == 2  # the page still has December's: not saved twice
    assert not damodaran.update_premium(date(2027, 1, 2)) and len(calls) == 2  # tried today
    assert len(pd.read_csv(folder / "premium.csv")) == 1 and damodaran.mature()["date"] == "2026-12-01"


def test_a_page_that_cant_be_read_keeps_the_saved_premium(folder, monkeypatch):
    class Http:
        def __init__(self, **kw): ...

        def get(self, url):
            return type("R", (), {"text": "<p>moved</p>"})()
    monkeypatch.setattr(damodaran, "Http", Http)
    with pytest.raises(ValueError):
        damodaran.update_premium(DAY)
    assert damodaran.mature()["erp"] == pytest.approx(0.0423)  # the January table's, said by its date


# ---------------------------------------------------------------- the rate

@pytest.fixture
def rates(monkeypatch):
    yields = {"us": 0.0485, "cn": 0.0160, "hk": 0.0384}
    monkeypatch.setattr(value, "yield_of", lambda cur: (yields[value.RATE_OF[cur]], "2026-11-27", None) if cur in value.RATE_OF
                        else (yields["us"], "2026-11-27", f"{cur}: no yield, the US one"))
    monkeypatch.setattr(value.damodaran, "country", lambda name: COUNTRIES.get(name, {}))
    monkeypatch.setattr(value.damodaran, "mature", lambda: {"erp": 0.0462, "low": 0.0355, "high": 0.0608, "date": "2026-12-01", "monthly": True})
    monkeypatch.setattr(value.damodaran, "debt_limit", lambda region: 0.55)
    monkeypatch.setattr(value.damodaran, "load", lambda name: pd.DataFrame(
        [{"table": t} | r for t in ("large", "smaller", "financial") for r in SPREADS]))
    monkeypatch.setattr(value, "industry", lambda dam, kind: {"name": "X", "region": "Global", "op_margin": 0.1, "sales_to_capital": 1.0})
    monkeypatch.setattr(value.yahoo, "load_fx", lambda: {"USD": 1.0, "CNY": 7.1, "HKD": 7.8, "TWD": 32.0})
    monkeypatch.setattr(value.growth_model, "economy", lambda area: {"ahead": {"USA": 0.0414, "CHN": 0.0551}[area]})
    return yields


def stock(market_="us", cur="USD", country="United States", kind="general", debt=0.0, interest=None, ebit=100.0, mcap=1000.0):
    ttm = {"revenue": 1000.0, "op_income": ebit, "interest": interest, "ni": 75.0, "pretax": 100.0, "invest_income": 0.0}
    return {"market": market_, "kind": kind, "damodaran": {"country": country}, "valuation": {
        "report_currency": cur, "ttm": ttm, "balance": {"debt": debt, "cash": 0.0, "minority": 0.0, "nonop": 0.0},
        "market_cap_report": mcap, "shares": 100.0, "fx_quote_to_report": 1.0}}


def test_a_us_companys_rate_counts_the_us_default_spread_once(rates):
    k = value.inputs(stock())
    assert k["rf"] == pytest.approx(0.0485 - 0.0023) and k["erp"] == pytest.approx(0.0462 + 0.0023)
    assert k["cost_equity"] == pytest.approx(0.0485 + 0.0462)  # the yield plus the premium measured over it: 4.46% beside
    assert k["cost_equity"] == pytest.approx(k["market_return"])  # the whole yield would add the 0.23 twice


def test_the_rate_is_the_currencys_riskless_rate_the_premium_and_the_companys_country(rates):
    cny = value.inputs(stock("cn", "CNY", "China"))
    assert cny["cost_equity"] == pytest.approx(0.0160 - 0.0060 + 0.0462 + 0.0091)
    h = value.inputs(stock("hk", "CNY", "China"))
    assert h["cost_equity"] == pytest.approx(cny["cost_equity"])  # one business, one rate on both its lines
    assert h["market_return"] == pytest.approx(h["cost_equity"])  # its group's home is China
    link = value.inputs(stock("hk", "HKD", "Hong Kong"))
    assert link["cost_equity"] == pytest.approx(0.0384 - 0.0051 + 0.0462 + 0.0078) == pytest.approx(link["market_return"])
    tsmc = value.inputs(stock("us", "TWD", "Taiwan"))  # no TWD yield: the US one, less the US spread
    assert tsmc["rf"] == pytest.approx(0.0485 - 0.0023) and tsmc["rf_note"]
    assert tsmc["cost_equity"] - tsmc["market_return"] == pytest.approx(0.0078 - 0.0023)  # Taiwan's risk over the US's
    adr = stock("us", "USD", "China")
    assert value.priced_in(adr) == "hk" and value.group_of(adr) == (False, True)  # compared with Hong Kong's mainland members
    assert value.inputs(adr)["market_return"] == pytest.approx(value.inputs(adr)["cost_equity"])


def test_the_rate_moves_with_the_yield_and_never_with_the_price(rates, monkeypatch):
    before = value.inputs(stock())
    assert value.inputs(stock(mcap=10.0))["cost_equity"] == value.inputs(stock(mcap=1e6))["cost_equity"] == before["cost_equity"]
    rates["us"] += 0.01
    after = value.inputs(stock())
    assert after["cost_equity"] - before["cost_equity"] == pytest.approx(0.01)
    assert after["market_return"] - before["market_return"] == pytest.approx(0.01)


def test_the_published_range_holds_the_rate(rates, monkeypatch):
    k = value.inputs(stock("cn", "CNY", "China"))
    low, high = k["cost_range"]
    assert low < k["cost_equity"] < high and high - low == pytest.approx(0.0608 - 0.0355)
    monkeypatch.setattr(value.damodaran, "mature", lambda: {"erp": 0.0423, "low": None, "high": None, "date": "2026-01", "monthly": False})
    assert value.inputs(stock())["cost_range"] is None  # the January table gives one measure


def test_debt_costs_at_most_what_equity_does_and_missing_interest_isnt_aaa(rates):
    safe = value.inputs(stock(debt=500.0, interest=5.0))  # covered 20 times
    assert safe["rating"] == "Aaa/AAA" and safe["cost_debt"] == pytest.approx(0.0485 + 0.004)  # the yield plus the spread
    poor = value.inputs(stock(debt=500.0, interest=1000.0))  # a 19% spread is what lenders are promised, losses included
    assert poor["rating"] == "D2/D" and poor["cost_debt"] == pytest.approx(poor["cost_equity"])
    assert poor["wacc"] <= poor["cost_equity"]
    unknown = value.inputs(stock(debt=500.0))  # T-Mobile's case: debt, and no interest reported
    assert unknown["rating"] == value.TYPICAL and unknown["cost_debt"] == pytest.approx(0.0485 + 0.0111)
    assert value.inputs(stock())["rating"] == "Aaa/AAA"  # no debt: its cost weighs nothing
    assert value.inputs(stock(kind="bank"))["wacc"] == value.inputs(stock(kind="bank"))["cost_equity"]


def test_debt_weighs_at_most_what_any_published_industry_has(rates):
    half = value.inputs(stock(debt=1000.0, interest=10.0))  # 50%: as it is
    assert half["debt_weight"] == pytest.approx(0.5)
    assert half["wacc"] == pytest.approx(0.5 * half["cost_equity"] + 0.5 * half["cost_debt"] * 0.75)
    deep, deeper = (value.inputs(stock(debt=x, interest=x / 100)) for x in (5000.0, 25000.0))  # 83% and 96%
    assert deep["debt_weight"] == deeper["debt_weight"] == 0.55 and deep["wacc"] == pytest.approx(deeper["wacc"])
    assert deep["rf"] < deep["wacc"] < deep["cost_equity"]
    assert deep["cost_equity"] == half["cost_equity"]  # the equity's risk doesn't rise with its debt
    # the implied return reads the same weight: at the company's own cost of equity it gives its own cost of capital
    assert rating.at_cost(deep, deep["cost_equity"])["wacc"] == pytest.approx(deep["wacc"])


def test_the_debt_limit_is_the_largest_among_operating_industries(monkeypatch):
    rows = [("Cable TV", 42, 0.554), ("Power", 486, 0.462), ("Shoe", 9, 0.70), ("Banks (Regional)", 800, 0.67),
            ("R.E.I.T.", 600, 0.60), ("Real Estate (General/Diversified)", 300, 0.58), ("Total Market", 48000, 0.34)]
    monkeypatch.setattr(damodaran, "load", lambda name: pd.DataFrame(rows, columns=["industry", "firms", "debt_weight"]))
    assert damodaran.debt_limit("Global") == 0.554  # not a thin industry's, a financial's or real estate's


def test_nothing_grows_faster_than_its_economy_for_ever(rates):
    assert value.inputs(stock())["g"] == pytest.approx(0.0414)  # the IMF's growth, below the riskless 4.62%
    assert value.inputs(stock("cn", "CNY", "China"))["g"] == pytest.approx(0.0100)  # the riskless rate, below the IMF's 5.5%
    assert value.inputs(stock("hk", "HKD", "Hong Kong"))["g"] == pytest.approx(0.0384 - 0.0051)  # no figure on file for HKD
    assert value.stable_growth("DKK", 0.032) == 0.032


# ---------------------------------------------------------------- a stock against its market

def table(rows):
    t = pd.DataFrame(rows, columns=["code", "mcap", "financial", "china", "ratio"])
    return t.assign(snapshot="2026-11-30", type="ordinary", main="dcf")


def test_the_market_is_the_sum_of_its_members(monkeypatch):
    rows = [(f"o{i}", 100.0 + i, False, False, 0.5 + i / 10) for i in range(12)] + [("gone", 900.0, False, False, None)] + \
           [(f"f{i}", 50.0, True, False, 2.0) for i in range(10)]
    t = table(rows)
    monkeypatch.setattr(market, "values", lambda m, today: t)
    other = t[~t["financial"] & t["ratio"].notna()]
    got = market.worth("us", DAY, False)
    assert got["ratio"] == pytest.approx((other["mcap"] * other["ratio"]).sum() / other["mcap"].sum())
    assert got["valued"] == 12 and got["members"] == 13  # one without a value is in neither sum, and is said
    assert got["covered"] == pytest.approx(other["mcap"].sum() / (other["mcap"].sum() + 900.0))
    assert market.worth("us", DAY, True)["ratio"] == pytest.approx(2.0)  # financials apart
    whole, ok = market.worth("us", DAY), t[t["ratio"].notna()]
    assert whole["ratio"] == pytest.approx((ok["mcap"] * ok["ratio"]).sum() / ok["mcap"].sum())


def test_saved_values_are_used_only_for_their_snapshot_and_premium(monkeypatch, tmp_path):
    now, calls = {"premium": "2026-11-01", "snap": "2026-11-30", "works": True}, []
    monkeypatch.setattr(market, "SAVED", str(tmp_path / "members_{}.csv.gz"))
    monkeypatch.setattr(market.damodaran, "mature", lambda: {"date": now["premium"]})
    monkeypatch.setattr(market.sheet, "snapshot", lambda m, today: pd.DataFrame({"code": ["000001"], "mcap": [5.0], "snap_date": now["snap"]}))
    monkeypatch.setattr(market, "tables", lambda m, today, snap: {})
    monkeypatch.setattr(market, "china", lambda snap, m: pd.Series([True]))
    monkeypatch.setattr(market, "member", lambda m, r, t, today: {"kind": "general"})

    def value_member(f, today):
        calls.append(1)
        if not now["works"]:
            raise RuntimeError("a table is missing")
        return {"type": "ordinary", "main": "dcf", "ratio": 0.5}
    monkeypatch.setattr(market, "value_member", value_member)
    read = market.values.__wrapped__
    assert read("cn", DAY)["ratio"].tolist() == [0.5] and read("cn", DAY)["code"].tolist() == ["000001"]
    assert len(calls) == 1  # the second read is the saved table
    now["premium"] = "2026-12-01"  # a new month's rate: the market is valued again at it, as its stocks are
    assert read("cn", DAY)["premium"].tolist() == ["2026-12-01"] and len(calls) == 2
    now["snap"] = "2026-12-01"
    read("cn", DAY)
    read("cn", DAY)
    assert len(calls) == 3
    now |= {"snap": "2026-12-02", "works": False}
    assert read("cn", DAY)["ratio"].isna().all()  # every member failed: not saved, so it is tried again
    now["works"] = True
    assert read("cn", DAY)["ratio"].tolist() == [0.5] and len(calls) == 5
    read("cn", DAY)
    assert len(calls) == 5
    os.utime(tmp_path / "members_cn.csv.gz", (0, market.rules_changed() - 60))  # saved before the rules last changed:
    read("cn", DAY)  # valued by other rules than a stock is now, so the market is valued again
    assert len(calls) == 6


def test_a_thin_group_takes_a_wider_one(monkeypatch):
    rows = [(f"c{i}", 100.0, True, True, 3.0) for i in range(12)] + [(f"h{i}", 100.0, True, False, 1.0) for i in range(5)] + \
           [(f"o{i}", 100.0, False, True, 1.5) for i in range(10)] + [(f"l{i}", 100.0, False, False, 0.8) for i in range(10)]
    monkeypatch.setattr(market, "values", lambda m, today: table(rows))
    got = market.worth("hk", DAY, True, False)  # 5 Hong Kong financials, under Damodaran's ten: HSBC's case
    assert got["china"] is False and got["financial"] is None and got["valued"] == 15  # its home's, not mainland banks'
    assert got["ratio"] == pytest.approx((5 * 1.0 + 10 * 0.8) / 15)
    assert market.worth("hk", DAY, True, True)["ratio"] == pytest.approx(3.0)
    assert market.worth("hk", DAY, False, True)["china"] is True
    monkeypatch.setattr(market, "values", lambda m, today: table(rows[12:17] + rows[17:27]))  # its home thin too
    assert market.worth("hk", DAY, True, False)["valued"] == 15
    monkeypatch.setattr(market, "values", lambda m, today: pd.DataFrame())
    assert market.worth("hk", DAY) is None


def test_members_and_companies_are_valued_by_the_same_functions(monkeypatch):
    seen = []

    def setup(f, today):
        seen.append("setup")
        return {"k": 1}, "ordinary", "why", {"eps": []}

    def methods(f, k, kind, cons, today, only=None, **kw):
        seen.append(("methods", frozenset(only)))
        return {"dcf": {"value": 30.0, "target": 33.0}}
    monkeypatch.setattr(rating, "setup", setup)
    monkeypatch.setattr(rating, "methods", methods)
    monkeypatch.setattr(judge, "main_order", lambda f, kind: (["dcf", "pe_own"], None))
    got = market.value_member({"valuation": {"price": 60.0}}, DAY)
    assert got == {"type": "ordinary", "main": "dcf", "ratio": 0.5}
    assert seen == ["setup", ("methods", frozenset(rating.ABSOLUTE))]  # rating.build's own two steps, nothing else


def test_a_members_sheet_gives_back_the_figures_it_was_built_from(monkeypatch):
    monkeypatch.setattr(market.damodaran, "load", lambda name: pd.DataFrame())
    years = [{"year": 2016 + i, "rev": 100.0 + 10 * i, "ni": 8.0 + i, "core": 8.0 + i, "assets": 200.0 + 10 * i} for i in range(10)]
    t = {"fx": {"CNY": 7.1, "HKD": 7.8, "USD": 1.0}, "dam": {"600001": {"industry": "Retail (General)", "country": "China"}},
         "balance": {"600001": {"currency": "CNY", "debt": 30.0, "cash": 10.0, "minority": 2.0, "pref": None, "equity": 100.0, "assets": 200.0}},
         "past": {"600001": years}, "roe": {"600001": {"2025": 0.17}}, "lines": {"600001": {"pretax": 24.0, "interest": 1.0}},
         "statements": {}, "revenue": {}, "peers": {"600001": {"by": "industry", "group": "零售"}}}
    r = {"code": "600001", "name": "x", "price": 10.0, "mcap": 400.0, "revenue_ttm": 200.0, "np_ttm": 18.0, "ebit": 26.0, "by": 0.25,
         "rev_growth": 0.05, "gross_margin": 0.4, "e1_year": 2026.0, "eps_e1": 0.5, "eps_e2": 0.6, "eps_e3": 0.7, "period": "2026-09-30",
         "dps_ttm": 0.2, "financial": False}
    f = market.member("cn", r, t, DAY)
    v = f["valuation"]
    assert v["shares"] == pytest.approx(40.0) and v["book_common"] == pytest.approx(100.0) and f["kind"] == "general"
    assert value.sheet.ebit("cn", v["ttm"]) == pytest.approx(26.0)  # the lines add up to the snapshot's operating profit
    assert f["consensus"]["eps"] == {"2026": 0.5, "2027": 0.6, "2028": 0.7} and f["latest"]["revenue_prior"] == pytest.approx(200 / 1.05)
    last = f["history"][-1]
    # a past year's net profit goes back to operating profit as a consensus year's does: 17 at a tax rate of 25% (18
    # on 24), plus the trailing year's operating profit less pretax profit (26 - 24) as a share of its revenue
    assert last["ebit_margin"] == pytest.approx(17 / 190 / (18 / 24) + 2 / 200)
    assert last["equity"] == pytest.approx(290.0 * (100 + 30 - 10) / 200)  # invested capital's share of total assets today
    assert last["roe"] == 0.17 and market.member("cn", r | {"price": None}, t, DAY) is None
    assert market.form("cn", {"industry": "Bank (Money Center)"}, {"financial": True}) == "bank"  # no class of its own: his
    assert market.form("cn", {}, {"financial": True, "industry": "证券Ⅱ"}) == "broker"
    assert market.form("cn", {}, {"financial": True, "industry": "保险Ⅱ"}) == "insurer"
    assert market.form("cn", {"industry": "R.E.I.T."}, {}) == "reit" and market.form("cn", {"industry": "Software"}, {}) == "general"


def test_a_member_that_reports_in_another_currency_than_its_price(monkeypatch):
    """A Hong Kong stock priced in HKD that reports in CNY: the snapshot's amounts are in HKD and Yahoo's balance sheet in
    its own currency, and the sheet's are all in CNY."""
    monkeypatch.setattr(market.damodaran, "load", lambda name: pd.DataFrame())
    years = [{"year": 2016 + i, "rev": 100.0 + 10 * i, "ni": 8.0, "core": 8.0, "assets": 200.0} for i in range(10)]
    t = {"fx": {"USD": 1.0, "CNY": 7.0, "HKD": 8.0}, "dam": {"00001": {"industry": "Retail (General)", "country": "China"}},
         "balance": {"00001": {"currency": "USD", "debt": 10.0, "cash": 4.0, "minority": 1.0, "equity": 100.0, "assets": 200.0}},
         "past": {"00001": years}, "roe": {}, "lines": {"00001": {"pretax": 24.0, "interest": 1.6}}, "statements": {},
         "revenue": {"00001": {"years": {"2026": {"revenue": 210.0}}, "currency": "CNY"}}, "peers": {}}
    r = {"code": "00001", "name": "x", "price": 10.0, "mcap": 400.0, "revenue_ttm": 200.0, "np_ttm": 16.0, "ebit": 24.8, "by": 0.5,
         "report_currency": "CNY", "currency": "HKD", "e1_year": "2026", "eps_e1": 0.5, "period": "2026-06-30",
         "fy_period": "2025-12-31", "financial": False}
    f = market.member("hk", r, t, DAY)
    v, rate = f["valuation"], 7 / 8  # HKD to CNY
    assert (v["quote_currency"], v["report_currency"]) == ("HKD", "CNY") and v["fx_quote_to_report"] == pytest.approx(rate)
    assert v["market_cap_report"] == pytest.approx(400 * rate) and v["book_common"] == pytest.approx(200 * rate)
    assert v["ttm"]["revenue"] == pytest.approx(200 * rate) and v["ttm"]["ni"] == pytest.approx(16 * rate)
    assert value.sheet.ebit("hk", v["ttm"]) == pytest.approx(24.8 * rate)
    assert [v["balance"][x] for x in ("debt", "cash", "minority")] == pytest.approx([70.0, 28.0, 7.0])  # from USD
    assert v["price"] == 10.0 and v["shares"] == pytest.approx(40.0)  # a price stays in HKD
    assert f["consensus"]["currency"] == "HKD" and f["consensus"]["revenue_currency"] == "CNY"  # forecasts.py converts them
    assert f["history"][-1]["period"] == "2025-12-31"


def test_members_revenue_forecasts_in_one_shape(monkeypatch, tmp_path):
    rows = [{"YEAR": 2025, "YEAR_MARK": "A", "TOTAL_OPERATE_INCOME": 90.0}, {"YEAR": 2026, "YEAR_MARK": "E", "TOTAL_OPERATE_INCOME": 100.0},
            {"YEAR": 2027, "YEAR_MARK": "E", "TOTAL_OPERATE_INCOME": 120.0}, {"YEAR": 2028, "YEAR_MARK": "E", "TOTAL_OPERATE_INCOME": None}]
    row = eastmoney.revenue_row("600001", {"yctj_list": rows})  # the year reported isn't a forecast
    assert row == {"code": "600001", "rev_year": 2026, "rev_currency": "CNY", "rev_e1": 100.0, "rev_e2": 120.0, "rev_e3": None}
    assert eastmoney.revenue_row("600002", {"yctj_list": None}) == {"code": "600002"}  # kept, so it isn't asked for every day
    with pytest.raises(KeyError):  # a page without the panel (changed or blocked): the row saved before stays
        eastmoney.revenue_row("600001", {"status": -1})
    path = tmp_path / "t.csv"
    monkeypatch.setattr(market.eastmoney, "CN_REVENUE", path)
    assert market.revenue_forecasts("cn") == {}  # not fetched yet
    pd.DataFrame([row, {"code": "600002"}]).to_csv(path, index=False)
    assert market.revenue_forecasts("cn") == {"600001": {"years": {"2026": {"revenue": 100.0}, "2027": {"revenue": 120.0}}, "currency": "CNY"}}
    monkeypatch.setattr(market.yahoo, "US_TREND", tmp_path / "old.csv")
    pd.DataFrame([{"code": "A", "eps_e2": 1.0}]).to_csv(tmp_path / "old.csv", index=False)
    assert market.revenue_forecasts("us") == {}  # a table from before stage 39


def test_cn_revenue_forecasts_are_read_a_seventh_of_the_stocks_a_day(monkeypatch, tmp_path):
    asked = []

    class Http:
        def __init__(self, **kw): ...

        def get(self, url, params):
            asked.append(params["code"])
            rows = [{"YEAR": 2026, "YEAR_MARK": "E", "TOTAL_OPERATE_INCOME": 100.0}]
            return type("R", (), {"json": lambda self: {"yctj_list": rows}})()
    monkeypatch.setattr(eastmoney, "Http", Http)
    monkeypatch.setattr(eastmoney, "CN_REVENUE", tmp_path / "cn_revenue.csv.gz")
    codes = [f"{600000 + i}" for i in range(13)] + ["000001"]
    for day in range(1, 8):
        eastmoney.update_revenue(date(2026, 12, day), codes)
        assert len(asked) == 2 * day  # 14 stocks, 2 a day
    assert sorted(asked) == sorted([f"SH{c}" for c in codes[:13]] + ["SZ000001"])  # each once in the week
    t = pd.read_csv(tmp_path / "cn_revenue.csv.gz", dtype={"code": str})
    assert len(t) == 14 and (t["rev_e1"] == 100.0).all()


def test_the_rating_reads_a_value_against_its_markets():
    found = {"dcf": {"value": 55.0, "target": 60.0}, "pe_peers": {"target": 80.0}}
    got = rating.against(found, 0.6)
    assert got["dcf"]["absolute"] == 60.0 and got["dcf"]["target"] == pytest.approx(100.0) and got["dcf"]["value"] == 55.0
    assert got["pe_peers"] == {"target": 80.0}  # a multiple is a market price already
    # a stock worth 0.6 of its price in a market worth 0.6 of its own comes out at its price: no excess return
    price, coe, dividend, u = 100.0, 0.095, 2.0, {"discount": 0.2, "premium": 0.25}
    a_year_on = 0.6 * price * (1 + coe - dividend / price)
    fair = rating.against({"dcf": {"target": a_year_on}}, 0.6)["dcf"]["target"]
    assert judge.gap(fair, price, dividend, coe) == pytest.approx(0.0) and judge.view(0.0, u, coe) == "持有"
    assert judge.view(judge.gap(a_year_on, price, dividend, coe), u, coe) == "卖出"  # the absolute view of the same stock


@pytest.mark.parametrize("ratio", [0.5, None])
def test_each_figure_of_a_valuation_is_on_its_own_view(monkeypatch, tmp_path, ratio):
    """rating.build with its market at half its price, and with no ratio: the rating's figures are set against the market
    once, what is compared with them is brought back the same way, and the price's own figures are on that basis too: the
    price times the market's ratio (2026-12-04: on the absolute view Apple, near its target, "needed" 5 times its revenue)."""
    f = json.loads((Path(__file__).parent / "data/research_report/600519/facts.json").read_text())
    f |= {"built": DAY.isoformat(), "consensus": f["consensus"] | {"target_mean": 1700.0, "analysts": 42}}
    (tmp_path / "facts.json").write_text(json.dumps(f))
    (tmp_path / "filings.json").write_text(json.dumps([{"date": "2026-11-20", "kind": "earnings", "title": "2026年度业绩快报"}]))  # results since
    price, coe, dividend, solved, needed = f["valuation"]["price"], 0.065, 50.0, [], []
    k = {"cost_equity": coe, "market_return": coe, "base_growth": 0.04, "comparables": {"main": None, "today": None},
         "ebit": 0.6 * f["valuation"]["ttm"]["revenue"]}

    def methods(f, k, kind, cons, today, e=1.0, s=0, only=None, **kw):
        found = {"dcf": {"value": 1500.0 * e, "target": 1600.0 * e, "paths": {"p25": 1200.0, "p75": 1800.0},
                         "years": {"revenue": [1.0] * 10}}, "pe_own": {"target": 1500.0}}
        return {m: x for m, x in found.items() if only is None or m in only}

    def reverse(f, k, kind, cons, found, price=None, margin=None):
        solved.append(price)
        return {}
    monkeypatch.setattr(rating, "folder", lambda m, c: tmp_path)
    monkeypatch.setattr(rating, "setup", lambda f, today: (dict(k), "ordinary", "why", {"eps": [60.0], "range": (0.9, 1.1)}))
    monkeypatch.setattr(rating, "methods", methods)
    monkeypatch.setattr(rating, "reverse", reverse)
    monkeypatch.setattr(rating.markets, "worth", lambda m, today, fin=None, home=None: {"ratio": ratio} if ratio else None)
    monkeypatch.setattr(rating.comparables, "needs", lambda f, k, d, price, main: needed.append(price) or [])
    monkeypatch.setattr(rating.growth, "books", lambda m: {"base": 0.04, "half": None})
    monkeypatch.setattr(damodaran, "country", lambda name: COUNTRIES.get(name, {}))
    monkeypatch.setattr(rating.value, "next_dividend", lambda f, k, cons: dividend)
    for name, got in {"implied": 0.07, "sensitivity": {}, "base_rates": {}}.items():
        monkeypatch.setattr(rating, name, lambda *a, got=got: got)
    monkeypatch.setattr(rating, "finish", lambda out: out)
    monkeypatch.setattr(rating.judge, "alarm", lambda *a: None)  # the made-up values here are far from the price (tests/test_stage46.py)
    monkeypatch.setattr(rating.relative, "group_of", lambda f, today: "201+")
    monkeypatch.setattr(rating.combine, "measured", lambda m, *a: (-0.1, 0.0, 0.1, 50))  # every method measured alike
    monkeypatch.setattr(rating.relative, "implied", lambda f, today, near=None: {"reason": "error"})
    without = rating.build("cn", "600519", DAY)
    solved.clear(), needed.clear()
    monkeypatch.setattr(rating.relative, "implied", lambda f, today, near=None: {"value": 1e6, "low": 9e5, "high": 2e6})
    v, by = rating.build("cn", "600519", DAY), ratio or 1.0
    assert v["provisional"]["date"] == "2026-11-20" and without["provisional"]["date"] == "2026-11-20"
    roll = 1 + coe - dividend / price  # the regression is a market price: rolled a year, never over the ratio,
    assert v["regression"]["value_12m"] == pytest.approx(1e6 * roll)
    assert v["target"] > without["target"]  # and it takes part in the target, in the market family
    v, d = without, 1600.0 / by
    assert v["methods"]["dcf"]["target"] == pytest.approx(d) and v["absolute"]["fair_value"] == 1600.0
    assert v["absolute"]["ratio"] == ratio and v["methods"]["pe_own"]["target"] == 1500.0  # a multiple isn't divided
    assert v["scenarios"]["analysts"] == pytest.approx((0.9 * d, 1.1 * d))
    assert v["scenarios"]["paths"] == pytest.approx((1200 * 1600 / 1500 / by, 1800 * 1600 / 1500 / by))
    target = (d + 1500.0) / 2  # two families, measured alike: half each
    assert v["target"] == v["fair_value"] == pytest.approx(target)  # the methods' value a year on, no price moved part way
    assert v["bear"] < target < v["bull"]
    assert v["fair_excess"] == pytest.approx((target - price + dividend) / price - coe)
    assert v["street"]["ours_vs_street"] == pytest.approx(target / 1700 - 1)
    back = by / (1 + coe - dividend / price)
    assert solved[0] == pytest.approx(price * by) and solved[1:] == pytest.approx([1700.0 * back])  # today's price on the
    assert needed == [pytest.approx(price * by)]  # rating's basis; both families see it above the price: nothing to explain
    assert v["reverse"]["ratio"] == ratio  # the page names the basis (compare.needs_basis)
    # on one basis the two agree: the street's target is above the DCF's value just when it takes a higher absolute value
    assert (1700.0 > d) == (solved[-1] > 1600.0 / (1 + coe - dividend / price))
    if ratio:  # the DCF alone (3,200 against 1,460) and the price outside its range: entry 41(c), no target, 持有
        monkeypatch.setattr(rating.combine, "measured", lambda m, *a: (-0.1, 0.0, 0.1, 50) if m == "dcf" else None)
        one = rating.build("cn", "600519", DAY)
        assert (one["rating"], one["state"], one["confidence"]) == ("持有", "one_family", "低") and one.get("target") is None
        assert "给不出目标价" in one["reason"] and one["rows"] and one["street"]["target"] == 1700.0
        assert one["provisional"]["date"] == "2026-11-20"  # 暂定 on this path too (stage 46: it ran after the return before)
        monkeypatch.setattr(rating.combine, "measured", lambda m, *a: None)  # stage 42b: no method measured for it: the
        none = rating.build("cn", "600519", DAY)  # price is the best estimate, 持有 with low confidence, no target
        assert (none["rating"], none["state"], none["confidence"]) == ("持有", "no_method", "低") and none.get("target") is None
        assert "以现价为最好的估计" in none["reason"] and compare.lead(none) == [x for x in [compare.provisional(none["provisional"], False), compare.price_needs(none)] if x]
        assert none["provisional"]["date"] == "2026-11-20"


def test_the_analysts_comparison_is_on_the_ratings_basis():
    v = {"type": "ordinary", "target": 270.0, "fair_value": 270.0, "absolute": {"fair_value": 133.0, "ratio": 0.49}, "forecast_growth_5y": 0.14,
         "methods": {}, "inputs": {"wacc": 0.095}, "reverse": {"implied_wacc": 0.079}, "street": {"target": 234.0, "implied": {}}}
    f = {"market": "us", "consensus": {}, "summary": {}}
    v |= {"main": "dcf", "rows": [{"method": "dcf", "weight": 0.4}]}
    lines = compare.street(f, v)
    assert "{absolute_value} 除以大盘倍数 {market_ratio}" in lines[1]
    alone = compare.street(f, v | {"rows": [{"method": "dcf", "weight": 0.0}]})  # stage 42b: a DCF of no weight in the
    assert not any("除以大盘倍数" in x for x in alone) and "所以不用它来说明" in alone[1]  # target doesn't explain the gap
    assert not any("除以大盘倍数" in x for x in compare.street(f, v | {"absolute": {"fair_value": 133.0, "ratio": None}}))
    need = {"implied_wacc": 0.11, "implied_growth_5y": 0.10}
    path = {"target_margin": 0.4, "margin": [0.4] * 10}
    lines = compare.street(f, v | {"methods": {"dcf": {"path": path}}, "street": {"target": 234.0, "implied": need}})
    assert any(x.startswith("折现率") for x in lines) and not any("{implied_wacc}" in x for x in lines)  # the price's is absolute


def test_the_page_shows_both_views_and_says_which_the_rating_uses():
    v = {"main": "dcf", "currency": "USD", "fair_value": 100.0, "methods": {"dcf": {"target": 100.0}}, "rows": [{"method": "dcf", "weight": 0.4}], "fair_excess": 0.02, "price_to_fair": 0.98, "reverse": {"implied_return": 0.07},
         "uncertainty": {"level": "medium", "discount": 0.3, "premium": 0.35}, "absolute": {"fair_value": 60.0},
         "inputs": {"priced_in": "us", "cost_equity": 0.0947, "rf": 0.0462, "crp": 0.0023, "groups": {"financial": 1.1, "other": 0.6},
                    "premium": {"erp": 0.0462, "low": 0.0355, "high": 0.0608, "date": "2026-12-01"},
                    "market": {"ratio": 0.6, "valued": 650, "covered": 0.97, "financial": False, "china": None, "snapshot": "2026-11-30"}}}
    absolute, against, groups = compare.views(v, "S&P 500")
    assert "60.00" in absolute and "4.62%" in absolute and "2026-12-01" in absolute and "3.55%" in absolute and "不从股价倒推" in absolute
    assert "0.60 倍" in against and "按相对大盘的价值 100.00" in against and "在目标价里占 40%" in against and "指数基金" in against
    assert "本股未计入目标价" in compare.views(v | {"rows": [{"method": "dcf", "weight": 0.0}]}, "S&P 500")[1]
    assert "1.10 倍" in groups and "0.60 倍" in groups
    only = compare.views(v | {"inputs": v["inputs"] | {"market": None}}, "S&P 500")
    assert len(only) == 2 and "直接用绝对估值" in only[1]
    assert "不再除以大盘倍数" in compare.views(v | {"main": None}, "S&P 500")[0]


def test_a_financials_book_grows_with_its_economy_at_any_size(monkeypatch, tmp_path):
    (tmp_path / "history").mkdir()
    rows = [{"year": y, "cik": f"{c}.0", "name": "b", "revenue": 1.0, "ni": 1.0, "equity": 100.0 * 10 ** (c % 3) * (1.05 + c / 100) ** (y - 2010)}
            for c in range(12) for y in range(2010, 2017)]
    pd.DataFrame(rows).to_csv(tmp_path / "history" / "us_frames.csv.gz", index=False)
    monkeypatch.setattr(growth, "DATA", tmp_path)
    monkeypatch.setattr(growth, "financials", lambda m: {str(c) for c in range(11)})  # the twelfth isn't one
    monkeypatch.setattr(growth, "economy", lambda area: {"level": {y: 1.05 ** (y - 2010) for y in range(2010, 2017)}, "ahead": 0.0414})
    got = growth.books.__wrapped__("us")
    assert got["base"] == 0.0414  # one rate, whatever the size
    assert got["half"] == pytest.approx(0.025)  # 0 to 10 points over GDP: quartiles 2.5 and 7.5


def test_the_moats_hurdle_is_the_rate_that_values_a_company(rates):
    assert fade.hurdle("us") == pytest.approx(value.inputs(stock())["cost_equity"])
    assert fade.hurdle("cn") == pytest.approx(value.inputs(stock("cn", "CNY", "China"))["cost_equity"])


def test_one_point_on_the_rate_moves_a_dcf():
    # a plain company growing 5% then 4%: one point more on every year's cost takes off the value, in and after year 10
    at = lambda c: dcf.fcff(100.0, [0.05] * 10, [0.2] * 10, [0.25] * 10, [2.0] * 10, [c] * 10, 0.04, c, [], 0.25)["operating"]
    assert 0.80 < at(0.105) / at(0.095) < 0.92
