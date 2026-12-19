"""Stage 33 (D2, D7): Tencent's bars as Yahoo's backup, the switch, the spread of the weekly refreshes, the FX backup,
the research inputs Yahoo alone gives, and the month-end snapshots kept."""

import json
import os
import time
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from stockreport import cleanup, report, universe
from stockreport.fetch import Blocked, Http, backed, stale, tencent, yahoo
from stockreport.research import facts, rating, sources

SAMPLE = json.loads((Path(__file__).parent / "data" / "tencent_bars_sample.json").read_text())


def bars(key: str):
    s = SAMPLE[key]
    raw, _ = tencent.kline(s["raw"], s["symbol"])
    adj, _ = tencent.kline(s["adj"], s["symbol"])
    return tencent.parse_bars(key.split("_")[1], raw, adj)


def ret(rows: pd.DataFrame, day: str) -> float:
    r = rows.set_index("date").loc[day]
    return r["close"] / r["prev_close"] - 1


def test_us_dividend_day_takes_the_total_return():
    """AAPL went ex 0.27 on 2026-11-12 (Yahoo: close 354.88, prev 355.36 from its adjusted close; raw prev 355.63)."""
    rows, ev = bars("us_AAPL")
    assert rows.set_index("date").loc["2026-11-12", "close"] == 354.88
    assert ret(rows, "2026-11-12") == pytest.approx(354.88 / 355.36 - 1, abs=6e-5)  # Yahoo's return
    assert ret(rows, "2026-11-11") == pytest.approx(355.63 / 348.51 - 1, abs=1e-9)  # an ordinary day: the raw closes
    assert list(ev["kind"]) == ["div"] and ev["date"].iloc[0] == "2026-11-12" and ev["value"].iloc[0] == pytest.approx(0.27, abs=0.02)


def test_us_split_is_an_event_not_a_fall():
    """APH split 2-for-1 on 2026-09-03 (Yahoo's split table: 2.0); the day's return is the adjusted series', no -50%."""
    rows, ev = bars("us_APH")
    split = ev[ev["kind"] == "split"]
    assert list(split["date"]) == ["2026-09-03"] and split["value"].iloc[0] == pytest.approx(2.0, abs=0.001)
    assert abs(ret(rows, "2026-09-03")) < 0.1


def test_hk_additive_dividend_is_read_exactly():
    """00016 went ex 2.93 on 2026-11-10 (Yahoo's 2.93): Tencent's HK adjustment subtracts it, so the amount is exact."""
    rows, ev = bars("hk_00016")
    assert list(ev["kind"]) == ["div"] and ev["date"].iloc[0] == "2026-11-10" and ev["value"].iloc[0] == pytest.approx(2.93, abs=1e-6)
    r = rows.set_index("date")
    assert r.loc["2026-11-10", "prev_close"] == pytest.approx(r.loc["2026-11-09", "close"] - 2.93, abs=1e-4)


def test_hk_split_with_a_dividend_the_same_day():
    """03636: 5-for-2 split on 2026-10-15 with a dividend the same day; the ratio read as 5/2 (Yahoo's 2.5), and the
    June dividend found before the split (0.3725 as then traded, Yahoo's 0.1493 on today's basis x 2.5)."""
    rows, ev = bars("hk_03636")
    split, divs = ev[ev["kind"] == "split"], ev[ev["kind"] == "div"]
    assert list(split["value"]) == [2.5] and list(split["date"]) == ["2026-10-15"]
    assert list(divs["date"]) == ["2026-06-17"] and divs["value"].iloc[0] == pytest.approx(0.149348 * 2.5, rel=0.01)


def test_us_series_with_subtracted_dividends():
    """TSM's adjusted series subtracts dividends (as HK's): the model is chosen per series; 2026-09-16's 1.10."""
    _, ev = bars("us_TSM")
    assert list(ev["kind"]) == ["div"] and ev["date"].iloc[0] == "2026-09-16" and ev["value"].iloc[0] == pytest.approx(1.1, abs=0.01)


