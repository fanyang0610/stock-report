"""The value, the 12-month target and the rating (docs/PLAN.md, "The method"; stockreport/valuation): the cash-flow side,
the usual multiple, the weights, the conditions that keep the three from contradicting each other, and what the company report
shows around the value (around.py)."""

import json
from datetime import date

import numpy as np
import pandas as pd
import pytest

from stockreport import universe, valuation
from stockreport.research import charts, compare, rating
from stockreport.valuation import SIDES, around, cash, company, valued

FX = {"USD": 1.0, "CNY": 7.0, "HKD": 7.8}


def market(n: int = 40) -> pd.DataFrame:
    """n companies alike but for a small spread, each priced today at its average of the last six month ends."""
    i = np.arange(n)
    profit = 5 + i / 20
    t = pd.DataFrame({"code": [f"C{k}" for k in i], "market": "cn", "name": [f"N{k}" for k in i], "price": 10.0, "mcap": 100.0, "dividend": 0.2, "beta": 1.0,
                      "sector": np.where(i % 2, "a", "b"), "industry": np.where(i % 2, "x", "y"), "analysts": 10.0,
                      "forecast_end": "2026-12-31", "told_sales": True, "assets": 200.0, "size": 5.0 + i / 50,
                      "equity_share": 0.4, "roa": 0.03, "volatility": 0.08, "roe_5y": 0.15, "sales_swing": 0.05,
                      "margin_swing": 0.02, "profit_years": 1.0, "growth_5y": 0.05, "f_quality": 0.5,
                      "mom_12_1": 0.1, "ret_6m": 0.05, "p_sue": 0.5, "p_pg": 0.5, "p_rg": 0.5, "p_rev": 0.5}, [f"C{k}" for k in i])
    for m in range(7):
        t[f"cap{m}"], t[f"book{m}"] = 100.0 + (m > 0) * 3 * (-1) ** m, 40.0
        t[f"profit{m}"], t[f"sales{m}"] = profit, 60.0
    return t.assign(profit_next0=profit * 1.05, sales_next0=63.0, earned0=profit, boom0=0.0, said_profit0=profit, said_profit_next0=profit * 1.05,
                    said_sales_next0=63.0)


def test_the_cash_flow_rate_gives_the_price_back_and_a_lead_fades():
    path = cash.profits(np.array([5.0]), np.array([5.5]), cash.leads(np.array([0.245])))
    assert path.shape == (10, 1) and path[2, 0] == pytest.approx(5.5 * (1 + 0.045 + 0.2 * 0.6))  # 40% of the lead is gone
    assert path[9, 0] / path[8, 0] - 1 == pytest.approx(0.045 + 0.2 * 0.6 ** 8)
    peak = cash.profits(np.array([5.0]), np.array([5.5]), cash.leads(np.array([0.245])), np.array([np.log(2)]))
    assert peak[2, 0] == pytest.approx(path[2, 0] * np.exp(-0.5 * 0.2 * np.log(2)))  # a fifth of twice the usual profitability comes off, half of it in the profit
    rate = cash.implied(np.array([100.0]), path, np.array([0.5]))
    assert cash.worth(path, np.array([0.5]), rate)[0] == pytest.approx(100.0, rel=1e-4)
    assert cash.worth(path, np.array([0.5]), np.array([0.12]))[0] < cash.worth(path, np.array([0.5]), np.array([0.08]))[0]


def test_growth_is_paid_for_by_what_the_company_earns_on_it():
    path = cash.profits(np.array([5.0]), np.array([5.5]), cash.leads(np.array([0.245])))
    keeps = lambda back: cash.kept(path, np.array([back]), np.array([0.09]))
    assert keeps(0.5)[0][0] == pytest.approx(0.1 / 0.5) and keeps(0.2)[0][0] == pytest.approx(0.1 / 0.2)  # 10% of growth, at 50% or 20% a year
    assert keeps(0.05)[0][0] == 1.0 and keeps(0.5)[9][0] == pytest.approx(0.045 / (0.5 + (0.09 - 0.5) * 0.9))  # never more than it earns; on its way to the rate


def test_a_companys_own_price_never_enters_its_cash_flow_rate():
    rng = np.random.default_rng(1)
    traits = pd.DataFrame(rng.normal(size=(40, len(cash.TRAITS))), columns=cash.TRAITS)
    rates, group = pd.Series(np.exp(rng.normal(-2.5, 0.2, 40))), pd.Series(["x", "y"] * 20)
    before = cash.comparable(rates, traits, group, group)
    after = cash.comparable(rates.where(rates.index != 7, rates * 3), traits, group, group)
    assert after[7] == pytest.approx(before[7]) and abs(after[9] / before[9] - 1) > 1e-6  # the others do read it


