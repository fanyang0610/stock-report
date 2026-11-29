"""Tencent (no key): CN's second source for the daily quote (qt.gtimg.cn, 60 codes a call, GBK, fields split by ~: 3
price, 4 previous close, 30 time (YYYYMMDDhhmmss), 39 PE-TTM, 45 total market value (100m CNY), 46 P/B, 73 total
shares; checked 2026-10-19 on 600519 and 688146), and the backup of Yahoo's daily bars in every market (stage 33).

Bars (web.ifzq.gtimg.cn, verified 2026-11-29 against Yahoo on 12 US and 10 HK names): `fqkline` gives raw bars as
traded (a date range, at most ~1,000 bars a call), `usfqkline` / `hkfqkline` (and `fqkline` for CN) forward-adjusted
ones (qfq; the last `count` bars, the dates ignored). US symbols need their exchange suffix (NVDA.OQ, BRK.B.N), which the
quote's field 2 gives. The US adjustment is multiplicative, HK's and CN's subtract each dividend (additive), so a
return is read from the raw closes and only an event day (an ex-dividend day or a split, where the adjusted series
stops being the raw one less a constant or over a constant) takes the adjusted series' move: the day's total return,
as Yahoo's adjusted close gives it. Volumes are in shares in the US and HK (Yahoo's)."""

import logging
import re
import time
from datetime import date, timedelta

import pandas as pd

from stockreport.config import CONFIG, DATA
from stockreport.fetch import Blocked, Http, NoBars, each, merge, write

log = logging.getLogger(__name__)
URL = "https://qt.gtimg.cn/q="
KLINE = "https://web.ifzq.gtimg.cn/appstock/app/{}/get"
ADJUSTED = {"us": "usfqkline", "hk": "hkfqkline", "cn": "fqkline"}
INDEX = {"us": ("us.INX", "SPX"), "hk": ("hkHSI", "HSI"), "cn": ("sh510300", "510300")}  # research's: CN's CSI 300 fund
SESSION = {"us": "US", "hk": "HK", "cn": "SH"}  # the market's key in the kline's market status ("HK_close_已休市")
MAX_BARS = 1000  # a larger count is refused ("limit error")
PATH = DATA / "quotes" / "cn_tencent.csv.gz"
FIELDS = {"price": 3, "prev_close": 4, "pe_ttm": 39, "mcap": 45, "pb": 46, "shares": 73}
THROTTLED = {"since": None}  # this run's: Tencent's bars answered 501 with a challenge page (2026-11-29, ~600 calls)


class TencentHttp(Http):
    """A 501 from the bars' host is Tencent's throttle (an anti-bot page, not a server fault): no retry, and every later
    bars call in this run fails at once, so the backup stops at the first block. The quotes' host passes."""

    def request(self, method: str, url: str, params: dict | None = None, data: dict | None = None, ok=(200,), tries: int = 4):
        if "ifzq" not in url:
            return super().request(method, url, params=params, data=data, ok=ok, tries=tries)
        if THROTTLED["since"]:
            raise Blocked(f"Tencent's bars throttled since {THROTTLED['since']}")
        resp = super().request(method, url, params=params, data=data, ok=tuple(ok) + (501,), tries=tries)
        if resp.status_code == 501:
            THROTTLED["since"] = time.strftime("%H:%M:%S")
            log.warning("Tencent's bars throttled (HTTP 501): stopped")
            raise Blocked(f"Tencent's bars throttled (HTTP 501 from {url})")
        return resp


make_http = lambda pace=0.3: TencentHttp(min_interval=pace, headers={"User-Agent": "Mozilla/5.0"})
PACE = 1.5  # the bars' gap between calls, one at a time: Tencent throttled ~600 calls in 110 s, then ~300 in 190 s
http = make_http()


