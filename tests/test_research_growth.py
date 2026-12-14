"""Stage 38: one growth model for every company valued by a DCF (research/growth.py, fetch/gdp.py)."""

import json

import numpy as np
import pandas as pd
import pytest

from stockreport.fetch import gdp
from stockreport.research import growth as gr
from stockreport.research import value

YEARS = [str(y) for y in range(2009, 2026)]
AHEAD = 0.04


def use_history(monkeypatch, rows: dict, gdp_growth=lambda y: 0.04, columns=YEARS):
    """`rows` as every market's revenue history, on an economy growing at gdp_growth(year) up to 2026, then AHEAD."""
    level = {2009: 1e6}
    for y in range(2010, 2032):
        level[y] = level[y - 1] * (1 + (gdp_growth(y) if y <= 2026 else AHEAD))
    monkeypatch.setattr(gr, "panel", lambda market: pd.DataFrame(rows, index=columns).T)
    monkeypatch.setattr(gr, "economy", lambda area: {"level": level, "now": 2026, "ahead": AHEAD})
    for f in (gr.windows, gr.records, gr.top_share):
        f.cache_clear()
    return level


def steady(n: int, rate: float = 0.04, size=lambda i: 100.0 * 1.02 ** i, years=len(YEARS)) -> dict:
    return {f"f{i:03d}": [size(i) * (1 + rate) ** t for t in range(years)] for i in range(n)}


def mixed(n: int = 700, seed: int = 38) -> dict:
    """Companies of every size whose growth varies a lot between them and lasts in part."""
    rng, out = np.random.default_rng(seed), {}
    for i in range(n):
        own, r = rng.normal(0.06, 0.15), [float(np.exp(rng.normal(6, 1.5)))]
        for _ in YEARS[1:]:
            r.append(r[-1] * float(np.exp(np.clip(own + rng.normal(0, 0.1), -0.6, 0.8))))
        out[f"m{i:03d}"] = r
    return out


@pytest.fixture(autouse=True)
def clear():
    yield
    for f in (gr.windows, gr.records, gr.top_share, gr.economy, gr.gaps, gr.persistence):
        getattr(f, "cache_clear", lambda: None)()


def test_the_history_keeps_failures_and_leaves_out_the_bought_and_the_faulty(monkeypatch):
    rows = steady(20)
    base = rows["f000"]
    rows["failed"] = base[:9] + [base[8] * 0.3] + [np.nan] * 7  # fell to under half its peak, then stopped
    rows["bought"] = base[:10] + [np.nan] * 7  # stopped with its revenue intact: most likely bought
    rows["unit"] = base[:6] + [base[5] * 1000] + [base[5] * 1000 * 1.1 ** t for t in range(1, 11)]  # a 1,000-fold year
    rows["hole"] = base[:6] + [np.nan] + base[7:]
    use_history(monkeypatch, rows)
    w = gr.windows("us")
    assert w["years"] == 10 and w["starts"] == (2010, 2015)
    assert {"bought", "unit", "hole"}.isdisjoint(w["code"])
    assert w["failed"][w["code"] == "failed"].all() and not w["failed"][w["code"] == "f003"].any()
    c = gr.group("us", 100.0, 0.04)
    assert 0 < c["failed_share"] < 1 and c["weight"].sum() == pytest.approx(1.0)
    assert gr.share_at_least(c, -0.99) == pytest.approx(1 - c["failed_share"])  # a failed one never got there