def test_index_without_adjustment_and_open_session():
    raw = pd.DataFrame({"date": ["2026-11-25", "2026-11-27"], "close": [7060.33, 7262.61], "volume": [1.0, 1.0]})
    rows, ev = tencent.parse_bars("SPX", raw, None)
    assert len(rows) == 1 and rows["prev_close"].iloc[0] == 7060.33 and ev.empty
    payload = {"data": {"hkHSI": {"day": [["2026-11-27", "1", "2", "3", "1", "5"]],
                                  "qt": {"market": ["2026-11-30 10:01:00|HK_open_交易中|SH_open_交易中|US_close_已休市"]}}}}
    assert tencent.kline(payload, "hkHSI")[1] is True
    payload["data"]["hkHSI"]["qt"]["market"] = ["2026-11-29 19:21:28|HK_close_已休市|SH_close_已休市|US_close_已休市"]
    assert tencent.kline(payload, "hkHSI")[1] is False


def test_symbols_and_ratios():
    assert tencent.parse_symbols(SAMPLE["quote_us"], "us") == {"NVDA": "usNVDA.OQ", "BRK.B": "usBRK.B.N"}
    assert tencent.prefixed("cn", "688795") == "sh688795" and tencent.prefixed("cn", "000001") == "sz000001"
    assert tencent.nice(2.5524) == 2.5 and tencent.nice(0.5003) == 0.5 and tencent.nice(9.87) == 10


def test_blocked_yahoo_fails_at_once_then_retries(tmp_path, monkeypatch):
    monkeypatch.setattr(yahoo, "BLOCK", tmp_path / "blocked.json")
    monkeypatch.setattr(yahoo, "BLOCKS", tmp_path / "blocks.csv")
    calls = []

    class Ok:
        status_code = 200

    def answer(self, method, url, **kw):
        calls.append(url)
        if answer.status == 403 and "yahoo.com" in url:
            raise RuntimeError(f"HTTP 403 from {url}")
        return Ok
    answer.status = 403
    monkeypatch.setattr(Http, "request", answer)
    client = yahoo.make_http()
    with pytest.raises(Blocked):
        client.get("https://query1.finance.yahoo.com/v8/finance/chart/^GSPC")
    with pytest.raises(Blocked):  # no request sent: the block is remembered
        yahoo.make_http().get("https://query1.finance.yahoo.com/v8/finance/chart/NVDA")
    assert len(calls) == 1 and yahoo.blocked()
    assert client.get("https://qt.gtimg.cn/q=usNVDA") is Ok  # other hosts pass
    state = json.loads(yahoo.BLOCK.read_text())
    yahoo.BLOCK.write_text(json.dumps(state | {"retry": time.time() - 1}))  # the retry time has come
    answer.status = 200
    class NotFound:
        status_code = 404
    monkeypatch.setattr(Http, "request", lambda self, method, url, **kw: NotFound)
    yahoo.make_http().get("https://fc.yahoo.com")  # the cookie page's 404 doesn't end the block
    assert yahoo.BLOCK.exists()
    monkeypatch.setattr(Http, "request", answer)
    assert client.get("https://query1.finance.yahoo.com/v8/finance/chart/NVDA") is Ok
    assert not yahoo.BLOCK.exists() and yahoo.BLOCKS.read_text().startswith("since,until\n" + state["since"])


def test_backed_switches_to_the_backup():
    def blocked():
        raise Blocked("Yahoo blocked")
    assert backed(blocked, lambda: "腾讯日线（2026-11-27）") == "腾讯日线（2026-11-27）"
    assert backed(lambda: None, lambda: pytest.fail("not needed")) is None


def test_ecb_rates_and_report_line():
    payload = {"amount": 1.0, "base": "USD", "date": "2026-11-27", "rates": {"CNY": 6.6544, "HKD": 7.8282, "EUR": 0.91266}}
    assert yahoo.parse_ecb(payload, {"HKD", "TWD"}) == [{"currency": "HKD", "per_usd": 7.8282, "date": "2026-11-27"}]
    today = date(2026, 11, 30)
    assert report.stale_line("2026-11-30", today, [], ["腾讯日线（2026-11-27）"]) == "今日 Yahoo 受阻，腾讯日线（2026-11-27）"
    assert report.stale_line("2026-11-23", today, [], []) == "今日未能更新，沿用 2026-11-23 的名单"
    assert report.stale_line("2026-11-30", today, [], []) == ""


