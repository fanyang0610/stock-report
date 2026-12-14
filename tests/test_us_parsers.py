import json
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from stockreport.fetch import fred, nasdaq, sec, yahoo

SAMPLES = Path(__file__).parent / "data"
load = lambda name: json.loads((SAMPLES / name).read_text(encoding="utf-8"))


def test_screener_keeps_ordinary_shares_and_adrs():
    # Real rows, 2026-10-17: preferred depositary shares (GOOGM), notes and a SPAC go; ADRs of
    # preferred shares (ITUB), BNS ("Pfd 3 Ordinary Shares") and MLP common units (MPLX) stay.
    df = nasdaq.parse_screener(load("us_screener_sample.json")).set_index("code")
    kept = set(df.index[nasdaq.ordinary(df)])
    assert {"AAPL", "BRK.B", "ITUB", "BNS", "MPLX", "T", "TSM"} <= kept
    assert "GOOGM" not in kept and "ABXL" not in kept and "AACI" not in kept
    assert df.loc["AAPL", "name"] == "Apple Inc"
    assert df.loc["BRK.B", "last"] == pytest.approx(525.68)


def test_forecast_takes_the_first_three_fiscal_years():
    row = nasdaq.parse_forecast("AAPL", load("us_forecast_sample.json"))
    assert (row["e1_year"], row["analysts"]) == ("2026-09", 10)  # analysts behind next year's estimate
    assert [row["eps_e1"], row["eps_e2"], row["eps_e3"]] == [8.75, 9.59, 10.96]
    assert nasdaq.parse_forecast("X", {"data": None}) is None


def test_chart_returns_chain_through_split_and_dividend():
    # NVDA, 2024-06-03..13: 10-for-1 split on 06-10 and a $0.01 dividend on 06-11.
    prices, divs = yahoo.parse_chart("NVDA", load("us_chart_nvda_sample.json"), now=0)
    p = prices.set_index("date")
    assert "2024-06-03" not in p.index  # first day has no return
    split_day = p.loc["2024-06-10"]
    assert split_day["prev_close"] == pytest.approx(p.loc["2024-06-07", "close"], rel=1e-4)  # no -90% jump
    ex_day = p.loc["2024-06-11"]
    assert ex_day["prev_close"] == pytest.approx(p.loc["2024-06-10", "close"] - 0.01, abs=0.005)
    assert divs.to_dict("records") == [{"code": "NVDA", "ex_date": "2024-06-11", "dps": 0.01}]


def test_chart_drops_the_bar_of_an_open_session():
    payload = load("us_chart_nvda_sample.json")
    res = payload["chart"]["result"][0]
    last = res["timestamp"][-1]
    res["meta"]["currentTradingPeriod"] = {"regular": {"start": last - 3600, "end": last + 3600}}
    prices, _ = yahoo.parse_chart("NVDA", payload, now=last)
    assert prices["date"].max() == "2024-06-12"


def test_fred_skips_holidays():
    df = fred.parse_observations(load("us_fred_sample.json"), "us")
    assert "2026-10-12" not in set(df["date"])  # Columbus Day, value "."
    assert df.iloc[0].to_dict() == {"date": "2026-10-15", "market": "us", "y10": 5.1}


def test_companyfacts_ttm_is_ytd_plus_last_year_minus_prior_ytd():
    # Cut from AAPL's real companyfacts (2026-10-17): the concepts used, 10-Q/10-K filings since 2024-07.
    row = sec.parse_facts("AAPL", load("us_companyfacts_aapl_sample.json"), date(2026, 10, 17))
    assert (row["gap"], row["period"], row["notice_date"]) == (False, "2026-06-27", "2026-07-31")
    assert row["revenue_ttm"] == 364_357e6 + 416_161e6 - 313_695e6  # 9M FY26 + FY25 - 9M FY25
    assert row["np_ttm"] == pytest.approx(128.93e9)
    assert row["gp_ttm"] / row["revenue_ttm"] == pytest.approx(0.4865, abs=1e-4)
    assert (row["equity"], row["liabilities"], row["assets"]) == (107_520e6, 275_746e6, 383_266e6)
    assert row["rev_yoy"] == pytest.approx(0.1424, abs=1e-4)


