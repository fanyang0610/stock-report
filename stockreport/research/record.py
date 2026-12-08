"""Research stage 12, part 3, and stage 46: the research record (PLAN.md "Track record"). Every report's rating, price and
target go to data/research/log.csv when it is built: one row per listing a day (the day's last build; an A+H report logs
both lines), with whether the alarm or a late filing acted, and the consensus year's EPS and revenue.
`track` settles each row once per horizon, as observed, never recomputed:
- at 3, 6 and 12 months: the return with dividends from the report day's close to the last close on or before the
  horizon's date, and the index fund's with dividends over the same closes (track.FUND). Each rating's return beside the
  fund's, and whether the target was closer than an unchanged price: the stock's return against the target's own (the
  logged expected return, scaled by the months' share of 12) and against 0, the simple benchmark (the shown errors are the
  returns' own: the fund's return, the same on both sides, doesn't change which is closer);
- at 12 months, whether the target was reached at that close and at any close before it (the price's move from the
  report day's close against the target's over the logged price, so a split in the year changes nothing);
- once the consensus year's report is filed (Yahoo's annual statements, a fiscal year named by the year it ends in): the
  year's consensus revenue and EPS against the reported ones, where they are in one currency. The consensus' EPS is its
  own basis (often adjusted) and the reported one Yahoo's diluted EPS: a gap is the basis's as well as the forecast's.
The words can't be backtested (DeepSeek would know what happened next), so this forward record is the research's
evidence; sell-side targets are met at the 12-month mark about 4 times in 10 (Bradshaw, Brown and Huang 2013). Nothing is
proven until enough have matured: the back page and `track` say how many have."""

import calendar
import logging
from datetime import date, timedelta

import pandas as pd

from stockreport.fetch import yahoo
from stockreport.research import ROOT, number, sources

log = logging.getLogger(__name__)
LOG = ROOT / "log.csv"
KEPT = ["date", "market", "code", "name", "rating", "price", "currency", "target", "expected_return", "market_return", "type",
        "fair_value", "fair_relative"]  # since stage 49: the target is the base case; the intrinsic value and its market's
NOTES = ["alarm", "late", "provisional", "cons_year", "cons_end", "cons_eps", "cons_eps_cur", "cons_revenue", "cons_revenue_cur"]  # 1 / 0 for the first three
HORIZONS = {3: ("end_3", "stock_3", "fund_3"), 6: ("end_6", "stock_6", "fund_6"), 12: ("end", "stock_return", "fund_return")}
SETTLED = ["end", "stock_return", "fund_return", "hit_end", "hit_any", "end_3", "stock_3", "fund_3", "end_6", "stock_6", "fund_6",
           "actual_eps", "actual_revenue", "eps_error", "revenue_error"]
COLUMNS = KEPT + NOTES + SETTLED
FUND = {"cn": ("510300", "510300.SS"), "us": ("SPY", "SPY"), "hk": ("02800", "2800.HK")}  # track.FUND's Yahoo symbols
RATED = ["买入", "持有", "卖出"]


def load() -> pd.DataFrame:
    if not LOG.exists():
        return pd.DataFrame(columns=COLUMNS)
    df = pd.read_csv(LOG, dtype={"date": str, "code": str, "end": str, "end_3": str, "end_6": str}).reindex(columns=COLUMNS)
    return df.astype({k: object for k in SETTLED})


def save(df: pd.DataFrame) -> None:
    LOG.parent.mkdir(parents=True, exist_ok=True)
    tmp = LOG.with_suffix(".tmp")
    df.to_csv(tmp, index=False, float_format="%.6g")
    tmp.replace(LOG)


def add(v: dict, today: date) -> None:
    """Log one listing's valuation (valuation.json's fields) as of today, replacing an earlier build of the same day."""
    y = v.get("forecast_year") or {}
    row = {k: v.get(k) for k in KEPT[1:]} | {"date": today.isoformat()} | {
        "alarm": int(bool(v.get("alarm"))), "late": int(bool(v.get("late"))), "provisional": int(bool(v.get("provisional"))),
        "cons_year": y.get("year"), "cons_end": y.get("end"), "cons_eps": y.get("eps"), "cons_eps_cur": y.get("eps_currency"),
        "cons_revenue": y.get("revenue"), "cons_revenue_cur": y.get("revenue_currency")}
    df = load()
    df = df[~((df["date"] == row["date"]) & (df["market"] == row["market"]) & (df["code"] == row["code"]))]
    new = pd.DataFrame([row]).reindex(columns=COLUMNS)
    save(pd.concat([df, new], ignore_index=True) if len(df) else new)


