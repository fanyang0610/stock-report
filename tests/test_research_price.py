"""Stage 32 (D1, D3, D4): the price with its own date, the results refetch, and the labels and warnings."""

from datetime import date

import pytest

from stockreport.research import compare, facts, rating, report, sheet, sources

DAY = "2026-11-27"  # the markets' last trading day before the reports of Sunday 2026-11-29


def bars(price, day="2026-11-20"):
    return {"source": "Yahoo", "price": price, "date": day}


def tencent(price, stamp, volume=1e6, prev=None):
    return {"source": "Tencent", "price": price, "date": sources.quote_date(stamp),
            "traded": not (volume == 0 and price == prev)}


def test_quote_dates_in_the_three_markets():
    assert sources.quote_date("20261127161452") == DAY  # CN
    assert sources.quote_date("2026/11/27 16:09:04") == DAY  # HK
    assert sources.quote_date("2026-11-27 13:00:01") == DAY  # US
    assert sources.quote_date("") is None and sources.quote_date(None) is None


def test_nvidia_takes_the_newer_quote():
    """NVIDIA, 2026-11-29: Yahoo's bars ended 11-20 at 125.53 (its blocks), Tencent's quote was 150.49 of 11-27."""
    q = sheet.price_choice([bars(125.53), tencent(150.49, "2026-11-27 13:00:01")], DAY, [], "2026-11-20")
    assert (q["price"], q["date"], q["source"], q["problem"], q["suspended"]) == (150.49, DAY, "Tencent", None, False)
    assert q["gaps"] == []  # different days are not two sources of one price


def test_688795_dates_its_price_and_its_bars_apart():
    """688795: Eastmoney's 305.00 of 11-27 was printed beside the bars' date, 11-20 (270.50)."""
    q = sheet.price_choice([{"source": "Eastmoney", "price": 305.0, "date": DAY}, bars(270.5),
                            tencent(305.0, "20261127161452")], DAY, [], "2026-11-20")
    assert (q["price"], q["date"], q["source"], q["problem"]) == (305.0, DAY, "Eastmoney", None)
    assert q["gaps"][0]["status"] == "agree"
    f = {"quote": q, "price": {"date": "2026-11-20"}}
    assert compare.price_date(f) == DAY and compare.bars_note(f) == "截至 2026-11-20"


def test_a_same_day_conflict_gives_no_rating():
    q = sheet.price_choice([bars(100.0, DAY), tencent(120.0, "2026-11-27 16:00:01")], DAY, [], DAY)
    assert "相差 20.0%" in q["problem"]
    assert rating.flags({"quote": q, "market": "us", "code": "X"})[0] == "不评级"


def test_an_old_price_gives_no_rating():
    q = sheet.price_choice([bars(100.0), tencent(100.0, "2026-11-20 16:00:01")], DAY, [], "2026-11-20")
    assert q["problem"].startswith("最新价格是 2026-11-20 的，早于市场最近的交易日 2026-11-27") and not q["suspended"]


def test_a_suspended_stock_keeps_its_last_trade():
    """停牌: Tencent's quote has no volume at the previous close (a-stock-data's test)."""
    q = sheet.price_choice([bars(52.3), tencent(52.3, "20261127150000", volume=0, prev=52.3)], DAY, [], "2026-11-20")
    assert (q["price"], q["date"], q["suspended"], q["problem"]) == (52.3, "2026-11-20", True, None)
    assert compare.price_date({"quote": q, "price": {"date": "2026-11-20"}}) == "停牌，最后交易日 2026-11-20"


def test_a_split_after_the_bars_is_neither_a_conflict_nor_a_fall():
    """10 送 10 on 11-24, after the bars' last day: the price halves, the bars' levels are restated."""
    q = sheet.price_choice([{"source": "Eastmoney", "price": 205.0, "date": DAY}, bars(400.0)], DAY,
                           [("2026-11-24", 2.0), ("2021-07-20", 4.0)], "2026-11-20")
    assert (q["price"], q["problem"], q["split"]) == (205.0, None, 2.0)


