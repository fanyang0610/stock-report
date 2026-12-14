"""Stage 43 (b)-(d), docs/PLAN.md entry 43 and docs/BACKTEST.md section 43: from Liu, Stambaugh and Yuan's factors
(backtest/lsy.py) to CN's 10 Sell names one step at a time, losses, and each market's Sell rule.

One measure throughout: the Sell side's return less its field's (the same companies and weights), points a year, before
costs; a 1-month holding's mean month × 12, a 12-month one's mean over the overlapping monthly cohorts. t: Newey-West
(0 lags for 1 month, 11 for 12), which overstates the 12-month one with so few independent years.

  uv run python -m backtest.sell steps        # (b) the table of steps, CN
  uv run python -m backtest.sell markets      # (b, d) group to list to fund in CN, the US and HK
  uv run python -m backtest.sell extras       # (b) the live list: the typical name, without the winners, random lists
  uv run python -m backtest.sell losses       # (c) losses and cyclicals, CN
  uv run python -m backtest.sell candidates   # (d) each market's candidates: groups, then the 10 names; earlier/later
"""

import contextlib
import io
import sys
import warnings

import numpy as np
import pandas as pd

from backtest import lsy, panel, qvm
from stockreport import lists
from stockreport.score import DIGITS
from stockreport.signals import MIDDLE

CYCLICAL = {"有色金属", "钢铁", "基础化工", "建筑材料", "煤炭", "石油石化", "交通运输"}  # research/value.py's sectors, 申万 L1


def cn_ep(df: pd.DataFrame) -> pd.Series:
    """The E/P CN's Sell measure ranks (stage 43): 扣非 TTM over the value; a loss-maker on its normal year's profit
    (c_ep8: the 5-8-year average ROA × today's assets over the value, signals.long_run), so a trough year isn't read as
    the dearest price (Damodaran, Investment Valuation ch. 22: normalize when the current year isn't a normal one); a
    normal year that is a loss too, or unknown (under 5 fiscal years: a recent listing), at the bottom, every such loss
    alike: its trailing year is a loss, and Liu, Stambaugh and Yuan sort every loss into the growth leg and give a loss
    one dummy, whatever its size (ranking losses by size read a deeper loss for the price, a cheaper stock on sales and
    book, as the dearer one). A missing E/P stays missing (the middle in junk())."""
    col = lambda c: df[c] if c in df else pd.Series(np.nan, index=df.index)
    ep, normal = col("c_ep"), col("c_ep8")
    return ep.where(ep > 0, normal.where(normal > 0, 0.0)).where(ep.notna())


def junk(df: pd.DataFrame, market: str = "") -> pd.Series:
    """Sell's measure, the lower the more a Sell. The US and HK: the mean of the value family, the quality family and
    safety (1 - the percentile of Campbell-Hilscher-Szilagyi's failure logit, signals.distress, outside the financial
    sector; missing, as for the financial sector, at the middle): the short side of Novy-Marx's (2013) profitable value
    and of Asness, Frazzini and Pedersen's quality minus junk (2019), whose safety includes the failure scores; Campbell,
    Hilscher and Szilagyi (2008) found the likeliest to fail earn the least. CN (stage 29; losses stage 43): the mean of
    E/P's percentile (cn_ep: 扣非 TTM, a loss on its normal year) and 1 - abnormal turnover's
    (universe.abnormal_turnover), both across the scored market and missing at the middle: the short legs of Liu,
    Stambaugh and Yuan's (2019) VMG and PMO, whose E/P subsumes the A-share ROE and volatility anomalies, while the
    distress anomaly has no support in emerging markets (Eisdorfer, Goyal and Zhdanov 2018). Stage 43 rebuilt both
    factors (correlation 0.99 with the published ones) and found their short legs lag over one month across the market
    but not among the 400 largest over 12 months, and no candidate's weakest tenth lagged in both halves of any
    market's history: the rule stands, its names aren't called expected to lag (docs/BACKTEST.md section 43). Weak
    momentum doesn't count towards Sell: losers rebound when markets turn (Daniel and Moskowitz 2016); strong momentum
    keeps a name off the list (lists.sells until stage 51).
    Stage 51: Sell is the bottom of research's ranking (lists.sells); this measure stays here for this study."""
    if market == "cn":
        turn = df["abturn"] if "abturn" in df else pd.Series(np.nan, index=df.index)
        return ((cn_ep(df).rank(pct=True).fillna(MIDDLE) + (1 - turn.rank(pct=True)).fillna(MIDDLE)) / 2).round(DIGITS)
    risk = df["distress"].rank(pct=True)
    return ((df["f_value"] + df["f_quality"] + (1 - risk).fillna(MIDDLE)) / 3).round(DIGITS)


