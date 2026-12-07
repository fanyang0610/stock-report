"""Stage 41: one range, rating and target from every measured method (combine.py)."""

import json
import math
from datetime import date
from pathlib import Path

import pytest

from stockreport.research import combine, compare, rating, words

PRICE, M = 100.0, 0.08  # price, the market's required return; no dividend
NARROW = (-0.1, 0.0, 0.1, 50)  # a method measured to within about 10% either side


@pytest.fixture
def measured(monkeypatch):
    def set_(table):
        monkeypatch.setattr(combine, "measured", lambda m, *a: table.get(m))
    return set_


def rate(values, measured_, table=None, cases=None, margin=0.3, widen=False, blend=None):
    measured_(table if table is not None else {m: NARROW for m in values})
    rows = combine.rows(values, "us", False, {"201+": 1.0}, {"operating": margin}, "dcf" if "dcf" in values else None, cases, blend)
    return rows, combine.rate(rows, PRICE, 0.0, M, widen)


def test_independent_methods_that_agree_rate_it(measured):
    rows, c = rate({"dcf": 150.0, "pe_peers": 160.0, "pe_own": 140.0}, measured)
    assert c["value"] == pytest.approx(150.0)  # three families measured alike: a third each
    assert c["low"] == pytest.approx(150 * math.exp(-0.1)) and c["high"] == pytest.approx(150 * math.exp(0.1))
    assert (c["rating"], c["state"], c["confidence"]) == ("买入", "resolved", "高")
    rows, c = rate({"dcf": 60.0, "pe_peers": 55.0, "pe_own": 65.0}, measured)
    assert (c["rating"], c["confidence"]) == ("卖出", "高")


def test_families_that_disagree_give_a_hold_with_low_confidence(measured):
    # together far above the price, but the DCF alone below it: not averaged away
    rows, c = rate({"dcf": 80.0, "pe_peers": 200.0, "pe_own": 200.0}, measured)
    assert c["first"] == "买入" and (c["rating"], c["state"], c["confidence"]) == ("持有", "unresolved", "低")
    assert c["families"]["discounted"]["side"] == "卖出" and c["families"]["market"]["side"] == "买入"
    v = {"currency": "USD", "target": c["value"], "bear": c["low"], "bull": c["high"], "rows": rows, "families": c["families"],
         "state": c["state"], "main": "dcf"}
    assert any("看法相反" in x and "折现估值看低于现价" in x for x in compare.combination(v))


def test_one_family_alone_never_buys_or_sells(measured):
    rows, c = rate({"pe_own": 200.0}, measured)
    assert c["first"] == "买入" and (c["rating"], c["state"], c["confidence"]) == ("持有", "one_family", "低")


def test_one_family_is_unsupported_only_where_it_alone_would_buy_or_sell():
    # 108 / 200 = 0.54: the table (very high uncertainty, half-range 0.45) holds though the price is under the range:
    # a middle half leaves out half the prices by construction, so the target stands; at 300 the table would buy
    rows = [{"method": "pe_own", "family": "own", "target": 200.0, "low": 120.0, "high": 300.0, "weight": 1.0}]
    assert combine.rate(rows, PRICE, 0.0, M, False)["state"] == "resolved"
    rows = [{"method": "pe_own", "family": "own", "target": 300.0, "low": 180.0, "high": 450.0, "weight": 1.0}]
    c = combine.rate(rows, PRICE, 0.0, M, False)
    assert c["first"] == "买入" and (c["rating"], c["state"]) == ("持有", "one_family")


def test_methods_sharing_an_input_count_once(measured):
    # the dividend model shares the DCF's rate and forecasts: shown, not counted
    rows, _ = rate({"dcf": 150.0, "ddm": 300.0, "pe_own": 150.0}, measured)
    w = {r["method"]: r for r in rows}
    assert w["ddm"]["weight"] == 0 and w["ddm"]["why"] == "shared"
    assert w["dcf"]["weight"] == pytest.approx(0.5) and w["pe_own"]["weight"] == pytest.approx(0.5)
    # two methods of one family (today's prices of other companies) weigh as its best one, not as two
    rows, _ = rate({"dcf": 150.0, "pe_peers": 150.0, "regression": 150.0}, measured)
    w = {r["method"]: r["weight"] for r in rows}
    assert w["dcf"] == pytest.approx(0.5) and w["pe_peers"] + w["regression"] == pytest.approx(0.5)


