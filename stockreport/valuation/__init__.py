"""What a company is worth today, what its share will cost in twelve months and its rating: one function (`valued`) for
the daily lists and the company report. docs/PLAN.md, "The method", has the sources and the measurements.

- Three estimates of today's value. What the market usually pays for the company (multiples): its sales, book value and
  profit at its own average multiples of the last six month ends, averaged into one, less what its industry's multiples have
  done since. The cash it can pay out (cash.py). And today's price itself.
- The strength of the business (quality and momentum) moves the first two by up to TILT.
- The value is their weighted average: about a third each at the middle company, more on today's price where the other two
  disagree or the company's multiples jump about. A company without one of them has the average of the others.
- The target is today's price, a normal year (NORMAL, dividends in) and a third of the gap between value and price, less
  the year's dividend: a price finds its value in about three years, not in one.
- The rating by that return beside a normal year's: BAND or more above it 买入, BAND or more below it with a target no higher
  than the price 卖出, else 持有. So a value below the price always comes with a return below a normal year's, no 买入 has a
  value below the price and no 卖出 a target above it.
- A company no analyst forecasts is rated, but isn't `covered`: it has no place in the lists."""

import logging
import math
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from functools import partial
from pathlib import Path

import numpy as np
import pandas as pd

from stockreport.config import CONFIG, DATA
from stockreport.fetch import write
from stockreport.valuation import cash, company, dated
from stockreport.valuation.company import MONTHS, QUOTE

log = logging.getLogger(__name__)
SAVED = DATA / "valuation"
NORMAL = 0.075  # what shares return in a normal year, dividends in: J.P. Morgan's forecast of October 2026 for the world's and the US's over 10 to 15 years
CLOSES = 1 / 3  # of the gap between value and price, in a year: Morningstar's prices meet their values in about three
BAND = 0.05  # points around a normal year within which a rating is 持有, as Chinese brokers' around the index
BUY, SELL = NORMAL + BAND, NORMAL - BAND
COMES = 0.5  # of the growth analysts forecast, in profit and in sales: a little under half has come (Hong Kong's dated forecasts, 2017 to 2025)
BOOMS = (0.125, 0.25)  # of the profit, gone one and two years after a full boom (China's yearly accounts since 2009, in every period)
TILT = 0.15  # how far the strongest and the weakest business move the two estimates
NOISE = 0.20  # each estimate's own error, in logs, at a company whose multiples move as the market's middle one's
PRICED = 1.5  # today's price's error squared, in that error's: with it the price counts for about a third at the middle company
FEW = 5  # companies at which an industry's own move and the whole market's count alike
LEAST = {"buy": CONFIG["lists"]["names"] + CONFIG["lists"]["bench"], "sell": CONFIG["lists"]["names"]}  # a list and its next in line
SIDES = ["multiple", "cash", "today"]
PAID = ("sales", "book", "profit")  # what the usual multiple is read from
SCORES = ["f_quality", "mom_12_1", "ret_6m", "p_sue", "p_pg", "p_rg", "p_rev", "vol_1y"]
ROW = ["market", "code", "name", "price", "mcap", "industry", "sector", "revenue_ttm", "np_ttm", "eps_ttm", "sps_ttm", "eps_e1",
       "eps_e2", "eps_e3", "e1_year", "analysts", "dps_ttm", "dps_next", "rev_growth", "report_currency", "period", "snapshot", *SCORES]


def snapshots(today: date) -> pd.DataFrame:
    """The members of the three markets on their latest snapshots, by market:code."""
    parts = []
    for m in QUOTE:
        days = [d for d in sorted((DATA / "snapshots").glob(f"*/{m}.csv.gz")) if d.parent.name <= today.isoformat()]
        if days:
            s = pd.read_csv(days[-1], dtype={"code": str, "e1_year": str}, low_memory=False).drop_duplicates("code")
            own = {"market": m, "snapshot": days[-1].parent.name, "report_currency": s.get("report_currency", s.get("currency"))}
            parts.append(s.reindex(columns=ROW).assign(**own).set_index(m + ":" + s["code"]))
    return pd.concat(parts)


def issuers(r: pd.DataFrame) -> pd.Series:
    """One label per company: its lines in every market have the same issuer number in the official listings. A US and a Hong
    Kong line were once paired by alike accounts, which paired nine strangers (Domino's with 三花智控's Hong Kong line)."""
    path = DATA / "research" / "listings.csv.gz"
    known = pd.read_csv(path, dtype=str).drop_duplicates(["market", "code"]) if path.exists() else pd.DataFrame(columns=["market", "code", "org_code"])
    known = known.set_index(known["market"] + ":" + known["code"])["org_code"]
    return known.reindex(r.index).fillna(pd.Series(r.index, r.index))


