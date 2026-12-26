"""Universe and metrics: filter the market, keep the top N by market value and compute the trailing figures the score
(signals.py) and the cards use (docs/PLAN.md, "The score"). Figures are kept as reported, not winsorized: the score
uses percentiles, and the cards show them."""

import logging
import re
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

from stockreport import crosscheck
from stockreport.config import CONFIG, DATA
from stockreport.fetch import abroad, eastmoney, frames, hkex, nasdaq, sec, swclass, tdx, yahoo
from stockreport.research import damodaran
from stockreport.research.accounts import ebit
from stockreport.signals import forward, fy_end, issuance
from stockreport.valuation import company

log = logging.getLogger(__name__)
A_SHARE = re.compile(r"^(60[0-5]\d{3}|68[89]\d{3}|00[0-3]\d{3}|30[01]\d{3})$")
NEEDED = ["np_ttm", "revenue_ttm", "bps"]  # a stock without these is dropped (rule 5); growth isn't scored
CN_FINANCIAL = ["银行", "非银金融"]  # 申万 level 1: banks, brokers, insurers and 多元金融 (leasing, trusts)
# The score's financials (docs/PLAN.md, "The score"): banks, insurers, brokers and other lenders, whose
# balance sheet is the product. US: SEC SIC 6000-6199 (credit institutions) and 6300-6399 (insurance carriers) too.
US_SIC = [(6000, 6199), (6300, 6399)]
# The financial sector, whose leverage isn't read (fin_sector): US SIC 6000-6499, finance and insurance.
FIN_SIC = (6000, 6499)
LAG_DAYS = 185  # statement_ebit: at most one half-year report behind the card's figures
CONSENSUS = ["analysts", "e1_year", "eps_e1", "eps_e2", "eps_e3"]  # CN and US: three estimate years


def us_sic(cik: pd.Series) -> pd.Series:
    """Each stock's SEC SIC code by its CIK (frames.SIC; NaN where unknown)."""
    codes = pd.read_csv(frames.SIC, dtype={"code": str}).drop_duplicates("code").set_index("code")["sic"] \
        if frames.SIC.exists() else pd.Series(dtype=float)
    return codes.reindex(cik.dropna().astype("int64").astype(str)).set_axis(cik.dropna().index).reindex(cik.index)


def us_financial(industry: pd.Series, cik: pd.Series) -> pd.Series:
    """Nasdaq's bank, broker and insurer industries, or a lender or insurer by its SEC SIC code (Nasdaq puts AmEx,
    Synchrony and SoFi under "Finance: Consumer Services" with Moody's and Equifax)."""
    sic = us_sic(cik).reindex(industry.index)
    return industry.isin(CONFIG["peers"]["financial_industries_us"]) | sum(sic.between(lo, hi) for lo, hi in US_SIC).astype(bool)


def us_sector(df: pd.DataFrame) -> pd.Series:
    """The US peer sector: Damodaran's (damodaran.sectors: his classification, an ADR's home line, else its SEC SIC
    code's majority), "Other" where none. Nasdaq's own sectors file Altria under Health Care and Ciena under
    Utilities, and explain less of what moves together."""
    return damodaran.sectors("us", df, us_sic(df["cik"])).fillna("Other")


def fin_sector(df: pd.DataFrame, market: str) -> pd.Series:
    """The financial sector: the score's financials and the fee businesses beside them (asset managers, insurance
    brokers, exchanges), whose consolidated liabilities are largely clients' money, policies or their funds' debt, so
    leverage doesn't mean distress there: debt ÷ assets isn't read for them. CN 申万 银行 and 非银金融 (the score's financials
    already); HK Eastmoney's 金融 sector; US SEC SIC 6000-6499 (finance and insurance: real estate and REITs, 6500 and
    up, borrow against their own assets)."""
    fin = df["financial"].astype(bool)
    if market == "hk":
        return fin | (df["sector"] == "金融")
    if market == "us":
        return fin | us_sic(df["cik"]).between(*FIN_SIC)
    return fin


def load_results(table: str = "results") -> pd.DataFrame:
    """All saved CN report periods of a table (cn_<table>_<period>.csv.gz), with a period column."""
    paths = sorted((DATA / "fundamentals").glob(f"cn_{table}_*.csv.gz"))
    if not paths:
        return pd.DataFrame(columns=["code", "period"])
    return pd.concat([pd.read_csv(p, dtype={"code": str, "notice_date": str}).assign(period=p.name[4 + len(table):-7])
                      for p in paths], ignore_index=True)