def test_growth_and_size_are_in_todays_money(monkeypatch):
    # every company keeps its share of an economy that grew 20% a year to 2015 and 5% since: each path grows as the
    # economy is forecast to, and its size is the same whichever year it starts from
    boom = lambda y: 0.20 if y <= 2015 else 0.05
    level = use_history(monkeypatch, steady(20), boom)
    share = {c: [x[0] * level[int(y)] / level[2009] for y in YEARS] for c, x in steady(20).items()}
    use_history(monkeypatch, share, boom)
    w = gr.windows("us")
    assert w["growth"] == pytest.approx(np.full_like(w["growth"], AHEAD)) and w["pace"] == pytest.approx(0.0, abs=1e-12)
    for c in ("f000", "f019"):
        assert np.ptp(w["size"][w["code"] == c]) == pytest.approx(0.0, abs=1e-9)
        assert np.exp(w["size"][w["code"] == c][0]) == pytest.approx(share[c][0] * level[2026] / level[2009])


def test_a_short_history_gives_shorter_paths_on_three_start_years(monkeypatch):
    use_history(monkeypatch, steady(20, years=11), columns=YEARS[6:])  # 2015-2025, as HK's
    w = gr.windows("hk")
    assert w["years"] == 7 and w["starts"] == (2016, 2018)
    assert np.isnan(w["growth"][:, 7:]).all() and not np.isnan(w["growth"][:, :7]).any()
    c = gr.group("hk", 100.0, 0.04)
    assert len(c["central"]) == 7  # the paths' centre for the years measured


def test_a_growth_gap_keeps_what_companies_kept(monkeypatch):
    # 300 companies grow with the economy but for one burst of 30% for one year, then half of it for a year; 150 others
    # burst two years running and keep 80%, then 40%: each spell its own shares, the longer ones the last measured's
    n = len(YEARS)
    def company(i, spell, kept):
        g, at = [0.04] * n, 6 + i % 3
        for t, s in enumerate([1.0] * spell + kept):
            g[at + t] = 1.04 * (1.30 / 1.04) ** s - 1
        return list(np.cumprod([2e9] + [1 + x for x in g[1:]]))
    rows = {f"a{i}": company(i, 1, [0.5]) for i in range(300)} | {f"b{i}": company(i, 2, [0.8, 0.4]) for i in range(150)}
    use_history(monkeypatch, rows)
    monkeypatch.setattr(gr, "panel", lambda market: pd.DataFrame(rows, index=YEARS).T)
    for f in (gr.gaps, gr.persistence):
        f.cache_clear()
    d = gr.gaps("us")
    first = d[(d["code"].str[0] == "a") & (d["spell"] == 1)]
    assert len(first) == 300 and gr.shares(first)[:3] == pytest.approx([0.5, 0.0, 0.0], abs=1e-6)
    p = gr.persistence("USA")["above"]
    assert len(p) == gr.SPELLS and all(a >= b for row in p for a, b in zip(row, row[1:]))
    assert p[2] == p[3] == p[4]  # under 100 companies: the shorter spell's


def test_weights_fall_with_distance_and_count_each_company_once():
    rng = np.random.default_rng(1)
    size, pace = rng.normal(0, 1.0, 4000), rng.normal(0, 0.2, 4000)
    code = np.array([f"c{i}" for i in range(2000)] * 2)
    w, effective = gr.weigh(size, pace, code)
    assert w.sum() == pytest.approx(1.0) and effective == pytest.approx(gr.COMPANIES, abs=0.5)
    far = size ** 2 + (gr.SPEED * pace) ** 2
    reach = far[w > 0].max()
    assert (w[far > reach] == 0).all() and np.abs(size[w > 0]).max() < np.log(gr.REACH)
    once = {}
    for c, x in zip(code, w):
        once[c] = once.get(c, 0.0) + x
    single, alone = gr.weigh(size[:2000], pace[:2000], code[:2000])
    assert single.sum() == pytest.approx(1.0) and alone == pytest.approx(gr.COMPANIES, abs=0.5)
    # the same windows again as a second start year of each company change nothing: a company counts once
    twice, again = gr.weigh(np.tile(size[:2000], 2), np.tile(pace[:2000], 2), np.tile(code[:2000], 2))
    assert again == pytest.approx(alone, abs=1e-6)
    assert twice[:2000] + twice[2000:] == pytest.approx(single, abs=1e-9)


