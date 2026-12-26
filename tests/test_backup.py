"""Tencent's bars as Yahoo's backup, the switch, the spread of the weekly refreshes, the FX backup,
the research inputs Yahoo alone gives, and the month-end snapshots kept."""

import json
import os
import time
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from stockreport import cleanup, report, universe
from stockreport.fetch import Blocked, Http, backed, nasdaq, stale, tencent, upsert_each, yahoo
from stockreport.research import facts, gather, rating, sources, us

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
    both = [nasdaq.AHEAD + "公司名单甲", "腾讯日线", nasdaq.AHEAD + "盈利预测乙"]
    assert report.stale_line("2026-11-30", today, [], both) == "今日 Yahoo 受阻，腾讯日线；Nasdaq 未响应，公司名单甲；盈利预测乙"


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
    monkeypatch.setattr(gather, "covered", lambda path, code: code != "NONE")  # the saved Yahoo tables' analysts
    g = {"street_missing": "Yahoo 摘要无法取得"}
    none, some = {"eps": {}}, {"eps": {"2027": 1.0}}
    assert gather.unavailable("us", "ZZZ", g, none) == ["盈利预测（Yahoo 摘要无法取得）"]
    assert gather.unavailable("us", "NONE", g, none) == []  # Yahoo has no analysts for it anyway
    assert gather.unavailable("us", "ZZZ", g, some) == []  # another source's forecasts
    assert gather.unavailable("cn", "600900", g, none) == [] and gather.unavailable("us", "ZZZ", {}, none) == []
    status, why, _ = rating.flags({"market": "us", "code": "ZZZ", "unavailable": ["盈利预测（Yahoo 摘要无法取得）"]})
    assert status == "不评级" and "盈利预测" in why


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
    street, why = gather.street_of(tmp_path, "us", "ZZZ", date.today(), False)
    assert street == {k: ("United States" if k == "country" else None) for k in gather.PROFILE} and why == "Yahoo 摘要停在 9 天前"
    os.utime(path, (time.time() - 2 * 86400,) * 2)  # within `statements` days: used as it is
    assert gather.street_of(tmp_path, "us", "ZZZ", date.today(), False) == (json.loads(path.read_text()), None)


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


def test_a_company_report_gives_nasdaq_one_short_try(monkeypatch):
    """Each report is a process of its own: four tries of 30 seconds made every US one 2.5 minutes longer."""
    import httpx
    from stockreport import fetch
    asked = []

    def silent(request):
        asked.append(request.extensions["timeout"]["read"])
        raise httpx.ReadTimeout("silent")
    monkeypatch.setattr(fetch, "SILENT", set())
    monkeypatch.setitem(nasdaq.DOWN, "refused", 0)
    http = us.nasdaq()
    http.client = httpx.Client(transport=httpx.MockTransport(silent), timeout=http.client.timeout)
    with pytest.raises(RuntimeError, match="giving up"):
        us.data(http, "analyst/MSFT/ratings")
    assert asked == [fetch.SHORT]
    with pytest.raises(Blocked):  # nor any of its other pages
        us.nasdaq().get("https://api.nasdaq.com/api/quote/MSFT/short-interest")