def test_companyfacts_gaps():
    assert sec.parse_facts("TSM", {"cik": 1046179, "facts": {"ifrs-full": {}}}, date(2026, 10, 17))["gap"]
    stale = sec.parse_facts("AAPL", load("us_companyfacts_aapl_sample.json"), date(2027, 6, 1))
    assert stale["gap"]  # last 10-Q period more than 200 days old


def test_bank_revenue_is_net_interest_plus_noninterest_income():
    # BNY (real facts, 2026-10-17) tags no revenue total.
    row = sec.parse_facts("BNY", load("us_companyfacts_bny_sample.json"), date(2026, 10, 17))
    assert not row["gap"]
    assert row["revenue_ttm"] == row["nii_ttm"] + row["nonint_ttm"] == pytest.approx(21.367e9)


# Real facts (2026-10-19) behind Phase 12's SEC-vs-Yahoo gaps, cut to the TTM to 2026-06-30 (H1 2026 + FY2025 - H1 2025).
FIXES = load("us_companyfacts_fixes_sample.json")
facts = lambda code: sec.parse_facts(code, FIXES[code], date(2026, 10, 19))


def test_revenue_is_the_concept_the_income_statement_implies_else_the_largest():
    # No gross profit or operating income: the largest. SoFi's and M&T's ASC 606 revenue is only their fee
    # revenue; Camden's is the 1% that isn't rent.
    assert facts("SOFI")["revenue_ttm"] == 2_319_044e3 + 3_613_354e3 - 1_626_703e3  # RevenuesNetOfInterestExpense
    assert facts("MTB")["revenue_ttm"] == (3_544 + 6_948 - 3_408 + 1_429 + 2_742 - 1_294) * 1e6  # net interest + noninterest
    assert facts("CPT")["revenue_ttm"] == 781_717e3 + 1_573_544e3 - 787_074e3  # OperatingLeaseLeaseIncome
    # Williams' ASC 606 total (14.9bn for 2025) is before eliminations: operating income + costs = Revenues.
    assert facts("WMB")["revenue_ttm"] == (6_083 + 11_950 - 5_829) * 1e6
    # Centene's gross profit + cost (18.9bn) is its services' only, no concept within 5%: operating income + costs.
    assert facts("CNC")["revenue_ttm"] == (103_523 + 194_777 - 95_362) * 1e6


def test_fiscal_year_comes_from_the_10k():
    # Comfort Systems' Q1 2026 10-Q tagged Q1 2025 revenue (1.83bn) as the 2025 fiscal year.
    assert facts("FIX")["revenue_ttm"] == 6_130_988e3 + 9_101_641e3 - 4_004_605e3


def test_ttm_chains_periods_without_a_fiscal_year_a_year_back():
    # Paramount Skydance: H1 2026 + the successor (Aug 8 - Dec 31 2025) + the predecessor's Jul 1 - Aug 6 (the closing
    # day is in neither); a year earlier H1 2025 + FY2024 - 9M 2024 + Q3 2024.
    skyd = facts("SKYD")
    assert skyd["revenue_ttm"] == (14_260 + 12_269 + 2_581) * 1e6 and skyd["np_ttm"] == (209 - 586 - 244) * 1e6
    assert skyd["revenue_prior"] == (14_041 + 29_213 - 21_229 + 6_731) * 1e6 and not skyd["gap"]
    # Ferguson moved its year end from July to December (a 5-month 10-KT): H1 2026 + Aug-Dec 2025 + FY to Jul 2025
    # - Aug-Dec 2024 - H1 2025. July 2024 is reported in no period, so there is no TTM a year earlier.
    ferg = facts("FERG")
    assert ferg["revenue_ttm"] == (16_223 + 12_833 + 30_762 - 12_279 - 15_576) * 1e6 and ferg["revenue_prior"] is None
    # Only after an annual report for less than a year: L3Harris (a normal year) tags its 2025 revenue (21.9bn) with
    # Q4's dates, which would chain to 11.6 + 21.9 + 5.7 = 39.1bn; no TTM revenue instead (Yahoo fills it).
    lhx = facts("LHX")
    assert lhx["revenue_ttm"] is None and lhx["np_ttm"] == (1_112 + 1_606 - 844) * 1e6


