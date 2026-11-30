"""Research stage 10: the valuation math against published examples and hand computations."""

from datetime import date

import pytest

from stockreport.research import forecasts, dcf, fade, judge, market, rating, texts, value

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
    equity = dcf.equity_value(r["operating"], a["debt"], a["minority"], a["cash"], a["nonop"])
    assert equity == pytest.approx(31015.5308, abs=1e-3) and equity / a["shares"] == pytest.approx(7.18784, abs=1e-5)


def test_cost_of_capital_matches_ginzu_worksheet():
    # the worksheet: unlevered beta 0.46942, ERP 5.5808%, market equity 4,315 x 72.28, debt 39,953.64 at market
    # value, pre-tax cost of debt 5.2803%, marginal tax 25% -> cost of equity 7.4515%, cost of capital 7.0550%
    equity, debt = 4315 * 72.28, 351841.84461186395 - 4315 * 72.28
    beta = dcf.relever(0.46942377677075875, debt / equity, 0.25)
    coe = dcf.capm(0.0458, beta, 0.055808146436763538)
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
    assert dcf.ddm(2.0, 0.10, 2, 0.08, 0.03) == pytest.approx(2.2 / 1.08 + 2.42 / 1.08 ** 2 + 49.852 / 1.08 ** 2)
    assert dcf.ddm(1.0, 0.03, 0, 0.08, 0.03) == pytest.approx(1.03 / 0.05)


def test_reverse_solves_for_the_price():
    f = lambda g: dcf.ddm(1.0, g, 5, 0.09, 0.03)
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
    # bear-to-bull half-range 15%: low (a 20% discount covers it); 25%: medium; a red flag one level up
    assert judge.uncertainty(100, 85, 115, False, 0.08)["level"] == "low"
    assert judge.uncertainty(100, 75, 125, False, 0.08)["level"] == "medium"
    assert judge.uncertainty(100, 75, 125, True, 0.08)["level"] == "high"
    assert judge.uncertainty(100, 0, 160, False, 0.08)["level"] == "extreme"  # 80% is more than very high's 50%
    assert judge.uncertainty(0.0, 0.0, 0.0, False, 0.08)["level"] == "extreme"  # no fair value: the widest
    u = judge.uncertainty(100, 65, 135, False, 0.08)  # high: 5 stars at 0.60 of fair value, 1 star at 1.55
    assert (u["discount"], u["premium"]) == (0.40, 0.55)
    assert u["buy"] == pytest.approx(1.08 / 0.6 - 1.08) and u["sell"] == pytest.approx(1.08 - 1.08 / 1.55)


def test_rating_on_price_over_fair_value_two_sided():
    # Morningstar's high uncertainty, the market's 8%: today's fair value is (12-month value + dividend) / 1.08; 买入 at
    # 0.60 of it or less, 卖出 at 1.55 times or more; between them 持有, however far apart the two sides are
    u = {"discount": 0.40, "premium": 0.55}
    at = lambda ratio: judge.gap(100 * 1.08 / ratio, 100, 0, 0.08)  # the gap of a stock priced at `ratio` x fair value
    assert judge.view(at(0.60), u, 0.08) == "买入" and judge.view(at(0.61), u, 0.08) == "持有"
    assert judge.view(at(1.55), u, 0.08) == "卖出" and judge.view(at(1.54), u, 0.08) == "持有"
    assert judge.view(judge.gap(0.0, 100, 0, 0.08), u, 0.08) == "卖出"  # no value at all
    # each scenario input's quartile effect combined as independent: 30 and 40 down give 50; up 10 and 0 give 10
    assert judge.scenarios(100, {"a": (70, 110), "b": (60, 100)}) == (pytest.approx(50), pytest.approx(110))
    assert judge.scenarios(100, {"a": (0, 150), "b": (10, 100)})[0] == 0  # never below 0


def test_rating_against_the_main_method_and_its_cross_checks():
    found = {"dcf": {"target": 70.0}, "pe_own": {"target": 140.0}, "pe_peers": {"target": 145.0}}
    order, u, none = ["dcf", "pe_own", "pe_peers"], {"discount": 0.20, "premium": 0.25}, {"block": [], "widen": []}
    # price 100, no dividend, the market's 8%, low uncertainty: the DCF prices it at 1.54 times its fair value, 卖出;
    # the cross-checks at 0.77 and 0.74 times, 买入
    j = judge.judge("dcf", found, order, 100, 0, 0.08, u, none)
    assert (j["rating"], j["state"], j["main_view"], j["checks_view"]) == ("持有", "unresolved", "卖出", "买入")
    assert j["fair_excess"] == pytest.approx(-0.38) and [x["view"] for x in j["cross"]] == ["买入", "买入"]
    found["pe_own"]["target"] = 110.0  # 0.98 times, 持有, and a 买入: one of two isn't most, the main method's stands
    assert judge.judge("dcf", found, order, 100, 0, 0.08, u, none)["rating"] == "卖出"
    found["pe_own"]["target"] = 60.0  # one 卖出, one 买入: nothing averaged, no majority against the 卖出
    assert judge.judge("dcf", found, order, 100, 0, 0.08, u, none)["state"] == "resolved"
    cheap = {"dcf": {"target": 140.0}, "pe_own": {"target": 120.0}}
    assert judge.judge("dcf", cheap, order, 100, 0, 0.08, u, none)["rating"] == "买入"
    blocked = judge.judge("dcf", cheap, order, 100, 0, 0.08, u, {"block": [{"check": "quality_screen"}], "widen": []})
    assert (blocked["rating"], blocked["state"]) == ("持有", "blocked")  # a failed check blocks 买入, never moves a 卖出


