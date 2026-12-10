"""Stage 49c: a utility's dividend against its FCFE, rate regulation read from ASC 980, the FCFE model above 110%."""

import pytest

from stockreport.research import judge, us, value
from tests.test_stage49 import build  # noqa: F401  (the fixture)


def history(fcf: float, div: float, debt: tuple[float, float]) -> dict:
    h = [{"debt": debt[0]}] + [{"fcf": fcf / 5, "div_paid": -div / 5, "debt": None} for _ in range(5)]
    h[-1]["debt"] = debt[1]
    return {"history": h}


def test_the_dividend_cover_counts_the_debt_raised():
    # Southern's shape: free cash flow -6 over 5 years against dividends 14.7, with 20.7 of debt raised for the capital
    # its regulated structure funds with debt; Damodaran checks dividends against FCFE (Con Ed: 92%), not FCF
    f = history(-6.0, 14.7, (45.7, 66.4))
    assert judge.cover(f) == pytest.approx((-6.0 + 20.7) / 14.7)
    assert judge.cover(history(-6.0, 14.7, (45.7, 45.7))) < 0  # nothing raised: nothing covered, as before
    assert judge.cover(history(80.0, 100.0, (0.0, 0.0))) == pytest.approx(0.8)  # no debt: free cash flow, as before


def test_a_regulated_utility_s_fcfe_leaves_out_the_rate_base_s_growth():
    # Dominion's 2021-25: operating cash flow 24.69, depreciation 11.88, capex 49.14, dividends 11.0; its growth beyond
    # depreciation, funded by debt, new shares and asset sales at its regulated structure, earns its cost
    f = history(24.69 - 49.14, 11.0, (40.0, 48.8))
    for x, ocf, da in zip(f["history"][1:], [4.04, 3.7, 6.57, 5.02, 5.36], [2.12, 2.44, 2.58, 2.35, 2.39]):
        x |= {"ocf": ocf, "da": da}
    f["damodaran"] = {"industry": "Power", "sector": "Utilities", "country": "United States"}
    assert judge.cover(f) < 0  # not rate-regulated by its 10-K: the general FCFE
    assert judge.cover(f | {"regulated": True}) == pytest.approx(12.81 / 11.0)
    assert judge.main_order(f | {"regulated": True}, "income")[0][0] == "ddm"
    paid_little = f | {"regulated": True, "history": [x | ({"div_paid": x["div_paid"] / 3} if "div_paid" in x else {}) for x in f["history"]]}
    assert judge.fcfe_payout(paid_little) < 0.8 and judge.main_order(paid_little, "income")[0][0] == "ddm"  # NextEra:
    # what it doesn't pay goes into its rate base, not into cash kept
    f["history"][2]["da"] = None
    assert judge.cover(f | {"regulated": True}) < 0  # depreciation missing in a year: the general FCFE


def test_rate_regulation_is_read_from_asc_980():
    fact = lambda end, form="10-K": {"end": end, "val": 1.0, "form": form}
    ni = {"NetIncomeLoss": {"units": {"USD": [{"start": "2025-01-01", "end": "2025-12-31", "val": 1.0, "form": "10-K"}]}}}
    payload = lambda tags: {"facts": {"us-gaap": ni | tags}}
    assert us.rate_regulated(payload({"NetRegulatoryAssets": {"units": {"USD": [fact("2025-12-31")]}}})) is True
    assert us.rate_regulated(payload({"RegulatoryLiabilityNoncurrent": {"units": {"USD": [fact("2025-12-31")]}}})) is True
    assert us.rate_regulated(payload({})) is False  # a merchant generator tags none
    assert us.rate_regulated(payload({"RegulatoryAssets": {"units": {"USD": [fact("2019-12-31")]}}})) is False  # long gone
    assert us.rate_regulated(payload({"DeferredTaxAssetsRegulatoryAssetsAndLiabilities": {"units": {"USD": [fact("2025-12-31")]}}})) is False
    assert us.rate_regulated({"facts": {}}) is None  # no annual report in SEC's data
    power = {"damodaran": {"industry": "Power", "sector": "Utilities", "country": "United States"}}
    assert value.rate_regulated(power | {"regulated": True})  # Southern: his Power, a regulated utility by its 10-K
    assert not value.rate_regulated(power | {"regulated": False})  # Constellation
    assert not value.rate_regulated(power)  # no answer: his two regulated industries only (stage 49b)
    assert value.rate_regulated({"damodaran": {"industry": "Utility (General)", "sector": "Utilities", "country": "United States"}})
    assert not value.rate_regulated({"damodaran": {"industry": "Utility (General)", "sector": "Utilities", "country": "China"},
                                     "regulated": True})
    assert not value.rate_regulated({"damodaran": {"industry": "Oil/Gas Distribution", "sector": "Energy",
                                                   "country": "United States"}, "regulated": True})  # a pipeline