def test_a_method_without_a_measured_error_is_shown_and_not_counted(measured):
    rows, c = rate({"dcf": 150.0, "pe_peers": 400.0, "pe_own": 140.0}, measured,
                   {"dcf": NARROW, "pe_own": NARROW})  # the closest P/E: its group failed the limits
    w = {r["method"]: r for r in rows}
    assert w["pe_peers"]["weight"] == 0 and w["pe_peers"]["why"] == "group" and w["pe_peers"]["low"] is None
    assert c["value"] == pytest.approx(145.0)
    rows, c = rate({"dcf": 150.0}, measured, {})
    assert (c["rating"], c["state"]) == ("不评级", "no_method")


def test_a_range_wider_than_the_widest_level_isnt_rated(measured):
    wide = (-1.0, 0.0, 1.0, 50)  # half of the range: (e - 1/e) / 2 = 1.18 of the value, above Morningstar's 0.75
    rows, c = rate({"dcf": 150.0, "pe_own": 150.0}, measured, {"dcf": wide, "pe_own": wide})
    assert (c["rating"], c["state"]) == ("不评级", "too_wide") and c["uncertainty"]["scenario_half_range"] > combine.WIDEST


def test_a_discounted_methods_range_takes_in_its_scenarios(measured):
    rows, c = rate({"dcf": 150.0, "pe_own": 150.0}, measured, cases=(60.0, 400.0))
    d = next(r for r in rows if r["method"] == "dcf")
    assert (d["low"], d["high"]) == (60.0, 400.0)  # wider than its measured error both sides
    rows, c = rate({"dcf": 150.0, "pe_own": 150.0}, measured, cases=(149.0, 151.0))
    d = next(r for r in rows if r["method"] == "dcf")
    assert d["low"] == pytest.approx(150 * math.exp(-0.1))  # narrower: the measured error stands


def test_a_price_inside_the_range_is_held(measured):
    # the table's margin is reached (100 x 1.08 / 200 = 0.54, under 0.7) but the range's low end is the price: 持有
    rows = [{"method": "dcf", "family": "discounted", "target": 200.0, "low": 100.0, "high": 220.0, "weight": 0.5},
            {"method": "pe_own", "family": "own", "target": 200.0, "low": 100.0, "high": 220.0, "weight": 0.5}]
    c = combine.rate(rows, PRICE, 0.0, M, False)
    assert c["first"] == "买入" and (c["rating"], c["state"]) == ("持有", "inside")


def test_nothing_jumps_where_profit_crosses_zero(measured):
    # a P/E fades with the operating margin and EV/Sales takes its place: no step at a profit of 0 or at the taper's end
    table = {"pe_peers": NARROW, "evs_peers": (-0.3, 0.0, 0.3, 50), "pe_own": NARROW, "dcf": NARROW}
    at = lambda margin, pe: rate({"dcf": 120.0, "pe_peers": pe, "pe_own": pe, "evs_peers": 120.0}, measured, table, margin=margin)[1]["value"]
    assert at(1e-6, 1e-4) == pytest.approx(at(-1e-6, 0.0), abs=0.01)  # a P/E of a tiny profit counts for nearly nothing
    edge = combine.TAPER["us"]
    assert at(edge * 0.999, 150.0) == pytest.approx(at(edge * 1.001, 150.0), rel=1e-3)
    assert combine.share("pe_own", "us", edge / 2) == pytest.approx(0.5) and combine.share("evs_peers", "us", edge / 2) == pytest.approx(0.5)
    assert combine.share("pe_own", "us", None) == 0 and combine.share("dcf", "us", None) == 1
    # an operating profit, a trailing net loss and a forward profit: each P/E tapers on the profit it reads
    rows = combine.rows({"pe_own": 100.0, "pe_peers": 100.0, "evs_peers": 100.0}, "us", False, {"201+": 1.0},
                        {"operating": 0.07, "pe_own": -0.01, "pe_peers": 0.07}, None, None)
    w = {r["method"]: r for r in rows}
    assert w["pe_own"]["share"] == 0 and w["pe_own"]["why"] == "margin"
    assert w["pe_peers"]["share"] == pytest.approx(0.07 / 0.09) and w["evs_peers"]["share"] == pytest.approx(1 - 0.07 / 0.09)


