"""Research stage 10: the valuation math against published examples and hand computations."""

import json
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from stockreport.config import CONFIG
from stockreport.research import forecasts, dcf, fade, judge, market, rating, sheet, texts, value

# Damodaran's simple Ginzu (fcffsimpleginzu.xlsx, downloaded 2026-11-09 from pages.stern.nyu.edu/~adamodar): his
# worked example, Almarai (SAR millions), with the spreadsheet's default assumptions. Its valuation output sheet shows
# PV of the 10 years' cash flows 16,394.54, terminal value 43,858.82, value of operating assets 37,517.53, equity
# 31,015.53 and 7.1878 a share; the cost of capital worksheet 7.0550%.
ALMARAI = {"revenue": 21765.4, "ebit": 3060.9, "rf": 0.0458, "mature_erp": 0.0423, "wacc": 0.070550157406465405,
           "s2c": 1.7085376710318929, "debt": 45063, "minority": 1558, "cash": 19000, "nonop": 21119, "shares": 4315}


def ginzu_paths(g1: float, g2_5: float, g_term: float, m1: float, m_target: float, convergence: int, tax_eff: float,
                tax_marginal: float, wacc0: float, wacc_term: float) -> dict:
    """The simple Ginzu's year 1-10 paths: growth g1 in year 1, g2_5 in years 2-5, falling in equal steps to the stable
    growth by year 10; the margin m1 in year 1 moving in equal steps to the target by the convergence year; the
    effective tax rate in years 1-5 moving to the marginal rate by year 10; the cost of capital in years 1-5 moving to
    the stable one by year 10."""
    growth = [g1] + [g2_5] * 4 + [g2_5 - (g2_5 - g_term) / 5 * k for k in range(1, 6)]
    margin = [m1] + [m_target if t > convergence else m_target - (m_target - m1) / convergence * (convergence - t)
                     for t in range(2, 10 + 1)]
    return {"growth": growth, "margin": margin, "tax": dcf.steps(tax_eff, tax_marginal), "wacc": dcf.steps(wacc0, wacc_term)}


def test_dcf_matches_damodarans_ginzu_example():
    a, margin = ALMARAI, ALMARAI["ebit"] / ALMARAI["revenue"]
    stable = a["rf"] + a["mature_erp"]
    p = ginzu_paths(0.05, 0.05, a["rf"], margin, margin, 5, 0.175, 0.25, a["wacc"], stable)
    assert p["growth"][5] == pytest.approx(0.04916) and p["tax"][5] == pytest.approx(0.19) and p["wacc"][9] == pytest.approx(0.0881)
    r = dcf.fcff(a["revenue"], p["growth"], p["margin"], p["tax"], [a["s2c"]] * 10, p["wacc"], a["rf"], stable, [], 0.25)
    assert r["fcff"][0] == pytest.approx(1982.6967, abs=1e-3) and r["reinvestment"][9] == pytest.approx(939.0341, abs=1e-3)
    assert r["pv_flows"] == pytest.approx(16394.5389, abs=1e-3) and r["terminal_value"] == pytest.approx(43858.8187, abs=1e-3)
    assert r["operating"] == pytest.approx(37517.5308, abs=1e-3)
    equity = dcf.equity_value(r["operating"], a["debt"], a["cash"], a["nonop"]) - a["minority"]  # his sheet: at book
    assert equity == pytest.approx(31015.5308, abs=1e-3) and equity / a["shares"] == pytest.approx(7.18784, abs=1e-5)


def test_cost_of_capital_matches_ginzu_worksheet():
    # the worksheet: unlevered beta 0.46942, ERP 5.5808%, market equity 4,315 x 72.28, debt 39,953.64 at market
    # value, pre-tax cost of debt 5.2803%, marginal tax 25% -> cost of equity 7.4515%, cost of capital 7.0550%
    equity, debt = 4315 * 72.28, 351841.84461186395 - 4315 * 72.28
    beta = 0.46942377677075875 * (1 + (1 - 0.25) * debt / equity)  # relevered for its debt
    coe = 0.0458 + beta * 0.055808146436763538
    assert coe == pytest.approx(0.074514660, abs=1e-8)
    assert dcf.wacc(equity, debt, coe, 0.052803, 0.25) == pytest.approx(0.070550157, abs=1e-8)


def test_nol_shields_income_until_used():
    r = dcf.fcff(100, [0.0] * 10, [-0.1, 0.1] + [0.2] * 8, [0.25] * 10, [1.0] * 10, [0.1] * 10, 0.0, 0.1, [], 0.25, nol=5)
    assert r["nopat"][:3] == pytest.approx([-10, 10, 20 - 15 * 0.25])  # the loss adds 10 to 5; 15 shields 10, then 5 of 20


def test_synthetic_rating_spread():
    table = [{"low": -1e5, "high": 1.249999, "rating": "Caa/CCC", "spread": 0.0885},
             {"low": 1.25, "high": 8.499999, "rating": "A2/A", "spread": 0.0078},
             {"low": 8.5, "high": 1e5, "rating": "Aaa/AAA", "spread": 0.004}]
    assert dcf.spread(3.0, table) == ("A2/A", 0.0078) and dcf.spread(None, table) == ("Aaa/AAA", 0.004)
    assert dcf.spread(8.4999995, table)[0] == "A2/A" and dcf.spread(-2, table)[0] == "Caa/CCC"


def test_justified_pb_and_excess_return_agree():
    assert dcf.justified_pb(0.15, 0.10, 0.04) == pytest.approx(11 / 6)
    # constant ROE, payout and cost: the excess-return model's value over book is the justified P/B with g = ROE x retention
    # (excess returns lasting 3,000 years stand for ever)
    roe, payout, coe = 0.12, 0.5, 0.09
    r = dcf.excess_return(100, [roe] * 10, [roe * (1 - payout)] * 10, [coe] * 10, [roe] * 3000, coe, roe * (1 - payout))
    assert r["value"] / 100 == pytest.approx(dcf.justified_pb(roe, coe, roe * (1 - payout)))
    assert dcf.excess_return(100, [coe] * 10, [0.05] * 10, [coe] * 10, [], coe, 0.03)["value"] == pytest.approx(100)
    assert r["years"][1]["book"] == pytest.approx(106) and r["years"][0]["excess"] == pytest.approx(3)


def test_implied_cost_of_equity_inverts_justified_pb():
    # a bank at 0.8 times book earning 12% with 1% growth prices a 14.75% cost of equity
    assert dcf.implied_cost_equity(0.12, 0.8, 0.01) == pytest.approx(0.1475)
    assert dcf.justified_pb(0.12, dcf.implied_cost_equity(0.12, 0.8, 0.01), 0.01) == pytest.approx(0.8)


def test_two_stage_dividend_discount():
    # 2.00 growing 10% for 2 years, then 3% at 8%: 2.2/1.08 + 2.42/1.08^2 + 2.42 x 1.03 / 0.05 / 1.08^2
    assert dcf.ddm(dcf.grown(2.2, [0.10]), 0.08, 0.03) == pytest.approx(2.2 / 1.08 + 2.42 / 1.08 ** 2 + 49.852 / 1.08 ** 2)
    assert dcf.ddm(dcf.grown(1.03, [0.03] * 9), 0.08, 0.03) == pytest.approx(1.03 / 0.05)


def test_dividends_follow_the_forecast_profit_then_the_economy():
    after = [0.04] * 5 + [0.03] * 5  # stage 51: the consensus's growth rate isn't carried past its own years
    paid = value.dividends(0.5, [1.0, 1.5], after)
    assert paid[:3] == pytest.approx([0.5, 0.75, 0.75 * 1.04]) and len(paid) == 10
    assert value.dividends(0.84, [0.24, 0.69], after)[:3] == pytest.approx([0.84, 0.84, 0.84 * 1.04])  # Weyerhaeuser:
    # above the profit, it stays until the profit covers it
    assert value.dividends(1.2, [1.0, 0.5], after)[1] == pytest.approx(0.6)  # and falls with it
    assert value.dividends(0.5, [], after) == pytest.approx(dcf.grown(0.5, after[1:]))


def test_the_normal_year_counts_each_year_by_its_capital(monkeypatch):
    # stage 51: 1 on 1 of capital and 1 on 9: the cycle earned 2 on 10, not the two ratios' mean of 56%
    rows = [{"ebit_margin": 0.1, "revenue": 10.0, "equity": c} for c in (1.0, 9.0)] * 5
    monkeypatch.setattr(value, "capital", lambda f, x: x["equity"])
    monkeypatch.setattr(value, "capital_now", lambda f, k: 20.0)
    n = value.normal({"history": rows, "valuation": {"ttm": {"revenue": 10.0}}}, {})
    assert (n["roc"], n["ebit"], n["revenue"]) == pytest.approx((0.2, 4.0, 40.0))


def test_reverse_solves_for_the_price():
    f = lambda g: dcf.ddm(dcf.grown(1.0 + g, [g] * 4), 0.09, 0.03)
    g = dcf.solve(f, 25.0, -0.5, 1.0)
    assert f(g) == pytest.approx(25.0, abs=1e-5) and dcf.solve(f, 1e6, -0.5, 1.0) is None


def test_forward_twelve_months_weights_fiscal_years():
    eps = {"2026": 60.0, "2027": 72.0, "2028": 84.0}
    assert forecasts.forward(eps, 12, date(2026, 11, 9), 0) == pytest.approx(60 * 2 / 12 + 72 * 10 / 12)
    assert forecasts.forward(eps, 9, date(2026, 11, 9), 0) == pytest.approx(72 * 11 / 12 + 84 / 12)  # FY to September
    assert forecasts.forward(eps, 12, date(2026, 11, 9), 24) is None  # December 2028-October 2029 isn't covered