def test_equity_and_net_income_are_the_parents():
    # AT&T tags equity only including minorities; Invesco tags no NetIncomeLoss (its profit available to
    # common is after preferred dividends and the 2025 preferred buyback).
    assert facts("T")["equity"] == (126_434 - 15_990) * 1e6
    assert facts("IVZ")["np_ttm"] == pytest.approx(((558.0 + 92.9) + (-174.8 - 106.9) - (464.7 - 31.0)) * 1e6)  # -64.5m
    # the annual history follows the same rules
    assert [(r["fy_end"], r["equity"]) for r in sec.parse_annual("T", FIXES["T"])] == [("2025-12-31", (126_491 - 15_958) * 1e6)]
    assert sec.parse_annual("MTB", FIXES["MTB"])[0]["revenue"] == (6_948 + 2_742) * 1e6


def test_basic_shares_are_the_latest_quarters():
    # Cut from Monster's real companyfacts (2026-10-25): profit and basic weighted-average shares, 10-Q/10-K since 2025.
    # The June quarter (filed 2026-08-07, before the 2:1 split of 2026-08-11), not the half year to June.
    row = sec.parse_facts("MNST", load("us_companyfacts_mnst_shares_sample.json"), date(2026, 10, 25))
    assert (row["period"], row["notice_date"], row["shares_basic"]) == ("2026-06-30", "2026-08-07", 978_662_000)


def test_yahoo_quote_share_counts_in_the_listed_units():
    # Real quote reply (2026-10-25), cut to the fields used: Ares' class A and every class (its LLC units included),
    # Berkshire's B shares and every class in B shares, TSM's depositary shares
    df = yahoo.parse_quotes(load("us_quote_shares_sample.json")).set_index("code")[["shares_class", "shares_all"]]
    assert df.loc["BRK.B"].tolist() == [1_408_035_161, 2_140_709_794]
    assert df.loc["ARES"].tolist() == [223_957_742, 331_775_947] and df.at["TSM", "shares_all"] == 5_186_474_013


def test_us_names_come_from_yahoos_quote_else_the_screener(tmp_path, monkeypatch):
    # Real quote reply (2026-11-02), cut to the fields used: longName is the company's name, shortName repeats the
    # screener's ("Bank Nova Scotia Halifax Pfd 3", which the review's DeepSeek note read as a preferred share)
    quotes = yahoo.parse_quotes(load("yahoo_quote_names_sample.json"))
    assert quotes.set_index("code")["name"].to_dict() == {
        "BNS": "The Bank of Nova Scotia", "BRK.B": "Berkshire Hathaway Inc.", "GOOGL": "Alphabet Inc.",
        "RY": "Royal Bank of Canada", "TD": "The Toronto-Dominion Bank", "KIM": "Kimco Realty Corporation",
        "00700": "Tencent Holdings Limited"}
    monkeypatch.setattr(yahoo, "SHARES", tmp_path / "quotes.csv")
    listed = pd.DataFrame({"name": ["Bank Nova Scotia Halifax Pfd 3", "Kimco Realty Corporation (HC)", "Newco Inc"]},
                          index=["BNS", "KIM", "NEWCO"])
    assert nasdaq.named(listed).equals(listed)  # no quote file yet: the screener's
    quotes.to_csv(yahoo.SHARES, index=False)
    assert nasdaq.named(listed)["name"].tolist() == ["The Bank of Nova Scotia", "Kimco Realty Corporation", "Newco Inc"]


