"""The value, the 12-month target and the rating (docs/PLAN.md, "The method"; stockreport/valuation): the cash-flow side,
the usual multiples, the weights, the rules that keep the three from contradicting each other, and what the company report
shows around the value (around.py)."""

import json

import numpy as np
import pandas as pd
import pytest

from stockreport import universe, valuation
from stockreport.research import charts, compare, rating
from stockreport.valuation import SIDES, around, cash, company, valued

FX = {"USD": 1.0, "CNY": 7.0, "HKD": 7.8}


def market(n: int = 40) -> pd.DataFrame:
    """n companies alike but for a small spread, each priced today as it was over the last six month ends."""
    i = np.arange(n)
    profit = 5 + i / 20
    t = pd.DataFrame({"code": [f"C{k}" for k in i], "market": "cn", "name": [f"N{k}" for k in i], "price": 10.0, "mcap": 100.0, "dividend": 0.2, "beta": 1.0,
                      "sector": np.where(i % 2, "a", "b"), "industry": np.where(i % 2, "x", "y"), "analysts": 10.0,
                      "forecast_end": "2026-12-31", "told_sales": True, "kept": 0.6, "assets": 200.0, "size": 5.0 + i / 50,
                      "equity_share": 0.4, "roa": 0.03, "volatility": 0.08, "roe_5y": 0.15, "sales_swing": 0.05,
                      "margin_swing": 0.02, "profit_years": 1.0, "growth_5y": 0.05, "f_value": 0.5, "f_quality": 0.5,
                      "mom_12_1": 0.1, "ret_6m": 0.05, "p_sue": 0.5, "p_pg": 0.5, "p_rg": 0.5, "p_rev": 0.5}, [f"C{k}" for k in i])
    for m in range(7):
        t[f"cap{m}"], t[f"book{m}"] = 100.0, 40.0
        t[f"profit{m}"], t[f"profit_next{m}"] = profit, profit * 1.05
        t[f"sales{m}"], t[f"sales_next{m}"] = 60.0, 63.0
    return t


def test_the_cash_flow_rate_gives_the_price_back_and_a_lead_fades():
    path = cash.profits(np.array([5.0]), np.array([5.5]), cash.leads(np.array([0.245])))
    assert path.shape == (10, 1) and path[2, 0] == pytest.approx(5.5 * (1 + 0.045 + 0.2 * 0.6))  # 40% of the lead is gone
    assert path[9, 0] / path[8, 0] - 1 == pytest.approx(0.045 + 0.2 * 0.6 ** 8)
    rate = cash.implied(np.array([100.0]), path, np.array([0.5]))
    assert cash.worth(path, np.array([0.5]), rate)[0] == pytest.approx(100.0, rel=1e-4)
    assert cash.worth(path, np.array([0.5]), np.array([0.12]))[0] < cash.worth(path, np.array([0.5]), np.array([0.08]))[0]


def test_a_companys_own_price_never_enters_its_cash_flow_rate():
    rng = np.random.default_rng(1)
    traits = pd.DataFrame(rng.normal(size=(40, len(cash.TRAITS))), columns=cash.TRAITS)
    rates, group = pd.Series(np.exp(rng.normal(-2.5, 0.2, 40))), pd.Series(["x", "y"] * 20)
    before = cash.comparable(rates, traits, group, group)
    after = cash.comparable(rates.where(rates.index != 7, rates * 3), traits, group, group)
    assert after[7] == pytest.approx(before[7]) and abs(after[9] / before[9] - 1) > 1e-6  # the others do read it


def test_the_value_is_the_average_weighted_by_accuracy():
    t = valued(market())
    x = t.loc["C20"]
    assert [round(x[f"share_{k}"], 2) for k in SIDES] == [0.24, 0.24, 0.24, 0.05, 0.24]  # nothing has moved: four alike
    assert x["over"] == pytest.approx(sum(x[k] * x[f"share_{k}"] for k in SIDES)) and x["value"] == pytest.approx(x["over"] * 10)
    assert x["sales"] == pytest.approx(1.0) and x["book"] == pytest.approx(1.0)  # priced as it has been


