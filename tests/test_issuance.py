"""Net share issuance (docs/archive/STAGES-1-30.md, stage 30): the measure (signals.issuance), each market's counts on saved samples
(history.us_counts, history.hk_counts; CN's daily totals in universe.cn_issuance), and the quality family's members."""

from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from stockreport import history, signals
from stockreport import universe as uni
from stockreport.fetch import yahoo

DATA = Path(__file__).parent / "data"


def test_quality_is_profitability_cash_backing_the_8_year_roa_low_volatility_and_net_issuance():
    for market, prof in (("cn", "roe"), ("hk", "roe"), ("us", "gpa")):
        assert signals.FAMILIES["quality"][market] == [prof, "cash", "prof8", "vol", "iss"]
    used = {c for fam in signals.FAMILIES.values() for parts in fam.values() for c in parts}
    assert not used & {"gm8", "debt", "roa5"}  # no published premium (Hsu, Kalesnik and Kose 2019)
    assert "iss" in signals.LOWER_IS_BETTER


def test_issuance_takes_out_splits_and_bonus_shares():
    # CATL: 2,440,471,007 shares on 2022-10-31, 4,397,223,887 on 2023-10-31, a 10-for-8 bonus issue (转增) between
    counts = pd.DataFrame({"shares": [4397223887.0, 1.0], "before": [2440471007.0, np.nan], "since": "2022-10-31"},
                          index=["300750", "X"])
    bonus = pd.DataFrame({"code": ["300750", "300750"], "date": ["2022-07-01", "2023-04-24"], "ratio": [1.5, 1.8]})
    iss = signals.issuance(counts, bonus, exact=True)  # exact: only the bonus after the earlier count
    assert iss["300750"] == pytest.approx(np.log(4397223887 / (2440471007 * 1.8))) and abs(iss["300750"]) < 0.002
    assert np.isnan(iss["X"])
    # a report count restated for a later split, or not: the closest of 1 and the consecutive splits' products
    counts = pd.DataFrame({"shares": [24.643e9, 24.643e9, 2.2e9], "before": [2.466e9, 24.66e9, 1.0e9],
                           "since": "2023-01-29"}, index=["A", "B", "C"])
    splits = pd.DataFrame({"code": ["A", "B", "C"], "date": "2024-06-10", "ratio": 10.0})
    iss = signals.issuance(counts, splits)
    assert iss["A"] == pytest.approx(np.log(24.643 / 24.66)) and iss["B"] == pytest.approx(iss["A"])
    assert iss["C"] == pytest.approx(np.log(2.2))  # a 120% issuance is nearer 1 than 10: kept


def history_dir(tmp_path, monkeypatch, files: dict[str, pd.DataFrame]) -> None:
    for name, table in files.items():
        table.to_csv(tmp_path / f"{name}.csv.gz", index=False, compression="gzip")
    monkeypatch.setattr(history, "HISTORY", tmp_path)


def test_us_counts_on_a_saved_sample(tmp_path, monkeypatch):
    annual = pd.read_csv(DATA / "us_year_end_shares_sample.csv", dtype=str)
    months = pd.DataFrame({"code": ["AAPL", "NVDA", "PKG", "RAL"], "month": ["2015-10", "2015-10", "2015-10", "2025-06"],
                           "close": 1.0, "ret": 0.0})
    splits = pd.DataFrame({"code": ["NVDA", "NVDA"], "date": ["2021-07-20", "2024-06-10"], "ratio": [4.0, 10.0]})
    history_dir(tmp_path, monkeypatch, {"us_annual": annual, "us_monthly": months, "us_splits": splits})
    now = history.issuance("us", "2026-11-29")
    assert now["AAPL"] == pytest.approx(np.log(14532260000 / 14773260000), abs=1e-4)  # buybacks: −1.6%
    assert now["NVDA"] == pytest.approx(np.log(24.304 / 24.477), abs=1e-4)
    annual.loc[annual["code"] == "AAPL", "shares"] = [None] + [str(x) for x in annual.loc[annual["code"] == "AAPL", "shares"][1:]]
    history_dir(tmp_path, monkeypatch, {"us_annual": annual})  # FY2022 without a year-end count: still one pair
    assert history.issuance("us", "2026-11-29")["AAPL"] == pytest.approx(np.log(14532260000 / 14773260000), abs=1e-4)
    assert history.issuance("us", "2024-01-01")["AAPL"] == pytest.approx(np.log(15812547 / 16325819), abs=1e-4)
    assert now["PKG"] == pytest.approx(np.log(89.6 / 89.5), abs=1e-4)  # FY2025's 89bn: a units slip; the diluted average
    assert "RAL" not in now.dropna()  # its FY2024 count: Fortive's 100 shares before the spin-off
    then = history.issuance("us", "2024-03-01")  # FY2024's count is in post-split units, FY2023's not
    assert then["NVDA"] == pytest.approx(np.log(24.643 / 24.66), abs=1e-4)


