"""Stage 49: the intrinsic value against its market, the multiples beside it, the 12-month base case, the rating and its
confidence, every company rated, and a list card's figures the research report's."""

import json
import math
import re
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from stockreport.research import charts, combine, compare, judge, market, rating, value

DAY = date(2026, 11, 30)
HOME = Path(__file__).parent / "data/research_report/600519"
SHEET = json.loads((HOME / "facts.json").read_text()) | {"built": DAY.isoformat()}
PRICE = SHEET["valuation"]["price"]  # 1,453


@pytest.fixture
def build(monkeypatch, tmp_path):
    """rating.build on 贵州茅台's sheet with the methods, the market's centre and the checks set by the test: the
    rating, the target and the confidence by the code."""
    world = {}

    def methods(f, k, kind, cons, today, e=1.0, s=0, only=None, **kw):
        iv = world["iv"] * e * (1 + 0.1 * s) * {"off": 0.9, "on": 1.1}.get(k.get("moat_case"), 1.0)
        revenue = f["valuation"]["ttm"]["revenue"]
        found = {"dcf": {"value": iv, "target": iv * 1.05, "paths": {"p25": world["iv"] * 0.8, "p75": world["iv"] * 1.2},
                         "years": {"revenue": [revenue * 1.1 ** i for i in range(1, 11)], "fcff": [1.0] * 10},
                         "path": {"margin": [0.5] * 10}},
                 "pe_own": {"value": world["multiples"], "target": world["multiples"]},
                 "pe_peers": {"value": world["multiples"], "target": world["multiples"], "range": (0.9 * world["multiples"], 1.1 * world["multiples"])},
                 "evs_peers": {"value": world["multiples"], "target": world["multiples"]}}
        if world.get("no_dcf"):
            found.pop("dcf")
        return {m: x for m, x in found.items() if only is None or m in only}

    def reverse(f, k, kind, cons, found, price=None, margin=None):  # what the DCF needs to reach the multiples: 2% growth
        return {"implied_growth_5y": 0.02, "implied_margin": 0.5} if margin else {}

    k = {"cost_equity": 0.065, "market_return": 0.065, "base_growth": 0.04, "comparables": {"main": None, "today": None},
         "ebit": 0.6 * SHEET["valuation"]["ttm"]["revenue"], "shares": SHEET["valuation"]["shares"], "fx": 1.0}
    cons = {"eps": [60.0], "range": (0.9, 1.1), "ntm_eps": 66.0, "eps0": 60.0}
    (tmp_path / "facts.json").write_text(json.dumps(SHEET))
    (tmp_path / "filings.json").write_text("[]")
    monkeypatch.setattr(rating, "folder", lambda m, c: tmp_path)
    monkeypatch.setattr(rating, "setup", lambda f, today: (dict(k), world.get("kind", "ordinary"), "why", dict(cons)))
    monkeypatch.setattr(rating, "methods", methods)
    monkeypatch.setattr(rating, "reverse", reverse)
    def worth(m, today, fin=None, home=None, group=None, main=None, t=None):
        world.setdefault("asked", []).append((group, main))
        return None if world["centre"] is None else {"centre": world["centre"], "ratio": world["centre"], "valued": 600,
                                                     "snapshot": "2026-11-30", "financial": fin, "china": home, "group": group,
                                                     "main": main}
    monkeypatch.setattr(rating.markets, "worth", worth)
    monkeypatch.setattr(rating.markets, "industry_year", lambda *a, **kw: world.get("industry_year"))  # stage 49c
    monkeypatch.setattr(rating.comparables, "needs", lambda *a: [])
    monkeypatch.setattr(rating.growth, "books", lambda m: {"base": 0.04, "half": None})
    monkeypatch.setattr(rating.value, "next_dividend", lambda f, k, cons: 50.0)
    for name, got in {"implied": 0.07, "sensitivity": {}, "base_rates": {}}.items():
        monkeypatch.setattr(rating, name, lambda *a, got=got: got)
    monkeypatch.setattr(rating, "finish", lambda out: out)
    monkeypatch.setattr(rating.markets, "place", lambda f, today, near: "loss" if near >= 0.5 else world.get("group", "1-50"))
    monkeypatch.setattr(rating.relative, "implied", lambda f, today, near=None: {"value": world["multiples"], "low": None, "high": None})
    monkeypatch.setattr(rating.judge, "checks", lambda f, kind: world.get("checks", {"block": [], "widen": []}))
    monkeypatch.setattr(rating.judge, "late", lambda f, filings, today: world.get("late"))

    def run(**change):
        world.clear()
        world.update({"iv": 1500.0, "centre": 0.6, "multiples": 2500.0} | change)
        return rating.build("cn", "600519", DAY)
    run.world, run.k, run.cons = world, k, cons
    return run


