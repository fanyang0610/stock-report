"""Company history from data/history: yearly core ROE, margins, cash flow and revenue summarised per stock (the
v3 inputs and quality screen), the stock's own P/B over the last 7 years (v3's common-sense check), CN
pre-announcements and consensus revisions."""

import functools
from datetime import date, timedelta

import numpy as np
import pandas as pd

from stockreport.fetch import HISTORY
from stockreport.signals import STALE_YEARS

ROE_CLIP = (-0.5, 1.5)  # a yearly ROE on a tiny book can't dominate an average
SHARE_JUMP = np.log(1.6)  # share count change no split explains: the history before it is not comparable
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
    """US annual reports, with the day each became public (filing date, else 90 days after the year end);
    only those public by `today` when given. The fiscal year is the year a week before its end: a 52/53-week year
    ending in the first days of January is the year before's (JNJ's year to 2017-01-01 is 2016), so it no longer
    shares a label with the next year to December 31 and drops out as its duplicate (stage 44)."""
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
    year public by `day` (us_annual's shares: SEC's CommonStockSharesOutstanding at the year end, else the cover
    count a few weeks later) and the fiscal year before it; since: that year's end. Fama and French's (2008) annual
    net share issues, from the reports the 8-year ROA reads. Where either year lacks that count (Meta and Accenture tag
    it by class only), both years' diluted weighted average shares instead. A year whose count is over COUNT_SLIP times off the same
    report's diluted weighted average has none (SEC's units slips: Packaging Corp's 2025 count read 89bn shares for its
    89.6m, Digital Realty's 2024 336,637 for 331m); an earlier count from before the listing none either (listed)."""
    a = us_annual()
    a = a[a["avail"] <= day]
    slip = (a["shares"] / a["dil_shares"]).pipe(lambda r: (r > COUNT_SLIP) | (r < 1 / COUNT_SLIP))
    a = a.assign(shares=a["shares"].where((a["shares"] > 0) & ~slip), dil_shares=a["dil_shares"].where(a["dil_shares"] > 0))
    last = a.groupby("code").tail(1).set_index("code")
    prev = a.set_index(["code", "year"]).reindex(pd.MultiIndex.from_arrays([last.index, last["year"] - 1])).set_axis(last.index)
    both = last["shares"].notna() & prev["shares"].notna()  # else the diluted average both years, a like-for-like pair
    out = pd.DataFrame({"shares": last["shares"].where(both, last["dil_shares"]),
                        "before": prev["shares"].where(both, prev["dil_shares"]), "since": prev["fy_end"]})
    return listed(out[last["year"] >= int(day[:4]) - STALE_YEARS], "us")


def issuance(market: str, day: str) -> pd.Series:
    """US or HK net share issuance by `day` (signals.issuance on us_counts or hk_counts, their report counts
    split-adjusted by the market's splits)."""
    from stockreport.signals import issuance as iss
    return iss((us_counts if market == "us" else hk_counts)(day), read(f"{market}_splits"))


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


def cagr(new: pd.Series, old: pd.Series, n) -> pd.Series:
    return ((new / old) ** (1 / n) - 1).where((new > 0) & (old > 0))