def test_dividends_above_their_fcfe_stay_on_the_fcfe_model():
    assert judge.main_order(history(100.0, 153.0, (0.0, 0.0)), "income")[0][0] == "ddm"  # PSEG: 153% of FCFE
    assert judge.main_order(history(100.0, 60.0, (0.0, 0.0)), "income")[0][0] == "dcf"  # cash kept: the DCF
    assert judge.main_order(history(-10.0, 60.0, (0.0, 0.0)), "income")[0][0] == "dcf"  # no FCFE at all


def test_the_year_is_read_against_its_industry_first(build, monkeypatch):
    """A 卖出 by the value set against its industry's base case (stage 49c): a utility's +15% against utilities', not
    against the megacaps that dominate its DCF group's."""
    from stockreport.research import compare, rating
    plain = rating.markets.worth
    monkeypatch.setattr(rating.markets, "worth", lambda *a, **kw: (m := plain(*a, **kw)) and m | {"year": 0.20})
    v = build(centre=1.6, industry_year=0.05)  # its group's +20% would let the 卖出 stand; its industry's +5% doesn't
    assert (v["rating"], v["state"], v["year_basis"], v["year_bar"]) == ("持有", "year", "industry", 0.05)
    assert "同行业公司基准情形的中位水平" in compare.rating_why(v)
    v = build(centre=1.6)  # an industry without ten base cases: its group's
    assert (v["rating"], v["year_basis"]) == ("卖出", "group")


def test_the_industrys_year_reads_its_members(monkeypatch):
    import pandas as pd
    from datetime import date
    from stockreport.research import market
    t = pd.DataFrame({"industry": ["Power"] * 10 + ["Software"] * 10, "mcap": [1.0] * 20,
                      "target": [1.05] * 10 + [1.30] * 10, "dividend": [0.03] * 10 + [0.0] * 10})
    monkeypatch.setattr(market, "values", lambda m, today: t)
    assert market.industry_year("us", date(2026, 12, 9), "Power") == pytest.approx(0.08)
    assert market.industry_year("us", date(2026, 12, 9), "Water") is None  # no members: the group's
    assert market.industry_year("us", date(2026, 12, 9), None) is None


def test_the_moat_reads_returns_without_acquired_goodwill():
    # an acquirer: 10 after tax on capital 120 (8.3%) of which 60 is goodwill: 16.7% on the business it runs
    year = {"roic": 10 / 120, "equity": 100.0, "debt": 30.0, "cash": 10.0, "nonop": 0.0, "goodwill": 60.0}
    f = {"valuation": {"balance": {}}, "history": [year] * 5 + [year | {"goodwill": None}, year | {"goodwill": 130.0}]}
    r = value.organic_returns(f)
    assert r[0] == pytest.approx(10 / 60)
    assert r[5] == pytest.approx(10 / 120)  # no goodwill: as before
    assert r[6] == pytest.approx(10 / 120)  # goodwill above the capital: its return with goodwill
    assert value.line_rows(f, {}, "roic", 10).iloc[0] == pytest.approx(10 / 60)


def test_a_lender_whose_interest_is_above_its_revenue_is_valued_as_a_bank():
    from stockreport.research import facts
    assert facts.lender(408.4, 1221.5)  # Farmer Mac's 2025: revenue net of the cost of the money it lends
    assert not facts.lender(4000.0, 300.0) and not facts.lender(None, 10.0) and not facts.lender(0.0, 10.0)
    fin = "Financial Svcs. (Non-bank & Insurance)"
    assert facts.kind_of("us", fin, "Financials", "other", lends=True) == "bank"
    assert facts.kind_of("us", fin, "Financials", "other") == "general"  # a card network, an exchange
    assert facts.kind_of("us", "Machinery", "Industrials", "other", lends=True) == "general"  # an indebted industrial


def test_a_year_without_capex_is_missing_not_zero():
    """Con Edison tagged capex under one concept to 2022 and another after: counting none read its operating cash flow
    as free cash flow (stage 49c)."""
    import pandas as pd
    from stockreport.research import checks
    a = pd.DataFrame({"ocf": [5.0, 6.0, 7.0], "capex": [4.0, None, 5.0]})
    assert checks.fcf(a).tolist()[::2] == [1.0, 2.0] and pd.isna(checks.fcf(a).iloc[1])
    assert checks.fcf(a.assign(capex=None)) is None