def parse(text: str) -> pd.DataFrame:
    """One row per quote line: code, session date, the FIELDS as numbers (market value in CNY)."""
    rows = []
    for line in text.split(";"):
        if '"' not in line:
            continue
        v = line.split('"')[1].split("~")
        if len(v) <= max(FIELDS.values()):
            continue
        num = lambda i: pd.to_numeric(v[i], errors="coerce")
        rows.append({"code": v[2], "date": f"{v[30][:4]}-{v[30][4:6]}-{v[30][6:8]}"}
                    | {k: num(i) for k, i in FIELDS.items()})
    df = pd.DataFrame(rows, columns=["code", "date", *FIELDS])
    df["mcap"] *= 1e8
    return df


def update_quotes(codes: list[str]) -> None:
    """Today's Tencent quote for `codes` (6-digit A-share codes)."""
    prefixed = [("sh" if c.startswith("6") else "sz") + c for c in codes]
    frames = [parse(http.get(URL + ",".join(prefixed[i:i + 60])).content.decode("gbk", "replace"))
              for i in range(0, len(prefixed), 60)]
    df = pd.concat(frames)
    if len(df) < 0.9 * len(codes):
        raise RuntimeError(f"Tencent returned {len(df)} quotes for {len(codes)} codes")
    write(df, PATH)
    log.info("tencent quotes: %d stocks for %s", len(df), df["date"].max())


def load() -> pd.DataFrame:
    return pd.read_csv(PATH, dtype={"code": str, "date": str}).set_index("code") if PATH.exists() else pd.DataFrame()


def prefixed(market: str, code: str) -> str:
    if market == "cn":
        return ("bj" if code.startswith(("4", "8", "92")) else "sh" if code.startswith(("5", "6", "9")) else "sz") + code
    return market + code


def parse_symbols(text: str, market: str) -> dict[str, str]:
    """The kline symbol of each quoted code: a US code with its exchange suffix (quote field 2, usNVDA.OQ)."""
    out = {}
    for line in text.split(";"):
        if '"' in line and "=" in line:
            key, v = line.split("=")[0].strip().removeprefix("v_"), line.split('"')[1].split("~")
            if len(v) > 2 and v[2]:
                out[key[len(market):]] = "us" + v[2] if market == "us" else key
    return out


def symbols(client: Http, market: str, codes: list[str]) -> dict[str, str]:
    if market != "us":
        return {c: prefixed(market, c) for c in codes}
    out = {}
    for i in range(0, len(codes), 60):
        text = client.get(URL + ",".join(prefixed(market, c) for c in codes[i:i + 60])).content.decode("gbk", "replace")
        out |= parse_symbols(text, market)
    return out


def kline(payload: dict, symbol: str) -> tuple[pd.DataFrame, bool]:
    """A kline response's bars (date, close, volume; attrs: "unit", the closes' last decimal place, and "events", the
    days a raw bar names a dividend or a split: 每股分配0.27美元, 每1股拆分成2股, 末期息2.93港元) and whether its market's
    session is open now (its market status: then the last bar, today's, isn't a close yet)."""
    data = (payload.get("data") or {}).get(symbol) or {}
    rows = next((data[k] for k in ("qfqday", "day", "qfqmonth", "month") if data.get(k)), [])
    df = pd.DataFrame([r[:6] for r in rows], columns=["date", "open", "close", "high", "low", "volume"])
    df.attrs["events"] = [r[0] for r in rows if len(r) > 6 and isinstance(r[6], dict)  # a raw bar's corporate action
                          and (r[6].get("FHcontent") or r[6].get("hgcgContent"))]  # (dividend; split), as text
    places = max((len(x.split(".")[1]) for x in df["close"].head(20) if "." in str(x)), default=2)
    events = df.attrs["events"]
    df = df[["date", "close", "volume"]].assign(close=lambda x: x["close"].astype(float), volume=lambda x: x["volume"].astype(float))
    df.attrs |= {"unit": 10.0 ** -places, "events": events}
    status = "|".join((data.get("qt") or {}).get("market") or [])
    return df, bool(re.search(r"\b(US|HK|SH)_open", status))