def test_the_intrinsic_value_is_the_types_discounted_method():
    main = {kind: next((m for m in order if m in rating.ABSOLUTE), None) for kind, order in value.METHODS.items()}
    assert main == {"ordinary": "dcf", "fast_grower": "dcf", "loss_making": "dcf", "cyclical": "dcf_normal", "income": "ddm",
                    "reit": "ddm", "bank": "excess_return", "insurer": "excess_return", "broker": "pb_roe", "holding": "dcf",
                    "pre_revenue": None}  # pre-revenue: 不评级 (stage 42b's reasons)


def test_the_rating_reads_the_value_against_its_market(build):
    v = build()  # 1,500 against a market whose centre is 0.6 of its price: 2,500 against its market
    assert v["main"] == "dcf" and v["fair_value"] == pytest.approx(1500.0) and v["fair_relative"] == pytest.approx(2500.0)
    assert v["price_to_fair"] == pytest.approx(PRICE / 2500.0)  # 0.58: under the medium level's 0.70
    assert v["uncertainty"]["level"] == "medium" and (v["rating"], v["state"]) == ("买入", "resolved")
    assert v["bear"] < v["fair_value"] < v["bull"] and v["widened"] == []
    # the multiples are shown beside the value and averaged into nothing
    assert {r["method"] for r in v["rows"]} == {"pe_own", "pe_peers", "evs_peers", "regression"}
    assert build(multiples=1.0)["fair_value"] == pytest.approx(1500.0)
    # the same company in a market priced at its value (centre 1): price over value 0.97, 持有
    assert build(centre=1.0)["rating"] == "持有" and build(centre=1.0)["fair_relative"] == pytest.approx(1500.0)
    v = build(centre=1.6)  # 937.5 against its market: the price 1.55 times it, over 1.35, but its year returns 13.4%
    assert (v["rating"], v["state"], v["first"]) == ("持有", "year", "卖出")  # against the market's 6.5%
    assert (build(centre=2.5)["rating"], build(centre=2.5)["state"]) == ("持有", "alarm")  # 2.4 times: the alarm's


def test_the_target_is_the_base_case_and_decomposes(build):
    v = build()
    b = v["base"]  # next year's EPS +10% at today's P/E, the dividend beside it
    assert b["driver"] == "earnings" and b["growth"] == pytest.approx(0.1) and v["target"] == pytest.approx(PRICE * 1.1)
    assert v["expected_return"] == pytest.approx(b["growth"] + b["dividend_yield"])
    assert v["target"] == build(iv=3000.0)["target"]  # the value's gap isn't in the year's target (r = 0, BACKTEST.md 49)


def test_the_value_is_read_against_its_error_groups_centre(build, monkeypatch):
    v = build()  # the tenth largest: the 50 largest's centre among those its method values; near a loss: the loss group's
    asked = [x for x in build.world["asked"] if x[1]]  # (the forms' centres beside it ask for neither)
    assert asked == [("1-50", "dcf")] and v["inputs"]["market"]["group"] == "1-50"
    assert "市值前 50、按现金流折现估值的" in compare.group_name(v)
    monkeypatch.setattr(rating.combine, "loss_share", lambda *a: 0.6)
    build()
    assert [x for x in build.world["asked"] if x[1]] == [("loss", "dcf")]
    assert [combine.group(r, n) for r, n in ((50, 0.0), (51, 0.49), (201, None), (3, 0.5), (float("nan"), 0.0))] == \
        ["1-50", "51-200", "201+", "loss", None]