def test_the_quote_check_compares_only_the_same_day():
    out = sheet.quote_check({"price": 150.49, "mcap": 1, "date": DAY}, {"price": 125.0, "date": "2026-11-20"})
    assert out["price"]["status"] == "different dates"


def test_results_after_the_statements_refetch_them(monkeypatch):
    """NVIDIA's results of 11-17 were in its filings while its figures ended 2026-07-26 (filed 08-26)."""
    g = {"latest": {"period": "2026-07-26", "notice": "2026-08-26"}, "street": {"next_earnings": []},
         "filings": [{"date": "2026-11-17", "kind": "earnings", "title": "8-K: Results of operations; Item 9.01"}]}
    assert facts.results("us", g, date(2026, 11, 29))["date"] == "2026-11-17"
    assert facts.results("us", g | {"filings": []}, date(2026, 11, 29)) is None
    calls = []

    def gather(market, code, today, renew=False):
        calls.append(renew)
        if renew:
            raise StopIteration  # the refetch was asked for; the rest of the build isn't this test's
        return g
    monkeypatch.setattr(facts, "gather", gather)
    monkeypatch.setattr(facts, "fresh", lambda path, days: False)
    with pytest.raises(StopIteration):
        facts.build("us", "NVDA", date(2026, 11, 29))
    assert calls == [False, True]


def test_the_margin_shown_is_the_one_used():
    """NVIDIA's DCF of 2026-11-29: 53.5% from year 10, moving towards its 8-year median of 34.9%."""
    path = {"margin": [0.586, 0.56, 0.535], "target_margin": 0.3489, "margin_source": "own 8-year median",
            "margin_gap": 0.2371, "margin_spell": 3}
    assert compare.long_margin(path) == 0.535
    assert compare.margin_words(path) == "趋向自身 8 年中位数 34.9%；最近 12 个月的利润率比它高 23.7 个百分点，已持续 3 年以上，按同类差距的历史速度收窄"


def test_one_analysts_target_is_not_a_consensus():
    """688795: Yahoo's 904.48 from one analyst (mean = high = low); Eastmoney gives no mean."""
    f = {"consensus": {"target_mean": None, "analysts": 11, "target_yahoo": 904.48, "analysts_yahoo": 1},
         "street": {"target_moves_6m": [{"date": "2026-10-30", "target": 904.48}]}}
    assert rating.street_target(f) == (None, {"target": 904.48, "analysts": 1, "date": "2026-10-30"})
    assert report.few_name({"analysts": 1}) == "一位分析师"
    nasdaq = {"consensus": {"target_mean": 232.59, "analysts": 18, "target_yahoo": 250.0, "analysts_yahoo": 2}}
    assert rating.street_target(nasdaq) == (232.59, None)


def test_the_ranking_says_where_a_part_has_no_measured_skill():
    e = {"weights": {"score": 0.029, "gap": 0.023}, "at": {"score": 0.8, "gap": 0.95}, "parts": {"score": 0.0087, "gap": 0.0104},
         "scored": True}
    us = compare.parts_line({"market": "us", "gap": 4.76, "estimate": e})
    assert "现价的 4.76 倍，差距大于 95% 的成分股" in us and us.endswith("所以美股的排名把握最小")
    assert "把握最小" not in compare.parts_line({"market": "cn", "gap": 4.76, "estimate": e})


def test_page_one_leads_with_what_the_price_needs():
    # stage 42b: the warnings of stages 32-42b went; the measured reliability line is on the back page
    needs = {"reverse": {"needs": [{"multiple": 5.0, "margin": 0.3, "share": 0.02}]}}
    growth = compare.lead({"type": "fast_grower", "main": "dcf", "methods": {}} | needs)
    assert len(growth) == 1 and growth[0].startswith("现价需要：10 年后营收")
    assert compare.lead({"type": "loss_making"}) == [] and compare.lead({"type": "ordinary", "main": "dcf"}) == []
    assert "第 49 节" in compare.RELIABILITY and "一年内看不出" in compare.RELIABILITY
