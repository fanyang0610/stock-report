"""The members' inputs kept by the daily build (research/keep.py), read without a request, and
a stock's place among its market's members."""

import json
from datetime import date, datetime, timedelta

import pandas as pd
import pytest

from stockreport.research import gather, keep, listings

DAY = date(2026, 12, 12)


@pytest.fixture
def world(monkeypatch, tmp_path):
    """Four members, and an A+H issuer's Hong Kong line outside the members."""
    monkeypatch.setattr(keep, "DATA", tmp_path)
    (tmp_path / "research").mkdir()
    snaps = {"cn": pd.DataFrame({"code": ["A", "B", "C", "D"], "period": ["2026-09-30"] * 4}),
             "hk": pd.DataFrame({"code": ["00001"], "period": ["2026-06-30"]})}
    monkeypatch.setattr(keep.sheet, "snapshot", lambda m, today: snaps[m])
    monkeypatch.setattr(listings, "load", lambda: pd.DataFrame(
        {"market": ["cn", "hk", "hk"], "code": ["A", "00009", "00001"], "org_code": ["1", "1", None]}))

    def record(code, age, asked, period, m="cn"):
        for n in ("statements.csv.gz", "bonus.json", "monthly.csv.gz"):
            p = tmp_path / "research" / m / code / n
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("")
        pd.DataFrame([[code, (DAY - timedelta(days=age)).isoformat(), asked, period]], columns=keep.COLUMNS).to_csv(
            keep.path(m), mode="a", header=not keep.path(m).exists(), index=False)
    return record


def test_what_is_refreshed_and_in_which_order(world):
    assert set(keep.wanted("hk", DAY)) == {"00001", "00009"} and keep.share("cn", "ABCD") == 0.0
    world("B", 2, "2026-06-30", "2026-06-30")  # a report filed since it was asked
    world("C", 9, "2026-09-30", "2026-06-30")  # asked for the new period already, the source lacked it: weekly
    world("D", 3, "2026-09-30", "2026-09-30")  # this week's
    assert keep.due("cn", DAY) == [("A", "2026-09-30", keep.MONTH, keep.WEEK), ("B", "2026-09-30", -1, -1), ("C", "2026-09-30", keep.WEEK, keep.WEEK)]
    assert keep.share("cn", "ABCD") == 0.75
    world("A", 1, "2026-09-30", "")  # it failed yesterday: last, so those that always fail never stop the others
    assert [c for c, *_ in keep.due("cn", DAY)] == ["B", "C", "A"]


@pytest.mark.parametrize("results, age, asked", [(1, 2, True), (0, 2, False), (2, 1, False), (4, 3, True), (5, 1, False), (5, 4, True), (30, 3, False)])
def test_the_forecasts_are_asked_for_after_the_results_and_again_on_the_fourth_day(world, monkeypatch, tmp_path, results, age, asked):
    """`results` days ago it reported, `age` days ago it was refreshed (Lennar, 2026-12: five days with the old forecasts)."""
    monkeypatch.setattr(keep, "wanted", lambda m, today: {"A": "2026-09-30"})
    world("A", age, "2026-09-30", "2026-09-30")
    (tmp_path / "research" / "cn" / "A" / "street.json").write_text(json.dumps(
        {"next_earnings": ["2027-03-11"], "last_earnings": (DAY - timedelta(days=results)).isoformat()}))
    assert keep.due("cn", DAY) == ([("A", "2026-09-30", keep.MONTH, -1)] if asked else [])


def test_the_past_results_day_outlives_the_refresh(monkeypatch, tmp_path):
    p = tmp_path / "street.json"
    p.write_text(json.dumps({"next_earnings": ["2026-12-10"]}))
    monkeypatch.setattr(gather.sources, "summary", lambda *a: {"next_earnings": ["2027-03-11"]})
    assert gather.street_of(tmp_path, "us", "LEN", DAY, -1)[0] == {"next_earnings": ["2027-03-11"], "last_earnings": "2026-12-10"}
    assert gather.street_of(tmp_path, "us", "LEN", DAY, -1)[0]["last_earnings"] == "2026-12-10"  # and the next one


def test_a_refresh_records_each_company_and_stops_at_a_refusal(world, monkeypatch):
    asked, state = [], {"blocked": None}

    def one(m, code, today, *ages):
        asked.append(code)
        if code == "B":
            state["blocked"] = "2026-12-12T07:00"
        return "2026-09-30"
    monkeypatch.setattr(keep, "one", one)
    monkeypatch.setattr(keep.yahoo, "blocked", lambda: state["blocked"])
    assert keep.refresh("cn", DAY) == 1 and asked == ["A", "B"]  # B's Yahoo tables are missing: not recorded, no C
    assert list(keep.table("cn").index) == ["A"]
    state["blocked"] = None
    monkeypatch.setattr(keep, "one", lambda m, code, *a: 1 / 0 if code == "B" else "2026-09-30")
    assert keep.refresh("cn", DAY) == 3 and keep.table("cn")["period"].to_dict()["B"] == ""  # its failure, not the source's
    keep.path("cn").unlink()
    state["blocked"], asked[:] = None, []
    monkeypatch.setattr(keep, "one", lambda *a: asked.append(a[1]) or 1 / 0)
    monkeypatch.setattr(keep, "REFUSED", 2)
    assert keep.refresh("cn", DAY) == 0 and len(asked) == 2  # two in a row: the source, not the company
    asked[:] = []  # A and B fail every day: last the next day, so C and D get their turn
    monkeypatch.setattr(keep, "one", lambda m, code, *x: asked.append(code) or (1 / 0 if code in "AB" else "2026-09-30"))
    assert keep.refresh("cn", DAY) == 2 and asked == ["C", "D", "A", "B"]
    keep.path("cn").unlink()
    assert keep.refresh("cn", DAY, datetime.now() - timedelta(seconds=1)) == 0 and len(asked) == 4  # the day is over