def test_a_filled_key_doesnt_repeat_the_words_before_it():
    from stockreport.research import compare, words
    k = {"gap": ("", "高 17.2%"), "share": ("", "1%"), "word": ("", "很高")}
    assert words.fill("目标价比市场目标价高{gap}", k) == "目标价比市场目标价高 17.2%"  # Con Edison's 高高
    assert words.fill("比市场低{gap}", k) == "比市场低高 17.2%"  # another word: left for the check that reads it
    assert words.fill("同类公司里只有{share}做到过，要求{word}", k) == "同类公司里只有1%做到过，要求很高"
    v = {"year_bar": 0.183, "year_basis": "industry"}
    assert (compare.year_peers(v), compare.year_figure(v)) == ("同行业公司基准情形的中位水平", "+18.3%")
    assert compare.year_peers({"year_bar": 0.08, "year_basis": "market"}) == "大盘的要求回报"


def test_the_margin_s_source_is_three_keys_for_the_words():
    from stockreport.research import compare
    path = {"margin": [0.586, 0.56, 0.535], "target_margin": 0.3489, "margin_source": "own 8-year median",
            "margin_spell": 3, "margin_gap": 0.237}
    assert compare.margin_parts(path) == ("34.9%", "自身 8 年中位数", "差距 23.7 个百分点，已持续 3 年以上，按同类差距的历史速度收窄")
    blend = {"margin": [0.1], "target_margin": 0.2, "margin_source": value.BLEND, "margin_peers": 12, "margin_quartiles": (0.1, 0.3)}
    assert compare.margin_words(blend) == "趋向自身 8 年中位数和业务最接近公司的中位数（按比例） 20.0%（三个市场里毛利率、研发占比和行业最接近的 12 家，中间一半在 10.0% 到 30.0%）"


def test_a_regulated_utility_s_cash_checks_read_its_own_cash():
    # the dividend model's premise applied to the blocks: the screen failed on 5-year free cash flow alone
    f = history(-24.0, 11.0, (40.0, 48.8))
    for x, ocf, da in zip(f["history"][1:], [4.04, 3.7, 6.57, 5.02, 5.36], [2.12, 2.44, 2.58, 2.35, 2.39]):
        x |= {"ocf": ocf, "da": da}
    f |= {"damodaran": {"industry": "Power", "sector": "Utilities", "country": "United States"},
          "checks": {"quality_screen": {"result": "exclude", "failed": ["fcf_5y"]}, "checklist": {"fcf_negative_3y": True},
                     "income": {"uncovered_years_5y": 5}}}
    assert {b["check"] for b in judge.checks(f, "income")["block"]} == {"quality_screen", "checklist_veto", "dividend_uncovered"}
    assert judge.checks(f | {"regulated": True}, "income")["block"] == []  # 2 of 5 years under 2.2 a year: not recurring
    f["checks"]["quality_screen"]["failed"] = ["fcf_5y", "roe_10y"]
    assert [b["why"] for b in judge.checks(f | {"regulated": True}, "income")["block"]] == ["failed: roe_10y"]


def test_without_a_trailing_figure_on_its_basis_the_base_case_reads_the_consensus_s_own_growth(monkeypatch):
    # Danaher's members' row set GAAP 6.16 against its consensus's 8.59 for this year: +50% where the consensus said +8%
    from datetime import date
    from stockreport.research import forecasts
    monkeypatch.setattr(forecasts.yahoo, "load_fx", lambda: {"USD": 0.14})
    f = {"market": "us", "summary": {"fy_latest": "2025-12-31"}, "latest": {"period": "2026-09-30"}, "valuation": {"ttm": {"ni": 6.16}},
         "consensus": {"source": "snapshot", "currency": "USD", "eps": {"2026": 8.59, "2027": 9.30, "2028": 10.1}}}
    got = forecasts.consensus_years(f, {"shares": 1.0, "currency": "USD"}, date(2026, 12, 9))
    assert got["eps0"] == pytest.approx(got["ntm_eps"] * 8.59 / 9.30) and got["basis_gap"] == 0.0
    assert "FY2026 -> FY2027" in got["eps0_basis"]
    v = {"ttm": {"ni": 6.16, "revenue": 24.0}, "shares": 1.0, "pe_ttm": 37.0}
    b = judge.base("ordinary", 228.0, v, got, 0.0)  # today's forward P/E held on the next 12 months a year on
    assert b["step"] == "forward" and b["growth"] == pytest.approx(got["ntm12_eps"] / got["ntm_eps"] - 1)
    assert 0.08 < b["growth"] < 0.09 and b["now"] == pytest.approx(228.0 / got["ntm_eps"])  # +8.5%, not +50%
    b = judge.base("ordinary", 228.0, v, got | {"ntm12_eps": None}, 0.0)  # Hong Kong's two years: this year's step
    assert b["step"] == "fiscal" and b["growth"] == pytest.approx(9.30 / 8.59 - 1)
    f["consensus"]["eps"].pop("2027")
    assert forecasts.consensus_years(f, {"shares": 1.0, "currency": "USD"}, date(2026, 12, 9))["eps0"] is None
