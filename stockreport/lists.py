"""The three ratings (PLAN.md, "Lists"; entry 51 (k)), each market's top candidates, rated as a sell-side analyst rates
stocks, without anyone's portfolio, all from research's one ranking of the market's members by an estimate of the year's
return against the market (research/judge.py): 买入 (Buy, expected to beat the market) the best-ranked that can be
bought and have an investment case (buys.py; no sector places, no amounts); 持有 (Hold, expected in line with it) the
names rated 持有 among the largest whose price and value agree most closely; 卖出 (Sell, expected to lag) the lowest-ranked among
the largest, each with its reasons. The ratings change at a review, the month's first report (stage 18): a name rated
in the newest earlier report keeps its rating there until it falls well past the cut (buffered: MSCI's and CSI's 20%
buffer); between reviews the names stand (standing(), kept()) and only prices and removals change."""

import logging
import math
from datetime import date

import numpy as np
import pandas as pd

from stockreport import verdicts
from stockreport.config import CONFIG, DATA, REPORTS
from stockreport.score import card_lines, ranked
from stockreport.signals import FAMILIES

log = logging.getLogger(__name__)
LOT = {"cn": 100, "us": 1}  # HK: each stock's board lot (HKEX)
PARTNERSHIP = r"(?:\bL\.?P\.?|Limited Partnership)$"  # US master limited partnerships (K-1 units)
PICKS = DATA / "picks.csv"  # every report's ratings, each day's last build (written by track.log_picks)
NONE = {"buy": pd.Index([]), "hold": pd.Index([]), "sell": pd.Index([])}
COLUMNS = ["list", "rank", "code", "name", "sector", "price", "price_date", "lot", "lot_cost", "score",
           "score_rank", "f_value", "f_quality", "f_momentum", "g_value", "g_quality", "g_momentum", "vol_1y", "why", "weak", "risk", "status", "reason", "recheck", "period", "np_ytd", "np_ttm",
           "report_currency", "industry", "rated", "case", "strength", "value", "case_line", "value_line", "cash_line",
           "assumes_line", "bear_line", "wrong_line"]  # case ...: the Buy's (buys.lines)
RATED = ["buy", "next", "hold", "hold_next", "sell"]  # the rows a review's build rates or benches


def reports(market: str, today: date) -> pd.DataFrame:
    """The market's ratings in data/picks.csv before `today` (date, bucket, ticker): buy, hold, sell."""
    if not PICKS.exists():
        return pd.DataFrame(columns=["date", "bucket", "ticker"])
    log_ = pd.read_csv(PICKS, dtype={"ticker": str, "date": str}, usecols=["date", "market", "bucket", "ticker"])
    return log_[(log_["market"] == market) & (log_["date"] < today.isoformat()) & log_["bucket"].isin(list(NONE))]


def rated(market: str, today: date) -> dict[str, pd.Index]:
    """The ratings of the market's newest report before `today` (data/picks.csv: buy, hold, sell; a buy or Hold the
    review removed isn't rated, its replacement is): the names the buffer keeps at a review, and the names that stand
    between reviews. None yet: no name is kept."""
    log_ = reports(market, today)
    if log_.empty:
        return NONE
    last = log_[log_["date"] == log_["date"].max()]
    return {k: pd.Index(last.loc[last["bucket"] == k, "ticker"].unique()) for k in NONE}


def standing(market: str, today: date) -> pd.DataFrame | None:
    """Between reviews, the rows the ratings stand on: the lists CSV of the market's newest earlier report when that
    report is of today's month (the review's build, carried day to day, with its benches and its `rated` day). None:
    today's build is a review, the month's first report (no report yet this month; or that report's lists predate
    the calendar or are gone, so the ratings are reviewed rather than guessed; or they predate stage 51's Buy, no
    `case`, so the page never shows the old 20 under the new rule's words)."""
    log_ = reports(market, today)
    if log_.empty or (last := log_["date"].max())[:7] != today.isoformat()[:7]:
        return None
    path = REPORTS / last / f"{market}_lists.csv"
    rows = pd.read_csv(path, dtype={"code": str, "price_date": str, "recheck": str, "period": str, "rated": str},
                       encoding="utf-8-sig") if path.exists() else None
    if rows is None or "rated" not in rows or rows["rated"].isna().all():
        log.warning("%s: no review rows in %s; today's build is a review", market.upper(), path)
        return None
    if "case" not in rows:
        log.warning("%s: %s predates stage 51's Buy; today's build is a review", market.upper(), path)
        return None
    return rows