def ep_words(x: float, typical: float, normal: float = np.nan) -> str:
    """E/P in words, for a CN Sell card, beside the scored market's median P/E (what it is ranked against); a loss with
    its normal year's P/E (cn_ep) or the normal year's loss."""
    usual = f"，全市场一般 PE {1 / typical:.1f}" if typical > 0 else ""
    if x > 0:
        return f"扣非市盈率在全市场偏高（PE {1 / x:.1f}{usual}）"
    year = (f"按正常年份利润 PE {1 / normal:.1f}" if normal > 0 else "正常年份也亏损" if normal <= 0
            else "没有足够年份的利润算正常年份")
    return f"近 12 个月扣非亏损，{year}{usual}"


def surge_words(x: float, typical: float) -> str:
    """Abnormal turnover in words, for a CN Sell card, beside the scored market's median (the whole market's turnover
    moves too: on 2026-11-27 its median was 0.8)."""
    return f"近一个月换手率是过去一年平均的 {x:.1f} 倍（全市场一般 {typical:.1f} 倍）"



LIVE = junk  # the rule of stages 43-50 (CN: a loss on its normal year, cn_ep)
rank = lambda x: x.rank(pct=True)


def before(g: pd.DataFrame, market: str = "") -> pd.Series:
    """Sell's measure before stage 43, the one the review of 2026-11-29 examined: CN's E/P ranked as it is, a loss by
    its size; the US and HK unchanged."""
    if market != "cn":
        return LIVE(g, market)
    return ((rank(g["c_ep"]).fillna(MIDDLE) + (1 - rank(g["abturn"])).fillna(MIDDLE)) / 2).round(DIGITS)  # as lists.junk was


def cn() -> pd.DataFrame:
    """CN's history frame (qvm_cn: the 800 largest, the live score) with the panel's paper inputs and returns."""
    f = pd.read_pickle(panel.BT / "qvm_cn.pkl")
    p = pd.read_pickle(lsy.PANEL).drop(columns=["mcap"]).rename(columns={"abturn": "at20"})
    return f.merge(p, on=["date", "code"], how="left")


def points(x: pd.Series, ret: str) -> tuple[float, float]:
    """(points a year, t) of a per-cohort difference series."""
    x = x.dropna()
    return (12 if ret == "r1" else 1) * 100 * x.mean(), lsy.nw_t(x, 0 if ret == "r1" else 11)


def said(x: pd.Series, ret: str) -> str:
    v, t = points(x, ret)
    return f"{v:+5.1f} ({t:+.1f})"


# ---------------------------------------------------------------- (b) the steps

def leg_rows(rows: pd.DataFrame, col: str, high_long: bool, weight, size: bool, ret: str) -> pd.Series:
    """Per month: the short leg less the field (lsy.legs)."""
    out = {}
    for d, g in rows[rows[ret].notna()].groupby("date"):
        x = lsy.legs(g, col, high_long, ret, weight, size)
        out[d] = x["short"] - x["field"]
    return pd.Series(out)


def tail_rows(rows: pd.DataFrame, ret: str, pick) -> pd.Series:
    """Per month: the picked names' equal-weighted return less the field's."""
    out = {}
    for d, g in rows[rows[ret].notna()].groupby("date"):
        names = pick(g)
        out[d] = g.loc[g.index.isin(names), ret].mean() - g[ret].mean()
    return pd.Series(out)


