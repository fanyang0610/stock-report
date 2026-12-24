"""Company history from data/history, each figure with the day it became public: the fiscal years behind the score's
long-run profitability and the cyclical companies, the share counts behind net issuance, the splits after a day, and the
US companies' preferred shares."""

import functools
from datetime import date, timedelta

import numpy as np
import pandas as pd

from stockreport.fetch import HISTORY
from stockreport.signals import STALE_YEARS

LAG = timedelta(days=90)  # a report without a filing date is public this long after its period (HK, gaps)
STR = {c: str for c in ("code", "period", "fy_end", "filed", "date", "month", "notice_date", "snapshot", "e1_year",
                        "date_type", "trade_date", "item_code", "start")}


@functools.lru_cache(maxsize=32)
def _read(path, mtime: float) -> pd.DataFrame:
    return pd.read_csv(path, dtype=STR)


def read(name: str) -> pd.DataFrame:
    """A history table (cached while the file is unchanged; the backtest points HISTORY elsewhere)."""
    path = HISTORY / f"{name}.csv.gz"
    return _read(path, path.stat().st_mtime).copy()


def cn_years() -> pd.DataFrame:
    """CN fiscal years on 扣非 profit and total assets, the amounts each annual report states (CN_DEDUCT's year to date
    at December 31 and its total assets), public when both tables have them; roa = 扣非 profit ÷ total assets. Never
    rebuilt from per-share figures: 扣非 EPS ÷ EPS was over 10% off in a fifth of the years (中国船舶 2022: a CNY 0.17bn
    loss for a 2.75bn one), and the book per share × profit ÷ EPS took EPS restated for later bonus shares (CATL 2022:
    CNY 288bn for its ~164bn). A year without the amounts has none (rule 5)."""
    a = read("cn_annual")
    a = a[a["period"].str.endswith("12-31")].drop_duplicates(["code", "period"], keep="last")
    d = read("cn_deduct").rename(columns={"notice_date": "deduct_notice"})
    d = d[d["period"].str.endswith("12-31")].reindex(columns=["code", "period", "deduct_notice", "deduct", "assets"])
    a = a.merge(d, on=["code", "period"], how="left")
    notice, later = a["notice_date"].fillna(""), a["deduct_notice"].fillna("")
    assets = a["assets"].where(a["assets"] > 0)
    return pd.DataFrame({"code": a["code"], "year": a["period"].str[:4].astype(int), "core": a["deduct"], "ni": a["np"],
                         "rev": a["revenue"], "gm": a["gross_margin"] / 100, "avail": np.where(later > notice, later, notice),
                         "assets": assets, "roa": a["deduct"] / assets, "currency": "CNY"})


def us_annual(today: date | None = None) -> pd.DataFrame:
    """US annual reports, with the day each became public (filing date, else 90 days after the year end); only those
    public by `today` when given. The fiscal year is the year a week before its end: a 52/53-week year ending in the
    first days of January is the year before's (JNJ's year to 2017-01-01 is 2016), so two years never share a label."""
    a = read("us_annual")
    a["year"] = (pd.to_datetime(a["fy_end"]) - timedelta(days=7)).dt.year
    a["avail"] = a["filed"].fillna((pd.to_datetime(a["fy_end"]) + LAG).dt.strftime("%Y-%m-%d"))
    if today is not None:
        a = a[a["avail"] <= today.isoformat()]
    return a.sort_values(["code", "fy_end"]).drop_duplicates(["code", "year"], keep="last").reset_index(drop=True)


def us_years() -> pd.DataFrame:
    """US fiscal years on continuing operations less preferred dividends, over book net of preferred
    equity, and over assets (roa: the long-run profitability, signals.long_run; reporting currency, only ratios)."""
    a = us_annual()
    core = a["ni_cont"].fillna(a["ni"]) - (a["ni"] - a["ni_common"]).clip(lower=0).fillna(0)
    eq = a["equity"] - a["pref"].fillna(0)
    prev = eq.groupby(a["code"]).shift(1)
    roe = (core / ((eq + prev) / 2).where(prev > 0, eq)).where(eq > 0)
    assets = a["assets"].where(a["assets"] > 0)
    return pd.DataFrame({"code": a["code"], "year": a["year"], "roe": roe, "core": core, "ni": a["ni"],
                         "rev": a["revenue"], "ocf": a["ocf"], "gm": a["gp"] / a["revenue"],
                         "fcf": a["ocf"] - a["capex"].fillna(0), "avail": a["avail"],
                         "assets": assets, "roa": core / assets, "book": eq, "currency": a["currency"]})


def hk_results() -> pd.DataFrame:
    """HK main indicators; no filing dates, so a period is public 90 days after it ends (A4)."""
    h = read("hk_results")
    h["date_type"] = h["date_type"].str.zfill(3)
    h["avail"] = (pd.to_datetime(h["period"]) + LAG).dt.strftime("%Y-%m-%d")
    return h.sort_values(["code", "period"])


