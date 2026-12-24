"""The fact sheet's comparisons: the stock's own multiples over time, peers from the day's snapshot, the industry's
valuation history (CN), the screening's view of the stock, and the two-source cross-check (within 1% agree, 1-5% differ,
above 5% a large gap, left out of the calculations; config [crosscheck] agree / large)."""

import math
from datetime import date, timedelta

import numpy as np
import pandas as pd

from stockreport import reasons
from stockreport.config import CONFIG, DATA
from stockreport.fetch import yahoo
from stockreport.research import accounts
from stockreport.research.checks import val
from stockreport.valuation import company

CHECK = ["revenue", "ni", "equity", "ocf", "assets"]
RATING = {"buy": "买入", "hold": "持有", "sell": "卖出"}
def usual(series: pd.Series, now: float | None) -> float | None:
    """The middle of a multiple's month ends over the last five years: None with under a year of them, or without the
    multiple today."""
    recent = series.tail(60).dropna()
    recent = recent[recent > 0]
    return float(recent.median()) if now is not None and now > 0 and len(recent) >= 12 else None


def split_basis(a: pd.DataFrame, splits: pd.DataFrame) -> pd.Series:
    """Each fiscal year's share count on today's split basis. Filings restate the years they repeat after a split and
    leave older ones (Apple's 4:1 of 2020: FY2019 17.8bn, FY2018 4.75bn), so a fall back in time by close to a later
    split's ratio (within 20%) marks the years before it as not yet adjusted. A split since the last of these filings is in none."""
    s, ratios = a["shares"].astype(float).copy(), list(splits["ratio"]) if splits is not None and len(splits) else []
    for i in range(len(s) - 1, 0, -1):
        jump = s.iloc[i] / s.iloc[i - 1] if s.iloc[i - 1] else math.nan
        r = next((r for r in ratios if r >= 1.5 and abs(jump / r - 1) < 0.2), None)
        if r:
            s.iloc[:i] *= r
    return s * split_since(splits, a["notice"].iloc[-1] if "notice" in a else None)


def split_since(splits: pd.DataFrame | None, day: str | None) -> float:
    """The shares one share of `day` has become."""
    known = splits is not None and len(splits) and isinstance(day, str)
    return math.prod(company.issued(r) for d, r in zip(splits["date"], splits["ratio"]) if d > day) if known else 1.0


def cn_shares(a: pd.DataFrame, latest: pd.Series, today_shares: float, bonuses: list) -> pd.Series:
    """CN fiscal years' share counts on today's basis: Eastmoney's TOTAL_SHARE repeats today's count on every year
    (Hengrui: 6.64bn back to 2015), so each year's 股本 (share capital, par 1 for most) x the bonus shares (送转) that
    went ex after its end, scaled to today's count by the latest report's 股本 (shares issued since the last fiscal
    year, as China Shenhua's in 2026, stay out of the years before)."""
    cap = a["share_capital"].astype(float)
    later = lambda end: math.prod(1 + b for d, b in bonuses if d > end)
    if cap.isna().all() or not latest.get("share_capital"):
        return a["shares"].astype(float)
    scale = today_shares / (latest["share_capital"] * later(latest["period"]))
    return (cap * a["period"].map(later) * scale).fillna(a["shares"].astype(float))


