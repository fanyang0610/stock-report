"""Yahoo (query1.finance.yahoo.com; a bare User-Agent, a full browser one gets 429): chart API daily US/HK prices and
dividends (incremental; returns from each response's adjusted close, stored as close and an implied prev_close);
fundamentals timeseries (reporting currency, weekly) for companies SEC companyfacts can't cover, and in every market
for EBIT, debt, cash, minorities and accruals (EBIT/EV, the buys' screen); '<CUR>=X' FX and daily '<CUR>CNY=X' history
(to undo Eastmoney's CNY conversion of HK figures); quoteSummary HK consensus EPS and reporting currency, and for US
and HK next year's estimate now and 90 days ago (cookie + crumb); the v7 quote's share counts (daily, 100 symbols a
call: the US share check, HK's listed shares); on Sundays annual results where SEC has none (4-5 years) and ~11 years
of month-end closes, returns and splits for US/HK stocks, their index and the FX own-history P/B needs."""

import json
import logging
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

from stockreport.config import CONFIG, DATA
from stockreport.fetch import HISTORY, Blocked, Http, each, merge, stale, upsert_each, write

log = logging.getLogger(__name__)
URL = "https://query1.finance.yahoo.com/v8/finance/chart/{symbol}"
TIMESERIES = "https://query1.finance.yahoo.com/ws/fundamentals-timeseries/v1/finance/timeseries/{symbol}"
SUMMARY = "https://query1.finance.yahoo.com/v10/finance/quoteSummary/{symbol}"
QUOTE = "https://query1.finance.yahoo.com/v7/finance/quote"
PRICES, DIVIDENDS = DATA / "prices" / "{}.csv.gz", DATA / "fundamentals" / "{}_dividends.csv.gz"
GAPS, FX, CONSENSUS = DATA / "fundamentals" / "us_yahoo.csv.gz", DATA / "fx.csv", DATA / "fundamentals" / "hk_consensus.csv.gz"
FX_CNY, HISTORY_YEARS = DATA / "fx_cny.csv.gz", 11
SHARES = DATA / "quotes" / "us_yahoo_shares.csv.gz"  # the share counts of Yahoo's quotes, for crosscheck.us_shares
HK_SHARES = DATA / "quotes" / "hk_yahoo_shares.csv.gz"  # HK-listed shares (H shares of A+H issuers): HK's free float
US_TREND = DATA / "fundamentals" / "us_trend.csv.gz"  # next year's US consensus EPS now and 90 days ago (revisions)
MONTHLY, SPLITS = HISTORY / "{}_monthly.csv.gz", HISTORY / "{}_splits.csv.gz"
# annual history columns as in sec.TAXONOMIES; capex and dividends paid are negative in Yahoo, stored positive
ANNUAL_FIELDS = {"revenue": "TotalRevenue", "gp": "GrossProfit", "op_income": "OperatingIncome", "ni": "NetIncome",
                 "ni_common": "NetIncomeCommonStockholders", "ni_cont": "NetIncomeContinuousOperations",
                 "ocf": "OperatingCashFlow", "capex": "CapitalExpenditure", "div": "CashDividendsPaid",
                 "dil_shares": "DilutedAverageShares", "equity": "StockholdersEquity", "pref": "PreferredStockEquity",
                 "assets": "TotalAssets", "liabilities": "TotalLiabilitiesNetMinorityInterest", "shares": "OrdinarySharesNumber"}
# ni (net income before preferred dividends, like SEC's NetIncomeLoss) and shares: for the US cross-checks; EBIT,
# debt, cash (with short-term investments), minorities, preferred stock and other equity interest (CN: 其他权益工具,
# the preferred shares and perpetual bonds booked as equity; elsewhere other reserves, not read):
# EBIT/EV
FIELDS = {"revenue": "TotalRevenue", "np": "NetIncomeCommonStockholders", "gp": "GrossProfit",
          "ocf": "OperatingCashFlow", "equity": "StockholdersEquity",
          "liabilities": "TotalLiabilitiesNetMinorityInterest", "assets": "TotalAssets",
          "ni": "NetIncome", "shares": "OrdinarySharesNumber", "ebit": "EBIT", "debt": "TotalDebt",
          "cash": "CashCashEquivalentsAndShortTermInvestments", "minority": "MinorityInterest",
          "pref": "PreferredStockEquity", "other_equity": "OtherEquityInterest"}
STANDIN = ("TotalRevenue", "OperatingRevenue")  # since 2026-12-08 Yahoo sends no TotalRevenue for any company; its
# OperatingRevenue is the same figure for nearly every company. Where it isn't (Novo's gross sales before rebates, 2.4 times its revenue; Alibaba's 4% lower) the
# filer's own figure stands and the cross-checks set Yahoo's aside (sheet.crosscheck, gather.trailing_or_annual).


