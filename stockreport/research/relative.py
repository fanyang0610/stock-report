"""Market-based values beside the DCF (stage 40, PLAN.md "Valuation and target price"; measured by backtest/relative.py,
BACKTEST.md section 39). Both say how the market prices companies like this one today. They are market prices already, so
they were never divided by the group's value over price (stages 39-46 divided the discounted ones; since stage 47
nothing is), and neither is called a forecast.
- The regression (implied) reads accounts only, no analyst: what the members of its group would be worth with its
  accounts. It is refitted from each day's snapshot, with every line of the company itself left out. The idea is Bartram
  and Grinblatt's (JFE 2018, read in full; 2021 for 36 countries, with China and without Hong Kong): a company is worth what
  companies with the same accounts are worth. Four choices differ from theirs, each measured: logs (value over total
  assets on the accounts over assets; in levels 9% of US companies come out at zero or less), no size term and no
  constant amount (two equal companies are worth twice one; the review's size term made its largest companies cheap),
  a level for Damodaran's industry where it has LEAST members, else for his sector (stage 48; the market's own sector
  until then), and in Hong Kong the home, as stage 39's groups. Kept: least squares, and each account over
  assets held to the members' 5th and 95th percentile. Financials: price over book on the return on book. A REIT has none
  (they leave SIC 60-69 out; its profit carries revaluations).
- It is given only to a group whose error was measured and allows it (ERRORS): the limit is a group, never a name.
- A forward multiple (closest): the median of the CLOSEST companies of the market that prices it (and, in Hong Kong, its
  home) in Damodaran's industry where CLOSEST of them have the multiple, else in his sector (stage 48: the market's own
  labels file tobacco under health care, so Altria and Philip Morris were among Novo Nordisk's ten), by growth, margin
  and size, on one basis for both sides: next 12 months' where both have forecasts, else trailing. Liu, Nissim and Thomas (2002): forward earnings price companies best, and the same industry
  beats the whole market; Cooper and Lambertides (2023): 10 companies close in growth do as well as the whole industry."""

import math
from datetime import date
from functools import lru_cache

import numpy as np
import pandas as pd

from stockreport.fetch import yahoo
from stockreport.research import damodaran, forecasts, market as markets, peers, sheet, value
from stockreport.research.checks import FINANCIAL

WINSOR = 0.05  # Bartram and Grinblatt's
LEAST = damodaran.MIN_FIRMS  # members a sector needs for a level of its own, and a fit for each coefficient
SIZES = (10, 50, 200)  # the largest, the next, the next (by market value among the members valued in its form), the rest
FORECASTS = {"hk": 2}  # the forecast years a market's daily table has (3 elsewhere): growth ahead is over the same on both sides
# ln(value / price) of the development companies in each group the limits leave (backtest/relative.py `groups`): its 25th,
# 50th and 75th percentile on today's members and six past Junes, and the number of companies. A group isn't here when it
# has fewer than 10 of them, or on either side (today, the past) its median is outside Morningstar's narrowest band (value
# over price 0.80 to 1.25) or its middle half is wider than the widest (half of it over 75% of the value).
ERRORS = {  # (market, financials) -> group; measured again with stage 42b's forms (facts.kind_of)
    ("cn", False): {"11-50": (-0.53, -0.11, 0.33, 57), "51-200": (-0.45, -0.05, 0.4, 215), "201+": (-0.33, 0.07, 0.44, 735),
                    "loss": (-0.54, 0.11, 0.64, 124)},
    ("cn", True): {"11-50": (-0.34, -0.05, 0.16, 38), "51-200": (-0.34, 0.06, 0.2, 30)},
    ("hk", False): {"51-200": (-0.44, -0.01, 0.49, 194), "201+": (-0.27, 0.2, 0.6, 223), "loss": (-0.61, 0.13, 0.75, 115)},
    ("us", False): {"51-200": (-0.45, -0.04, 0.31, 221), "201+": (-0.3, 0.08, 0.53, 394)},
    ("us", True): {"11-50": (-0.25, 0.04, 0.27, 48), "51-200": (-0.4, -0.04, 0.24, 37)}}