def nice(ratio: float) -> float:
    """A split ratio as the simplest fraction within 2.5% (5/2 for 2.56: 3636's split of 2026-10-15 came with a
    dividend the same day), else as measured."""
    for q in range(1, 11):
        if (p := round(ratio * q)) and abs(p / q / ratio - 1) <= 0.025:
            return p / q
    return ratio


def parse_bars(code: str, raw: pd.DataFrame, adj: pd.DataFrame | None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Rows (date, code, close, prev_close, volume, amount) as the price tables store them: the close as traded and
    the previous close the day's total return implies; and the events (code, date, kind, value): an ex-dividend day's
    amount per share as then traded (`div`), a split's ratio as Yahoo gives it (`split`: 2 for 2-for-1, 0.5 for a
    1-for-2 consolidation). The first bar has no return and is dropped; without adjusted bars (an index) a day's
    previous close is the day before's.
    Reading the events: a day whose adjusted move implies a previous close below 80% or above 105% of the raw one is a
    split (a spin-off too, as Yahoo has it), its return the adjusted series'. With the raw closes before each split put
    on today's basis (the split as a simple fraction: `nice`), the adjusted close is either the raw close less a constant (HK's, CN's and some US series:
    dividends subtracted) or over a constant (most US series: dividends as factors), whichever holds on more days (a factor on a tie); a
    day where it breaks by more than both series' rounding (two units of their last decimal) is an ex-dividend day,
    whose total return is the raw close over the previous close less the dividend. Every other day's return is the raw
    closes', exact."""
    df = raw.drop_duplicates("date").sort_values("date").reset_index(drop=True)
    prev, events = df["close"].shift(1), []
    if adj is not None and len(adj) and len(df) > 1:
        q = df["date"].map(adj.drop_duplicates("date").set_index("date")["close"])
        noise = 2.1 * max(raw.attrs.get("unit", 0.01), adj.attrs.get("unit", 0.01))
        implied = df["close"] * q.shift(1) / q
        f = implied / prev
        split = ((f < 0.8) | (f > 1.05)).fillna(False)
        n = (1 / f).where(split, 1.0).fillna(1.0)
        basis = lambda x: x[::-1].cumprod()[::-1].shift(-1).fillna(1.0)  # each day's raw close on today's basis
        d_ratio = ((df["close"] / q) / (df["close"].shift(1) / q.shift(1)) - 1).abs()  # (a factor needs no basis)
        d_off = lambda later: (df["close"] / later - q).shift(1) - (df["close"] / later - q)
        plain = ~split & d_ratio.notna()
        simple = n.map(lambda x: nice(x) if x != 1.0 else 1.0)  # a dividend on a split's day moves the measured ratio
        additive = (d_off(basis(simple)).abs() <= noise)[plain].mean() > (d_ratio <= noise / q + 2e-5)[plain].mean()
        if additive:
            n = simple
        later = basis(n)
        d_off = d_off(later)
        div = prev - d_off * later if additive else implied
        event = plain & ((d_off.abs() > noise) if additive else (d_ratio > noise / q + 2e-5)) & (div < prev)
        prev = prev.where(~event, div).where(~split, implied)
        for i in df.index[split]:
            events.append({"code": code, "date": df["date"][i], "kind": "split", "value": round(n[i], 4)})
        for i in df.index[event]:
            events.append({"code": code, "date": df["date"][i], "kind": "div", "value": round(df["close"][i - 1] - prev[i], 6)})
    first = (df["date"].iloc[0], df["close"].iloc[0]) if len(df) else (None, None)
    df = df.assign(code=code, prev_close=prev.round(4), amount=(df["close"] * df["volume"]).round(0)).dropna(subset=["prev_close"])
    df.attrs["first"] = first  # the first bar (no return of its own): the day the stored rows end, in update_prices
    return (df[["date", "code", "close", "prev_close", "volume", "amount"]],
            pd.DataFrame(events, columns=["code", "date", "kind", "value"]).sort_values("date", ignore_index=True))


