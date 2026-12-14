"""Buy (stage 51; PLAN.md "Lists", Buy, and entry 51 (h)-(k)): ten names per market, the best-ranked by research's
estimate that can be bought and have an investment case, as a sell-side analyst's buy list (no sector places and no
amounts: no portfolio).

- The ranking (pool()): each member's estimate of its year's return against its market, its place and its rating, read
  from the members' table (market.values: each member's research report's own appraisal and rule, stage 49d). 买入 is
  the top of that ranking (judge.verdict). A table without estimates (saved before stage 51) gives no review: the
  newest earlier lists stand (rule 4).
- The cases (cases()), each tested by the type's own measures:
  - 护城河，价格合理 (moat): research's graded moat (value.moat, the main method's: the return on capital without
    acquired goodwill against the WACC; banks, insurers and brokers the return on equity against the cost of equity),
    read over at least MOAT_YEARS of its last 10 years, beaten in most of them (track above half), its median above the
    stable cost (edge above 0). Morningstar's wide moat is excess returns near certain for 10 years and more likely
    than not for 20 (Wide Moat Focus methodology, 2024); Mauboussin and Callahan (2016): the spread and how long it
    lasts. The fair price: its value against its market at or above the price (gap >= 1). No momentum test (a great
    business often gets cheap while its price falls).
  - 低估修复 (recovery): cheap on normal earnings (the 8-year scaled profit's E/P in its sector's cheaper half: stage
    50's normal year, so not a peak year); the strength to wait (Campbell-Hilscher-Szilagyi distress in the safer half
    of the scored non-financials; a financial has no such score and passes); and evidence of a turn: the forecasts
    revised up over 90 days, or its latest fiscal year's margin or revenue above the year before's. Piotroski (2000)
    finds such signals mark the losers among large firms more than they pick winners: here they guard against value
    traps.
  Forecasts revised down over 90 days is a broken thesis for either case (the test Novo would have failed).
- The strength (strength()): each case's measures as percentiles among the candidates, averaged with equal weights; it
  names the stronger case where a name has both (stage 51's history found no consistent gain from ranking by it).
  Moat: the track, the edge, gross profit over assets (Novy-Marx 2013; banks have none: the middle), the margin held
  (its latest fiscal year's over its own 10-year median) and its 5-year revenue growth. Recovery: the normal-earnings
  E/P, safety (lower distress) and the share of turn signals.
- The order (order()): the estimate, then the larger market value, then the code; the buffer (lists.buffered, sized
  for 10); at most `buy_cap` names per sector (the risk check, BACKTEST.md section 51); then the bench.
- One assessment (confirm()): each finalist in order gets its research report built the same day; it stays only where
  research rates it 买入 and its own sheet passes the same case, so a card and the report show one value and one case.
  A finalist fails here only on what the table can't read: a price moved since the snapshot, a HK or CN report
  announced late, results released since the inputs were last kept."""

import logging
from datetime import date

import numpy as np
import pandas as pd

from stockreport import history, lists
from stockreport.config import CONFIG, DATA
from stockreport.signals import MIDDLE, STALE_YEARS

log = logging.getLogger(__name__)
MOAT_YEARS = 8  # years of returns read for the moat case, of the last WINDOW
WINDOW = 10
CASES = {"moat": "护城河，价格合理", "recovery": "低估修复"}
CANDIDATES = DATA / "buy_candidates.csv"  # each review's names with a case: the Buy's broad group in the record (track)
MOAT = ["track", "edge", "gpa", "held", "growth"]
RECOVERY = ["p_ep8", "safety", "turn"]


def pool(market: str, today: date, t: pd.DataFrame | None = None) -> pd.DataFrame | None:
    """Each member's research rating and ranking from the members' table (market.values: the report's own appraisal and
    rule): code, rating, estimate, place (rank_pct), gap (its value against its group's centre over the price), low
    and high (the same for its value's range), width (the log range that holds both the price and the value's range:
    Hold's measure), level, main, type, late (a US periodic report announced late) and its graded moat (track, edge, years). None: a table
    without estimates (saved before stage 51, kept until the new inputs are; or none at all)."""
    from stockreport.research import market as members
    t = members.values(market, today) if t is None else t
    if "estimate" not in t:
        return None
    t = t.set_index("code")
    gap = t["gap"].astype(float)
    low, high = (t[k] * gap / t["ratio"].where(t["ratio"] > 0) for k in ("bear", "bull"))
    return pd.DataFrame({"rating": t["rating"], "estimate": t["estimate"].astype(float), "place": t["rank_pct"],
                         "gap": gap, "low": low, "high": high,
                         "width": np.log(high.clip(lower=1.0) / low.clip(lower=1e-9, upper=1.0)),
                         "level": t["level"], "main": t["main"], "type": t["type"],
                         "late": t["late"].fillna(False).astype(bool) if "late" in t else False,
                         "track": t["track"], "edge": t["edge"], "years": t["moat_years"]})


