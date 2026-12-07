"""Stage 48: the type from the past and the outlook, one-offs investigated from what the filings tag, and peers by
Damodaran's industry (the own P/E by its outlook is in test_research_combine.py)."""

import pandas as pd
import pytest

from stockreport.research import compare, oneoff, peers, relative, value


def sheet(revenue, sector="Health Care", industry="Drugs (Pharmaceutical)"):
    return {"kind": "general", "market": "us", "name": "X", "damodaran": {"sector": sector, "industry": industry},
            "valuation": {"ttm": {"revenue": revenue[-1]}}, "history": [{"ebit_margin": 0.3, "revenue": r, "ni": r * 0.3} for r in revenue],
            "summary": {"rev_cagr_3y": (revenue[-1] / revenue[-4]) ** (1 / 3) - 1}}


def test_the_type_reads_the_past_and_the_outlook_and_takes_the_lower(monkeypatch):
    fast = sheet([100, 120, 144, 173, 207, 249])  # 20% a year
    monkeypatch.setattr(value, "forecast_growth", lambda f: None)  # no consensus: the past alone, as before
    assert value.kind_of(fast, {"ebit": 75.0}, 0.06)[0] == "fast_grower"
    monkeypatch.setattr(value, "forecast_growth", lambda f: -0.03)  # a turned outlook (Novo Nordisk's shape)
    kind, why = value.kind_of(fast, {"ebit": 75.0}, 0.06)
    assert kind == "ordinary" and "not ahead" in why and "-3%" in why
    monkeypatch.setattr(value, "forecast_growth", lambda f: 0.40)  # an upturn ahead doesn't make a fast grower of a slow past
    assert value.kind_of(sheet([100, 103, 106, 109, 112, 116]), {"ebit": 35.0}, 0.06)[0] == "ordinary"
    assert value.typing_growth(0.25, fast) == (0.25, " (the consensus's next two years: 40% a year)")
    assert value.typing_growth(None, fast) == (None, "")


def test_the_forecast_growth_needs_the_analysts_and_two_years(monkeypatch):
    f = {"consensus": {"analysts": 5}, "history": [{"revenue": 100.0}], "summary": {"fy_latest": "2025-12-31"},
         "valuation": {"report_currency": "USD"}}
    monkeypatch.setattr(value.forecasts, "revenue_years", lambda *a: ({"2026": 110.0, "2027": 121.0}, None, None))
    assert value.forecast_growth(f) == pytest.approx(0.10)
    assert value.forecast_growth(f | {"consensus": {"analysts": 2}}) is None
    monkeypatch.setattr(value.forecasts, "revenue_years", lambda *a: ({"2026": 110.0}, None, None))
    assert value.forecast_growth(f) is None


def test_a_quarter_out_of_pattern_is_the_item_and_a_season_is_not():
    year = [("2025-03-31", 100.0), ("2025-06-30", 100.0), ("2025-09-30", 101.0), ("2025-12-31", 101.0)]
    q = year + [("2026-03-31", 100.0), ("2026-06-30", 102.0), ("2026-09-30", 130.0)]
    got = oneoff.odd_quarter(q, 0.05)
    assert got["quarter"] == "2026-09-30" and got["excess"] == pytest.approx(29.5)  # over the others' median, 100.5
    assert oneoff.odd_quarter(q, 0.40) is None  # inside the forecasts' spread
    season = year[:2] + [("2025-09-30", 131.0)] + q[3:]
    assert oneoff.odd_quarter(season, 0.05) is None  # the same quarter stood out a year before
    assert oneoff.odd_quarter(q[3:], 0.05) is None  # no year before to tell it from the season (Yahoo's five quarters)
    assert oneoff.odd_quarter(q[-3:], 0.05) is None


def us_sheet(**latest):
    return {"market": "us", "code": "X", "damodaran": {"country": "United States"}, "latest": latest,
            "valuation": {"ttm": {"revenue": 1000.0, "ni": 200.0, "op_income": 260.0}, "report_currency": "USD"}}


def test_what_the_filings_tag_restates_the_trailing_figures(monkeypatch):
    fired = lambda *k: {"year": "2026", "spread": 0.05, "revenue": 0.12, "profit": 0.30, "currencies": [], "report": "USD", "fired": list(k)}
    monkeypatch.setattr(oneoff, "gaps", lambda f: fired("profit"))
    monkeypatch.setitem(value.MARGINAL_TAX, "United States", 0.25)
    got = oneoff.investigate(us_sheet(unusual={"gains": 25.0, "marks_private": 15.0, "impairments": 10.0}))  # the gains add up
    assert got["case"] == "restated" and got["restated"] == {"ni": pytest.approx(200 - 40 * 0.75)}
    assert [i["item"] for i in got["found"]] == ["gains", "impairments"] and got["found"][1]["named_only"]
    # a quarter out of pattern: its excess off revenue, its gross profit off the operating profit, after tax off the profit
    monkeypatch.setattr(oneoff, "gaps", lambda f: fired("revenue"))
    q = [["2025-09-30", 230.0], ["2025-12-31", 230.0], ["2026-03-31", 230.0], ["2026-06-30", 230.0], ["2026-09-30", 310.0]]
    got = oneoff.investigate(us_sheet(quarters=q, gp=600.0))
    assert got["restated"] == pytest.approx({"revenue": 920.0, "ni": 200 - 80 * 0.6 * 0.75, "op_income": 260 - 80 * 0.6})
    monkeypatch.setattr(oneoff, "gaps", lambda f: fired("revenue", "profit"))  # a gain and the quarter: both come off
    got = oneoff.investigate(us_sheet(quarters=q, gp=600.0, unusual={"gains": 40.0}))
    assert got["restated"]["ni"] == pytest.approx(200 - 40 * 0.75 - 80 * 0.6 * 0.75)
    monkeypatch.setattr(oneoff, "gaps", lambda f: fired("revenue"))
    f = oneoff.restate(us_sheet(quarters=q, gp=600.0))
    assert f["valuation"]["ttm"]["revenue"] == 920.0 and f["valuation"]["ttm_reported"]["revenue"] == 1000.0
    nothing = oneoff.investigate(us_sheet())
    assert nothing["case"] == "unexplained" and not nothing["restated"]
    monkeypatch.setattr(oneoff, "gaps", lambda f: fired("revenue") | {"currencies": ["USD"], "report": "DKK"})
    assert oneoff.investigate(us_sheet())["case"] == "currency"
    monkeypatch.setattr(oneoff, "gaps", lambda f: fired())
    assert oneoff.restate(us_sheet())["valuation"]["ttm"]["revenue"] == 1000.0  # nothing fired: the sheet as it was


