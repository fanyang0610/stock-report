"""Data cross-checks and drift alarms (docs/PLAN.md, "Checks"): each figure the valuation rests on against a second
source (within 1% agree, 1-5% small, above 5% unusable): CN quotes, shares, TTM profit and book with Tencent; US TTM
revenue, net income and equity with Yahoo's fundamentals, and shares with SEC's and Yahoo's counts (us_shares); HK
book, trailing EPS and shares with Yahoo's statistics. Over `drop_gap` (20%; 5-15% gaps are mostly definitions) and
unconfirmed by a third source (CN: Eastmoney's P/E, P/B; US sales: the analysts' forecast; US shares: any other
count): dropped (rule 5). Known structural gaps (HK A+H and dual-class counts, Yahoo's HK EPS at old FX, adjusted vs
GAAP consensus) are counted only; consensus EPS 20x+ off trailing EPS on a normal margin is a units error and drops
the stock. Drift alarms (against the newest earlier snapshot) are logged, never dropped. Every run prints the counts;
the names go to the log."""

import logging
from datetime import date

import numpy as np
import pandas as pd

from stockreport import history
from stockreport.config import CONFIG, DATA
from stockreport.fetch import sec, tdx, tencent, yahoo

log = logging.getLogger(__name__)
CFG = CONFIG["crosscheck"]


def gap(ours: pd.Series, other: pd.Series) -> pd.Series:
    """Relative gap of a second source's figure from ours: inf when the signs differ, NaN when either is missing."""
    g = (other - ours).abs() / ours.abs()
    return g.where(np.sign(other) == np.sign(ours), np.inf).where(ours.notna() & other.notna())


def worse(g: pd.Series, *confirm: pd.Series) -> pd.Series:
    """The stocks the drop rule takes: more than drop_gap off the second source and no third source within it."""
    out = g > CFG["drop_gap"]
    for c in confirm:
        out &= ~(c <= CFG["drop_gap"])
    return out


def us_shares(df: pd.DataFrame) -> pd.DataFrame:
    """US share counts, before the universe is cut by market value. Candidates, in the listed security's units (an
    ADR's depositary shares): Nasdaq's market value ÷ its price (df["shares"]) and Yahoo's two quote counts, every
    class's (Alphabet's three, Berkshire's in B shares) and the listed class's (an Up-C's class A: its LLC units are
    minority interests in the parent's profit). Judges, in the filer's units, × the splits since: SEC's basic
    weighted-average shares of the latest quarter (the EPS denominator: the shares the parent's profit and book belong
    to) and the latest cover page's count; for filers with neither (20-F filers), the last annual report's EPS
    denominator, only where Yahoo's two counts agree (one class: Itau's 20-F tags one class's). Nasdaq's stands when a
    judge is within `large` of it (Gartner's buyback and Martin Marietta's new shares since the quarter are in it).
    Else the first Yahoo count a judge is within `large` of is used (Monster's 2:1 split, counted 3:1 by Nasdaq;
    Carvana's and TKO's class A; Ferrari without its special voting shares). Else, more than drop_gap off every other
    count: Yahoo's where its two agree and no judge is as far from them, or dropped (rule 5). Yahoo's statement count (OrdinarySharesNumber) is no judge: AB InBev's leaves out its
    restricted shares, Blue Owl's sums the Up-C classes. Not settled: an Up-C without an SEC count (Ares) or a
    dual-listed company (Rio Tinto) keeps Nasdaq's."""
    cols = ["shares_cover", "cover_date", "shares_basic", "notice_date"]
    facts = pd.read_csv(sec.TABLE, dtype={"code": str, "cover_date": str, "notice_date": str})
    facts = facts.drop_duplicates("code", keep="last").set_index("code").reindex(df.index, columns=cols)
    annual = history.read("us_annual")
    annual = annual[(annual["source"] == "SEC") & annual["dil_shares"].notna()].sort_values("fy_end")
    annual = annual.groupby("code").last().reindex(df.index, columns=["dil_shares", "fy_end"])
    quote = pd.read_csv(yahoo.SHARES, dtype={"code": str}).drop_duplicates("code", keep="last").set_index("code")
    every, listed = (quote[c].reindex(df.index) for c in ("shares_all", "shares_class"))
    splits, codes = history.read("us_splits"), df.index.to_series()
    now = lambda count, day: count * history.splits_after(splits, codes, day.fillna("9999"))
    nasdaq, large, drop_gap = df["shares"], CFG["large"], CFG["drop_gap"]
    within = lambda a, b, limit: gap(a, b) <= limit  # False when either is missing
    basic, cover = now(facts["shares_basic"], facts["notice_date"]), now(facts["shares_cover"], facts["cover_date"])
    year = now(annual["dil_shares"], annual["fy_end"]).where(basic.isna() & cover.isna() & within(every, listed, large))
    judges = [basic, cover, year]
    kept = pd.concat([within(j, nasdaq, large) for j in judges], axis=1).any(axis=1)
    used = pd.Series(np.nan, index=df.index)
    for judge in judges:
        for count in (every, listed):
            used = used.fillna(count.where(within(judge, count, large)))
    fixed = ~kept & used.notna()
    off = pd.concat([gap(c, nasdaq) for c in [every, listed] + judges], axis=1).min(axis=1)  # NaN: nothing to compare
    # Nasdaq's count alone against Yahoo's two, which agree, and no filing that speaks against them: Yahoo's (Coca-Cola
    # FEMSA's market value read 189 billion dollars, eight times too much; Brookfield's was short of its 3-for-2 split)
    alone = ~kept & ~fixed & (off > drop_gap) & within(every, listed, large) & ~pd.concat(
        [gap(j, every) > drop_gap for j in judges], axis=1).any(axis=1)
    fixed, used = fixed | alone, used.where(~alone, every)
    drop, shares = ~kept & ~fixed & (off > drop_gap), nasdaq.where(~fixed, used)
    return df.assign(shares=shares, shares_nasdaq=nasdaq, shares_fixed=fixed, shares_drop=drop,
                     shares_gap=gap(nasdaq, shares).where(off.notna()).where(~drop, off))  # Nasdaq's vs the count used