EVERY = {1, 2, 3, 4, 5}
GROWTH = {("cn", False): EVERY, ("hk", False): EVERY, ("us", False): EVERY,  # the fifths of growth (1 the slowest) that pass
          ("cn", True): {4}, ("us", True): {3, 4}}  # the same limits: financials' fifths are few companies, HK's too few


def accounts(s: pd.DataFrame) -> pd.DataFrame:
    """Each account over the market value, from any day's frame with `total_assets` in the quote currency: book, profit
    split into a gain and a loss, sales, the year before's and total assets, as reported: book over one less the debt
    ratio leaves out the minorities' share (万科: 12 times its market value for 24) and fails near a zero equity. A book of
    exactly 0 is a missing one (US partnerships)."""
    sales, assets = 1 / s["ps"].where(s["ps"] > 0), s["total_assets"] / s["mcap"]
    book, grown = s["by"].where(s["by"] != 0), 1 + s["rev_growth"]
    return pd.DataFrame({"book": book, "gain": s["ey"].clip(lower=0), "loss": s["ey"].clip(upper=0), "sales": sales,
                         "prior": sales / grown.where(grown > 0), "assets": assets.where(assets > 0)}, index=s.index)


def explain(z: pd.DataFrame, financial: bool) -> tuple[pd.DataFrame, pd.Series]:
    """(What explains the value, the account it is measured over) for amounts in any one unit; a row with a missing or
    unusable figure is left out."""
    if financial:
        base = z["book"].where(z["book"] > 0)
        x = pd.DataFrame({"roe": (z["gain"] + z["loss"]) / base})
    else:
        base = z["assets"]
        x = pd.DataFrame({"turnover": np.log(z["sales"] / base), "book": z["book"] / base, "gain": z["gain"] / base,
                          "loss": z["loss"] / base, "growth": np.log(z["sales"] / z["prior"]), "lossmaking": (z["loss"] < 0) * 1.0})
    x = x.where(np.isfinite(x)).dropna()
    ok = base.reindex(x.index).notna()
    return x[ok], base.reindex(x.index)[ok]


def design(m: dict, x: pd.DataFrame, sector: pd.Series | None, home: pd.Series | None) -> np.ndarray:
    held = [c for c in x if c != "lossmaking"]  # a 0/1 flag isn't an outlier
    a = x.assign(**{c: x[c].clip(m["low"][c], m["high"][c]) for c in held})
    cols = [np.ones(len(a)), *a.to_numpy().T]
    cols += [(sector == g).to_numpy(float) for g in m["sectors"]] + ([home.to_numpy(float)] if m["home"] else [])
    return np.column_stack(cols)


def fit(x: pd.DataFrame, y: pd.Series, sector: pd.Series | None = None, home: pd.Series | None = None) -> dict | None:
    """Least squares of y on x, each account held to the members' WINSOR percentiles, with a level for each sector of LEAST
    members or more (the smaller ones share one) and for a China-based company where `home` varies. None with fewer
    than LEAST members for each coefficient."""
    n = sector.value_counts() if sector is not None else pd.Series(dtype=int)
    m = {"low": x.quantile(WINSOR), "high": x.quantile(1 - WINSOR), "sectors": sorted(n[n >= LEAST].index),
         "home": home is not None and home.nunique() > 1}
    a = design(m, x, sector, home)
    if len(a) < LEAST * a.shape[1]:
        return None
    return m | {"beta": np.linalg.lstsq(a, y.to_numpy(), rcond=None)[0], "members": len(a)}


def predict(m: dict, x: pd.DataFrame, sector: pd.Series | None = None, home: pd.Series | None = None) -> pd.Series:
    return pd.Series(design(m, x, sector, home) @ m["beta"], index=x.index)


def gaps(s: pd.DataFrame, financial: bool, codes=None) -> pd.Series:
    """ln(value / price) of each member of a form's frame (`sector`, `home` and accounts()'s columns), or of `codes`:
    each from a fit without it."""
    x, base = explain(accounts(s), financial)
    y, home = -np.log(base), s["home"].reindex(x.index)
    sector = None if financial else level(s).reindex(x.index)
    out = {}
    for c in x.index if codes is None else x.index.intersection(codes):
        rest = x.index != c
        at = lambda t, keep: None if t is None else t[keep]
        if m := fit(x[rest], y[rest], at(sector, rest), home[rest]):
            out[c] = float(predict(m, x[~rest], at(sector, ~rest), home[~rest]).iloc[0] - y[c])
    return pd.Series(out, dtype=float)


