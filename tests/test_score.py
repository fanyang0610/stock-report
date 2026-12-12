"""The score's math (PLAN.md, "The score" and "Lists"): percentiles among sector peers, families, grades, the SUE, the
revisions and forward E/P, the long-run components, the distress logit, the list's places, picks, screen and equal
amounts, the Hold and Sell lists and their sector cap, and the card's key risk, on small made-up frames."""

from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from stockreport import lists
from stockreport import universe as uni
from stockreport.fetch import frames
from stockreport.config import CONFIG
from stockreport.score import grade, phrase, ranked, score
from stockreport.signals import CHS, cn_deduct, cn_revisions, distress, forward, long_run, quarters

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
    assert phrase(s.loc["C9"], "iss", "hk") == "股本一年没有增加（-3.9%）" and phrase(s.loc["C0"], "iss", "hk") == "股本一年增加（+5.1%）"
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
    # one strong component among missing ones no longer tops the family (stage 16: it landed in the tails too often)
    few = universe(analysts=0)
    few.loc["C5", ["bps", "revenue_ttm", "div_yield"]] = [-1.0, -1.0, np.nan]  # C5 keeps only E/P ...
    few.loc["C5", "np_ttm"] = 100.0                                            # ... and it is the best
    v = score(few, "hk")
    assert v.loc["C5", "p_ep"] == 1.0 and v.loc["C5", "f_value"] < v.loc["C9", "f_value"]


def test_us_financials_profitability_is_roe_among_financials():
    df = universe(financial=[True, True, True] + [False] * 7, np_ttm=[3.0, 1.0, 2.0] + [1.0] * 7, bps=1.0)  # ROE 30/10/20%
    s = score(df, "us")
    assert s.loc[["C0", "C1", "C2"], "p_gpa"].tolist() == pytest.approx([1.0, 1 / 3, 2 / 3])
    assert s.loc["C9", "p_gpa"] == pytest.approx(1.0)  # the best gross profit ÷ assets among the others
    assert "ROE 高（30%）" in s.loc["C0", "why"]  # the card words it as ROE, not gross profit


def test_us_financials_are_banks_insurers_brokers_and_lenders(tmp_path, monkeypatch):
    monkeypatch.setattr(frames, "SIC", tmp_path / "sic.csv.gz")
    pd.DataFrame({"code": ["1", "2", "3", "4"], "sic": [6199.0, 7320.0, 6324.0, 6282.0]}).to_csv(frames.SIC, index=False)
    industry = pd.Series(["Finance: Consumer Services", "Finance: Consumer Services", "Medical Specialities",
                          "Investment Managers", "Major Banks"], index=["AXP", "MCO", "UNH", "BX", "JPM"])
    cik = pd.Series([1, 2, 3, 4, None], index=industry.index)
    assert uni.us_financial(industry, cik).tolist() == [True, False, True, False, True]  # lender, ratings, insurer


def test_the_financial_sectors_leverage_isnt_read(tmp_path, monkeypatch):
    """Fee businesses beside the score's financials (asset managers, insurance brokers, exchanges): their consolidated
    liabilities are clients' money, policies or funds' debt, so neither the failure logit nor debt ÷ assets is read."""
    monkeypatch.setattr(frames, "SIC", tmp_path / "sic.csv.gz")
    pd.DataFrame({"code": ["1", "2", "3", "4"], "sic": [6282.0, 6411.0, 6798.0, 7372.0]}).to_csv(frames.SIC, index=False)
    us = pd.DataFrame({"financial": [False, False, False, False, True], "cik": [1, 2, 3, 4, None]},
                      index=["ARES", "MRSH", "PLD", "MSFT", "JPM"])
    assert uni.fin_sector(us, "us").tolist() == [True, True, False, False, True]  # a REIT borrows against its own assets
    hk = pd.DataFrame({"financial": [True, False, False], "sector": ["金融", "金融", "房地产"]}, index=["00939", "00388", "00016"])
    assert uni.fin_sector(hk, "hk").tolist() == [True, True, False]
    df = universe(fin_sector=[True] + [False] * 9, liabilities=50.0, cash=5.0, vol_3m=0.3, ret_12m=0.0)
    s = score(df, "hk")
    assert np.isnan(s.loc["C0", "distress"]) and s["distress"].notna().sum() == 9
    assert not np.isnan(s.loc["C0", "c_sp"])  # the rest of its scoring stays: not one of the score's financials
    assert s.loc["C0", "risk"] != "负债率 90%" and score(df.assign(fin_sector=False), "hk").loc["C0", "risk"] == "负债率 90%"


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


def test_hold_and_sell_names_keep_at_most_two_per_sector():
    ranked = pd.DataFrame({"sector": list("aaabbbcd")}, index=list("12345678"))
    assert list(lists.capped(ranked, 5, 2).index) == ["1", "2", "4", "5", "7"]