def test_main_method_is_the_first_with_a_value():
    order = value.METHODS["loss_making"]
    found = {"dcf": {"target": 0.0}, "evs_peers": {"target": 12.0}}  # the DCF's equity value is negative: counted as 0
    assert rating.main_of(found, order) == "evs_peers"
    assert rating.main_of({"pe_own": {"target": 9.0}}, value.METHODS["ordinary"]) == "pe_own"
    assert rating.main_of({}, order) is None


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
    assert judge.main_order(f(-10.0, 50.0), "income")[1] == float("inf")  # no free cash flow to pay it from
    assert judge.main_order(f(145.0, 87.0), "reit") == (value.METHODS["reit"], None)  # a REIT's FCF isn't measured


def test_tail_scenario_breakeven():
    f = {"damodaran": {"country": "China"}, "market": "us", "valuation": {"report_currency": "CNY"}, "other_listings": []}
    u = {"buy": 0.20, "sell": 0.20}  # the gaps at which it is 买入 and 卖出
    t = judge.tail(f, {"vie": True}, 150.0, 100.0, 2.0, 0.08, u, "买入")
    # a 买入 falls a step when (1 - p) x 152 / 100 - 1 - 8% < 20%: p = 1 - 128 / 152
    assert [x["risk"] for x in t] == ["vie", "delisting"] and t[0]["breakeven"] == pytest.approx(1 - 128 / 152)
    f["other_listings"] = [{"market": "hk", "code": "09988"}]
    assert judge.tail(f, {"vie": False}, 150.0, 100.0, 2.0, 0.08, u, "买入") == [
        {"risk": "delisting", "value": None, "line": "09988", "breakeven": None}]  # ADSs convert into the HK line
    f["market"] = "cn"
    assert judge.tail(f, {"vie": True}, 150.0, 100.0, 2.0, 0.08, u, "买入") == []  # listed at home


def test_market_comes_out_at_its_price(monkeypatch):
    import pandas as pd
    # members at 1.25 times book earning 10%, no consensus growth, a flat 10% ROE history: at r = 8% (the yield 3%, base
    # growth 3% then the yield) the market's value is its price by construction
    snap = pd.DataFrame({"code": ["a", "b"], "mcap": [300.0, 100.0], "ey": [0.08, 0.08], "by": [0.8, 0.8],
                         "fwd_growth": [None, None], "snap_date": "2026-11-14"})
    history = pd.DataFrame({str(y): [0.10, 0.10] for y in range(2016, 2026)}, index=["a", "b"])
    monkeypatch.setattr(market.sheet, "snapshot", lambda m, today: snap)
    monkeypatch.setattr(market.fade, "return_table", lambda m: history)
    monkeypatch.setattr(market.fade, "base_rates", lambda m, rev, rates: {"fifth_recent": 0.03})
    monkeypatch.setattr(market.fade, "margin_keep", lambda m: {"above": 0.9, "below": 0.6})
    monkeypatch.setattr(market.fade, "excess_keep", lambda m: 0.9)
    monkeypatch.setattr(market.value, "rate", lambda m: (0.03, "2026-11-14"))
    market.implied.cache_clear()
    got = market.implied("cn", date(2026, 11, 14))
    assert got["value"] == pytest.approx(1.0, abs=1e-6) and got["erp"] == pytest.approx(got["r"] - 0.03)
    assert got["pb"] == pytest.approx(1.25) and got["roe_next"] == pytest.approx(0.10) and 0.08 < got["r"] < 0.13
    a = market.aggregate(snap, "cn")
    p = market.paths(a, 0.03, {"above": 0.9, "below": 0.6})
    assert market.worth(a, p, got["r"], 0.9)["value"] == pytest.approx(1.0, abs=1e-6)
    market.implied.cache_clear()


