"""Stage 37: how a margin gap closes, by its size and how long it has lasted (fade.margin_fade); stage 26: an A+H line
too short to read its own margins."""

from datetime import date

import pandas as pd
import pytest

from stockreport.research import compare, fade, rating, value

def side(shares: list[list[float]], rate: float) -> dict:
    """One measured year: shares[size group][spell - 1]; afterwards the general rate."""
    return {"years": 1, "rate": rate, "sizes": [0.04, 0.10, 0.20], "groups": [[[x] for x in row] for row in shares]}


KEEP = {"margin_fade": {"above": side([[0.5, 0.6, 0.7], [0.4, 0.6, 0.9], [0.2, 0.5, 0.8]], 0.8),
                        "below": side([[0.6] * 3] * 3, 0.6)}}
K = {"ebit": 30.0, "shares": 10.0, "ind_margin": 0.1, "tax_effective": 0.25} | KEEP
CONS = {"eps": [2.25], "revenue": [100.0], "eps0": 2.25}


@pytest.fixture(autouse=True)
def economy(monkeypatch):
    monkeypatch.setattr(value.growth_model, "economy", lambda area: {"ahead": 0.05, "now": 2026, "level": {y: 1.0 for y in range(2000, 2032)}})
    monkeypatch.setattr(value.growth_model, "persistence", lambda area: {"above": [[0.5]] * 5, "below": [[0.5]] * 5})


def sheet(margins):
    return {"valuation": {"ttm": {"revenue": 100.0, "ni": 22.5, "pretax": 30.0}, "balance": {}}, "summary": {}, "market": "cn",
            "history": [{"ebit_margin": x} for x in margins]}


def test_a_gap_is_grouped_by_its_size_and_how_long_it_has_lasted():
    d = pd.DataFrame({"gap": [0.04, 0.10, 0.20, 0.20], "later": [0.02, 0.05, 0.10, 0.10], "start": ["2020"] * 4,
                      "prev1": [0.01, 0.05, 0.05, 0.02], "prev2": [0.05, 0.01, 0.04, 0.05]})
    g = fade.grouped(d, "above")
    assert list(g["size"]) == [0, 1, 2, 2] and list(g["spell"]) == [1, 2, 3, 1]  # a break in the run starts it again
    below = fade.grouped(d.assign(gap=-d["gap"], later=-d["later"], prev1=-d["prev1"], prev2=-d["prev2"]), "below")
    assert list(below["spell"]) == [1, 2, 3, 1] and list(below["kept"]) == pytest.approx([0.5] * 4)


def test_a_share_that_falls_then_rises_is_not_a_fade():
    stage26 = [0.90, 0.82, 0.82, 0.79, 0.82, 0.91, 0.97]  # the US gaps above the median (the review's V5)
    assert not fade.is_fade(stage26, [0.03] * 7) and fade.is_fade(stage26, [0.15] * 7)  # the second within its noise
    assert fade.is_fade([0.9, 0.7, 0.5], [0.0] * 3)


def test_margin_gaps_among_counts_the_chosen_companies_with_the_whole_tables_drift():
    years = [str(y) for y in range(2010, 2019)]
    m = pd.DataFrame({y: [0.10, 0.10, 0.10] for y in years}, index=["a", "b", "c"])
    m.loc["a", "2015"] = 0.20
    m.loc["b", "2015"] = 0.20
    among = pd.DataFrame({y: [True, False, True] for y in years}, index=m.index)
    d = fade.margin_gaps(m, 5, False, 3, "above", among=among)
    assert list(d.index) == ["a"] and d["gap"].iloc[0] == pytest.approx(0.10)


def history(years: int, seed: int = 3) -> pd.DataFrame:
    """300 companies at 10% with a little noise; a third of them step up 20 points in a staggered year: the first 80
    for one year (then back at once), the last 20 for good."""
    import numpy as np
    rng = np.random.default_rng(seed)
    m = 0.10 + rng.normal(0, 0.004, (300, years))
    for n in range(100):
        start = 3 + n % (years - 5)
        m[n, start:start + 1 if n < 80 else years] += 0.20
    return pd.DataFrame(m, columns=[str(2005 + y) for y in range(years)], index=[f"c{n}" for n in range(300)])


def fresh_fade(monkeypatch, table, market="cn"):
    fade.margin_fade.cache_clear()
    monkeypatch.setattr(fade, "margin_table", lambda _: table)
    try:
        return fade.margin_fade(market)
    finally:
        fade.margin_fade.cache_clear()


def test_the_margin_fade_stops_at_the_years_with_enough_starts(monkeypatch):
    f = fresh_fade(monkeypatch, history(17))["above"]
    assert f["years"] == 5  # the 8-year median from the 8th of 17 years: 9 starts one year on, 5 starts five years on
    assert all(a >= b for g in f["groups"] for c in g for a, b in zip(c, c[1:]))  # every group a fade
    assert 0 < f["rate"] <= 1 and f["rate"] == pytest.approx(f["general"][-1] ** (1 / 5))
    hk = fresh_fade(monkeypatch, history(11), "hk")["above"]
    assert hk["years"] == 1  # the 5 years' median before, 11 years: 5 starts one year on, 4 two years on


