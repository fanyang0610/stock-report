"""Stage 40: what the market pays for companies like this one. The regression on accounts (its fit, outliers, missing
figures, measured groups), the closest companies' multiples, and which view each new figure is on."""

import math
from datetime import date

import numpy as np
import pandas as pd
import pytest

from stockreport.research import compare, rating, relative

TODAY = date(2026, 11, 30)


def market(n=240, seed=1, **change):
    """A made-up market: value = assets x exp(0.5 + 2 x profit over assets), plus noise, in two sectors."""
    rng = np.random.default_rng(seed)
    assets, profit = np.exp(rng.normal(10, 1.5, n)), rng.uniform(0.01, 0.15, n)
    mcap = assets * np.exp(0.5 + 2 * profit + rng.normal(0, 0.05, n))
    s = pd.DataFrame({"mcap": mcap, "total_assets": assets, "ey": profit * assets / mcap, "by": 0.5 * assets / mcap,
                      "ps": mcap / (0.8 * assets), "rev_growth": rng.uniform(-0.1, 0.3, n), "sector": np.where(np.arange(n) % 2, "A", "B"),
                      "industry": np.where(np.arange(n) % 4 < 2, "I", "J"), "home": False, "kind": "general", "price": 10.0,
                      "name": [f"N{i}" for i in range(n)], "snap_date": "2026-11-30", "fwd_growth": 0.1, "gross_margin": 0.4,
                      "revenue_ttm": 0.8 * assets, "ebit": 1.2 * profit * assets, "eps_ntm": 0.5, "eps_e1": 1.0, "eps_e2": 1.1, "eps_e3": 1.3,
                      "ev": mcap * 1.1,
                      "his_industry": "H"}, index=[f"C{i}" for i in range(n)])
    return s.assign(**change)


def company(**change):
    v = {"market_cap": 3e4, "market_cap_report": 3e4, "quote_currency": "USD", "report_currency": "USD", "fx_quote_to_report": 1.0,
         "shares": 100.0, "price": 10.0, "book_common": 5000.0, "eps_growth_consensus": 0.1,
         "ttm": {"revenue": 8000.0, "ni": 800.0}, "balance": {"pref": 0.0}, "own_history": {"pe": {}, "pb": {}}}
    f = {"code": "ME", "market": "us", "kind": "general", "valuation": v, "damodaran": {"country": "United States"}, "home": None,
         "history": [{"period": "2025-12-31", "assets": 9500.0, "equity": 4500.0, "ni": 700.0}], "peers": {"by": "sector", "group": "A"},
         "latest": {"revenue": 8000.0, "revenue_prior": 7600.0, "gp": 3200.0}, "listings": [], "other_listings": [],
         "consensus": {"eps": {}}, "summary": {}, "checks": {"income": {}}}
    return f | change


@pytest.fixture
def members(monkeypatch):
    """relative reads `frame["us"]` (or another market's) as the day's members."""
    frame = {"us": market()}
    monkeypatch.setattr(relative, "members", lambda m, today: frame[m])
    monkeypatch.setattr(relative.yahoo, "load_fx", lambda: {"USD": 1.0, "HKD": 7.8, "CNY": 7.0})
    return frame


def test_total_assets_are_the_reported_ones():
    # a company with minorities as large as its own holders (万科): book over (1 - debt ratio) would give half the assets
    s = pd.DataFrame({"mcap": [100.0] * 3, "total_assets": [400.0, 50.0, 80.0], "by": [1.0, -0.02, 0.0], "ey": [0.1, 0.05, 0.02],
                      "ps": [1.0, 2.0, 1.0], "rev_growth": [0.25, 0.0, -1.0], "debt_ratio": [0.5, 1.01, 0.3]}, index=list("abc"))
    z = relative.accounts(s)
    assert z.at["a", "assets"] == 4.0 and z.at["a", "prior"] == pytest.approx(0.8)
    assert z.at["b", "assets"] == 0.5  # near a zero equity the division would give 2 times its value
    assert math.isnan(z.at["c", "book"]) and math.isnan(z.at["c", "prior"])  # a book of exactly 0 is missing; sales up from nothing
    x, base = relative.explain(z, False)
    assert list(x.index) == ["a", "b"] == list(base.index)  # negative equity is a figure, a missing book isn't
    assert list(relative.explain(z, True)[0].index) == ["a"]  # on book, a financial needs a positive one