def buffered(order: pd.Index, current: pd.Index, n: int) -> pd.Index:
    """`order` (best first) with the buffer applied for n places, as MSCI's Quality Indexes (2025, section 3.1.1) and
    CSI's indexes (the CSI 300: new names in the top 240 first, current ones in the top 360 next) keep their
    constituents: the names within the first (1 - b) × n come first, then the current names within (1 + b) × n
    (b: `buffer`, 20%), then the rest in order. The first n of the result are the list. Rounded so that the buffer
    is at least one place (with one place, the current name stays while it is first or second)."""
    b = CONFIG["lists"]["buffer"]
    at = np.arange(len(order))
    first = at < math.floor((1 - b) * n + 1e-9)
    keep = order.isin(current) & (at < math.ceil((1 + b) * n - 1e-9)) & ~first
    return order[first].append(order[keep]).append(order[~first & ~keep])


def by_value(df: pd.DataFrame) -> pd.Series:
    """Each name's place by free-float value (1: the largest; CN by the CSI float, HK the HK-listed value)."""
    value = df["float_value" if "float_value" in df else "mcap"].sort_values(ascending=False, kind="stable")
    return pd.Series(np.arange(1, len(value) + 1), index=value.index).reindex(df.index)


def large(df: pd.DataFrame, market: str) -> pd.Series:
    """Not a small cap: HK the names making up the first 1 - `small_share` of the field's free-float value (Hang Seng's
    LargeCap and MidCap bands; its SmallCap band is the last 5%); the CN and US fields, the 800 largest, are large and
    mid caps already."""
    small = CONFIG["lists"]["small_share"].get(market, 0.0)
    value = df["float_value" if "float_value" in df else "mcap"].sort_values(ascending=False, kind="stable")
    return (value.cumsum().shift(fill_value=0) / value.sum() < 1 - small).reindex(df.index)


def biggest(df: pd.DataFrame, market: str, current: pd.Index) -> pd.Series:
    """Hold's and Sell's field: the names an investor is likely to know or hold. CN and the US the `largest` by market
    value (400 of the 800 scored); HK, where the count would cut nothing (~400 scored), Buy's band (large(): the top
    95% of HK-listed value, ~210 names). A `current` name stays while within the field's count × (1 + `buffer`)."""
    cfg = CONFIG["lists"]
    if market in cfg["small_share"]:
        place, n = by_value(df), int(large(df, market).sum())
    else:
        place, n = df["mcap_rank"], cfg["largest"]
    return (place <= n) | (df.index.isin(current) & (place <= math.ceil(n * (1 + cfg["buffer"]) - 1e-9)))


def big_words(market: str) -> str:
    """biggest() in words, for the headings and the review's card."""
    cfg = CONFIG["lists"]
    return "港股大中盘股" if market in cfg["small_share"] else f"市值前 {cfg['largest']} 只"


def buyable(df: pd.DataFrame, market: str) -> pd.Series:
    """Can be bought: not a small cap (large()); not a partnership (a non-US holder pays 10% of a sale's gross proceeds
    and withholding on distributions; the S&P 500 excludes them). The rest can be rated Hold or Sell. Until stage 51 the
    5% most likely to fail or with the largest accruals couldn't be bought either (Quantitative Value's first step); since,
    distress is the recovery case's own test and both are a Sell's reasons."""
    return large(df, market) & ~df["name"].astype(str).str.contains(PARTNERSHIP)


def capped(ranked: pd.DataFrame, n: int, cap: int) -> pd.DataFrame:
    """The first n rows in order, at most `cap` per sector (n = len(ranked): the whole order with the cap applied)."""
    per, keep = {}, []
    for code, sector in ranked["sector"].items():
        if per.get(sector, 0) < cap:
            per[sector] = per.get(sector, 0) + 1
            keep.append(code)
            if len(keep) == n:
                break
    return ranked.loc[keep]


def anniversary(d: date, years: int = 1) -> date:
    try:
        return d.replace(year=d.year + years)
    except ValueError:  # 29 February
        return d.replace(year=d.year + years, day=28)