def record(market: str, day: str, years: pd.DataFrame | None = None) -> pd.DataFrame:
    """Per company, from its last WINDOW fiscal years public by `day` (history.YEARS; none where the latest is more than
    STALE_YEARS old, as signals.long_run): gpa (the latest year's gross profit over total assets), held (its margin, core
    profit over revenue, less its median over the years), growth (revenue's yearly growth over the last 5 years),
    margin_up and revenue_up (the latest year's above the year before's: True / False, NaN where either is missing)."""
    y = history.YEARS[market]() if years is None else years
    y = y[(y["avail"] != "") & (y["avail"] <= day)].sort_values(["code", "year"]).groupby("code").tail(WINDOW).copy()
    y["margin"] = y["core"] / y["rev"].where(y["rev"] > 0)
    g = y.groupby("code")
    last = g.nth(-1).set_index("code")
    prev, five = (g.nth(i).set_index("code").reindex(last.index) for i in (-2, -6))
    up = lambda a, b: (a > b).where(a.notna() & b.notna())
    out = pd.DataFrame({"gpa": last["gm"] * last["rev"] / last["assets"],
                        "held": last["margin"] - g["margin"].median(),
                        "growth": (last["rev"] / five["rev"].where(five["rev"] > 0)) ** 0.2 - 1,
                        "margin_up": up(last["margin"], prev["margin"]), "revenue_up": up(last["rev"], prev["rev"])})
    return out[last["year"] >= int(day[:4]) - STALE_YEARS]


def cases(df: pd.DataFrame, moat: pd.DataFrame) -> pd.DataFrame:
    """The candidates' cases (the module's docstring): `df` their rows of the scored snapshot joined with record() and
    a `safe` column (True: in the safer half on distress, or a financial), `moat` their ranking's columns (track, edge,
    years, gap: pool()). Adds track, edge, years, gap, turn, safety, moat_ok, recovery_ok, the strength of each and the
    stronger case (case, strength); a name with neither case, or whose forecasts were cut, has none."""
    d = df.join(moat[["track", "edge", "years", "gap"]])
    rev = d["c_rev"] if "c_rev" in d else pd.Series(np.nan, index=d.index)
    signals = pd.concat([(rev > 0).where(rev.notna()), d["margin_up"], d["revenue_up"]], axis=1).astype(float)
    d["turn"] = signals.mean(axis=1)
    d["safety"] = -d["distress"]
    d["moat_ok"] = (d["years"] >= MOAT_YEARS) & (d["track"] > 0.5) & (d["edge"] > 0) & (d["gap"] >= 1) & ~(rev < 0)
    d["recovery_ok"] = (d["p_ep8"] >= MIDDLE) & d["safe"] & (signals.max(axis=1) > 0) & ~(rev < 0)
    for name, cols in (("moat", MOAT), ("recovery", RECOVERY)):
        d[f"s_{name}"] = strength(d, cols)
    s = pd.concat([d["s_moat"].where(d["moat_ok"]), d["s_recovery"].where(d["recovery_ok"])], axis=1)
    d["case"] = np.where(s.iloc[:, 0].fillna(-1) >= s.iloc[:, 1].fillna(-1), "moat", "recovery")
    d["case"] = d["case"].where(s.notna().any(axis=1))
    d["strength"] = s.max(axis=1)
    return d


def strength(d: pd.DataFrame, cols: list[str]) -> pd.Series:
    """The equal-weighted mean of the measures' percentiles among `d` (missing: the middle), as a percentile among `d`."""
    return d[cols].astype(float).rank(pct=True).fillna(MIDDLE).mean(axis=1).rank(pct=True)