def forecasts(r: pd.DataFrame, today: date, only: str | None = None) -> dict[str, dict]:
    """Each company's forecast (`only`: one line's), one for all its lines. In China and Hong Kong the middle of its brokers' recent
    ones (dated.read), of the line more brokers write on; where none is recent, nothing for a company listed in China alone, whose
    average is the same reports with the old ones in it, and else Yahoo's average, as in the US, of the line more analysts
    follow. (As many: the first by market and code, whatever the rows' order, or a list and a report could take different lines.)"""
    fx, label = company.currencies(), issuers(r)
    r = r if only is None else r[label == label[only]]
    out = {k: company.forecast(x, fx) for k, x in zip(r.index, r.to_dict("records"))}
    said = {k: dated.read(m, c, fx, pd.Timestamp(today)) for k, m, c in zip(r.index, r["market"], r["code"]) if m != "us"}
    for _, g in r.groupby(label.reindex(r.index)):
        lines = sorted(g.index)
        average = out[max(lines, key=lambda k: (bool(out[k]), out[k].get("analysts") or 0))]
        recent = max((said[k] for k in lines if said.get(k)), key=lambda x: x["analysts"], default=None)
        none = (g["market"] == "cn").all() and any(said[k] is not None for k in lines)
        out |= dict.fromkeys(lines, dated.instead(recent, average) if recent else {} if none else average)
    return out


def _inputs(job: tuple) -> dict:
    return company.inputs(*job)


def rows(r: pd.DataFrame, found: dict[str, dict], today: date, run=map) -> pd.DataFrame:
    """What the rules read of each line (company.inputs), with one boom for all the lines of a company, and what it can be expected
    to earn (expected)."""
    fx, day = company.currencies(), pd.Timestamp(today)
    out = pd.DataFrame(list(run(_inputs, [(x, found[k], fx, day) for k, x in zip(r.index, r.to_dict("records"))])), r.index)
    booms = out.reindex(columns=[f"boom{i}" for i in range(MONTHS + 1)]).astype(float)
    return expected(out.assign(**booms.groupby(issuers(r)).transform("mean")))


def gathered(market: str, r: pd.DataFrame, today: date) -> pd.DataFrame:
    """The market's rows with everything `valued` reads. A company whose tables can't be read is left out."""
    found, label = forecasts(r, today), issuers(r)
    with ProcessPoolExecutor(8) as pool:  # with its companies' lines in the other markets, for their one boom
        t = rows(r[label.isin(label[r["market"] == market])], found, today, partial(pool.map, chunksize=40))
    r = r[r["market"] == market]
    t = t.reindex(r.index)
    closes = pd.DataFrame(dict(t.pop("closes"))).sort_index()
    t = r.drop(columns="analysts").join(t)
    returns = monthly(closes)
    size = (closes / closes.ffill().iloc[-1] * t["cap0"]).shift(1)
    whole = (returns * size).sum(axis=1) / size.where(returns.notna()).sum(axis=1)
    SAVED.mkdir(parents=True, exist_ok=True)
    whole.to_csv(SAVED / f"{market}_market.csv")  # for the beta of a company outside the market's members
    t["volatility"], t["beta"] = risk(returns, whole)
    return t


def ours(base, said, lost):
    """What to count on where analysts forecast `said` and the last twelve months brought `base`: those, half the growth forecast
    (COMES; a fall in full), and less the part `lost` of the profit both agree on, what a boom loses again (BOOMS). Their
    forecast as it is where nothing is known to start from."""
    base, said = np.asarray(base, float), np.asarray(said, float)
    gone = np.clip(np.minimum(base, said), 0, None) * lost
    return np.where(np.isnan(base), said, base + (said - base) * np.where(said > base, COMES, 1.0) - gone)