def features(years: pd.DataFrame, codes) -> pd.DataFrame:
    """Per stock, from its last 10 fiscal years: years of history, mean ROE (10 and 5 years), loss years (10 and
    5), margins, 5-year cash conversion and free cash flow, and 5-year revenue growth (v3's own trend and the
    quality screen)."""
    y = years[years["code"].isin(set(codes))].sort_values(["code", "year"]).groupby("code").tail(10).copy()
    y["roe"] = y["roe"].clip(*ROE_CLIP)
    y["k"] = y.groupby("code").cumcount(ascending=False)  # 0 = latest fiscal year
    sums = lambda d, cols: d.groupby("code")[cols].sum(min_count=1)
    g, last5, last2 = y.groupby("code"), sums(y[y["k"] < 5], ["ocf", "ni", "fcf"]), sums(y[y["k"] < 2], ["core", "rev"])
    all10, five = sums(y, ["core", "rev"]), y[y["k"] < 5]
    f = pd.DataFrame({
        "n_years": g["roe"].count(), "roe_hist": g["roe"].mean(), "loss_years": (y["roe"] < 0).groupby(y["code"]).sum(),
        "margin_hist": all10["core"] / all10["rev"].where(all10["rev"] > 0),
        "margin_2y": last2["core"] / last2["rev"].where(last2["rev"] > 0),
        "ocf_ni_5y": last5["ocf"] / last5["ni"].where(last5["ni"] > 0), "fcf_5y": last5["fcf"],
        "ocf_2y_pos": y[y["k"] < 2].groupby("code")["ocf"].min() > 0,
        "roe_5y": five.groupby("code")["roe"].mean().where(five.groupby("code")["roe"].count() >= 3),
        "loss_5y": (five["roe"] < 0).groupby(five["code"]).sum(),
    })
    rev = y.dropna(subset=["rev"]).set_index(["code", "k"])["rev"]
    at = lambda k: rev.xs(k, level="k") if k in rev.index.get_level_values("k") else pd.Series(dtype=float)
    f["rev_cagr_5y"] = cagr(at(0), at(4), 4)
    f.loc[f["n_years"] < 4, ["roe_hist", "margin_hist"]] = np.nan
    return f


def splits_after(splits: pd.DataFrame, codes: pd.Series, days: pd.Series) -> np.ndarray:
    """Product of each code's split ratios after each day (1 without splits)."""
    out, codes, days = np.ones(len(codes)), codes.to_numpy(), days.to_numpy()
    for code, s in splits[splits["code"].isin(set(codes))].groupby("code"):
        rows = np.flatnonzero(codes == code)
        for day, ratio in zip(s["date"], s["ratio"]):
            out[rows[days[rows] < day]] *= ratio
    return out


def closest(s: pd.DataFrame, day: str, want: float) -> float:
    """Among 1 and the products of the latest splits after `day`, the factor closest to `want` in logs."""
    later = s.loc[s["date"] > day].sort_values("date", ascending=False)["ratio"].to_numpy()
    options = np.concatenate([[1.0], np.cumprod(later)])
    return float(options[np.argmin(np.abs(np.log(options) - np.log(max(want, 1e-9))))])


def own_pb(books: pd.DataFrame, monthly: pd.DataFrame, splits: pd.DataFrame, today: date) -> pd.DataFrame:
    """Median and 10th-90th percentile P/B per stock over the last 7 years (24+ months). books: code, avail (the day the
    book is public), book_unit (per listed unit in today's units, own currency); monthly: code, month, close, fx."""
    m = monthly[monthly["month"].between(f"{today.year - 7}-{today.month:02d}", f"{today:%Y-%m}")].copy()
    m["day"] = pd.to_datetime(m["month"] + "-28")
    m["close"] = m["close"] / splits_after(splits, m["code"], m["month"] + "-28")  # today's units
    books = books.assign(day=pd.to_datetime(books["avail"])).drop(columns="avail").sort_values("day")
    m = pd.merge_asof(m.sort_values("day"), books, on="day", by="code")
    m["pb"] = (m["close"] * m["fx"] / m["book_unit"]).where((m["book_unit"] > 0) & (m["close"] > 0))
    m = m.dropna(subset=["pb"])
    return pb_range(m.groupby("code")["pb"], 24)


def pb_range(by, min_n: int) -> pd.DataFrame:
    """Median, 10th and 90th percentile of each stock's P/B history (min_n observations)."""
    out = pd.DataFrame({"own_pb": by.median(), "own_pb_lo": by.quantile(0.1), "own_pb_hi": by.quantile(0.9),
                        "own_pb_n": by.count()})
    return out[out["own_pb_n"] >= min_n]