def ttm(results: pd.DataFrame, need: list[str] | None = None) -> pd.DataFrame:
    """Latest report per stock, plus trailing-12-month revenue and profit (and 扣非 EPS where the table has it), or the
    `need` columns: TTM = year-to-date + last full year - same period of last year; the fiscal year starts on the row's
    `start` (HK) or Jan 1."""
    cols = need or ["revenue", "np"] + (["eps_deduct"] if "eps_deduct" in results else [])
    results = results.dropna(subset=need or ["revenue", "np"])
    latest = results.loc[results.groupby("code")["period"].idxmax()].copy()
    start = pd.to_datetime(latest["start"] if "start" in latest else latest["period"].str[:4] + "-01-01")
    latest["fy_period"] = (start - pd.Timedelta(days=1)).dt.strftime("%Y-%m-%d")
    latest["prior_period"] = (latest["period"].str[:4].astype(int) - 1).astype(str) + latest["period"].str[4:]
    keyed = results.set_index(["code", "period"])[cols]
    for tag, col in (("fy", "fy_period"), ("prior", "prior_period")):
        other = keyed.reindex(pd.MultiIndex.from_arrays([latest["code"], latest[col]]))
        for c in cols:
            latest[f"{c}_{tag}"] = other[c].to_numpy()
    annual = (pd.to_datetime(latest["period"]) - start).dt.days > 350
    for c in cols:
        latest[f"{c}_ttm"] = np.where(annual, latest[c], latest[c] + latest[f"{c}_fy"] - latest[f"{c}_prior"])
    return latest.set_index("code")


def statement_ebit(rows: pd.DataFrame, market: str, period: pd.Series) -> pd.Series:
    """Trailing-12-month EBIT from Eastmoney's income lines (eastmoney.CN_EBIT, eastmoney.HK_EBIT), each report's on
    research/accounts.ebit's definitions (the research report's operating profit: without investment income,
    fair-value changes and interest income, plus interest expense), summed like revenue (ttm). Kept where its latest
    report is at most LAG_DAYS older than the one the rest of the stock's figures come from (`period`): Eastmoney
    updates its HK statements and main indicators on different days, and a newer statement is kept; an older one, or
    none, leaves Yahoo's (yahoo_balance)."""
    if rows.empty:
        return pd.Series(np.nan, index=period.index)
    if "start" in rows:  # a fiscal-year change gives two reports for one period end (00653's 2024-12-31): the new year's
        rows = rows.sort_values("start").drop_duplicates(["code", "period"], keep="last")
    rows = rows.assign(ebit=ebit(market, rows))
    t = ttm(rows, ["ebit"]).reindex(period.index)
    lag = (pd.to_datetime(period) - pd.to_datetime(t["period"])).dt.days
    return t["ebit_ttm"].where(lag <= LAG_DAYS)


def yahoo_balance(df: pd.DataFrame, market: str, quote: str) -> pd.DataFrame:
    """Trailing EBIT and Yahoo's latest debt, cash (with short-term investments), minorities and preferred stock in
    the quote currency (fetch/yahoo.py), EV = market value + debt + minorities + preferred stock − cash (the claims
    ahead of common holders, at carrying value: preferred stock, and in CN the perpetual bonds booked as equity; the
    book value and earnings per share already leave them out, history.py). EBIT is the operating profit of the
    company's own statements (op_ttm, quote currency): what US filers report to the SEC as operating income where they
    tag it, CN and HK operating profit from Eastmoney's statements (statement_ebit); else Yahoo's, which is pretax
    profit plus interest and so carries investment gains, fair-value changes and one-off items below operating income.
    A debt, minorities or preferred line Yahoo doesn't list is none; without a cash line the balance sheet wasn't
    read: no EBIT or no cash leaves EBIT/EV out (rule 5)."""
    path = yahoo.gaps_path(market)
    y = pd.read_csv(path, dtype={"code": str}).drop_duplicates("code", keep="last").set_index("code") \
        if path.exists() else pd.DataFrame(columns=["yahoo", "currency"])
    y = y[y["yahoo"] == "ok"].reindex(df.index).reindex(columns=["currency", "ebit_ttm", "debt", "cash", "minority",
                                                                  "pref", "other_equity"])
    fx = yahoo.load_fx()
    rate = (fx.get(quote, np.nan) / y["currency"].map(fx)).where(y["currency"] != quote, 1.0)
    if market == "cn":  # China's 其他权益工具 (preferred shares and perpetual bonds) is Yahoo's OtherEquityInterest, equal to
        # Eastmoney's line (招商银行 199.989bn, 比亚迪 17.08bn) and holding the preferred shares: the larger line. In the
        # US and HK that line is other reserves (携程's equals its whole equity), so they take the preferred stock only
        y["pref"] = y[["pref", "other_equity"]].clip(lower=0).max(axis=1)
    items = y[["debt", "cash", "minority", "pref"]].mul(rate, axis=0)
    ebit = y["ebit_ttm"] * rate
    if "op_ttm" in df:
        ebit = df["op_ttm"].where(df["op_ttm"].notna(), ebit)
    have = ebit.notna()
    ev = df["mcap"] + (items[["debt", "minority", "pref"]].fillna(0).sum(axis=1) - items["cash"]).where(have)
    return df.assign(ebit=ebit, ev=ev, cash=items["cash"].where(have))