def test_market_carries_its_members_excess_growth(monkeypatch):
    import pandas as pd
    # stage 20: the members' DCFs carry the measured share of their excess revenue growth (value.paths), so the
    # aggregate that sets their return does too: book-weighted revenue growth 13% over a 3% base, kept 30% then 10%
    snap = pd.DataFrame({"code": ["a", "b"], "mcap": [300.0, 100.0], "ey": [0.08, 0.08], "by": [0.8, 0.8],
                         "fwd_growth": [None, None], "rev_growth": [0.13, 0.13], "snap_date": "2026-11-14"})
    history = pd.DataFrame({str(y): [0.10, 0.10] for y in range(2016, 2026)}, index=["a", "b"])
    monkeypatch.setattr(market.sheet, "snapshot", lambda m, today: snap)
    monkeypatch.setattr(market.fade, "return_table", lambda m: history)
    monkeypatch.setattr(market.fade, "base_rates", lambda m, rev, rates: {"fifth_recent": 0.03})
    monkeypatch.setattr(market.fade, "margin_keep", lambda m: {"above": 0.9, "below": 0.6})
    monkeypatch.setattr(market.fade, "excess_keep", lambda m: 0.9)
    monkeypatch.setattr(market.fade, "growth_shares", lambda m, past=1: [0.3, 0.1, 0.1, 0.1, 0.1])
    monkeypatch.setattr(market.value, "rate", lambda m: (0.03, "2026-11-14"))
    market.implied.cache_clear()
    got = market.implied("cn", date(2026, 11, 14))
    a = market.aggregate(snap, "cn")
    p = market.paths(a, 0.03, {"above": 0.9, "below": 0.6}, [0.3, 0.1, 0.1, 0.1, 0.1])
    assert p["early"] == pytest.approx([0.06, 0.04, 0.04, 0.04, 0.04]) and got["excess_growth"] == pytest.approx(0.10)
    assert market.worth(a, p, got["r"], 0.9)["value"] == pytest.approx(1.0, abs=1e-6)
    # a bank's model carries no excess (its book grows at the base rate): b, a quarter of the book, counts none
    banked = market.aggregate(snap.assign(financial=[False, True]), "cn")
    assert banked["growth_share"] == pytest.approx(0.75)
    assert market.paths(banked, 0.03, {"above": 0.9, "below": 0.6}, [0.3, 0.1, 0.1, 0.1, 0.1])["excess"] == pytest.approx(0.075)
    market.implied.cache_clear()
    snap["rev_growth"] = None  # no growth over the base: a lower return prices the same members (their ROE beats it)
    market.implied.cache_clear()
    assert market.implied("cn", date(2026, 11, 14))["r"] < got["r"]
    market.implied.cache_clear()


def test_market_at_book_earning_its_return_implies_that_return(monkeypatch):
    # members at book earning 10% a year, every year (no moat above a 10% cost): the market is worth its book only at
    # r = 10%, so the implied return is 10% whatever the growth (not the solver's own check: a closed form)
    import pandas as pd
    snap = pd.DataFrame({"code": ["a", "b"], "mcap": [300.0, 100.0], "ey": [0.10, 0.10], "by": [1.0, 1.0],
                         "fwd_growth": [None, None], "snap_date": "2026-11-14"})
    history = pd.DataFrame({str(y): [0.10, 0.10] for y in range(2016, 2026)}, index=["a", "b"])
    monkeypatch.setattr(market.sheet, "snapshot", lambda m, today: snap)
    monkeypatch.setattr(market.fade, "return_table", lambda m: history)
    monkeypatch.setattr(market.fade, "base_rates", lambda m, rev, rates: {"fifth_recent": 0.05})
    monkeypatch.setattr(market.fade, "margin_keep", lambda m: {"above": 0.9, "below": 0.6})
    monkeypatch.setattr(market.fade, "excess_keep", lambda m: 0.9)
    monkeypatch.setattr(market.value, "rate", lambda m: (0.03, "2026-11-14"))
    market.implied.cache_clear()
    got = market.implied("hk", date(2026, 11, 14))
    assert got["r"] == pytest.approx(0.10, abs=1e-6) and got["erp"] == pytest.approx(0.07, abs=1e-6)
    market.implied.cache_clear()


