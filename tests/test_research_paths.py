"""Stages 25 and 38: a company valued over comparable companies' revenue paths, and what the price needs."""

from datetime import date

import numpy as np
import pytest

from stockreport.research import comparables as cp
from stockreport.research import compare, rating, value



def facts(revenue: float = 100.0) -> dict:
    return {"market": "us", "valuation": {"ttm": {"revenue": revenue}, "book_common": 80.0, "balance": {"period": "2026-06-30"}},
            "latest": {"period": "2026-06-30"}, "history": [], "summary": {}}


K = {"wacc": 0.08, "stable_wacc": 0.08, "tax_effective": 0.2, "tax_marginal": 0.25, "g": 0.03, "debt": 10.0, "minority": 0.0,
     "cash": 30.0, "nonop": 0.0, "pref": 0.0, "shares": 10.0, "fx": 1.0}
PATH = {"growth": [0.1] * 10, "margin": [0.2] * 10, "target_margin": 0.2, "fixed_years": 0}


def comparable(growth: list[list[float]], failed=None, **more) -> dict:
    """growth.group's shape on these paths, each with the same weight (tests/test_research_growth.py has the weights);
    their mean at PATH's growth, so centring them on the company's path (comparables.filled) leaves them as they are."""
    n = len(growth)
    return {"market": "us", "growth": np.array(growth), "failed": np.array(failed or [False] * n), "weight": np.full(n, 1 / n),
            "firms": n, "windows": n, "effective": float(n), "thin": True, "smallest": 0.5, "largest": 2.0, "larger": 1, "years": 10,
            "starts": (2010, 2015), "failed_share": 0.0, "limit": 9.0, "limited": 0.0, "central": [0.1] * 10} | more


def part(c: dict, step: float = 0.0, share: float = 1.0, path: dict = PATH) -> dict:
    return {"share": share, "path": path, "s2c": 2.0, "step": step, "group": c}


def test_the_mean_over_paths_is_above_the_median_path_and_a_failure_takes_the_distress_value():
    f, rows = facts(), [[0.0] * 10, [0.1] * 10, [0.3] * 10]
    one = value.dcf_value(f, K, PATH, 2.0, [], g_term=0.03)[0]
    s = cp.spread(f, K, [part(comparable(rows))], [], 0.03)
    assert s["median"] == pytest.approx(one) and s["mean"] > one and s["p25"] < one < s["p75"]  # value is convex in growth
    bad = cp.spread(f, K, [part(comparable(rows, [False, False, True]))], [], 0.03)
    assert cp.distress(f, K) == pytest.approx((0.25 * 60 + 30 - 10) / 10)  # a quarter of book operating assets, cash, less debt
    assert bad["mean"] == pytest.approx((s["p25"] + one + cp.distress(f, K)) / 3)
    # the part of the mean from the top 10% of the paths: here the fast one's, a tenth of the weight of its third
    assert s["top_part"] == pytest.approx(0.1 * s["p75"] / s["mean"])
    assert cp.top_part(np.array([1.0, 1.0, 8.0]), np.array([0.45, 0.5, 0.05])) == pytest.approx((8 * 0.05 + 1 * 0.05) / 1.35)
    assert cp.top_part(np.zeros(2), np.full(2, 0.5)) is None


def test_the_margin_spread_widens_the_range_and_consensus_years_stay_fixed():
    f, c = facts(), comparable([[0.09] * 10, [0.11] * 10])
    a, b = cp.spread(f, K, [part(c)], [], 0.03), cp.spread(f, K, [part(c, 0.05)], [], 0.03)
    assert b["p75"] - b["p25"] > a["p75"] - a["p25"] and b["mean"] == pytest.approx(a["mean"])  # value is linear in margin
    assert cp.spread(f, K, [part(c, 0.05)], [], 0.03, -0.01)["mean"] > b["mean"]  # the sensitivity grid's cost of capital
    # the paths start where the forecast ends: after two consensus years, a window's first year is the third
    row = np.array([0.31, 0.32, 0.33, 0.34, 0.35, 0.36, 0.37, 0.38, 0.39, 0.40])
    c = {"central": [0.1] * 10}
    assert cp.filled(row, [0.5, 0.4] + [0.1] * 8, 2, c) == pytest.approx([0.5, 0.4, *row[:8]])
    short = np.array([0.3] * 7 + [np.nan] * 3)
    assert cp.filled(short, [0.5] + [0.1] * 9, 1, c) == pytest.approx([0.5] + [0.3] * 7 + [0.1] * 2)  # past its data: the company's own


def test_the_paths_are_centred_on_the_companys_forecast_and_held_to_the_limits():
    # stage 47: two windows, flat and +20% a year (their mean revenue's growth by year is `central`); on a company whose
    # own path fades from 30% (value.growth_path), each keeps its distance from the mean, so the mean of the two is the
    # company's path; and no path passes the limits (the largest multiple of revenue by year)
    rows = np.array([[0.0] * 10, [0.2] * 10])
    mean = (1 + 1.2 ** np.arange(1, 11)) / 2
    central = list(mean / np.concatenate([[1.0], mean[:-1]]) - 1)
    base = [0.3 - 0.027 * t for t in range(10)]
    c = {"central": central}
    paths = [np.cumprod([1 + g for g in cp.filled(r, base, 0, c)]) for r in rows]
    assert (paths[0] + paths[1]) / 2 == pytest.approx(np.cumprod([1 + g for g in base]))
    held = cp.filled(rows[1], base, 0, c | {"most": [1.5] * 10})
    assert np.cumprod([1 + g for g in held]).max() == pytest.approx(1.5)


