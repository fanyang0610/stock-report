"""Stage 47's measurements (PLAN.md entry 47; docs/BACKTEST.md section 47): what the forecast after the analysts' years
rests on. On the history tables stage 38's growth model and stage 37's margin fade read (research/growth.py, fade.py):

  uv run python -m backtest.forecast fade      # (b) growth after the years a forecast covers: the fade against outcomes
  uv run python -m backtest.forecast persist   # stage 51: how much of a year's growth gap is left after it, and revenue
                                               # 6-8 years on by those shares against F1's equal steps
  uv run python -m backtest.forecast margins   # (c) where a margin went after it rose well above its 8-year median
  uv run python -m backtest.forecast reinvest  # (d) how far a slowdown released capital in companies' own histories
  uv run python -m backtest.forecast invested  # stage 53: net investment's share of revenue after growth slowed, against
                                               # its typical year's (value.RELEASED), and which forecast of it misses least
  uv run python -m backtest.forecast dividends # stage 53: how far a dividend moves in a year toward the company's usual
                                               # share of that year's profit (value.PAID), and which forecast misses least;
                                               # then a US payer's indicated dividend against the last 12 months' sum
  uv run python -m backtest.forecast split     # (a) the revenue of a year only the EPS forecast reaches, against the
                                               # analysts' own third revenue year (the bench's frozen CN and HK sheets)
  uv run python -m backtest.forecast members [--market M]  # (e) each market's members, value-weighted value over price,
                                               # one change at a time (minutes a market and step; nothing saved)

The candidates were named before their results ran (rule 12): growth F1 (equal steps from the last forecast year's
growth to the stable rate by year 10) and F2 (Damodaran's three stages: that growth held to year 5, then equal steps to
year 10), with stage 38's comparable companies' mean as the reference; margins M0 (stage 37's shares, every gap) and M1
(the same shares for gaps that rose while revenue grew). The split of an EPS-only year was chosen after the first
spot checks (Amazon's revenue +32% from its EPS): every rule tested is in the table, the chosen one with the others."""

import hashlib
import json
import sys
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from backtest.bench import md
from backtest.growth import history
from stockreport.config import DATA, ROOT
from stockreport.research import damodaran, fade, value
from stockreport.research import market as markets
from stockreport.research import growth as gr

FORECAST = {"cn": 3, "us": 2, "hk": 2}  # the fiscal years the revenue consensus reaches (Eastmoney's three; Yahoo's two)
CURRENCY = {"cn": "CNY", "us": "USD", "hk": "HKD"}


def stable(market: str) -> float:
    cur = CURRENCY[market]
    return value.stable_growth(cur, value.riskless(cur)[0])


def faded(g_n: np.ndarray, n: int, g_s: float, hold: int) -> np.ndarray:
    """Growth in years n+1..10: g_n held to year `hold`, then equal steps to g_s by year 10 (F1: hold = n)."""
    out = []
    for t in range(n + 1, 11):
        out.append(g_n if t <= hold else g_n + (g_s - g_n) * (t - hold) / (10 - hold))
    return np.column_stack(out)


