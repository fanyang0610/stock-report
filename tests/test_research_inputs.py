"""Stage 37: the forecast inputs. Fresh forecasts, the rest of the year's check, the twelve-month windows, the closest
profitable companies and a missing operating income."""

from datetime import date

import pandas as pd
import pytest

from stockreport.fetch import rd, sec
from stockreport.research import cn, compare, facts, forecasts, peers, rating, sheet, sources, value

TODAY = date(2026, 11, 30)


def broker(day, name, eps, profit=None):
    return {"date": day, "broker": name, "name": name, "eps": {"2027": eps}, "profit": {"2027": profit}}


def consensus(*brokers):
    return {"source": "Eastmoney 研报一致预期", "eps": {"2027": 1.0}, "brokers": list(brokers)}


def test_brokers_since_the_results_count_first():
    old = [broker("2026-08-20", "a", 0.8), broker("2026-09-01", "e", 0.9)]
    new = [broker("2026-10-29", "a", 2.0), broker("2026-11-03", "b", 3.0), broker("2026-11-10", "c", 4.0)]
    got = forecasts.fresh(consensus(*old, *new), "2026-10-29", None, TODAY)  # a's latest only; the day itself counts
    assert got["eps"] == {"2027": 3.0} and got["eps_panel"] == {"2027": 1.0} and got["eps_range"] == {"2027": [2.0, 4.0]}
    assert got["freshness"] == {"since": "2026-10-29", "brokers": 4, "fresh": 3, "status": "fresh"}
    assert forecasts.fresh(got, "2026-11-20", None, TODAY) is got  # chosen once


def test_few_fresh_brokers_widen_the_range():
    got = forecasts.fresh(consensus(broker("2026-08-20", "a", 0.8), broker("2026-11-03", "b", 3.0)), "2026-10-29", None, TODAY)
    assert got["freshness"]["status"] == "few" and got["eps"] == {"2027": 3.0}
    assert got["eps_range"] == {"2027": [0.8, 3.0]}  # every dated broker and the source's average


def test_without_a_fresh_broker_the_average_stays_marked():
    got = forecasts.fresh(consensus(broker("2026-08-20", "a", 3.0)), "2026-10-29", None, TODAY)
    assert got["freshness"]["status"] == "old" and got["eps"] == {"2027": 1.0}
    stale = forecasts.fresh(consensus(broker("2026-05-01", "a", 3.0)), "2026-04-30", None, TODAY)  # over 180 days (I/B/E/S)
    assert stale["freshness"]["status"] == "old"
    for c, since in ((consensus(), "2026-10-29"), (consensus(broker("2026-11-03", "b", 3.0)), None)):
        assert forecasts.fresh(c, since, None, TODAY)["freshness"]["status"] == "undated"  # Nasdaq's, Yahoo's averages


def test_an_eps_on_an_older_share_count_is_its_profit_over_todays():
    assert forecasts.on_shares(2.0, 200.0, 200.0) == 1.0  # a 10-for-10 bonus since the report
    assert forecasts.on_shares(2.0, 210.0, 100.0) == 2.0  # perpetuals' coupons: the same shares
    assert forecasts.on_shares(0.03, 200.0, 100.0) == 0.03 and forecasts.on_shares(2.0, None, 100.0) == 2.0


MOORE = {"period": "2026-09-30", "months": 9, "revenue": 3288616730.51, "ni": 37697317.32, "step": 1552307664.26,
         "step_months": 3, "prior": 784599222.88, "year": 1505525060.52}  # 688795


def test_an_impossible_rest_of_the_year_marks_the_forecast_old():
    r = forecasts.remaining("cn", MOORE, 3825692727.27)  # 0.54bn for Q4 after 1.55bn in Q3
    assert r["old"] and r["rest"] == pytest.approx(537e6, rel=1e-3) and r["pace"] == MOORE["step"]
    assert r["pattern"] == pytest.approx(3288616730.51 * (1505525060.52 - 784599222.88) / 784599222.88)
    steady = {"months": 9, "revenue": 300.0, "step": 100.0, "step_months": 3, "prior": 270.0, "year": 360.0}
    assert not forecasts.remaining("cn", steady, 400.0)["old"]
    assert forecasts.remaining("cn", steady, 300.0 + 78.0)["old"]  # 78% of both: under the 5th percentile (79%)
    assert forecasts.remaining("cn", steady, 300.0 + 153.0)["old"]  # too high is as old (152%)
    seasonal = steady | {"step": 40.0, "prior": 270.0, "year": 400.0}  # a strong last quarter (144) after a weak third
    assert not forecasts.remaining("cn", seasonal, 440.0)["old"]
    for gone in ({"step": None}, {"prior": None}):  # the bounds are measured on both the pace and last year's pattern
        assert forecasts.remaining("us", steady | gone, 330.0) is None
    assert forecasts.remaining("cn", steady, 290.0) is None  # below what is reported: revenue_years rejects it


