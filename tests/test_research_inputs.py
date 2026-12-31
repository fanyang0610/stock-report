"""The forecast inputs. Fresh forecasts, the rest of the year's check, the twelve-month windows, the closest
profitable companies and a missing operating income."""


from datetime import date
import pandas as pd

import pytest

from stockreport.fetch import sec
from stockreport.research import accounts, cn, compare, facts, gather, sources, timing


def test_what_is_reported_of_the_year():
    row = lambda p, m, r: {"period": p, "months": m, "revenue": r, "ni": r / 10}
    st = pd.DataFrame([row("2025-06-30", 6, 40.0), row("2025-09-30", 9, 70.0), row("2025-12-31", 12, 100.0),
                       row("2026-03-31", 3, 20.0), row("2026-06-30", 6, 50.0), row("2026-09-30", 9, 90.0)])
    assert accounts.progress(st) == {"period": "2026-09-30", "months": 9, "revenue": 90.0, "ni": 9.0, "step": 40.0,
                                  "step_months": 3, "prior": 70.0, "year": 100.0}
    half = accounts.progress(st[st["months"].isin([6, 12])])  # a half-year reporter: one step of six months
    assert (half["step"], half["step_months"], half["prior"]) == (50.0, 6, 40.0)
    assert accounts.progress(st[st["months"] == 12]) is None
    vals = {("2025-01-01", "2025-12-31"): 100.0, ("2025-01-01", "2025-09-30"): 70.0, ("2026-01-01", "2026-09-30"): 90.0,
            ("2026-07-01", "2026-09-30"): 40.0}
    assert sec.year_to_date(vals, "2026-09-30") == {"revenue": 90.0, "months": 9, "step": 40.0, "step_months": 3,
                                                    "prior": 70.0, "year": 100.0}
    assert sec.year_to_date(vals, "2025-12-31") is None
    quarters = [["2025-03-31", 8.0], ["2026-03-31", 10.0], ["2026-06-30", 12.0]]
    got = facts.yahoo_progress({"period": "2026-06-30", "quarters": quarters}, "2025-12-31", 40.0)
    assert (got["months"], got["revenue"], got["step"], got["prior"]) == (6, 22.0, 12.0, None)  # a quarter a year earlier missing
    assert facts.yahoo_progress({"period": "2026-06-30", "quarters": quarters[2:]}, "2025-12-31", 40.0) is None


def test_the_day_of_the_latest_results():
    assert facts.results_day({"period": "2026-09-30", "notice": "2026-10-29"}, [], None) == "2026-10-29"
    assert facts.results_day({"period": "2026-09-30", "notice": "2026-10-29"}, [], {"date": "2026-11-20"}) == "2026-11-20"
    filings = [{"date": "2026-11-12", "kind": "earnings", "title": "季度業績公佈"}, {"date": "2026-10-30", "kind": "earnings", "title": "董事會會議日期"}]
    assert facts.results_day({"period": "2026-09-30", "notice": float("nan")}, filings, None) == "2026-11-12"


def test_the_brokers_rows():
    row = {"PUBLISH_DATE": "2026-11-03 00:00:00", "ORG_CODE": "10004938", "ORG_NAME_ABBR": "国盛证券", "YEAR1": 2025, "YEAR_MARK1": "A",
           "EPS1": -2.13, "YEAR2": 2026, "YEAR_MARK2": "E", "EPS2": -0.23, "PARENT_NETPROFIT2": -109000000,
           "YEAR3": 2027, "YEAR_MARK3": "E", "EPS3": 2.36, "PARENT_NETPROFIT3": 1107000000}
    assert cn.broker_rows([row]) == [{"date": "2026-11-03", "broker": "10004938", "name": "国盛证券", "eps": {"2026": -0.23, "2027": 2.36},
                                      "profit": {"2026": -109000000.0, "2027": 1107000000.0}}]


def test_an_empty_cache_isnt_refetched_for_a_field_it_never_has(tmp_path):
    for name, text, again in (("a", "{}", False), ("b", '{"period": "x"}', True), ("c", '{"progress": null}', False)):
        (tmp_path / f"{name}.json").write_text(text)
        assert gather.predates(tmp_path / f"{name}.json", "progress") is again  # a 20-F filer's latest.json is {}


def test_the_forecast_table_shows_the_years_the_value_read():
    years = [{"year": y, "sales": s, "profit": p, "said_sales": s, "said_profit": 2 * p, "own": own, "own_sales": own} for y, s, p, own in ((2026, 100.0, 10.0, False), (2027, 120.0, 12.0, False), (2028, 139.2, -1.0, True))]
    f = {"consensus": {"source": "Yahoo", "currency": "USD", "freshness": {"status": "few", "since": "2026-10-29", "fresh": 2, "brokers": 9}}}
    got = compare.forecast(f, {"forecast": years, "analysts": 11, "counted": {"base": 9.0, "lost": [0.0, 0.0], "within": None}})
    assert [y["sales_growth"] for y in got["rows"]] == [None, pytest.approx(0.2), pytest.approx(0.16)]
    assert "增长计入一半" in got["notes"][0] and "取 11 位分析师的均值" in got["notes"][1] and "2 家券商更新了预测（可查日期的共 9 家）" in got["notes"][2] and "前一年增速的八成" in got["notes"][3]
    dated = compare.forecast(f, {"forecast": years, "analysts": 3, "counted": {"base": 9.0, "lost": [0.125, 0.25], "within": 90, "newest": "2026-10-01"}})["notes"]
    assert "扣减约 12% 和 25%" in dated[1] and dated[2] == "分析师预测取近 90 天内 3 家券商最新预测的中位数，均早于最近一次业绩（2026-10-29），时效性较弱。"