def fade_table(market: str, sample: int = 1500) -> pd.DataFrame:
    """Past company-years with the first n years' growth as a perfect forecast: revenue at the last measured year
    predicted by F1, F2 and the comparable companies' mean (its own rows left out, matched at year n on size and that
    year's growth, as value.handover does), summed over the companies against what they did; the failed apart."""
    d, h = history(market, 1)
    n, a, g_s = FORECAST[market], gr.economy(gr.AREA[market])["ahead"], stable(market)
    m = np.column_stack([np.ones(len(d))] + [d[f"m{t}"].to_numpy() for t in range(1, h + 1)])  # over GDP, start = 1
    alive = ~d["failed"].to_numpy() & (m[:, h] > 0)
    step = (m[:, 1:] / np.where(m[:, :-1] > 0, m[:, :-1], np.nan)) * (1 + a) - 1  # each year's growth, today's terms
    g_last, g_avg = step[:, n - 1], (m[:, n] / m[:, 0]) ** (1 / n) * (1 + a) - 1
    actual = m[:, h] * (1 + a) ** h  # today's nominal multiple of the start year's revenue
    base = m[:, n] * (1 + a) ** n
    rows = {"F1 from the last year": (g_last, n), "F2 from the last year": (g_last, 5),
            "F1 from the forecast years' average": (g_avg, n), "F2 from the forecast years' average": (g_avg, 5)}
    pred = {k: base * np.prod(1 + faded(g, n, g_s, hold)[:, :h - n], axis=1) for k, (g, hold) in rows.items()}
    # the comparable companies' mean from year n (stage 38's rule): windows starting at year n's size and growth
    code, size, g1 = pd.factorize(d["code"])[0], d["size"].to_numpy(), d["g1"].to_numpy()
    later = {t: d[f"m{t}"].to_numpy() for t in range(1, h - n + 1)}
    rng = np.random.default_rng(470)
    pick = rng.choice(np.flatnonzero(alive & d["dev"].to_numpy() & np.isfinite(g_last)), min(sample, int((alive & d["dev"]).sum())), replace=False)
    comp = np.full(len(d), np.nan)
    for j in pick:
        o = np.flatnonzero(code != code[j])
        at_n = np.log(m[j, n]) + size[j]  # its size at year n, today's money (the history's size is the start year's)
        pace = np.log(m[j, n] / m[j, n - 1])
        w = gr.weigh(size[o] - at_n, g1[o] - pace, code[o])[0]
        x = later[h - n][o]  # the ones that lived, as the central path (growth.group) and the fade describe survivors
        lived = (w > 0) & (x > 0)
        comp[j] = base[j] * float(w[lived] @ (x[lived] * (1 + a) ** (h - n))) / w[lived].sum()
    d = d.assign(actual=actual, comparable=comp, g_n=g_last, **pred)
    third = d["size"].quantile([1 / 3, 2 / 3]).to_numpy()
    over = lambda g: np.log((1 + g) / (1 + a))
    groups = {"all": slice(None), "small third": d["size"] <= third[0], "large third": d["size"] > third[1],
              "largest tenth": d["size"] >= d["size"].quantile(0.9), "year n 20%+ over GDP": over(d["g_n"]) >= np.log(1.2),
              "year n 0-20% over GDP": over(d["g_n"]).between(0, np.log(1.2), inclusive="left"), "year n below GDP": over(d["g_n"]) < 0}
    out = []
    for name, sel in groups.items():
        x = d[sel]
        x = x[x.index.isin(pick)]
        row = {"market": market, "companies": x["code"].nunique(), "group": name}
        for k in [*pred, "comparable"]:
            a_ = x.groupby("code")[["actual", k]].sum().to_numpy()
            boot = [z[1] / z[0] for z in (a_[rng.integers(0, len(a_), len(a_))].sum(axis=0) for _ in range(300))] if len(a_) else [np.nan]
            row[k] = f"{x[k].sum() / x['actual'].sum():.2f} ({np.quantile(boot, 0.05):.2f}-{np.quantile(boot, 0.95):.2f})"
        for k in [*pred, "comparable"]:  # robust to the few extreme realized years that swing the sums
            row[f"{k}, median log error"] = round(float(np.log(x[k] / x["actual"]).median()), 2)
        out.append(row)
    failed = d.loc[d["dev"], "failed"].mean()
    return pd.DataFrame(out).assign(years=h, forecast_years=n, stable=round(g_s, 4), failed_share=round(float(failed), 3))


