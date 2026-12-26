"""Nasdaq (api.nasdaq.com): the US stock screener (every NASDAQ/NYSE/AMEX listing with market value,
sector and industry, one call) and analyst consensus EPS per stock (earnings-forecast, refreshed weekly).
Market value is company-wide on every share class and ADR, so shares = market value / price.
When it doesn't answer (not once from 2026-12-18 on), Yahoo stands in: its screener for the companies that came and
went (list_backup) and its changes since for the forecasts (forecasts). Both tables keep Nasdaq's day, so its own
figures come back by themselves the day it answers."""

import logging
import re
from datetime import date, datetime, timedelta

import numpy as np
import pandas as pd

from stockreport.config import CONFIG, DATA
from stockreport.fetch import Blocked, Http, merge, stale, upsert_each, write

log = logging.getLogger(__name__)
SCREENER = "https://api.nasdaq.com/api/screener/stocks"
FORECAST = "https://api.nasdaq.com/api/analyst/{symbol}/earnings-forecast"
LIST, CONSENSUS = DATA / "quotes" / "us_list.csv.gz", DATA / "fundamentals" / "us_consensus.csv.gz"
# Listings that are not ordinary shares: preferreds, notes, warrants, rights, units (MLP common units stay),
# fractional depositary shares of preferreds; SPACs by industry. ADRs and names that say ordinary or
# common shares are kept (e.g. ITUB's ADR of preferred shares, BNS "Pfd 3 Ordinary Shares").
NOT_ORDINARY = re.compile(r"Preferred|Pfd|\bNotes?\b|Debenture|Warrants?|\bRights?\b|ZONES|Tangible Equity|"
                          r"Corporate Units?|(?<!Common )\bUnits?\b|\d/\d+(?:st|nd|rd|th)\b|\d%", re.I)
ORDINARY = re.compile(r"American Depositary|Ordinary Shares?|Common (?:Stock|Shares?)", re.I)
NOT_COMPANY = ["Blank Checks"]
NAME_TAIL = re.compile(r"\s+(Class [A-C] )?(Common Stock|Common Shares?|Ordinary Shares?|Capital Stock|"
                       r"American Depositary|Sponsored ADR|ADS\b|New York Registry|NY Registry|Registry Shares|"
                       r"Subordinate Voting|Limited Voting|Common Units).*$", re.I)
DOWN = {"refused": 0}  # requests in a row that failed for want of Nasdaq, in this run
REFUSED = 5  # so many refusals in a row (429, 5xx) and Nasdaq is down: one company's page may fail by itself
AHEAD = "Nasdaq 未响应，"  # how a line on its backups begins (report.stale_line)


def check() -> None:
    """Fail at once for the rest of a run in which Nasdaq doesn't answer; the next run asks it again."""
    if DOWN["refused"] >= REFUSED:
        raise Blocked("Nasdaq doesn't answer: not asked again in this run")


class NasdaqHttp(Http):
    """Nasdaq's client: after one request without an answer in all its tries, or a 403, the run stops asking. Until
    2026-12-26 each of 1,100 companies' calls waited for a time-out of its own, which doubled the build's 34 minutes."""

    def request(self, method: str, url: str, **kw):
        check()
        try:
            resp = super().request(method, url, **kw)
        except RuntimeError as e:
            if "HTTP 403" in str(e) or "giving up" in str(e) and "HTTP " not in str(e):
                DOWN["refused"] = REFUSED
            elif "giving up" in str(e):
                DOWN["refused"] += 1
            raise
        DOWN["refused"] = 0
        return resp


def make_http(**kw) -> Http:
    return NasdaqHttp(**{"min_interval": 0.5, "headers": {"Accept": "application/json"}} | kw)


def money(text: str) -> float:
    try:
        return float(str(text).replace("$", "").replace(",", ""))
    except ValueError:
        return float("nan")


def parse_screener(payload: dict) -> pd.DataFrame:
    rows = payload["data"]["rows"]
    df = pd.DataFrame({
        "code": [r["symbol"].strip().replace("/", ".") for r in rows],
        "listing": [r["name"].strip() for r in rows],
        "name": [NAME_TAIL.sub("", r["name"].strip()).rstrip(" ,.") or r["name"].strip() for r in rows],
        "last": [money(r["lastsale"]) for r in rows],
        "mcap": [money(r["marketCap"]) for r in rows],
        "sector": [r["sector"] or "" for r in rows],
        "industry": [r["industry"] or "" for r in rows],
        "country": [r["country"] or "" for r in rows],
    })
    return df[df["mcap"] > 0]


