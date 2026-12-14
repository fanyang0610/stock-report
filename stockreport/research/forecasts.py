"""The analysts' forecasts the valuation reads (stage 37, PLAN.md "Forecast"): which brokers' forecasts are fresh, whether
the year's forecast still fits what the company has reported, and the twelve-month windows after the trailing figures.
- Fresh: brokers whose latest forecast came out on or after the latest results, at most MAX_AGE days old, count first.
  I/B/E/S leaves out an estimate not confirmed or updated for 180 days, identifies and excludes stale estimates after
  reporting and guidance events, and after US guidance excludes brokers that haven't revised within three working days
  (its experts' answers on WRDS, 2026, read). Only Eastmoney's brokers (CN, and an A+H issuer's H line) carry dates;
  Nasdaq's and Yahoo's are averages without any, which the page says.
- Old: no dated broker since the results, or a remaining part of the fiscal year (the forecast less what is reported)
  outside what companies did (REMAINING). It is marked, never replaced by a guess.
- Windows: a fiscal year's months follow the reported part of this one, not an even spread. The windows start where
  the trailing figures end (a quarter released after the filing: stage 46's overlay) and run as far as both the
  revenue and the profit forecasts cover (stage 47): every fiscal year counts, a second one no longer dropped because it
  covers part of a window. The fiscal years themselves go to value.paths, which carries them past the forecasts."""

import math
from datetime import date, timedelta

from stockreport.fetch import yahoo
from stockreport.research import checks, dcf
from stockreport.signals import MIN_ANALYSTS

MAX_AGE = 180  # days: I/B/E/S's staleness limit
BASIS_GAP = 0.2  # a broker's profit over its EPS this far from today's shares: an EPS on a share count since changed
REMAINING = {  # months reported -> the 5th and 95th percentile, over past company-years, of the rest of the year's
    # revenue over the lower, and over the higher, of two measures: the last quarter's pace, and last year's rest grown
    # as the year so far has (backtest/inputs.py; development companies; BACKTEST.md section 36)
    "cn": {3: (0.85, 1.70), 6: (0.78, 1.47), 9: (0.79, 1.52)},
    "hk": {3: (0.71, 1.80), 6: (0.64, 1.71), 9: (0.65, 1.59)}}
REMAINING["us"] = REMAINING["cn"]  # no quarterly history here for the US: CN's, the larger table


def convert(fx, value, src: str | None, dst: str) -> float | None:
    if value is None or src in (None, dst):
        return value
    return value * float(fx.get(dst, math.nan)) / float(fx.get(src, math.nan))


