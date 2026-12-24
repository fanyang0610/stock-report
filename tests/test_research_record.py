"""The research record (research/record.py): what each horizon and the forecast year settle."""

from datetime import date

import pandas as pd
import pytest

from stockreport.research import record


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
            "place": 0.62, "late": None, "provisional": {"date": "2026-11-17"}}
    record.add(base, date(2025, 11, 10))
    row = record.load().iloc[0]
    assert (row["place"], row["late"], row["provisional"], row["cons_year"]) == (0.62, 0, 1, 2026)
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