def test_moat_is_graded():
    # a return above its 8% cost in all 8 years, median 21.5% against a 6% stable cost: an excess of 15.5 points kept
    # 90% a year, so stable year 1 (year 11) earns 6% + 15.5% x 0.9^11 on new capital, for Morningstar's 15 years
    import pandas as pd
    always = pd.Series([0.20, 0.25, 0.18, 0.22, 0.30, 0.21, 0.24, 0.19])
    m = value.moat(always, 0.08, 0.06, 0.9)
    assert m["moat"] and m["track"] == 1.0 and m["ronic"][0] == pytest.approx(0.06 + 0.155 * 0.9 ** 11)
    assert len(m["ronic"]) == 15 and m["start"] == pytest.approx(0.06 + 0.155 * 0.9 ** 10)
    weak = value.moat(always.replace(0.18, 0.07), 0.08, 0.06, 0.9)  # one year below its cost: 7 of 8, not none
    assert weak["track"] == 7 / 8 and weak["ronic"][0] == pytest.approx(0.06 + 7 / 8 * (weak["edge"]) * 0.9 ** 11)
    assert value.moat(always[:4], 0.08, 0.06, 0.9)["ronic"] == []  # under 5 years: no record
    assert not value.moat(pd.Series([0.05] * 8), 0.08, 0.06, 0.9)["moat"]  # below its cost


def test_terminal_value_fades_to_the_cost_of_capital():
    # no excess years: the Ginzu's NOPAT (1 - g / WACC) / (WACC - g) = NOPAT / WACC; one year at 20% then the cost
    assert dcf.terminal(10.0, 0.03, 0.08, []) == pytest.approx(10 * (1 - 0.03 / 0.08) / 0.05) == pytest.approx(125)
    assert dcf.terminal(10.0, 0.03, 0.08, [0.20]) == pytest.approx(10 * (1 - 0.03 / 0.2) / 1.08 + 10.3 / 0.08 / 1.08)


def test_stable_growth_passes_the_sensitivity_test():
    # a fixed payout's perpetuity 1 / (r - g): +0.5 point raises it at most 1/9 when r - g >= 5 points (the skill's rule)
    assert dcf.tested_growth(lambda g: 1 / (0.08 - g), 0.04) == pytest.approx(0.03, abs=1e-6)
    assert dcf.tested_growth(lambda g: 1 / (0.10 - g), 0.04) == 0.04
    # a return on new capital equal to its cost: growth adds nothing, so the riskless rate stands even 1 point from r
    assert dcf.tested_growth(lambda g: dcf.terminal(1.0, g, 0.058, []), 0.048) == 0.048


def test_uncertainty_level_from_the_scenarios_widened_by_a_red_flag():
    # bear-to-bull half-range 15%: low (a 20% discount covers it); 25%: medium; a red flag or a failed group one level up
    assert judge.uncertainty(100, 85, 115)["level"] == "low"
    assert judge.uncertainty(100, 75, 125)["level"] == "medium"
    u = judge.uncertainty(100, 75, 125, 1)
    assert (u["level"], u["level_scenarios"]) == ("high", "medium")
    assert judge.uncertainty(100, 75, 125, 9)["level"] == "extreme"  # capped at the widest
    assert judge.uncertainty(100, 0, 160)["level"] == "extreme"  # 80% is more than very high's 50%
    assert judge.uncertainty(0.0, 0.0, 0.0)["level"] == "extreme"  # no value: the widest
    assert judge.uncertainty(100, 65, 135)["level"] == "high"  # how sure the value is; since stage 51 it rates nothing


def test_the_rating_is_a_rank_within_the_market():
    # stage 51: 买入 the top 53% of the members' estimates, 卖出 the bottom 12% (J.P. Morgan's published distribution)
    e = np.linspace(-0.05, 0.05, 101)
    cuts = {"buy": float(np.quantile(e, 0.47)), "sell": float(np.quantile(e, 0.12)), "estimates": e, "gaps": np.array([])}
    assert judge.band(0.0, cuts) == ("买入", pytest.approx(0.5)) and judge.band(-0.004, cuts)[0] == "持有"
    assert judge.band(-0.039, cuts)[0] == "卖出" and judge.band(1.0, cuts) == ("买入", 1.0)
    # a place among the members: ties counted half, so a member's own place reads the same from the table or its report
    assert judge.share_below(2.0, np.array([1.0, 2.0, 3.0, 4.0])) == pytest.approx(0.375)
    assert judge.share_below(9.0, np.array([1.0, 2.0])) == 1.0 and judge.share_below(0.0, np.array([1.0, 2.0])) == 0.0
    # the parts: each place centred times its weight (config [rating]); outside the snapshot or without a value, the middle
    x, w = judge.estimate("hk", 0.9, 0.2), {k: CONFIG["rating"][f"{k}_slope"]["hk"] for k in ("score", "gap")}
    assert x["parts"] == {"score": pytest.approx(w["score"] * 0.4), "gap": pytest.approx(w["gap"] * -0.3)} and x["scored"]
    assert judge.estimate("us", None, None)["total"] == 0.0 and not judge.estimate("us", None, None)["scored"]
    # each scenario input's quartile effect combined as independent: 30 and 40 down give 50; up 10 and 0 give 10
    assert judge.scenarios(100, {"a": (70, 110), "b": (60, 100)}) == (pytest.approx(50), pytest.approx(110))
    assert judge.scenarios(100, {"a": (0, 150), "b": (10, 100)})[0] == 0  # never below 0


def test_skills_checks_block_or_widen():
    base = {"quality_screen": {"result": "exclude", "failed": ["net_margin_avg"]}, "checklist": {"fcf_negative_3y": False},
            "income": {"uncovered_years_5y": 3}, "beneish": {"m_score": -1.5},
            "earnings_signals": {"receivables_faster": True, "inventory_faster": False, "cash_below_profit_widening": True}}
    acts = judge.checks({"checks": base}, "ordinary")
    assert [a["check"] for a in acts["block"]] == ["quality_screen"]  # the dividend gate is the income types'
    assert [a["check"] for a in acts["widen"]] == ["beneish", "earnings_signals"]
    assert [a["check"] for a in judge.checks({"checks": base}, "income")["block"]] == ["quality_screen", "dividend_uncovered"]
    assert judge.checks({"checks": base}, "reit")["block"] == []  # a REIT's free cash flow isn't measured
    assert judge.checks({"checks": base}, "loss_making")["block"] == []  # the screen fails a loss-maker by construction
    assert judge.checks({"checks": base}, "bank")["widen"] == []  # financials skip the industrial tests


def test_dividend_cover_over_five_years():
    years = [{"fcf": 80.0, "div_paid": -100.0}] * 4 + [{"fcf": 120.0, "div_paid": -100.0}]
    assert judge.cover({"history": years}) == pytest.approx(440 / 500)
    assert judge.cover({"history": years[:4]}) is None  # fewer than 5 years
    assert judge.cover({"history": years[:4] + [{"fcf": None, "div_paid": -100.0}]}) is None  # a REIT reports no capex
    assert judge.cover({"history": [{"fcf": 80.0, "div_paid": 0.0}] + years[1:]}) == pytest.approx(1.1)  # a year of none is reported


def test_an_income_stock_paying_far_below_its_fcfe_is_valued_on_free_cash_flow():
    # 五粮液's shape: 5 years of FCF 145 against dividends 87 (60%), no debt: Damodaran's FCFE model (the DCF) is the
    # main method; dividends 81% of FCFE stay with the dividend model; debt repaid lowers FCFE (more paid out of it)
    def f(fcf, div, debt=(0.0, 0.0)):
        h = [{"debt": debt[0]}] + [{"fcf": fcf / 5, "div_paid": -div / 5, "debt": None} for _ in range(5)]
        h[-1]["debt"] = debt[1]
        return {"history": h}
    assert judge.fcfe_payout(f(145.0, 87.0)) == pytest.approx(0.6)
    assert judge.main_order(f(145.0, 87.0), "income") == (["dcf", "ddm", "yield_own"], pytest.approx(0.6))
    assert judge.main_order(f(100.0, 81.0), "income") == (value.METHODS["income"], None)
    assert judge.fcfe_payout(f(100.0, 81.0, (64.0, 0.0))) == pytest.approx(81 / 36)  # FCFE 100 - 64 repaid: above 110%
    # above 110%: the dividend model pays what FCFE covers, the FCFE model itself (stage 49c): it stays main
    assert judge.main_order(f(100.0, 81.0, (64.0, 0.0)), "income") == (value.METHODS["income"], None)
    assert judge.main_order(f(-10.0, 50.0), "income")[1] == float("inf")  # no free cash flow to pay it from
    assert judge.main_order(f(145.0, 87.0), "reit") == (value.METHODS["reit"], None)  # a REIT's FCF isn't measured


def test_tail_scenario_breakeven():
    f = {"damodaran": {"country": "China"}, "market": "us", "valuation": {"report_currency": "CNY"}, "other_listings": []}
    rate = lambda x: "买入" if x >= 125 else "持有" if x > 100 / 1.2 else "卖出"  # the rating at a value against its market
    t = judge.tail(f, {"vie": True}, 150.0, rate, "买入")
    # a 买入 falls a step when (1 - p) x 150 < 125: p = 1 - 125 / 150
    assert [x["risk"] for x in t] == ["vie", "delisting"] and t[0]["breakeven"] == pytest.approx(1 - 125 / 150)
    assert judge.tail(f, {"vie": True}, 150.0, rate, "持有")[0]["breakeven"] == pytest.approx(1 - 100 / 1.2 / 150)
    assert judge.tail(f, {"vie": True}, 150.0, lambda x: "买入", "买入")[0]["breakeven"] is None  # it never falls a step
    f["other_listings"] = [{"market": "hk", "code": "09988"}]
    assert judge.tail(f, {"vie": False}, 150.0, rate, "买入") == [
        {"risk": "delisting", "value": None, "line": "09988", "breakeven": None}]  # ADSs convert into the HK line
    f["market"] = "cn"
    assert judge.tail(f, {"vie": True}, 150.0, rate, "买入") == []  # listed at home


def test_china_based_members_and_the_stocks_group(monkeypatch):
    import pandas as pd
    # a CNY reporter, a USD reporter Damodaran lists in China (SMIC), Link (HKD, Hong Kong) and a red chip Damodaran
    # lists in Hong Kong that reports in CNY (CNOOC): China-based, all but Link
    snap = pd.DataFrame({"code": ["a", "b", "c", "d"], "report_currency": ["CNY", "USD", "HKD", "CNY"]})
    co = pd.DataFrame({"market": "hk", "code": ["b", "c", "d"], "country": ["China", "Hong Kong", "Hong Kong"]})
    monkeypatch.setattr(market.damodaran, "load", lambda name: co)
    assert market.china(snap, "hk").tolist() == [True, True, False, True]
    monkeypatch.setattr(value.damodaran, "country", lambda name: {"crp": 0.01} if name in ("China", "Hong Kong") else {})
    stock = lambda kind, market_, ccy, country: {"kind": kind, "market": market_, "damodaran": {"country": country},
                                                 "valuation": {"report_currency": ccy}}
    assert value.group_of(stock("reit", "hk", "HKD", "Hong Kong")) == (False, False)  # Link: HK's non-mainland others
    assert value.group_of(stock("insurer", "hk", "CNY", "China")) == (True, True)  # Ping An H
    assert value.group_of(stock("general", "us", "CNY", "China")) == (False, True)  # Alibaba's US line: priced in HK
    assert value.group_of(stock("bank", "cn", "CNY", "China")) == (True, None)  # no home split outside Hong Kong


