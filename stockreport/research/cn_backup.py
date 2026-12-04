"""A-share statements when Eastmoney's fail (cn.statements): Sina's income statement, balance sheet, cash flow and key
indicators (CompanyFinanceService.getFinanceReport2022, a-stock-data §6.4: exact yuan values under field codes, every
report since listing, the consolidated period-end basis, cumulative as Eastmoney's) and, for depreciation and
amortization, which Sina doesn't carry, THS's cash-flow supplement (basic.10jqka.com.cn, a-stock-data 备用源速查: three
lines to four significant figures, its fixed-asset line with the right-of-use assets' depreciation in it, as on 600519,
600036, 601088 and 601899 in 2025). Sina over THS for the statements: THS gives amounts rounded to 万 / 亿 under Chinese
titles only. Rows come out under Eastmoney's field names, so cn.statement_rows builds the same columns. Serial, two
seconds apart, and a 401, 403 or 501 stops that host for the rest of the process. Not carried: banks' bad loans, provisions, capital and
margin and insurers' solvency (Eastmoney's main indicators only). The comparison: PLAN.md Status."""

import json
import logging
import re
from datetime import date

from stockreport.fetch import Http
from stockreport.research import num

log = logging.getLogger(__name__)
SINA = "https://quotes.sina.cn/cn/api/openapi.php/CompanyFinanceService.getFinanceReport2022"
THS = "https://basic.10jqka.com.cn/api/stock/finance/{code}_cash.json"
REFUSED = (401, 403, 501)
refused: set[str] = set()  # hosts that refused this process: not asked again
http = Http(min_interval=2.0)
MONTHS = {"03-31": 3, "06-30": 6, "09-30": 9, "12-31": 12}
KIND = {"03-31": "一季报", "06-30": "中报", "09-30": "三季报", "12-31": "年报"}
LATEST_DUE = 125  # days after a period's end by which its own report is out (the annual's deadline is 4 months)
# Eastmoney's field -> Sina's codes, the first present (the layouts name the same figure differently); matched value for
# value on 9 companies of the four templates, every period (PLAN.md Status). TRADFINASSET and HOLDINVEDUE stand for two
# Eastmoney fields each (before and after the 2018 accounting standard): mapped once, so no sum counts them twice.
INCOME = {"TOTAL_OPERATE_INCOME": ("BIZTOTINCO",), "OPERATE_INCOME": ("BIZINCO",), "OPERATE_COST": ("BIZCOST",),
          "SALE_EXPENSE": ("SALESEXPE",), "MANAGE_EXPENSE": ("MANAEXPE",), "BUSINESS_MANAGE_EXPENSE": ("BIZADMINEXPEN",),
          "RESEARCH_EXPENSE": ("DEVEEXPE",), "OPERATE_PROFIT": ("PERPROFIT", "OPERPROFIT"),
          "FE_INTEREST_EXPENSE": ("INTERESTEXPENSE",), "TOTAL_PROFIT": ("TOTPROFIT",),
          "INCOME_TAX": ("INCOTAXEXPE", "INCOTAX"), "PARENT_NETPROFIT": ("PARENETP", "NETPARECOMPPROF", "NETPARESHARPROF"),
          "BASIC_EPS": ("BASICEPS",), "INVEST_INCOME": ("INVEINCO", "NETINVINCO"),
          "FAIRVALUE_CHANGE_INCOME": ("VALUECHGLOSS", "VALUECHGNETINCO"), "FE_INTEREST_INCOME": ("INTEINCOOPCOST",),
          "INTEREST_INCOME": ("INTEINCO",)}