def test_total_assets_in_the_quote_currency(monkeypatch, tmp_path):
    monkeypatch.setattr(relative.yahoo, "load_fx", lambda: {"USD": 1.0, "HKD": 7.8, "CNY": 7.2})
    s = pd.DataFrame({"code": ["a", "b"], "assets": [72.0, 720.0]})
    assert relative.totals("hk", s).tolist() == pytest.approx([78.0, 780.0])  # Eastmoney's are CNY
    assert relative.totals("us", s).tolist() == [72.0, 720.0]
    pd.DataFrame({"code": ["a", "b"], "assets": [10.0, 20.0], "currency": ["CNY", "USD"]}).to_csv(tmp_path / "y.csv", index=False)
    monkeypatch.setattr(relative.yahoo, "gaps_path", lambda m: tmp_path / "y.csv")
    assert relative.totals("cn", s).tolist() == pytest.approx([10.0, 144.0])


def test_the_companys_assets_follow_its_latest_equity():
    assert relative.amounts(company())["assets"] == 9500 + 5000 - 4500  # what it owes is taken as unchanged
    negative = company(history=[{"period": "2025-12-31", "assets": 60.0, "equity": -2.0}])
    negative["valuation"] = negative["valuation"] | {"book_common": -0.5}
    assert relative.amounts(negative)["assets"] == pytest.approx(61.5)  # no division by a near-zero equity
    assert math.isnan(relative.amounts(company(history=[]))["assets"])
    loss = company()
    loss["valuation"] = loss["valuation"] | {"ttm": {"revenue": 8000.0, "ni": -300.0}}
    assert relative.amounts(loss)["loss"] == -300.0 and relative.amounts(loss)["gain"] == 0.0


def test_the_fit_finds_the_markets_rule_and_size_doesnt_enter():
    s = market()
    e = relative.gaps(s, False)
    assert len(e) == len(s) and e.abs().median() < 0.06  # the noise put in (5%)
    x, base = relative.explain(relative.accounts(s), False)
    m = relative.fit(x, -np.log(base), s["sector"], s["home"])
    assert m["sectors"] == ["A", "B"] and not m["home"]
    bigger = s.assign(mcap=s["mcap"] * 1000, total_assets=s["total_assets"] * 1000)  # two companies in one are worth both
    assert relative.gaps(bigger, False).to_numpy() == pytest.approx(e.to_numpy(), abs=1e-9)


def test_a_company_is_left_out_of_its_own_value():
    s = market()
    dear = s.copy()
    ratios = ["ey", "by"]
    dear.loc["C5", "mcap"] *= 3  # the same accounts at three times the price
    dear.loc["C5", ratios] /= 3
    dear.loc["C5", "ps"] *= 3
    a, b = relative.gaps(s, False, ["C5"])["C5"], relative.gaps(dear, False, ["C5"])["C5"]
    assert b - a == pytest.approx(-math.log(3), abs=1e-9)  # its value doesn't follow its own price


def test_an_outlier_is_held_to_the_members_range():
    s = market()
    wild = s.copy()
    wild.loc["C0", "ey"] = 500.0  # a profit 500 times its market value, a data error or a one-off
    a, b = relative.gaps(s, False).drop("C0"), relative.gaps(wild, False).drop("C0")
    assert (a - b).abs().max() < 0.05
    x, base = relative.explain(relative.accounts(wild), False)
    m = relative.fit(x, -np.log(base), s["sector"], s["home"])
    top = relative.predict(m, x.loc[["C0"]], s["sector"].loc[["C0"]], s["home"].loc[["C0"]]).iloc[0]
    capped = x.loc[["C0"]].assign(gain=m["high"]["gain"])
    assert top == pytest.approx(relative.predict(m, capped, s["sector"].loc[["C0"]], s["home"].loc[["C0"]]).iloc[0])


def test_few_lossmakers_still_have_their_own_level():
    s = market()
    s.loc[["C1", "C2"], "ey"] = -0.05  # under 5% of the members: a percentile would hold the 0/1 flag to 0
    x, base = relative.explain(relative.accounts(s), False)
    m = relative.fit(x, -np.log(base), s["sector"], s["home"])
    row = x.loc[["C1"]]
    flagged = relative.design(m, row, s["sector"].loc[["C1"]], s["home"].loc[["C1"]])
    assert flagged[0, 1 + list(x.columns).index("lossmaking")] == 1.0