def test_the_value_is_the_average_of_three_estimates_moved_by_the_business():
    t = valued(market())
    x = t.loc["C20"]
    assert [round(x[f"share_{k}"], 2) for k in SIDES] == [0.38, 0.38, 0.25] and x["multiple"] == pytest.approx(1.0)  # priced as it has been, and nothing jumps
    logs = np.log(x[SIDES].astype(float)).to_numpy() + [x["tilt"], x["tilt"], 0]
    assert np.log(x["over"]) == pytest.approx(sum(logs * x[[f"share_{k}" for k in SIDES]].to_numpy(float))) and x["value"] == pytest.approx(x["over"] * 10)
    best = valued(market().assign(f_quality=np.linspace(0, 1, 40)))
    assert best["tilt"].idxmax() == "C39" and best["tilt"].abs().max() <= valuation.TILT and best.loc["C39", "over"] > 1 > best.loc["C0", "over"]


def test_half_of_a_forecast_growth_counts_a_fall_in_full_and_less_after_a_boom():
    assert valuation.ours([10, 10, 10, np.nan], [20, 6, 20, 20], [0, 0, 0.125, 0.125]).tolist() == [15, 6, 13.75, 20]  # without a start: as they say
    assert company.boom(30.0, 10.0, 200.0, 100.0) == 1 and company.boom(14.0, 10.0, 300.0, 100.0) == 0  # three times the profit on twice the sales; the ordinary rise
    assert 0 < company.boom(20.0, 10.0, 150.0, 100.0) < 1 and company.boom(20.0, -1.0, 200.0, 100.0) == 1  # out of a loss: by the sales
    assert company.boom(30.0, 10.0, 110.0, 100.0) == 0 == company.boom(-1.0, 10.0, 200.0, 100.0)  # a wider margin alone, or a loss, is none
    ends = [pd.Timestamp(d) for d in ("2025-12-31", "2026-12-31", "2027-12-31")]
    told = {"actual": 12.0, "to": pd.Timestamp("2026-09-30")}  # the forecasters' own last four quarters, where what they forecast goes on from
    assert company.points(ends, [10.0, 14.0, 18.0], told)[1] == [10.0, 12.0, 14.0, 18.0] and company.points(ends, [-9.0, 14.0, 18.0], told)[1] == [12.0, 14.0, 18.0]
    t = market().drop(columns=["earned0", "boom0"]).assign(**{f"{k}{i}": v for i in range(7) for k, v in (("earned", 4.0), ("sold", 50.0), ("boom", 1.0))})
    x = valuation.expected(t).loc["C0"]  # 5 forecast after 4, then 5.25; sales 60 and 63 after 50
    assert [x["profit0"], x["profit_next0"], x["sales0"], x["sales_next0"]] == pytest.approx([4.5 - 0.5, 4.625 - 1.0, 55.0, 56.5])
    assert x["profit3"] == pytest.approx(4.0) and x["said_profit0"] == 5.0  # a past month's by the same rule


def test_a_company_with_past_losses_has_no_usual_price_of_its_profit():
    t = market()
    t.loc["C4", [f"profit{i}" for i in range(1, 7)]] = -1.0
    t.loc["C6", [f"cap{i}" for i in range(2, 7)]] = np.nan  # listed for a month: its industry's
    out = valued(t)
    assert np.isnan(out.loc["C4", "usual_profit"]) and out.loc["C4", "usual_sales"] > 0 and out.loc["C6", "usual_profit"] > 0
    row = out.loc["C4"].to_dict()
    assert rating.multiples(row)["profit"]["now"] is None and around.scenarios(row, around.told({}, pd.Timestamp("2026-12-31")))["bear"] < row["over"]


def test_a_fall_of_the_whole_industry_makes_no_company_cheap():
    t = market()
    fell = t["industry"] == "x"
    t.loc[fell, "cap0"] *= 0.7
    whole = valued(t)
    alone = valued(market().assign(cap0=lambda d: d["cap0"].where(d.index != "C5", 70.0)))
    assert alone.loc["C5", "multiple"] == pytest.approx(1 / 0.7, rel=0.01) and whole.loc["C5", "multiple"] < 1.1  # 20 companies: most of the fall is theirs


