"""The three lists of a market (docs/PLAN.md, "The lists"; lists.py) on a made-up market: which names each takes, the names
that stand within a month, your vetoes, and no portfolio anywhere."""

from datetime import date

import numpy as np
import pandas as pd
import pytest

from stockreport import lists, verdicts

DAY = date(2026, 10, 24)


def rated(n: int = 100) -> pd.DataFrame:
    """n names ordered by position (the last is the best): the top 30 rated 买入, the bottom 20 卖出."""
    x = np.linspace(0, 1, n)
    word = np.where(x > 0.7, "买入", np.where(x < 0.2, "卖出", "持有"))
    over = np.where(x > 0.7, 1.4, np.where(x < 0.2, 0.7, 1.0))
    return pd.DataFrame({"code": [f"6000{k:02d}" for k in range(n)], "name": [f"S{k}" for k in range(n)], "sector": "a", "price": 10.0,
                         "lot": 100, "mcap": 100.0, "period": "2026-06-30", "vol_1y": [0.10 + (k * 7 % n) / 1000 for k in range(n)],
                         "rating": word, "order": x, "value": 10 * over, "target": 10 * (1 + (over - 1) / 2) * 1.09,
                         "expected": (1 + (over - 1) / 2) * 1.09 - 1}).set_index("code")


@pytest.fixture(autouse=True)
def home(tmp_path, monkeypatch):
    monkeypatch.setattr(verdicts, "PATH", tmp_path / "verdicts.csv")
    monkeypatch.setattr(verdicts, "periods", lambda m: pd.Series(dtype=str))
    monkeypatch.setattr(lists, "PICKS", tmp_path / "picks.csv")
    monkeypatch.setattr(lists, "REPORTS", tmp_path)
    return tmp_path


def test_each_list_takes_its_own_rating_by_the_order():
    df = rated()
    out = lists.build(df, "cn", DAY)
    names = lambda k: out.loc[out["list"] == k, "code"].tolist()
    assert names("buy") == [f"6000{k:02d}" for k in range(99, 89, -1)] and names("next") == [f"6000{k:02d}" for k in range(89, 84, -1)]
    assert names("sell") == [f"6000{k:02d}" for k in range(10)]
    held = [f"6000{k:02d}" for k in range(69, 54, -1)]
    assert names("hold") == held[:10] and names("hold_next") == held[10:]
    named = out[out["list"] != "large"]
    assert named["code"].is_unique and (out["lot_cost"] == 1000).all() and (named["recheck"] == "2027-10-24").all()
    assert set(out["list"]) <= {"buy", "next", "hold", "hold_next", "sell", "veto", "large"}  # no portfolio, no holding rows


def test_the_largest_companies_carry_their_place_in_their_ratings_order():
    df = rated()
    df.loc["600050", "mcap"], df.loc["600099", "mcap"], df.loc["600010", "mcap"] = 900.0, 800.0, 700.0
    df.loc["600040", ["mcap", "order"]] = [600.0, np.nan]  # no analysts' forecasts
    big = lists.build(df, "cn", DAY).query("list == 'large'").set_index("code")
    assert len(big) == 10 and list(big.index[:4]) == ["600050", "600099", "600010", "600040"]
    assert big.loc["600050", ["place", "of"]].tolist() == [20, 49] and big.loc["600099", "place"] == 1
    assert big.loc["600010", "place"] == 11 and pd.isna(big.loc["600040", "place"])  # a 卖出 counts from the weakest


def test_a_us_list_takes_the_largest_of_its_ratings_fifth():
    """The largest company of all scores too low to qualify; within the fifth the size decides; the next in line follow
    by the order."""
    df = rated(200)
    df = df.set_axis([f"T{k:03d}" for k in range(200)])
    df.loc["T145", "mcap"], df.loc["T190", "mcap"], df.loc["T195", "mcap"] = 9e6, 500.0, 900.0
    names = lists.best(df, "buy", "us")
    assert len(names) == 60 and list(names[:3]) == ["T195", "T190", "T199"] and "T145" not in names[:12]
    df.loc["T030", "mcap"] = 9e6  # a 卖出 scored too high to qualify
    assert list(lists.best(df, "sell", "us")[:8]) == [f"T{k:03d}" for k in range(8)]
    assert list(names[12:14]) == ["T187", "T186"] and list(lists.best(df, "buy", "hk")[:2]) == ["T199", "T198"]


def test_a_company_without_forecasts_is_in_no_list():
    df = rated()
    df.loc["600099", "order"] = np.nan
    out = lists.build(df, "cn", DAY)
    assert "600099" not in set(out.loc[out["list"] != "large", "code"])


def test_a_veto_keeps_a_name_off_the_buys_and_is_shown():
    verdicts.add("600099", "veto", "2026-12-31", "测试否决", DAY)
    out = lists.build(rated(), "cn", DAY)
    assert out.loc[out["list"] == "buy", "code"].iloc[0] == "600098" and (out["list"] == "buy").sum() == 10
    assert out.loc[out["list"] == "veto", "reason"].tolist() == ["你的否决（至 2026-12-31）：测试否决"]


def test_a_name_stands_within_the_month_only_while_still_rated_the_same(home):
    first = lists.build(rated(), "cn", date(2026, 11, 2))
    (home / "2026-11-02").mkdir()
    first.to_csv(home / "2026-11-02" / "cn_lists.csv", index=False)
    shown = first[first["list"].isin(["buy", "hold", "sell"])]
    pd.DataFrame({"date": "2026-11-02", "market": "cn", "bucket": shown["list"], "ticker": shown["code"], "rank": shown["rank"]}
                 ).to_csv(home / "picks.csv", index=False)
    assert len(lists.standing("cn", date(2026, 11, 9))) == 30 and lists.standing("cn", date(2026, 11, 2)).empty
    assert lists.standing("cn", date(2026, 12, 1)).empty and lists.standing("us", date(2026, 11, 9)).empty  # a new month: chosen anew
    later = rated()
    later.loc["600095", "rating"] = "持有"  # its price has risen to its value
    later.loc["600080", "order"] = 2.0  # the best of the market now, but the month's names stand
    out = lists.build(later, "cn", date(2026, 11, 9))
    buys = out[out["list"] == "buy"]
    assert "600095" not in set(buys["code"]) and buys["code"].iloc[-1] == "600080" and len(buys) == 10
    assert buys.set_index("code").loc["600099", "rated"] == "2026-11-02" and buys.set_index("code").loc["600080", "rated"] == "2026-11-09"
    first.drop(columns="target").to_csv(home / "2026-11-02" / "cn_lists.csv", index=False)
    assert lists.standing("cn", date(2026, 11, 9)).empty  # lists from before the targets: chosen anew