BALANCE = {"TOTAL_ASSETS": ("TOTASSET",), "TOTAL_CURRENT_ASSETS": ("TOTCURRASSET",), "TOTAL_CURRENT_LIAB": ("TOTALCURRLIAB",),
           "MONETARYFUNDS": ("CURFDS",), "TRADE_FINASSET": ("TRADFINASSET",), "LEND_FUND": ("PLAC",),
           "NOTE_ACCOUNTS_RECE": ("NOTESACCORECE",), "ACCOUNTS_RECE": ("ACCORECE",), "NOTE_RECE": ("NOTESRECE",),
           "INVENTORY": ("INVE",), "FIXED_ASSET": ("FIXEDASSECLEATOT", "FIXEDASSENET"), "GOODWILL": ("GOODWILL",),
           "INTANGIBLE_ASSET": ("INTAASSET",), "TOTAL_LIABILITIES": ("TOTLIAB",), "SHORT_LOAN": ("SHORTTERMBORR",),
           "NONCURRENT_LIAB_1YEAR": ("DUENONCLIAB",), "LONG_LOAN": ("LONGBORR",), "BOND_PAYABLE": ("BDSPAYA",),
           "LEASE_LIAB": ("LEASELIAB",),
           "TOTAL_PARENT_EQUITY": ("PARESHARRIGH", "PARECOMPSHARRIGHT", "PARECOMPTOTEQUI"),
           "OTHER_EQUITY_TOOL": ("OTHEQUIN",), "MINORITY_EQUITY": ("MINYSHARRIGH",), "UNASSIGN_RPOFIT": ("UNDIPROF",),
           "SURPLUS_RESERVE": ("RESE",), "SHARE_CAPITAL": ("PAIDINCAPI", "CAPISTOCK"), "CONTRACT_LIAB": ("CONTRACTLIAB",),
           "ADVANCE_RECEIVABLES": ("ADVAPAYM",), "CIP": ("CONSPROGTOT", "CONSPROG"), "LONG_EQUITY_INVEST": ("EQUIINVE",),
           "OTHER_EQUITY_INVEST": ("OTHEQUININVEST",), "OTHER_NONCURRENT_FINASSET": ("OTHERNONCFINASSE",),
           "CREDITOR_INVEST": ("HOLDINVEDUE",), "OTHER_CREDITOR_INVEST": ("OTHDEBTINVEST",),
           "AVAILABLE_SALE_FINASSET": ("AVAISELLASSE",)}
CASHFLOW = {"NETCASH_OPERATE": ("MANANETR",), "CONSTRUCT_LONG_ASSET": ("ACQUASSETCASH",)}
# lines Eastmoney's own layout doesn't carry under these names, left out as there: no 合同负债 or 预收款项 in the financial
# layouts (an insurer's Sina "contract liabilities" are its policy reserves), banks' and insurers' trading assets are not
# cash, brokers' receivables are no line
_NO_ADVANCES = ("CONTRACT_LIAB", "ADVANCE_RECEIVABLES")
NOT_IN_LAYOUT = {"B": ("TRADE_FINASSET",) + _NO_ADVANCES, "I": ("TRADE_FINASSET",) + _NO_ADVANCES,
                 "S": ("NOTE_ACCOUNTS_RECE", "ACCOUNTS_RECE", "NOTE_RECE") + _NO_ADVANCES}
# an expense and an income, never negative: Sina and Eastmoney each sign some periods the other way (Midea 2025 Q3's
# interest expense, Shenhua 2022 Q1's interest income)
UNSIGNED = ("FE_INTEREST_EXPENSE", "FE_INTEREST_INCOME")
# THS's supplement titles -> Eastmoney's depreciation and amortization fields
DA = {"固定资产折旧": "FA_IR_DEPR", "无形资产摊销": "IA_AMORTIZE", "长期待摊费用摊销": "LPE_AMORTIZE"}


def ask(url: str, **params) -> str:
    host = url.split("/")[2]
    if host in refused:
        raise RuntimeError(f"{host} refused earlier: not asked again")
    resp = http.get(url, params=params or None, ok=(200,) + REFUSED)
    if resp.status_code in REFUSED:
        refused.add(host)
        raise RuntimeError(f"HTTP {resp.status_code} from {url}: refused, stopped")
    return resp.text


def reports(code: str, source: str) -> dict[str, dict]:
    """One Sina table's consolidated reports by period end: each report's header and its items by field code."""
    prefix = "sh" if code.endswith(".SH") else "bj" if code.endswith(".BJ") else "sz"
    payload = json.loads(ask(SINA, paperCode=prefix + code[:6], source=source, type="0", page="1", num="200"))
    return parse(payload)


def parse(payload: dict) -> dict[str, dict]:
    found = (((payload.get("result") or {}).get("data") or {}).get("report_list")) or {}
    out = {}
    for key, report in found.items():
        if not str(report.get("rType", "")).startswith("合并"):  # the parent company's own accounts, if ever sent
            continue
        items = {}
        for item in report.get("data") or []:
            value = num(item.get("item_value"))
            if item.get("item_field") and value is not None:
                items.setdefault(item["item_field"], value)  # a code repeated: the first, the top-level line
        out[f"{key[:4]}-{key[4:6]}-{key[6:8]}"] = {"head": report, "items": items}
    return out


