"""One HK-listed company's statements from Eastmoney's HK F10 tables (RPT_HKF10_FN_INCOME_PC / BALANCE_PC /
CASHFLOW_PC: one row per item, annual, interim and quarterly reports), mapped to the shared layout by item name; the share count
from the main indicators. Eastmoney gives every amount in CNY at the period end's rate (SHKP's FY2026 profit: CNY
18.61bn = HKD 21.43bn x 0.8686, HSBC's FY2025: CNY 148.32bn = USD 21.10bn x 7.0288), so each period goes back to the
reporting currency at that rate (yahoo.cny_per), as history.hk_years does. Companies Eastmoney has no statements for
(REITs such as Link) take Yahoo's annual series as their only source, which the fact sheet says."""

import pandas as pd

from stockreport.fetch import yahoo
from stockreport.fetch.eastmoney import datacenter
from stockreport.research import KEYS, STATEMENT, num

# key -> item names, the first present wins; a list of lists is summed (each inner list: the first present)
ITEMS = {
    "revenue": ["营运收入", "营业额", "经营收入总额"], "cogs": ["销售成本", "营业成本"], "gp": ["毛利"],
    "sga": [["销售及分销费用"], ["行政开支", "行政及一般费用"]], "rd": ["研究及开发费用", "研发费用"],
    "op_income": ["经营溢利"], "interest": ["融资成本"], "pretax": ["除税前溢利"], "tax": ["税项"],
    "ni": ["股东应占溢利"], "da": ["加:折旧及摊销"], "ocf": ["经营业务现金净额"],
    "capex": [["购建固定资产"], ["购建无形资产及其他资产"]], "div_paid": ["已付股息(融资)"], "buyback": ["回购股份"],
    "assets": ["总资产"], "cur_assets": ["流动资产合计"], "cur_liab": ["流动负债合计"],
    "cash": [["现金及等价物", "现金及现金等价物"], ["短期存款"]], "receivables": ["应收帐款"], "inventory": ["存货"],
    "ppe": ["物业厂房及设备"], "goodwill": ["商誉"], "intangibles": ["无形资产"], "liabilities": ["总负债"],
    # bonds sit under 应付债券, 长期应付款 or 可转换票据及债券 (深圳国际's 13bn, 国航's 47bn)
    "debt": [["短期贷款"], ["长期贷款"], ["应付票据(非流动)"], ["应付债券"], ["长期应付款"], ["可转换票据及债券"],
             ["融资租赁负债(流动)"], ["融资租赁负债(非流动)"]],
    "lt_debt": [["长期贷款"], ["应付票据(非流动)"], ["应付债券"], ["长期应付款"], ["可转换票据及债券"]], "equity": ["股东权益", "归属于母公司股东权益"],
    "pref": [["优先股"], ["永久资本证券", "永续资本证券", "其他权益工具"]],
    "minority": ["少数股东权益", "非控股股东权益"], "retained": ["保留溢利(累计亏损)"],
    "contract_liab": [["合约负债"], ["递延收入(流动)"]], "cip": ["在建工程"],
    # the income of stakes and cash, outside operating profit (accounts.ebit), and the stakes at book; a fair-value change
    # has no line of its own (Tencent's sits in 其他收益 with its investments' gains, BYD Electronic's 其他收益 is
    # mostly operating), so financial assets at fair value stay out of the bridge as their gains stay in profit
    "interest_income": ["利息收入"], "invest_income": [["应占联营公司溢利"], ["应占合营公司溢利"]],
    "nonop": [["联营公司权益"], ["合营公司权益"]]}
DATE_TYPES = {"001": 12, "002": 6, "003": 3, "004": 9}  # annual, interim, and quarterly reporters' Q1 and Q3 (year to date)


def pick(items: dict, names: list):
    if names and isinstance(names[0], list):
        vals = [pick(items, inner) for inner in names]
        return sum(v for v in vals if v is not None) if any(v is not None for v in vals) else None
    return next((items[n] for n in names if items.get(n) is not None), None)


def unlisted_plant(investing: dict[str, float]) -> float:
    """The purchases of plant Eastmoney leaves out of its investing lines (code -> amount): Tencent's annual reports have had
    no 购建固定资产 since 2023 (its 2025 capex read 25bn for 113bn), while the section's total still counts them. Where
    that line is there the lines add up to the total (3,275 of 3,277 annual reports), so without it the gap is that line.
    0 where only the total is given (US filers' condensed half years): the gap is then everything."""
    total, listed = investing.get("005999"), [v for c, v in investing.items() if c != "005999"]
    if total is None or not listed or "005005" in investing:
        return 0.0
    gap = total - sum(listed)
    return gap if gap < -0.005 * sum(map(abs, listed)) else 0.0  # less is rounding