def test_nothing_jumps_where_the_net_profit_crosses_zero(monkeypatch):
    # the size group measures the DCF and the closest P/E, the loss group only EV/Sales and with another error: the group
    # and the P/E's weight move over the net margin, so a profit of +0 and -0 give the same value
    table = {("dcf", "201+"): NARROW, ("pe_peers", "201+"): NARROW, ("evs_peers", "201+"): (-0.3, 0.0, 0.3, 50),
             ("evs_peers", "loss"): (-0.5, -0.1, 0.4, 50)}
    monkeypatch.setattr(combine, "measured", lambda m, market, fin, g, fifth=None: table.get((m, g)))

    def at(profit):
        near = combine.loss_share("us", profit, 1000.0)
        groups = {"loss": 1.0} if profit < 0 else {"201+": 1 - near, "loss": near}
        rows = combine.rows({"dcf": 150.0, "pe_peers": 150.0 * max(profit, 0) / 50, "evs_peers": 110.0}, "us", False, groups,
                            {"operating": profit / 1000.0}, "dcf", None)
        return combine.rate(rows, PRICE, 0.0, M, False)
    assert at(1e-6)["value"] == pytest.approx(at(-1e-6)["value"], rel=1e-6)
    assert at(1e-6)["high"] == pytest.approx(at(-1e-6)["high"], rel=1e-6)
    # the DCF, measured only in the size group (a share of 0.001 here), weighs as little and makes no second family
    assert (at(1e-6)["rating"], at(1e-6)["state"]) == (at(-1e-6)["rating"], at(-1e-6)["state"])
    assert list(at(1e-6)["families"]) == ["market"] and list(at(60.0)["families"]) == ["discounted", "market"]
    assert combine.loss_share("us", 45.0, 1000.0) == pytest.approx(0.5) and combine.loss_share("us", 200.0, 1000.0) == 0
    assert combine.loss_share("us", -1.0, 1000.0) == 1 and combine.loss_share("us", None, 1000.0) == 1


def test_a_turning_cyclical_takes_the_operating_methods_in_proportion(measured):
    blend = {"pe_own": 0.4, "pe_normal": 0.6}
    rows, _ = rate({"dcf": 150.0, "pe_own": 150.0, "pe_normal": 150.0}, measured,
                   {"dcf": NARROW, "pe_own": NARROW}, blend=blend)
    w = {r["method"]: r for r in rows}
    assert w["pe_own"]["share"] == pytest.approx(0.4) and w["pe_own"]["weight"] == pytest.approx(0.4 / 1.4)


def test_the_target_is_the_methods_value_a_year_on_from_their_figures(monkeypatch):
    # own history: its 5-year median trailing P/E on the trailing profit, as its error was measured, then a year on
    # at the cost of equity less the dividend yield; never next year's profit at a trailing multiple
    monkeypatch.setattr(rating.value, "next_dividend", lambda f, k, cons: 2.0)
    f = {"valuation": {"price": 100.0, "ttm": {"ni": 500.0, "revenue": 5000.0}, "book_common": 2000.0,
                       "own_history": {"pe": {"median_5y": 20.0, "months_5y": 60}, "pb": {"median_5y": 3.0, "months_5y": 60}}},
         "checks": {"income": {}}, "history": []}
    k = {"shares": 100.0, "fx": 1.0, "cost_equity": 0.09, "g": 0.03, "ebit": 600.0}
    cons = {"eps": [8.0], "ntm_eps": 8.0}
    got = rating.methods(f, k, "ordinary", cons, date(2026, 11, 30), only={"pe_own"})["pe_own"]
    roll = 1 + 0.09 - 2.0 / 100
    assert got["value"] == pytest.approx(20 * 5.0) and got["target"] == pytest.approx(100 * roll)  # not 20 x 8
    bank = rating.methods(f, k, "bank", cons, date(2026, 11, 30), only={"pb_own"})["pb_own"]
    assert bank["target"] == pytest.approx(3.0 * 20.0 * roll)  # today's book a share, then a year on
    f["valuation"]["own_history"]["pe"] = {"median_5y": 20.0, "months_5y": 33, "median": 20.0}  # under 36 months: as measured, none
    assert "pe_own" not in rating.methods(f, k, "ordinary", cons, date(2026, 11, 30), only={"pe_own"})