def test_yahoo_fundamentals_for_sec_gaps():
    # Real Yahoo fundamentals-timeseries (2026-10-17), one company per growth path.
    s, day = load("us_yahoo_timeseries_sample.json"), date(2026, 10, 17)
    asml = yahoo.parse_timeseries("ASML", s["ASML"], day)  # TTM a year earlier is in the series
    assert (asml["yahoo"], asml["period"], asml["currency"]) == ("ok", "2026-06-30", "EUR")
    assert asml["revenue_ttm"] == pytest.approx(35.3275e9) and asml["rev_yoy"] == pytest.approx(35.3275 / 32.1614 - 1, abs=1e-3)
    assert asml["balance_period"] == "2026-06-30"
    it = yahoo.parse_timeseries("IT", s["IT"], day)  # Gartner (2026-10-19): the latest equity is a quarter older than the TTM
    assert (it["period"], it["balance_period"], it["equity"]) == ("2026-06-30", "2026-03-31", 63_384_000)
    bhp = yahoo.parse_timeseries("BHP", s["BHP"], day)  # semiannual: last fiscal year vs the one before
    assert bhp["rev_yoy"] == pytest.approx(58.76 / 51.262 - 1, abs=1e-3)
    ry = yahoo.parse_timeseries("RY", s["RY"], day)  # latest quarter vs the same quarter a year earlier
    assert ry["np_yoy"] == pytest.approx(5.877 / 5.29 - 1, abs=2e-3)
    assert yahoo.parse_timeseries("RY", s["RY"], date(2027, 6, 1))["yahoo"] == "no recent TTM"
    # freshness: RY reports quarterly, 200 days; BHP has no quarterly figures (half-year reporter), 300 days
    assert yahoo.parse_timeseries("RY", s["RY"], date(2027, 2, 18))["yahoo"] == "no recent TTM"  # 202 days
    assert yahoo.parse_timeseries("BHP", s["BHP"], date(2027, 2, 18))["period"] == "2026-06-30"  # 233 days
    assert yahoo.parse_timeseries("BHP", s["BHP"], date(2027, 4, 28))["yahoo"] == "no recent TTM"  # 302 days


def test_an_empty_revenue_line_takes_yahoos_operating_revenue():
    """Since 2026-12-08 Yahoo sends no TotalRevenue: its OperatingRevenue stands in, the reply's shape otherwise kept
    (ASML's real 2026-10-17 reply with its TotalRevenue moved to OperatingRevenue and the TotalRevenue left empty)."""
    from stockreport.research import sources
    s = load("us_yahoo_timeseries_sample.json")["ASML"]
    moved = []
    for item in s["timeseries"]["result"]:
        name = item["meta"]["type"][0]
        if name.endswith("TotalRevenue"):
            other = name.replace("TotalRevenue", "OperatingRevenue")
            moved += [{"meta": {"type": [other]}, other: item[name]}, {"meta": {"type": [name]}, name: []}]
        else:
            moved.append(item)
    got = yahoo.parse_timeseries("ASML", {"timeseries": {"result": moved}}, date(2026, 10, 17))
    assert got["revenue_ttm"] == pytest.approx(35.3275e9) and got["rev_yoy"] == pytest.approx(35.3275 / 32.1614 - 1, abs=1e-3)
    annual = [{"meta": {"type": ["annualTotalRevenue"]}, "annualTotalRevenue": []}, {"meta": {"type": ["annualOperatingRevenue"]},
               "annualOperatingRevenue": [{"asOfDate": "2025-12-31", "currencyCode": "CNY", "reportedValue": {"raw": 106.7e9}}]},
              {"meta": {"type": ["annualStockholdersEquity"]}, "annualStockholdersEquity": [
                  {"asOfDate": "2025-12-31", "currencyCode": "CNY", "reportedValue": {"raw": 0}}]}]
    row = sources.parse_annual({"timeseries": {"result": annual}}).iloc[0]  # research's second source says which line it is
    assert row["revenue"] == 106.7e9 and row["revenue_line"] == "OperatingRevenue"
    assert "equity" not in row  # a partnership's: Yahoo's line reads 0, which is no figure
    assert yahoo.asked("annualTotalRevenue,annualNetIncome") == "annualTotalRevenue,annualNetIncome,annualOperatingRevenue"