def estimates(df: pd.DataFrame, table: pd.DataFrame, per_unit: pd.Series) -> pd.DataFrame:
    """Next year's consensus EPS now and 90 days ago (est_now, est_90; Yahoo's +1y) in the quote currency
    (`per_unit`: quote-currency units per estimate-currency unit, per stock), its analyst count (est_n) and fiscal year
    (rev_year). Yahoo shows 0 where it has no 90-day-old figure (yahoo.parse_trend): missing."""
    t = table.reindex(df.index)
    return df.assign(est_now=t["eps_e2"] * per_unit, est_90=t["eps_e2_90"].replace(0, np.nan) * per_unit,
                     est_n=t["analysts"].fillna(0), rev_year=fy_end(t["e1_year"]).dt.year + 1)


def recent_trend(table: pd.DataFrame, today: date, info: dict) -> pd.DataFrame:
    """The estimate trend for the revisions, without rows fetched more than `trend_max_days` ago (Yahoo blocked for
    longer: its weekly refresh failed twice): their revisions are missing, at the middle as any missing component."""
    cutoff = (today - timedelta(days=CONFIG["fetch"]["trend_max_days"])).isoformat()
    old = table["fetched"].astype(str) < cutoff if "fetched" in table else pd.Series(False, index=table.index)
    if old.any():
        info["revisions_old"] = int(old.sum())
    return table.assign(eps_e2=table["eps_e2"].where(~old), eps_e2_90=table["eps_e2_90"].where(~old))


def trading_days(prices: pd.DataFrame) -> np.ndarray:
    """The market's trading days: days with prices for at least half as many stocks as its busiest day, so one stock's
    stray newer row doesn't make a day, and an index that skipped a day (Yahoo's ^HSI at times) doesn't remove one."""
    n = prices.groupby("date")["code"].nunique()
    return np.sort(n.index[n >= n.max() / 2].to_numpy())


def price_metrics(prices: pd.DataFrame, codes: list[str]) -> pd.DataFrame:
    """12-1 month momentum, the 6-month return and 1-year volatility from returns chained as close / prev-close (ex-rights adjusted), on the market's trading days."""
    dates = trading_days(prices)
    px = prices[prices["code"].isin(codes)]
    traded = px["volume"] > 0
    ret = (px["close"] / px["prev_close"] - 1).where(traded)
    wide = pd.DataFrame({"date": px["date"], "code": px["code"], "ret": ret}).pivot(index="date", columns="code", values="ret")
    wide = wide.reindex(index=dates, columns=codes)
    level = (1 + wide.fillna(0)).cumprod()
    first = px.groupby("code")["date"].min().reindex(codes)
    last = date.fromisoformat(dates[-1])
    t0 = dates[dates <= (last - timedelta(days=365)).isoformat()]  # last close a year ago
    t1 = dates[dates <= (last - timedelta(days=30)).isoformat()][-1]  # and a month ago
    t6 = dates[dates <= (last - timedelta(days=182)).isoformat()]
    out = pd.DataFrame(index=codes)
    if len(t0):
        out["mom_12_1"] = (level.loc[t1] / level.loc[t0[-1]] - 1).where(first <= t0[-1])
    if len(t6):
        out["ret_6m"] = (level.iloc[-1] / level.loc[t6[-1]] - 1).where(first <= t6[-1])
    year = wide[wide.index > (last - timedelta(days=365)).isoformat()]
    out["vol_1y"] = year.std() * np.sqrt(252)
    out.loc[year.count() < 120, "vol_1y"] = np.nan
    return out


