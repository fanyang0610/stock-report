"""The three lists of a market (docs/PLAN.md, "The lists"; lists.py) on a made-up market: which names each takes, the names
that stand within a month, your vetoes, and no portfolio anywhere."""

from datetime import date

import numpy as np
import pandas as pd
import pytest

from stockreport import lists, verdicts

DAY = date(2026, 10, 24)


def rated(n: int = 100) -> pd.DataFrame:
    """n names, the later the larger and the higher its return: the top 30 rated 买入, the bottom 20 卖出."""
    x = np.linspace(0, 1, n)
    word = np.where(x > 0.7, "买入", np.where(x < 0.2, "卖出", "持有"))
    over = np.where(x > 0.7, 1.2, np.where(x < 0.2, 0.7, 1.0)) + x / 20
    return pd.DataFrame({"code": [f"6000{k:02d}" for k in range(n)], "name": [f"S{k}" for k in range(n)], "sector": "a", "price": 10.0,
                         "lot": 100, "mcap": 100.0 + np.arange(n), "period": "2026-06-30", "vol_1y": [0.10 + (k * 7 % n) / 1000 for k in range(n)],
                         "rating": word, "covered": True, "over": over, "moved": 0.05, "strong": 0.5, "value": 10 * over, "expected": 0.075 + (over - 1) / 3,
                         "target": 10 * (1.075 + (over - 1) / 3), "buy_at": 0.125, "sell_at": 0.025}).set_index("code")


@pytest.fixture(autouse=True)
def home(tmp_path, monkeypatch):
    monkeypatch.setattr(verdicts, "PATH", tmp_path / "verdicts.csv")
    monkeypatch.setattr(verdicts, "periods", lambda m: pd.Series(dtype=str))
    monkeypatch.setattr(lists, "PICKS", tmp_path / "picks.csv")
    monkeypatch.setattr(lists, "REPORTS", tmp_path)
    return tmp_path


def test_each_list_takes_the_largest_of_its_rating_and_shows_them_by_return():
    df = rated()
    df.loc["600072", "mcap"], df.loc["600095", "mcap"], df.loc["600002", "mcap"] = 9e6, 1.0, 9e6
    out = lists.build(df, "cn", DAY)
    names = lambda k: out.loc[out["list"] == k, "code"].tolist()
    assert names("buy") == [f"6000{k:02d}" for k in (99, 98, 97, 96, 94, 93, 92, 91, 90, 72)]  # 72 is the largest of them and pays the least
    assert names("next") == [f"6000{k:02d}" for k in range(89, 84, -1)]
    assert names("sell") == [f"6000{k:02d}" for k in (2, *range(11, 20))]  # the lowest return first
    held = [f"6000{k:02d}" for k in range(69, 54, -1)]
    assert names("hold") == held[:10] and names("hold_next") == held[10:]
    named = out[out["list"] != "large"]
    assert named["code"].is_unique and (out["lot_cost"] == 1000).all() and (named["recheck"] == "2027-10-24").all()
    assert set(out["list"]) <= {"buy", "next", "hold", "hold_next", "sell", "veto", "large"}  # no portfolio, no holding rows


def test_the_largest_companies_carry_their_place_by_size_in_their_rating():
    df = rated()
    df.loc["600050", "mcap"], df.loc["600099", "mcap"], df.loc["600010", "mcap"] = 900.0, 800.0, 700.0
    df.loc["600040", "mcap"], df.loc["600040", "covered"] = 600.0, False  # no analysts' forecasts
    big = lists.build(df, "cn", DAY).query("list == 'large'").set_index("code")
    assert len(big) == 10 and list(big.index[:4]) == ["600050", "600099", "600010", "600040"]
    assert big.loc["600050", ["place", "of"]].tolist() == [1, 49] and big.loc["600098", ["place", "of"]].tolist() == [2, 30] and pd.isna(big.loc["600040", "place"])


def test_a_company_without_forecasts_is_in_no_list():
    df = rated()
    df.loc["600099", "covered"] = False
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
    later.loc["600080", "mcap"] = 9e6  # the largest of the market now, but the month's names stand
    out = lists.build(later, "cn", date(2026, 11, 9))
    buys = out[out["list"] == "buy"]
    assert "600095" not in set(buys["code"]) and buys["code"].iloc[-1] == "600080" and len(buys) == 10
    assert buys.set_index("code").loc["600099", "rated"] == "2026-11-02" and buys.set_index("code").loc["600080", "rated"] == "2026-11-09"
    first.drop(columns="strong").to_csv(home / "2026-11-02" / "cn_lists.csv", index=False)
    assert lists.standing("cn", date(2026, 11, 9)).empty  # lists that another method chose: chosen anew
