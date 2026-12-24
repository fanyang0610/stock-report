"""The words of a card (reasons.py): the reason is the valuation's own arithmetic, the risks come in order of weight, and a
rating close to its line is told by the price that would change it."""

import math
import re

import pytest

from stockreport import reasons
from stockreport.valuation import valued
from tests.test_valuation import market


def row(**more) -> dict:
    """A company whose price fell 20% under its six-month average while its profit forecast rose 10%: value 1.2 × the price."""
    r = {"cap0": 80.0, "profit0": 11.0, "sales0": 100.0, "book0": 50.0, "profit_next0": 12.0, "usual_profit": 10.0, "usual_sales": 1.0, "usual_book": 2.0,
         "share_profit": 0.24, "share_sales": 0.24, "share_book": 0.24, "share_cash": 0.0, "share_today": 0.28, "cash": math.nan, "over": 1.2, "cost": 0.09,
         "buy_at": 0.15, "sell_below": 0.0, "np_ttm": 10.0, "ret_6m": -0.1, "vol_1y": 0.2, "debt_ratio": 0.3, "c_ep": 0.05, "c_ep8": 0.05, "c_iss": 0.0,
         "financial": False, "fin_sector": False, "peers": "全市场"}
    return r | {f"{k}{i}": v for i in range(1, 7) for k, v in (("cap", 100.0), ("profit", 10.0), ("sales", 100.0), ("book", 50.0))} | more


def test_the_reason_is_the_two_moves_behind_the_value():
    assert reasons.gap(row()) == "股价比近半年均价低 20%，预计利润却高了 10%；预期市盈率 7.3 倍，近半年平均 10.0 倍"
    assert "预计利润低得更多（30%）" in reasons.gap(row(profit0=7.0, cap0=90.0, over=0.9))
    assert "预计利润基本没变" in reasons.gap(row(profit0=10.1)) and "差不多" in reasons.gap(row(cap0=101.0))
    loss = row(profit0=-1.0, share_profit=0.0)
    assert reasons.gap(loss).startswith("预计还没有利润，按销售额估值：") and "预期市销率 0.80 倍" in reasons.gap(loss)
    one_off = row(profit0=5.0, cap0=80.0, sales0=110.0)  # profit speaks against the value, sales for it: sales is the reason
    assert "预计销售额" in reasons.gap(one_off)
    assert reasons.gap({"name": "a list from before the valuation's columns"}) == ""


def test_cash_is_named_only_where_it_makes_a_third_of_the_gap():
    assert "现金" not in reasons.gap(row(share_cash=0.05, cash=1.5))
    assert reasons.gap(row(share_cash=0.05, cash=3.0)).endswith("今后能分给股东的现金折算到今天，也比股价高")  # no second value on the card


def test_risks_come_in_order_and_a_quiet_company_says_so():
    names = lambda **k: [x for _, x in reasons.risks(row(**k), "buy", "hk")]
    bad = names(np_ttm=-1.0, ret_6m=-0.4, est_now=0.8, est_90=1.0, vol_1y=0.6)
    assert [x[:4] for x in bad] == ["近 12", "半年跌了", "分析师 ", "股价一年"]
    assert names(ret_6m=-0.4)[0].endswith("过去跌这么多的公司，我们的估值平均偏高")
    debt = names(debt_ratio=0.8, ev=200.0, mcap=80.0, ebit=12.0)
    assert any("负债是资产的 80%，净债务相当于 10 年的营业利润" in x for x in debt)
    assert not any("负债" in x for x in names(debt_ratio=0.8, ev=100.0, mcap=80.0, ebit=12.0))  # under two years' profit
    assert not any("负债" in x for x in names(debt_ratio=0.8, ev=70.0, mcap=80.0, ebit=-5.0))  # net cash: customers' prepayments
    assert not any("负债" in x for x in names(debt_ratio=0.9, fin_sector=True))  # a bank's or an insurer's debt is its business
    quiet = reasons.card(row(usual_profit=8.0, over=1.12, p_vol=0.2, c_vol=0.4, p_pg=0.1, c_pg=-0.05), "hold", "hk")
    assert quiet["risk"] == "没有突出的财务风险，和同行比最弱的是：利润同比下降（-5%）" and quiet["flags"] == ""