def test_the_effective_number_is_kishs():
    # 15 companies at the same distance weigh the same: 15 effective; one far closer than the rest brings it down
    code = np.array([f"c{i}" for i in range(15)])
    assert gr.weigh(np.full(15, 0.1), None, code)[1] == pytest.approx(15)
    near = gr.weigh(np.array([0.0] + [1.0] * 14), None, code)
    top = np.array([1.0] + [1 - (1 / np.log(gr.REACH)) ** 2] * 14)
    assert near[1] == pytest.approx(top.sum() ** 2 / (top ** 2).sum())


def test_the_largest_company_uses_the_largest_and_never_much_smaller_ones(monkeypatch):
    # 300 small companies that grew 30% a year, 12 large ones at 4%: a company of the large ones' size, forecast to
    # grow 30%, takes the large ones' growth, and says how few they are
    rows = steady(300, rate=0.30, size=lambda i: 100.0 + i)
    rows |= {f"big{i:02d}": [1e6 * 1.05 ** i * 1.04 ** t for t in range(len(YEARS))] for i in range(12)}
    use_history(monkeypatch, rows)
    c = gr.group("us", 2.0e6, 0.30)
    assert c["firms"] <= 12 and c["thin"] and c["smallest"] > 1 / gr.REACH and c["central"] == pytest.approx([AHEAD] * 10)
    # beyond every company in the history by more than REACH: the FLOOR largest, every one with some weight
    huge = gr.group("us", 1e8, 0.30)
    assert huge["firms"] == gr.FLOOR and huge["larger"] == 0 and huge["thin"] and huge["central"] == pytest.approx([AHEAD] * 10)
    # among the small ones there are enough: not thin
    assert not gr.group("us", 200.0, 0.30)["thin"]
    few = np.array([2.0, 2.5, 3.0])  # fewer than FLOOR in the history at all: each counts
    assert (gr.weigh(few, None, np.array(["a", "b", "c"]))[0] > 0).all()


def test_a_companys_growth_is_set_against_the_gdp_growth_of_its_year(monkeypatch):
    # GDP grows 12% in 2026 and AHEAD after it. Every company grew 8 points faster than GDP every year but two groups:
    # a company growing 12% now keeps pace with this year's GDP; one whose forecast ends in 2028 compares with AHEAD
    rows = {f"p{i:02d}": [100.0 * 1.02 ** i * 1.04 ** t for t in range(len(YEARS))] for i in range(40)}
    level = use_history(monkeypatch, rows, lambda y: 0.12 if y == 2026 else 0.04)
    seen, weigh = [], gr.weigh
    monkeypatch.setattr(gr, "weigh", lambda size, pace, code: seen.append((size, pace)) or weigh(size, pace, code))
    gr.group("us", 150.0, 0.12)
    assert seen[-1][1] == pytest.approx(gr.windows("us")["pace"])  # no gap: its growth is the year's
    gr.group("us", 150.0, AHEAD, 2)
    assert seen[-1][1] == pytest.approx(gr.windows("us")["pace"])  # 2028's GDP growth is AHEAD
    assert seen[-1][0] == pytest.approx(gr.windows("us")["size"] - np.log(150.0 / (level[2028] / level[2026])))  # in today's money


def test_a_company_without_revenue_or_a_rate_for_its_currency_has_no_group(monkeypatch):
    use_history(monkeypatch, steady(20))
    assert all(gr.group("us", r, 0.1) is None for r in (None, 0.0, -5.0, float("nan")))
    plain = gr.group("us", 100.0, None)["central"]
    assert gr.group("us", 100.0, float("nan"))["central"] == plain == gr.group("us", 100.0, -1.0)["central"]  # no growth known


