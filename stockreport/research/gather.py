"""What the fact sheet reads: a stock's tables, each kept in its folder and refreshed by age (statements and consensus
weekly; prices, quotes and flows daily), and the second source each falls back on when the first one fails or lacks a
year."""

import logging
from datetime import date, timedelta

import pandas as pd

from stockreport.config import CONFIG
from stockreport.fetch import filings, nasdaq, yahoo
from stockreport.research import (STATEMENT, accounts, cached, checks, cn, damodaran, days, folder, fresh, hk, listings, load,
                                  opinions, save, segments, sources, timing, us)

log = logging.getLogger(__name__)


def prices(f, market: str, code: str, today: date, age: int) -> dict:
    names = ("daily", "dividends", "monthly", "splits")
    if not all(fresh(f / f"{n}.csv.gz", age) for n in names):
        try:
            got = sources.prices(market, code, today)
            for n in names:
                save(f / f"{n}.csv.gz", got[n] if got[n] is not None else pd.DataFrame())
        except Exception as e:
            if not (f / "daily.csv.gz").exists():
                raise
            log.warning("%s prices: %s (stale cache used)", code, e)
    return {n: load(f / f"{n}.csv.gz") for n in names}


def optional(path, days_: int, make, what: str):
    """A source the report can do without: its table, or None (logged) when it fails with nothing cached."""
    try:
        return cached(path, days_, make)
    except Exception as e:
        log.warning("%s unavailable, the report goes on without it: %s", what, e)
        return None


