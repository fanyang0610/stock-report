"""One US-listed company's data: SEC companyfacts (fetched and parsed in memory, never stored: Storage rule) for every
fiscal year since 2015 in fetch/sec.py's layout plus the concepts the accounting checks need (current assets and
liabilities, receivables, inventory, PP&E, SG&A, depreciation, interest, debt, retained earnings, buybacks, stock-based
pay), the trailing twelve months against a year earlier, and Nasdaq's analyst pages (yearly EPS consensus, the price
target and rating counts), short interest and insider trades."""

import logging
import math
import re
import xml.etree.ElementTree as ET
from datetime import date, datetime

import pandas as pd

from stockreport.config import CONFIG
from stockreport.fetch import SHORT, Http, sec, yahoo
from stockreport.fetch import nasdaq as daily
from stockreport.research import STATEMENT, num

log = logging.getLogger(__name__)
IMPAIRMENTS = ["AssetImpairmentCharges", "GoodwillAndIntangibleAssetImpairment", "GoodwillImpairmentLoss",
               "ImpairmentOfIntangibleAssetsExcludingGoodwill", "ImpairmentOfLongLivedAssetsHeldForUse",
               "TangibleAssetImpairmentCharges", "OtherAssetImpairmentCharges",
               "ImpairmentOfIntangibleAssetsIndefinitelivedExcludingGoodwill", "ImpairmentOfIntangibleAssetsFinitelived",
               "ImpairmentOfOilAndGasProperties"]  # the last three: (Charter's 6.3bn of franchises, Diamondback's 5.1bn)
# write-downs, some of them parts of others (Smucker's 961.7m: goodwill 507.5m and indefinite-lived brands 454.2m, the
# latter under a tag of its own): a period's is the largest tagged (written). Williams tagged no goodwill written down in
# 2016 beside 873m of pipelines, and that year's 9% margin made it a cyclical; Viatris 25m of "asset impairments" beside
# 3bn of goodwill. A line that mixes them with restructuring stays out: that recurs
IMPAIRMENTS_IFRS = ["ImpairmentLossReversalOfImpairmentLossRecognisedInProfitOrLoss",
                    "AdjustmentsForImpairmentLossReversalOfImpairmentLossRecognisedInProfitOrLoss", "ImpairmentLossRecognisedInProfitOrLoss",
                    "ImpairmentLossRecognisedInProfitOrLossPropertyPlantAndEquipment"]  # net of reversals first (a 20-F
# or 40-F filer's: Franco-Nevada's 1,173m mine in Panama, 2023)
CLAIMS = ["LiabilityForFuturePolicyBenefits", "PolicyholderContractDeposits", "PolicyholderFunds", "LiabilityForClaimsAndClaimsAdjustmentExpense",
          "LiabilityForUnpaidClaimsAndClaimsAdjustmentExpenseNet", "LiabilityForFuturePolicyBenefitsAndUnpaidClaimsAndClaimsAdjustmentExpense"]