def test_no_path_beats_the_fastest_of_that_size_or_larger(monkeypatch):
    rows = steady(40, rate=0.04, size=lambda i: 1000.0 * 1.05 ** i)  # 1,000 to 6,700: as the economy
    rows["fast"] = [900.0 * 1.25 ** t for t in range(len(YEARS))]  # smaller, and far faster
    use_history(monkeypatch, rows)
    level = gr.economy("USA")["level"]
    # the fast one's own sizes over the years, in 2026's money: from 2009 to its largest start
    sizes = [np.log(900.0 * 1.25 ** t * level[2026] / level[2009 + t]) for t in range(7)]
    free = gr.limits("us", sizes[0])
    assert free[9] == pytest.approx((1.25 / 1.04) ** 10 * (1 + AHEAD) ** 10)  # it is the fastest of its size or larger
    above = np.log(np.exp(sizes[-1]) * 3)  # larger than it ever was with 10 years ahead, and ten steady ones are too
    most = gr.limits("us", above)
    assert (np.diff(most) >= 0).all()  # more years never allow less
    c = gr.group("us", float(np.exp(sizes[2])), 0.25)
    grown = np.cumprod(1 + c["growth"], axis=1)
    assert (grown[~c["failed"]] <= gr.limits("us", sizes[2]) * (1 + 1e-9)).all()
    # fewer than FLOOR companies that large: the FLOOR largest set it, so one slow giant isn't the limit
    assert gr.limits("us", np.log(1e12)) == pytest.approx(gr.limits("us", np.log(1e11)))


def test_no_path_passes_the_largest_share_of_world_output_on_file(monkeypatch):
    rows = steady(40, rate=0.10, size=lambda i: 1000.0 * 1.01 ** i)
    use_history(monkeypatch, rows)
    top = gr.top_share()
    world = gr.economy("WLD")["level"]
    assert top == pytest.approx(max(x[-1] for x in rows.values()) / world[2025])
    usd = top * world[2026] / 1.5  # a company at two thirds of the largest share today
    most = gr.limits("us", np.log(1500.0), 0, usd)
    assert most[0] * usd <= top * gr.level(gr.economy("WLD"), 2027) * (1 + 1e-9)
    assert most[9] == pytest.approx(1.5 * (1 + AHEAD) ** 10)
    later = gr.limits("us", np.log(1500.0), 2, usd)  # starting 2 years on, world output is two years larger
    assert later[9] == pytest.approx(most[9] * (1 + AHEAD) ** 2)
    c = gr.group("us", 1500.0, 0.10, 0, usd)
    assert c["limited"] > 0 and (np.cumprod(1 + c["growth"], axis=1) <= most * (1 + 1e-9)).all()


def mean_multiple(c: dict) -> float:
    return float(np.prod(1 + np.array(c["central"])))


def jumps(at, points: list[float]) -> np.ndarray:
    """The size of each move between points one after another, in logs."""
    return np.abs(np.diff(np.log([at(x) for x in points])))


@pytest.mark.parametrize("line", [0.0, 0.20, 0.50])
def test_nothing_steps_at_an_old_growth_band(monkeypatch, line):
    # from a point below each old line to a point above it (19% to 21%), a tenth of a point at a time: every move is
    # small, and the one over the line is like the others. Growth still counts: the slope is real, a step isn't
    use_history(monkeypatch, mixed())
    at = lambda g: mean_multiple(gr.group("us", 900.0, g))
    assert at(line + 1e-4) == pytest.approx(at(line - 1e-4), rel=0.005)
    moves = jumps(at, [line + (i - 10.5) / 1000 for i in range(22)])
    assert moves.max() < 0.03 and moves[10] <= np.sort(moves)[-3] * 1.5  # moves[10] crosses the line