def cn_issuance(shares: pd.Series, ago: pd.DataFrame, today: date) -> pd.Series:
    """CN net share issuance (signals.issuance): today's total shares (the quotes') against the total a year earlier
    (eastmoney.update_cn_shares_ago: Eastmoney's count as of that day), less the bonus shares (送转) with ex-dates
    between (cn_dividends: 1 + the bonus per share), counts as of their days, so exact."""
    bonus = pd.read_csv(DATA / "fundamentals" / "cn_dividends.csv.gz", dtype={"code": str, "ex_date": str})
    bonus = bonus[(bonus["bonus"] > 0) & (bonus["ex_date"] <= today.isoformat())]
    ago = ago.drop_duplicates("code").set_index("code").reindex(shares.index)
    counts = pd.DataFrame({"shares": shares, "before": ago["shares"], "since": ago["date"]})
    splits = pd.DataFrame({"code": bonus["code"], "date": bonus["ex_date"], "ratio": 1 + bonus["bonus"]})
    return issuance(counts, splits, exact=True)


def bonus_since(period: pd.Series, today: date) -> pd.Series:
    """How many shares one share of the report's date has become by today's bonus issues (送转): the report's per-share
    figures are on the old count, so without it a 40% bonus after the third quarter leaves the book value per share
    40% too high."""
    path = DATA / "fundamentals" / "cn_dividends.csv.gz"
    if not path.exists():
        return pd.Series(1.0, period.index)
    b = pd.read_csv(path, dtype={"code": str, "ex_date": str}).reindex(columns=["code", "ex_date", "bonus"])
    b = b[(b["bonus"] > 0) & (b["ex_date"] <= today.isoformat()) & (b["ex_date"] > b["code"].map(period).fillna("9999"))]
    return (1 + b["bonus"]).groupby(b["code"]).prod().reindex(period.index).fillna(1.0)


def dividends(df: pd.DataFrame, market: str, today: date) -> pd.DataFrame:
    """The last year's cash dividends per share (dps_ttm, quote currency; company.a_year) and what of them can be counted on (dps_next,
    company.lasting), which the yield in the score, the card and the target all read. A payment stands as the company's own
    table has it (Yahoo's, read whole each week): the daily one keeps the amount paid on the shares before a split or a bonus
    issue, and lacks a few (思格新能's was nine times too high, 云南白药's autumn payment was missing)."""
    path = Path(str(yahoo.DIVIDENDS).format(market))
    daily = [pd.read_csv(path, dtype={"code": str, "ex_date": str})] if path.exists() else []
    own = [t.assign(code=c, ex_date=t["ex_date"].astype(str).str[:10]) for c in df.index if len(t := company.table(market, c, "dividends"))]
    paid = pd.concat([*daily, *own, pd.DataFrame(columns=["code", "ex_date", "dps"])], ignore_index=True).drop_duplicates(["code", "ex_date"], keep="last")
    paid = paid[paid["ex_date"] >= (today - timedelta(days=400)).isoformat()].assign(dps=pd.to_numeric(paid["dps"]))
    year = pd.Series({c: company.a_year(t, pd.Timestamp(today))["dps"].sum() for c, t in paid.groupby("code")}, dtype=float).reindex(df.index).fillna(0)
    lasts = [company.lasting(market, c, pd.Timestamp(today), d, e, p) if d else 0.0 for c, d, e, p in zip(df.index, year, df["eps_ntm"], df["price"])]
    return df.assign(dps_ttm=year, dps_next=lasts, div_yield=lasts / df["price"])