def test_a_turning_cyclical_is_the_two_values_by_their_shares():
    f, slow, fast = facts(), comparable([[0.0] * 10, [0.02] * 10]), comparable([[0.2] * 10, [0.3] * 10])
    rich = PATH | {"margin": [0.3] * 10}
    alone = [cp.spread(f, K, [part(slow)], [], 0.03), cp.spread(f, K, [part(fast, path=rich)], [], 0.03)]
    both = lambda w: cp.spread(f, K, [part(slow, share=1 - w), part(fast, share=w, path=rich)], [], 0.03)
    for w in (0.02, 0.3, 0.98):
        x = both(w)
        assert x["mean"] == pytest.approx((1 - w) * alone[0]["mean"] + w * alone[1]["mean"])
        assert x["growing"]["share"] == w and x["growing"]["normal"] == pytest.approx(alone[0]["mean"])
    assert both(0.3)["p25"] < alone[1]["p25"] and both(0.3)["p75"] > alone[0]["p75"]  # every outcome of both counts
    assert "growing" not in alone[0]


def test_what_the_price_needs_and_who_got_there():
    f = facts()
    d = {"path": PATH, "sales_to_capital": 2.0, "moat": {"ronic": []}, "g": 0.03}
    mult = 5.0
    g = mult ** (1 / 10) - 1
    price = value.dcf_value(f, K, PATH | {"growth": [g] * 10}, 2.0, [], g_term=0.03)[0]
    c = {"growth": np.array([[g + 0.02] * 10, [0.0] * 10, [g + 0.05] * 10, [g + 0.05] * 10]), "failed": np.array([False, False, False, True]),
         "weight": np.full(4, 0.25), "central": [0.1] * 10}  # their mean at the path's growth: as they are
    rows = cp.needs(f, K, d, price, c)
    assert rows[0]["margin"] == pytest.approx(0.2) and rows[0]["multiple"] == pytest.approx(mult, abs=1e-2)
    assert rows[0]["share"] == pytest.approx(0.5)  # two of four got there; the failed one doesn't count
    assert rows[1]["multiple"] < rows[0]["multiple"] and rows[2]["multiple"] < rows[1]["multiple"]  # a higher margin needs less
    poor = cp.needs(f, K, d | {"sales_to_capital": 0.2}, price * 3, c)  # new capital earns 3% against an 8% cost
    assert poor[0]["multiple"] is None and poor[0]["share"] is None


def one_year_deal(eps: dict | None = None, cagr: float = -0.18, revenue: float = 739.0) -> dict:
    return {"market": "hk", "kind": "general", "name": "X-B", "damodaran": {"industry": "Drugs (Biotechnology)", "sector": "Health Care"},
            "summary": {"rev_cagr_3y": cagr, "rev_cagr_5y": -0.3}, "consensus": {"eps": eps or {}},
            "valuation": {"ttm": {"revenue": revenue, "ebit": 491.0}},
            "history": [{"period": f"{y}-12-31", "revenue": r, "ebit_margin": -2.0} for y, r in zip(range(2021, 2026), (153.0, 96.0, 64.0, 156.0, 54.0))]}


def test_a_one_year_deal_is_not_read_as_a_business(monkeypatch):
    monkeypatch.setattr(value.sheet, "ebit", lambda m, t: t["ebit"])
    f = one_year_deal({"2026": 0.6, "2027": -0.02})  # its analysts see the profit gone by their last year
    assert value.one_off(f) == {"revenue": 64.0, "margin": -2.0}
    assert value.kind_of(f, {"ebit": 491.0}, 0.067)[0] == "pre_revenue"  # a normal year's costs are over twice its revenue
    milder = f | {"history": [x | {"ebit_margin": -0.4} for x in f["history"]]}
    assert value.kind_of(milder, {"ebit": 491.0}, 0.067)[0] == "loss_making"
    assert value.one_off(one_year_deal({"2026": 0.6, "2027": 0.7})) is None  # analysts expect it to last
    assert value.one_off(one_year_deal(cagr=0.8)) is None  # a company whose revenue was growing into it
    assert value.one_off(one_year_deal(revenue=150.0)) is None  # not out of line with its years
    k = {"ebit": 491.0, "base_growth": 0.05, "mature_margin": 0.2, "ind_margin": 0.1, "growth_shares": [0.1] * 5, "trend_shares": [0.1] * 5}
    p = value.paths(f, k, "loss_making", {"eps": [0.6, -0.02], "revenue": [766.0, 313.0]}, 0.03)
    assert p["revenue0"] == 64.0 and p["margin"][0] == -2.0 and p["fixed_years"] == 0 and p["margin"][4] == pytest.approx(0.2)