# what an insurer inside the group owes its insured, some lines parts of others: the largest tagged
EXTRA = {  # key -> (us-gaap concepts, ifrs-full concepts); a (total, part) pair stands for total - part
    "cogs": (sec.DURATION["cost"], ["CostOfSales"]),
    "claims_cost": (sec.DURATION["claims"], []),
    "sga": (["SellingGeneralAndAdministrativeExpense"], ["SellingGeneralAndAdministrativeExpense"]),
    "rd": (["ResearchAndDevelopmentExpense"], ["ResearchAndDevelopmentExpense"]),
    "interest": (["InterestExpense", "InterestExpenseNonoperating", "InterestExpenseDebt", "InterestExpenseOperating"],
                 ["FinanceCosts", "InterestExpense"]),
    "pretax": (["IncomeLossFromContinuingOperationsBeforeIncomeTaxesExtraordinaryItemsNoncontrollingInterest",
                "IncomeLossFromContinuingOperationsBeforeIncomeTaxesMinorityInterestAndIncomeLossFromEquityMethodInvestments"],
               ["ProfitLossBeforeTax"]),
    "tax": (["IncomeTaxExpenseBenefit"], ["IncomeTaxExpenseContinuingOperations"]),
    "minority_profit": (["NetIncomeLossAttributableToNoncontrollingInterest", "MinorityInterestInNetIncomeLossOfConsolidatedEntities"],
                        ["ProfitLossAttributableToNoncontrollingInterests"]),
    "da": (["DepreciationDepletionAndAmortization", "DepreciationAmortizationAndAccretionNet", "DepreciationAndAmortization",
            "Depreciation"], ["DepreciationAndAmortisationExpense", "AdjustmentsForDepreciationAndAmortisationExpense"]),
    # (accounts.bought_share) US GAAP's line is bought intangibles (what a company develops itself is expensed); under
    # IFRS it carries its own software and development too
    "amortized": (["AmortizationOfIntangibleAssets"], ["AmortisationIntangibleAssetsOtherThanGoodwill",
                                                       "AdjustmentsForAmortisationExpense", "AmortisationExpense"]),
    "intangibles_paid": (["PaymentsToAcquireIntangibleAssets"], ["PurchaseOfIntangibleAssetsClassifiedAsInvestingActivities"]),
    "restructuring": (["RestructuringCharges", "RestructuringCosts"], []),
    "buyback": (["PaymentsForRepurchaseOfCommonStock"], ["PaymentsToAcquireOrRedeemEntitysShares"]),
    "sbc": (["ShareBasedCompensation", "AllocatedShareBasedCompensationExpense"], ["AdjustmentsForSharebasedPayments"]),
}
EXTRA_INSTANT = {
    "cur_assets": (["AssetsCurrent"], ["CurrentAssets"]),
    "cur_liab": (["LiabilitiesCurrent"], ["CurrentLiabilities"]),
    "cash": (["CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents"],
             ["CashAndCashEquivalents"]),
    "st_invest": (["ShortTermInvestments", "MarketableSecuritiesCurrent", "AvailableForSaleSecuritiesDebtSecuritiesCurrent"],
                  ["CurrentInvestments"]),
    "receivables": (["AccountsReceivableNetCurrent", "ReceivablesNetCurrent"], ["TradeAndOtherCurrentReceivables"]),
    "inventory": (["InventoryNet"], ["Inventories"]),
    "ppe": (["PropertyPlantAndEquipmentNet",
             "PropertyPlantAndEquipmentAndFinanceLeaseRightOfUseAssetAfterAccumulatedDepreciationAndAmortization"],
            ["PropertyPlantAndEquipment"]),
    "goodwill": (["Goodwill"], ["Goodwill"]),
    "intangibles": (["IntangibleAssetsNetExcludingGoodwill", "FiniteLivedIntangibleAssetsNet"], ["IntangibleAssetsOtherThanGoodwill"]),
    "finite": (["FiniteLivedIntangibleAssetsNet"], ["IntangibleAssetsOtherThanGoodwill"]),
    "scheduled": (["FiniteLivedIntangibleAssetsAmortizationExpenseNextTwelveMonths"], []),  # the year ahead's amortization
    # debt: a total (long-term with its current part; a REIT's notes payable) plus short-term borrowings, else the parts
    "debt_total": (["DebtAndCapitalLeaseObligations", "LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities",
                    "DebtLongtermAndShorttermCombinedAmount", "LongTermDebt", "NotesPayable"], ["Borrowings"]),
    "st_borrow": (["ShortTermBorrowings", "CommercialPaper"], ["ShorttermBorrowings"]),
    "lt_debt": (["LongTermDebtNoncurrent", "LongTermDebtAndCapitalLeaseObligations"],
                ["NoncurrentPortionOfNoncurrentBorrowings", "LongtermBorrowings"]),
    "st_debt": (["LongTermDebtCurrent", "DebtCurrent"], ["CurrentBorrowingsAndCurrentPortionOfNoncurrentBorrowings"]),
    "retained": (["RetainedEarningsAccumulatedDeficit"], ["RetainedEarnings"]),
    "pref2": (["PreferredStockValueOutstanding", "PreferredStockIncludingAdditionalPaidInCapitalNetOfDiscount",
               "PreferredStockIncludingAdditionalPaidInCapital", "PreferredStockCarryingAmount"], ["PreferenceShares"]),
    "minority": (["MinorityInterest"], ["NoncontrollingInterests"]),
    "deposits": (["Deposits"], ["DepositsFromCustomers"]),
    "contract_liab": (["ContractWithCustomerLiabilityCurrent", "ContractWithCustomerLiability", "DeferredRevenueCurrent"],
                      ["CurrentContractLiabilities", "ContractLiabilities"]),
    # non-operating stakes and long-term investments at book (their income is outside operating income): the total where tagged, else its parts (Amazon's private stakes, Apple's long-term securities)
    "lt_invest": (["LongTermInvestments"], []),
    "inv_equity": (["EquityMethodInvestments"], ["InvestmentsAccountedForUsingEquityMethod",
                                                 "InvestmentsInAssociatesAccountedForUsingEquityMethod"]),
    "inv_securities": (["MarketableSecuritiesNoncurrent", "AvailableForSaleSecuritiesDebtSecuritiesNoncurrent"],
                       ["OtherNoncurrentFinancialAssets"]),
    "inv_private": (["EquitySecuritiesWithoutReadilyDeterminableFairValueAmount"], []),
    "inv_other": (["OtherLongTermInvestments", "EquitySecuritiesFvNiNoncurrent"], []),
}
INVEST_PARTS = ("inv_equity", "inv_securities", "inv_private", "inv_other")
def written(found: list[float | None], net: bool = False) -> float | None:
    """A period's write-down out of the lines that may carry it: the largest (US GAAP has no reversals, so a negative is
    a year less a nine-month figure under another tag, not a write-down); `net` (IFRS): the first that isn't 0, the lines
    net of reversals coming first, a reversal negative. None when none is tagged."""
    found = [x for x in found if x is not None and (net or x >= 0)]
    return (next((x for x in found if x), 0.0) if net else max(found)) if found else None