def test_each_group_comes_out_at_its_price(monkeypatch):
    import pandas as pd
    # 10 financials at 0.8 times book earning 8% and 10 others at 2 times book earning 10%: each group is solved on its
    # own members and is worth its price at its own return; the banks' is the higher, the whole market's in between
    rows = [{"code": f"f{i}", "mcap": 100.0, "ey": 0.10, "by": 1.25, "financial": True} for i in range(10)] + \
           [{"code": f"o{i}", "mcap": 100.0, "ey": 0.05, "by": 0.5, "financial": False} for i in range(10)]
    snap = pd.DataFrame(rows).assign(fwd_growth=None, snap_date="2026-11-14")
    history = pd.DataFrame({str(y): [0.08] * 10 + [0.10] * 10 for y in range(2016, 2026)}, index=snap["code"])
    monkeypatch.setattr(market.sheet, "snapshot", lambda m, today: snap)
    monkeypatch.setattr(market.fade, "return_table", lambda m: history)
    monkeypatch.setattr(market.fade, "base_rates", lambda m, rev, rates: {"fifth_recent": 0.03})
    monkeypatch.setattr(market.fade, "margin_keep", lambda m: {"above": 0.9, "below": 0.6})
    monkeypatch.setattr(market.fade, "excess_keep", lambda m: 0.9)
    monkeypatch.setattr(market.value, "rate", lambda m: (0.03, "2026-11-14"))
    market.implied.cache_clear()
    d = date(2026, 11, 14)
    fin, other, every = market.implied("cn", d, True), market.implied("cn", d, False), market.implied("cn", d)
    assert fin["members"] == other["members"] == 10 and fin["value"] == pytest.approx(1.0, abs=1e-6)
    assert other["value"] == pytest.approx(1.0, abs=1e-6) and fin["r"] > every["r"] > other["r"]
    a = market.aggregate(market.select(snap, "cn", True, None), "cn")
    assert market.worth(a, market.paths(a, 0.03, {"above": 0.9, "below": 0.6}), fin["r"], 0.9)["value"] == pytest.approx(1.0, abs=1e-6)
    market.implied.cache_clear()
    small = snap.iloc[5:]  # 5 financials: under Damodaran's 10-firm floor, they take the market's return
    monkeypatch.setattr(market.sheet, "snapshot", lambda m, today: small)
    assert market.implied("cn", d, True)["r"] == pytest.approx(market.implied("cn", d)["r"])
    market.implied.cache_clear()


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
         "own_history": {}, "book_common": 500.0, "dps_12m": 0.5},
         "history": [{"dps": 0.5, "shares": 100.0, "ni": 100.0, "fcf": 25.0, "div_paid": -50.0}] * 5,
         "checks": {"income": {}}}
    k = {"shares": 100.0, "fx": 1.0, "cost_equity": 0.08, "wacc": 0.08, "stable_cost": 0.08, "g": 0.02}
    cons = {"eps": [1.0, 1.05], "ntm_eps": 1.0, "range": None}
    x = rating.methods(f, k, "income", cons, date(2026, 11, 14), only={"ddm"})["ddm"]
    assert x["fcf_cover"] == pytest.approx(0.5) and x["dividend"] == pytest.approx(0.25) and x["dividend_consensus"] == 0.5
    assert x["value"] == pytest.approx(dcf.ddm(0.25 / 1.05, 0.05, 5, 0.08, 0.02))
    for h in f["history"]:
        h["fcf"] = -10.0  # paid out of debt for 5 years: nothing covered
    assert rating.methods(f, k, "income", cons, date(2026, 11, 14), only={"ddm"})["ddm"]["dividend"] == 0.0


def test_vie_needs_a_section_of_its_own():
    assert texts.vie("The Structure Contracts allow us ... " * 10) and texts.vie("variable interest entities; " * 10)
    assert not texts.vie("contractual arrangements with a connected person. " * 9)


def test_fcfe_is_the_book_at_the_cost_of_equity():
    # ROE equal to the cost every year and no excess after: the book, whatever the growth
    assert dcf.fcfe(100.0, [0.08] * 10, [0.05] * 5 + [0.04] * 5, 0.08, 0.03, [])["value"] == pytest.approx(100.0)
    # a constant 12% ROE paid out in full (no growth): a perpetuity of 12 at 8%
    assert dcf.fcfe(100.0, [0.12] * 10, [0.0] * 10, 0.08, 0.0, [])["value"] == pytest.approx(150.0)


def test_cost_of_equity_is_the_markets_implied_return(monkeypatch):
    import pandas as pd
    countries = {"China": {"erp": 0.0514, "crp": 0.0091}, "Hong Kong": {"erp": 0.0501, "crp": 0.0078},
                 "United States": {"erp": 0.0446, "crp": 0.0023}}
    monkeypatch.setattr(value, "rate", lambda m: (0.016, "2026-11-14"))
    monkeypatch.setattr(value.damodaran, "country", lambda name: countries.get(name))
    monkeypatch.setattr(value.damodaran, "load", lambda name: pd.DataFrame(
        [{"table": t, "low": -1e5, "high": 1e5, "rating": "A", "spread": 0.01} for t in ("large", "smaller", "financial")]))
    monkeypatch.setattr(value, "industry", lambda dam, kind: {"name": "X", "region": "Global", "beta": 0.8,
                                                              "unlevered_beta_cash": 1.2, "op_margin": 0.1, "sales_to_capital": 1.0})
    monkeypatch.setattr(value.yahoo, "load_fx", lambda: {"USD": 1.0, "CNY": 7.1})
    f = {"market": "us", "kind": "general", "damodaran": {}, "valuation": {
        "report_currency": "CNY", "ttm": {"revenue": 1000.0, "op_income": 100.0, "interest": 0.0, "ni": 80.0, "pretax": 100.0},
        "balance": {"debt": 0.0, "cash": 0.0, "minority": 0.0, "nonop": 0.0}, "market_cap_report": 1e12, "shares": 100.0,
        "fx_quote_to_report": 7.1}}
    assert value.priced_in(f) == "hk"  # a CNY reporter listed in the US is China-based: priced with Hong Kong's premium
    k = value.inputs(f, {"r": 0.10, "erp": 0.08})
    assert k["cost_equity"] == pytest.approx(0.016 + 0.08 + 0.0091 - 0.0078) == pytest.approx(k["stable_cost"])
    assert k["market_return"] == pytest.approx(0.096) and k["published"]["cost_equity"] == pytest.approx(0.016 + 1.2 * 0.0514)
    assert k["stable_wacc"] == pytest.approx(k["wacc"]) == pytest.approx(k["cost_equity"])  # no debt: the WACC is the equity's
    china = value.inputs(f, {"r": 0.10, "erp": 0.08, "country": "China"})  # HK's China-based group: its premium already
    assert china["cost_equity"] == pytest.approx(0.016 + 0.08) and china["crp"] == 0  # carries China's risk
    assert value.inputs(f, None)["erp_market"] == pytest.approx(0.0501)  # no implied return: the published premium
    # a 20-F filer missing from Damodaran's list (his list has TSMC's home listing, not the ADR): its home, not the US
    countries["Taiwan"] = {"erp": 0.0501, "crp": 0.0078}
    tw = f | {"home": "Taiwan", "valuation": f["valuation"] | {"report_currency": "TWD"}}
    assert value.country_of(tw) == "Taiwan" and value.priced_in(tw) == "us"
    assert value.inputs(tw, {"r": 0.07, "erp": 0.05})["crp"] == pytest.approx(0.0078 - 0.0023)
    assert value.country_of(tw | {"home": "Atlantis"}) == "United States"  # a home Damodaran doesn't list: the listing's


