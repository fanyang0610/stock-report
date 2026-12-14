"""Stage 38: one growth model for every company valued by a DCF (PLAN.md "Forecast"; measured by backtest/growth.py,
BACKTEST.md section 37). Past company-years stand in for a company's future, weighted by how close they were to it when
their paths began, with no size or growth bands, so nothing steps at a line.
- The history: every company-year with the year before it and the next 10 (HK, whose tables start in 2015: 7), its own
  year-by-year revenue growth, no fitted distribution. US: SEC's frames (dead filers kept; a filer whose number changed,
  Google in 2015, reads as bought); CN: today's listings and the A-shares delisted from 2012; HK: today's listings,
  survivors only. A company's windows overlap, so they aren't independent cases.
- Today's money: revenue as a share of nominal GDP that year, times today's GDP, and growth above that year's nominal
  GDP growth, plus the growth forecast for the next years (fetch/gdp.py). The GDP is the one of the table's currency
  (the US's for the US table, foreign companies with US listings too; China's for CN's and HK's), not of where each
  company sells: a limit. Nominal GDP rather than prices: prices alone would carry China's fast real growth of the 2010s
  into a valuation at today's yields.
- Distance: the gap in log revenue and SPEED times the gap in log growth over GDP. A window's weight falls from 1 at no
  distance to 0 at the reach (1 - d2), the reach being the one that gives COMPANIES effective companies (Kish: the
  squared sum of the weights over the sum of their squares). A company counts once: its windows share the weight of its
  closest one.
- Size: at most REACH times larger or smaller, so a thin group isn't filled with much smaller companies' growth. Where
  that gives under COMPANIES, growth no longer narrows it: every company of that size counts (`thin`, said on the page).
  Where fewer than FLOOR companies are that close in size, the reach goes to the FLOOR nearest: the largest ones.
- Limits (limits): no path outgrows the fastest company of that size or larger over the same years, nor the largest
  share of world output a filer has reached.
- Failure: a company that stopped reporting after its revenue fell below half its peak. One that stopped with its
  revenue intact was most likely bought: its outcome is unknown and it is left out."""

from datetime import date
from functools import lru_cache

import numpy as np
import pandas as pd

from stockreport.config import CONFIG, DATA
from stockreport.fetch import gdp
from stockreport.research import damodaran, dcf, fade, sheet

AREA = {"us": "USA", "cn": "CHN", "hk": "CHN"}  # the economy of each table's currency
COMPANIES = 100  # effective companies: 60 predicts worse; 100, 200 and 400 about as well as each other
SPEED = 5.0  # a 20% gap in growth counts as a 2.5-fold gap in size: 2 to 10 predict as well; size or growth alone worse
REACH = 3.0  # nine in ten mid-sized companies take theirs from within 1.6 (CN) to 3.4 (HK) times their size without it;
# it isn't there to predict better (it doesn't), but so a thin group isn't filled with much smaller companies' growth
FLOOR = 10  # Damodaran's floor for an average (damodaran.MIN_FIRMS)
STARTS = 3  # start years a window length needs: one start year is one episode (HK's 7 years)
FAULT = 20.0  # one year's revenue 20 times the last (or a twentieth): a unit error or a reverse merger, not a growth path
UNITS = 1e-3  # a filer's profit and equity both under this share of its revenue: its revenue is in the wrong units
FIN_SIC, HEALTH_PLANS = (6000, 6499), 6324  # finance and insurance, as universe.FIN_SIC; hospital and medical plans
LARGE = 1e9  # revenue in today's money (dollars, yuan) a company-year needs to say how growth fades: the members' sizes
MIN_GAP, SPELLS = fade.MIN_GAP, 5  # 3 points over the economy's growth: smaller gaps are noise; the years a spell counts
FALLEN = 0.5  # stopped reporting at under half its peak revenue: failed (else most likely bought)