def statement_rows(rows: list[dict], shares: dict[str, tuple]) -> pd.DataFrame:
    """Long rows (REPORT_DATE, DATE_TYPE_CODE, STD_ITEM_CODE, STD_ITEM_NAME, AMOUNT) of the three statements -> one row per
    period in the shared layout (research.KEYS). Capex, dividends and buybacks are positive outflows."""
    by, investing = {}, {}
    for r in rows:
        key, amount, item = (r["REPORT_DATE"][:10], r["DATE_TYPE_CODE"]), num(r.get("AMOUNT")), r["STD_ITEM_CODE"]
        by.setdefault(key, {})[r["STD_ITEM_NAME"]] = amount
        if item.startswith("005") and amount is not None:
            investing.setdefault(key, {})[item] = amount
    out = []
    for (period, kind), items in sorted(by.items()):
        row = {"period": period, "months": DATE_TYPES.get(kind, 0)} | {k: pick(items, names) for k, names in ITEMS.items()}
        if plant := unlisted_plant(investing.get((period, kind), {})):
            row["capex"] = (row["capex"] or 0.0) + plant
        for k in ("capex", "div_paid", "buyback"):
            row[k] = abs(row[k]) if row[k] is not None else None
        if row["gp"] is None and None not in (row["revenue"], row["cogs"]):
            row["gp"] = row["revenue"] - row["cogs"]
        if row["cogs"] is None and None not in (row["revenue"], row["gp"]):
            row["cogs"] = row["revenue"] - row["gp"]
        row["shares"], row["issued"] = shares.get(period, (None, None))
        out.append(row)
    return pd.DataFrame(out).reindex(columns=STATEMENT + ["issued"])


def to_currency(df: pd.DataFrame, currency: str) -> pd.DataFrame:
    """Eastmoney's CNY amounts back in the reporting currency at each period end's rate; periods before the rate
    history (data/fx_cny.csv.gz, ~12 years) are left out."""
    rate = yahoo.cny_per(pd.Series(currency, index=df.index), df["period"])
    if rate.isna().all():
        raise RuntimeError(f"no CNY rate for {currency}")
    df, rate = df[rate.notna()], rate[rate.notna()]
    money = [k for k in KEYS if k not in ("shares", "eps")]
    return df.assign(**{k: pd.to_numeric(df[k], errors="coerce") / rate for k in money}, currency=currency)


def statements(code: str, currency: str) -> pd.DataFrame:
    sec = f'(SECUCODE="{code}.HK")(DATE_TYPE_CODE in ("001","002","003","004"))(REPORT_DATE>=\'2013-01-01\')'
    rows = []
    for part in ("INCOME", "BALANCE", "CASHFLOW"):
        rows += datacenter(f"RPT_HKF10_FN_{part}_PC", sec, "REPORT_DATE,DATE_TYPE_CODE,STD_ITEM_CODE,STD_ITEM_NAME,AMOUNT",
                           sort="REPORT_DATE,STD_ITEM_CODE", sort_type="-1,1", page_size=500, max_pages=20)  # by date
    # alone a page's edge fell inside a date, in another order each call: 1-2% of the lines twice, as many missing
    if not rows:
        return pd.DataFrame(columns=STATEMENT)
    main = datacenter("RPT_HKF10_FN_MAININDICATOR", f'(SECUCODE="{code}.HK")', "REPORT_DATE,ISSUED_COMMON_SHARES,"
                      "HOLDER_PROFIT,BASIC_EPS", sort="REPORT_DATE", sort_type="-1", page_size=200, max_pages=2)
    return to_currency(statement_rows(rows, {m["REPORT_DATE"][:10]: shares_of(m) for m in main}), currency)


def shares_of(m: dict) -> tuple:
    """A period's shares as profit over basic EPS (the weighted average; both CNY in this table) and the issued count:
    ISSUED_COMMON_SHARES repeats today's count on every period (Tencent: 9.09bn back to 2013, 9.53bn by EPS in 2021),
    so buybacks and placements show only through EPS. A loss or a tiny EPS leaves the issued count."""
    profit, eps, issued = num(m.get("HOLDER_PROFIT")), num(m.get("BASIC_EPS")), num(m.get("ISSUED_COMMON_SHARES"))
    by_eps = profit / eps if profit and eps and profit > 0 and eps > 0.01 else None
    return by_eps or issued, issued