def recent(market: str, today: date, days: int) -> dict[str, dict]:
    """Each code's newest report in the last `days` days (the daily card's research line)."""
    df = load()
    df = df[(df["market"] == market) & (df["date"] >= (today - timedelta(days=days)).isoformat())]
    return {r["code"]: r for r in df.sort_values("date").to_dict("records")}


def months_on(d: date, n: int) -> date:
    """The same day n months later (the month's last day where it has none: 29 February's anniversary is 28 February)."""
    year, month = divmod(d.month - 1 + n, 12)
    year, month = d.year + year, month + 1
    return date(year, month, min(d.day, calendar.monthrange(year, month)[1]))


def held(daily: pd.DataFrame, start: str, end: str) -> pd.DataFrame | None:
    """The closes after the report's day through the horizon, once a later close shows the stock still trades."""
    window = daily[(daily["date"] > start) & (daily["date"] <= end)]
    return window if len(window) and (daily["date"] > end).any() else None


def due(r: dict, today: date) -> list[int]:
    """The horizons (months) whose date has passed and that aren't settled yet."""
    start = date.fromisoformat(r["date"])
    return [h for h, (end, *_) in HORIZONS.items() if not isinstance(r[end], str) and months_on(start, h) < today]


def settle_one(r: dict, http, today: date) -> dict | None:
    """One row's results at each horizon that is due, or None while none is or the prices are missing (a delisted name
    stays open)."""
    hs = due(r, today)
    if not hs:
        return None
    since = date.fromisoformat(r["date"]) - timedelta(days=7)
    stock = yahoo.chart(http, (r["code"], sources.symbol(r["market"], r["code"]), since))
    fund = yahoo.chart(http, (*FUND[r["market"]], since))
    base = stock[0].loc[stock[0]["date"] <= r["date"], "close"] if stock else None
    if not stock or not fund or not len(base):
        return None
    grow = lambda w: float((w["close"] / w["prev_close"]).prod() - 1)  # prev_close is dividend-adjusted (yahoo.py)
    out = {}
    for h in hs:
        end = months_on(date.fromisoformat(r["date"]), h).isoformat()
        s, f = held(stock[0], r["date"], end), held(fund[0], r["date"], end)
        if s is None or f is None:
            continue
        e, a, b = HORIZONS[h]
        out |= {e: s["date"].iloc[-1], a: grow(s), b: grow(f)}
        if h == 12 and number(r["target"]):  # Yahoo's closes are split-adjusted, the logged price and target as they were
            move, aim = s["close"] / base.iloc[-1], r["target"] / r["price"]
            reached = move >= aim if aim >= 1 else move <= aim
            out |= {"hit_end": bool(reached.iloc[-1]), "hit_any": bool(reached.any())}
    return out or None


def forecast_filed(r: dict) -> date:
    """The earliest day the consensus year's report can be filed: 30 days after its fiscal year ends (a row logged before
    the year's end was kept: 31 January of the year)."""
    return date.fromisoformat(r["cons_end"]) + timedelta(days=30) if isinstance(r["cons_end"], str) else date(int(r["cons_year"]), 1, 31)


def settle_forecast(r: dict, today: date) -> dict | None:
    """The consensus year's reported revenue and EPS against the consensus (as logged), once Yahoo's annual statements
    have the year (a fiscal year named by the year it ends in) and the figures are in the currency the consensus was in."""
    year = r["cons_year"]
    if not number(year) or number(r["eps_error"]) or number(r["revenue_error"]) or today <= forecast_filed(r):
        return None
    annual = sources.annual(r["market"], r["code"])
    got = annual[annual["period"].str[:4] == str(int(year))] if len(annual) else annual
    if not len(got):
        return None
    x, out = got.iloc[-1], {}
    for key, actual, logged, cur in (("eps", "actual_eps", "cons_eps", "cons_eps_cur"),
                                     ("revenue", "actual_revenue", "cons_revenue", "cons_revenue_cur")):
        if number(x.get(key)) and number(r[logged]) and r[logged] > 0 and x.get("currency") == r[cur]:
            out |= {actual: float(x[key]), f"{key}_error": float(x[key]) / r[logged] - 1}
    return out or None