def update_list() -> None:
    """Today's screener table (one call). Kept small: a few hundred KB."""
    df = parse_screener(make_http().get(SCREENER, params={"tableonly": "true", "download": "true"}).json())
    if len(df) < 4000:
        raise RuntimeError(f"only {len(df)} US listings with a market value")
    df["fetched"] = datetime.now().isoformat(timespec="minutes")
    write(df.assign(nasdaq=df["fetched"].str[:10]), LIST)
    log.info("us listing: %d stocks", len(df))


def load_list() -> pd.DataFrame:
    """The list: `fetched`, when a row's price is from; `nasdaq`, the day Nasdaq last gave the row (empty: a company
    that came while it didn't answer)."""
    df = pd.read_csv(LIST, dtype={"code": str}, keep_default_na=False, na_values={"mcap": [""], "last": [""]})
    return df if "nasdaq" in df else df.assign(nasdaq=df["fetched"].str[:10])


SPLIT = 1.4  # a share count this many times the saved one (or its inverse) at about the same market value is a split's
OTHER_LINE = re.compile(r"\.(?:P[A-Z]?|WS[A-Z]?|U|R|W)$")  # Yahoo's symbols of preferred shares, warrants, units, rights
plain = lambda name: re.sub(r"[^a-z0-9]", "", name.lower())


def stand_in(saved: pd.DataFrame, live: pd.DataFrame, floor: float, ciks: pd.Series, before: pd.Series, stamp: str) -> pd.DataFrame:
    """The saved list brought to today by Yahoo's figures (`live`: code, name, last, mcap, first): its screener's largest
    companies, down to a market value of `floor`, and its quotes of the saved ones the screener leaves out (Woodside). A
    saved company of that size in neither is gone; one that took a new symbol keeps its row. Known companies keep
    Nasdaq's share count, industry and country at today's price: Yahoo's count is over 10% off for some with several
    share classes. Only a split since takes Yahoo's, or its change since the last build (`before`: Yahoo's count then),
    as Yahoo's price can split a day before its count. New is a company that first traded after Nasdaq's last day, whose
    issuer (`ciks`) isn't here already: Nasdaq's own list leaves out old ones Yahoo has (gold trusts, funds, BF.B)."""
    live = live[live["last"] > 0].drop_duplicates("code").set_index("code")
    out = (saved["mcap"] > floor) & ~saved["code"].isin(live.index)
    fresh = live[~live.index.isin(saved["code"]) & ~live.index.str.contains(OTHER_LINE)]
    names = {plain(n): c for c, n in fresh["name"].items()}
    symbol = saved["name"].map(plain).map(names).where(out)
    df = saved.assign(code=symbol.fillna(saved["code"]))[~out | symbol.notna()].drop_duplicates("code")
    today = live.reindex(df["code"]).set_index(df.index)
    count, theirs, seen = df["mcap"] / df["last"], today["mcap"] / today["last"], today["last"].notna()
    ratio, same = theirs / count, (today["mcap"] / df["mcap"]).between(1 / 1.25, 1.25)
    apart = lambda x: (x >= SPLIT) | (x <= 1 / SPLIT)
    jump = theirs / df["code"].map(before)
    count = theirs.where(same & apart(ratio), (count * jump).where(apart(jump), count))
    df["mcap"] = (count * today["last"]).where(seen, df["mcap"])
    df["last"], df["fetched"] = today["last"].where(seen, df["last"]), df["fetched"].mask(seen, stamp)
    new = fresh[~fresh.index.isin(df["code"]) & (fresh["mcap"] > 0) & (fresh["first"] >= saved["nasdaq"].max())]
    new = new[~new.index.to_series().map(ciks).isin(set(df["code"].map(ciks).dropna()))].reset_index()
    log.info("us listing without Nasdaq: gone %s; new symbols %s; new %s", " ".join(saved["code"][out & symbol.isna()]) or "-",
             " ".join(symbol.dropna()) or "-", " ".join(new["code"]) or "-")
    blank = dict.fromkeys(("sector", "industry", "country", "nasdaq"), "")
    return pd.concat([df, new.assign(listing=new["name"], fetched=stamp, **blank)])[saved.columns]


