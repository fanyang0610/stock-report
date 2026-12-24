"""What a company is worth today, what it will be worth in twelve months and its rating: one function (`valued`) for
the daily lists and the company report. docs/PLAN.md, "The method", has the sources and the measurements.

- Five estimates of today's value: its sales, its book value and its profit at the multiple the market has paid for
  them over the last six month ends, today left out, the cash it can pay out (cash.py), and today's price itself. The
  value is their weighted average, each counting by how accurate it has been (weights): a bit over a fifth for each of
  the first three, about 6% for the cash flow and 30% for today's price, more for today's price the more the company's
  multiples have moved. A company without one of them (a loss ahead, no sales, a negative book value) has the average
  of the others.
- The target is that value a year on: grown by the return a stock of its risk pays (7.5% to 13.5% by beta), less the
  year's dividend. Nothing else stands between the two, so they can't contradict each other: a target is above the
  price beside a value below it only where a year's growth is more than the difference.
- The rating (a scale brokers commonly use) by the return that implies, dividends in: 15% and more 买入, below zero 卖出,
  between them 持有; in a market where too few pass to fill a list, the highest or the lowest.
- The lists' order: the score's quality and momentum, and in China and Hong Kong its value family (ORDER).
- A company no analyst forecasts is valued by its sales and book alone and rated, but has no place in the lists'
  order."""

import logging
from concurrent.futures import ProcessPoolExecutor
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from stockreport.config import CONFIG, DATA
from stockreport.fetch import write
from stockreport.valuation import cash, company
from stockreport.valuation.company import MONTHS, QUOTE

log = logging.getLogger(__name__)
SAVED = DATA / "valuation"
BUY, SELL = 0.15, 0.0
LEAST = {"buy": CONFIG["lists"]["names"] + CONFIG["lists"]["bench"], "sell": CONFIG["lists"]["names"]}  # a list and its next in line
# each estimate's typical distance from the share price twelve months on, in logs: the three markets' companies, 2018-2026
# (docs/PLAN.md, "The method"). While a company's multiple stands still, sales, book value and profit are as accurate as
# today's price; what it moved comes on top (usual). One set for all markets, sizes and industries
MISS = {"sales": 0.18, "book": 0.18, "profit": 0.18, "cash": 0.39, "today": 0.18}
SIDES = list(MISS)
PAID = ("sales", "book", "profit")  # the three at the multiple the market has paid
# what orders a market's lists, in equal parts. Among large US stocks being cheaper than peers has foretold nothing, in
# published studies and on our own companies, and it favours small and foreign ones (docs/PLAN.md, "The lists")
ORDER = {"us": ["f_quality", "momentum"], "cn": ["f_value", "f_quality", "momentum"], "hk": ["f_value", "f_quality", "momentum"]}
SCORES = ["f_value", "f_quality", "mom_12_1", "ret_6m", "p_sue", "p_pg", "p_rg", "p_rev", "vol_1y"]
ROW = ["market", "code", "name", "price", "mcap", "industry", "sector", "revenue_ttm", "np_ttm", "eps_ttm", "sps_ttm", "eps_e1",
       "eps_e2", "eps_e3", "e1_year", "analysts", "dps_ttm", "dps_next", "rev_growth", "report_currency", "period", "snapshot", "abroad", *SCORES]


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
    """One label per company: A and H shares by the exchanges' issuer number, a US and a Hong Kong line by their accounts."""
    path = DATA / "research" / "listings.csv.gz"
    known = pd.read_csv(path, dtype=str).drop_duplicates(["market", "code"]) if path.exists() else pd.DataFrame(columns=["market", "code", "org_code"])
    known = known.set_index(known["market"] + ":" + known["code"])["org_code"].dropna()
    out = pd.Series(r.index, r.index).where(~r.index.isin(known.index), known.reindex(r.index))
    usd = r["mcap"] / r["market"].map(QUOTE).map(company.currencies())
    margin, sales = r["np_ttm"] / r["revenue_ttm"], r["sps_ttm"] / r["price"]
    hk = r.index[r["market"] == "hk"]
    for key in r.index[r["market"] == "us"]:
        near = (np.log(usd[hk] / usd[key]).abs() < 0.08) & ((margin[hk] - margin[key]).abs() < 0.005) & \
            (np.log(sales[hk] / sales[key]).abs() < 0.1)
        if near.sum() == 1:
            out[key] = out[near.idxmax()]
    return out


def forecasts(r: pd.DataFrame, only: str | None = None) -> dict[str, dict]:
    """Each company's forecast (`only`: one line's); a company listed twice has one, of the line more analysts follow
    (as many: the first by market and code, whatever the rows' order, or a list and a report could take different
    lines)."""
    fx, label = company.currencies(), issuers(r)
    r = r if only is None else r[label == label[only]]
    out = {k: company.forecast(x, fx) for k, x in zip(r.index, r.to_dict("records"))}
    for _, g in r.groupby(label.reindex(r.index)):
        if len(g) > 1:
            best = max(sorted(g.index), key=lambda k: (bool(out[k]), out[k].get("analysts") or 0))
            out |= {k: out[best] for k in g.index}
    return out