def asked(types: str) -> str:
    """The timeseries types with each TotalRevenue's stand-in (STANDIN) asked beside it."""
    t = types.split(",")
    return ",".join(t + [x.replace(*STANDIN) for x in t if x.endswith(STANDIN[0])])


def standin(result: list[dict]) -> list[dict]:
    """Yahoo's timeseries items, an empty TotalRevenue series taken from its OperatingRevenue (STANDIN; "line" says so)."""
    got, lines = {i["meta"]["type"][0]: [v for v in i.get(i["meta"]["type"][0]) or [] if v] for i in result}, {}
    for name, values in list(got.items()):
        if name.endswith(STANDIN[1]) and values and not got.get(total := name.replace(STANDIN[1], STANDIN[0])):
            got[total], lines[total] = values, STANDIN[1]
    return [{"meta": {"type": [n]}, "line": lines.get(n), n: v} for n, v in got.items() if not n.endswith(STANDIN[1])]


BALANCE = ["equity", "liabilities", "assets", "shares", "debt", "cash", "minority", "pref", "other_equity"]
MAX_AGE_DAYS = 200  # same freshness rule as SEC
# Half-year and annual reporters (no quarterly figures in the last 400 days: BHP, Unilever, National Grid, HDFC Bank...)
# report the next half within 3-4 months of its end (UK, EU, Australian listing rules), up to ~300 days after the last.
HALF_YEAR_AGE_DAYS, QUARTERLY_WITHIN_DAYS = 300, 400
# market -> (index symbol, its code in the price table, ticker -> Yahoo symbol); the index is the
# trading calendar and the benchmark: S&P 500, Hang Seng
MARKETS = {"us": ("^GSPC", "SPX", lambda c: c.replace(".", "-")), "hk": ("^HSI", "HSI", lambda c: f"{int(c):04d}.HK"),
           "cn": (None, None, lambda c: f"{c}.{'SS' if c.startswith('6') else 'SZ'}")}  # CN: fundamentals only
BLOCK, BLOCKS = DATA / "yahoo_blocked.json", DATA / "yahoo_blocks.csv"  # the block now; each block's start and end


def blocked() -> str | None:
    """When Yahoo's current block began, while its retry time hasn't come (None: Yahoo may be asked)."""
    try:
        state = json.loads(BLOCK.read_text())
    except (FileNotFoundError, ValueError):
        return None
    return state["since"] if time.time() < state["retry"] else None


def check() -> None:
    """Fail at once while Yahoo is blocked, so a step switches to its backup or keeps its cache without waiting."""
    if since := blocked():
        raise Blocked(f"Yahoo blocked since {since}; asked again after {CONFIG['fetch']['yahoo_retry_hours']} hours")


class YahooHttp(Http):
    """Yahoo's client: a 403 (Yahoo's block: each takes ~60 s to come) is remembered in data/, so every later Yahoo
    call, in this run and in the listener's, fails at once until the retry time, when one call tries again; an answer
    ends the block (its start and end are kept in yahoo_blocks.csv). Other hosts pass through."""

    def request(self, method: str, url: str, **kw):
        if "yahoo.com" not in url:
            return super().request(method, url, **kw)
        check()
        try:
            resp = super().request(method, url, **kw)
        except RuntimeError as e:
            if "HTTP 403" not in str(e):
                raise
            since = json.loads(BLOCK.read_text())["since"] if BLOCK.exists() else datetime.now().isoformat(timespec="seconds")
            BLOCK.write_text(json.dumps({"since": since, "retry": time.time() + CONFIG["fetch"]["yahoo_retry_hours"] * 3600}))
            log.warning("Yahoo blocked (%s): backups and caches until it is asked again in %s hours", url,
                        CONFIG["fetch"]["yahoo_retry_hours"])
            raise Blocked(str(e)) from e
        if BLOCK.exists() and resp.status_code == 200 and "query" in url:  # Yahoo's data answered (fc.yahoo.com's 404 isn't)
            since = json.loads(BLOCK.read_text())["since"]
            BLOCK.unlink(missing_ok=True)
            with BLOCKS.open("a") as f:
                f.write(("since,until\n" if f.tell() == 0 else "") + f"{since},{datetime.now().isoformat(timespec='seconds')}\n")
            log.info("Yahoo answers again (blocked since %s)", since)
        return resp


make_http = lambda: YahooHttp(min_interval=0.3, headers={"User-Agent": "Mozilla/5.0"})


