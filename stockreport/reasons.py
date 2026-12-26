"""Why a name is rated as it is and what could go wrong, in plain Chinese (docs/PLAN.md, "The keyword reply"). Code writes
every word from the figures the valuation and the score read; no AI.

- `gap`: what puts the value above or below the price, by the valuation's own arithmetic: the usual multiple (the price's
  move and the figure's against their six-month averages, beside the industry's), the cash flow and the business's
  strength, the largest part first and what speaks against it after it.
- `strong`, `weak`: the best and the worst scores of quality and momentum, the two families that move the value.
- `risks` for a 买入 or 持有, `doubts` (what would prove the call wrong) for a 卖出: the most serious first."""

import math

import numpy as np
import pandas as pd

from stockreport.config import CONFIG
from stockreport.signals import FAMILIES, NORMAL_FOR
from stockreport.valuation import CLOSES, MONTHS, NORMAL, PAID, SIDES

CARDS = CONFIG["cards"]
SAME = 0.03  # a move smaller than this is 差不多
NEAR = "离评级线很近"
MOVES = ("quality", "momentum")  # the families that move the value (valuation.strength)
FEW = 0.005  # shares added in a year that change nothing
MOST = 2.0  # a rise in profit and sales beyond this is no test of anything
FIGURE = {"profit": ("预计利润", "预期市盈率"), "sales": ("预计销售额", "预期市销率"), "book": ("净资产", "市净率")}
SIGNED = {"cash", "mom", "sue", "rev", "rg", "pg", "iss"}  # worded by the figure's sign; the rest by the peers' median
times = lambda x: f"{x:.1f} 倍" if x >= 1 else f"{x:.2f} 倍"
share = lambda x: f"{x:.1%}" if abs(x) < 0.01 else f"{x:.0%}"
WORDS = {  # component -> (good, bad, the figure shown)
    "ep": ("市盈率低", "市盈率高", lambda x: times(1 / x) if x > 0 else "亏损"),
    "fep": ("预期市盈率低", "预期市盈率高", lambda x: times(1 / x) if x > 0 else "预计亏损"),
    "bp": ("市净率低", "市净率高", lambda x: times(1 / x)),
    "sp": ("市销率低", "市销率高", lambda x: times(1 / x)),
    "roe": ("ROE 高", "ROE 低", share),
    "opa": ("总资产赚钱能力强", "总资产赚钱能力弱", lambda x: f"营业利润占总资产 {share(x)}"),
    "cash": ("经营现金流多于利润", "利润缺少现金支撑", lambda x: f"差额占营收 {x:+.0%}" if abs(x) <= 1 else ""),
    "mom": ("近一年股价走强", "近一年股价走弱", lambda x: f"{x:+.0%}"),
    "sue": ("最新季度利润好于往年同期", "最新季度利润差于往年同期", lambda x: ""),
    "rev": ("分析师 3 个月上调{}盈利预测", "分析师 3 个月下调{}盈利预测", lambda x: f"相当于股价的 {x:+.1%}"),  # the year: phrase
    "ev": ("按营业利润算便宜", "按营业利润算偏贵", lambda x: f"企业价值是它的 {times(1 / x)}" if x > 0 else "营业亏损"),
    "dy": ("股息率高", "股息率低", lambda x: f"{x:.1%}"),
    "ep8": ("按多年平均利润算的市盈率低", "按多年平均利润算的市盈率高", lambda x: times(1 / x) if x > 0 else "多年平均亏损"),
    "prof8": ("8 年平均资产回报率高", "8 年平均资产回报率低", share),
    "vol": ("股价波动比同行小", "股价波动比同行大", lambda x: f"一年 {x:.0%}"),
    "rg": ("营收同比增长", "营收同比下降", lambda x: f"{x:+.0%}"),
    "pg": ("利润同比增长", "利润同比下降", lambda x: "已亏损" if x <= -1 else "增长 3 倍以上，去年同期很低" if x > 3 else f"{x:+.0%}"),
    "iss": ("股本一年减少", "股本一年增加", lambda x: f"{np.expm1(x):+.1%}"),
}