def test_a_price_that_ran_away_counts_for_more_and_still_leaves_a_lower_value():
    t = market()
    dear = t.assign(price=t["price"].where(t.index != "C5", 20.0), cap0=t["cap0"].where(t.index != "C5", 200.0))
    before, after = valued(t).loc["C5"], valued(dear).loc["C5"]
    assert after["share_today"] > before["share_today"] + 0.05 and after["moved"] > 0.15
    assert before["value"] < after["value"] < 20 and after["expected"] < valuation.NORMAL < before["expected"] + 0.01


def test_estimates_from_an_unsteady_figure_count_for_less():
    """大全能源 (2026-12-23): six months of forecasts near zero, so its "usual" P/E was 18,555 and its profit side 377 times
    the price."""
    t = market()
    for m in range(1, 7):
        t.loc["C3", f"profit{m}"] = 0.0003
    x = valued(t).loc["C3"]
    assert x["multiple"] > 10 and x["share_multiple"] < 0.02 and x["share_today"] > 0.9 and 0.9 < x["over"] < 1.1


def test_a_missing_estimate_leaves_its_weight_to_the_others():
    t = market()
    t.loc["C1", [f"book{m}" for m in range(7)]] = -5.0  # buybacks past its book value
    t.loc["C2", [f"profit{m}" for m in range(7)] + ["profit_next0"]] = -1.0  # a loss ahead
    t.loc["C4", "forecast_end"] = None
    t.loc["C6", [f"{k}{m}" for k in ("sales", "book", "profit") for m in range(7)] + ["profit_next0", "sales_next0"]] = np.nan
    out = valued(t)
    assert out.loc["C1", "multiple"] == pytest.approx(1.0) and out.loc["C1", [f"share_{k}" for k in SIDES]].sum() == pytest.approx(1)
    assert out.loc["C2", ["share_multiple", "share_today"]].sum() == pytest.approx(1) and np.isnan(out.loc["C2", "cash"]) and out.loc["C2", "multiple"] == pytest.approx(1.0)
    assert out.loc["C4", "rating"] != "不评级" and not out.loc["C4", "covered"]  # rated, but not for the lists
    assert out.loc["C6", "rating"] == "不评级" and np.isnan(out.loc["C6", "value"]) and not out.loc["C6", "covered"]


def test_value_target_and_rating_never_contradict():
    """For every company: a value below the price comes with a return below a normal year's, no 买入 has a value or a target
    below the price, no 卖出 a target above it (AGENTS.md, rule 14). With prices from half to twice the usual and dividends from none to
    the 9% that counts at most."""
    t, rng = market(300), np.random.default_rng(3)
    t["cap0"] *= np.exp(rng.uniform(-0.7, 0.7, 300))
    t["price"], t["dividend"], t["f_quality"] = t["cap0"] / 10, t["cap0"] / 10 * rng.uniform(0, company.HIGH, 300), rng.uniform(0, 1, 300)
    out = valued(t)
    low, up = out["value"] < out["price"], out["target"] / out["price"] - 1
    assert (out.loc[low, "expected"] < valuation.NORMAL).all() and (out.loc[~low, "expected"] >= valuation.NORMAL).all()
    assert not ((low | (up < 0)) & (out["rating"] == "买入")).any() and not ((up > 0) & (out["rating"] == "卖出")).any()
    assert {"买入", "持有", "卖出"} == set(out["rating"]) and ((out["target"] + out["dividend"]) / out["price"] - 1 - out["expected"]).abs().max() < 1e-9
    assert (out["expected"] - valuation.NORMAL - (out["value"] / out["price"] - 1) / 3).abs().max() < 1e-9  # one rule, for every company
    one = valued(t, tuple(out[["buy_at", "sell_at"]].iloc[0]))  # a company's report reads the day's lines
    assert one["rating"].equals(out["rating"])


def test_a_market_with_too_few_buys_or_sells_takes_the_next_nearest():
    out = valued(market().assign(f_quality=np.linspace(0, 1, 40), dividend=np.linspace(0.8, 0, 40)))  # fairly priced: nothing reaches a line
    assert out["buy_at"].iloc[0] < valuation.BUY and (out["rating"] == "买入").sum() >= valuation.LEAST["buy"]
    sells = out[out["rating"] == "卖出"]
    assert out["sell_at"].iloc[0] > valuation.SELL and len(sells) and (sells["target"] <= sells["price"]).all()