def test_peers_are_the_sector_and_a_small_sector_ranks_with_the_market():
    s = score(universe(30, sector=["a"] * 12 + ["b"] * 12 + ["c"] * 6), "hk")
    assert s.loc["C11", "p_ep"] == 1.0 and s.loc["C12", "p_ep"] == pytest.approx(1 / 12)  # the best of a, the worst of b
    assert s.loc["C24", "peers"] == "全市场" and s.loc["C24", "p_ep"] == pytest.approx(25 / 30)  # 6 in c: all 30
    assert s.loc["C11", "g_value"] == "A" and s.loc["C12", "g_value"] == "E"
    assert s.loc["C11", "why"].startswith("同行中")  # worded against its sector


def test_forward_ep_and_revisions_need_three_estimates():
    s = score(universe(eps_ntm=2.0, analysts=[2] + [5] * 9, est_now=1.2, est_90=1.0, est_n=[5, 2] + [3] * 8,
                       rev_year=2028), "hk")
    assert np.isnan(s.loc["C0", "c_fep"]) and s.loc["C1", "c_fep"] == pytest.approx(0.2)  # 2.0 ÷ the price 10
    assert np.isnan(s.loc["C1", "c_rev"]) and s.loc["C0", "c_rev"] == pytest.approx(0.02)  # (1.2 − 1.0) ÷ 10
    assert phrase(s.loc["C0"], "rev", "hk") == "分析师 3 个月上调 2028 财年盈利预测（+20%）"  # the year revised
    assert phrase(s.loc["C1"], "fep", "hk") == "预期市盈率低（未来 12 个月 PE 5.0）"  # 5 a sector: against the market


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
    a = pd.DataFrame({"sector": "a", "score": np.linspace(0.9, 0.1, 20), "float_value": 1.0}, index=[f"A{k}" for k in range(20)])
    a.loc["A19", "float_value"] = 40.0  # the sector's largest company, with the worst score
    b = pd.DataFrame({"sector": "b", "score": [0.8, 0.7, 0.6, 0.5, 0.4], "float_value": 6.0}, index=[f"B{k}" for k in range(5)])
    df = pd.concat([a, b])
    return df.assign(financial=False, distress=0.0, sta=0.0, name=df.index)


def test_exact_score_ties_go_to_the_larger_free_float_then_the_lower_code_whatever_the_row_order():
    df = picks_field()
    df.loc[["A1", "A2", "A3"], "score"] = 0.9  # four names tie with A0
    df.loc["A1", "float_value"] = 2.0  # the largest of the four
    for rows in (df, df.iloc[::-1], df.sample(frac=1, random_state=7)):
        assert ranked(rows).index[:4].tolist() == ["A1", "A0", "A2", "A3"]
    families = pd.DataFrame([[26, 28, 20, 26], [29, 16, 28, 27]], index=["X1", "X2"]) / 29  # both average 25/29
    noisy = pd.DataFrame({"score": families.mean(axis=1), "float_value": [1.0, 4.0]})  # one bit apart as floats
    assert noisy["score"].iloc[0] != noisy["score"].iloc[1] and ranked(noisy).index.tolist() == ["X2", "X1"]
    same = universe(10, mom_12_1=0.0, np_ttm=1.0, revenue_ttm=10.0, bps=1.0, roe=0.05, debt_ratio=0.5, ocf_ttm=2.0,
                    gp_ttm=1.0, ocf_ytd=2.0, div_yield=0.0, vol_1y=0.3, rev_growth=0.0, np_growth=0.0, iss=0.0)
    s = score(same.iloc[::-1], "hk")  # every name ties, listed backwards: ranked by code, not by row
    assert s["score"].nunique() == 1 and s.sort_index()["score_rank"].tolist() == list(range(1, 11))


def test_the_most_distressed_and_the_largest_accruals_are_not_bought(monkeypatch):
    monkeypatch.setitem(CONFIG["lists"], "screen", 0.05)
    df = picks_field()
    df.loc["A0", "distress"], df.loc["A1", "sta"] = 5.0, 0.3  # the worst of 25 on each: the top 5% (1.25 names)
    ok = lists.buyable(df, "us")
    assert not ok["A0"] and not ok["A1"] and ok.sum() == 23
    df.loc["A0", "financial"] = True  # a bank isn't judged on it
    assert lists.screened(df).sum() == 1


def test_hk_small_caps_and_partnerships_cant_be_bought(monkeypatch):
    monkeypatch.setitem(CONFIG["lists"], "small_share", {"hk": 0.05})
    df = picks_field()  # 89 of free-float value: A19 40, B 30, the other 19 A names 1 each
    hk = lists.buyable(df, "hk")  # the names that start past 95% of the value (84.55 of 89): A15 to A18
    assert lists.buyable(df, "us").all() and hk.sum() == 21 and not hk[["A15", "A16", "A17", "A18"]].any() and hk["A14"]
    df.loc["B0", "name"] = "Western Midstream Partners LP"
    assert not lists.buyable(df, "us")["B0"] and lists.buyable(df, "us")["B1"]