def test_a_thin_group_takes_the_general_share(monkeypatch):
    f = fresh_fade(monkeypatch, history(17))["above"]
    for z in range(3):
        for sp in range(3):
            if f["counts"][z][sp] < 2:
                assert f["groups"][z][sp] == f["general"] and not f["used"][z][sp]


def test_kept_reads_between_sizes_then_the_general_rate():
    f = KEEP["margin_fade"]["above"]
    assert fade.kept(f, 0.20, 3, 3) == pytest.approx([0.8, 0.8 * 0.8, 0.8 * 0.8 ** 2])  # one measured year, then 80%
    assert fade.kept(f, 0.60, 3, 1) == pytest.approx([0.8])  # past the largest group's median: that group's share
    mid = fade.kept(f, (0.10 * 0.20) ** 0.5, 3, 1)[0]
    assert mid == pytest.approx(0.85)  # halfway in logs between 10 and 20 points: no step at a size line
    assert fade.kept(f | {"years": 0}, 0.20, 1, 2) == pytest.approx([0.8, 0.64])  # nothing measured: the general rate
    # stage 47: what is left of a gap 5 years on is still there 10 years on (measured: backtest/forecast.py `margins`)
    assert fade.kept(f, 0.20, 3, 10)[4:] == pytest.approx([0.8 ** 5] * 6)


@pytest.mark.parametrize("margins,spell,share", [
    ([0.20] * 5 + [0.30] * 3, 3, 0.9),  # three reported years 10 points above the 8-year median
    ([0.20] * 6 + [0.30] * 2, 2, 0.6),  # two
    ([0.20] * 5 + [0.30, 0.215, 0.30], 1, 0.4),  # a year back within 3 points starts it again
    ([0.20] * 8, 1, 0.4),  # a gap only the forecast opens is new
])
def test_a_gap_fades_by_its_size_and_duration(margins, spell, share):
    p = value.paths(sheet(margins), K, "ordinary", CONS, 0.02)
    assert p["target_margin"] == pytest.approx(0.20) and p["margin_spell"] == spell and p["margin_gap"] == pytest.approx(0.1)
    assert p["margin"][1:] == pytest.approx([0.2 + 0.1 * share * 0.8 ** min(t, 4) for t in range(9)])  # held from year 5


def test_the_gaps_size_is_read_after_tax():
    # a 20-point operating gap at a 50% tax is 10 points of net margin, the history's unit; its spell too (4 points
    # each year are 2 after tax: not a gap)
    taxed = K | {"tax_marginal": 0.5}
    p = value.paths(sheet([0.10] * 5 + [0.30] * 3), taxed, "ordinary", CONS, 0.02)
    assert p["margin_gap"] == pytest.approx(0.2) and p["margin"][1] == pytest.approx(0.1 + 0.2 * 0.9)  # the 10-point group's
    small = value.paths(sheet([0.26] * 5 + [0.30] * 3), taxed, "ordinary", CONS, 0.02)
    assert small["margin_spell"] == 1 and value.paths(sheet([0.26] * 5 + [0.30] * 3), K, "ordinary", CONS, 0.02)["margin_spell"] == 3


def test_the_margins_words_name_the_gap_and_how_long_it_has_lasted():
    words = lambda margins: compare.margin_words(value.paths(sheet(margins), K, "ordinary", CONS, 0.02))
    assert "利润率比它高 10.0 个百分点，已持续 3 年以上" in words([0.20] * 5 + [0.30] * 3)
    assert "新出现" in words([0.20] * 8)


def test_a_short_line_reads_its_issuers_longer_line(monkeypatch):
    capital = {"equity": 80.0, "debt": 0.0, "cash": 0.0, "revenue": 100.0}
    a = sheet([0.25] * 8) | {"market": "cn", "kind": "company"}
    a["history"] = [x | capital | {"roic": 0.3} for x in a["history"]]
    h = sheet([0.30, 0.31]) | {"market": "hk", "kind": "company"}
    short = sheet([0.30, 0.31]) | {"market": "hk", "kind": "bank"}
    monkeypatch.setattr(rating, "other_lines", lambda x, today: [({"market": "cn", "code": "600276"}, a)])
    line = rating.long_line(h, date(2026, 11, 23))
    assert line["market"] == "cn" and line["s2c"] == pytest.approx(1.25) and len(line["ebit_margin"]) == 8
    assert value.line_rows(h, {"long_line": line}, "roic", 10).tolist() == [0.3] * 8  # the moat reads it too
    assert rating.long_line(short, date(2026, 11, 23)) is None  # another kind of company isn't the same accounts
    assert rating.long_line(a, date(2026, 11, 23)) is None  # its own 5 years stand

    k = K | {"ind_sales_to_capital": 1.07, "long_line": line, "mature_margin": 0.18}
    p = value.paths(h, k, "ordinary", CONS, 0.02)
    assert p["target_margin"] == pytest.approx(0.25) and p["margin_source"] == "other line's 8-year median"
    assert value.sales_to_capital(h, k, p["young"]) == (pytest.approx(1.25), "its CN line's 5-year median")
    alone = value.paths(h, K | {"mature_margin": 0.18}, "ordinary", CONS, 0.02)  # without the other line it was young
    assert alone["target_margin"] == 0.18 and alone["margin_source"] == "closest profitable companies' median" and alone["young"] == 1.0