def test_the_range_reads_the_first_year_every_forecast_is_a_profit():
    near_zero = {"eps": {"2026": 0.045, "2027": 2.5}, "eps_range": {"2026": [-0.7, 0.32], "2027": [0.74, 2.64]}}
    assert forecasts.eps_range(near_zero) == pytest.approx((0.74 / 2.5, 2.64 / 2.5))  # 688795: not -16 to 7 times
    assert forecasts.eps_range({"eps": {"2027": 1.0}, "eps_range": {"2027": [-0.2, 1.5]}}) == pytest.approx((-0.2, 1.5))  # no such year
    yahoo = {"eps": {"2027": 2.0}, "eps_yahoo": {"2027": 4.0}, "yahoo_years": {"2027": {"eps_low": 3.0, "eps_high": 5.0}}}
    assert forecasts.eps_range(yahoo) == (0.75, 1.25) and forecasts.eps_range({"eps": {"2027": -1.0}}) is None


def test_the_notes_say_what_was_done():
    cons = {"freshness": {"status": "undated"}, "eps": [1.0], "split": "even", "split_profit": "reported", "reported_months": 9}
    text = "".join(compare.forecast_notes(cons))
    assert "没有各家券商的日期" in text and "没有本财年已披露的数字" not in text and "利润先扣除已披露的部分" in text
    mismatch = cons | {"remaining": {"old": True, "year": "2026", "months": 9}}
    assert "可能偏旧，也可能口径不同" in "".join(compare.forecast_notes(mismatch))
    assert "没有本财年已披露的数字" in "".join(compare.forecast_notes(cons | {"reported_months": None, "split_profit": "revenue"}))


def test_windows_follow_the_reported_part_of_the_year():
    x = {"months": 9, "revenue": 60.0, "prior": 50.0, "year": 100.0}
    shape, how = forecasts.split(x, 100.0, False)  # 60 of 100 in nine months
    assert how == "reported" and sum(shape) == pytest.approx(1) and sum(shape[:9]) == pytest.approx(0.6)
    rev = {"2026": 100.0, "2027": 200.0}
    assert forecasts.forward(rev, 12, date(2026, 10, 1), 0, shape) == pytest.approx(40 + 120)  # an even spread: 175
    assert sum(forecasts.split(x, 100.0, True)[0][:9]) == pytest.approx(0.5)  # an old forecast: last year's nine months
    assert forecasts.split(x, None, False)[1] == "last year" and forecasts.split(None, 100.0, False)[1] == "even"
    # the profit's reported part on the forecast's own basis: 7 of 10 in nine months, so 3 are left
    assert forecasts.forward({"2026": 10.0, "2027": 20.0}, 12, date(2026, 10, 1), 0, shape, ("2026", 9, 7.0)) == pytest.approx(3 + 12)


def test_profit_keeps_one_pattern_in_every_year(monkeypatch):
    # 80 of 100 in nine months (a weak last quarter), every year +10%: each window grows 10%, not by the pattern's gap
    monkeypatch.setattr(forecasts.yahoo, "load_fx", lambda: {"CNY": 1.0})
    f = {"market": "cn", "summary": {"fy_latest": "2025-12-31"}, "latest": {"period": "2026-09-30"}, "valuation": {"ttm": {"ni": 100.0}},
         "progress": {"period": "2026-09-30", "months": 9, "revenue": 75.0, "ni": 80.0, "step": 25.0, "step_months": 3},
         "consensus": {"source": "Eastmoney 研报一致预期", "currency": "CNY", "freshness": {"status": "fresh"},
                       "eps": {"2026": 10.0, "2027": 11.0, "2028": 12.1}, "revenue": {"2026": 100.0, "2027": 110.0, "2028": 121.0}}}
    got = forecasts.consensus_years(f, {"shares": 10.0, "currency": "CNY"}, TODAY)
    assert got["split_profit"] == "own" and got["eps"] == pytest.approx([2 + 8.8, 2.2 + 9.68])
    assert got["eps"][1] / got["eps"][0] == pytest.approx(1.1) and got["revenue"] == pytest.approx([25 + 82.5, 27.5 + 90.75])
    f["progress"]["ni"] = 120.0  # more than the year's forecast: no share, taken off the year
    got = forecasts.consensus_years(f, {"shares": 10.0, "currency": "CNY"}, TODAY)
    assert got["split_profit"] == "reported" and got["eps"][0] == pytest.approx(-2 + 11 * 0.75)


