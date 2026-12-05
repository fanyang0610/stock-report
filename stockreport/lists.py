"""The three ratings (PLAN.md, "Lists"), each market's top candidates, rated as a sell-side analyst rates stocks,
without anyone's portfolio: 买入 (Buy, expected to beat the market) the 20-name portfolio from the whole scored market
(each sector its places by its share of the market's free-float value, filled by its best scores, equal amounts;
Quantitative Value's screen first); 持有 (Hold, expected in line with it) the 10 steadiest prices among the largest
names at the middle of the score; 卖出 (Sell) the 10 most expensive, lowest-quality and most distressed among the
largest (CN: the most expensive on E/P and the strongest trading surge), outside momentum's top fifth: the rule's
weakest names, which our history doesn't show to lag (stage 43, PLAN.md "Lists"), so the page doesn't call them
expected to. The ratings change at a review, the month's first report (stage 18): a name rated in the
newest earlier report keeps its rating there until it falls well past the cut (buffered: MSCI's and CSI's 20%
buffer); between reviews the names stand (standing(), kept()) and only prices and removals change."""

import logging
import math
from datetime import date

import numpy as np
import pandas as pd

from stockreport import verdicts
from stockreport.config import CONFIG, DATA, REPORTS
from stockreport.score import DIGITS, card_lines, grade, ranked
from stockreport.signals import FAMILIES, MIDDLE