def financials(market: str) -> set[str]:
    """The banks, insurers, brokers and other lenders, which no DCF values (their revenue carries investment gains:
    Prudential's, Ping An's); as Theising, Wied and Ziggel (2022) leave them out of their sales growth classes. US: SEC's
    SIC codes 6000-6499 but the health insurers', who are valued by a DCF (known for every filer of $1bn or more, 74% of
    all); CN: the last 申万 class, bank or other financial (dead companies too); HK, whose tables carry none: the
    screening's 金融 sector and Damodaran's Financials (his list alone lacks the A+H lines and HSBC; Prudential is on
    neither, so it stays)."""
    if market == "us":
        t = pd.read_csv(DATA / "history" / "us_sic.csv.gz", dtype={"code": str})
        return set(t.loc[t["sic"].between(*FIN_SIC) & (t["sic"] != HEALTH_PLANS), "code"])
    if market == "cn":
        t = pd.read_csv(DATA / "history" / "cn_sw.csv.gz", dtype=str).sort_values("start").drop_duplicates("code", keep="last")
        return set(t.loc[t["sw"].str[:2].isin(["48", "49"]), "code"])
    s, c = sheet.snapshot("hk", date.max), damodaran.load("companies")
    return set(s.loc[(s["sector"] == "金融") | s["financial"].astype(bool), "code"] if len(s) else []) | \
        set(c.loc[(c["market"] == "hk") & (c["sector"] == "Financials"), "code"])


def panel(market: str) -> pd.DataFrame:
    """Revenue per company and fiscal year: complete years only, without financials, each company once (a row equal to
    another's in every year is its other line: HK's RMB counters, 80700 for 00700, and share classes). The US from
    SEC's frames (2009 on, dead filers kept), without the filers whose revenue is in the wrong units (both profit and
    equity reported under UNITS of it: Tigo Energy's $81m is tagged as $81bn in every year, so no jump shows it)."""
    if market != "us":
        p = fade.complete(fade.revenue_table(market))
    else:
        t = pd.read_csv(DATA / "history" / "us_frames.csv.gz", dtype={"cik": str})
        t = t.assign(cik=t["cik"].str.removesuffix(".0"))
        tiny = (t[["ni", "equity"]].abs().lt(UNITS * t["revenue"], axis=0) & (t[["ni", "equity"]] != 0)).all(axis=1)
        t = t[~t["cik"].isin(t.loc[tiny, "cik"])].drop_duplicates(["cik", "year"], keep="last")
        p = t.pivot(index="cik", columns="year", values="revenue").sort_index(axis=1)
        p.columns = [str(c) for c in p.columns]
        p = fade.complete(p)
    p = p[~p.duplicated()]  # first: a bank's other line isn't on the lists its main one is
    return p[~p.index.isin(financials(market))]


@lru_cache(maxsize=4)
def economy(area: str) -> dict:
    """An area's nominal GDP by year, today's year (the one after the last actual) and the average growth forecast for
    the years after it."""
    t = gdp.load()
    t = t[t["area"] == area].sort_values("year")
    level, now, last = dict(zip(t["year"], t["gdp"])), int(t.loc[~t["forecast"], "year"].max()) + 1, int(t["year"].max())
    if last <= now:  # config.toml's Outlook is years old, or starts more than a year after the World Bank's figures
        raise RuntimeError(f"GDP ({area}): the World Bank's figures end in {now - 1} and {CONFIG['gdp']['source']} in config.toml "
                           f"gives growth to {last}, at least {now + 1} needed: update config.toml")
    return {"level": level, "now": now, "ahead": float((level[last] / level[now]) ** (1 / (last - now)) - 1)}


def level(e: dict, year: int) -> float:
    """GDP in a year, past the forecasts at their average growth."""
    last = max(e["level"])
    return e["level"][year] if year <= last else e["level"][last] * (1 + e["ahead"]) ** (year - last)