def live_lists(f: pd.DataFrame, junk=LIVE, market: str = "cn") -> dict[str, pd.Index]:
    """Each month's Sell list under the live rules (qvm.month_lists). Since stage 51 those draw Sell from the ranking,
    so `junk` no longer changes them: the stage-43 figures of these steps are in BACKTEST.md section 43."""
    with contextlib.redirect_stdout(io.StringIO()):
        return {d: w.index for d, w in qvm.month_lists(f, market)["sell"].items()}


def on_lists(f: pd.DataFrame, picks: dict, ret: str, field=None) -> pd.Series:
    """Per month: the listed names' return less the field's (default: the 400 largest)."""
    out = {}
    for d, g in f.groupby("date"):
        g = g.set_index("code")
        fld = g[g["mcap_rank"] <= 400] if field is None else field(g)
        if fld[ret].notna().any():
            out[d] = g[ret].reindex(picks[d]).mean() - fld[ret].mean()
    return pd.Series(out)


def steps() -> None:
    f, p = cn(), pd.read_pickle(lsy.PANEL).rename(columns={"abturn": "at20"})
    paper = lsy.universe(p)
    big = f[f["mcap_rank"] <= 400]
    rows = [("0 the paper: A-shares less the smallest 30%, 2×3 with size, value weights, 30% legs", paper, "ep_q", "at20", "mcap", True),
            ("1 the companies: the 800 largest (the history's frame)", f, "ep_q", "at20", "mcap", True),
            ("2 the 400 largest", big, "ep_q", "at20", "mcap", True),
            ("3 equal weights", big, "ep_q", "at20", None, True),
            ("4 one sort (no size split)", big, "ep_q", "at20", None, False),
            ("5 our inputs: E/P on 扣非 TTM, turnover 30 over 365 days on tradable shares", big, "c_ep", "abturn", None, False)]
    print("Sell side less its field, points a year (t). E/P: lowest 30% (growth); turnover: highest 30% (optimistic).")
    print(f"{'step':86s} {'E/P 1m':>12s} {'E/P 12m':>12s} {'turn 1m':>12s} {'turn 12m':>12s}")
    for name, r, ep, tu, w, size in rows:
        cells = [said(leg_rows(r.set_index("code"), c, hl, w, size, ret), ret)
                 for c, hl in ((ep, True), (tu, False)) for ret in ("r1", "r12")]
        print(f"{name:86s} " + " ".join(f"{c:>12s}" for c in cells))
    junk = lambda g: before(g, "cn")
    weakest = lambda g: g.index[rank(junk(g)) <= 0.3]
    ten = lambda g: pd.DataFrame({"k": junk(g), "v": g["float_value"], "c": g.index}).sort_values(["k", "v", "c"]).index[:10]
    capped = lambda g: lists.capped(g.loc[pd.DataFrame({"k": junk(g), "v": g["float_value"], "c": g.index})
                                          .sort_values(["k", "v", "c"]).index], 10, 2).index
    b = big.set_index("code")
    live, after = live_lists(f, before), live_lists(f)
    print(f"{'step (one measure: the mean of the two ranks, lists.junk before stage 43)':86s} {'1m':>12s} {'12m':>12s}")
    for name, pick in (("6 the average of the two ranks, weakest 30%", weakest), ("7 10 names", ten), ("8 at most 2 a sector", capped)):
        print(f"{name:86s} " + " ".join(f"{said(tail_rows(b, ret, pick), ret):>12s}" for ret in ("r1", "r12")))
    print(f"{'9 momentum top fifth out, the buffer: the live list':86s} "
          + " ".join(f"{said(on_lists(f, live, ret), ret):>12s}" for ret in ("r1", "r12")))
    fund = {d: g["idx_12m"].iloc[0] for d, g in f.groupby("date")}
    field_fund = pd.Series({d: g[g["mcap_rank"] <= 400]["r12"].mean() - fund[d] for d, g in f.groupby("date")})
    lead = on_lists(f, live, "r12") + field_fund
    print(f"{'11 against the fund (CSI 300): the list less the fund':86s} {'':>12s} {said(lead, 'r12'):>12s}"
          f"   of which the 400 equal-weighted less the fund {said(field_fund, 'r12')}")
    print(f"{'the live list after stage 43 (a loss on its normal year)':86s} "
          + " ".join(f"{said(on_lists(f, after, ret), ret):>12s}" for ret in ("r1", "r12")))