def newer_years(st: pd.DataFrame, second: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    """The statements with the second source's (Yahoo's) fiscal years newer than the filer's own (TSMC's FY2025 20-F
    wasn't in SEC's data in November 2026); those years are a single source (facts' crosscheck says which). None where
    that source's revenue isn't the filer's (same_revenue)."""
    a = st[st["months"] == 12] if len(st) else st
    last = a["period"].max() if len(a) else ""
    new = second[second["period"] > last] if len(second) and "period" in second else second.iloc[:0]
    if new.empty or len(a) and not same_revenue(a.loc[a["period"].idxmax()], second):
        return st, []
    return pd.concat([st, new.assign(months=12).reindex(columns=st.columns)], ignore_index=True), list(new["period"])


def trailing_or_annual(st: pd.DataFrame, t: dict | None, second: pd.DataFrame | None = None) -> dict:
    """A 20-F filer's trailing twelve months: the second source's (Yahoo's, from the quarterly results it files as
    6-Ks), as the screening counts them, when they end after its last fiscal year in the statements' currency and that
    source's revenue is the filer's (its figure for the filer's last fiscal year within the cross-check's large gap:
    Yahoo's stand-in line, fetch/yahoo.STANDIN, is Novo's gross sales, 2.4 times its revenue); else that fiscal year
    (us.from_annual). TSMC's P/E in November is 27 on the twelve months to September, 42 on its last fiscal year."""
    a = st[st["months"] == 12]
    if t and len(a) and t.get("ni") is not None and t.get("revenue") and t["period"] > a["period"].max() \
            and t.get("currency") == a["currency"].dropna().iloc[-1] and same_revenue(a.iloc[-1], second):
        return t
    return us.from_annual(st)


def same_revenue(year: pd.Series, second: pd.DataFrame | None) -> bool:
    """The second source's revenue for the filer's fiscal `year` (period ends within 10 days) within the cross-check's
    large gap of the filer's own; True where the second source has no such year to compare (as before)."""
    if second is None or not len(second) or "revenue" not in second or pd.isna(year.get("revenue")):
        return True
    near = second[(pd.to_datetime(second["period"]) - pd.Timestamp(year["period"])).abs() <= pd.Timedelta(days=10)]
    near = near["revenue"].dropna()
    return near.empty or abs(near.iloc[-1] / year["revenue"] - 1) <= CONFIG["crosscheck"]["large"]


PROFIT = ("op_income", "pretax", "interest")


def with_profit(st: pd.DataFrame, last: dict, second: pd.DataFrame | None, t: dict | None) -> tuple[pd.DataFrame, dict, list[str]]:
    """The operating profit of a US filer whose own tags leave SEC's data without one, from the second source (rule 5:
    another source's figure): the trailing year's when its period ends within 20 days of the filer's and its revenue and
    net income agree within the cross-check's large gap, and each fiscal year's on the same test. Both lines come from
    one source, so a margin isn't made of two. What isn't found stays empty (unavailable: no rating, with the reason)."""
    large, periods = CONFIG["crosscheck"]["large"], []
    agree = lambda a, b: all(checks.val(a, k) and checks.val(b, k) and abs(checks.val(b, k) / checks.val(a, k) - 1) <= large for k in ("revenue", "ni"))
    if t and t.get("period") and abs((date.fromisoformat(t["period"]) - date.fromisoformat(last["period"])).days) <= 20 and agree(last, t):
        last = last | {k: t.get(k) for k in PROFIT}
        periods.append(f"TTM {t['period']}")
    if second is not None and len(second):
        st = st.copy()
        for i, row in st[(st["months"] == 12) & st["op_income"].isna() & st["pretax"].isna()].iterrows():
            near = second[(pd.to_datetime(second["period"]) - pd.Timestamp(row["period"])).abs() <= pd.Timedelta(days=10)]
            if len(near) and agree(row, near.iloc[-1]):
                for k in PROFIT:
                    if k in near and pd.notna(near.iloc[-1][k]):
                        st.loc[i, k] = float(near.iloc[-1][k])
                periods.append(row["period"])
    return st, last, periods


def listed_value(code: str) -> float | None:
    """A US line's market value in Nasdaq's screener (units' second source)."""
    return nasdaq.load_list().drop_duplicates("code").set_index("code")["mcap"].get(code) if nasdaq.LIST.exists() else None


def predates(path, key: str, empty: bool = False) -> bool:
    """A cache written before a field it must carry existed: refetched however fresh. An empty one (a 20-F filer's
    latest.json) never carries it: kept. `empty`: a JSON one with the field empty too (Yahoo's trailing figures
    without revenue: yahoo.STANDIN); otherwise an empty field is the company's answer (no progress figures)."""
    if not path.exists():
        return False
    if path.suffix == ".json":
        return bool(x := load(path)) and (x.get(key) is None if empty else key not in x)
    return key not in pd.read_csv(path, nrows=0).columns


def from_backup(path) -> bool:
    """A cached statements table built from the backup (cn.statements): reused for the day it was written only."""
    if not path.exists():
        return False
    t = pd.read_csv(path, nrows=1)
    return "source" in t and (t["source"] == "Sina").any()


PROFILE = ("country", "sector", "industry", "report_currency", "currency")  # don't go stale


def street_of(f, market: str, code: str, today: date, age_: int) -> tuple[dict, str | None]:
    """Yahoo's summary, optional: fresh (`age_` days), else its cache up to `statements` days old; older or missing
    (Yahoo blocked), only its company profile stays (a stale target, rating or forecast never goes out) and the second
    value says why."""
    path, limit = f / "street.json", days("statements")
    was = load(path) if path.exists() else {}
    past = next((d for d in [*(was.get("next_earnings") or []), was.get("last_earnings")] if d and d <= today.isoformat()), None)
    try:  # a failed refresh returns the cache there is, whatever its age (cached): its age is judged here
        street = cached(path, age_, lambda: sources.summary(market, code, today) | {"last_earnings": past})  # (keep.told)
    except Exception as e:
        log.warning("%s Yahoo summary unavailable: %s", code, e)
        return {}, "Yahoo 摘要无法取得"
    age = (today - date.fromtimestamp(path.stat().st_mtime)).days
    if age <= limit:
        return street, None
    return {k: street.get(k) for k in PROFILE}, f"Yahoo 摘要停在 {age} 天前"


def brokers(market: str, code: str, today: date, age_: int, consensus: dict | None = None) -> pd.DataFrame | None:
    """What each broker last forecast for a Chinese or Hong Kong line, with its day (valuation/dated.py); `consensus`: a Chinese
    one's at Eastmoney."""
    return optional(folder(market, code) / "brokers.csv.gz", age_, lambda: opinions.fetch(market, code, today, (consensus or {}).get("brokers")),
                    f"{code} brokers' forecasts")


def inputs(market: str, code: str, today: date, statements: int, weekly: int, daily: int, quote: dict | None = None) -> dict:
    """What a company's valuation reads, in its research folder, each table from its cache while fresh: the statements
    and their second source (`statements` days), the consensus (`weekly`), Yahoo's summary, the dividends and the US
    filings (`daily`). One function for a report (gather) and for the members the daily build keeps (keep.refresh), so
    the two read one set of tables. Yahoo's tables are optional: the summary (street_of) and the second source (left
    out of the cross-check). `quote`: a US line's price and market value."""
    f, S = folder(market, code), days("statements")
    street, why = street_of(f, market, code, today, daily)
    g = {"street": street, "street_missing": why, "single": False, "filings": []}
    g["second"] = optional(f / "second.csv.gz", -1 if predates(f / "second.csv.gz", "revenue") else statements,  # (yahoo.STANDIN)
                           lambda: sources.annual(market, code), f"{code} Yahoo annual figures")
    if g["second"] is None:
        g["second"], g["second_missing"] = pd.DataFrame(columns=["period", "currency", "months"]), True
    if market == "cn":
        st = f / "statements.csv.gz"
        g["statements"] = cached(st, -1 if predates(st, "deposits") else min(statements, 0) if from_backup(st) else statements,
                                 lambda: cn.statements(code))
        c = f / "consensus.json"  # refetched when written without the dated brokers
        g["consensus"] = optional(c, -1 if predates(c, "brokers") else weekly, lambda: cn.consensus(code, today),
                                  f"{code} Eastmoney consensus")
        g["dividends"] = optional(f / "bonus.json", daily, lambda: cn.dividends(code), f"{code} 分红")
        g["brokers"] = brokers(market, code, today, weekly, g["consensus"])
    elif market == "us":
        st = f / "statements.csv.gz"
        if (not (fresh(st, statements) and fresh(f / "latest.json", statements)) or predates(st, "nonop") or
                                  predates(st, "claims") or not (f / "quarters.csv.gz").exists() or
                                  predates(f / "latest.json", "tax")):
            try:
                payload = us.companyfacts(code)  # several MB, parsed in memory and not kept
                quote = quote or {}
                mv = quote.get("mcap") or listed_value(code)
                line = mv / quote["price"] if mv and quote.get("price") else None  # the line's count, in its units
                table, last = us.with_classes(us.parse_statements(code, payload), us.latest(code, payload, today), payload, line)
                save(st, table)
                save(f / "latest.json", last)
                save(f / "quarters.csv.gz", us.quarters(payload))
            except Exception as e:  # as cached(): a failed refresh keeps the cache there is (rule 4)
                if not (st.exists() and (f / "latest.json").exists()):
                    raise
                log.warning("%s SEC statements: refresh failed (%s); the cache is used", code, e)
        g["statements"], g["latest"] = load(f / "statements.csv.gz"), load(f / "latest.json")
        g["quarters"] = load(f / "quarters.csv.gz") if (f / "quarters.csv.gz").exists() else None
        g["statements"], g["from_second_lines"] = us.with_second(g["statements"], g["second"], CONFIG["crosscheck"]["large"],
                                                                  damodaran.fund_house(market, code))
        if not g["latest"]:  # a 20-F filer: no quarterly reports, and its newest annual report can be missing from
            g["statements"], g["from_second"] = newer_years(g["statements"], g["second"])  # SEC's data for months
            g["foreign"] = True
            t = f / "trailing.json"
            g["latest"] = trailing_or_annual(g["statements"], optional(t, -1 if predates(t, "quarters") or predates(t, "revenue", True) else weekly, lambda: sources.trailing(
                market, code), f"{code} Yahoo trailing figures"), g["second"])
        elif accounts.ebit("us", g["latest"]) is None:  # SEC has neither an operating income nor a pretax profit for the
            g["statements"], g["latest"], g["profit_from_second"] = with_profit(  # trailing year (PulteGroup's own tags)
                g["statements"], g["latest"], g["second"], optional(f / "trailing.json", weekly, lambda: sources.trailing(
                    market, code), f"{code} Yahoo trailing figures"))
        c = f / "consensus.json"
        g["consensus"] = optional(c, weekly, lambda: us.consensus(code), f"{code} Nasdaq consensus")
        g["consensus"] = us.standing(code, g["consensus"], date.fromtimestamp(c.stat().st_mtime) if c.exists() else None, today)
        g["filings"] = cached(f / "filings.json", daily, lambda: filings.recent(market, code, today, 365, routine=True) or [])
    else:
        currency = g["street"].get("report_currency") or saved_currency(code) or (None if why else "HKD")
        if not currency:  # rule 5: statements read in the wrong currency would be wrong numbers
            raise RuntimeError(f"{code}: 报告币种未知（{why}，日常筛选也没有记录），无法读取财报")
        st = f / "statements.csv.gz"  # refetched when written before the bonds were in its debt
        st = cached(st, -1 if predates(st, "deposits") else statements, lambda: hk.statements(code, currency))
        if st.empty:  # no Eastmoney statements (REITs): Yahoo's annual series is the only source
            st, g["single"] = g["second"].reindex(columns=STATEMENT), True
        g["statements"], g["consensus"] = st, None
        g["brokers"] = brokers(market, code, today, weekly)
        a_line = listings.issuer(market, code).query("market == 'cn'")
        if len(a_line):  # an A+H issuer's dividends as declared, per fiscal year, from its A line's 分红, and one
            a = a_line["code"].iloc[0]  # consensus for both lines: the A line's (Eastmoney's, the deeper: 平安's A line
            g["a_dividends"] = cached(folder("cn", a) / "bonus.json", S, lambda: cn.dividends(a))  # had 6.52 / 7.53 for
            c = folder("cn", a) / "consensus.json"  # 2026-27, its H line Yahoo's 7.02 / 8.88: 14.8% vs 22.2%
            g["consensus"] = optional(c, -1 if predates(c, "brokers") else weekly, lambda: cn.consensus(a, today),
                                      f"{a} Eastmoney consensus")
            brokers("cn", a, today, weekly, g["consensus"])
            filed = optional(folder("cn", a) / "statements.csv.gz", statements, lambda: cn.statements(a), f"{a} statements")
            g["notices"] = {} if filed is None else dict(filed.dropna(subset=["notice"])[["period", "notice"]].to_numpy())
    return g


def gather(market: str, code: str, today: date, renew: bool = False) -> dict:
    """A report's tables: what its valuation reads (inputs) and what only its pages do (bars, money flows, segments, the
    filings list); `renew`: the statements, the consensus and the street's figures refetched whatever their age
    (results released since the statements: results())."""
    f, S, D = folder(market, code), days("statements"), days("daily")
    R = -1 if renew else S  # -1: never fresh
    # The price of the moment, the saved one where Tencent doesn't answer. A saved one is yesterday's once the market has
    # opened and the morning's after it has closed; the bars follow its day.
    saved = load(f / "tencent.json").get("date") if (f / "tencent.json").exists() else None
    tencent = cached(f / "tencent.json", -1, lambda: sources.tencent(market, code))
    P = -1 if (saved or "9") < (tencent.get("date") or "") else D
    bars = prices(f, market, code, today, P)  # the dividends with them: Yahoo's, else Tencent's (sources.prices)
    g = inputs(market, code, today, R, R, -1 if renew else D, tencent) | {"tencent": tencent, "prices": bars}
    g["flows"] = {} if market == "hk" else cached(f / "flows.json", D, lambda: cn.flows(code, today)) if market == "cn" else (
        optional(f / "flows.json", D, lambda: us.flows(code), f"{code} Nasdaq short interest") or {})  # one row of the page
    if market == "cn":
        g["flows"] = g["flows"] | {"dividends": g["dividends"]}
        g["segments"] = cached(f / "segments.csv.gz", S, lambda: cn.segments(code))
        g["valuation"] = cached(f / "valuation.csv.gz", P, lambda: cn.valuation(code))
    else:
        make = (lambda: segments.us(code, today)) if market == "us" else (lambda: segments.hk(code, today, g["statements"]))
        g["segments"] = optional(f / "segments.csv.gz", S, make, f"{code} segments")
    if market != "us":  # the filings on every build: results since the statements are found the day they are filed
        g["filings"] = cached(f / "filings.json", D, lambda: filings.recent(market, code, today, 365, routine=True) or [])
    return g


def saved_currency(code: str) -> str | None:
    """An HK company's reporting currency as the daily build last saved it (Yahoo's, weekly; fetch/yahoo.CONSENSUS)."""
    if not yahoo.CONSENSUS.exists():
        return None
    c = pd.read_csv(yahoo.CONSENSUS, dtype={"code": str}).drop_duplicates("code", keep="last").set_index("code")
    cur = c["report_currency"].get(code) if "report_currency" in c else None
    return cur if isinstance(cur, str) else None


def unavailable(market: str, code: str, g: dict, cons: dict) -> list[str]:
    """The profit forecasts, when Yahoo alone gives them (no broker's recent one in Hong Kong) and it is missing or too old: no
    rating without them. A company the daily build's saved Yahoo table shows with no analysts wouldn't have them either: it is
    valued without."""
    known = yahoo.CONSENSUS if market == "hk" else yahoo.US_TREND
    dated = g.get("brokers") is not None and len(g["brokers"]) > 0
    down = g.get("street_missing") and market != "cn" and not cons["eps"] and not dated and covered(known, code)
    return [f"盈利预测（{g['street_missing']}）"] if down else []


def covered(path, code: str) -> bool:
    """Whether the daily build's saved Yahoo table (weekly) has analysts for the code; unknown: assume so."""
    if not path.exists():
        return True
    t = pd.read_csv(path, dtype={"code": str}, usecols=lambda c: c in ("code", "analysts")).drop_duplicates("code", keep="last")
    n = t.set_index("code")["analysts"].get(code) if "analysts" in t else None
    return n is None or pd.isna(n) or n > 0


def left_out(g: dict) -> list[str]:
    """What Yahoo's absence leaves out of the report without touching the value, said on page 1."""
    out = [f"{g['street_missing']}：分析师目标价、评级、预测区间和业绩意外未列入"] if g.get("street_missing") else []
    if (g.get("consensus") or {}).get("stood_in"):
        out.append(g["consensus"]["stood_in"])
    if g.get("second_missing"):
        out.append("Yahoo 年度数据无法取得，财务报表未经第二来源核对")
    if (g["prices"].get("daily") is not None and "source" in g["prices"]["daily"]
            and (g["prices"]["daily"]["source"] == "Tencent").any()):
        out.append("日线行情来自腾讯（Yahoo 无法取得），股息记录仅含近两年")
    st = g.get("statements")
    if st is not None and "source" in st and (st["source"] == "Sina").any():
        da = "折旧摊销取自同花顺" if "da" in st and st.loc[st["months"] == 12, "da"].tail(1).notna().all() \
            else "折旧摊销无法取得（净负债/EBITDA 实为净负债/EBIT，M 值未计算）"
        out.append(f"财务报表来自新浪财经（东方财富无法取得）：{da}，银行、保险的监管指标未列入")
    return out


def results(market: str, g: dict, today: date) -> dict | None:
    """Results released after the statements' latest period (timing.release's test, on the gathered tables)."""
    latest = g["latest"] if market == "us" else accounts.latest_vs_prior(g["statements"].sort_values("period"))
    return timing.release({"latest": latest, "consensus": {"next_earnings": g["street"].get("next_earnings")}},
                         timing.own(g["filings"], market, "notices" in g), today)


RELEASED = ("revenue", "op_income", "ni")  # what a release gives the trailing year (EPS follows the net profit)
DOUBT = ("ocf", "capex", "da")  # the cash flows the missing filing leaves at the filed period


def latest_results(market: str, code: str, g: dict, new: dict | None, today: date) -> dict | None:
    """The trailing figures of a quarter released after the filed statements, for a US 10-Q / 10-K filer: Yahoo's
    trailing series (sources.trailing) has the released quarter before SEC's data does. Taken only when a release
    exists (timing.release), Yahoo's period is later than the filed one, and its own quarters add up to the filed
    trailing revenue to the filed period within the cross-check's large gap (the same basis as SEC's). The trailing
    revenue, operating profit and net profit are replaced; the balance sheet and the cash flows stay the filed
    period's. {"date", "period", "filed", "figures", "doubt"} or None. HK and CN stay on their filed statements."""
    last = g.get("latest") or {}
    if market != "us" or not new or not last.get("period") or not last.get("revenue"):
        return None
    t = optional(folder(market, code) / "trailing.json", days("daily"), lambda: sources.trailing(market, code), f"{code} Yahoo trailing figures")
    if not t or t.get("currency") != "USD" or not t.get("period") or date.fromisoformat(t["period"]) <= date.fromisoformat(last["period"]) + timedelta(days=20) or any(t.get(k) is None for k in RELEASED):
        return None
    filed = date.fromisoformat(last["period"])
    q = [(d, v) for d, v in sorted(t.get("quarters") or []) if date.fromisoformat(d) <= filed + timedelta(days=20)][-4:]
    if len(q) < 4 or abs((date.fromisoformat(q[-1][0]) - filed).days) > 20 or \
            abs(sum(v for _, v in q) / last["revenue"] - 1) > CONFIG["crosscheck"]["large"]:
        return None
    return {"date": new["date"], "period": t["period"], "filed": last["period"], "figures": list(RELEASED), "doubt": list(DOUBT),
            "source": "Yahoo", "values": {k: t[k] for k in RELEASED}, "filed_values": {k: last.get(k) for k in RELEASED}}