@lru_cache(maxsize=3)
def windows(market: str) -> dict:
    """Every usable window: log revenue at its start in today's money, that year's log growth over GDP, its growth by
    year in today's nominal terms (NaN past its data), whether it failed and the company."""
    p, e = panel(market), economy(AREA[market])
    cols = list(p.columns)
    h = min(dcf.YEARS, len(cols) - 1 - STARTS)
    share = p.where(p > 0).div(pd.Series({c: e["level"][int(c)] for c in cols}), axis=1)
    out = {"size": [], "pace": [], "growth": [], "failed": [], "code": []}
    for i in range(1, len(cols) - h):
        ok = share[cols[i - 1]].notna() & share[cols[i]].notna()
        raw, rel = (x.loc[ok, cols[i - 1:i + h + 1]].to_numpy() for x in (p.where(p > 0), share))
        every, r = raw[:, 1:] / raw[:, :-1], raw[:, 1:]
        seen = ~np.isnan(r)
        ended = ~seen.all(axis=1)
        gap = (np.diff(seen.astype(int), axis=1) > 0).any(axis=1)  # a hole, then figures again
        fault = np.nanmax(np.maximum(every, 1 / every), axis=1, initial=1.0) >= FAULT
        last = np.array([x[~np.isnan(x)][-1] for x in r])
        failed = ended & (last < FALLEN * np.nanmax(r, axis=1))
        keep = ~gap & ~fault & (~ended | failed)  # stopped with its revenue intact: most likely bought, outcome unknown
        grown = rel[:, 2:] / rel[:, 1:-1] * (1 + e["ahead"]) - 1
        out["size"].append(np.log(rel[:, 1] * e["level"][e["now"]])[keep])
        out["pace"].append(np.log(rel[:, 1] / rel[:, 0])[keep])
        out["growth"].append(np.hstack([grown, np.full((len(grown), dcf.YEARS - h), np.nan)])[keep])
        out["failed"].append(failed[keep])
        out["code"].append(share.index[ok].to_numpy()[keep])
    return {k: np.concatenate(v) for k, v in out.items()} | {"years": h, "starts": (int(cols[1]), int(cols[len(cols) - h - 1]))}


@lru_cache(maxsize=3)
def records(market: str) -> list[dict]:
    """For each number of years, every company-year with that many years of figures: log revenue at the start in
    today's money, the growth over GDP since (a multiple) and the company. Those later bought count too: how fast they
    grew is known."""
    p, e = panel(market), economy(AREA[market])
    cols, p = list(p.columns), p.where(p > 0)
    share = p.div(pd.Series({c: e["level"][int(c)] for c in cols}), axis=1).to_numpy()
    step = p.to_numpy()[:, 1:] / p.to_numpy()[:, :-1]
    sound = np.isfinite(step) & (np.maximum(step, 1 / step) < FAULT)  # no hole and no fault that year
    out = []
    for t in range(1, dcf.YEARS + 1):
        size, grew, code = [], [], []
        for i in range(len(cols) - t):
            ok = sound[:, i:i + t].all(axis=1)
            size.append(np.log(share[ok, i] * e["level"][e["now"]]))
            grew.append(share[ok, i + t] / share[ok, i])
            code.append(p.index.to_numpy()[ok])
        out.append({"size": np.concatenate(size), "grew": np.concatenate(grew), "code": np.concatenate(code)} if size else
                   {"size": np.array([]), "grew": np.array([]), "code": np.array([])})
    return out