def persist() -> pd.DataFrame:
    """Revenue over GDP 6-8 years after a large company's year of growth 3 points or more from the economy's, F1's equal
    steps against the shares kept by how long the gap has lasted (growth.persistence). Each half of the companies is
    predicted with the other half's shares, HK with CN's. The prediction over the outcome: the median error and the
    median size of the error in logs, and the sums over all companies."""
    rows = []
    for market in ("us", "cn", "hk"):
        d = gr.gaps(market)
        ts = [c for c in d if c.startswith("t")]
        half = d["code"].map(lambda c: int(hashlib.sha256(str(c).encode()).hexdigest(), 16) % 2)
        done, f1 = d[ts].sum(axis=1), d["gap"] * sum(1 - t / 8 for t in range(1, len(ts) + 1))
        ours = pd.Series(np.nan, index=d.index)
        for h in (0, 1):
            src = gr.gaps("cn") if market == "hk" else d[half != h]
            for up in (True, False):
                part, kept = src[(src["gap"] > 0) == up], []
                for n in range(1, gr.SPELLS + 1):
                    g = part[part["spell"] == n]
                    kept.append(sum(gr.shares(g)[:len(ts)]) if g["code"].nunique() >= gr.COMPANIES / 2 or not kept else kept[-1])
                at = (half == h) & ((d["gap"] > 0) == up)
                ours[at] = d.loc[at, "gap"] * d.loc[at, "spell"].map(lambda n: kept[n - 1])
        x = d["gap"]
        groups = {"3-10% above": x.between(0, 0.1), "10-20% above": x.between(0.1, 0.2), "20%+ above": x > 0.2,
                  "20%+ above, 3 years or more": (x > 0.2) & (d["spell"] >= 3), "5 years above": (x > 0) & (d["spell"] == 5),
                  "3-10% below": x.between(-0.1, 0), "10-20% below": x.between(-0.2, -0.1), "20%+ below": x < -0.2}
        for name, at in groups.items():
            if d.loc[at, "code"].nunique() < 50:
                continue
            row = {"market": market, "years": len(ts), "growth in the year": name, "companies": d.loc[at, "code"].nunique()}
            for k, v in (("F1", f1), ("shares", ours)):
                e = (v - done)[at]
                row |= {f"{k}: median error": round(float(e.median()), 2), f"{k}: median |error|": round(float(e.abs().median()), 2),
                        f"{k}: summed": round(float(np.exp(v[at]).sum() / np.exp(done[at]).sum()), 2)}
            rows.append(row)
    return pd.DataFrame(rows)


def growing(market: str, m: pd.DataFrame) -> pd.DataFrame:
    """Company-years whose revenue grew over the 3 years before faster than the market's median company's that year
    (and the same at 20% a year, Lynch's fast growers), on the margin panel's companies and years."""
    if market == "us":
        t = pd.read_csv(fade.DATA / "history" / "us_frames.csv.gz", dtype={"cik": str}, usecols=["year", "cik", "revenue"])
        rev = fade.wide(t.assign(code=t["cik"], year=t["year"].astype(str)), "revenue")
    else:
        rev = fade.revenue_table(market)
    rev = rev.reindex(index=m.index, columns=m.columns)
    g = (rev / rev.shift(3, axis=1).where(rev.shift(3, axis=1) > 0)) ** (1 / 3) - 1
    return g


def margins(market: str, side: str = "above") -> pd.DataFrame:
    """For gaps of 6 points or more above the margin's own 8-year median (HK: the 5 years before), the share kept 3 and 5
    years on (net of the market's drift and as reported), and 10 years on against the 5 years' median before (the only
    anchor that leaves 10 years of outcomes); for every such gap (M0) and for those that rose while revenue grew faster
    than the market's median company (M1) or 20% a year. Each company counted once per start year; medians."""
    m, among = fade.margin_panel(market)
    g = growing(market, m)
    med = g.median(axis=0)
    conds = {"every gap (M0)": None, "revenue grew faster than the median company (M1)": g.gt(med, axis=1),
             "revenue grew 20%+ a year": g >= 0.20, "revenue grew slower than the median": g.le(med, axis=1)}
    window, current = fade.ANCHOR[market]
    out = []
    for size_name, low in (("6 points or more", 0.06), ("12 points or more", 0.12)):
        for h, (win, cur) in ((3, (window, current)), (5, (window, current)), (10, (5, False))):
            for name, mask in conds.items():
                sel = among if mask is None else (mask if among is None else mask & among.reindex_like(mask).fillna(False))
                for net in (True, False):
                    d = fade.margin_gaps(m, win, cur, h, side, net=net, among=sel)
                    d = d[d["gap"].abs() >= low]
                    if d.empty:
                        continue
                    kept = d["later"] / d["gap"]
                    out.append({"market": market, "side": side, "gap": size_name, "years on": h, "anchor": f"{win} years{' with the year' if cur else ' before'}",
                                "companies": name, "net of drift": net, "n": d.index.nunique(), "start years": d["start"].nunique(),
                                "median kept": round(float(kept.median()), 2), "quartiles": f"{kept.quantile(0.25):.2f}-{kept.quantile(0.75):.2f}",
                                "back within 3 points": round(float((d["later"].abs() < 0.03).mean()), 2), "half or more kept": round(float((kept >= 0.5).mean()), 2)})
    return pd.DataFrame(out)