def level(s: pd.DataFrame) -> pd.Series:
    """Each member's level in the regression (stage 48): Damodaran's industry where LEAST members share it, else his
    sector; a member he doesn't classify shares one level ("none") with the others he doesn't (fit gives a level only to
    a label of LEAST members)."""
    industry, sector = s["his_industry"].fillna("none"), s["his_sector"].fillna("none")
    return industry.where(industry.map(industry.value_counts()) >= LEAST, sector)


def size_group(rank: int, loss: bool) -> str:
    """The group its error is measured in: a loss, else its place by market value among the members of its form."""
    if loss:
        return "loss"
    low = 1
    for high in SIZES:
        if rank <= high:
            return f"{low}-{high}"
        low = high + 1
    return f"{low}+"


def fifth(s: pd.DataFrame, growth: float) -> int | None:
    """Its fifth of sales growth among a form's members (1 the slowest)."""
    z = accounts(s)
    g = (z["sales"] / z["prior"] - 1).dropna()
    return None if not len(g) or not math.isfinite(growth) else min(max(math.ceil(5 * float((g <= growth).mean())), 1), 5)


def totals(market: str, s: pd.DataFrame) -> pd.Series:
    """Each member's total assets in the quote currency: the snapshot's (SEC's, in USD; Eastmoney's for Hong Kong, in
    CNY), and for the A-shares, whose snapshot has none, Yahoo's latest balance sheet. Without their source (an old
    snapshot, no balance sheets yet) all are missing: no regression, and the closest companies don't need them."""
    fx = yahoo.load_fx()
    if not ("assets" in s if market != "cn" else yahoo.gaps_path(market).exists()):
        return pd.Series(math.nan, s.index)
    if market != "cn":
        return s["assets"] * forecasts.convert(fx, 1.0, {"hk": "CNY"}.get(market), markets.QUOTE[market])
    y = pd.read_csv(yahoo.gaps_path(market), dtype={"code": str}).drop_duplicates("code", keep="last").set_index("code")
    y = y.reindex(s["code"])
    rate = y["currency"].map(lambda c: forecasts.convert(fx, 1.0, c, "CNY") if isinstance(c, str) else math.nan)
    return pd.Series((y["assets"] * rate).to_numpy(), s.index)


@lru_cache(maxsize=6)
def members(market: str, today: date) -> pd.DataFrame:
    """The latest snapshot's members by code, with their total assets, kind (market.form), home (Hong Kong's only, as
    stage 39's groups) and Damodaran's industry and sector, the one classification the markets share."""
    s = sheet.snapshot(market, today)
    if s.empty:
        return s
    key = pd.MultiIndex.from_arrays([[market] * len(s), s["code"]])
    co = damodaran.load("companies").drop_duplicates(["market", "code"]).set_index(["market", "code"])
    his = co["industry"].reindex(key).to_numpy()
    s = s.assign(total_assets=totals(market, s), his_industry=his, his_sector=co["sector"].reindex(key).to_numpy(),
                 home=markets.china(s, market) if market == "hk" else False,
                 kind=[markets.form(market, {"industry": i if isinstance(i, str) else "", "sector": x if isinstance(x, str) else None}, r)
                       for i, x, r in zip(his, co["sector"].reindex(key).to_numpy(), s.to_dict("records"))])
    return s.set_index("code")


def lines(f: dict, market: str) -> set[str]:
    """The codes of the company's own lines in a market."""
    mine = {f["code"]} if market == f["market"] else set()
    return mine | {x["code"] for x in [*(f.get("listings") or []), *(f.get("other_listings") or [])] if x["market"] == market}


def others(f: dict, today: date) -> tuple[str, pd.DataFrame]:
    """The market that prices the stock (value.priced_in) and its members without any line of the company."""
    market = value.priced_in(f)
    s = members(market, today)
    return market, s[~s.index.isin(lines(f, market))] if len(s) else s


