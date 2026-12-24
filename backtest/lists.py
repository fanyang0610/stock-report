"""What the three lists would have returned over the twelve months after each past month end (docs/PLAN.md, "What to
expect"), written to stockreport/expect.json for the report. The valuation's and the lists' own functions run on the
point-in-time tables of backtest/run.py and backtest/qvm.py. Three things differ from a live day: companies in their first year of listing
aren't in the tables; old forecasts aren't free, so sales and profit are those of the last twelve months and the cash-flow estimate, about 6% of the value, is left
out; and every company's normal return is that of an average risk (NORMAL). Beside the lists: how far the price a year
on was from the value at each level of confidence (`sure`), for the company report.

uv run python -m backtest.lists"""

import json

import numpy as np
import pandas as pd

from stockreport import lists, valuation
from stockreport.baskets import interval
from stockreport.config import ROOT
from stockreport.expectations import PATH
from stockreport.fetch import abroad
from stockreport.valuation import around

NORMAL = 0.09  # the valuation's normal return at beta 1
PER_SHARE = {"sales": "sps_ttm", "book": "bps", "profit": "eps_ttm"}


def figures(market: str) -> pd.DataFrame:
    """Every company's market value, sales, book value and profit at each month end (index: code, month). A market value a
    hundred times the company's middle one is a share count filed in the wrong unit (BTI, BNTX, SUZ, CCL): left out."""
    snaps = pd.read_pickle(ROOT / "data" / "backtest" / f"snap_{market}.pkl")
    rows = []
    for day, d in snaps.items():
        s = d["snap"]
        x = pd.DataFrame({k: s[c] / s["price"] * s["mcap"] for k, c in PER_SHARE.items()}).assign(cap=s["mcap"], month=str(day)[:7])
        rows.append(x.set_axis(s.index.astype(str)).rename_axis("code").reset_index())
    x = pd.concat(rows).drop_duplicates(["code", "month"]).set_index(["code", "month"])
    return x[x["cap"] < 100 * x.groupby(level="code")["cap"].transform("median")]


def rated(x: pd.DataFrame, past: list[pd.DataFrame], market: str) -> pd.DataFrame:
    """One month's companies with their value over the price, potential return, rating and place in the lists' order.
    `past`: figures() at this month end and the six before it, latest first."""
    t = x[["industry", "sector"]].join(pd.concat([p.reindex(x.index).add_suffix(str(i)) for i, p in enumerate(past)], axis=1))
    sides, moved = pd.DataFrame(index=t.index), pd.DataFrame(index=t.index)
    for k in PER_SHARE:
        multiple, moved[k] = valuation.usual(t, k)
        sides[k] = multiple * t[f"{k}0"].where(t[f"{k}0"] > 0) / t["cap0"]
    steadiest = moved.where(sides.notna()).min(axis=1)
    sides["today"], sides["cash"] = np.where(sides.notna().any(axis=1), 1.0, np.nan), np.nan
    over = (sides * valuation.weights(sides, moved.assign(today=0.0, cash=np.nan))).sum(axis=1, min_count=1)
    x = x.assign(over=over, moved=steadiest, expected=valuation.rate(over, NORMAL, 0.0)[1])[over.notna()]
    x["rating"] = valuation.ratings(x["expected"], *valuation.lines(x["expected"]))
    place = lambda s: s.rank(pct=True)
    trend = place((place(x["ret6"]).fillna(0.5) + place(x["mom12"]).fillna(0.5)) / 2)
    x["momentum"] = (trend + place(x["f_momentum"])) / 2
    x["order"] = valuation.place_in(x, market)
    return x


def history(market: str) -> pd.DataFrame:
    """Every scored company at every month end whose next twelve months are known, rated as `rated` does."""
    x = pd.read_pickle(ROOT / "data" / "backtest" / f"qvm_{market}.pkl")
    x = x.assign(month=x["date"].astype(str).str[:7], code=x["code"].astype(str)).sort_values(["code", "month"]).reset_index(drop=True)
    month = np.log1p(x["ret_1m"].clip(lower=-0.99)).groupby(x["code"])  # the month ahead
    x["ret6"] = month.transform(lambda v: v.shift(1).rolling(6).sum())
    x["mom12"] = month.transform(lambda v: v.shift(2).rolling(11).sum())
    if market == "us":  # today's sales by country for every year: the annual reports' tables aren't kept by year
        x["abroad"] = x["code"].map(abroad.load()["abroad"]).fillna(x["country"].eq(abroad.US).astype(float))
    f, out = figures(market), []
    x["industry"] = x["peers"]
    at = {m: d.droplevel("month") for m, d in f.groupby(level="month")}
    for m, d in x[x["ret_12m"].notna()].groupby("month"):
        past = [str(pd.Period(m, "M") - i) for i in range(valuation.MONTHS + 1)]
        if all(p in at for p in past):
            out.append(rated(d.set_index("code"), [at[p] for p in past], market))
    return pd.concat(out)


def measured(x: pd.DataFrame, market: str) -> dict:
    months = x.groupby("month")
    out = {"first": x["month"].min(), "last": x["month"].max(), "months": int(x["month"].nunique())}
    every, fund = months["ret_12m"].mean(), months["idx_12m"].first()
    out |= {"all": float(every.mean()), "typical": float(months["ret_12m"].median().mean()), "fund": float(fund.mean()), "fund_worst": float(fund.min())}
    for kind in lists.KINDS:
        picks = {m: d.loc[lists.best(d, kind, market)[:10], "ret_12m"] for m, d in months}
        r = pd.Series({m: x.mean() for m, x in picks.items()})
        lo, hi = interval((r - every).sort_index())
        out[kind] = {"mean": float(r.mean()), "typical": float(np.mean([x.median() for x in picks.values()])), "worst": float(r.min()), "lo": lo, "hi": hi,
                     "ahead": float((r > every).mean()), "ahead_fund": float((r > fund).mean())}
    return out


def sure(x: pd.DataFrame) -> dict:
    """The middle company's distance between the value a year on and the price then, in logs, at each level of confidence
    (around.sure)."""
    level = [around.sure(*row)["level"] for row in x[["vol_1y", "moved", "over"]].to_numpy()]
    miss = (np.log(x["over"] * (1 + NORMAL)) - np.log1p(x["ret_12m"].clip(lower=-0.99))).abs()
    return miss.groupby(level).median().to_dict()


if __name__ == "__main__":
    found = {}
    for m in ("cn", "us", "hk"):
        x = history(m)
        e = found[m] = measured(x, m) | {"miss": sure(x)}
        share = x.groupby("month")["rating"].value_counts().unstack().fillna(0)
        print(m, e["first"], e["last"], e["months"], f"all {e['all']:.1%} fund {e['fund']:.1%} worst {e['fund_worst']:.0%}",
              "ratings a month, middle and fewest", share.median().to_dict(), share.min().to_dict(), "misses", e["miss"])
        for k in lists.KINDS:
            print("  ", k, {a: round(b, 3) for a, b in e[k].items()})
    PATH.write_text(json.dumps(found, indent=1, default=float) + "\n", encoding="utf-8")
