"""The three lists of a market (docs/PLAN.md, "The lists"): ten 买入, ten 持有 and ten 卖出 from the valuation's ratings
(valuation.valued), without anyone's portfolio.

- 买入 and 持有: rated so, the best by the order (valuation.ORDER: value, quality and momentum in equal parts, in the US
  quality and momentum; a company no analyst forecasts has none). 卖出: rated 卖出, the worst by it.
- In the US the order foretells nothing within a rating, so it only says which fifth of each rating qualifies, and the
  largest by order times market value are taken, as S&P builds its quality index.

The lists are chosen in the month's first report. On the other days a name stays as long as the day's valuation still
rates it that way, so a list never says one thing and the same day's company report another; the next in line takes the
place of a name that is rated differently, no longer scored or vetoed by you.

Beside them stand the market's ten largest companies (list "large"): their value, target and rating, and how far down
their rating's order they are. A table for the reader who asks why a name is missing, not a list: no rank, no record."""

import logging
import math
from datetime import date

import pandas as pd

from stockreport import reasons, verdicts
from stockreport.config import CONFIG, DATA, REPORTS
from stockreport.valuation.around import sure

log = logging.getLogger(__name__)
LOT = {"cn": 100, "us": 1}  # the fewest shares one can buy; HK: each stock's board lot (HKEX)
STAR = 200  # ... on Shanghai's 科创板 (688...)
PICKS = DATA / "picks.csv"  # every report's ratings, each day's last build (written by track.log_picks)
KINDS = {"buy": "买入", "hold": "持有", "sell": "卖出"}
BENCH = {"buy": "next", "hold": "hold_next"}  # the next in line, for the names the results review removes
BY_SIZE = {"us": 0.2}  # the share of each rating, by the order, that a market's largest are taken from
VALUED = ["value", "target", "expected", "rating", "order"]  # what a list reads from the valuation
COLUMNS = ["list", "rank", "code", "name", "sector", "industry", "price", "price_date", "lot", "lot_cost", "score", "g_value", "g_quality",
           "g_momentum", "sure", "reason", "why", "points", "risk", "flags", "recheck", "period", "rated", "place", "of", "home", "abroad",
           "us", "shown", *VALUED]  # reason: why a name was vetoed, or removed by the review


def anniversary(d: date, years: int = 1) -> date:
    try:
        return d.replace(year=d.year + years)
    except ValueError:  # 29 February
        return d.replace(year=d.year + years, day=28)


def standing(market: str, today: date) -> pd.DataFrame:
    """The names of the market's newest earlier report of this month, the review's removals out and its replacements in
    (data/picks.csv): list, code and the day each was rated, in the lists' order. Empty for the month's first report,
    and after lists that predate the targets."""
    none = pd.DataFrame(columns=["list", "code", "rated"])
    if not PICKS.exists():
        return none
    past = pd.read_csv(PICKS, dtype={"ticker": str, "date": str}, usecols=["date", "market", "bucket", "ticker", "rank"])
    past = past[(past["market"] == market) & past["bucket"].isin(list(KINDS)) & (past["date"] < today.isoformat())
                & (past["date"].str[:7] == today.isoformat()[:7])]
    if past.empty:
        return none
    path = REPORTS / past["date"].max() / f"{market}_lists.csv"
    rows = pd.read_csv(path, dtype={"code": str, "rated": str}, encoding="utf-8-sig") if path.exists() else none
    if "target" not in rows:
        log.warning("%s: no lists with targets in %s: chosen anew", market.upper(), path)
        return none
    past = past[past["date"] == past["date"].max()].sort_values("rank", kind="stable")
    past = past.rename(columns={"bucket": "list", "ticker": "code"}).drop_duplicates("code")
    return past.merge(rows.drop_duplicates("code")[["code", "rated"]], on="code")[none.columns]


def vetoed(market: str, today: date, df: pd.DataFrame) -> dict:
    """Your vetoes in force (verdicts.active): code -> verdict."""
    return {c: v for c, v in verdicts.active(market, today, df["period"].astype(str)).items() if v["verdict"] == "veto"}