def hk_book(df: pd.DataFrame, c: pd.DataFrame) -> list[pd.Series]:
    """Third readings of a Hong Kong book value per share, as the gap from ours. Yahoo's statistic (c: its rows) divides the
    equity of some A+H companies by the Hong Kong shares alone (美的集团 404 for 35) and counts perpetual bonds as the
    shareholders' (中国铁建): so the statistic back on all shares, and the equity of Yahoo's balance sheet of the same date over
    Yahoo's own count of all shares, with and without those bonds. Yahoo's count, not ours, so that a wrong count of ours
    is still caught (太古's B shares)."""
    shares = pd.read_csv(yahoo.HK_SHARES, dtype={"code": str}).drop_duplicates("code").set_index("code").reindex(df.index)
    y = pd.read_csv(yahoo.gaps_path("hk"), dtype={"code": str, "balance_period": str}).drop_duplicates("code", keep="last")
    y = y.set_index("code").reindex(df.index)
    fx = yahoo.load_fx()
    rate = (fx["HKD"] / y["currency"].map(fx)).where((pd.to_datetime(y["balance_period"]) - pd.to_datetime(df["period"])).dt.days.abs() <= 20)
    whole, bonds = y["equity"] * rate / c["shares_y"], y["other_equity"].fillna(0) * rate / c["shares_y"]
    return [gap(df["bps"], x) for x in (c["bvps_y"] * shares["shares_class"] / df["shares"], whole, whole - bonds)]