def test_a_thin_group_takes_its_forms_centre(monkeypatch):
    import pandas as pd
    rows = [{"code": f"c{i}", "mcap": 100.0, "ratio": 1.0, "financial": False, "china": False, "group": "1-50", "snapshot": "x"} for i in range(12)] + \
           [{"code": f"l{i}", "mcap": 10.0, "ratio": 0.2, "financial": False, "china": False, "group": "loss", "snapshot": "x"} for i in range(12)]
    monkeypatch.setattr(market, "values", lambda m, today: pd.DataFrame(rows))
    assert market.worth("us", DAY, False, None, "loss")["centre"] == 0.2 and market.worth("us", DAY, False, None, "1-50")["centre"] == 1.0
    monkeypatch.setattr(market, "values", lambda m, today: pd.DataFrame(rows[:17]))  # 5 loss-makers: under ten
    assert market.worth("us", DAY, False, None, "loss")["group"] is None and market.worth("us", DAY, False, None, "loss")["valued"] == 17


def test_the_centre_is_its_methods(monkeypatch):
    # stage 49's fourth amendment: each method has its own gap to prices (US members: the DCF 0.38 of the price, the
    # dividend model 0.72), so a company is set against members valued by its own method; thin, the form's as before
    import pandas as pd
    rows = [{"code": f"d{i}", "mcap": 100.0, "ratio": 0.4, "financial": False, "china": False, "group": "1-50", "main": "dcf",
             "snapshot": "x"} for i in range(12)] + \
           [{"code": f"m{i}", "mcap": 10.0, "ratio": 0.8, "financial": False, "china": False, "group": "201+", "main": "ddm",
             "snapshot": "x"} for i in range(12)]
    monkeypatch.setattr(market, "values", lambda m, today: pd.DataFrame(rows))
    got = market.worth("us", DAY, False, None, "1-50", "ddm")  # no dividend-model member among the 50 largest: the method's
    assert (got["centre"], got["main"], got["group"]) == (0.8, "ddm", None)
    assert market.worth("us", DAY, False, None, "1-50", "dcf")["centre"] == 0.4
    assert market.worth("us", DAY, False, None, "201+", "pb_roe")["centre"] == 0.8  # no such member: the form's 201+


def test_a_failed_group_widens_the_band_and_switches_nothing_off(build, monkeypatch):
    # stage 42b switched the methods of a failed size group off, leaving large companies 持有 with no target; now the
    # group's error against its market only moves the level one up
    monkeypatch.setitem(combine.IV_ERRORS, "cn|dcf", combine.IV_ERRORS.get("cn|dcf", {}) | {"1-50": False})
    v = build()
    assert v["widened"] == ["group"] and (v["uncertainty"]["level"], v["uncertainty"]["level_scenarios"]) == ("high", "medium")
    assert v["rating"] == "买入" and v["target"] is not None  # 0.58 is under the high level's 0.60 too
    assert build(centre=0.8)["rating"] == "持有"  # 0.77: above the high level's 0.60
    assert combine.failed("cn", "dcf", "201+") and not combine.failed("us", "dcf", "1-10") and combine.failed("us", "dcf", "x")
    assert combine.failed("us", "pb_roe", "1-50")  # not measured (thin): widens


def test_blocks_and_a_late_filing_keep_a_buy_from_being_bought(build):
    v = build(checks={"block": [{"check": "quality_screen"}], "widen": []})
    assert (v["rating"], v["state"]) == ("持有", "blocked") and "质量检查" in compare.rating_why(v)
    v = build(late={"date": "2026-11-20", "title": "NT 10-Q", "days": 10})
    assert (v["rating"], v["held"], v["confidence"]) == ("持有", "late", "低") and "未按期披露" in compare.rating_why(v)
    v = build(checks={"block": [], "widen": [{"check": "beneish"}]})
    assert v["widened"] == ["beneish"] and v["uncertainty"]["level"] == "high"