def list_backup() -> str:
    """Nasdaq's list while it doesn't answer (stand_in); the report's line."""
    from stockreport.fetch import sec, yahoo
    saved, screen = load_list(), yahoo.screener()
    floor = screen["mcap"].min()
    rest = yahoo.quotes(list(saved["code"][(saved["mcap"] > floor) & ~saved["code"].isin(screen["code"])]))
    rest = rest.assign(name=rest["name"].fillna(""), mcap=rest["shares_all"] * rest["last"])
    before = pd.read_csv(yahoo.SHARES, dtype={"code": str}).drop_duplicates("code").set_index("code")["shares_all"] if yahoo.SHARES.exists() else pd.Series(dtype=float)
    df = stand_in(saved, pd.concat([screen, rest]), floor, sec.load_ciks(), before, datetime.now().isoformat(timespec="minutes"))
    write(df, LIST)
    return f"{AHEAD}公司名单由 Yahoo 补上新上市和退市的公司（股本和行业沿用 {df['nasdaq'].max()} 的数据）"


def named(df: pd.DataFrame) -> pd.DataFrame:
    """The company's name from Yahoo's quote (longName, fetched daily with the share counts: yahoo.SHARES), else the
    screener's. About 20 of the 800 screener names carry share-class, registry or domicile words ("Bank Nova Scotia
    Halifax Pfd 3", "Kimco Realty Corporation (HC)", "Mizuho Financial Group Inc. Sponosred ADR (Japan)") that a card
    shows and the review's prompt reads as facts: DeepSeek called BNS's common share a preferred one."""
    from stockreport.fetch import yahoo
    if not yahoo.SHARES.exists() or "name" not in pd.read_csv(yahoo.SHARES, nrows=0).columns:
        return df
    quote = pd.read_csv(yahoo.SHARES, dtype={"code": str}).drop_duplicates("code", keep="last").set_index("code")
    return df.assign(name=quote["name"].reindex(df.index).fillna(df["name"]))


def ordinary(df: pd.DataFrame) -> pd.Series:
    return ((~df["listing"].str.contains(NOT_ORDINARY) | df["listing"].str.contains(ORDINARY))
            & ~df["industry"].isin(NOT_COMPANY))


def candidates() -> list[str]:
    """Ordinary shares, largest first: the stocks whose prices and fundamentals are kept up to date."""
    df = load_list()
    return list(df[ordinary(df)].sort_values("mcap", ascending=False)["code"].head(CONFIG["universe"]["us_candidates"]))


def parse_forecast(code: str, payload: dict) -> dict | None:
    """Consensus EPS for the first three fiscal years not yet reported (like the CN table)."""
    rows = ((payload.get("data") or {}).get("yearlyForecast") or {}).get("rows") or []
    est = sorted((datetime.strptime(r["fiscalEnd"], "%b %Y"), r["consensusEPSForecast"], r["noOfEstimates"])
                 for r in rows if r.get("consensusEPSForecast") is not None)
    if len(est) < 3:
        return None
    return {"code": code, "analysts": est[1][2] or 0, "e1_year": est[0][0].strftime("%Y-%m"),
            "eps_e1": est[0][1], "eps_e2": est[1][1], "eps_e3": est[2][1]}


def forecast(client: Http, code: str) -> dict:
    payload = client.get(FORECAST.format(symbol=code.replace(".", "-")), params={"assetclass": "stocks"}).json()
    return parse_forecast(code, payload) or {"code": code, "analysts": 0}


def update_consensus(today: date, codes: list[str]) -> None:
    """Weekly per stock (4 at a time: each call takes 2-4 s); a stock without three years of
    estimates is stored with analysts = 0, a failed one is retried next run."""
    check()
    upsert_each(CONSENSUS, make_http, forecast, stale(CONSENSUS, codes, today, spread=True), today, 4, "us consensus")
    check()  # it stopped answering on the way: the backup's line


EPS = ["eps_e1", "eps_e2", "eps_e3"]


def then(row: dict, key: str, day: date) -> float:
    """Yahoo's forecast (`key`: eps_e1 or eps_e2) as it was on `day`, between the days its answer tells (yahoo.AGO)."""
    from stockreport.fetch import yahoo
    ages = [0] + list(yahoo.AGO)
    points = [(a, v) for a, v in zip(ages, [row.get(key)] + [row.get(f"{key}_{a}") for a in yahoo.AGO]) if pd.notna(v)]
    age = (date.fromisoformat(row["fetched"]) - day).days
    return float(np.interp(age, *zip(*points))) if points and points[0][0] == 0 else float("nan")