def test_dividend_model_pays_what_free_cash_flow_covers():
    # 5 years of free cash flow 25 against dividends of 50: half covered, so the model's dividend is half the consensus's
    f = {"kind": "general", "market": "cn", "valuation": {"price": 10.0, "ttm": {"ni": 100.0, "revenue": 1000.0},
         "own_history": {}, "book_common": 500.0, "dps_12m": 0.5, "dps_rate": 0.5},
         "history": [{"dps": 0.5, "shares": 100.0, "ni": 100.0, "fcf": 25.0, "div_paid": -50.0}] * 5,
         "checks": {"income": {}}}
    k = {"shares": 100.0, "fx": 1.0, "cost_equity": 0.08, "wacc": 0.08, "stable_cost": 0.08, "g": 0.02}
    cons = {"eps": [1.0, 1.05], "ntm_eps": 1.0, "range": None}
    x = rating.methods(f, k, "income", cons, date(2026, 11, 14), only={"ddm"})["ddm"]
    assert x["fcf_cover"] == pytest.approx(0.5) and x["dividend"] == pytest.approx(0.25) and x["dividend_consensus"] == 0.5
    assert x["value"] == pytest.approx(dcf.ddm(dcf.grown(0.25, [0.05] + [0.02] * 8), 0.08, 0.02))
    for h in f["history"]:
        h["fcf"] = -10.0  # paid out of debt for 5 years: nothing covered
    assert rating.methods(f, k, "income", cons, date(2026, 11, 14), only={"ddm"})["ddm"]["dividend"] == 0.0


def test_vie_needs_a_section_of_its_own():
    assert texts.vie("The Structure Contracts allow us ... " * 10) and texts.vie("variable interest entities; " * 10)
    assert not texts.vie("contractual arrangements with a connected person. " * 9)


def fcfe(book0: float, roe: list[float], growth: list[float], cost: float, g_term: float, ronic: list[float]) -> dict:
    """The reference the excess-return model is checked against, fcff's rules in equity terms: each year's profit is its ROE on the
    opening book, the book grows at `growth` (the reinvestment growth needs, as revenue over sales to capital in fcff) and
    the rest is paid out; then the stable period as in fcff: the year-10 ROE on the book in place, new capital earning
    `ronic`, then its cost (terminal). With ROE equal to the cost every year the value is the book."""
    book, factor, pv = book0, 1.0, 0.0
    for r, g in zip(roe, growth):
        factor /= 1 + cost
        pv += (r - g) * book * factor
        book *= 1 + g
    tv = dcf.terminal(roe[-1] * book, g_term, cost, ronic)
    return {"value": pv + tv * factor, "pv_flows": pv, "pv_terminal": tv * factor}


def test_fcfe_is_the_book_at_the_cost_of_equity():
    # ROE equal to the cost every year and no excess after: the book, whatever the growth
    assert fcfe(100.0, [0.08] * 10, [0.05] * 5 + [0.04] * 5, 0.08, 0.03, [])["value"] == pytest.approx(100.0)
    # a constant 12% ROE paid out in full (no growth): a perpetuity of 12 at 8%
    assert fcfe(100.0, [0.12] * 10, [0.0] * 10, 0.08, 0.0, [])["value"] == pytest.approx(150.0)


def test_excess_return_on_the_average_roe():
    # a broker at book (100 a share) with a 10-year ROE of 8% and a cost of equity of 8%: no excess, the book
    f = {"kind": "broker", "market": "cn", "valuation": {"price": 100.0, "ttm": {"ni": 800.0, "revenue": 4000.0},
         "own_history": {"pe": {}, "pb": {}}, "book_common": 10000.0, "dps_12m": 0.0, "dps_rate": 0.0},
         "history": [{"roe": 0.08, "dps": 2.4, "shares": 100.0, "ni": 800.0}] * 10, "checks": {"income": {}}}
    k = {"shares": 100.0, "fx": 1.0, "cost_equity": 0.08, "wacc": 0.08, "stable_cost": 0.08, "stable_wacc": 0.08, "g": 0.02, "excess_keep": 0.9,
         "debt_to_equity": 0.0, "cost_debt": None, "tax_marginal": 0.25}
    cons = {"eps": [], "ntm_eps": None, "range": None}
    x = rating.methods(f, k, "broker", cons, date(2026, 11, 14), only={"pb_roe"})["pb_roe"]
    assert x["value"] == pytest.approx(100.0) and x["roe_avg"] == pytest.approx(0.08)
    assert rating.implied(f, k, "broker", cons, date(2026, 11, 14), "pb_roe") == pytest.approx(0.08, abs=1e-4)
    cheap = f | {"valuation": f["valuation"] | {"price": 0.1}}  # below the value at any return the search covers: its top
    assert rating.implied(cheap, k, "broker", cons, date(2026, 11, 14), "pb_roe") == rating.RETURNS[1]
    for h in f["history"]:
        h["roe"] = 0.14  # 14% against 8%: the book in place earns 14% for ever (1.75 times book) and the retained profit more
    y = rating.methods(f, k, "broker", cons, date(2026, 11, 14), only={"pb_roe"})["pb_roe"]
    assert y["value"] > 100.0 * 0.14 / 0.08 and y["roe"] == [0.14] * 10


def test_the_excess_return_model_is_the_cash_flows_to_equity():
    # stage 20: the forms and the market's aggregate on one rule. The same ROE path, book growth (its retention) and
    # return on new capital give one value, so a bank priced like its group comes out at its price
    roes, payout, coe, ronic = [0.10, 0.095, 0.09] + [0.088] * 7, 0.3, 0.13, [0.12, 0.11]
    er = dcf.excess_return(100, roes, [r * (1 - payout) for r in roes], [coe] * 10, ronic, coe, 0.03)["value"]
    eq = fcfe(100, roes, [r * (1 - payout) for r in roes], coe, 0.03, ronic)["value"]
    assert er == pytest.approx(eq)
    assert er < 100 * 0.10 / coe + 1  # below the cost for ever: under book, not lifted to it by year 10


def test_rates_at_another_equity_return():
    k = {"cost_equity": 0.08, "wacc": 0.07, "stable_cost": 0.08, "debt_weight": 0.5 / 1.5, "cost_debt": 0.05, "tax_marginal": 0.2}
    got = rating.at_cost(k, 0.10)
    assert got["cost_equity"] == got["stable_cost"] == 0.10 and got["wacc"] == pytest.approx((0.10 + 0.5 * 0.04) / 1.5)
    assert got["stable_wacc"] == got["wacc"]  # the DCF's cost doesn't step: a beta of 1 from year 1


def even_fade(above: float, below: float) -> dict:
    """fade.margin_fade's shape with one share kept a year, whatever the gap's size and duration."""
    side = lambda r: {"years": 1, "rate": r, "sizes": [0.045, 0.09, 0.18], "groups": [[[r]] * 3] * 3}
    return {"above": side(above), "below": side(below)}


ECONOMY = {"ahead": 0.05, "now": 2026, "level": {y: 1.05 ** (y - 2000) for y in range(2000, 2032)}}
GROWTH_KEPT = {"above": [[0.5, 0.2, 0.0]] * 4 + [[0.6, 0.4, 0.2]], "below": [[0.4, 0.1, 0.0]] * 5}


@pytest.fixture(autouse=True)
def economy(monkeypatch):
    """An economy growing 5% a year, and a growth gap that keeps these shares of itself (growth.persistence)."""
    monkeypatch.setattr(value.growth_model, "economy", lambda area: ECONOMY)
    monkeypatch.setattr(value.growth_model, "persistence", lambda area: GROWTH_KEPT)


KEEP = {"margin_keep": {"above": 0.9, "below": 0.6}, "margin_fade": even_fade(0.9, 0.6)}


def test_forecast_paths_follow_the_consensus_then_fade():
    # consensus revenue and EPS +10% a year for two years: the margin holds; growth is then the economy's 5%, in equal
    # steps to g by year 10, and half of the gap over it in the first year (GROWTH_KEPT); the margin's 5-point gap below the own 8-year median (20%) keeps 60% a year (the measured share below)
    f = {"valuation": {"ttm": {"revenue": 100.0, "ni": 10.0, "pretax": 15.0}}, "summary": {}, "market": "cn",
         "history": [{"ebit_margin": 0.2}] * 8}
    k = {"ebit": 15.0, "shares": 10.0, "ind_margin": 0.1, "tax_effective": 1 / 3} | KEEP
    p = value.paths(f, k, "ordinary", {"eps": [1.1, 1.21], "revenue": [110.0, 121.0], "eps0": 1.0}, 0.02)
    assert p["growth"][:2] == pytest.approx([0.1, 0.1]) and p["growth"][9] == pytest.approx(0.02)  # without a group: to g
    assert p["growth"][2] == pytest.approx((1.05 - 0.03 / 8) * (1.1 / 1.05) ** 0.5 - 1) and p["margin"][:2] == pytest.approx([0.15, 0.15])
    assert p["margin"][2:] == pytest.approx([0.2 - 0.05 * 0.6 ** min(t, 5) for t in range(1, 9)])  # held from year 5
    rich = f | {"valuation": {"ttm": {"revenue": 100.0, "ni": 20.0, "pretax": 30.0}}}
    high = value.paths(rich, k | {"ebit": 30.0}, "ordinary", {"eps": [2.2], "revenue": [110.0], "eps0": 2.0}, 0.02)
    assert high["margin"][9] == pytest.approx(0.2 + 0.1 * 0.9 ** 5)  # 10 points above it keep 90% a year, held from year 5
    young = value.paths(f, k | {"ebit": -15.0}, "ordinary", {"eps": [], "revenue": []}, 0.02)  # a trailing loss, whatever its name
    assert young["target_margin"] == 0.1 and young["margin"][4:] == pytest.approx([0.1] * 6)  # industry's, by year 5


