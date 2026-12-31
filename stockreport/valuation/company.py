"""One company's figures for its value: the analysts' forecasts, its market value and what was forecast for it at the last
six month ends, and its record. Everything is a total in US dollars at today's exchange rates, so companies that report
in one currency and trade in another need no further care."""

import json
import math
from datetime import date, timedelta
from fractions import Fraction
from statistics import median

import numpy as np
import pandas as pd

from stockreport.config import DATA
from stockreport.fetch import yahoo
from stockreport.signals import MIN_ANALYSTS

QUOTE = {"us": "USD", "cn": "CNY", "hk": "HKD"}
MONTHS = 6  # month ends the usual pricing is read from
BETA_MONTHS = 60
YEAR = pd.DateOffset(years=1)
PROFIT_ROSE, SALES_ROSE = (1.4, 3.0), (1.2, 2.0)  # in two years: the ordinary large company's, and a boom's
LEAST_MARGIN = 0.01  # of sales: a rise from a profit below it says nothing
LATE = 30  # days a year's payment may come later than the one before (a_year)
REVISED = 90  # days back Yahoo shows each year's forecast as it stood then
DEAL = "ompleted acquisition or disposition of assets"  # item 2.01 of an 8-K: a deal closed (sec.ITEMS), required above a tenth of the assets
HIGH = 0.09  # the highest dividend counted, of the price: those of 9% to 20% were followed by 6% to 8% (docs/PLAN.md, "The method")


def folder(market: str, code: str):
    return DATA / "research" / market / code


def stored(market: str, code: str, name: str) -> dict:
    path = folder(market, code) / name
    return json.loads(path.read_text()) if path.exists() else {}


def table(market: str, code: str, name: str) -> pd.DataFrame:
    path = folder(market, code) / f"{name}.csv.gz"
    return pd.read_csv(path) if path.exists() else pd.DataFrame()


def number(x) -> float:
    return float(x) if x is not None else math.nan


def currencies() -> dict:
    return {**yahoo.load_fx(), "USD": 1.0}  # units per US dollar


def annual(market: str, code: str) -> pd.DataFrame:
    s = table(market, code, "statements")
    return s if s.empty else s[s["months"] == 12].drop_duplicates("period", keep="last").sort_values("period")


def told_target(market: str, code: str, price: float) -> float:
    """The brokers' average target over today's price, less 1, where enough of them give one. No part of the value: it tells how
    high the brokers' targets usually are (around.brokers)."""
    street = stored(market, code, "street.json")
    known = (street.get("analysts") or 0) >= MIN_ANALYSTS and street.get("currency") == QUOTE[market]
    return number(street.get("target_mean")) / price - 1 if known else math.nan


def ahead(first: float, second: float, third: float, like: float) -> float:
    """The third year: its own forecast, else the second's growth slowed by a fifth, never faster than `like`."""
    if third == third:
        return third
    grown = second / first - 1 if first > 0 and second > 0 else 0.0
    return second * (1 + 0.8 * float(np.clip(grown if like != like else min(grown, like), -0.1, 0.6)))


def deal(market: str, code: str) -> pd.Timestamp | None:
    """The day its last deal closed, a company or a business bought or sold: from its SEC filings, kept for a year (the other
    markets' titles aren't kept, and none of their companies has a gap a deal would explain)."""
    found = [x["date"] for x in stored(market, code, "filings.json") or [] if DEAL in x["title"]] if market == "us" else []
    return pd.Timestamp(max(found)) if found else None


def own_growth(sales: float, first: float, second: float, reported: float) -> float:
    """The growth of sales out of a year that began before a deal closed. What a company buys isn't growth and what it sells isn't
    shrinkage: no further from none than its profit per share goes from the `first` year to the `second` (without a profit in both:
    than its last reported growth)."""
    own = second / first - 1 if first > 0 and second > 0 else reported
    return sales if own != own else min(max(sales, min(own, 0.0)), max(own, 0.0))