def test_yahoos_quarters_are_kept_for_the_windows():
    v = lambda d, x: {"asOfDate": d, "reportedValue": {"raw": x}, "currencyCode": "USD"}
    item = lambda n, *xs: {"meta": {"type": [n]}, n: list(xs)}
    got = sources.parse_trailing({"timeseries": {"result": [
        item("trailing" + sources.SECOND["ni"], v("2026-06-30", 9.0)),
        item("quarterly" + sources.SECOND["revenue"], v("2026-03-31", 10.0), v("2026-06-30", 12.0))]}})
    assert got["quarters"] == [("2026-03-31", 10.0), ("2026-06-30", 12.0)]


def test_a_subsidiarys_report_is_not_the_companys_results():
    filed = [{"date": "2026-10-22", "kind": "earnings", "title": "海外監管公告 – 中信特鋼集團股份有限公司關於2026年第三季度報告"},
             {"date": "2026-10-26", "kind": "earnings", "title": "公告 - 中信証券股份有限公司二零二六年第三季度業績報告"},
             {"date": "2026-08-28", "kind": "earnings", "title": "截至2026年6月30日止六個月業績公告"}]
    assert timing.own(filed, "hk", False) == filed[2:] and timing.own(filed, "hk", True) == timing.own(filed, "cn", False) == filed


def test_the_released_quarter_replaces_the_trailing_figures_not_the_cash_flows(monkeypatch, tmp_path):
    last = {"period": "2026-07-26", "revenue": 302.97e9, "ni": 192.88e9, "op_income": 197.579e9, "ocf": 130e9, "capex": 6e9}
    quarters = [("2025-10-31", 57.006e9), ("2026-01-31", 68.127e9), ("2026-04-30", 81.615e9), ("2026-07-31", 96.221e9)]
    trailing = {"period": "2026-10-31", "currency": "USD", "revenue": 361.808e9, "ni": 226.257e9, "op_income": 239.09e9, "quarters": quarters}
    monkeypatch.setattr(gather, "folder", lambda m, c: tmp_path)
    monkeypatch.setattr(gather, "optional", lambda *a: trailing)
    new = {"date": "2026-11-17", "period": "2026-07-26"}
    r = gather.latest_results("us", "NVDA", {"latest": last}, new, date(2026, 12, 6))
    assert r["values"]["revenue"] - last["revenue"] + quarters[0][1] == pytest.approx(115.845e9, rel=1e-3)  # the quarter: $115.8bn
    assert r["doubt"] == ["ocf", "capex", "da"] and r["date"] == "2026-11-17"
    assert gather.latest_results("us", "NVDA", {"latest": last}, None, date(2026, 12, 6)) is None  # no release: the filed figures
    off = [(d, v * 0.5) for d, v in quarters]  # a series that isn't SEC's basis
    monkeypatch.setattr(gather, "optional", lambda *a: trailing | {"quarters": off})
    assert gather.latest_results("us", "NVDA", {"latest": last}, new, date(2026, 12, 6)) is None
    assert gather.latest_results("hk", "00700", {"latest": last}, new, date(2026, 12, 6)) is None  # US only


def test_a_report_asks_for_the_price_of_the_moment(monkeypatch, tmp_path):
    from stockreport import research
    from stockreport.research import sources
    quotes, bars = [{"price": 10.0, "date": "2026-12-11"}, {"price": 11.0, "date": "2026-12-14"}, {"price": 12.0, "date": "2026-12-14"}], []
    monkeypatch.setattr(gather, "folder", lambda m, c: tmp_path)
    monkeypatch.setattr(sources, "tencent", lambda m, c: quotes.pop(0))
    monkeypatch.setattr(gather, "prices", lambda f, m, c, t, age: bars.append(age) or {})
    monkeypatch.setattr(gather, "inputs", lambda *a: {})
    monkeypatch.setattr(gather, "cached", lambda p, age, make: research.cached(p, age, make) if p.name == "tencent.json" else None)
    monkeypatch.setattr(gather, "optional", lambda *a: None)
    ask = lambda: gather.gather("hk", "00148", date.today())["tencent"]["price"]
    # before the open, at midday (the same calendar day, a new trading day: the bars anew too), after the close, and with
    # the source down: the saved one
    assert [ask(), ask(), ask(), ask()] == [10.0, 11.0, 12.0, 12.0] and bars == [0, -1, 0, 0]