def parse_statements(code: str, payload: dict) -> pd.DataFrame:
    """Fiscal years in the shared layout (research.KEYS), in the taxonomy and currency fetch/sec.py picks."""
    base = sec.parse_annual(code, payload)
    if not base:
        return pd.DataFrame(columns=STATEMENT)
    taxonomy, unit = base[0]["taxonomy"], base[0]["currency"]
    tax, col = payload["facts"][taxonomy], 0 if taxonomy == "us-gaap" else 1
    series = {k: sec.annual(tax, names[col], unit) for k, names in EXTRA.items()}
    series |= {k: sec.annual(tax, names[col], unit, instant=True) for k, names in EXTRA_INSTANT.items()}
    lines = [sec.annual(tax, [n], unit) for n in (IMPAIRMENTS, IMPAIRMENTS_IFRS)[col]]
    series["impairments"] = {e: written([x.get(e) for x in lines], net=col == 1) for e in {e for x in lines for e in x}}
    owed = [sec.annual(tax, [n], unit, instant=True) for n in CLAIMS] if col == 0 else []
    series["claims"] = {e: max(x[e] for x in owed if x.get(e) is not None) for e in {e for x in owed for e in x if x[e] is not None}}
    series["avg_shares"] = sec.annual(tax, [sec.BASIC_SHARES] if col == 0 else ["WeightedAverageShares"], "shares")
    series["eps"] = sec.annual(tax, ["EarningsPerShareDiluted", "EarningsPerShareBasic"] if col == 0 else
                               ["DilutedEarningsLossPerShare", "BasicEarningsLossPerShare"], f"{unit}/shares")
    if col == 1 and not series["intangibles_paid"]:  # how much of an IFRS line is its own software isn't known
        series["amortized"] = {}
    rows = []
    for b in base:
        end = b["fy_end"]
        get = lambda k: series[k].get(end, next((v for e, v in series[k].items() if abs(sec.days(e, end)) <= 7), None))
        row = {k: get(k) for k in series} | {
            "period": end, "months": 12, "currency": unit, "notice": b.get("filed"), "revenue": b.get("revenue"),
            "gp": b.get("gp"), "op_income": b.get("op_income"), "ni": b.get("ni_common") or b.get("ni"),
            "ni_core": b.get("ni_cont"), "ocf": b.get("ocf"), "capex": b.get("capex"), "div_paid": b.get("div"),
            "assets": b.get("assets"), "liabilities": b.get("liabilities"), "equity": b.get("equity"), "pref": b.get("pref") if b.get("pref") is not None else get("pref2"),
            "shares": b.get("shares") if b.get("shares") is not None else get("avg_shares")}
        if row["cogs"] is not None:
            row["cogs"] += row["claims_cost"] or 0
        if row["gp"] is None and None not in (row["revenue"], row["cogs"]):
            row["gp"] = row["revenue"] - row["cogs"]
        if row["cash"] is not None and row["st_invest"] is not None:
            row["cash"] += row["st_invest"]
        row["securities"] = row["st_invest"]
        parts = ("debt_total", "st_borrow") if row["debt_total"] is not None else ("lt_debt", "st_debt", "st_borrow")
        debts = [row[k] for k in parts if row[k] is not None]
        row["debt"] = sum(debts) if debts else None
        parts = [row[k] for k in INVEST_PARTS if row[k] is not None]
        row["nonop"] = row["lt_invest"] if row["lt_invest"] is not None else sum(parts) if parts else None
        if row["amortized"] is None:  # no line of its own (Salesforce, Gallagher): the note's schedule, a year before (else its own)
            plan = series["scheduled"].items()
            row["amortized"] = next((v for far in (365, 0) for e, v in plan if abs(sec.days(e, end) - far) <= 8), None)
        rows.append(row)
    return pd.DataFrame(rows).reindex(columns=STATEMENT).sort_values("period").reset_index(drop=True)