def test_forecasts_extend_a_missing_third_year_and_the_one_off_dividend(tmp_path, monkeypatch):
    assert company.ahead(10.0, 12.0, np.nan, np.nan) == pytest.approx(12 * 1.16)  # a fifth slower
    assert company.ahead(10.0, 12.0, np.nan, 0.05) == pytest.approx(12 * 1.04) and company.ahead(1.0, 2.0, 3.0, 0.1) == 3.0
    monkeypatch.setattr(company, "DATA", tmp_path)
    home = tmp_path / "research" / "us" / "COST"
    home.mkdir(parents=True)
    paid = [("2024-11-01", 1.16), ("2025-02-01", 1.16), ("2025-05-01", 1.3), ("2025-08-01", 1.3), ("2025-11-01", 1.3), ("2026-02-01", 1.3),
            ("2026-05-01", 1.45), ("2026-08-01", 1.45), ("2026-11-20", 20.0)]
    pd.DataFrame(paid, columns=["ex_date", "dps"]).to_csv(home / "dividends.csv.gz", index=False)
    part, day, _ = company.one_off("us", "COST", pd.Timestamp("2026-12-23"))
    assert part == pytest.approx(20 / 24.2) and day == "2026-11-20"  # its special dividend doesn't come again
    assert company.one_off("us", "COST", pd.Timestamp("2026-10-01"))[0] == 0.0
    (home / "street.json").write_text(json.dumps({"est_currency": "USD", "rev_currency": "USD", "analysts": 30, "estimates": {
        "0y": {"end": "2027-08-31", "eps": 20.0, "revenue": 300e9, "analysts": 30}, "+1y": {"eps": 22.0, "revenue": 324e9}}}))
    f = company.forecast({"market": "us", "code": "COST", "mcap": 444e9, "price": 1000.0, "eps_e1": None, "e1_year": None, "analysts": 30}, FX)
    assert f["profit"] == pytest.approx([20 * 444e6, 22 * 444e6, 22 * 444e6 * 1.064]) and f["year"].year == 2027  # sales grow 8%
    assert company.forecast({"market": "us", "code": "NONE", "mcap": 1.0, "price": 1.0}, FX) == {}


def test_what_a_company_bought_is_not_its_growth(tmp_path, monkeypatch):
    """Kimberly-Clark, December 2026: sales forecast to grow 70% and profit per share 4% in the year after it bought a company."""
    assert company.own_growth(0.70, 6.85, 7.09, 0.02) == pytest.approx(7.09 / 6.85 - 1) and company.own_growth(-0.4, 5.0, 6.0, 0.0) == 0.0  # a sale
    assert company.own_growth(0.03, 6.0, 7.0, 0.0) == 0.03 and company.own_growth(0.7, -1.0, 2.0, 0.05) == 0.05
    monkeypatch.setattr(company, "DATA", tmp_path)
    home = tmp_path / "research" / "us" / "KMB"
    home.mkdir(parents=True)
    (home / "filings.json").write_text(json.dumps([{"date": "2026-11-02", "title": "8-K: Completed acquisition or disposition of assets; Item 9.01"},
                                                   {"date": "2026-11-05", "title": "10-Q: Quarterly report"}]))
    (home / "street.json").write_text(json.dumps({"est_currency": "USD", "rev_currency": "USD", "estimates": {
        "0y": {"end": "2026-12-31", "eps": 6.85, "revenue": 19.3e9, "analysts": 17}, "+1y": {"eps": 7.09, "revenue": 32.8e9}}}))
    f = company.forecast({"market": "us", "code": "KMB", "mcap": 62e9, "price": 100.0, "eps_e1": None, "e1_year": None, "analysts": 17}, FX)
    assert f["deal"] == pd.Timestamp("2026-11-02") and f["growth"] == pytest.approx(7.09 / 6.85 - 1) and f["own"]
    assert f["sales"][2] == pytest.approx(32.8e9 * (1 + 0.8 * f["growth"]))  # the third year grows from the company as it is now