def _inputs(job: tuple) -> dict:
    return company.inputs(*job)


def gathered(market: str, r: pd.DataFrame, today: date) -> pd.DataFrame:
    """The market's rows with everything `valued` reads. A company whose tables can't be read is left out."""
    found, fx, day = forecasts(r), company.currencies(), pd.Timestamp(today)
    r = r[r["market"] == market]
    with ProcessPoolExecutor(8) as pool:
        rows = list(pool.map(_inputs, [(x, found[k], fx, day) for k, x in zip(r.index, r.to_dict("records"))], chunksize=40))
    closes = pd.DataFrame({k: x.pop("closes") for k, x in zip(r.index, rows)}).sort_index()
    t = r.drop(columns="analysts").join(pd.DataFrame(rows, r.index))
    returns = monthly(closes)
    size = (closes / closes.ffill().iloc[-1] * t["cap0"]).shift(1)
    whole = (returns * size).sum(axis=1) / size.where(returns.notna()).sum(axis=1)
    SAVED.mkdir(parents=True, exist_ok=True)
    whole.to_csv(SAVED / f"{market}_market.csv")  # for the beta of a company outside the market's members
    t["volatility"], t["beta"] = risk(returns, whole)
    return t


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


def months(t: pd.DataFrame, name: str) -> pd.DataFrame:
    return t.reindex(columns=[f"{name}{i}" for i in range(MONTHS + 1)]).set_axis(range(MONTHS + 1), axis=1).astype(float)


def usual(t: pd.DataFrame, name: str) -> tuple[pd.Series, pd.Series]:
    """(what the market has paid for one unit of it, how much that has moved). The multiple is total market value over the
    total, last six month ends, today left out. Its movement is the spread of the unit's share in the market value over
    those months and today, against its level in those months: an average of what the market has since changed its mind
    about, or of a profit near zero, says little about today. A listing too young for its own multiple, or one with losses in those
    months, takes its industry's, and the spread among the industry's companies."""
    cap, all_ = months(t, "cap"), months(t, name)
    ok = cap.notna() & all_.notna()
    held = (all_ / cap).where(ok)
    spread, ok[0] = held.std(axis=1), False
    x = cap.where(ok).sum(axis=1) / all_.where(ok).sum(axis=1)
    x = x.where((ok.sum(axis=1) >= 4) & (x > 0))
    moved = (spread / held.where(ok).mean(axis=1).abs()).where(x.notna(), by_peers(np.log(x), t, "std"))
    return x.fillna(by_peers(x, t)), moved


def weights(sides: pd.DataFrame, moved: pd.DataFrame) -> pd.DataFrame:
    """Each estimate's share in the value: 1 / its expected miss squared (Bates and Granger 1969), the miss being the
    method's own and what the company's own multiple moved."""
    w = 1 / (moved[SIDES] ** 2 + pd.Series(MISS) ** 2).where(sides.notna())
    return w.div(w.sum(axis=1), axis=0)


