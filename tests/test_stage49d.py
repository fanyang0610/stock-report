"""Stage 49d: one appraisal. The members' inputs kept by the daily build (research/keep.py), read without a request, and
a stock's place among its market's members."""

from datetime import date, datetime, timedelta

import pandas as pd
import pytest

from stockreport import research
from stockreport.research import facts, judge, keep, listings, market, sources

DAY = date(2026, 12, 12)


def test_kept_tables_are_read_whatever_their_age_and_never_downloaded(tmp_path):
    path, refuse = tmp_path / "x.json", lambda: pytest.fail("a request")
    with research.kept():
        with pytest.raises(FileNotFoundError):
            research.cached(path, 0, refuse)
        research.save(path, {"a": 1})
        assert research.cached(path, -1, refuse) == {"a": 1}  # never fresh outside
    assert research.cached(path, -1, lambda: {"a": 2}) == {"a": 2}


def test_a_members_tables_take_the_snapshots_price(monkeypatch, tmp_path):
    monkeypatch.setattr(facts, "folder", lambda m, c: tmp_path)
    monkeypatch.setattr(facts, "inputs", lambda *a: {"dividends": [{"dps": 1.0}], "filings": []})
    research.save(tmp_path / "monthly.csv.gz", pd.DataFrame({"code": ["600001"], "month": ["2026-11"], "close": [9.0]}))
    got = facts.member_tables("cn", "600001", DAY, {"price": 10.0, "mcap": 400.0, "snap_date": "2026-12-11"})
    assert got["tencent"] == {"price": 10.0, "mcap": 400.0, "date": "2026-12-11"} and got["flows"] == {"dividends": [{"dps": 1.0}]}
    assert facts.member_tables("cn", "600001", DAY, None)["tencent"]["price"] == 9.0  # an A+H line outside the snapshot
    with pytest.raises(RuntimeError):
        facts.member_tables("cn", "600001", DAY, {"price": None, "mcap": None, "snap_date": "2026-12-11"})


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
    assert keep.due("cn", DAY) == [("A", "2026-09-30", keep.MONTH), ("B", "2026-09-30", -1), ("C", "2026-09-30", keep.WEEK)]
    assert keep.share("cn", "ABCD") == 0.75
    world("A", 1, "2026-09-30", "")  # it failed yesterday: last, so those that always fail never stop the others
    assert [c for c, *_ in keep.due("cn", DAY)] == ["B", "C", "A"]


def test_a_refresh_records_each_company_and_stops_at_a_refusal(world, monkeypatch):
    asked, state = [], {"blocked": None}

    def one(m, code, today, accounts):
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


def test_each_market_is_valued_again_after_its_refresh(world, monkeypatch, tmp_path):
    """A report filed yesterday is in the table the day its inputs are refreshed; Hong Kong before the US, which reads it."""
    did = []

    def values(m, today, anew=False):
        did.append((m, anew))
    values.cache_clear = lambda: None
    monkeypatch.setattr(keep, "LOCK", tmp_path / "keep.lock")
    monkeypatch.setattr(keep, "refresh", lambda m, today, until: {"cn": 3, "hk": 0}.get(m) if m != "us" else 1 / 0)
    monkeypatch.setattr(market, "values", values)
    assert keep.work() == 0 and did == [("cn", True), ("hk", False)]  # the US's failure is logged: its table stands


def test_the_refresh_asks_with_the_lines_quote_as_a_report_does(monkeypatch, tmp_path):
    """Visa's and Berkshire's counts are told by the line's price and value (us.with_classes): without them the kept
    statements had no share count, and a report reading them failed."""
    asked = {}
    monkeypatch.setattr(research, "folder", lambda m, c: tmp_path)
    monkeypatch.setattr(market, "rows", lambda m, today: {"V": {"code": "V", "price": 400.0, "mcap": 8e11, "snap_date": "2026-12-11"}})
    monkeypatch.setattr(sources, "actions", lambda *a: {})
    monkeypatch.setattr(facts, "results", lambda *a: None)
    monkeypatch.setattr(facts, "inputs", lambda *a: asked.update(quote=a[6]) or {"latest": {"period": "2026-09-30"}})
    assert keep.one("us", "V", date(2026, 12, 12), -1) == "2026-09-30"
    assert asked["quote"] == {"price": 400.0, "mcap": 8e11, "date": "2026-12-11"}


