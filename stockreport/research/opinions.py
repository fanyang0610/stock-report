"""What each broker last forecast for a company, with the day it said so: 10jqka's page (China; Eastmoney's reports where it names no
broker) and Eastmoney's table of reports (Hong Kong). No free source names the brokers behind Yahoo's US averages, which hardly lag (docs/PLAN.md, "The
method"). One row a report: the last filed year as the report names it (`base`), that year's profit and sales on its own count
(Hong Kong only) and the next three years', in its own currency. valuation/dated.py reads them."""

import html
import re
from datetime import date, timedelta

import pandas as pd

from stockreport.fetch import Http
from stockreport.fetch.eastmoney import datacenter
from stockreport.research import num
from stockreport.valuation.dated import LATEST

PAGE = "https://basic.10jqka.com.cn/{code}/worth.html"
KINDS = {"profit": "PNP_YEAR", "sales": "OI_YEAR"}
COLUMNS = ["firm", "day", "base", *(f"{k}{i}" for k in KINDS for i in range(4))]
UNITS = {None: 1.0, "万": 1e4, "亿": 1e8, "万亿": 1e12}
http = Http(min_interval=1.5)


def fetch(market: str, code: str, today: date, second: list[dict] | None = None) -> pd.DataFrame:
    """`second`: a Chinese company's dated forecasts at Eastmoney (cn.broker_rows), None where it didn't answer. 10jqka counts one to four brokers for one
    company in thirty without naming them (华虹公司, December 2026)."""
    if market == "cn":
        found = china(code, http.get(PAGE.format(code=code)).content.decode("gbk", "replace"))
        if found.empty and second is None:  # not a company without brokers: nobody has said so
            raise RuntimeError(f"{code}: 10jqka names no broker and Eastmoney didn't answer")
        return found if len(found) else eastmoney(second)
    since = (today - timedelta(days=LATEST)).isoformat()
    fields = ["PUBLISH_DATE", "INFO_CODE", "ORG_CODE", "BASE_YEAR", *(f"{f}{i or ''}" for f in KINDS.values() for i in range(4))]
    return hongkong(datacenter("RPT_HK_ORGPREDICT", f"(SECURITY_CODE=\"{code}\")(PUBLISH_DATE>='{since}')", ",".join(fields), sort="PUBLISH_DATE,INFO_CODE", sort_type="1,1"))


def yuan(text: str) -> float | None:
    m = re.fullmatch(r"(-?[\d.]+)(万亿|亿|万)?", text)
    return float(m[1]) * UNITS[m[2]] if m else None


def cells(part: str) -> list[list[str]]:
    clean = lambda x: html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", x))).strip()
    return [[clean(x) for x in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.S)] for row in re.findall(r"<tr.*?</tr>", part, re.S)]


def china(code: str, page: str) -> pd.DataFrame:
    """The page's table of reports (broker, analyst, three years' earnings per share and profit, day) and its three lists of sales
    by broker, one a year, which carry no day: that of the broker's profit. A page that isn't this company's (a refusal
    with an answer of its own, a new layout) is an error, not a company without brokers."""
    if f"({code})" not in page or not re.search("机构名称|家机构|暂无机构", page):
        raise RuntimeError(f"{code}: 10jqka's answer isn't its forecast page")
    table = next((t for x in re.findall(r"<table.*?</table>", page, re.S) if (t := [r for r in cells(x) if r]) and t[0][0] == "机构名称"), [])
    if not table:
        return pd.DataFrame(columns=COLUMNS)
    base, reports = int(table[1][0][:4]) - 1, [r for r in table[2:] if len(r) == 9]
    if not reports:
        raise RuntimeError(f"{code}: 10jqka's table of forecasts can't be read")
    rows = [{"firm": r[0], "day": r[8], "base": base} | {f"profit{i}": yuan(r[4 + i]) for i in (1, 2, 3)} for r in reports]
    lists, sales = page[page.find("营业收入(元)"):page.find("营业收入增长率")].split("预测机构一览")[1:], {}
    for i, part in enumerate(lists if len(lists) == 3 else [], 1):
        for r in (r for r in cells(part) if len(r) == 4 and yuan(r[2]) is not None):
            sales.setdefault((r[0], r[1]), {})[f"sales{i}"] = yuan(r[2])
    if not sales:  # every page that names brokers has their sales (741 of 741, December 2026)
        raise RuntimeError(f"{code}: 10jqka's sales forecasts can't be read")
    days, firms = {(r[0], r[1]): r[8] for r in reports}, {r[0]: r[8] for r in reports[::-1]}
    told = {firm for firm, _ in sales.keys() & days.keys()}  # beside figures of a report whose day is known, others are older
    rows += [{"firm": who[0], "day": days.get(who, firms.get(who[0])), "base": base} | x for who, x in sales.items()
             if who in days or who[0] in firms.keys() - told]
    return pd.DataFrame(rows).reindex(columns=COLUMNS)


def eastmoney(rows: list[dict]) -> pd.DataFrame:
    """The same of a Chinese company's reports at Eastmoney, which give no sales."""
    out = []
    for x in rows:
        years = sorted(int(y) for y, p in x["profit"].items() if p is not None)[:3]
        if years and x["date"]:
            out.append({"firm": x["broker"], "day": x["date"], "base": years[0] - 1} | {f"profit{y - years[0] + 1}": x["profit"][str(y)] for y in years})
    return pd.DataFrame(out).reindex(columns=COLUMNS)


def hongkong(rows: list[dict]) -> pd.DataFrame:
    """Each broker's latest report at Eastmoney (`rows`: the oldest first)."""
    out = {r["ORG_CODE"]: {"firm": r["ORG_CODE"], "day": r["PUBLISH_DATE"][:10], "base": r["BASE_YEAR"]}
           | {f"{k}{i}": num(r.get(f"{f}{i or ''}")) for k, f in KINDS.items() for i in range(4)} for r in rows}
    return pd.DataFrame(out.values(), columns=COLUMNS)