@pytest.mark.parametrize("kind, over, cut", [("buy", 1.075, "buy_at"), ("hold", 0.93, "sell_below"), ("sell", 0.90, "sell_below")])
def test_the_price_that_changes_the_rating(kind, over, cut):
    """The move told makes the potential return land on the line: the value moves with the price only by today's price's share."""
    r = row(over=over)
    x, _ = reasons.line(r, kind)
    after = r["share_today"] + (over - r["share_today"]) / (1 + x)
    assert after * (1 + r["cost"]) - 1 == pytest.approx(r[cut])


def test_a_sell_says_what_would_prove_it_wrong():
    said = reasons.card(row(over=0.8, cap0=140.0, ret_6m=0.5, est_now=1.2, est_90=1.0, p_pg=0.9, c_pg=0.3), "sell", "us")
    assert said["risk"].startswith("分析师 3 个月把盈利预测上调了 20%") and "半年涨了 50%" in said["risk"] and said["flags"] == ""
    assert "半年涨了" not in reasons.card(row(over=0.8, cap0=140.0, ret_6m=0.5), "sell", "cn")["risk"]  # momentum hasn't paid in China
    quiet = reasons.card(row(over=0.8, cap0=140.0, profit0=10.0, usual_profit=10.0, profit=0.71, sales=0.71), "sell", "cn")["risk"]
    assert quiet == "利润和销售额都比预计高 35% 左右，评级就会升为持有：做得到的话，是我们看错"


def test_a_sell_becomes_a_hold_at_the_rise_its_card_names():
    """九阳股份 on 2026-12-24: 165% more profit, said the card, and the rating would still have been 卖出."""
    t = market()
    t.loc["C5", ["cap0", "price"]] *= 1.6
    lines = (0.15, 0.0)
    r = valued(t, lines).loc["C5"].to_dict()
    more = int(re.search(r"高 (\d+)%", reasons.needed(r))[1]) / 100
    after = lambda x: valued(t.assign(**{c: t[c].where(t.index != "C5", t[c] * (1 + x)) for c in ("profit0", "profit_next0", "sales0", "sales_next0")}),
                             lines).loc["C5", "expected"]
    assert r["rating"] == "卖出" and after(more / 2) < 0 and after(more) == pytest.approx(0, abs=0.015)


def test_a_warning_is_never_a_strength_too():
    """高伟电子 on 2026-12-24: a swing of 51% was its strength (calm beside its peers) and its main risk."""
    calm = {"p_vol": 0.9, "c_vol": 0.51, "vol_1y": 0.51, "p_pg": 0.8, "c_pg": 0.2, "peers": "信息技术"}
    said = reasons.card(row(**calm), "buy", "hk")
    assert "股价一年波动 51%" in said["risk"] and "波动" not in said["points"]
    assert "股价波动比同行小（一年 30%）" in reasons.card(row(**calm | {"c_vol": 0.3, "vol_1y": 0.3}), "buy", "hk")["points"]
    high = {"p_roe": 0.9, "c_roe": 0.3, "p_ep": 0.9, "c_ep": 0.10, "p_pg": 0.8, "c_pg": 0.2}  # a profit at 2.5 times its usual
    assert reasons.card(row(**high, c_ep8=0.04), "buy", "hk")["points"] == "利润同比增长（+20%）"
    assert "ROE 高" in reasons.card(row(**high, c_ep8=0.09), "buy", "hk")["points"]
    loss = reasons.phrase(row(np_ttm=-1.0, c_pg=0.4, p_pg=0.8), "pg", "hk")
    assert loss == "最近业绩好于去年同期"  # a smaller loss is no 利润同比增长