def test_switch_day_anchored_on_the_stored_close():
    """02525, 2026-11-27: Tencent's close of the stored day (11.60) differs from Yahoo's stored 11.91; the first new
    day runs from the stored close (+6.97%, Yahoo's), not from Tencent's (+9.8%): the switch isn't a move."""
    raw = pd.DataFrame({"date": ["2026-11-26", "2026-11-27"], "close": [11.60, 12.74], "volume": [1.0, 1.0]})
    rows, _ = tencent.parse_bars("02525", raw, raw.copy())
    day, close = rows.attrs["first"]
    assert (day, close) == ("2026-11-26", 11.60)
    prev = rows["prev_close"].iloc[0] * 11.91 / close
    assert 12.74 / prev - 1 == pytest.approx(12.74 / 11.91 - 1)


def test_weekly_refresh_spreads_oldest_first(tmp_path):
    path = tmp_path / "t.csv.gz"
    codes = [f"C{i:02d}" for i in range(14)]
    fetched = ["2026-11-24"] * 12 + ["2026-11-30", "2026-11-15"]  # one fetched today, one 15 days ago
    pd.DataFrame({"code": codes, "fetched": fetched}).to_csv(path, index=False, compression="gzip")
    today = date(2026, 11, 30)
    assert stale(path, codes, today) == ["C13"]  # due only: as before
    got = stale(path, codes, today, spread=True)
    assert got == ["C13", "C00"]  # due first, then the oldest, up to 14 / 7 = 2 a day; never today's
    assert stale(path, codes, date(2026, 12, 1), spread=True) == codes[:12] + ["C13"]  # a week on: all due


def test_old_trend_counts_as_missing_revisions():
    t = pd.DataFrame({"eps_e2": [2.0, 3.0], "eps_e2_90": [1.9, 2.5], "fetched": ["2026-11-29", "2026-11-10"]},
                     index=["A", "B"])
    info = {}
    out = universe.recent_trend(t, date(2026, 11, 30), info)
    assert out.loc["A", "eps_e2_90"] == 1.9 and pd.isna(out.loc["B", "eps_e2"]) and info["revisions_old"] == 1


def test_pre_open_quote_dates_nothing():
    assert sources.quote_date("20261130091812", "cn") is None  # the call auction: no trade yet
    assert sources.quote_date("20261130093001", "cn") == "2026-11-30"
    assert sources.quote_date("2026/11/30 09:10:00", "hk") is None and sources.quote_date("2026-11-27 13:00:01", "us") == "2026-11-27"


def test_research_without_yahoo_value_inputs(monkeypatch):
    monkeypatch.setattr(facts, "covered", lambda path, code: code != "NONE")  # the saved Yahoo tables' analysts
    g = {"street_missing": "Yahoo 摘要无法取得"}
    assert facts.unavailable("us", "ZZZ", g, {}, "ordinary") == ["收入预测（Yahoo 摘要无法取得）"]
    assert facts.unavailable("us", "ZZZ", g, {}, "bank") == []  # its value uses no revenue forecasts
    assert facts.unavailable("us", "NONE", g, {}, "ordinary") == []  # Yahoo has no analysts for it anyway
    assert facts.unavailable("hk", "00388", g, {"source": "Eastmoney 研报一致预期"}, "ordinary") == []  # an A+H line's
    assert facts.unavailable("hk", "00388", g, {"source": "Yahoo"}, "broker") == ["盈利预测（Yahoo 摘要无法取得）"]
    assert facts.unavailable("cn", "600900", g, {"revenue": {"2027": 1.0}, "eps": {"2027": 1.0}}, "ordinary") == []
    assert facts.unavailable("us", "ZZZ", {}, {}, "ordinary") == []
    status, why, _ = rating.flags({"market": "us", "code": "ZZZ", "unavailable": ["收入预测（Yahoo 摘要无法取得）"]})
    assert status == "不评级" and "收入预测" in why