def number(r: dict, key: str) -> float:
    x = r.get(key)
    return float(x) if isinstance(x, (int, float, np.number)) and not isinstance(x, bool) else math.nan


def forward(r: dict) -> float:
    """The price over the forecast profit of the next twelve months: the valuation's own."""
    return number(r, "cap0") / number(r, "profit0") if number(r, "profit0") > 0 else math.nan


# ---------- why the value is above or below the price ----------

def moves(r: dict, name: str) -> dict | None:
    """One of the three multiples: the price and the figure today against their averages at the last six month ends, the
    multiple now and the one the value reads, and whether that is the company's own (valuation.usual) or its industry's."""
    cap, unit = ([number(r, f"{k}{i}") for i in range(MONTHS + 1)] for k in ("cap", name))
    if not number(r, "share_multiple") > 0 or not unit[0] > 0:
        return None
    known = [(c, u) for c, u in zip(cap[1:], unit[1:]) if c == c and u == u]
    own = len(known) >= 4 and sum(u for _, u in known) > 0
    out = {"name": name, "now": cap[0] / unit[0], "usual": number(r, f"usual_{name}"), "own": own}
    if own:
        out |= {"price": cap[0] * len(known) / sum(c for c, _ in known) - 1, "unit": unit[0] * len(known) / sum(u for _, u in known) - 1}
    return out


def driver(r: dict) -> dict | None:
    """The multiple that speaks for the three: profit's, unless it explains less than half of their distance from usual; then the
    one that explains most. Book value speaks for financial companies, and where there is neither profit nor sales."""
    found = [m for k in PAID if (m := moves(r, k))]
    if not found:
        return None
    aim = math.log(number(r, "multiple")) + number(r, "shared")
    told = lambda m: math.log(m["usual"] / m["now"]) * (1 if aim >= 0 else -1)
    first = next((m for m in found if m["name"] == "profit"), None)
    if first and (abs(aim) < SAME or told(first) >= abs(aim) / 2):
        return first
    return max([m for m in found if m["name"] != "book" or r.get("fin_sector")] or found, key=told)


def apart(what: str, x: float, word: str = "", more: str = "") -> str:
    return f"{what}{word}{'高' if x > 0 else '低'}{more}" + (f"（{abs(x):.0%}）" if more else f" {abs(x):.0%}" if what.endswith("均价") else f"了 {abs(x):.0%}")


def multiple(r: dict) -> str:
    """The usual multiple in words, with what the industry's did over the same months, which the value leaves out."""
    m = driver(r)
    unit, name = FIGURE[m["name"]]
    loss = m["name"] == "sales" and not number(r, "profit0") > 0
    if not m["own"]:
        return f"{'预计还没有利润，' if loss else ''}上市不久，按同行业的倍数估值：{name} {times(m['now'])}，同行业一般 {times(m['usual'])}"
    lead, p, u = "预计还没有利润，按销售额估值：" if loss else "", m["price"], m["unit"]
    price = "股价和近半年均价差不多" if abs(p) < SAME else apart("股价比近半年均价", p)
    if abs(u) < SAME:
        text = f"{unit}基本没变"
    elif abs(p) < SAME:
        text = apart(unit, u)
    elif p * u < 0:
        text = apart(unit, u, "却")
    elif abs(u) > abs(p):
        text = apart(unit, u, more="得更多")
    else:
        text = apart(unit, u, "只" if abs(u) < abs(p) / 2 else "也")
    shared, mine = -number(r, "shared"), math.log(m["now"] / m["usual"])  # the industry's multiples and its own: above 0, up
    went = "" if not abs(shared) >= SAME else "，同行业同期" + ("却" if shared * mine < 0 else "也" if abs(shared) <= abs(mine) else "") + \
        ("涨" if shared > 0 else "降") + (f"了 {abs(math.expm1(shared)):.0%}" if shared * mine < 0 or abs(shared) <= abs(mine) else f"得更多（{abs(math.expm1(shared)):.0%}）")
    return f"{lead}{price}，{text}；{name} {times(m['now'])}，近半年平均 {times(m['usual'])}{went}"