def with_second(st: pd.DataFrame, second: pd.DataFrame | None, large: float, funds: bool = False) -> tuple[pd.DataFrame, dict[str, list[str]]]:
    """Cash and debt lines a filer tags with its own extension, which SEC's companyfacts (the standard taxonomies
    only) leaves out, from the second source (Yahoo) for the same year end, where its figure is more than `large`
    above ours (the cross-check's large gap: a line missing, not a difference of definition); which years, by line.
    - cash: the short-term investments, in a year with none in the standard tags (NVIDIA's FY2026 10-K puts 52bn of
      securities under nvda:MarketableSecuritiesAndEquitySecuritiesFVNI, so its cash read 10.6bn). Only where the
      balance sheet has current assets: without them there are no short-term investments to add, and Yahoo's figure is
      an insurer's bond portfolio (KKR: 133bn beside 17bn of cash, the policies it backs not in the debt).
    - debt: Yahoo's long-term debt, where ours is missing or below it. A missing one would count as none (Vale's 21bn,
      Akamai's 4bn). The part due within a year stays out, as Yahoo's total adds operating leases, whose rent is
      already in operating profit. Not a fund house's (`funds`): Yahoo's line holds the loans of the funds it
      consolidates, which their own assets repay (Franklin: 17.3bn beside 2.6bn of its own and 0.1bn of interest)."""
    used = {"cash": [], "debt": []}
    if second is None or not len(second):
        return st, used
    st, ends = st.astype({k: float for k in ("cash", "debt") if k in st}), pd.to_datetime(second["period"])
    for i, row in st[st["months"] == 12].iterrows():
        near = second[(ends - pd.Timestamp(row["period"])).abs() <= pd.Timedelta(days=10)]
        if not len(near):
            continue
        theirs = near.iloc[-1]
        more = lambda key, ours: pd.notna(theirs.get(key)) and theirs[key] > (0.0 if pd.isna(ours) else ours) * (1 + large)
        if pd.isna(row.get("securities")) and pd.notna(row.get("cash")) and pd.notna(theirs.get("cur_assets")) and more("cash", row["cash"]):
            st.loc[i, "cash"] = float(theirs["cash"])
            used["cash"].append(row["period"])
        if "debt" in st and not funds and more("lt_debt", row["debt"]):
            st.loc[i, "debt"] = float(theirs["lt_debt"])
            used["debt"].append(row["period"])
    return st, used