def test_month_end_snapshots_are_kept(tmp_path, monkeypatch):
    monkeypatch.setattr(cleanup, "DATA", tmp_path)
    for day, markets in (("2026-09-15", "cn us hk"), ("2026-09-29", "cn us hk"), ("2026-09-30", "cn us"), ("2026-10-30", "cn us hk"),
                         ("2026-10-31", "cn"), ("2026-11-02", "cn us hk")):
        for m in markets.split():
            (tmp_path / "snapshots" / day).mkdir(parents=True, exist_ok=True)
            (tmp_path / "snapshots" / day / f"{m}.csv.gz").write_text("x")
    kept = {p.name for p in cleanup.month_ends(date(2026, 12, 15))}
    assert kept == {"2026-09-29", "2026-09-30", "2026-10-30", "2026-10-31", "2026-11-02"}  # HK's last of September: 09-29
    assert [p.name for p in cleanup.expired(date(2026, 12, 15)) if p.parent.name == "snapshots"] == ["2026-09-15"]
    assert {p.name for p in cleanup.month_ends(date(2026, 11, 15))} == {"2026-09-29", "2026-09-30", "2026-10-30", "2026-10-31"}


def test_backup_dividends_on_todays_basis():
    ev = pd.DataFrame({"code": ["APH", "APH", "APH"], "date": ["2026-06-23", "2026-09-03", "2026-09-22"],
                       "kind": ["div", "split", "div"], "value": [0.25, 2.0, 0.125]})
    d = tencent.dividends(ev)
    assert list(d["dps"]) == [0.125, 0.125] and list(d["ex_date"]) == ["2026-06-23", "2026-09-22"]


def test_release_without_a_notice_date():
    """HK statements carry no filing date (NaN from the table): the next quarter's end stands in (stage 32's refetch
    test crashed on it for every HK company)."""
    from stockreport.research import judge
    f = {"latest": {"period": "2026-09-30", "notice": float("nan")}, "consensus": {}}
    filings = [{"date": "2026-11-05", "title": "Third Quarter Results", "kind": "earnings"}]
    assert judge.release(f, filings, date(2026, 11, 29)) is None  # before 2026-12-30: not a later period
    assert judge.release(f, filings[:0] + [{"date": "2027-01-05", "title": "Results", "kind": "earnings"}], date(2027, 1, 6))


def test_raw_bar_events_and_tencent_throttle(monkeypatch):
    payload = {"data": {"usAPH.N": {"day": [
        ["2026-09-02", "150.0", "151.20", "152", "149", "100"],
        ["2026-09-03", "76.0", "75.90", "77", "75", "200", {"FHcontent": "", "hgcgContent": "每1股拆分成2股", "cqr": "2026-09-03"}],
        ["2026-09-04", "76.0", "76.10", "77", "75", "200", {}]]}}}
    raw, _ = tencent.kline(payload, "usAPH.N")
    assert raw.attrs["events"] == ["2026-09-03"] and raw.attrs["unit"] == 0.01

    class Resp:
        status_code = 501
    calls = []
    monkeypatch.setattr(Http, "request", lambda self, method, url, **kw: calls.append(url) or Resp())
    monkeypatch.setitem(tencent.THROTTLED, "since", None)
    client = tencent.make_http()
    with pytest.raises(Blocked):
        client.get(tencent.KLINE.format("fqkline"), params={"param": "usKO.N,day,,,5,"})
    with pytest.raises(Blocked):  # stopped: no second call
        client.get(tencent.KLINE.format("fqkline"), params={"param": "usPEP.OQ,day,,,5,"})
    assert len(calls) == 1 and tencent.THROTTLED["since"]


def test_old_yahoo_summary_keeps_only_the_profile(tmp_path, monkeypatch):
    path = tmp_path / "street.json"
    path.write_text(json.dumps({"target_mean": 200.0, "country": "United States", "estimates": {"0y": {"revenue": 1e9}}}))
    old = time.time() - 9 * 86400
    os.utime(path, (old, old))

    def blocked(*a):
        raise Blocked("Yahoo blocked")
    monkeypatch.setattr(sources, "summary", blocked)
    street, why = facts.street_of(tmp_path, "us", "ZZZ", date.today(), False)
    assert street == {k: ("United States" if k == "country" else None) for k in facts.PROFILE} and why == "Yahoo 摘要停在 9 天前"
    os.utime(path, (time.time() - 2 * 86400,) * 2)  # within `statements` days: used as it is
    assert facts.street_of(tmp_path, "us", "ZZZ", date.today(), False) == (json.loads(path.read_text()), None)