def test_too_few_members_or_a_missing_figure_give_no_value():
    s = market(40)  # 9 coefficients need 90
    assert relative.gaps(s, False).empty
    s = market()
    s.loc["C3", "total_assets"], s.loc["C4", "ps"] = np.nan, np.nan
    assert not {"C3", "C4"} & set(relative.gaps(s, False).index)


def test_financials_are_valued_on_book_and_its_return():
    rng = np.random.default_rng(2)
    roe = rng.uniform(0.02, 0.2, 80)
    s = pd.DataFrame({"mcap": 100.0, "by": 1 / np.exp(-0.7 + 8 * roe), "ps": 5.0, "rev_growth": 0.0, "total_assets": np.nan,
                      "sector": "Banks", "home": np.arange(80) % 2 == 0}, index=[f"B{i}" for i in range(80)])
    s["ey"] = roe * s["by"]
    assert relative.gaps(s, True).abs().quantile(0.9) < 0.05  # no total assets needed; the highest returns are held back
    s.loc[s["home"], ["by", "ey"]] *= math.exp(0.5)  # the China-based half sells 40% lower at the same return
    assert relative.gaps(s, True).abs().median() < 0.02  # its own level (Hong Kong's homes, as stage 39's groups)


def test_the_limit_is_a_measured_group():
    assert [relative.size_group(r, False) for r in (1, 10, 11, 50, 51, 200, 201)] == ["1-10"] * 2 + ["11-50"] * 2 + ["51-200"] * 2 + ["201+"]
    assert relative.size_group(1, True) == "loss"
    assert not any("1-10" in groups for groups in relative.ERRORS.values())  # under 10 companies measured, in every market
    assert ("hk", True) not in relative.ERRORS and "loss" not in relative.ERRORS[("us", False)]  # too few, too wide
    assert set(relative.ERRORS) == set(relative.GROWTH)
    for groups in relative.ERRORS.values():
        for low, mid, high, n in groups.values():
            assert low < mid < high and n >= 10 and 0.8 <= math.exp(mid) <= 1.25


def test_the_regression_says_what_accounts_like_its_own_are_worth(members):
    got = relative.implied(company(), TODAY)
    s = members["us"]
    z = relative.amounts(company())
    assert got["group"] == relative.size_group(1 + int((s["mcap"] > 3e4).sum()), False)
    assert got["value"] == pytest.approx(z["assets"] * math.exp(0.5 + 2 * 800 / z["assets"]) / 100, rel=0.05)
    low, _, high, n = relative.ERRORS[("us", False)][got["group"]]
    assert (got["low"], got["high"]) == pytest.approx((got["value"] * math.exp(-high), got["value"] * math.exp(-low)))
    assert got["measured"] == n and got["members"] == len(s) and got["growth_fifth"] in range(1, 6)


@pytest.mark.parametrize("change, reason", [({"kind": "reit"}, "reit"), ({"history": []}, "accounts"), ({"peers": {}}, "accounts")])
def test_the_regression_says_why_it_cant_be_given(members, change, reason):
    assert relative.implied(company(**change), TODAY)["reason"] == reason


def test_an_unmeasured_group_or_too_few_members_have_no_value(members):
    big = company()
    big["valuation"] = big["valuation"] | {"market_cap": 1e15}
    got = relative.implied(big, TODAY)
    assert (got["group"], got["reason"]) == ("1-10", "error") and "value" not in got
    loss = company()
    loss["valuation"] = loss["valuation"] | {"ttm": {"revenue": 8000.0, "ni": -300.0}}
    assert relative.implied(loss, TODAY)["reason"] == "error"  # US loss-makers: too wide
    slow = company()  # a measured size, but a fifth of growth that isn't
    allowed = relative.GROWTH[("us", False)]
    relative.GROWTH[("us", False)] = allowed - {relative.implied(slow, TODAY)["growth_fifth"]}
    try:
        assert relative.implied(slow, TODAY)["reason"] == "error"
    finally:
        relative.GROWTH[("us", False)] = allowed
    assert "value" in relative.implied(slow, TODAY)
    members["us"] = market(80)
    small = company()
    small["valuation"] = small["valuation"] | {"market_cap": float(members["us"]["mcap"].nlargest(60).iloc[-1])}
    assert relative.implied(small, TODAY)["reason"] == "members"
    members["us"] = pd.DataFrame()
    assert relative.implied(company(), TODAY)["reason"] == "snapshot"