def settle(today: date) -> pd.DataFrame:
    """Settle every horizon that is due (each written once) and every forecast year that is filed; returns the log."""
    df = load()
    rows = [i for i in df.index if due(df.loc[i].to_dict(), today) or
            (number(df.at[i, "cons_year"]) and not number(df.at[i, "eps_error"]) and not number(df.at[i, "revenue_error"])
             and today > forecast_filed(df.loc[i].to_dict()))]
    if rows:
        http = yahoo.make_http()
        for i in rows:
            r = df.loc[i].to_dict()
            for step in (lambda: settle_one(r, http, today), lambda: settle_forecast(r, today)):
                try:
                    got = step()
                except Exception as e:
                    log.warning("research record %s %s: %s", r["code"], r["date"], e)
                    got = None
                for k, x in (got or {}).items():
                    df.loc[i, k] = x
        save(df)
    return df


def matured(df: pd.DataFrame) -> dict[int, int]:
    """How many reports have each horizon's result."""
    return {h: int(df[end].notna().sum()) for h, (end, *_) in HORIZONS.items()}


def back_page(today: date) -> str:
    """The back page's line (report.py): how many reports are logged and have matured, and that nothing is proven until
    enough have."""
    df = load()
    m = matured(df)
    return (f"研究记录：已记录 {len(df)} 份报告，其中满 3 个月 {m[3]} 份、满 6 个月 {m[6]} 份、满 12 个月 {m[12]} 份有了结果；"
            "积累足够多之前，这些评级和目标价能不能预测回报，还没有证明。")


def show(today: date) -> str:
    """`track`'s section: how many reports have matured at each horizon, each rating's results against the index fund
    with dividends, whether the target was closer than an unchanged price, how often it was reached, and the consensus
    year's forecasts against the filed figures."""
    df = settle(today)
    if df.empty:
        return "Research reports: none logged yet (data/research/log.csv)."
    counts = ", ".join(f"{k} {n}" for k, n in df["rating"].value_counts().items())
    m = matured(df)
    lines = [f"Research reports: {len(df)} logged since {df['date'].min()} ({counts}); {int((df['alarm'] == 1).sum())} with the alarm, "
             f"{int((df['late'] == 1).sum())} with a late filing; each is settled at 3, 6 and 12 months against the index fund with "
             f"dividends (510300 / SPY / 2800.HK).",
             f"  matured: 3 months {m[3]}, 6 months {m[6]}, 12 months {m[12]}. Nothing is proven until enough have matured; "
             f"the first 12-month result is due {months_on(date.fromisoformat(df['date'].min()), 12).isoformat()}."]
    for h, (end, a, b) in HORIZONS.items():
        d = df[df["rating"].isin(RATED) & df[end].notna()].copy()
        for rating, g in d.groupby("rating"):
            g = g.dropna(subset=["expected_return"])  # a report without a target has no path to compare
            ahead = g["expected_return"] * h / 12  # the target's own return over the months, in proportion
            closer = int(((g[a] - ahead).abs() < g[a].abs()).sum())
            hits = g.dropna(subset=["hit_end"]) if h == 12 else g.iloc[:0]
            lines.append(f"  {h:>2} months, {rating}: {len(g)} settled, return {g[a].mean():+.1%} against the fund's {g[b].mean():+.1%} "
                         f"({(g[a] - g[b]).mean():+.1%}); the target's path closer than an unchanged price in {closer} of {len(g)}"
                         + (f"; target reached at 12 months {hits['hit_end'].astype(bool).mean():.0%}, at any close "
                            f"{hits['hit_any'].astype(bool).mean():.0%}" if len(hits) else ""))
    for key, name in (("revenue_error", "revenue"), ("eps_error", "EPS")):
        e = df[key].dropna().astype(float)
        if len(e):
            lines.append(f"  consensus {name} against the filed year: {len(e)} scored, median {e.median():+.1%}, "
                         f"mean absolute {e.abs().mean():.1%}")
    open_ = int(sum(bool(due(df.loc[i].to_dict(), today)) for i in df.index))
    if open_:
        lines.append(f"  {open_} with a horizon due but without prices yet (delisted or a failed fetch): left open")
    return "\n".join(lines)