def test_a_20f_filers_trailing_year_needs_the_second_sources_revenue_to_be_its_own():
    from stockreport.research import facts
    st = pd.DataFrame([{"period": "2025-12-31", "months": 12, "currency": "DKK", "revenue": 309e9, "ni": 102e9}])
    t = {"period": "2026-09-30", "currency": "DKK", "revenue": 754e9, "ni": 105e9}
    gross = pd.DataFrame([{"period": "2025-12-31", "revenue": 729e9}])  # Novo's OperatingRevenue: gross sales
    assert facts.trailing_or_annual(st, t, gross)["period"] == "2025-12-31"  # its own fiscal year instead
    same = gross.assign(revenue=310e9)
    assert facts.trailing_or_annual(st, t | {"revenue": 320e9}, same)["period"] == "2026-09-30"


def test_timeseries_net_income_and_shares_for_the_cross_checks():
    row = yahoo.parse_timeseries("SOFI", load("us_yahoo_timeseries_sofi_sample.json"), date(2026, 10, 19))  # real reply
    assert row["revenue_ttm"] == pytest.approx(4305695000) and row["ni_ttm"] == pytest.approx(636264000)
    assert row["shares"] == pytest.approx(1290312404) and row["period"] == "2026-06-30"


def test_timeseries_ebit_debt_cash_and_minorities_for_ebit_ev():
    s = load("yahoo_timeseries_ev_sample.json")  # real replies 2026-11-01: GM (USD), Tencent (reports in CNY)
    gm = yahoo.parse_timeseries("GM", s["GM"], date(2026, 11, 1))
    assert gm["ebit_ttm"] == pytest.approx(5.248e9) and gm["debt"] == pytest.approx(128.743e9)  # GM Financial's included
    assert gm["cash"] == pytest.approx(27.805e9) and gm["minority"] == pytest.approx(1.712e9) and gm["period"] == "2026-09-30"
    assert gm["sta"] == pytest.approx(-0.0841, abs=1e-4)  # FY2025: working capital −9.1bn ... less depreciation, ÷ assets
    googl = yahoo.parse_timeseries("GOOGL", s["GOOGL"], date(2026, 11, 1))  # no annual D&A: the reconciled depreciation
    assert googl["sta"] == pytest.approx(-0.0365, abs=1e-4)  # its profit's gap to cash is investment gains, not accruals
    tencent = yahoo.parse_timeseries("00700", s["00700"], date(2026, 11, 1))
    assert tencent["currency"] == "CNY" and tencent["ebit_ttm"] == pytest.approx(302.946e9)


def test_ev_is_market_value_plus_debt_and_minorities_less_cash_in_the_quote_currency(tmp_path, monkeypatch):
    import pandas as pd
    from stockreport import universe
    monkeypatch.setattr(yahoo, "GAPS", tmp_path / "us_yahoo.csv.gz")
    pd.DataFrame({"code": ["00700", "X", "Y"], "yahoo": ["ok", "ok", "no recent TTM"], "currency": ["CNY", "HKD", None],
                  "ebit_ttm": [300.0, 10.0, None], "debt": [470.0, None, None], "cash": [460.0, 5.0, None],
                  "minority": [87.0, None, None], "liabilities": [937.0, 50.0, None]}
                 ).to_csv(tmp_path / "hk_yahoo.csv.gz", index=False)
    monkeypatch.setattr(yahoo, "load_fx", lambda: pd.Series({"USD": 1.0, "HKD": 7.8, "CNY": 7.2}))
    df = universe.yahoo_balance(pd.DataFrame({"mcap": [5000.0, 100.0, 50.0]}, index=["00700", "X", "Y"]), "hk", "HKD")
    rate = 7.8 / 7.2  # HKD per CNY
    assert df.at["00700", "ebit"] == pytest.approx(300 * rate)
    assert df.at["00700", "ev"] == pytest.approx(5000 + (470 + 87 - 460) * rate)
    assert df.at["X", "ev"] == pytest.approx(95.0) and pd.isna(df.at["Y", "ev"])  # no debt line: 0; no EBIT: no EV