def twelve(a: pd.DataFrame, st: pd.DataFrame | None, last: dict) -> pd.DataFrame:
    """What was known of the profit, sales and equity at each month: the trailing twelve months to every period reported (`st`: a US
    company's own quarters.csv.gz, us.quarters; Hong Kong's half-years) and `last`'s, the fact sheet's own; the fiscal years (`a`) where there is
    nothing else. Share counts are the fiscal year's a period falls in (`a`: today's basis), the last year's after it and today's for `last`:
    the shares a merger brought weren't there before it."""
    keys = ["period", "notice", "ni", "revenue", "equity"]
    near = lambda x, others: any(abs((pd.Timestamp(x) - pd.Timestamp(o)).days) <= 10 for o in others)
    rows = [{k: last.get(k) for k in keys} | {"months": 0}] if last.get("period") else []
    if st is not None and len(st):
        for i, r in enumerate(st.to_dict("records")):
            if "months" in r and r["months"] != 12 and pd.notna(r["ni"]) and pd.notna(r["revenue"]):  # year to date: made twelve months
                r |= {k: accounts.ttm(st.iloc[:i + 1], k) for k in ("ni", "revenue")}
            elif "months" in r:
                continue
            if r["period"] > a["period"].iloc[0] and not near(r["period"], [x["period"] for x in rows]):
                rows.append({k: r.get(k) for k in keys} | {"months": 0})
    years = a[[not near(p, [x["period"] for x in rows]) for p in a["period"]]]
    out = pd.concat([years.reindex(columns=keys).assign(months=12), pd.DataFrame(rows, columns=[*keys, "months"])], ignore_index=True).sort_values("period")
    counts = [(p, n) for p, n in zip(a["period"], a["shares"]) if pd.notna(n)]
    day = lambda p, n: (pd.Timestamp(p) + timedelta(days=n)).strftime("%Y-%m-%d")
    out["shares"] = [last.get("shares") if p == last.get("period") else next((n for e, n in counts if p <= day(e, 10)), counts[-1][1] if counts else None)
                     for p in out["period"]]
    out["notice"] = [n if isinstance(n, str) and n else day(p, 90 if m == 12 or near(p, a["period"]) else 60) for p, n, m in zip(out["period"], out["notice"], out["months"])]
    return out.dropna(subset=["ni", "revenue"], how="all").reset_index(drop=True)


def own_multiples(monthly: pd.DataFrame, a: pd.DataFrame, quote: str, report: str, splits: pd.DataFrame) -> pd.DataFrame:
    """Month-end P/E and P/B from the split-adjusted closes x the share count on today's split basis over the profit and
    equity known then (`a`: twelve), each period public from its filing date, in the
    reporting currency at each month's rate (yahoo.cny_per; today's rate where that history has no such currency)."""
    if monthly.empty:  # listed this month: no month-end close yet
        return pd.DataFrame(columns=["month", "pe", "pb"])
    later = lambda month: math.prod(r for d, r in zip(splits["date"], splits["ratio"]) if d[:7] > month) if len(splits) else 1
    m = monthly.assign(day=pd.to_datetime(monthly["month"]) + pd.offsets.MonthEnd(0),
                       close=monthly["close"] / monthly["month"].map(later)).sort_values("day")
    y = a.assign(avail=pd.to_datetime(a["notice"])).dropna(subset=["shares"]).sort_values(["avail", "period"])
    y = y[y["period"] >= y["period"].cummax()]  # an old year filed again late says nothing new
    df = pd.merge_asof(m, y[["avail", "shares", "ni", "equity"]], left_on="day", right_on="avail").dropna(subset=["shares"])
    rate = 1.0
    if quote != report:
        days = df["day"].dt.strftime("%Y-%m-%d")
        rate = (yahoo.cny_per(pd.Series(quote, index=df.index), days) / yahoo.cny_per(pd.Series(report, index=df.index), days))
        fx = yahoo.load_fx()
        rate = rate.fillna(fx.get(report, np.nan) / fx.get(quote, np.nan))
    cap = df["close"] * df["shares"] * rate
    return pd.DataFrame({"month": df["month"], "pe": cap / df["ni"].where(df["ni"] > 0), "pb": cap / df["equity"].where(df["equity"] != 0)})


def snapshot(market: str, today: date) -> pd.DataFrame:
    days = sorted(p.name for p in (DATA / "snapshots").glob("????-??-??") if p.name <= today.isoformat()
                  and (p / f"{market}.csv.gz").exists())
    if not days:
        return pd.DataFrame()
    return pd.read_csv(DATA / "snapshots" / days[-1] / f"{market}.csv.gz", dtype={"code": str}).copy().assign(snap_date=days[-1])