def test_no_line_of_the_company_is_in_its_own_value(members):
    # a China-based issuer's US line is compared with Hong Kong's members, without its own Hong Kong line
    members["hk"] = market()
    f = company(market="us", damodaran={"country": "China", "industry": "H"}, other_listings=[{"market": "hk", "code": "C7"}])
    where, s = relative.others(f, TODAY)
    assert where == "hk" and "C7" not in s.index and len(s) == 239
    only = f | {"other_listings": []}  # listed only in the US: by his industry
    assert relative.place(only, s, "hk", TODAY) == (s["industry"].mode().iloc[0], s["sector"].mode().iloc[0])
    assert "C7" in relative.others(company(), TODAY)[1].index  # the US's own C7 is another company


def test_a_us_line_is_classed_as_the_companys_hong_kong_one(members):
    members["hk"] = market()
    f = company(damodaran={"country": "China"}, other_listings=[{"market": "hk", "code": "C7"}])  # he doesn't class it
    where, s = relative.others(f, TODAY)
    assert relative.place(f, s, where, TODAY) == tuple(members["hk"].loc["C7", ["industry", "sector"]])
    assert relative.place(f | {"other_listings": []}, s, where, TODAY) == (None, None)


def pool(n=30):
    return pd.DataFrame({"name": [f"N{i}" for i in range(n)], "industry": "I", "growth": np.linspace(0, 0.29, n), "margin": 0.2,
                         "sales": 100.0, "yield": 1 / np.linspace(10, 39, n), "home": False, "sector": "A"}, index=[f"C{i}" for i in range(n)])


def test_the_closest_companies_are_near_in_business_growth_margin_and_size():
    g = pool()
    near = relative.closest(g, {"industry": "I", "growth": 0.10, "margin": 0.2, "sales": 100.0})
    assert len(near) == 10 and near["growth"].between(0.04, 0.16).all()
    g.loc["C10", "industry"] = "J"  # the nearest in growth, in another business
    near = relative.closest(g, {"industry": "I", "growth": 0.10, "margin": 0.2, "sales": 100.0})
    assert "C10" not in near.index[:5]
    sized = pool().assign(growth=0.1, sales=np.linspace(1, 30, 30))
    assert relative.closest(sized, {"industry": "I", "growth": 0.1, "margin": 0.2, "sales": 30.0})["sales"].min() >= 20
    margins = pool().assign(growth=0.1, margin=np.linspace(0.01, 0.3, 30))
    assert relative.closest(margins, {"industry": "I", "growth": 0.1, "margin": 0.3, "sales": 100.0})["margin"].min() >= 0.2


def test_a_missing_measure_isnt_counted_and_nine_companies_arent_ten():
    g = pool()
    g.loc[g.index[:15], "growth"] = np.nan
    me = {"industry": "I", "growth": 0.2, "margin": 0.2, "sales": 100.0}
    assert len(relative.closest(g, me)) == 10 and relative.closest(g, me)["growth"].notna().all()
    assert len(relative.closest(g, me | {"growth": None})) == 10  # the company has no forecast growth: the others decide
    assert relative.closest(g.iloc[-9:], me).empty


def test_a_multiple_is_on_one_basis_for_both_sides(members):
    f, k = company(), {"currency": "USD", "ebit": 1000.0}
    s = members["us"].assign(eps_ntm=0.5)  # 10 / 0.5: 20 times next year's earnings
    members["us"] = s
    forward = relative.multiple(f, k, {"ntm_eps": 9.0}, "pe", TODAY)
    assert forward["forward"] and forward["multiple"] == pytest.approx(20.0) and forward["count"] == len(forward["names"]) == 10
    trailing = relative.multiple(f, k, {"ntm_eps": None}, "pe", TODAY)
    chosen = s[s["name"].isin(trailing["names"])]
    assert not trailing["forward"] and trailing["multiple"] == pytest.approx((1 / chosen["ey"]).median())
    assert (chosen["sector"] == "A").all()
    assert relative.multiple(f, k, {"ntm_eps": -1.0}, "pe", TODAY) is None  # a forecast loss isn't last year's profit
    assert trailing["low"] <= trailing["multiple"] <= trailing["high"]


