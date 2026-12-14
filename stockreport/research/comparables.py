"""A company's value over the revenue paths comparable companies actually took (research/growth.py), for every type
valued by a DCF (stage 38; stage 25 did it for fast growers and loss-makers, on size and growth bands). PLAN.md
"Valuation and target price". Since stage 47 the paths are centred on the company's own forecast (the consensus years,
then the fade: value.growth_path): each comparable window keeps how far it grew above or below the windows' mean, so
they set the spread (the bear and bull cases) and the chance of failure, not the path.
- The value is the mean over the paths. A share is worth its expected cash flows, and present values add up, so every
  outcome counts by its chance: the median drops what the few large winners add, and a trimmed mean drops outcomes
  that happen. On the history (backtest/growth.py `average`) the mean revenue of comparable companies comes out at their
  actual average, and the median and the trimmed means well below it. The page also shows the median and how much of
  the mean the top TOP of paths supplies.
- Each path is valued at the company's own margins and capital (value.paths). Its long-run margin is its source's 25th,
  50th and 75th percentile, a third each (`step`, the half-range): Damodaran's simulation draws growth and margin, and
  revenue paths alone would call a biotech's value certain.
- Failure takes Damodaran's distress sale value ("Valuing Distressed and Declining Companies", 2009: firm value = going
  concern x (1 - P) + distress sale x P, proceeds a percent of book assets, cash added)."""

import numpy as np

from stockreport.research import dcf, value

TOP = 0.10  # the share of the weight whose part in the mean is reported
DISTRESS = 0.25  # the sale's proceeds as a share of book operating assets: Damodaran's worked assumption (2009, p. 35)
SHOWN = ("market", "firms", "windows", "effective", "thin", "smallest", "largest", "larger", "years", "starts", "failed_share", "limit", "limited")


def filled(row: np.ndarray, base: list[float], fixed: int, c: dict) -> list[float]:
    """A window's growth on the company's path: its own first `fixed` years (the consensus's), then from where those end
    (growth.group) the company's own growth moved by the window's over the windows' mean that year (c["central"]), so the
    mean of the paths that live is the company's path; held to the limits (value.capped); past the window's data, the
    company's own."""
    out = list(base[:fixed])
    for t in range(fixed, dcf.YEARS):
        j = t - fixed
        ok = j < len(row) and not np.isnan(row[j])
        out.append(float((1 + row[j]) * (1 + base[t]) / (1 + c["central"][j]) - 1) if ok else base[t])
    return value.capped(out, fixed, c.get("most"))


def distress(f: dict, k: dict) -> float:
    """The value per share if the company fails: DISTRESS of its book operating assets, its cash and stakes added and
    the claims ahead of common holders taken off, at least 0."""
    proceeds = DISTRESS * max(value.capital_now(f, k), 0.0)
    return max(dcf.equity_value(proceeds, k["debt"], k["cash"], k["nonop"], pref=k["pref"], outside=k["outside"]), 0.0) / k["shares"] / k["fx"]


def outcomes(f: dict, k: dict, p: dict, ronic: list[float], g: float, cost_shift: float) -> tuple[np.ndarray, np.ndarray]:
    """One part's value per share on each path and margin, and their weights (they sum to 1)."""
    path, c, fixed, floor = p["path"], p["group"], p["path"].get("fixed_years", 0), distress(f, k)
    shifts = (-p["step"], 0.0, p["step"]) if p["step"] else (0.0,)

    def worth(row, shift):
        margin = [x + shift * min(i + 1, value.CONVERGENCE) / value.CONVERGENCE for i, x in enumerate(path["margin"])]
        return max(value.dcf_value(f, k, path | {"growth": filled(row, path["growth"], fixed, c), "margin": margin}, p["s2c"], ronic, cost_shift, g)[0], 0.0)
    x = np.array([[floor if bad else worth(row, m) for row, bad in zip(c["growth"], c["failed"])] for m in shifts]).ravel()
    return x, np.tile(c["weight"] / len(shifts), len(shifts))