def test_reported_profit_only_on_the_forecasts_basis(monkeypatch):
    monkeypatch.setattr(forecasts.yahoo, "load_fx", lambda: {"USD": 0.14})
    k = {"shares": 10.0, "currency": "CNY"}
    x = {"period": "2026-09-30", "months": 9, "ni": 70.0}
    east = lambda status: {"consensus": {"source": "Eastmoney 研报一致预期", "freshness": {"status": status}}}
    assert forecasts.eps_so_far(east("few"), k, "2026", x) == ("2026", 9, 7.0)
    assert forecasts.eps_so_far(east("old"), k, "2026", x) is None  # an older forecast doesn't hold the results
    q = [{"quarter": m, "eps": e} for m, e in (("2025-12", 9.0), ("2026-03", 1.0), ("2026-06", 2.0), ("2026-09", 3.0))]
    nasdaq = {"consensus": {"source": "Nasdaq", "currency": "USD", "actuals": q}, "latest": {"period": "2026-09-30"}}
    k = {"shares": 10.0, "currency": "USD"}
    assert forecasts.eps_so_far(nasdaq, k, "2026", x) == ("2026", 9, 6.0)  # this year's three quarters, not four
    nasdaq["consensus"]["actuals"] = q[2:]
    assert forecasts.eps_so_far(nasdaq, k, "2026", x) is None  # a quarter missing


def test_what_is_reported_of_the_year():
    row = lambda p, m, r: {"period": p, "months": m, "revenue": r, "ni": r / 10}
    st = pd.DataFrame([row("2025-06-30", 6, 40.0), row("2025-09-30", 9, 70.0), row("2025-12-31", 12, 100.0),
                       row("2026-03-31", 3, 20.0), row("2026-06-30", 6, 50.0), row("2026-09-30", 9, 90.0)])
    assert sheet.progress(st) == {"period": "2026-09-30", "months": 9, "revenue": 90.0, "ni": 9.0, "step": 40.0,
                                  "step_months": 3, "prior": 70.0, "year": 100.0}
    half = sheet.progress(st[st["months"].isin([6, 12])])  # a half-year reporter: one step of six months
    assert (half["step"], half["step_months"], half["prior"]) == (50.0, 6, 40.0)
    assert sheet.progress(st[st["months"] == 12]) is None
    vals = {("2025-01-01", "2025-12-31"): 100.0, ("2025-01-01", "2025-09-30"): 70.0, ("2026-01-01", "2026-09-30"): 90.0,
            ("2026-07-01", "2026-09-30"): 40.0}
    assert sec.year_to_date(vals, "2026-09-30") == {"revenue": 90.0, "months": 9, "step": 40.0, "step_months": 3,
                                                    "prior": 70.0, "year": 100.0}
    assert sec.year_to_date(vals, "2025-12-31") is None
    quarters = [["2025-03-31", 8.0], ["2026-03-31", 10.0], ["2026-06-30", 12.0]]
    got = facts.yahoo_progress({"period": "2026-06-30", "quarters": quarters}, "2025-12-31", 40.0)
    assert (got["months"], got["revenue"], got["step"], got["prior"]) == (6, 22.0, 12.0, None)  # a quarter a year earlier missing
    assert facts.yahoo_progress({"period": "2026-06-30", "quarters": quarters[2:]}, "2025-12-31", 40.0) is None


def test_the_day_of_the_latest_results():
    assert facts.results_day({"period": "2026-09-30", "notice": "2026-10-29"}, [], None) == "2026-10-29"
    assert facts.results_day({"period": "2026-09-30", "notice": "2026-10-29"}, [], {"date": "2026-11-20"}) == "2026-11-20"
    filings = [{"date": "2026-11-12", "kind": "earnings", "title": "季度業績公佈"}, {"date": "2026-10-30", "kind": "earnings", "title": "董事會會議日期"}]
    assert facts.results_day({"period": "2026-09-30", "notice": float("nan")}, filings, None) == "2026-11-12"