def test_excess_return_on_the_average_roe():
    # a broker at book (100 a share) with a 10-year ROE of 8% and a cost of equity of 8%: no excess, the book
    f = {"kind": "broker", "market": "cn", "valuation": {"price": 100.0, "ttm": {"ni": 800.0, "revenue": 4000.0},
         "own_history": {"pe": {}, "pb": {}}, "book_common": 10000.0, "dps_12m": 0.0},
         "history": [{"roe": 0.08, "dps": 2.4, "shares": 100.0, "ni": 800.0}] * 10, "checks": {"income": {}}}
    k = {"shares": 100.0, "fx": 1.0, "cost_equity": 0.08, "wacc": 0.08, "stable_cost": 0.08, "stable_wacc": 0.08, "g": 0.02, "excess_keep": 0.9,
         "debt_to_equity": 0.0, "cost_debt": None, "tax_marginal": 0.25}
    cons = {"eps": [], "ntm_eps": None, "range": None}
    x = rating.methods(f, k, "broker", cons, date(2026, 11, 14), only={"pb_roe"})["pb_roe"]
    assert x["value"] == pytest.approx(100.0) and x["roe_avg"] == pytest.approx(0.08)
    assert rating.implied(f, k, "broker", cons, date(2026, 11, 14), "pb_roe") == pytest.approx(0.08, abs=1e-4)
    for h in f["history"]:
        h["roe"] = 0.14  # 14% against 8%: the book in place earns 14% for ever (1.75 times book) and the retained profit more
    y = rating.methods(f, k, "broker", cons, date(2026, 11, 14), only={"pb_roe"})["pb_roe"]
    assert y["value"] > 100.0 * 0.14 / 0.08 and y["roe"] == [0.14] * 10


def test_the_excess_return_model_is_the_aggregates_fcfe():
    # stage 20: the forms and the market's aggregate on one rule. The same ROE path, book growth (its retention) and
    # return on new capital give one value, so a bank priced like its group comes out at its price
    roes, payout, coe, ronic = [0.10, 0.095, 0.09] + [0.088] * 7, 0.3, 0.13, [0.12, 0.11]
    er = dcf.excess_return(100, roes, [r * (1 - payout) for r in roes], [coe] * 10, ronic, coe, 0.03)["value"]
    eq = dcf.fcfe(100, roes, [r * (1 - payout) for r in roes], coe, 0.03, ronic)["value"]
    assert er == pytest.approx(eq)
    assert er < 100 * 0.10 / coe + 1  # below the cost for ever: under book, not lifted to it by year 10


def test_rates_at_another_equity_return():
    k = {"cost_equity": 0.08, "wacc": 0.07, "stable_cost": 0.08, "debt_to_equity": 0.5, "cost_debt": 0.05, "tax_marginal": 0.2}
    got = rating.at_cost(k, 0.10)
    assert got["cost_equity"] == got["stable_cost"] == 0.10 and got["wacc"] == pytest.approx((0.10 + 0.5 * 0.04) / 1.5)
    assert got["stable_wacc"] == got["wacc"]  # the DCF's cost doesn't step: a beta of 1 from year 1


def even_fade(above: float, below: float) -> dict:
    """fade.margin_fade's shape with one share kept a year, whatever the gap's size and duration."""
    side = lambda r: {"years": 1, "rate": r, "sizes": [0.045, 0.09, 0.18], "groups": [[[r]] * 3] * 3}
    return {"above": side(above), "below": side(below)}


KEEP = {"margin_keep": {"above": 0.9, "below": 0.6}, "margin_fade": even_fade(0.9, 0.6)}