log = logging.getLogger(__name__)
LOT = {"cn": 100, "us": 1}  # HK: each stock's board lot (HKEX)
PARTNERSHIP = r"(?:\bL\.?P\.?|Limited Partnership)$"  # US master limited partnerships (K-1 units)
PICKS = DATA / "picks.csv"  # every report's ratings, each day's last build (written by track.log_picks)
NONE = {"buy": pd.Index([]), "hold": pd.Index([]), "sell": pd.Index([])}
COLUMNS = ["list", "rank", "code", "name", "sector", "weight", "price", "price_date", "lot", "lot_cost", "score",
           "score_rank", "f_value", "f_quality", "f_momentum", "g_value", "g_quality", "g_momentum", "vol_1y", "why", "weak", "risk", "status", "reason", "recheck", "period", "np_ytd", "np_ttm",
           "report_currency", "industry", "sector_share", "rated"]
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
    the calendar or are gone, so the ratings are reviewed rather than guessed)."""
    log_ = reports(market, today)
    if log_.empty or (last := log_["date"].max())[:7] != today.isoformat()[:7]:
        return None
    path = REPORTS / last / f"{market}_lists.csv"
    rows = pd.read_csv(path, dtype={"code": str, "price_date": str, "recheck": str, "period": str, "rated": str},
                       encoding="utf-8-sig") if path.exists() else None
    if rows is None or "rated" not in rows or rows["rated"].isna().all():
        log.warning("%s: no review rows in %s; today's build is a review", market.upper(), path)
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


def screened(df: pd.DataFrame) -> pd.Series:
    """Quantitative Value's first step (Gray and Carlisle 2012): the `screen` share of non-financials most likely to
    fail (Campbell-Hilscher-Szilagyi, signals.distress) or with the largest scaled total accruals (sta: the latest
    fiscal year's working-capital increase less depreciation over assets, Sloan 1996) can't be bought; they stay
    scored and can be rated Sell. A stock without the figure isn't screened."""
    share, fin = CONFIG["lists"]["screen"], df["financial"].astype(bool)
    worst = lambda x: x[~fin].rank(pct=True, ascending=False) <= share
    sta = df["sta"] if "sta" in df else pd.Series(np.nan, index=df.index)
    return (worst(df["distress"]) | worst(sta)).reindex(df.index, fill_value=False)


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


def sell_words(market: str) -> str:
    """What Sell's measure weighs (junk()), for the headings and the review's card."""
    return "市盈率高（亏损的按正常年份利润算）、近一个月交易比平时活跃的" if market == "cn" else "又贵、质量差或财务风险高的"


def buyable(df: pd.DataFrame, market: str) -> pd.Series:
    """Can be bought: not screened; not a small cap (large()); not a partnership (a non-US holder pays 10% of a sale's
    gross proceeds and withholding on distributions; the S&P 500 excludes them). The rest stay scored and can be rated
    Hold or Sell."""
    return ~screened(df) & large(df, market) & ~df["name"].astype(str).str.contains(PARTNERSHIP)


def slots(weights: pd.Series, n: int, room: pd.Series) -> pd.Series:
    """n places split by weight, rounded by the largest remainders (Hamilton), no group given more than its `room`
    (members); a full group's share goes to the others."""
    out, room = pd.Series(0, index=weights.index), room.reindex(weights.index).fillna(0)
    while (left := n - out.sum()) > 0 and (open_ := weights[out < room]).sum() > 0:
        q = open_ / open_.sum() * left
        add = np.minimum(np.floor(q), room[q.index] - out[q.index]).astype(int)
        rest = (q - add).where(add < room[q.index] - out[q.index]).dropna().sort_values(ascending=False, kind="stable")
        add[rest.index[:max(left - add.sum(), 0)]] += 1
        out[add.index] += add
    return out


def positions(df: pd.DataFrame, n: int, market: str, current: pd.Index = NONE["buy"]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """The n buys and the bench (the next one in each sector held), from the scored stocks that can be bought. Each
    sector gets places by its share of the scored market's free-float value (float_value, universe.py), filled by its
    best scores, the `current` buys kept within the buffer (buffered: with k places, while within the sector's best
    ceil(1.2 k)); equal amounts."""
    share = df.groupby("sector")["float_value" if "float_value" in df else "mcap"].sum()
    field = df[buyable(df, market)]
    k = slots(share, n, field["sector"].value_counts())
    buys, bench = [], []
    for sector, g in field[field["sector"].map(k) > 0].groupby("sector"):
        g = g.loc[buffered(ranked(g).index, current, k[sector])]
        buys.append(g.iloc[:k[sector]])
        bench.append(g.iloc[k[sector]:k[sector] + 1])
    buys = ranked(pd.concat(buys))
    return buys.assign(weight=1 / len(buys)), pd.concat(bench)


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


def position(df: pd.DataFrame) -> pd.Series:
    """Each name's place in the score's order as a share of the names (0: the best)."""
    order = ranked(df)
    return pd.Series(np.arange(len(order)) / max(len(order), 1), index=order.index).reindex(df.index)


def holds(df: pd.DataFrame, n: int, out: pd.Index, current: pd.Index = NONE["hold"], market: str = "") -> pd.DataFrame:
    """The Hold candidates in order (PLAN.md, "Lists"): in Hold's and Sell's field (biggest()), those in the middle fifth
    of the market's score (`middle`: leaning neither to the top nor to the bottom), not screened (screened()) nor `out`
    (the buys and their bench, the Sell names, your vetoes), the steadiest prices first (1-year volatility of daily
    returns, the lowest first; then the code), at most `per_sector` a sector; the first n are the list, the next `bench`
    its bench. A `current` Hold stays within the buffer: the band and the field widened by `buffer` (the middle fifth's
    20%: 36% to 64%; the field's count × 1.2), and its place among the capped order (buffered)."""
    cfg, order, at = CONFIG["lists"], ranked(df), position(df)
    (lo, hi), b, cur = cfg["middle"], cfg["buffer"], df.index.isin(current)
    pad = b * (hi - lo)
    band = ((at >= lo) & (at < hi)) | (cur & (at >= lo - pad) & (at < hi + pad))
    field = df[band & biggest(df, market, current) & ~screened(df) & ~df.index.isin(out) & df["vol_1y"].notna()]
    field = field.iloc[np.lexsort([field.index.astype(str), field["vol_1y"].to_numpy()])]
    field = capped(field, len(field), cfg["per_sector"])
    return field.loc[buffered(field.index, current, n)].iloc[:n + cfg["bench"]].assign(
        reason=lambda h: [f"评分居中（全市场 {len(df)} 只中第 {r} 名）；股价波动小（近一年年化 {v:.0%}）"
                          for r, v in zip(order.index.get_indexer(h.index) + 1, h["vol_1y"])])


def cn_ep(df: pd.DataFrame) -> pd.Series:
    """The E/P CN's Sell measure ranks (stage 43): 扣非 TTM over the value; a loss-maker on its normal year's profit
    (c_ep8: the 5-8-year average ROA × today's assets over the value, signals.long_run), so a trough year isn't read as
    the dearest price (Damodaran, Investment Valuation ch. 22: normalize when the current year isn't a normal one); a
    normal year that is a loss too, or unknown (under 5 fiscal years: a recent listing), at the bottom, every such loss
    alike: its trailing year is a loss, and Liu, Stambaugh and Yuan sort every loss into the growth leg and give a loss
    one dummy, whatever its size (ranking losses by size read a deeper loss for the price, a cheaper stock on sales and
    book, as the dearer one). A missing E/P stays missing (the middle in junk())."""
    col = lambda c: df[c] if c in df else pd.Series(np.nan, index=df.index)
    ep, normal = col("c_ep"), col("c_ep8")
    return ep.where(ep > 0, normal.where(normal > 0, 0.0)).where(ep.notna())


def junk(df: pd.DataFrame, market: str = "") -> pd.Series:
    """Sell's measure, the lower the more a Sell. The US and HK: the mean of the value family, the quality family and
    safety (1 - the percentile of Campbell-Hilscher-Szilagyi's failure logit, signals.distress, outside the financial
    sector; missing, as for the financial sector, at the middle): the short side of Novy-Marx's (2013) profitable value
    and of Asness, Frazzini and Pedersen's quality minus junk (2019), whose safety includes the failure scores; Campbell,
    Hilscher and Szilagyi (2008) found the likeliest to fail earn the least. CN (stage 29; losses stage 43): the mean of
    E/P's percentile (cn_ep: 扣非 TTM, a loss on its normal year) and 1 - abnormal turnover's
    (universe.abnormal_turnover), both across the scored market and missing at the middle: the short legs of Liu,
    Stambaugh and Yuan's (2019) VMG and PMO, whose E/P subsumes the A-share ROE and volatility anomalies, while the
    distress anomaly has no support in emerging markets (Eisdorfer, Goyal and Zhdanov 2018). Stage 43 rebuilt both
    factors (correlation 0.99 with the published ones) and found their short legs lag over one month across the market
    but not among the 400 largest over 12 months, and no candidate's weakest tenth lagged in both halves of any
    market's history: the rule stands, its names aren't called expected to lag (docs/BACKTEST.md section 43). Weak
    momentum doesn't count towards Sell: losers rebound when markets turn (Daniel and Moskowitz 2016); strong momentum
    keeps a name off the list (sells())."""
    if market == "cn":
        turn = df["abturn"] if "abturn" in df else pd.Series(np.nan, index=df.index)
        return ((cn_ep(df).rank(pct=True).fillna(MIDDLE) + (1 - turn.rank(pct=True)).fillna(MIDDLE)) / 2).round(DIGITS)
    risk = df["distress"].rank(pct=True)
    return ((df["f_value"] + df["f_quality"] + (1 - risk).fillna(MIDDLE)) / 3).round(DIGITS)


def ep_words(x: float, typical: float, normal: float = np.nan) -> str:
    """E/P in words, for a CN Sell card, beside the scored market's median P/E (what it is ranked against); a loss with
    its normal year's P/E (cn_ep) or the normal year's loss."""
    usual = f"，全市场一般 PE {1 / typical:.1f}" if typical > 0 else ""
    if x > 0:
        return f"扣非市盈率在全市场偏高（PE {1 / x:.1f}{usual}）"
    year = (f"按正常年份利润 PE {1 / normal:.1f}" if normal > 0 else "正常年份也亏损" if normal <= 0
            else "没有足够年份的利润算正常年份")
    return f"近 12 个月扣非亏损，{year}{usual}"


def surge_words(x: float, typical: float) -> str:
    """Abnormal turnover in words, for a CN Sell card, beside the scored market's median (the whole market's turnover
    moves too: on 2026-11-27 its median was 0.8)."""
    return f"近一个月换手率是过去一年平均的 {x:.1f} 倍（全市场一般 {typical:.1f} 倍）"


def sells(df: pd.DataFrame, n: int, out: pd.Index = NONE["sell"], current: pd.Index = NONE["sell"],
          market: str = "") -> pd.DataFrame:
    """The Sell list: in Hold's and Sell's field (biggest()), not `out` (the buys and their bench), not in momentum's
    top fifth (grade A: among the year's strongest winners value and the failure risk don't predict lagging, Asness
    1997; a protection like the buys' screen, so not buffered), the lowest of junk() (ties: the smaller free float,
    then the code), at most `per_sector` a sector, the `current` ones kept within the buffer on that capped order
    (buffered: the first 8, then current names within the first 12). With the score's card lines, `weak` names the
    two weakest value and quality components, `risk` the facts and the weakest of those two families (a fall in price
    isn't a reason to sell, as page 1 says: stage 18) and `reason` the failure logit's place when in the riskiest
    `risky` share, in words that say what it weighs. CN's lines are its measure's two parts where each reads as a
    reason (below the middle): E/P and the trading surge, each against the scored market; no failure line."""
    cfg, key = CONFIG["lists"], junk(df, market)
    field = df[biggest(df, market, current) & ~df.index.isin(out) & (grade(df["f_momentum"]) != "A")]
    value = field["float_value" if "float_value" in field else "mcap"]
    order = pd.DataFrame({"k": key[field.index], "v": value, "c": field.index.astype(str)}).sort_values(["k", "v", "c"])
    order = capped(field.loc[order.index], len(order), cfg["per_sector"]).index
    sell = field.loc[buffered(order, current, n)[:n]]
    if "why" not in sell or not market:  # the history's frames carry no card lines
        return sell
    if market == "cn":
        surge = df["abturn"].rank(pct=True) if "abturn" in df else pd.Series(np.nan, index=df.index)
        ep = cn_ep(df).rank(pct=True)
        lines = {code: "；".join([ep_words(row["c_ep"], df["c_ep"].median(), row.get("c_ep8", np.nan))] * bool(ep[code] < MIDDLE) +
                                [surge_words(row.get("abturn"), df["abturn"].median())] * bool(surge[code] > MIDDLE))
                 for code, row in sell.iterrows()}
        return sell.assign(weak=pd.Series(lines), risk=pd.Series(lines), reason="")
    used = sorted({c for f in ("value", "quality") for c in FAMILIES[f][market]})
    risk = df["distress"].rank(pct=True, ascending=False)
    lines = {code: card_lines(row.drop("ret_6m", errors="ignore"), used, market) for code, row in sell.iterrows()}
    reason = {code: f"综合风险（亏损、负债、股价波动和下跌）在全市场非金融股中排前 {math.ceil(risk[code] * 100)}%"
              if risk.get(code, 1) <= cfg["risky"] else "" for code in sell.index}  # the grades are on the card
    return sell.assign(weak=pd.Series({c: x[1] for c, x in lines.items()}),
                       risk=pd.Series({c: x[2] for c, x in lines.items()}), reason=pd.Series(reason))


def kept(df: pd.DataFrame, current: dict[str, pd.Index], prev: pd.DataFrame, vetoes: dict) -> pd.DataFrame:
    """Between reviews (PLAN.md, "Lists": the review calendar): the names the newest earlier report rates (`current`,
    after the results review's removals) on their rows of the review (`prev`: the card, its grades and lines, the
    re-check date), each with today's price. A Buy or Hold name that is no longer scored (a delisting, a suspension,
    missing data: AGENTS.md rule 5) or that you vetoed since is replaced by the next of its bench fixed at the review,
    of its sector first (CSI's reserve list); its bench's rest stays the bench for the results review. A Sell name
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
            same = bench[bench["sector"] == names.at[c, "sector"]]
            if len(pick := same if len(same) else bench):
                keep.append(pick.iloc[:1])
                bench = bench.drop(pick.index[0])
        keep = pd.concat(keep) if keep else prev.iloc[:0]
        keep = keep.sort_values("score", ascending=False, kind="stable") if kind == "buy" else \
            keep.iloc[np.lexsort([keep.index.astype(str), keep["vol_1y"].to_numpy()])]
        parts += [keep.assign(list=kind, rank=range(1, len(keep) + 1)),
                  bench.assign(list=reserve, rank=range(len(keep) + 1, len(keep) + len(bench) + 1))]
    sell = prev[prev.index.isin(current["sell"]) & prev.index.isin(df.index)].sort_values("rank")
    out = pd.concat(parts + [sell.assign(list="sell", rank=range(1, len(sell) + 1))]).rename_axis("code")
    now = df.reindex(out.index)
    out["price"], out["price_date"] = now["price"], now["price_date"] if "price_date" in now else out["price_date"]
    out["lot_cost"] = out["price"] * out["lot"]
    out.loc[out["list"] == "buy", "weight"] = 1 / max((out["list"] == "buy").sum(), 1)
    return out.reset_index()


def build(df: pd.DataFrame, market: str, today: date, current: dict[str, pd.Index] = NONE,
          prev: pd.DataFrame | None = None) -> pd.DataFrame:
    """The day's three ratings, one row each (COLUMNS): the buys, their bench (it replaces buys the results review
    removes), the Sell names, the Hold names and theirs, and your vetoes (kept out of Buy and Hold); `current`: the
    ratings of the newest earlier report (rated()). At a review (`prev` None, standing()) they are rebuilt and the
    buffer keeps `current`'s names; between reviews `prev`, the review's rows, stands (kept()). A name has one
    rating: Sell leaves out the buys and their bench, Hold also the Sell names. Each rating's re-check date is 12
    months after its review (`rated`), its horizon."""
    cfg = CONFIG["lists"]
    vetoes = {c: v for c, v in verdicts.active(market, today, df["period"].astype(str)).items() if v["verdict"] == "veto"}
    df = df.assign(lot=df["lot"] if "lot" in df else LOT[market])
    veto = pd.DataFrame([{"list": "veto", "code": c, "name": df["name"].get(c, ""),
                          "reason": f"你的否决（至 {v['until']}）：{v['reason']}"} for c, v in vetoes.items()])
    if prev is not None:
        return pd.concat([x for x in (kept(df, current, prev, vetoes), veto) if len(x)]).reindex(columns=COLUMNS)
    df["lot_cost"] = df["price"] * df["lot"]
    value = df["float_value" if "float_value" in df else "mcap"]
    df["sector_share"] = df["sector"].map(value.groupby(df["sector"]).sum() / value.sum())
    order = ranked(df)  # ties: score.ranked
    buys, bench = positions(order[~order.index.isin(list(vetoes))], cfg["buys"], market, current["buy"])
    bench = ranked(bench)  # each replaces a removed buy of its sector (review.apply)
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