def test_consensus_margins_on_the_consensus_basis():
    # adjusted consensus EPS 1.375 against 1.25 adjusted trailing (reported 1.0): the trailing basis gap, 2.5 of profit,
    # is held at its amount, so the consensus's 13.75 is 11.25 reported, 16.875 pretax at the trailing third's tax:
    # a 15.3% margin (on the adjusted figure as reported it would be 20.6%); a second window past the revenue consensus
    # ends the consensus years (NVIDIA's 79%), its profit forecast unused
    f = {"valuation": {"ttm": {"revenue": 100.0, "ni": 10.0, "pretax": 15.0}}, "summary": {}, "market": "cn",
         "history": [{"ebit_margin": 0.15}] * 8}
    k = {"ebit": 15.0, "shares": 10.0, "ind_margin": 0.1, "tax_effective": 1 / 3} | KEEP
    cons = {"eps": [1.375, 2.5], "revenue": [110.0, None], "eps0": 1.25, "basis_gap": 2.5}
    p = value.paths(f, k, "ordinary", cons, 0.02, {"central": [0.05] * 10})
    assert p["consensus_years"] == 1 and p["margin"][0] == pytest.approx(16.875 / 110)
    assert p["growth"][1] == pytest.approx((1.05 - 0.03 / 9) * (1.1 / 1.05) ** 0.5 - 1)  # not the comparable companies' mean
    assert p["eps_check"] == [pytest.approx(0.15)]  # the EPS-growth figure, kept as a check


def test_trailing_eps_on_the_consensus_basis(monkeypatch):
    from datetime import date
    monkeypatch.setattr(forecasts.yahoo, "load_fx", lambda: {"USD": 0.14, "TWD": 4.5})  # units per CNY
    q = [{"quarter": m, "eps": e} for m, e in (("2025-12", 7.54), ("2026-03", 8.55), ("2026-06", 8.38), ("2026-09", 7.48))]
    f = {"consensus": {"source": "Nasdaq", "currency": "USD", "actuals": q}, "latest": {"period": "2026-09-30"},
         "valuation": {"ttm": {"ni": 26.3e9}}}
    k = {"shares": 0.897e9, "currency": "USD"}
    assert forecasts.trailing_eps(f, k) == (pytest.approx(31.95), "Nasdaq's last four quarters")  # Lilly's, not GAAP's 29.3
    late = f | {"latest": {"period": "2026-06-30"}}  # quarters that end after the trailing figures: the reported basis
    assert forecasts.trailing_eps(late, k)[0] is None  # GAAP's isn't set against an adjusted consensus
    tsm = f | {"consensus": f["consensus"] | {"actuals": [r | {"eps": r["eps"] / 2} for r in q]}}  # USD per ADR
    assert forecasts.trailing_eps(tsm, k | {"currency": "TWD"})[0] == pytest.approx(31.95 / 2 * 4.5 / 0.14)
    cn = {"consensus": {"source": "Eastmoney 研报一致预期"}, "latest": {"period": "2026-09-30"}, "valuation": {"ttm": {"ni": 10.0}}}
    assert forecasts.trailing_eps(cn, {"shares": 4.0})[0] == 2.5
    assert forecasts.month_end("2026-02") == date(2026, 2, 28)


def test_growth_beyond_the_consensus_fades_and_the_limits_cap_it():
    # one revenue consensus year (+20%), profit +30% then +25%: from year 2 revenue grows as the economy (5%, to g by year
    # 10) and what is left of the 20%'s gap over it (stage 51), not with profit and not the comparable companies' mean;
    # their limits still cap it; the margin as before
    f = {"valuation": {"ttm": {"revenue": 100.0, "ni": 10.0, "pretax": 15.0}}, "summary": {}, "market": "cn", "history": [{"ebit_margin": 0.2}] * 8,
         "latest": {"revenue": 100.0, "revenue_prior": 90.0}}
    k = {"ebit": 15.0, "shares": 10.0, "ind_margin": 0.1, "tax_effective": 1 / 3} | KEEP
    c = {"central": [0.09, 0.08, 0.07, 0.06, 0.05, 0.05, 0.04, 0.04, 0.03, 0.03]}
    cons = {"eps": [1.3, 1.625], "revenue": [120.0, None], "eps0": 1.0}
    p = value.paths(f, k, "ordinary", cons, 0.02, c)
    after = lambda g, n: [(1.05 - 0.03 * t / n) * ((1 + g) / 1.05) ** ([0.5, 0.2] + [0.0] * 8)[t - 1] - 1 for t in range(1, n + 1)]
    assert p["growth"] == pytest.approx([0.2] + after(0.2, 9))
    m1 = 15 * 1.3 / 120  # operating income grows with profit in the consensus year, then its gap below the median shrinks
    assert p["margin"][:2] == pytest.approx([m1, 0.2 + (m1 - 0.2) * 0.6])
    held = value.paths(f, k, "ordinary", cons, 0.02, c | {"most": [1.1] * 10})  # at most 1.1 times year 1's revenue
    assert held["growth"][:3] == pytest.approx([0.2, 0.1, 0.0])
    none = value.paths(f, k, "ordinary", {"eps": [], "revenue": []}, 0.02, c)  # no consensus: from the latest trend (+11.1%)
    assert none["growth"] == pytest.approx(after(1 / 9, 10)) and none["margin"][0] == pytest.approx(0.15)


def test_growth_that_has_lasted_longer_fades_more_slowly():
    # reported +12% a year since 2022, forecast +30% and +20%: five years over the economy's 5%, the longest spell's
    # shares; the same forecasts after a flat year are two years old. A year within 3 points of the economy ends a spell
    cons = {"from": "2026-01-01", "revenue_years": {"2026": 130.0, "2027": 156.0}, "fiscal": {"first": 2026, "month": 12, "shape": None}}
    rows = lambda before: [{"period": f"{y}-12-31", "revenue": r} for y, r in zip(range(2021, 2026), before)]
    grew = {"market": "cn", "history": rows([100 / 1.12 ** t for t in (4, 3, 2, 1, 0)])}
    new = {"market": "cn", "history": rows([80, 85, 92, 100, 100])}
    (long, a), (short, b) = (value.growth_path(f, cons, 100.0, 0.03, None) for f in (grew, new))
    assert (a["spell"], b["spell"]) == (5, 2) and long[:2] == pytest.approx([0.3, 0.2]) and short[:2] == pytest.approx([0.3, 0.2])
    base = [1.05 - 0.02 * t / 8 for t in range(1, 9)]
    assert long[2:5] == pytest.approx([x * (1.2 / 1.05) ** s - 1 for x, s in zip(base, (0.6, 0.4, 0.2))])
    assert short[2:5] == pytest.approx([x * (1.2 / 1.05) ** s - 1 for x, s in zip(base, (0.5, 0.2, 0.0))])
    assert value.growth_model.spell("CHN", {2024: 100.0, 2025: 107.0, 2026: 120.0}, 2026) == 1


def test_years_with_only_an_eps_forecast_put_revenue_on_the_fade_no_faster_than_the_profit():
    # two revenue years (+20% in the second), then Nasdaq's EPS: the fade's equal steps from 20% to 4% by year 10 give
    # 18% and 16%; the profit grows 60% (the fade's 18% stands: a widening margin) then 10% (revenue too); a year with
    # fewer than MIN_ANALYSTS estimates ends them (backtest/forecast.py `split`)
    c = {"source": "Nasdaq", "estimates": {"2028": 5, "2029": 4, "2030": 2}}
    eps = {"2026": 1.0, "2027": 1.5, "2028": 2.4, "2029": 2.64, "2030": 3.0}
    rev, src = {"2026": 100.0, "2027": 120.0}, {"2026": "Yahoo", "2027": "Yahoo"}
    forecasts.profit_years(c, eps, rev, src, 0.2, 2026, 0.04)
    assert rev["2028"] == pytest.approx(120 * 1.18) and rev["2029"] == pytest.approx(120 * 1.18 * 1.10) and "2030" not in rev
    assert src["2029"] == "Nasdaq EPS (4 estimates); revenue on the fade, no faster than the profit"
    unset = dict(rev={"2026": 100.0, "2027": 120.0}, src={})
    forecasts.profit_years(c, eps, unset["rev"], unset["src"], 0.2, 2026, None)  # no stable rate (relative.py's k): none
    assert set(unset["rev"]) == {"2026", "2027"}


def test_a_path_already_past_a_limit_grows_with_its_line_and_isnt_cut_back():
    line = [0.9 * 1.05 ** t for t in range(4)]  # the analysts' windows end above the line, which grows 5% a year
    assert value.capped([0.3] * 10, 6, line)[6:] == pytest.approx([0.05] * 4)
    assert value.capped([0.5] * 10, 7, [1.1, 1.2, 1.3])[7:] == pytest.approx([0.1, 1.2 / 1.1 - 1, 1.3 / 1.2 - 1])  # below: held to it


def test_net_investment_falls_after_a_slowdown_as_companies_records_did():
    # net investment over revenue 30%, 25%, 10%, 8%, 20% (2021-2025): a typical year's 20% is where the record starts (one
    # deal among the five doesn't set it, stage 51), and it falls as records did (stage 53), not for ever the same
    revenue = [100, 120, 140, 150, 170, 175, 200]
    equity = [100, 110, 152, 189.5, 206.5, 220.5, 260.5]
    f = {"valuation": {"balance": {}}, "history": [{"period": f"{2019 + i}-12-31", "revenue": r, "equity": e}
                                                   for i, (r, e) in enumerate(zip(revenue, equity))]}
    x = value.released(f)
    assert x["shares"] == pytest.approx([0.30, 0.25, 0.10, 0.08, 0.20]) and x["years"] == [2021, 2022, 2023, 2024, 2025]
    assert x["start"] == pytest.approx(0.20) and x["record"] == pytest.approx([0.2 * s for s in value.RELEASED])
    assert len(value.RELEASED) == dcf.YEARS and list(value.RELEASED) == sorted(value.RELEASED, reverse=True)
    assert value.released(f | {"history": f["history"][:5]}) is None  # under 5 years of changes: the rule alone
    shrunk = value.released(f | {"history": [h | {"equity": -h["equity"]} for h in f["history"]]})
    assert shrunk["start"] < 0 and not any(shrunk["record"])  # shrinking capital isn't cash every year to come
    r = dcf.fcff(100.0, [0.3] * 10, [0.2] * 10, [0.25] * 10, [1.0] * 10, [0.1] * 10, 0.0, 0.1, [], 0.25, record=x["record"])
    assert r["reinvestment"] == pytest.approx([(a + s * v) / 2 for a, s, v in zip(r["rule"], x["record"], r["revenue"])])
    none = dcf.fcff(100.0, [0.0] * 10, [0.2] * 10, [0.25] * 10, [1.0] * 10, [0.1] * 10, 0.0, 0.1, [], 0.25)
    assert none["reinvestment"] == pytest.approx([0] * 10)