def best(df: pd.DataFrame, kind: str, market: str) -> pd.Index:
    """The names of one rating as its list takes them. Ties: the larger company, then the code."""
    x = df[(df["rating"] == KINDS[kind]) & df["order"].notna()]
    by = 1 - x["order"] if kind == "sell" else x["order"]
    names = pd.DataFrame({"by": -by, "size": -x["mcap"], "ticker": x.index.astype(str)}).sort_values(["by", "size", "ticker"]).index
    if market not in BY_SIZE:
        return names
    fifth = names[:math.ceil(len(names) * BY_SIZE[market])]
    return (by * x["mcap"])[fifth].sort_values(ascending=False, kind="stable").index.append(names[len(fifth):])


def words(rows: pd.DataFrame, kind: str, market: str) -> pd.DataFrame:
    """The rows with their cards' words (reasons.card) and how sure the value is (around.sure)."""
    said = [reasons.card(r, kind, market) | {"sure": sure(r.get("vol_1y"), r["moved"], r["over"])["level"] if r.get("over", 0) > 0 else ""}
            for r in rows.to_dict("records")]
    return rows.assign(**pd.DataFrame(said, rows.index)) if said else rows


def largest(df: pd.DataFrame, market: str) -> pd.DataFrame:
    """The market's ten largest companies, with each one's place in its rating's order (`place` of `of`; a company without
    analysts' forecasts has none)."""
    rows, place = df.nlargest(CONFIG["lists"]["names"], "mcap"), {}
    for kind, word in KINDS.items():
        names = best(df, kind, market)
        place |= {c: (word, i, len(names)) for i, c in enumerate(names, 1)}
    at = [place.get(c, (None, None, None)) for c in rows.index]
    return rows.assign(list="large", place=[x[1] for x in at], of=[x[2] for x in at])


def build(df: pd.DataFrame, market: str, today: date, stand: pd.DataFrame | None = None) -> pd.DataFrame:
    """The day's lists, one row a name (COLUMNS): each list, 买入's and 持有's next in line, your vetoes, which are kept out
    of both, and the ten largest companies. `df`: the scored market with its valuation's columns; `stand`: standing()."""
    cfg = CONFIG["lists"]
    stand, vetoes = standing(market, today) if stand is None else stand, vetoed(market, today, df)
    lot = df["lot"] if "lot" in df else pd.Series(LOT[market], df.index)
    lot = lot.mask(df.index.str.startswith("688"), STAR) if market == "cn" else lot
    df = df.assign(lot=lot, lot_cost=df["price"] * lot)
    parts = []
    for kind, word in KINDS.items():
        field = df if kind == "sell" else df[~df.index.isin(list(vetoes))]
        kept = stand[(stand["list"] == kind) & stand["code"].isin(field.index[field["rating"] == word])].set_index("code")
        new = best(df, kind, market)
        names = kept.index.append(new[new.isin(field.index) & ~new.isin(kept.index)])[:cfg["names"] + (cfg["bench"] if kind in BENCH else 0)]
        rows = df.loc[names].assign(rank=range(1, len(names) + 1), of=len(new), rated=kept["rated"].reindex(names).fillna(today.isoformat()).to_numpy())
        rows["list"] = [kind if i <= cfg["names"] else BENCH[kind] for i in rows["rank"]]
        parts.append(words(rows, kind, market).assign(recheck=[anniversary(date.fromisoformat(d)).isoformat() for d in rows["rated"]]))
    out = pd.concat([*parts, largest(df, market)]).rename_axis("code").reset_index()
    veto = pd.DataFrame([{"list": "veto", "code": c, "name": df["name"].get(c, ""),
                          "reason": f"你的否决（至 {v['until']}）：{v['reason']}"} for c, v in vetoes.items()])
    return pd.concat([x for x in (out, veto) if len(x)]).reindex(columns=COLUMNS)