def test_nothing_steps_at_an_old_size_fifth(monkeypatch):
    use_history(monkeypatch, mixed())
    latest = pd.DataFrame(mixed(), index=YEARS).T[YEARS[-1]]
    at = lambda r: mean_multiple(gr.group("us", r, 0.10))
    for q in (0.2, 0.4, 0.6, 0.8):
        edge = float(latest.quantile(q))
        assert at(edge * 1.0001) == pytest.approx(at(edge * 0.9999), rel=0.005)
        assert jumps(at, [edge * (1 + (i - 5.5) / 200) for i in range(12)]).max() < 0.05  # half a percent of size at a time


def test_the_type_names_set_nothing_and_growth_moves_no_margin(monkeypatch):
    use_history(monkeypatch, steady(5))
    monkeypatch.setattr(gr, "persistence", lambda area: {"above": [[0.5]] * 5, "below": [[0.5]] * 5})
    names = ("ordinary", "fast_grower", "loss_making")
    assert len({id(value.METHODS[n]) for n in names}) == 1
    side = {"years": 1, "rate": 0.9, "sizes": [0.045, 0.09, 0.18], "groups": [[[0.9]] * 3] * 3}
    f = {"valuation": {"ttm": {"revenue": 100.0, "ni": 8.0, "pretax": 10.0}}, "summary": {}, "market": "us",
         "history": [{"ebit_margin": m} for m in [-0.05] + [0.10] * 7]}
    k = {"ebit": 10.0, "shares": 10.0, "ind_margin": 0.2, "mature_margin": 0.2, "margin_fade": {"above": side, "below": side}}
    cons = {"eps": [], "revenue": []}
    target = lambda g, kind="ordinary": value.paths(f | {"summary": {"rev_cagr_3y": g}}, k, kind, cons, 0.02)["target_margin"]
    # a loss year on record and any growth: its own median, whatever the name (measured: backtest/growth.py `losses`)
    assert [target(g, n) for g in (0.10, 0.19, 0.21, 0.60) for n in ("ordinary", "fast_grower")] == pytest.approx([0.10] * 8)
    # a trailing loss counts in proportion, all of it from 3 points
    own = pd.Series([0.10] * 8)
    assert [value.young_share(own, m) for m in (0.01, 0.0, -0.015, -0.03, -0.5)] == pytest.approx([0, 0, 0.5, 1, 1])
    assert value.young_share(own[:4], 0.1) == 1.0 and value.young_share(-own, 0.1) == 1.0
    # and so does the capital its revenue takes
    h = {"history": [{"revenue": 200.0, "equity": 100.0, "debt": 0.0, "cash": 0.0}] * 5, "valuation": {"balance": {}}}
    s2c = [value.sales_to_capital(h, {"ind_sales_to_capital": 1.0}, y)[0] for y in (0.0, 1e-6, 0.5, 1 - 1e-6, 1.0)]
    assert s2c == pytest.approx([2.0, 2.0, 4 / 3, 1.0, 1.0], abs=1e-4)


def cyclical(rate: float) -> dict:
    """An economy-driven cyclical (a margin that fell below half its median in a flat year) whose 10 years' revenue
    grew `rate` a year across the cycle: the second five years' average over the first's."""
    rev = [100.0] * 5 + [100.0 * (1 + rate) ** 5] * 5
    margins = [0.2, 0.2, 0.02] + [0.2] * 7
    return {"kind": "general", "market": "us", "name": "X", "damodaran": {"industry": "Semiconductor", "sector": "Information Technology"},
            "summary": {"rev_cagr_3y": 0.10}, "consensus": {}, "valuation": {"ttm": {"revenue": rev[-1]}},
            "history": [{"period": f"{2016 + i}-12-31", "revenue": r, "ebit_margin": m, "ni": r * m, "dps": None} for i, (r, m) in enumerate(zip(rev, margins))]}


