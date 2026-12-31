"""The words of a card (reasons.py): the reason is the valuation's own arithmetic, the risks come in order of weight, and a
rating close to its line is told by the price that would change it."""

import math
import re

import pytest

from stockreport import reasons
from stockreport.valuation import returned, valued
from tests.test_valuation import market


def row(**more) -> dict:
    """A company whose price fell 20% under its six-month average while its profit forecast rose 10%: value 1.2 × the price."""
    r = {"cap0": 80.0, "profit0": 11.0, "sales0": 100.0, "book0": 50.0, "profit_next0": 12.0, "usual_profit": 10.0, "usual_sales": 1.0, "usual_book": 2.0,
         "shared": 0.0, "multiple": 1.29, "share_multiple": 0.8, "share_cash": 0.0, "share_today": 0.2, "cash": math.nan, "tilt": 0.0, "strong": 0.5,
         "momentum": 0.5, "f_quality": 0.5, "over": 1.226, "yield": 0.02, "buy_at": 0.125, "sell_at": 0.025, "np_ttm": 10.0, "ret_6m": -0.1, "vol_1y": 0.2,
         "debt_ratio": 0.3, "c_ep": 0.05, "c_ep8": 0.05, "c_iss": 0.0, "financial": False, "fin_sector": False, "peers": "全市场"}
    return r | {f"{k}{i}": v for i in range(1, 7) for k, v in (("cap", 100.0), ("profit", 10.0), ("sales", 100.0), ("book", 50.0))} | more


def test_the_reason_is_the_two_moves_behind_the_value():
    assert reasons.gap(row()) == "股价较近六个月均价低 20%，而同期预测利润上升 10%；预期市盈率 7.3 倍，低于近六个月均值 10.0 倍"
    assert "预测利润降幅更大（30%）" in reasons.gap(row(profit0=7.0, cap0=90.0, multiple=0.9, over=0.93))
    assert "预测利润基本不变" in reasons.gap(row(profit0=10.1)) and "持平" in reasons.gap(row(cap0=101.0, multiple=1.03, over=1.02))
    loss = row(profit0=-1.0)
    assert reasons.gap(loss).startswith("预计仍将亏损，采用市销率估值：") and "预期市销率 0.80 倍" in reasons.gap(loss)
    turned = reasons.gap(row(usual_profit=math.nan))  # no multiple of a profit it hadn't half a year ago
    assert turned.startswith("近六个月内曾预计亏损，历史市盈率不适用，采用市销率估值：") and "nan" not in turned
    one_off = row(profit0=5.0, cap0=80.0, sales0=110.0)  # profit speaks against the value, sales for it: sales is the reason
    assert "预测营收" in reasons.gap(one_off)
    assert reasons.gap(row(shared=0.1, multiple=1.17)).endswith("，行业估值下降 10%")  # what the value leaves out
    assert reasons.gap({"name": "a list from before the valuation's columns"}) == ""


def test_the_largest_part_comes_first_and_what_speaks_against_it_last():
    even = {"share_multiple": 0.3, "share_cash": 0.3}
    assert "现金" not in reasons.gap(row(**even, cash=1.02))
    assert reasons.gap(row(**even, cash=1.6)).startswith("现金流折现值较现价高 60%。股价较近六个月均价低 20%")
    assert "。但现金流折现值较现价低 12%" in reasons.gap(row(**even, cash=0.88))
    assert reasons.gap(row(**even, multiple=1.0, cash=0.1)).endswith("现金流折现值较现价低 90%")
    assert reasons.gap(row(tilt=0.13, strong=0.93)).endswith("。质量与动量综合得分居全市场前 7%")
    assert reasons.gap(row(share_multiple=0.0, multiple=math.nan, share_cash=0.6, cash=1.2, tilt=0.13, strong=0.93)) == \
        "现金流折现值较现价高 20%。质量与动量综合得分居全市场前 7%"


def test_a_value_that_is_mostly_todays_price_says_so_first():
    assert reasons.gap(row(share_multiple=0.2, share_today=0.8)).startswith("估值以当前股价为主（权重 80%）。") and "为主" not in reasons.gap(row())


def test_an_investment_beyond_the_cash_flow_is_a_risk_and_the_cash_flow_no_strength():
    oracle = row(ocf_year=32.0, capex_year=55.7, p_cash=0.9, c_cash=0.1, p_pg=0.8, c_pg=0.3)
    assert "上一财年资本开支为经营现金流的 1.7 倍" in reasons.card(oracle, "buy", "us")["risk"] and "现金流" not in reasons.strong(oracle, "us")
    assert "经营活动未产生现金净流入" in reasons.spent(row(ocf_year=-1.0, capex_year=2.0))
    assert not any(reasons.spent(row(**k)) for k in ({}, {"ocf_year": 32.0, "capex_year": 30.0}, {"ocf_year": 1.0, "capex_year": 3.0, "fin_sector": True}))