def screen(df: pd.DataFrame, prices: pd.DataFrame, today: date, market: str, info: dict) -> pd.DataFrame:
    """Traded on the last day (by its volume or, as Yahoo gives Tencent a volume of 0 on a half day, a close that moved: track.py's
    rule too), 20-day average turnover above the minimum. New listings are in: some are among the
    market's largest. What a short history can't give (a year's price trend, eight years' profits) is missing, and
    counts as the middle."""
    cfg = CONFIG["universe"]
    last = str(trading_days(prices)[-1])
    today_px = prices[prices["date"] == last].set_index("code")
    df = df[df.index.isin(today_px.index[(today_px["volume"] > 0) | (today_px["close"] != today_px["prev_close"])])]
    info["stages"]["traded on last day"] = len(df)
    recent = np.sort(prices["date"].unique())[-20:]
    turnover = prices[prices["date"].isin(recent)].groupby("code")["amount"].sum() / len(recent)
    df = df.assign(turnover_20d=turnover.reindex(df.index).fillna(0))
    df = df[df["turnover_20d"] >= cfg["min_turnover"][market]]
    info["stages"]["20-day turnover >= min"] = len(df)
    return df


def top_by_value(df: pd.DataFrame, info: dict) -> pd.DataFrame:
    df = df.sort_values("mcap", ascending=False).head(CONFIG["universe"]["top_n"]).copy()
    df["mcap_rank"] = np.arange(1, len(df) + 1)
    info["stages"]["top by market value"] = len(df)
    return df


def ratios(df: pd.DataFrame) -> pd.DataFrame:
    """Per-share numbers and multiples, from price, mcap, shares, np_ttm, revenue_ttm and bps (all in the quote currency)."""
    df["eps_ttm"] = df["np_ttm"] / df["shares"]
    df["sps_ttm"] = df["revenue_ttm"] / df["shares"]
    df["pe"] = (df["mcap"] / df["np_ttm"]).where(df["np_ttm"] > 0)
    df["pb"] = (df["price"] / df["bps"]).where(df["bps"] > 0)
    df["ps"] = (df["mcap"] / df["revenue_ttm"]).where(df["revenue_ttm"] > 0)
    df["roe"] = (df["np_ttm"] / (df["bps"] * df["shares"])).where(df["bps"] > 0)  # none on a negative book
    return df


def pe_apart(df: pd.DataFrame) -> pd.Series:
    """The quote source's trailing P/E stands for another profit than ours: of the other sign or half as much again. A gap
    under a hundredth of sales is no conflict, as in the US check (crosscheck): 中集集团 earned 0.1 or 0.2 billion on sales
    of over 150, and its P/E reads 391 or 208."""
    theirs = df["mcap"] / df["pe_ttm_em"].replace(0, np.nan)
    other = ((df["pe_ttm_em"] > 0) != (df["np_ttm"] > 0)) | ((df["pe"] / df["pe_ttm_em"]).sub(1).abs() > 0.5)
    return df["pe_ttm_em"].notna() & other & ((theirs - df["np_ttm"]).abs() > 0.01 * df["revenue_ttm"].abs())


def finish(df: pd.DataFrame, info: dict, checks: dict) -> tuple[pd.DataFrame, dict]:
    """Drop stocks failing a check (first failing reason is recorded)."""
    bad = pd.Series(False, index=df.index)
    for reason, mask in checks.items():
        mask = mask.fillna(False) & ~bad
        info["dropped"][reason] = sorted(df.index[mask])
        bad |= mask
    df = df[~bad].copy()
    info["stages"]["complete, consistent data"] = len(df)
    return df, info