def us_books(snap: pd.DataFrame, today: date) -> tuple[pd.DataFrame, set, pd.Series]:
    """US annual reports with book (net of preferred) > 0 and the share count in today's listed units.
    SEC restates share counts after a split in some years only, so each year's count goes to today's
    units by the later splits that bring it closest to the latest count; a change no split explains (an
    ADR ratio change, a merger) cuts the history there. The latest count per listed unit (ADRs, share
    classes; snap["shares"]) maps counts to listed units. Also the cut codes and 5-year dilution."""
    a = us_annual(today)
    a["book"] = a["equity"] - a["pref"].fillna(0)
    a = a[a["code"].isin(snap.index) & (a["book"] > 0) & (a["shares"] > 0)].reset_index(drop=True)
    splits = read("us_splits")
    a["f"], a["ref"] = 1.0, a.groupby("code")["shares"].transform("last")
    for code, s in splits[splits["code"].isin(set(a["code"]))].groupby("code"):
        rows = a.index[a["code"] == code]
        last = rows[-1]
        ref = a.at[last, "shares"] * closest(s, a.at[last, "fy_end"], snap.at[code, "shares"] / a.at[last, "shares"])
        a.loc[rows, "ref"] = ref
        a.loc[rows, "f"] = [closest(s, a.at[i, "fy_end"], ref / a.at[i, "shares"]) for i in rows]
    # a book that grew 40%+ beyond its profit (a stock-paid merger) or shrank 40%+ in a profitable year
    # (a spin-off) starts a new history too: the years before it belong to a different company
    prev = a.groupby("code")["book"].shift(1)
    book_jump = (a["book"] > prev * 1.4 + a["ni"].clip(lower=0)) | ((a["book"] < 0.6 * prev) & (a["ni"] > 0))
    adj = a["shares"] * a["f"]  # today's units
    five = adj.groupby(a["code"]).shift(5).where(a.groupby("code")["year"].shift(5) >= a["year"] - 6)
    dilution = (adj / five - 1).groupby(a["code"]).last()
    jump = ((np.log(a["shares"] * a["f"] / a["ref"]).abs() > SHARE_JUMP)
            | book_jump.groupby(a["code"]).shift(-1, fill_value=False)).astype(int)
    cut = jump[::-1].groupby(a["code"][::-1]).cummax()[::-1] > 0  # the jump and every year before it
    cut_codes = set(a.loc[cut, "code"])
    a = a[~cut].copy()
    a["units"] = a["shares"] * a["f"] * a["code"].map(snap["shares"]) / a["ref"]
    return a, cut_codes, dilution


def own_pb_us(snap: pd.DataFrame, today: date) -> pd.DataFrame:
    """US: market value / book (net of preferred) at each month end, in today's listed units (us_books)."""
    a, cut_codes, dilution = us_books(snap, today)
    splits = read("us_splits")
    books = pd.DataFrame({"code": a["code"], "avail": a["avail"], "book_unit": a["book"] / a["units"]})
    currency = a.groupby("code")["currency"].last()
    monthly = read("us_monthly")
    fx = monthly[monthly["code"].str.endswith("=X")].assign(currency=lambda d: d["code"].str[:3])
    fx = fx.set_index(["currency", "month"])["close"]
    m = monthly[monthly["code"].isin(currency.index)].copy()
    cur = m["code"].map(currency)
    m["fx"] = np.where(cur == "USD", 1.0, fx.reindex(pd.MultiIndex.from_arrays([cur, m["month"]])).to_numpy())
    return own_pb(books, m, splits, today).join(dilution.rename("dilution"), how="outer")  # 5-year share count change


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


def own_pb_hk(snap: pd.DataFrame, today: date) -> pd.DataFrame:
    """HK: Eastmoney's book per share (CNY, restated in today's units like its EPS) against month-end
    closes in today's units at that month's HKDCNY=X; a book is public ~90 days after its period."""
    h = hk_results()
    h = h[h["code"].isin(snap.index) & (h["bps"] > 0)]
    books = pd.DataFrame({"code": h["code"], "avail": h["avail"], "book_unit": h["bps"]})
    monthly = read("hk_monthly")
    fx = monthly[monthly["code"] == "HKDCNY=X"].set_index("month")["close"]
    m = monthly[monthly["code"].isin(snap.index)].assign(fx=lambda d: d["month"].map(fx))
    return own_pb(books, m, read("hk_splits"), today)


