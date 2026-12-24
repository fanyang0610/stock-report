"""Which figures and forecasts are current: results released since the figures (release), a periodic report announced as
late (late), the brokers whose forecasts came after the latest results (fresh), and the first year still forecast, which
the research record scores against its filing (forecast_year)."""

import calendar
import re
from datetime import date, timedelta

from stockreport import events
from stockreport.research import checks
from stockreport.signals import MIN_ANALYSTS

MAX_AGE = 180  # days: I/B/E/S's staleness limit
BASIS_GAP = 0.2  # a broker's profit over its EPS this far from today's shares: an EPS on a share count since changed


def month_end(label: str) -> date:
    """The last day of a "YYYY-MM" or "YYYY-MM-DD" quarter label's month."""
    y, m = int(label[:4]), int(label[5:7])
    return date(y, m, calendar.monthrange(y, m)[1])


def fiscal(day: str) -> date:
    """A period's end as its fiscal calendar names it: a 52-53-week year ending in a month's first week is the month
    before's (Trimble's 2026-01-02 closes its fiscal 2025, Micron's 2026-09-03 its August year)."""
    end = date.fromisoformat(day)
    return end - timedelta(days=7) if end.day <= 7 else end


def fresh(c: dict, since: str | None, shares: float | None, today: date) -> dict:
    """The consensus (Eastmoney's, whose brokers are dated) on the brokers that have published since the results of
    `since`, each broker's latest forecast once: their mean EPS by year, where they give it. `freshness`: fresh (3 or
    more: signals.MIN_ANALYSTS), few (1 or 2: the range then spans every dated broker and the source's average, and the
    page says how many), old (none: the source's average, marked) or undated (only an average). Their revenue isn't
    published by broker: the panel's average stands."""
    if c.get("freshness"):
        return c
    rows = [b for b in c.get("brokers") or [] if b.get("date") and b.get("broker") and b.get("eps")]
    if not rows or not since:
        return c | {"freshness": {"status": "undated", "since": since, "brokers": len(rows), "fresh": 0}}
    latest = {}
    for b in sorted(rows, key=lambda b: b["date"]):
        latest[b["broker"]] = b
    day = max(since, (today - timedelta(days=MAX_AGE)).isoformat())
    new = [b for b in latest.values() if day <= b["date"] <= today.isoformat()]
    eps = lambda b, y: on_shares(b["eps"].get(y), (b.get("profit") or {}).get(y), shares)
    out = {"since": since, "brokers": len(latest), "fresh": len(new),
           "status": "old" if not new else "few" if len(new) < MIN_ANALYSTS else "fresh"}
    if not new:
        return c | {"freshness": out}
    mean, pool = {}, new if len(new) >= MIN_ANALYSTS else list(latest.values())
    spread = {}
    for y, panel in c["eps"].items():
        got = [x for b in new if (x := eps(b, y)) is not None]
        mean[y] = sum(got) / len(got) if got else panel
        every = [x for b in pool if (x := eps(b, y)) is not None] + ([panel] if len(new) < MIN_ANALYSTS else [])
        if got:
            spread[y] = [min(every), max(every)]
    return c | {"eps": mean, "eps_panel": c["eps"], "eps_range": spread, "freshness": out}


def on_shares(eps: float | None, profit: float | None, shares: float | None) -> float | None:
    """A broker's EPS on today's shares: its profit over them when its own share count differs by BASIS_GAP (a bonus
    issue since its report)."""
    if eps is None or not profit or not shares or abs(eps) < 0.1:  # a rounded EPS says nothing about its share count
        return eps
    return eps if abs(profit / eps / shares - 1) <= BASIS_GAP else profit / shares


def eps_growth(eps: dict) -> float | None:
    """The consensus EPS's yearly growth, its first year to its last."""
    y = sorted(eps)
    return checks.cagr(eps[y[-1]], eps[y[0]], len(y) - 1) if len(y) > 1 else None


NOT_RESULTS = re.compile(r"说明会|說明會|説明會|董事會|董事会|会议|會議|利润分配|利潤分配|股息|派息|年報|中期報告|延期披露|推迟披露|无法按期|未能按期|延遲|押後|"
                         r"业绩承诺|业绩补偿")