def second_sources(df: pd.DataFrame, market: str) -> list[tuple]:
    """(label, gap to the second source, the stocks it drops or None[, the stocks it keeps as 低信心]) per check."""
    if market == "cn":
        t = tencent.load().reindex(df.index)
        session = t["date"] == df["trade_date"]  # prices compare within one session; the rest any day
        t_profit, t_book = t["mcap"] / t["pe_ttm"].replace(0, np.nan), t["price"] / t["pb"].replace(0, np.nan)
        profit, book = gap(df["np_ttm"], t_profit), gap(df["bps"], t_book)
        shares = gap(df["shares"], t["shares"])
        return [("close vs Tencent", gap(df["price"], t["price"].where(session)), None),
                ("TDX close vs Tencent", gap(df["tdx_close"], t["price"].where(session)), None),
                ("shares vs Tencent", shares, worse(shares)),
                ("TTM profit vs Tencent", profit, worse(profit, gap(df["np_ttm"], df["mcap"] / df["pe_ttm_em"]))),
                ("book per share vs Tencent", book, worse(book, gap(df["bps"], df["price"] / df["pb_mrq_em"])))]
    if market == "us":
        y = pd.read_csv(yahoo.GAPS, dtype={"code": str, "period": str, "balance_period": str}).set_index("code").reindex(df.index)
        near = lambda day: (pd.to_datetime(y[day]) - pd.to_datetime(df["period"])).dt.days.abs() <= 20
        y = y.where((df["source"] == "SEC") & (y["yahoo"] == "ok") & (y["currency"] == "USD") & near("period"))
        # a gap under a hundredth of sales is no conflict: CrowdStrike's profit, 97 or 117 million on sales of 5.7 billion
        apart = (df["np_ttm"] - y["ni_ttm"]).abs() > 0.01 * df["revenue_ttm"].abs()
        checks = [("TTM net income vs Yahoo", gap(df["np_ttm"], y["ni_ttm"]).where(apart | y["ni_ttm"].isna(), 0.0)),
                  # Yahoo's latest equity can be a quarter older than its TTM (Amazon, Gartner)
                  ("equity vs Yahoo", gap(df["equity"], y["equity"].where(near("balance_period"))))]
        # Yahoo's equity counts the preferred stock (Strategy's 13bn), which some filers keep outside equity
        common = gap(df["equity"], (y["equity"] - y["pref"]).where(near("balance_period")))
        # Revenue sets the fair value only for loss-makers (P/S); for the rest a gap is mostly a definition
        # (brokers' net vs gross revenue, asset managers' carried interest, card issuers' partner payments)
        # and touches only the growth input: kept as 低信心.
        revenue, on_sales = gap(df["revenue_ttm"], y["revenue_ttm"]), ~df["financial"] & (df["np_ttm"] <= 0)
        # the third source is the analysts' sales forecast for the year: in December 2026 it stood with SEC's figure and
        # against Yahoo's for Moderna (2.5bn, 4.1bn), Coupang and Viatris, which had been dropped
        told = pd.read_csv(yahoo.US_TREND, dtype={"code": str}).drop_duplicates("code").set_index("code").reindex(df.index)
        off = worse(revenue, gap(df["revenue_ttm"], told["rev_e1"].where(told["rev_currency"] == "USD")))
        return [("TTM revenue vs Yahoo", revenue, off & on_sales, off & ~on_sales)] + [
            (label, g, worse(g, *([common] if label.startswith("equity") else []))) for label, g in checks] + [
            ("Nasdaq shares vs SEC, Yahoo", df["shares_gap"], df["shares_drop"])]
    c = pd.read_csv(yahoo.CONSENSUS, dtype={"code": str, "period_y": str}).set_index("code").reindex(df.index)
    c = c.where((pd.to_datetime(c["period_y"]) - pd.to_datetime(df["period"])).dt.days.abs() <= 20)
    book = gap(df["bps"], c["bvps_y"])
    return [("book per share vs Yahoo", book, worse(book, *hk_book(df, c))),
            ("trailing EPS vs Yahoo", gap(df["eps_ttm"], c["eps_ttm_y"]), None),
            ("shares vs Yahoo", gap(df["shares"], c["shares_y"]), None)]


def consensus(df: pd.DataFrame) -> list[tuple[str, pd.Series, bool]]:
    """(label, flagged stocks, drops?): units errors drop, basis gaps are only counted."""
    eps, margin = df["eps_ttm"], df["np_ttm"] / df["revenue_ttm"].where(df["revenue_ttm"] > 0)
    ratio = (df["eps_e2"] / eps).where((eps > 0) & (df["eps_e2"] > 0))
    units = ((ratio > CFG["units_ratio"]) | (ratio < 1 / CFG["units_ratio"])) & (margin >= 0.05)
    basis = (df["eps_e1"] / eps).where((eps > 0) & (df["eps_e1"] > 0) & (df["analysts"] >= 3))
    apart = (basis > CFG["basis_ratio"]) | (basis < 1 / CFG["basis_ratio"])
    return [(f"consensus EPS units ({CFG['units_ratio']}x+ off trailing EPS, 5%+ margin)", units, True),
            (f"consensus {CFG['basis_ratio']}x+ off trailing EPS (adjusted vs GAAP or a low base)", apart, False)]


def names(mask: pd.Series, n: int = 12) -> str:
    codes = list(mask.index[mask.fillna(False)])
    return " ".join(codes[:n]) + (" ..." if len(codes) > n else "")


