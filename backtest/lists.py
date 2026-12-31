"""What the three lists would have returned over the twelve months after each past month end (docs/PLAN.md, "What to
expect"), written to stockreport/expect.json for the report. The valuation's own function (`valuation.valued`) and the lists' own
choice run on the point-in-time tables of backtest/run.py and backtest/qvm.py. What differs from a live day:
- Old forecasts aren't free: sales and profit are those of the last twelve months, and the year after them grows by a part
  of the last year's sales growth (AHEAD, LATER).
- Of what companies are compared by for the discount rate, only what those tables hold.
- Dividends are those of data/research, the companies the live build knows; for the others the month's middle yield.
- Companies in their first year of listing aren't in the tables.
Beside the lists: the return shown beside the one that came, and how far the price a year on was from the target at each level
of confidence (`sure`), for the company report.

uv run python -m backtest.lists"""

import json
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from stockreport import lists, valuation
from stockreport.baskets import interval
from stockreport.config import ROOT
from stockreport.expectations import PATH
from stockreport.valuation import around, company

PER_SHARE = {"sales": "sps_ttm", "book": "bps", "profit": "eps_ttm"}
AHEAD, LATER = 0.7, 0.49  # of the last year's sales growth: what profit is taken to grow next year, and sales (analysts' own forecasts fade as much)
PARTS = ["p_sue", "p_pg", "p_rg", "p_rev"]  # of the profit's trend, as valuation.strength reads them


def figures(market: str) -> pd.DataFrame:
    """Every company's market value, sales, book value, profit and sales growth at each month end (index: code, month). A market value a
    hundred times the company's middle one is a share count filed in the wrong unit (BTI, BNTX, SUZ, CCL): left out."""
    snaps = pd.read_pickle(ROOT / "data" / "backtest" / f"snap_{market}.pkl")
    rows = []
    for day, d in snaps.items():
        s = d["snap"]
        x = pd.DataFrame({k: s[c] / s["price"] * s["mcap"] for k, c in PER_SHARE.items()}).assign(cap=s["mcap"], grown=s["rev_growth"], month=str(day)[:7])
        rows.append(x.set_axis(s.index.astype(str)).rename_axis("code").reset_index())
    x = pd.concat(rows).drop_duplicates(["code", "month"]).set_index(["code", "month"])
    return x[x["cap"] < 100 * x.groupby(level="code")["cap"].transform("median")]


def paid(job: tuple[str, str]) -> pd.Series:
    """One company's dividends of the twelve months to each month end over its price (none without its tables): closes as
    traded, brought to today's share count as the dividends are."""
    d, m, later = company.table(*job, "dividends"), company.table(*job, "monthly"), company.splits(*job)
    if m.empty:
        return pd.Series(dtype=float)
    sums = d.groupby(d["ex_date"].str[:7])["dps"].sum() if len(d) else pd.Series(dtype=float)
    months = m["month"].tolist()
    every = sums.reindex(pd.period_range(str(pd.Period(months[0], "M") - 12), months[-1], freq="M").astype(str)).fillna(0.0).rolling(12).sum()
    close = m["close"].to_numpy() / [np.prod([x for day, x in later if day[:7] > k]) for k in months]
    return pd.Series(every.reindex(months).to_numpy() / close, months)


def rated(job: tuple[pd.DataFrame, list[pd.DataFrame], list[pd.DataFrame | None]]) -> pd.DataFrame:
    """One month's companies as valuation.valued rates them, at a price of 1. `past`: figures() at this month end and the six before it, latest first;
    `before`: those two years before each, for the booms. The twelve months just gone stand for the forecast ones, so they are where
    the forecast starts too (valuation.expected)."""
    x, past, before = job
    t = x.join(pd.concat([p.reindex(x.index).drop(columns="grown").add_suffix(str(i)) for i, p in enumerate(past)], axis=1))
    grown = past[0]["grown"].reindex(x.index).astype(float).clip(-0.1, 0.4).fillna(0.0)
    earns = (t["profit0"] / t["cap0"]).clip(lower=0)
    paid = np.minimum(t["paid"].fillna(t["paid"].median()), earns).clip(upper=company.HIGH)  # what can be counted on, as company.lasting reads it
    t = t.assign(profit_next0=t["profit0"] * (1 + AHEAD * grown), sales_next0=t["sales0"] * (1 + LATER * grown), told_sales=True, volatility=x["vol_1y"],
                 price=1.0, dividend=paid, analysts=1, forecast_end="")
    began = {f"{now}{i}": t[f"{said}{i}"] for i in range(len(past)) for now, said in (("earned", "profit"), ("sold", "sales"))}
    for i, then in enumerate(before):
        then = then.reindex(t.index) if then is not None else pd.DataFrame(index=t.index, columns=["profit", "sales"], dtype=float)
        began[f"boom{i}"] = [company.boom(*v) for v in zip(*(y.astype(float) for y in (t[f"profit{i}"], then["profit"], t[f"sales{i}"], then["sales"])))]
    t = valuation.expected(t.join(pd.DataFrame(began, t.index)))
    t = t.reindex(columns=[*t.columns, *(c for c in (*PARTS, "assets", "roe_5y") if c not in t)])
    out = valuation.valued(t)
    return out[out["covered"]]