def reinvest() -> pd.DataFrame:
    """US filers (SEC's annual figures, 2015-2026: the only table here with capital spending): after revenue growth fell
    from FAST_BEFORE or more to SLOW or less, capital spending over revenue in that year and the next eight against the
    year before, the medians; beside it, how far the sales-to-capital rule's net reinvestment (next year's revenue change
    over sales to capital) falls in the same years. Each company-year once."""
    t = pd.read_csv(fade.DATA / "history" / "us_annual.csv.gz", usecols=["code", "fy_end", "revenue", "capex"])
    t = t[t["revenue"] > 0].sort_values(["code", "fy_end"]).drop_duplicates(["code", "fy_end"], keep="last")
    g = t.groupby("code")
    t = t.assign(growth=t["revenue"] / g["revenue"].shift(1) - 1, share=t["capex"] / t["revenue"])
    g = t.groupby("code")
    out = []
    for before, slow in ((0.15, 0.05), (0.25, 0.05), (0.15, 0.0)):
        sel = (g["growth"].shift(1) >= before) & (t["growth"] <= slow) & (g["share"].shift(1) > 0)
        row = {"growth before": f"{before:.0%}+", "growth after": f"{slow:.0%} or less", "company-years": int(sel.sum()),
               "companies": t.loc[sel, "code"].nunique()}
        base = g["share"].shift(1)
        for h in range(9):
            x = (g["share"].shift(-h) / base)[sel].dropna()
            row[f"capex share, year {h} over the year before"] = f"{x.median():.2f} ({x.quantile(0.25):.2f}-{x.quantile(0.75):.2f}; n {len(x)})"
        rule = ((g["growth"].shift(-1)).clip(lower=0) / g["growth"].shift(1))[sel].dropna()  # next year's revenue change over the
        row["the rule's net reinvestment, year 0 over the year before"] = f"{rule.median():.2f}"  # one before, a share each
        out.append(row)
    return pd.DataFrame(out)


def records(market: str) -> pd.DataFrame:
    """Stage 53: each 5-year record in the members' own yearly statements (today's listings) and each of the 10 years
    after it: `start` (the record's median net investment over revenue: the yearly change in invested capital without
    goodwill, value.released's measure), `drop` (its largest one-year fall in a slowdown year, else in any: stage 47's
    measure of what a slowdown releases), `net` (the year's net investment over revenue), `rule` (what its sales to
    capital asks for the next year's revenue change) and `floor` (stage 47's, as stage 51 left it)."""
    rows = []
    for path in sorted((DATA / "research" / market).glob("*/statements.csv.gz")):
        d = pd.read_csv(path)
        d = d[(d["months"] == 12) & (d["revenue"] > 0) & d["equity"].notna()].sort_values("period")
        d = d.assign(year=d["period"].str[:4].astype(int)).drop_duplicates("year", keep="last").set_index("year")
        rev, col = d["revenue"], lambda c: d[c].fillna(0) if c in d else 0.0
        cap = col("equity") + col("debt") + col("minority") + col("pref") - col("cash") - col("nonop") - col("goodwill")
        net, growth = (cap - cap.shift(1)) / rev, rev / rev.shift(1) - 1
        for y in rev.index:
            record = list(range(y - 4, y + 1))
            if any(p not in rev.index for p in [y - 5] + record) or (cap[record] > 0).sum() < 3:
                continue
            share, g = list(net[record]), list(growth[record])
            if max(map(abs, share)) > 2:
                continue
            start, s2c = float(np.median(share)), float((rev[record] / cap[record].where(cap[record] > 0)).median())
            falls = [(a - b, g1 < g0) for a, b, g0, g1 in zip(share, share[1:], g, g[1:])]
            drop = max(max([x for x, slow in falls if slow] or [x for x, _ in falls]), 0.0)
            before = start
            for h in range(1, 11):
                if any(p not in rev.index for p in (y + h, y + h + 1)):
                    break
                rule = (rev[y + h + 1] - rev[y + h]) / s2c / rev[y + h]
                if abs(net[y + h]) > 2 or abs(rule) > 2:
                    break
                floor = max(rule, before - drop)
                before = min(floor, start)
                slower = (rev[y + h + 1] / rev[y]) ** (1 / (h + 1)) < (rev[y] / rev[y - 5]) ** 0.2
                rows.append((path.parent.name, y, h, start, drop, net[y + h], rule, floor, slower))
    return pd.DataFrame(rows, columns=["code", "start year", "h", "start", "drop", "net", "rule", "floor", "slower"])