def test_cn_core_profit_restates_the_profit(monkeypatch):
    monkeypatch.setattr(oneoff, "gaps", lambda f: {"year": "2026", "spread": 0.05, "revenue": 0.0, "profit": 0.2, "currencies": [],
                                                    "report": "CNY", "fired": ["profit"]})
    monkeypatch.setattr(oneoff, "cn_core", lambda f: 170.0)
    f = us_sheet() | {"market": "cn", "damodaran": {"country": "China"}}
    got = oneoff.investigate(f)
    assert got["found"][0]["item"] == "非经常性损益" and got["found"][0]["amount"] == 30.0 and got["restated"] == {"ni": 170.0}


def test_the_trigger_is_the_forecasts_own_spread(monkeypatch):
    c = {"eps": {"2026": 2.0}, "eps_yahoo": {"2026": 2.0}, "yahoo_years": {"2026": {"eps_high": 2.2}}, "currency": "USD"}
    f = us_sheet() | {"consensus": c, "summary": {"fy_latest": "2025-12-31"}}
    f["valuation"] |= {"shares": 90.0}
    monkeypatch.setattr(oneoff.yahoo, "load_fx", lambda: {"USD": 1.0})
    monkeypatch.setattr(oneoff.forecasts, "revenue_years", lambda *a: ({"2026": 950.0}, None, None))
    g = oneoff.gaps(f)
    assert g["spread"] == pytest.approx(0.10) and g["revenue"] == pytest.approx(1000 / 950 - 1) and g["fired"] == ["profit"]
    assert g["profit"] == pytest.approx(200 / 90 / 2.0 - 1)  # 11% above, beyond the 10% spread
    c["yahoo_years"]["2026"]["eps_high"] = 2.0  # no spread: nothing to measure the gap by
    assert oneoff.gaps(f) is None


def test_an_unexplained_gap_lowers_the_trailing_methods_low_end():
    rows = lambda: [{"method": m, "low": 100.0} for m in ("pe_own", "regression", "pe_peers", "evs_peers", "dcf")]
    gap = {"case": "unexplained", "fired": ["revenue", "profit"], "revenue": 0.1, "profit": 0.25}
    r = rows()
    oneoff.widen(r, gap, {"pe_peers": True, "evs_peers": False})
    assert [x["low"] for x in r] == pytest.approx([80.0, 80.0, 100.0, 80.0, 100.0])  # forecasts and the DCF aren't trailing
    r = rows()
    oneoff.widen(r, gap | {"case": "restated"}, {})
    assert [x["low"] for x in r] == [100.0] * 5


def test_page_one_names_the_item_or_the_gap():
    base = {"year": "2026", "spread": 0.05, "revenue": 0.07, "profit": 0.11, "fired": ["revenue", "profit"], "report": "DKK",
            "currencies": []}
    found = base | {"case": "restated", "found": [{"item": "quarter out of pattern", "amount": 18e9, "quarter": "2026-03-31"}],
                    "restated": {"revenue": 315.6e9}}
    text = compare.one_off_line({"one_off": found})
    assert "公告里找到：季度数字异常" in text and "2026-03-31" in text and "剔除后" in text
    assert "区间的下沿" in compare.one_off_line({"one_off": base | {"case": "unexplained", "found": [], "restated": {}}})
    assert "汇率" in compare.one_off_line({"one_off": base | {"case": "currency", "currencies": ["USD"], "found": [], "restated": {}}})
    assert compare.one_off_line({"one_off": base | {"case": "none"}}) is None and compare.one_off_line({}) is None


def test_the_regression_level_is_his_industry_where_it_has_members_else_his_sector():
    s = pd.DataFrame({"his_industry": ["Drugs"] * relative.LEAST + ["Tobacco"] * 3 + [None] * 2,
                      "his_sector": ["Health Care"] * relative.LEAST + ["Consumer Staples"] * 3 + [None] * 2})
    assert list(relative.level(s)) == ["Drugs"] * relative.LEAST + ["Consumer Staples"] * 3 + ["none"] * 2


def test_the_closest_are_taken_from_his_industry_when_it_has_enough():
    n = peers.CLOSEST
    g = pd.DataFrame({"industry": ["Drugs"] * n + ["Biotech"] * 5})
    assert set(relative.first_industry(g, "Drugs")["industry"]) == {"Drugs"}
    assert len(relative.first_industry(g, "Biotech")) == n + 5  # too few in the industry: the sector's
