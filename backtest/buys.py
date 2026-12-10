"""Stage 51's history (docs/BACKTEST.md section 51): the parts of the Buy rule (stockreport/buys.py) that need no dated
forecasts, rebuilt each month of the qvm frames, with each sector limit, against the old Buy and the index fund.

What can't be rebuilt: the pool (research's 买入 rests on the consensus's forecasts: none dated before 2025-06 in CN and
none in the US or HK), the revisions, the distress screen (no history of its inputs) and research's moat on invested
capital (the tables have no yearly invested capital in CN and HK). Stand-ins, named before any result:
- the pool: H0 every name that can be bought (no value test); H1 the value family's top share of the date's names, the
  share today's pool is of the members (2026-12-09: US 65 of 724, CN 47 of 794, HK 23 of 374);
- the moat: the return on equity (fade.return_table, public by the date: history.YEARS's day) against today's cost of
  equity (fade.hurdle) in most of at least YEARS of its last 10 years (CN 8 as live; the US and HK tables start in 2015,
  so 5 there, research's own minimum, and the history starts when 5 are public);
- the recovery: the normal E/P's sector percentile and the turn (the latest fiscal year's margin or revenue up);
  strength isn't tested (no distress history).
The limit (CAPS) is chosen on the formation dates to 2021 (CHOOSE) and checked once on 2022-2025 (CHECK): the loosest
whose overlapping portfolio's volatility is at most LIMIT times the fund's and whose worst 12 months are no worse than
LIMIT times the fund's worst; with none, 2.

    uv run python -m backtest.buys run us|cn|hk     # lists, results, expect.json's "buys" entry"""

import json
import sys
import warnings

import numpy as np
import pandas as pd

from backtest import panel, qvm, run
from backtest.funnel import COST
from stockreport import buys, history, lists
from stockreport.research import fade
from stockreport.score import ranked

CAPS = (None, 4, 3, 2)
CHOOSE, CHECK = ("2000", "2021-12-31"), ("2022", "2025-12-31")
LIMIT = 1.2  # ten equal names of typical large-company volatility (30%) and correlation (0.3): about 1.1 the market's
SHARE = {"us": 65 / 724, "cn": 47 / 794, "hk": 15 / 362}  # 买入 of the rated members, after 49c's second amendment
YEARS = {"cn": 8, "us": 5, "hk": 5}
N = 10


def returns(market: str) -> pd.DataFrame:
    """Each company's fiscal-year return on equity with the day it became public (code, year, roe, avail)."""
    t = fade.return_table(market).stack().rename("roe").reset_index()
    t.columns = ["code", "year", "roe"]
    t["year"] = t["year"].astype(int)
    days = history.YEARS[market]()[["code", "year", "avail"]].drop_duplicates(["code", "year"], keep="last")
    return t.merge(days, on=["code", "year"])


def moat_at(r: pd.DataFrame, day: str, hurdle: float) -> pd.DataFrame:
    """track, edge and years from the last 10 public years by `day` (the latest at most STALE_YEARS old)."""
    x = r[(r["avail"] != "") & (r["avail"] <= day)].sort_values(["code", "year"]).groupby("code").tail(buys.WINDOW)
    g = x.groupby("code")
    out = pd.DataFrame({"track": g["roe"].apply(lambda s: (s > hurdle).mean()), "edge": g["roe"].median() - hurdle,
                        "years": g["roe"].count()})
    return out[g["year"].max() >= int(day[:4]) - buys.STALE_YEARS]


def month_lists(f: pd.DataFrame, market: str, cap: int | None, pooled: bool, by: str = "strength",
                need_case: bool = True) -> tuple[dict, dict]:
    """Each formation date's ten (code -> equal weight) and its candidates. `pooled`: the value stand-in for the pool
    (else every name that can be bought); `need_case`: only names with a case; `by`: the case's strength (the rule) or
    the score (the steps from the old rule). A date with no name has no list."""
    r, hurdle, need = returns(market), fade.hurdle(market), YEARS[market]
    years = history.YEARS[market]()
    out, group, current = {}, {}, pd.Index([])
    for d, g in f.groupby("date"):
        g = g.set_index("code")
        day = run.day_of(market, d).isoformat()
        moat = moat_at(r, day, hurdle)
        if (moat["years"] >= need).sum() < 50:  # too few companies with the years yet
            continue
        x = g.assign(safe=True).join(buys.record(market, day, years))  # no distress history: strength not tested
        ok = lists.buyable(x, market).to_numpy().copy()
        if pooled:
            ok &= (x["f_value"].rank(pct=True) >= 1 - SHARE[market]).to_numpy()
        c = buys.cases(x[ok], moat.assign(years=moat["years"].where(moat["years"] < need, buys.MOAT_YEARS)))
        if not need_case:
            c = c.assign(case=c["case"].fillna("none"))
        if by == "score":
            c = c.assign(strength=c["score"])
        o = buys.order(c, current, N, cap)
        if len(o):
            out[d] = pd.Series(1 / min(len(o), N), index=o.index[:N])
            group[d] = o.index
        current = o.index[:N]
    return out, group


def slots(weights: pd.Series, n: int, room: pd.Series) -> pd.Series:
    """The old Buy's places (lists.slots to stage 50): n places split by weight, rounded by the largest remainders
    (Hamilton), no group given more than its `room` (members); a full group's share goes to the others."""
    out, room = pd.Series(0, index=weights.index), room.reindex(weights.index).fillna(0)
    while (left := n - out.sum()) > 0 and (open_ := weights[out < room]).sum() > 0:
        q = open_ / open_.sum() * left
        add = np.minimum(np.floor(q), room[q.index] - out[q.index]).astype(int)
        rest = (q - add).where(add < room[q.index] - out[q.index]).dropna().sort_values(ascending=False, kind="stable")
        add[rest.index[:max(left - add.sum(), 0)]] += 1
        out[add.index] += add
    return out