def cash(r: dict) -> str:
    """The cash flow's part as the price beside similar companies' (cash.comparable): no second value and no second return on the card."""
    x = 1 / number(r, "cash")
    return "按今后能分给股东的现金算，股价" + ("和相近的公司差不多" if abs(x - 1) < SAME else f"比相近的公司便宜 {1 - x:.0%}" if x < 1 else
                                 f"比相近的公司贵 {x - 1:.0%}" if x < 2 else f"是相近公司的 {x:.1f} 倍")


def business(r: dict) -> str:
    place = number(r, "strong")
    return f"质量和动量合计排全市场{'前' if place >= 0.5 else '后'} {max(math.ceil(min(place, 1 - place) * 100), 1)}%"


def gap(r: dict) -> str:
    """The reason for the rating: what makes a quarter or more of the gap between value and price, the largest first, then the
    largest part against it where it makes a third of it. Where the two are close: what pulls each way. First, where today's
    price is half of the value or more, that it is: the two others tell little there (Tesla's 97%). "" for a row without the
    valuation's columns (lists from before this method)."""
    if not number(r, "over") > 0 or number(r, "tilt") != number(r, "tilt"):
        return ""
    share = {k: number(r, f"share_{k}") for k in SIDES}
    share = {k: x if x == x else 0.0 for k, x in share.items()}
    parts = {multiple: share["multiple"] * math.log(number(r, "multiple")) if share["multiple"] else 0.0,
             cash: share["cash"] * math.log(number(r, "cash")) if share["cash"] else 0.0,
             business: (share["multiple"] + share["cash"]) * number(r, "tilt")}
    aim = sum(parts.values())
    way = 1 if aim >= 0 else -1
    least = max(abs(aim), SAME)
    ranked_ = sorted(parts, key=lambda k: -parts[k] * way)
    for_ = [k for k in ranked_ if parts[k] * way >= least / 4]
    against = [k for k in ranked_[::-1] if -parts[k] * way >= least / 3][:1]
    said = "。".join(k(r) for k in for_) or (multiple(r) if share["multiple"] else cash(r))
    mostly = f"价值主要看今天的股价（占 {share['today']:.0%}）。" if share["today"] >= 0.5 else ""
    return mostly + ("价值和股价差不多。" if abs(aim) < SAME else "") + said + "".join(f"。但{k(r)}" for k in against)


# ---------- the scores in words ----------

def reads_well(r: dict, c: str, market: str) -> bool:
    """A component's words are the good ones: a positive figure, else above the peers' median."""
    key = "roe" if c == "opa" and market == "us" and r["financial"] else c
    if key == "iss":  # net issuance reads well at or near 0 (no new shares), or below it (a buyback)
        return bool(r["c_iss"] <= FEW)
    return bool(r[f"c_{key}"] > 0) if key in SIGNED else bool(r[f"p_{c}"] >= 0.5)