def test_nasdaq_is_asked_once_a_run_and_comes_back_by_itself(tmp_path, monkeypatch):
    monkeypatch.setitem(nasdaq.DOWN, "refused", 0)
    monkeypatch.setattr(nasdaq, "CONSENSUS", tmp_path / "consensus.csv.gz")
    codes = [f"C{i}" for i in range(20)]
    pd.DataFrame({"code": codes, "analysts": 5, "e1_year": "2026-12", "eps_e1": 1.0, "eps_e2": 2.0, "eps_e3": 3.0,
                  "fetched": "2026-12-01"}).to_csv(nasdaq.CONSENSUS, index=False, compression="gzip")
    calls, up = [], []
    rows = [{"fiscalEnd": f"Dec {y}", "consensusEPSForecast": e, "noOfEstimates": 7} for y, e in ((2026, 4.0), (2027, 5.0), (2028, 6.0))]

    class Ok:
        json = staticmethod(lambda: {"data": {"yearlyForecast": {"rows": rows}}})

    def answer(self, method, url, **kw):
        calls.append(url)
        if not up:
            raise RuntimeError(f"giving up on {url}: ReadTimeout")
        return Ok
    monkeypatch.setattr(Http, "request", answer)
    with pytest.raises(RuntimeError):
        nasdaq.update_list()
    note = backed(lambda: nasdaq.update_consensus(date(2026, 12, 26), codes), lambda: "backup")
    assert note == "backup" and len(calls) == 1  # the forecasts didn't ask again
    monkeypatch.setitem(nasdaq.DOWN, "refused", 0)  # the next run is a new process
    up.append(1)
    assert backed(lambda: nasdaq.update_consensus(date(2026, 12, 27), codes), lambda: "backup") is None
    got = nasdaq.forecasts(date(2026, 12, 27))
    assert (got["eps_e1"] == 4.0).all() and (got["since"] == "").all() and (got["analysts"] == 7).all()


def test_a_company_refused_alone_is_not_nasdaq_down(monkeypatch):
    monkeypatch.setitem(nasdaq.DOWN, "refused", 0)

    def answer(self, method, url, **kw):
        raise RuntimeError(f"giving up on {url}: HTTP 502")
    monkeypatch.setattr(Http, "request", answer)
    for _ in range(nasdaq.REFUSED):
        nasdaq.check()
        with pytest.raises(RuntimeError):
            nasdaq.make_http().get("https://api.nasdaq.com/api/analyst/X/earnings-forecast")
    with pytest.raises(Blocked):
        nasdaq.check()


def test_a_step_in_which_every_company_failed_failed(tmp_path):
    def fails(http, item):
        raise RuntimeError("no answer")
    ask = lambda fn, n: upsert_each(tmp_path / "t.csv.gz", lambda: None, fn, list(range(n)), date(2026, 12, 26), 2, "test")
    with pytest.raises(RuntimeError, match="none of 6"):
        ask(fails, 6)
    ask(fails, 2)  # so few: the companies' own fault
    ask(lambda http, i: {"code": str(i)} if i == 3 else fails(http, i), 6)


TREND = {"e1_year": "2026-12", "currency": "USD", "fetched": "2026-12-26", "analysts": 9,
         "eps_e1": 11.0, "eps_e1_7": 11.0, "eps_e1_30": 10.0, "eps_e1_60": 10.0, "eps_e1_90": 10.0,
         "eps_e2": 24.0, "eps_e2_7": 24.0, "eps_e2_30": 20.0, "eps_e2_60": 20.0, "eps_e2_90": 16.0}


def test_nasdaqs_forecasts_move_with_yahoos_change():
    day = date(2026, 11, 26)  # 30 days before Yahoo's answer
    assert nasdaq.then(TREND, "eps_e2", day) == 20.0 and nasdaq.then(TREND, "eps_e2", date(2026, 10, 12)) == 18.0  # 75 days: halfway
    eps, first, _ = nasdaq.moved([5.0, 6.0, 7.0], "2026-12", day, TREND)
    assert eps == pytest.approx([5.5, 7.2, 8.4]) and first == "2026-12"  # Nasdaq's level, the third year as the second
    eps, first, _ = nasdaq.moved([5.0, 6.0, 7.0], "2025-12", day, TREND)  # reported since: its second year is this one
    assert eps[:2] == pytest.approx([6.6, 8.4]) and pd.isna(eps[2]) and first == "2026-12"
    eps, _, _ = nasdaq.moved([-0.5, 0.1, 0.3], "2026-12", day, TREND | {"eps_e1": -1.0, "eps_e1_30": -1.2, "eps_e2": 0.2, "eps_e2_30": 0.05})
    assert eps == pytest.approx([-0.3, 0.25, 0.45])  # a loss, and a base near zero: by the difference
    assert all(pd.isna(x) for x in nasdaq.moved([5.0, 6.0, 7.0], "2022-12", day, TREND)[0])  # no common year
    assert nasdaq.moved([5.0, 6.0, 7.0], "2026-12", date(2026, 12, 26), TREND) == ([5.0, 6.0, 7.0], "2026-12", False)  # as old as Yahoo's: no change