def month_end(label: str) -> date:
    """The last day of a "YYYY-MM" or "YYYY-MM-DD" quarter label's month."""
    y, m = int(label[:4]), int(label[5:7])
    return date(y + m // 12, m % 12 + 1, 1) - timedelta(days=1)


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


def fiscal(day: str) -> date:
    """A period's end as its fiscal calendar names it: a 52-53-week year ending in a month's first week is the month
    before's (Trimble's 2026-01-02 closes its fiscal 2025, Micron's 2026-09-03 its August year)."""
    end = date.fromisoformat(day)
    return end - timedelta(days=7) if end.day <= 7 else end


def progress_year(f: dict, fy_month: int) -> tuple[str, dict] | None:
    """The current fiscal year and what the company has reported of it (the fact sheet's `progress`)."""
    x = f.get("progress")
    if not x or not x.get("revenue"):
        return None
    end = fiscal(x["period"])
    return str(end.year if end.month <= fy_month else end.year + 1), x


def remaining(market: str, x: dict, forecast: float | None) -> dict | None:
    """The rest of the fiscal year a revenue forecast leaves, against the last quarter's pace and the company's own
    seasonal pattern (last year's rest, grown as the year so far has): outside REMAINING the forecast is old (688795
    on 2026-11-29: a fourth quarter 65% below the third), or on another basis than the reported figures. None where
    either can't be measured: the bounds are measured on both."""
    m, done = x.get("months"), x["revenue"]
    if not forecast or forecast <= done or m not in REMAINING[market] or not x.get("step"):
        return None
    pace = x["step"] / x["step_months"] * (12 - m)
    prior, year = x.get("prior"), x.get("year")
    pattern = done * (year - prior) / prior if prior and year and year > prior else None
    rest = forecast - done
    if not pattern or pace <= 0:
        return None
    both = (pace, pattern)
    low, high = REMAINING[market][m]
    return {"rest": rest, "pace": pace, "pattern": pattern, "months": m, "reported": done, "forecast": forecast,
            "old": rest < low * min(both) or rest > high * max(both)}


def split(x: dict | None, forecast: float | None, old: bool) -> tuple[list[float], str]:
    """A fiscal year's revenue by month, as shares, and what they rest on: this year's reported part over its forecast
    ("reported": later years are assumed to fall the same way, each quarter growing at its year's rate); with an old
    forecast or none, last year's same months over the year ("last year"); else even ("even"), said."""
    if x and 0 < (x.get("months") or 0) < 12:
        share, how = None, None
        if forecast and not old and forecast > x["revenue"]:
            share, how = x["revenue"] / forecast, "reported"
        elif x.get("prior") and x.get("year") and x["year"] > x["prior"]:
            share, how = x["prior"] / x["year"], "last year"
        if share:
            return by_month(share, x["months"]), how
    return [1 / 12] * 12, "even"


def by_month(share: float, m: int) -> list[float]:
    """A fiscal year's months: `share` over its first `m`, the rest over the others."""
    return [share / m] * m + [(1 - share) / (12 - m)] * (12 - m)


def forward(by_year: dict, fy_month: int, start: date, offset: int, shape: list[float] | None = None,
            done: tuple[str, int, float] | None = None) -> float | None:
    """The 12 months starting `offset` months after `start`'s month, from fiscal-year figures spread by `shape`. `done`
    (year, months, amount): that year's reported part, the rest of its forecast spread over its other months."""
    s, total, months, shape = start.year * 12 + start.month - 1 + offset, 0.0, 0, shape or [1 / 12] * 12
    for y, v in by_year.items():
        if v is None:
            continue
        first = int(y) * 12 + fy_month - 12  # the fiscal year's first month
        by_month = [v * x for x in shape]
        if done and done[0] == y:
            _, m, amount = done
            by_month = [amount / m] * m + [(v - amount) / (12 - m)] * (12 - m)
        for i, x in enumerate(by_month):
            if s <= first + i < s + 12:
                total, months = total + x, months + 1
    return total if months == 12 else None


def trailing_end(f: dict) -> str:
    """The trailing figures' end: a quarter released after the filed statements where its figures replaced the filed
    ones (stage 46, facts.latest_results), else the statements' latest period."""
    return ((f.get("valuation") or {}).get("released") or {}).get("period") or f["latest"]["period"]


def eps_rows(f: dict) -> list[tuple[str, float]]:
    """The consensus source's reported quarters (its own basis) up to the trailing figures' end, within 20 days."""
    c = f["consensus"]
    rows = ([(r["quarter"], r["eps"]) for r in c.get("actuals") or []] if c["source"] == "Nasdaq" else
            [(r["quarter"], r.get("actual")) for r in c.get("surprises") or [] if r.get("quarter")])
    end = date.fromisoformat(trailing_end(f))
    return sorted(r for r in rows if (month_end(r[0]) - end).days <= 20)


def eps_so_far(f: dict, k: dict, year: str, x: dict) -> tuple[str, int, float] | None:
    """(fiscal year, months, EPS) reported so far in the reporting currency, only on the forecast's own basis: the
    source's reported quarters of this year, or for Eastmoney (reported profit to shareholders) the reported profit
    once a broker has published since the results. Otherwise None: an older forecast doesn't hold the results, so the
    rest of its year isn't what it leaves, and the year's profit is split as its revenue."""
    c, m = f["consensus"], x["months"]
    if c["source"].startswith("Eastmoney"):
        ok = (c.get("freshness") or {}).get("status") in ("fresh", "few") and x.get("ni") is not None
        return (year, m, x["ni"] / k["shares"]) if ok else None
    end = date.fromisoformat(x["period"])
    rows = [(q, e) for q, e in eps_rows(f) if -20 <= (end - month_end(q)).days < m * 30.5 - 20]
    if m % 3 or len(rows) != m // 3 or any(e is None for _, e in rows):
        return None
    amount = convert(yahoo.load_fx(), sum(e for _, e in rows), c["currency"], k["currency"])
    return year, m, amount


def one_time(f: dict) -> float:
    """The trailing twelve months' write-downs a US 10-Q or 10-K tags (us.IMPAIRMENTS, pre-tax) and what its restructuring
    charge is above the company's usual (sheet.uneven, stage 53: General Motors' 6.6bn, Intel's 4.1bn), added back
    wherever a recurring rate is read from the trailing year (stage 49b): the effective tax rate, the interest cover and
    the consensus's basis gap (consensus_years), after tax at the marginal rate as companies' adjusted figures take it
    out (part of a write-down is deductible, part not: Smucker's FY2026 10-K reconciles 65.3m of tax on the part that
    wasn't, of 961.7m). A write-down of capital already spent recurs in neither the business nor the adjusted consensus
    (Damodaran, "Return on Capital (ROC), ROIC and ROE", 2007, p. 43: operating income before goodwill write-offs);
    Smucker's Hostess write-downs made its tax 45% and held about 1bn a year off every forecast year's profit. CN's
    consensus is on the reported basis (扣非 is its own measure of one-offs) and HK has no tags."""
    if f["market"] != "us":
        return 0.0
    return float(((f.get("latest") or {}).get("unusual") or {}).get("impairments") or 0.0) + (f["valuation"]["ttm"].get("uneven") or 0.0)


def below_the_line(f: dict, tax: float) -> float:
    """What the trailing profit lost after operating profit that no forecast year repeats, after tax (stage 53): a loss on
    debt bought back or converted, and the result of a business sold (us.UNUSUAL), neither of them in the consensus's
    adjusted profit. Held off every forecast year, Lumentum's 7.8bn on its convertible notes turned a forecast profit of
    2bn into a loss and its value to nothing."""
    x = ((f.get("latest") or {}).get("unusual") or {}) if f["market"] == "us" else {}
    return -(x.get("debt_gain") or 0.0) * (1 - tax) - (x.get("discontinued") or 0.0)


def trailing_eps(f: dict, k: dict) -> tuple[float | None, str]:
    """The last twelve months' EPS on the consensus's own basis, in the reporting currency, so the consensus years
    grow from the figure they are forecast against. Nasdaq's (Zacks's) and Yahoo's consensus are mostly the companies'
    adjusted figures (Lilly's leave out acquired research and amortization, NVIDIA's and Amazon's their stakes' gains):
    the source's own four quarters that end with the trailing figures (within 20 days: 52-53-week years; a source run
    a quarter past the fact sheet, NVIDIA's Nasdaq actuals after its release, keeps the four that match).
    Eastmoney's 研报一致预期 forecasts reported profit to shareholders (归母净利润) per share: the trailing profit.
    Without either: (None, why). Reported profit isn't set against a forecast on another basis (stage 49c's second
    amendment: the members' table took Danaher's GAAP 6.16 against its consensus's 8.59 for this year, +50% where the
    consensus says +8%; Waters +1,540%); consensus_years then takes the consensus's own next-year growth."""
    c, v = f["consensus"], f["valuation"]
    reported = v["ttm"]["ni"] / k["shares"] if v["ttm"].get("ni") is not None else None
    if c["source"].startswith("Eastmoney"):
        return reported, "reported (归母净利润 per share, the consensus's own basis)"
    end = date.fromisoformat(trailing_end(f))
    rows = eps_rows(f)[-4:]
    if len(rows) == 4 and all(e is not None for _, e in rows) and abs((month_end(rows[-1][0]) - end).days) <= 20 \
            and 250 <= (month_end(rows[-1][0]) - month_end(rows[0][0])).days <= 290:
        return convert(yahoo.load_fx(), sum(e for _, e in rows), c["currency"], k["currency"]), f"{c['source']}'s last four quarters"
    return None, "none on the consensus's own basis"


def on_our_basis(f: dict, fy_month: int, first: float | None, ago: dict, rate) -> float:
    """What takes Yahoo's revenue forecasts to the company's own accounts: 1, or the last reported year's revenue over
    the same year as the analysts count it (Yahoo's year-ago figure), whichever the first forecast year (`first`)
    follows on from more closely. Analysts often forecast another line than the accounts': Diageo's and Altria's sales
    without excise (19.6bn for 27.8bn), InterContinental's own fees without its hotels' costs (2.5bn for 5.2bn), Nasdaq's
    and Cboe's without what they pass on, Roblox's bookings. Read as the accounts' revenue, such a forecast was a fall
    of 12-50% in a year, beside a margin from the accounts (stage 51). The nearer one, as Yahoo's year-ago figure is
    sometimes wrong itself (Sony's and Toyota's, 6% and 36% of their revenue). `rate`: the estimates' currency to the
    accounts'."""
    ours = next((x["revenue"] for x in reversed(f.get("history") or []) if x.get("revenue") and x.get("period")
                 and str(label(fiscal(x["period"]), fy_month)) == ago.get("year")), None)
    theirs = rate(ago["revenue"]) if ago.get("revenue") else None
    if not (first and ours and theirs and first > 0 and ours > 0 and theirs > 0) or not math.isfinite(first * theirs):
        return 1.0
    return ours / theirs if abs(math.log(first / theirs)) < abs(math.log(first / ours)) else 1.0


def revenue_years(f: dict, k: dict, fy_month: int) -> tuple[dict, dict, list[dict]]:
    """Revenue by fiscal year in the reporting currency: the EPS consensus's own brokers' where they publish it (CN:
    Eastmoney's, the panel whose EPS the margin divides; cn.revenue_consensus), else Yahoo's on the accounts' basis
    (on_our_basis), else Equibles' (US, with its key: stage 33); an estimate below what
    the company has already reported for that fiscal year is rejected, the other source's taken if it isn't, and
    said."""
    c, fx = f["consensus"], yahoo.load_fx()
    sources = [("Eastmoney", c.get("revenue") or {}, c["currency"]),
               ("Yahoo", {y: d.get("revenue") for y, d in (c.get("yahoo_years") or {}).items()},
                c.get("revenue_currency") or k["currency"]),
               ("Equibles", c.get("revenue_second") or {}, c.get("revenue_second_currency") or k["currency"])]
    p = progress_year(f, fy_month)
    done, rev, src, rejected = {p[0]: p[1]['revenue']} if p else {}, {}, {}, []
    ago, rate = c.get("revenue_ago") or {}, lambda x: convert(fx, x, sources[1][2], k["currency"])
    first = sources[1][1].get(str(int(ago["year"]) + 1)) if ago.get("year") else None
    basis = {"Yahoo": on_our_basis(f, fy_month, rate(first), ago, rate)} if first else {}
    for y in sorted({y for _, t, _ in sources for y, v in t.items() if v}):
        for name, table, cur in sources:
            if not table.get(y):
                continue
            x = convert(fx, table[y], cur, k["currency"]) * basis.get(name, 1.0)
            if not math.isfinite(x):  # in a currency without a rate (YPF's in pesos): no forecast to read
                continue
            if y in done and x < done[y]:
                rejected.append({"year": y, "source": name, "revenue": x, "reported": done[y]})
                continue
            rev[y], src[y] = x, name
            break
    return rev, src, rejected


def profit_years(c: dict, eps: dict, rev: dict, src: dict, g0: float | None, first: int, stable: float | None) -> None:
    """The years past the revenue forecasts that only the EPS forecast reaches (Nasdaq's third and fourth), each with
    MIN_ANALYSTS estimates or more: their revenue goes on the fade (equal steps from the last revenue forecast's growth
    `g0` to the `stable` rate by the tenth fiscal year: how analysts' own third year follows their second; what companies
    did after a forecast's last year is value.growth_path's), never faster than their profit grows
    where it is a profit in both years; their EPS sets the margin. Measured on the analysts' own third revenue year
    (Eastmoney's, CN and HK; backtest/forecast.py `split`): the median error of its growth 0.009 and the 90th
    percentile 0.033, against 0.037 and 0.159 for revenue growing as the profit does (net margin held: a margin
    forecast to widen read as growth, Amazon's 32% for about 14%), and 0.009 and 0.045 for the fade alone (Cambricon's
    107% for 64%, after a year of 121%). Before stage 47 these years were dropped (stage 23: NVIDIA's second year put
    50% more profit on base-rate revenue, a 79% margin); here the revenue is the fade's, never the base rates'. In place
    on `rev` and `src`."""
    count, run, y = c.get("estimates") or {}, [], first
    while str(y) in rev:
        run.append(y)
        y += 1
    if g0 is None or stable is None or not run:
        return
    last, n = run[-1], len(run)
    for y in range(last + 1, last + dcf.YEARS):
        e, p = eps.get(str(y)), eps.get(str(y - 1))
        if e is None or (count.get(str(y)) or 0) < MIN_ANALYSTS:
            break
        g = g0 + (stable - g0) * min((y - last) / max(dcf.YEARS - n, 1), 1.0)
        if (p or 0) > 0 and e > 0:
            g = min(g, e / p - 1)
        rev[str(y)] = rev[str(y - 1)] * (1 + g)
        src[str(y)] = f"{c['source']} EPS ({count[str(y)]:.0f} estimates); revenue on the fade, no faster than the profit"


def label(day: date, fy_month: int) -> int:
    """The fiscal year a month falls in, named by the year it ends in."""
    return day.year if day.month <= fy_month else day.year + 1


def last_growth(f: dict, rev: dict, fy_month: int) -> float | None:
    """The last forecast fiscal year's revenue growth: over the year before's forecast, or with one year over the last
    reported fiscal year's revenue (value.paths fades from it)."""
    ys = sorted(rev)
    if len(ys) >= 2 and rev[ys[-2]] > 0:
        return rev[ys[-1]] / rev[ys[-2]] - 1
    last = (f.get("history") or [{}])[-1]
    if ys and last.get("revenue") and last.get("period") and label(fiscal(last["period"]), fy_month) == int(ys[-1]) - 1:
        return rev[ys[-1]] / last["revenue"] - 1
    return None


def consensus_years(f: dict, k: dict, today: date) -> dict:
    """The consensus in the reporting currency: EPS and revenue (revenue_years, profit_years) over every 12-month window
    after the trailing figures end that both cover (their growth is then a true 12 months'), the next 12 months from
    today (the multiples' base), and the analysts' low and high EPS for the first year with a profit. Within a fiscal
    year revenue follows `split`. Profit has its own pattern: where its reported part is on the forecast's basis
    (eps_so_far) and between nothing and the year's forecast, its share of it, in the later years too (one pattern in
    every year: taken off this year alone, a weak last quarter read as growth between the windows, IRM's 17% for 11%);
    a loss or a turn to profit has no share, so its reported part is taken off and the rest follows revenue.
    `basis_gap`: the trailing year's profit on the consensus's basis less the reported (adjusted EPS: stock pay,
    amortization), held at its amount so the consensus profit is taken back to reported terms (value.paths); the
    trailing year's one-time items aren't part of it (one_time, below_the_line: they don't recur)."""
    c, fx, fy_month = f["consensus"], yahoo.load_fx(), fiscal(f["summary"]["fy_latest"]).month
    eps = {y: convert(fx, e, c["currency"], k["currency"]) for y, e in c["eps"].items() if e is not None}
    rev, rev_source, rejected = revenue_years(f, k, fy_month)
    end = fiscal(trailing_end(f))
    base = date(end.year + end.month // 12, end.month % 12 + 1, 1)
    profit_years(c, eps, rev, rev_source, last_growth(f, rev, fy_month), label(base, fy_month), k.get("g"))
    at = progress_year(f, fy_month)
    year, x = at or (None, None)
    rest = remaining(f["market"], x, rev.get(year)) if x else None
    shape, how = split(x, rev.get(year), bool(rest and rest["old"]))
    done = eps_so_far(f, k, year, x) if x and 0 < x["months"] < 12 else None
    own = done is not None and (eps.get(year) or 0) > 0 and 0 < done[2] < eps[year]
    profit, done = (by_month(done[2] / eps[year], x["months"]), None) if own else (shape, done)
    eps0, basis = trailing_eps(f, k)
    ni0 = f["valuation"]["ttm"].get("ni")
    gap = eps0 * k["shares"] - ni0 - one_time(f) * (1 - k["tax_marginal"]) - below_the_line(f, k["tax_marginal"]) if eps0 is not None and ni0 is not None and not basis.startswith("reported") else 0.0
    of_eps = lambda start, offset: forward(eps, fy_month, start, offset, profit, done)
    of_rev = lambda start, offset: forward(rev, fy_month, start, offset, shape)
    if eps0 is None:  # no trailing figure on the consensus's basis: the next 12 months taken back a year at the
        # consensus's own growth from this fiscal year to the next, so the base case's growth is that step, one basis
        # throughout, a full year (centred on this fiscal year's end rather than today); without both, no base case
        y1, y2, ntm = str(label(today, fy_month)), str(label(today, fy_month) + 1), of_eps(today, 0)
        if ntm and (eps.get(y1) or 0) > 0 and (eps.get(y2) or 0) > 0:
            eps0, basis = ntm * eps[y1] / eps[y2], f"the consensus's own growth FY{y1} -> FY{y2} (no trailing figure on its basis)"
    out = {"eps": [], "revenue": [], "from": base.isoformat(), "ntm_eps": of_eps(today, 0), "ntm_revenue": of_rev(today, 0),
           "ntm12_eps": of_eps(today, 12),  # the next 12 months' a year on: the base case's step (judge.base)
           "eps0": eps0, "eps0_basis": basis, "basis_gap": gap, "revenue_source": rev_source, "revenue_rejected": rejected, "revenue_years": rev,
           "freshness": c.get("freshness"), "remaining": rest and rest | {"year": year}, "split": how,
           "split_profit": "own" if own else "reported" if done else "revenue", "reported_months": x["months"] if x else None,
           "fiscal": {"month": fy_month, "shape": shape, "first": label(base, fy_month), "growth": last_growth(f, rev, fy_month)},
           "eps_years": eps, "estimates": c.get("estimates") or {}}
    for i in range(dcf.YEARS):  # a window without revenue keeps its EPS (financials'; value.consensus_growth stops there)
        e = of_eps(base, 12 * i)
        if e is None:
            break
        out["eps"].append(e)
        out["revenue"].append(of_rev(base, 12 * i))
    out["range"] = eps_range(c)
    return out


def eps_range(c: dict) -> tuple[float, float] | None:
    """The analysts' low and high EPS over their mean, within one source: the first year where all three are a profit (a
    mean near zero says nothing: 688795's 2026, 0.045 between a loss of 0.70 and 0.32, is a range of -16 to 7 times),
    else the first year whose mean is. The fresh brokers', wider when they are few; else CN's brokers of the last six
    months; else Yahoo's."""
    found = []
    for y in sorted(y for y, e in c["eps"].items() if e is not None and e > 0):
        reports = [r["eps"][y] for r in c.get("reports") or [] if (r.get("eps") or {}).get(y) is not None]
        yahoo_mean, d = (c.get("eps_yahoo") or {}).get(y), (c.get("yahoo_years") or {}).get(y) or {}
        if (c.get("eps_range") or {}).get(y):
            low, high, mean = *c["eps_range"][y], c["eps"][y]
        elif len(reports) >= MIN_ANALYSTS:
            low, high, mean = min(reports), max(reports), c["eps"][y]
        elif yahoo_mean and yahoo_mean > 0 and d.get("eps_low") is not None and d.get("eps_high") is not None:
            low, high, mean = d["eps_low"], d["eps_high"], yahoo_mean
        else:
            continue
        found.append((low / mean, high / mean))
        if low > 0:
            return found[-1]
    return found[0] if found else None