def test_each_new_figure_says_its_view_and_date():
    rows = [{"method": "dcf", "family": "discounted", "target": 150.0, "low": 120.0, "high": 180.0, "weight": 0.25, "why": None},
            {"method": "pe_own", "family": "own", "target": 140.0, "low": 120.0, "high": 160.0, "weight": 0.75, "why": None},
            {"method": "pe_peers", "family": "market", "target": 90.0, "low": None, "high": None, "weight": 0.0, "why": "group"}]
    v = {"currency": "USD", "target": 142.5, "bear": 120.0, "bull": 165.0, "rows": rows, "families": {}, "state": "resolved"}
    line = compare.combination(v)
    assert "折现估值 25%" in line[0] and "自身历史倍数 75%" in line[0] and "未计入：最接近公司的市盈率" in line[1]
    assert compare.method_basis(v, "regression") == "市场价格" and compare.method_basis(v, "dcf") == "绝对估值，按公布的数字折现"
    home = Path(__file__).parent / "data/research_report/600519"
    f, val = (json.loads((home / n).read_text()) for n in ("facts.json", "valuation.json"))
    keys = words.keys(f, val, {})
    assert "相对大盘" not in keys["target"][0] and "一年后" in keys["target"][0] and keys["price"][0].startswith("现价（20")
    assert "一年后" in keys["target_range"][0] and "own_ratio" not in keys and keys["confidence"][1] == "高"  # a valuation saved before stage 47
    assert "fair_value" not in keys and "target_vs_street" not in keys


def test_the_own_pe_is_read_by_its_outlook():
    # stage 48: the own P/E counts only in CN, in the fifths of the gap between the consensus's growth and its window's
    # that passed the limits; the US's and Hong Kong's own P/E and every own P/B are context, counted nowhere
    assert combine.window_ratio(150.0, [100.0] * 40 + [None] * 20) == pytest.approx(1.5)
    assert combine.window_ratio(150.0, [100.0] * 20 + [-5.0] * 40) is None  # under 36 months of a profit: no median
    assert combine.window_ratio(-1.0, [100.0] * 60) is None
    row = {"e1_year": 2026, "period": "2026-09-30", "analysts": 5, "eps_ttm": 1.0, "eps_e2": 1.21}
    seen = combine.outlook(row, 1.5)  # FY2027 ends 15 months after the trailing period: ln(1.21) / 1.25 a year
    assert seen["forecast"] == pytest.approx(math.log(1.21) / (457 / 365.25))
    assert seen["window"] == pytest.approx(math.log(1.5) / 2.5) and seen["gap"] == pytest.approx(seen["forecast"] - seen["window"])
    assert combine.outlook(row | {"analysts": 2}, 1.5)["gap"] is None  # fewer than MIN_ANALYSTS: no forecast to compare
    assert combine.outlook(row | {"e1_year": "2027-01", "period": "2026-07-26"}, 1.5)["forecast"] == pytest.approx(
        math.log(1.21) / ((date(2028, 1, 31) - date(2026, 7, 26)).days / 365.25))  # a January year end (NVIDIA's)
    assert [combine.gap_fifth("cn", g) for g in (-0.5, 0.0, 0.1, 0.3, 0.5)] == [1, 2, 3, 4, 5]
    assert combine.gap_fifth("us", 0.1) is None
    one = lambda market, fifth, method="pe_own": combine.rows({method: 200.0}, market, False, {"201+": 1.0}, {"operating": 0.3},
                                                              None, None, None, {"pe_own": fifth})[0]
    turned, middle, none = one("cn", 1), one("cn", 3), one("cn", None)
    assert turned["weight"] == 0 and turned["why"] == "growth"  # the forecast far below its window's growth: biased
    assert none["why"] == "growth"  # no forecast to compare: not counted
    q25, _, q75, _ = combine.SPREADS["pe_own"]["cn|0"]["3"]
    assert middle["weight"] == 1 and middle["low"] == pytest.approx(200 * math.exp(-q75)) and middle["high"] == pytest.approx(200 * math.exp(-q25))
    assert one("us", 3)["why"] == one("hk", 3)["why"] == one("cn", 3, "pb_own")["why"] == "context"
    assert one("us", 3)["weight"] == 0 and "context" in compare.WHY and "growth" in compare.WHY


def test_the_own_growth_reads_the_fiscal_years_then_public():
    # each of the 60 months takes the year then public (90 days after its end); the trailing profit over their median
    f = {"built": "2026-11-30T08:00:00", "valuation": {"ttm": {"ni": 300.0}},
         "history": [{"period": f"{y}-12-31", "ni": ni} for y, ni in ((2020, 100.0), (2021, 100.0), (2022, 150.0),
                                                                   (2023, 200.0), (2024, 250.0), (2025, 300.0))]}
    # 2021-12 .. 2026-11: 2020's year 3 months, 2021's to 2024's 12 each, 2025's 9 (from 2026-03-31): the median is 200
    assert rating.own_growth(f, date(2026, 11, 30)) == pytest.approx(1.5)
    assert rating.own_growth(f | {"history": f["history"][-2:]}, date(2026, 11, 30)) is None  # 20 months known