def forecast(r: dict, fx: dict) -> dict:
    """The next three fiscal years' profit and sales: Yahoo's consensus in the US and Hong Kong (the one the brokers'
    targets go with); in China the profit of the brokers' reports Eastmoney collects, with Yahoo's sales. A year the main
    source lacks takes the second source's growth. "before": the profit as it was forecast REVISED days ago (Yahoo's trend of
    the same years; as now where it shows none). "own", "own_sales": no analyst's profit, or sales, for the third (ahead). "deal": the day its last deal closed; "growth": the sales' own, from the first year to
    the second (own_growth). "spread": the first two years' lowest and highest profit forecast over the average. "to": the day their own
    last four quarters (`actual`) end. {} where nobody forecasts a profit."""
    market, code, shares = r["market"], r["code"], r["mcap"] / r["price"]
    street, second = stored(market, code, "street.json"), stored(market, code, "consensus.json")
    this, following = ((street.get("estimates") or {}).get(k) or {} for k in ("0y", "+1y"))
    listed = [number(r.get(k)) for k in ("eps_e1", "eps_e2", "eps_e3")]
    currency = street.get("est_currency") or street.get("currency")
    grown = lambda a, b: float(np.clip(b / a, 0.5, 2)) if a > 0 and b > 0 else math.nan
    s = [number(x.get("revenue")) / fx.get(street.get("rev_currency"), math.nan) for x in (this, following)]
    # by how much each year's forecast has moved in REVISED days (0 there means Yahoo has no older figure)
    moved = [(number(x.get("eps_90d") or None) - number(x.get("eps"))) * shares / fx.get(currency, math.nan) for x in (this, following)]
    if market != "cn" and this.get("eps") is not None and this.get("end") and currency in fx:
        end, scale = pd.Timestamp(this["end"]), shares / fx[currency]
        other = {int(k[:4]): number(v) for k, v in (second.get("eps") or {}).items()}
        steps = [grown(other.get(end.year + i, math.nan), other.get(end.year + i + 1, math.nan)) for i in range(2)]
        steps = [a if a == a else grown(*b) for a, b in zip(steps, (listed[:2], listed[1:]))]
        a, b = number(this["eps"]), number(following.get("eps"))
        if b != b:
            b = a * next((x for x in (steps[0], s[1] / s[0]) if x == x), 1.0)
        p = [a, b, b * steps[1] if b > 0 else math.nan]
        told = [x["actual"] for x in street.get("surprises") or [] if x.get("actual") is not None]
        actual = sum(told) * scale if len(told) == 4 else math.nan
        to = max((x["quarter"] for x in street["surprises"]), default=None) if len(told) == 4 else None
        analysts = this.get("analysts")
    elif listed[0] == listed[0]:
        label = str(r["e1_year"])
        end = pd.Timestamp(label[:7] + "-01") + pd.offsets.MonthEnd(0) if "-" in label else pd.Timestamp(int(float(label)), 12, 31)
        p, scale, analysts, actual, to = listed, shares / fx[QUOTE[market]], r.get("analysts"), math.nan, None
        if str(this.get("end"))[:4] != str(end.year):
            s = moved = [math.nan, math.nan]
    else:
        return {}
    a = annual(market, code)
    if len(a) and end <= pd.Timestamp(a["period"].iloc[-1]) + pd.Timedelta(days=15):  # the year is filed already ...
        filed = number(a["revenue"].iloc[-1]) / fx.get(a["currency"].iloc[-1], math.nan)
        if abs(math.log(s[0] / filed)) > 0.1 if s[0] > 0 and filed > 0 else False:  # ... and these aren't its sales: the
            end += YEAR  # source has moved on to the next year and kept the old label (Broadcom, December 2026)
    growth = s[1] / s[0] - 1 if s[0] > 0 and s[1] > 0 else math.nan
    p, closed = [x * scale for x in p], deal(market, code)
    if closed is not None and closed > end - YEAR:
        growth = own_growth(growth, *p[:2], number(r.get("rev_growth")))
    own = p[2] != p[2]
    p, before = [*p[:2], ahead(*p, growth)], [a if b != b else a + b for a, b in zip(p, moved)]
    before.append(p[2] * before[1] / p[1] if p[1] > 0 and before[1] > 0 else p[2] + before[1] - p[1])
    return {"year": end, "profit": p, "before": before, "sales": [*s, ahead(s[1] / (1 + growth), s[1], math.nan, math.nan)] if growth == growth else None,
            "own": own, "own_sales": True, "deal": closed, "growth": growth, "analysts": max(number(analysts or 0), number(street.get("analysts") or 0)), "actual": actual,
            "to": pd.Timestamp(to) if to else None, "spread": [
                (x["eps_low"] / x["eps"], x["eps_high"] / x["eps"]) if (x.get("eps") or 0) > 0 and None not in (x.get("eps_low"), x.get("eps_high")) else None for x in (this, following)]}


