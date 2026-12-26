"""What stands around one company's value in its report (docs/PLAN.md, "The company report"), read from its row of
`valued`: the bull and the bear value, how sure the value is, the cash-flow value under other assumptions, and what
today's price takes for granted. The headline stays one value, one target, one rating."""

import math

import numpy as np
import pandas as pd

from stockreport.valuation import MONTHS, NOISE, PAID, SIDES, averaged, cash, company, traits

POINT = 0.01  # the bear's cash flow is discounted one point higher, the bull's one lower
RATES, GROWTHS = (-0.01, -0.005, 0.0, 0.005, 0.01), (-0.10, -0.05, 0.0, 0.05, 0.10)  # the grid's steps, in points
# the signs of a sure target, each measured to foretell how far the price a year on is from it, in every market, before and
# after 2022 and among the largest 100 (backtest/lists.py `sure`): the share price's yearly volatility, and how much the
# company's multiples moved in six months. How far the value is from the price, or its estimates from each other, adds nothing
CALM, STEADY = 0.35, 0.10
MOST = 3.0  # times the average forecast, or a third of it: beside an average near zero the highest and the lowest say nothing
LEVELS = {2: "高", 1: "中", 0: "低"}


def told(street: dict, end: pd.Timestamp, day: pd.Timestamp) -> dict[str, tuple[float, float]]:
    """The analysts' lowest and highest profit forecast over their average, for the twelve months ahead (the two fiscal years
    in the shares that fall in them) and the twelve after. 1 where only one analyst forecasts, or a loss is expected."""
    years, out = [(street.get("estimates") or {}).get(k) or {} for k in ("0y", "+1y")], {}
    second = float(np.clip(1 - (end - day).days / 365, 0, 1))
    for name, pick in (("bear", min), ("bull", max)):
        known = [float(np.clip(pick(x[f"eps_{'low' if name == 'bear' else 'high'}"] / x["eps"], 1.0), 1 / MOST, MOST))
                 if (x.get("eps") or 0) > 0 and x.get("eps_low") is not None and x.get("eps_high") is not None else None for x in years]
        a, b = (next((k for k in pair if k is not None), 1.0) for pair in (known, known[::-1]))
        out[name] = (a * (1 - second) + b * second, b)
    return out


def scenarios(x: dict, spread: dict[str, tuple[float, float]]) -> dict:
    """The value with every estimate at the worst and at the best the market and the analysts show now, over today's price:
    the lowest and highest multiples of the last six month ends and today, the lowest and highest profit forecast, the
    cash flow discounted a point higher and lower, and today's price off by an estimate's own error (the six months'
    highest price would bring back at full weight what the shares of the estimates discount). The shares and the
    business's strength stay as they are. {"bear": , "bull": , "sides": {estimate: (bear, bull)}}."""
    sides = {}
    for k in SIDES:
        if not x[f"share_{k}"] > 0:
            continue
        if k == "today":
            low, high = math.exp(-NOISE), math.exp(NOISE)
        elif k == "cash":
            low, high = (cash_value(x, up, 0.0, *spread[s]) for s, up in (("bear", POINT), ("bull", -POINT)))
        else:
            low, high = (usual_value(x, pick, spread[s][0]) for s, pick in (("bear", min), ("bull", max)))
        sides[k] = (min(low, x[k]), max(high, x[k]))
    edge = lambda i: float(averaged(pd.DataFrame([x | {k: v[i] for k, v in sides.items()}])).iloc[0])
    return {"sides": sides, "bear": edge(0), "bull": edge(1)}


def usual_value(x: dict, pick, told: float) -> float:
    """The usual multiples' estimate over today's price at the lowest or highest of each multiple (`pick`), the profit times `told`."""
    logs = []
    for k in PAID:
        if x[f"{k}0"] > 0:
            seen = [x[f"cap{i}"] / x[f"{k}{i}"] for i in range(MONTHS + 1) if x[f"cap{i}"] == x[f"cap{i}"] and x[f"{k}{i}"] > 0]
            logs.append(math.log(pick([x[f"usual_{k}"], *seen]) * x[f"{k}0"] / x["cap0"] * (told if k == "profit" else 1.0)))
    return math.exp(sum(logs) / len(logs) - x["shared"])


def cash_value(x: dict, rate: float = 0.0, growth: float = 0.0, first: float = 1.0, second: float = 1.0) -> float:
    """The cash-flow estimate over today's price with the discount rate and the growth in the third year moved by so many
    points, and the forecast profits times so much."""
    return float(cash.worth(path(x, growth, first, second), x["cash_back"], max(x["rate"] + rate, POINT)) / x["cap0"])