@lru_cache(maxsize=2)
def gaps(market: str) -> pd.DataFrame:
    """A large company's growth over its economy's in a year (`gap`, log), how many years running it had been MIN_GAP or
    more on that side (`spell`, to SPELLS), and its growth over GDP in each of the next years (t1, t2...): the years
    after a forecast's. Survivors, as the path describes them (the failures are in the comparable paths); a company-year
    whose spell began before the table does is left out."""
    p, e = panel(market), economy(AREA[market])
    cols, p = list(p.columns), p.where(p > 0)
    h = min(dcf.YEARS - 2, len(cols) - 1 - STARTS)  # two forecast years at the least
    size = p.div(pd.Series({c: e["level"][int(c)] for c in cols}), axis=1) * e["level"][e["now"]]
    over = np.log(size).diff(axis=1)
    over, out = over.where(over.abs() < np.log(FAULT)), []
    for i in range(1, len(cols) - h):
        x, later = over[cols[i]].where(size[cols[i]] >= LARGE), over[cols[i + 1:i + h + 1]].set_axis([f"t{t}" for t in range(1, h + 1)], axis=1)
        side, run, spell = np.sign(x), x.abs() >= MIN_GAP, (x.abs() >= MIN_GAP).astype(int)
        for b in range(1, SPELLS):
            run = run & ((over[cols[i - b]] * side >= MIN_GAP) if i - b >= 1 else True)
            spell = spell + (run if i - b >= 1 else run * SPELLS)  # past the table's start: unknown, over SPELLS
        ok = x.abs().ge(MIN_GAP) & later.notna().all(axis=1) & spell.le(SPELLS)
        out.append(pd.DataFrame({"code": p.index, "start": cols[i], "gap": x, "spell": spell}).join(later)[ok])
    return pd.concat(out, ignore_index=True)


def shares(d: pd.DataFrame) -> list[float]:
    """The share of the gap left in each later year: the median company's growth over GDP then, over the median gap."""
    ts = [c for c in d if c.startswith("t")]
    return fade.pav([float(min(max(d[t].median() / d["gap"].median(), 0.0), 1.0)) for t in ts])


@lru_cache(maxsize=2)
def persistence(area: str) -> dict:
    """How growth above (and below) the economy's fades after a forecast's last year (stage 51; backtest/forecast.py
    `persist`): {side: [the shares of the gap kept 1, 2... years on] for 1 to SPELLS years it has lasted}. As the
    margin's (fade.margin_fade), how long it has lasted says how much of it stays. By economy, on its longest table
    (CN's for HK's companies too, whose own starts in 2015); a spell with under COMPANIES companies takes the shorter
    one's."""
    d, out = gaps(next(m for m in ("us", "cn") if AREA[m] == area)), {}
    for side, part in (("above", d[d["gap"] > 0]), ("below", d[d["gap"] < 0])):
        rows = []
        for n in range(1, SPELLS + 1):
            g = part[part["spell"] == n]
            rows.append(shares(g) if g["code"].nunique() >= COMPANIES or not rows else rows[-1])
        out[side] = rows
    return out


def spell(area: str, revenue: dict[int, float], last: int) -> int:
    """How many fiscal years running, to `last`, revenue grew MIN_GAP or more faster (or slower) than the economy, at
    least 1 and at most SPELLS: forecast and reported years alike."""
    e, n, side = economy(area), 0, 0
    for y in range(last, last - SPELLS, -1):
        a, b = revenue.get(y - 1), revenue.get(y)
        if not a or not b or a <= 0 or b <= 0:
            break
        x = np.log(b / a) - np.log(level(e, y) / level(e, y - 1))
        side = side or np.sign(x)
        if x * side < MIN_GAP:
            break
        n += 1
    return max(n, 1)


@lru_cache(maxsize=1)
def top_share() -> float:
    """The largest share of world output a company on file has had: a US filer's revenue over world GDP that year
    (Walmart, 0.67% in fiscal 2009; SEC's frames and the World Bank). General Motors' in 1965 was larger (about 1.04%)
    by a search result's reading of Fortune's archive, which couldn't be opened: not used, so this is stricter than the
    true record. It holds only those close to it (Amazon, 0.61% in 2025)."""
    world = economy("WLD")["level"]
    return max(float(x.max()) / world[int(y)] for y, x in panel("us").items())