def phrase(r: dict, c: str, market: str) -> str:
    """A component in words: by its sign, else by its side of the peers' median (同行 when the peers are a sector)."""
    key = "roe" if c == "opa" and market == "us" and r["financial"] else c  # US financials' profitability is ROE
    good, bad, fmt = WORDS[key]
    x, change = r[f"c_{key}"], revised(r) if key == "rev" else None
    figure = fmt(x) if change is None else f"{change:+.1%}" if abs(change) < 0.1 else f"{change:+.0%}"
    words = good if reads_well(r, c, market) else bad
    if key == "iss" and abs(x) <= FEW:
        words, figure = "股本一年没有增加", ""
    if key == "fep" and number(r, "profit0") > 0:  # the valuation's own multiple: one figure on the card
        figure = times(forward(r))
    if key == "pg" and words == good and number(r, "np_ttm") <= 0:  # a smaller loss, or one good quarter, is no 利润增长
        words, figure = "最近业绩好于去年同期", ""
    if key == "rev":  # the fiscal year revised (universe.estimates, __main__.scored): Micron's next year is FY2028
        words = words.format(f" {int(r['rev_year'])} 财年" if number(r, "rev_year") > 0 else "下一财年")
    if key == "ep8" and x <= 0:
        words, figure = "多年平均算下来是亏损的", ""
    everyone = str(r.get("peers", "")).startswith("全市场")
    if key == "vol":
        words = words.replace("同行", "多数公司") if everyone else words
    peers = "" if key in SIGNED or key == "vol" or everyone or not figure else "同行中" + " " * words[0].isascii()
    text = f"{peers}{words}" + (f"（{figure}）" if figure else "")
    if key == "cash" and market == "us":  # the US's cash backing is over total assets (signals.CASH_SCALE)
        text = text.replace("差额占营收", "差额占总资产")
    return text.replace("市盈率", "扣非市盈率") if market == "cn" and c == "ep" else text  # CN's earnings are 扣非


def ranked(r: dict, market: str, every: bool = False) -> list[str]:
    """The components of the families that move the value (`every`: of all three), the weakest first."""
    fams = list(FAMILIES) if every else MOVES
    used = sorted({c for f in fams for c in FAMILIES[f][market]})
    if bool(r.get("cyclical", False)) and pd.notna(r.get("p_ep8")):  # its trailing profit read as the normal year's
        used = [c for c in used if c not in NORMAL_FOR]
    return sorted((c for c in used if pd.notna(r.get(f"p_{c}"))), key=lambda c: r[f"p_{c}"])


def strong(r: dict, market: str, n: int = 2) -> str:
    """The strongest that read well, else the strongest. What `risks` warns of is no strength, however the peers do: a price
    that swings by half (高伟电子's 51% is calm beside its peers), a multiple of 40, a fall since a good year, a profit far above its
    usual one and the low multiple of it, a cash flow that its investment eats up."""
    warned = {c for on, words in ((number(r, "vol_1y") >= CARDS["swing"], ["vol"]), (forward(r) >= CARDS["dear"], ["ep", "fep", "ep8"]),
                              (number(r, "ret_6m") <= CARDS["big_fall"], ["mom"]), (peak(r), ["roe", "opa", *NORMAL_FOR]), (spent(r), ["cash"])) if on for c in words}
    have = [c for c in ranked(r, market)[::-1] if c not in warned]
    return "；".join(phrase(r, c, market) for c in ([c for c in have if reads_well(r, c, market)] or have)[:n])


def weak(r: dict, market: str, n: int = 2, every: bool = False) -> str:
    """The weakest that read badly; "" where none does."""
    return "；".join(phrase(r, c, market) for c in [c for c in ranked(r, market, every) if not reads_well(r, c, market)][:n])


# ---------- what could go wrong ----------

def revised(r: dict) -> float | None:
    """The change of the analysts' profit forecast in three months."""
    now, was = number(r, "est_now"), number(r, "est_90")
    return now / was - 1 if was > 0 and now == now else None


def line(r: dict, kind: str) -> tuple[float, str] | None:
    """How far the price is from where the rating changes, the value moving with it by today's price's share
    (valuation.averaged), when that is close. A 卖出 also needs a target no higher than the price (valuation.lines)."""
    cut, word = {"buy": ("buy_at", "持有"), "hold": ("sell_at", "卖出"), "sell": ("sell_at", "持有")}[kind]
    at = number(r, cut) if kind == "buy" else min(number(r, cut), number(r, "yield"))
    need, share = 1 + (at - NORMAL) / CLOSES, number(r, "share_today")
    x = (number(r, "over") / need) ** (1 / (1 - share)) - 1 if need > 0 and share < 1 else math.nan
    return (x, word) if abs(x) <= CARDS["near"] else None