def parse_chart(code: str, payload: dict, now: float | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Daily rows (date, code, close, prev_close, volume, amount) and dividends (code, ex_date, dps).
    The first row has no return and is dropped; so is today's bar while the session is still open."""
    res = payload["chart"]["result"][0]
    meta, quote = res["meta"], res["indicators"]["quote"][0]
    offset = timedelta(seconds=meta.get("gmtoffset", 0))
    day = lambda ts: (datetime.fromtimestamp(ts, timezone.utc) + offset).date().isoformat()
    df = pd.DataFrame({"date": [day(t) for t in res.get("timestamp") or []], "close": quote["close"],
                       "adj": res["indicators"]["adjclose"][0]["adjclose"], "volume": quote["volume"]})
    df = df.dropna().drop_duplicates("date", keep="last")
    session = meta.get("currentTradingPeriod", {}).get("regular", {})
    if session and session["start"] <= (now or time.time()) < session["end"]:
        df = df[df["date"] != day(session["start"])]
    df["prev_close"] = df["close"] / (df["adj"] / df["adj"].shift(1))
    df["amount"] = df["close"] * df["volume"]
    df = df.dropna(subset=["prev_close"]).assign(code=code)
    divs = [{"code": code, "ex_date": day(d["date"]), "dps": d["amount"]}
            for d in (res.get("events") or {}).get("dividends", {}).values()]
    prices = df[["date", "code", "close", "prev_close", "volume", "amount"]].round(
        {"close": 4, "prev_close": 4, "amount": 0})
    return prices, pd.DataFrame(divs, columns=["code", "ex_date", "dps"])


def chart(client: Http, job: tuple[str, str, date]) -> tuple[pd.DataFrame, pd.DataFrame] | None:
    code, symbol, start = job
    resp = client.get(URL.format(symbol=symbol), ok=(200, 404), params={
        "period1": int(datetime(start.year, start.month, start.day, tzinfo=timezone.utc).timestamp()),
        "period2": int(time.time()), "interval": "1d", "events": "div,split"})
    if resp.status_code == 404:  # delisted or renamed: dropped later for missing price history
        log.info("yahoo: no data for %s", symbol)
        return None
    return parse_chart(code, resp.json())


def load_prices(market: str = "us") -> pd.DataFrame:
    return pd.read_csv(str(PRICES).format(market), dtype={"code": str, "date": str})


def update_prices(today: date, codes: list[str], market: str = "us") -> None:
    """Append the days since each stock's last stored day; new stocks get `history_days` of history. Days a backup
    wrote (tencent.update_prices) are fetched again for every stock, so Yahoo's own bars and dividends replace them."""
    check()
    from stockreport.fetch import tencent
    keep_from = today - timedelta(days=CONFIG["universe"]["history_days"])
    path, (index_symbol, index_code, symbol) = Path(str(PRICES).format(market)), MARKETS[market]
    old = load_prices(market) if path.exists() else pd.DataFrame(columns=["date", "code"])
    last = old.groupby("code")["date"].max()
    marks = tencent.backup_days(market)
    redo = min(marks.read_text().split(), default=None) if marks.exists() else None
    start = lambda c: min(date.fromisoformat(last[c]) - timedelta(days=10),
                          date.fromisoformat(redo) - timedelta(days=5) if redo else date.max) if c in last else keep_from
    http = make_http()
    index, _ = chart(http, (index_code, index_symbol, start(index_code)))
    # the newest day: the index's or the largest stock's, whichever is newer (Yahoo's ^HSI skips a day at times)
    lead = chart(http, (codes[0], symbol(codes[0]), start(codes[0]))) if codes else None
    latest = max(index["date"].max(), lead[0]["date"].max() if lead and len(lead[0]) else "")
    todo = [(c, symbol(c), start(c)) for c in codes[1:] if last.get(c, "") < latest or redo]
    log.info("yahoo %s prices: %d of %d stocks to update to %s", market, len(todo) + 1, len(codes), latest)
    frames, divs = [old, index] + ([lead[0]] if lead else []), [lead[1]] if lead else []
    for i, got in enumerate(each(make_http, chart, todo, workers=2), 1):
        if got:
            frames.append(got[0])
            divs.append(got[1])
        if i % 200 == 0:
            log.info("yahoo prices: %d of %d", i, len(todo))
    check()  # a block in the middle: the backup takes the step (the markers stay)
    df = pd.concat(frames).drop_duplicates(["date", "code"], keep="last")
    write(df[df["date"] >= keep_from.isoformat()].sort_values(["date", "code"]), path)
    if divs:
        merge(Path(str(DIVIDENDS).format(market)), pd.concat(divs), ["code", "ex_date"])
    if redo:
        marks.unlink(missing_ok=True)
        log.info("yahoo %s prices: the backup's days from %s replaced by Yahoo's", market, redo)


def load_fx() -> pd.Series:
    """Units of each currency per US dollar (USD = 1)."""
    fx = pd.read_csv(FX).set_index("currency")["per_usd"] if FX.exists() else pd.Series(dtype=float)
    return pd.concat([fx, pd.Series({"USD": 1.0})])


def update_fx(currencies: set[str]) -> None:
    """Latest '<CUR>=X' close = units of CUR per US dollar, for companies that report in another currency
    (ECB rates via frankfurter have no TWD, which TSM reports in)."""
    check()
    client, rows = make_http(), []
    for cur in sorted(set(currencies) - {"USD"}):
        meta = client.get(URL.format(symbol=f"{cur}=X"), params={"range": "5d", "interval": "1d"}).json()["chart"]["result"][0]["meta"]
        rows.append({"currency": cur, "per_usd": meta["regularMarketPrice"],
                     "date": datetime.fromtimestamp(meta["regularMarketTime"], timezone.utc).date().isoformat()})
    save_fx(rows)


def save_fx(rows: list[dict]) -> None:
    if rows:
        old = pd.read_csv(FX) if FX.exists() else pd.DataFrame(columns=["currency"])
        pd.concat([old, pd.DataFrame(rows)]).drop_duplicates("currency", keep="last").to_csv(FX, index=False)


ECB = "https://api.frankfurter.dev/v1/latest"


def parse_ecb(payload: dict, currencies: set[str]) -> list[dict]:
    return [{"currency": c, "per_usd": float(r), "date": payload["date"]} for c, r in payload["rates"].items() if c in currencies]


def fx_backup(currencies: set[str]) -> str:
    """Yahoo's rates blocked: the ECB's reference rates (frankfurter; within 0.3% of Yahoo's), the others' last saved
    rate with its date (the ECB has no TWD, CLP, COP, PEN, KZT or VND)."""
    payload = Http(min_interval=0.5).get(ECB, params={"base": "USD"}).json()
    rows = parse_ecb(payload, set(currencies) - {"USD"})
    save_fx(rows)
    old = pd.read_csv(FX).set_index("currency")["date"]
    kept = sorted(c for c in set(currencies) - {"USD"} - {r["currency"] for r in rows} if c in old)
    return f"汇率来自欧洲央行（{payload['date']}）" + (f"，{'、'.join(kept)} 沿用上次保存的汇率（{old[kept].min()}）" if kept else "")


def parse_timeseries(code: str, payload: dict, today: date) -> dict:
    """TTM revenue / profit / gross profit / operating cash flow at the latest trailing period (at most 200 days old, 300
    for half-year reporters), the latest equity, liabilities and assets (balance_period: the equity's date, up to a
    quarter before), and growth: TTM vs a year earlier, else the fiscal year, else the quarter vs the same quarter a
    year earlier, else the last two fiscal years (semiannual reporters)."""
    series = {}
    for item in standin(payload["timeseries"]["result"]):
        name = item["meta"]["type"][0]
        series[name] = sorted((v["asOfDate"], v["reportedValue"]["raw"], v.get("currencyCode"))
                              for v in item.get(name) or [] if v)
    near = lambda name, day: next((v for d, v, _ in series.get(name, [])
                                   if abs((date.fromisoformat(d) - day).days) <= 20), None)
    age = lambda day: (today - date.fromisoformat(day)).days
    profit = series.get("trailing" + FIELDS["np"])
    quarterly = any(age(d) <= QUARTERLY_WITHIN_DAYS for d, _, _ in series.get("quarterly" + FIELDS["np"], []))
    if not profit or age(profit[-1][0]) > (MAX_AGE_DAYS if quarterly else HALF_YEAR_AGE_DAYS):
        return {"code": code, "yahoo": "no recent TTM"}
    end = date.fromisoformat(profit[-1][0])
    row = {"code": code, "yahoo": "ok", "period": end.isoformat(), "currency": profit[-1][2]}
    for key in ("revenue", "np", "gp", "ocf", "ni", "ebit"):
        row[f"{key}_ttm"] = near("trailing" + FIELDS[key], end)
    for key in BALANCE:
        points = series.get("quarterly" + FIELDS[key]) or series.get("annual" + FIELDS[key]) or []
        recent = points and abs((date.fromisoformat(points[-1][0]) - end).days) <= MAX_AGE_DAYS
        day, row[key] = points[-1][:2] if recent else (None, None)
        if key == "equity":
            row["balance_period"] = day
    year_ago = end - timedelta(days=365)
    for key, out in (("revenue", "rev_yoy"), ("np", "np_yoy")):
        now = row[f"{key}_ttm"]
        before = near("trailing" + FIELDS[key], year_ago) or near("annual" + FIELDS[key], year_ago)
        if before is None:  # latest quarter vs the same quarter a year earlier
            now, before = near("quarterly" + FIELDS[key], end), near("quarterly" + FIELDS[key], year_ago)
        if before is None and len(series.get("annual" + FIELDS[key], [])) >= 2:  # else the last two fiscal years
            (_, before, _), (_, now, _) = series["annual" + FIELDS[key]][-2:]
        row[out] = (now - before) / abs(before) if now is not None and before else None
    return row


def timeseries(client: Http, job: tuple[str, str, date]) -> dict:
    code, symbol, today = job
    types = asked(",".join(f + FIELDS[k] for f in ("trailing", "quarterly", "annual") for k in FIELDS))
    payload = client.get(TIMESERIES.format(symbol=symbol), params={
        "type": types, "period1": int(time.time()) - 5 * 365 * 86400, "period2": int(time.time())}).json()
    return parse_timeseries(code, payload, today)


gaps_path = lambda market="us": GAPS if market == "us" else GAPS.with_name(f"{market}_yahoo.csv.gz")  # US: SEC's gaps


def update_gaps(today: date, codes: list[str], market: str = "us") -> None:
    """Weekly per company. US: the codes SEC has no recent quarterly numbers for first, then the rest of the
    candidates, whose Yahoo numbers are the second source of the cross-checks; CN and HK: EBIT, debt, cash
    and minorities."""
    check()
    path, symbol = gaps_path(market), MARKETS[market][2]
    todo = stale(path, codes, today, spread=True)
    upsert_each(path, make_http, timeseries, [(c, symbol(c), today) for c in todo], today, 2, f"yahoo {market} fundamentals")


def crumb_http() -> Http:
    """quoteSummary needs Yahoo's A3 cookie (set by fc.yahoo.com, itself a 404) and the crumb for it."""
    check()
    http = make_http()
    http.get("https://fc.yahoo.com", ok=(200, 404))  # retried: a dropped TLS handshake through a proxy
    http.crumb = http.get("https://query1.finance.yahoo.com/v1/test/getcrumb").text
    return http


def parse_quotes(payload: dict) -> pd.DataFrame:
    """Each listed symbol's share counts in its own units (an ADR's in depositary shares): the listed class's
    (sharesOutstanding: an A+H issuer's H shares) and every class's (impliedSharesOutstanding, Yahoo's market value ÷
    price); the price; and the company's name (longName: shortName repeats the screener's, "Bank Nova Scotia Halifax Pfd 3")."""
    code = lambda s: s[:-3].zfill(5) if s.endswith(".HK") else s.replace("-", ".")
    rows = [{"code": code(q["symbol"]), "shares_class": q.get("sharesOutstanding"), "name": q.get("longName"),
             "shares_all": q.get("impliedSharesOutstanding"), "last": q.get("regularMarketPrice")}
            for q in payload["quoteResponse"]["result"]]
    return pd.DataFrame(rows, columns=["code", "shares_class", "shares_all", "name", "last"])


def quotes(codes: list[str], market: str = "us") -> pd.DataFrame:
    """parse_quotes for the codes, 100 symbols a call; a symbol Yahoo doesn't know has no row."""
    http, symbol = crumb_http(), MARKETS[market][2]
    parts = [parse_quotes(http.get(QUOTE, params={"symbols": ",".join(symbol(c) for c in codes[i:i + 100]),
                                                  "crumb": http.crumb}).json()) for i in range(0, len(codes), 100)]
    return pd.concat(parts or [parse_quotes({"quoteResponse": {"result": []}})])


def update_share_counts(codes: list[str], market: str = "us") -> None:
    """Daily (11 calls for the US candidates, 12 for HK's)."""
    df = quotes(codes, market)
    write(df, SHARES if market == "us" else HK_SHARES)
    log.info("yahoo %s share counts: %d of %d", market, len(df), len(codes))


SCREENER, EXCHANGES = "https://query1.finance.yahoo.com/v1/finance/screener", ["NMS", "NGM", "NCM", "NYQ", "ASE", "BTS"]


def parse_screener(rows: list[dict]) -> pd.DataFrame:
    rows = [{"code": r["symbol"].replace("-", "."), "name": r.get("longName") or r.get("shortName") or r["symbol"],
             "last": r.get("regularMarketPrice"), "mcap": r.get("marketCap"), "first": datetime.fromtimestamp(
                 (r.get("firstTradeDateMilliseconds") or 0) / 1000, timezone.utc).date().isoformat()} for r in rows]
    return pd.DataFrame(rows, columns=["code", "name", "last", "mcap", "first"]).astype({"last": float, "mcap": float})


def screener(n: int = 2000) -> pd.DataFrame:
    """The `n` largest US-listed stocks (code, name, last, mcap, first: the first trading day), 250 a call: Nasdaq's list while it doesn't answer.
    Eastmoney's US board has them too, but its host refused us on 2026-12-26 a quarter of an hour after 13 calls."""
    http, rows = crumb_http(), []
    ask = [{"operator": "or", "operands": [{"operator": "EQ", "operands": ["exchange", x]} for x in EXCHANGES]},
           {"operator": "gt", "operands": ["intradaymarketcap", 1e6]}]
    for offset in range(0, n, 250):
        body = {"size": 250, "offset": offset, "sortField": "intradaymarketcap", "sortType": "DESC", "quoteType": "EQUITY",
                "query": {"operator": "and", "operands": ask}, "userId": "", "userIdType": "guid"}
        payload = http.request("POST", SCREENER, params={"crumb": http.crumb, "formatted": "false"}, json=body).json()
        rows += payload["finance"]["result"][0]["quotes"]
    df = parse_screener(rows)
    if len(df) < 0.9 * n:
        raise RuntimeError(f"Yahoo's screener gave {len(df)} of {n} US stocks")
    return df


def parse_trend(code: str, payload: dict) -> dict:
    """The reporting currency, and consensus EPS for the current fiscal year (0y) and the next (+1y)
    with last year's actual EPS (0y's yearAgoEps), in the estimate currency; analysts = estimates
    behind next year's EPS; eps_e2_90 = next year's consensus 90 days ago (epsTrend, the same fiscal year), for the
    revisions. Revenue forecasts for the same two fiscal years (rev_e1, rev_e2, the first year rev_year and their
    currency when Yahoo says it), for valuing the market's members (valuation/company.py); none when Yahoo repeats 0y's end
    date for +1y, as the research fact sheet does. Key statistics for the cross-checks: book value and trailing EPS per share in
    HKD (the quote currency), the shares Yahoo's market value counts, and the latest reported period."""
    result = (payload.get("quoteSummary") or {}).get("result") or [{}]
    trend = {t["period"]: t for t in (result[0].get("earningsTrend") or {}).get("trend", [])}
    est = lambda period, key: ((trend.get(period, {}).get("earningsEstimate") or {}).get(key) or {}).get("raw")
    ago = ((trend.get("+1y", {}).get("epsTrend") or {}).get("90daysAgo") or {}).get("raw") or None  # 0: no figure
    stats, detail = result[0].get("defaultKeyStatistics") or {}, result[0].get("summaryDetail") or {}
    hkd = detail.get("currency") == "HKD"
    stat = lambda d, key: (d.get(key) or {}).get("raw") if hkd and isinstance(d.get(key), dict) else None
    quarter = stat(stats, "mostRecentQuarter")
    row = {"code": code, "analysts": 0, "report_currency": (result[0].get("earnings") or {}).get("financialCurrency"),
           "bvps_y": stat(stats, "bookValue"), "eps_ttm_y": stat(stats, "trailingEps"),
           "shares_y": stat(stats, "impliedSharesOutstanding"),
           "period_y": datetime.fromtimestamp(quarter, timezone.utc).date().isoformat() if quarter else None}
    if None in (est("0y", "avg"), est("+1y", "avg"), est("0y", "yearAgoEps")):
        return row
    ahead = [trend[p].get("revenueEstimate") or {} for p in ("0y", "+1y")]
    if trend["0y"].get("endDate") != trend["+1y"].get("endDate"):
        row |= {"rev_e1": (ahead[0].get("avg") or {}).get("raw"), "rev_e2": (ahead[1].get("avg") or {}).get("raw"),
                "rev_year": int(trend["0y"]["endDate"][:4]), "rev_currency": ahead[0].get("revenueCurrency")}
    return row | {"analysts": est("+1y", "numberOfAnalysts") or 0, "e1_year": trend["0y"]["endDate"][:7],
                  "eps_e0": est("0y", "yearAgoEps"), "eps_e1": est("0y", "avg"), "eps_e2": est("+1y", "avg"),
                  "eps_e2_90": ago, "currency": trend["0y"]["earningsEstimate"].get("earningsCurrency")}


def trend(client: Http, code: str) -> dict:
    payload = client.get(SUMMARY.format(symbol=MARKETS["hk"][2](code)), ok=(200, 404),
                         params={"modules": "earningsTrend,earnings,defaultKeyStatistics,summaryDetail",
                                 "crumb": client.crumb}).json()
    return parse_trend(code, payload)


def update_consensus(today: date, codes: list[str]) -> None:
    """HK consensus EPS, reporting currency and key statistics, weekly per stock; no estimates: analysts = 0. A table
    without next year's 90-day-old estimate is fetched again for every stock."""
    check()
    todo = stale(CONSENSUS, codes, today, spread=True)
    if CONSENSUS.exists() and "eps_e2_90" not in pd.read_csv(CONSENSUS, nrows=0).columns:
        todo = list(codes)
    upsert_each(CONSENSUS, crumb_http, trend, todo, today, 2, "hk consensus")


AGO = {7: "7daysAgo", 30: "30daysAgo", 60: "60daysAgo", 90: "90daysAgo"}  # epsTrend's earlier days


def parse_ago(payload: dict) -> dict:
    """This and next fiscal year's consensus EPS as it was 7 to 90 days ago (epsTrend: the same fiscal year on every
    day), eps_e1_7 to eps_e2_90: what Nasdaq's last forecasts are moved by when it doesn't answer (nasdaq.forecasts)."""
    result = (payload.get("quoteSummary") or {}).get("result") or [{}]
    trend = {t["period"]: t.get("epsTrend") or {} for t in (result[0].get("earningsTrend") or {}).get("trend", [])}
    return {f"eps_{e}_{n}": (trend.get(p, {}).get(k) or {}).get("raw") or None  # 0: no figure
            for e, p in (("e1", "0y"), ("e2", "+1y")) for n, k in AGO.items()}


def us_trend(client: Http, code: str) -> dict:
    payload = client.get(SUMMARY.format(symbol=MARKETS["us"][2](code)), ok=(200, 404),
                         params={"modules": "earningsTrend", "crumb": client.crumb}).json()
    row = parse_trend(code, payload)
    return {k: row.get(k) for k in ("code", "analysts", "e1_year", "eps_e1", "eps_e2", "currency", "rev_e1", "rev_e2",
                                    "rev_year", "rev_currency")} | parse_ago(payload)


def update_us_trend(today: date, codes: list[str]) -> None:
    """US consensus EPS of this and next year, now and 7 to 90 days ago, weekly per stock (Nasdaq's consensus has no
    history). A table without this year's is fetched again for every stock."""
    check()
    todo = stale(US_TREND, codes, today, spread=True)
    if US_TREND.exists() and "eps_e1_7" not in pd.read_csv(US_TREND, nrows=0).columns:
        todo = list(codes)
    upsert_each(US_TREND, crumb_http, us_trend, todo, today, 2, "us estimate trend")


def update_cny_rates(currencies: set[str], days: int = (HISTORY_YEARS + 1) * 366) -> None:
    """Daily CNY per unit of each currency for the last `days` days ('<CUR>CNY=X' closes; history.hk_years: 2015..)."""
    check()
    client, frames = make_http(), []
    for cur in sorted(set(currencies) - {"CNY"}):
        res = client.get(URL.format(symbol=f"{cur}CNY=X"), params={"period1": int(time.time()) - days * 86400,
                                                                   "period2": int(time.time()), "interval": "1d"})
        res = res.json()["chart"]["result"][0]
        day = lambda ts: (datetime.fromtimestamp(ts, timezone.utc) + timedelta(seconds=res["meta"]["gmtoffset"])).date()
        frames.append(pd.DataFrame({"currency": cur, "date": [day(t).isoformat() for t in res["timestamp"]],
                                    "close": res["indicators"]["quote"][0]["close"]}).dropna())
    write(pd.concat(frames), FX_CNY)


def cny_per(currency: pd.Series, day: pd.Series) -> pd.Series:
    """CNY per unit of `currency` at the last close on or before `day` (1 for CNY)."""
    rates = pd.read_csv(FX_CNY, parse_dates=["date"]).sort_values("date")
    rows = pd.DataFrame({"row": range(len(day)), "currency": currency.to_numpy(), "date": pd.to_datetime(day.to_numpy())})
    rate = pd.merge_asof(rows.sort_values("date"), rates, on="date", by="currency").sort_values("row")["close"]
    return pd.Series(rate.to_numpy(), index=currency.index).where(currency != "CNY", 1.0)


def parse_annual(code: str, payload: dict) -> list[dict]:
    """One row per fiscal year (asOfDate) in the reporting currency, columns as in the SEC history."""
    by = {}
    for item in standin(payload["timeseries"]["result"]):
        name = item["meta"]["type"][0]
        key = next((k for k, t in ANNUAL_FIELDS.items() if "annual" + t == name), None)
        for v in item.get(name) or []:
            if v and key:
                row = by.setdefault(v["asOfDate"], {"code": code, "fy_end": v["asOfDate"], "source": "Yahoo"})
                row["currency"] = row.get("currency") or v.get("currencyCode")
                row[key] = abs(v["reportedValue"]["raw"]) if key in ("capex", "div") else v["reportedValue"]["raw"]
    return [by[k] for k in sorted(by)]


def annual_series(client: Http, code: str) -> list[dict]:
    types = asked(",".join("annual" + t for t in ANNUAL_FIELDS.values()))
    payload = client.get(TIMESERIES.format(symbol=code.replace(".", "-")), params={
        "type": types, "period1": int(time.time()) - HISTORY_YEARS * 365 * 86400, "period2": int(time.time())}).json()
    return parse_annual(code, payload)


def update_annual(today: date, codes: list[str], path: Path, days: int = 90) -> None:
    """Sundays: Yahoo annual results for `codes` (the companies SEC has no annual history for) that
    have none yet or were fetched more than `days` ago, upserted into the US annual history."""
    if today.weekday() != 6 and path.exists():
        return
    check()
    todo, rows = stale(path, codes, today, days), []
    for got in each(make_http, annual_series, todo, 2):
        rows += [r | {"fetched": today.isoformat()} for r in got or []]
    if rows:
        merge(path, pd.DataFrame(rows), ["code", "fy_end"])
    log.info("yahoo annual history: %d rows for %d of %d companies", len(rows), len({r["code"] for r in rows}), len(todo))


def parse_monthly(code: str, payload: dict, now: float | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Complete months only (code, month, close, ret) and splits (code, date, ratio). Yahoo divides closes
    before a split by its ratio; close here is as traded (the ratios of later splits multiplied back), so
    it matches the per-share book value reported at the time. ret is the month's total return (adjclose)."""
    res = payload["chart"]["result"][0]
    offset = timedelta(seconds=res["meta"].get("gmtoffset", 0), hours=12)  # bars start at local midnight; DST moves it an hour
    local = lambda ts: datetime.fromtimestamp(ts, timezone.utc) + offset
    df = pd.DataFrame({"month": [local(t).strftime("%Y-%m") for t in res.get("timestamp") or []],
                       "close": res["indicators"]["quote"][0]["close"], "adj": res["indicators"]["adjclose"][0]["adjclose"]})
    df = df.dropna().drop_duplicates("month")
    df = df[df["month"] < local(now or time.time()).strftime("%Y-%m")].reset_index(drop=True)  # the current month isn't over
    splits = pd.DataFrame([{"code": code, "date": local(s["date"]).date().isoformat(), "ratio": s["numerator"] / s["denominator"]}
                           for s in (res.get("events") or {}).get("splits", {}).values()], columns=["code", "date", "ratio"])
    for day, ratio in zip(splits["date"], splits["ratio"]):
        df.loc[df["month"] < day[:7], "close"] *= ratio
    df["ret"] = df["adj"] / df["adj"].shift(1) - 1
    return df.assign(code=code)[["code", "month", "close", "ret"]].round({"close": 4, "ret": 6}), splits


def monthly(client: Http, job: tuple[str, str, date]) -> tuple[pd.DataFrame, pd.DataFrame] | None:
    code, symbol, start = job
    resp = client.get(URL.format(symbol=symbol), ok=(200, 404), params={
        "period1": int(datetime(start.year, start.month, 1, tzinfo=timezone.utc).timestamp()),
        "period2": int(time.time()), "interval": "1mo", "events": "div,split"})
    return parse_monthly(code, resp.json()) if resp.status_code == 200 else None


def update_monthly(today: date, market: str, codes: list[str], fx: set[str] = frozenset()) -> None:
    """Sundays (or when missing): months since each code's last stored one, ~11 years for new codes;
    the index under its price-table code and FX rates under their Yahoo symbols (e.g. HKDCNY=X).
    Saved every 300 codes, so an interrupted run keeps what it got."""
    path, (index_symbol, index_code, symbol) = Path(str(MONTHLY).format(market)), MARKETS[market]
    if path.exists() and today.weekday() != 6:
        return
    check()
    old = pd.read_csv(path, dtype={"code": str, "month": str}) if path.exists() else pd.DataFrame(columns=["code", "month"])
    last, done = old.groupby("code")["month"].max(), (today.replace(day=1) - timedelta(days=1)).strftime("%Y-%m")
    first = date(today.year - HISTORY_YEARS, today.month, 1)
    jobs = [(c, symbol(c)) for c in codes] + [(index_code, index_symbol)] + [(f, f) for f in sorted(fx)]
    todo = [(c, s, date.fromisoformat(last[c] + "-01") if c in last else first) for c, s in jobs if last.get(c, "") < done]
    frames, splits, updated = [old], [], 0
    for i, got in enumerate(each(make_http, monthly, todo, 2), 1):
        if got:
            frames.append(got[0])
            splits.append(got[1])
            updated += 1
        if i % 300 == 0 or i == len(todo):
            frames = [pd.concat(frames).drop_duplicates(["code", "month"]).sort_values(["code", "month"])]  # stored months win
            write(frames[0], path)
            if splits:
                merge(Path(str(SPLITS).format(market)), pd.concat(splits), ["code", "date"])
                splits = []
            log.info("yahoo %s monthly: %d of %d", market, i, len(todo))
    log.info("yahoo %s monthly: %d of %d codes updated to %s", market, updated, len(todo), done)