def limits(market: str, size: float, ahead: int = 0, usd: float | None = None) -> np.ndarray:
    """The most a path may multiply revenue by after each year, in today's nominal terms, from a size (log, today's
    money): what the fastest company of that size or larger did over those years (fewer than FLOOR companies that
    large: the FLOOR largest), never less than over fewer years; and, with its revenue in US dollars `ahead` years from
    now (`usd`), the largest share of world output on file."""
    g, best, out = economy(AREA[market])["ahead"], 0.0, []
    for t, r in enumerate(records(market), 1):
        if len(r["size"]):
            largest = np.sort(pd.Series(r["size"]).groupby(r["code"]).max().to_numpy())[::-1]
            floor = min(size, largest[min(FLOOR, len(largest)) - 1])
            best = max(best, float(r["grew"][r["size"] >= floor].max()))
        out.append(best * (1 + g) ** t)
    if usd:
        world = economy("WLD")
        out = [min(x, top_share() * level(world, world["now"] + ahead + t) / usd) for t, x in enumerate(out, 1)]
    return np.array(out)


def weigh(size: np.ndarray, pace: np.ndarray | None, code: np.ndarray) -> tuple[np.ndarray, float]:
    """Each window's weight (they sum to 1) from its gaps in log size and log growth (None: size alone), and the
    effective number of companies."""
    _, who = np.unique(code, return_inverse=True)
    n = who.max() + 1
    nearest = np.full(n, np.inf)
    np.minimum.at(nearest, who, np.abs(size))
    nearest = np.sort(nearest)  # a weight is 0 at the reach, so for FLOOR companies to count it ends at the next one
    wide = max(float(np.log(REACH)), float(nearest[FLOOR]) if n > FLOOR else float(nearest[-1]) * 1.25)

    def at(reach: float) -> tuple[np.ndarray, float]:
        d2 = (size / min(reach, wide)) ** 2 + (0.0 if pace is None else (SPEED * pace / reach) ** 2)
        k, top = np.maximum(1 - d2, 0.0), np.zeros(n)
        np.maximum.at(top, who, k)
        total = np.bincount(who, k, n)
        w = k * top[who] / np.where(total > 0, total, 1.0)[who]
        return w, float(top.sum() ** 2 / (top ** 2).sum()) if top.any() else 0.0

    low, high = np.log(1e-4), np.log(1e4)  # at 1e4 every company within the size reach counts, whatever its growth
    if at(float(np.exp(high)))[1] > COMPANIES:
        for _ in range(40):
            mid = (low + high) / 2
            low, high = (mid, high) if at(float(np.exp(mid)))[1] < COMPANIES else (low, mid)
    w, effective = at(float(np.exp(high)))
    return w / w.sum(), effective


def group(market: str, revenue: float | None, growth: float | None, ahead: int = 0, usd: float | None = None) -> dict | None:
    """The comparable windows for a company whose paths start `ahead` years from now, at `revenue` (the table's
    currency, that year's money; `usd`: in US dollars) and growing at `growth` that year (None: matched on size alone):
    their growth by year within the limits, their weights, and what the page says of them. `central`: the growth by
    year of the mean revenue of those that didn't fail (the paths are centred on the company's own forecast
    around it: comparables.filled); `most`: the limits by year. None without revenue (or a rate for its currency)."""
    if not revenue or not np.isfinite(revenue) or revenue <= 0:
        return None
    w, e = windows(market), economy(AREA[market])
    then, before = level(e, e["now"] + ahead), level(e, e["now"] + ahead - 1)  # the year its growth is for, as the history's
    size = float(np.log(revenue / (then / e["level"][e["now"]])))
    pace = None if growth is None or not growth > -1 else w["pace"] - np.log((1 + growth) / (then / before))
    weight, effective = weigh(w["size"] - size, pace, w["code"])
    on = weight > 0
    weight, failed, rows = weight[on], w["failed"][on], w["growth"][on]
    grown, most = np.cumprod(1 + rows, axis=1), limits(market, size, ahead, usd)
    held = np.minimum(grown, most)
    rows = held / np.hstack([np.ones((len(held), 1)), held[:, :-1]]) - 1
    lived = ~failed
    mean = (weight[lived] @ held[lived][:, :w["years"]]) / weight[lived].sum() if lived.any() else np.ones(w["years"])
    sizes, used = np.exp(w["size"][on] - size), min(w["years"], dcf.YEARS - ahead)  # the path's years to year 10
    return {"market": market, "growth": rows, "failed": failed, "weight": weight, "firms": len(np.unique(w["code"][on])), "windows": int(on.sum()),
            "effective": effective, "thin": effective < COMPANIES - 1, "smallest": float(sizes.min()), "largest": float(sizes.max()),
            "larger": larger(market, size), "years": w["years"], "starts": w["starts"], "failed_share": float(weight[failed].sum()),
            "limit": float(most[used - 1]),
            "limited": float(weight[(grown[:, :used] > most[:used] * (1 + 1e-9)).any(axis=1) & lived].sum()),
            "central": list(mean / np.concatenate([[1.0], mean[:-1]]) - 1), "most": [float(x) for x in most]}