def test_a_past_month_takes_the_forecast_of_its_day(tmp_path, monkeypatch):
    # NIO in December 2026: next year's forecast halved in 90 days. Beside today's forecast its price of the summer looked
    # like a rich multiple, and today's value came out too high
    monkeypatch.setattr(company, "DATA", tmp_path)
    home = tmp_path / "research" / "us" / "NIO"
    home.mkdir(parents=True)
    pd.DataFrame({"period": ["2024-12-31", "2025-12-31"], "months": 12, "currency": "USD", "revenue": [900.0, 1000.0], "ni": [40.0, 50.0],
                  "equity": [300.0, 320.0]}).to_csv(home / "statements.csv.gz", index=False)
    pd.DataFrame({"month": [f"2026-{m:02d}" for m in range(5, 13)], "close": 10.0}).to_csv(home / "monthly.csv.gz", index=False)
    street = {"est_currency": "USD", "rev_currency": "USD", "analysts": 5, "estimates": {
        "0y": {"end": "2026-12-31", "eps": 0.60, "eps_90d": 0.60, "revenue": 1100.0}, "+1y": {"eps": 0.80, "eps_90d": 1.60, "revenue": 1200.0}}}
    row, day = {"market": "us", "code": "NIO", "mcap": 1000.0, "price": 10.0, "report_currency": "USD"}, pd.Timestamp("2026-12-31")

    def months(cut: bool) -> tuple[dict, dict]:
        street["estimates"]["+1y"]["eps_90d"] = 1.60 if cut else 0  # Yahoo's 0: no older figure
        (home / "street.json").write_text(json.dumps(street))
        f = company.forecast(row, FX)
        return f, company.inputs(row, f, FX, day)
    f, x = months(cut=True)
    assert f["profit"][:2] == pytest.approx([60.0, 80.0]) and f["before"][:2] == pytest.approx([60.0, 160.0])
    still, y = months(cut=False)
    assert still["before"] == pytest.approx(still["profit"]) and x["profit0"] == pytest.approx(y["profit0"]) == pytest.approx(80.0, rel=0.01)
    then = {i: x[f"profit{i}"] / y[f"profit{i}"] for i in range(7)}
    assert then[0] == pytest.approx(1.0) and 1.0 < then[2] < then[4] and y["profit4"] < 80 < x["profit4"]  # 90 days back, the old one in full
    assert x["sales4"] == y["sales4"]


def test_the_bear_and_the_bull_stand_on_the_lowest_and_highest_seen():
    t = market()
    t.loc["C5", "cap3"], t.loc["C5", "cap4"] = 80.0, 130.0
    x, spread = valued(t).loc["C5"].to_dict(), {"bear": (0.9, 0.8), "bull": (1.1, 1.2)}
    s = around.scenarios(x, spread)
    assert s["bear"] < x["over"] < s["bull"] and all(lo <= x[k] <= hi for k, (lo, hi) in s["sides"].items())
    assert s["sides"]["today"] == pytest.approx((0.819, 1.221), abs=1e-3)
    assert s["sides"]["multiple"] == pytest.approx((0.8 * 0.9 ** (1 / 3), 1.3 * 1.05 ** (1 / 3)), rel=1e-3)  # a fall counts in full, half of a rise, in the profit's third
    # a quarter of the first fiscal year is left of the twelve months ahead; an average near zero can't blow the edge up
    told = around.told({"year": pd.Timestamp("2027-03-31"), "spread": [(0.9, 1.2), (-100, 500)]}, pd.Timestamp("2026-12-30"))
    assert told["bear"][0] == pytest.approx((0.9 * 91 + 274 / 3) / 365, rel=0.01) and told["bull"] == pytest.approx((1.2 * 91 / 365 + 3 * 274 / 365, 3.0), rel=0.01)


def test_the_grid_and_the_growth_the_price_needs_agree_with_the_cash_flow():
    out = valued(market())
    x = out.loc["C20"].to_dict()
    g = around.grid(x)
    assert g["values"][2][2] == pytest.approx(x["cash"]) and g["rates"][2] == x["rate"]
    assert g["values"][0][2] > x["cash"] > g["values"][4][2] and g["values"][2][0] < x["cash"] < g["values"][2][4]
    need = around.needed(x, out)
    assert not need["edge"] and (need["growth"] > need["ours"]) == (x["cash"] < 1) and 0 <= need["reached"] <= 1
    dear = {**x, "cap0": x["cap0"] * 100, "cash": x["cash"] / 100}
    assert around.needed(dear, out)["edge"] == "most"
    assert around.build({**x, "over": np.nan}, out, {}, pd.Timestamp("2026-12-24"), 0.2) == {}
    years = around.years(x)  # the ten years and what comes after them are the estimate
    assert sum(y["today"] for y in years["rows"]) + years["after"] == pytest.approx(x["cash"]) and len(years["rows"]) == 10
    assert years["rows"][0]["paid"] == pytest.approx(years["rows"][0]["profit"] * (1 - years["rows"][0]["kept"]))