def place(f: dict, s: pd.DataFrame, market: str, today: date) -> tuple[str | None, str | None]:
    """Its Damodaran industry and sector (stage 48): its own line's among the pricing market's members (Alibaba's Hong
    Kong line, for its US one), else its fact sheet's, else for a company he doesn't classify (Novo Nordisk) the most
    common of his among the members of its own market's peer group (the market's labels say only where to look)."""
    mine = members(market, today)
    mine = mine[mine.index.isin(lines(f, market)) & mine["his_sector"].notna()]
    if len(mine):
        return tuple(mine.iloc[0][["his_industry", "his_sector"]])
    dam = f.get("damodaran") or {}
    if dam.get("sector"):
        return dam.get("industry"), dam["sector"]
    group = f.get("peers") or {}
    near = s[s[group["by"]] == group["group"]] if market == f["market"] and group.get("by") in s else s.iloc[:0]
    near = near[near["his_sector"].notna()]
    if near.empty:
        return None, None
    industry = near["his_industry"].mode().iloc[0]
    return industry, near.loc[near["his_industry"] == industry, "his_sector"].iloc[0]


def amounts(f: dict) -> dict:
    """The company's accounts in its reporting currency, as accounts() gives a member's over its value. Total assets: the
    last fiscal year's plus what its equity has gained since (the sheet has no later ones, and NVIDIA's latest equity is
    above its year-end assets): what it owes is taken as unchanged."""
    v, last = f["valuation"], next((x for x in reversed(f["history"]) if x.get("assets") and x.get("equity") is not None), None)
    sales, profit, book, growth = v["ttm"].get("revenue"), v["ttm"].get("ni"), v.get("book_common"), value.latest_growth(f)
    num = lambda x: math.nan if x is None else float(x)
    assets = last["assets"] + book + (v["balance"].get("pref") or 0.0) - last["equity"] if last and book is not None else math.nan
    return {"book": num(book), "gain": max(num(profit), 0.0) if profit is not None else math.nan,
            "loss": min(num(profit), 0.0) if profit is not None else math.nan,
            "sales": num(sales) if (sales or 0) > 0 else math.nan,
            "prior": sales / (1 + growth) if sales and growth is not None and growth > -1 else math.nan,
            "assets": assets if assets > 0 else math.nan}


def form_of(s: pd.DataFrame, financial: bool) -> pd.DataFrame:
    return s[s["kind"].isin(FINANCIAL)] if financial else s[s["kind"] == "general"]


def group_of(f: dict, today: date) -> str | None:
    """The group a company's errors are measured in (size_group): its rank by market value among the members of its form
    in the market that prices it, or a loss (not a REIT's: combine.loss_share). None without a snapshot."""
    market, s = others(f, today)
    if s.empty:
        return None
    v = f["valuation"]
    mcap = forecasts.convert(yahoo.load_fx(), v["market_cap"], v["quote_currency"], markets.QUOTE[market])
    same = form_of(s, value.group_of(f)[0])
    return size_group(1 + int((same["mcap"] > mcap).sum()), amounts(f)["loss"] < 0 and f["kind"] != "reit")


def implied(f: dict, today: date, near: float | None = None) -> dict:
    """What the market pays for its accounts today, per share in the quote currency: {value, low, high (the middle half of
    the prices its group's companies have at that value), group, members, snapshot}, or {reason} when it can't be given.
    `near` (stage 41, combine.loss_share): how far it is a loss-maker, 0 to 1, read for the loss flag in place of the 0 or
    1 of its sign, so the value doesn't step where its profit crosses 0; it then needs its size group or the loss group
    measured, whichever it is near (combine weighs the two)."""
    (financial, home), v = value.group_of(f), f["valuation"]
    if f["kind"] == "reit":
        return {"reason": "reit"}
    market, s = others(f, today)
    if s.empty:
        return {"reason": "snapshot"}
    same, own, group = form_of(s, financial), amounts(f), group_of(f, today)
    out = {"group": group, "market": market, "financial": financial, "snapshot": s["snap_date"].iloc[0]}
    out["growth_fifth"] = fifth(same, own["sales"] / own["prior"] - 1)
    measured = ERRORS.get((market, financial), {})
    known = next((g for g in ([group] if group == "loss" or not near else [group, "loss"]) if g in measured), None)
    if known is None or out["growth_fifth"] not in GROWTH[(market, financial)]:
        return out | {"reason": "error"}
    x, base = explain(pd.DataFrame(own, index=[f["code"]]), financial)
    if near is not None and "lossmaking" in x:
        x["lossmaking"] = float(near)
    industry, sector = place(f, s, market, today)
    labels = level(same)
    sector = None if financial else industry if industry in set(labels) and industry != sector else sector
    if x.empty or (not financial and sector is None):
        return out | {"reason": "accounts"}
    fx, fbase = explain(accounts(same), financial)
    m = fit(fx, -np.log(fbase), None if financial else labels.reindex(fx.index), same["home"].reindex(fx.index))
    if m is None:
        return out | {"reason": "members"}
    one = lambda t: pd.Series([t], index=x.index)
    log = predict(m, x, None if financial else one(sector), one(bool(home))).iloc[0]
    worth = float(math.exp(log) * base.iloc[0] / v["shares"] / v["fx_quote_to_report"])
    low, _, high, n = measured[known]
    return out | {"value": worth, "low": worth * math.exp(-high), "high": worth * math.exp(-low), "members": m["members"], "measured": n}


