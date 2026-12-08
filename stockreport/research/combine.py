"""Stage 49 (PLAN.md "Valuation and target price", "Rating"): the intrinsic value against its market, and the multiples
beside it, never averaged in (finding S6 and the second review: the multiples read prices, so weights set by how close
a method lands to prices rewarded matching the market, not knowing when it is wrong).
- The intrinsic value (rating.build) is the type's main discounted method's value today. The rating reads it against
  its market: (value / price) / the market's centre by the same rules (market.worth: the value-weighted median of its
  members' value over price, its form and, in Hong Kong, its home), as the DCF's market-level gap is unexplained
  (stage 47) and the Goal is the index fund.
- The centre is its error group's (group: its size in its form, or a loss), as the error table measured the DCF's gap
  to its market biased for loss-makers and the smallest (BACKTEST.md section 49: an IV at 0.24 of the market's centre
  rated a group 卖出 by construction); a group of fewer than ten valued members takes its form's.
- Its uncertainty level is its own scenarios' (judge.uncertainty), one level up where its group's error against the
  centre failed stage 40's limits (IV_ERRORS): a failed group widens the band, it switches nothing off (entry 49 (e)).
- The multiples (the closest companies' P/E and EV/Sales and the regression: other companies' prices on the same day)
  speak as one voice, since they read the same prices (entry 49 (d)): the closest companies' value, the P/E's share
  rising with the operating margin up to TAPER and EV/Sales taking the rest (share), averaged with the regression. The
  own history's multiples are context (stage 48: their 12-month link didn't hold out).
- loss_share: how far a company is a loss-maker, read by the regression's loss flag and the group its error is read in."""

import math

MARKET_TODAY = ("pe_peers", "evs_peers", "regression")  # other companies' prices on the same day: one voice
OWN = ("pe_own", "pb_own", "pe_normal", "yield_own")  # its own past prices: context
PE = {"pe_peers", "pe_own"}
TAPER = {"cn": 0.05, "hk": 0.06, "us": 0.09}  # the operating margin from which a P/E takes its full share: the top of the
# lowest fifth, where the closest P/E's error is EV/Sales' and above which it is lower (backtest/combine.py `margins`)
# Whether the intrinsic value's error against its centre, ln((value / price) / its group's value over price), passed
# stage 40's limits (ten companies, a median within 0.80-1.25, a middle half no wider than the widest level) for the
# development members of each market, main method and error group on the bench's frozen day (backtest/combine.py
# `relative`; BACKTEST.md section 49). Only the groups that passed are listed: any other, thin ones included, widens.
IV_ERRORS = {"cn|dcf": {"1-50": True}, "cn|pb_roe": {"1-50": True},
             "hk|dcf": {"1-50": True, "51-200": True}, "hk|excess_return": {"1-50": True},
             "us|dcf": {"1-50": True, "51-200": True, "201+": True}, "us|dcf_normal": {"51-200": True}, "us|ddm": {"201+": True},
             "us|excess_return": {"1-50": True, "51-200": True}}  # stage 49b: the US's DCF 51-200 and 201+ and normal-year 51-200 pass


def size(group: str | None) -> str | None:
    """The regression's group (relative.size_group) as the errors are measured: the ten largest of a form with the next
    forty."""
    return "1-50" if group in ("1-10", "11-50") else group


def group(rank: float | None, near: float | None) -> str | None:
    """The group a company's value is read against (its market's centre) and its error measured in: the loss group near
    a loss (loss_share 0.5 or more: the group it is closer to, so nothing steps at a profit of 0), else its place by
    market value among its form's members (the 50 largest, the next 150, the rest)."""
    if near is not None and near >= 0.5:
        return "loss"
    if rank is None or not math.isfinite(rank):
        return None
    return "1-50" if rank <= 50 else "51-200" if rank <= 200 else "201+"


def failed(market: str, main: str | None, group: str | None) -> bool:
    """Its group's error against its centre failed the limits, or wasn't measured (fewer than ten: thin)."""
    return not IV_ERRORS.get(f"{market}|{main}", {}).get(size(group), False)


def loss_share(market: str, profit: float | None, revenue: float | None, kind: str | None = None) -> float:
    """How far a company is a loss-maker, 0 to 1: 1 with a loss (or no profit figure), falling to 0 as its net margin
    rises to TAPER, so the regression's loss flag and the group its error is read in move with it and nothing steps
    where the profit crosses 0. A REIT 0: its profit carries property revaluations (value.inputs takes no interest cover
    from it either) and its dividend model rests on no margin to reach (stage 49: Link REIT read against loss-makers)."""
    if kind == "reit":
        return 0.0
    if profit is None or profit < 0:
        return 1.0
    return min(max(1 - profit / revenue / TAPER.get(market, math.inf), 0.0), 1.0) if revenue and revenue > 0 else 0.0


def share(method: str, market: str, margin: float | None) -> float:
    """The part a closest-company multiple takes at this operating margin: a P/E fades to 0 as the margin falls to 0,
    EV/Sales takes the rest."""
    if method not in PE and method != "evs_peers":
        return 1.0
    s = min(max((margin or 0.0) / TAPER.get(market, math.inf), 0.0), 1.0) if margin is not None else 0.0
    return s if method in PE else 1 - s


def voice(values: dict[str, float], market: str, margin: float | None) -> dict | None:
    """The market's prices for companies like it today, as one figure: the closest companies' P/E and EV/Sales split by
    the margin (both present: share; one alone: that one), averaged with the regression. None without either."""
    pe, evs, reg = (values.get(m) for m in MARKET_TODAY)
    if pe is not None and evs is not None:
        s = share("pe_peers", market, margin)
        peers = s * pe + (1 - s) * evs
    else:
        peers = pe if pe is not None else evs
    parts = [x for x in (peers, reg) if x is not None]
    return {"value": sum(parts) / len(parts), "peers": peers, "regression": reg} if parts else None
