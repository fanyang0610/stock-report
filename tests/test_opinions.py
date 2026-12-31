"""What each broker last forecast (research/opinions.py), on small saved samples, and how those forecasts are read (valuation/dated.py;
docs/PLAN.md, "The method")."""

import os
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from stockreport.research import opinions
from stockreport.valuation import company, dated

PAGE = (Path(__file__).parent / "data" / "opinions_10jqka_300308_sample.html").read_text()
FX = {"USD": 1.0, "CNY": 7.0, "HKD": 7.8}
DAY = pd.Timestamp("2026-12-31")


def test_the_forecast_page_gives_each_brokers_profit_and_sales_with_its_day():
    t = opinions.china("300308", PAGE)
    last = t[t["firm"] == "国盛证券"]
    assert set(last["day"]) == {"2026-11-20"} and set(t["base"]) == {2025} and t["firm"].nunique() == 3
    assert last[["profit1", "profit3"]].max().tolist() == [345.75e8, 913.63e8] and last["sales2"].max() == 1890.62e8
    assert opinions.china("001248", "<title>x(001248)</title> 本年度暂无机构做出业绩预测").empty
    for broken in ("<html>请求过于频繁</html>", PAGE.replace("<td", "<div").replace("机构名称</th>", "机构名称</th>")):  # a refusal, a new layout: never "no brokers"
        with pytest.raises(RuntimeError):
            opinions.china("300308", broken)
    with pytest.raises(RuntimeError):  # its sales lists gone: they would leave the value unseen
        opinions.china("300308", PAGE.replace("营业收入(元)", "营收"))
    named = opinions.eastmoney([{"date": "2026-11-07", "broker": "1", "profit": {"2026": 17.5, "2027": 40.7, "2028": None}}])  # where that page names no broker
    assert named.loc[0, ["base", "profit1", "profit2"]].tolist() == [2025, 17.5, 40.7] and np.isnan(named.loc[0, "profit3"])


def test_a_hong_kong_brokers_latest_report_counts():
    row = lambda day, x: {"PUBLISH_DATE": f"{day} 00:00:00", "INFO_CODE": "1", "ORG_CODE": "7", "BASE_YEAR": "2025", "PNP_YEAR": 9, "PNP_YEAR1": x, "OI_YEAR": 100, "OI_YEAR1": None}
    t = opinions.hongkong([row("2026-08-01", 10), row("2026-11-01", 12)])
    assert len(t) == 1 and t.loc[0, ["day", "profit0", "profit1", "sales0"]].tolist() == ["2026-11-01", 9, 12, 100] and pd.isna(t.loc[0, "sales1"])


@pytest.fixture
def written(monkeypatch, tmp_path):
    """Writes a company's yearly accounts and its brokers' forecasts, and reads the latter."""
    monkeypatch.setattr(company, "folder", lambda m, c: tmp_path)

    def read(market, accounts, rows):
        pd.DataFrame([{"period": p, "months": 12, "revenue": r, "currency": cur} for p, r, cur in accounts]).to_csv(tmp_path / "statements.csv.gz", index=False)
        pd.DataFrame(rows).reindex(columns=opinions.COLUMNS).to_csv(tmp_path / "brokers.csv.gz", index=False)
        return dated.read(market, "1", FX, DAY)
    return read


def test_the_middle_of_the_recent_forecasts_is_read_and_no_old_one(written):
    accounts = [("2024-12-31", 90.0, "CNY"), ("2025-12-31", 100.0, "CNY")]
    one = lambda firm, day, p, base=2025: {"firm": firm, "day": day, "base": base, "profit1": p, "profit2": 2 * p, "profit3": 3 * p, "sales1": 70.0, "sales2": 140.0}
    rows = [one("a", "2026-12-01", 7.0), one("b", "2026-11-01", 14.0), one("c", "2026-10-20", 70.0), one("d", "2026-08-01", 700.0)]
    x = written("cn", accounts, rows)  # the fourth is over 90 days old, and three are not
    assert x["profit"] == pytest.approx([2.0, 4.0, 6.0]) and x["analysts"] == 3 and x["year"] == pd.Timestamp("2026-12-31") and x["within"] == 90
    assert x["spread"][0] == pytest.approx((0.5, 5.0)) and x["newest"] == pd.Timestamp("2026-12-01")
    assert written("cn", accounts, rows[3:])["profit"][0] == pytest.approx(100.0) and written("cn", accounts, [one("e", "2026-06-01", 7.0)]) == {}
    assert written("cn", accounts, [one("a", "2026-12-01", 7.0, 2024)])["profit"][0] == pytest.approx(2.0)  # last year's report: its second year is the coming one
    f = dated.instead(x, {"year": pd.Timestamp("2026-12-31"), "profit": [4.0, 4.0, 4.0], "before": [5.0, 4.0, 4.0], "deal": None})
    assert f["before"] == pytest.approx([2.5, 4.0, 6.0]) and f["sales"][2] == pytest.approx(20 * 1.48) and not f["own"] and f["to"] is None


def test_a_hong_kong_reports_year_and_currency_are_told_by_the_sales_it_quotes(written):
    accounts = [("2025-03-31", 100.0, "CNY"), ("2026-03-31", 130.0, "CNY")]
    one = lambda base, sales0, unit=1.0: {"firm": "a", "day": "2026-12-01", "base": base, "profit0": 10 * unit, "sales0": sales0, "profit1": 14 * unit, "profit2": 21 * unit, "sales1": 150.0, "sales2": 160.0}
    x = written("hk", accounts, [one(2025, 131.0)])  # calls the year to March 2026 by its first half
    assert x["year"] == pd.Timestamp("2027-03-31") and x["profit"][:2] == pytest.approx([2.0, 3.0]) and x["actual"] == pytest.approx(10 / 7)
    assert written("hk", accounts, [one(2026, 130 * 7.8 / 7, 7.8 / 7)])["profit"][0] == pytest.approx(2.0)  # in Hong Kong dollars
    assert written("hk", accounts, [one(2026, 200.0)]) == {} == written("hk", accounts, [one(2025, np.nan)])  # nothing fits, or tells the year
    assert written("hk", accounts, [one(2026, np.nan)])["profit"][0] == pytest.approx(2.0)


def test_a_source_that_stops_answering_is_named(monkeypatch, tmp_path):
    """Nobody named and no second answer is no company without brokers, and old tables show in the report's data note."""
    monkeypatch.setattr(opinions.http, "get", lambda url: type("Answer", (), {"content": "x(688347) 4 家机构".encode("gbk")}))
    with pytest.raises(RuntimeError):
        opinions.fetch("cn", "688347", DAY.date(), None)
    assert opinions.fetch("cn", "688347", DAY.date(), []).empty
    monkeypatch.setattr(company, "folder", lambda m, c: tmp_path / c)
    for i, age in enumerate((2, 12, 40)):
        (tmp_path / str(i)).mkdir()
        (tmp_path / str(i) / "brokers.csv.gz").touch()
        os.utime(tmp_path / str(i) / "brokers.csv.gz", (stamp := (DAY + pd.Timedelta(hours=12)).timestamp() - age * 86400, stamp))
    assert dated.silent("cn", DAY.date()) == ["券商盈利预测已 12 天未更新"] and dated.silent("us", (DAY - pd.Timedelta(days=5)).date()) == []