# An 'earnings' filing that isn't new results: a results meeting's notice, a board meeting's date, a dividend (events.py's
# earnings patterns are broad), what the seller of a business acquired promised or pays back (业绩承诺, 业绩补偿), and HK's
# annual and interim report documents, which follow the period's results announcement (腾讯's 2025 年報 of 04-09 after its
# 業績公佈 of 03-18; an HK quarterly report, 比亚迪's 季度報告, is the release itself)


def own(filings: list[dict] | None, market: str, a_line: bool) -> list[dict]:
    """The filings that can be the company's own results. A Hong Kong company without a mainland line also files those of its listed
    subsidiaries and its parent, as 海外監管公告 or by name (中信特鋼's and 中信証券's quarters made 中信股份's rating provisional);
    its own name no company: 截至…止六個月中期業績公告."""
    return [r for r in filings or [] if market != "hk" or a_line or not re.search("^海外監管公告|有限公司", r.get("title") or "")]


def release(f: dict, filings: list[dict], today: date) -> dict | None:
    """Results released after the fact sheet's figures: a results filing (events.py's 'earnings' kind: an 8-K item
    2.02, a 10-Q or 10-K, a periodic report, 业绩预告 or 快报, 業績公佈) dated after the latest figures' own filing, or the next
    earnings date (Yahoo's) passed since. Without that filing's date (HK), a release dated after the next quarter's
    end, the earliest a later period can be reported. Until the next build reads its filing, the figures predate it
    and the rating is provisional (暂定); releases aren't parsed (rule 2: numbers from tables)."""
    x = f.get("latest") or {}
    if not x.get("period"):
        return None
    notice = x.get("notice") if isinstance(x.get("notice"), str) else None  # HK's statements have none (NaN)
    after = date.fromisoformat(notice) if notice else month_end(x["period"]) + timedelta(days=91)
    found = [(date.fromisoformat(r["date"]), r["title"]) for r in filings or [] if r.get("kind") == "earnings"
             and not NOT_RESULTS.search(r.get("title") or "")]
    found += [(date.fromisoformat(d), None) for d in (f["consensus"].get("next_earnings") or []) if d]
    found = sorted(((d, t) for d, t in found if after < d <= today), key=lambda z: (z[0], z[1] is None))
    return {"date": found[0][0].isoformat(), "title": found[0][1], "period": x["period"]} if found else None


def late(f: dict, filings: list[dict], today: date) -> dict | None:
    """A periodic report announced as late and not filed yet, read from a filing's type or title (events.is_late),
    never its text: the notice's date and title. Filed since: a periodic report dated on or after the notice
    (events.is_report), or the fact sheet's own statements filed on or after it. Until then the figures are the last
    period's, and page 1 and the text say so. The rating stands, as most such notices say the report will come within
    days, but late filers do worse afterwards on average, which is why the reader is told."""
    market, rows = f["market"], filings or []
    notices = [r for r in rows if events.is_late(market, r.get("title"))]
    if not notices:
        return None
    n = max(notices, key=lambda r: r["date"])
    filed = (f.get("latest") or {}).get("notice")
    if isinstance(filed, str) and filed >= n["date"]:
        return None
    if any(r["date"] >= n["date"] and events.is_report(market, r.get("title")) for r in rows):
        return None
    return {"date": n["date"], "title": n["title"], "days": (today - date.fromisoformat(n["date"])).days}


def forecast_year(f: dict, sales: dict) -> dict | None:
    """The first fiscal year without reported figures that the consensus covers (named by the year it ends in): its EPS,
    and its revenue (`sales`: by year, in the reporting currency) where a source has it."""
    c, last = f["consensus"], (f["history"] or [{"period": "0000-12"}])[-1]["period"]
    eps = {int(y): e for y, e in (c.get("eps") or c.get("eps_yahoo") or {}).items() if e is not None}
    year, month = next((y for y in sorted(eps) if y > int(last[:4])), None), int(last[5:7])
    return None if year is None else {
        "year": year, "end": date(year, month, calendar.monthrange(year, month)[1]).isoformat(), "eps": eps[year],
        "eps_currency": c.get("currency") if c.get("eps") else f["valuation"]["report_currency"],
        "revenue": sales.get(str(year)), "revenue_currency": f["valuation"]["report_currency"]}