@lru_cache(maxsize=6)
def ahead(market: str, today: date) -> pd.Series:
    """Each member's revenue over the next 12 months in the quote currency, from its fact sheet's consensus as the
    company's own is (forecasts.consensus_years)."""
    s = members(market, today).reset_index()
    source, out = markets.tables(market, today, s), {}
    for r in s.to_dict("records"):
        if not source["revenue"].get(r["code"]):
            continue
        try:
            f = markets.member(market, r, source, today)
            v = f["valuation"]
            got = forecasts.consensus_years(f, {"currency": v["report_currency"], "shares": v["shares"]}, today)["ntm_revenue"]
            out[r["code"]] = got / v["fx_quote_to_report"] if got else math.nan
        except (TypeError, KeyError, ValueError):  # a member whose figures don't fit has none, as in market.values
            continue
    return pd.Series(out, dtype=float)


def closest(g: pd.DataFrame, me: dict, n: int = peers.CLOSEST) -> pd.DataFrame:
    """The `n` members of a sector (`industry`, `growth`, `margin`, `sales`) nearest to it: percentile gaps squared, plus
    peers.OTHER_INDUSTRY squared outside its industry, as peers.closest. A measure the company lacks isn't counted, and a
    member without one that is counted is left out. Sales are the size: a market value would pick peers by the very price
    the multiple is compared with. None with fewer than CLOSEST."""
    use = [c for c in ("growth", "margin", "sales") if me.get(c) is not None and np.isfinite(me[c])]
    g = g.dropna(subset=use)
    if len(g) < peers.CLOSEST:
        return g.iloc[:0]
    d = (g["industry"] != me.get("industry")) * peers.OTHER_INDUSTRY ** 2 + sum(peers.gaps(g[c], me[c]) ** 2 for c in use)
    return g.loc[d.sort_values(kind="stable").index[:n]]


def first_industry(g: pd.DataFrame, industry: str | None) -> pd.DataFrame:
    """The pool the closest are taken from: its industry's members where CLOSEST of them are there, else its sector's
    (stage 48: Damodaran's industry first, then his sector)."""
    own = g[g["industry"] == industry]
    return own if len(own) >= peers.CLOSEST else g


def measures(s: pd.DataFrame, market: str, kind: str, forward: bool, revenue: pd.Series | None = None) -> pd.DataFrame:
    """Each member's multiple `kind` ("pe" or "evs") on the basis asked for, as earnings or sales over price (`yield`), and
    what the closest are picked on: sales, the operating margin (evs: the gross margin, as a loss has no operating one) and
    growth: forward, a year over the table's forecast EPS years (FORECASTS; evs: the next 12 months' sales over the
    trailing ones), trailing, the last year's sales."""
    margin = s["ebit"] / s["revenue_ttm"].where(s["revenue_ttm"] > 0) if kind == "pe" else s["gross_margin"]
    if kind == "pe" and forward:
        n = FORECASTS.get(market, 3)
        first, last = s["eps_e1"], s[f"eps_e{n}"]
        y, growth = s["eps_ntm"] / s["price"], (last / first).where((first > 0) & (last > 0)) ** (1 / (n - 1)) - 1
    elif kind == "pe":
        y, growth = s["ey"], s["rev_growth"]
    else:
        sales = revenue.reindex(s.index) if forward else s["revenue_ttm"]
        y, growth = sales / s["ev"].where(s["ev"] > 0), sales / s["revenue_ttm"].where(s["revenue_ttm"] > 0) - 1 if forward else s["rev_growth"]
    return s[["name", "industry", "sector", "home"]].assign(**{"yield": y, "growth": growth, "margin": margin, "sales": s["revenue_ttm"]})