def test_confidence_from_its_four_items(build):
    v = build()  # 42 analysts within 10% either side, a long history, a medium range, the multiples inside the range
    assert v["confidence"] == "高" and all(x["ok"] for x in v["confidence_items"].values())
    v = build(multiples=1000.0)  # the multiples' voice under the value's range against its market: one item fails
    assert v["confidence"] == "中" and not v["confidence_items"]["agreement"]["ok"]
    assert v["voice"]["value"] == pytest.approx(1000.0)  # the closest P/E and EV/Sales, then with the regression: one voice
    assert v["dispute"]["assumption"] == "growth"  # 2% a year needed against our 10%; the margin needs no move
    assert any("分歧在增长能持续多久、多快" in x for x in compare.appraisal(v))
    assert "增长能持续多久" in compare.wrong_line(v)


def test_under_the_alarm_the_years_own_figures_have_to_agree(build):
    v = build(centre=0.3)  # 5,000 against its market, 3.4 times the price; next year's EPS +10% at today's P/E
    assert v["alarm"]["value_over_price"] == pytest.approx(5000.0 / PRICE) and v["confidence"] == "低"
    assert (v["rating"], v["state"], v["first"]) == ("持有", "alarm", "买入")  # the base case (0.88 of the price) doesn't
    assert "基准情形" in compare.rating_why(v)  # carry a 买入 at the medium level's 0.70
    assert compare.alarm_line(v).startswith("估值警报：内在价值（对照大盘）是现价的 3.4 倍") and compare.lead(v)[0] == compare.alarm_line(v)
    build.cons["ntm_eps"] = 200.0  # next year's EPS 3.3 times this year's: the year's figures carry it
    v = build(centre=0.3)
    assert (v["rating"], v["state"]) == ("买入", "resolved") and v["alarm"]["target_over_price"] == pytest.approx(200 / 60)
    build.cons["ntm_eps"] = 66.0
    u = {"discount": 0.3, "premium": 0.35}
    assert judge.follow({"target": 150.0}, 100.0, 0.0, u) == "买入" and judge.follow({"target": 70.0}, 100.0, 2.0, u) == "卖出"
    assert judge.follow({"target": None}, 100.0, 0.0, u) == "持有" and judge.follow({"target": 0.0}, 100.0, 0.0, u) == "卖出"


def test_the_years_own_figures_mustnt_point_the_other_way(build):
    """The horizon is the year held (entry 49 (c)): outside the alarm too, a 买入 needs the base case's return (with the
    dividend) at or above the market's required return and a 卖出 at or below it; else 持有, and page 1 says why."""
    v = build(centre=1.6)  # 卖出 by the value; next year's EPS +10% and a 3.4% dividend: 13.4% against 6.5%
    assert (v["rating"], v["state"], v["first"]) == ("持有", "year", "卖出") and v["excess_return"] > 0
    assert "方向相反" in compare.rating_why(v) and "高于大盘的要求回报" in compare.rating_why(v)
    build.cons["ntm_eps"] = 57.0  # EPS -5% and the dividend: -1.6%, under the market's
    assert (build(centre=1.6)["rating"], build(centre=1.6)["state"]) == ("卖出", "resolved")
    build.cons["ntm_eps"] = 55.0  # a 买入 by the value whose year returns -4.9%
    v = build()
    assert (v["rating"], v["state"], v["first"]) == ("持有", "year", "买入") and "低于大盘的要求回报" in compare.rating_why(v)
    build.cons["ntm_eps"] = 66.0
    assert (build()["rating"], build()["state"]) == ("买入", "resolved")  # 13.4%: the year agrees


def test_not_rated_only_where_nothing_can_be_valued(build):
    v = build(centre=None)
    assert v["rating"] == "不评级" and "大盘" in v["reason"] and v.get("fair_value") is None
    v = build(no_dcf=True)
    assert v["rating"] == "不评级" and "折现" in v["reason"]