def invested(market: str, t: pd.DataFrame, typical: float = 0.03) -> list[dict]:
    """Net investment over revenue in each of the 10 years after a record of `typical` or more, over the record's median,
    where revenue then grew slower than in the record, as every forecast does towards year 10 (medians)."""
    t = t[t["slower"] & (t["start"] >= typical)].assign(kept=lambda d: d["net"] / d["start"])
    out = []
    for name, x in (("every record", t), ("no fall on record (under 1% of revenue)", t[t["drop"] < 0.01])):
        row = {"market": market, "records": name, "companies": x["code"].nunique(), "start years": x["start year"].nunique()}
        out.append(row | {f"year {h}": f"{v['kept'].median():.2f} (n {len(v)})" for h, v in x.groupby("h") if len(v) >= 50})
    return out


def investing(market: str, t: pd.DataFrame, low: float = 0.03, high: float = np.inf) -> list[dict]:
    """The forecasts of net investment over revenue against what came, each averaged over the years its record is
    followed (the US 3 or more, HK 4, CN 5; at most 8), for the records from `low` to `high`: the median and the mean
    miss."""
    t = t[t["h"] <= 8].assign(curve=lambda d: d["start"] * d["h"].map(dict(enumerate(value.RELEASED, 1))))
    g = t.groupby(["code", "start year"])
    x = g[["start", "net", "rule", "floor", "curve"]].mean().assign(years=g.size(), slower=g["slower"].last())
    x = x[(x["years"] >= {"us": 3, "hk": 4, "cn": 5}[market]) & x["slower"] & (x["start"] >= low) & (x["start"] < high)]
    curve = x["curve"].clip(lower=0)
    ways = {"stage 47's floor": x["floor"], "the growth rule alone": x["rule"], "the record alone": curve,
            "the larger of the two": np.maximum(x["rule"], curve), "their mean (chosen)": (x["rule"] + curve) / 2,
            "their mean, a shrinking record carried on": (x["rule"] + x["curve"]) / 2}
    return [{"market": market, "typical year": f"{low:.0%} to {high:.0%}", "records": len(x), "forecast": name, "median": f"{v.median():.1%}", "what came, median": f"{x['net'].median():.1%}",
             "median miss": f"{(v - x['net']).abs().median():.1%}", "mean miss": f"{(v - x['net']).abs().mean():.1%}"} for name, v in ways.items()]


def dividends(market: str, today: date) -> list[dict]:
    """Each member's fiscal years with a dividend the year before and 5 years' payout (value.payout_5y, at most all): the
    year's dividend against the last one and against that payout of the year's own profit, as shares of the last one:
    the median and mean miss (one counted at most 3 times the dividend), and the median share of the gap closed, where
    it is above 5%."""
    from stockreport.research import market as members_, sheet
    rows = []
    for code in sheet.snapshot(market, today)["code"]:
        try:
            f = members_.member(market, code, today)
        except Exception:  # figures that don't compose: left out, as in the members' table
            continue
        h = f["history"] if f["kind"] != "reit" else []
        for i in range(5, len(h)):
            before, x = h[i - 5:i], h[i]
            share = value.payout_5y({"history": before}) if all(y.get("ni") is not None for y in before) else None
            if share and before[-1]["dps"] and x.get("dps") is not None and x.get("shares") and x.get("ni") is not None:
                rows.append((code, x["dps"] / before[-1]["dps"] - 1, min(share, 1.0) * max(x["ni"], 0.0) / x["shares"] / before[-1]["dps"] - 1))
    t = pd.DataFrame(rows, columns=["code", "moved", "gap"])
    far = t[t["gap"].abs() > 0.05]
    closed = float((far["moved"] / far["gap"]).clip(-1, 2).median())
    miss = lambda share: (t["moved"] - share * t["gap"]).abs()
    return [{"market": market, "company-years": len(t), "companies": t["code"].nunique(), "forecast": name, "share of the gap": share,
             "median miss": miss(share).median(), "mean miss": miss(share).clip(upper=3).mean()}
            for name, share in (("the last dividend", 0.0), ("the usual payout (until stage 53)", 1.0), ("the share closed", closed))]


