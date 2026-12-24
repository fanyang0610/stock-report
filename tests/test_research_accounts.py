"""A company's accounts as the report reads them (research/accounts.py): what was bought, one-time items, write-downs, an
insurer inside a group, and a lender told by its own accounts (kinds.py)."""

import pandas as pd
import pytest

from stockreport.fetch import sec
from stockreport.research import accounts, us


def years(**cols):
    n = max(len(v) for v in cols.values())
    return pd.DataFrame({k: list(v) + [None] * (n - len(v)) for k, v in cols.items()})


def test_the_amortization_of_what_was_bought_isnt_a_cost_and_of_software_is():
    # bought once (goodwill 50 to 100), 10 a year written off, nothing paid for such assets: all of it
    once = years(amortized=[10.0] * 4, intangibles_paid=[0.0] * 4, finite=[100.0, 90.0, 80.0, 70.0], goodwill=[100.0] * 4)
    assert accounts.bought_share(once) == 1.0
    # 4 of the 10 paid each year for software; and the balance sheet says 6 are added though nothing is tagged as paid
    assert accounts.bought_share(once.assign(intangibles_paid=4.0)) == pytest.approx(0.6)
    added = once.assign(intangibles_paid=None, finite=[100.0, 96.0, 92.0, 88.0])
    assert accounts.bought_share(added) == pytest.approx(0.4)
    # a year with an acquisition (goodwill up) says nothing of what is added outside one
    assert accounts.bought_share(added.assign(goodwill=[100.0, 150.0, 200.0, 250.0])) == 1.0
    assert accounts.bought_share(years(revenue=[1.0])) == 0.0  # CN, HK: no such line


def test_a_year_without_the_amortization_line_takes_the_companys_own_rate():
    a = years(amortized=[10.0, None, 8.0], finite=[100.0, 90.0, 82.0])
    assert accounts.amortized(a).tolist() == pytest.approx([10.0, 100.0 * 18 / 190, 8.0])


def test_a_restructuring_charge_is_spread_over_the_years():
    a = years(revenue=[100.0] * 10, restructuring=[None] * 8 + [0.0, 50.0])
    assert accounts.usual_restructuring(a) == pytest.approx(0.05)
    spread = accounts.uneven(a)
    assert spread.iloc[0] == pytest.approx(-5) and spread.iloc[-1] == pytest.approx(45) and spread.sum() == pytest.approx(0)


def test_what_backs_an_insurers_claims_isnt_spare():
    assert accounts.backing({"claims": 15.0}, 10.0, 30.0) == (10.0, 15.0)  # the investments first
    assert accounts.backing({"claims": 35.0}, 10.0, 30.0) == (5.0, 0.0)
    assert accounts.backing({"claims": 99.0}, 10.0, 30.0) == (0.0, 0.0)
    assert accounts.backing({}, 10.0, 30.0) == (10.0, 30.0)
    cash, nonop = accounts.backing(years(claims=[None, 35.0]), pd.Series([10.0, 10.0]), pd.Series([30.0, 30.0]))
    assert cash.tolist() == [10.0, 5.0] and nonop.tolist() == [30.0, 0.0]


def test_an_insurer_s_claims_are_a_cost_of_its_revenue():
    year = lambda v: [{"start": "2025-01-01", "end": "2025-12-31", "val": v, "form": "10-K", "filed": "2026-02-10", "fy": 2025, "fp": "FY"}]
    tags = {"NetIncomeLoss": 5.0, "Revenues": 100.0, "CostOfGoodsAndServicesSold": 12.0, "PolicyholderBenefitsAndClaimsIncurredNet": 70.0}
    payload = {"cik": 1, "facts": {"us-gaap": {k: {"units": {"USD": year(v)}} for k, v in tags.items()}}}
    assert sec.parse_annual("X", payload)[0]["gp"] == 18.0  # UnitedHealth's had left the claims out: 127% of its assets
    assert us.parse_statements("X", payload)[["cogs", "gp"]].values.tolist() == [[82.0, 18.0]]


def test_the_historys_margin_is_before_the_years_write_downs():
    # a US year with operating income -67 after a write-down of 198 on revenue 870: margin 15%, not -7.7%
    rows = [{"period": f"{2021 + i}-04-30", "revenue": 870.0, "op_income": -67.0 if i == 4 else 131.0, "ni": 50.0,
             "gp": 300.0, "pretax": 70.0, "tax": 17.5, "interest": 30.0, "nonop": 0.0, "assets": 1500.0, "equity": 600.0, "debt": 700.0,
             "cash": 10.0, "shares": 10.0, "ocf": 120.0, "capex": 30.0, "impairments": 198.0 if i == 4 else None}
            for i in range(5)]
    h = accounts.history(pd.DataFrame(rows), {}, "general", "us")
    assert h[-1]["ebit_margin"] == pytest.approx(131.0 / 870.0)
    assert h[0]["ebit_margin"] == pytest.approx(131.0 / 870.0)


def test_a_lender_whose_interest_is_above_its_revenue_is_valued_as_a_bank():
    from stockreport.research import kinds
    lender = lambda sector="Financials", **year: kinds.lender(year, sector)
    assert lender(revenue=408.4, interest=1221.5)  # Farmer Mac's 2025: revenue net of the cost of the money it lends
    assert not lender(revenue=4000.0, interest=300.0) and not lender(revenue=None, interest=10.0) and not lender(revenue=0.0, interest=10.0)
    synchrony = {"revenue": 19.0, "interest": 4.1, "equity": 16.8, "debt": 15.2}  # deposits are its main funding
    assert lender(**synchrony, deposits=81.1) and not lender(**synchrony, deposits=5.0)
    fin = "Financial Svcs. (Non-bank & Insurance)"
    assert kinds.kind_of("us", fin, "Financials", "other", lends=True) == "bank"
    assert kinds.kind_of("us", fin, "Financials", "other") == "general"  # a card network, an exchange
    assert not lender("Industrials", revenue=408.4, interest=1221.5)  # an indebted industrial, a drug maker's notes
    citic = {"revenue": 750.0, "interest_income": 303.0, "equity": 800.0, "assets": 13000.0}  # step 3: Hong Kong's statements have no
    assert lender("Industrials", **citic) and not lender("Industrials", **citic | {"equity": 4000.0})  # line for deposits
    assert kinds.kind_of("hk", "Diversified", "Industrials", "other", lends=True) == "bank"


def test_a_year_without_capex_is_missing_not_zero():
    """Con Edison tagged capex under one concept to 2022 and another after: counting none read its operating cash flow
    as free cash flow."""
    import pandas as pd
    from stockreport.research import checks
    a = pd.DataFrame({"ocf": [5.0, 6.0, 7.0], "capex": [4.0, None, 5.0]})
    assert checks.fcf(a).tolist()[::2] == [1.0, 2.0] and pd.isna(checks.fcf(a).iloc[1])
    assert checks.fcf(a.assign(capex=None)) is None