def test_forecast_paths_follow_the_consensus_then_fade():
    # consensus revenue and EPS +10% a year for two years: the margin holds; growth then falls in equal steps to g by
    # year 10; the margin's 5-point gap below the own 8-year median (20%) keeps 60% a year (the measured share below)
    f = {"valuation": {"ttm": {"revenue": 100.0, "ni": 10.0, "pretax": 15.0}}, "summary": {},
         "history": [{"ebit_margin": 0.2}] * 8}
    k = {"ebit": 15.0, "shares": 10.0, "ind_margin": 0.1, "tax_effective": 1 / 3} | KEEP
    p = value.paths(f, k, "ordinary", {"eps": [1.1, 1.21], "revenue": [110.0, 121.0], "eps0": 1.0}, 0.02)
    assert p["growth"][:2] == pytest.approx([0.1, 0.1]) and p["growth"][9] == pytest.approx(0.02)  # without a group: to g
    assert p["growth"][2] == pytest.approx(0.1 - 0.08 / 8) and p["margin"][:2] == pytest.approx([0.15, 0.15])
    assert p["margin"][2:] == pytest.approx([0.2 - 0.05 * 0.6 ** t for t in range(1, 9)])
    rich = f | {"valuation": {"ttm": {"revenue": 100.0, "ni": 20.0, "pretax": 30.0}}}
    high = value.paths(rich, k | {"ebit": 30.0}, "ordinary", {"eps": [2.2], "revenue": [110.0], "eps0": 2.0}, 0.02)
    assert high["margin"][9] == pytest.approx(0.2 + 0.1 * 0.9 ** 9)  # 10 points above it keep 90% a year
    young = value.paths(f, k | {"ebit": -15.0}, "ordinary", {"eps": [], "revenue": []}, 0.02)  # a trailing loss, whatever its name
    assert young["target_margin"] == 0.1 and young["margin"][4:] == pytest.approx([0.1] * 6)  # industry's, by year 5


def test_consensus_margins_on_the_consensus_basis():
    # adjusted consensus EPS 1.375 against 1.25 adjusted trailing (reported 1.0): the trailing basis gap, 2.5 of profit,
    # is held at its amount, so the consensus's 13.75 is 11.25 reported, 16.875 pretax at the trailing third's tax:
    # a 15.3% margin (on the adjusted figure as reported it would be 20.6%); a second window past the revenue consensus
    # ends the consensus years (NVIDIA's 79%), its profit forecast unused
    f = {"valuation": {"ttm": {"revenue": 100.0, "ni": 10.0, "pretax": 15.0}}, "summary": {},
         "history": [{"ebit_margin": 0.15}] * 8}
    k = {"ebit": 15.0, "shares": 10.0, "ind_margin": 0.1, "tax_effective": 1 / 3} | KEEP
    cons = {"eps": [1.375, 2.5], "revenue": [110.0, None], "eps0": 1.25, "basis_gap": 2.5}
    p = value.paths(f, k, "ordinary", cons, 0.02, {"central": [0.05] * 10})
    assert p["consensus_years"] == 1 and p["margin"][0] == pytest.approx(16.875 / 110) and p["growth"][1] == 0.05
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
    assert forecasts.trailing_eps(late, k)[0] == pytest.approx(26.3 / 0.897)
    tsm = f | {"consensus": f["consensus"] | {"actuals": [r | {"eps": r["eps"] / 2} for r in q]}}  # USD per ADR
    assert forecasts.trailing_eps(tsm, k | {"currency": "TWD"})[0] == pytest.approx(31.95 / 2 * 4.5 / 0.14)
    cn = {"consensus": {"source": "Eastmoney 研报一致预期"}, "latest": {"period": "2026-09-30"}, "valuation": {"ttm": {"ni": 10.0}}}
    assert forecasts.trailing_eps(cn, {"shares": 4.0})[0] == 2.5
    assert forecasts.month_end("2026-02") == date(2026, 2, 28)


def test_growth_beyond_the_consensus_is_the_comparable_companies():
    # one revenue consensus year (+20%), profit +30% then +25%: from year 2 revenue grows as the comparable companies'
    # mean (stage 38), not with profit; its years are theirs from their first; the margin as before
    f = {"valuation": {"ttm": {"revenue": 100.0, "ni": 10.0, "pretax": 15.0}}, "summary": {}, "history": [{"ebit_margin": 0.2}] * 8}
    k = {"ebit": 15.0, "shares": 10.0, "ind_margin": 0.1, "tax_effective": 1 / 3} | KEEP
    c = {"central": [0.09, 0.08, 0.07, 0.06, 0.05, 0.05, 0.04, 0.04, 0.03, 0.03]}
    p = value.paths(f, k, "ordinary", {"eps": [1.3, 1.625], "revenue": [120.0, None], "eps0": 1.0}, 0.02, c)
    assert p["growth"] == pytest.approx([0.2] + c["central"][:9])
    m1 = 15 * 1.3 / 120  # operating income grows with profit in the consensus year, then its gap below the median shrinks
    assert p["margin"][:2] == pytest.approx([m1, 0.2 + (m1 - 0.2) * 0.6])
    none = value.paths(f, k, "ordinary", {"eps": [], "revenue": []}, 0.02, c)  # no consensus: theirs from year 1, and
    assert none["growth"] == pytest.approx(c["central"]) and none["margin"][0] == pytest.approx(0.15)  # the trailing margin


