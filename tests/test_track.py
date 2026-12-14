"""The scorecard's cohorts (track.py): the first close, the month-end marks, an unresolved name, the neutral basket's
weights, and marks kept as observed once the price file has moved on."""

from datetime import date

import pandas as pd
import pytest

from stockreport import track


def prices(suspend: tuple[str, str] = ("CCC", "2026-11-30")) -> pd.DataFrame:
    """Weekdays 2026-11-02..2027-01-08: AAA +1% a day, BBB flat, SPY +0.5% a day, CCC +2% a day but with no trade on
    `suspend` (a row with volume 0 at the last close, as a suspended name shows); AAA pays a dividend on 11-17 (close
    drops, prev_close is lowered by it), so its return that day stays +1%."""
    days = [d.date().isoformat() for d in pd.bdate_range("2026-11-02", "2027-01-08")]
    rows = []
    for code, step in (("AAA", 1.01), ("BBB", 1.0), ("SPY", 1.005), ("CCC", 1.02)):
        close = 100.0
        for d in days:
            prev, div = close, 1.0 if code == "AAA" and d == "2026-11-17" else 0.0
            off = (code, d) == suspend
            close = close if off else close * step - div
            rows.append({"date": d, "code": code, "close": close, "prev_close": prev - div / step,
                         "volume": 0 if off else 1000})
    return pd.DataFrame(rows)


DAYS = pd.Index(sorted(prices()["date"].unique()))


def test_first_close():
    # Saturday's report priced at Friday's close: Monday's close.
    assert track.start(DAYS, "2026-11-07", "2026-11-06") == "2026-11-09"
    # A Monday report is the day's last build (an evening review may change it after Monday's close): Tuesday's close,
    # whether it was priced at Friday's close or at Monday's.
    assert track.start(DAYS, "2026-11-09", "2026-11-06") == "2026-11-10"
    assert track.start(DAYS, "2026-11-09", "2026-11-09") == "2026-11-10"
    assert track.start(DAYS, "2027-02-01", "2027-01-29") is None  # not in yet


def test_marks_due():
    # Month ends after the first close, each due once a later close is in; the last day in the file isn't due.
    assert track.due(DAYS, "2026-11-09") == ["2026-11-30", "2026-12-31"]
    assert track.due(DAYS[DAYS <= "2026-11-30"], "2026-11-09") == []
    # The 12-month close: the last trading day on or before the anniversary, due once a later close is in.
    year = pd.Index([d.date().isoformat() for d in pd.bdate_range("2026-11-02", "2027-11-12")])
    marks = track.due(year, "2026-11-09")
    assert marks[-2:] == ["2027-10-29", "2027-11-09"] and len(marks) == 13
    assert track.due(year[year <= "2027-11-09"], "2026-11-09")[-1] == "2027-10-29"


def test_first_reports():
    picks = pd.DataFrame({"date": ["2026-11-02", "2026-11-07", "2026-11-08", "2026-12-01", "2026-12-01"],
                          "market": ["us", "us", "us", "us", "cn"], "bucket": ["buy", "buy", "sell", "hold", "removed"]})
    got = track.first_reports(picks).set_index(["market", "month"])["date"]
    assert got.to_dict() == {("us", "2026-11"): "2026-11-07", ("us", "2026-12"): "2026-12-01"}


def cohort() -> pd.DataFrame:
    return pd.DataFrame({"market": "us", "cohort": "2026-11-07", "priced": "2026-11-06",
                         "group": ["buy", "buy", "sell", "fund"], "code": ["AAA", "CCC", "BBB", "SPY"],
                         "name": "", "weight": [0.5, 0.5, 1.0, 1.0]})