def test_a_cyclical_turns_into_a_growing_business_gradually():
    kind = lambda g: value.kind_of(cyclical(g), {"ebit": 20.0}, 0.06)[0]
    share = lambda g: value.cycle_share(cyclical(g))
    assert value.cycle_growth(cyclical(0.22)) == pytest.approx(0.22)
    assert [kind(g) for g in (0.10, 0.199, 0.201, 0.249)] == ["cyclical"] * 4 and kind(0.251) != "cyclical"
    assert share(0.10) == share(0.199) == 0.0 and share(0.201) == pytest.approx(0.02, abs=1e-6)
    assert share(0.249) == pytest.approx(0.98, abs=1e-6) and share(0.251) == 1.0  # at the line it is all growing
    ore = cyclical(0.24) | {"damodaran": {"industry": "Metals & Mining", "sector": "Materials"}}
    assert value.cycle_share(ore) == 0.0 and value.kind_of(ore, {"ebit": 20.0}, 0.06)[0] == "cyclical"  # its revenue is its price


def test_a_dividend_payer_stays_one_at_any_growth():
    # 20% growth used to come before the payout: a utility, or a company paying out 80% of its profit, crossing it
    # changed its main method from the dividend discount to the DCF (PG&E -83%)
    h = [{"period": f"{2016 + i}-12-31", "revenue": 100.0, "ebit_margin": 0.3, "ni": 10.0, "dps": 8.0, "shares": 1.0} for i in range(10)]
    f = lambda sector, g: {"kind": "general", "market": "us", "name": "X", "consensus": {}, "history": h,
                           "damodaran": {"industry": "Utility (General)" if sector == "Utilities" else "Food Processing", "sector": sector},
                           "summary": {"rev_cagr_3y": g, "rev_cagr_5y": 0.02}, "valuation": {"ttm": {"revenue": 100.0}}}
    for sector in ("Utilities", "Consumer Staples"):
        assert {value.kind_of(f(sector, g), {"ebit": 30.0}, 0.06)[0] for g in (0.19, 0.21, 0.60)} == {"income"}
    less = [x | {"dps": 1.0} for x in h]  # a company that pays out little: ordinary, then a name, on one playbook
    other = lambda g: value.kind_of(f("Consumer Staples", g) | {"history": less}, {"ebit": 30.0}, 0.06)[0]
    assert (other(0.19), other(0.21)) == ("ordinary", "fast_grower") and value.METHODS["ordinary"] is value.METHODS["fast_grower"]


def test_where_the_paths_take_over():
    f = {"valuation": {"ttm": {"revenue": 100.0}}, "latest": {"revenue": 60.0, "revenue_prior": 50.0},
         "history": [{"revenue": 80.0}, {"revenue": 100.0}], "summary": {"rev_cagr_3y": 0.9}}
    two = {"eps": [1.0, 2.0], "revenue": [130.0, 143.0]}
    assert value.handover(f, {}, "ordinary", two) == (pytest.approx(143.0), pytest.approx(0.10), 2)  # its last forecast year's
    one = {"eps": [1.0, 2.0], "revenue": [130.0, None]}  # the profit forecast past the revenue ones isn't a year
    assert value.handover(f, {}, "ordinary", one) == (pytest.approx(130.0), pytest.approx(0.30), 1)
    none = {"eps": [], "revenue": []}
    assert value.handover(f, {}, "fast_grower", none) == (100.0, pytest.approx(0.20), 0)  # the latest trend, not 90%
    assert value.latest_growth(f | {"latest": {}}) == pytest.approx(0.25)  # else the last fiscal year's
    assert value.latest_growth(f | {"latest": {}, "history": [{"revenue": None}, {"revenue": 5.0}]}) is None