def test_ev_sales_is_forward_only_when_both_sides_have_forecasts(members, monkeypatch):
    f, k, s = company(), {"currency": "USD", "ebit": -10.0}, members["us"]
    monkeypatch.setattr(relative, "ahead", lambda m, today: s["revenue_ttm"] * 1.25)
    got = relative.multiple(f, k, {"ntm_revenue": 9000.0}, "evs", TODAY)
    chosen = s[s["name"].isin(got["names"])]
    assert got["forward"] and got["multiple"] == pytest.approx((chosen["ev"] / (chosen["revenue_ttm"] * 1.25)).median())
    monkeypatch.setattr(relative, "ahead", lambda m, today: pd.Series(dtype=float))  # no revenue forecasts for the members
    got = relative.multiple(f, k, {"ntm_revenue": 9000.0}, "evs", TODAY)
    chosen = s[s["name"].isin(got["names"])]
    assert not got["forward"] and got["multiple"] == pytest.approx((chosen["ev"] / chosen["revenue_ttm"]).median())


def test_in_hong_kong_the_other_home_joins_only_when_the_home_has_too_few(members):
    f = company(market="hk", code="00001", damodaran={"country": "China"})
    f["valuation"] = f["valuation"] | {"quote_currency": "HKD", "report_currency": "HKD"}
    k = {"currency": "HKD", "ebit": 1000.0}
    members["hk"] = market(home=np.arange(240) < 120)
    got = relative.multiple(f, k, {"ntm_eps": 9.0}, "pe", TODAY)
    assert got["home"] is True and members["hk"].set_index("name").loc[got["names"], "home"].all()
    members["hk"] = market(home=np.arange(240) < 10)  # five of them in its sector
    assert relative.multiple(f, k, {"ntm_eps": 9.0}, "pe", TODAY)["home"] is None


def test_growth_ahead_is_one_definition_on_both_sides(members):
    s = members["us"]
    ahead = lambda m: relative.measures(s, m, "pe", True)["growth"].iloc[0]
    assert ahead("us") == ahead("cn") == pytest.approx(1.3 ** 0.5 - 1) and ahead("hk") == pytest.approx(0.1)  # its 2 years
    f, k, cons = company(consensus={"eps": {"2026": 1.0, "2027": 1.1, "2028": 1.3, "2029": 9.0}}), {"currency": "USD", "ebit": 800.0}, {}
    mine = lambda f, m="us", forward=True, kind="pe": relative.own_measures(f, k, cons, m, kind, forward, TODAY, None)
    members["hk"] = s
    assert mine(f)["growth"] == pytest.approx(1.3 ** 0.5 - 1)  # the sheet's fourth year isn't counted
    assert mine(f, "hk")["growth"] == pytest.approx(0.1)
    assert mine(f | {"consensus": {"eps": {"2026": 1.0}}})["growth"] is None and mine(f | {"consensus": {"eps": {"2026": -1.0, "2027": 1.0, "2028": 2.0}}})["growth"] is None
    assert mine(f, forward=False)["growth"] == pytest.approx(8000 / 7600 - 1) and mine(f, kind="evs", forward=False)["margin"] == 0.4


def test_a_member_is_measured_by_its_own_row(members, monkeypatch):
    members["us"].loc["ME"] = members["us"].loc["C0"]
    members["us"].loc["ME", ["gross_margin", "revenue_ttm", "ebit", "rev_growth"]] = [0.7, 5000.0, 500.0, 0.25]
    f, k = company(latest={"revenue": 8000.0, "revenue_prior": 7600.0}), {"currency": "USD", "ebit": 800.0}  # no gross profit
    own = lambda f, kind, forward=False: relative.own_measures(f, k, {}, "us", kind, forward, TODAY, None)
    assert own(f, "evs") == pytest.approx({"margin": 0.7, "sales": 5000.0, "growth": 0.25})
    assert own(f, "pe")["margin"] == pytest.approx(0.1)
    members["us"].loc["ME", "gross_margin"] = np.nan
    assert own(company(), "evs")["margin"] == 0.4  # what its row lacks, its sheet gives
    monkeypatch.setattr(relative.value, "one_off", lambda f: {"revenue": 2000.0, "margin": 0.1})
    assert own(company(), "evs")["sales"] == 2000.0  # a one-off year: the normal one's sales, not the row's
    members["hk"] = market()
    members["hk"].loc["C7", "revenue_ttm"] = 4321.0
    monkeypatch.setattr(relative.value, "one_off", lambda f: None)
    line = company(damodaran={"country": "China"}, other_listings=[{"market": "hk", "code": "C7"}])
    assert relative.own_measures(line, k, {}, "hk", "pe", False, TODAY, None)["sales"] == 4321.0  # its Hong Kong line's row