def checks(df: pd.DataFrame, market: str, info: dict) -> dict[str, pd.Series]:
    """All cross-checks: the count lines go to info["checks"] (the run prints them), the names behind
    large gaps to the log; returns {reason: stocks to drop} for universe.finish. Stocks kept despite a gap
    on a figure their value doesn't rest on are counted and named in the log."""
    agree, large, drop_gap = (f"{CFG[k]:.0%}" for k in ("agree", "large", "drop_gap"))
    lines, drops = [f"Cross-checks ({market.upper()}; compared: agree within {agree} / {agree}-{large} / "
                    f"over {large}, drops over {drop_gap}):"], {}
    try:
        sources = second_sources(df, market)
    except (OSError, KeyError) as e:  # no second-source table yet (fetch failed): the checks can't run
        sources = []
        lines.append(f"  second source unavailable ({type(e).__name__}: {e})")
    for label, g, drop, *keep in sources:
        n, large = int(g.notna().sum()), g > CFG["large"]
        line = f"  {label:<28} {n:4d}: {int((g <= CFG['agree']).sum()):4d} / " \
               f"{int(((g > CFG['agree']) & ~large).sum()):3d} / {int(large.sum()):3d}"
        if drop is not None:
            drops[f"{label} >{CFG['drop_gap']:.0%}"] = drop
            line += f", drops {int(drop.sum())}"
        if keep:
            line += f", kept as 低信心 {int(keep[0].sum())}"
            if keep[0].any():
                log.info("%s %s over %.0f%%, kept as 低信心: %s", market.upper(), label, 100 * CFG["drop_gap"], names(keep[0], 40))
        lines.append(line)
        if large.any():
            log.info("%s %s over %.0f%%: %s", market.upper(), label, 100 * CFG["large"], names(large, 40))
    if "shares_fixed" in df:
        fixed = df["shares_fixed"].fillna(False).astype(bool)
        lines.append(f"  shares set to a Yahoo count a filing confirms (Nasdaq's unconfirmed): {int(fixed.sum())}")
        if fixed.any():
            log.info("%s shares set to Yahoo's count: %s", market.upper(), names(fixed, 40))
    for label, flagged, drop in consensus(df):
        lines.append(f"  {label}: {int(flagged.sum())}" + (" dropped" if drop else " (counted only)"))
        if drop:
            drops[label] = flagged
        if flagged.any():
            log.info("%s %s: %s", market.upper(), label, names(flagged, 40))
    info["checks"] = lines
    return drops


def returns(market: str, start: str, end: str) -> pd.Series:
    """Each stock's chained return (close / prev_close, ex-rights adjusted) after `start` up to `end`."""
    px = tdx.load_prices() if market == "cn" else yahoo.load_prices(market)
    px = px[(px["date"] > start) & (px["date"] <= end)]
    return (px["close"] / px["prev_close"]).groupby(px["code"]).prod()


def drift(df: pd.DataFrame, market: str, today: date) -> list[str]:
    """Day-over-day alarms against the newest earlier snapshot: price and market value moving apart from the
    stock's chained return (a split, a bad price or a share count the quote doesn't reflect), TTM profit or
    book changing without a new report, and next year's consensus jumping. Logged, never dropped."""
    days = sorted(p.parent.name for p in (DATA / "snapshots").glob(f"*/{market}.csv.gz")
                  if p.parent.name < today.isoformat())
    if not days:
        return ["Drift: no earlier snapshot"]
    prev = pd.read_csv(DATA / "snapshots" / days[-1] / f"{market}.csv.gz",
                       dtype={"code": str, "period": str, "price_date": str}).set_index("code").reindex(df.index)
    lim = CFG["drift"]
    ret = returns(market, str(prev["price_date"].dropna().max()), str(df["price_date"].iloc[0]))
    ret = ret.reindex(df.index).fillna(1.0)  # no trade since: no return
    same = df["period"].astype(str) == prev["period"]
    year = (df["e1_year"].astype(str) == prev["e1_year"].astype(str)) if "e1_year" in prev else True
    book = gap(prev["bps"] * prev["shares"], df["bps"] * df["shares"])
    alarms = {"price vs the stock's return (a split?)": gap(prev["price"] * ret, df["price"]) > lim["value"],
              "market value vs the stock's return": gap(prev["mcap"] * ret, df["mcap"]) > lim["value"],
              "TTM profit without a new report": same & (gap(prev["np_ttm"], df["np_ttm"]) > lim["profit"]),
              "book without a new report": same & (book > lim["book"]),
              "next year's consensus EPS": year & (gap(prev["eps_e2"], df["eps_e2"]) > lim["consensus"])}
    for label, mask in alarms.items():
        if mask.any():
            log.info("%s drift since %s, %s: %s", market.upper(), days[-1], label, names(mask, 40))
    return [f"Drift alarms since {days[-1]} ({int(prev['price'].notna().sum())} stocks in both, logged only): "
            + ", ".join(f"{label} {int(mask.sum())}" for label, mask in alarms.items())]