def history(market: str) -> pd.DataFrame:
    """Every scored company at every month end whose next twelve months are known, rated as `rated` does."""
    x = pd.read_pickle(ROOT / "data" / "backtest" / f"qvm_{market}.pkl")
    x = x.assign(month=x["date"].astype(str).str[:7], code=x["code"].astype(str)).sort_values(["code", "month"]).reset_index(drop=True)
    month = np.log1p(x["ret_1m"].clip(lower=-0.99)).groupby(x["code"])  # the month ahead
    x["ret_6m"] = month.transform(lambda v: v.shift(1).rolling(6).sum())  # the six months behind, as the live table has it
    x["mom_12_1"] = month.transform(lambda v: v.shift(2).rolling(11).sum())
    codes, f, jobs = sorted(x["code"].unique()), figures(market), []
    x["industry"] = x["peers"]
    at = {m: d.droplevel("month") for m, d in f.groupby(level="month")}
    for m, d in x[x["ret_12m"].notna()].groupby("month"):
        past = [str(pd.Period(m, "M") - i) for i in range(valuation.MONTHS + 1)]
        if all(p in at for p in past):
            jobs.append((d, [at[p] for p in past], [at.get(str(pd.Period(p, "M") - 24)) for p in past]))
    with ProcessPoolExecutor(8) as pool:
        yields = pd.concat(dict(zip(codes, pool.map(paid, [(market, c) for c in codes], chunksize=20)))).rename("paid")
        return pd.concat(pool.map(rated, [(d.join(yields, on=["code", "month"]).set_index("code"), *of) for d, *of in jobs]))


def measured(x: pd.DataFrame) -> dict:
    months = x.groupby("month")
    out = {"first": x["month"].min(), "last": x["month"].max(), "months": int(x["month"].nunique())}
    every, fund = months["ret_12m"].mean(), months["idx_12m"].first()
    out |= {"all": float(every.mean()), "typical": float(months["ret_12m"].median().mean()), "fund": float(fund.mean()), "fund_worst": float(fund.min())}
    for kind in lists.KINDS:
        picks = {m: d.loc[lists.best(d, kind)[:10], ["ret_12m", "expected"]] for m, d in months}
        r = pd.Series({m: x["ret_12m"].mean() for m, x in picks.items()})
        lo, hi = interval((r - every).sort_index())
        out[kind] = {"shown": float(np.mean([x["expected"].mean() for x in picks.values()])), "mean": float(r.mean()),
                     "typical": float(np.mean([x["ret_12m"].median() for x in picks.values()])), "worst": float(r.min()), "lo": lo, "hi": hi,
                     "ahead": float((r > every).mean()), "ahead_fund": float((r > fund).mean())}
    return out


def sure(x: pd.DataFrame) -> dict:
    """The middle company's distance between the target and the price a year on, dividends in both, in logs, at each level of
    confidence (around.sure)."""
    level = [around.sure(*row)["level"] for row in x[["vol_1y", "moved"]].to_numpy()]
    miss = (np.log1p(x["expected"]) - np.log1p(x["ret_12m"].clip(lower=-0.99))).abs()
    return miss.groupby(level).median().to_dict()


if __name__ == "__main__":
    found = {}
    for m in ("cn", "us", "hk"):
        x = history(m)
        e = found[m] = measured(x) | {"miss": sure(x)}
        share = x.groupby("month")["rating"].value_counts().unstack().fillna(0)
        print(m, e["first"], e["last"], e["months"], f"all {e['all']:.1%} fund {e['fund']:.1%} worst {e['fund_worst']:.0%}",
              "ratings a month, middle and fewest", share.median().to_dict(), share.min().to_dict(), "misses", e["miss"])
        for k in lists.KINDS:
            print("  ", k, {a: round(b, 3) for a, b in e[k].items()})
    PATH.write_text(json.dumps(found, indent=1, default=float) + "\n", encoding="utf-8")