def test_the_brokers_rows():
    row = {"PUBLISH_DATE": "2026-11-03 00:00:00", "ORG_CODE": "10004938", "ORG_NAME_ABBR": "国盛证券", "YEAR1": 2025, "YEAR_MARK1": "A",
           "EPS1": -2.13, "YEAR2": 2026, "YEAR_MARK2": "E", "EPS2": -0.23, "PARENT_NETPROFIT2": -109000000,
           "YEAR3": 2027, "YEAR_MARK3": "E", "EPS3": 2.36, "PARENT_NETPROFIT3": 1107000000}
    assert cn.broker_rows([row]) == [{"date": "2026-11-03", "broker": "10004938", "name": "国盛证券", "eps": {"2026": -0.23, "2027": 2.36},
                                      "profit": {"2026": -109000000.0, "2027": 1107000000.0}}]


def members(n=30):
    """n semiconductor companies (gross margin 20-78%, R&D 1-15%, operating margin half the gross) and n others of the
    sector with the same figures but a 5% margin."""
    rows = [{"market": "cn", "code": f"{j}{i:05d}", "name": f"{j}{i}", "issuer": f"{j}{i}", "gross": 0.20 + 0.02 * i,
             "rd": 0.01 + 0.005 * i, "margin": (0.20 + 0.02 * i) / 2 if j == 6 else 0.05, "sector": "Technology",
             "industry": "Semiconductor" if j == 6 else "Computers"} for j in (6, 3) for i in range(n)]
    return pd.DataFrame(rows)


def test_the_closest_profitable_companies_in_business():
    me = {"market": "us", "code": "X", "issuer": None, "sector": "Technology", "industry": "Semiconductor", "gross": 0.54, "rd": 0.095}
    got = peers.closest(members(), me)
    assert len(got) == 10 and 0.2 < got["margin"].median() < 0.35 and (got["industry"] == "Semiconductor").mean() >= 0.7
    assert got["gross"].between(0.40, 0.68).all()  # not every kind of company
    assert "60017" not in set(peers.closest(members(), me | {"market": "cn", "code": "600017", "issuer": "617"})["name"])
    heavy = peers.closest(members(), me | {"rd": 0.90})  # R&D far above every member's: by percentile, the gross margin still counts
    assert heavy["gross"].between(0.45, 0.80).all()
    assert len(peers.closest(members(), me | {"gross": None})) == 0 and len(peers.closest(members(4), me)) == 0
    assert len(peers.closest(members().assign(rd=float("nan")), me | {"rd": None})) == 10  # no R&D table: gross margin alone


def test_a_missing_gross_margin_is_the_daily_builds(monkeypatch):
    monkeypatch.setattr(peers.rd, "load", lambda: pd.Series(dtype=float))
    monkeypatch.setattr(peers, "pool", lambda today: members().assign(rd=float("nan")))
    monkeypatch.setattr(peers.sheet, "snapshot", lambda m, today: pd.DataFrame({"code": ["PHM"], "gross_margin": [0.54]}))
    f = {"market": "us", "code": "PHM", "latest": {"revenue": 16.0, "gp": None}, "damodaran": {"sector": "Technology", "industry": "Semiconductor"}}
    got = peers.mature(f, TODAY)
    assert got["peers"] == 10 and got["mature_quartiles"][0] <= got["mature_margin"] <= got["mature_quartiles"][1]
    assert peers.mature(f | {"code": "X"}, TODAY)["mature_margin"] is None  # in neither: Damodaran's industry average


def test_a_company_damodaran_doesnt_classify_uses_its_own_markets_sector(monkeypatch):
    p = members().assign(own_industry=lambda d: d["industry"], own_sector=lambda d: d["sector"])
    monkeypatch.setattr(peers.rd, "load", lambda: pd.Series(dtype=float))
    monkeypatch.setattr(peers, "pool", lambda today: p)
    f = {"market": "cn", "code": "X", "latest": {"revenue": 100.0, "gp": 54.0}, "damodaran": {},
         "peers": {"by": "industry", "group": "Semiconductor"}}
    assert peers.mature(f | {"market": "us"}, TODAY)["peers"] == 0  # its own market's companies only
    f["peers"] = {"by": "industry", "group": "Semiconductor"}
    assert peers.mature(f, TODAY)["peers"] == 10 and peers.mature(f | {"peers": {}}, TODAY)["peers"] == 0