def test_month_end_values_and_an_unresolved_name():
    p = prices()
    rows = pd.DataFrame(track.marks_for(cohort(), p, DAYS, "2026-11-09", ["2026-11-30", "2026-12-31"]))
    rows = rows.set_index(["mark", "group"])
    # From Monday 11-09's close to Monday 11-30's: 15 trading days, the dividend day included.
    nov = rows.loc[("2026-11-30", "buy")]
    # CCC didn't trade on 11-30: it stays at its last close (MSCI's practice), not dropped with the rest rescaled
    assert nov["value"] == pytest.approx((1.01 ** 15 + 1.02 ** 14) / 2)
    assert (nov["names"], nov["unresolved"], nov["held"]) == (1, 1, 0.5)
    assert nov["missing"] == f"CCC={1.02 ** 14:.4f}"  # kept for the record: its growth to its last close
    assert rows.loc[("2026-11-30", "fund"), "value"] == pytest.approx(1.005 ** 15)
    assert rows.loc[("2026-11-30", "sell"), "value"] == pytest.approx(1.0)
    assert nov["start"] == "2026-11-09" and nov["months"] == 0.7
    # 12-31: 38 trading days; CCC traded again, its return running from its last close (37 up days).
    dec = rows.loc[("2026-12-31", "buy")]
    assert dec["value"] == pytest.approx((1.01 ** 38 + 1.02 ** 37) / 2)
    assert (dec["names"], dec["unresolved"], dec["held"]) == (2, 0, 0.0)


def test_a_name_gone_from_the_prices_stays_at_its_last_close():
    """One Sell name of ten collapses and delists (its last close 5% of its start, then no rows) and nine stay flat: the
    rating reads -9.5%, where dropping it read 0%; a name never priced stays at its list's price."""
    days = [d.date().isoformat() for d in pd.bdate_range("2026-11-09", "2026-11-30")]
    rows = [{"date": d, "code": f"S{k}", "close": 10.0, "prev_close": 10.0, "volume": 100} for d in days for k in range(1, 9)]
    rows += [{"date": d, "code": "S0", "close": 0.5 if d > "2026-11-09" else 10.0,
              "prev_close": 10.0 if d <= "2026-11-10" else 0.5, "volume": 100} for d in days if d <= "2026-11-13"]
    sells = pd.DataFrame({"market": "cn", "cohort": "2026-11-07", "priced": "2026-11-06", "group": "sell",
                          "code": [f"S{k}" for k in range(10)], "name": "", "weight": 0.1})  # S9: no price at all
    got = track.marks_for(sells, pd.DataFrame(rows), pd.Index(days), "2026-11-09", ["2026-11-30"])[0]
    assert got["value"] == pytest.approx(0.1 * 0.05 + 0.9) and got["names"] == 8
    assert (got["unresolved"], got["held"]) == (2, pytest.approx(0.2)) and got["missing"] == "S0=0.0500 S9"


def test_half_day_volume_zero_still_traded():
    """Yahoo gives every HK row volume 0 on a half day (2025-12-31): a moved price is a trade; a suspended name shows
    the last close with volume 0."""
    p = pd.DataFrame({"date": "2026-12-31", "code": ["A", "B", "C"], "close": [10.5, 20.0, 30.0],
                      "prev_close": [10.0, 20.0, 29.0], "volume": [0, 0, 500]})
    assert track.traded(p, "2026-12-31") == {"A", "C"}


def snap() -> pd.DataFrame:
    """36 names: 20 technology, 10 financial, 6 utilities (the last a partnership); the score falls with the code."""
    sectors = ["Information Technology"] * 20 + ["Financials"] * 10 + ["Utilities"] * 6
    value = [3.0] * 20 + [3.0] * 10 + [1.8] * 5 + [1.0]
    n = len(sectors)
    return pd.DataFrame({"name": [f"N{i}" for i in range(35)] + ["Pipe Partners L.P."], "sector": sectors,
                         "float_value": value, "mcap_rank": range(1, n + 1), "financial": [False] * 20 + [True] * 10 + [False] * 6,
                         "distress": float("nan"), "sta": float("nan"), "score": [1 - i / n for i in range(n)],
                         "vol_1y": [0.2 + i / 100 for i in range(n)], "f_value": [1 - i / n for i in range(n)],
                         "f_quality": [1 - i / n for i in range(n)], "f_momentum": 0.5, "abturn": float("nan"),
                         "c_ep": float("nan"), "c_ep8": float("nan")}, index=[f"C{i}" for i in range(n)])