def frame(market: str) -> pd.DataFrame:
    return cn() if market == "cn" else pd.read_pickle(panel.BT / f"qvm_{market}.pkl").assign(r12=lambda x: x["ret_12m"])


def field_of(market: str):
    return lambda g: g[lists.biggest(g, market, lists.NONE["sell"])]


def market_steps() -> None:
    """(b, d) The same steps from a broad group to the live list in each market, and the benchmark: why HK's Sell led
    its fund and the US's lagged (stage 30's history)."""
    for market, rule in (("cn", before), ("cn", LIVE), ("us", LIVE), ("hk", LIVE)):
        f, fld = frame(market), field_of(market)
        junk = lambda g: rule(g, market)
        order = lambda g: pd.DataFrame({"k": junk(g), "v": g["float_value"], "c": g.index}).sort_values(["k", "v", "c"]).index
        picks = {"weakest 30% (the measure, Hold's and Sell's field)": lambda g: g.index[rank(junk(g)) <= 0.3],
                 "weakest tenth": lambda g: g.index[rank(junk(g)) <= 0.1], "10 names": lambda g: order(g)[:10],
                 "at most 2 a sector": lambda g: lists.capped(g.loc[order(g)], 10, 2).index}
        LIST = "the live list (momentum's top fifth out, the buffer)"
        rows = {name: {} for name in list(picks) + ["momentum's top fifth out, no buffer", LIST]}
        live = live_lists(f, rule, market)
        buffer = lists.CONFIG["lists"]["buffer"]
        lists.CONFIG["lists"]["buffer"] = 0.0
        try:
            unbuffered = live_lists(f, rule, market)
        finally:
            lists.CONFIG["lists"]["buffer"] = buffer
        fund, nowin, typical = {}, {}, {}
        for d, g in f[f["r12"].notna()].groupby("date"):
            g = g.set_index("code")
            h = fld(g)
            for name, pick in picks.items():
                rows[name][d] = h["r12"].reindex(pick(h)).mean() - h["r12"].mean()
            s = g["r12"].reindex(live[d])
            rows[LIST][d] = s.mean() - h["r12"].mean()
            rows["momentum's top fifth out, no buffer"][d] = g["r12"].reindex(unbuffered[d]).mean() - h["r12"].mean()
            typical[d] = s.median() - h["r12"].median()
            fund[d] = h["r12"].mean() - g["idx_12m"].iloc[0]
            cut = h["r12"].quantile(0.95)
            nowin[d] = s[s <= cut].mean() - h["r12"][h["r12"] <= cut].mean()
        when = " (the rule before stage 43)" if rule is before else " (the rule since stage 43)" if market == "cn" else ""
        print(f"\n==== {market.upper()}{when}: 12 months, less the field (equal amounts), points a year (t)")
        for name, r in rows.items():
            print(f"  {name:56s} {said(pd.Series(r), 'r12')}")
        lead = pd.Series(rows[LIST]) + pd.Series(fund)
        print(f"  {'the live list: its typical name less the field median':56s} {said(pd.Series(typical), 'r12')}")
        print(f"  {'the live list without the field top 5% of returns':56s} {said(pd.Series(nowin), 'r12')}")
        print(f"  {'the field, equal amounts, less the fund':56s} {said(pd.Series(fund), 'r12')}")
        print(f"  {'the live list less the fund':56s} {said(lead, 'r12')}")


# ---------------------------------------------------------------- (b) the live list's extras

def extras(sims: int = 200) -> None:
    for rule, name in ((before, "before stage 43"), (LIVE, "since stage 43")):
        extras_of(rule, name, sims)