def test_the_value_follows_todays_price_by_the_prices_share():
    t = market()
    dear = t.assign(price=t["price"].where(t.index != "C5", 20.0), mcap=t["mcap"].where(t.index != "C5", 200.0),
                    cap0=t["cap0"].where(t.index != "C5", 200.0))
    before, after = valued(t).loc["C5"], valued(dear).loc["C5"]
    # a price that doubled says the market changed its mind: the old multiples count for less, and still pull the value back
    assert after["share_today"] > before["share_today"] + 0.05 and after["moved"] > 0.15
    others = sum(after[k] * after[f"share_{k}"] for k in SIDES if k != "today") * 20
    assert after["value"] == pytest.approx(others + 20 * after["share_today"]) and before["value"] < after["value"] < 16
    assert after["rating"] == "卖出" and after["target"] < 20.0


def test_an_estimate_from_an_unsteady_figure_counts_for_less():
    """大全能源 (2026-12-23): six months of forecasts near zero, so its "usual" P/E was 18,555 and its profit side 377 times
    the price."""
    t = market()
    for m in range(1, 7):
        t.loc["C3", f"profit{m}"] = 0.0003
    x = valued(t).loc["C3"]
    assert x["profit"] > 1000 and x["share_profit"] < 1e-6 and 0.9 < x["over"] < 1.1


def test_a_missing_estimate_leaves_its_weight_to_the_others():
    t = market()
    t.loc["C1", [f"book{m}" for m in range(7)]] = -5.0  # buybacks past its book value
    t.loc["C2", [f"{k}{m}" for k in ("profit", "profit_next") for m in range(7)]] = -1.0  # a loss ahead
    t.loc["C4", "forecast_end"] = None
    out = valued(t)
    assert np.isnan(out.loc["C1", "share_book"]) and out.loc["C1", ["share_sales", "share_profit", "share_cash", "share_today"]].sum() == pytest.approx(1)
    assert out.loc["C2", ["share_sales", "share_book", "share_today"]].sum() == pytest.approx(1) and np.isnan(out.loc["C2", "cash"])
    assert out.loc["C4", "rating"] != "不评级" and np.isnan(out.loc["C4", "order"])  # rated, but not for the lists


def test_value_target_and_rating_never_contradict():
    t = market(60)
    t["cap0"] *= np.linspace(0.5, 1.6, 60)
    t["price"], t["mcap"] = t["cap0"] / 10, t["cap0"]
    out = valued(t)
    grown = out["target"] + out["dividend"]
    assert (out.loc[out["rating"] == "买入", "target"] > out.loc[out["rating"] == "买入", "price"]).all()
    assert (out.loc[out["rating"] == "买入", "value"] > out.loc[out["rating"] == "买入", "price"]).all()
    assert (grown[out["rating"] == "卖出"] < out.loc[out["rating"] == "卖出", "price"]).all()
    assert ((grown / out["value"] - 1) - out["cost"]).abs().max() < 1e-9  # the target is the value a year on, nothing else
    split = (out["value"] < out["price"]) & (out["target"] > out["price"])  # only a year's growth apart, so always 持有
    assert (out.loc[split, "value"] * (1 + out.loc[split, "cost"]) > out.loc[split, "price"]).all() and set(out.loc[split, "rating"]) <= {"持有"}
    assert ((grown / out["price"] - 1) - out["expected"]).abs().max() < 1e-9
    assert (out["rating"] == "买入").sum() >= valuation.LEAST["buy"] and (out["rating"] == "卖出").sum() >= valuation.LEAST["sell"]
    one = valued(t, tuple(out[["buy_at", "sell_below"]].iloc[0]))  # a company's report reads the day's lines
    assert one["rating"].equals(out["rating"])


def test_the_lists_order_reads_the_value_grade_only_where_it_foretold():
    t = market().assign(f_value=np.linspace(0, 1, 40))
    cn, us = valued(t)["order"], valued(t.assign(market="us"))["order"]
    assert cn["C39"] > cn["C0"] and us["C39"] == pytest.approx(us["C0"])