def own_pb_cn(snap: pd.DataFrame, today: date) -> pd.DataFrame:
    """CN: Eastmoney's P/B (MRQ) on the last trading day of each half-year (6+ in 7 years), to be compared with
    today's Eastmoney P/B (one definition on both sides)."""
    v = read("cn_valuation")
    v = v[v["code"].isin(snap.index) & (v["pb_mrq"] > 0) & (v["period"] >= f"{today.year - 7}-{today.month:02d}")
          & (v["trade_date"] <= today.isoformat())]
    return pb_range(v.groupby("code")["pb_mrq"], 6)


def preannounced(snap: pd.DataFrame, today: date, max_days: int = 120) -> pd.DataFrame:
    """CN 业绩预告 for a period after the latest report (A2.8): the midpoint of the 扣非 profit range (else
    net profit) gives the trailing-12-month core EPS: year-to-date forecast + last fiscal year − the same
    period a year earlier (the notice's own comparison figure)."""
    f = read("cn_forecasts")
    f["item_code"] = f["item_code"].str.zfill(3)
    f = f[f["item_code"].isin(["004", "005"]) & (f["notice_date"] <= today.isoformat())
          & (f["notice_date"] >= (today - timedelta(days=max_days)).isoformat())]
    f = f[f["code"].isin(snap.index) & (f["period"] > f["code"].map(snap["period"]).fillna(""))]
    f = f.sort_values(["code", "period", "item_code", "notice_date"]).groupby("code").tail(1)  # newest period, 扣非 first
    mid = f[["amount_low", "amount_high"]].mean(axis=1)
    fy = cn_years().drop_duplicates(["code", "year"]).set_index(["code", "year"])
    last = fy.reindex(pd.MultiIndex.from_arrays([f["code"], f["period"].str[:4].astype(int) - 1]))
    last_fy = np.where(f["item_code"] == "005", last["core"], last["ni"])
    ttm = np.where(f["period"].str.endswith("12-31"), mid, mid + last_fy - f["prior_year"])
    out = pd.DataFrame({"pre_period": f["period"].to_numpy(), "pre_notice": f["notice_date"].to_numpy(),
                        "pre_type": f["type"].to_numpy(), "pre_ttm": ttm}, index=f["code"].to_numpy())
    out["pre_eps_ttm"] = out["pre_ttm"] / snap["shares"].reindex(out.index)
    return out.dropna(subset=["pre_eps_ttm"])


def revisions(market: str, today: date, weeks: int = 4) -> pd.Series:
    """Change of next year's consensus EPS since the newest weekly snapshot at least `weeks` old, for the
    same fiscal year (after a year roll: this year's estimate against the old next year's). Empty until
    the snapshots span that long."""
    path = HISTORY / f"{market}_consensus.csv.gz"
    if not path.exists():
        return pd.Series(dtype=float)
    s = read(f"{market}_consensus")
    s = s[s["snapshot"] <= today.isoformat()]
    old_day = s.loc[s["snapshot"] <= (today - timedelta(weeks=weeks)).isoformat(), "snapshot"].max()
    if pd.isna(old_day):
        return pd.Series(dtype=float)
    new, old = (s[s["snapshot"] == d].set_index("code") for d in (s["snapshot"].max(), old_day))
    old = old.reindex(new.index)
    rolled = new["e1_year"].str[:4] > old["e1_year"].str[:4]
    before = old["eps_e2"].where(~rolled, old["eps_e3"] if "eps_e3" in old else np.nan)
    now = new["eps_e1"].where(rolled, new["eps_e2"])
    return ((now - before) / before.abs()).where(before.abs() > 0.01).dropna()


def load(market: str, snap: pd.DataFrame, today: date) -> pd.DataFrame:
    """History features, own P/B range, consensus revisions and (CN) pre-announcements / (US) preferred shares
    per stock, from what was public on `today` (the backtest runs it on past days)."""
    years = YEARS[market]()
    years = years[years["avail"] <= today.isoformat()]
    out = features(years, snap.index).reindex(snap.index)
    out = out.join({"cn": own_pb_cn, "us": own_pb_us, "hk": own_pb_hk}[market](snap, today))
    if market == "cn":
        out = out.join(preannounced(snap, today))
    if market == "us":
        out = out.join(us_preferred(snap, today))
    out["revision"] = revisions(market, today)
    return out