def test_a_list_card_shows_the_research_reports_numbers(build):
    """market.value_member (what the lists read) and rating.build on the same sheet and day: one set of figures."""
    v = build()
    member = market.value_member(SHEET, DAY)
    assert member["main"] == v["main"] and member["type"] == v["type"]
    assert member["ratio"] == pytest.approx(v["fair_value"] / PRICE)
    assert (member["bear"], member["bull"]) == (pytest.approx(v["bear"] / PRICE), pytest.approx(v["bull"] / PRICE))
    assert member["target"] == pytest.approx(v["target"] / PRICE) and member["dividend"] == pytest.approx(50.0 / PRICE)
    assert member["required"] == build.k["market_return"]  # the year's check reads the same required return
    assert member.keys() >= {"track", "edge", "moat_years"}  # stage 51's moat case reads the main method's moat


M, B = ({"check": c, "why": "x"} for c in ("beneish", "quality_screen"))


@pytest.mark.parametrize("world", [
    {}, {"centre": 1.0}, {"centre": 1.6}, {"centre": 2.5}, {"centre": 2.5, "industry_year": 0.30}, {"iv": 3000.0}, {"iv": 400.0},
    {"centre": 1.6, "industry_year": 0.20}, {"industry_year": 0.20}, {"checks": {"block": [B], "widen": []}},
    {"checks": {"block": [], "widen": [M]}}, {"checks": {"block": [], "widen": [M, M]}}, {"group": "201+"},
    {"checks": {"block": [B], "widen": [M]}, "group": "201+"}, {"centre": None}, {"no_dcf": True}])
def test_the_members_table_rates_as_the_report_does(build, world):
    """Stage 49d: every step of the rating (the blocks, the widened level, the alarm, the year) gives the members' table
    the report's answer, with what moved it."""
    v = build(**world)
    row = dict.fromkeys(market.COLUMNS) | {"code": "600519", "financial": False, "priced": "cn", "place": world.get("group", "1-50")} \
        | market.value_member(SHEET, DAY)
    got = market.rated("cn", DAY, pd.DataFrame([row])).iloc[0]
    assert (got["rating"], got["state"]) == (v["rating"], v.get("state"))
    if v.get("uncertainty"):
        assert got["level"] == v["uncertainty"]["level"] and got["bar"] == pytest.approx(v["year_bar"])


def test_page_one_says_what_each_number_means(build):
    v = build()
    lines = compare.appraisal(v)
    assert lines[0].startswith("内在价值 1,500.00元（现金流折现；区间 ")
    assert "不看股价" in lines[0] and any(x.startswith("12 个月目标价") and "倍数不向内在价值回归" in x for x in lines)
    assert any(x.startswith("对照大盘") and "0.60 倍" in x for x in lines) and any("只作对照" in x for x in lines)
    why = compare.rating_why(v)
    assert why.startswith(f"现价是内在价值（对照大盘）的 {PRICE / 2500:.2f} 倍") and "0.70 倍" in why
    assert compare.cash_line(v).startswith("持有人能拿到的现金：未来 12 个月股息")
    assert compare.confidence_line(v).startswith("置信度高：")
    asset = v | {"target": None, "base": {"driver": None, "dividend_yield": 0.0}}
    assert any("12 个月目标价：没有可以向前推一年的经营指标" in x for x in compare.appraisal(asset))


def test_a_drug_maker_is_told_what_the_model_cant_see():
    assert value.drug_maker({"damodaran": {"industry": "Drugs (Pharmaceutical)"}})
    assert not value.drug_maker({"damodaran": {"industry": "Beverage (Alcoholic)"}}) and not value.drug_maker({})
    novo = {"damodaran": {}, "industry": "Biotechnology: Pharmaceutical Preparations"}  # an ADR he lists at home only
    assert value.drug_maker(novo) and not value.drug_maker(novo | {"damodaran": {"industry": "Healthcare Products"}})
    assert "专利" in compare.drug_line({"drug": True}) and compare.drug_line({"drug": False}) is None


