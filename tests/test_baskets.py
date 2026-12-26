"""The 预期 figures (baskets.py, expectations.py): the typical name, the block-bootstrap interval, the words that follow
it, the comparisons of one rating, and `track` reading finished cohorts the same way."""

import json

import numpy as np
import pandas as pd
import pytest

from stockreport import baskets, expectations, track


def months(values) -> pd.Series:
    return pd.Series(values, index=[str(p) for p in pd.period_range("2019-01", periods=len(values), freq="M")])


def test_typical_name_is_the_weighted_median():
    v = pd.Series([0.1, 0.5, 0.2, 0.9], index=list("abcd"))
    assert baskets.median(v, pd.Series(0.25, index=v.index)) == pytest.approx(v.median())
    assert baskets.median(v, pd.Series([0.25, 0.25, 0.25, 0.25], index=v.index).iloc[:3]) == pytest.approx(0.2)
    assert baskets.median(v, pd.Series([0.1, 0.1, 0.7, 0.1], index=v.index)) == pytest.approx(0.2)  # most money in c
    assert np.isnan(baskets.median(v, pd.Series({"z": 1.0})))  # no price


def test_interval_needs_two_blocks_and_sets_the_words():
    assert baskets.interval(months([0.01] * (2 * baskets.BLOCK - 1))) is None
    assert baskets.figure(months([0.01] * 20))["lo"] is None and baskets.verdict(baskets.figure(months([0.01] * 20))) == "unproven"
    steady = baskets.figure(months([0.01, 0.03] * 40))
    assert steady["lo"] > 0 and baskets.verdict(steady) == "above" and steady["ahead"] == 1.0 and steady["n"] == 80
    assert baskets.verdict(baskets.figure(months([-0.01, -0.03] * 40))) == "below"
    # two regimes of 40 months, +10% then -8%: the mean is above zero, but whole blocks of one sign can't say so
    regimes = baskets.figure(months([0.10] * 40 + [-0.08] * 40))
    assert regimes["mean"] == pytest.approx(0.01) and regimes["lo"] < 0 < regimes["hi"] and baskets.verdict(regimes) == "unproven"
    assert baskets.interval(months([0.10] * 40 + [-0.08] * 40)) == baskets.interval(months([0.10] * 40 + [-0.08] * 40))


def test_one_rating_against_its_basket_then_the_fund():
    t = pd.DataFrame({"list": [0.10, 0.00], "basket": [0.04, 0.02], "group": [0.06, 0.02], "fund": [0.01, 0.01],
                      "list_mid": [0.03, 0.01], "basket_mid": [0.02, 0.04], "group_mid": [0.02, 0.04]},
                     index=["2019-02", "2019-01"])
    c = baskets.compare(t)
    assert c["basket"]["mean"] == pytest.approx(0.02) and c["basket"]["ahead"] == 0.5
    assert c["fund"]["mean"] == pytest.approx(0.04) and c["basket_fund"]["mean"] == pytest.approx(0.02)
    assert c["typical"]["mean"] == pytest.approx(-0.01) and c["group"]["mean"] == pytest.approx(0.01)
    assert c["fund"]["mean"] == pytest.approx(c["basket"]["mean"] + c["basket_fund"]["mean"])  # one benchmark a figure


def test_words_follow_the_evidence(tmp_path, monkeypatch):
    side = lambda mean, lo, hi: {"shown": 0.14, "mean": mean, "lo": lo, "hi": hi, "ahead": 0.55, "worst": -0.19, "typical": 0.02}
    e = {"first": "2018-01", "last": "2025-09", "months": 93, "all": 0.07, "typical": 0.03, "fund": 0.02, "fund_worst": -0.25,
         "buy": side(0.11, 0.01, 0.09), "hold": side(0.04, -0.08, -0.01), "sell": side(0.10, -0.04, 0.12)}
    monkeypatch.setattr(expectations, "PATH", tmp_path / "expect.json")
    (tmp_path / "expect.json").write_text(json.dumps({"us": e, "hk": e | {"buy": side(0.11, -0.01, 0.09), "hold": side(0.04, -0.08, 0.01)}}))
    us = expectations.expect("us", "标普500基金")
    assert us["table"][0][1] == ["历史上高于平均", "历史上低于平均", "与平均的差异未得到验证"] and "买入 +11%、持有 +4%、卖出 +10%" in us["short"]
    assert us["table"][1] == ("当时显示的潜在回报", ["+14.0%"] * 3) and us["table"][3] == ("十只的中位数（同市场 +3.0%）", ["+2.0%"] * 3) and us["table"][5] == ("　95% 区间", ["+1.0% ~ +9.0%", "-8.0% ~ -1.0%", "-4.0% ~ +12.0%"])
    assert "卖出名单的回报高于市场平均" in us["short"] and "卖出名单与市场平均的差异未得到验证" in us["short"] and "不含此后破产" in us["note"]  # said, not hidden
    assert "三类名单与市场平均的差异均未得到验证" in expectations.expect("hk", "盈富基金")["short"]


def test_a_cohort_recorded_before_stage_45_gets_its_baskets(tmp_path, monkeypatch):
    for name, path in (("DATA", tmp_path), ("PICKS_LOG", tmp_path / "picks.csv"), ("COHORTS", tmp_path / "cohorts.csv.gz"),
                       ("MARKS", tmp_path / "marks.csv")):
        monkeypatch.setattr(track, name, path)
    codes = [f"C{i}" for i in range(30)]
    snap = pd.DataFrame({"code": codes, "name": codes, "sector": "Energy", "mcap_rank": range(1, 31), "financial": False})
    (tmp_path / "snapshots" / "2026-11-07").mkdir(parents=True)
    snap.to_csv(tmp_path / "snapshots" / "2026-11-07" / "us.csv.gz", index=False)
    pd.DataFrame({"date": "2026-11-07", "market": "us", "bucket": ["buy", "hold", "sell"], "ticker": ["C0", "C1", "C2"],
                  "name": "", "price": 1.0, "price_date": "2026-11-06", "score": 0.5, "rank": 1}
                 ).to_csv(tmp_path / "picks.csv", index=False)
    old = pd.DataFrame({"market": "us", "cohort": "2026-11-07", "priced": "2026-11-06", "group": ["buy", "basket", "fund"],
                        "code": ["C0", "C0", "SPY"], "name": "", "weight": 1.0})
    old.to_csv(tmp_path / "cohorts.csv.gz", index=False)
    got = track.record(pd.Timestamp("2026-11-08").date())
    assert sorted(got["group"].unique()) == ["basket", "buy", "fund", "hold_basket", "sell_basket"]  # no groups: old rules
    assert len(got[got["group"] == "basket"]) == 1 and (got["priced"] == "2026-11-06").all()  # kept as recorded
    assert len(track.record(pd.Timestamp("2026-11-08").date())) == len(got)  # once