def test_a_market_with_too_few_buys_fills_the_list_with_the_best():
    out = valued(market())  # everything fairly priced: nothing reaches 15%
    assert out["buy_at"].iloc[0] < valuation.BUY and (out["rating"] == "买入").sum() >= valuation.LEAST["buy"]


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
    out = valued(t)
    x, spread = out.loc["C5"].to_dict(), {"bear": (0.9, 0.8), "bull": (1.1, 1.2)}
    s = around.scenarios(x, spread)
    assert s["bear"] < x["over"] < s["bull"] and all(lo <= x[k] <= hi for k, (lo, hi) in s["sides"].items())
    assert s["sides"]["today"] == pytest.approx((0.835, 1.197), abs=1e-3) and s["sides"]["sales"] == pytest.approx((0.8, 1.3))
    assert s["sides"]["profit"] == pytest.approx((0.8 * 0.9, 1.3 * 1.1))  # the forecast's edge too
    assert s["bear"] == pytest.approx(sum(x[f"share_{k}"] * lo for k, (lo, _) in s["sides"].items()))
    # a quarter of the first fiscal year is left of the twelve months ahead; an average near zero can't blow the edge up
    street = {"estimates": {"0y": {"eps": 10, "eps_low": 9, "eps_high": 12}, "+1y": {"eps": 0.01, "eps_low": -1, "eps_high": 5}}}
    told = around.told(street, pd.Timestamp("2027-03-31"), pd.Timestamp("2026-12-30"))
    assert told["bear"][0] == pytest.approx(0.9 * 91 / 365, rel=0.01) and told["bull"] == pytest.approx((1.2 * 91 / 365 + 3 * 274 / 365, 3.0), rel=0.01)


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
    assert around.build({**x, "over": np.nan}, out, None, pd.Timestamp("2026-12-24"), 0.2) == {}
    assert len(around.closest(x, out)) == 10


def test_confidence_counts_the_three_signs():
    assert around.sure(0.2, 0.05, 1.05)["level"] == "高" and around.sure(0.2, 0.05, 1.3)["level"] == "中"
    assert around.sure(0.5, 0.05, 1.3)["level"] == "低" and around.sure(None, 0.05, 1.0)["level"] == "中"


def report_value() -> dict:
    side = lambda value, share, now=12.0, usual=11.0: {"value": value, "share": share, "now": now, "usual": usual, "own": True}
    return {"fair_value": 367.18, "price": 393.33, "currency": "USD", "market": "us", "target": 407.9, "cost_equity": 0.111, "dividend": 0.0, "analysts": 40.0,
            "expected_return": 0.037, "buy_at": 0.15, "sell_below": 0.0, "rating": "持有",
            "forecast": [{"year": 2026}], "street": {"target": 407.0, "range": [120.0, 600.0]},
            "estimates": {"sales": side(391.39, 0.22), "book": side(381.43, 0.22), "profit": side(383, 0.2),
                          "cash": side(28.5, 0.06, 0.011, 0.086), "today": side(393.33, 0.3, None, None)},
            "around": {"bear": 265.2, "bull": 500.2, "ranges": {k: [100.0, 450.0] for k in SIDES}, "spread": {"bear": 0.48, "bull": 1.9},
                       "profit_ahead": 7e9, "profit_needed": 7.7e9, "needed": {"ours": 0.058, "growth": 0.37, "edge": "most", "reached": 0.027, "of": 148},
                       "confidence": {"level": "低", "signs": {"calm": False, "steady": False, "near": True}, "volatility": 0.48, "moved": 0.103,
                                      "miss": 0.28, "from": "2018", "to": "2026"}}}


def test_the_report_words_the_weights_and_the_cash_flow_check():
    v = report_value()
    said = dict(compare.basis(v))
    assert "5 种估计的加权平均" in said["今天值多少"] and "按现金流 28.50美元（占 6%）" in said["今天值多少"] and "，今天的股价 393.33美元（占 30%）" in said["今天值多少"]
    assert "正常回报 11.1%" in said["一年后值多少"] and "潜在回报 +3.7%；15% 及以上是买入" in said["所以是持有"]
    assert "比现价低 93%。注意：现价要站得住" in said["和现金流对照"]
    v["estimates"]["cash"] = v["estimates"]["cash"] | {"value": None, "share": None}
    said = dict(compare.basis(v))
    assert "4 种估计" in said["今天值多少"] and "算不出现金流的价值" in said["和现金流对照"]
    row = valued(market()).loc["C20"].to_dict()
    e = rating.estimates(row)
    assert sum(e[k]["share"] for k in SIDES) == pytest.approx(1) and e["profit"]["now"] == pytest.approx(100 / 6)
    assert e["cash"]["now"] == row["rate_now"] and e["profit"]["own"]