def old_buys(f: pd.DataFrame, market: str, n: int = 20) -> dict:
    """The old Buy each month (lists.positions to stage 50): each sector's places by its share of the free-float value,
    filled by its best scores among the names that can be bought, the month before's kept within the buffer; equal
    amounts, in score order."""
    out, current = {}, pd.Index([])
    for d, g in f.groupby("date"):
        g = g.set_index("code")
        share = g.groupby("sector")["float_value" if "float_value" in g else "mcap"].sum()
        field = g[lists.buyable(g, market)]
        k = slots(share, n, field["sector"].value_counts())
        picked = [x.loc[lists.buffered(ranked(x).index, current, k[sector])].iloc[:k[sector]]
                  for sector, x in field[field["sector"].map(k) > 0].groupby("sector")]
        picked = ranked(pd.concat(picked))
        out[d], current = pd.Series(1 / len(picked), index=picked.index), picked.index
    return out


def summary(paths: qvm.Paths, picks: dict, cost: float, span: tuple[str, str]) -> dict:
    """On the formation dates within `span`: the 12-month excess over the fund, the share ahead, the overlapping
    portfolio's volatility against the fund's, the worst 12 months against the fund's worst, and the names' sectors."""
    picks = {d: w for d, w in picks.items() if span[0] <= d <= span[1]}
    if len(picks) < qvm.HOLD + 1:
        return {}
    w, monthly, fund = qvm.evaluate(paths, picks, cost)
    ex = w["ret"] - w["fund"]
    return {"windows": len(w), "first": w.index[0], "last": w.index[-1], "excess": ex.mean(), "ahead": (ex > 0).mean(),
            "mean": w["ret"].mean(), "fund_mean": w["fund"].mean(), "vol": monthly.std() * np.sqrt(12),
            "fund_vol": fund.std() * np.sqrt(12), "worst": w["ret"].min(), "fund_worst": w["fund"].min(),
            "drawdown": qvm.drawdown(monthly), "fund_drawdown": qvm.drawdown(fund)}


def near(s: dict) -> bool:
    return bool(s) and s["vol"] <= LIMIT * s["fund_vol"] and s["worst"] >= LIMIT * min(s["fund_worst"], 0.0)


def line(name: str, s: dict) -> str:
    if not s:
        return f"   {name:22s} -"
    return (f"   {name:22s} {s['windows']:3d} windows {s['first']}..{s['last']}: excess {s['excess']:+.1%}, ahead "
            f"{s['ahead']:.0%}; vol {s['vol']:.1%} (fund {s['fund_vol']:.1%}, x{s['vol'] / s['fund_vol']:.2f}); worst 12m "
            f"{s['worst']:+.1%} (fund {s['fund_worst']:+.1%}); fall {s['drawdown']:.1%} (fund {s['fund_drawdown']:.1%})"
            f"{'  near' if near(s) else ''}")


def run_market(market: str) -> None:
    warnings.simplefilter("ignore")
    f = pd.read_pickle(panel.BT / f"qvm_{market}.pkl")
    dates = sorted(f["date"].unique())
    paths, cost, result = qvm.Paths(market, dates), COST[market], {}
    old = old_buys(f, market)
    rules = {"old 20": old, "old top 10": qvm.largest(old, N)}
    steps = {"by score, no places": dict(pooled=False, need_case=False, by="score"),  # one change at a time
             "+ value stand-in": dict(pooled=True, need_case=False, by="score"),
             "+ only with a case": dict(pooled=True, need_case=True, by="score"),
             "H0 (no value test)": dict(pooled=False, need_case=True, by="strength")}
    for name, kw in steps.items():
        rules[name] = month_lists(f, market, None, **kw)[0]
    for cap in CAPS:
        name = f"H1 cap {cap or '-'}"
        rules[name], group = month_lists(f, market, cap, True)
        sectors = [f.loc[(f["date"] == d) & f["code"].isin(w.index), "sector"].value_counts().iloc[0]
                   for d, w in rules[name].items()]
        print(f"{market} {name}: {len(rules[name])} dates from {min(rules[name])}; candidates a date "
              f"{np.mean([len(x) for x in group.values()]):.0f}; names a date {np.mean([len(w) for w in rules[name].values()]):.1f}; "
              f"most in one sector {np.mean(sectors):.1f} on average, max {max(sectors)}")
    first = min(rules["H1 cap -"])
    print(f"\n==== {market.upper()} Buy history (formation dates from {first}; 12 months; round trip {cost:.1%})")
    for span_name, span in (("choose", CHOOSE), ("check", CHECK)):
        print(f"-- {span_name} {span[0]}..{span[1]}")
        result[span_name] = {}
        for name, picks in rules.items():
            s = summary(paths, {d: w for d, w in picks.items() if d >= first}, cost, span)
            result[span_name][name] = s
            print(line(name, s))
    fits = [c for c in CAPS if near(result["choose"].get(f"H1 cap {c or '-'}", {}))]
    result["limit"] = (fits[0] or 0) if fits else 2
    print(f"-- the loosest limit near the market's risk on the choosing dates: {result['limit'] or 'none needed'}")
    path = qvm.EXPECT
    runs = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    runs.setdefault(market, {})["buys"] = result
    path.write_text(json.dumps(runs, ensure_ascii=False, indent=1, default=float), encoding="utf-8")


if __name__ == "__main__":
    pd.set_option("display.width", 250)
    {"run": run_market}[sys.argv[1]](sys.argv[2])