def test_the_history_leaves_out_wrong_units_financials_and_second_lines(monkeypatch, tmp_path):
    (tmp_path / "history").mkdir()
    rows = []
    for cik, revenue, ni, equity in (("1.0", 8e10, -7e6, 6e7), ("2.0", 5e9, 4e8, 2e9), ("3.0", 7e9, 5e8, 9e9), ("4.0", 6e9, 3e8, 1e9),
                                     ("5.0", 9e9, 0.0, 0.0)):  # zeros are unfilled, not a small profit
        rows += [{"year": y, "cik": cik, "name": cik, "revenue": revenue * 1.01 ** i, "ni": ni, "equity": equity} for i, y in enumerate(YEARS)]
    pd.DataFrame(rows).to_csv(tmp_path / "history" / "us_frames.csv.gz", index=False)
    pd.DataFrame({"code": ["2", "3", "4"], "sic": [3674, 6021, 6324]}).to_csv(tmp_path / "history" / "us_sic.csv.gz", index=False)
    monkeypatch.setattr(gr, "DATA", tmp_path)
    assert list(gr.panel("us").index) == ["2", "4", "5"]  # the wrong units and the bank are out; the health insurer stays
    table = pd.DataFrame({"00011": [1.0, 2.0], "00700": [5.0, 6.0], "80011": [1.0, 2.0], "80700": [5.0, 6.0], "00001": [7.0, 9.0]},
                         index=["2024", "2025"]).T
    monkeypatch.setattr(gr.fade, "revenue_table", lambda market: table)
    monkeypatch.setattr(gr, "financials", lambda market: {"00011"})
    assert sorted(gr.panel("hk").index) == ["00001", "00700"]  # 80700 is 00700's line, and 80011 a bank's


def test_gdp_is_the_world_banks_then_the_dated_forecasts(monkeypatch):
    payload = [{"page": 1}, [{"countryiso3code": "USA", "date": "2025", "value": 100.0}, {"countryiso3code": "USA", "date": "2024", "value": 90.0},
                             {"countryiso3code": "USA", "date": "2026", "value": None}]]
    have = gdp.actual(json.loads(json.dumps(payload)))
    assert sorted(have["year"]) == [2024, 2025]
    t = gdp.extend(have, {"USA": {"2025": 0.5, "2026": 0.10, "2027": 0.05, "2028": 0.05}})
    assert t["gdp"].tolist() == pytest.approx([90.0, 100.0, 110.0, 115.5, 121.275])  # 2025's forecast gives way to its figure
    assert t["forecast"].tolist() == [False, False, True, True, True]
    monkeypatch.setattr(gdp, "load", lambda: t)
    gr.economy.cache_clear()
    e = gr.economy("USA")
    assert e["now"] == 2026 and e["ahead"] == pytest.approx(0.05)  # today's year is the one after the last figure
    assert gr.level(e, 2027) == pytest.approx(115.5) and gr.level(e, 2030) == pytest.approx(121.275 * 1.05 ** 2)
    monkeypatch.setattr(gdp, "load", lambda: gdp.extend(have, {"USA": {"2026": 0.10}}))
    gr.economy.cache_clear()
    with pytest.raises(RuntimeError, match="update config.toml"):  # the Outlook ran out: said, not guessed
        gr.economy("USA")
    monkeypatch.setattr(gdp, "load", lambda: gdp.extend(have[have["year"] == 2024], {"USA": {"2026": 0.1, "2027": 0.1}}))
    gr.economy.cache_clear()
    with pytest.raises(RuntimeError, match="figures end in 2024"):  # or starts too late for the figures there are
        gr.economy("USA")


def test_the_gdp_table_is_fetched_when_there_is_none_yet(monkeypatch, tmp_path):
    # the first report after the merge, on a fact sheet an older version built that day: its build never fetched it
    target, fetched = tmp_path / "gdp.csv", []
    def update(today):
        fetched.append(today)
        pd.DataFrame({"area": ["USA"], "year": [2025], "gdp": [100.0]}).to_csv(target, index=False)
    monkeypatch.setattr(gdp, "path", lambda: target)
    monkeypatch.setattr(gdp, "update", update)
    assert gdp.load()["year"].min() == 2025 and len(fetched) == 1
    gdp.load()
    assert len(fetched) == 1  # it is there now: facts.build refreshes it monthly