def test_latest_day_from_the_batch_quotes():
    text = ('v_hk00700="100~腾讯控股~00700~352.000~341.000~340.000~35593034.0~0~0~352.000~0~0~0~0~0~0~0~0~0~352.000~0~0~0~0~0'
            '~0~0~0~0~35593034.0~2026/11/27 16:09:04~11.000~3.23";v_hk00016="100~新鸿基地产~00016~107.700~106.700~107~2852095.0'
            '~0~0~0~0~0~0~0~0~0~0~0~0~0~0~0~0~0~0~0~0~0~0~0~2026/11/27 16:09:05";')
    q = tencent.parse_day(text)
    assert list(q["code"]) == ["00700", "00016"] and q["date"].iloc[0] == "2026-11-27" and q["volume"].iloc[0] == 35593034.0
    old = pd.DataFrame({"date": ["2026-11-26", "2026-11-26"], "code": ["00700", "00016"], "close": [341.0, 109.63]})
    day = tencent.quoted_day(old, q, "2026-11-27", "2026-11-26")
    assert list(day["code"]) == ["00700"]  # 00016's previous close moved (an ex-date): its bars instead
    assert day.iloc[0][["close", "prev_close", "amount"]].tolist() == [352.0, 341.0, round(352.0 * 35593034)]
    assert tencent.quoted_day(old.assign(date="2026-11-25"), q, "2026-11-27", "2026-11-26").empty  # a gap: bars


def test_equibles_revenue_slot():
    """The documented response (equibles.com/docs/api/endpoints/analyst-estimates), trimmed: fiscal years' averages."""
    from stockreport.research import us
    row = lambda period, stat, value, **kw: {"metric": "Revenue", "period": period, "dimensions": None, "unit": "USD",
                                             "statistic": stat, "analyst": None, "value": value} | kw
    payload = {"provider": "Aggregated", "data": [
        row("Q ending 2026-10-31", "Average", "108976837760"), row("FY ending 2027-01-31", "Average", "330000000000"),
        row("FY ending 2027-01-31", "Low", "300000000000"), row("FY ending 2028-01-31", "Average", "420000000000"),
        row("FY ending 2028-01-31", "Average", "9000000000", dimensions="Gaming"), {"metric": "EPS", "period": "FY ending 2027-01-31",
                                                                                  "statistic": "Average", "value": "4.1"}]}
    assert us.parse_equibles(payload) == {"revenue": {"2027": 330e9, "2028": 420e9}, "currency": "USD", "provider": "Aggregated"}
    assert us.parse_equibles({"status": "NothingFound", "data": []}) == {}
    g = {"street_missing": "Yahoo 摘要无法取得", "revenue_second": {"revenue": {"2027": 330e9}}}
    assert facts.unavailable("us", "NVDA", g, {}, "ordinary") == []  # the second source covers the value's input


def test_a_silent_host_gets_one_short_try_until_it_answers(monkeypatch):
    """Nasdaq unreachable on 2026-12-18 and 19: four tries of 30 seconds for each of 156 companies."""
    import httpx
    from stockreport import fetch
    asked, up = [], []

    def answer(request):
        asked.append((request.url.host, request.extensions["timeout"]["read"]))
        if request.url.host == "down.test" and not up:
            raise httpx.ReadTimeout("silent")
        return httpx.Response(200, json={})
    monkeypatch.setattr(fetch, "SILENT", set())
    monkeypatch.setattr(fetch.time, "sleep", lambda s: None)
    http = Http(min_interval=0.0)
    http.client = httpx.Client(transport=httpx.MockTransport(answer), timeout=30.0)
    for tries in (4, 1, 1):
        asked.clear()
        with pytest.raises(RuntimeError, match="giving up"):
            http.get("https://down.test/a")
        assert len(asked) == tries and asked[0][1] == (30.0 if tries == 4 else fetch.SHORT)
    http.get("https://up.test/a")
    assert asked[-1] == ("up.test", 30.0)  # another host keeps its tries
    up.append(1)
    http.get("https://down.test/a")
    http.get("https://down.test/a")
    assert asked[-1] == ("down.test", 30.0)  # it answered: as before