def expected(t: pd.DataFrame) -> pd.DataFrame:
    """What each company can be expected to earn and sell, in the place of what analysts forecast (kept as said_*), today and at each
    of the last month ends, with what was known then (docs/PLAN.md, "The method")."""
    new = {}
    for i in range(MONTHS + 1):
        boom = t[f"boom{i}"].astype(float).fillna(0.0)
        for name, now in (("profit", "earned"), ("sales", "sold")):
            for k, lost in zip([f"{name}{i}", f"{name}_next0"][:2 if i == 0 else 1], BOOMS):
                new[f"said_{k}"] = t[k].astype(float)
                new[k] = ours(t[f"{now}{i}"], t[k], lost * boom if name == "profit" else 0.0)
    return t.drop(columns=[k for k in new if k in t]).join(pd.DataFrame(new, t.index))


def monthly(closes: pd.DataFrame) -> pd.DataFrame:
    return np.log(closes).diff().clip(-1, 1)


def risk(returns: pd.DataFrame, whole: pd.Series) -> tuple[pd.Series, pd.Series]:
    """Each company's volatility over three years, and its beta to the market over five pulled a third of the way to
    the market's (Blume)."""
    volatility = returns.tail(36).std().where(returns.tail(36).notna().sum() >= 12)
    beta = returns.apply(lambda x: x.cov(whole) / whole[x.notna()].var() if x.notna().sum() >= 24 else np.nan)
    return volatility, 0.67 * beta + 0.33


def by_peers(x: pd.Series, t: pd.DataFrame, how: str = "median") -> pd.Series:
    """Its industry's middle, or spread (four companies or more), else its sector's, else the market's: "Other" is no
    sector but the companies without one (universe.us_sector)."""
    g = x.groupby(t["industry"])
    sector = t["sector"].where(t["sector"] != "Other")
    return g.transform(how).where(g.transform("count") >= 4).fillna(x.groupby(sector).transform(how)).fillna(x.agg(how))


def industrys(x: pd.Series, t: pd.DataFrame) -> pd.Series:
    """What its industry's companies share: their middle, as far as there are enough of them to tell, and for the rest the
    whole market's (中国移动's sector holds the makers of optical modules, whose multiples say nothing about it)."""
    g = x.groupby(t["industry"])
    n, middle = g.transform("count"), g.transform("median")
    known = (n / (n + FEW)).where(middle.notna(), 0.0)
    return known * middle.fillna(0.0) + (1 - known) * x.median()


def months(t: pd.DataFrame, name: str) -> pd.DataFrame:
    return t.reindex(columns=[f"{name}{i}" for i in range(MONTHS + 1)]).set_axis(range(MONTHS + 1), axis=1).astype(float)


def usual(t: pd.DataFrame, name: str) -> tuple[pd.Series, pd.Series]:
    """(what the market has paid for one unit of it, how much that has moved). The multiple is total market value over the
    total, last six month ends, today left out. Its movement is the spread of the unit's share in the market value over
    those months and today, against its level in those months: an average of what the market has since changed its mind
    about, or of a profit near zero, says little about today. A listing too young for its own multiple takes its industry's, and the
    spread among the industry's companies. One with losses in those months has no usual price of a profit: none."""
    cap, all_ = months(t, "cap"), months(t, name)
    ok = cap.notna() & all_.notna()
    held = (all_ / cap).where(ok)
    spread, ok[0] = held.std(axis=1), False
    x = cap.where(ok).sum(axis=1) / all_.where(ok).sum(axis=1)
    young = ok.sum(axis=1) < 4
    x = x.where(~young & (x > 0))
    moved = (spread / held.where(ok).mean(axis=1).abs()).where(x.notna(), by_peers(np.log(x), t, "std").where(young))
    return x.fillna(by_peers(x, t).where(young)), moved


def multiples(t: pd.DataFrame) -> pd.DataFrame:
    """The first estimate, over today's price: today's sales, book value and profit at the multiples the market usually pays
    for them (usual_*), averaged into one, as the three say nearly the same: a share price against its own last half
    year. What the whole industry's multiples have done since (`shared`, in logs: above 0 they have fallen) isn't
    this company being cheap or dear, so it is taken out. `moved`: how much its multiples jump about."""
    gaps, moved, shared, out = {}, {}, {}, pd.DataFrame(index=t.index)
    for k in PAID:
        out[f"usual_{k}"], moved[k] = usual(t, k)
        gaps[k] = np.log(out[f"usual_{k}"] * t[f"{k}0"].where(t[f"{k}0"] > 0) / t["cap0"])
        shared[k] = industrys(gaps[k], t).where(gaps[k].notna())
    gaps, shared = pd.DataFrame(gaps), pd.DataFrame(shared)
    return out.assign(shared=shared.mean(axis=1), multiple=np.exp((gaps - shared).mean(axis=1)),
                      moved=pd.DataFrame(moved).where(gaps.notna()).mean(axis=1))