def a_year(paid: pd.DataFrame, day: pd.Timestamp) -> pd.DataFrame:
    """The payments (ex_date, dps) of the year to `day`, each of a year's payments once. The calendar moves by weeks: 365 days held three
    of 招商银行's two payments (14 January, 2 July and 17 December 2026), and none of a yearly one that comes two weeks late. So up
    to LATE more days are read, and the oldest goes while the next of its kind is due: a year has passed, but for half the usual
    time between two payments, 45 days at most."""
    days = sorted(d for d in {date.fromisoformat(str(x)[:10]) for x in paid["ex_date"]} if timedelta(0) <= day.date() - d < timedelta(365 + LATE))
    while len(days) > 1 and days[-1] - days[0] + min(median(b - a for a, b in zip(days, days[1:])) / 2, timedelta(45)) > timedelta(365):
        days = days[1:]
    return paid[paid["ex_date"].astype(str).str[:10].isin([d.isoformat() for d in days])]


def one_off(market: str, code: str, day: pd.Timestamp) -> tuple[float, str, float]:
    """The part of the last twelve months' dividends that won't come again and its date: one payment beside the regular ones,
    over three times all of them and over three times the whole year before (Costco pays one every few years). A year's only
    payment is its dividend, however raised or new: 中国太平's went from 0.35 to 1.23 with its profit. A share listed for less than
    two years has no whole year before to compare with: 宁德时代's first final dividend in Hong Kong is the one its mainland shares
    get. Then the year before's dividends over the last twelve months'."""
    paid = table(market, code, "dividends")
    if paid.empty:
        return 0.0, "", 0.0
    last = a_year(paid, day)
    total, most = last["dps"].sum(), last["dps"].max()
    if not total > 0:
        return 0.0, "", 0.0
    before = a_year(paid, day - YEAR).drop(last.index, errors="ignore")["dps"].sum()
    new = len(m := table(market, code, "monthly")) and m["month"].min() > f"{day - 2 * YEAR:%Y-%m}"
    if new or most == total or most <= 3 * max(total - most, before):
        return 0.0, "", float(before / total)
    return float(most / total), str(last.loc[last["dps"].idxmax(), "ex_date"])[:10], float(before / total)


def lasting(market: str, code: str, day: pd.Timestamp, paid: float, eps: float, price: float) -> float:
    """What of a year's dividends (`paid`, per share) can be counted on (docs/PLAN.md, "The company report"): no one-off payment; no more
    than the profit ahead (`eps`), or, outside China, the year before's dividends, which a company that pays out more than it earns
    has mostly paid again (US 102%, Hong Kong 77%, China 33%); and no more than HIGH of the price. So a 买入, 12.5% or more, always has a target above
    the price."""
    part, _, before = one_off(market, code, day)
    out = paid * (1 - part)
    if eps == eps:
        out = min(out, max(eps, 0.0 if market == "cn" else before * paid))
    return min(out, HIGH * price)


def splits(market: str, code: str) -> list[tuple[str, float]]:
    """(day, new shares for one old) of its splits; in China its bonus shares."""
    if market == "cn":
        return [(d["ex_date"], 1 + d["bonus"]) for d in stored(market, code, "bonus.json") or [] if d["bonus"] and d["ex_date"]]
    s = table(market, code, "splits")
    return list(zip(s["date"].astype(str), s["ratio"])) if len(s) else []


