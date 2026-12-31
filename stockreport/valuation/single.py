"""One company for its report, valued among its market's members by the lists' own function (`valued`): a member from its
snapshot row at the report's price and with its fresh tables, any other listed company from its fact sheet."""

import math
from datetime import date

import pandas as pd

from stockreport.research import damodaran
from stockreport.valuation import SAVED, around, company, forecasts, issuers, monthly, risk, rows, snapshots, valued, values

PER_SHARE = ["eps_ttm", "sps_ttm", "eps_e1", "eps_e2", "eps_e3", "dps_ttm", "dps_next"]


def classed(f: dict, members: pd.DataFrame) -> tuple:
    """The members' own industry and sector for a company outside them: its industry where they have it, else that of
    most members Damodaran files with it, else of most in his sector (the sector alone)."""
    most = lambda x: x.mode().iloc[0] if x.notna().any() else None
    same = members[members["industry"] == f.get("industry")]
    if len(same):
        return f["industry"], most(same["sector"])
    his = damodaran.load("companies").query("market == @f['market']").drop_duplicates("code").set_index("code")
    of = lambda k: members[members["code"].map(his[k]) == (f.get("damodaran") or {}).get(k)]
    if len(same := of("industry")):
        return most(same["industry"]), most(same["sector"])
    return None, most(of("sector")["sector"])


def member(f: dict, r: dict) -> dict:
    """Its snapshot row at the report's price, on the share count of a split since."""
    split = math.prod(company.issued(x) for d, x in company.splits(f["market"], f["code"]) if r["snapshot"] < d <= date.today().isoformat())
    price = f["valuation"]["price"]
    return r | {k: r[k] / split for k in PER_SHARE} | {"price": price, "mcap": r["mcap"] * price * split / r["price"]}


def outsider(f: dict, members: pd.DataFrame, fx: dict) -> dict:
    """The same row from its fact sheet, in its trading currency."""
    v, c, last = f["valuation"], f["consensus"], f.get("latest") or {}
    shares, quote = v["shares"], v["fx_quote_to_report"]
    rate = fx.get(v["quote_currency"], math.nan) / fx.get(c.get("currency"), math.nan)
    eps = [c["eps"][y] * rate for y in sorted(c.get("eps") or {})][:3] + [math.nan] * 3
    per = lambda x: math.nan if x is None else x / shares / quote
    industry, sector = classed(f, members)
    known = last.get("revenue") is not None and (last.get("revenue_prior") or 0) > 0
    return {"market": f["market"], "code": f["code"], "name": f["name"], "price": v["price"], "mcap": v["market_cap"],
            "industry": industry, "sector": sector, "revenue_ttm": v["ttm"].get("revenue"), "np_ttm": v["ttm"].get("ni"),
            "eps_ttm": per(v["ttm"].get("ni")), "sps_ttm": per(v["ttm"].get("revenue")), "eps_e1": eps[0], "eps_e2": eps[1],
            "eps_e3": eps[2], "e1_year": min(c.get("eps") or {}, default=None), "analysts": c.get("analysts"), "dps_ttm": v["dps_12m"], "dps_next": v.get("dps_next"),
            "rev_growth": last["revenue"] / last["revenue_prior"] - 1 if known else math.nan,
            "report_currency": v["report_currency"]}


def value(f: dict, today: date) -> dict:
    """The company of a fact sheet: its row of `valued`, with its forecast (company.forecast) and what stands around its
    value (around.build)."""
    market, code, fx = f["market"], f["code"], company.currencies()
    key, t, r = f"{market}:{code}", values(market, today), snapshots(today)
    inside = key in r.index and code in t.index
    x = member(f, r.loc[key].to_dict()) if inside else outsider(f, t, fx)
    r = pd.concat([r.drop(index=key, errors="ignore"), pd.DataFrame([x], [key]).reindex(columns=r.columns)])
    found, label = forecasts(r, today, key), issuers(r)
    row = {k: v for k, v in x.items() if k != "analysts"} | rows(r[label == label[key]], found, today).loc[key].to_dict()
    found = found[key]
    closes = row.pop("closes")
    if inside:
        row |= t.loc[code, ["volatility", "beta"]].to_dict()
    elif len(closes):
        whole = pd.read_csv(SAVED / f"{market}_market.csv", index_col=0).iloc[:, 0]
        volatility, beta = risk(monthly(closes.to_frame("x")), whole.reindex(closes.index))
        row |= {"volatility": volatility["x"], "beta": beta["x"]}
    row = pd.DataFrame([row], [code]).reindex(columns=t.columns)
    t = valued(pd.concat([t.drop(index=code, errors="ignore"), row]), tuple(t[["buy_at", "sell_at"]].iloc[0]))
    x = t.loc[code].to_dict()
    return x | {"forecast": found, "around": around.build(x, t, found, pd.Timestamp(today), f["price"].get("vol_1y"))}
