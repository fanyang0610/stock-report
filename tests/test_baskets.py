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


def run(**sell) -> dict:
    f = lambda mean, lo, hi: {"mean": mean, "lo": lo, "hi": hi, "ahead": 0.55, "n": 93}
    fell = {"fall_median": -0.1, "fall_fund_median": -0.1, "fall_worst": -0.3, "fall_worst_fund": -0.25}
    names = ("basket", "fund", "typical", "typical_fund", "group", "group_fund", "group_typical", "basket_fund")
    comp = {kind: {n: f(0.004, -0.03, 0.04) for n in names} for kind in baskets.KINDS}
    comp["sell"]["basket"] = sell.get("basket", f(0.05, -0.05, 0.18))
    return {"first": "2018-01", "last": "2025-09", "windows": 93, "fund_drawdown": -0.24, "compare": comp,
            "rank_corr": f(0.02, -0.03, 0.07), "dead": {"sell": {"Nasdaq": {"excess": 0.038}, "total loss": {"excess": 0.03}}},
            "portfolios": {n: {"worst": -0.19, "worst_fund": -0.15, "worst_excess": -0.18, "drawdown": -0.27} | fell
                           for n in ("20", "10", "5")},
            "ratings": {k: {"vol": 0.2, "fund_vol": 0.16, "mean": 0.2, "fund_mean": 0.16} | fell for k in ("hold", "sell")}}


def test_words_follow_the_evidence(tmp_path, monkeypatch):
    monkeypatch.setattr(expectations, "PATH", tmp_path / "expect.json")
    assert expectations.expect("us", "标普500基金")["table"] == []  # not run: said, never invented
    (tmp_path / "expect.json").write_text(json.dumps({"us": run(), "hk": run()}), encoding="utf-8")
    us = expectations.expect("us", "标普500基金")
    assert "卖出 10 只多赚 5.0%，还没有证明会跑输" in us["line"] and "没有显示出选股能力" in us["line"]
    assert "0.0% ~" not in us["note"] and "最后一批到 2026-09" in us["note"] and "EBIT/EV" not in us["note"]
    assert us["table"][0] == ("结论（和对照组合比）", ["还没有证明跑赢", "还没有证明有差别", "还没有证明会跑输"])
    assert us["table"][2] == ("　95% 区间", ["-3.0% ~ +4.0%", "-3.0% ~ +4.0%", "-5.0% ~ +18.0%"])
    assert "按已发表的退市损失" in us["sell"] and us["sell"].endswith(expectations.SELL_NOTE["us"])
    assert "九个这样的比较" not in us["note"]  # nothing concluded: nothing to caution
    assert "买入比标普500基金多赚 0.4%（还没有证明）" in us["line"] and "和基金比：还没有证明" in us["sell"]
    assert "波动是标普500基金的 1.2 倍" in us["hold"] and "大盘大" in us["hold"]  # its volatility was above the fund's
    hk = expectations.expect("hk", "盈富基金")
    assert "选股能力" not in hk["line"] + hk["short"] and "EBIT/EV" in hk["note"] and "退市损失" not in hk["sell"]
    lagged = run(basket={"mean": -0.05, "lo": -0.09, "hi": -0.01, "ahead": 0.2, "n": 93})
    (tmp_path / "expect.json").write_text(json.dumps({"hk": lagged}), encoding="utf-8")
    said = expectations.expect("hk", "盈富基金")
    assert "卖出 10 只少赚 5.0%，历史上跑输" in said["line"] and "九个这样的比较" in said["note"]


def test_finished_cohorts_are_compared_as_the_history_is(tmp_path, monkeypatch):
    """A cohort is finished at its first close's anniversary; its figures sit beside the history's."""
    marks = []
    for cohort, start, last in (("2026-11-07", "2026-11-09", "2027-11-09"), ("2026-12-01", "2026-12-02", "2027-11-30")):
        for mark in ("2027-10-29", last):
            for group, value in (("buy", 1.12), ("basket", 1.05), ("buy_group", 1.08), ("fund", 1.02)):
                marks.append({"market": "us", "cohort": cohort, "start": start, "mark": mark, "group": group,
                              "value": value, "typical": value - 0.01, "unresolved": 0, "missing": ""})
    marks = pd.DataFrame(marks)
    done = track.finished(marks)
    assert set(zip(done["cohort"], done["mark"])) == {("2026-11-07", "2027-11-09"), ("2026-12-01", "2027-11-30")}
    t = track.returns(done, "buy")
    assert (t["list"] - t["basket"]).round(6).tolist() == [0.07, 0.07] and t["group_mid"].tolist() == pytest.approx([0.07] * 2)
    monkeypatch.setattr(expectations, "PATH", tmp_path / "expect.json")
    (tmp_path / "expect.json").write_text(json.dumps({"us": run()}), encoding="utf-8")
    said = "\n".join(track.against_history("us", marks))
    assert "US 12-month cohorts finished: 2; an interval needs 48" in said
    assert "buy  list - basket        live +7.0%, ahead 100%" in said and "history +0.4% [-3.0%, +4.0%], ahead 55%" in said


def test_a_cohort_recorded_before_stage_45_gets_its_baskets(tmp_path, monkeypatch):
    for name, path in (("DATA", tmp_path), ("PICKS_LOG", tmp_path / "picks.csv"), ("COHORTS", tmp_path / "cohorts.csv.gz"),
                       ("MARKS", tmp_path / "marks.csv")):
        monkeypatch.setattr(track, name, path)
    codes = [f"C{i}" for i in range(30)]
    snap = pd.DataFrame({"code": codes, "name": codes, "sector": "Energy", "float_value": 1.0, "mcap_rank": range(1, 31),
                         "financial": False, "distress": float("nan"), "sta": float("nan")})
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