def path(x: dict, growth: float = 0.0, first: float = 1.0, second: float = 1.0) -> np.ndarray:
    return cash.profits(x["profit0"] * first, x["cash_second"] * second, x["cash_lead"] + growth / cash.LEAD, x["cash_unusual"])


def grid(x: dict) -> dict | None:
    """The cash-flow value over today's price for other discount rates (rows) and other growth in the third year
    (columns), which fades from there as the method's does."""
    if not x["cash"] > 0:
        return None
    years = path(x)
    third = years[2] / years[1] - 1
    return {"rates": [x["rate"] + d for d in RATES], "growths": [third + g for g in GROWTHS],
            "values": [[cash_value(x, d, g) for g in GROWTHS] for d in RATES]}


def yearly(x: dict, growth: float = 0.0) -> float:
    """The average growth of profit from the second to the tenth year, the third's moved by so much."""
    years = path(x, growth)
    return float((years[-1] / years[1]) ** (1 / (cash.YEARS - 2)) - 1)


def needed(x: dict, t: pd.DataFrame) -> dict | None:
    """The yearly growth of profit after the forecasts at which the cash flow is worth today's price at the comparable
    companies' rate (`most`: even that isn't enough, `least`: even less is), the method's own beside it, and the share
    of the market's companies of its size that grew their sales as fast over the last five years."""
    if not x["cash"] > 0:
        return None
    low, high = -0.3, 1.2  # the third year's growth, moved by so many points
    out = {"ours": yearly(x), "edge": "most" if cash_value(x, 0.0, high) < 1 else "least" if cash_value(x, 0.0, low) > 1 else None}
    if not out["edge"]:
        for _ in range(40):
            mid = (low + high) / 2
            low, high = (low, mid) if cash_value(x, 0.0, mid) > 1 else (mid, high)
    out["growth"] = yearly(x, low if out["edge"] == "least" else high)
    peers = t[(t["sales0"] > 0) & t["growth_5y"].notna()]
    apart = np.log(peers["sales0"] / x["sales0"]).abs() if x["sales0"] > 0 else pd.Series(0.0, peers.index)
    like = peers[apart <= max(math.log(3), apart.nsmallest(30).max())]
    return out | {"reached": float((like["growth_5y"] >= math.log1p(out["growth"])).mean()), "of": len(like)}


def paid(x: dict, years: int = 3) -> list[float]:
    """The share of the profit the cash flow counts as paid out, in each of the first years (cash.worth)."""
    return [float(1 - k) for k in cash.kept(path(x), x["cash_back"], x["rate"])[:years]]


def sure(volatility: float | None, moved: float) -> dict:
    """How sure the target is: 高 with both signs, 中 with one, else 低. In whole percents, as the report shows them."""
    within = lambda x, most: x is not None and round(abs(x), 2) <= most
    signs = {"calm": within(volatility, CALM), "steady": within(moved, STEADY)}
    return {"level": LEVELS[sum(signs.values())], "signs": signs, "volatility": volatility, "moved": moved}


def closest(x: dict, t: pd.DataFrame, n: int = 10) -> list[dict]:
    """The n companies most like it in what its discount rate is read from, with the yearly return their prices give."""
    q = t[(t["rate_now"] > 0) | (t.index == x["code"])]
    if not x["cash"] > 0 or x["code"] not in q.index:
        return []
    like = cash.near(traits(q), q["industry"], q["sector"])[q.index.get_loc(x["code"])]
    return q[["name", "rate_now"]].assign(like=like).drop(index=x["code"]).nlargest(n, "like")[["name", "rate_now"]].to_dict("records")


def build(x: dict, t: pd.DataFrame, end: pd.Timestamp | None, day: pd.Timestamp, volatility: float | None) -> dict:
    """All of it for one company, over today's price. {} without a value."""
    if not x["over"] > 0:
        return {}
    spread = told(company.stored(x["market"], x["code"], "street.json"), end, day) if end is not None else {"bear": (1.0, 1.0), "bull": (1.0, 1.0)}
    return scenarios(x, spread) | {"spread": {k: v[0] for k, v in spread.items()}, "grid": grid(x), "needed": needed(x, t), "paid": paid(x) if x["cash"] > 0 else None,
                                   "closest": closest(x, t), "sure": sure(volatility, x["moved"])}