def test_established_margins_stay():
    # profitable over its record: its own margin, not mature peers', however fast it grows and with a past loss year; a
    # trailing loss counts in proportion to its size (fade.MIN_GAP: 1% is a third of one)
    f = {"valuation": {"ttm": {"revenue": 100.0, "ni": 10.0}}, "summary": {}, "history": [{"ebit_margin": 0.06}] * 8}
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


def test_twelve_month_target_closes_a_third_of_the_gap():
    # price 100, cost of equity 8%, dividend 2: 106 a year on; a fair value of 106 x 1.331 closes 10% of it a year
    carry = 100 * 1.08 - 2
    assert rating.converge(carry * 1.1 ** 3, carry) == pytest.approx(carry * 1.1)
    assert rating.converge(carry / 1.1 ** 3, carry) == pytest.approx(carry / 1.1)  # the same way down
    assert rating.converge(carry, carry) == pytest.approx(carry) and rating.converge(0.0, carry) == 0.0


def test_base_rate_of_the_latest_complete_window(monkeypatch):
    # 10 companies growing 0-9% a year, the largest fastest; 2015-2021 with 2021 possibly partial (cols[-1]): today's
    # base rate is the largest fifth's median over 2015-2020 (rank 80% and up: c7-c9, 7-9%)
    import pandas as pd
    years = range(2015, 2022)
    rev = pd.DataFrame({str(y): [100.0 * (i + 1) * (1 + 0.01 * i) ** (y - 2015) for i in range(10)] for y in years},
                       index=[f"c{i}" for i in range(10)])
    monkeypatch.setattr(fade, "revenue_table", lambda market: rev)
    b = fade.base_rates("cn", 5000.0, {})
    assert b["recent_window"] == "2015-2020" and b["fifth"] == 5 and b["fifth_recent"] == pytest.approx(0.08)


def test_a_cyclical_normalized_on_its_capital():
    # 10 years: the return on operating capital (equity + debt - cash - stakes) alternates 10% and 30% (average 20%) at
    # margins of 10% and 30% (average 20%); today's capital 500 (equity 400 + debt 200 - cash 50 - stakes 50): normal
    # operating profit 20% x 500 = 100 on a normal revenue of 100 / 20% = 500, whatever the trailing revenue (1000 at a
    # price peak); new capital earns the normal 20% (sales to capital 1)
    h = [{"ebit_margin": m, "revenue": 100.0, "equity": 80.0, "debt": 30.0, "cash": 10.0, "nonop": 0.0,  # capital 100
          "period": f"{2016 + i}-12-31"} for i, m in enumerate((0.1, 0.3) * 5)]
    f = {"history": h, "valuation": {"book_common": 400.0, "ttm": {"revenue": 1000.0, "ni": 300.0, "pretax": 300.0},
         "balance": {"period": "2025-12-31"}}, "summary": {}, "latest": {"period": "2025-12-31"}}
    k = {"debt": 200.0, "cash": 50.0, "nonop": 50.0, "ebit": 300.0, "shares": 100.0, "ind_margin": 0.1,
         } | KEEP
    nm = value.normal(f, k)
    assert nm["roc"] == pytest.approx(0.2) and nm["capital"] == 500 and nm["ebit"] == pytest.approx(100)
    assert nm["margin"] == pytest.approx(0.2) and nm["revenue"] == pytest.approx(500)
    # the consensus years are earned as forecast (+20% then +10% on 1000 at 30% and 35%), and the normal year grows as the
    # comparable companies did, from its first year and matched on size alone: none of their excess is carried on
    cons = {"eps": [1.2 * 3, 1.32 * 3.5], "revenue": [1200.0, 1320.0], "eps0": 3.0}
    assert value.handover(f, k, "cyclical", cons) == (pytest.approx(500), None, 0)
    p = value.paths(f, k, "cyclical", cons, 0.02, {"central": [0.05] * 7})
    assert p["earned"] == [pytest.approx((1200, 360)), pytest.approx((1320, 1320 * 0.35))]
    assert p["revenue0"] == pytest.approx(500) and p["sales_to_capital"] == pytest.approx(1.0)
    assert p["growth"] == pytest.approx([0.05] * 7 + [0.04, 0.03, 0.02])  # past their 7 years (HK), in equal steps to g
    assert p["margin"] == pytest.approx([0.2] * 10)
    # a US filer's equity from a later 10-Q, its cash and debt from the 10-K: the 10-K's equity too (one balance sheet)
    later = f | {"latest": {"period": "2026-06-30"}, "history": h[:-1] + [h[-1] | {"equity": 300.0}]}
    assert value.normal(later, k)["capital"] == 400
    low = f | {"history": h[:4]}  # under 5 years of returns: the margin variant on the trailing revenue
    assert value.normal(low, k)["revenue"] == 1000.0 and value.normal(low, k)["roc"] is None