def estimated(df: pd.DataFrame) -> pd.DataFrame:
    """Each name's estimate of its year's return against its market and its rating (stage 51, PLAN.md entry 51 (i)-(j)):
    research's, joined from the members' table (buys.pool, by build()) where `df` has them; else, as for the history's
    frames, which keep no values, the score's part alone (the score's percentile among the frame, centred, times its
    weight) rated by the same bands. `width`: the range that holds the price and the value's range (Hold's measure,
    buys.pool; the history has none);
    `late`: a periodic report announced late and not filed, off every list until it is."""
    if "estimate" in df:
        return df.assign(**{c: df[c] if c in df else np.nan for c in ("width", "place", "gap", "low", "high")},
                         late=df["late"].fillna(False).astype(bool) if "late" in df else False)
    cfg, pct = CONFIG["rating"], df["score"].rank(pct=True)
    rating = np.where(pct >= 1 - cfg["buy_share"], "买入", np.where(pct <= cfg["sell_share"], "卖出", "持有"))
    return df.assign(estimate=pct - 0.5, rating=pd.Series(rating, index=df.index).where(pct.notna()), width=np.nan,
                     low=np.nan, high=np.nan, place=pct, late=False)


def holds(df: pd.DataFrame, n: int, out: pd.Index, current: pd.Index = NONE["hold"], market: str = "") -> pd.DataFrame:
    """The Hold candidates in order (PLAN.md, "Lists"; entry 51 (k)): in Hold's and Sell's field (biggest()), rated 持有
    (estimated(): research's estimate between the 买入 and 卖出 bands, an ordinary return), not `out` (the buys and their
    bench, the Sell names, your vetoes), first those whose price and value agree most closely: the narrowest range that
    holds both the price and the value's range (a value known well but at a tenth of the price, as 宏和科技's, is no
    steady holding; the history has no range: the steadiest prices, the 1-year volatility, the lowest first; then the
    code), at most `per_sector` a sector; the first n are the list, the next `bench` its bench. A `current` Hold
    stays while rated 持有 and within the buffer of that capped order (buffered)."""
    cfg, df = CONFIG["lists"], estimated(df)
    field = df[(df["rating"] == "持有") & ~df["late"] & biggest(df, market, current) & ~df.index.isin(out) & df["vol_1y"].notna()]
    inf = lambda x: x.fillna(np.inf).to_numpy(float)
    field = field.iloc[np.lexsort([field.index.astype(str), inf(field["vol_1y"]), inf(field["width"])])]
    field = capped(field, len(field), cfg["per_sector"])
    members, top, last = int(df["rating"].isin(["买入", "持有", "卖出"]).sum()), CONFIG["rating"]["buy_share"], CONFIG["rating"]["sell_share"]
    where = lambda p: (f"在 {members} 家里排前 {max(1 - p, 0.01):.0%}（前 {top:.0%} 是买入，最后 {last:.0%} 是卖出）" if pd.notna(p) else "居中")
    return field.loc[buffered(field.index, current, n)].iloc[:n + cfg["bench"]].assign(
        reason=lambda h: [f"预期一年回报（对照大盘）{where(p)}；" + (
            f"股价和价值相对接近：对照大盘的价值在现价的 {lo:.0%} 至 {hi:.0%}" if pd.notna(w) else f"股价波动小（近一年年化 {v:.0%}）")
            for p, w, lo, hi, v in zip(h["place"], h["width"], h["low"], h["high"], h["vol_1y"])])


def sells(df: pd.DataFrame, n: int, out: pd.Index = NONE["sell"], current: pd.Index = NONE["sell"],
          market: str = "") -> pd.DataFrame:
    """The Sell list (entry 51 (k)): in Hold's and Sell's field (biggest()), rated 卖出 (estimated(): research's estimate
    in the bottom band), not `out` (the buys and their bench), the lowest estimates first (ties: the smaller free float,
    then the code), at most `per_sector` a sector, the `current` ones kept within the buffer on that capped order
    (buffered: the first 8, then current names within the first 12). With the score's card lines (`weak`: the two
    weakest value and quality components, `risk` the facts; a fall in price isn't a reason to sell, as page 1 says:
    stage 18) and `reason`, what puts it at the bottom (stage 52's meaning): its place, the value well under the price,
    forecasts falling, accruals, dilution, distress, each where it reads as one."""
    cfg, df = CONFIG["lists"], estimated(df)
    field = df[(df["rating"] == "卖出") & ~df["late"] & biggest(df, market, current) & ~df.index.isin(out)]
    value = field["float_value" if "float_value" in field else "mcap"]
    order = pd.DataFrame({"k": field["estimate"], "v": value, "c": field.index.astype(str)}).sort_values(["k", "v", "c"])
    order = capped(field.loc[order.index], len(order), cfg["per_sector"]).index
    sell = field.loc[buffered(order, current, n)[:n]]
    if "why" not in sell or not market:  # the history's frames carry no card lines
        return sell
    used = sorted({c for f in ("value", "quality") for c in FAMILIES[f][market]})
    lines = {code: card_lines(row.drop("ret_6m", errors="ignore"), used, market) for code, row in sell.iterrows()}
    return sell.assign(weak=pd.Series({c: x[1] for c, x in lines.items()}),
                       risk=pd.Series({c: x[2] for c, x in lines.items()}), reason=sell_reasons(df, sell))