def top_part(x: np.ndarray, w: np.ndarray) -> float | None:
    """How much of the mean the top TOP of the weight supplies (None when the mean is 0)."""
    mean = float(x @ w)
    if mean <= 0:
        return None
    order = np.argsort(-x)
    before = np.cumsum(w[order]) - w[order]
    return float(x[order] @ np.clip(TOP - before, 0.0, w[order])) / mean


def spread(f: dict, k: dict, parts: list[dict], ronic: list[float], g: float, cost_shift: float = 0.0) -> dict:
    """The DCF over the comparable paths: the weighted mean (the fair value today), the median, the quartiles (the bear
    and bull: Morningstar's are the outcomes with a 25% chance of worse and of better) and the part of the mean from the
    top of the paths. `parts`: one {share, path, s2c, step, group}, or two whose shares add up to 1 (a cyclical on its
    normal year and as the growing business it is turning into, value.cycle_share): every outcome of both counts, each
    by its part's share. What the page says of the companies is the first part's."""
    done = [(p["share"], *outcomes(f, k, p, ronic, g, cost_shift)) for p in parts]
    x, w = np.concatenate([x for _, x, _ in done]), np.concatenate([share * w for share, _, w in done])
    q = lambda at: float(np.quantile(x, at, weights=w, method="inverted_cdf"))
    main = parts[0]
    return {"mean": float(x @ w), "p25": q(0.25), "median": q(0.5), "p75": q(0.75), "top_part": top_part(x, w),
            "distress": distress(f, k), "margin_step": main["step"], **{key: main["group"][key] for key in SHOWN},
            **({"growing": {"share": done[1][0], "mean": float(done[1][1] @ done[1][2]), "normal": float(done[0][1] @ done[0][2])}}
               if len(done) > 1 else {})}


def multiples(c: dict, base: list[float], fixed: int = 0) -> np.ndarray:
    """Each window's revenue in year 10 over today's (a failed one's counts as 0), its first `fixed` years the
    consensus's; past the window's data, the company's own growth."""
    grown = np.array([np.prod([1 + g for g in filled(r, base, fixed, c)]) for r in c["growth"]])
    return np.where(c["failed"], 0.0, grown)


def needs(f: dict, k: dict, d: dict, price: float, c: dict | None) -> list[dict]:
    """What today's price needs, in business terms: for a long-run margin (the forecast's, 1.5 times and twice it) the
    revenue in year 10 as a multiple of today's, and the share of comparable companies that got there. It solves when
    new capital earns more than it costs; otherwise more revenue adds no value and the row has no multiple. None for a
    cyclical, whose paths grow a normal year and not today's revenue, or a regulated company, whose growth earns its
    cost whatever its size (stage 53: Kinder Morgan's price "needed" 116 times today's revenue)."""
    path, base = d["path"], d["path"]["growth"]
    if path.get("normal") or d.get("s2c_source", "").startswith("regulated"):
        return []
    r0 = path.get("revenue0") or f["valuation"]["ttm"]["revenue"]
    fixed = path.get("fixed_years", 0)
    m10, out = path["margin"][-1], []
    if m10 <= 0:
        return out
    grown = multiples(c, base, fixed) if c else None
    for m in (m10, m10 * 1.5, m10 * 2):
        if m > 0.8:
            break
        margin = [x + (m - m10) * min(i + 1, value.CONVERGENCE) / value.CONVERGENCE for i, x in enumerate(path["margin"])]
        start = float(np.prod([1 + x for x in base[:fixed]]))
        def at(mult: float) -> float:
            g = (mult / start) ** (1 / (dcf.YEARS - fixed)) - 1
            return value.dcf_value(f, k, path | {"growth": base[:fixed] + [g] * (dcf.YEARS - fixed), "margin": margin},
                                   d["sales_to_capital"], d["moat"]["ronic"], g_term=d["g"])[0]
        need = dcf.solve(at, price, 0.05, 3000.0, tol=1e-4)
        share = None if need is None or grown is None else float(c["weight"] @ (grown >= need))
        out.append({"margin": float(m), "multiple": need, "revenue": None if need is None else need * r0, "share": share})
    return out