def test_established_margins_stay():
    # profitable over its record: its own margin, not mature peers', however fast it grows and with a past loss year; a
    # trailing loss counts in proportion to its size (fade.MIN_GAP: 1% is a third of one)
    f = {"valuation": {"ttm": {"revenue": 100.0, "ni": 10.0}}, "summary": {}, "market": "cn", "history": [{"ebit_margin": 0.06}] * 8}
    k = {"ebit": 6.0, "shares": 10.0, "ind_margin": 0.1, "mature_margin": 0.085} | KEEP
    none = {"eps": [], "revenue": []}
    assert value.paths(f, k, "fast_grower", none, 0.02)["target_margin"] == 0.06
    loss = f | {"history": [{"ebit_margin": -0.30}] + [{"ebit_margin": 0.06}] * 7}
    assert value.paths(loss, k, "fast_grower", none, 0.02)["target_margin"] == 0.06
    assert value.paths(loss, k | {"ebit": -3.0}, "loss_making", none, 0.02)["target_margin"] == 0.085  # 3 points now: its peers'
    p = value.paths(loss, k | {"ebit": -1.0}, "loss_making", none, 0.02)
    assert p["target_margin"] == pytest.approx(0.06 + (0.085 - 0.06) / 3) and p["margin_source"] == value.BLEND


def test_growth_shares_from_the_history(monkeypatch):
    # 40 companies whose growth never changes (0-19.5% a year): all of the past excess carries on, each year
    import pandas as pd
    rev = pd.DataFrame({str(y): [100.0 * (1 + 0.005 * i) ** (y - 2010) for i in range(40)] for y in range(2010, 2023)},
                       index=[f"c{i}" for i in range(40)])
    monkeypatch.setattr(fade, "revenue_table", lambda market: rev)
    assert fade.growth_shares.__wrapped__("cn", 1) == pytest.approx([1.0] * 5, abs=0.02)
    assert fade.pav([0.30, 0.06, 0.10, 0.20, 0.15]) == pytest.approx([0.30, 0.1275, 0.1275, 0.1275, 0.1275])


def test_margin_gap_kept_net_of_the_market_drift():
    # 20 companies at 10% for 5 years; then 5 jump to 20% and are at 13% 3 years on, while the other 15 (the market's
    # median) fall to 8%: net of that 2-point drift the 5 keep (13% - 10% + 2%) / 10% = 50% of their gap
    import pandas as pd
    years = [str(y) for y in range(2010, 2019)]
    rows = {f"c{i}": [0.10] * 5 + ([0.20, 0.18, 0.16, 0.13] if i < 5 else [0.10, 0.09, 0.085, 0.08]) for i in range(20)}
    m = pd.DataFrame(rows, index=years).T
    r = fade.margin_kept(m, 5, False, 3, "above")
    assert r["n"] == 5 and r["median"] == pytest.approx(0.5)
    assert fade.margin_kept(m, 5, False, 3, "above", net=False)["median"] == pytest.approx(0.3)


def test_a_cyclical_normalized_on_its_capital(monkeypatch):
    # 10 years: the return on operating capital (equity + debt - cash - stakes) alternates 10% and 30% (average 20%) at
    # margins of 10% and 30% (average 20%); today's capital 500 (equity 400 + debt 200 - cash 50 - stakes 50): normal
    # operating profit 20% x 500 = 100 on a normal revenue of 100 / 20% = 500, whatever the trailing revenue (1000 at a
    # price peak); new capital earns the normal 20% (sales to capital 1)
    h = [{"ebit_margin": m, "revenue": 100.0, "equity": 80.0, "debt": 30.0, "cash": 10.0, "nonop": 0.0,  # capital 100
          "period": f"{2016 + i}-12-31"} for i, m in enumerate((0.1, 0.3) * 5)]
    f = {"history": h, "valuation": {"book_common": 400.0, "ttm": {"revenue": 1000.0, "ni": 300.0, "pretax": 300.0},
         "balance": {"period": "2025-12-31"}}, "summary": {}, "latest": {"period": "2025-12-31"}, "market": "hk"}
    monkeypatch.setattr(value.growth_model, "economy", lambda area: ECONOMY)
    k = {"debt": 200.0, "cash": 50.0, "nonop": 50.0, "minority": 0.0, "ebit": 300.0, "shares": 100.0, "ind_margin": 0.1,
         } | KEEP
    nm = value.normal(f, k)
    assert nm["roc"] == pytest.approx(0.2) and nm["capital"] == 500 and nm["ebit"] == pytest.approx(100)
    assert nm["margin"] == pytest.approx(0.2) and nm["revenue"] == pytest.approx(500)
    # the consensus years are earned as forecast (+20% then +10% on 1000 at 30% and 35%), and the normal year grows as
    # its economy (5%: value.ahead), fading to g by year 10 (stage 47): none of the cycle's growth is carried on
    cons = {"eps": [1.2 * 3, 1.32 * 3.5], "revenue": [1200.0, 1320.0], "eps0": 3.0}
    assert value.handover(f, k, "cyclical", cons) == (pytest.approx(500), None, 0)
    p = value.paths(f, k, "cyclical", cons, 0.02, {"central": [0.05] * 7})
    assert p["earned"] == [pytest.approx((1200, 360)), pytest.approx((1320, 1320 * 0.35))]
    assert p["revenue0"] == pytest.approx(500) and p["sales_to_capital"] == pytest.approx(1.0)
    assert p["growth"] == pytest.approx([0.05 - 0.003 * t for t in range(1, 11)])  # the group doesn't set it
    assert p["margin"] == pytest.approx([0.2] * 10)
    # a US filer's equity from a later 10-Q, its cash and debt from the 10-K: the 10-K's equity too (one balance sheet)
    later = f | {"latest": {"period": "2026-06-30"}, "history": h[:-1] + [h[-1] | {"equity": 300.0}]}
    assert value.normal(later, k)["capital"] == 400
    low = f | {"history": h[:4]}  # under 5 years of returns: the margin variant on the trailing revenue
    assert value.normal(low, k)["revenue"] == 1000.0 and value.normal(low, k)["roc"] is None


def test_a_cyclical_averaging_a_loss_takes_the_margin_rule_of_the_others(monkeypatch):
    # stage 51: no normal year of its own, so its 8-year median after one write-down year, or its profitable peers'
    # margin where the median is a loss too (a young firm's record), never the average loss for ever
    monkeypatch.setattr(value.growth_model, "economy", lambda area: ECONOMY)
    def path(margins):
        h = [{"ebit_margin": m, "revenue": 100.0, "equity": 80.0, "period": f"{2016 + i}-12-31"} for i, m in enumerate(margins)]
        f = {"history": h, "valuation": {"book_common": 80.0, "ttm": {"revenue": 100.0, "ni": 8.0, "pretax": 10.0},
             "balance": {"period": "2025-12-31"}}, "summary": {}, "latest": {"period": "2025-12-31"}, "market": "us"}
        k = {"debt": 0.0, "cash": 0.0, "nonop": 0.0, "ebit": 10.0, "shares": 10.0, "ind_margin": 0.12} | KEEP
        assert value.normal(f, k) is None
        return value.paths(f, k, "cyclical", {"eps": [], "revenue": []}, 0.02)
    once = path([0.1, 0.1, -1.5] + [0.1] * 7)
    assert once["target_margin"] == pytest.approx(0.1) and once["margin"][-1] == pytest.approx(0.1) and once["young"] == 0
    young = path([-0.5, -0.4, -0.6, -0.4, -0.2, -0.1, -0.05, -0.02, 0.05, 0.1])
    assert young["young"] == 1 and young["target_margin"] == pytest.approx(0.12)


def test_earned_years_add_their_income_above_normal():
    # a normal path at 10% margin on 100, flat; the first year earns 50 instead of 10 and the next four move back to it in
    # equal steps (stage 53): 40, 30, 20 and 10 above normal, after tax (25%) and discounted at 10%, the reinvestment
    # unchanged, the revenue shown as forecast
    args = (100.0, [0.0] * 10, [0.1] * 10, [0.25] * 10, [1.0] * 10, [0.1] * 10, 0.0, 0.1, [], 0.25)
    plain, peak = dcf.fcff(*args), dcf.fcff(*args, earned=[(300.0, 50.0)])
    assert peak["operating"] - plain["operating"] == pytest.approx(0.75 * sum(x / 1.1 ** (i + 1) for i, x in enumerate((40, 30, 20, 10))))
    assert peak["revenue"][0] == 300 and peak["reinvestment"] == plain["reinvestment"] and peak["ebit"][:6] == pytest.approx([50, 40, 30, 20, 10, 10])


def test_moat_off_and_on_in_the_scenarios():
    # a track of 0.6 and an edge of 10 points over a 7% cost: off, the excess ends with the explicit years; on, the
    # odds come true (a track of 1), fading at the same measured rate
    m = value.moat(pd_series([0.17] * 6 + [0.05] * 4), 0.07, 0.07, 0.9)
    assert m["track"] == pytest.approx(0.6) and m["edge"] == pytest.approx(0.10)
    off, on = value.moat_case(m, "off"), value.moat_case(m, "on")
    assert off["ronic"] == [] and off["start"] == 0.07 and not off["moat"]
    assert on["ronic"][0] == pytest.approx(0.07 + 0.10 * 0.9 ** 11) and on["track"] == 1.0
    assert value.moat_case(m, None) is m


def pd_series(values):
    import pandas as pd
    return pd.Series(values)


