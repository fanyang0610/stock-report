"""Stage 49b: organic reinvestment without acquired goodwill, a utility's new capital at its cost, an ADR's industry
from its home line."""

import pandas as pd
import pytest

from stockreport.fetch import sec
from stockreport.research import damodaran, forecasts, sheet, value


def acquirer(goodwill: float) -> dict:
    """Revenue 90, capital 120 of which `goodwill` is an acquisition's premium, five years."""
    h = [{"period": f"{2020 + i}-12-31", "revenue": 90.0, "equity": 120.0, "debt": 0.0, "cash": 0.0, "nonop": 0.0,
          "goodwill": goodwill} for i in range(5)]
    return {"history": h, "valuation": {"balance": {}}}


def test_organic_growth_takes_no_acquisition_goodwill():
    # Damodaran (2007, pp. 40-45): goodwill pays for an acquired firm's growth assets; the consensus's growth is the
    # business the company has, so new revenue takes capital without the premium (Smucker 0.64 with Hostess's, 1.2 without)
    assert value.own_s2c(acquirer(0.0)) == pytest.approx(0.75)
    assert value.own_s2c(acquirer(45.0)) == pytest.approx(1.2)
    assert value.sales_to_capital(acquirer(45.0), {}) == (pytest.approx(1.2), "own 5-year median")
    assert value.organic(acquirer(45.0), {"equity": 120.0, "debt": 30.0, "cash": 10.0}) == 140.0  # a member: no goodwill row
    assert value.organic(acquirer(0.0), {"equity": 120.0}) == 120.0


def test_an_acquisitions_goodwill_isnt_net_investment():
    # a year that bought a business for 60, 50 of it goodwill: the record's net investment counts the 10 of assets
    revenue = [100, 110, 120, 130, 140, 150, 160]
    equity = [100, 110, 180, 190, 200, 210, 220]
    gw = [0, 0, 50, 50, 50, 50, 50]
    f = {"valuation": {"balance": {}}, "history": [{"period": f"{2019 + i}-12-31", "revenue": r, "equity": e, "goodwill": g}
                                                   for i, (r, e, g) in enumerate(zip(revenue, equity, gw))]}
    assert value.released(f)["shares"] == pytest.approx([20 / 120, 10 / 130, 10 / 140, 10 / 150, 10 / 160])


def test_a_utilitys_new_capital_earns_its_cost():
    # rate-of-return regulation (Hope Natural Gas 1944): margin x sales to capital x (1 - tax) = the cost of capital
    k = {"wacc": 0.072, "tax_stable": 0.21}
    path = {"margin": [0.25] * 9 + [0.235]}
    us = {"damodaran": {"industry": "Utility (General)", "sector": "Utilities", "country": "United States"}}
    s2c = value.regulated(us, k, path)
    assert 0.235 * s2c * (1 - 0.21) == pytest.approx(0.072)
    assert value.regulated({"damodaran": {"industry": "Retail (General)", "country": "United States"}}, k, path) is None
    # Damodaran's Power mixes regulated utilities and merchant generators: without SEC's answer its companies keep
    # their own record (stage 49c: test_stage49c reads ASC 980)
    assert value.regulated({"damodaran": {"industry": "Power", "sector": "Utilities", "country": "United States"}}, k, path) is None
    assert value.regulated(us, k, {"margin": [-0.01] * 10}) is None
    # China's generators sell at benchmark tariffs, not an allowed return: their own record stands
    assert value.regulated({"damodaran": {"industry": "Utility (General)", "country": "China"}}, k, path) is None
    # growth then neither adds value nor destroys it: growth it pays for inside the window (from year 2; year 1's
    # revenue stands on today's capital) leaves the operating value where no growth puts it
    from stockreport.research import dcf
    run = lambda g: dcf.fcff(100.0, [0.0] + [g] * 9, [0.235] * 10, [0.21] * 10, [s2c] * 10, [0.072] * 10, 0.0, 0.072, [], 0.21)["operating"]
    assert run(0.0) == pytest.approx(run(0.05), rel=1e-9) and run(0.0) == pytest.approx(0.235 * 100 * 0.79 / 0.072)