def indicated(today: date) -> list[dict]:
    """What US companies paid over the next 12 months, from the same day in each of the 8 years before, against the last
    12 months' sum and facts.indicated: the miss as a share of that sum (at most 3)."""
    from stockreport.research import facts
    reits = {c for c, t in pd.read_csv(DATA / "research" / "members_us.csv.gz", dtype={"code": str})[["code", "type"]].values if t == "reit"}
    rows = []
    for path in (DATA / "research" / "us").glob("*/dividends.csv.gz"):
        divs = pd.read_csv(path, dtype={"code": str, "ex_date": str})
        for y in range(1, 9):
            now = today - timedelta(days=365 * y)
            within = lambda a, b: divs.loc[(divs["ex_date"] > str(a)) & (divs["ex_date"] <= str(b)), "dps"].sum()
            last, ahead = within(now - timedelta(days=365), now), within(now, now + timedelta(days=365))
            rate = facts.indicated(divs[divs["ex_date"] <= str(now)], now)
            if last > 0 and rate is not None:
                rows.append((path.parent.name in reits, abs(last - ahead) / last, abs(rate - ahead) / last))
    t = pd.DataFrame(rows, columns=["reit", "last 12 months", "indicated"])
    return [{"companies": name, "company-years": len(x), "forecast": col, "median miss": x[col].median(), "mean miss": x[col].clip(upper=3).mean()}
            for name, x in (("US", t), ("US REITs", t[t["reit"]])) for col in t.columns[1:]]


def ratios(t: pd.DataFrame, step: str, market: str) -> list[dict]:
    """The value-weighted value over price of a market's members (market.worth's sum), by form and, in HK, by home."""
    t = t[t["ratio"].notna() & t["mcap"].notna()]
    groups = {"non-financial": ~t["financial"].astype(bool), "financial": t["financial"].astype(bool)}
    if market == "hk":
        groups |= {"non-financial, China-based": ~t["financial"].astype(bool) & t["china"].astype(bool),
                   "non-financial, other": ~t["financial"].astype(bool) & ~t["china"].astype(bool)}
    return [{"market": market, "step": step, "group": name, "valued": int(sel.sum()),
             "value over price": round(float((t.loc[sel, "ratio"] * t.loc[sel, "mcap"]).sum() / t.loc[sel, "mcap"].sum()), 3),
             "median": round(float(t.loc[sel, "ratio"].median()), 3)} for name, sel in groups.items() if sel.sum()]


def members(market: str, today: date) -> pd.DataFrame:
    """Stage 47 (e): the members valued by the rules before this stage (the main checkout's saved table, read only), then
    with each change added in turn: the forecast years and the fade; the margins held from year 5; the reinvestment
    rule. Then the rate at Damodaran's lowest and highest measure of the premium (a sensitivity: the rate is never
    solved from prices) and nothing else moved; in Hong Kong also the currency: CNY reporters (its China-based
    members, mostly) at the HKD riskless rate, the currency they are priced in, with stable growth on it."""
    out, saved = [], Path(ROOT).parents[2] / "data" / "research" / f"members_{market}.csv.gz"  # the main checkout's
    if ROOT.parent.name == "worktrees" and saved.exists():
        out += ratios(pd.read_csv(saved, dtype={"code": str}), "before stage 47 (main checkout, " + pd.read_csv(saved, nrows=1)["snapshot"].iloc[0] + ")", market)
    held, rule, mature = fade.HELD, value.released, damodaran.mature
    steps = [("forecast years and fade", 10 ** 3, False, None), ("+ margins held from year 5", held, False, None),
             ("+ reinvestment (all of stage 47)", held, True, None), ("rate: his lowest premium", held, True, "low"),
             ("rate: his highest premium", held, True, "high")] + \
        ([("currency: CNY reporters at the HKD riskless rate", held, True, "hkd")] if market == "hk" else [])
    markets.SAVED, riskless = None, value.riskless
    try:
        for name, h, own, premium in steps:
            fade.HELD, value.released = h, rule if own else (lambda f: None)
            damodaran.mature = (lambda: mature() | {"erp": mature()[premium]}) if premium in ("low", "high") else mature
            value.riskless = (lambda cur: riskless("HKD" if cur == "CNY" else cur)) if premium == "hkd" else riskless
            markets.values.cache_clear()
            out += ratios(markets.values(market, today), name, market)
    finally:
        fade.HELD, value.released, damodaran.mature, value.riskless = held, rule, mature, riskless
    return pd.DataFrame(out)