def test_excess_earnings_of_a_cyclical_at_a_peak():
    # consensus 30 and 20 against a normal 10, at 10%: 20 + 10 / 1.1 from now, a year less from the target date
    assert rating.excess([30.0, 20.0], 10.0, 0.10, 0) == pytest.approx(20 + 10 / 1.1)
    assert rating.excess([30.0, 20.0], 10.0, 0.10, 1) == pytest.approx(20 / 1.1 + 10 / 1.21)
    assert rating.excess([5.0], 10.0, 0.10, 0) == pytest.approx(-5)  # a trough subtracts


def test_excess_return_kept_net_of_the_market_drift():
    # 5 companies at 20% against a 5% hurdle for 5 years (an excess of 15 points), at 12.5% 5 years on; 15 at 6% (too
    # close to the hurdle to count) that, as the market's median, drift down 1 point: (12.5% - 5% + 1%) / 15% kept
    import pandas as pd
    years = [str(y) for y in range(2010, 2020)]
    t = pd.DataFrame({f"c{i}": [0.20] * 5 + [0.15] * 4 + [0.125] if i < 5 else [0.06] * 9 + [0.05] for i in range(20)},
                     index=years).T
    kept, n = fade.excess_kept(t, 0.05, 5)
    assert n == 5 and kept == pytest.approx((0.125 - 0.05 + 0.01) / 0.15)


def test_a_growth_firm_in_a_cyclical_industry_is_typed_by_its_growth():
    # margins 30% with a halved year (10%) in Damodaran's Semiconductor industry: NVIDIA's shape (revenue 7 -> 216 over
    # 10 years, its 5-year averages 52% a year apart) is a fast grower; Micron's (flat, then a 4x price spike in the
    # last year: 15% a year across the cycle) stays cyclical, as does a Materials producer growing as fast as NVIDIA
    margins = [0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.1, 0.3, 0.3, 0.3]
    def f(revenue, sector="Information Technology", industry="Semiconductor"):
        return {"kind": "general", "market": "us", "name": "X", "damodaran": {"sector": sector, "industry": industry},
                "valuation": {"ttm": {"revenue": revenue[-1]}}, "history": [{"ebit_margin": m, "revenue": r, "ni": r * m}
                for m, r in zip(margins[-len(revenue):], revenue)], "summary": {"rev_cagr_3y": (revenue[-1] / revenue[-4]) ** (1 / 3) - 1}}
    k = {"ebit": 30.0}
    nvda = [6.9, 9.7, 11.7, 10.9, 16.7, 26.9, 27.0, 60.9, 130.5, 215.9]
    # stage 20: the halved year must be a downturn (revenue growth under the market's median, 6.7%): Broadcom's shape,
    # -3% in its merger year (revenue +94%), is no cyclical; its 3-year growth types it
    avgo = [6.8, 13.2, 17.6, 20.8, 22.6, 23.9, 27.4, 33.2, 35.8, 51.6, 63.9]
    b = f(avgo) | {"history": [{"ebit_margin": m, "revenue": r, "ni": r * m} for m, r in zip([0.2, -0.03] + [0.3] * 9, avgo)]}
    assert not value.downturn(b, 0.067) and value.kind_of(b, k, 0.067)[0] == "fast_grower"
    assert value.downturn(f(nvda), 0.067) and not value.downturn(f(nvda), 0.0)  # NVIDIA flat FY2023 (+0.4%): a downturn, not a fall
    mu = [20.3, 30.4, 23.4, 21.4, 27.7, 30.8, 15.5, 25.1, 37.4, 133.2]
    assert value.cycle_growth(f(nvda)) == pytest.approx((92.24 / 11.18) ** 0.2 - 1, rel=1e-3)
    assert value.kind_of(f(nvda), k, None)[0] == "fast_grower"
    assert value.kind_of(f(mu), k, None)[0] == "cyclical" and value.cycle_growth(f(mu)) < value.FAST
    assert value.kind_of(f(nvda, "Materials", "Chemical (Basic)"), k, None)[0] == "cyclical"  # revenue is a price
    assert value.kind_of(f(nvda[-5:]), k, 0.067)[0] == "cyclical"  # under 6 years: the cycle can't be measured
    # 7 years: the first 3 against the last 3, 4 years apart
    assert value.cycle_growth(f(nvda[-7:])) == pytest.approx((sum(nvda[-3:]) / sum(nvda[-7:-4])) ** 0.25 - 1)


def test_page_one_says_when_the_price_ran_ahead_of_the_forecasts():
    # NVIDIA: -28% in 3 months while next year's consensus rose from 12.82 to 15.83 (+23%): 41% apart the price's way
    def f(ret, before, now):
        return {"price": {"ret_3m": ret}, "consensus": {"eps_yahoo": {"2027": 9.3, "2028": now},
                "yahoo_years": {"2027": {"eps_90d": 8.96}, "2028": {"eps_90d": before}}}}
    lag = judge.lag(f(-0.275, 12.82, 15.83))
    assert lag["year"] == "2028" and lag["gap"] == pytest.approx(0.725 / (15.83 / 12.82) - 1)
    assert judge.lag(f(-0.275, 12.82, 10.0)) is None  # the consensus followed the price down (22%): 7% apart
    assert judge.lag(f(-0.04, 5.23, 3.69)) is None  # forecasts cut 29%, the price held: not a price run ahead
    assert judge.lag(f(0.30, 10.0, 10.0))["gap"] == pytest.approx(0.30)  # a rise the forecasts didn't follow
    from stockreport.research import compare
    home = Path(__file__).parent / "data/research_report/600519"  # a stage 49 valuation, with the lag added
    f, v = (json.loads((home / n).read_text()) for n in ("facts.json", "valuation.json"))
    assert any("近 3 个月股价 -27.5%" in x and "偏高" in x for x in compare.basis(f, v | {"forecast_lag": lag}, "沪深 300"))


def test_an_a_and_h_issuer_takes_one_type_from_its_longer_history(monkeypatch, tmp_path):
    # 中国海油's shape: an oil producer (Energy) whose A line's 8 years miss the loss year its H line's 10 carry (2016,
    # margin -2% against a 38% median): both lines cyclical, typed as the H line is; a line no longer than its own keeps
    # its type, as does one of another kind
    margins = [-0.02, 0.21, 0.36, 0.36, 0.26, 0.40, 0.46, 0.41, 0.45, 0.43]
    def f(market, code, n, kind="general", others=()):
        return {"market": market, "code": code, "kind": kind, "name": "中国海油", "built": "2026-11-21 15:00",
                "damodaran": {"sector": "Energy", "industry": "Oil/Gas (Integrated)"}, "summary": {"rev_cagr_3y": 0.0},
                "valuation": {"ttm": {"revenue": 398.0, "pretax": 170.0, "interest": 0.0}, "report_currency": "CNY"},
                "history": [{"period": f"{2026 - n + i}-12-31", "ebit_margin": m, "revenue": 400.0, "ni": 100.0}
                            for i, m in enumerate(margins[-n:])],
                "other_listings": [{"market": m, "code": c} for m, c in others]}
    a, h = f("cn", "600938", 8, others=[("hk", "00883")]), f("hk", "00883", 10, others=[("cn", "600938")])
    sheets = {"cn/600938": a, "hk/00883": h}
    monkeypatch.setattr(rating, "folder", lambda m, c: tmp_path / m / c)
    for key in sheets:
        (tmp_path / key).mkdir(parents=True)
        (tmp_path / key / "facts.json").write_text("{}")
    monkeypatch.setattr(rating, "load", lambda p: sheets[f"{p.parent.parent.name}/{p.parent.name}"])
    monkeypatch.setattr(fade, "base_rates", lambda *a: {"recent_median": 0.05})
    monkeypatch.setattr(rating.yahoo, "load_fx", lambda: {"CNY": 7.1, "USD": 1.0})
    today = date(2026, 11, 21)
    assert rating.typed(a)[0] == "ordinary" and rating.typed(h)[0] == "cyclical"
    kind, why, by = rating.one_type(a, today)
    assert kind == "cyclical" and why.startswith("its HK line's longer history (10 years)") and by is h  # whose cycle it is
    assert rating.one_type(h, today) is None  # its own is the longer
    sheets["cn/600938"] = f("cn", "600938", 10)  # at equal length the A line's (stage 19's consensus and dividends)
    assert rating.one_type(h, today)[1].startswith("its CN line's type at equal history (10 years)")
    assert rating.one_type(sheets["cn/600938"] | {"other_listings": [{"market": "hk", "code": "00883"}]}, today) is None
    # a history's years: its latest unbroken run with revenue (a gap, or a year reading 0, ends it)
    gap = f("cn", "600938", 10, others=[("hk", "00883")])
    gap["history"][1]["period"] = "2011-12-31"
    sheets["cn/600938"] = gap
    assert rating.years(gap) == 8 and rating.one_type(h, today) is None
    gap["history"] = [x | {"period": f"{2016 + i}-12-31"} for i, x in enumerate(gap["history"])]
    gap["history"][-1]["revenue"] = 0.0
    assert rating.years(gap) == 0 and rating.one_type(gap, today)[0] == "cyclical"
    sheets["cn/600938"] = a
    sheets["hk/00883"] = h | {"kind": "insurer"}
    assert rating.one_type(a, today) is None


def test_a_floats_cash_and_investments_stay_in_its_capital():
    # an insurance carrier in an operating sector (facts: float_in_business): its claims' cash and investments earn
    # income its operating income carries, so they stay in its invested capital (UnitedHealth's 28bn and 54bn)
    x = {"equity": 100.0, "debt": 78.0, "cash": 28.0, "nonop": 54.0}
    f = lambda held: {"valuation": {"balance": {"float_in_business": held}}}
    assert value.capital(f(True), x) == 178.0 and value.capital(f(False), x) == 96.0