def hk_years() -> pd.DataFrame:
    """HK fiscal years in each company's reporting currency (Yahoo's, as the universe's HK figures): Eastmoney gives
    every amount in CNY at its period's rate, so each goes back at that rate (yahoo.cny_per) and a change over the
    years isn't an exchange-rate move; without a known currency or rate, none. roa = profit to shareholders ÷ total
    assets, as the US."""
    from stockreport.fetch import yahoo
    fy = hk_results()
    fy = fy[fy["date_type"] == "001"].assign(year=lambda d: d["period"].str[:4].astype(int))
    fy = fy.drop_duplicates(["code", "year"], keep="last")
    cons = pd.read_csv(yahoo.CONSENSUS, dtype={"code": str}) if yahoo.CONSENSUS.exists() else \
        pd.DataFrame(columns=["code", "report_currency"])
    currency = fy["code"].map(cons.dropna(subset=["report_currency"]).drop_duplicates("code", keep="last")
                              .set_index("code")["report_currency"])
    rate = yahoo.cny_per(currency.fillna("").astype(str), fy["period"]).where(currency.notna())  # "": no rate
    assets = (fy["assets"] if "assets" in fy else pd.Series(np.nan, index=fy.index)).where(lambda x: x > 0) / rate
    return pd.DataFrame({"code": fy["code"], "year": fy["year"], "core": fy["np"] / rate, "ni": fy["np"] / rate,
                         "rev": fy["revenue"] / rate, "gm": fy["gross_margin"] / 100, "avail": fy["avail"],
                         "assets": assets, "roa": fy["np"] / rate / assets, "currency": currency})


YEARS = {"cn": cn_years, "us": us_years, "hk": hk_years}
COUNT_ROUNDING = 0.01  # an HK count from an EPS whose rounding can move it more than 1% is left out (ABC: 0.37-0.40)
COUNT_SLIP = 100  # a US year-end count this far from the same report's diluted average is a units slip (PKG 2025)


def listed(counts: pd.DataFrame, market: str) -> pd.DataFrame:
    """The counts whose earlier one is from a month the stock traded (its monthly prices, yahoo.update_history): a
    count from before a listing or a spin-off (Ralliant's 100 shares held by Fortive, a new HK listing's pre-IPO
    shares) isn't a listed company's issuance."""
    first = read(f"{market}_monthly").groupby("code")["month"].min()
    return counts[counts["since"].str[:7] >= counts.index.map(first).fillna("9999")]


def us_counts(day: str) -> pd.DataFrame:
    """US shares outstanding for net issuance (signals.issuance, with read("us_splits")): each code's latest fiscal
    year public by `day` (us_annual's shares: SEC's CommonStockSharesOutstanding at the year end, else the cover count
    a few weeks later) and the fiscal year before it; since: that year's end. Where either year lacks that count (Meta
    and Accenture tag it by class only), both years' diluted weighted average shares instead. A year whose count is
    over COUNT_SLIP times off the same report's diluted weighted average has none (SEC's units slips: Packaging Corp's
    89.6m shares read 89bn); an earlier count from before the listing none either (listed)."""
    a = us_annual()
    a = a[a["avail"] <= day]
    slip = (a["shares"] / a["dil_shares"]).pipe(lambda r: (r > COUNT_SLIP) | (r < 1 / COUNT_SLIP))
    a = a.assign(shares=a["shares"].where((a["shares"] > 0) & ~slip), dil_shares=a["dil_shares"].where(a["dil_shares"] > 0))
    last = a.groupby("code").tail(1).set_index("code")
    prev = a.set_index(["code", "year"]).reindex(pd.MultiIndex.from_arrays([last.index, last["year"] - 1])).set_axis(last.index)
    both = last["shares"].notna() & prev["shares"].notna()  # else the diluted average both years, a like-for-like pair
    out = pd.DataFrame({"shares": last["shares"].where(both, last["dil_shares"]),
                        "before": prev["shares"].where(both, prev["dil_shares"]), "since": prev["fy_end"], "average": ~both})
    return listed(out[last["year"] >= int(day[:4]) - STALE_YEARS], "us")


def issuance(market: str, day: str) -> pd.Series:
    """US or HK net share issuance by `day` (signals.issuance on us_counts or hk_counts, their report counts
    split-adjusted by the market's splits). A US average that moves by more than half in a year is no issuance: it takes
    in the partners' units in some years and leaves them out in others (Rocket's 1,981m, 141m and 1,322m)."""
    from stockreport.signals import issuance as iss
    counts = (us_counts if market == "us" else hk_counts)(day)
    out = iss(counts, read(f"{market}_splits"))
    return out.where(~(counts["average"].reindex(out.index) & (out.abs() > np.log(1.5)))) if market == "us" else out