def test_cn_free_float_scales_market_value_by_the_csi_300_factor():
    import pandas as pd
    from stockreport import universe
    mcap = pd.Series({"bank": 300.0, "chip": 100.0, "small": 50.0})
    w = pd.Series({"bank": 0.5, "chip": 0.5})  # the bank's state holdings: half the weight its value would give
    f = universe.cn_float(mcap, w)
    assert f["bank"] / f["chip"] == pytest.approx(1.0) and f["small"] == pytest.approx(50 * (2 / 3 + 2) / 2)
    # the weights are a month-end file's: a member that halved since keeps the factor it had then
    halved = universe.cn_float(mcap.where(mcap.index != "chip", 50.0), w, pd.Series({"chip": 0.5}))
    assert halved["chip"] / 50.0 == pytest.approx(f["chip"] / 100.0) and halved["bank"] / 300 == pytest.approx(f["bank"] / 300)


def test_us_trend_takes_next_years_estimate_now_and_90_days_ago():
    payload = load("us_trend_nvda_sample.json")  # NVIDIA, real reply 2026-10-26
    client = type("C", (), {"crumb": "x", "get": lambda self, url, ok=None, params=None:
                            type("R", (), {"json": lambda r: payload})()})()
    assert yahoo.us_trend(client, "NVDA") == {"code": "NVDA", "analysts": 52, "e1_year": "2027-01", "eps_e2": 15.9146,
                                              "eps_e2_90": 12.81483, "currency": "USD",  # FY to January 2028
                                              "rev_e1": 411653417250, "rev_e2": 692206374410, "rev_year": 2027, "rev_currency": "USD"}


def test_us_ebit_is_the_sec_operating_income_else_yahoos(tmp_path, monkeypatch):
    # Lumentum's real facts as filed by 2026-11-15, cut to four concepts: a $7.8bn loss on retiring convertible notes
    # sits below operating income, so profit is a loss while operating income is FY2026 + Q1 FY2027 - Q1 FY2026.
    row = sec.parse_facts("LITE", load("us_companyfacts_lite_op_sample.json"), date(2026, 11, 15))
    assert row["period"] == "2026-09-26" and row["np_ttm"] < 0
    assert row["op_ttm"] == pytest.approx(524.8e6 + 359.8e6 - 6.7e6)
    import pandas as pd
    from stockreport import universe
    pd.DataFrame({"code": ["LITE", "X", "Y"], "yahoo": "ok", "currency": "USD", "ebit_ttm": [-6789.0, 10.0, 10.0],
                  "debt": 0.0, "cash": [20.0, 20.0, None]}).to_csv(tmp_path / "us_yahoo.csv", index=False)
    monkeypatch.setattr(yahoo, "gaps_path", lambda market: tmp_path / "us_yahoo.csv")
    monkeypatch.setattr(yahoo, "load_fx", lambda: pd.Series({"USD": 1.0}))
    df = pd.DataFrame({"mcap": 100.0, "op_ttm": [878.0, None, 5.0]}, index=["LITE", "X", "Y"])
    b = universe.yahoo_balance(df, "us", "USD")
    assert b["ebit"].tolist()[:2] == [878.0, 10.0]  # SEC's operating income, else Yahoo's EBIT (X tags none)
    assert b.at["LITE", "ev"] == 80.0 and pd.isna(b.at["Y", "ev"])  # still no EV without Yahoo's cash line


def annual_fact(start, end, val, form, filed):
    return {"start": start, "end": end, "val": val, "form": form, "filed": filed}