def test_a_turn_to_profit_is_kept_and_non_operating_income_held():
    # stage 23 (a): a trailing loss (EPS -2.0) with a consensus profit of 1.0 a share: the window's operating income
    # is that profit, untaxed as the trailing year was (no tax: its effective rate 0), less the trailing interest
    # income on cash held at its amount (EBIT -25 against pretax -18): 10 - 7 = 3 on revenue 150, not the trailing
    # -25% margin the old rule kept
    f = {"valuation": {"ttm": {"revenue": 100.0, "ni": -20.0, "pretax": -18.0}}, "summary": {}, "market": "cn",
         "history": [{"ebit_margin": -0.3}] * 3}
    k = {"ebit": -25.0, "shares": 10.0, "ind_margin": 0.12, "mature_margin": 0.18, "tax_effective": 0.0} | KEEP
    p = value.paths(f, k, "loss_making", {"eps": [1.0], "revenue": [150.0], "eps0": -2.0}, 0.02)
    assert p["margin"][0] == pytest.approx(3 / 150) and p["eps_check"] == [None]
    # a profitable company with 3 of non-operating income (investment gains): its profit doubling to 20 is 30 pretax
    # at its one-third tax, 27 of operating income with the gains held; EPS growth would have doubled EBIT to 24
    g = {"valuation": {"ttm": {"revenue": 100.0, "ni": 10.0, "pretax": 15.0}}, "summary": {}, "market": "cn", "history": [{"ebit_margin": 0.12}] * 8}
    q = value.paths(g, {"ebit": 12.0, "shares": 10.0, "ind_margin": 0.1, "tax_effective": 1 / 3} | KEEP, "ordinary",
                    {"eps": [2.0], "revenue": [100.0], "eps0": 1.0}, 0.02)
    assert q["margin"][0] == pytest.approx(0.27) and q["eps_check"] == [pytest.approx(0.24)]


def test_trailing_quarters_that_match_the_fact_sheet(monkeypatch):
    # NVIDIA 2026-11-22: Nasdaq's actuals had run a quarter past the fact sheet (its release); the four that end with
    # the fact sheet's period are its basis, not the reported EPS
    monkeypatch.setattr(value.yahoo, "load_fx", lambda: {"USD": 0.14})
    q = [{"quarter": m, "eps": e} for m, e in (("2025-10", 1.30), ("2026-01", 1.62), ("2026-04", 1.87), ("2026-07", 1.05),
                                                ("2026-10", 2.10))]
    f = {"consensus": {"source": "Nasdaq", "currency": "USD", "actuals": q}, "latest": {"period": "2026-07-26"},
         "valuation": {"ttm": {"ni": 120.0}}}
    eps, basis = forecasts.trailing_eps(f, {"shares": 24.0, "currency": "USD"})
    assert eps == pytest.approx(1.30 + 1.62 + 1.87 + 1.05) and basis == "Nasdaq's last four quarters"


def test_revenue_consensus_from_the_eps_brokers_and_stale_estimates_rejected(monkeypatch):
    # stage 23 (b): the EPS brokers' revenue (Eastmoney's F10 table, 摩尔线程's rows) is preferred to Yahoo's; an
    # estimate below the nine months already reported (3.29bn) is rejected and the other source's taken; a year only
    # Yahoo has comes from Yahoo
    monkeypatch.setattr(value.yahoo, "load_fx", lambda: {"CNY": 1.0})
    from stockreport.research import cn
    rows = [{"YEAR": 2025, "YEAR_MARK": "A", "TOTAL_OPERATE_INCOME": 1505525060.52},
            {"YEAR": 2026, "YEAR_MARK": "E", "TOTAL_OPERATE_INCOME": 3825692727.27},
            {"YEAR": 2027, "YEAR_MARK": "E", "TOTAL_OPERATE_INCOME": 6793751818.18},
            {"YEAR": 2028, "YEAR_MARK": "E", "TOTAL_OPERATE_INCOME": None}]
    em = cn.revenue_rows(rows, {"2026": -0.26, "2027": 1.48, "2028": 4.19})
    assert em == {"2026": pytest.approx(3825692727.27), "2027": pytest.approx(6793751818.18)}  # A years and blanks out
    f = {"consensus": {"currency": "CNY", "revenue": {"2026": 3.0e9, "2027": 6.8e9},
                       "yahoo_years": {"2026": {"revenue": 3.6e9}, "2028": {"revenue": 9.0e9}}, "revenue_currency": "CNY"},
         "progress": {"period": "2026-09-30", "months": 9, "revenue": 3.29e9}}
    rev, src, rejected = forecasts.revenue_years(f, {"currency": "CNY"}, 12)
    assert rev == {"2026": 3.6e9, "2027": 6.8e9, "2028": 9.0e9} and src == {"2026": "Yahoo", "2027": "Eastmoney", "2028": "Yahoo"}
    assert rejected == [{"year": "2026", "source": "Eastmoney", "revenue": 3.0e9, "reported": 3.29e9}]
    june = {"progress": {"period": "2026-03-31", "months": 9, "revenue": 5.0}}
    assert forecasts.progress_year(june, 6)[0] == "2026" and forecasts.progress_year({}, 6) is None  # a June year's
    pesos = {"consensus": {"currency": "USD", "yahoo_years": {"2026": {"revenue": 3.7e13}}, "revenue_currency": "ARS"}}
    assert forecasts.revenue_years(pesos, {"currency": "CNY"}, 12) == ({}, {}, [])  # no rate (YPF, stage 49d): no forecast


def test_yahoos_revenue_forecast_is_read_on_the_accounts_basis():
    # stage 51: analysts forecast Diageo's sales without excise (19.6bn for the accounts' 27.8bn): read as the accounts'
    # revenue, a fall of 31% in a year
    def read(reported, ago, first, second, year="2025"):
        f = {"history": [{"period": f"{year}-12-31", "revenue": reported}], "consensus": {
            "currency": "USD", "revenue_currency": "USD", "revenue_ago": {"year": "2025", "revenue": ago},
            "yahoo_years": {"2026": {"revenue": first}, "2027": {"revenue": second}}}}
        return forecasts.revenue_years(f, {"currency": "USD"}, 12)[0]
    assert read(27.76, 19.64, 19.11, 19.16) == {"2026": pytest.approx(27.01, abs=0.01), "2027": pytest.approx(27.08, abs=0.01)}
    assert read(12480.0, 802.0, 13280.0, 12986.0) == {"2026": 13280.0, "2027": 12986.0}  # Yahoo's own year-ago is wrong (Sony)
    assert read(37.4, 37.4, 20.2, 20.5) == {"2026": 20.2, "2027": 20.5}  # one basis: a business spun off is a fall
    assert read(27.76, 19.64, 19.11, 19.16, year="2024") == {"2026": 19.11, "2027": 19.16}  # last year not reported yet


def test_a_young_company_takes_its_industrys_sales_to_capital():
    # stage 23 (c): own capital built while revenue was small (5-year median 0.32) beside mature peers' margin: the
    # industry's 1.11, as its margin; an established company keeps its own
    h = [{"revenue": 32.0, "equity": 100.0, "debt": 0.0, "cash": 0.0, "nonop": 0.0}] * 5
    f = {"history": h, "valuation": {"balance": {}}}
    k = {"ind_sales_to_capital": 1.11}
    assert value.sales_to_capital(f, k, 1.0) == (1.11, "industry (its long-run margin is mature peers')")
    assert value.sales_to_capital(f, k) == (pytest.approx(0.32), "own 5-year median")
    # the year-10 return on capital: NOPAT 30 over today's 100 + the first nine years' reinvestment (9 x 10)
    f2 = {"valuation": {"book_common": 100.0, "balance": {"period": "2026-09-30"}}, "latest": {"period": "2026-09-30"},
          "history": []}
    k2 = {"debt": 20.0, "cash": 20.0, "nonop": 0.0, "ind_margin": 0.2, "ind_sales_to_capital": 1.0, "tax_stable": 0.25,
          "minority": 0.0}
    r = rating.year10_return(f2, k2, {"nopat": [0.0] * 9 + [38.0], "reinvestment": [10.0] * 10})
    assert r == {"roic10": pytest.approx(0.2), "roic_industry": pytest.approx(0.15)}


def test_results_released_after_the_figures_make_the_rating_provisional():
    # stage 23 (d): NVIDIA's figures end 2026-07-26 (filed 08-26); its 8-K results of 11-17 came after: 暂定.
    # Amazon's release (10-29) came the day before its 10-Q (10-30), the figures': not provisional
    nvda = {"latest": {"period": "2026-07-26", "notice": "2026-08-26"}, "consensus": {"next_earnings": ["2026-11-17"]}}
    filings = [{"date": "2026-11-17", "kind": "earnings", "title": "8-K: Results of operations; Item 9.01"},
               {"date": "2026-11-12", "kind": "other", "title": "8-K: Director or officer change"}]
    p = judge.release(nvda, filings, date(2026, 11, 23))
    assert p == {"date": "2026-11-17", "title": "8-K: Results of operations; Item 9.01", "period": "2026-07-26"}
    amzn = {"latest": {"period": "2026-09-30", "notice": "2026-10-30"}, "consensus": {"next_earnings": ["2026-10-29"]}}
    assert judge.release(amzn, [{"date": "2026-10-29", "kind": "earnings", "title": "8-K"}], date(2026, 11, 23)) is None
    # HK without the figures' filing date: a release after the next quarter's end counts (腾讯's Q3 in November after
    # June's figures), the interim's own (August) doesn't; a results meeting's notice isn't results; a date to come
    hk = {"latest": {"period": "2026-06-30", "notice": None}, "consensus": {"next_earnings": ["2026-11-18"]}}
    assert judge.release(hk, [{"date": "2026-08-12", "kind": "earnings", "title": "中期業績公佈"}], date(2026, 11, 23))["date"] == "2026-11-18"
    assert judge.release(hk, [], date(2026, 11, 17)) is None
    dec = {"latest": {"period": "2025-12-31", "notice": None}, "consensus": {}}  # the annual report document isn't a release
    assert judge.release(dec, [{"date": "2026-04-09", "kind": "earnings", "title": "2025 年報"}], date(2026, 5, 1)) is None
    cn = {"latest": {"period": "2026-09-30", "notice": "2026-10-29"}, "consensus": {}}
    assert judge.release(cn, [{"date": "2026-11-05", "kind": "earnings", "title": "关于召开2026年第三季度业绩说明会的公告"}],
                         date(2026, 11, 23)) is None
    from stockreport.research import compare
    assert compare.provisional(p).startswith("评级暂定：2026-11-17 发布了新的业绩")