def sell_reasons(df: pd.DataFrame, sell: pd.DataFrame) -> pd.Series:
    """Each Sell's reasons in words: its place in the ranking; its value against its market under the price (gap); the
    forecasts cut over 90 days (c_rev); accruals (sta) or new shares (iss) in the market's worst `risky` share; the
    failure logit there too (the non-financials')."""
    risky, fin = CONFIG["lists"]["risky"], df["financial"].astype(bool)
    worst = lambda c: (df[c][~fin] if c == "distress" else df[c]).rank(pct=True, ascending=False) if c in df else pd.Series(dtype=float)
    acc, iss, dis = worst("sta"), worst("iss"), worst("distress")
    members = int(df["rating"].isin(["买入", "持有", "卖出"]).sum())
    out = {}
    for code, r in sell.iterrows():
        why = [f"预期一年回报（对照大盘）在 {members} 家里排在最后 {max(1, math.ceil(r['place'] * 100))}%"
               if pd.notna(r.get("place")) else ""]
        why.append("" if not (pd.notna(r.get("gap")) and r["gap"] < 1) else f"内在价值（对照大盘）只有现价的 {r['gap']:.0%}"
                   if round(r["gap"], 2) else "按现有的预测和账面，普通股几乎算不出内在价值")
        why.append("分析师 3 个月内下调了盈利预测" if pd.notna(r.get("c_rev")) and r["c_rev"] < 0 else "")
        why.append("应计利润在全市场最高的一成（利润里现金少）" if acc.get(code, 1) <= risky else "")
        why.append("股本扩张在全市场最多的一成（摊薄）" if iss.get(code, 1) <= risky else "")
        why.append(f"综合风险（亏损、负债、股价波动和下跌）在非金融股中排前 {math.ceil(dis[code] * 100)}%"
                   if dis.get(code, 1) <= risky else "")
        out[code] = "；".join(x for x in why if x)
    return pd.Series(out, dtype=object)


def kept(df: pd.DataFrame, current: dict[str, pd.Index], prev: pd.DataFrame, vetoes: dict) -> pd.DataFrame:
    """Between reviews (PLAN.md, "Lists": the review calendar): the names the newest earlier report rates (`current`,
    after the results review's removals) on their rows of the review (`prev`: the card, its grades and lines, the
    re-check date), each with today's price. A Buy or Hold name that is no longer scored (a delisting, a suspension,
    missing data: AGENTS.md rule 5) or that you vetoed since is replaced by the next of its bench fixed at the review
    (a Hold name's of its sector first: CSI's reserve list); its bench's rest stays the bench for the results review. A Sell name
    isn't replaced (it has no bench; MSCI's indexes add no name between reviews). Nothing is re-screened."""
    prev = prev[prev["list"].isin(RATED)].drop_duplicates("code").set_index("code")
    live = prev.index.isin(df.index) & ~prev.index.isin(list(vetoes))
    rated_now = set().union(*current.values())
    parts = []
    for kind, reserve in (("buy", "next"), ("hold", "hold_next")):
        names = prev[prev.index.isin(current[kind])]
        bench = prev[(prev["list"] == reserve) & live & ~prev.index.isin(rated_now)].sort_values("rank")
        keep = [names.loc[[c]] for c in names.index if live[prev.index.get_loc(c)]]
        for c in names.index[~names.index.isin(df.index) | names.index.isin(list(vetoes))]:
            same = bench[bench["sector"] == names.at[c, "sector"]] if kind == "hold" else bench.iloc[:0]  # a Buy: the next
            if len(pick := same if len(same) else bench):
                keep.append(pick.iloc[:1])
                bench = bench.drop(pick.index[0])
        keep = pd.concat(keep) if keep else prev.iloc[:0]
        keep = keep.sort_values("rank", kind="stable")  # the review's order
        parts += [keep.assign(list=kind, rank=range(1, len(keep) + 1)),
                  bench.assign(list=reserve, rank=range(len(keep) + 1, len(keep) + len(bench) + 1))]
    sell = prev[prev.index.isin(current["sell"]) & prev.index.isin(df.index)].sort_values("rank")
    out = pd.concat(parts + [sell.assign(list="sell", rank=range(1, len(sell) + 1))]).rename_axis("code")
    now = df.reindex(out.index)
    out["price"], out["price_date"] = now["price"], now["price_date"] if "price_date" in now else out["price_date"]
    out["lot_cost"] = out["price"] * out["lot"]
    return out.reset_index()