def extras_of(rule, name: str, sims: int) -> None:
    f = cn()
    live = live_lists(f, rule)
    rows = []
    for d, g in f.groupby("date"):
        g = g.set_index("code")
        fld = g[(g["mcap_rank"] <= 400) & g["r12"].notna()]
        if fld.empty:
            continue
        s = g["r12"].reindex(live[d]).dropna()
        cut = fld["r12"].quantile(0.95)
        rows.append({"date": d, "mean": s.mean() - fld["r12"].mean(), "typical": s.median() - fld["r12"].median(),
                     "beat_median": (s > fld["r12"].median()).mean(),
                     "no_winners": s[s <= cut].mean() - fld["r12"][fld["r12"] <= cut].mean(),
                     "loss_share": (g["c_ep"].reindex(live[d]) < 0).mean()})
    r = pd.DataFrame(rows).set_index("date")
    print(f"{name}: live list, 12 months, less the 400: mean {said(r['mean'], 'r12')}; typical name less the field's "
          f"{said(r['typical'], 'r12')}; names above the field's median {r['beat_median'].mean():.0%}; without the "
          f"field's top 5% {said(r['no_winners'], 'r12')}; loss-makers {r['loss_share'].mean():.0%}")
    J = pd.concat({d: rule(g.set_index("code"), "cn") for d, g in f.groupby("date")}).unstack(0)
    dates = list(J.columns)
    rho = float(np.mean([J[a].rank().corr(J[b].rank()) for a, b in zip(dates, dates[1:])]))
    codes, rng, out = sorted(f["code"].unique()), np.random.default_rng(43), []
    for _ in range(sims):
        z, zs = rng.standard_normal(len(codes)), {}
        for d in dates:
            zs[d] = z.copy()
            z = rho * z + np.sqrt(1 - rho ** 2) * rng.standard_normal(len(codes))
        zz = pd.DataFrame(zs, index=codes).stack().rename("_z")
        zz.index.names = ["code", "date"]
        fr = f.join(zz, on=["code", "date"])
        out.append(on_lists(fr, live_lists(fr, lambda d, m="": rank(d["_z"])), "r12").mean())
    s = 100 * np.array(out)
    real = 100 * r["mean"].mean()
    print(f"{sims} random lists, the live rules, the measure's persistence (rank autocorrelation {rho:.2f}): mean "
          f"{s.mean():+.1f}, 5th-95th {np.quantile(s, 0.05):+.1f} to {np.quantile(s, 0.95):+.1f}; at or above the live "
          f"list's {real:+.1f}: {(s >= real).mean():.1%}")


# ---------------------------------------------------------------- (c) losses

def ep_with(g: pd.DataFrame, how: str) -> pd.Series:
    """CN's E/P part under a loss treatment: `depth` (live: a loss ranked by its size), `tied` (every loss at the
    bottom), `normal` (a loss-maker on its normal year's profit, signals.long_run's norm8 over the value; a normal year
    that is a loss too, or none, at the bottom, tied), `ep8` (every name on the normal year)."""
    e = g["c_ep"]
    if how == "tied":
        return rank(e.clip(lower=0))
    if how == "normal":
        alt = e.where(e > 0, g["ep8"]).where(lambda x: x > 0, 0.0)
        return rank(alt.where(e.notna()))
    if how == "ep8":
        return rank(g["ep8"])
    return rank(e)


def junk_with(how: str):
    return lambda g, m="": ((ep_with(g, how).fillna(MIDDLE) + (1 - rank(g["abturn"])).fillna(MIDDLE)) / 2)


def losses() -> None:
    f = cn()
    print("CN's live list with E/P's losses treated four ways (12 months, less the 400; and the list's loss-makers)")
    for how in ("depth", "tied", "normal", "ep8"):  # depth = the rule before stage 43, normal = since (lists.junk)
        picks = live_lists(f, {"depth": before, "normal": LIVE}.get(how) or junk_with(how))
        loss = np.mean([(f[(f["date"] == d) & f["code"].isin(c)]["c_ep"] < 0).mean() for d, c in picks.items()])
        print(f"  {how:7s} {said(on_lists(f, picks, 'r12'), 'r12')}   loss-makers {loss:.0%}")
    g = f[(f["mcap_rank"] <= 400) & f["r12"].notna()].copy()
    g["x"] = g["r12"] - g.groupby("date")["r12"].transform("mean")
    g["loss"], g["cyc"] = g["c_ep"] < 0, g["sector"].isin(CYCLICAL)
    g["normal_ok"] = g["ep8"] > 0
    print("Broad groups in the 400 largest, 12 months less the field (names a month):")
    for name, m in {"loss-makers, cyclical sectors": g["loss"] & g["cyc"], "loss-makers, other sectors": g["loss"] & ~g["cyc"],
                    "loss-makers with a profitable normal year": g["loss"] & g["normal_ok"],
                    "loss-makers with a loss-making normal year (or none)": g["loss"] & ~g["normal_ok"],
                    "profitable, cyclical sectors": ~g["loss"] & g["cyc"], "profitable, other sectors": ~g["loss"] & ~g["cyc"]}.items():
        r = g[m].groupby("date")["x"].mean()
        print(f"  {name:52s} {m.sum() / g['date'].nunique():5.1f}  {said(r, 'r12')}")