def case_pool(n: int = 8) -> pd.DataFrame:
    """n pool names: M0..M3 with a moat (10 years read, most beaten, the edge falling with the number), R0..R3 cheap on
    normal earnings, safe and turning (the turn weakening with the number); every other measure alike."""
    k = np.arange(n // 2, dtype=float)
    moat = pd.DataFrame({"track": 0.9 - k / 10, "edge": 0.06 - k / 100, "gpa": 0.3 - k / 20, "held": 0.0, "growth": 0.05,
                         "years": 10, "p_ep8": 0.3, "c_rev": 0.0, "margin_up": np.nan, "revenue_up": np.nan},
                        index=[f"M{i}" for i in range(n // 2)])
    rec = pd.DataFrame({"track": 0.3, "edge": -0.02, "gpa": 0.1, "held": 0.0, "growth": 0.0, "years": 10,
                        "p_ep8": 0.9 - k / 20, "c_rev": 0.01 - k / 200, "margin_up": [1.0, 1.0, 0.0, 0.0],
                        "revenue_up": [1.0, 0.0, 1.0, 0.0]}, index=[f"R{i}" for i in range(n // 2)])
    d = pd.concat([moat, rec])
    return d.assign(distress=0.0, safe=True, financial=False, sector=["a", "a", "b", "b"] * 2, mcap=100.0)


def test_each_buy_has_a_moat_or_a_recovery_case_and_a_cut_forecast_breaks_the_recovery():
    from stockreport import buys
    d = case_pool()
    moat = d[["track", "edge", "years"]]
    got = buys.cases(d.drop(columns=["track", "edge", "years"]), moat)
    assert got.loc[[f"M{i}" for i in range(4)], "case"].eq("moat").all()
    assert got.loc[["R0", "R1", "R2"], "case"].eq("recovery").all()
    assert pd.isna(got.at["R3", "case"])  # c_rev 0.01 - 3/200 < 0: forecasts cut, the thesis broken whatever else
    d.loc["M0", "years"] = 7  # under MOAT_YEARS of returns read: no moat case
    d.loc["M1", "edge"] = -0.001  # beaten in most years, but its median under the stable cost
    d.loc["R0", "safe"] = False  # in the riskier half on distress: can't wait
    d.loc["R1", "p_ep8"] = 0.4  # dear on normal earnings
    got = buys.cases(d.drop(columns=["track", "edge", "years"]), d[["track", "edge", "years"]])
    assert got.loc[["M0", "M1", "R0", "R1"], "case"].isna().all() and got["case"].notna().sum() == 3


def test_buys_go_by_the_cases_strength_then_size_then_code_with_the_buffer_and_the_cap(monkeypatch):
    from stockreport import buys
    d = case_pool()
    got = buys.cases(d.drop(columns=["track", "edge", "years"]), d[["track", "edge", "years"]])
    first = buys.order(got, pd.Index([]), 4, None)
    assert first.index[0] == "M0" and len(first) == 7  # every name with a case, the strongest first
    one = buys.order(got, pd.Index([]), 4, 1)  # at most one a sector: each sector's strongest, in order
    assert one.index.tolist() == [first.index[first["sector"] == x][0] for x in pd.unique(first["sector"])]
    tie = got.assign(strength=0.5)
    tie.loc["M3", "mcap"] = 200.0
    assert buys.order(tie, pd.Index([]), 4, None).index[:2].tolist() == ["M3", "M0"]  # the larger, then the code
    last = first.index[4]  # fifth of the order: past 4 x 0.8 = 3, within 4 x 1.2 = 5
    kept = buys.order(got, pd.Index([last]), 4, None)
    assert kept.index[:4].tolist() == first.index[:3].tolist() + [last]
    assert buys.order(got, pd.Index([first.index[5]]), 4, None).index[3] == first.index[3]  # sixth: it goes


def test_the_buys_pool_is_the_members_tables_own_rating_and_an_older_table_keeps_the_last_lists():
    from stockreport import buys
    t = pd.DataFrame({"code": ["A", "B"], "rating": ["买入", "持有"], "state": [None, "year"], "ratio": [1.2, 0.9],
                      "centre": [2.0, 1.5], "level": ["low", "medium"], "target": [1.3, 1.1], "dividend": [0.03, np.nan],
                      "bar": [0.1, 0.12], "main": "dcf", "type": "ordinary", "track": [0.8, None], "edge": [0.03, None],
                      "moat_years": [10, None]})
    got = buys.pool("cn", date(2026, 12, 13), t)
    assert got.at["A", "rating"] == "买入" and got.at["B", "state"] == "year"  # read, never re-rated
    assert got.at["A", "fair"] == pytest.approx(0.6) and got.at["A", "expected"] == pytest.approx(0.33)
    assert got.at["B", "expected"] == pytest.approx(0.1) and got.at["A", "years"] == 10
    old = t.drop(columns=["rating", "state", "centre", "level", "bar"])  # saved before stage 49d
    assert buys.pool("cn", date(2026, 12, 13), old) is None


def test_the_buys_record_reads_the_last_years_public_by_the_day():
    from stockreport import buys
    rows = [{"code": "A", "year": y, "avail": f"{y + 1}-04-30", "rev": 100.0 * 1.1 ** (y - 2015), "core": 10.0 + 2 * (y == 2025),
             "gm": 0.4, "assets": 200.0} for y in range(2015, 2026)]
    rows += [{"code": "B", "year": y, "avail": f"{y + 1}-04-30", "rev": 50.0, "core": 5.0, "gm": 0.2, "assets": 100.0}
             for y in range(2012, 2020)]  # B's latest year is 2019: stale in 2026
    got = buys.record("cn", "2026-05-01", pd.DataFrame(rows))
    assert got.index.tolist() == ["A"]
    a = got.loc["A"]
    assert a["gpa"] == pytest.approx(0.4 * 100 * 1.1 ** 10 / 200) and a["growth"] == pytest.approx(0.1)
    assert a["revenue_up"] == 1 and a["margin_up"] == 1  # 2025: 12 over revenue up 10%, against 2024: 10
    assert buys.record("cn", "2026-04-29", pd.DataFrame(rows)).at["A", "margin_up"] == 0  # 2025 not yet public


def test_distress_logit_weighs_campbell_hilscher_szilagyi_with_winsorized_inputs():
    k = np.arange(21.0)
    df = pd.DataFrame({"mcap": 100.0, "liabilities": 100.0 + 10 * k, "np_ttm": 8.0 - k, "bps": 5.0, "shares": 10.0,
                       "ret_12m": 0.2 - k / 50, "vol_3m": 0.2 + k / 50, "cash": 20.0 - k / 2, "financial": False,
                       "fin_sector": False},
                      index=[f"S{i}" for i in range(21)])
    x = distress(df)
    mta = 300.0  # S10, the median on every input, isn't clipped: market value 100 + liabilities 200
    want = (CHS["nimta"] * (-2 / 4) / mta + CHS["tlmta"] * 200 / mta + CHS["exret"] * 0 + CHS["sigma"] * 0.4
            + CHS["rsize"] * np.log(100) + CHS["cashmta"] * 15 / mta + CHS["mb"] * 100 / (50 + 0.1 * 50))
    assert x["S10"] == pytest.approx(want) and x["S20"] > x["S10"] > x["S0"]
    df.loc["S0", "bps"], df.loc["S1", "bps"] = -30.0, -2000.0  # negative books: the highest market-to-book, capped
    y = distress(df)
    assert np.isfinite(y["S1"]) and y["S1"] - x["S1"] == pytest.approx(y["S0"] - x["S0"])  # both at the 95th percentile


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
    assert phrase(s.loc["C9"], "ep8", "cn") == "多年平均扣非盈利水平的市盈率低（PE 20.0）"


def test_long_run_normal_profit_is_scaled_to_todays_assets():
    # a company that doubled its assets (an acquisition paid in shares) at a steady 10% ROA: the average of the amounts
    # (Graham's, stage 16) judged today's company on the smaller one's profit; Damodaran's scaled average doesn't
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


def rated(n: int = 100) -> pd.DataFrame:
    """n names scored 0..1 by position (the last is the best), all among the largest, 6 sectors, volatility rising
    with the position modulo 7."""
    x = np.linspace(0, 1, n)
    df = universe(n).assign(score=x, f_value=x, f_quality=x, f_momentum=x, mcap_rank=np.arange(n, 0, -1), distress=0.0,
                            sta=0.0)
    return df.assign(sector=[f"s{k % 6}" for k in range(n)], vol_1y=[0.10 + (k % 7) / 100 for k in range(n)])


def test_hold_is_the_steadiest_prices_in_the_middle_fifth_of_the_score(monkeypatch):
    monkeypatch.setitem(CONFIG["lists"], "largest", 400)
    df = rated()
    df.loc["C55", "vol_1y"] = 0.01  # the steadiest of all, in the middle fifth: first
    df.loc["C99", "vol_1y"] = 0.001  # steadier still, but the top score: a Buy, not a Hold
    df.loc["C10", "vol_1y"] = 0.001  # the bottom of the score: not a Hold either
    h = lists.holds(df, 6, pd.Index(["C99"]))
    middle = ranked(df).index[40:60]  # from the top: the 41st to the 60th of 100
    assert set(h.index) <= set(middle) and h.index[0] == "C55"
    assert h["vol_1y"].is_monotonic_increasing and h["sector"].value_counts().max() <= 2  # steadiest first, 2 a sector
    assert h.loc["C55", "reason"] == "评分居中（全市场 100 只中第 45 名）；股价波动小（近一年年化 1%）"
    df.loc["C55", "distress"] = 9.0  # likely to fail: not expected to be stable (Quantitative Value's screen)
    df.loc["C56", "vol_1y"] = np.nan  # no volatility: dropped (rule 5)
    h = lists.holds(df, 6, pd.Index([]))
    assert "C55" not in h.index and "C56" not in h.index
    monkeypatch.setitem(CONFIG["lists"], "largest", 50)  # only the 50 largest: C50 and up here
    assert (lists.holds(df, 6, pd.Index([]))["mcap_rank"] <= 50).all()


def test_sell_is_expensive_low_quality_and_distressed_not_the_lowest_score(monkeypatch):
    monkeypatch.setitem(CONFIG["lists"], "largest", 90)  # C0..C9 are the 10 smallest: not rated
    s = lists.sells(rated(), 5)
    assert s.index.tolist() == ["C10", "C11", "C12", "C13", "C14"] and s["sector"].value_counts().max() <= 2
    df = rated()
    df.loc["C10", "f_momentum"] = 0.8  # value and quality as low, momentum B at its top: still a Sell
    df.loc["C11", ["f_value", "f_quality"]] = 0.9  # a washed-out price on a cheap, sound company: not a Sell
    df.loc["C11", "f_momentum"] = 0.0
    df.loc["C12", "f_momentum"] = 0.81  # momentum's top fifth (grade A): not a Sell, however expensive and poor
    df.loc["C25", "distress"] = 9.0  # the likeliest to fail (safety 0), value and quality a quarter up: first
    s = lists.sells(df, 5)
    assert s.index[0] == "C25" and "C10" in s.index and "C11" not in s.index and "C12" not in s.index
    assert "C12" not in lists.sells(df, 5, current=pd.Index(["C12"])).index  # a protection, not a rank: not buffered
    fin = df.assign(distress=df["distress"].mask(df.index == "C25"))  # the financial sector has no failure logit
    assert lists.junk(fin)["C25"] == pytest.approx((df.loc["C25", "f_value"] * 2 + 0.5) / 3)
    s = lists.sells(df, 5, out=pd.Index(["C25"]))  # a buy or its bench isn't rated Sell too
    assert "C25" not in s.index and len(s) == 5


def test_the_sell_and_hold_buffer_counts_places_after_the_sector_cap(monkeypatch):
    """Where the cap of 2 a sector binds, the list's last places lie past raw rank 12: the buffer counts the capped
    order (the first 8 capped names, then current names within the first 12 capped)."""
    monkeypatch.setitem(CONFIG["lists"], "middle", [0.0, 1.0])
    x = np.linspace(0, 1, 30)  # C0 the most expensive and lowest quality; C2-C5 are sector x's third to sixth
    df = universe(30).assign(score=x, f_value=x, f_quality=x, f_momentum=0.5, distress=0.0, sta=0.0,
                             mcap_rank=np.arange(1, 31),
                             sector=["x"] * 6 + [f"y{k}" for k in range(24)], vol_1y=0.1 + x)
    capped = ["C0", "C1"] + [f"C{k}" for k in range(6, 30)]  # C14 is the capped 11th (raw 15th), C16 the 13th
    assert lists.sells(df, 10).index.tolist() == capped[:10]
    kept = lists.sells(df, 10, current=pd.Index(["C14", "C16"])).index.tolist()
    assert kept == capped[:8] + ["C14", "C12"] and "C16" not in kept  # within 12 capped: kept; the 13th: not
    held = lists.holds(df, 10, pd.Index([]), pd.Index(["C14"]))  # the steadiest first: the same order here
    assert held.index[:10].tolist() == capped[:8] + ["C14", "C12"] and len(held) == 15  # and the bench of 5


def test_hk_hold_and_sell_come_from_buys_band_cn_and_us_from_the_400_largest(monkeypatch):
    monkeypatch.setitem(CONFIG["lists"], "small_share", {"hk": 0.05})
    monkeypatch.setitem(CONFIG["lists"], "largest", 3)
    value = [50.0, 20, 10, 5, 4, 3, 2, 2, 1, 1, 1, 1]  # the top 95%: V0-V7 (V7 starts at 94); 8 × 1.2: within 10th
    df = pd.DataFrame({"float_value": value, "mcap_rank": range(1, 13)}, index=[f"V{k}" for k in range(12)])
    assert lists.biggest(df, "hk", pd.Index([])).tolist() == [True] * 8 + [False] * 4
    assert lists.biggest(df, "hk", pd.Index(["V9", "V10"]))[["V9", "V10"]].tolist() == [True, False]
    us = lists.biggest(df, "us", pd.Index(["V3", "V4"]))  # the count: 3, a current name within ceil(3.6) = 4
    assert us.tolist() == [True] * 4 + [False] * 8


def test_the_buffer_keeps_a_current_name_until_it_falls_past_120_percent_of_the_cut():
    order = pd.Index([f"N{k}" for k in range(20)])
    b = lists.buffered(order, pd.Index(["N10", "N12"]), 10)  # new names in the top 8 first, current ones in the top 12
    assert b[:10].tolist() == [f"N{k}" for k in range(8)] + ["N10", "N8"] and "N12" not in b[:10]
    assert lists.buffered(order, pd.Index(["N1"]), 1)[0] == "N1"  # one place: the current name stays while second
    assert lists.buffered(order, pd.Index(["N2"]), 1)[0] == "N0"  # third: it goes
    assert lists.buffered(order, pd.Index([]), 3).equals(order)  # nothing rated before: the order as it is


def test_a_current_hold_stays_in_a_band_widened_by_the_buffer(monkeypatch):
    monkeypatch.setitem(CONFIG["lists"], "largest", 400)
    df = rated()
    df.loc["C62", "vol_1y"] = 0.001  # the steadiest, at the 37th percentile from the top: outside the middle fifth
    assert "C62" not in lists.holds(df, 6, pd.Index([])).index
    assert lists.holds(df, 6, pd.Index([]), pd.Index(["C62"])).index[0] == "C62"  # rated Hold before: within 36%-64%
    df.loc["C66", "vol_1y"] = 0.001  # the 34th percentile: past the widened band, even when rated before
    assert "C66" not in lists.holds(df, 6, pd.Index([]), pd.Index(["C66"])).index


def test_the_previous_ratings_are_the_newest_earlier_reports(tmp_path, monkeypatch):
    log = pd.DataFrame({"date": ["2026-10-22", "2026-10-23", "2026-10-23", "2026-10-23", "2026-10-23", "2026-10-24"],
                        "market": ["cn", "cn", "cn", "cn", "us", "cn"],
                        "bucket": ["buy", "buy", "removed", "sell", "buy", "buy"],
                        "ticker": ["000001", "600519", "000002", "000003", "AAPL", "000004"]})
    log.to_csv(tmp_path / "picks.csv", index=False)
    monkeypatch.setattr(lists, "PICKS", tmp_path / "picks.csv")
    got = lists.rated("cn", DAY)  # before 2026-10-24, the newest: 10-23's; the review's removal isn't a rating
    assert got["buy"].tolist() == ["600519"] and got["sell"].tolist() == ["000003"] and got["hold"].empty
    assert lists.rated("hk", DAY)["buy"].empty and lists.rated("cn", date(2026, 10, 1))["buy"].empty


def test_the_ratings_leave_out_the_holdings_check():
    """No portfolio enters the lists (2026-11-02): no holdings file, no holding rows, no `hold` command."""
    assert not any(hasattr(lists, x) for x in ("held", "check", "recorded", "cycle", "HOLDINGS", "hold"))
    out = lists.build(rated().assign(lot=100, period="2026-06-30"), "cn", DAY)
    assert set(out["list"]) <= {"buy", "next", "hold", "hold_next", "sell", "veto"}
    assert (out["list"] == "hold").sum() == 10 and (out["list"] == "sell").sum() == 10
    assert set(out.loc[out["list"] == "hold", "code"]).isdisjoint(out.loc[out["list"] == "buy", "code"])
    assert (out["recheck"] == "2027-10-24").all()  # every rating's horizon: 12 months


def test_key_risk_names_a_loss_heavy_debt_or_a_big_fall_first():
    df = universe(np_ttm=[-1.0] + [1.0] * 9, ret_6m=[0.0, -0.4] + [0.0] * 8, debt_ratio=[0.5, 0.5, 0.75] + [0.3] * 7)
    s = score(df, "hk")
    assert s.loc["C0", "risk"] == "近 12 个月亏损"
    assert s.loc["C1", "risk"] == "近 6 个月下跌 40%" and s.loc["C2", "risk"] == "负债率 75%"
    assert s.loc["C9", "risk"] == "无明显短板" and s.loc["C3", "risk"].startswith("最弱一项：")


def test_a_reason_reads_well_and_a_weakness_reads_badly():
    s = score(universe(mom_12_1=np.linspace(-0.5, -0.05, 10)), "hk")  # C9 is best on everything but still fell 5%
    assert "走弱" not in s.loc["C9", "why"]  # its best percentile, but not a reason to buy
    assert s.loc["C9", "risk"] == "最弱一项：近一年股价走弱（-5%）"  # the one figure that reads badly


def test_words_follow_the_figure_not_the_rank():
    s = score(universe(mom_12_1=[-0.1] + [-0.2] * 9), "hk")  # C0's best component is momentum, still a fall
    assert s.loc["C0", "why"].startswith("近一年股价走弱（-10%）")
    assert s.loc["C0", "weak"].startswith("市净率高（PB 10.00）")  # its worst ratios, worded as such


def ratings_of(out: pd.DataFrame) -> dict[str, pd.Index]:
    return {k: pd.Index(out.loc[out["list"] == k, "code"]) for k in ("buy", "hold", "sell")}


def test_between_reviews_the_names_stand_and_only_prices_and_removals_change():
    """The review calendar (stage 18): the month's first report rates; later builds keep its names at today's prices,
    a Buy that leaves the data is replaced by the next of the review's bench (stage 51: in order, no sector places), a
    Sell isn't replaced."""
    top = rated().sort_values("score", ascending=False).index[:13]
    chosen = pd.DataFrame({"case": "moat", "strength": np.linspace(1, 0.5, 13), "case_line": "护城河，价格合理：测试"}, index=top)
    review = lists.build(rated().assign(lot=100, period="2026-06-30"), "cn", DAY, chosen=chosen)
    buys = review[review["list"] == "buy"]
    assert buys["code"].tolist() == top[:10].tolist() and buys["case_line"].eq("护城河，价格合理：测试").all()
    assert review.loc[review["list"] == "next", "code"].tolist() == top[10:].tolist()
    assert (review["rated"] == DAY.isoformat()).all()
    cur = ratings_of(review)
    buy, sell = cur["buy"][0], cur["sell"][0]
    later = rated().assign(lot=100, period="2026-06-30", price=12.0)
    later["score"] = later["score"].to_numpy()[::-1]  # the score turned upside down: at a review every list would change
    later = later.drop([buy, sell])
    out = lists.build(later, "cn", date(2026, 10, 28), cur, review)
    now = ratings_of(out)
    assert set(now["buy"]) == set(cur["buy"]) - {buy} | {top[10]} and set(now["hold"]) == set(cur["hold"])
    assert set(now["sell"]) == set(cur["sell"]) - {sell} and len(now["sell"]) == 9
    assert (out.loc[out["list"] != "veto", "price"] == 12.0).all() and (out["rated"] == DAY.isoformat()).all()
    assert (out["recheck"] == "2027-10-24").all() and "weight" not in out  # no amounts


def test_the_review_is_the_months_first_report(tmp_path, monkeypatch):
    pd.DataFrame({"date": ["2026-10-30", "2026-11-02"], "market": "cn", "bucket": "buy",
                  "ticker": "600519"}).to_csv(tmp_path / "picks.csv", index=False)
    (tmp_path / "2026-11-02").mkdir()
    rows = pd.DataFrame({"list": ["buy"], "code": ["600519"], "rated": ["2026-11-02"], "case": ["moat"]})
    rows.to_csv(tmp_path / "2026-11-02" / "cn_lists.csv", index=False)
    monkeypatch.setattr(lists, "PICKS", tmp_path / "picks.csv")
    monkeypatch.setattr(lists, "REPORTS", tmp_path)
    assert lists.standing("cn", date(2026, 11, 9))["code"].tolist() == ["600519"]  # November's report rated: it stands
    assert lists.standing("cn", date(2026, 11, 2)) is None  # the month's first report is the review
    rows.drop(columns="case").to_csv(tmp_path / "2026-11-02" / "cn_lists.csv", index=False)
    assert lists.standing("cn", date(2026, 11, 9)) is None  # lists from before stage 51's Buy: reviewed
    assert lists.standing("cn", date(2026, 12, 1)) is None and lists.standing("us", date(2026, 11, 9)) is None
    rows.drop(columns="rated").to_csv(tmp_path / "2026-11-02" / "cn_lists.csv", index=False)
    assert lists.standing("cn", date(2026, 11, 9)) is None  # lists from before the calendar: reviewed, not guessed


def test_a_sell_cards_reasons_leave_out_the_fall_in_price(monkeypatch):
    monkeypatch.setitem(CONFIG["lists"], "largest", 400)
    s = score(universe(20, ret_6m=-0.5, np_ttm=[-1.0] * 2 + [1.0] * 18), "hk").assign(distress=0.0, mcap_rank=range(1, 21))
    sell = lists.sells(s, 4, market="hk")
    assert len(sell) and not sell["risk"].str.contains("下跌|走弱").any() and sell["risk"].str.contains("亏损").any()


def test_cn_sell_is_low_ep_and_a_trading_surge_without_quality_or_distress(monkeypatch):
    """CN's Sell (stage 29): the mean of E/P's percentile and 1 - abnormal turnover's, both across the scored market,
    whatever the sector; quality and the failure logit don't count, a missing turnover sits at the middle; the card names each part
    that reads as a reason, and no failure line."""
    monkeypatch.setitem(CONFIG["lists"], "largest", 400)
    df = rated(20).assign(c_ep=np.linspace(-0.05, 0.14, 20))  # E/P rises with the position
    df["abturn"] = np.linspace(1.0, 2.9, 20)[::-1]  # the surge falls with the position: C0 the strongest
    key = lists.junk(df, "cn")  # C0-C5 make no profit and have no normal year: tied at the bottom (stage 43)
    assert key["C0"] == pytest.approx((3.5 / 20 + (1 - 1.0)) / 2) and key.is_monotonic_increasing
    df.loc["C0", ["f_quality", "distress"]] = [1.0, -99.0]  # sound and safe: still the first CN Sell
    assert lists.sells(df, 3, market="cn").index[0] == "C0" and lists.junk(df, "cn")["C0"] == key["C0"]
    assert lists.junk(df.assign(abturn=np.nan), "cn")["C0"] == pytest.approx((3.5 / 20 + 0.5) / 2)  # turnover missing: the middle
    assert lists.junk(df.assign(c_ep=np.nan), "cn")["C0"] == pytest.approx(0.25)
    # a cheap sector's dearest stock (a bank at PE 8) isn't dear: the peers' ranking (p_ep) isn't read
    bank = df.assign(c_ep=[0.125] * 2 + [0.02] * 18, p_ep=[0.0] * 2 + [1.0] * 18, abturn=1.0)
    assert lists.junk(bank, "cn")["C0"] > lists.junk(bank, "cn")["C5"]
    s = score(universe(20, ret_6m=-0.5, np_ttm=[-1.0] * 2 + [1.0] * 18), "cn").assign(
        distress=9.0, mcap_rank=range(1, 21), abturn=np.linspace(3.0, 0.5, 20))
    sell = lists.sells(s, 4, market="cn")
    assert (sell["reason"] == "").all() and sell["weak"].equals(sell["risk"])
    assert sell.loc["C0", "weak"] == "近 12 个月扣非亏损，没有足够年份的利润算正常年份，全市场一般 PE 100.0；近一个月换手率是过去一年平均的 3.0 倍（全市场一般 1.8 倍）"
    assert lists.ep_words(0.01, 0.04) == "扣非市盈率在全市场偏高（PE 100.0，全市场一般 PE 25.0）"
    assert not sell["weak"].str.contains("负债|下跌|综合风险").any()


def test_cn_sell_reads_a_loss_on_its_normal_year_and_every_other_loss_alike(monkeypatch):
    """Stage 43 (c): a loss-maker's E/P is its normal year's profit over the value (c_ep8), so a cyclical's trough-year
    loss with a profitable normal year ranks by that, not as the dearest stock; a loss in a loss-making normal year (or
    none) sits at the bottom, a deeper loss not below a shallower one (it is cheaper on sales and book, not dearer)."""
    monkeypatch.setitem(CONFIG["lists"], "largest", 400)
    df = rated(20).assign(c_ep=np.linspace(0.01, 0.20, 20), c_ep8=np.linspace(0.01, 0.20, 20), abturn=1.0)
    df.loc["C10", ["c_ep", "c_ep8"]] = [-0.30, 0.12]  # a hog producer's trough year: cheap on its normal year
    df.loc["C11", ["c_ep", "c_ep8"]] = [-0.30, -0.02]  # a deep loss in a loss-making normal year
    df.loc["C12", ["c_ep", "c_ep8"]] = [-0.01, -0.05]  # a shallow one
    df.loc["C13", ["c_ep", "c_ep8"]] = [-0.02, np.nan]  # no normal year
    ep = lists.cn_ep(df)
    assert ep["C10"] == 0.12 and ep[["C11", "C12", "C13"]].eq(0).all()
    key = lists.junk(df, "cn")
    assert key["C11"] == key["C12"] == key["C13"] < key["C0"] < key["C10"]  # the losses alike, below every profit
    assert {"C11", "C12", "C13"} <= set(lists.sells(df, 3, market="cn").index) and "C10" not in lists.sells(df, 5, market="cn").index
    assert lists.junk(df.assign(c_ep=np.nan), "cn").eq((0.5 + 1 - 10.5 / 20) / 2).all()  # E/P missing: the middle, not a loss
    assert lists.ep_words(-0.3, 0.05, 0.12) == "近 12 个月扣非亏损，按正常年份利润 PE 8.3，全市场一般 PE 20.0"
    assert lists.ep_words(-0.3, 0.05, -0.02) == "近 12 个月扣非亏损，正常年份也亏损，全市场一般 PE 20.0"


def test_abnormal_turnover_is_the_months_share_turnover_over_the_years():
    days = pd.bdate_range("2025-11-03", "2026-11-27").strftime("%Y-%m-%d")
    late = days > "2026-10-28"
    vol = np.where(late, 300.0, 100.0)  # the last month trades three times the year's usual
    p = pd.DataFrame({"date": np.tile(days, 3), "code": np.repeat(["A", "B", "D"], len(days)), "close": 1.0,
                      "prev_close": 1.0, "volume": np.concatenate([vol, np.full(len(days), 50.0), vol])})
    p.loc[(p["code"] == "B") & (p["date"] > "2026-11-10"), "volume"] = 0  # B suspended for most of the month
    free = p[["date", "code"]].assign(free_shares=1000.0)
    free.loc[(free["code"] == "D") & free["date"].isin(days[late]), "free_shares"] = 3000.0  # D: a lock-up ends
    r = uni.abnormal_turnover(p, free, ["A", "B", "C", "D"])
    year = days[days > "2025-11-27"]
    month = (year > "2026-10-28").sum()
    assert r["A"] == pytest.approx(300 / ((300 * month + 100 * (len(year) - month)) / len(year)))
    assert r["D"] == pytest.approx(1.0)  # three times the volume on three times the shares: no surge
    assert np.isnan(r["B"]) and np.isnan(r["C"])  # under 10 days traded in the month; no prices

def test_abnormal_turnover_on_a_saved_sample_reads_the_days_tradable_shares():
    """西安奕材's lock-up ended on 2026-10-28 (tradable A shares 269 million → 3.1 billion): its volume tripled while its
    share turnover fell. Real 通达信 volume and Eastmoney's tradable shares give Baostock's own turnover ratio."""
    x = pd.read_csv(Path(__file__).parent / "data" / "cn_turnover_sample.csv", dtype={"code": str, "date": str})
    prices = x[["date", "code", "volume"]].assign(close=1.0, prev_close=1.0)
    r = uni.abnormal_turnover(prices, x[["date", "code", "free_shares"]], ["688783", "600519"])
    year = x[x["date"] > "2025-11-27"]
    ratio = lambda c, col: (year.loc[(year["code"] == c) & (year["date"] > "2026-10-28"), col].mean()
                            / year.loc[year["code"] == c, col].mean())
    for code in ("688783", "600519"):
        assert r[code] == pytest.approx(ratio(code, "turn"), rel=1e-3)  # Baostock's turn, an independent source
    assert r["688783"] == pytest.approx(0.27, abs=0.01) and ratio("688783", "volume") > 2.9  # not a surge