def test_a_trend_table_saved_before_this_years_forecast_was_kept():
    old = {k: v for k, v in TREND.items() if not k.startswith("eps_e1") and k not in ("eps_e2_7", "eps_e2_30", "eps_e2_60")}
    eps, _, told = nasdaq.moved([5.0, 6.0, 7.0], "2026-12", date(2026, 11, 11), old)  # 45 of 90 days: from 20 to 24
    assert eps == pytest.approx([5.0, 7.2, 8.4]) and told


def test_a_long_silence_is_moved_step_by_step(tmp_path, monkeypatch):
    monkeypatch.setattr(nasdaq, "CONSENSUS", tmp_path / "consensus.csv.gz")
    monkeypatch.setattr(yahoo, "US_TREND", tmp_path / "trend.csv.gz")
    pd.DataFrame({"code": ["A", "B"], "analysts": 5, "e1_year": "2026-12", "eps_e1": 5.0, "eps_e2": 6.0, "eps_e3": 7.0,
                  "fetched": ["2026-10-27", "2026-12-22"]}).to_csv(nasdaq.CONSENSUS, index=False, compression="gzip")
    pd.DataFrame([TREND | {"code": c} for c in "AB"]).to_csv(yahoo.US_TREND, index=False, compression="gzip")
    line = nasdaq.forecast_backup(date(2026, 12, 26), ["A", "B"])
    assert "2026-10-27 至 2026-12-22" in line and "1 家" in line
    got = pd.read_csv(nasdaq.CONSENSUS).set_index("code")
    assert got.loc["A", ["eps_e1", "fetched", "anchor"]].tolist() == [5.5, "2026-10-27", "2026-12-26"] and got.loc["B", "eps_e1"] == 5.0
    assert stale(nasdaq.CONSENSUS, ["A", "B"], date(2026, 12, 27)) == ["A"]  # asked for the first day Nasdaq answers
    later = {k: v * 2 if k in ("eps_e1", "eps_e1_7") else v for k, v in TREND.items() if k != "fetched"} | {"eps_e1_30": 11.0, "fetched": "2027-01-25"}
    pd.DataFrame([later | {"code": "A"}]).to_csv(yahoo.US_TREND, index=False, compression="gzip")
    a = nasdaq.forecasts(date(2027, 1, 25)).loc["A"]
    assert a["eps_e1"] == pytest.approx(11.0) and a["since"] == "2026-10-27"  # doubled since the last step, not counted twice


