"""The valuation math against published examples and hand computations."""


import pandas as pd
import pytest

from stockreport.research import accounts, texts


def test_vie_needs_a_section_of_its_own():
    assert texts.vie("The Structure Contracts allow us ... " * 10) and texts.vie("variable interest entities; " * 10)
    assert not texts.vie("contractual arrangements with a connected person. " * 9)


ECONOMY = {"ahead": 0.05, "now": 2026, "level": {y: 1.05 ** (y - 2000) for y in range(2000, 2032)}}


def test_the_tax_record_is_the_taxes_over_the_profit_of_ten_years():
    a = pd.DataFrame({"pretax": [100.0, 10.0, -50.0, 90.0, 100.0, 100.0], "tax": [70.0, 9.0, 5.0, 60.0, 70.0, 75.0],
                      "impairments": [None, None, None, 10.0, None, None]})
    assert accounts.tax_record(a) == pytest.approx(284 / 410)  # Equinor's shape: a loss year left out, the write-down back
    assert accounts.tax_record(a.tail(5)) is None  # four years with a profit
    assert accounts.tax_record(a.assign(tax=a["pretax"])) == accounts.HIGHEST_TAX
