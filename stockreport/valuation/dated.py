"""What analysts expect of a company, from forecasts that carry a day and a broker (research/opinions.py; docs/PLAN.md, "The
method"): each broker's latest of the last FRESH days, else of the last LATEST, none older, and the middle one of them. A
forecast over 180 days old was about twice as wrong as one under 90; a single broker's still had half the squared error
of last year's profit again."""

import math
from datetime import date

import numpy as np
import pandas as pd

from stockreport.valuation import company

FRESH, LATEST = 90, 180  # days
LATE, UNASKED = 10, 30  # days a table's source hasn't answered for, asked weekly: the report says so; the table no longer tells who forecasts today
SAME = 0.06  # how near a report's sales of the last year are to the filed ones, in logs, when both are of one year and currency
number = company.number


def start(x: dict, filed: list[dict], fx: dict) -> tuple[pd.Timestamp, float] | None:
    """The end of the year a Hong Kong report calls the last, and the units per dollar of its currency, which it doesn't name: brokers
    count in yuan or Hong Kong dollars. The sales it gives for that year tell, beside those filed (`filed`: the last two years,
    the latest first). A year that ends in the first half goes by its own number or by the one before, so there they tell the
    year too. Without them: the company's last year, by its own number, in its currency. None where nothing fits."""
    last = filed[0]
    if not number(x["sales0"]) > 0:
        return (last["end"], fx[last["currency"]]) if x["base"] == last["end"].year else None
    seen = [(abs(math.log(x["sales0"] / fx[c] * fx[y["currency"]] / y["revenue"])), i, y["end"], fx[c])
            for i, y in enumerate(filed) if number(y["revenue"]) > 0 and 0 <= y["end"].year - x["base"] <= (y["end"].month < 7)
            for c in dict.fromkeys((y["currency"], "CNY", "HKD", "USD")) if c in fx]
    best = min(seen, default=(math.inf,), key=lambda s: s[:2])
    return best[2:] if best[0] < SAME else None


def read(market: str, code: str, fx: dict, day: pd.Timestamp) -> dict | None:
    """{} where no broker's forecast is recent enough, else in dollars: the first year without accounts (`year`), the middle profit
    and sales of three years, how many brokers forecast the first, how many days back they were read (`within`) and the newest one's
    day, how far apart they are (`spread`), and the last year's profit as they count it (`actual`, Hong Kong). None where the source wasn't asked, or not for a month: the average then stands in."""
    path = company.folder(market, code) / "brokers.csv.gz"
    if not path.exists() or (day.date() - date.fromtimestamp(path.stat().st_mtime)).days > UNASKED:
        return None
    a = company.annual(market, code)
    filed = [{"end": pd.Timestamp(y["period"]), "revenue": y["revenue"], "currency": y["currency"]} for y in a.tail(2).to_dict("records")][::-1]
    out = []
    for x in pd.read_csv(path).to_dict("records"):
        age = (day - pd.Timestamp(x["day"])).days
        at = (pd.Timestamp(int(x["base"]), 12, 31), fx["CNY"]) if market == "cn" else start(x, filed, fx) if filed else None
        if at and age < LATEST:
            out += [{"firm": x["firm"], "age": age, "end": at[0] + i * company.YEAR, "kind": k if i else f"{k}, filed", "x": x[f"{k}{i}"] / at[1]}
                    for k in ("profit", "sales") for i in range(4) if x[f"{k}{i}"] == x[f"{k}{i}"]]
    if not out:
        return {}
    t = pd.DataFrame(out)
    t = t[(t["age"] < FRESH) | ~(t["age"] < FRESH).any()]
    t = t.sort_values("age", ascending=False, kind="stable").drop_duplicates(["firm", "kind", "end"], keep="last")
    last = filed[0]["end"] if filed else t.loc[t["kind"] == "profit", "end"].min() - company.YEAR
    of = lambda kind, i: t[(t["kind"] == kind) & ((t["end"] - (last + i * company.YEAR)).dt.days.abs() < 20)]
    profit, sales = ([of(k, i)["x"].median() for i in (1, 2, 3)] for k in ("profit", "sales"))
    if np.isnan(profit[:2]).any():
        return {}
    return {"year": last + company.YEAR + pd.offsets.MonthEnd(0), "profit": profit, "sales": sales, "analysts": len(of("profit", 1)),
            "spread": [(x.min() / p, x.max() / p) if p > 0 else None for p, x in zip(profit, (of("profit", i)["x"] for i in (1, 2)))],
            "within": FRESH if t["age"].min() < FRESH else LATEST, "newest": day - pd.Timedelta(days=int(of("profit", 1)["age"].min())), "actual": of("profit, filed", 0)["x"].median()}


def silent(market: str, today: date) -> list[str]:
    """What the report's data note says (report.stale_line) when the source has stopped answering: the middle company's table is old."""
    ages = [(today - date.fromtimestamp(p.stat().st_mtime)).days for p in company.folder(market, "").glob("*/brokers.csv.gz")]
    late = int(np.median(ages)) if ages else 0
    return [f"券商盈利预测已 {late} 天未更新" + ("，改用一致预期均值" if late > UNASKED else "")] if late > LATE else []


def instead(said: dict, average: dict) -> dict:
    """The brokers' recent forecast in the average's place and form (company.forecast), with what the average alone tells: how far
    each year's forecast moved in REVISED days, where it is of the same years, and a deal of its American line."""
    (first, second, third), sales, end = said["profit"], said["sales"], said["year"]
    growth = sales[1] / sales[0] - 1 if sales[0] > 0 and sales[1] > 0 else math.nan
    profit = [first, second, company.ahead(first, second, third, growth)]
    same = bool(average) and average["year"].year == end.year
    before = [x * b / a if a > 0 and b > 0 else x for x, a, b in zip(profit, average["profit"], average["before"])] if same else profit
    known = said["actual"] == said["actual"]
    return {"year": end, "profit": profit, "before": before, "own": third != third, "own_sales": sales[2] != sales[2], "growth": growth, "actual": said["actual"],
            "sales": [*sales[:2], sales[2] if sales[2] == sales[2] else company.ahead(*sales[:2], math.nan, math.nan)] if growth == growth else None,
            "deal": average.get("deal"), "to": end - company.YEAR if known else None} | {k: said[k] for k in ("analysts", "spread", "within", "newest")}