def test_the_list_without_nasdaq():
    saved = pd.DataFrame({"code": ["OLD", "SQ", "WDS", "TWO", "SPLT", "SMALL"], "listing": "x Common Stock", "last": [10.0, 10.0, 10.0, 10.0, 300.0, 1.0],
                          "name": ["Old Inc", "Block Inc", "Woodside", "Two", "Split", "Small"], "mcap": [9e9, 9e9, 9e9, 9e9, 9e9, 1e8], "sector": "s",
                          "industry": "i", "country": "United States", "fetched": "2026-12-17T06:36", "nasdaq": "2026-12-17"})
    live = pd.DataFrame([("TWO", "Two", 11.0, 5e9, "2010-01-04"), ("SPLT", "Split", 100.0, 9.3e9, "2010-01-04"), ("NEW", "New", 50.0, 7e9, "2026-12-21"),
                         ("TWO.B", "Two", 11.0, 6e9, "2026-12-21"), ("OLD.PA", "Old Inc", 25.0, 3e9, "2010-01-04"), ("GOLD.T", "A trust", 27.0, 9e9, "2010-01-04"), ("XYZ", "Block, Inc.", 12.0, 9e9, "2015-11-19"),
                         ("WDS", "Woodside", 9.0, None, None)], columns=["code", "name", "last", "mcap", "first"])
    ciks = pd.Series({"TWO": 2, "TWO.B": 2, "SPLT": 3, "NEW": 4, "XYZ": 5})
    before = pd.Series({"TWO": 4.6e8, "SPLT": 9.3e7})
    late = nasdaq.stand_in(saved, live, 2e9, ciks, before / 2, "2026-12-26T06:40").set_index("code")
    assert late.loc["TWO", "mcap"] / late.loc["TWO", "last"] == pytest.approx(9e8 * 5e9 / 11 / 2.3e8)  # Yahoo's count jumped since the last build
    got = nasdaq.stand_in(saved, live, 2e9, ciks, before, "2026-12-26T06:40").set_index("code")
    assert list(got.index) == ["XYZ", "WDS", "TWO", "SPLT", "SMALL", "NEW"]  # OLD is gone, SQ has a new symbol
    assert got.loc["TWO", "mcap"] / got.loc["TWO", "last"] == 9e8 and got.loc["TWO", "last"] == 11.0  # Nasdaq's count, today's price
    assert got.loc["WDS", ["mcap", "last"]].tolist() == [8.1e9, 9.0]  # the screener leaves it out: its quote
    assert got.loc["SPLT", "mcap"] == pytest.approx(9.3e9)  # three for one: Yahoo's count
    assert got.loc["NEW", ["industry", "nasdaq"]].tolist() == ["", ""] and got["nasdaq"].max() == "2026-12-17"


def test_a_company_report_reads_the_lists_forecast(tmp_path, monkeypatch):
    lists = pd.DataFrame({"analysts": [5], "e1_year": ["2026-12"], "eps_e1": [5.5], "eps_e2": [7.2], "eps_e3": [8.4], "fetched": ["2026-12-14"], "since": ["2026-12-14"], "adjusted": [True]}, index=["ZZZ"])
    monkeypatch.setattr(nasdaq, "forecasts", lambda today: lists)
    today, old = date(2026, 12, 26), date(2026, 12, 14)
    saved = {"source": "Nasdaq", "eps": {"2026": 5.0, "2027": 6.0, "2028": 7.0}, "target_mean": 90.0, "analysts": 5}
    c = us.standing("ZZZ", saved, old, today)
    assert c["eps"] == {"2026": 5.5, "2027": 7.2, "2028": 8.4} and "2026-12-14" in c["stood_in"]
    assert us.standing("ZZZ", saved, today, today) is saved  # Nasdaq answered today
    street = {"estimates": {"0y": {"end": "2026-12-31", "eps": 9.0}, "+1y": {"end": "2027-12-31", "eps": 11.0}}, "target_mean": 100.0, "analysts": 20}
    out = facts.consensus("us", {"street": street, "consensus": c}, 2025)
    assert out["eps"]["2026"] == 5.5 and out["target_mean"] == 100.0 and out["analysts"] == 20
    monkeypatch.setattr(yahoo, "crumb_http", lambda: None)
    monkeypatch.setattr(yahoo, "us_trend", lambda client, code: TREND | {"eps_e1_7": 10.0, "eps_e2_7": 20.0})
    assert us.standing("OTHER", saved, old, today)["eps"] == pytest.approx({"2026": 5.5, "2027": 7.2, "2028": 8.4})  # not in the lists
    monkeypatch.setattr(yahoo, "us_trend", lambda client, code: pytest.fail("silent"))
    monkeypatch.setattr(yahoo, "crumb_http", lambda: (_ for _ in ()).throw(Blocked("Yahoo blocked")))
    kept = us.standing("OTHER", saved, old, today)  # no change known: none claimed
    assert kept["eps"] == saved["eps"] and "2026-12-14" in kept["stood_in"] and "调整" not in kept["stood_in"]
    none = us.standing("OTHER", None, None, today)
    assert facts.consensus("us", {"street": street, "consensus": none}, 2025)["eps"] == {} and "未列入" in none["stood_in"]