def latest(code: str, payload: dict, today: date) -> dict:
    """The trailing twelve months to the latest 10-Q/10-K against the twelve months a year earlier (fetch/sec.py), the
    same trailing months of pretax profit, interest, capex and depreciation, the latest equity and the latest filing's
    cover-page share count (else the quarter's basic weighted average)."""
    f = sec.parse_facts(code, payload, today)
    if f.get("gap"):
        return {}
    gaap = payload["facts"]["us-gaap"]
    extra = {k: sec.ttm(sec.values(gaap, names), f["period"]) for k, names in (
        ("pretax", EXTRA["pretax"][0]), ("interest", EXTRA["interest"][0]), ("tax", EXTRA["tax"][0]), ("da", EXTRA["da"][0]),
        ("amortized", EXTRA["amortized"][0]),
        ("capex", sec.TAXONOMIES["us-gaap"][0]["capex"]), ("op_income", sec.TAXONOMIES["us-gaap"][0]["op_income"]))}
    if extra["amortized"] is None:  # the last 10-K's schedule of the year ahead
        ahead = sec.annual(gaap, EXTRA_INSTANT["scheduled"][0], "USD", instant=True)
        extra["amortized"] = ahead[max(ahead)] if ahead and sec.days(max(ahead), f["period"]) <= 380 else None
    get = lambda names: sec.values(gaap, names)
    extra["restructuring"] = sec.occurred(get(EXTRA["restructuring"][0]), f["period"])
    so_far = sec.year_to_date(sec.revenue(get, sec.DURATION["revenue"], sec.CHECKS["us-gaap"]), f["period"])
    progress = so_far and {"period": f["period"], "ni": None} | so_far  # the consensus's basis is the source's quarters
    return {"period": f["period"], "months": 12, "basis": "TTM", "progress": progress, "notice": f.get("notice_date"), "equity": f.get("equity"),
            "shares": f.get("shares_cover") or f.get("shares_basic")} | extra | {
        f"{k}{s}": f.get(f"{src}_{w}") for k, src in (("revenue", "revenue"), ("ni", "np"), ("gp", "gp"), ("ocf", "ocf"))
        for s, w in (("", "ttm"), ("_prior", "prior"))}


CLASS_AXIS, EPS = "StatementClassOfStockAxis", ("EarningsPerShareBasic", "EarningsPerShareBasicAndDiluted")
NI_COMMON = ["NetIncomeLossAvailableToCommonStockholdersBasic", "NetIncomeLoss"]


def denominators(root: ET.Element) -> dict[tuple, dict[str, float]]:
    """(start, end) -> {share class: net income to common / the class's basic EPS}: each class's EPS denominator in
    its own units, from a filing's XBRL instance. Under the two-class method every class's EPS is its conversion rate
    times the one income per as-converted share (Visa's B-1 earns 1.55 times its class A, its C 4.0 times; Berkshire's
    A 1,500 times its B), so each figure is the whole company counted in that class's units."""
    local = lambda tag: tag.rsplit("}", 1)[-1]
    ctx = {}
    for c in root.iter():
        if local(c.tag) == "context":
            dims = {m.get("dimension", "").rsplit(":", 1)[-1]: m.text for m in c.iter() if local(m.tag) == "explicitMember"}
            per = {local(p.tag): p.text for p in c.iter() if local(p.tag) in ("startDate", "endDate")}
            if "startDate" in per:
                ctx[c.get("id")] = ((per["startDate"], per["endDate"]), dims)
    ni, eps = {}, {}
    for e in root:
        name, (period, dims) = local(e.tag), ctx.get(e.get("contextRef"), (None, None))
        if period is None or not (e.text or "").strip():
            continue
        if name in NI_COMMON and not dims:
            ni.setdefault(period, {})[name] = float(e.text)
        elif name in EPS and set(dims) == {CLASS_AXIS} and float(e.text):
            eps.setdefault(period, {}).setdefault(dims[CLASS_AXIS], float(e.text))
    out = {}
    for period, by in eps.items():
        n = next((ni[period][k] for k in NI_COMMON if k in ni.get(period, {})), None)
        counts = {m: n / v for m, v in by.items() if n is not None and n / v > 0}
        if counts:
            out[period] = counts
    return out