def typing_sheet(ebit, revenue=100.0, name="X", market="hk", margins=None, industry="Semiconductor", sector="Information Technology",
                 growth=0.0):
    margins = margins or [0.3, 0.3, 0.3, 0.3, 0.3, 0.3, 0.1, 0.3, 0.3, 0.3]
    return ({"kind": "general", "market": market, "name": name, "damodaran": {"sector": sector, "industry": industry},
             "valuation": {"ttm": {"revenue": revenue}}, "summary": {"rev_cagr_3y": growth},
             "history": [{"ebit_margin": m, "revenue": 100.0, "ni": 1.0} for m in margins]}, {"ebit": ebit})


def test_a_cyclical_in_a_loss_is_cyclical_when_its_cycle_averages_a_profit():
    # a chip maker whose margin halved in a flat-revenue year and whose trailing year is a loss (Micron's FY2023 shape)
    f, k = typing_sheet(-5.0)
    assert value.kind_of(f, k, 0.067)[0] == "cyclical" and "trailing year is a loss" in value.kind_of(f, k, 0.067)[1]
    assert value.kind_of(*typing_sheet(-5.0, margins=[-0.2] * 10), 0.067)[0] == "loss_making"  # the average is a loss
    assert value.kind_of(*typing_sheet(-5.0, margins=[-0.2] * 8 + [0.1, -0.3]), 0.067)[0] == "loss_making"
    assert value.kind_of(*typing_sheet(-5.0, industry="Software (System & Application)", sector="Information Technology"), 0.067)[0] \
        == "loss_making"  # not a cyclical industry
    assert value.kind_of(*typing_sheet(-5.0, margins=[0.3] * 10), 0.067)[0] == "loss_making"  # no downturn in its record
    assert value.kind_of(*typing_sheet(-5.0, sector="Materials", industry="Chemical (Basic)"), 0.067)[0] == "cyclical"
    assert value.kind_of(*typing_sheet(-5.0, margins=[0.3] * 4), 0.067)[0] == "loss_making"  # under 5 years: unmeasured
    assert value.kind_of(*typing_sheet(10.0), 0.067)[0] == "cyclical"  # in profit: as before


def test_the_pre_profit_label_alone_does_not_make_a_company_pre_revenue(monkeypatch):
    from stockreport import review
    monkeypatch.setattr(review, "cached", lambda *a: None)
    b = typing_sheet(10.0, name="百奥赛图-B", industry="Drugs (Biotechnology)", sector="Health Care", margins=[0.1] * 10)
    assert value.labelled(b[0]) and value.kind_of(*b, 0.067)[0] == "ordinary"  # revenue 100, profit 10: its figures say
    assert rating.flags(b[0] | {"code": "02315"}) == (None, None, False)  # and no longer 不评级 for the name
    assert value.kind_of(*typing_sheet(-150.0, name="X-B"), 0.067)[0] == "pre_revenue"  # costs over twice the revenue
    assert value.kind_of(*typing_sheet(-5.0, name="X-B", revenue=0.0), 0.067)[0] == "pre_revenue"  # no revenue
    assert value.kind_of(*typing_sheet(-5.0, name="X-B", margins=[-0.5] * 10), 0.067)[0] == "loss_making"  # revenue, small loss
    assert not value.labelled({"market": "us", "name": "X-B", "kind": "general"}) and not value.labelled({"market": "hk", "name": "X"})
    assert not value.labelled({"market": "hk", "name": "X-B", "kind": "bank"})


def test_each_currency_takes_its_own_yield_the_us_one_where_none_is_kept(tmp_path, monkeypatch):
    import pandas as pd
    pd.DataFrame({"date": ["2026-10-01", "2026-11-19", "2026-11-17"], "market": ["dkk", "us", "cn"], "y10": [3.2, 5.0, 1.9]}
                 ).to_csv(tmp_path / "rates.csv", index=False)
    monkeypatch.setattr(value, "DATA", tmp_path)
    assert value.yield_of("DKK") == (0.032, "2026-10-01", None) and value.yield_of("CNY") == (0.019, "2026-11-17", None)
    rf, day, note = value.yield_of("TWD")
    assert (rf, day) == (0.05, "2026-11-19") and "TWD" in note and "美国" in note
    assert value.yield_of("USD")[2] is None


def test_the_equity_bridge_leaves_preferred_stock_and_perpetuals_to_their_holders():
    assert dcf.equity_value(100.0, 10.0, 20.0, 3.0, 2.0) == 111.0  # as before without them
    assert dcf.equity_value(100.0, 10.0, 20.0, 3.0, 2.0, pref=15.0) == 96.0
    assert dcf.equity_value(100.0, 10.0, 20.0, 3.0, 2.0, pref=15.0, outside=0.5) == 47.0  # half the group is others'


def test_the_bridge_and_the_capital_carry_the_preferred_stock(monkeypatch):
    f = {"valuation": {"balance": {"period": "2026-09-30"}, "book_common": 80.0, "ttm": {"revenue": 100.0}},
         "history": [], "latest": {"period": "2026-09-30"}}
    k = {"debt": 30.0, "cash": 20.0, "nonop": 0.0, "minority": 5.0, "outside": 0.1, "pref": 15.0, "shares": 10.0, "fx": 1.0,
         "tax_effective": 0.2, "tax_stable": 0.25, "wacc": 0.08, "stable_wacc": 0.08, "g": 0.03}
    assert value.capital_now(f, k) == 80.0 + 15.0 + 5.0 + 30.0 - 20.0  # common book + preferred + minorities + debt - cash
    monkeypatch.setattr(dcf, "fcff", lambda *a, **kw: {"operating": 500.0})
    path = {"growth": [0.0], "margin": [0.1], "revenue0": 100.0}
    per_share, _ = value.dcf_value(f, k, path, 1.0, [0.08])
    assert per_share == pytest.approx((500.0 - 30.0 - 15.0 + 20.0) * 0.9 / 10.0)  # operating - debt - pref + cash, a tenth others'


def test_the_other_owners_of_the_subsidiaries_take_their_part_of_the_value_and_the_profit():
    # stage 51: 兖矿能源's, KKR's and 天齐锂业's partners' part came off at book, whatever the group was worth, and their
    # part of the profit was read as a tax that faded away
    h = [{"ni": 60.0, "minority_profit": 40.0}] * 5
    f = {"valuation": {"book_common": 300.0, "balance": {"minority": 100.0}}, "history": h}
    assert value.minorities(f, 0.10) == pytest.approx((100 + 400) / (100 + 400 + 300 + 600))  # book + profit / 10%
    none = f | {"valuation": {"book_common": 300.0, "balance": {"minority": None}}}
    assert value.minorities(none, 0.10) == 0.0  # nobody else owns a part, whatever the profit lines say
    lossy = f | {"history": [{"ni": -50.0, "minority_profit": -10.0}] * 5}
    assert value.minorities(lossy, 0.10) == pytest.approx(0.25)  # losses: what each owns
    # the consensus's profit is the parent's: 60 of a group's 100 after tax, 125 before it at 20%
    k = {"shares": 10.0, "ebit": 130.0, "tax_effective": 0.2, "outside": 0.4}
    assert value.consensus_ebit({"valuation": {"ttm": {"pretax": 125.0}}}, k, {}, 6.0) == pytest.approx(125 + 5)


def test_the_tax_record_is_the_taxes_over_the_profit_of_ten_years():
    a = pd.DataFrame({"pretax": [100.0, 10.0, -50.0, 90.0, 100.0, 100.0], "tax": [70.0, 9.0, 5.0, 60.0, 70.0, 75.0],
                      "impairments": [None, None, None, 10.0, None, None]})
    assert sheet.tax_record(a) == pytest.approx(284 / 410)  # Equinor's shape: a loss year left out, the write-down back
    assert sheet.tax_record(a.tail(5)) is None  # four years with a profit
    assert sheet.tax_record(a.assign(tax=a["pretax"])) == sheet.HIGHEST_TAX


def test_a_red_flag_withholds_the_rating_and_keeps_the_value(monkeypatch):
    """NVIDIA's report of 2026-12-14, with a subpoena, said it had no intrinsic value (stage 53)."""
    found, ran = [], []
    monkeypatch.setattr(rating.review, "cached", lambda market, code: {"findings": found})
    f = {"market": "us", "code": "X", "damodaran": {"country": "United States"},
         "valuation": {"price": 10.0, "ttm": {"ni": 1.0, "revenue": 5.0}, "report_currency": "USD", "fx_quote_to_report": 1.0}}
    flag = lambda kind, quote: {"hard": True, "kind": kind, "words": "w", "quote": quote}
    subpoena = flag("investigation", "served with a grand jury subpoena by the Fraud Section")
    found[:] = [subpoena]
    assert rating.flags(f) == ("不评级", f"w: {subpoena['quote']}", True)
    for voids in (flag("investigation", "年度报告存在虚假记载"), flag("audit", "无法表示意见"), flag("going_concern", "substantial doubt"),
                  flag("takeover", "merger agreement")):
        found[:] = [subpoena, voids]  # the one that says the figures can't be relied on (or the price is the offer's) comes first
        status, reason, held = rating.flags(f)
        assert status and voids["quote"] in reason and not held
    assert rating.flags(f | {"audit_opinion": "保留意见"})[2] is False and rating.flags(f | {"unavailable": ["收入预测"]})[2] is False
    monkeypatch.setattr(rating.oneoff, "restate", lambda f: f)
    monkeypatch.setattr(rating, "setup", lambda f, today: ({}, "ordinary", None, {}))
    monkeypatch.setattr(rating.judge, "main_order", lambda f, kind: (["dcf"], None))
    monkeypatch.setattr(rating, "methods", lambda *a, **k: ran.append(1) or {"dcf": {"value": 20.0}})
    monkeypatch.setattr(rating, "appraise", lambda *a: {"value": 20.0, "bear": 15.0, "bull": 25.0})
    monkeypatch.setattr(rating.judge, "checks", lambda f, kind: {"widen": [], "block": []})
    monkeypatch.setattr(rating.judge, "base", lambda *a: {"target": 12.0})
    monkeypatch.setattr(rating.value, "next_dividend", lambda *a: 0.0)
    found[:] = [subpoena]
    x = rating.read(f, date(2026, 12, 19))
    assert x["held"] and x["appraisal"]["value"] == 20.0
    found[:] = [flag("audit", "无法表示意见")]
    assert rating.read(f, date(2026, 12, 19))["found"] == {} and len(ran) == 1