def peers(snap: pd.DataFrame, code: str, industry: str | None, mcap: float | None) -> dict:
    """The same industry in the day's snapshot (its sector when fewer than 3 share it), nearest in market value, with the
    group's medians: industry-research's peers table."""
    if snap.empty or not industry:
        return {}
    group = snap[snap["industry"] == industry]
    by = "industry"
    if len(group[group["code"] != code]) < 3 and "sector" in snap and len(snap.loc[snap["code"] == code, "sector"]):
        group, by = snap[snap["sector"] == snap.loc[snap["code"] == code, "sector"].iloc[0]], "sector"
    cols = ["code", "name", "mcap", "pe", "pb", "ps", "roe", "rev_growth", "np_growth", "gross_margin", "div_yield", "score_rank"]
    g = group.reindex(columns=cols)
    others = g[g["code"] != code]
    if mcap and others["mcap"].notna().any():
        others = others.assign(d=(np.log(others["mcap"]) - math.log(mcap)).abs()).sort_values("d").drop(columns="d")
    med = g[["pe", "pb", "ps", "roe", "rev_growth", "gross_margin", "div_yield"]].where(lambda x: x > 0).median()
    own = g.loc[g["code"] == code, ["roe", "rev_growth"]].replace({np.nan: None}).to_dict("records")  # its row on the peers' own terms
    rows = others.head(CONFIG["research"]["peers"])
    return {"own": own[0] if own else None, "by": by, "group": industry if by == "industry" else group["sector"].iloc[0], "count": len(g),
            "median": med.replace({np.nan: None}).to_dict(), "peers": rows.replace({np.nan: None}).to_dict("records")}


def industry_history(industry: str) -> list[dict]:
    """CN: the industry's median PE-TTM (profitable members) and PB-MRQ at each half-year end since 2018-12, for today's
    members of its 申万 industry (Eastmoney's BOARD_NAME; today's listings only)."""
    quotes = pd.read_csv(DATA / "quotes" / "cn.csv.gz", dtype={"code": str})
    members = set(quotes.loc[quotes["industry"] == industry, "code"])
    v = pd.read_csv(DATA / "history" / "cn_valuation.csv.gz", dtype={"code": str, "period": str})
    v = v[v["code"].isin(members)]
    g = v.groupby("period")
    out = pd.DataFrame({"pe_median": g["pe_ttm"].apply(lambda s: s[s > 0].median())}).reset_index()
    return out.replace({np.nan: None}).to_dict("records")


def screening(market: str, code: str, snap: pd.DataFrame, today: date, listed: str | None, kind: str) -> dict:
    """The daily screening's view: its list when on one of the market's newest, its place in the market's score
    with the four family grades; else outside its universe, with the reason code can tell."""
    picks = pd.read_csv(DATA / "picks.csv", dtype=str)
    picks = picks[(picks["market"] == market) & picks["bucket"].isin(RATING)]
    newest = picks[picks["date"] == picks["date"].max()]
    hit = newest[newest["ticker"] == code]
    row = snap[snap["code"] == code] if len(snap) else snap
    view = {}
    if len(row):
        r = row.iloc[0]
        view |= {"in_universe": True, "score_rank": int(r["score_rank"]), "universe": len(snap),
                 "why": reasons.strong(r, market), "weak": reasons.weak(r, market)}
        view |= {k: r.get(k) for k in ("g_value", "g_quality", "g_momentum")}
    else:
        reason = f"not among the market's {CONFIG['universe']['top_n']} largest liquid ordinary shares"
        if market == "hk" and kind == "reit":
            reason = "HK REITs are trust units, not ordinary shares: outside the screening's universe"
        elif market == "cn" and code.startswith(("4", "8", "92")):
            reason = "北交所 listings are outside the screening's universe"
        view |= {"in_universe": False, "reason": reason}
    if len(hit):
        view["rating"] = RATING[hit.iloc[0]["bucket"]]
    return {k: (None if isinstance(v, float) and math.isnan(v) else v) for k, v in view.items()}


def compare(ours, other, agree: float, large: float) -> dict:
    if ours is None or other is None or pd.isna(ours) or pd.isna(other):
        return {"ours": ours, "other": other, "status": "single source"}
    g = abs(other - ours) / abs(ours) if ours else math.inf
    g = g if np.sign(ours) == np.sign(other) else math.inf
    return {"ours": ours, "other": other, "gap": g, "status": "agree" if g <= agree else "differ" if g <= large else "large gap"}