def instance(http, cik: int, accn: str) -> ET.Element:
    """A filing's XBRL instance, parsed in memory and not kept: the inline filing's extracted _htm.xml, else the
    filing's own instance (before 2019)."""
    base = f"https://www.sec.gov/Archives/edgar/data/{cik}/{accn.replace('-', '')}/"
    names = [i["name"] for i in http.get(base + "index.json").json()["directory"]["item"]]
    xml = [n for n in names if n.endswith("_htm.xml")] or [
        n for n in names if n.endswith(".xml") and not re.search(r"(_cal|_def|_lab|_pre|FilingSummary)\.xml$", n)]
    if not xml:
        raise RuntimeError(f"no XBRL instance in {base}")
    return ET.fromstring(http.get(base + xml[0]).content)


def member(counts: dict[str, dict[str, float]], ref: float) -> str:
    """The class whose count is closest to `ref`, judged on the newest period that has one."""
    c = counts[max(counts)]
    return min(c, key=lambda m: abs(math.log(c[m] / ref)))


def with_classes(st: pd.DataFrame, last: dict, payload: dict, line: float | None, fetch=instance):
    """A filer with several share classes tags its counts per class (Visa's A, B-1, B-2, B-3 and C; Berkshire's A and B),
    which SEC's companyfacts leaves out: the latest filing and the 10-Ks give each class's EPS denominator
    (denominators()), and the class in the listed line's units is the one whose count is closest to the line's market
    value over its price (`line`: facts.units' test). An older 10-K takes the class closest to the count of the year it
    shares with the newer one (each 10-K reports three years), so a conversion rate changing over a decade can't
    switch the class. The latest count is the latest quarter's (else the latest period's), as latest() takes the
    quarter's weighted average. Only when the latest year or the latest filing has no count, for the years without one."""
    a = st["months"] == 12
    if not line or not a.any() or (pd.notna(st.loc[a, "shares"].iloc[-1]) and last.get("shares")):
        return st, last
    gaap, cik, http = payload.get("facts", {}).get("us-gaap", {}), int(payload["cik"]), sec.make_http()
    filings = {}  # accession -> (the latest period end it reports, form)
    for n in NI_COMMON:
        for f in gaap.get(n, {}).get("units", {}).get("USD", []):
            if f.get("form") in ("10-K", "10-Q"):
                filings[f["accn"]] = max(filings.get(f["accn"], ("", "")), (f["end"], f["form"]))
    if not filings:
        return st, last
    newest = max(filings, key=lambda k: filings[k])
    got = {newest: denominators(fetch(http, cik, newest))}
    end, last = filings[newest][0], dict(last)
    ending = sorted((sec.days(s, e), (s, e)) for s, e in got[newest] if e == end)
    if ending and not last.get("shares"):
        c = got[newest][ending[0][1]]
        last["shares"] = c[member({end: c}, line)]
    on = lambda day, table: next((v for y, v in table.items() if abs(sec.days(day, y)) <= 7), None)
    years, want = {}, set(st.loc[a & st["shares"].isna(), "period"])
    tenk = sorted(((e, k) for k, (e, form) in filings.items() if form == "10-K"), reverse=True)
    while want and tenk:
        oldest = min(years) if years else None
        pick = next((k for e, k in tenk if oldest is None or abs(sec.days(e, oldest)) <= 7), None)
        if pick is None:
            break
        tenk = [x for x in tenk if x[0] < filings[pick][0]]
        d = got.get(pick) or denominators(fetch(http, cik, pick))
        annual = {e: c for (s, e), c in d.items() if 350 <= sec.days(s, e) <= 380}
        if not annual:
            break
        shared = {e: c for e, c in annual.items() if on(e, years)}
        cls = member(shared, on(max(shared), years)) if shared else member(annual, line)
        for e, c in annual.items():
            if cls in c and on(e, years) is None:
                years[e] = c[cls]
        want = {p for p in want if on(p, years) is None}
        if len(annual) < 2:  # nothing to chain the next one on
            break
    st = st.assign(shares=st["shares"].where(st["shares"].notna() | ~a, st["period"].map(lambda p: on(p, years))))
    return st, last


