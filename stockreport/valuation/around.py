"""What stands around one company's value in its report (docs/PLAN.md, "The company report"), read from its row of
`valued`: the bull and the bear value, how sure the value is, the cash-flow value under other assumptions, and what
today's price takes for granted. The headline stays one value, one target, one rating."""

import math

import numpy as np
import pandas as pd

from stockreport.valuation import MISS, MONTHS, SIDES, cash, company, traits

POINT = 0.01  # the bear's cash flow is discounted one point higher, the bull's one lower
RATES, GROWTHS = (-0.01, -0.005, 0.0, 0.005, 0.01), (-0.10, -0.05, 0.0, 0.05, 0.10)  # the grid's steps, in points
# the signs of a sure value, each measured to foretell how far the price a year on is from the value (backtest/lists.py
# `sure`): the share price's yearly volatility, how much the steadiest of the company's own multiples moved in six
# months, and how far the value is from the price
CALM, STEADY, NEAR = 0.35, 0.10, 0.10
MOST = 3.0  # times the average forecast: beside an average near zero the highest one says nothing
LEVELS = {3: "高", 2: "中", 1: "低", 0: "低"}


def told(street: dict, end: pd.Timestamp, day: pd.Timestamp) -> dict[str, tuple[float, float]]:
    """The analysts' lowest and highest profit forecast over their average, for the twelve months ahead (the two fiscal years
    in the shares that fall in them) and the twelve after. 1 where only one analyst forecasts, or a loss is expected."""
    years, out = [(street.get("estimates") or {}).get(k) or {} for k in ("0y", "+1y")], {}
    second = float(np.clip(1 - (end - day).days / 365, 0, 1))
    for name, pick in (("bear", min), ("bull", max)):
        known = [float(np.clip(pick(x[f"eps_{'low' if name == 'bear' else 'high'}"] / x["eps"], 1.0), 0, MOST))
                 if (x.get("eps") or 0) > 0 and x.get("eps_low") is not None and x.get("eps_high") is not None else None for x in years]
        a, b = (next((k for k in pair if k is not None), 1.0) for pair in (known, known[::-1]))
        out[name] = (a * (1 - second) + b * second, b)
    return out


def scenarios(x: dict, spread: dict[str, tuple[float, float]]) -> dict:
    """The value with every estimate at the worst and at the best the market and the analysts show now, over today's price:
    the lowest and highest multiple of the last six month ends and today, the lowest and highest profit forecast, the
    cash flow discounted a point higher and lower, and today's price off by its usual miss (the six months' highest price
    would bring back at full weight what the shares of the estimates discount). The shares stay as they are.
    {"bear": , "bull": , "sides": {estimate: (bear, bull)}}."""
    sides = {}
    for k in SIDES:
        if not x[f"share_{k}"] > 0:
            continue
        if k == "today":
            low, high = math.exp(-MISS[k]), math.exp(MISS[k])
        elif k == "cash":
            low, high = (cash_value(x, up, 0.0, *spread[s]) for s, up in (("bear", POINT), ("bull", -POINT)))
        else:
            seen = [x[f"cap{i}"] / x[f"{k}{i}"] for i in range(MONTHS + 1) if x[f"cap{i}"] == x[f"cap{i}"] and x[f"{k}{i}"] > 0]
            now = x[f"{k}0"] / x["cap0"]
            low, high = (pick([x[f"usual_{k}"], *seen]) * now * (spread[s][0] if k == "profit" else 1.0) for s, pick in (("bear", min), ("bull", max)))
        sides[k] = (min(low, x[k]), max(high, x[k]))
    return {"sides": sides} | {s: sum(x[f"share_{k}"] * v[i] for k, v in sides.items()) for i, s in enumerate(("bear", "bull"))}


def cash_value(x: dict, rate: float = 0.0, growth: float = 0.0, first: float = 1.0, second: float = 1.0) -> float:
    """The cash-flow estimate over today's price with the discount rate and the growth in the third year moved by so many
    points, and the forecast profits times so much."""
    path = cash.profits(x["profit0"] * first, x["cash_second"] * second, x["cash_lead"] + growth / cash.KEPT)
    return float(cash.worth(path, x["cash_kept"], max(x["rate"] + rate, POINT)) / x["cap0"])


def grid(x: dict) -> dict | None:
    """The cash-flow value over today's price for other discount rates (rows) and other growth in the third year
    (columns), which fades from there as the method's does."""
    if not x["cash"] > 0:
        return None
    third = cash.ECONOMY + cash.KEPT * x["cash_lead"]
    return {"rates": [x["rate"] + d for d in RATES], "growths": [third + g for g in GROWTHS],
            "values": [[cash_value(x, d, g) for g in GROWTHS] for d in RATES]}


def yearly(lead: float) -> float:
    """The average growth of profit from the second to the tenth year for a growth lead."""
    return float((cash.profits(1.0, 1.0, lead)[-1]) ** (1 / (cash.YEARS - 2)) - 1)


def needed(x: dict, t: pd.DataFrame) -> dict | None:
    """The yearly growth of profit after the forecasts at which the cash flow is worth today's price at the comparable
    companies' rate (`most`: even that isn't enough, `least`: even less is), the method's own beside it, and the share
    of the market's companies of its size that grew their sales as fast over the last five years."""
    if not x["cash"] > 0:
        return None
    low, high = -0.5, 2.0  # leads over the economy
    worth = lambda lead: cash_value(x, 0.0, (lead - x["cash_lead"]) * cash.KEPT)
    out = {"ours": yearly(x["cash_lead"]), "edge": "most" if worth(high) < 1 else "least" if worth(low) > 1 else None}
    if not out["edge"]:
        for _ in range(40):
            mid = (low + high) / 2
            low, high = (low, mid) if worth(mid) > 1 else (mid, high)
    out["growth"] = yearly(low if out["edge"] == "least" else high)
    peers = t[(t["sales0"] > 0) & t["growth_5y"].notna()]
    apart = np.log(peers["sales0"] / x["sales0"]).abs() if x["sales0"] > 0 else pd.Series(0.0, peers.index)
    like = peers[apart <= max(math.log(3), apart.nsmallest(30).max())]
    return out | {"reached": float((like["growth_5y"] >= math.log1p(out["growth"])).mean()), "of": len(like)}


def paid(x: dict, years: int = 3) -> list[float]:
    """The share of the profit the cash flow counts as paid out, in each of the first years (cash.worth)."""
    later = min(cash.ECONOMY / x["rate"], 1.0)
    return [1 - x["cash_kept"] + (x["cash_kept"] - later) * y / cash.YEARS for y in range(years)]


def sure(volatility: float | None, moved: float, over: float) -> dict:
    """How sure the value is: 高 with all three signs, 中 with two, else 低. In whole percents, as the report shows them."""
    within = lambda x, most: x is not None and round(abs(x), 2) <= most
    signs = {"calm": within(volatility, CALM), "steady": within(moved, STEADY), "near": within(over - 1, NEAR)}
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
                                   "closest": closest(x, t), "sure": sure(volatility, x["moved"], x["over"])}