def build_cn(today: date) -> tuple[pd.DataFrame, dict]:
    cfg = CONFIG["universe"]
    quotes = pd.read_csv(DATA / "quotes" / "cn.csv.gz", dtype={"code": str, "trade_date": str})
    prices = tdx.load_prices()
    last = str(trading_days(prices)[-1])
    info = {"quote_date": quotes["trade_date"].iloc[0], "price_date": last, "stages": {}, "dropped": {}}
    if info["quote_date"] != last:
        log.warning("quotes are for %s but the latest daily package is %s", info["quote_date"], last)

    df = quotes[quotes["code"].str.match(A_SHARE)].set_index("code")
    info["stages"]["A-shares (SH/SZ)"] = len(df)
    df = df[~df["name"].str.contains("|".join(cfg["exclude_name_patterns"]), regex=True)]
    info["stages"]["not ST / delisting"] = len(df)
    df = top_by_value(screen(df, prices, today, "cn", info), info)

    df["price"] = df["close"]
    df["tdx_close"] = prices[prices["date"] == last].set_index("code")["close"].reindex(df.index)
    df = df.join(price_metrics(prices, list(df.index)))
    df["iss"] = cn_issuance(df["shares"], eastmoney.load_cn_shares_ago(), today)
    fund = ttm(load_results())
    df = df.join(fund.reindex(columns=["period", "notice_date", "revenue_ttm", "np_ttm", "bps", "eps", "ocfps",
                                       "gross_margin", "rev_yoy", "np_yoy", "revenue", "np"]))
    df[["bps", "eps", "ocfps"]] = df[["bps", "eps", "ocfps"]].div(bonus_since(df["period"], today), axis=0)
    # cash backing on the latest report's year to date (operating cash flow per share × today's shares)
    df = df.rename(columns={"revenue": "revenue_ytd", "np": "np_ytd"}).assign(ocf_ytd=df["ocfps"] * df["shares"])
    balance = load_results("balance").dropna(subset=["debt_ratio"]).sort_values("period")
    df["debt_ratio"] = balance.groupby("code")["debt_ratio"].last().reindex(df.index) / 100
    df = dividends(ratios(forward(join_consensus(df, DATA / "fundamentals" / "cn_consensus.csv.gz", CONSENSUS), today)), "cn", today)
    df["rev_growth"] = df["rev_yoy"] / 100
    df["np_growth"] = df["np_yoy"] / 100
    df["gross_margin"] = df["gross_margin"] / 100
    df["sector"] = swclass.level1().reindex(df.index).fillna("未分类")
    df["financial"] = df["sector"].isin(CN_FINANCIAL)
    df["fin_sector"] = fin_sector(df, "cn")
    df["op_ttm"] = statement_ebit(load_results("ebit"), "cn", df["period"])
    df = yahoo_balance(df, "cn", "CNY")

    checks = {
        "missing fundamentals": df[NEEDED].isna().any(axis=1),
        "quote vs daily close differ >1%": (df["tdx_close"] / df["price"] - 1).abs() > 0.01,
        "P/E disagrees with source": pe_apart(df),
        "P/B disagrees with source": (df["pb"] / df["pb_mrq_em"]).sub(1).abs() > 0.5,
    }
    return finish(df, info, checks | crosscheck.checks(df, "cn", info))


def us_fundamentals() -> pd.DataFrame:
    """SEC companyfacts rows, and Yahoo rows for the companies SEC has no recent quarterly numbers for
    (mostly foreign filers), converted to US dollars; last, SEC rows without a year-earlier figure where Yahoo has nothing."""
    money = ["revenue_ttm", "np_ttm", "gp_ttm", "ocf_ttm", "op_ttm", "equity", "liabilities", "assets"]
    cols = ["period", "notice_date", "rev_yoy", "np_yoy", "source", "currency"] + money
    read = lambda p: pd.read_csv(p, dtype={"code": str, "period": str, "notice_date": str})
    facts = read(sec.TABLE)
    facts = facts.assign(source="SEC", currency="USD")
    full, bare = facts[sec.covered(facts)], facts[sec.ungrown(facts)]
    gaps = read(yahoo.GAPS) if yahoo.GAPS.exists() else pd.DataFrame(columns=["code", "yahoo"])
    gaps = gaps[gaps["yahoo"] == "ok"].assign(source="Yahoo").reindex(columns=["code"] + cols)
    gaps[money] = gaps[money].div(gaps["currency"].map(yahoo.load_fx()), axis=0)
    both = pd.concat([full, gaps[~gaps["code"].isin(full["code"])]])
    both = pd.concat([both, bare[~bare["code"].isin(both["code"])]]).set_index("code").reindex(columns=cols)
    # a quarter of SEC filers tag neither gross profit nor a cost of revenue (Mastercard, Oracle, GE): Yahoo's
    # standardized gross profit (the cross-checks' second source) fills it, in USD
    yahoo_gp = gaps.set_index("code")["gp_ttm"]
    both["gp_ttm"] = both["gp_ttm"].fillna(yahoo_gp[~yahoo_gp.index.duplicated()].reindex(both.index))
    return both


def join_consensus(df: pd.DataFrame, cons: Path | pd.DataFrame, cols: list[str]) -> pd.DataFrame:
    """The forecasts by code, from a saved table or as given (the US ones: nasdaq.forecasts)."""
    if isinstance(cons, Path):
        cons = pd.read_csv(cons, dtype={"code": str}).set_index("code") if cons.exists() else pd.DataFrame()
    df = df.join(cons.reindex(columns=cols))
    df["analysts"] = df["analysts"].fillna(0)
    return df