def crosscheck(a: pd.DataFrame, second: pd.DataFrame | None, financial: bool) -> tuple[dict, pd.DataFrame]:
    """The latest fiscal year both sources report (period ends within 10 days), figure by figure. financial-data: a
    figure more than 5% off isn't used, so that year's figure is left out of the calculations (a gap in equity or assets
    leaves out the year's whole balance sheet: Eastmoney keeps later reports' restated comparatives, China Shenhua's
    2025 assets CNY 904bn against the annual report's 628bn). Revenue is the exception where the two lines aren't one:
    a bank's or insurer's, which each source defines its own way (crosscheck.py's known structural gap), and any
    company's while Yahoo sends its operating revenue in place of the total (yahoo.STANDIN; `revenue_line`): 理想汽车's
    leaves out its services and read 5.3% below, which took its own 2025 revenue out and quadrupled its value. A gap
    between two lines says nothing against the company's own figure: it is kept and labelled."""
    cfg, out, a = CONFIG["crosscheck"], {}, a.copy()
    if second is None or not len(second):
        return out, a
    s = second.assign(day=pd.to_datetime(second["period"]))
    for i in range(len(a) - 1, -1, -1):
        row = a.iloc[i]
        near = s[(s["day"] - pd.Timestamp(row["period"])).abs() <= pd.Timedelta(days=10)]
        if len(near):
            o = near.iloc[-1]
            out = {"fiscal_year": row["period"], "source2": "Yahoo"} | {
                k: compare(val(row, k), val(o, k), cfg["agree"], cfg["large"]) for k in CHECK}
            if (financial or pd.notna(o.get("revenue_line"))) and out["revenue"]["status"] == "large gap":
                out["revenue"]["status"] = "definition"
            gaps = [k for k in CHECK if out[k]["status"] == "large gap"]
            out["left_out"] = (accounts.BALANCE if {"equity", "assets"} & set(gaps) else []) + [k for k in gaps if k not in accounts.BALANCE]
            a.loc[a.index[i], out["left_out"]] = np.nan
            break
    return out, a


def quote_check(quote: dict, tencent: dict) -> dict:
    """Today's price and market value against Tencent's quote, when that quote is of the price's own trading date (a
    price of another day isn't a second source of it)."""
    cfg, day = CONFIG["crosscheck"], (tencent or {}).get("date")
    if day and quote.get("date") and day != quote["date"]:
        return {"price": {"ours": quote.get("price"), "other": tencent.get("price"), "status": "different dates",
                          "dates": [quote["date"], day]}}
    return {k: compare(quote.get(q), tencent.get(q), cfg["agree"], cfg["large"])
            for k, q in (("price", "price"), ("market_cap", "mcap"))}


def price_choice(found: list[dict], market_day: str | None, splits: list[tuple[str, float]], bars_day: str) -> dict:
    """Today's price: each source's price with its own trading date (CN's valuation table, Yahoo's last daily bar,
    Tencent's quote), the latest date's, the first listed on a tie. A quote with no trade (no volume at the previous
    close: a-stock-data's test) doesn't date a price. Two sources of that date a large gap apart (compare), or a price
    older than the market's last trading day (its index's quote) for a stock that isn't suspended: no price to rate on
    (rule 5), `problem` says why. A suspension (停牌: a quote with no trade, the last trade older than the market's day)
    keeps its last traded price and date. `split`: the splits and bonus shares (送转) after the bars' last day, up to
    the price's, which put the bars' price levels on the price's basis (a split isn't a fall)."""
    cfg = CONFIG["crosscheck"]
    rows = [x for x in found if x.get("price") and x.get("date")]
    if not rows:
        raise RuntimeError("no price from any source")
    pool = [x for x in rows if x.get("traded", True)] or rows
    day = max(x["date"] for x in pool)
    best = next(x for x in pool if x["date"] == day)
    gaps = [compare(best["price"], x["price"], cfg["agree"], cfg["large"]) | {"source": x["source"]}
            for x in pool if x is not best and x["date"] == day]
    split = math.prod(r for d, r in splits if bars_day < d <= day and r and r > 0)
    out = {"price": best["price"], "date": day, "source": best["source"], "market_day": market_day, "suspended": False,
           "problem": None, "gaps": gaps, "split": split, "sources": [{k: x.get(k) for k in ("source", "price", "date")}
                                                                      for x in rows]}
    if market_day and day < market_day:
        if any(not x.get("traded", True) for x in rows):
            out["suspended"] = True
        else:
            out["problem"] = f"最新价格是 {day} 的，早于市场最近的交易日 {market_day}，而股票没有停牌：价格过期，不给目标价和评级"
    far = [g for g in gaps if g["status"] == "large gap"]
    if far:
        out["problem"] = (f"{day} 的价格两个来源相差 {far[0]['gap']:.1%}（{best['source']} {best['price']:g}，{far[0]['source']} "
                          f"{far[0]['other']:g}）：价格不可靠，不给目标价和评级")
    return out