def order(d: pd.DataFrame, current: pd.Index, n: int, cap: int | None) -> pd.DataFrame:
    """The names with a case in order (the estimate, then the larger market value, then the code), the buffer applied
    for n places (lists.buffered), at most `cap` a sector (None: no limit)."""
    d = d[d["case"].notna()]
    key = pd.DataFrame({"s": d["estimate"].round(9).to_numpy(), "v": d["mcap"].to_numpy(), "c": d.index.astype(str)})
    d = d.iloc[key.sort_values(["s", "v", "c"], ascending=[False, False, True], kind="stable").index]
    d = d.loc[lists.buffered(d.index, current, n)]
    return lists.capped(d, len(d), cap) if cap else d


def safe(df: pd.DataFrame) -> pd.Series:
    """In the safer half of the scored non-financials on distress (a financial: True; no score: False)."""
    fin = df["financial"].astype(bool)
    return fin | (df["distress"][~fin].rank(pct=True) <= MIDDLE).reindex(df.index, fill_value=False)


def candidates(df: pd.DataFrame, market: str, today: date, rated: pd.DataFrame, current: pd.Index,
               out: pd.Index = pd.Index([])) -> pd.DataFrame:
    """The day's names with a case in order, before the sector cap (confirm): the scored snapshot `df` (by code) less
    `out` (your vetoes), research's 买入 (`rated` by pool(): the top of the ranking, with each member's estimate and
    graded moat) that can be bought (lists.buyable) and has no periodic report announced late, the cases and the order."""
    rec = record(market, today.isoformat())
    d = df.assign(safe=safe(df)).join(rec).join(rated[["estimate"]])
    top = rated.index[(rated["rating"] == "买入") & ~rated["late"]]
    ok = d.index.isin(top) & lists.buyable(d, market).to_numpy() & ~d.index.isin(out)
    return order(cases(d[ok], rated), current, CONFIG["lists"]["buys"], None)


def passes(case: str, v: dict) -> bool:
    """Whether a finalist's research report (`v`, rating.build) carries its case: rated 买入 with no periodic report
    late, and for the moat its own graded moat (on the report's full sheet) and its value at or above the price pass
    the same test."""
    if v.get("rating") != "买入" or v.get("late"):
        return False
    m = (((v.get("methods") or {}).get(v.get("main")) or {}).get("moat")) or {}
    return case == "recovery" or (m.get("n") or 0) >= MOAT_YEARS and (m.get("track") or 0) > 0.5 and (m.get("edge") or 0) > 0 \
        and (v.get("gap") or 0) >= 1


def confirm(c: pd.DataFrame, market: str, today: date, need: int, cap: int | None = None) -> pd.DataFrame:
    """The first `need` of the candidates `c` (in order, at most `cap` a sector) whose research report, built today, rates
    them 买入 with the same case (passes); the card's lines from that report (lines()). Each name left out is logged with
    research's reason."""
    from stockreport.research import rating
    kept, sectors = [], []
    for code, r in c.iterrows():
        if len(kept) == need:
            break
        if cap and sectors.count(r["sector"]) >= cap:
            continue
        try:
            v = rating.build(market, code, today)
        except Exception as e:  # a report that can't be built: the next name (AGENTS.md rule 5)
            log.warning("%s %s Buy finalist: research failed: %s: %s", market.upper(), code, type(e).__name__, e)
            continue
        if not passes(r["case"], v):
            log.warning("%s %s Buy finalist left out: research %s (ranked %s up, value %s the price%s%s)%s", market.upper(), code,
                        v.get("rating"), f"{v['place']:.0%}" if v.get("place") is not None else "-",
                        f"{v['gap']:.2f}x" if v.get("gap") else "-", "; late" if v.get("late") else "",
                        f"; {v['reason']}" if v.get("reason") else "",
                        "; its case fails on the report's sheet" if v.get("rating") == "买入" and not v.get("late") else "")
            continue
        kept.append(r.to_frame().T.assign(**lines(r, v)))
        sectors.append(r["sector"])
    return pd.concat(kept) if kept else c.iloc[:0]