def issued(ratio: float) -> float:
    """The shares one share became in a split. Yahoo also lists a spin-off as a split, by what it took off the price (International
    Paper's 1.118 of December 2026): no share is issued. Those have three decimals; a split or a bonus issue is a simple ratio (3:2, 1.48)."""
    n = max(ratio, 1 / ratio)
    return ratio if min(abs(n - round(n, 2)), abs(n - float(Fraction(n).limit_denominator(10)))) < 1e-6 else 1.0


def adjusted(market: str, code: str, day: pd.Timestamp, special: float, paid: str) -> pd.Series:
    """Month-end closes before this month on today's share count, without the `special` dividend `paid` since."""
    m = table(market, code, "monthly")
    if m.empty:
        return pd.Series(dtype=float)
    m, later = m[m["month"] < f"{day:%Y-%m}"].tail(BETA_MONTHS + 1), splits(market, code)
    c = pd.Series([c / math.prod(x for d, x in later if d[:7] > k) for k, c in zip(m["month"], m["close"])], m["month"], dtype=float)
    return c - special * (c.index < paid[:7])


def record(a: pd.DataFrame) -> dict:
    """What the yearly accounts say about size, debt, profitability and how steady they are."""
    get = lambda c: pd.to_numeric(a[c], errors="coerce") if c in a else pd.Series(math.nan, a.index)
    sales, profit, equity, assets = get("revenue"), get("ni"), get("equity"), get("assets")
    grown = np.log(sales.where(sales > 0)).diff()
    margin = (profit / sales.where(sales > 0)).clip(-1, 1)
    return {"size": math.log(assets.iloc[-1]) if assets.iloc[-1] > 0 else math.nan, "assets": assets.iloc[-1],
           "equity_share": (equity / assets).iloc[-1], "roa": (profit / assets).iloc[-1],
           "roe_5y": (profit / equity.where(equity > 0)).clip(-1, 2).tail(5).median() if len(a) > 2 else math.nan,
           "sales_swing": grown.tail(6).std(), "margin_swing": margin.tail(6).std() if len(a) > 2 else math.nan,
           "profit_years": (profit.tail(6) > 0).mean(), "growth_5y": grown.tail(5).mean() if len(a) > 3 else math.nan}


def points(ends: list, line: list, f: dict) -> tuple[list, list]:
    """A line of yearly figures (time, amount) with the forecasters' own last twelve months in it where they are known (`actual`, to
    the day `to`), in place of the year that ends with them: what they forecast goes on from there. A one-off loss they leave out
    (Lumentum's $6.9bn of 2026) isn't where their forecast starts, so a filed loss beside their profit isn't read either."""
    told, to = f.get("actual", math.nan), f.get("to")
    both = list(zip(ends, line))
    if told == told and to is not None:
        both = sorted([(e, x) for e, x in both if abs((e - to).days) > 20 and (e > to or x > 0 or told <= 0)] + [(to, told)])
    return [e.timestamp() for e, _ in both], [x for _, x in both]


def boom(profit: float, before: float, sales: float, sold: float) -> float:
    """How far two years' rise, from profit `before` and sales `sold`, is a boom: 0 up to the ordinary, 1 from a profit three times
    and sales twice as large, in proportion between them, by the lesser of the two. From a loss or next to no profit, by sales."""
    if not (profit > 0 and sales > 0 and sold > 0) or before != before:
        return 0.0
    part = lambda x, usual, full: math.log(x / usual) / math.log(full / usual)
    known = before > LEAST_MARGIN * sold
    return float(np.clip(min(part(sales / sold, *SALES_ROSE), part(profit / before, *PROFIT_ROSE) if known else 1.0), 0, 1))