def growth(t: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
    """(profit's, sales') forecast growth from the coming twelve months to the twelve after; a company without a sales
    forecast takes its profit's."""
    first, second = t["profit0"].astype(float), t["profit_next0"].astype(float)
    grown = (second / first - 1).where(second > 0, 0.0).clip(-0.5, 2.0)
    return grown, (t["sales_next0"] / t["sales0"] - 1).where(t["told_sales"].astype(bool), grown).fillna(grown)


def traits(t: pd.DataFrame) -> pd.DataFrame:
    """What the companies are compared by for the cash flow's discount rate."""
    grown, sales = growth(t)
    log = lambda x: np.log(x.where(x > 0))
    return t.reindex(columns=cash.TRAITS).assign(
        profit_size=log(t["profit0"]), sales_size=log(t["sales0"]), analysts=np.log1p(t["analysts"].fillna(0).astype(float)),
        profit_growth=grown.clip(-0.3, 1), sales_growth=sales.clip(-0.1, 1), roe=(t["profit0"] / t["book0"].where(t["book0"] > 0)).clip(0, 2),
        margin=(t["profit0"] / t["sales0"]).clip(0, 0.8), turnover=np.log((t["sales0"] / t["assets"]).clip(0.02, 5)))[cash.TRAITS].astype(float)


def cash_side(t: pd.DataFrame) -> pd.DataFrame:
    """The cash-flow estimate over the market value, the rate it is discounted at, the one its own price implies, and what
    the ten years are worked out from (cash.profits, cash.worth), for `around`. None for a company with a loss ahead.
    Its usual profitability is the middle of its industry's and its own of five years: a peak year's isn't here to stay."""
    q = t[t["profit0"] > 0]
    first, (grown, sales) = q["profit0"].astype(float), growth(q)
    second = np.maximum(first * (1 + grown), 1e-9)
    book = q["book0"].where(q["book0"] > 0)
    earns = first / book
    like = by_peers(earns.clip(0, 0.6), q).fillna(0.15)
    ordinary = (like + q["roe_5y"].astype(float).where(q["roe_5y"] > 0).clip(0, 0.6).fillna(like)) / 2
    ahead = book.fillna(first / like) + 0.6 * first  # the equity under the second year's profit
    out = pd.DataFrame({"cash_second": second, "cash_lead": cash.leads(sales), "cash_back": earns.fillna(like).clip(0.02, 1.0),
                        "cash_unusual": np.log((second / ahead / ordinary).clip(0.2, 8.0))})
    path, back, cap = cash.profits(first, out["cash_second"], out["cash_lead"], out["cash_unusual"]), out["cash_back"].to_numpy(), q["cap0"].to_numpy(float)
    out["rate_now"] = cash.implied(cap, path, back)
    out["rate"] = cash.comparable(out["rate_now"], traits(q), q["industry"], q["sector"])
    out["cash"] = cash.worth(path, back, out["rate"].to_numpy()) / cap
    return out.reindex(t.index)


def strength(t: pd.DataFrame) -> pd.DataFrame:
    """The company's place in its market by momentum (half the share price's trend, half the profit's), and by quality and
    momentum together (`strong`): 0 the weakest business, 1 the strongest. What isn't known counts as the middle."""
    place = lambda x: x.astype(float).rank(pct=True)
    trend = place((place(t["ret_6m"]).fillna(0.5) + place(t["mom_12_1"]).fillna(0.5)) / 2)
    momentum = (trend + place(t[["p_sue", "p_pg", "p_rg", "p_rev"]].astype(float).mean(axis=1).fillna(0.5))) / 2
    return pd.DataFrame({"momentum": momentum, "strong": place((t["f_quality"].astype(float).fillna(0.5) + momentum) / 2)})


def shares(t: pd.DataFrame) -> pd.DataFrame:
    """Each estimate's share in the value: 1 / its expected error squared (Bates and Granger 1969). The first two's error is
    NOISE, more where the company's multiples move more than the middle one's, and what the two disagree by beyond
    that: nobody can say which of them is wrong. So the less they tell, the more today's price counts."""
    jumps = (t["moved"] / t["moved"].median()).fillna(1.0)
    own = NOISE ** 2 * (1 + jumps ** 2) / 2
    apart = ((np.log(t["multiple"]) - np.log(t["cash"])) ** 2 / 2 - own).clip(lower=0).fillna(0.0)
    known = t[["multiple", "cash"]].notna()
    w = known.mul(1 / (own + apart), axis=0).where(known).assign(today=np.where(known.any(axis=1), 1 / (PRICED * NOISE ** 2), np.nan))
    return w.div(w.sum(axis=1), axis=0)[SIDES]


def averaged(t: pd.DataFrame) -> pd.Series:
    """The value over today's price: the estimates' weighted average in logs, the first two moved by the business's strength."""
    x = np.log(t[SIDES].astype(float))
    x[["multiple", "cash"]] = x[["multiple", "cash"]].add(t["tilt"], axis=0)
    return np.exp((x * t[[f"share_{k}" for k in SIDES]].to_numpy()).sum(axis=1, min_count=1))


def pulls(x: dict) -> dict[str, float]:
    """What takes one company's value away from today's price, in logs, adding up to the whole gap: each of the first two
    estimates by its share, and the business's strength by theirs together (averaged, part by part)."""
    share = {k: x[f"share_{k}"] if x[f"share_{k}"] > 0 else 0.0 for k in ("multiple", "cash")}
    return {k: s * math.log(x[k]) if s else 0.0 for k, s in share.items()} | {"strong": sum(share.values()) * x["tilt"]}


def returned(over: pd.Series | float) -> pd.Series | float:
    """The year's return with dividends, for a value of `over` times today's price: a normal year's, and a part of the gap."""
    return NORMAL + CLOSES * (over - 1)


def lines(expected: pd.Series, up: pd.Series) -> tuple[float, float]:
    """The day's returns for 买入 and 卖出: BUY and SELL, moved only where too few companies would fill a list, to the next
    nearest. `up`: the target over the price, less 1; only a company whose target isn't above its price can be a 卖出."""
    high, low = expected.dropna().sort_values(), expected[up <= 0].sort_values()
    return min(BUY, high.iloc[-LEAST["buy"]]), max(SELL, low.iloc[:LEAST["sell"]].max())


def ratings(expected: pd.Series, up: pd.Series, buy_at: float | pd.Series, sell_at: float | pd.Series) -> np.ndarray:
    return np.select([expected.isna(), expected >= buy_at, (expected <= sell_at) & (up <= 0)], ["不评级", "买入", "卖出"], "持有")


def valued(t: pd.DataFrame, cuts: tuple[float, float] | None = None) -> pd.DataFrame:
    """Each row's estimates, value, target and rating. `cuts`: the day's returns for 买入 and 卖出, for one company's report."""
    for part in (multiples, cash_side, strength):
        found = part(t)
        t = t.drop(columns=found.columns, errors="ignore").join(found)
    t["today"] = np.where(t[["multiple", "cash"]].notna().any(axis=1), 1.0, np.nan)  # the price over itself, beside another estimate
    t["tilt"] = TILT * (2 * t["strong"] - 1)
    t[[f"share_{k}" for k in SIDES]] = shares(t)
    t["over"] = averaged(t)
    t["yield"] = t["dividend"] / t["price"]
    t["expected"] = returned(t["over"])
    up = t["expected"] - t["yield"]
    t["value"], t["target"] = t["over"] * t["price"], (1 + up) * t["price"]
    t["covered"] = t["over"].notna() & t["forecast_end"].notna() & (t["analysts"] >= 1)  # the lists' field
    t["buy_at"], t["sell_at"] = cuts or lines(t["expected"].where(t["covered"]), up)
    t["rating"] = ratings(t["expected"], up, t["buy_at"], t["sell_at"])
    return t


def values(market: str, today: date, anew: bool = False) -> pd.DataFrame:
    """The market's members valued on its latest snapshot (index: code), kept for the day (and until these rules change)."""
    path, r = SAVED / f"{market}.csv.gz", snapshots(today)
    day = r.loc[r["market"] == market, "snapshot"].iloc[0]
    rules = max(p.stat().st_mtime for p in Path(__file__).parent.glob("*.py"))
    if path.exists() and path.stat().st_mtime > rules and not anew:
        t = pd.read_csv(path, dtype={"code": str, "e1_year": str}, low_memory=False)
        if t["snapshot"].iloc[0] == day:
            return t.set_index("code", drop=False)
    t = valued(gathered(market, r, today)).set_index("code", drop=False).rename_axis(None)
    write(t, path)
    log.info("%s: %d members valued, %s", market.upper(), len(t), t["rating"].value_counts().to_dict())
    return t