def test_an_annual_report_companyfacts_lacks_is_read_from_its_instance():
    # Real cut of TSMC's 2025 20-F instance (companyfacts stops at 2024): group figures in TWD and the USD convenience
    # ones; the per-ADS figure (a dimension, a per-share unit) is left out
    new = sec.parse_instance((SAMPLES / "sec_instance_tsm_sample.xml").read_bytes(), "20-F", "2026-04-16", "0001628280-26-025362")
    ni = new["ifrs-full"]["ProfitLossAttributableToOwnersOfParent"]["units"]
    assert sorted((f["end"], f["val"]) for f in ni["TWD"]) == [("2024-12-31", 1_158_380_200_000), ("2025-12-31", 1_697_604_000_000)]
    assert [f["val"] for f in ni["USD"]] == [54_115_500_000] and "BasicEarningsLossPerShare" not in new["ifrs-full"]
    assert new["dei"]["EntityCommonStockSharesOutstanding"]["units"]["shares"][0] == {
        "end": "2025-12-31", "val": 25_932_524_521, "form": "20-F", "filed": "2026-04-16", "accn": "0001628280-26-025362"}
    payload = {"facts": {"ifrs-full": {"ProfitLossAttributableToOwnersOfParent": {"units": {"TWD": [
        annual_fact("2023-01-01", "2023-12-31", 851_740_000_000, "20-F", "2024-04-18"),
        annual_fact("2024-01-01", "2024-12-31", 1_158_380_200_000, "20-F", "2025-04-17")]}}}}}
    assert sec.last_annual(payload["facts"]) == "2024-12-31"
    last = sec.parse_annual("TSM", sec.add_facts(payload, new))[-1]
    assert (last["fy_end"], last["currency"], last["ni"], last["equity"], last["filed"]) == (
        "2025-12-31", "TWD", 1_697_604_000_000, 5_355_038_700_000, "2026-04-16")


def test_the_annual_history_follows_the_current_basis():
    # Toyota-like: us-gaap in JPY to 2020, IFRS in JPY since (restating 2020); Diageo-like: GBP to 2023, then USD
    ni = lambda tax, concept, unit, years, filed=None: {tax: {concept: {"units": {unit: [
        annual_fact(f"{y - 1}-04-01", f"{y}-03-31", y, "20-F", filed or f"{y}-06-20") for y in years]}}}}
    gaap, ifrs = ni("us-gaap", "NetIncomeLoss", "JPY", range(2016, 2021)), ni("ifrs-full", "ProfitLoss", "JPY", range(2020, 2023), "2022-06-20")
    rows = sec.parse_annual("TM", {"facts": gaap | ifrs}, backfill=True)
    assert [(r["fy_end"][:4], r["taxonomy"], r["filed"][:4]) for r in rows] == [(str(y), "us-gaap", str(y)) for y in range(2016, 2020)] + [
        ("2020", "ifrs-full", "2020"), ("2021", "ifrs-full", "2022"), ("2022", "ifrs-full", "2022")]
    assert [r["taxonomy"] for r in sec.parse_annual("TM", {"facts": gaap | ifrs})] == ["ifrs-full"] * 3
    switch = {"ifrs-full": {"ProfitLoss": {"units": ni("x", "c", "GBP", range(2016, 2024))["x"]["c"]["units"]
                                           | ni("x", "c", "USD", range(2022, 2026))["x"]["c"]["units"]}}}
    assert [(r["fy_end"][:4], r["currency"]) for r in sec.parse_annual("DEO", {"facts": switch}, backfill=True)] == [
        (str(y), "USD") for y in range(2022, 2026)]


def test_yahoo_balance_carries_the_preferred_stock_and_other_equity_lines():
    def item(name, value):
        return {"meta": {"type": [name]}, name: [{"asOfDate": "2026-09-30", "reportedValue": {"raw": value}, "currencyCode": "USD"}]}
    payload = {"timeseries": {"result": [item("trailingNetIncomeCommonStockholders", 5.0), item("quarterlyPreferredStockEquity", 8.287e9),
                                         item("quarterlyOtherEquityInterest", 2.0e9)]}}
    row = yahoo.parse_timeseries("OXY", payload, date(2026, 11, 20))
    assert row["pref"] == 8.287e9 and row["other_equity"] == 2.0e9