def moved(eps: list[float], first: str, day: date, row: dict) -> tuple[list[float], str, bool]:
    """Nasdaq's forecasts of `day` for consecutive fiscal years (the first ends in the month `first`), moved by the
    change in Yahoo's of the same year since; a year Yahoo doesn't forecast by its nearest one's. Yahoo's own figures
    can't replace them: for a fifth of the large companies they are over 10% off, as they often leave out costs such as
    pay in shares. In proportion, or by the difference where a figure isn't positive or the change is above twofold (a
    base near zero). Years Yahoo has moved on from (reported since) go; without a common year there is no forecast.
    Returns them, the first year's month, and whether Yahoo told a change since."""
    if pd.isna(row.get("e1_year")) or pd.isna(row.get("eps_e2")) or row["fetched"] <= day.isoformat():
        return eps, first, False
    month = lambda m: int(m[:4]) * 12 + int(m[5:7])
    ahead = round((month(row["e1_year"]) - month(first)) / 12)  # how many of Nasdaq's years are over
    if not -1 <= ahead < len(eps):
        return [float("nan")] * len(eps), first, False
    out, changes = [], [(row.get(k), then(row, k, day)) for k in EPS[:2]]
    for i, value in enumerate(eps):
        now, before = changes[min(max(i - ahead, 0), 1)]
        if pd.isna(before):
            out.append(value)
        elif min(value, now, before) > 0 and 0.5 <= now / before <= 2:
            out.append(value * now / before)
        else:
            out.append(value + now - before if row.get("currency") == "USD" else value)
    drop = max(ahead, 0)
    return out[drop:] + [float("nan")] * drop, f"{int(first[:4]) + drop}{first[4:]}", any(pd.notna(b) for _, b in changes)


def forecasts(today: date) -> pd.DataFrame:
    """The consensus by code: Nasdaq's figures of the last week, and the older ones (it didn't answer) as `moved` by
    Yahoo's. `since`: Nasdaq's day of a figure older than a week, else empty; `adjusted`: Yahoo told a change since."""
    from stockreport.fetch import yahoo
    if not CONSENSUS.exists():
        return pd.DataFrame(columns=["analysts", "e1_year", *EPS, "fetched", "since", "adjusted"])
    df = pd.read_csv(CONSENSUS, dtype={"code": str}).drop_duplicates("code", keep="last").set_index("code")
    df["anchor"] = df["anchor"].fillna("") if "anchor" in df else ""  # Yahoo's day the figures were last moved to (forecast_backup)
    due = (today - timedelta(days=CONFIG["fetch"]["fundamentals_refresh_days"])).isoformat()
    df["since"], df["adjusted"] = df["fetched"].where(df["fetched"] <= due, ""), df["anchor"] != ""
    trend = pd.read_csv(yahoo.US_TREND, dtype={"code": str}).drop_duplicates("code", keep="last").set_index("code") if yahoo.US_TREND.exists() \
        else pd.DataFrame()
    for code in df.index[(df["since"] != "") & (df["analysts"] > 0) & df.index.isin(trend.index)]:
        day = date.fromisoformat(df.at[code, "anchor"] or df.at[code, "fetched"])
        eps, first, told = moved([df.at[code, k] for k in EPS], df.at[code, "e1_year"], day, trend.loc[code].to_dict())
        df.loc[code, [*EPS, "e1_year", "adjusted"]] = [*eps, first, told or df.at[code, "adjusted"]]
    df.loc[df["eps_e1"].isna(), "analysts"] = 0
    return df


def forecast_backup(today: date, codes: list[str]) -> str:
    """The forecasts while Nasdaq doesn't answer: the report's line. Yahoo tells its forecasts of the last 90 days only: a
    figure 60 days from its last anchor is saved as moved, with Yahoo's day as the new one. `fetched` stays Nasdaq's day,
    so the row is asked for again on the first day Nasdaq answers."""
    from stockreport.fetch import yahoo
    df = forecasts(today)
    aged = df[df["adjusted"] & (df["anchor"].where(df["anchor"] != "", df["fetched"]) <= (today - timedelta(days=60)).isoformat())]
    if len(aged):
        told = pd.read_csv(yahoo.US_TREND, dtype={"code": str}).drop_duplicates("code", keep="last").set_index("code")["fetched"]
        aged = aged.assign(anchor=told.reindex(aged.index).fillna(aged["anchor"])).drop(columns=["since", "adjusted"])
        merge(CONSENSUS, aged.reset_index(), ["code"])
    df = df.reindex(codes)
    df = df[df["analysts"] > 0]
    n = int(df["adjusted"].sum())
    return f"{AHEAD}评分所用的盈利预测是它 {df['fetched'].min()} 至 {df['fetched'].max()} 的数据" + (
        f"（{n} 家超过一周，已按 Yahoo 此后的变化调整）" if n else "") + "，估值所用的来自 Yahoo"