def build_us(today: date) -> tuple[pd.DataFrame, dict]:
    prices = yahoo.load_prices()
    last = str(trading_days(prices)[-1])
    info = {"quote_date": last, "price_date": last, "stages": {}, "dropped": {}}
    codes = nasdaq.candidates()
    df = nasdaq.named(nasdaq.load_list().drop_duplicates("code").set_index("code").loc[codes])  # Yahoo's names
    info["stages"][f"ordinary shares (largest {len(codes)})"] = len(df)
    df = screen(df, prices, today, "us", info)
    df["cik"] = sec.load_ciks().reindex(df.index)
    by_turnover = df.sort_values("turnover_20d", ascending=False)
    df = df.loc[by_turnover.index[~(by_turnover["cik"].notna() & by_turnover["cik"].duplicated())]]
    info["stages"]["one share class per issuer"] = len(df)

    recent = prices[prices["date"].isin(np.sort(prices["date"].unique())[-3:])]
    closes = recent.pivot(index="code", columns="date", values="close").reindex(df.index)
    df["price"] = closes[last]
    df["shares"] = df["mcap"] / df["last"]  # the screener's market value is company-wide; its price can lag a day
    df = crosscheck.us_shares(df)  # against SEC's and Yahoo's counts: kept, set to SEC's, or dropped below
    df["mcap"] = df["shares"] * df["price"]
    df = top_by_value(df, info)
    df = df.join(price_metrics(prices, list(df.index)))
    df = df.join(us_fundamentals())
    df["bps"] = df["equity"] / df["shares"]
    df["debt_ratio"] = df["liabilities"] / df["assets"]
    df["gross_margin"] = df["gp_ttm"] / df["revenue_ttm"]
    df["rev_growth"], df["np_growth"] = df["rev_yoy"], df["np_yoy"]
    df = dividends(ratios(forward(join_consensus(df, nasdaq.forecasts(today), CONSENSUS), today)), "us", today)
    trend = pd.read_csv(yahoo.US_TREND, dtype={"code": str}).set_index("code") if yahoo.US_TREND.exists() else \
        pd.DataFrame(columns=["e1_year", "eps_e2", "eps_e2_90", "analysts", "currency"])
    df = estimates(df, recent_trend(trend.reindex(df.index), today, info), 1 / trend["currency"].map(yahoo.load_fx()).reindex(df.index))
    df = yahoo_balance(df, "us", "USD")

    # the screener's price against the closes up to its own day: a failed fetch keeps an older list,
    # whose names have simply moved and whose shares are still good
    fetched = nasdaq.load_list()["fetched"].astype(str).str[:10]
    days = np.sort(prices["date"].unique())
    near = days[days <= fetched.max()][-3:] if len(fetched) and (days <= fetched.max()).any() else days[-3:]
    near_closes = prices[prices["date"].isin(near)].pivot(index="code", columns="date", values="close").reindex(df.index)
    listed_px = (near_closes.div(df["last"], axis=0) - 1).abs().min(axis=1)
    checks = {
        "no recent fundamentals (SEC or Yahoo)": df["source"].isna(),
        "missing fundamentals": df[NEEDED].isna().any(axis=1),
        "listing price vs Yahoo closes differ >1%": listed_px > 0.01,
    }
    df["financial"] = us_financial(df["industry"], df["cik"])
    df["sector"] = us_sector(df)
    df["fin_sector"] = fin_sector(df, "us")
    df = df.join(abroad.load())
    return finish(df, info, checks | crosscheck.checks(df, "us", info))


