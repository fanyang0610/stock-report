"""Stage 44: the faults found in the US score's inputs (docs/PLAN.md, Status "Stage 44"; BACKTEST.md section 44): the
fiscal year of a 52/53-week year, the history's books (backtest/panel.us_books), and cash backing's scale."""

from datetime import date

import numpy as np
import pandas as pd
import pytest

from backtest import panel
from stockreport import history, signals


def annual(tmp_path, monkeypatch, rows: list[dict], splits: pd.DataFrame | None = None) -> None:
    pd.DataFrame(rows).to_csv(tmp_path / "us_annual.csv.gz", index=False, compression="gzip")
    (splits if splits is not None else pd.DataFrame(columns=["code", "date", "ratio"])).to_csv(
        tmp_path / "us_splits.csv.gz", index=False, compression="gzip")
    monkeypatch.setattr(history, "HISTORY", tmp_path)


def test_a_year_ending_in_early_january_is_the_year_before(tmp_path, monkeypatch):
    # JNJ's 52/53-week years: the one to 2017-01-01 shared "2017" with the one to 2017-12-31 and was dropped as its duplicate
    ends = ["2016-01-03", "2017-01-01", "2017-12-31", "2018-12-30"]
    annual(tmp_path, monkeypatch, [{"code": "JNJ", "fy_end": e, "filed": f"{int(e[:4]) + (e[5:7] == '12')}-02-20",
                                    "currency": "USD", "ni": 1.0} for e in ends])
    a = history.us_annual(date(2019, 6, 30))
    assert a["fy_end"].tolist() == ends and a["year"].tolist() == [2015, 2016, 2017, 2018]


def test_history_books_keep_negative_books_untagged_counts_and_mergers(tmp_path, monkeypatch):
    rows = []
    for y in range(2019, 2023):
        # MCD-like: buybacks took the book below 0 (history.us_books leaves such years out, for the P/B history)
        rows.append({"code": "NEG", "fy_end": f"{y}-12-31", "filed": f"{y + 1}-02-20", "currency": "USD", "ni": 5.0,
                     "equity": -2.0, "shares": 800.0 - 10 * (y - 2019), "dil_shares": 805.0})
        # META-like: no shares-outstanding tag, only the diluted weighted count
        rows.append({"code": "DIL", "fy_end": f"{y}-12-31", "filed": f"{y + 1}-02-20", "currency": "USD", "ni": 5.0,
                     "equity": 50.0, "shares": None, "dil_shares": 2800.0 - 50 * (y - 2019)})
        # a stock-paid merger in 2021 doubles the count: a real change, not a reason to drop the years before
        rows.append({"code": "MRG", "fy_end": f"{y}-12-31", "filed": f"{y + 1}-02-20", "currency": "USD", "ni": 5.0,
                     "equity": 50.0 * (1 + (y >= 2021)), "shares": 100.0 * (1 + (y >= 2021)), "dil_shares": None})
    splits = pd.DataFrame({"code": ["DIL"], "date": ["2022-06-01"], "ratio": [2.0]})  # a later 2-for-1 split
    annual(tmp_path, monkeypatch, rows, splits)
    snap = pd.DataFrame({"shares": [770.0, 5300.0, 200.0], "issuer": ["a", "b", "c"]}, index=["NEG", "DIL", "MRG"])
    b = panel.us_books(snap).set_index(["code", "year"])
    assert len(b) == 12  # every year of all three
    assert b.loc[("NEG", 2019), "units"] == pytest.approx(800 * 770 / 770)  # the latest count is today's
    assert b.loc[("DIL", 2019), "units"] == pytest.approx(2800 * 2 * 5300 / (2650 * 2))  # in today's split units
    assert b.loc[("MRG", 2019), "units"] == pytest.approx(100.0) and b.loc[("MRG", 2022), "units"] == pytest.approx(200.0)


def test_us_cash_backing_is_over_total_assets_cn_and_hk_over_revenue():
    df = pd.DataFrame({"financial": [False, False], "fin_sector": [False, False], "np_ttm": [10.0, 10.0], "ocf_ttm": [30.0, 30.0], "revenue_ttm": [1.0, 100.0],
                       "assets": [400.0, 400.0], "ocf_ytd": [30.0, 30.0], "np_ytd": [10.0, 10.0], "revenue_ytd": [1.0, 100.0],
                       "mcap": 1000.0, "bps": 1.0, "price": 1.0, "shares": 100.0, "mom_12_1": 0.0, "roe": 0.1,
                       "gp_ttm": 5.0},
                      index=["small revenue", "large revenue"])
    us = signals.components(df, "us")["cash"]
    assert us.tolist() == pytest.approx([0.05, 0.05])  # (30 - 10) / 400: the revenue doesn't enter
    cn = signals.components(df, "cn")["cash"]
    assert cn.tolist() == pytest.approx([20.0, 0.2])  # year to date, over the same months' revenue
    df.loc["large revenue", "assets"] = np.nan
    assert np.isnan(signals.components(df, "us")["cash"]["large revenue"])