def test_confidence_counts_the_two_signs():
    assert [around.sure(*x)["level"] for x in ((0.2, 0.05), (0.2, 0.3), (0.5, 0.05), (None, 0.05), (0.5, 0.3))] == ["高", "中", "中", "中", "低"]


def report_value() -> dict:
    side = lambda value, share, **more: {"value": value, "share": share, **more}
    paid = lambda now, usual: {"now": now, "usual": usual, "own": True}
    return {"fair_value": 367.18, "price": 393.33, "currency": "USD", "market": "us", "target": 414.1, "normal": 0.075, "tilt": 0.05, "strong": 0.67, "dividend": 0.0, "analysts": 40.0,
            "walk": {"value": {"multiple": -2.44, "cash": -99.8, "strong": 76.09}, "target": {"normal": 29.5, "gap": -8.717, "dividend": 0.0}},
            "card": {"kind": "hold", "why": "估值以当前股价为主（权重 60%）", "points": "ROE 高（33%）", "risk": "接近评级分界：股价再上涨约 1%，评级将下调至持有。年化波动率 48%：短期价格波动较大"},
            "expected_return": 0.053, "buy_at": 0.125, "sell_at": 0.025, "rating": "持有",
            "forecast": [{"year": 2026}], "street": {"target": 407.0, "range": [120.0, 600.0]},
            "estimates": {"multiple": side(385.0, 0.3), "cash": side(28.5, 0.1, now=0.011, usual=0.086), "today": side(393.33, 0.6)},
            "multiples": {"sales": paid(12.0, 11.0), "book": paid(12.0, 11.0), "profit": paid(12.0, 11.0)},
            "around": {"rates": {"used": 0.086, "own": 0.011, "market": 0.075, "industry": None, "of": 2}, "bear": 265.2, "bull": 500.2, "ranges": {k: [100.0, 450.0] for k in SIDES}, "spread": {"bear": 0.48, "bull": 1.9},
                       "profit_ahead": 7e9, "profit_needed": 7.7e9, "needed": {"ours": 0.058, "growth": 0.37, "edge": "most", "reached": 0.027, "of": 148},
                       "confidence": {"level": "低", "signs": {"calm": False, "steady": False}, "volatility": 0.48, "moved": 0.103,
                                      "miss": 0.28, "from": "2018", "to": "2026"}}}


def test_the_report_words_the_weights_and_the_cash_flow_check():
    v = report_value()
    said = dict(compare.basis(v))
    assert said["内在价值"] == "367.18美元，较现价低 7%。估值以当前股价为主（权重 60%）"  # the reason is the card's own
    assert said["目标价"].startswith("414.10美元 = 现价 393.33 + 7.5% 的市场常态年回报 29.49 − 内在价值与现价差距的三分之一 8.72。")  # to the cent
    assert "潜在回报为 +5.3%，介于卖出线 2.5% 与买入线 12.5% 之间" in said["评级依据"]
    assert "长期年化回报约 1.1%，低于按相近公司推算的折现率 8.6%（美股中位数 7.5%）" in said["现金流折现"] and "权重为 10%" in said["现金流折现"]
    rows = compare.value_rows(v)
    assert sum(round(x["amount"], 2) for x in rows) == pytest.approx(367.18) and "居全市场前 33%，前述估值上调 5%" in rows[-1]["said"]
    assert compare.risks(v) == [("接近评级分界", "股价再上涨约 1%，评级将下调至持有"), ("年化波动率 48%", "短期价格波动较大")]
    v["estimates"]["cash"] = v["estimates"]["cash"] | {"value": None, "share": None}
    said = dict(compare.basis(v))
    assert "现金流折现法不适用" in said["现金流折现"] and len(compare.value_rows(v)) == 3
    row = valued(market()).loc["C20"].to_dict()
    e, m = rating.estimates(row), rating.multiples(row)
    assert sum(e[k]["share"] for k in SIDES) == pytest.approx(1) and e["cash"]["now"] == row["rate_now"]
    assert m["profit"]["now"] == pytest.approx(100 / 6) and m["profit"]["own"]
    assert m["average"] * (1 + m["industry"]) == pytest.approx(e["multiple"]["value"])  # the table ends at the estimate
    walk = rating.walk(row)
    assert row["price"] + sum(walk["value"].values()) == pytest.approx(row["value"]) and row["price"] + sum(walk["target"].values()) == pytest.approx(row["target"])
    assert sum(rating.walk(row | {"value": row["price"], "over": 1.0})["value"].values()) == pytest.approx(sum(valuation.pulls(row).values()) * row["price"])


