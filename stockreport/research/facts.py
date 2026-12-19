"""The fact sheet (`research CODE --facts`): every figure the report's words may cite, computed by code under a key and
saved as data/research/<market>/<code>/facts.json. Gathers the market's per-stock tables (cached: statements and
consensus weekly, prices, quotes and flows daily), Damodaran's industry, the issuer's other listings, then the
history, valuation, accounting checks, the skills' tests, peers, the screening's view and the two-source check."""

import logging
import math
import re
from datetime import date, timedelta
from functools import lru_cache

import pandas as pd

from stockreport import research
from stockreport.config import CONFIG
from stockreport.fetch import filings, frames, gdp, nasdaq, sec, yahoo
from stockreport.research import (STATEMENT, NoAnnual, cached, checks, cn, damodaran, days, folder, forecasts, fresh, hk, judge, listings,
                                  load, save, segments, sheet, sources, stamp, us)

log = logging.getLogger(__name__)
BANK_SIC, INSURANCE_SIC, BROKER_SIC, REIT_SIC = (6000, 6099), (6300, 6399), 6211, 6798  # SEC's SIC: depository
# institutions, insurance carriers, security brokers and dealers, real estate investment trusts
QUOTE = {"cn": "CNY", "hk": "HKD", "us": "USD"}
KINDS = {"银行": "bank", "保险": "insurer", "证券": "broker"}
SW_CODES = {"SW4801": "银行", "SW4802": "银行", "SW4803": "银行", "SW4804": "银行", "SW4805": "银行", "SW4901": "证券",
            "SW4902": "保险", "SW4903": "多元金融"}  # the past snapshots' 申万 codes (SW48 银行; SW49 非银金融)
ROLE = r"董事|总经理|總經理|总裁|總裁|行政總裁|主席|董事会秘书|財務總監|财务总监|首席"
MANAGEMENT = (rf"(辞职|辞任|辭任|辭職|聘任|委任|选举|選舉|变更|變更|更換|更换).{{0,12}}({ROLE})|({ROLE}).{{0,8}}(辞职|辞任|辭任|辭職|"
              r"变更|變更)|Director or officer change")
AUDITOR = r"(变更|更换|改聘|更換|辞任|辭任|辞职).{0,8}(会计师事务所|會計師事務所|核數師|审计机构)|(核數師|会计师事务所).{0,4}(变更|更換|辭任)|Auditor change"


def market_of(code: str) -> str:
    return "cn" if re.fullmatch(r"\d{6}", code) else "hk" if re.fullmatch(r"\d{1,5}", code) else "us"