def from_annual(st: pd.DataFrame) -> dict:
    """latest() for a filer without quarterly reports (a 20-F filer: Novo Nordisk, TSMC): the last fiscal year as the
    trailing twelve months, against the year before."""
    a = st[st["months"] == 12].sort_values("period")
    if a.empty:
        return {}
    r, prior = a.iloc[-1], (a.iloc[-2] if len(a) > 1 else None)
    val = lambda row, k: None if row is None or k not in row or pd.isna(row[k]) else float(row[k])
    return {"period": r["period"], "months": 12, "basis": "FY", "notice": None if pd.isna(r.get("notice")) else r["notice"],
            "equity": val(r, "equity"), "shares": val(r, "shares")} | {k: val(r, k) for k in ("pretax", "tax", "interest", "da", "capex", "op_income", "amortized")} | {
        f"{k}{s}": val(row, k) for k in ("revenue", "ni", "gp", "ocf") for s, row in (("", r), ("_prior", prior))}


def quarters(payload: dict) -> pd.DataFrame:
    """The trailing twelve months' profit and revenue and the equity at each quarter's end since 2015, with the day they were first
    filed: the report's P/E line. Empty for a company that files once a year (20-F)."""
    gaap, get, filed = payload.get("facts", {}).get("us-gaap", {}), lambda names: sec.values(gaap, names), {}
    for f in (f for n in sec.DURATION["np"] for f in gaap.get(n, {}).get("units", {}).get("USD", [])):
        if f.get("form", "").startswith(("10-Q", "10-K")) and "start" in f and f["end"] >= sec.HISTORY_FROM:
            filed[f["end"]] = min(filed.get(f["end"], f["filed"]), f["filed"])
    ni, sales, equity = get(sec.DURATION["np"]), sec.revenue(get, sec.DURATION["revenue"], sec.CHECKS["us-gaap"]), get(sec.INSTANT["equity"])
    rows = [{"period": e, "notice": d, "ni": sec.ttm(ni, e), "revenue": sec.ttm(sales, e), "equity": sec.near(equity, e, None, 5)} for e, d in sorted(filed.items())]
    return pd.DataFrame(rows, columns=["period", "notice", "ni", "revenue", "equity"]).dropna(subset=["ni"])


def companyfacts(code: str) -> dict:
    cik = sec.update_ciks(date.today()).drop_duplicates("code").set_index("code")["cik"].get(code)
    if cik is None:
        raise RuntimeError(f"{code} has no SEC CIK")
    http = sec.make_http()
    resp = http.get(sec.FACTS.format(cik=int(cik)), ok=(200, 404))
    if resp.status_code != 200:
        return {"cik": int(cik)}
    return sec.complete(http, int(cik), resp.json(), date.today())  # the newest annual report companyfacts lacks


def nasdaq() -> Http:
    """One short try a request: a report can do without Nasdaq's figures or use its saved ones, and each report is a process
    of its own, which would find out anew, in 2.5 minutes, that Nasdaq doesn't answer (once: nasdaq.check)."""
    return daily.make_http(timeout=SHORT, tries=1, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})


def data(http: Http, path: str) -> dict:
    return http.get("https://api.nasdaq.com/api/" + path, params={"assetclass": "stocks"}).json().get("data") or {}


def parse_consensus(forecast: dict, target: dict, ratings: dict) -> dict:
    """Nasdaq: EPS by fiscal year (the year it ends in) with the estimate count, the consensus target and range, the
    buy / hold / sell counts behind it."""
    rows = (forecast.get("yearlyForecast") or {}).get("rows") or []
    eps = {str(datetime.strptime(r["fiscalEnd"], "%b %Y").year): num(r.get("consensusEPSForecast")) for r in rows}
    count = {str(datetime.strptime(r["fiscalEnd"], "%b %Y").year): num(r.get("noOfEstimates")) for r in rows}
    ov = target.get("consensusOverview") or {}
    return {"source": "Nasdaq", "eps": eps, "estimates": count, "analysts": max(count.values(), default=None),
            "target_mean": num(ov.get("priceTarget")), "target_low": num(ov.get("lowPriceTarget")),
            "target_high": num(ov.get("highPriceTarget")),
            "ratings": {k: num(ov.get(k)) for k in ("buy", "hold", "sell")}, "rating": ratings.get("meanRatingType")}