def test_the_steps_from_the_brokers_target_to_ours_add_up():
    row = valued(market()).loc["C20"].to_dict()
    for x, on in ((row, "profit"), ({**row, "share_profit": 0.01}, "sales")):  # sales where the profit counts for little
        b = rating.bridge(x, 14.0)
        assert b["on"] == on and 14.0 + sum(b["steps"].values()) == pytest.approx(x["target"]) and sum(b["others"].values()) == pytest.approx(b["steps"]["rest"])
    v = report_value() | {"target": 300.0, "street": {"target": 407.0, "upside": 0.035, "ours_vs_street": 300 / 407 - 1, "bridge": {
        "on": "profit", "theirs": 15.0, "usual": 11.0, "now": 12.0, "ahead": 27.0, "coming": 25.0, "steps": {"multiple": -110.0, "year": 5.0, "rest": -2.0},
        "others": {"sales": 1.0, "book": 1.0, "cash": -5.0, "today": 1.0}}}}
    told = compare.street(v)
    assert told["main"] == "倍数" and "比它低 26%，主要因为券商的目标价相当于一年后预测利润的 15.0倍，市场过去半年平均付 11.0倍" in told["line"] and len(told["rows"]) == 3
    assert "相差不到 5%" in compare.street(v | {"target": 400.0, "street": v["street"] | {"ours_vs_street": 400 / 407 - 1}})["line"]


def test_the_report_says_how_far_the_value_could_be_off_and_what_the_price_assumes():
    v = report_value()
    assert compare.around(v) == "看差的情形值 265.20美元，看好的情形值 500.20美元；置信度低（历史上这样的公司，一年后的股价离我们估的目标价通常差 28%）"
    loss = v | {"estimates": {k: e | ({} if k in ("sales", "today") else {"value": None, "share": 0.0}) for k, e in v["estimates"].items()}}
    assert "折现率" in compare.scenarios(v) and not any(x in compare.scenarios(loss) for x in ("折现率", "利润按"))  # only what its value rests on
    assert "利润按最低的分析师预测（-52%）" in compare.scenarios(v) and "置信度低：股价一年的波动 48%（35% 以内，未达标）" in compare.confidence(v)
    a = compare.assumes(v, "USD")
    assert "利润要比预测高 10% 才撑得住现价" in a["said"] and "148 家公司，过去五年营收增长达到这个速度的占 3%" in a["said"]
    assert [now for _, now, _ in a["rows"]][-1] == "超过 +37.0%"
    svg = charts.comparison(v, [(compare.SIDE[k], v["estimates"][k], v["around"]["ranges"][k]) for k in SIDES], (214.0, 498.0))
    assert svg.count("<circle") == 7 and "我们的 12 个月目标价 408" in svg and "现价 393" in svg


def test_a_foreign_companys_place_counts_by_its_sales_outside_its_own_country():
    t = pd.DataFrame({"f_quality": [0.9, 0.9, 0.9, 0.1], "momentum": [0.8, 0.8, 0.8, 0.2], "f_value": 0.0, "abroad": [1.0, 0.2, 0.0, 0.0]},
                     ["American", "ImperialOil", "OneCountry", "WorstOneCountry"])
    assert valuation.place_in(t, "us").round(3).tolist() == [0.85, 0.57, 0.5, 0.5]
    assert valuation.place_in(t, "hk").round(3).tolist() == [0.567, 0.567, 0.567, 0.1]  # the other markets: ORDER alone


def test_a_company_listed_twice_has_one_forecast_whatever_the_rows_order(monkeypatch):
    r = pd.DataFrame({"analysts": [9, 9, 4, 12]}, index=["cn:601988", "hk:03988", "cn:600000", "hk:00998"])
    monkeypatch.setattr(valuation, "issuers", lambda r: pd.Series(["boc", "boc", "x", "x"], ["cn:601988", "hk:03988", "cn:600000", "hk:00998"]).reindex(r.index))
    monkeypatch.setattr(valuation.company, "currencies", dict)
    monkeypatch.setattr(valuation.company, "forecast", lambda x, fx: x | {"of": x["analysts"]})
    for rows in (r, r.iloc[::-1]):
        f = valuation.forecasts(rows.assign(line=rows.index))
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
    assert company.lasting("hk", "00966", day, 1.23, 4.0, 5.0) == pytest.approx(0.45 + (1.23 - 0.45) / 3)  # a yield beyond 9% counts a third
    assert (got["div_yield"] * got["price"]).tolist() == pytest.approx(got["dps_next"].tolist())