def test_a_cohorts_baskets_and_broad_groups(monkeypatch):
    """Each rating's basket: the list's sector places (here the buys 2 technology and 1 finance), every name the list
    could be drawn from in equal amounts within its sector (the partnership can't be bought); the broad groups at the
    same places: Buy's, each sector's top fifth by score; Hold's and Sell's, the ranking's 持有 and 卖出 bands (a day's
    snapshot keeps no values: the score's part alone, stage 51)."""
    picks = pd.DataFrame({"bucket": ["buy", "buy", "buy", "hold", "sell"], "ticker": ["C0", "C1", "C20", "C25", "C33"]})
    got = track.comparisons(picks, "us", snap())
    part = {g: x.set_index("code")["weight"] for g, x in got.groupby("group")}
    assert set(part) == {"basket", "buy_group", "hold_basket", "hold_group", "sell_basket", "sell_group"}
    assert part["basket"]["C0"] == pytest.approx(2 / 3 / 20) and part["basket"]["C20"] == pytest.approx(1 / 3 / 10)
    assert "C30" not in part["basket"] and part["basket"].sum() == pytest.approx(1)  # no utilities among the buys
    assert sorted(part["buy_group"].index) == ["C0", "C1", "C2", "C20", "C21", "C3"]  # a fifth of 20 and of 10
    assert len(part["hold_basket"]) == 10 and part["hold_basket"]["C20"] == pytest.approx(1 / 10)  # Hold's one sector
    assert set(part["hold_group"].index) == {f"C{i}" for i in range(21, 30)}  # its 持有 (12% to 47%), less the buy C20
    assert set(part["sell_group"].index) <= {"C30", "C31", "C32", "C33", "C34", "C35"}  # the weakest, at its places
    assert "buy_group" not in set(track.comparisons(picks, "us", snap(), broad=False)["group"])
    monkeypatch.setattr(track.buys, "group", lambda m, d: pd.Index(["C1", "C5", "C21", "C99"]) if d == "2026-12-07" else None)
    case = track.comparisons(picks, "us", snap(), "2026-12-07")  # stage 51: the review's names with a case
    assert sorted(case.loc[case["group"] == "buy_group", "code"]) == ["C1", "C21", "C5"]  # those in the day's snapshot


def test_update_records_once_and_keeps_marks(tmp_path, monkeypatch):
    for name, path in (("DATA", tmp_path), ("PICKS_LOG", tmp_path / "picks.csv"),
                       ("COHORTS", tmp_path / "cohorts.csv.gz"), ("MARKS", tmp_path / "marks.csv")):
        monkeypatch.setattr(track, name, path)
    pd.DataFrame({"date": "2026-11-07", "market": "us", "bucket": ["buy", "buy", "sell"], "ticker": ["AAA", "CCC", "BBB"],
                  "name": ["A", "C", "B"], "price": 1.0, "price_date": "2026-11-06", "score": 0.5, "rank": 1}
                 ).to_csv(tmp_path / "picks.csv", index=False)
    p = prices()
    # On the report's own day nothing is recorded: its last build may still change the lists.
    track.update(date(2026, 11, 7), {"us": lambda: p})
    assert track.load_cohorts().empty
    # November's mark has an unresolved name (CCC): with 4 later closes it waits (a failed fetch may have left the gap),
    # with 5 or more it is taken; December's, all priced, is taken once a later close is in.
    track.update(date(2027, 1, 2), {"us": lambda: p[p["date"] <= "2026-12-04"]})
    assert track.load_marks().empty
    track.update(date(2027, 1, 9), {"us": lambda: p})  # no snapshot of the day: no basket, logged
    marks = track.load_marks()
    c = track.load_cohorts()
    assert sorted(c["group"]) == ["buy", "buy", "fund", "sell"] and c.loc[c["group"] == "fund", "code"].item() == "SPY"
    assert sorted(marks["mark"].unique()) == ["2026-11-30", "2026-12-31"] and len(marks) == 6
    # The price file rolls on and November is gone from it: the November marks stay as observed, nothing is redone,
    # and the first close stays the one the marks recorded.
    later = p[p["date"] > "2026-12-15"]
    again = track.update(date(2027, 1, 10), {"us": lambda: later})
    assert again.equals(marks) and track.first_close(again, DAYS[DAYS > "2026-12-15"], "us", c) == "2026-11-09"
    s, gone, held = track.standing(again, "us")
    assert s["mark"].item() == "2026-12-31" and s["buy"].item() == pytest.approx((1.01 ** 38 + 1.02 ** 37) / 2 - 1)
    assert gone == 0 and held == {}
    assert track.tracked("us", date(2027, 1, 10), ["MSFT"]) == ["MSFT", "AAA", "BBB", "CCC", "SPY"]