def history(client: Http, market: str, symbol: str, code: str, start: date, period: str = "day",
            adjusted: bool | None = True) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Bars and events from `start` (the day before it gives the first return), without today's while its session is
    open: raw bars by date, adjusted ones counted back from the latest; `adjusted=None`: only when a raw bar after the
    first names a dividend or a split (the daily backup: one call for most stocks)."""
    span = (date.today() - start).days
    count = min(MAX_BARS, span // 28 + 3 if period == "month" else span * 5 // 7 + 10)
    got = client.get(KLINE.format("fqkline"), params={"param": f"{symbol},{period},{start},,{count},"}).json()
    raw, open_now = kline(got, symbol)
    adj = None
    if adjusted or (adjusted is None and any(d > raw["date"].min() for d in raw.attrs.get("events", []))):
        got = client.get(KLINE.format(ADJUSTED[market]), params={"param": f"{symbol},{period},,,{min(MAX_BARS, len(raw) + 5)},qfq"}).json()
        adj = kline(got, symbol)[0]
    if open_now and len(raw) and period == "day":
        raw = raw[raw["date"] < raw["date"].max()]
    return parse_bars(code, raw, adj)


def dividends(events: pd.DataFrame) -> pd.DataFrame:
    """The events' dividends (code, ex_date, dps) on today's share basis, as Yahoo's: divided by the later splits."""
    splits, divs = events[events["kind"] == "split"], events[events["kind"] == "div"]
    later = lambda c, d: float(splits.loc[(splits["code"] == c) & (splits["date"] > d), "value"].prod())
    return pd.DataFrame({"code": divs["code"], "ex_date": divs["date"],
                         "dps": [v / later(c, d) for c, d, v in zip(divs["code"], divs["date"], divs["value"])]})


def parse_day(text: str) -> pd.DataFrame:
    """Batch quotes' day (code without its market prefix, date, price, prev, volume): US and HK volumes in shares, as
    the bars' (checked 2026-11-29 on AAPL, 00700, 00016)."""
    rows = []
    for line in text.split(";"):
        if '"' in line and "=" in line:
            key, v = line.split("=")[0].strip().removeprefix("v_"), line.split('"')[1].split("~")
            stamp = re.sub(r"\D", "", v[30]) if len(v) > 30 else ""
            if len(stamp) >= 8:
                rows.append({"code": key[2:], "date": f"{stamp[:4]}-{stamp[4:6]}-{stamp[6:8]}", "price": float(v[3] or "nan"),
                             "prev": float(v[4] or "nan"), "volume": float(v[6] or "nan")})
    return pd.DataFrame(rows, columns=["code", "date", "price", "prev", "volume"])


def quoted_day(old: pd.DataFrame, quotes: pd.DataFrame, latest: str, before: str, tick: float = 0.006) -> pd.DataFrame:
    """The latest day's rows from the batch quotes, for the stocks whose stored bars end the trading day before and
    whose quote's previous close is their stored close (to the price's rounding): no gap and no corporate action
    (an ex-date or a split moves the previous close), so the day's return is the stored close's. Others need bars."""
    last = old.sort_values("date").drop_duplicates("code", keep="last").set_index("code")
    q = quotes[quotes["date"] == latest].drop_duplicates("code").set_index("code")
    q = q[q.index.isin(last.index[last["date"] == before])]
    stored = last["close"].reindex(q.index)
    ok = (q["prev"] - stored).abs() <= tick + 1e-5 * stored  # about a price unit: US cents, HK's 3 decimals
    q = q[ok & (q["price"] > 0)]
    return pd.DataFrame({"date": latest, "code": q.index, "close": q["price"].values, "prev_close": stored[q.index].values,
                         "volume": q["volume"].values, "amount": (q["price"] * q["volume"]).round(0).values})