def above(r: dict) -> float:
    """The last twelve months' profit over a normal year's (signals.long_run)."""
    return number(r, "c_ep") / number(r, "c_ep8") if number(r, "c_ep8") > 0 else math.nan


def peak(r: dict) -> bool:
    return above(r) >= CARDS["cycle_peak" if bool(r.get("cyclical", False)) else "peak"]


def spent(r: dict) -> str:
    """Where the last fiscal year's investment took more than the business brought in, or it brought in nothing: Oracle's 55.7bn beside
    32.0bn. It moves no value (over ten years such companies returned as the others did), but a holder must know it."""
    came, went = number(r, "ocf_year"), abs(number(r, "capex_year"))
    if r.get("fin_sector") or not (came <= 0 or went >= CARDS["spent"] * came):
        return ""
    return ("上一财年经营没有收进现金" if came <= 0 else f"上一财年投资花的钱是经营现金流的 {went / came:.1f} 倍") + "：缺口要靠借钱或存款补，投资收不回来就伤股东"


def risks(r: dict, kind: str, market: str) -> list[tuple[str, str]]:
    """(short name, the risk and what it does), the most serious first. Short names only for what the message warns of."""
    fall, cut, pe = number(r, "ret_6m"), revised(r), forward(r)
    debt, shares, swing = number(r, "debt_ratio"), math.expm1(number(r, "c_iss")), number(r, "vol_1y")
    normal = above(r)
    ahead = number(r, "profit_next0") / number(r, "profit0") - 1 if number(r, "profit0") > 0 else math.nan
    m, net = driver(r) if number(r, "over") > 0 else None, number(r, "ev") - number(r, "mcap")
    owed = 0.0 if net <= 0 else net / number(r, "ebit") if number(r, "ebit") > 0 else math.nan  # net cash: nothing owed
    out = []
    if number(r, "np_ttm") <= 0:
        out.append(("亏损", "近 12 个月亏损：没有利润托底，生意不顺时股价跌得快"))
    if fall <= CARDS["big_fall"]:
        why = "市场可能已经看到预测里还没有的坏消息" + ("；过去 A 股里跌这么多还评为买入的，之后一年多数继续下跌" if market == "cn" and kind == "buy" else "")
        out.append((f"半年跌 {-fall:.0%}", f"半年跌了 {-fall:.0%}：{why}"))
    if cut is not None and cut <= CARDS["cut"]:
        out.append((f"盈利预测下调 {-cut:.0%}", f"分析师 3 个月把盈利预测下调了 {-cut:.0%}：下调往往不止一次"))
    elif m and m["now"] <= (1 - CARDS["repriced"]) * m["usual"] and fall > CARDS["big_fall"]:
        out.append(("", f"市场给它的倍数比半年平均低 {1 - m['now'] / m['usual']:.0%}：如果是看法变了，不是一时的情绪，我们的目标价就偏高"))
    high = f"盈利能力是多年平均的 {normal:.1f} 倍" if normal < 10 else "多年平均几乎不赚钱，现在的利润远高于平时"
    if peak(r):
        out.append(("", f"{high}：" + ("行业景气回落时，利润和股价会一起跌" if bool(r.get("cyclical", False)) else "这么高的水平未必能保持")))
    if spent(r):
        out.append(("", spent(r)))
    if not r.get("fin_sector") and debt >= CARDS["heavy_debt"] and not owed < CARDS["owed"]:
        size = "负债超过资产" if debt > 1 else f"负债是资产的 {debt:.0%}"
        out.append(("", size + (f"，净债务相当于 {owed:.0f} 年的营业利润" if owed == owed else "") + "：利率上升或生意变差时压力大"))
    if shares >= CARDS["dilution"]:
        out.append(("", f"一年里股本增加 {shares:.0%}：每股分到的利润被摊薄"))
    if pe >= CARDS["dear"]:
        out.append(("", f"预期市盈率 {pe:.0f} 倍：增长一放慢，股价会跌得很多"))
    if ahead >= CARDS["growth"]:
        out.append(("", f"股价里算进了高增长：利润预计第二年还要再增 {ahead:.0%}，做不到就撑不住"))
    if near := line(r, kind):
        out.append(("", f"{NEAR}：股价再涨 {max(near[0], 0.01):.0%} 左右，评级就降为{near[1]}"))
    if swing >= CARDS["swing"]:
        out.append(("", f"股价一年波动 {swing:.0%}：短期大涨大跌很常见"))
    return out