def inputs(r: dict, f: dict, fx: dict, day: pd.Timestamp) -> dict:
    """A company's row: at each of the last month ends (1 to 6, today is 0) its market value, the profit and sales forecast for the
    twelve months then ahead (profit*, sales*), those of the twelve months then past (earned*, sold*) and how far they were a boom
    (boom*), and its book value; today's forecast of the twelve months after those; its record and its closes. A month's profit
    ahead is what was forecast then: today's forecast beside an old price made a company whose forecasts had been cut
    look cheap (NIO in December 2026). What was forecast more than REVISED days ago isn't free, so those months take the
    forecast of that day; older sales forecasts aren't free at all, and a past month's are today's. Every year that began before
    its last deal closed is put on the company as it is since (own_growth), as its market value is: Kimberly-Clark's sales jump
    by 70% with Kenvue's, its profit per share by 4%."""
    market, code, cap = r["market"], r["code"], r["mcap"] / fx[QUOTE[r["market"]]]
    s = table(market, code, "statements")
    s = s[s["period"] < f"{day:%Y-%m-%d}"].sort_values("period") if len(s) else s
    out, a = {"cap0": cap}, annual(market, code)
    rate = fx.get(a["currency"].iloc[-1] if len(a) else None, fx.get(r.get("report_currency"), fx[QUOTE[market]]))
    money = [c for c in ("revenue", "ni", "equity", "assets", "sbc", "amortized", "pref") if c in s]
    s = s.assign(**{c: pd.to_numeric(s[c], errors="coerce") / rate for c in money})
    a = s[s["months"] == 12].drop_duplicates("period", keep="last").tail(10) if len(s) else s
    part, paid, _ = one_off(market, code, day)
    dividend = number(r.get("dps_ttm"))
    dividend = dividend if dividend == dividend else 0.0
    closes, closed = adjusted(market, code, day, part * dividend, paid), f.get("deal")
    if len(a):
        out |= record(a) | {f"{c}_year": number(a[c].iloc[-1]) if c in a else math.nan for c in ("ocf", "capex")}
        ends, filed, sales = list(pd.to_datetime(a["period"]).tail(2)), a["ni"].tail(2).tolist(), a["revenue"].tail(2).tolist()
        # Many analysts leave out pay in shares and the write-down of bought intangibles, others count the filed profit: the
        # last year is put on the basis nearer to the last four quarters as the forecasters report them (tax at 15%).
        full = filed[-1] + 0.85 * sum(a[c].fillna(0).iloc[-1] for c in ("amortized", "sbc") if c in a)
        told = f.get("actual", math.nan)
        if told > 0 and filed[-1] > 0 and abs(math.log(told / full)) < abs(math.log(told / filed[-1])):
            filed[-1] = full
            a = a.assign(ni=a["ni"] + 0.85 * sum(a[c].fillna(0) for c in ("amortized", "sbc") if c in a))
        for i, x in enumerate(a.tail(2).to_dict("records")):  # on today's shares, as the forecasts are
            if closed is not None and closed > ends[i] - YEAR and number(x.get("shares")) > 0:
                filed[i] *= r["mcap"] / r["price"] / x["shares"] / math.prod(issued(n) for d, n in splits(market, code) if d > str(x["notice"]))
    else:  # a new registrant without yearly accounts (ExxonMobil Holdings): the last twelve months stand in
        ends = [(f["year"] if f else day + YEAR) - YEAR]
        filed, sales = ([number(r.get(k)) * r["mcap"] / r["price"] / fx[QUOTE[market]]] for k in ("eps_ttm", "sps_ttm"))
    growth = number(r.get("rev_growth"))
    slowing = lambda i: 1 + (float(np.clip(growth, -0.1, 0.4)) if growth == growth else 0.0) * 0.7 ** i
    years = [f["year"] + i * YEAR for i in range(3)] if f else [ends[-1] + i * YEAR for i in (1, 2, 3)]
    profit, revenue, told_sales = f.get("profit") or [math.nan] * 3, f.get("sales"), bool(f.get("sales"))
    then = [*filed]
    for i, end in enumerate(years):
        if (end - ends[-1]).days > 300:
            ends.append(end)
            filed.append(profit[i])
            then.append(f["before"][i] if f else math.nan)
            sales.append(revenue[i] if told_sales else sales[-1] * slowing(i))
    if closed is not None and told_sales:
        grown = [own_growth(b / a - 1, *filed[i:i + 2], growth) if closed > ends[i] - YEAR else b / a - 1 for i, (a, b) in enumerate(zip(sales, sales[1:]))]
        for i in range(len(grown) - 1, -1, -1):
            sales[i] = sales[i + 1] / (1 + grown[i])
    for line in (filed, then, sales):  # a year beyond the last forecast, at its growth
        line.append(line[-1] * (line[-1] / line[-2] if len(line) > 1 and line[-2] > 0 and line[-1] > 0 else 1.0))
    ends.append(ends[-1] + YEAR)
    at = [day, *(pd.Timestamp(m + "-01") + pd.offsets.MonthEnd(0) for m in closes.index[::-1][:MONTHS])]
    x, old = [e.timestamp() for e in ends], np.clip([(day - d).days / REVISED for d in at], 0, 1)
    for name, line, was in (("profit", filed, then), ("sales", sales, sales)):
        now, was_then = (np.interp([(d + YEAR).timestamp() for d in at], x, y, left=math.nan) for y in (line, was))
        out |= {f"{name}{i}": v for i, v in enumerate(now + old * (was_then - now))}
        out[f"{name}_next0"] = float(np.interp((day + 2 * YEAR).timestamp(), x, line, left=math.nan))
    for name, line, was in (("earned", filed, then), ("sold", sales, sales)):
        now, was_then = (np.interp([d.timestamp() for d in at], *points(ends, y, f if name == "earned" else {}), left=math.nan) for y in (line, was))
        out |= {f"{name}{i}": v for i, v in enumerate(now + old * (was_then - now))}
    known = a[a["ni"].notna() & (a["revenue"] > 0)] if len(a) else a
    if len(known):  # each twelve months against those two years before, between two yearly accounts in a straight line
        when_, past = [d.timestamp() for d in pd.to_datetime(known["period"])], [(d - 2 * YEAR).timestamp() for d in at]
        before, sold = (np.interp(past, when_, known[c].astype(float), left=math.nan) for c in ("ni", "revenue"))
        out |= {f"boom{i}": boom(out[f"earned{i}"], before[i], out[f"sold{i}"], sold[i]) for i in range(len(at))}
    out |= {f"cap{i}": cap * c / r["price"] for i, c in enumerate(closes.iloc[::-1][:MONTHS], 1)}
    if len(s) and s["equity"].notna().any():  # between two balance sheets in a straight line, as the profit is: a balance
        b, latest = s[s["equity"].notna()], stored(market, code, "latest.json")  # sheet of a year ago beside a price of
        when = [d.timestamp() for d in pd.to_datetime(b["period"])]  # last summer made a fast grower's book look dear
        gone = part * dividend / r["price"] * cap * (b["period"].astype(str) < paid)
        book = (b["equity"] - (b["pref"].fillna(0) if "pref" in b else 0) - gone).tolist()
        if latest.get("equity") and latest["period"] > b["period"].iloc[-1]:
            when.append(pd.Timestamp(latest["period"]).timestamp())
            book.append(latest["equity"] / rate - (b["equity"] - gone).iloc[-1] + book[-1])
        since = [x for t, x in zip(when, book) if closed is not None and t >= closed.timestamp()]
        if since:  # the balance sheets before the deal are another company's
            book = [x if t >= closed.timestamp() else since[0] for t, x in zip(when, book)]
        elif closed is not None and number(latest.get("shares")) > 0:  # none since: each share's part of the last one, on the shares there are now
            now = r["mcap"] / r["price"] / latest["shares"] / math.prod(issued(n) for d, n in splits(market, code) if d > str(latest.get("notice")))
            book = [x * now / (1000 if 200 < now < 5000 else 1) for x in book]  # a count a thousand times too small was given in thousands (Tempus)
        out |= {f"book{i}": v for i, v in enumerate(np.interp([d.timestamp() for d in at], when, book))}
    lasts = number(r.get("dps_next"))  # none for a company outside the members, or on an older snapshot
    eps = number(r.get("eps_e1")) if number(r.get("eps_e1")) == number(r.get("eps_e1")) else number(r.get("eps_ttm"))
    return out | {"dividend": lasts if lasts == lasts else lasting(market, code, day, dividend, eps, r["price"]), "told_sales": told_sales, "closes": closes, "told_target": told_target(market, code, r["price"]),
                  "forecast_end": f["year"].date().isoformat() if f else None, "analysts": f.get("analysts", math.nan)}