def update_prices(today: date, codes: list[str], market: str) -> str | None:
    """Yahoo's daily bars blocked or failing: the days since each stock's last stored day, into the same table
    (prices/<market>.csv.gz). The index's bars (S&P 500, Hang Seng; one call) are the trading calendar, as Yahoo's.
    The latest day comes from the batch quotes (60 stocks a call) for every stock with no gap and no corporate action
    (quoted_day); the others take their bars (one call, the adjusted series too where a bar names a dividend or a split),
    one at a time at PACE, stopping at Tencent's first throttle. The days written are remembered
    (<market>_backup_days.txt), and Yahoo's bars replace them when it answers again (yahoo.update_prices), dividends
    and splits included; until then a bar's dividends and splits go to Yahoo's tables, and an ex-date whose quote
    doesn't move the previous close would read as an ordinary day (not yet seen on a trading day)."""
    from stockreport.fetch import yahoo
    path, splits = yahoo.PRICES.with_name(f"{market}.csv.gz"), yahoo.SPLITS.with_name(f"{market}_splits.csv.gz")
    keep_from = today - timedelta(days=CONFIG["universe"]["history_days"])
    old = yahoo.load_prices(market) if path.exists() else pd.DataFrame(columns=["date", "code", "close"])
    last = old.groupby("code")["date"].max()
    stored = old.sort_values("date").drop_duplicates("code", keep="last").set_index("code")["close"] if len(old) else pd.Series(dtype=float)
    start = lambda c: date.fromisoformat(last[c]) if c in last else keep_from
    client = make_http(PACE)
    index_symbol, index_code = INDEX[market]
    try:
        index, _ = history(client, market, index_symbol, index_code, start(index_code), adjusted=False)
    except Exception as e:  # its quote: the day after its last stored one, when the quote's previous close is that day's
        log.warning("tencent %s index bars: %s; its quote instead", market, e)
        quote = parse_day(client.get(URL + index_symbol).content.decode("gbk", "replace")).assign(code=index_code)
        if len(quote) and quote["date"].iloc[0] <= last[index_code]:
            return None  # no trading day since the last stored one
        index = quoted_day(old, quote, quote["date"].iloc[0], last[index_code]) if len(quote) else quote.iloc[:0]
        if index.empty:
            raise RuntimeError(f"Tencent: no {market.upper()} trading calendar (index bars throttled, quote off its last close)") from e
    if index.empty:  # no trading day since the last stored one (a weekend, a holiday): nothing to add
        return None
    latest = index["date"].max()
    days = sorted(set(old["date"]) | set(index["date"]))
    before = days[days.index(latest) - 1]
    behind = [c for c in codes if last.get(c, "") < latest]
    text = "".join(client.get(URL + ",".join(prefixed(market, c) for c in behind[i:i + 60])).content.decode("gbk", "replace")
                   for i in range(0, len(behind), 60))
    day = quoted_day(old, parse_day(text), latest, before, 0.0011 if market == "hk" else 0.006)
    sym = symbols(client, market, [c for c in behind if c not in set(day["code"])])
    todo = [(c, sym[c], start(c)) for c in behind if c in sym]
    log.info("tencent %s: %d stocks behind %s, %d from the quotes, %d need bars (%d without a Tencent symbol)", market,
             len(behind), latest, len(day), len(todo), len([c for c in behind if c not in set(day["code"]) and c not in sym]))
    frames, events = [old, index, day], []
    for i, got in enumerate(each(lambda: client, lambda h, j: history(h, market, j[1], j[0], j[2], adjusted=None), todo, 1), 1):
        if got and len(got[0]):
            c = got[0]["code"].iloc[0]
            rows = got[0][got[0]["date"] > last.get(c, "")].copy()
            day, close = got[0].attrs.get("first", (None, None))
            if len(rows) and c in last and day == last[c] and close:  # the first new day's return on the stored close,
                rows.iloc[0, rows.columns.get_loc("prev_close")] *= stored[c] / close  # so a switch isn't a move (02525)
            frames.append(rows)
            events.append(got[1])
        if i % 100 == 0:
            log.info("tencent %s bars: %d of %d", market, i, len(todo))
    new = pd.concat(frames[1:])
    df = pd.concat([old, new]).drop_duplicates(["date", "code"], keep="last")
    write(df[df["date"] >= keep_from.isoformat()].sort_values(["date", "code"]), path)
    marks = backup_days(market)
    marks.write_text("\n".join(sorted(set(marks.read_text().split() if marks.exists() else []) | set(index["date"]))))
    ev = pd.concat(events) if events else pd.DataFrame(columns=["code", "date", "kind", "value"])
    if (ev["kind"] == "div").any():
        merge(yahoo.DIVIDENDS.with_name(f"{market}_dividends.csv.gz"), dividends(ev), ["code", "ex_date"])
    if (ev["kind"] == "split").any():
        merge(splits, ev[ev["kind"] == "split"].rename(columns={"value": "ratio"})[["code", "date", "ratio"]], ["code", "date"])
    missing = sorted(set(behind) - set(new.loc[new["date"] == latest, "code"]))
    if len(missing) > MISSING_SHARE * len(codes):  # the build would drop them all (2026-11-07: 469 of 800): not built
        raise RuntimeError(f"Tencent gave {market.upper()}'s {latest} for {len(behind) - len(missing)} of {len(behind)} "
                           f"stocks behind ({'bars throttled' if THROTTLED['since'] else 'no bars'}); the rows got are kept")
    return f"价格来自腾讯（{latest}）" + (f"，{len(missing)} 只缺当日数据未参与排名（{' '.join(missing[:8])}{' 等' if len(missing) > 8 else ''}）"
                                          if missing else "")