@pytest.mark.parametrize("title, results", [("2026年三季度报告", True), ("2026年度业绩预告", True), ("关于关联共同投资进展暨实施业绩补偿的公告", False),
                                            ("关于某公司2025年度业绩承诺完成情况的公告", False)])
def test_an_earn_out_isnt_new_results(title, results):
    assert (judge.NOT_RESULTS.search(title) is None) == results


def test_a_members_place_is_its_own_row(monkeypatch):
    t = pd.DataFrame({"code": [f"{i:05d}" for i in range(60)], "mcap": [100.0 - i for i in range(60)], "financial": False})
    monkeypatch.setattr(market, "values", lambda m, today: t)
    monkeypatch.setattr(market.yahoo, "load_fx", lambda: pd.Series({"HKD": 1.0, "USD": 1.0}))
    f = {"market": "hk", "code": "00049", "kind": "general", "damodaran": {}, "other_listings": [], "listings": [],
         "valuation": {"market_cap": 1.0, "quote_currency": "HKD", "report_currency": "HKD"}}
    assert market.place(f, DAY, 0.0) == "1-50"  # the fiftieth, whatever its price is now
    assert market.place(f | {"code": "00050"}, DAY, 0.0) == "51-200" and market.place(f, DAY, 0.6) == "loss"
    assert market.place(f | {"code": "99999"}, DAY, 0.0) == "51-200"  # not a member: where its value would stand


def test_an_adr_priced_in_hong_kong_is_rated_in_its_group_there(monkeypatch):
    """NetEase is the 12th of Hong Kong's members and the 60th here: its US group is whose centre it counts in, its Hong
    Kong one whose centre it is rated against, as its report reads it."""
    monkeypatch.setattr(market, "SAVED", None)
    monkeypatch.setattr(market.damodaran, "mature", lambda: {"date": "2026-12-01"})
    monkeypatch.setattr(market.sheet, "snapshot", lambda m, today: pd.DataFrame(
        {"code": [f"U{i}" for i in range(60)], "mcap": [100.0 - i for i in range(60)], "snap_date": "2026-12-11"}))
    monkeypatch.setattr(market.keep, "share", lambda m, codes: 1.0)
    monkeypatch.setattr(market, "member", lambda m, code, today: {"code": code, "kind": "general"})
    monkeypatch.setattr(market.value, "group_of", lambda f: (False, None))
    monkeypatch.setattr(market.value, "china_based", lambda f: False)
    monkeypatch.setattr(market.value, "priced_in", lambda f: "hk" if f["code"] == "U59" else "us")
    monkeypatch.setattr(market, "value_member", lambda f, today: {"type": "ordinary", "main": "dcf", "ratio": 0.5, "near": 0.0})
    monkeypatch.setattr(market, "place", lambda f, today, near: "1-50")
    monkeypatch.setattr(market, "rated", lambda m, today, t: t)
    t = market.values.__wrapped__("us", DAY).set_index("code")
    assert (t.loc["U59", "group"], t.loc["U59", "place"]) == ("51-200", "1-50")
    assert (t.loc["U58", "group"], t.loc["U58", "place"]) == ("51-200", "51-200")


def test_a_price_problem_asks_for_its_quotes_again(monkeypatch, tmp_path):
    """A quote saved before the open, read after it, is older than the market's day: the retry must not read it again."""
    from stockreport.research import fresh, rating, save
    monkeypatch.setattr(rating, "folder", lambda m, c: tmp_path)
    monkeypatch.setattr(rating.markets, "rules_changed", lambda: 0.0)
    monkeypatch.setattr(facts, "build", lambda m, c, t: {"fresh": fresh(tmp_path / "tencent.json", 0)})
    save(tmp_path / "tencent.json", {"price": 5.15})
    saved = {"built": f"{date.today()} 09:20", "quote": {"problem": None}}
    save(tmp_path / "facts.json", saved)
    assert rating.fact_sheet_of("cn", "600029", date.today()) == saved  # a sound price: the day's sheet
    save(tmp_path / "facts.json", saved | {"quote": {"problem": "价格过期"}})
    assert rating.fact_sheet_of("cn", "600029", date.today()) == {"fresh": False} and (tmp_path / "tencent.json").exists()