def test_the_steps_from_the_brokers_target_to_ours_add_up():
    row = valued(market()).loc["C20"].to_dict()
    b = rating.bridge(row, 14.0)
    assert b["on"] == "profit" and 14.0 + sum(b["steps"].values()) == pytest.approx(row["target"])
    v = report_value() | {"target": 300.0, "street": {"target": 407.0, "upside": 0.035, "ours_vs_street": 300 / 407 - 1, "usual": {"theirs": 0.14, "ours": 0.05, "apart": 0.08, "of": 100}, "beyond": 0.21, "bridge": {
        "on": "profit", "theirs": 15.0, "usual": 11.0, "now": 12.0, "ahead": 27.0, "said": 28.0, "coming": 25.0,
        "steps": {"forecast": -15.0, "multiple": -95.0, "value": 5.0, "pace": -2.0}}}}
    told = compare.street(v)
    assert told["main"] == "估值倍数" and "乐观 21%，分歧显著（中位数为 8%），主要源于估值倍数：券商目标价隐含一年后预测市盈率 15.0倍，近六个月市场均值为 11.0倍" in told["line"] and len(told["rows"]) == 4
    usual = compare.street(v | {"street": v["street"] | {"beyond": 0.11}})  # brokers' usual height is no disagreement
    assert usual["main"] is None and "属正常分歧" in usual["line"] and len(usual["rows"]) == 4
    assert compare.street(v | {"street": v["street"] | {"beyond": -0.3}})["main"] == "估值口径"  # brokers lower: the step the other way


def test_the_brokers_usual_height_is_the_middle_of_the_largest_companies():
    t = valued(market())
    t["told_target"] = np.where(t["cap0"].rank(ascending=False) <= 100, 0.3, 9.0)
    usual = around.brokers(t)
    assert usual["theirs"] == pytest.approx(0.3) and usual["of"] <= 100
    ours = t["target"] / t["price"] - 1
    assert around.beyond(0.3, usual["ours"], usual) == pytest.approx(0) and around.beyond(0.6, float(ours.median()), usual) > 0.1


def test_the_report_says_how_far_the_value_could_be_off_and_what_the_price_assumes():
    v = report_value()
    assert compare.around(v) == "悲观情景 265.20美元，乐观情景 500.20美元；目标价置信度低（历史上同一置信度的公司，一年后股价与目标价的偏差中位数为 28%）"
    loss = v | {"estimates": v["estimates"] | {"cash": {"value": None, "share": None}}, "multiples": v["multiples"] | {"profit": {"now": None, "usual": None}}}
    assert "折现率" in compare.scenarios(v) and not any(x in compare.scenarios(loss) for x in ("折现率", "利润按"))  # only what its value rests on
    assert "利润按分析师最低预测计入（较本报告预测 -52%）" in compare.scenarios(v) and "置信度低：年化波动率 48%（标准为 35% 以内，未达标）" in compare.confidence(v)
    a = compare.assumes(v, "USD")
    assert "利润须较本报告预测高 10% 才能支撑现价" in a["said"] and "148 家公司中，过去五年营收增速达到该水平的占 3%" in a["said"]
    assert [now for _, now, _ in a["rows"]][-1] == "高于 +37.0%"
    svg = charts.comparison(v, [(compare.SIDE[k], v["estimates"][k], v["around"]["ranges"][k]) for k in SIDES], (214.0, 498.0))
    assert svg.count("<circle") == 5 and "12 个月目标价 414" in svg and "现价 393" in svg


def test_a_company_listed_twice_has_one_forecast_whatever_the_rows_order(monkeypatch):
    r = pd.DataFrame({"analysts": [9, 9, 4, 12]}, index=["cn:601988", "hk:03988", "cn:600000", "hk:00998"])
    monkeypatch.setattr(valuation, "issuers", lambda r: pd.Series(["boc", "boc", "x", "x"], ["cn:601988", "hk:03988", "cn:600000", "hk:00998"]).reindex(r.index))
    monkeypatch.setattr(valuation.company, "currencies", dict)
    monkeypatch.setattr(valuation.dated, "read", lambda *a: None)
    monkeypatch.setattr(valuation.company, "forecast", lambda x, fx: x | {"of": x["analysts"]})
    for rows in (r, r.iloc[::-1]):
        f = valuation.forecasts(rows.assign(line=rows.index, market=rows.index.str[:2], code=rows.index.str[3:]), date(2026, 12, 31))
        assert f["cn:601988"]["line"] == f["hk:03988"]["line"] == "cn:601988"  # as many analysts: always the same line
        assert f["cn:600000"]["line"] == "hk:00998"  # else the line more analysts follow