def lines(r: pd.Series, v: dict) -> dict:
    """The card's lines (stage 51 (f)) from the row's case and its research report: the case and its evidence, the cash
    the holder can receive, what the price assumes, what the holder loses if it is wrong, what would change the call."""
    from stockreport.research import compare
    from stockreport.research import pct, price
    q, u, m = v["currency"], v["uncertainty"], (((v.get("methods") or {}).get(v["main"]) or {}).get("moat")) or {}
    if r["case"] == "moat":
        capital = v["main"] in ("dcf", "dcf_normal")
        why = (f"近 {m['n']} 年里 {round(m['track'] * m['n'])} 年{'资本回报（不含收购商誉）' if capital else '净资产回报'}高于"
               f"{'资本' if capital else '股权'}成本，中位数比长期成本高 {pct(m['edge'])}")
        why += f"；毛利是总资产的 {pct(r['gpa'], digits=0)}" if pd.notna(r.get("gpa")) else ""
        why += (f"；最近一年利润率比自己 10 年中位数{'高' if r['held'] >= 0 else '低'} {abs(r['held']) * 100:.1f} 个百分点"
                if pd.notna(r.get("held")) else "")
        why += f"；营收近 5 年每年 {pct(r['growth'], True)}" if pd.notna(r.get("growth")) else ""
    else:
        rev = r.get("c_rev")
        turn = [w for w, ok in (("分析师 3 个月内上调了盈利预测", pd.notna(rev) and rev > 0), ("最新财年利润率回升", r.get("margin_up") is True
                or r.get("margin_up") == 1), ("最新财年营收回升", r.get("revenue_up") is True or r.get("revenue_up") == 1)) if ok]
        why = (f"按近 8 年平均利润算的盈利收益率高于同行里 {r['p_ep8']:.0%} 的公司（不按一年的高点算）；"
               + ("金融股不算财务困境概率" if r["financial"] else "财务困境概率在非金融股里属较安全的一半")
               + "；好转迹象：" + "、".join(turn))
    fair, bear = v["fair_relative"], v["bear"] * v["fair_relative"] / v["fair_value"]
    value = (f"对照大盘的价值 {price(fair, q)}，现价是它的 {v['price_to_fair']:.0%}（价值区间{compare.LEVEL[u['level']]}）；"
             f"预期一年回报（对照大盘）在 {v['members']} 家成分股里排前 {pct(max(1 - v['place'], 0.01), digits=0)}")
    below = bear < v["price"]
    return {"case_line": f"{CASES[r['case']]}：{why}", "value_line": value, "cash_line": compare.cash_line(v),
            "assumes_line": compare.assumes_line(v) or "",
            "bear_line": f"{'看错时' if below else '情景最差时'}：价值（对照大盘）{price(bear, q)}，{'比' if below else '仍比'}现价"
                         f"{'低' if below else '高'} {abs(bear / v['price'] - 1):.0%}" + ("" if below else
                         "；真看错，错在情景没算进去的利润、债务或利率"),
            "wrong_line": compare.wrong_line(v), "value": fair, "track": m.get("track"), "edge": m.get("edge"),
            "years": m.get("n")}


def choose(df: pd.DataFrame, market: str, today: date, current: pd.Index, out: pd.Index) -> pd.DataFrame:
    """A review's Buy names and bench in order (n + `buy_bench`), each confirmed by its research report built today."""
    cfg = CONFIG["lists"]
    rated = pool(market, today)
    if rated is None:  # rule 4: the market's newest earlier lists stand, with their date
        raise RuntimeError(f"{market.upper()} members' table has no research ranking yet (saved before stage 51); "
                           "the report keeps the newest earlier lists")
    codes = rated.index[rated["rating"] == "买入"]
    c = candidates(df, market, today, rated, current, out)
    log.info("%s Buy: %d members rated 买入, %d with a case", market.upper(), len(codes), len(c))
    save(market, today, c.index)
    return confirm(c, market, today, cfg["buys"] + cfg["buy_bench"], cfg["buy_cap"].get(market) or None)


def save(market: str, today: date, codes: pd.Index) -> None:
    """The review's candidates (the names with a case) to CANDIDATES, replacing the same day's."""
    old = pd.read_csv(CANDIDATES, dtype=str) if CANDIDATES.exists() else pd.DataFrame(columns=["date", "market", "code"])
    old = old[(old["date"] != today.isoformat()) | (old["market"] != market)]
    new = pd.DataFrame({"date": today.isoformat(), "market": market, "code": codes.astype(str)})
    pd.concat([old, new]).to_csv(CANDIDATES, index=False)


def group(market: str, day: str) -> pd.Index | None:
    """A review's candidates (save), the Buy's broad group; None for a day without them (a report before stage 51)."""
    if not CANDIDATES.exists():
        return None
    t = pd.read_csv(CANDIDATES, dtype=str)
    t = t[(t["date"] == day) & (t["market"] == market)]
    return pd.Index(t["code"]) if len(t) else None