def test_a_fifth_of_growth_is_its_place_among_the_members(members):
    s = members["us"].assign(rev_growth=np.linspace(0.0, 0.239, 240))
    assert [relative.fifth(s, g) for g in (-0.5, 0.0, 0.0479, 0.049, 0.15, 0.2, 5.0)] == [1, 1, 1, 2, 4, 5, 5]
    assert relative.fifth(s, math.nan) is None and relative.fifth(s.iloc[:0], 0.1) is None


def test_the_members_sales_ahead_are_their_own_consensus_in_the_quote_currency(members, monkeypatch):
    members["hk"] = market(3).rename_axis("code")
    monkeypatch.setattr(relative.markets, "tables", lambda m, today, s: {"revenue": {"C0": {"years": {}}, "C1": {"years": {}}}})
    monkeypatch.setattr(relative.markets, "member", lambda m, r, source, today:
                        None if r["code"] == "C1" else {"valuation": {"report_currency": "CNY", "shares": 1.0, "fx_quote_to_report": 0.9}})
    monkeypatch.setattr(relative.forecasts, "consensus_years", lambda f, k, today: {"ntm_revenue": 90.0})
    relative.ahead.cache_clear()
    assert relative.ahead("hk", TODAY).to_dict() == pytest.approx({"C0": 100.0})  # C1 can't be built, C2 has no forecast
    relative.ahead.cache_clear()


def test_missing_total_assets_stop_the_regression_not_the_closest_companies(members, monkeypatch, tmp_path):
    s = pd.DataFrame({"code": ["a"], "mcap": [1.0]})  # a snapshot from before the column, and no balance sheets yet
    monkeypatch.setattr(relative.yahoo, "gaps_path", lambda m: tmp_path / "none.csv")
    assert all(relative.totals(m, s).isna().all() for m in ("us", "hk", "cn"))
    members["us"] = market(total_assets=np.nan)
    assert relative.implied(company(), TODAY)["reason"] == "members"
    assert relative.multiple(company(), {"currency": "USD", "ebit": 1000.0}, {"ntm_eps": 9.0}, "pe", TODAY)["count"] == 10


def test_a_failed_regression_doesnt_stop_the_report(monkeypatch):
    monkeypatch.setattr(relative, "implied", lambda f, today, near=None: 1 / 0)
    got = rating.regression({"code": "X"}, TODAY, 1.07)
    assert got == {"reason": "failed"}
    assert "计算出错" in compare.regression({"currency": "USD", "regression": got})[0]


@pytest.mark.parametrize("forward", [True, False])
def test_the_closest_multiple_is_worth_today_on_its_basis_and_rolled_a_year(monkeypatch, forward):
    monkeypatch.setattr(rating.value, "next_dividend", lambda f, k, cons: 0.2)
    monkeypatch.setattr(rating.value, "one_off", lambda f: None)
    monkeypatch.setattr(relative, "multiple", lambda f, k, cons, kind, today: {"multiple": 20.0 if kind == "pe" else 3.0, "forward": forward})
    f, cons = company(), {"eps": [9.0], "ntm_eps": 9.0, "ntm_revenue": 9000.0}
    k = {"shares": 100.0, "fx": 2.0, "cost_equity": 0.09, "g": 0.03, "debt": 5000.0, "minority": 500.0, "pref": 100.0, "cash": 600.0}
    roll = 1 + 0.09 - 0.2 / 10
    at = lambda ebit, e=1.0, **more: rating.methods(f, k | {"ebit": ebit} | more, "ordinary", cons, TODAY, e, only={"pe_peers", "evs_peers"})
    pe = at(1000.0, 1.1)
    assert set(pe) == {"pe_peers", "evs_peers"}  # both, whatever the profit: the margin sets their weights (combine.share)
    assert pe["pe_peers"]["value"] == pytest.approx(20 * (9.0 if forward else 8.0) * 1.1 / 2)  # 9 a share ahead, 800 / 100 trailing
    assert pe["pe_peers"]["target"] == pytest.approx(pe["pe_peers"]["value"] * (1 + 0.09 - 0.2 * 1.1 / 10))
    evs = at(-1000.0)
    worth = (3 * (9000.0 if forward else 8000.0) - 5000 - 500 - 100 + 600) / 100 / 2
    assert (evs["evs_peers"]["value"], evs["evs_peers"]["target"]) == pytest.approx((worth, worth * roll))
    assert at(-1000.0, debt=1e6)["evs_peers"]["target"] == 0.0  # owed more than it is worth: 0, not below