def hk_counts(day: str) -> pd.DataFrame:
    """HK shares for net issuance: the EPS denominator, profit to shareholders over basic EPS (the weighted average
    shares of the period, as reported: Eastmoney's main indicators carry today's issued shares back to every period,
    and its EPS figures are as first reported), of the latest report public by `day` and of the same period a year
    earlier (an interim against the interim, a year against the year); since: that period's end. The latest pair that
    passes the rounding bound, so it can be an older year's, at most STALE_YEARS before the day's. Profit and EPS are
    in CNY at the same period-end rate, so the rate drops out. Most EPS figures are given to 2 decimals in the
    reporting currency: a count whose EPS's rounding (half a unit of the figure's last decimal, at least the second;
    a reporting currency's half cent where Eastmoney converted it) can move it more than COUNT_ROUNDING is left out; an earlier count from before the listing too (listed)."""
    from stockreport.fetch import yahoo
    h = hk_results()
    h = h[(h["avail"] <= day) & h["np"].notna() & (h["eps"] != 0)].drop_duplicates(["code", "period"], keep="last")
    cons = pd.read_csv(yahoo.CONSENSUS, dtype={"code": str}) if yahoo.CONSENSUS.exists() else \
        pd.DataFrame(columns=["code", "report_currency"])
    currency = h["code"].map(cons.dropna(subset=["report_currency"]).drop_duplicates("code", keep="last")
                             .set_index("code")["report_currency"])
    places = pd.Series(8, index=h.index)
    for k in range(7, -1, -1):  # the fewest decimals that give the figure ...
        places = places.where((h["eps"].round(k) - h["eps"]).abs() > 1e-9, k)
    places = places.clip(lower=2)  # ... 2 at least: 0.40 reads as 0.4 (a 0.220 is taken as 2 decimals: left out sooner)
    rate = yahoo.cny_per(currency.fillna("").astype(str), h["period"]).where(currency.notna())
    half = (0.5 * 10.0 ** -places).where(currency == "CNY", 0.005 * rate)
    h = h.assign(shares=h["np"] / h["eps"], exact=half / h["eps"].abs() <= COUNT_ROUNDING)
    h = h[(h["shares"] > 0) & h["exact"]]
    last = h.groupby("code").last()
    year_ago = (pd.to_datetime(last["period"]) - pd.DateOffset(years=1)).dt.strftime("%Y-%m-%d")
    before = h.set_index(["code", "period"])["shares"].reindex(pd.MultiIndex.from_arrays([last.index, year_ago]))
    out = pd.DataFrame({"shares": last["shares"], "before": before.to_numpy(), "since": year_ago}, index=last.index)
    return listed(out[last["period"].str[:4].astype(int) >= int(day[:4]) - STALE_YEARS], "hk")


def quote_per(market: str) -> pd.Series | None:
    """Quote-currency units per unit of each reporting currency at today's rates (Yahoo's, as the universe converts its
    trailing figures), for the years' average profit (signals.long_run); CN: None, every amount in CNY."""
    if market == "cn":
        return None
    from stockreport.fetch import yahoo
    fx = yahoo.load_fx()  # units per US dollar
    return (fx["HKD"] if market == "hk" else 1.0) / fx


def splits_after(splits: pd.DataFrame, codes: pd.Series, days: pd.Series) -> np.ndarray:
    """Product of each code's split ratios after each day (1 without splits)."""
    out, codes, days = np.ones(len(codes)), codes.to_numpy(), days.to_numpy()
    for code, s in splits[splits["code"].isin(set(codes))].groupby("code"):
        rows = np.flatnonzero(codes == code)
        for day, ratio in zip(s["date"], s["ratio"]):
            out[rows[days[rows] < day]] *= ratio
    return out


def us_preferred(snap: pd.DataFrame, today: date) -> pd.DataFrame:
    """Share of book that is preferred equity and of profit that goes to preferred dividends, from each
    company's latest annual report (at most 18 months old), every figure from that same fiscal year (taking
    each column's newest non-empty value paired one year's profit with another year's common-share income).
    Without the common-share figure: no deduction when that year shows no preferred equity, else the share
    from the latest year with both figures (at most 2 years older), else none (pref_unknown)."""
    a = us_annual(today)
    a = a[a["code"].isin(snap.index)]
    last = a.groupby("code").tail(1).set_index("code")
    last = last[last["fy_end"] >= (today - timedelta(days=548)).isoformat()]
    share = lambda r: ((r["ni"] - r["ni_common"]) / r["ni"]).where(r["ni"] > 0)
    pair = a.dropna(subset=["ni", "ni_common"]).groupby("code").tail(1).set_index("code").reindex(last.index)
    has_pref, missing = last["pref"].fillna(0) > 0, last["ni_common"].isna()
    near = pair["year"] >= last["year"] - 2
    div = share(last).where(~missing, share(pair).where(has_pref & near, np.where(has_pref, np.nan, 0.0)))
    return pd.DataFrame({"pref_share": (last["pref"] / last["equity"]).where(last["equity"] > 0).clip(0, 0.5).fillna(0),
                         "pref_div_share": div.clip(0, 0.5).fillna(0), "pref_unknown": has_pref & missing & ~near})