def test_hk_counts_on_a_saved_sample(tmp_path, monkeypatch):
    results = pd.read_csv(DATA / "hk_eps_sample.csv", dtype=str)
    small = pd.DataFrame({"code": "X", "period": ["2025-06-30", "2026-06-30"], "start": ["2025-01-01", "2026-01-01"],
                          "date_type": "002", "np": [1.2e9, 1.3e9], "eps": [0.12, 0.13]})  # half a cent is ~4% of the count
    months = pd.DataFrame({"code": ["00700", "01211", "X"], "month": "2015-10", "close": 1.0, "ret": 0.0})
    splits = pd.DataFrame({"code": ["01211"], "date": ["2025-06-10"], "ratio": [3.0]})
    history_dir(tmp_path, monkeypatch, {"hk_results": pd.concat([results, small]), "hk_monthly": months,
                                        "hk_splits": splits})
    pd.DataFrame({"code": ["00700", "01211", "X"], "report_currency": "CNY"}).to_csv(tmp_path / "cons.csv", index=False)
    monkeypatch.setattr(yahoo, "CONSENSUS", tmp_path / "cons.csv")
    pd.DataFrame({"date": ["2015-01-02"], "currency": ["HKD"], "close": [0.8]}).to_csv(tmp_path / "fx.csv", index=False)
    monkeypatch.setattr(yahoo, "FX_CNY", tmp_path / "fx.csv")
    now = history.issuance("hk", "2026-11-29")
    tencent = (114115e6 / 12.639) / (103449e6 / 11.367)  # the 2026 interim's EPS denominator against 2025's: buybacks
    assert now["00700"] == pytest.approx(np.log(tencent), abs=1e-4) and now["00700"] < -0.007
    assert abs(now["01211"]) < 0.01 and "X" not in now.dropna()
    then = history.issuance("hk", "2024-10-01")  # BYD's 2024 interim is restated for the 2025 split, 2023's not
    assert then["01211"] == pytest.approx(np.log((13631.26 / 1.56) / (10954.14 / 3.77) / 3), abs=1e-4)


def test_cn_issuance_from_the_counts_a_year_apart(tmp_path, monkeypatch):
    fund = tmp_path / "fundamentals"
    fund.mkdir()
    pd.DataFrame({"code": ["300750", "600519"], "ex_date": ["2026-04-24", "2026-06-20"], "dps": [1.0, 27.0],
                  "bonus": [0.8, 0.0]}).to_csv(fund / "cn_dividends.csv.gz", index=False, compression="gzip")
    monkeypatch.setattr(uni, "DATA", tmp_path)
    ago = pd.DataFrame({"date": "2025-11-27", "code": ["300750", "600519"], "shares": [2.5e9, 1.256e9]})
    iss = uni.cn_issuance(pd.Series({"300750": 4.5e9, "600519": 1.250e9, "000001": 1e9}), ago, date(2026, 11, 29))
    assert iss["300750"] == pytest.approx(0.0) and iss["600519"] == pytest.approx(np.log(1.250 / 1.256))
    assert np.isnan(iss["000001"])