def test_rd_shares_from_the_bulk_tables():
    rows = [{"SECUCODE": "00020.HK", "REPORT_DATE": "2025-12-31 00:00:00", "STD_ITEM_NAME": n, "AMOUNT": v}
            for n, v in (("研发费用", 30.0), ("营业额", 100.0), ("营运收入", 90.0))]
    rows.append({"SECUCODE": "00001.HK", "REPORT_DATE": "2025-12-31 00:00:00", "STD_ITEM_NAME": "营运收入", "AMOUNT": 50.0})
    got = rd.shares(rd.hk_rows(rows)).set_index("code")["rd_share"]
    assert got["00020"] == pytest.approx(0.3) and "00001" not in got  # no R&D line isn't none (Tencent's is elsewhere)
    cn_rows = pd.DataFrame([{"code": "600000", "period": "2025-12-31", "revenue": 50.0, "rd": None}])
    assert rd.shares(cn_rows, none_is_zero=True)["rd_share"].tolist() == [0.0]  # 研发费用 is a line of its own in CN
    assert rd.last_year(date(2026, 4, 30)) == 2024 and rd.last_year(date(2026, 5, 1)) == 2025


def test_the_us_rd_is_the_largest_of_its_concepts(monkeypatch, tmp_path):
    frames = {rd.US_RD[0]: [{"cik": 1, "end": "2025-12-31", "val": 1.0}, {"cik": 3, "end": "2025-12-31", "val": 5.0}],
              rd.US_RD[1]: [{"cik": 1, "end": "2025-12-28", "val": 14.0}], rd.US_RD[2]: [{"cik": 2, "end": "2025-11-28", "val": 20.0}],
              rd.US_BOUGHT[0]: [{"cik": 1, "end": "2025-12-28", "val": 8.0}, {"cik": 3, "end": "2025-12-31", "val": 2.0}],
              rd.US_BOUGHT[1]: [{"cik": 1, "end": "2025-12-28", "val": 3.0}, {"cik": 3, "end": "2025-12-31", "val": 4.0}]}

    class Http:
        def get(self, url):
            return type("R", (), {"json": lambda self: {"data": frames[url.split("/")[-3]]}})()
    (tmp_path / "history").mkdir()
    pd.DataFrame({"year": [2025] * 4, "cik": [1, 2, 3, 4], "revenue": [100.0] * 4}).to_csv(tmp_path / "history" / "us_frames.csv.gz", index=False)
    monkeypatch.setattr(rd, "DATA", tmp_path)
    monkeypatch.setattr(rd.sec, "make_http", Http)
    monkeypatch.setattr(rd.sec, "load_ciks", lambda: pd.Series({"JNJ": 1, "ADBE": 2, "X": 3, "WMT": 4}))
    rd.update("us", date(2026, 11, 30))
    assert rd.load()["us"].to_dict() == pytest.approx({"JNJ": 0.14, "ADBE": 0.20, "X": 0.05})  # WMT: no tag, unknown
    assert rd.bought().dropna().to_dict() == pytest.approx({"JNJ": 0.05, "X": 0.0})  # stage 53: less what it pays for such assets


def test_a_year_end_in_a_months_first_week_is_the_month_befores(monkeypatch):
    assert forecasts.fiscal("2026-01-02") == date(2025, 12, 26) and forecasts.fiscal("2026-01-31") == date(2026, 1, 31)
    monkeypatch.setattr(forecasts.yahoo, "load_fx", lambda: {"USD": 0.14})
    f = {"market": "us", "summary": {"fy_latest": "2026-01-02"}, "latest": {"period": "2026-10-02"}, "valuation": {"ttm": {"ni": 1.0}},
         "consensus": {"source": "Nasdaq", "currency": "USD", "eps": {"2026": 1.0, "2027": 2.0, "2028": 3.0}}}
    got = forecasts.consensus_years(f, {"shares": 1.0, "currency": "USD"}, TODAY)  # Trimble: fiscal 2026 ends around New Year
    assert got["from"] == "2026-10-01" and got["eps"] == pytest.approx([0.25 + 1.5, 0.5 + 2.25])