MISSING_SHARE = 0.05  # at most this share of the stocks without the latest day: dropped (rule 5), the market built


backup_days = lambda market: DATA / "prices" / f"{market}_backup_days.txt"


def research(market: str, code: str, today: date) -> dict[str, pd.DataFrame]:
    """sources.prices' tables from Tencent when Yahoo's fail: two years of daily bars for the stock and its index, ~11
    years of month-end closes as traded (raw monthly bars), and the dividends (on today's share basis, as Yahoo's) and
    splits the daily bars show. Older splits come from the daily build's saved split table (Yahoo's) where the company
    is in it; older dividends are left out (facts.left_out says so): monthly bars can't be read for them (an additive
    series with years of dividends taken off makes ordinary months look like splits: the stage 33 review, 00388)."""
    from stockreport.fetch import yahoo
    client = make_http()
    symbol = symbols(client, market, [code]).get(code)
    if not symbol:
        raise RuntimeError(f"no Tencent symbol for {code}")
    first = today - timedelta(days=731)
    daily, ev = history(client, market, symbol, code, first)
    if len(daily) < 2:  # none, or one: all Tencent gives a 北交所 code (bj920000, 2026-11-30), or a first day's
        raise NoBars(f"no Tencent bars for {code}")
    index_symbol, index_code = INDEX[market]
    index, _ = history(client, market, index_symbol, index_code, first, adjusted=market == "cn")
    monthly, _ = history(client, market, symbol, code, date(today.year - 11, today.month, 1), "month", adjusted=False)
    monthly = monthly.assign(month=monthly["date"].str[:7])
    monthly = monthly[monthly["month"] < today.strftime("%Y-%m")]
    listed = monthly["date"].min() if len(monthly) < MAX_BARS and len(monthly) < 11 * 12 else None
    saved = yahoo.SPLITS.with_name(f"{market}_splits.csv.gz")
    older = pd.read_csv(saved, dtype={"code": str, "date": str}) if market != "cn" and saved.exists() else pd.DataFrame()
    older = older[(older["code"] == code) & (older["date"] < daily["date"].min())] if len(older) else older
    splits = pd.concat([older.reindex(columns=["code", "date", "ratio"]),
                        ev[ev["kind"] == "split"].rename(columns={"value": "ratio"})[["code", "date", "ratio"]]])
    ret = monthly["close"] / monthly["prev_close"] - 1
    return {"daily": pd.concat([daily, index]).assign(source="Tencent"), "dividends": dividends(ev).reset_index(drop=True),
            "monthly": pd.DataFrame({"code": code, "month": monthly["month"], "close": monthly["close"], "ret": ret.round(6),
                                     "listed": listed}).reset_index(drop=True),
            "splits": splits.reset_index(drop=True)}
