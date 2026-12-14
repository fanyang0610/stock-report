"""The long-run operating margin a young company moves towards (stage 37, PLAN.md "Forecast"; the review's V5): that of
the profitable companies closest to it in business, across the three markets. A wide industry's median mixes packaging
with chip design (摩尔线程, gross margin 54%, took 15.9% from 58 A-share semiconductor companies of every kind).
- The pool: the day's snapshots, non-financial companies with an operating profit, in his (Damodaran's) sector, the one
  classification the three markets share; an issuer's two lines count once. A company he doesn't classify (Honda's and
  Canadian National's US lines) is compared within its own market's sector and industry, as the daily build names them.
- The distance: percentile gaps of gross margin and of R&D over revenue, squared, plus OTHER_INDUSTRY squared outside its
  industry. Percentiles, so a young company's R&D, large beside a small revenue, can't outweigh everything else.
- The CLOSEST ten (Damodaran's floor for an industry average): their median and quartiles.
Chosen on the bench's development companies (backtest/inputs.py; BACKTEST.md section 36): the mean error of a profitable
company's margin, itself left out, is 6.4 points against 10.1 for its market industry's median. Starting with the home
market's companies, whatever the number asked for before widening, was worse (6.5-6.9)."""

from datetime import date
from functools import lru_cache

import pandas as pd

from stockreport.fetch import rd
from stockreport.research import damodaran, listings, load, sheet

CLOSEST = damodaran.MIN_FIRMS
OTHER_INDUSTRY = 0.2  # a different industry of the same sector counts as 20 percentile points


@lru_cache(maxsize=2)
def pool(today: date) -> pd.DataFrame:
    """The three snapshots' profitable non-financial companies: gross margin, R&D share, operating margin and
    Damodaran's industry and sector."""
    co, shares, parts = damodaran.load("companies").set_index(["market", "code"]), rd.load(), []
    orgs = load(listings.PATH).drop_duplicates(["market", "code"]).set_index(["market", "code"])["org_code"]  # one company's
    for m in ("cn", "us", "hk"):
        s = sheet.snapshot(m, today)
        if s.empty:
            continue
        org = pd.Series(orgs.reindex([(m, c) for c in s["code"]]).to_numpy(), s.index)  # lines in two markets (Alibaba's)
        more = s["code"].map(rd.bought()).fillna(0.0) if m == "us" else 0.0  # as the young company's own margin is read
        parts.append(pd.DataFrame({  # the daily build fills a missing US gross profit from Yahoo
            "market": m, "code": s["code"], "name": s["name"], "financial": s["financial"].fillna(False).astype(bool),
            "gross": s["gross_margin"], "margin": s["ebit"] / s["revenue_ttm"].where(s["revenue_ttm"] > 0) + more,
            "issuer": org.astype(object).where(org.notna(), m + s["code"]), "own_industry": s["industry"], "own_sector": s["sector"]}))
    if not parts:
        return pd.DataFrame(columns=["market", "code", "name", "gross", "margin", "issuer", "own_industry", "own_sector", "rd",
                                     "industry", "sector"])
    t = pd.concat(parts, ignore_index=True)
    key = pd.MultiIndex.from_frame(t[["market", "code"]])
    t = t.assign(rd=shares.reindex(key).to_numpy(), industry=co["industry"].reindex(key).to_numpy(),
                 sector=co["sector"].reindex(key).to_numpy())
    return t[~t["financial"] & t["gross"].between(0, 1) & (t["margin"] > 0) & (t["margin"] < 1)].drop_duplicates("issuer")


def gaps(x: pd.Series, mine: float) -> pd.Series:
    """Each member's percentile in x less mine among them (a tie in the middle)."""
    return x.rank(pct=True) - ((x < mine).mean() + (x <= mine).mean()) / 2


def closest(p: pd.DataFrame, me: dict) -> pd.DataFrame:
    """The CLOSEST members of its sector (me: gross, rd, industry, sector, issuer, market, code), itself left out; none
    without a gross margin or with fewer than CLOSEST. R&D counts only where both sides have it."""
    g = p[(p["sector"] == me.get("sector")) & (p["issuer"] != me.get("issuer"))
          & ~((p["market"] == me.get("market")) & (p["code"] == me.get("code")))]
    use_rd = me.get("rd") is not None and me["rd"] == me["rd"]
    g = g[g["rd"].notna()] if use_rd else g
    if me.get("gross") is None or me["gross"] != me["gross"] or len(g) < CLOSEST:
        return g.iloc[:0]
    d = gaps(g["gross"], me["gross"]) ** 2 + (g["industry"] != me.get("industry")) * OTHER_INDUSTRY ** 2
    if use_rd:
        d = d + gaps(g["rd"], me["rd"]) ** 2
    return g.loc[d.sort_values(kind="stable").index[:CLOSEST]]


def mature(f: dict, today: date) -> dict:
    """The young company's long-run margin: {"mature_margin", "mature_quartiles", "peers", "peer_names"}; None values
    (Damodaran's industry average then stands, value.paths) without Damodaran's sector, a gross margin or ten members."""
    latest, dam, code = f.get("latest") or {}, f.get("damodaran") or {}, (f["market"], f["code"])
    gross = latest["gp"] / latest["revenue"] if latest.get("gp") is not None and (latest.get("revenue") or 0) > 0 else None
    if gross is None:  # SEC has no gross profit for a quarter of filers: the daily build's, the members' own figure
        s = sheet.snapshot(f["market"], today)
        mine = s.loc[s["code"] == f["code"], "gross_margin"] if len(s) else s
        gross = float(mine.iloc[0]) if len(mine) and pd.notna(mine.iloc[0]) else None
    issuer = next((x.get("org_code") for x in f.get("listings") or [] if x.get("org_code")), None)
    shares = rd.load()
    me = {"market": f["market"], "code": f["code"], "issuer": issuer, "gross": gross, "industry": dam.get("industry"),
          "sector": dam.get("sector"), "rd": float(shares[code]) if code in shares.index else None}
    p, group = pool(today), f.get("peers") or {}
    if not me["sector"] and group:  # the fact sheet's peer group, its industry's sector where it is an industry
        p = p[p["market"] == f["market"]].assign(industry=lambda d: d["own_industry"], sector=lambda d: d["own_sector"])
        sectors = p.loc[p[group["by"]] == group["group"], "sector"].mode() if group.get("by") in p else []
        me |= {"industry": group["group"] if group.get("by") == "industry" else None, "sector": sectors[0] if len(sectors) else None}
    g = closest(p, me) if me["sector"] else pd.DataFrame()
    if not len(g):
        return {"mature_margin": None, "mature_quartiles": None, "peers": 0, "peer_names": []}
    return {"mature_margin": float(g["margin"].median()), "peers": len(g), "peer_names": list(g["name"]),
            "mature_quartiles": [float(g["margin"].quantile(0.25)), float(g["margin"].quantile(0.75))]}