def hk_fundamentals(currency: pd.Series) -> pd.DataFrame:
    """The latest Eastmoney report per company with TTM revenue and profit, in HKD. Eastmoney converts every company's
    amounts to CNY at each period-end rate: they go back to the reporting currency at that rate (Yahoo's close, ~0.5%
    from Eastmoney's) before the TTM sum, then to HKD at today's rate. Year-to-date revenue, profit and operating cash
    flow stay in the reporting currency (their ratios are what's used). A first- or third-quarter announcement often
    has no balance sheet: the book value is then the last reported one."""
    rows = pd.read_csv(eastmoney.HK_RESULTS, dtype={"code": str, "period": str, "start": str, "date_type": str})
    rows["currency"] = rows["code"].map(currency)
    rows = rows[rows["currency"].notna()]
    money = ["revenue", "np", "bps", "ocf"]
    rows[money] = rows[money].div(yahoo.cny_per(rows["currency"], rows["period"]), axis=0)
    rows = rows.sort_values(["code", "period"], kind="stable")
    rows["bps"] = rows.groupby("code")["bps"].ffill(limit=1)
    df, fx = ttm(rows), yahoo.load_fx()
    df[["revenue_ttm", "np_ttm", "bps"]] = df[["revenue_ttm", "np_ttm", "bps"]].mul(df["currency"].map(fx["HKD"] / fx), axis=0)
    if eastmoney.HK_EBIT.exists():  # the same way: CNY at each period end's rate, back to the reporting currency, HKD
        lines = pd.read_csv(eastmoney.HK_EBIT, dtype={"code": str, "period": str, "start": str, "date_type": str})
        lines = lines.assign(currency=lines["code"].map(currency)).dropna(subset=["currency"])
        money = ["pretax", "interest", "interest_income", "invest_income"]
        lines[money] = lines[money].div(yahoo.cny_per(lines["currency"], lines["period"]), axis=0)
        df["op_ttm"] = statement_ebit(lines, "hk", df["period"]) * df["currency"].map(fx["HKD"] / fx)
    return df


def build_hk(today: date) -> tuple[pd.DataFrame, dict]:
    prices = yahoo.load_prices("hk")
    last = str(trading_days(prices)[-1])
    info = {"quote_date": last, "price_date": last, "stages": {}, "dropped": {}}
    codes = eastmoney.hk_candidates()
    df = eastmoney.load_hk_list().drop_duplicates("code").set_index("code").loc[codes]
    info["stages"][f"ordinary shares (largest {len(codes)})"] = len(df)
    df = screen(df, prices, today, "hk", info)
    cons = join_consensus(df[[]], yahoo.CONSENSUS, ["analysts", "e1_year", "currency", "report_currency",
                                                    "eps_e0", "eps_e1", "eps_e2", "eps_e2_90", "fetched"])
    df = df.join(hk_fundamentals(cons["report_currency"].dropna()).drop(columns="currency"))
    df["price"] = prices[prices["date"] == last].set_index("code")["close"].reindex(df.index)
    df["mcap"] = df["price"] * df["shares"]  # all issued shares (H + A + unlisted) at the HK price
    df = top_by_value(df, info)
    df = df.join(price_metrics(prices, list(df.index)))
    df["gross_margin"], df["debt_ratio"] = df["gross_margin"] / 100, df["debt_ratio"] / 100
    df["revenue_ytd"], df["np_ytd"], df["ocf_ytd"] = df["revenue"], df["np"], df["ocf"]  # reporting currency
    df["report_currency"] = cons["report_currency"].reindex(df.index)  # the deep dive's data check compares np_ytd
    df["rev_growth"], df["np_growth"] = df["rev_yoy"] / 100, df["np_yoy"] / 100  # year to date, reporting currency
    est, fx = ["eps_e0", "eps_e1", "eps_e2", "eps_e2_90"], yahoo.load_fx()
    cons[est] = cons[est].mul(cons["currency"].map(fx["HKD"] / fx), axis=0)
    df = dividends(ratios(forward(df.join(cons[["analysts", "e1_year"] + est]).assign(eps_e3=np.nan, notice_date=None), today)), "hk", today)
    df = estimates(df, recent_trend(cons, today, info), 1.0)  # already in HKD
    df = yahoo_balance(df, "hk", "HKD")
    df["financial"] = df["industry_type"].fillna("").str.split("-").str[-1].isin(CONFIG["peers"]["financial_industries_hk"])
    df["sector"] = df["industry_type"].fillna("").str.split("-").str[0].replace("", "未分类")
    df["fin_sector"] = fin_sector(df, "hk")
    df["lot"] = hkex.load_lots().reindex(df.index)

    checks = {
        "no reporting currency (Yahoo)": cons["report_currency"].reindex(df.index).isna(),
        "missing fundamentals": df[NEEDED].isna().any(axis=1),
        "no report in the last 300 days": pd.to_datetime(df["period"]) < pd.Timestamp(today - timedelta(days=300)),
        "P/E disagrees with source": pe_apart(df),
        "P/B disagrees with source": (df["pb"] / df["pb_ttm_em"]).sub(1).abs() > 0.5,
    }
    return finish(df, info, checks | crosscheck.checks(df, "hk", info))
