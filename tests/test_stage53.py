"""Stage 53: what a company bought, one-time items, an insurer inside a group, the debt's weight and the types."""

from datetime import date

import pandas as pd
import pytest

from stockreport.fetch import sec
from stockreport.research import comparables, damodaran, facts, forecasts, rating, sheet, us, value


def years(**cols):
    n = max(len(v) for v in cols.values())
    return pd.DataFrame({k: list(v) + [None] * (n - len(v)) for k, v in cols.items()})


def test_the_amortization_of_what_was_bought_isnt_a_cost_and_of_software_is():
    # bought once (goodwill 50 to 100), 10 a year written off, nothing paid for such assets: all of it
    once = years(amortized=[10.0] * 4, intangibles_paid=[0.0] * 4, finite=[100.0, 90.0, 80.0, 70.0], goodwill=[100.0] * 4)
    assert sheet.bought_share(once) == 1.0
    # 4 of the 10 paid each year for software; and the balance sheet says 6 are added though nothing is tagged as paid
    assert sheet.bought_share(once.assign(intangibles_paid=4.0)) == pytest.approx(0.6)
    added = once.assign(intangibles_paid=None, finite=[100.0, 96.0, 92.0, 88.0])
    assert sheet.bought_share(added) == pytest.approx(0.4)
    # a year with an acquisition (goodwill up) says nothing of what is added outside one
    assert sheet.bought_share(added.assign(goodwill=[100.0, 150.0, 200.0, 250.0])) == 1.0
    assert sheet.bought_share(years(revenue=[1.0])) == 0.0  # CN, HK: no such line


def test_a_year_without_the_amortization_line_takes_the_companys_own_rate():
    a = years(amortized=[10.0, None, 8.0], finite=[100.0, 90.0, 82.0])
    assert sheet.amortized(a).tolist() == pytest.approx([10.0, 100.0 * 18 / 190, 8.0])


def test_a_restructuring_charge_is_spread_over_the_years():
    a = years(revenue=[100.0] * 10, restructuring=[None] * 8 + [0.0, 50.0])
    assert sheet.usual_restructuring(a) == pytest.approx(0.05)
    spread = sheet.uneven(a)
    assert spread.iloc[0] == pytest.approx(-5) and spread.iloc[-1] == pytest.approx(45) and spread.sum() == pytest.approx(0)


def test_one_time_items_stay_out_of_every_forecast_year():
    f = {"market": "us", "valuation": {"ttm": {"uneven": 5.0}},
         "latest": {"unusual": {"impairments": 10.0, "debt_gain": -8.0, "discontinued": -2.0}}}
    assert forecasts.one_time(f) == 15.0 and forecasts.below_the_line(f, 0.25) == pytest.approx(8.0)
    assert forecasts.one_time(f | {"market": "hk"}) == 0.0 and forecasts.below_the_line(f | {"market": "hk"}, 0.25) == 0.0


def test_what_backs_an_insurers_claims_isnt_spare():
    assert sheet.backing({"claims": 15.0}, 10.0, 30.0) == (10.0, 15.0)  # the investments first
    assert sheet.backing({"claims": 35.0}, 10.0, 30.0) == (5.0, 0.0)
    assert sheet.backing({"claims": 99.0}, 10.0, 30.0) == (0.0, 0.0)
    assert sheet.backing({}, 10.0, 30.0) == (10.0, 30.0)
    cash, nonop = sheet.backing(years(claims=[None, 35.0]), pd.Series([10.0, 10.0]), pd.Series([30.0, 30.0]))
    assert cash.tolist() == [10.0, 5.0] and nonop.tolist() == [30.0, 0.0]


def test_a_pipelines_margin_that_halves_as_revenue_rises_is_no_cycle():
    history = [{"revenue": r, "ebit_margin": m, "ni": 1.0} for r, m in ((100, .2), (150, .05), (160, .2), (170, .2), (180, .2), (190, .2))]
    f = {"kind": "general", "market": "us", "summary": {}, "valuation": {"ttm": {"revenue": 190.0}}, "history": history,
         "damodaran": {"sector": "Energy", "industry": value.PIPELINES}}
    assert value.kind_of(f, {"ebit": 38.0}, 0.08)[0] == "ordinary"
    producer = f | {"damodaran": {"sector": "Energy", "industry": "Oil/Gas (Production and Exploration)"}}
    assert value.kind_of(producer, {"ebit": 38.0}, 0.08)[0] == "cyclical"
    f["history"][1]["revenue"] = 80  # the margin fell with the business: a cycle (the tankers Damodaran files here)
    assert value.kind_of(f, {"ebit": 38.0}, 0.08)[0] == "cyclical"


def test_the_debt_is_weighed_beside_the_values_own_equity(monkeypatch):
    # equity worth 100 / cost - 100 of debt, whatever the price says: the weight found is the value's own
    monkeypatch.setattr(damodaran, "debt_limit", lambda region: 0.9)
    monkeypatch.setattr(rating, "methods", lambda f, k, kind, cons, today, only: {"dcf": {"value": 20 / k["wacc"] - 100}})
    f = {"valuation": {"ttm": {"revenue": 1.0}}}
    found = []
    for price_weight in (0.1, 0.8):  # a dear share and a cheap one
        k = {"debt": 100.0, "cost_debt": 0.05, "cost_equity": 0.10, "tax_marginal": 0.2, "region": "us", "debt_weight": price_weight,
             "shares": 1.0, "fx": 1.0, "outside": 0.0}
        got = rating.weighed(f, k, "ordinary", {}, None)
        worth = 20 / got["wacc"] - 100
        assert got["debt_weight"] == pytest.approx(100 / (100 + worth), abs=2 * rating.CLOSE) and got["stable_wacc"] == got["wacc"]
        found.append(got["debt_weight"])
    assert found[0] == pytest.approx(found[1], abs=2 * rating.CLOSE)
    free = {"debt": 0.0}
    assert rating.weighed(f, free, "ordinary", {}, None) is free


