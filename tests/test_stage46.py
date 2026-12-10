"""Stage 46: the alarm and its base case, the late filing, the latest results, and the research record's horizons."""

import json
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from stockreport import events
from stockreport.research import facts, judge, record

NVO = json.loads((Path(__file__).parent / "data/stage46_nvo.json").read_text())


def test_novos_base_case_is_next_years_earnings_at_todays_multiple():
    # stage 49 (b): the 12-month target is stage 46's base case; the multiple stays at today's (no measured convergence)
    v, price = NVO["valuation"], NVO["valuation"]["price"]
    b = judge.base("fast_grower", price, v, NVO["cons"] | {"eps0": 26.848}, NVO["dividend"])
    assert b["driver"] == "earnings" and b["growth"] == pytest.approx(-0.117, abs=0.005)  # next 12 months' EPS against the
    assert b["target"] == pytest.approx(price * (1 + b["growth"]))  # trailing (the consensus's basis): down, at today's P/E
    assert b["forward_now"] == pytest.approx(12.3, abs=0.1) and b["dividend_yield"] == pytest.approx(NVO["dividend"] / price)
    assert b["now"] == pytest.approx(v["pe_ttm"] * v["ttm"]["ni"] / v["shares"] / 26.848)  # the P/E on the growth's basis
    assert "today's multiple" in judge.base_line(b)


def test_the_alarm_is_twice_the_price_or_half_and_nothing_between():
    assert judge.extreme(2.0) and judge.extreme(0.5) and judge.extreme(2.41)
    assert not judge.extreme(1.9) and not judge.extreme(0.51) and not judge.extreme(None)


def test_a_bank_by_its_book_a_loss_maker_by_its_sales_an_asset_holder_by_neither():
    price = 100.0
    bank = {"ttm": {"ni": 12.0, "revenue": 90.0}, "shares": 1.0, "book_common": 100.0, "pb": 1.0, "pe_ttm": 8.0, "pe_fwd": 8.0,
            "div_yield": 0.04, "market_cap_report": 100.0, "ev": None, "fx_quote_to_report": 1.0}
    b = judge.base("bank", price, bank, {}, 4.0)
    assert b["driver"] == "book" and b["growth"] == pytest.approx(0.12 * (1 - 4.0 / 12.0)) and b["now"] == 1.0  # 12 earned, 4 paid
    loss = bank | {"ttm": {"ni": -5.0, "revenue": 50.0}, "ev": 80.0, "book_common": 20.0}
    b = judge.base("loss_making", price, loss, {"ntm_revenue": 70.0, "ntm_eps": None}, 0.0)
    assert b["driver"] == "sales" and b["growth"] == pytest.approx(0.4) and b["now"] == pytest.approx(1.6)
    assert b["target"] == pytest.approx(price + 80.0 * 0.4)  # EV/sales unchanged on next year's sales, net debt as it is
    b = judge.base("holding", price, loss | {"ttm": {"ni": None, "revenue": None}}, {}, 0.0)
    assert b["driver"] is None and b["target"] is None  # no driver: no 12-month target
    half = bank | {"ttm": {"ni": 25.0, "revenue": 1e3}}
    eps0 = 25.0 / half["shares"]  # the trailing EPS on the consensus's basis
    assert judge.base("ordinary", price, half, {"ntm_eps": eps0 / 2, "eps0": eps0}, 0.0)["target"] == pytest.approx(50.0)  # half the earnings
    assert judge.base("ordinary", price, half, {"ntm_eps": 12.5, "eps0": None}, 0.0)["target"] is None  # no figure on its
    # basis: no base case (stage 49c's second amendment: never reported profit against adjusted forecasts)


NVDA_FILINGS = [{"date": "2026-12-04", "kind": "risk", "title": "NT 10-Q: Late quarterly report notice"},
                {"date": "2026-11-17", "kind": "earnings", "title": "8-K: Results of operations; Item 9.01"},
                {"date": "2026-08-26", "kind": "earnings", "title": "10-Q: Quarterly report"}]
NVDA = {"market": "us", "latest": {"period": "2026-07-26", "notice": "2026-08-26"}, "consensus": {"next_earnings": []}}


def test_nvidia_of_2026_12_06_is_provisional_with_its_late_filing_named():
    p, late = judge.release(NVDA, NVDA_FILINGS, date(2026, 12, 6)), judge.late(NVDA, NVDA_FILINGS, date(2026, 12, 6))
    assert p["date"] == "2026-11-17" and late["title"].startswith("NT 10-Q") and late["days"] == 2
    # the 10-Q filed after the notice ends it; a results release (8-K 2.02) doesn't
    assert judge.late(NVDA, [{"date": "2026-12-09", "kind": "earnings", "title": "10-Q: Quarterly report"}] + NVDA_FILINGS, date(2026, 12, 10)) is None
    assert judge.late(NVDA, [{"date": "2026-12-05", "kind": "earnings", "title": "8-K: Results of operations"}] + NVDA_FILINGS, date(2026, 12, 6))
    assert judge.release(NVDA, [{"date": "2026-12-04", "kind": "earnings", "title": "关于延期披露年度报告的公告"}], date(2026, 12, 6)) is None  # a late notice isn't a release
    assert judge.late(NVDA | {"latest": {"period": "2026-10-25", "notice": "2026-12-09"}}, NVDA_FILINGS, date(2026, 12, 10)) is None  # the statements are the filed report