def yields(s: pd.DataFrame, market: str, kind: str, forward: bool, revenue: pd.Series | None = None) -> pd.DataFrame:
    """The members that have the multiple."""
    out = measures(s, market, kind, forward, revenue)
    return out[(out["yield"] > 0) & np.isfinite(out["yield"])]


def own_measures(f: dict, k: dict, cons: dict, market: str, kind: str, forward: bool, today: date, revenue: pd.Series | None) -> dict:
    """The company's own figures for the same measures: its line's row in that market, as a member's, so both sides are
    one definition (a US sheet often has no gross margin, and the sheet's consensus other years); else, and for a one-off
    year (value.one_off), its fact sheet's."""
    odd, latest, v = value.one_off(f), f.get("latest") or {}, f["valuation"]
    rev = (odd or {}).get("revenue") or v["ttm"].get("revenue") or 0.0  # a normal year's
    gross = latest["gp"] / latest["revenue"] if latest.get("gp") is not None and (latest.get("revenue") or 0) > 0 else None
    eps = {y: e for y, e in sorted(((f.get("consensus") or {}).get("eps") or {}).items()) if e is not None}
    years = list(eps)[:FORECASTS.get(market, 3)]
    ahead_ = forecasts.eps_growth({y: eps[y] for y in years}) if len(years) == FORECASTS.get(market, 3) else None
    growth = value.latest_growth(f) if not forward else ahead_ if kind == "pe" else cons["ntm_revenue"] / rev - 1 if rev > 0 else None
    out = {"sales": forecasts.convert(yahoo.load_fx(), rev, k["currency"], markets.QUOTE[market]), "growth": growth,
           "margin": gross if kind == "evs" else k["ebit"] / rev if rev > 0 and k.get("ebit") is not None else None}
    s = members(market, today)
    mine = s[s.index.isin(lines(f, market))]
    if odd or mine.empty:
        return out
    row = measures(mine, market, kind, forward, revenue).iloc[0]
    return {key: float(row[key]) if np.isfinite(row[key]) else x for key, x in out.items()}


def multiple(f: dict, k: dict, cons: dict, kind: str, today: date) -> dict | None:
    """The closest companies' median multiple: {multiple, forward, count, names, low, high (their quartiles), home}. Forward when the company and CLOSEST members have the
    forecasts. In Hong Kong the sector's other home joins when its own has too few. None without ten companies."""
    market, s = others(f, today)
    if s.empty:
        return None
    industry, sector = place(f, s, market, today)
    s = s[(s["kind"] == "general") & (s["his_sector"] == sector)].assign(industry=lambda d: d["his_industry"])
    home = value.group_of(f)[1]
    known = cons.get("ntm_eps") if kind == "pe" else cons.get("ntm_revenue")
    if kind == "pe" and known is not None and known <= 0:
        return None  # a forecast loss: last year's profit doesn't stand in for it
    for forward in (True, False) if known and known > 0 else (False,):
        revenue = ahead(market, today) if forward and kind == "evs" else None
        pool = yields(s, market, kind, forward, revenue)
        me = {"industry": industry} | own_measures(f, k, cons, market, kind, forward, today, revenue)
        for g, at_home in ((pool[pool["home"] == bool(home)], home), (pool, None)) if home is not None else ((pool, None),):
            near = closest(first_industry(g, industry), me)
            if len(near):
                low, mid, high = (float((1 / near["yield"]).quantile(p)) for p in (0.25, 0.5, 0.75))
                return {"multiple": mid, "forward": forward, "count": len(near), "names": list(near["name"]), "low": low,
                        "high": high, "home": at_home, "market": market}
    return None