def test_the_voice_splits_the_closest_multiples_by_the_margin():
    edge = combine.TAPER["us"]
    assert combine.voice({"pe_peers": 100.0, "evs_peers": 60.0}, "us", edge / 2)["value"] == pytest.approx(80.0)
    assert combine.voice({"pe_peers": 100.0, "evs_peers": 60.0, "regression": 40.0}, "us", edge)["value"] == pytest.approx(70.0)
    assert combine.voice({"evs_peers": 60.0}, "us", None)["value"] == 60.0 and combine.voice({}, "us", 0.1) is None
    # nothing steps where the margin crosses 0 or the taper's end
    assert combine.share("pe_peers", "us", edge / 2) == pytest.approx(0.5) and combine.share("evs_peers", "us", edge / 2) == pytest.approx(0.5)
    assert combine.share("pe_peers", "us", None) == 0 and combine.share("dcf", "us", None) == 1
    assert combine.loss_share("us", 45.0, 1000.0) == pytest.approx(0.5) and combine.loss_share("us", 200.0, 1000.0) == 0
    assert combine.loss_share("us", -1.0, 1000.0) == 1 and combine.loss_share("us", None, 1000.0) == 1


def test_the_own_history_is_on_its_trailing_basis(monkeypatch):
    # own history: its 5-year median trailing P/E on the trailing profit; never next year's profit at a trailing multiple
    monkeypatch.setattr(rating.value, "next_dividend", lambda f, k, cons: 2.0)
    f = {"valuation": {"price": 100.0, "ttm": {"ni": 500.0, "revenue": 5000.0}, "book_common": 2000.0,
                       "own_history": {"pe": {"median_5y": 20.0, "months_5y": 60}, "pb": {"median_5y": 3.0, "months_5y": 60}}},
         "checks": {"income": {}}, "history": []}
    k = {"shares": 100.0, "fx": 1.0, "cost_equity": 0.09, "g": 0.03, "ebit": 600.0}
    cons = {"eps": [8.0], "ntm_eps": 8.0}
    assert rating.methods(f, k, "ordinary", cons, DAY, only={"pe_own"})["pe_own"]["value"] == pytest.approx(20 * 5.0)  # not 20 x 8
    f["valuation"]["own_history"]["pe"] = {"median_5y": 20.0, "months_5y": 33, "median": 20.0}  # under 36 months: none
    assert "pe_own" not in rating.methods(f, k, "ordinary", cons, DAY, only={"pe_own"})
    # stage 42b: Credicorp's fiscal years carry 15m shares against 79m listed: its own P/B 0.47 last month, 2.52 today
    v = {"pb": 2.52, "own_series": {"pb": [0.3, 0.29, 0.47]}}
    assert not rating.own_basis(v) and rating.own_basis(v | {"pb": 0.8})


def test_the_football_fields_labels_end_inside_the_frame():
    v = {"main": "dcf", "fair_value": 1700.1, "fair_relative": 2500.0, "bear": 1001.0, "bull": 2720.0, "price": 1485.0, "target": 1623.0,
         "rows": [{"method": "pe_own", "value": 1709.0, "low": 1399.0, "high": 1926.0}], "street": {"target": 1699.0}}
    svg = charts.football(v, {"dcf": "现金流折现（DCF）", "pe_own": "市盈率 × 自身历史"})
    for x, text in re.findall(r'<text x="([\d.]+)" y="[\d.]+" fill="[^"]+">([^<]+)</text>', svg):
        assert float(x) + charts.text_width(text) <= charts.W, text
    assert "内在价值（对照大盘，评级读它）" in svg and "只作对照" in svg


def test_each_figure_says_its_view_and_the_saved_report_reads():
    f, v = (json.loads((HOME / n).read_text()) for n in ("facts.json", "valuation.json"))
    assert compare.method_basis(v, "regression") == "市场价格" and compare.method_basis(v, "dcf") == "绝对估值，按公布的数字折现"
    keys = __import__("stockreport.research.words", fromlist=["keys"]).keys(f, v, {})
    assert "fair_value" in keys and "fair_relative" in keys and "12 个月" in keys["target"][0]
    assert math.isclose(v["fair_relative"], v["fair_value"] / v["inputs"]["market"]["centre"])