def test_a_spin_off_recorded_as_a_split_issues_no_shares():
    assert [company.issued(r) for r in (1.118, 1.067, 0.9535, 1.241)] == [1.0] * 4  # International Paper, Comcast, Honeywell, FedEx
    assert [company.issued(r) for r in (4.0, 0.05, 1.5, 4 / 3, 1.48, 1.01)] == [4.0, 0.05, 1.5, 4 / 3, 1.48, 1.01]


def test_a_year_holds_each_of_its_payments_once():
    paid = lambda *x: pd.DataFrame(x, columns=["ex_date", "dps"])
    year = lambda t, day: company.a_year(t, pd.Timestamp(day))["dps"].sum()
    cmb = paid(("2025-07-03", 2.19), ("2026-01-14", 1.119), ("2026-07-02", 1.153), ("2026-12-17", 1.218))  # 招商银行: three in 365 days
    assert year(cmb, "2026-12-24") == pytest.approx(2.371) and year(cmb, "2026-11-30") == pytest.approx(2.272)
    late = paid(("2024-12-20", 1.0), ("2025-12-10", 1.0), ("2026-07-05", 2.0))
    assert year(late, "2026-12-24") == pytest.approx(3.0) and year(late.iloc[:2], "2026-12-24") == pytest.approx(1.0)  # this year's is a little late
    assert year(late.iloc[:2], "2027-02-15") == 0  # and then it doesn't come
    monthly = paid(*[(f"{y}-{m:02d}-28", 0.1) for y in (2025, 2026) for m in range(1, 13)])
    assert year(monthly, "2026-12-27") == year(monthly, "2026-12-30") == pytest.approx(1.2)
    quarterly = paid(*[(d, 0.18) for d in ("2025-12-26", "2026-03-12", "2026-06-11", "2026-09-03", "2026-12-17")])  # Southwest: five in 365 days
    assert year(quarterly, "2026-12-24") == pytest.approx(0.72)


def test_a_years_only_payment_is_its_dividend_and_every_reader_gets_one_figure(tmp_path, monkeypatch):
    """中国太平's yearly dividend rose from 0.35 to 1.23 with its profit and was taken for a one-off; 李宁's 2.71 beside its two
    regular payments is one. A payment before a split counts on today's shares (思格新能)."""
    paid = {"00966": [("2025-07-09", 0.35), ("2026-07-08", 1.23)], "06656": [("2026-07-06", 0.3)],
            "03750": [("2025-08-12", 1.1), ("2026-04-10", 7.88), ("2026-08-06", 1.63)],
            "02331": [("2025-06-16", 0.23), ("2025-09-03", 0.37), ("2026-06-15", 0.27), ("2026-09-03", 0.41), ("2026-11-18", 2.71)]}
    monkeypatch.setattr(company, "table", lambda m, c, name: pd.DataFrame(paid[c], columns=["ex_date", "dps"]) if name == "dividends" else
                        pd.DataFrame({"month": ["2025-05"]} if c == "03750" else {}))
    pd.DataFrame({"code": ["06656", "00966"], "ex_date": ["2026-07-06", "2026-07-08"], "dps": [2.7, 1.23]}).to_csv(tmp_path / "hk.csv", index=False)
    monkeypatch.setattr(universe.yahoo, "DIVIDENDS", tmp_path / "{}.csv")
    day = pd.Timestamp("2026-12-24")
    assert company.one_off("hk", "00966", day)[0] == 0 and company.one_off("hk", "02331", day)[1] == "2026-11-18"
    assert company.one_off("hk", "03750", day)[0] == 0  # 宁德时代, listed in Hong Kong in May 2025: no whole year before to compare with
    df = pd.DataFrame({"price": [16.81, 18.96, 12.99], "eps_ntm": [4.0, 0.2, 1.2]}, index=["00966", "06656", "02331"])
    got = universe.dividends(df, "hk", day.date())
    assert got["dps_ttm"].tolist() == pytest.approx([1.23, 0.3, 3.39])
    assert got["dps_next"].tolist() == pytest.approx([1.23, 0.2, 0.68])  # no more than the profit ahead; without the one-off
    assert company.lasting("hk", "00966", day, 1.23, 4.0, 5.0) == pytest.approx(0.45)  # no more than 9% of the price
    assert (got["div_yield"] * got["price"]).tolist() == pytest.approx(got["dps_next"].tolist())