def doubts(r: dict, market: str) -> list[str]:
    """What would prove a 卖出 wrong, the likeliest first."""
    up, cut, ahead = number(r, "ret_6m"), revised(r), number(r, "profit_next0") / number(r, "profit0") - 1 if number(r, "profit0") > 0 else math.nan
    out = []
    if near := line(r, "sell"):
        out.append(f"{NEAR}：股价再跌 {max(-near[0], 0.01):.0%} 左右，评级就升为{near[1]}")
    if cut is not None and cut >= -CARDS["cut"]:
        out.append(f"分析师 3 个月把盈利预测上调了 {cut:.0%}：如果继续上调，股价就不算贵")
    if ahead >= CARDS["growth"]:
        out.append(f"利润预计第二年还会增长 {ahead:.0%}：做得到的话，业绩能追上股价")
    if not number(r, "profit0") > 0:
        out.append("还没有利润：这类公司的估值本来就不准，一条好消息就能让股价大涨")
    if market != "cn" and up >= -CARDS["big_fall"]:  # price momentum has paid in the US and Hong Kong, not in China
        out.append(f"半年涨了 {up:.0%}：涨势强的股票常常还会涨一阵")
    return out


def bare(words: str) -> str:
    return words.removeprefix("同行中").lstrip().replace("比同行", "").replace("比多数公司", "")


def needed(r: dict) -> str:
    """How much more profit and sales than forecast a 卖出 would need at the least to be a 持有, by the valuation's own arithmetic: the
    plainest test of one with no closer doubt. The least: a profit above the company's usual level fades in the cash flow, and
    estimates further apart count for less, so most need more."""
    need = 1 + (min(number(r, "sell_at"), number(r, "yield")) - NORMAL) / CLOSES
    have = [k for k in PAID if number(r, f"{k}0") > 0]
    share = lambda k: number(r, f"share_{k}") if number(r, f"share_{k}") > 0 else 0.0
    moves_ = share("multiple") * sum(k != "book" for k in have) / max(len(have), 1) + share("cash")
    more = (need / number(r, "over")) ** (1 / moves_) - 1 if need > 0 and moves_ > 0 and number(r, "profit0") > 0 else math.nan
    return f"利润和销售额至少要比预计高 {math.floor(more * 100)}%，评级才会升为持有：做得到的话，是我们看错" if 0.01 <= more <= MOST else ""


def card(r: dict, kind: str, market: str) -> dict:
    """The words of one name on a list: why, points, risk and flags (short, for the message)."""
    if kind == "sell":
        found = doubts(r, market)[:2]
        return {"why": gap(r), "points": weak(r, market), "risk": "；".join(found) or needed(r) or f"和同行比也有强项：{bare(strong(r, market, 1))}", "flags": ""}
    found = risks(r, kind, market)
    text = "。".join(x for _, x in found[:2])
    if all(x.startswith(NEAR) for _, x in found):  # none, or only a rating close to its line
        least = weak(r, market, 1, every=True)
        text = "。".join(x for x in (text, "没有突出的财务风险" + (f"，和同行比最弱的是：{bare(least)}" if least else "")) if x)
    return {"why": gap(r), "points": strong(r, market), "risk": text, "flags": "、".join(x for x, _ in found[:2] if x)}