# ---------------------------------------------------------------- (d) candidates

def candidates() -> None:
    """Each market's candidate measures (named in PLAN.md entry 43 before this ran): the weakest tenth of Hold's and
    Sell's field by each (the broad group), the same without momentum's top fifth (the live rule's exclusion, Asness
    1997), and the 10 names the live rules draw with it (lists.sells: the cap, the exclusion, the buffer); earlier and
    later halves of the cohorts with 12 months. The history has no failure logit (its `distress` is empty), so safety
    can't be a candidate on its own here; in the live US and HK measure it sits at the middle."""
    measures = {
        "cn": {"live before stage 43: E/P (TTM, a loss by its size) and turnover (30/365)": before,
               "LSY value leg: E/P on the latest quarter": lambda g, m="": rank(g["ep_q"]),
               "LSY turnover leg: abnormal turnover 20/250": lambda g, m="": 1 - rank(g["at20"]),
               "LSY both legs, the paper's inputs, ranks averaged":
                   lambda g, m="": (rank(g["ep_q"]).fillna(MIDDLE) + (1 - rank(g["at20"])).fillna(MIDDLE)) / 2,
               "live with losses on the normal year (the rule since stage 43)": LIVE,
               "the whole score (S&P QVM's worst decile)": lambda g, m="": rank(g["score"])},
        "us": {}, "hk": {}}
    for m in ("us", "hk"):
        measures[m] = {"live: value, quality (safety at the middle)": LIVE,
                       "the whole score (S&P QVM's worst decile)": lambda g, m="": rank(g["score"]),
                       "value family": lambda g, m="": rank(g["f_value"]),
                       "quality family": lambda g, m="": rank(g["f_quality"])}
    for market, ms in measures.items():
        f = frame(market)
        dates = sorted(f.loc[f["r12"].notna(), "date"].unique())
        split = dates[len(dates) // 2]
        print(f"\n==== {market.upper()}: {len(dates)} cohorts {dates[0]}..{dates[-1]}; earlier < {split} <= later. 12 months "
              "less the field: mean (t) | typical name | share of cohorts behind")
        for name, fn in ms.items():
            rows, ten = {}, live_lists(f, fn, market)
            for d, g in f[f["r12"].notna()].groupby("date"):
                g = g.set_index("code")
                fld = g[lists.biggest(g, market, lists.NONE["sell"])]
                weak = fld[fn(fld, market).rank(pct=True) <= 0.1]
                calm = weak[lists.grade(weak["f_momentum"]) != "A"]
                out = {}
                for tag, grp in (("tenth", weak), ("no_mom", calm), ("ten", g.reindex(ten[d]))):
                    out[tag], out[tag + "_t"] = (grp["r12"].mean() - fld["r12"].mean(), grp["r12"].median() - fld["r12"].median())
                rows[d] = out
            r = pd.DataFrame(rows).T
            print(f"  {name}")
            for tag, label in (("tenth", "weakest tenth"), ("no_mom", "weakest tenth, momentum's top fifth out"),
                               ("ten", "the 10 names (live rules)")):
                cells = [f"{said(h[tag], 'r12')} | {100 * h[tag + '_t'].mean():+5.1f} | {(h[tag] < 0).mean():.0%}"
                         for h in (r[r.index < split], r[r.index >= split])]
                print(f"    {label:42s} earlier {cells[0]}   later {cells[1]}")


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    pd.set_option("display.width", 220)
    {"steps": steps, "markets": market_steps, "extras": extras, "losses": losses, "candidates": candidates}[sys.argv[1]]()