def normal(market: str, code: str) -> str:
    return code.zfill(5) if market == "hk" else code.upper()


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
        log.log(research.level(), "%s unavailable, the report goes on without it: %s", what, e)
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
    (us.from_annual). TSMC on 2026-11-13: the twelve months to September 2026, P/E 27 where its 2025 year gave 42, and
    the consensus years start in October 2026, not January."""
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


def yahoo_progress(last: dict, year_end: str, year_revenue) -> dict | None:
    """What a 20-F filer has reported of its current fiscal year, from Yahoo's quarters after its last year end (every
    one of them there, about 91 days apart, else None)."""
    q = [(date.fromisoformat(d), v) for d, v in last.get("quarters") or [] if d > year_end and v]
    start, end = date.fromisoformat(year_end), date.fromisoformat(last["period"])
    m = round((end - start).days / 91.25) * 3
    q = [(d, v) for d, v in q if (d - start).days > 20]
    if not 0 < m < 12 or len(q) != m // 3 or abs((q[-1][0] - end).days) > 20:
        return None
    prior = [v for d, v in last["quarters"] if any(abs((x - date.fromisoformat(d)).days - 365) <= 20 for x, _ in q)]
    return {"period": last["period"], "months": m, "revenue": sum(v for _, v in q), "ni": None, "step": q[-1][1],
            "step_months": 3, "prior": sum(prior) if len(prior) == len(q) else None, "year": year_revenue}


def progress(market: str, g: dict, st: pd.DataFrame) -> dict | None:
    """The reported part of the current fiscal year (forecasts.py's windows and its check of old forecasts)."""
    if market != "us":
        return sheet.progress(st)
    last, a = g["latest"], st[st["months"] == 12]
    if last.get("quarters") and len(a):
        return yahoo_progress(last, a["period"].iloc[-1], checks.val(a.iloc[-1], "revenue"))
    return last.get("progress")


def results_day(last: dict, filings_: list[dict] | None, released: dict | None, notices: dict | None = None) -> str | None:
    """The day of the latest results: those released after the statements (judge.release), else the statements' own
    notice; HK's carry none: their A line's for the same period (inputs: both exchanges get one issuer's results the
    same evening), else the first results filing after the period's end."""
    if released:
        return released["date"]
    if isinstance(last.get("notice"), str) and last["notice"]:
        return last["notice"]
    if (notices or {}).get(last["period"]):
        return notices[last["period"]]
    days_ = sorted(x["date"] for x in filings_ or [] if x.get("kind") == "earnings" and x["date"] > last["period"]
                   and not judge.NOT_RESULTS.search(x.get("title") or ""))
    return days_[0] if days_ else None


def units(price: float, shares: float, quote: dict, listed: float | None, row: dict | None = None) -> float:
    """Ordinary shares per unit a US line trades in: 1, unless the filing's count is more than 20% off the line's own
    (its market value over its price): an ADR (TSMC's is 5 shares, Alibaba's 8) or a share class (BRK.B). The line's
    count is the screening's for a stock in the latest snapshot (`row`), which the daily build checked against SEC's
    counts (crosscheck.us_shares; stage 49d: Tencent's market value put Toyota's 10% off), so a report and the members'
    table read one count; else Tencent's market value, else Nasdaq's screener's, over today's price. Per-share figures
    then match the price and the consensus (per ADR)."""
    if row and all(pd.notna(row.get(k)) and row[k] > 0 for k in ("mcap", "price")):
        line = row["mcap"] / row["price"]
    else:
        line = ((quote or {}).get("mcap") or listed or 0) / price if price else 0
    if not (line and shares):
        return 1.0
    r = shares / line
    return r if abs(r - 1) > 0.2 else 1.0


def second_in_usd(a: pd.DataFrame, second: pd.DataFrame, label: str, fx: pd.Series) -> bool:
    """Yahoo's statements and estimates in US dollars under another currency's label: every figure the cross-check
    compares in the latest year both report is ours over the label's rate to the dollar, within 15% (each year's
    statements are translated at that year's rates, not today's). 中芯国际's A line: Yahoo's figures are its HK line's
    USD, labelled CNY (ours 6.3-7.4 times them at 6.67 to the dollar), so the cross-check left its 2025 out and its
    revenue estimates read 84% below its trailing revenue."""
    if label == "USD" or second is None or not len(second) or label not in fx:
        return False
    s = second.assign(day=pd.to_datetime(second["period"]))
    for i in range(len(a) - 1, -1, -1):
        near = s[(s["day"] - pd.Timestamp(a.iloc[i]["period"])).abs() <= pd.Timedelta(days=10)]
        if len(near):
            ours, other = a.iloc[i], near.iloc[-1]
            ratios = [ours[k] / other[k] for k in sheet.CHECK if k in other and pd.notna(ours.get(k)) and pd.notna(other[k])
                      and ours[k] > 0 and other[k] > 0]
            r = float(fx[label] / fx["USD"])
            return len(ratios) >= 3 and all(r / 1.15 <= x <= r * 1.15 for x in ratios)
    return False


def us_classes(code: str) -> list[str]:
    """The issuer's other US lines: the tickers SEC files under the same CIK (BRK.A beside BRK.B)."""
    ciks = sec.load_ciks() if sec.CIKS.exists() else pd.Series(dtype=float)
    return [c for c, k in ciks.items() if k == ciks.get(code) and c != code] if code in ciks else []


def listed_value(code: str) -> float | None:
    """A US line's market value in Nasdaq's screener (units' second source)."""
    return nasdaq.load_list().drop_duplicates("code").set_index("code")["mcap"].get(code) if nasdaq.LIST.exists() else None


def predates(path, key: str, empty: bool = False) -> bool:
    """A cache written before a field it must carry existed (stage 13: the US statements' non-operating assets, Nasdaq's
    quarters the consensus's basis is measured on): refetched however fresh, else stage 13's rules run on GAAP. An empty
    one (a 20-F filer's latest.json) never carries it: kept. `empty`: a JSON one with the field empty too (Yahoo's
    trailing figures without revenue, kept while it sent no TotalRevenue, 2026-12-08 on; its stand-in since:
    yahoo.STANDIN); otherwise an empty field is the company's answer (no progress figures)."""
    if research.KEPT.get() or not path.exists():  # a member's kept table is read as it is (research.kept)
        return False
    if path.suffix == ".json":
        return bool(x := load(path)) and (x.get(key) is None if empty else key not in x)
    return key not in pd.read_csv(path, nrows=0).columns


def optional_flag(path) -> bool | None:
    """A US company's ASC 980 answer (us.rate_regulated), None where it wasn't read."""
    return load(path).get("regulated") if path.exists() else None


def from_backup(path) -> bool:
    """A cached statements table built from the backup (cn.statements): reused for the day it was written only."""
    if not path.exists():
        return False
    t = pd.read_csv(path, nrows=1)
    return "source" in t and (t["source"] == "Sina").any()


PROFILE = ("country", "business", "employees", "sector", "industry", "report_currency", "currency")  # don't go stale


def street_of(f, market: str, code: str, today: date, age_: int) -> tuple[dict, str | None]:
    """Yahoo's summary (stage 33: optional): fresh (`age_` days), else its cache up to `statements` days old; older or missing (Yahoo
    blocked), only its company profile stays (a stale target, rating or forecast never goes out) and the second value
    says why."""
    path, limit = f / "street.json", days("statements")
    try:  # a failed refresh returns the cache there is, whatever its age (cached): its age is judged here
        street = cached(path, age_, lambda: sources.summary(market, code, today))
    except Exception as e:
        log.log(research.level(), "%s Yahoo summary unavailable: %s", code, e)
        return {}, "Yahoo 摘要无法取得"
    age = (today - date.fromtimestamp(path.stat().st_mtime)).days
    if age <= limit or research.KEPT.get():
        return street, None
    return {k: street.get(k) for k in PROFILE}, f"Yahoo 摘要停在 {age} 天前"


def inputs(market: str, code: str, today: date, accounts: int, weekly: int, daily: int, quote: dict | None = None) -> dict:
    """What a company's valuation reads, in its research folder, each table from its cache while fresh (stage 49d): the
    statements and their second source (`accounts` days), the consensus (`weekly`), Yahoo's summary, the dividends and
    the US filings (`daily`). One function for a report (gather) and for the members the daily build keeps
    (keep.refresh), so the two read one set of tables. Yahoo's tables are optional (stage 33): the summary
    (street_of) and the second source (left out of the cross-check). `quote`: a US line's price and market value."""
    f, S = folder(market, code), days("statements")
    street, why = street_of(f, market, code, today, daily)
    g = {"street": street, "street_missing": why, "single": False, "filings": []}
    g["second"] = optional(f / "second.csv.gz", -1 if predates(f / "second.csv.gz", "revenue") else accounts,  # (yahoo.STANDIN)
                           lambda: sources.annual(market, code), f"{code} Yahoo annual figures")
    if g["second"] is None:
        g["second"], g["second_missing"] = pd.DataFrame(columns=["period", "currency", "months"]), True
    if market == "cn":
        st = f / "statements.csv.gz"
        g["statements"] = cached(st, -1 if predates(st, "deposits") else min(accounts, 0) if from_backup(st) else accounts,
                                 lambda: cn.statements(code))
        c = f / "consensus.json"  # refetched when written before stage 37's dated brokers
        g["consensus"] = optional(c, -1 if predates(c, "brokers") else weekly, lambda: cn.consensus(code, today),
                                  f"{code} Eastmoney consensus")
        g["dividends"] = optional(f / "bonus.json", daily, lambda: cn.dividends(code), f"{code} 分红")
    elif market == "us":
        st = f / "statements.csv.gz"
        if not research.KEPT.get() and (not (fresh(st, accounts) and fresh(f / "latest.json", accounts)) or predates(st, "nonop") or
                                  predates(st, "claims") or
                                  predates(f / "latest.json", "tax") or not (f / "regulated.json").exists()):
            try:
                payload = us.companyfacts(code)  # several MB, parsed in memory and not kept
                quote = quote or {}
                mv = quote.get("mcap") or listed_value(code)
                line = mv / quote["price"] if mv and quote.get("price") else None  # the line's count, in its units
                table, last = us.with_classes(us.parse_statements(code, payload), us.latest(code, payload, today), payload, line)
                save(st, table)
                save(f / "latest.json", last)
                save(f / "regulated.json", {"regulated": us.rate_regulated(payload)})  # ASC 980 (stage 49c)
            except Exception as e:  # as cached(): a failed refresh keeps the cache there is (rule 4)
                if not (st.exists() and (f / "latest.json").exists()):
                    raise
                log.warning("%s SEC statements: refresh failed (%s); the cache is used", code, e)
        g["statements"], g["latest"] = load(f / "statements.csv.gz"), load(f / "latest.json")
        g["statements"], g["from_second_lines"] = us.with_second(g["statements"], g["second"], CONFIG["crosscheck"]["large"],
                                                                  damodaran.fund_house(market, code))
        if not g["latest"]:  # a 20-F filer: no quarterly reports, and its newest annual report can be missing from
            g["statements"], g["from_second"] = newer_years(g["statements"], g["second"])  # SEC's data for months
            g["foreign"] = True
            t = f / "trailing.json"
            g["latest"] = trailing_or_annual(g["statements"], optional(t, -1 if predates(t, "quarters") or predates(t, "revenue", True) else weekly, lambda: sources.trailing(
                market, code), f"{code} Yahoo trailing figures"), g["second"])
        elif sheet.ebit("us", g["latest"]) is None:  # SEC has neither an operating income nor a pretax profit for the
            g["statements"], g["latest"], g["profit_from_second"] = with_profit(  # trailing year (PulteGroup's own tags)
                g["statements"], g["latest"], g["second"], optional(f / "trailing.json", weekly, lambda: sources.trailing(
                    market, code), f"{code} Yahoo trailing figures"))
        c = f / "consensus.json"
        g["consensus"] = optional(c, -1 if predates(c, "actuals") else weekly, lambda: us.consensus(code), f"{code} Nasdaq consensus")
        if why and us.equibles_key():  # Yahoo's summary missing: the revenue forecasts' second source (its free key)
            g["revenue_second"] = optional(f / "equibles.json", weekly, lambda: us.equibles(code), f"{code} Equibles revenue forecasts")
        g["filings"] = cached(f / "filings.json", daily, lambda: filings.recent(market, code, today, 365, routine=True) or [])
    else:
        currency = g["street"].get("report_currency") or saved_currency(code) or (None if why else "HKD")
        if not currency:  # rule 5: statements read in the wrong currency would be wrong numbers
            raise RuntimeError(f"{code}: 报告币种未知（{why}，日常筛选也没有记录），无法读取财报")
        st = f / "statements.csv.gz"  # refetched when written before stage 51's bonds were in its debt
        st = cached(st, -1 if predates(st, "deposits") else accounts, lambda: hk.statements(code, currency))
        if st.empty:  # no Eastmoney statements (REITs): Yahoo's annual series is the only source
            st, g["single"] = g["second"].reindex(columns=STATEMENT), True
        g["statements"], g["consensus"] = st, None
        a_line = listings.issuer(market, code).query("market == 'cn'")
        if len(a_line):  # an A+H issuer's dividends as declared, per fiscal year, from its A line's 分红, and one
            a = a_line["code"].iloc[0]  # consensus for both lines: the A line's (Eastmoney's, the deeper: 平安's A line
            g["a_dividends"] = cached(folder("cn", a) / "bonus.json", S, lambda: cn.dividends(a))  # had 6.52 / 7.53 for
            c = folder("cn", a) / "consensus.json"  # 2026-27, its H line Yahoo's 7.02 / 8.88: 14.8% vs 22.2%
            g["consensus"] = optional(c, -1 if predates(c, "brokers") else weekly, lambda: cn.consensus(a, today),
                                      f"{a} Eastmoney consensus")
            filed = optional(folder("cn", a) / "statements.csv.gz", accounts, lambda: cn.statements(a), f"{a} statements")
            g["notices"] = {} if filed is None else dict(filed.dropna(subset=["notice"])[["period", "notice"]].to_numpy())
    return g


def snapshot_quote(row: dict) -> dict:
    """A snapshot row's price and market value, in the shape of a report's quote (sources.tencent)."""
    return {"price": float(row["price"]), "mcap": None if pd.isna(row["mcap"]) else float(row["mcap"]), "date": row["snap_date"]}


def member_tables(market: str, code: str, today: date, row: dict | None) -> dict:
    """A member's tables as gather shapes a report's, read as they are kept (research.kept): the same valuation inputs
    (inputs), no page-only ones, and the daily snapshot's price and market value for the day's quotes. `row` None: an
    A+H issuer's line outside the snapshot, read for its history, at its last month-end close."""
    f, g = folder(market, code), inputs(market, code, today, 0, 0, 0)
    bars = {n: load(p) if (p := f / f"{n}.csv.gz").exists() else pd.DataFrame() for n in ("dividends", "monthly", "splits")}
    if row is None:
        m = bars["monthly"]
        row = {"price": float(m["close"].iloc[-1]) if len(m) else None, "mcap": None, "snap_date": f"{m['month'].iloc[-1]}-28" if len(m) else None}
    if not row["price"] or pd.isna(row["price"]):
        raise RuntimeError(f"{code}: no price")
    return g | {"prices": bars, "tencent": snapshot_quote(row), "flows": {"dividends": g.get("dividends")} if market == "cn" else {}}


def indicated(divs: pd.DataFrame, today: date) -> float | None:
    """What a US payer's dividend runs at a year (stage 53): the lower of its last two payments x the payments a year, the
    indicated dividend its yield is quoted on, plus what it pays beyond the payments around it in the same season every
    year, as far as it did the year before (HSBC's final, Progressive's year-end one). A special payment isn't repeated,
    and a year's window that catches three of four payments isn't a cut: Host Hotels' 1.67 over 12 months held a one-time
    0.72, and its value as a REIT, the worth of its dividends, with it; Scotiabank's 2.40 was 3 payments of 0.80. It misses
    the next 12 months' dividend by less than the sum over the last 12 (backtest/forecast.py `indicated`). None for one who
    pays less often than quarterly or has missed a payment: the sum over the last 12 months."""
    d = divs.groupby("ex_date")["dps"].sum().sort_index() if len(divs) else []
    if len(d) < 4:
        return None
    paid, when = d.to_list(), pd.to_datetime(pd.Series(d.index))
    gap, age = when.tail(4).diff().dt.days.median(), (pd.Timestamp(today) - when).dt.days
    if gap > 115 or age.iloc[-1] > 150:
        return None
    base = min(paid[-2:])
    out = base * (12 if gap < 45 else 4)
    counted = []  # the latest of each season only: two Decembers can lie within a year when the second came days earlier
    for i in range(len(paid) - 1, 0, -1):
        around = max(paid[i - 1:i] + paid[i + 1:i + 2])
        if age[i] <= 365 and paid[i] > around and not any(320 <= age[i] - a for a in counted):
            year_ago = [p for p, a in zip(paid, age - age[i]) if 320 <= a <= 410]
            out += max(0.0, min(paid[i], max(year_ago, default=0.0)) - max(around, base))
            counted.append(age[i])
    return float(out)


def gather(market: str, code: str, today: date, renew: bool = False) -> dict:
    """A report's tables: what its valuation reads (inputs) and what only its pages do (bars, money flows, segments, the
    filings list); `renew`: the statements, the consensus and the street's figures refetched whatever their age
    (results released since the statements: results())."""
    f, S, D = folder(market, code), days("statements"), days("daily")
    R = -1 if renew else S  # -1: never fresh
    # The price of the moment, the saved one where Tencent doesn't answer. A saved one is yesterday's once the market has
    # opened (不评级 for an old price, until stage 53) and the morning's after it has closed; the bars follow its day.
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
    if market != "us":  # the filings on every build (D3): results since the statements are found the day they are filed
        g["filings"] = cached(f / "filings.json", D, lambda: filings.recent(market, code, today, 365, routine=True) or [])
    return g


def saved_currency(code: str) -> str | None:
    """An HK company's reporting currency as the daily build last saved it (Yahoo's, weekly; fetch/yahoo.CONSENSUS)."""
    if not yahoo.CONSENSUS.exists():
        return None
    c = pd.read_csv(yahoo.CONSENSUS, dtype={"code": str}).drop_duplicates("code", keep="last").set_index("code")
    cur = c["report_currency"].get(code) if "report_currency" in c else None
    return cur if isinstance(cur, str) else None


def unavailable(market: str, code: str, g: dict, cons: dict, kind: str) -> list[str]:
    """The value's inputs that are in no source, or that Yahoo alone gives and that are missing or too old (stage 33): no rating without them.
    Revenue forecasts feed only the DCF's margin path, so a bank's, insurer's, broker's or REIT's value goes on without
    them (value.METHODS); an HK line's EPS consensus feeds every type (an A+H issuer's is its A line's, Eastmoney's). A
    company the daily build's saved Yahoo table shows with no analysts wouldn't have Yahoo's forecasts either: its
    value goes on as it would with Yahoo up."""
    if g.get("revenue_gap"):
        return ["12个月收入（来源有利润、没有收入）"]
    if g.get("no_equity"):  # what belongs to the holders isn't known (a partnership whose one source has no equity line)
        return ["股东权益（SEC 和 Yahoo 都没有）" if market == "us" else "股东权益（财报来源没有）"]
    if kind not in checks.FINANCIAL | {"reit"} and g.get("no_profit"):
        return ["营业利润（SEC 和 Yahoo 都没有）" if market == "us" else "营业利润（财报来源没有）"]
    if not g.get("street_missing"):
        return []
    why, dcf = g["street_missing"], kind not in checks.FINANCIAL | {"reit", "pre_revenue"}
    if market == "us" and dcf and not (g.get("revenue_second") or {}).get("revenue") and covered(yahoo.US_TREND, code):
        return [f"收入预测（{why}）"]
    if market == "hk" and not cons.get("source", "").startswith("Eastmoney") and covered(yahoo.CONSENSUS, code):
        return [f"盈利预测（{why}）"]
    if market == "cn" and dcf and not cons.get("revenue") and cons.get("eps"):
        return [f"收入预测（{why}，东方财富也没有）"]
    return []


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
    if g.get("second_missing"):
        out.append("Yahoo 年度数据无法取得：财报未做第二来源核对")
    if (g["prices"].get("daily") is not None and "source" in g["prices"]["daily"]
            and (g["prices"]["daily"]["source"] == "Tencent").any()):
        out.append("日线来自腾讯（Yahoo 无法取得）：股息记录只含近两年")
    st = g.get("statements")
    if st is not None and "source" in st and (st["source"] == "Sina").any():
        da = "折旧摊销取自同花顺" if "da" in st and st.loc[st["months"] == 12, "da"].tail(1).notna().all() \
            else "折旧摊销无法取得（净负债/EBITDA 实为净负债/EBIT，M 值未计算）"
        out.append(f"财务报表来自新浪财经（东方财富无法取得）：{da}，银行、保险的监管指标未列入")
    return out


def results(market: str, g: dict, today: date) -> dict | None:
    """Results released after the statements' latest period (judge.release's test, on the gathered tables)."""
    latest = g["latest"] if market == "us" else sheet.latest_vs_prior(g["statements"].sort_values("period"))
    return judge.release({"latest": latest, "consensus": {"next_earnings": g["street"].get("next_earnings")}},
                         g["filings"], today)


RELEASED = ("revenue", "op_income", "ni")  # what a release gives the trailing year (EPS follows the net profit)
DOUBT = ("ocf", "capex", "da")  # the cash flows the missing filing leaves at the filed period


def latest_results(market: str, code: str, g: dict, new: dict | None, today: date) -> dict | None:
    """The trailing figures of a quarter released after the filed statements (stage 46 (c)), for a US 10-Q / 10-K filer:
    Yahoo's trailing series (sources.trailing) has the released quarter before SEC's data does (NVIDIA's quarter to
    2026-10: revenue $115.8bn in its 2026-11-17 release, in Yahoo's trailing twelve months of 2026-12-06). Taken only
    when a release exists (judge.release), Yahoo's period is later than the filed one, and its own quarters add up to the
    filed trailing revenue to the filed period within the cross-check's large gap (the same basis as SEC's). The trailing
    revenue, operating profit and net profit are replaced; the balance sheet and the cash flows stay the filed period's.
    {"date", "period", "filed", "figures", "doubt"} or None. HK has no such overlay and CN's 业绩快报 isn't read by the
    build: both stay on their filed statements (PLAN.md, stage 46)."""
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


def official(market: str, row: dict | None, template: str | None = None) -> str | None:
    """The market's own class of a listing: "bank", "insurer", "broker", "reit", "other" (classed, none of these) or
    None (no class known). The US: SEC's SIC (60 depository institutions, 63 insurance carriers, which file under
    Regulation S-X Article 9 and 7; 6211 broker-dealers; 6798 real estate investment trusts); HK: the snapshot's industry type (金融-银行, 金融-保险, 投资银行业与经纪业);
    CN: the statements' template (Eastmoney's ORG_TYPE), else the 申万 industry (银行, 保险, 证券; the past snapshots'
    codes: SW_CODES)."""
    row = row or {}
    if market == "us":
        cik = row.get("cik")
        if cik is None or pd.isna(cik) or not frames.SIC.exists():
            return None
        sic = sic_table(frames.SIC).get(str(int(cik)))
        if sic is None or pd.isna(sic):
            return None
        return ("bank" if BANK_SIC[0] <= sic <= BANK_SIC[1] else "insurer" if INSURANCE_SIC[0] <= sic <= INSURANCE_SIC[1]
                else "broker" if sic == BROKER_SIC else "reit" if sic == REIT_SIC else "other")
    if market == "hk":
        t = row.get("industry_type")
        if not isinstance(t, str) or not t:
            return None
        return "bank" if t.startswith("金融-银行") else "insurer" if t.startswith("金融-保险") else "broker" if "经纪" in t else "other"
    names = [SW_CODES.get(x[:6], x) for x in (template, row.get("industry")) if isinstance(x, str) and x]
    for x in names:
        for key, kind in KINDS.items():
            if key in x:
                return kind
    return "other" if names else None


def us_name(code: str) -> str | None:
    """A US listing's name as SEC and Nasdaq give it (the listings' English name)."""
    me = listings.issuer("us", code)
    me = me[me["code"] == code]
    return me["name_en"].iloc[0] if len(me) and isinstance(me["name_en"].iloc[0], str) else None


@lru_cache(maxsize=1)
def sic_table(path) -> dict:
    return pd.read_csv(path, dtype={"code": str}).drop_duplicates("code").set_index("code")["sic"].to_dict()


def carrier(market: str, code: str, snap: pd.DataFrame) -> bool:
    """An insurance carrier by its regulator's or exchange's class (official), so its balance sheet holds float."""
    row = snap[snap["code"] == code] if len(snap) else snap
    return not row.empty and market != "cn" and official(market, row.iloc[0].to_dict()) == "insurer"


def lender(year) -> bool:
    """A year's accounts in which the money lent is the raw material, as a bank's (Damodaran, "Valuing Financial Service
    Firms", 2009), so operating profit (pretax + interest) isn't one:
    - interest expense above revenue (stage 49c): the revenue is net of the cost of the money lent (Farmer Mac: revenue
      0.41bn, interest 1.22bn in 2025; its margin read 313%);
    - customers' deposits above equity and debt together (stage 51): deposits are its main funding, though the regulator's
      class is finance services (SIC 6199: American Express, Synchrony, SoFi). A DCF set Synchrony's 15bn of bonds, and
      not its 81bn of deposits, against a profit before the interest on both: 5.1 times its price."""
    get = lambda key: checks.val(year, key) or 0.0
    revenue = get("revenue")
    return revenue > 0 and abs(get("interest")) > revenue or get("deposits") > max(get("equity"), 0.0) + get("debt")



def kind_of(market: str, industry: str, sector: str | None, own: str | None, listing_kind: str | None = None,
            op_income: bool = True, lends: bool = False) -> str:
    """The listing's kind, one rule for a fact sheet and for the members its market's ratio and the regression read
    (market.form; stage 42b). `own`: the market's own class (official()). Damodaran values financial service firms on
    their equity, since their debt is raw material ("Valuing Financial Service Firms", 2009); deposits and float are
    what a regulator classes, and his datasets file custody banks, card lenders and life insurers under catch-alls
    (State Street: Investments & Asset Management; Capital One, Corebridge: Financial Svcs. (Non-bank & Insurance)), so:
    - a bank or an insurer is what the market's own class says, where it has one (SIC 6022 State Street, 6029 the
      foreign banks' ADRs; 6411 insurance brokers aren't carriers), else his industry (Bank, Insurance, Reinsurance);
      a carrier he files under an operating sector with an operating income (UnitedHealth: Health Care) stays general,
      its float's assets in the business (build); without an operating income its pretax profit carries investment
      gains (Article 7's revenue): an insurer;
    - a broker is his Brokerage & Investment Banking, or the market's broker-dealer class for a company he doesn't
      classify (SIC 6211 also holds asset managers he files apart: BlackRock); in CN the template or 申万 decides all
      three, as the accounts' layout follows it;
    - a lender he files as non-bank, by its own accounts (`lends`: lender), is valued as a bank (Farmer Mac, SIC 6111:
      stage 49c; American Express: stage 51); SEC's lenders' group (61) also holds exchanges and neobanks (6199:
      Coinbase, Chime), so the class doesn't decide it;
    - anything else is general (exchanges, card networks, lenders that report gross revenue)."""
    if listing_kind == "reit" or own == "reit" or re.search(r"REIT|R\.E\.I\.T|Real Estate Investment Trust|房地产投资信托", industry or ""):
        return "reit"
    his = None if not industry else "bank" if industry.startswith("Bank") else "insurer" \
        if industry.startswith(("Insurance", "Reinsurance")) else "broker" if industry.startswith("Brokerage") else "general"
    if market == "cn" and own in ("bank", "insurer", "broker"):
        return own
    if own == "insurer":
        return "general" if his == "general" and sector not in (None, "", "Financials") and op_income else "insurer"
    if own == "bank" or (own is None and his in ("bank", "insurer")):
        return own or his
    if his == "broker" or (his is None and own == "broker"):
        return "broker"
    return "bank" if lends and sector == "Financials" and own in (None, "other") else "general"


def consensus(market: str, g: dict, last_fy: int) -> dict:
    """EPS by fiscal year from the market's consensus source, Yahoo's beside it, and the street's targets and ratings."""
    street, c = g["street"], g["consensus"] or {}
    yahoo_eps = sources.eps_years(street.get("estimates") or {})
    eps = {y: v for y, v in (c.get("eps") or yahoo_eps).items() if int(y) > last_fy and v is not None}
    eastmoney = c.get("source", "").startswith("Eastmoney")  # CN, and an A+H issuer's H line (its A line's)
    main = c if c and market != "hk" else street  # HK: Yahoo's targets and ratings are its own line's (an A line's
    # target is on the A price); CN and US: Eastmoney's and Nasdaq's, Yahoo beside them
    out = {"source": c.get("source", "Yahoo"), "eps": eps, "currency": "CNY" if eastmoney else
           street.get("est_currency") if market == "hk" else "USD", "analysts": main.get("analysts"),
           "eps_yahoo": {y: v for y, v in yahoo_eps.items() if int(y) > last_fy}, "ratings": main.get("ratings"),
           "target_mean": main.get("target_mean"), "target_high": main.get("target_high"), "target_low": main.get("target_low"),
           "target_yahoo": street.get("target_mean"), "target_yahoo_range": [street.get("target_low"), street.get("target_high")],
           "analysts_yahoo": street.get("analysts"),  # the count behind Yahoo's target (rating.street_target)
           "ratings_yahoo": street.get("ratings"), "upgrades_6m": street.get("upgrades_6m"),
           "downgrades_6m": street.get("downgrades_6m"), "surprises": street.get("surprises"),
           "next_earnings": street.get("next_earnings"), "actuals": c.get("actuals"),
           "estimates": {y: n for y, n in (c.get("estimates") or {}).items() if y in eps}}  # Nasdaq's count by year (stage 47)
    est = street.get("estimates") or {}
    e0, e1 = est.get("0y") or {}, est.get("+1y") or {}
    if e0.get("end"):  # Yahoo's revenue and EPS range by fiscal year; revenue only when +1y's end differs from 0y's
        year, same = int(e0["end"][:4]), e1.get("end") == e0.get("end")  # (Yahoo repeats 0y's end for AAPL)
        out["yahoo_years"] = {str(y): {"revenue": None if same else e.get("revenue"), "eps_low": e.get("eps_low"),
                                       "eps_high": e.get("eps_high"), "eps_90d": e.get("eps_90d")}
                              for y, e in ((year, e0), (year + 1, e1)) if e}
        # the estimate's own currency as Yahoo names it: Infosys reports in US dollars and its analysts forecast in
        # rupees, so its forecast revenue read 96 times its own; else the accounts' (BeiGene's A line reports in USD there)
        out["revenue_currency"] = street.get("rev_currency") or street.get("report_currency")
        out["revenue_ago"] = {"year": str(year - 1), "revenue": e0.get("revenue_ago")}  # the year before, as the
        # analysts count it (forecasts.on_our_basis)
    second = (g.get("revenue_second") or {}) if g.get("street_missing") else {}  # Equibles' (US): only without Yahoo's
    out["revenue_second"] = {y: v for y, v in (second.get("revenue") or {}).items() if int(y) > last_fy}
    out["revenue_second_currency"] = second.get("currency")
    y0 = min(set(eps) & set(out["eps_yahoo"]), default=None)
    out["basis"] = BASIS.get(out["source"])
    same = out["currency"] == (street.get("est_currency") or out["currency"])  # Novo's: Nasdaq in USD, Yahoo in DKK
    out["basis_gap_yahoo"] = abs(eps[y0] - out["eps_yahoo"][y0]) / abs(out["eps_yahoo"][y0]) if same and y0 and out["eps_yahoo"][y0] else None
    if eastmoney:  # the same brokers' revenue (CNY, as their EPS), beside Yahoo's (forecasts.consensus_years)
        out["brokers"] = c.get("brokers") or []
        out["reports"], out["revenue"] = c.get("reports", []), {y: v for y, v in (c.get("revenue") or {}).items() if int(y) > last_fy}
    return out


BASIS = {"Eastmoney 研报一致预期": "reported profit to shareholders per share (归母)", "Nasdaq": "Nasdaq's (Zacks) consensus",
         "Yahoo": "Yahoo's consensus, often adjusted (non-GAAP) for US companies"}  # SNOW FY2027: Nasdaq -1.42, Yahoo +2.22


REIT_NOTE = "REIT: the street's per-share forecast is FFO (the industry's convention), not GAAP EPS; P/E on it isn't GAAP P/E"


def dividends(market: str, g: dict, last_fy: str, today: date, quote: str, report: str) -> dict[str, float]:
    """Dividends per share by year in the reporting currency, complete years only: CN (and an A+H issuer's H line, from
    its A line) by the fiscal year they are paid for (分红's report period, up to the last reported year), on today's
    share basis; else Yahoo's by the calendar year they went ex (before this year), each at its ex-date's rate."""
    if market == "cn" or g.get("a_dividends"):  # undone for the bonus shares (送转) issued after each
        source = g["flows"].get("dividends") if market == "cn" else g["a_dividends"]
        out, rows = {}, sorted((d for d in source or [] if d.get("progress") == "实施分配" and d["ex_date"]),
                               key=lambda d: d["ex_date"])
        for i, d in enumerate(rows):
            later = math.prod(1 + (x["bonus"] or 0) for x in rows[i + 1:]) * (1 + (d["bonus"] or 0) if d["dps"] else 1)
            if d["period"] and d["dps"] and d["period"][:4] <= last_fy:
                out[d["period"][:4]] = out.get(d["period"][:4], 0) + d["dps"] / later
        return out
    divs = g["prices"]["dividends"]
    if not len(divs):
        return {}
    if quote != report:
        rate = yahoo.cny_per(pd.Series(quote, index=divs.index), divs["ex_date"]) / \
            yahoo.cny_per(pd.Series(report, index=divs.index), divs["ex_date"])
        fx = yahoo.load_fx()
        divs = divs.assign(dps=divs["dps"] * rate.fillna(fx.get(report, math.nan) / fx.get(quote, math.nan)))
    return {y: v for y, v in sources.dividend_years(divs).items() if y < str(today.year)}


def price_of(market: str, code: str, g: dict) -> tuple[dict, dict, str | None]:
    """A report's price: (the bars' price facts on the price's basis, the choice among the sources (sheet.price_choice),
    the date of Tencent's quote)."""
    daily, val_cn, t = g["prices"]["daily"], g.get("valuation"), g["tencent"] or {}
    px = sources.price_facts(daily, code, sources.INDEX[market][1])
    t_date = t["date"] if "date" in t else sources.quote_date(t.get("time"), market)  # before stage 32: only its time
    bars = "Tencent bars" if "source" in daily and (daily["source"] == "Tencent").any() else "Yahoo"
    found = [{"source": bars, "price": px["close"], "date": px["date"]},
             {"source": "Tencent", "price": t.get("price"), "date": t_date,
              "traded": not (t.get("volume") == 0 and t.get("price") == t.get("prev"))}]
    if market == "cn" and val_cn is not None and len(val_cn):
        found.insert(0, {"source": "Eastmoney", "price": float(val_cn.iloc[-1]["close"]), "date": val_cn.iloc[-1]["date"]})
    splits = [(r["date"], r["ratio"]) for r in g["prices"]["splits"].to_dict("records")] if len(g["prices"]["splits"]) else []
    splits += [(d["ex_date"], 1 + d["bonus"]) for d in (g["flows"].get("dividends") or []) if market == "cn" and d.get("bonus")
               and d.get("ex_date")]
    quote = sheet.price_choice(found, sources.market_day(market), splits, px["date"])
    if quote["split"] != 1:  # the bars' price levels on the price's basis
        px |= {k: px[k] / quote["split"] for k in ("close", "high_52w", "low_52w")}
    return px, quote, t_date


def build(market: str, code: str, today: date | None = None, row: dict | None = None) -> dict:
    """The fact sheet, saved as facts.json. A market's members (stage 49d; market.member) are composed by this same
    function from their kept tables (research.kept), at the price of their snapshot `row`: no request, nothing saved,
    and what only a report's pages show left empty."""
    today, code, kept = today or date.today(), normal(market, code), research.KEPT.get()
    g = member_tables(market, code, today, row) if kept else gather(market, code, today)
    new = results(market, g, today)
    if new and not kept and not fresh(folder(market, code) / "statements.csv.gz", 0):  # once a day while the source lacks them
        log.info("%s: results of %s after the statements' %s: statements, consensus and street refetched", code,
                 new["date"], new["period"])
        g = gather(market, code, today, renew=True)
    g["released"] = latest_results(market, code, g, new, today)
    if g["released"]:  # the released quarter's trailing figures; the balance sheet and cash flows stay the filed period's
        g["latest"] = g["latest"] | g["released"]["values"] | {"revenue_prior": None, "ni_prior": None}  # no year-ago twelve
        # months to this quarter: the growth reads the last fiscal year's instead of a 15-month span (value.latest_growth)
    st = g["statements"].sort_values("period").reset_index(drop=True)
    a = st[st["months"] == 12].tail(11).reset_index(drop=True)
    if a.empty:
        raise NoAnnual(market, code)
    snap = sheet.snapshot(market, today)
    updates = {} if kept else {"gdp": gdp.update, "damodaran's monthly premium": damodaran.update_premium}
    for what, update in updates.items():  # a failure: the saved table stands (no premium saved: the January table's)
        try:
            update(today)
        except Exception as e:
            log.warning("%s: %s", what, e)
    try:
        if not kept:
            damodaran.update(today)
        dam = damodaran.industry_of(market, code)
        for _, o in listings.issuer(market, code).iterrows():  # an A+H issuer may be classified under its other line
            dam = dam or damodaran.industry_of(o["market"], o["code"])
        for other in us_classes(code) if market == "us" else []:  # another share class's line (Berkshire's BRK.A)
            dam = dam or damodaran.industry_of("us", other)
        if market == "us" and not dam:  # an ADR he lists only at home (Novo Nordisk: CPSE:NOVO B), by its name (stage 49b)
            dam = damodaran.industry_abroad(us_name(code), g["street"].get("country"))
        dam = dam or damodaran.industry_like(market, code, snap, g["street"].get("country"))
    except Exception as e:
        log.warning("damodaran: %s", e)
        dam = {}
    lst = listings.issuer(market, code)
    me = lst[(lst["market"] == market) & (lst["code"] == code)]
    floats = carrier(market, code, snap)
    row = snap[snap["code"] == code].iloc[0].to_dict() if len(snap) and (snap["code"] == code).any() else {}
    template = st["org_type"].iloc[-1] if market == "cn" and "org_type" in st else None
    his = {} if dam.get("inferred") else dam  # his own class only, as the members' rule reads (an industry inferred from
    # similar companies made Cboe, SIC 6200, a broker: stage 42b)
    kind = kind_of(market, his.get("industry", ""), his.get("sector"), official(market, row, template),
                   me["kind"].iloc[0] if len(me) else None,
                   market != "us" or g["latest"].get("op_income") is not None or a["op_income"].notna().iloc[-1],
                   lender(a.iloc[-1]))
    if kind in checks.FINANCIAL:  # investments and their income are a bank's or insurer's business, not set apart
        st, a = (x.assign(**{c: float("nan") for c in ("invest_income", "fv_change", "interest_income", "nonop")})
                 for x in (st, a))
    # an operating business holding float: its cash and investments back its claims and their income is in its
    # operating income (Article 7), so they are operating assets, in its capital and not added in the bridge (Damodaran:
    # an asset whose income is in EBIT is not valued apart); shown as they are (its net debt is still net of its cash)
    held = floats and kind not in checks.FINANCIAL
    street, report_cur = g["street"], a["currency"].dropna().iloc[-1] if a["currency"].notna().any() else QUOTE[market]
    quote_cur = street.get("currency") or QUOTE[market]
    fx = yahoo.load_fx()
    rate = float(fx.get(report_cur, math.nan) / fx.get(quote_cur, math.nan)) if report_cur != quote_cur else 1.0
    dps = dividends(market, g, a.iloc[-1]["period"][:4], today, quote_cur, report_cur)
    if st["shares"].isna().all():  # rule 5: no count, no per-share figure
        raise RuntimeError(f"{code}: no share count in its statements")
    shares = st.dropna(subset=["shares"])["shares"].iloc[-1]
    if market == "us" and g["latest"].get("shares"):  # the latest filing's cover count
        shares = g["latest"]["shares"]
    if market == "hk" and "issued" in st and st["issued"].notna().any():  # issued, not the period's weighted average
        shares = st["issued"].dropna().iloc[-1]
    val_cn, t = g.get("valuation"), g["tencent"] or {}
    if val_cn is not None and len(val_cn):
        shares = float(val_cn.iloc[-1]["shares"])
    if kept:
        px, quote, t_date = {"close": t["price"], "date": t["date"]}, {"price": t["price"], "date": t["date"], "problem": None}, t["date"]
        shares = t["mcap"] / t["price"] if market == "cn" and t["mcap"] else shares  # Eastmoney's count, as a report's
    else:
        px, quote, t_date = price_of(market, code, g)
    price = quote["price"]
    # every year's share count on today's basis, so dilution, payouts and per-share history aren't split or bonus effects
    if market == "cn":
        bonuses = [(d["ex_date"], d["bonus"]) for d in g["flows"].get("dividends") or [] if d["bonus"] and d["ex_date"]]
        a["shares"] = sheet.cn_shares(a, st.dropna(subset=["share_capital"]).iloc[-1], shares, bonuses).values
        a["div_paid"] = a["period"].str[:4].map(dps) * a["shares"]  # the cash flow lumps interest paid in
    else:
        a["shares"] = sheet.split_basis(a, g["prices"]["splits"]).values
    if market == "us":  # an ADR or another share class: shares in the line's own units
        if row and not kept:  # the snapshot's count on the basis of today's price: a split since its own
            row["price"] /= math.prod(x["ratio"] for x in g["prices"]["splits"].to_dict("records")
                                      if str(row.get("price_date")) < x["date"] <= str(quote["date"]))
        per = units(price, shares, g["tencent"], listed_value(code), row)
        shares, a["shares"] = shares / per, a["shares"] / per
    g["no_equity"] = bool(a["equity"].isna().all())
    fin = kind in checks.FINANCIAL  # banks', insurers' and brokers' debt, cash and operating cash flow are their business
    usd = not g["single"] and second_in_usd(a, g["second"], report_cur, fx)  # Yahoo's figures in its US dollars:
    if usd:  # no figure to compare at one rate (each year's translation differs), and its estimates are in dollars
        g["street"] = g["street"] | {"report_currency": "USD", "rev_currency": "USD"}  # (consensus' revenue_currency)
    check, a = sheet.crosscheck(a, None if g["single"] or usd else g["second"], fin)  # a figure > 5% off is left out
    if usd:
        check = {"second_in_usd": "Yahoo's figures are in US dollars under a CNY label: not compared"}
    mcap = price * shares
    t12 = ({"revenue": g["latest"].get("revenue"), "ni": g["latest"].get("ni"), "ocf": g["latest"].get("ocf")} if market == "us"
           else {k: sheet.ttm(st, k) for k in ("revenue", "ni", "ocf")})
    for k in ["capex", "da", "tax"] + sheet.EBIT_KEYS:
        t12[k] = sheet.ttm(st, k, sparse=k in sheet.SPARSE) if market != "us" else g["latest"].get(k)
    if market == "us":  # stage 53: a trailing year without the line (Yahoo's) has its last annual report's
        part = sheet.bought_share(a)
        t12["bought"] = (g["latest"].get("amortized") or sheet.amortized(a).iloc[-1]) * part if part else 0.0
        charge = ((g["latest"].get("unusual") or {}).get("restructuring") or 0.0) - sheet.usual_restructuring(a) * (t12["revenue"] or 0.0)
        t12["uneven"] = max(charge, 0.0)  # sheet.uneven, the trailing year's
    bal = st.iloc[-1].copy()  # the latest balance sheet (US: the latest 10-Q's equity on the last 10-K's layout)
    if market == "us" and g["latest"].get("equity"):
        bal["equity"] = g["latest"]["equity"]
    apart = 0.0 if held else (checks.val(bal, "cash") or 0) + (checks.val(bal, "nonop") or 0)
    ev = None if fin else mcap * rate + sum(checks.val(bal, c) or 0 for c in ("debt", "minority", "pref")) - apart  # the
    # operating assets', as EBIT is: the claims ahead of common holders (preferred stock and perpetual securities at
    # carrying value, which book_common below leaves out of the equity) are part of it
    ebit = sheet.ebit(market, t12)
    common = None if checks.val(bal, "equity") is None else checks.val(bal, "equity") - (checks.val(bal, "pref") or 0)
    g["no_profit"] = ebit is None
    # an operating profit and no revenue: the revenue is unknown, not none (stage 49b's untouched test: ExxonMobil
    # Holdings, a successor registrant whose SEC file has one 10-Q, its history under the old company's CIK, which free
    # data doesn't link; Yahoo's trailing year had its profit and no revenue line)
    g["revenue_gap"] = t12["revenue"] is None and ebit is not None and ebit > 0
    last = g["latest"] if market == "us" else sheet.latest_vs_prior(st)
    cons = forecasts.fresh(consensus(market, g, forecasts.fiscal(a.iloc[-1]["period"]).year),
                           results_day(last, g["filings"], results(market, g, today), g.get("notices")), shares, today)
    eps_years = sorted(cons["eps"])
    est_rate = float(fx.get(quote_cur, math.nan) / fx.get(cons["currency"], math.nan)) if cons["currency"] not in (None, quote_cur) else 1.0
    next_eps = cons["eps"][eps_years[0]] * est_rate if eps_years else None
    pe_fwd = checks.div(price, next_eps) if next_eps and next_eps > 0 else None  # a forecast loss: no forward P/E
    g_eps = forecasts.eps_growth(cons["eps"])
    year_ago = (pd.Timestamp(today) - pd.Timedelta(days=365)).strftime("%Y-%m-%d")
    if market == "cn":
        dps_12m = sum(d["dps"] for d in g["flows"].get("dividends") or [] if d["ex_date"] and d["ex_date"] > year_ago)
    else:
        divs = g["prices"]["dividends"]
        dps_12m = float(divs.loc[divs["ex_date"] > year_ago, "dps"].sum()) if len(divs) else 0.0
    rate_now = indicated(g["prices"]["dividends"], today) if market == "us" else None
    dps_rate = dps_12m if rate_now is None else rate_now
    balance = {k: None if fin and k in ("debt", "cash", "nonop") else checks.val(bal, k) for k in ("debt", "cash", "minority", "nonop", "pref", "claims")}
    valuation = {"price": price, "quote_currency": quote_cur, "report_currency": report_cur, "fx_quote_to_report": rate,
                 "balance": balance | {"period": bal["period"], "float_in_business": held},
                 "shares": shares, "market_cap": mcap, "market_cap_report": mcap * rate, "ev": ev, "ttm": t12,
                 "pe_ttm": checks.div(mcap * rate, t12["ni"]) if (t12["ni"] or 0) > 0 else None,
                 "book_common": common, "pb": checks.div(mcap * rate, common), "ps": checks.div(mcap * rate, t12["revenue"]),
                 "ev_ebit": checks.div(ev, ebit) if (ebit or 0) > 0 and ev is not None else None,
                 "fcf_yield": checks.div(t12["ocf"] - t12["capex"], mcap * rate) if None not in (t12["ocf"], t12["capex"]) and not fin else None,
                 "div_yield": checks.div(dps_rate, price), "dps_12m": dps_12m, "dps_rate": dps_rate, "pe_fwd": pe_fwd, "eps_growth_consensus": g_eps,
                 "peg": checks.div(pe_fwd, g_eps * 100) if g_eps and g_eps > 0 and pe_fwd else None,
                 "pe_digest_years": (0.0 if pe_fwd and pe_fwd <= 30 else math.log(pe_fwd / 30) / math.log(1 + g_eps)
                                     if pe_fwd and g_eps and g_eps > 0 else None)}  # a-stock-data: years to 30x
    valuation["released"] = g["released"]  # stage 46 (c): which trailing figures come from a release
    if market != "us" and check.get("left_out"):
        valuation["ttm_note"] = ("the latest fiscal year's figures more than 5% off the annual report's are left out "
                                 "(Eastmoney's restated comparatives); trailing figures may mix restated quarters with the year as filed")
    if market == "cn" and val_cn is not None:
        own = val_cn.assign(month=val_cn["date"].str[:7])
    else:
        own = sheet.own_multiples(g["prices"]["monthly"], a, quote_cur, report_cur, g["prices"]["splits"])  # a: today's basis
    own = own.tail(120)
    valuation["own_history"] = {k: sheet.stats(own[k], valuation[{"pe": "pe_ttm", "pb": "pb", "ps": "ps"}[k]]) for k in ("pe", "pb", "ps")}
    valuation["own_series"] = {"month": list(own["month"]), "pe": list(own["pe"]), "pb": list(own["pb"])}  # the report's band chart
    monthly = g["prices"]["monthly"]
    listed = monthly["listed"].iloc[0] if len(monthly) and "listed" in monthly else None
    listed_years = (today - date.fromisoformat(listed)).days / 365.25 if listed else None
    yields = {}
    if len(monthly):  # each year's dividends over its average price, both in the quote currency
        avg_px = monthly.groupby(monthly["month"].str[:4])["close"].mean()
        quoted = dps if market == "cn" else sources.dividend_years(g["prices"]["dividends"]) if len(g["prices"]["dividends"]) else {}
        yields = {y: quoted[y] / avg_px[y] for y in sorted(quoted) if y in avg_px and avg_px[y] > 0 and y < str(today.year)}
    acct = {"beneish": None if fin else checks.beneish(a), "piotroski": None if fin else checks.piotroski(a),
            "altman": None if fin else checks.altman(a, mcap * rate), "accruals": checks.accruals(a),
            "quality_screen": checks.quality_screen(a, kind, listed_years), "checklist": checks.checklist(a, kind),
            "income": checks.income(a, dps, price * rate, yields),
            "era_alpha": checks.era_alpha(a, sheet.quarters(st) if market != "us" else None),
            "earnings_signals": checks.earnings_signals(a)}
    if kind == "reit":  # its profit carries property revaluations: no payout on it (FFO isn't free)
        acct["income"]["payout"] = None
    if market == "cn":
        acct["cn_flags"] = checks.cn_flags(a, g["flows"])
    industry = (val_cn.iloc[-1]["industry"] if market == "cn" and val_cn is not None else
                snap.loc[snap["code"] == code, "industry"].iloc[0] if len(snap) and (snap["code"] == code).any() else street.get("industry"))
    titles = g["filings"] or []
    others = []  # the issuer's other listings (A+H): price and this listing's premium over it in one currency; none
    for _, o in lst[(lst["market"] != market) | (lst["code"] != code)].iterrows():  # with a US line (an ADR's ratio
        q = {} if kept else sources.tencent(o["market"], o["code"])                 # or a share class isn't 1:1)
        to_quote = float(fx.get(quote_cur, math.nan) / fx.get(QUOTE[o["market"]], math.nan))
        others.append({"market": o["market"], "code": o["code"], "price": q.get("price"), "currency": QUOTE[o["market"]],
                       "premium": price / (q["price"] * to_quote) - 1 if q.get("price") and "us" not in (market, o["market"]) else None})
    facts = {
        "code": code, "market": market, "built": stamp(), "kind": kind, "listed": listed,
        "name": (me["name"].iloc[0] if len(me) and pd.notna(me["name"].iloc[0]) else None) or (me["name_en"].iloc[0] if len(me) else code),
        "listings": lst.replace({float("nan"): None}).to_dict("records"), "other_listings": others, "industry": industry,
        "damodaran": dam, "regulated": optional_flag(folder(market, code) / "regulated.json") if market == "us" else None,
        "home": street.get("country") if g.get("foreign") else None, "business": street.get("business"), "employees": street.get("employees"),
        "price": px, "quote": quote, "valuation": valuation, "summary": sheet.summary(a, kind, market), "history": sheet.history(a, dps, kind, market, held),
        "latest": last, "progress": progress(market, g, st),
        "audit_opinion": op if isinstance(op := a.iloc[-1].get("opinion"), str) else None,  # NaN from a cache: none
        "checks": acct, "consensus": cons | ({"note": REIT_NOTE} if kind == "reit" else {}), "flows": g["flows"], "street": {k: street.get(k) for k in (
            "beta", "short_float", "short_ratio", "insiders", "institutions", "insider_buys_6m", "insider_sells_6m",
            "insider_net_shares_6m", "target_moves_6m", "ex_dividend")},
        "segments": g["segments"].replace({float("nan"): None}).to_dict("records") if g.get("segments") is not None else [],
        "peers": sheet.peers(snap, code, industry, mcap), "industry_history": sheet.industry_history(industry) if market == "cn" and industry and not kept else [],
        "screening": {} if kept else sheet.screening(market, code, snap, today, listed, kind),
        "filings_12m": {"count": len(titles), "management": [t for t in titles if re.search(MANAGEMENT, t["title"])][:10],
                        "auditor": [t for t in titles if re.search(AUDITOR, t["title"])][:5]},
        "crosscheck": {"single_source": g["single"], "years_from_second": g.get("from_second") or [],
                       "from_second_lines": g.get("from_second_lines") or {},
                       "profit_from_second": g.get("profit_from_second") or [],
                       "ttm_from_second": (g.get("latest") or {}).get("basis") == "TTM (Yahoo)",
                       "shares_per_unit": None if market != "us" or per == 1.0 else per} | check |
                      sheet.quote_check({"price": price, "mcap": mcap, "date": quote["date"]}, t | {"date": t_date}),
        "as_of": {p.name: date.fromtimestamp(p.stat().st_mtime).isoformat() for p in folder(market, code).iterdir()
                  if p.name != "facts.json"}}  # each input's date: a failed refresh keeps an older cache
    facts |= {"unavailable": unavailable(market, code, g, cons, kind), "data_notes": left_out(g), "revenue_gap": g["revenue_gap"]}
    facts = research.clean(facts)  # as it is read back: a year without revenue leaves an infinite margin, which is missing
    if not kept:
        save(folder(market, code) / "facts.json", facts)
    return facts


def pct(x) -> str:
    return "-" if x is None else f"{x:.1%}"


def show(f: dict) -> str:
    """A short console view of the fact sheet (the full sheet is the JSON)."""
    v, s, c, sc = f["valuation"], f["summary"], f["checks"], f["screening"]
    x = lambda d, k, fmt="{:.2f}": "-" if (d or {}).get(k) is None else fmt.format(d[k])
    lines = [f"{f['name']} {f['code']} ({f['market'].upper()}, {f['kind']}; {f['industry']}; Damodaran: {f['damodaran'].get('industry', '-')})",
             f"price {v['price']:.2f} {v['quote_currency']}  value {v['market_cap'] / 1e9:,.1f}bn  P/E {x(v, 'pe_ttm', '{:.1f}')}"
             f"  fwd P/E {x(v, 'pe_fwd', '{:.1f}')}  P/B {x(v, 'pb')}  P/S {x(v, 'ps')}  EV/EBIT {x(v, 'ev_ebit', '{:.1f}')}"
             f"  yield {pct(v['div_yield'])}  FCF yield {pct(v['fcf_yield'])}",
             f"{s['years']} years to {s['fy_latest']}: revenue CAGR 5y {pct(s.get('rev_cagr_5y'))}, profit {pct(s.get('ni_cagr_5y'))};"
             f" ROE 5y {pct(s['roe_avg_5y'])}; gross margin {pct(s['gross_margin_avg_5y'])}; net {pct(s['net_margin_avg_5y'])};"
             f" OCF/profit {x(s, 'ocf_to_profit_5y')}; net debt/EBITDA {x(s, 'net_debt_to_ebitda')}"]
    if c["beneish"]:
        lines.append(f"Beneish M {x(c['beneish'], 'm_score')}  Piotroski F {c['piotroski'].get('f_score')}"
                     f"/{c['piotroski'].get('signals_known')}  Altman Z'' {x(c['altman'], 'z2')} ({c['altman'].get('z2_zone', '-')})"
                     f"  accruals {pct(c['accruals']['accruals'])}")
    q = c["quality_screen"]
    lines.append(f"quality-screen: {q['result']} {q['failed'] or ''}; checklist {c['checklist']['stars']} stars;"
                 f" dividends raised {c['income']['raises']} / cut {c['income']['cuts']}")
    cs = f["consensus"]
    lines.append(f"consensus EPS {cs['eps']} ({cs['source']}, {cs['analysts']} analysts); target {cs['target_mean']}"
                 f" [{cs['target_low']}-{cs['target_high']}]")
    lines.append("screening: " + (f"{sc.get('rating', sc.get('fifth'))} (score rank {sc.get('score_rank')} of {sc.get('universe')};"
                                  f" value {sc.get('g_value')} quality {sc.get('g_quality')}"
                                  f" momentum {sc.get('g_momentum')})" if sc.get("in_universe") else sc["reason"]))
    cc = f["crosscheck"]
    lines.append("second source: " + ("single source; " if cc["single_source"] else "") + ", ".join(
        f"{k} {d['status']}" + (f" {d['gap']:.1%}" if d.get("gap") is not None and d["status"] != "agree" else "")
        for k, d in cc.items() if isinstance(d, dict)))
    for o in f["other_listings"]:
        lines.append(f"other listing {o['market'].upper()} {o['code']}: {o['price']} {o['currency']}, this one's premium {pct(o['premium'])}")
    return "\n".join(lines)