def test_an_adr_takes_its_home_lines_industry(tmp_path, monkeypatch):
    assert damodaran.name_key("NOVO NORDISK A S") == damodaran.name_key("Novo Nordisk A/S") == "novo nordisk"
    assert damodaran.name_key("TAIWAN SEMICONDUCTOR MANUFACTURING CO LTD") == \
        damodaran.name_key("Taiwan Semiconductor Manufacturing Company Limited")
    assert damodaran.name_key("BANK OF MONTREAL /CAN/") == "bank of montreal" and damodaran.name_key("BP p.l.c.") == "bp"
    rows = [{"key": "novo nordisk", "industry": "Drugs (Pharmaceutical)", "sector": "Health Care", "country": "Denmark",
             "region": "EU & Environs"},
            {"key": "unilever", "industry": "Household Products", "sector": "Consumer Staples", "country": "United Kingdom",
             "region": "UK"},
            {"key": "unilever", "industry": "Household Products", "sector": "Consumer Staples", "country": "Ghana",
             "region": "Africa and Middle East"}]
    pd.DataFrame(rows).to_csv(tmp_path / "abroad.csv.gz", index=False)
    monkeypatch.setattr(damodaran, "FOLDER", tmp_path)
    monkeypatch.setattr(damodaran, "industry_row", lambda i, s, r: {"industry": i, "sector": s, "region": r})
    assert damodaran.industry_abroad("NOVO NORDISK A S", "Denmark")["industry"] == "Drugs (Pharmaceutical)"
    assert damodaran.industry_abroad("NOVO NORDISK A S", None)["abroad"] is True
    assert damodaran.industry_abroad("UNILEVER PLC", None) == {}  # two listings share the key: none
    assert damodaran.industry_abroad("UNILEVER PLC", "United Kingdom")["country"] == "United Kingdom"  # its home decides
    assert damodaran.industry_abroad("NOVO NORDISK A S", "Sweden") == {} and damodaran.industry_abroad(None, None) == {}


def test_a_write_down_tagged_in_one_quarter_is_in_the_trailing_year():
    # Smucker: 961.7m in the quarter to 2026-01-31, its fiscal year to 2026-04-30 (whose nine months carry it), no zero
    # tagged after: the year to 2026-10-31 has it; the year before the quarter doesn't
    vals = {("2025-11-01", "2026-01-31"): 961.7, ("2025-05-01", "2026-01-31"): 961.7, ("2025-05-01", "2026-04-30"): 961.7}
    assert sec.ttm(vals, "2026-10-31") is None
    assert sec.occurred(vals, "2026-10-31") == pytest.approx(961.7)  # Q3 961.7 + Q4 (961.7 - 961.7)
    assert sec.occurred(vals, "2025-10-31") is None
    late = {("2025-05-01", "2026-04-30"): 100.0, ("2025-05-01", "2026-01-31"): 40.0}  # the year's last quarter: 60
    assert sec.occurred(late, "2026-10-31") == pytest.approx(60.0)
    # a write-down only the 10-K tags (the year's goodwill test): its last quarter's, whole; with a tagged first quarter
    # of 30, the rest
    assert sec.occurred({("2025-05-01", "2026-04-30"): 100.0}, "2026-07-31") == pytest.approx(100.0)
    q1 = {("2025-05-01", "2026-04-30"): 100.0, ("2025-05-01", "2025-07-31"): 30.0}
    assert sec.occurred(q1, "2026-07-31") == pytest.approx(70.0)  # Q1 2025-07-31 is outside the year to 2026-07-31
    assert sec.occurred(q1 | {("2026-05-01", "2026-07-31"): 5.0}, "2026-07-31") == pytest.approx(75.0)


def test_only_a_us_filers_tagged_write_downs_are_added_back():
    f = {"market": "us", "latest": {"unusual": {"impairments": 961.7}}, "valuation": {"ttm": {}}}
    assert forecasts.one_time(f) == 961.7
    assert forecasts.one_time(f | {"market": "cn"}) == 0.0
    assert forecasts.one_time({"market": "us", "latest": {}, "valuation": {"ttm": {}}}) == 0.0


def test_a_periods_write_down_is_its_largest_line():
    # stage 51: Williams tagged no goodwill written down in 2016 beside 873m of pipelines; Viatris 25m beside 3bn of goodwill
    from stockreport.research import us
    assert us.written([None, 0.0, 873.0]) == 873.0 and us.written([25.0, 2962.0]) == 2962.0
    assert us.written([-1900.0, None]) is None and us.written([0.0]) == 0.0 and us.written([]) is None
    assert us.written([-68.0, 12.0], net=True) == -68.0  # an IFRS filer's, net of reversals: a gain that doesn't recur


def test_the_historys_margin_is_before_the_years_write_downs():
    # a US year with operating income -67 after a write-down of 198 on revenue 870: margin 15%, not -7.7%
    rows = [{"period": f"{2021 + i}-04-30", "revenue": 870.0, "op_income": -67.0 if i == 4 else 131.0, "ni": 50.0,
             "gp": 300.0, "pretax": 70.0, "tax": 17.5, "interest": 30.0, "nonop": 0.0, "assets": 1500.0, "equity": 600.0, "debt": 700.0,
             "cash": 10.0, "shares": 10.0, "ocf": 120.0, "capex": 30.0, "impairments": 198.0 if i == 4 else None}
            for i in range(5)]
    h = sheet.history(pd.DataFrame(rows), {}, "general", "us")
    assert h[-1]["ebit_margin"] == pytest.approx(131.0 / 870.0)
    assert h[0]["ebit_margin"] == pytest.approx(131.0 / 870.0)


