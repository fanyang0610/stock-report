"""R&D over revenue per listed company for its latest fiscal year, one bulk table per market refreshed weekly (stage 37:
a young company's long-run margin is read from the profitable companies closest in business, research/peers.py):
Eastmoney's income statements for CN (研发费用) and HK (研发费用 / 研究及开发费用, both amounts in CNY), SEC's frames for
the US (the largest of three R&D concepts over the history table's revenue, data/history/us_frames.csv.gz: Lilly, Pfizer
and Adobe report theirs under one that leaves out acquired in-process R&D, and Johnson & Johnson's plain one is a
fraction of it). CN's 研发费用 is a line of its own since 2018, so none reported is 0; a HK or US company without the
line or the tag may still spend on it (Tencent's is in its administrative costs): unknown, not in the table."""

from datetime import date, timedelta

import pandas as pd

from stockreport.config import DATA
from stockreport.fetch import needs_refresh, sec, write
from stockreport.fetch.eastmoney import datacenter

FRAME = "https://data.sec.gov/api/xbrl/frames/us-gaap/{}/USD/CY{}.json"
US_RD = ("ResearchAndDevelopmentExpense", "ResearchAndDevelopmentExpenseExcludingAcquiredInProcessCost",
         "ResearchAndDevelopmentExpenseSoftwareExcludingAcquiredInProcessCost")
US_BOUGHT = ("AmortizationOfIntangibleAssets", "PaymentsToAcquireIntangibleAssets")  # stage 53: research/sheet.bought_share
HK_RD, HK_REVENUE = ("研发费用", "研究及开发费用"), ("营业额", "营运收入", "经营收入总额")


def path(market: str):
    return DATA / "fundamentals" / f"{market}_rd.csv.gz"


def last_year(today: date) -> int:
    """The latest year whose annual reports are in (due by the end of April)."""
    return today.year - (1 if today.month >= 5 else 2)


def shares(df: pd.DataFrame, none_is_zero: bool = False) -> pd.DataFrame:
    """code, period and R&D over revenue (0 to 1); no row without revenue, or without R&D unless none is 0 (CN)."""
    df = df[pd.to_numeric(df["revenue"], errors="coerce") > 0]
    spent = pd.to_numeric(df["rd"], errors="coerce")
    share = ((spent.fillna(0.0) if none_is_zero else spent) / df["revenue"]).clip(0, 1)
    return df.assign(rd_share=share).dropna(subset=["rd_share"])[["code", "period", "rd_share"]].drop_duplicates("code", keep="last")


def hk_rows(rows: list[dict]) -> pd.DataFrame:
    """The long rows (one per item) as a company's latest fiscal year: the first revenue and R&D item it has."""
    d = pd.DataFrame(rows)
    first = lambda names: (d[d["STD_ITEM_NAME"].isin(names)].assign(o=lambda x: x["STD_ITEM_NAME"].map(names.index))
                           .sort_values("o").groupby(["SECUCODE", "REPORT_DATE"])["AMOUNT"].first())
    t = pd.DataFrame({"revenue": first(HK_REVENUE), "rd": first(HK_RD)}).reset_index().sort_values("REPORT_DATE")
    return t.assign(code=t["SECUCODE"].str[:5], period=t["REPORT_DATE"].str[:10])


def update(market: str, today: date) -> None:
    if not needs_refresh(path(market), today) and (market != "us" or path("us_bought").exists()):
        return
    year = last_year(today)
    if market == "cn":
        rows = datacenter("RPT_F10_FINANCE_GINCOME", f"(REPORT_DATE='{year}-12-31')(SECURITY_TYPE_CODE=\"058001001\")",
                          "SECURITY_CODE,REPORT_DATE,TOTAL_OPERATE_INCOME,RESEARCH_EXPENSE", sort="SECUCODE")
        d = pd.DataFrame(rows).rename(columns={"SECURITY_CODE": "code", "TOTAL_OPERATE_INCOME": "revenue", "RESEARCH_EXPENSE": "rd"})
        d["period"] = d["REPORT_DATE"].str[:10]
    elif market == "hk":
        items = ",".join(f'"{x}"' for x in HK_RD + HK_REVENUE)
        since = (today - timedelta(days=500)).isoformat()  # fiscal years end through the year
        d = hk_rows(datacenter("RPT_HKF10_FN_INCOME_PC", f"(REPORT_DATE>='{since}')(DATE_TYPE_CODE=\"001\")(STD_ITEM_NAME in ({items}))",
                               "SECUCODE,REPORT_DATE,STD_ITEM_NAME,AMOUNT", sort="SECUCODE,REPORT_DATE,STD_ITEM_NAME",
                               sort_type="1,1,1"))
    else:
        http = sec.make_http()
        rd = pd.concat([pd.DataFrame(http.get(FRAME.format(tag, year)).json()["data"]) for tag in US_RD])
        rd = rd.sort_values("val").drop_duplicates("cik", keep="last").set_index("cik")
        f = pd.read_csv(DATA / "history" / "us_frames.csv.gz", usecols=["year", "cik", "revenue"]).dropna()
        f = f[f["year"] == year].astype({"cik": int}).drop_duplicates("cik").set_index("cik")["revenue"]
        ciks = sec.load_ciks().dropna().astype(int)
        d = pd.DataFrame({"code": ciks.index, "revenue": ciks.map(f).values, "rd": ciks.map(rd["val"]).values,
                          "period": ciks.map(rd["end"]).fillna(f"{year}-12-31").values})
        amortized, paid = (pd.DataFrame(http.get(FRAME.format(tag, year)).json()["data"]).drop_duplicates("cik", keep="last")
                           .set_index("cik")["val"] for tag in US_BOUGHT)
        net = (amortized - paid.reindex(amortized.index).fillna(0)).clip(lower=0)
        write(shares(d.assign(rd=ciks.map(net).values)).rename(columns={"rd_share": "share"}), path("us_bought"))
    write(shares(d, none_is_zero=market == "cn"), path(market))


def bought() -> pd.Series:
    """US code -> the amortization of bought intangibles over revenue, which a company's operating margin is read before
    (stage 53): of those that tag it."""
    return pd.read_csv(path("us_bought"), dtype={"code": str}).set_index("code")["share"] if path("us_bought").exists() else pd.Series(dtype=float)


def load() -> pd.Series:
    """(market, code) -> R&D over revenue, the markets whose table is there."""
    parts = [pd.read_csv(path(m), dtype={"code": str}).assign(market=m) for m in ("cn", "us", "hk") if path(m).exists()]
    return pd.concat(parts).set_index(["market", "code"])["rd_share"] if parts else pd.Series(dtype=float)