def test_earned_years_add_their_income_above_normal():
    # a normal path at 10% margin on 100, flat; the first year earns 50 instead of 10: the value rises by the 40 after
    # tax (25%) discounted a year at 10%, the reinvestment unchanged, the revenue shown as forecast
    args = (100.0, [0.0] * 10, [0.1] * 10, [0.25] * 10, [1.0] * 10, [0.1] * 10, 0.0, 0.1, [], 0.25)
    plain, peak = dcf.fcff(*args), dcf.fcff(*args, earned=[(300.0, 50.0)])
    assert peak["operating"] - plain["operating"] == pytest.approx(40 * 0.75 / 1.1)
    assert peak["revenue"][0] == 300 and peak["reinvestment"] == plain["reinvestment"] and peak["ebit"][1] == 10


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


def test_peer_medians_need_ten_members(monkeypatch):
    import pandas as pd
    rows = [{"code": f"C{i}", "industry": "Hardware" if i < 5 else "Software", "sector": "Tech", "pe": 10.0 + i,
             "ev": 100.0, "revenue_ttm": 50.0, "ebit": 10.0 if i % 2 else -5.0, "fwd_pe": 20.0, "fwd_growth": 0.1}
            for i in range(30)]
    monkeypatch.setattr("stockreport.research.sheet.snapshot", lambda market, today: pd.DataFrame(rows))
    f = {"market": "us", "code": "C0", "peers": {"by": "industry", "group": "Hardware"}}
    p = value.peer_medians(f, date(2026, 11, 9))
    assert (p["by"], p["group"], p["count"]) == ("sector", "Tech", 29)  # 5 in its industry: the sector, itself left out
    assert p["pe"] == pytest.approx(25.0) and p["ev_sales"] == pytest.approx(2.0) and "peg" not in p
    assert value.peer_medians(f, date(2026, 11, 9), 0.25)["pe"] == pytest.approx(18.0)  # a scenario's quartile (11-39)
    f["peers"]["group"], f["code"] = "Software", "C10"
    assert value.peer_medians(f, date(2026, 11, 9))["by"] == "industry"  # 25 in its industry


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
    v = {"target": 1.0, "inputs": {"erp": 0.05}, "reverse": {}, "currency": "USD", "uncertainty": {}, "main": "pe_own",
         "state": "resolved", "fair_excess": 0.0, "forecast_lag": lag}
    assert any("近 3 个月股价 -27.5%" in x and "偏高" in x for x in compare.basis({}, v, "S&P 500"))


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
    f = {"valuation": {"ttm": {"revenue": 100.0, "ni": -20.0, "pretax": -18.0}}, "summary": {},
         "history": [{"ebit_margin": -0.3}] * 3}
    k = {"ebit": -25.0, "shares": 10.0, "ind_margin": 0.12, "mature_margin": 0.18, "tax_effective": 0.0} | KEEP
    p = value.paths(f, k, "loss_making", {"eps": [1.0], "revenue": [150.0], "eps0": -2.0}, 0.02)
    assert p["margin"][0] == pytest.approx(3 / 150) and p["eps_check"] == [None]
    # a profitable company with 3 of non-operating income (investment gains): its profit doubling to 20 is 30 pretax
    # at its one-third tax, 27 of operating income with the gains held; EPS growth would have doubled EBIT to 24
    g = {"valuation": {"ttm": {"revenue": 100.0, "ni": 10.0, "pretax": 15.0}}, "summary": {}, "history": [{"ebit_margin": 0.12}] * 8}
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
    k2 = {"debt": 20.0, "cash": 20.0, "nonop": 0.0, "ind_margin": 0.2, "ind_sales_to_capital": 1.0, "tax_marginal": 0.25}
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
    assert rating.flags(b[0] | {"code": "02315"}) == (None, None)  # and no longer 不评级 for the name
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
    assert dcf.equity_value(100.0, 10.0, 5.0, 20.0, 3.0, 2.0) == 106.0  # as before without them
    assert dcf.equity_value(100.0, 10.0, 5.0, 20.0, 3.0, 2.0, pref=15.0) == 91.0


def test_the_bridge_and_the_capital_carry_the_preferred_stock(monkeypatch):
    f = {"valuation": {"balance": {"period": "2026-09-30"}, "book_common": 80.0, "ttm": {"revenue": 100.0}},
         "history": [], "latest": {"period": "2026-09-30"}}
    k = {"debt": 30.0, "cash": 20.0, "nonop": 0.0, "minority": 5.0, "pref": 15.0, "shares": 10.0, "fx": 1.0, "tax_effective": 0.2,
         "tax_marginal": 0.25, "wacc": 0.08, "stable_wacc": 0.08, "g": 0.03}
    assert value.capital_now(f, k) == 80.0 + 15.0 + 30.0 - 20.0  # common book + preferred + debt - cash
    monkeypatch.setattr(dcf, "fcff", lambda *a, **kw: {"operating": 500.0})
    path = {"growth": [0.0], "margin": [0.1], "revenue0": 100.0}
    per_share, _ = value.dcf_value(f, k, path, 1.0, [0.08])
    assert per_share == pytest.approx((500.0 - 30.0 - 5.0 - 15.0 + 20.0) / 10.0)  # operating - debt - minorities - pref + cash