def vetoed(market: str, today: date, df: pd.DataFrame) -> dict:
    """Your vetoes in force (verdicts.active): code -> verdict."""
    return {c: v for c, v in verdicts.active(market, today, df["period"].astype(str)).items() if v["verdict"] == "veto"}


def build(df: pd.DataFrame, market: str, today: date, current: dict[str, pd.Index] = NONE,
          prev: pd.DataFrame | None = None, chosen: pd.DataFrame | None = None, rank: pd.DataFrame | None = None) -> pd.DataFrame:
    """The day's three ratings, one row each (COLUMNS): the buys, their bench (it replaces buys the results review
    removes), the Sell names, the Hold names and theirs, and your vetoes (kept out of Buy and Hold); `current`: the
    ratings of the newest earlier report (rated()). At a review (`prev` None, standing()) they are rebuilt: `chosen`,
    the Buy names and their bench in order (buys.choose, without your vetoes), and the buffer keeps `current`'s names;
    between reviews `prev`, the review's rows, stands (kept()). Hold and Sell read research's ranking (`rank`:
    buys.pool, the members' table). A name has one rating: Sell leaves out the buys and their bench, Hold also the
    Sell names. Each rating's re-check date is 12 months after its review (`rated`), its horizon."""
    cfg = CONFIG["lists"]
    vetoes = vetoed(market, today, df)
    df = df.assign(lot=df["lot"] if "lot" in df else LOT[market])
    veto = pd.DataFrame([{"list": "veto", "code": c, "name": df["name"].get(c, ""),
                          "reason": f"你的否决（至 {v['until']}）：{v['reason']}"} for c, v in vetoes.items()])
    if prev is not None:
        return pd.concat([x for x in (kept(df, current, prev, vetoes), veto) if len(x)]).reindex(columns=COLUMNS)
    df["lot_cost"] = df["price"] * df["lot"]
    if rank is not None:
        df = df.join(rank[["estimate", "rating", "place", "gap", "width", "low", "high", "late"]])
    order = ranked(df)  # ties: score.ranked
    chosen = (chosen if chosen is not None else df.iloc[:0])
    chosen = chosen[~chosen.index.isin(list(vetoes))]
    lines_ = [c for c in chosen.columns if c not in df.columns]  # the case and the card's lines (buys.lines)
    picked = df.loc[chosen.index].join(chosen[lines_])
    buys, bench = picked.iloc[:cfg["buys"]], picked.iloc[cfg["buys"]:]
    taken = buys.index.union(bench.index)
    sell = sells(order, cfg["sells"], taken, current["sell"], market)
    held = holds(order, cfg["holds"], taken.union(sell.index).union(list(vetoes)), current["hold"], market)
    k = cfg["holds"]
    parts = [buys.assign(list="buy", rank=range(1, len(buys) + 1)),
             bench.assign(list="next", rank=range(len(buys) + 1, len(buys) + len(bench) + 1)),
             held.iloc[:k].assign(list="hold", rank=range(1, min(k, len(held)) + 1)),
             held.iloc[k:].assign(list="hold_next", rank=range(k + 1, len(held) + 1)),
             sell.assign(list="sell", rank=range(1, len(sell) + 1)), veto]
    out = pd.concat([p.rename_axis("code").reset_index() if "code" not in p else p for p in parts if len(p)])
    out.loc[out["list"] != "veto", ["recheck", "rated"]] = [anniversary(today).isoformat(), today.isoformat()]
    return out.reindex(columns=COLUMNS)