@pytest.mark.parametrize("market, title, late", [
    ("us", "NT 10-K: Late annual report notice", True), ("us", "10-K: Annual report", False),
    ("cn", "关于延期披露2025年度报告及2026年第一季度报告的公告", True), ("cn", "关于无法按期披露年度报告的提示性公告", True), ("cn", "2026年三季度报告", False),
    ("hk", "延遲刊發全年業績公告", True), ("hk", "延遲刊發截至二零二六年六月三十日止年度之全年業績", True), ("hk", "全年業績公告延遲刊發及暫停買賣", True), ("hk", "全年業績公佈", False)])
def test_a_late_notice_is_read_from_the_title_only(market, title, late):
    assert events.is_late(market, title) is late


def test_cn_notice_ends_with_the_report():
    f = {"market": "cn", "latest": {}}
    notice = {"date": "2026-04-29", "kind": "earnings", "title": "关于延期披露2025年度报告及2026年第一季度报告的公告"}
    assert judge.late(f, [notice], date(2026, 4, 30))["date"] == "2026-04-29"
    assert judge.late(f, [notice, {"date": "2026-04-30", "kind": "earnings", "title": "2025年年度报告"}], date(2026, 4, 30)) is None


def test_the_released_quarter_replaces_the_trailing_figures_not_the_cash_flows(monkeypatch, tmp_path):
    last = {"period": "2026-07-26", "revenue": 302.97e9, "ni": 192.88e9, "op_income": 197.579e9, "ocf": 130e9, "capex": 6e9}
    quarters = [("2025-10-31", 57.006e9), ("2026-01-31", 68.127e9), ("2026-04-30", 81.615e9), ("2026-07-31", 96.221e9)]
    trailing = {"period": "2026-10-31", "currency": "USD", "revenue": 361.808e9, "ni": 226.257e9, "op_income": 239.09e9, "quarters": quarters}
    monkeypatch.setattr(facts, "folder", lambda m, c: tmp_path)
    monkeypatch.setattr(facts, "optional", lambda *a: trailing)
    new = {"date": "2026-11-17", "period": "2026-07-26"}
    r = facts.latest_results("us", "NVDA", {"latest": last}, new, date(2026, 12, 6))
    assert r["values"]["revenue"] - last["revenue"] + quarters[0][1] == pytest.approx(115.845e9, rel=1e-3)  # the quarter: $115.8bn
    assert r["doubt"] == ["ocf", "capex", "da"] and r["date"] == "2026-11-17"
    assert facts.latest_results("us", "NVDA", {"latest": last}, None, date(2026, 12, 6)) is None  # no release: the filed figures
    off = [(d, v * 0.5) for d, v in quarters]  # a series that isn't SEC's basis
    monkeypatch.setattr(facts, "optional", lambda *a: trailing | {"quarters": off})
    assert facts.latest_results("us", "NVDA", {"latest": last}, new, date(2026, 12, 6)) is None
    assert facts.latest_results("hk", "00700", {"latest": last}, new, date(2026, 12, 6)) is None  # US only


def test_the_record_scores_each_horizon_and_the_forecast_year(monkeypatch, tmp_path):
    monkeypatch.setattr(record, "LOG", tmp_path / "log.csv")
    days = pd.date_range("2025-11-03", "2026-12-04", freq="B").strftime("%Y-%m-%d")
    price = pd.Series([100.0 + i * 0.1 for i in range(len(days))])  # up about 0.1 a day
    stock = pd.DataFrame({"date": days, "close": price.values, "prev_close": price.shift(1).fillna(100.0).values})
    fund = pd.DataFrame({"date": days, "close": 1.0, "prev_close": 1.0})
    charts = {"AAPL": (stock, None), "SPY": (fund, None)}
    monkeypatch.setattr(record.yahoo, "chart", lambda http, job: charts[job[0]])
    monkeypatch.setattr(record.yahoo, "make_http", lambda: None)
    monkeypatch.setattr(record.sources, "symbol", lambda m, c: c)
    annual = pd.DataFrame([{"period": "2026-09-30", "currency": "USD", "revenue": 440e9, "eps": 7.2}])
    monkeypatch.setattr(record.sources, "annual", lambda m, c: annual)
    base = {"market": "us", "code": "AAPL", "name": "Apple", "rating": "买入", "price": 100.0, "currency": "USD", "target": 130.0,
            "expected_return": 0.32, "market_return": 0.08, "forecast_year": {"year": 2026, "eps": 8.0, "eps_currency": "USD", "revenue": 400e9,
                                                                                "revenue_currency": "USD"},
            "alarm": {"x": 1}, "late": None, "provisional": {"date": "2026-11-17"}}
    record.add(base, date(2025, 11, 10))
    row = record.load().iloc[0]
    assert (row["alarm"], row["late"], row["provisional"], row["cons_year"]) == (1, 0, 1, 2026)
    assert record.due(row.to_dict(), date(2026, 2, 1)) == []  # not three months yet
    assert record.due(row.to_dict(), date(2026, 5, 20)) == [3, 6]
    df = record.settle(date(2026, 12, 4))
    r = df.iloc[0]
    assert r["end_3"] == "2026-02-10" and r["end_6"] == "2026-05-08"  # a Sunday: the last close before it and r["end"] == "2026-11-10"
    assert 0 < r["stock_3"] < r["stock_6"] < r["stock_return"] and r["fund_3"] == 0.0
    assert r["eps_error"] == pytest.approx(7.2 / 8.0 - 1) and r["revenue_error"] == pytest.approx(440 / 400 - 1)
    text = record.show(date(2026, 12, 4))
    assert "matured: 3 months 1, 6 months 1, 12 months 1" in text and "Nothing is proven until enough have matured" in text
    assert "target's path closer than an unchanged price in" in text and "consensus EPS against the filed year: 1 scored" in text
    assert "满 3 个月 1 份" in record.back_page(date(2026, 12, 4)) and "还没有证明" in record.back_page(date(2026, 12, 4))