BOOK_YEARS = 5  # the growth window of financials' books


@lru_cache(maxsize=3)
def books(market: str) -> dict:
    """How a financial's book grows (stage 39): with its economy's growth ahead (`base`), whatever its size, and `half`,
    half the range between the quartiles of how far financials' books outgrew their economy over BOOK_YEARS (each
    company's median window; the scenarios'). The history sets no rate by size: over nominal GDP the US's largest
    third grew -1.3% a year and the smallest 7.4% (equity, SEC's frames, dead filers kept), and CN's largest third
    7.1% and the smallest 3.8% (total assets; today's companies, over its credit boom). It isn't their revenue's
    growth either, which the size fifth's rate used until stage 39 was. The years' growth over GDP isn't added to the
    growth ahead: the largest would then outgrow their economy."""
    h, level_ = DATA / "history", economy(AREA[market])
    if market == "us":
        t = pd.read_csv(h / "us_frames.csv.gz", dtype={"cik": str}, usecols=["cik", "year", "equity"])
        t = t.assign(code=t["cik"].str.removesuffix(".0"), size=t["equity"])
    elif market == "cn":
        t = pd.read_csv(h / "cn_deduct.csv.gz", dtype={"code": str}, usecols=["code", "period", "assets"])
        t = t[t["period"].str.endswith("12-31")].assign(year=lambda d: d["period"].str[:4], size=lambda d: d["assets"])
    else:
        t = pd.read_csv(h / "hk_results.csv.gz", dtype={"code": str}, usecols=["code", "period", "date_type", "assets"])
        t = t[t["date_type"] == 1].assign(year=lambda d: d["period"].str[:4], size=lambda d: d["assets"])
    p = t.drop_duplicates(["code", "year"], keep="last").pivot(index="code", columns="year", values="size")
    p.columns = [int(c) for c in p.columns]
    p, gdp_, rows = p[p.index.isin(financials(market))], level_["level"], []
    for y in p.columns:
        if {y + BOOK_YEARS} <= set(p.columns) and {y, y + BOOK_YEARS} <= set(gdp_):
            a, b = p[y], p[y + BOOK_YEARS]
            ok = (a > 0) & (b > 0)
            rows.append((b[ok] / a[ok]) ** (1 / BOOK_YEARS) - (gdp_[y + BOOK_YEARS] / gdp_[y]) ** (1 / BOOK_YEARS))
    over = pd.concat(rows) if rows else pd.Series(dtype=float)
    over = over[over.abs() < 1].groupby(level=0).median()  # a company counts once; a doubling a year is a fault
    return {"base": level_["ahead"], "half": float(over.quantile(0.75) - over.quantile(0.25)) / 2 if len(over) >= FLOOR else 0.0}


def larger(market: str, size: float) -> int:
    """How many companies in the windows were this large or larger at a start."""
    w = windows(market)
    return len(np.unique(w["code"][w["size"] >= size]))


def share_at_least(c: dict | None, rate: float | None, years: int = 5) -> float | None:
    """The weight of the comparable companies whose revenue grew `rate` a year or more over `years` (a failed one
    didn't): the base rate (Mauboussin and Callahan) over the same companies as the value."""
    if c is None or rate is None:
        return None
    grown = np.prod(1 + c["growth"][:, :years], axis=1)
    return float(c["weight"] @ (~c["failed"] & (grown >= (1 + rate) ** years)))