def test_a_market_price_is_rolled_a_year_and_never_divided(monkeypatch):
    monkeypatch.setattr(relative, "implied", lambda f, today, near=None: {"value": 50.0, "low": 40.0, "high": 80.0, "group": "201+"})
    got = rating.regression({}, TODAY, 1.07)
    assert (got["value_12m"], got["low_12m"], got["high_12m"]) == pytest.approx((53.5, 42.8, 85.6)) and got["value"] == 50.0
    monkeypatch.setattr(relative, "implied", lambda f, today, near=None: {"reason": "error"})
    assert rating.regression({}, TODAY, 1.07) == {"reason": "error"}
    found = rating.against({"dcf": {"target": 60.0}, "evs_peers": {"value": 70.0, "target": 75.0}}, 0.5)
    assert found["dcf"]["target"] == 120.0 and found["evs_peers"] == {"value": 70.0, "target": 75.0}


def test_the_page_says_which_view_each_figure_is_on():
    v = {"main": "dcf", "currency": "USD", "absolute": {"ratio": 0.5}, "inputs": {"market": {"ratio": 0.5}}}
    assert compare.method_basis(v, "dcf") == "今日为绝对估值，12 个月价值已除以大盘倍数 0.50"
    assert compare.method_basis(v, "pe_peers") == compare.method_basis(v, "pe_own") == "市场价格，不除以大盘倍数"
    assert "除以" not in compare.method_basis({"inputs": {"market": None}, "absolute": {"ratio": None}}, "dcf")
    assert "0.50" in compare.method_basis(v | {"absolute": {"ratio": None}}, "ddm")  # a multiple is the main method
    x = {"value": 50.0, "low": 40.0, "high": 80.0, "value_12m": 53.5, "low_12m": 42.8, "high_12m": 85.6, "members": 640,
         "measured": 386, "market": "us", "financial": False, "snapshot": "2026-11-30"}
    figure, meaning = compare.regression(v | {"regression": x})
    assert all(t in figure for t in ("50.00", "40.00", "80.00", "53.50", "640", "386", "不用分析师预测", "不除以大盘倍数"))
    assert "不是对回报的预测" in meaning and "计入目标价" in meaning  # stage 41: one of the market family
    for reason in ("reit", "snapshot", "accounts", "members", "error"):
        assert "没有给出" in compare.regression(v | {"regression": {"reason": reason}})[0]
    assert compare.regression(v) == []
    near = {"market": "hk", "home": True, "count": 10, "names": ["甲", "乙"], "forward": False, "low": 8.0, "high": 12.0}
    assert all(t in compare.closest(near) for t in ("港股", "10 家内地公司", "甲、乙", "过去 12 个月"))


def test_the_loss_flag_moves_with_the_net_margin(members, monkeypatch):
    # stage 41: read as how far a loss-maker it is (combine.loss_share), so the value doesn't step at a profit of 0
    from stockreport.research import combine
    monkeypatch.setitem(relative.ERRORS, ("us", False), relative.ERRORS[("us", False)] | {"loss": (-0.5, 0.0, 0.5, 50)})
    s = market()
    lost = np.arange(len(s)) % 4 == 0  # a quarter make a loss and sell 30% lower than their accounts would say
    s.loc[lost, "ey"] = -0.02 * s.loc[lost, "total_assets"] / s.loc[lost, "mcap"]
    s.loc[lost, "mcap"] *= math.exp(-0.3)
    members["us"] = s
    at = lambda ni: company() | {"valuation": company()["valuation"] | {"ttm": {"revenue": 8000.0, "ni": ni}}}
    up, down = at(1e-6), at(-1e-6)
    near = combine.loss_share("us", 1e-6, 8000.0)
    assert relative.implied(up, TODAY, near)["value"] == pytest.approx(relative.implied(down, TODAY, 1.0)["value"], rel=1e-6)
    assert relative.implied(up, TODAY, 0.0)["value"] != pytest.approx(relative.implied(down, TODAY, 1.0)["value"], rel=1e-3)