def layout(income: dict[str, dict]) -> tuple[str, str]:
    """The statements' template, as Eastmoney's ORG_TYPE and its report prefix, by the income statement's lines."""
    codes = {item.get("item_field") for item in (income[max(income)]["head"].get("data") or [])}
    if "NETTRADEAGENTINCO" in codes:
        return "证券", "S"
    if "INSUINCOME" in codes:
        return "保险", "I"
    if "BIZTOTCOST" not in codes and "INTEBIZINCO" in codes:
        return "银行", "B"
    return "通用", "G"


def day(text) -> str:
    text = str(text or "")
    return f"{text[:4]}-{text[4:6]}-{text[6:8]}" if len(text) == 8 else ""


def notice(period: str, published: str) -> str:
    """Sina stamps a period with the latest report that printed it (2025's third quarter with 2026's): its date counts
    as the period's own only within the time that report is due, else it is unknown."""
    if not published or (date.fromisoformat(published) - date.fromisoformat(period)).days > LATEST_DUE:
        return ""
    return published


def row(period: str, items: dict, fields: dict) -> dict:
    return {"REPORT_DATE": period} | {em: next((items[c] for c in codes if c in items), None) for em, codes in fields.items()}


def rows(income: dict, balance: dict, cash: dict, indicators: dict, da: dict[str, dict], p: str) -> tuple[list, list, list]:
    """The three statements as Eastmoney's rows: income (with the header's currency, notice and audit opinion, and the
    key indicators' 扣非净利润), balance and cash flow (with THS's depreciation and amortization)."""
    inc, lines = [], {k: v for k, v in BALANCE.items() if k not in NOT_IN_LAYOUT.get(p, ())}
    for period, r in income.items():
        head, line = r["head"], row(period, r["items"], INCOME)
        line |= {k: abs(line[k]) for k in UNSIGNED if line[k] is not None}
        inc.append(line | {
            "REPORT_TYPE": KIND.get(period[5:], ""), "CURRENCY": head.get("rCurrency") or "CNY",
            "NOTICE_DATE": notice(period, day(head.get("publish_date"))), "OPINION_TYPE": head.get("audit_opinion") or None,
            "DEDUCT_PARENT_NETPROFIT": (indicators.get(period) or {"items": {}})["items"].get("NPCUT")})
    bal = [row(d, r["items"], lines) | {"UPDATE_DATE": day(r["head"].get("publish_date"))} for d, r in balance.items()]
    cf = [row(d, r["items"], CASHFLOW) | da.get(d, {}) for d, r in cash.items()]
    return inc, bal, cf


def amount(text) -> float | None:
    """THS's "19.49亿" / "2063.77万" / "5.00" in yuan; None for its False and blanks."""
    found = re.fullmatch(r"(-?[\d.]+)(万亿|亿|万)?", str(text).strip())
    scale = {"万亿": 1e12, "亿": 1e8, "万": 1e4, None: 1.0}
    return float(found[1]) * scale[found[2]] if found else None


def parse_da(payload: dict) -> dict[str, dict]:
    """Depreciation and amortization by period from THS's cash-flow table (its `flashData`: titles down, periods across)."""
    table = json.loads(payload["flashData"])
    titles = [t[0] if isinstance(t, list) else t for t in table["title"]]
    periods = table["report"][0]
    out: dict[str, dict] = {}
    for title, values in zip(titles[1:], table["report"][1:]):
        field = next((em for words, em in DA.items() if title.startswith(words)), None)
        for period, value in zip(periods, values) if field else ():
            if (x := amount(value)) is not None:
                out.setdefault(str(period), {})[field] = x
    return out


def statements(code: str) -> tuple[list, list, list, str, str]:
    """(income, balance, cash flow, ORG_TYPE, layout) for `code` ("600519.SH"). THS failing leaves depreciation and
    amortization blank (the accounting check that reads them is then not scored); Sina failing fails the whole."""
    income, balance, cash, indicators = (reports(code, s) for s in ("lrb", "fzb", "llb", "gjzb"))
    if not income or any(max(income) not in other for other in (balance, cash)):  # a partial answer is none: a latest
        raise RuntimeError(f"no Sina statements for {code}, or its latest period is not in all three")  # balance sheet
        # missing would value the company as without debt
    try:
        da = parse_da(json.loads(ask(THS.format(code=code[:6]))))
    except Exception as e:
        log.warning("%s THS depreciation and amortization: %s", code, e)
        da = {}
    kind, p = layout(income)
    return *rows(income, balance, cash, indicators, da, p), kind, p