def test_a_cyclicals_price_is_read_as_the_margin_of_its_normal_year():
    path = {"normal": {"margin": 0.1}, "target_margin": 0.1, "growth": [0.04] * 10}
    assert comparables.needs({}, {}, {"path": path}, 10.0, None) == []
    assert comparables.needs({}, {}, {"path": {"growth": [0.04] * 10}, "s2c_source": "regulated: at cost"}, 10.0, None) == []


def test_a_report_asks_for_the_price_of_the_moment(monkeypatch, tmp_path):
    from stockreport import research
    from stockreport.research import sources
    quotes, bars = [{"price": 10.0, "date": "2026-12-11"}, {"price": 11.0, "date": "2026-12-14"}, {"price": 12.0, "date": "2026-12-14"}], []
    monkeypatch.setattr(facts, "folder", lambda m, c: tmp_path)
    monkeypatch.setattr(sources, "tencent", lambda m, c: quotes.pop(0))
    monkeypatch.setattr(facts, "prices", lambda f, m, c, t, age: bars.append(age) or {})
    monkeypatch.setattr(facts, "inputs", lambda *a: {})
    monkeypatch.setattr(facts, "cached", lambda p, age, make: research.cached(p, age, make) if p.name == "tencent.json" else None)
    monkeypatch.setattr(facts, "optional", lambda *a: None)
    ask = lambda: facts.gather("hk", "00148", date.today())["tencent"]["price"]
    # before the open, at midday (the same calendar day, a new trading day: the bars anew too), after the close, and with
    # the source down: the saved one
    assert [ask(), ask(), ask(), ask()] == [10.0, 11.0, 12.0, 12.0] and bars == [0, -1, 0, 0]


def test_a_dividend_moves_toward_the_usual_payout_as_its_market_s_do():
    h = [{"dps": 2.0, "shares": 10.0, "ni": 40.0}] * 4 + [{"dps": 2.66, "shares": 10.0, "ni": 40.0}]
    f = {"kind": "ordinary", "market": "us", "history": h, "valuation": {"dps_rate": 2.7}}
    k, cons = {"fx": 1.0}, {"ntm_eps": 8.0}
    payout = (4 * 20 + 26.6) / 200
    assert value.next_dividend(f, k, cons) == pytest.approx(2.7 + 0.07 * (8 * payout - 2.7))  # the US: smoothed
    assert value.next_dividend(f | {"market": "cn"}, k, cons) == pytest.approx(2.66 + 0.64 * (8 * payout - 2.66))  # from the fiscal year
    assert value.next_dividend(f | {"kind": "reit"}, k, cons) == 2.7
    assert value.usual_dividend(f, k, cons) == pytest.approx(8 * payout)  # what the dividend model values


def test_a_special_dividend_is_not_a_year_s():
    paid = lambda *x: pd.DataFrame(x, columns=["ex_date", "dps"])
    today = date(2026, 12, 14)
    host = paid(("2025-12-31", 0.35), ("2026-03-31", 0.2), ("2026-06-30", 0.92), ("2026-09-30", 0.2))
    assert facts.indicated(host, today) == pytest.approx(0.8)  # a REIT is worth its dividends: 1.67 had counted the 0.72
    hsbc = paid(*[(f"{y}-{md}", p) for y in (2025, 2026) for md, p in (("03-13", 1.8 if y == 2025 else 2.25), ("05-09", 0.5), ("08-14", 0.5), ("11-06", 0.5))])
    assert facts.indicated(hsbc, today) == pytest.approx(4 * 0.5 + 1.3)  # its larger final comes every year: last year's size
    early = paid(*[(d, p) for y in (2024, 2025) for d, p in ((f"{y}-03-12", 1.0), (f"{y}-06-12", 1.0), (f"{y}-09-12", 1.0),
                                                             ("2024-12-12" if y == 2024 else "2025-12-05", 2.0))])
    assert facts.indicated(early, date(2025, 12, 10)) == pytest.approx(5.0)  # both Decembers within a year: one counts
    assert facts.indicated(host.iloc[:3], date(2026, 7, 15)) is None  # too few payments to tell
    monthly = paid(*[(f"2026-{m:02d}-15", 0.145) for m in (8, 9, 10, 11)])
    assert facts.indicated(monthly, today) == pytest.approx(1.74)
    assert facts.indicated(paid(("2025-03-15", 0.5), ("2025-09-15", 0.2), ("2026-03-15", 0.5), ("2026-09-15", 0.2)), today) is None


def test_an_insurer_s_claims_are_a_cost_of_its_revenue():
    year = lambda v: [{"start": "2025-01-01", "end": "2025-12-31", "val": v, "form": "10-K", "filed": "2026-02-10", "fy": 2025, "fp": "FY"}]
    tags = {"NetIncomeLoss": 5.0, "Revenues": 100.0, "CostOfGoodsAndServicesSold": 12.0, "PolicyholderBenefitsAndClaimsIncurredNet": 70.0}
    payload = {"cik": 1, "facts": {"us-gaap": {k: {"units": {"USD": year(v)}} for k, v in tags.items()}}}
    assert sec.parse_annual("X", payload)[0]["gp"] == 18.0  # UnitedHealth's had left the claims out: 127% of its assets
    assert us.parse_statements("X", payload)[["cogs", "gp"]].values.tolist() == [[82.0, 18.0]]
