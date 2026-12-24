"""The kind of company its accounts make it: a bank, an insurer, a broker, a REIT, an airline or shipper, or general.
From the regulator's or exchange's class, Damodaran's industry and the accounts themselves."""

import re
from functools import lru_cache

import pandas as pd

from stockreport.fetch import frames
from stockreport.research import checks, listings

BANK_SIC, INSURANCE_SIC, BROKER_SIC, REIT_SIC = (6000, 6099), (6300, 6399), 6211, 6798  # SEC's SIC: depository
# institutions, insurance carriers, security brokers and dealers, real estate investment trusts
KINDS = {"银行": "bank", "保险": "insurer", "证券": "broker"}
SW_CODES = {"SW4801": "银行", "SW4802": "银行", "SW4803": "银行", "SW4804": "银行", "SW4805": "银行", "SW4901": "证券",
            "SW4902": "保险", "SW4903": "多元金融"}  # the past snapshots' 申万 codes (SW48 银行; SW49 非银金融)
def official(market: str, row: dict | None, template: str | None = None) -> str | None:
    """The market's own class of a listing: "bank", "insurer", "broker", "reit", "other" (classed, none of these) or
    None (no class known). The US: SEC's SIC (60 depository institutions, 63 insurance carriers, which file under
    Regulation S-X Article 9 and 7; 6211 broker-dealers; 6798 real estate investment trusts); HK: the snapshot's industry type (金融-银行, 金融-保险, 投资银行业与经纪业);
    CN: the statements' template (Eastmoney's ORG_TYPE), else the 申万 industry (银行, 保险, 证券; the past snapshots'
    codes: SW_CODES)."""
    row = row or {}
    if market == "us":
        cik = row.get("cik")
        if cik is None or pd.isna(cik) or not frames.SIC.exists():
            return None
        sic = sic_table(frames.SIC).get(str(int(cik)))
        if sic is None or pd.isna(sic):
            return None
        return ("bank" if BANK_SIC[0] <= sic <= BANK_SIC[1] else "insurer" if INSURANCE_SIC[0] <= sic <= INSURANCE_SIC[1]
                else "broker" if sic == BROKER_SIC else "reit" if sic == REIT_SIC else "other")
    if market == "hk":
        t = row.get("industry_type")
        if not isinstance(t, str) or not t:
            return None
        return "bank" if t.startswith("金融-银行") else "insurer" if t.startswith("金融-保险") else "broker" if "经纪" in t else "other"
    names = [SW_CODES.get(x[:6], x) for x in (template, row.get("industry")) if isinstance(x, str) and x]
    for x in names:
        for key, kind in KINDS.items():
            if key in x:
                return kind
    return "other" if names else None


def us_name(code: str) -> str | None:
    """A US listing's name as SEC and Nasdaq give it (the listings' English name)."""
    me = listings.issuer("us", code)
    me = me[me["code"] == code]
    return me["name_en"].iloc[0] if len(me) and isinstance(me["name_en"].iloc[0], str) else None


@lru_cache(maxsize=1)
def sic_table(path) -> dict:
    return pd.read_csv(path, dtype={"code": str}).drop_duplicates("code").set_index("code")["sic"].to_dict()


def carrier(market: str, code: str, snap: pd.DataFrame) -> bool:
    """An insurance carrier by its regulator's or exchange's class (official), so its balance sheet holds float."""
    row = snap[snap["code"] == code] if len(snap) else snap
    return not row.empty and market != "cn" and official(market, row.iloc[0].to_dict()) == "insurer"


def lender(year, sector: str | None = "Financials") -> bool:
    """A year's accounts in which the money lent is the raw material, as a bank's (Damodaran), so operating profit
    (pretax + interest) isn't one:
    - interest expense above revenue, in his financial sector: the revenue is net of the cost of the money lent
      (Farmer Mac: revenue 0.41bn, interest 1.22bn in 2025; its margin read 313%). Elsewhere it is a young drug
      maker's convertible notes;
    - customers' deposits above equity and debt together: deposits are its main funding, though the regulator's class
      is finance services (SIC 6199: American Express, Synchrony, SoFi) or none (Kaspi.kz). Synchrony's 15bn of bonds
      alone, without its 81bn of deposits, would be set against a profit before the interest on both;
    - a quarter of its sales or more is interest received, on equity under a tenth of its assets (Hong Kong's
      statements carry no line for deposits): 中信股份, classed a conglomerate, is mostly its bank (40% and 6%)."""
    get = lambda key: checks.val(year, key) or 0.0
    revenue, equity = get("revenue"), max(get("equity"), 0.0)
    return revenue > 0 and (sector == "Financials" and abs(get("interest")) > revenue or get("deposits") > equity + get("debt")
                            or get("interest_income") >= 0.25 * revenue and 0 < equity < 0.1 * get("assets"))


def kind_of(market: str, industry: str, sector: str | None, own: str | None, listing_kind: str | None = None,
            op_income: bool = True, lends: bool = False) -> str:
    """The listing's kind, one rule for a fact sheet and for the members its market's ratio and the regression read.
    `own`: the market's own class (official()). Damodaran values financial service firms on their equity, since their
    debt is raw material; deposits and float are what a regulator classes, and his datasets file custody banks, card
    lenders and life insurers under catch-alls (State Street: Investments & Asset Management; Capital One, Corebridge:
    Financial Svcs. (Non-bank & Insurance)), so:
    - a bank or an insurer is what the market's own class says, where it has one (SIC 6022 State Street, 6029 the
      foreign banks' ADRs; 6411 insurance brokers aren't carriers), else his industry (Bank, Insurance, Reinsurance);
      a carrier he files under an operating sector with an operating income (UnitedHealth: Health Care) stays general,
      its float's assets in the business (build); without an operating income its pretax profit carries investment
      gains (Article 7's revenue): an insurer;
    - a broker is his Brokerage & Investment Banking, or the market's broker-dealer class for a company he doesn't
      classify (SIC 6211 also holds asset managers he files apart: BlackRock); in CN the template or 申万 decides all
      three, as the accounts' layout follows it;
    - a lender by its own accounts (`lends`: lender), however classed, is read as a bank (Farmer Mac, SIC 6111;
      American Express; 中信股份); SEC's lenders' group (61) also holds exchanges and neobanks (6199: Coinbase, Chime), so
      the class doesn't decide it;
    - anything else is general (exchanges, card networks, lenders that report gross revenue)."""
    if listing_kind == "reit" or own == "reit" or re.search(r"REIT|R\.E\.I\.T|Real Estate Investment Trust|房地产投资信托", industry or ""):
        return "reit"
    his = None if not industry else "bank" if industry.startswith("Bank") else "insurer" \
        if industry.startswith(("Insurance", "Reinsurance")) else "broker" if industry.startswith("Brokerage") else "general"
    if market == "cn" and own in ("bank", "insurer", "broker"):
        return own
    if own == "insurer":
        return "general" if his == "general" and sector not in (None, "", "Financials") and op_income else "insurer"
    if own == "bank" or (own is None and his in ("bank", "insurer")):
        return own or his
    if his == "broker" or (his is None and own == "broker"):
        return "broker"
    return "bank" if lends and own in (None, "other") else "general"