def consensus(code: str) -> dict:
    http, sym = nasdaq(), code.replace(".", "-")
    return parse_consensus(data(http, f"analyst/{sym}/earnings-forecast"), data(http, f"analyst/{sym}/targetprice"),
                           data(http, f"analyst/{sym}/ratings"))


def standing(code: str, saved: dict | None, day: date | None, today: date) -> dict | None:
    """The consensus while Nasdaq doesn't answer (`saved`: this company's last one, of `day`): the daily lists' forecasts
    (nasdaq.forecasts), so a company reads the same in both; for one the lists don't follow, its own saved ones moved the
    same way; without any, none: Yahoo's often leave out costs Nasdaq's count (nasdaq.moved). "stood_in": the report's
    line; the targets and ratings are then Yahoo's (facts.consensus). One of today or, where the lists have it from
    Nasdaq too, of the last week stands as it is."""
    if saved and day == today:
        return saved
    lists = daily.forecasts(today)
    r = lists.loc[code] if code in lists.index else None
    if saved and (today - day).days < CONFIG["fetch"]["fundamentals_refresh_days"] and (r is None or not r["since"]):
        return saved
    if r is not None and r["analysts"] > 0:
        since, first, eps, adjusted = r["fetched"], r["e1_year"], [r[k] for k in daily.EPS], r["adjusted"]
    else:
        years = sorted((saved or {}).get("eps") or {})
        eps = [math.nan if (v := saved["eps"][y]) is None else v for y in years]
        since, first, adjusted = day.isoformat() if eps else "", f"{years[0]}-12" if eps else "", False
        if eps:
            try:
                row = yahoo.us_trend(yahoo.crumb_http(), code) | {"fetched": today.isoformat()}
                first = f"{years[0]}-{(row['e1_year'] or first)[5:7]}"  # saved by year alone: the month is Yahoo's
                eps, first, adjusted = daily.moved(eps, first, day, row)
            except Exception as e:  # Yahoo is silent too: the saved figures as they are, with their day
                log.warning("%s: Nasdaq's forecasts of %s not moved: %s", code, since, e)
    eps = {str(int(first[:4]) + i): float(v) for i, v in enumerate(eps) if pd.notna(v)}
    what = f"对照用的盈利预测是它 {since} 的数据" + ("，按 Yahoo 此后的变化调整" if adjusted else "") if eps else "对照用的盈利预测未列入"
    return (saved or {"source": "Nasdaq"}) | {"eps": eps, "stood_in": f"{daily.AHEAD}{what}；估值所用的盈利预测、券商的目标价和评级来自 Yahoo"}


def parse_flows(short: dict, insider: dict) -> dict:
    """Short interest (the two latest settlement dates) and insider trades over 3 and 12 months (Nasdaq's Form 4
    summary: open-market buys, sells, shares bought and sold)."""
    rows = (short.get("shortInterestTable") or {}).get("rows") or []
    table = lambda part: {r["insiderTrade"]: (num(r.get("months3")), num(r.get("months12")))
                          for r in (insider.get(part) or {}).get("rows") or []}
    trades, shares = table("numberOfTrades"), table("numberOfSharesTraded")
    return {"short": [{"date": r.get("settlementDate"), "shares": num(r.get("interest")), "days_to_cover": num(r.get("daysToCover"))}
                      for r in rows[:2]],
            "insider": {"buys": trades.get("Number of Open Market Buys"), "sells": trades.get("Number of Sells"),
                        "shares_bought": shares.get("Number of Shares Bought"), "shares_sold": shares.get("Number of Shares Sold"),
                        "periods": ["3m", "12m"]}}


def flows(code: str) -> dict:
    http, sym = nasdaq(), code.replace(".", "-")
    short = http.get(f"https://api.nasdaq.com/api/quote/{sym}/short-interest", params={"assetClass": "stocks"}).json()
    insider = http.get(f"https://api.nasdaq.com/api/company/{sym}/insider-trades",
                       params={"limit": 5, "type": "all", "sortColumn": "lastDate", "sortOrder": "DESC"}).json()
    return parse_flows(short.get("data") or {}, insider.get("data") or {})