def growth(t: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(profit's, sales') forecast growth from the coming twelve months to the twelve after, at each month end; a company
    without a sales forecast takes its profit's."""
    first, second = months(t, "profit"), months(t, "profit_next")
    grown = (second / first - 1).where(second > 0, 0.0).clip(-0.5, 2.0)
    return grown, (months(t, "sales_next") / months(t, "sales") - 1).where(t["told_sales"].astype(bool), grown).fillna(grown)


def traits(t: pd.DataFrame) -> pd.DataFrame:
    """What the companies are compared by for the cash flow's discount rate."""
    grown, sales = growth(t)
    log = lambda x: np.log(x.where(x > 0))
    return t.reindex(columns=cash.TRAITS).assign(
        profit_size=log(t["profit0"]), sales_size=log(t["sales0"]), analysts=np.log1p(t["analysts"].fillna(0).astype(float)),
        profit_growth=grown[0].clip(-0.3, 1), sales_growth=sales[0].clip(-0.1, 1), roe=(t["profit0"] / t["book0"].where(t["book0"] > 0)).clip(0, 2),
        margin=(t["profit0"] / t["sales0"]).clip(0, 0.8), turnover=np.log((t["sales0"] / t["assets"]).clip(0.02, 5)))[cash.TRAITS].astype(float)


def cash_side(t: pd.DataFrame) -> pd.DataFrame:
    """The cash-flow estimate over the market value, the rate it is discounted at, the one today's price implies, and for
    `around` the share of profit kept, the second year's profit and the growth lead after it."""
    cap, first, (grown, sales) = months(t, "cap"), months(t, "profit"), growth(t)
    earns = first[0] > 0
    kept = t["kept"].fillna((1 - t["dividend"] / t["price"] * cap[0] / first[0]).clip(0, 1)).to_numpy(float)
    path = {i: cash.profits(first[i].where(first[i] > 0).to_numpy(float), first[i] * (1 + grown[i]), cash.leads(sales[i])) for i in cap}
    then = pd.DataFrame({i: cash.implied(cap[i].to_numpy(float), path[i], kept) for i in cap}, t.index)
    past = np.log(then.loc[:, 1:])
    rates = np.exp(past.mean(axis=1).where(past.notna().sum(axis=1) >= 4)).where(earns)
    q = t[earns]
    rate = cash.comparable(rates[earns], traits(t)[earns], q["industry"], q["sector"]).reindex(t.index)
    side = pd.Series(cash.worth(path[0], kept, rate.to_numpy(float)), t.index) / cap[0]
    return pd.DataFrame({"cash": side.where(earns), "rate": rate, "rate_now": then[0].where(earns), "cash_kept": kept,
                         "cash_second": first[0] * (1 + grown[0]), "cash_lead": cash.leads(sales[0])}, t.index)


def rate(over: pd.Series | float, ke, dividend) -> tuple:
    """(the value in a year, the return with the dividend), over today's price, for a value of `over` times the price."""
    later = over * (1 + ke)
    return later - dividend, later - 1


def lines(expected: pd.Series) -> tuple[float, float]:
    """The day's returns for 买入 and 卖出: BUY and SELL, moved only where too few companies would fill a list."""
    e = expected.dropna().sort_values()
    return min(BUY, e.iloc[-LEAST["buy"]]), max(SELL, e.iloc[LEAST["sell"]])


def ratings(expected: pd.Series, buy_at: float | pd.Series, sell_below: float | pd.Series) -> np.ndarray:
    return np.select([expected.isna(), expected >= buy_at, expected < sell_below], ["不评级", "买入", "卖出"], "持有")


def valued(t: pd.DataFrame, cuts: tuple[float, float] | None = None) -> pd.DataFrame:
    """Each row's estimates, value, target, rating and place in the lists' order. `cuts`: the day's returns for
    买入 and 卖出, for one company's report."""
    side = cash_side(t)
    t = t.drop(columns=side.columns, errors="ignore").join(side)
    moved = pd.DataFrame(index=t.index)
    for k in PAID:
        t[f"usual_{k}"], moved[k] = usual(t, k)
        t[k] = t[f"usual_{k}"] * t[f"{k}0"].where(t[f"{k}0"] > 0) / t["cap0"]
    t["today"] = np.where(t[SIDES[:-1]].notna().any(axis=1), 1.0, np.nan)  # the price over itself, beside another estimate
    moved["cash"], moved["today"] = moved["profit"], 0.0  # the cash reads the profit's forecasts
    share = weights(t[SIDES], moved)
    t["moved"] = moved[list(PAID)].where(t[list(PAID)].notna()).min(axis=1)  # the steadiest multiple's, for `around.sure`
    t["over"] = (t[SIDES] * share).sum(axis=1, min_count=1)
    t[[f"share_{k}" for k in SIDES]] = share
    t["cost"] = np.interp(t["beta"].fillna(t.groupby("sector")["beta"].transform("median")).fillna(1.0), [0.5, 1, 1.5, 2], [0.075, 0.09, 0.11, 0.135])
    t["yield"] = t["dividend"] / t["price"]
    up, t["expected"] = rate(t["over"], t["cost"], t["yield"])
    t["value"], t["target"] = t["over"] * t["price"], up * t["price"]
    covered = t["over"].notna() & t["forecast_end"].notna() & (t["analysts"] >= 1)  # the lists' field
    t["buy_at"], t["sell_below"] = cuts or lines(t["expected"].where(covered))
    t["rating"] = ratings(t["expected"], t["buy_at"], t["sell_below"])
    place = lambda x: x.astype(float).rank(pct=True)
    trend = place((place(t["ret_6m"]).fillna(0.5) + place(t["mom_12_1"]).fillna(0.5)) / 2)
    profit = place(t[["p_sue", "p_pg", "p_rg", "p_rev"]].astype(float).mean(axis=1).fillna(0.5))
    t["momentum"] = (trend + profit) / 2
    # the gap between price and value has given the rating; counted here again it ranked first what had fallen most
    t["order"] = place_in(t, t["market"].iloc[0]).where(covered & t["expected"].notna())
    return t


def place_in(t: pd.DataFrame, market: str) -> pd.Series:
    """The lists' order: ORDER's scores in equal parts. In the US a foreign company's counts by the share of its sales shown
    outside its own country (fetch/abroad.py), and the rest as the middle of the market: that quality and momentum tell
    good US stocks from bad was measured on American companies, and says little about a business that lives in one
    other country (docs/PLAN.md, "The lists")."""
    order = t[ORDER[market]].mean(axis=1, skipna=False)
    return 0.5 + (order - 0.5) * t["abroad"].astype(float).fillna(1.0) if market == "us" and "abroad" in t else order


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
