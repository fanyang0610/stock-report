"""The sector and industry a listing is compared in: Damodaran's classification, an ADR's home line, the SIC majority."""

import pandas as pd

from stockreport.research import damodaran


def test_an_adr_takes_its_home_lines_industry(tmp_path, monkeypatch):
    assert damodaran.name_key("NOVO NORDISK A S") == damodaran.name_key("Novo Nordisk A/S") == "novo nordisk"
    assert damodaran.name_key("TAIWAN SEMICONDUCTOR MANUFACTURING CO LTD") == \
        damodaran.name_key("Taiwan Semiconductor Manufacturing Company Limited")
    assert damodaran.name_key("BANK OF MONTREAL /CAN/") == "bank of montreal" and damodaran.name_key("BP p.l.c.") == "bp"
    rows = [{"key": "novo nordisk", "industry": "Drugs (Pharmaceutical)", "sector": "Health Care", "country": "Denmark",
             "region": "EU & Environs"},
            {"key": "unilever", "industry": "Household Products", "sector": "Consumer Staples", "country": "United Kingdom",
             "region": "UK"},
            {"key": "unilever", "industry": "Household Products", "sector": "Consumer Staples", "country": "Ghana",
             "region": "Africa and Middle East"}]
    pd.DataFrame(rows).to_csv(tmp_path / "abroad.csv.gz", index=False)
    monkeypatch.setattr(damodaran, "FOLDER", tmp_path)
    assert damodaran.industry_abroad("NOVO NORDISK A S", "Denmark")["industry"] == "Drugs (Pharmaceutical)"
    assert damodaran.industry_abroad("NOVO NORDISK A S", None)["sector"] == "Health Care"
    assert damodaran.industry_abroad("UNILEVER PLC", None) == {}  # two listings share the key: none
    assert damodaran.industry_abroad("UNILEVER PLC", "United Kingdom")["industry"] == "Household Products"  # its home decides
    assert damodaran.industry_abroad("NOVO NORDISK A S", "Sweden") == {} and damodaran.industry_abroad(None, None) == {}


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