def test_risks_come_in_order_and_a_quiet_company_says_so():
    names = lambda **k: [x for _, x in reasons.risks(row(**k), "buy", "hk")]
    bad = names(np_ttm=-1.0, ret_6m=-0.4, est_now=0.8, est_90=1.0, vol_1y=0.6)
    assert [x[:4] for x in bad] == ["近 12", "近六个月", "分析师三", "年化波动"]
    fell = lambda kind, market: dict(reasons.risks(row(ret_6m=-0.4), kind, market))["近六个月下跌 40%"]
    cheap = lambda **x: any("估值倍数较近六个月均值低" in said for _, said in reasons.risks(row(cap0=60.0, over=1.2, **x), "buy", "hk"))
    assert cheap(ret_6m=-0.1) and cheap(ret_6m=math.nan) and not cheap(ret_6m=-0.4)  # a young listing too; a fall says it already
    assert fell("buy", "cn").endswith("评为买入的公司，随后一年多数继续下跌") and "多数" not in fell("buy", "hk") + fell("hold", "cn")
    debt = names(debt_ratio=0.8, ev=200.0, mcap=80.0, ebit=12.0)
    assert any("资产负债率 80%，净债务相当于 10 年的营业利润" in x for x in debt)
    assert not any("负债" in x for x in names(debt_ratio=0.8, ev=100.0, mcap=80.0, ebit=12.0))  # under two years' profit
    assert not any("负债" in x for x in names(debt_ratio=0.8, ev=70.0, mcap=80.0, ebit=-5.0))  # net cash: customers' prepayments
    assert not any("负债" in x for x in names(debt_ratio=0.9, fin_sector=True))  # a bank's or an insurer's debt is its business
    quiet = reasons.card(row(usual_profit=8.0, multiple=1.1, over=1.05, p_vol=0.2, c_vol=0.4, p_pg=0.1, c_pg=-0.05), "hold", "hk")
    assert quiet["risk"] == "未见突出的财务风险，相对同行的短板为：利润同比下降（-5%）" and quiet["flags"] == ""


@pytest.mark.parametrize("kind, over, more, at", [("buy", 1.16, {}, 0.125), ("hold", 0.86, {"yield": 0.04}, 0.025), ("sell", 0.845, {"yield": 0.04}, 0.025),
                                                  ("hold", 0.81, {"yield": 0.01}, 0.01)])
def test_the_price_that_changes_the_rating(kind, over, more, at):
    """The move told makes the potential return land on the line: the value moves with the price only by today's price's share. A 卖出
    also needs a target no higher than the price: a return no higher than the dividend."""
    r = row(over=over, share_today=0.3, **more)
    x, _ = reasons.line(r, kind)
    assert returned(over * (1 + x) ** (r["share_today"] - 1)) == pytest.approx(at)


def test_a_sell_stays_one_below_the_rise_its_card_names():
    """九阳股份 on 2026-12-24: 165% more profit, said the card, and the rating would still have been 卖出."""
    t = market()
    for m in range(7):
        t[f"cap{m}"] *= 1 + 0.1 * (-1) ** m * (m > 0)  # a market whose multiples move
    t.loc["C5", ["cap0", "price"]] *= 1.6
    t.loc["C5", "f_quality"] = 0.0
    lines = (0.125, 0.025)
    r = valued(t.assign(dividend=0.3), lines).loc["C5"].to_dict()
    more = int(re.search(r"至少 (\d+)%", reasons.needed(r))[1]) / 100
    raised = lambda x: valued(t.assign(dividend=0.3, **{c: t[c].where(t.index != "C5", t[c] * (1 + x)) for c in ("profit0", "profit_next0", "sales0", "sales_next0")}),
                              lines).loc["C5"]
    assert r["rating"] == "卖出" and raised(more * 0.9)["rating"] == "卖出" and raised(more * 2)["rating"] == "持有"


def test_a_sell_says_what_would_prove_it_wrong():
    dear = {"over": 0.8, "multiple": 0.69, "cap0": 140.0}
    said = reasons.card(row(**dear, ret_6m=0.5, est_now=1.2, est_90=1.0, p_pg=0.9, c_pg=0.3), "sell", "us")
    assert said["risk"].startswith("分析师三个月内将盈利预测上调 20%") and "近六个月上涨 50%" in said["risk"] and said["flags"] == ""
    grows = reasons.card(row(**dear, said_profit0=10.0, said_profit_next0=15.0), "sell", "cn")["risk"]
    assert grows.startswith("分析师预测第二年利润增长 50%，内在价值仅计入预测增长的一半")
    assert "近六个月上涨" not in reasons.card(row(**dear, ret_6m=0.5), "sell", "cn")["risk"]  # momentum hasn't paid in China
    assert re.fullmatch(r"盈利和营收需较本报告预测高出至少 \d+%，评级才会上调至持有：若得以实现，则本评级判断有误", reasons.card(row(**dear, profit0=10.0), "sell", "cn")["risk"])


def test_a_warning_is_never_a_strength_too():
    """高伟电子 on 2026-12-24: a swing of 51% was its strength (calm beside its peers) and its main risk."""
    calm = {"p_vol": 0.9, "c_vol": 0.51, "vol_1y": 0.51, "p_pg": 0.8, "c_pg": 0.2, "peers": "信息技术"}
    said = reasons.card(row(**calm), "buy", "hk")
    assert "年化波动率 51%" in said["risk"] and "波动" not in said["points"]
    assert "股价波动低于同行（年化 30%）" in reasons.card(row(**calm | {"c_vol": 0.3, "vol_1y": 0.3}), "buy", "hk")["points"]
    high = {"p_roe": 0.9, "c_roe": 0.3, "p_ep": 0.9, "c_ep": 0.10, "p_pg": 0.8, "c_pg": 0.2}  # a profit at 2.5 times its usual
    assert reasons.card(row(**high, c_ep8=0.04), "buy", "hk")["points"] == "利润同比增长（+20%）"
    assert "ROE 高" in reasons.card(row(**high, c_ep8=0.09), "buy", "hk")["points"]
    loss = reasons.phrase(row(np_ttm=-1.0, c_pg=0.4, p_pg=0.8), "pg", "hk")
    assert loss == "最近业绩好于上年同期"  # a smaller loss is no 利润同比增长
