"""The score's math (score.py, signals.py): percentiles among sector peers, families, grades, the SUE, the revisions and
forward E/P, and the long-run components, on small made-up frames."""

from datetime import date

import numpy as np
import pandas as pd
import pytest

from stockreport import reasons
from stockreport import universe as uni
from stockreport.fetch import frames
from stockreport.reasons import phrase
from stockreport.score import grade, ranked, score
from stockreport.signals import cn_deduct, cn_revisions, forward, long_run, quarters

DAY = date(2026, 10, 24)


def universe(n: int = 10, **cols) -> pd.DataFrame:
    """n stocks whose every input improves with the position (stock 9 is the best on everything)."""
    i = np.arange(n, dtype=float)
    df = pd.DataFrame({
        "name": [f"S{k}" for k in range(n)], "sector": ["a", "b"] * (n // 2), "financial": False,
        "mcap": 100.0, "price": 10.0, "np_ttm": 1 + i, "revenue_ttm": 10 + i, "bps": 1 + i, "roe": 0.05 + i / 100,
        "debt_ratio": 0.9 - i / 20, "ocf_ytd": 2 + i, "np_ytd": np.full(n, 2.0), "revenue_ytd": np.full(n, 10.0),
        "ocf_ttm": 2 + i, "gp_ttm": 1 + i, "assets": np.full(n, 10.0), "mom_12_1": i / 10, "ret_6m": 0.0,
        "shares": 10.0, "mcap_rank": np.arange(n, 0, -1), "country": "United States", "period": "2026-06-30",
        "div_yield": i / 100, "vol_1y": 0.5 - i / 50, "rev_growth": i / 10, "np_growth": i / 10, "iss": 0.05 - i / 100},
        index=[f"C{k}" for k in range(n)])
    df = df.assign(**cols)
    return df if "fin_sector" in cols else df.assign(fin_sector=df["financial"])  # universe.fin_sector holds them


def test_percentiles_rank_within_the_market_and_less_issuance_is_better():
    s = score(universe(), "hk")
    assert s["p_ep"].tolist() == pytest.approx(np.arange(1, 11) / 10)
    assert s["p_iss"].tolist() == pytest.approx(np.arange(1, 11) / 10)  # fewer new shares, higher percentile
    assert phrase(s.loc["C9"], "iss", "hk") == "近一年股本减少（-3.9%）" and phrase(s.loc["C0"], "iss", "hk") == "近一年股本增加（+5.1%）"
    assert phrase(s.assign(c_iss=0.0002).loc["C9"], "iss", "hk") == "近一年股本未增加"
    assert s.loc["C9", "score"] == pytest.approx(1.0) and s.loc["C9", "score_rank"] == 1
    assert s.loc["C0", "g_value"] == "E" and s.loc["C9", "g_quality"] == "A"


def test_a_missing_component_counts_at_the_middle_of_its_family():
    df = universe(financial=[True] + [False] * 9)  # a bank: no S/P, cash backing or debt
    df.loc["C1", "bps"] = -1.0                     # negative book: no B/P
    s = score(df, "hk")
    assert np.isnan(s.loc["C0", "p_sp"]) and np.isnan(s.loc["C1", "p_bp"]) and np.isnan(s.loc["C0", "p_ev"])
    value = s[["p_ep", "p_fep", "p_bp", "p_sp", "p_ev", "p_dy", "p_ep8"]].fillna(0.5).mean(axis=1)
    assert value["C1"] == pytest.approx((s.loc["C1", "p_ep"] + s.loc["C1", "p_sp"] + s.loc["C1", "p_dy"] + 0.5 * 4) / 7)
    ranked = value.groupby(s["financial"]).rank(pct=True)  # ranked among financials and among the rest
    assert s["f_value"].tolist() == pytest.approx(ranked.tolist()) and s.loc["C0", "f_value"] == 1.0
    cn = score(universe(), "cn", pd.DataFrame(index=[]).assign(deduct_ttm=[], sue=[]))  # no SUE anywhere
    assert cn["f_momentum"].tolist() == pytest.approx(np.arange(1, 11) / 10)  # profit and revenue growth still rank
    three = (cn["f_value"] + cn["f_quality"] + cn["f_momentum"]) / 3
    assert cn["score"].tolist() == pytest.approx(three.tolist())
    # one strong component among missing ones doesn't top the family
    few = universe(analysts=0)
    few.loc["C5", ["bps", "revenue_ttm", "div_yield"]] = [-1.0, -1.0, np.nan]  # C5 keeps only E/P ...
    few.loc["C5", "np_ttm"] = 100.0                                            # ... and it is the best
    v = score(few, "hk")
    assert v.loc["C5", "p_ep"] == 1.0 and v.loc["C5", "f_value"] < v.loc["C9", "f_value"]


def test_us_financials_profitability_is_roe_among_financials():
    df = universe(financial=[True, True, True] + [False] * 7, np_ttm=[3.0, 1.0, 2.0] + [1.0] * 7, bps=1.0,  # ROE 30/10/20%
                  ebit=np.arange(10.0))
    s = score(df, "us")
    assert s.loc[["C0", "C1", "C2"], "p_opa"].tolist() == pytest.approx([1.0, 1 / 3, 2 / 3])
    assert s.loc["C9", "p_opa"] == pytest.approx(1.0)  # the best operating profit ÷ assets among the others
    assert phrase(s.loc["C0"], "opa", "us") == "ROE 高（30%）"  # the card words it as ROE, not operating profit


def test_us_financials_are_banks_insurers_brokers_and_lenders(tmp_path, monkeypatch):
    monkeypatch.setattr(frames, "SIC", tmp_path / "sic.csv.gz")
    pd.DataFrame({"code": ["1", "2", "3", "4"], "sic": [6199.0, 7320.0, 6324.0, 6282.0]}).to_csv(frames.SIC, index=False)
    industry = pd.Series(["Finance: Consumer Services", "Finance: Consumer Services", "Medical Specialities",
                          "Investment Managers", "Major Banks"], index=["AXP", "MCO", "UNH", "BX", "JPM"])
    cik = pd.Series([1, 2, 3, 4, None], index=industry.index)
    assert uni.us_financial(industry, cik).tolist() == [True, False, True, False, True]  # lender, ratings, insurer


def test_the_financial_sectors_leverage_isnt_read(tmp_path, monkeypatch):
    """Fee businesses beside the score's financials (asset managers, insurance brokers, exchanges): their consolidated
    liabilities are clients' money, policies or funds' debt, so debt ÷ assets isn't read (test_reasons.py)."""
    monkeypatch.setattr(frames, "SIC", tmp_path / "sic.csv.gz")
    pd.DataFrame({"code": ["1", "2", "3", "4"], "sic": [6282.0, 6411.0, 6798.0, 7372.0]}).to_csv(frames.SIC, index=False)
    us = pd.DataFrame({"financial": [False, False, False, False, True], "cik": [1, 2, 3, 4, None]},
                      index=["ARES", "MRSH", "PLD", "MSFT", "JPM"])
    assert uni.fin_sector(us, "us").tolist() == [True, True, False, False, True]  # a REIT borrows against its own assets
    hk = pd.DataFrame({"financial": [True, False, False], "sector": ["金融", "金融", "房地产"]}, index=["00939", "00388", "00016"])
    assert uni.fin_sector(hk, "hk").tolist() == [True, True, False]
    s = score(universe(fin_sector=[True] + [False] * 9), "hk")
    assert not np.isnan(s.loc["C0", "c_sp"])  # the rest of its scoring stays: not one of the score's financials


def test_grades_are_fifths():
    assert grade(pd.Series(range(1, 11)) / 10).tolist() == list("EEDDCCBBAA")  # percentiles among the peers


def ytd_table(single: list[float], start: int = 2022, code: str = "A") -> pd.DataFrame:
    """Year-to-date rows from single-quarter values, each noticed a month after its quarter."""
    rows, ytd = [], 0.0
    for k, q in enumerate(single):
        year, quarter = start + k // 4, k % 4 + 1
        ytd = q if quarter == 1 else ytd + q
        end = pd.Period(f"{year}Q{quarter}").end_time
        rows.append({"code": code, "period": end.strftime("%Y-%m-%d"), "deduct": ytd,
                     "notice_date": (end + pd.Timedelta(days=30)).strftime("%Y-%m-%d")})
    return pd.DataFrame(rows)


def test_sue_is_the_quarters_change_over_its_spread():
    single = [10, 11, 12, 13, 12, 12, 15, 14, 13, 16, 15, 18, 20, 15, 17, 25]  # 2022Q1..2025Q4
    ttm, sue = quarters(ytd_table(single))
    change = np.array(single[4:]) - np.array(single[:-4])  # 12 year-on-year changes
    assert sue.loc["A", "2025-12-31"] == pytest.approx(change[-1] / change[-9:-1].std(ddof=1))  # the preceding 8
    assert ttm.loc["A", "2025-12-31"] == pytest.approx(sum(single[-4:]))
    assert np.isnan(sue.loc["A", "2024-03-31"])  # 4 preceding changes known, 6 needed


def test_sue_uses_only_reports_noticed_by_the_day():
    table = ytd_table([10, 11, 12, 13, 12, 12, 15, 14, 13, 16, 15, 18, 20, 15, 17, 25, 30])  # .. 2026Q1, noticed 2026-04-30
    before, after = cn_deduct(table, "2026-04-29"), cn_deduct(table, "2026-04-30")
    assert before.loc["A", "deduct_period"] == "2025-12-31" and after.loc["A", "deduct_period"] == "2026-03-31"
    assert after.loc["A", "deduct_ttm"] == pytest.approx(15 + 17 + 25 + 30)


def test_peers_are_the_sector_and_a_small_sector_ranks_with_the_market():
    s = score(universe(30, sector=["a"] * 12 + ["b"] * 12 + ["c"] * 6), "hk")
    assert s.loc["C11", "p_ep"] == 1.0 and s.loc["C12", "p_ep"] == pytest.approx(1 / 12)  # the best of a, the worst of b
    assert s.loc["C24", "peers"] == "全市场" and s.loc["C24", "p_ep"] == pytest.approx(25 / 30)  # 6 in c: all 30
    assert s.loc["C11", "g_value"] == "A" and s.loc["C12", "g_value"] == "E"
    assert phrase(s.loc["C11"], "ep", "hk").startswith("同行中市盈率低")  # worded against its sector


def test_forward_ep_and_revisions_need_three_estimates():
    s = score(universe(eps_ntm=2.0, analysts=[2] + [5] * 9, est_now=1.2, est_90=1.0, est_n=[5, 2] + [3] * 8,
                       rev_year=2028), "hk")
    assert np.isnan(s.loc["C0", "c_fep"]) and s.loc["C1", "c_fep"] == pytest.approx(0.2)  # 2.0 ÷ the price 10
    assert np.isnan(s.loc["C1", "c_rev"]) and s.loc["C0", "c_rev"] == pytest.approx(0.02)  # (1.2 − 1.0) ÷ 10
    assert phrase(s.loc["C0"], "rev", "hk") == "分析师三个月内上调 2028 财年盈利预测（+20%）"  # the year revised
    assert phrase(s.loc["C1"], "fep", "hk") == "预期市盈率低（5.0 倍）"  # 5 a sector: against the market


def test_forward_eps_weighs_this_and_next_fiscal_year_by_the_next_12_months():
    df = pd.DataFrame({"e1_year": ["2027-08", "2026", "2026.0", "2026-09", None, "2027-06"],
                       "eps_e1": [175.0, 1.0, 1.0, np.nan, 1.0, np.nan], "eps_e2": [211.0, 2.0, 2.0, 3.0, 2.0, 4.0]})
    f = forward(df, date(2026, 11, 5))["eps_ntm"]
    mu = (pd.Timestamp("2027-08-31") - pd.Timestamp("2026-11-05")).days / 365.25  # Micron: ~10 months of FY2027 left
    assert f[0] == pytest.approx(mu * 175 + (1 - mu) * 211)
    cn = 56 / 365.25  # a December year end: 56 days of 2026 left
    assert f[1] == pytest.approx(cn * 1 + (1 - cn) * 2) and f[2] == pytest.approx(f[1])  # the year read as a float too
    assert f[3] == 3.0  # this year ended in September, its report still to come: next year's alone
    assert np.isnan(f[4]) and np.isnan(f[5])  # no fiscal year; this year's estimate missing while it runs


def test_cn_revisions_take_each_brokers_latest_estimate_and_undo_bonus_shares():
    rows = [("A", "2026-03-01", "x", 1.00), ("A", "2026-09-01", "x", 1.30), ("A", "2026-05-01", "y", 1.10),
            ("A", "2026-06-01", "z", 1.20), ("A", "2026-10-01", "z", 1.50), ("A", "2025-12-01", "w", 0.50),
            ("B", "2026-05-01", "p", 2.0), ("B", "2026-05-01", "q", 2.2), ("B", "2026-05-01", "r", 2.4),
            ("B", "2026-09-01", "p", 1.2), ("B", "2026-09-01", "q", 1.1), ("B", "2026-09-01", "r", 1.3),
            ("C", "2026-05-01", "p", 1.0), ("C", "2026-09-01", "p", 1.1), ("C", "2026-09-01", "q", 1.2)]
    rep = pd.DataFrame(rows, columns=["code", "publish", "org", "eps"]).assign(year=2027)
    rep = pd.concat([rep, pd.DataFrame([{"code": "A", "publish": "2026-09-01", "org": "x", "year": 2028, "eps": 9.0}])])
    bonus = pd.DataFrame({"code": ["B"], "ex_date": ["2026-06-15"], "bonus": [1.0]})  # 10 送 10 between the dates
    est = cn_revisions(rep, bonus, pd.Series(2027, index=["A", "B", "C"]), "2026-10-26")
    # A 91 days ago (to 07-27): x 1.00, y 1.10, z 1.20; today: x 1.30, y 1.10 (still within 180 days), z 1.50
    assert est.loc["A"].tolist() == pytest.approx([1.30, 1.10, 3])
    assert est.loc["B"].tolist() == pytest.approx([1.2, 1.1, 3])  # the older 2.0 / 2.2 / 2.4 per share before the bonus
    assert est.loc["C", "est_n"] == 1  # one broker 91 days ago: too few for the score (MIN_ANALYSTS)


def picks_field() -> pd.DataFrame:
    a = pd.DataFrame({"sector": "a", "score": np.linspace(0.9, 0.1, 20), "mcap": 1.0}, index=[f"A{k}" for k in range(20)])
    a.loc["A19", "mcap"] = 40.0  # the sector's largest company, with the worst score
    b = pd.DataFrame({"sector": "b", "score": [0.8, 0.7, 0.6, 0.5, 0.4], "mcap": 6.0}, index=[f"B{k}" for k in range(5)])
    df = pd.concat([a, b])
    return df.assign(financial=False, name=df.index)


def test_exact_score_ties_go_to_the_larger_company_then_the_lower_code_whatever_the_row_order():
    df = picks_field()
    df.loc[["A1", "A2", "A3"], "score"] = 0.9  # four names tie with A0
    df.loc["A1", "mcap"] = 2.0  # the largest of the four
    for rows in (df, df.iloc[::-1], df.sample(frac=1, random_state=7)):
        assert ranked(rows).index[:4].tolist() == ["A1", "A0", "A2", "A3"]
    families = pd.DataFrame([[26, 28, 20, 26], [29, 16, 28, 27]], index=["X1", "X2"]) / 29  # both average 25/29
    noisy = pd.DataFrame({"score": families.mean(axis=1), "mcap": [1.0, 4.0]})  # one bit apart as floats
    assert noisy["score"].iloc[0] != noisy["score"].iloc[1] and ranked(noisy).index.tolist() == ["X2", "X1"]
    same = universe(10, mom_12_1=0.0, np_ttm=1.0, revenue_ttm=10.0, bps=1.0, roe=0.05, debt_ratio=0.5, ocf_ttm=2.0,
                    gp_ttm=1.0, ocf_ytd=2.0, div_yield=0.0, vol_1y=0.3, rev_growth=0.0, np_growth=0.0, iss=0.0)
    s = score(same.iloc[::-1], "hk")  # every name ties, listed backwards: ranked by code, not by row
    assert s["score"].nunique() == 1 and s.sort_index()["score_rank"].tolist() == list(range(1, 11))


def test_long_run_takes_the_years_public_by_the_day():
    years = pd.DataFrame({"code": "A", "year": range(2015, 2026), "roa": [0.1] * 10 + [0.3], "core": range(10, 21),
                          "assets": 100.0, "gm": [0.4, 0.5] * 5 + [0.45], "avail": [f"{y + 1}-03-31" for y in range(2015, 2026)]})
    lr = long_run(years, "2026-03-30").loc["A"]  # FY2025 not yet public: 2017-2024
    assert lr["prof8"] == pytest.approx(0.1)
    assert lr["norm8"] == pytest.approx(0.1 * 100)  # the normal year: the 8-year average ROA × FY2024's assets
    assert long_run(years, "2026-03-31").loc["A", "prof8"] == pytest.approx((0.1 * 7 + 0.3) / 8)
    assert long_run(years[years["year"] >= 2022], "2026-03-31").isna().all(axis=None)  # 4 years: too few


def test_long_run_average_profit_is_in_the_quote_currency_and_a_stale_history_has_none():
    years = pd.DataFrame({"code": ["T"] * 6 + ["J"] * 6, "year": list(range(2020, 2026)) + list(range(2015, 2021)),
                          "core": [10.0] * 5 + [40.0] + [100.0] * 6, "assets": 100.0, "roa": 0.1, "gm": 0.5,
                          "currency": ["TWD"] * 6 + ["JPY"] * 6, "avail": "2026-04-30"})
    rate = pd.Series({"TWD": 0.03, "JPY": 0.0065, "USD": 1.0})  # US dollars per unit
    lr = long_run(years, "2026-11-13", rate)
    assert lr.loc["T", "norm8"] == pytest.approx(0.1 * 100 * 0.03)  # the latest assets in US dollars
    assert lr.loc["J"].isna().all()  # latest fiscal year 2020: the history isn't today's company
    s = score(universe(norm8=[0.0] * 9 + [5.0]), "us")
    assert s.loc["C9", "c_ep8"] == pytest.approx(5.0 / 100)  # over today's market value
    assert phrase(s.loc["C9"], "ep8", "cn") == "多年平均利润口径的市盈率低（20.0 倍）"


def test_long_run_normal_profit_is_scaled_to_todays_assets():
    # a company that doubled its assets (an acquisition paid in shares) at a steady 10% ROA: the average of the amounts
    # (Graham's) judged today's company on the smaller one's profit; Damodaran's scaled average doesn't
    years = pd.DataFrame({"code": "G", "year": range(2018, 2026), "assets": [100.0] * 4 + [200.0] * 4, "roa": 0.1,
                          "gm": 0.5, "avail": "2026-04-30"})
    years["core"] = years["roa"] * years["assets"]
    lr = long_run(years, "2026-11-13").loc["G"]
    assert lr["norm8"] == pytest.approx(20.0) and years["core"].mean() == pytest.approx(15.0)
    # a year's ROA is clipped as prof8's (a tiny base), so one wild year can't scale up the normal profit
    years.loc[0, "roa"] = 9.0
    assert long_run(years, "2026-11-13").loc["G", "norm8"] == pytest.approx((1.5 + 0.1 * 7) / 8 * 200)


def test_long_run_is_on_assets_whatever_the_book():
    # Wynn Macau-like: losses on a negative book read as a high ROE; on assets they are losses, and the years stay in
    years = pd.DataFrame({"code": "W", "year": range(2018, 2026), "core": [5, 4, -6, -4, -7, 1, 3, 1.5],
                          "assets": [40, 40, 35, 33, 32, 30, 28, 28.0], "gm": 0.5, "avail": "2026-04-30"})
    lr = long_run(years.assign(roa=years["core"] / years["assets"]), "2026-05-01").loc["W"]
    assert lr["prof8"] == pytest.approx((years["core"] / years["assets"]).mean()) and lr["prof8"] < 0


def test_ev_needs_the_cash_line_and_a_missing_debt_line_is_no_debt(tmp_path, monkeypatch):
    pd.DataFrame({"code": ["A", "B", "C"], "yahoo": "ok", "currency": "USD", "ebit_ttm": 10.0, "debt": [30.0, None, 30.0],
                  "cash": [20.0, 20.0, None], "minority": [5.0, None, None], "liabilities": 50.0, "sta": 0.0}
                 ).to_csv(tmp_path / "gaps.csv", index=False)
    monkeypatch.setattr(uni.yahoo, "gaps_path", lambda market: tmp_path / "gaps.csv")
    monkeypatch.setattr(uni.yahoo, "load_fx", lambda: pd.Series({"USD": 1.0}))
    b = uni.yahoo_balance(pd.DataFrame({"mcap": 100.0}, index=["A", "B", "C"]), "us", "USD")
    assert b["ev"].tolist()[:2] == [115.0, 80.0] and np.isnan(b.loc["C", "ev"])  # C: the balance sheet wasn't read


def test_ev_adds_preferred_stock_and_in_cn_perpetuals_booked_as_equity(tmp_path, monkeypatch):
    # Yahoo's PreferredStockEquity (Occidental's $8.3bn) and OtherEquityInterest: China's 其他权益工具, which holds the
    # preferred shares too (招商银行's 199.989bn is its 优先股 and 永续债), so CN adds the larger line; in the US and HK that
    # line is other reserves (携程's equals its equity) and only the preferred stock is added
    pd.DataFrame({"code": ["A", "B", "C", "D"], "yahoo": "ok", "currency": "USD", "ebit_ttm": 10.0, "debt": 30.0, "cash": 20.0,
                  "minority": 5.0, "pref": [8.0, 27.0, None, None], "other_equity": [None, 200.0, -12.0, None], "liabilities": 50.0,
                  "sta": 0.0}).to_csv(tmp_path / "gaps.csv", index=False)
    monkeypatch.setattr(uni.yahoo, "gaps_path", lambda market: tmp_path / "gaps.csv")
    monkeypatch.setattr(uni.yahoo, "load_fx", lambda: pd.Series({"USD": 1.0}))
    df = pd.DataFrame({"mcap": 100.0}, index=["A", "B", "C", "D"])
    assert uni.yahoo_balance(df, "cn", "USD")["ev"].tolist() == [123.0, 315.0, 115.0, 115.0]  # + the claim (8, 200, none: a negative line is no claim, none)
    assert uni.yahoo_balance(df, "us", "USD")["ev"].tolist() == [123.0, 142.0, 115.0, 115.0]  # + the preferred stock only


def test_a_new_listing_is_in_the_field_and_its_missing_past_reads_as_the_middle():
    """Until 2026-12-24 a year's listing was asked for: SpaceX, Anthropic and 长鑫科技 were left out."""
    days = pd.bdate_range("2025-11-03", "2026-12-22").strftime("%Y-%m-%d")
    p = pd.concat([pd.DataFrame({"code": c, "date": d, "close": 10.0, "prev_close": 10.0, "volume": 1e7, "amount": 1e8})
                   for c, d in (("OLD", days), ("NEW", days[-22:]))])
    kept = uni.screen(pd.DataFrame(index=["OLD", "NEW"]), p, date(2026, 12, 24), "us", {"stages": {}})
    assert list(kept.index) == ["OLD", "NEW"]
    m = uni.price_metrics(p, ["OLD", "NEW"])
    assert m.loc["OLD", ["mom_12_1", "vol_1y"]].notna().all() and m.loc["NEW", ["mom_12_1", "vol_1y"]].isna().all()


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
    assert "ep" not in reasons.ranked(c9, "hk", every=True) and "ep8" in reasons.ranked(c9, "hk", every=True)  # the card doesn't word the trailing E/P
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