def split() -> pd.DataFrame:
    """Stage 47 (a): Yahoo's revenue stops at the second fiscal year and Nasdaq's EPS goes on. Where Eastmoney gives
    three years of both (the bench's frozen CN and HK sheets), the third year's revenue growth from the first two
    years' revenue and all three years' EPS, by each rule, against the analysts' own; log errors."""
    rows = []
    for m in ("cn", "hk"):
        for path in sorted((ROOT / "data/backtest/bench/frozen/research" / m).glob("*/facts.json")):
            c = json.loads(path.read_text()).get("consensus") or {}
            r, e = c.get("revenue") or {}, c.get("eps") or {}
            ys = sorted(set(r) & set(e))[:3]
            if len(ys) == 3 and min(r[y] or 0 for y in ys) > 0 and min(e[y] or 0 for y in ys) > 0:
                rows.append({"market": m, **{f"r{i}": r[y] for i, y in enumerate(ys, 1)}, **{f"e{i}": e[y] for i, y in enumerate(ys, 1)}})
    d = pd.DataFrame(rows)
    gr2, ge2, ge3, gr3 = (np.log(d[a] / d[b]) for a, b in (("r2", "r1"), ("e2", "e1"), ("e3", "e2"), ("r3", "r2")))
    share = np.where(np.abs(ge2) > 0.01, gr2 / ge2, 1.0)
    stable = d["market"].map({m: gr.economy(gr.AREA[m])["ahead"] for m in ("cn", "hk")})
    step = np.log1p(np.expm1(gr2) + (stable - np.expm1(gr2)) / 8)  # F1's first step: two years forecast, 8 to year 10
    rules = {"net margin held: revenue grows as the profit does": ge3,
             "the year before's split of profit growth kept (revenue's share in 0-1)": np.clip(share, 0, 1) * ge3,
             "the year before's revenue growth": gr2,
             "the fade's step from the last revenue year (F1)": step,
             "the fade's step, no faster than the profit (chosen)": np.minimum(ge3, step)}
    fast, moving = gr2 > 0.25, np.abs(ge2 - gr2) > 0.10
    out = []
    for name, x in rules.items():
        e = x - gr3
        out.append({"rule": name, "companies": len(d), "median |error|": np.median(np.abs(e)), "90th pct": np.quantile(np.abs(e), 0.9),
                    "median error": np.median(e), f"fast growers ({int(fast.sum())}) median": np.median(np.abs(e[fast])),
                    "fast mean": np.mean(np.abs(e[fast])), f"margin moving ({int(moving.sum())}) median": np.median(np.abs(e[moving]))})
    return pd.DataFrame(out)


def main(argv: list[str]) -> None:
    cmd = argv[0] if argv else ""
    if cmd == "fade":
        print(md(pd.concat([fade_table(m) for m in ("cn", "us", "hk")])))
    elif cmd == "persist":
        for area in ("USA", "CHN"):
            for side, by_spell in gr.persistence(area).items():
                for n, kept in enumerate(by_spell, 1):
                    print(area, side, f"{n} years", [round(x, 2) for x in kept])
        print(md(persist()))
    elif cmd == "margins":
        print(md(pd.concat([margins(m, side) for side in ("above", "below") for m in ("cn", "us", "hk")])))
        for m in ("cn", "us", "hk"):  # the shares the forecast reads today (stage 37), every gap of each size, for comparison
            f = fade.margin_fade(m)
            for side in ("above", "below"):
                print(m, side, "general by year", [round(x, 2) for x in f[side]["general"]], "then", round(f[side]["rate"], 3), "a year")
    elif cmd == "reinvest":
        print(md(reinvest()))
    elif cmd == "invested":
        had = {m: records(m) for m in ("cn", "us", "hk")}
        print(md(pd.DataFrame([r for m, t in had.items() for r in invested(m, t)])))
        print(md(pd.DataFrame([r for m, t in had.items() for low, high in
                               ((0.03, np.inf), (0.0, 0.03), (-np.inf, 0.0)) for r in investing(m, t, low, high)])))
    elif cmd == "dividends":
        print(md(pd.DataFrame([r for m in ("cn", "us", "hk") for r in dividends(m, date.today())])))
        print(md(pd.DataFrame(indicated(date.today()))))
    elif cmd == "split":
        print(md(split(), 3))
    elif cmd == "members":
        which = [argv[argv.index("--market") + 1]] if "--market" in argv else ["us", "cn", "hk"]
        print(md(pd.concat([members(m, date.today()) for m in which])))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
