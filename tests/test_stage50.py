"""Stage 50's rules (docs/PLAN.md entry 50): the US peer sector from Damodaran's classification, EBIT/EV outside the
financial sector, and a cyclical's trailing profit read from its normal year; on small made-up frames."""

import numpy as np
import pandas as pd
import pytest

from stockreport.research import damodaran
from stockreport.score import score
from tests.test_score import universe

COMPANIES = pd.DataFrame({"market": "us", "code": ["MO", "PM", "KO", "PEP", "JPM", "BAC", "C", "WFC", "GS", "MS", "USB"],
                          "industry": "x", "sector": ["Consumer Staples"] * 4 + ["Financials"] * 7})


def test_us_sector_is_his_then_the_adr_line_then_the_sic_majority(monkeypatch):
    monkeypatch.setattr(damodaran, "load", lambda name: COMPANIES)
    monkeypatch.setattr(damodaran, "industry_abroad", lambda name, home: {"sector": "Energy"} if name == "Shell plc" else {})
    codes = list(COMPANIES["code"]) + ["SHEL", "BRK.B", "ODD"]
    snap = pd.DataFrame({"name": [c for c in codes[:-3]] + ["Shell plc", "Berkshire Hathaway Inc.", "Odd Co"]}, index=codes)
    sic = pd.Series([2111, 2111, 2086, 2086] + [6021] * 6 + [6022, 2911, 6029, 9999], index=codes, dtype=float)
    out = damodaran.sectors("us", snap, sic)
    assert out["MO"] == "Consumer Staples" and out["SHEL"] == "Energy"
    assert out["BRK.B"] == "Financials"  # none share 6029; 602 has seven classified companies, all Financials
    assert pd.isna(out["ODD"])  # SIC 9999: no classified company shares any prefix
    assert pd.isna(damodaran.sectors("us", snap)["BRK.B"])  # without SIC codes: his classification and the ADR lines only


def test_sic_majority_needs_five_and_more_than_half(monkeypatch):
    co = pd.DataFrame({"market": "us", "code": list("ABCDEF"), "industry": "x",
                       "sector": ["Energy"] * 3 + ["Utilities"] * 3})
    monkeypatch.setattr(damodaran, "load", lambda name: co)
    monkeypatch.setattr(damodaran, "industry_abroad", lambda name, home: {})
    codes = list("ABCDEF") + ["G"]
    out = damodaran.sectors("us", pd.DataFrame({"name": codes}, index=codes), pd.Series(4911.0, index=codes))
    assert pd.isna(out["G"])  # six share 4911, three and three: no majority


def test_ev_is_not_read_in_the_financial_sector():
    df = universe(ebit=np.arange(1.0, 11.0), ev=np.full(10, 100.0), fin_sector=[True] + [False] * 9)
    s = score(df, "hk")
    assert np.isnan(s.loc["C0", "c_ev"]) and np.isnan(s.loc["C0", "p_ev"])  # an asset manager: its EV holds clients' money
    assert s.loc["C1", "c_ev"] == pytest.approx(0.02) and not s.loc["C0", "financial"]


def test_a_cyclical_reads_its_normal_year_in_place_of_the_trailing_profit():
    norm8 = np.arange(10.0, 0.0, -1.0)  # the normal year ranks the other way round
    df = universe(ebit=np.arange(1.0, 11.0), ev=np.full(10, 100.0), norm8=norm8,
                  cyclical=[False] * 9 + [True])
    s = score(df, "hk")
    c9 = s.loc["C9"]
    assert c9["p_ep"] == c9["p_ev"] == c9["p_ep8"] == pytest.approx(0.1)  # its peak no longer reads as cheap
    assert s.loc["C8", "p_ep"] == pytest.approx(0.9)  # the others keep their trailing profit
    assert c9["c_ep"] == pytest.approx(10 / 100)  # the figure itself stays the trailing one
    assert "市盈率低（PE 10.0）" not in c9["why"] + c9["weak"]  # the card doesn't word the trailing E/P
    df.loc["C9", "norm8"] = np.nan  # fewer than 5 years: no normal year known, the trailing profit stands
    assert score(df, "hk").loc["C9", "p_ep"] == pytest.approx(1.0)


def test_cyclical_type_reads_the_margin_history_known_that_day():
    from stockreport import cycle
    rows = []
    for code, margins in {"MINE": [0.2] * 6 + [0.05, 0.2], "STEADY": [0.2] * 8, "SHORT": [0.2, 0.2, 0.05],
                          "BANKISH": [0.2] * 6 + [0.05, 0.2]}.items():
        for i, m in enumerate(margins):
            rows.append({"code": code, "year": 2015 + i, "rev": 100.0, "core": 100 * m, "avail": f"{2016 + i}-04-30"})
    years = pd.DataFrame(rows)
    ind = pd.DataFrame({"industry": ["Metals & Mining", "Metals & Mining", "Metals & Mining", "Bank (Money Center)"],
                        "sector": ["Materials", "Materials", "Materials", "Financials"]},
                       index=["MINE", "STEADY", "SHORT", "BANKISH"])
    assert list(cycle.cyclicals(years, "2026-12-08", ind)) == ["MINE"]  # halved margin, a commodity sector, 8 years
    assert list(cycle.cyclicals(years, "2021-12-31", ind)) == []  # the halving year (2021) wasn't public yet