def test_an_empty_cache_isnt_refetched_for_a_field_it_never_has(tmp_path):
    for name, text, again in (("a", "{}", False), ("b", '{"period": "x"}', True), ("c", '{"progress": null}', False)):
        (tmp_path / f"{name}.json").write_text(text)
        assert facts.predates(tmp_path / f"{name}.json", "progress") is again  # a 20-F filer's latest.json is {}


def test_the_forecast_line_shows_what_the_value_read():
    val = {"fair_value": 1.0, "inputs": {"currency": "CNY"}, "consensus": {"from": "2026-10-01", "eps": [1.0], "split": "reported",
           "revenue_years": {"2027": 6.8e9}, "freshness": {"status": "few", "since": "2026-10-29", "fresh": 2, "brokers": 9}}}
    f = {"consensus": {"eps": {"2026": 0.05, "2027": 2.5}, "revenue": {"2026": 3.0e9, "2027": 6.8e9}, "analysts": 11, "currency": "CNY"}}
    got = compare.forecast(f, val)
    assert [x["revenue"] for x in got["consensus"]] == [None, 6.8e9] and got["analysts"] == 2  # 2026's was rejected


def test_a_missing_operating_income_comes_from_the_second_source():
    # PulteGroup: SEC's data has no operating income or pretax profit
    year = {"period": "2025-12-31", "months": 12, "revenue": 17.3, "ni": 2.2, "op_income": None, "pretax": None, "interest": 0.6}
    st = pd.DataFrame([year, year | {"period": "2024-12-31", "revenue": 17.9, "ni": 3.1}]).astype({"op_income": float, "pretax": float})
    second = pd.DataFrame([{"period": "2025-12-31", "revenue": 17.3, "ni": 2.2, "op_income": 2.98, "pretax": 2.91, "interest": 0.6},
                           {"period": "2024-12-31", "revenue": 20.0, "ni": 3.1, "op_income": 3.9, "pretax": 4.0, "interest": 0.5}])
    last = {"period": "2026-09-30", "revenue": 16.0, "ni": 1.8, "op_income": None, "pretax": None}
    t = {"period": "2026-09-30", "revenue": 16.1, "ni": 1.8, "op_income": 2.4, "pretax": 2.3, "interest": 0.4}
    got, now, periods = facts.with_profit(st, last, second, t)
    assert now["op_income"] == 2.4 and sheet.ebit("us", now) == 2.4 and periods == ["TTM 2026-09-30", "2025-12-31"]
    assert got["op_income"].iloc[0] == 2.98 and pd.isna(got["op_income"].iloc[1])  # 2024's revenue 12% apart: not taken
    for bad in (t | {"revenue": 18.0}, t | {"period": "2026-06-30"}, None):  # another basis, another period, no source
        assert sheet.ebit("us", facts.with_profit(st, last, None, bad)[1]) is None
    # none anywhere: no rating, with the reason, not a loss-maker and not a crash
    gone = facts.unavailable("us", "PHM", {"no_profit": True}, {}, "general")
    assert gone and rating.flags({"unavailable": gone, "market": "us", "code": "PHM"})[0] == "不评级"
    assert facts.unavailable("us", "JPM", {"no_profit": True}, {}, "bank") == []  # valued on book
    assert facts.unavailable("us", "BIP", {"no_equity": True}, {}, "general") == ["股东权益（SEC 和 Yahoo 都没有）"]  # stage 51
    f = {"kind": "general", "summary": {}, "valuation": {"ttm": {"revenue": 16.0}}, "damodaran": {}, "history": [], "market": "us"}
    assert value.kind_of(f, {"ebit": None}, 0.05)[0] == "ordinary"


def test_yahoos_quarters_are_kept_for_the_windows():
    v = lambda d, x: {"asOfDate": d, "reportedValue": {"raw": x}, "currencyCode": "USD"}
    item = lambda n, *xs: {"meta": {"type": [n]}, n: list(xs)}
    got = sources.parse_trailing({"timeseries": {"result": [
        item("trailing" + sources.SECOND["ni"], v("2026-06-30", 9.0)),
        item("quarterly" + sources.SECOND["revenue"], v("2026-03-31", 10.0), v("2026-06-30", 12.0))]}})
    assert got["quarters"] == [("2026-03-31", 10.0), ("2026-06-30", 12.0)]