def test_an_own_history_off_todays_basis_is_set_aside():
    # stage 42b: Credicorp's fiscal years carry 15m shares against 79m listed: its own P/B 0.47 last month, 2.52 today
    v = {"pb": 2.52, "own_series": {"pb": [0.3, 0.29, 0.47]}}
    assert not rating.own_basis(v) and rating.own_basis(v | {"pb": 0.8})  # within a factor of 2: kept
    assert rating.own_basis({"pb": 2.0, "own_series": {}}) and rating.own_basis({"pb": None, "own_series": {"pb": [1.0]}})


def test_a_methods_measured_bias_is_taken_out_of_its_value(measured):
    # 2026-12-04: 腾讯's own P/E showed 532 against its own range of 329-511 (its group's median error +22%)
    rows, c = rate({"pe_own": 532.0, "pe_peers": 364.0}, measured, {"pe_own": (0.04, 0.22, 0.48, 58), "pe_peers": NARROW})
    own = next(r for r in rows if r["method"] == "pe_own")
    assert own["uncorrected"] == 532.0 and own["target"] == pytest.approx(532.0 * math.exp(-0.22))
    assert own["low"] <= own["target"] <= own["high"]  # the value sits inside its own range
    assert c["value"] == pytest.approx(sum(r["weight"] * r["target"] for r in rows) / sum(r["weight"] for r in rows))
    v = {"currency": "HKD", "target": c["value"], "bear": c["low"], "bull": c["high"], "rows": rows, "families": {}, "state": "resolved"}
    assert any(x.startswith("偏差校正") and "532" in x and "过去偏高 22%" in x for x in compare.combination(v))


def test_a_method_left_out_says_its_own_reason(measured):
    # a high margin leaves EV/Sales out because the P/E applies (贵州茅台 read "营业利润率太低" on the live test)
    rows, _ = rate({"pe_peers": 1237.0, "evs_peers": 647.0}, measured, margin=0.6)
    evs = next(r for r in rows if r["method"] == "evs_peers")
    assert evs["weight"] == 0 and evs["why"] == "margin_high" and "够高" in compare.WHY["margin_high"]
    rows, _ = rate({"pe_peers": 1237.0, "evs_peers": 647.0}, measured, margin=-0.1)
    assert next(r for r in rows if r["method"] == "pe_peers")["why"] == "margin"


def test_page_one_says_why_the_rating_is_what_it_is():
    u = {"level": "medium", "discount": 0.30, "premium": 0.35}
    v = {"currency": "HKD", "target": 458.63, "bear": 320.36, "bull": 559.24, "price": 341.8, "rating": "持有", "state": "resolved",
         "uncertainty": u, "price_to_fair": 0.79}
    why = compare.rating_why(v)  # 腾讯 on the live test: +35% to its target, and 持有
    assert "0.79 倍" in why and "0.70 倍以下" in why and why.endswith("所以持有")
    assert compare.rating_why(v | {"state": "inside"}).startswith("现价 ") and "之内" in compare.rating_why(v | {"state": "inside"})
    assert compare.rating_why(v | {"target": None}) is None  # no target and no reason
    assert compare.rating_why(v | {"target": None, "reason": "没有经过检验的估值方法"}) == "没有经过检验的估值方法"


def test_the_price_needs_are_on_the_price_a_buyer_pays():
    v = {"reverse": {"needs": [{"multiple": 1.4, "margin": 0.31, "share": 0.6}]}, "methods": {}}
    assert compare.price_needs(v).startswith("现价需要：10 年后营收达到今天的 1.4 倍")  # stage 47: no market ratio


def test_the_football_fields_labels_end_inside_the_frame():
    from stockreport.research import charts
    rows = [{"method": "dcf", "target": 1700.1, "low": 1001.0, "high": 2720.0, "weight": 0.08},  # 贵州茅台's DCF row, cut off
            {"method": "pe_own", "target": 1709.0, "low": 1399.0, "high": 1926.0, "weight": 0.74}]
    svg = charts.football({"rows": rows, "target": 1623.0, "bear": 1272.0, "bull": 1938.0, "price": 1485.0, "street": {"target": 1699.0}},
                          {"dcf": "现金流折现（DCF）", "pe_own": "市盈率 × 自身历史"})
    import re
    for x, text in re.findall(r'<text x="([\d.]+)" y="[\d.]+" fill="[^"]+">([^<]+)</text>', svg):
        assert float(x) + charts.text_width(text) <= charts.W, text