def test_negative_capital_without_goodwill_keeps_its_own_measure():
    # capital 30 of which goodwill 50: negative without it (customers' money); its own 90 / 30 = 3, not the industry's
    assert value.own_s2c(acquirer(50.0) | {"history": [x | {"equity": 30.0} for x in acquirer(50.0)["history"]]}) \
        == pytest.approx(3.0)


def test_a_jump_in_revenue_takes_its_capital_once():
    # a path that falls four years then jumps 87%: the jump takes the rule's capital that year only; after it the mean of
    # the rule's and the record's share (stage 53), not the jump's for ever (stage 49b)
    from stockreport.research import dcf
    growth = [0.2, -0.3, -0.1, -0.3, -0.15, 0.87, 0.35, 0.05, 0.04, 0.03]
    r = dcf.fcff(100.0, growth, [0.25] * 10, [0.25] * 10, [0.5] * 10, [0.07] * 10, 0.03, 0.07, [], 0.25, record=[0.10] * 10)
    shares = [x / v for x, v in zip(r["reinvestment"], r["revenue"])]
    assert shares[4] == pytest.approx((1.74 + 0.10) / 2) and max(shares[7:]) < 0.10  # the rule leads by a year

def test_complete_adds_the_annual_report_when_companyfacts_holds_only_10qs(monkeypatch):
    """Stage 49b's untouched test: Exxon's companyfacts held only its latest 10-Q, so it had no revenue history."""
    from datetime import date
    from types import SimpleNamespace

    from stockreport.fetch import sec
    calls = []

    class Client:
        def get(self, url, ok=None):
            calls.append(url)
            if "submissions" in url:
                return SimpleNamespace(json=lambda: {"filings": {"recent": {
                    "form": ["10-Q", "10-K"], "reportDate": ["2026-09-30", "2025-12-31"], "isInlineXBRL": [1, 1],
                    "accessionNumber": ["0001-26-000002", "0001-26-000001"], "primaryDocument": ["q.htm", "k.htm"],
                    "filingDate": ["2026-11-01", "2026-02-18"]}}})
            return SimpleNamespace(status_code=200, content=b"")
    annual = {"us-gaap": {"NetIncomeLoss": {"units": {"USD": [
        {"start": "2025-01-01", "end": "2025-12-31", "val": 28.8, "form": "10-K"}]}}}}
    monkeypatch.setattr(sec, "parse_instance", lambda raw, form, filed, accn: annual)
    only_q = {"facts": {"us-gaap": {"NetIncomeLoss": {"units": {"USD": [
        {"start": "2026-07-01", "end": "2026-09-30", "val": 7.5, "form": "10-Q"}]}}}}}
    out = sec.complete(Client(), 34088, only_q, date(2026, 12, 8))
    assert sec.last_annual(out["facts"]) == "2025-12-31" and "k_htm.xml" in calls[-1]
    october = {"facts": {"us-gaap": {"NetIncomeLoss": {"units": {"USD": [
        {"start": "2023-11-01", "end": "2024-10-31", "val": 7.8, "form": "40-F"}]}}}}}
    assert sec.last_annual(sec.complete(Client(), 1, october, date(2025, 12, 14))["facts"]) == "2025-12-31"  # 409 days on:
    # a Canadian bank files a month after its year (stage 53)
    calls.clear()  # a filer with no facts at all (some foreign filers): left as it is, nothing fetched
    assert sec.complete(Client(), 1, {"cik": 1}, date(2026, 12, 8)) == {"cik": 1} and not calls


def test_revenue_unknown_is_not_no_revenue():
    """A successor registrant's first 10-Q (ExxonMobil Holdings, stage 49b's untouched test): quarters, no annual report,
    so no trailing revenue. Not rated, with that reason, and not typed a company with no revenue."""
    from stockreport.research import facts, rating
    gone = facts.unavailable("us", "XOM", {"revenue_gap": True}, {}, "general")
    assert gone and rating.flags({"unavailable": gone, "market": "us", "code": "XOM"})[0] == "不评级"
    f = {"kind": "general", "summary": {}, "valuation": {"ttm": {"revenue": None}}, "damodaran": {}, "history": [],
         "market": "us", "revenue_gap": True}
    assert value.kind_of(f, {"ebit": 30.0}, 0.05)[0] == "ordinary"
    assert value.kind_of(f | {"revenue_gap": False}, {"ebit": None}, 0.05)[0] == "pre_revenue"  # a biotech's none
