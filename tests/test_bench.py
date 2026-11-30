"""The valuation bench (stage 36): the split, the dates and the interval."""

import numpy as np
import pandas as pd

from backtest import bench


def codes(n=3000):
    return [f"{i:06d}" for i in range(n)]


def test_split_is_stable_and_by_code_alone():
    first = [bench.held("cn", c) for c in codes()]
    again = [bench.held("cn", c) for c in reversed(codes())][::-1]  # another order: the same answer per code
    assert first == again
    assert 0.30 < np.mean(first) < 0.37  # about a third held out
    assert bench.split_of("us", "NVDA") == bench.split_of("us", "NVDA")


def test_split_has_no_overlap():
    dev = {c for c in codes() if bench.split_of("hk", c) == "dev"}
    held = {c for c in codes() if bench.split_of("hk", c) == "held"}
    assert not dev & held and dev | held == set(codes())


def test_systematic_draw_is_fixed_by_the_seed():
    rows = pd.DataFrame({"x": range(100)})
    a = bench.systematic(rows, 10, np.random.default_rng([bench.SEED, 0]))
    b = bench.systematic(rows, 10, np.random.default_rng([bench.SEED, 0]))
    assert list(a["x"]) == list(b["x"]) and len(a) == 10 and a["x"].is_monotonic_increasing


def test_development_rows_end_before_the_held_out_years():
    code = next(c for c in codes() if not bench.held("us", c))
    assert bench.months_after("2020-06", 36) == "2023-06-30"
    assert bench.in_dev("us", code, "2020-06-30", 36)
    assert not bench.in_dev("us", code, "2020-06-30", 37)
    assert not bench.in_dev("us", code, "2023-06-30", 12)  # its window ends after OUTCOME_END
    gone = next(c for c in codes() if bench.held("us", c))
    assert not bench.in_dev("us", gone, "2018-06-30", 12)


def test_own_multiples_use_nothing_from_later():
    months = [bench.months_after("2015-06", i) for i in range(1, 80)]
    hist = pd.DataFrame({"code": "A", "date": months, "pe": 10.0, "pb": 2.0})
    later = hist["date"] > "2020-06-30"
    hist.loc[later, ["pe", "pb"]] = [1000.0, 500.0]  # after the date: must not move its median
    t = bench.own_multiples(hist, "2020-06-30")
    assert t.loc["A", "pe_med"] == 10.0 and t.loc["A", "pb_med"] == 2.0
    assert t.loc["A", "pe_n"] == 60
    short = bench.own_multiples(hist, "2017-06-30")  # 24 months only: under the 36 needed
    assert np.isnan(short.loc["A", "pe_med"])


def test_block_interval():
    assert bench.block_interval(np.full(8, 0.05), 1) == (0.05, 0.05)
    assert all(np.isnan(bench.block_interval(np.arange(5.0), 3)))  # fewer than two blocks' dates: no interval
    x = np.random.default_rng(1).normal(0.02, 0.05, 40)
    lo, hi = bench.block_interval(x, 2)
    assert lo < x.mean() < hi and hi - lo < 0.05
    assert bench.block_interval(x, 2) == (lo, hi)  # seeded: the same interval every run


def test_a_company_with_a_development_line_is_not_held_out(monkeypatch):
    held = next(c for c in codes() if bench.held("cn", c))
    other_held = next(c for c in codes() if bench.held("hk", c))
    other_dev = next(c for c in codes() if not bench.held("hk", c))
    monkeypatch.setattr(bench.issuers, "map", {("cn", held): 1, ("hk", other_dev): 1, ("cn", "x"): 2}, raising=False)
    assert not bench.held_company("cn", held)  # its H line is in development: the company is development's
    monkeypatch.setattr(bench.issuers, "map", {("cn", held): 1, ("hk", other_held): 1}, raising=False)
    assert bench.held_company("cn", held)
    assert not bench.held_company("hk", other_dev)