def test_an_a_and_h_issuer_settles_on_one_peer_margin(monkeypatch):
    a = {"market": "cn", "kind": "general", "code": "688180"}
    h = {"market": "hk", "kind": "general", "code": "01877"}
    groups = {"cn": {"mature_margin": None, "peers": 0}, "hk": {"mature_margin": 0.243, "peers": 10}}
    monkeypatch.setattr(rating.peers, "mature", lambda x, today: groups[x["market"]])
    monkeypatch.setattr(rating, "other_lines", lambda x, today: [({"market": "hk"}, h)] if x is a else [({"market": "cn"}, a)])
    today = date(2026, 11, 23)
    assert rating.shared_peers(a, today)["mature_margin"] == 0.243 and rating.shared_peers(h, today)["mature_margin"] == 0.243
    groups["cn"] = {"mature_margin": 0.18, "peers": 10}  # both have them: the A line's, for both
    assert rating.shared_peers(a, today)["mature_margin"] == 0.18 and rating.shared_peers(h, today)["mature_margin"] == 0.18


def test_an_a_and_h_issuer_is_valued_on_the_a_markets_paths(monkeypatch):
    sheet = lambda market: {"market": market, "history": [], "summary": {}, "latest": {"revenue": 12.0, "revenue_prior": 10.0},
                            "valuation": {"report_currency": "CNY", "ttm": {"revenue": 700.0}}}
    a, h, seen = sheet("cn"), sheet("hk"), []
    monkeypatch.setattr(rating.growth, "group", lambda m, rev, g, n, usd: seen.append((m, round(rev), round(g, 2), n, round(usd))))
    monkeypatch.setattr(rating.yahoo, "load_fx", lambda: {"CNY": 7.0, "USD": 1.0})
    monkeypatch.setattr(rating, "other_lines", lambda x, today: [({"market": "hk"}, h)] if x is a else [({"market": "cn"}, a)])
    today, cons = date(2026, 11, 23), {"eps": [1.0], "revenue": [770.0]}
    for x in (a, h):
        out = rating.path_groups(x, {}, "ordinary", cons, today)
        assert set(out) == {"main", "today"}
    monkeypatch.setattr(rating, "other_lines", lambda x, today: [])
    rating.path_groups(h, {}, "ordinary", cons, today)  # Hong Kong only: its own market's
    # from where its forecast ends, at that year's growth; and from today at its latest trend, for the base rates
    assert seen == [("cn", 770, 0.1, 1, 110), ("cn", 700, 0.2, 0, 100)] * 2 + [("hk", 770, 0.1, 1, 110), ("hk", 700, 0.2, 0, 100)]
    assert rating.path_groups(h, {}, "bank", cons, today) == {}


def test_page_one_leads_with_what_the_price_needs():
    paths = {"market": "cn", "firms": 131, "effective": 100.0, "thin": False, "larger": 900, "years": 10, "starts": (2010, 2015),
             "failed_share": 0.02, "mean": 78.8, "median": 40.0, "p25": 22.7, "p75": 75.0, "top_part": 0.38, "limit": 30.0, "limited": 0.0}
    v = {"currency": "CNY", "market": "cn", "main": "dcf", "fair_value": 78.8, "fair_bear": 22.7, "fair_bull": 75.0,
         "methods": {"dcf": {"paths": paths, "path": {}, "target": 78.8}},
         "reverse": {"needs": [{"margin": 0.181, "multiple": 38.8, "share": 0.004}, {"margin": 0.272, "multiple": 19.5, "share": 0.027},
                               {"margin": 0.362, "multiple": 12.7, "share": 0.046}]}}
    need = compare.price_needs(v)
    assert need.startswith("现价需要") and "38.8 倍" in need and "12.7 倍" in need and "0.4%" in need and "19.5" not in need
    line = compare.path_value(v)
    assert "131 家" in line and "2010-2015 年起步" in line and "中位数 40.00元" in line and "占平均值的 38%" in line
    assert "拉到了中间一半之上" in line and "2012 年以后退市" in line and "不是独立样本" in line
    assert "这样规模的公司很少" not in line and "上限以内" not in line
    big = v | {"market": "us", "methods": {"dcf": {"path": {}, "target": 78.8, "paths": paths | {
        "market": "us", "thin": True, "firms": 20, "effective": 17.0, "larger": 3, "limited": 0.07, "limit": 2.6}}}}
    line = compare.path_value(big)  # a company larger than almost any: how few there are, and the limit
    assert "20 家" in line and "只相当于 17 家" in line and "只有 3 家" in line and "最多 2.6 倍" in line and "被收购" in line
    turning = paths | {"growing": {"share": 0.3}}
    assert "30% 按成长企业估值" in compare.path_value(v | {"methods": {"dcf": {"path": {}, "target": 78.8, "paths": turning}}})
    assert compare.path_quartiles(v | {"methods": {"dcf": {"paths": paths, "target": 157.6}}}) == (pytest.approx(45.4), pytest.approx(150.0))  # a year on
    assert compare.price_needs({"reverse": {"needs": [{"margin": 0.2, "multiple": None, "share": None}]}}) is None
