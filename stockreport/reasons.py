"""Why a name is rated as it is and what could go wrong, in the written Chinese of a broker's report (docs/PLAN.md, "The words"),
for the lists' cards and the company report alike. Code writes every word from the figures the valuation and the score read; no AI.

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
from stockreport.valuation import CLOSES, MONTHS, NORMAL, PAID, pulls

CARDS = CONFIG["cards"]
SAME = 0.03  # a move smaller than this is 持平
QUIET = "未见突出的财务风险"  # a card without a risk of its own
NEAR = "接近评级分界"
MOVES = ("quality", "momentum")  # the families that move the value (valuation.strength)
FEW = 0.005  # shares added in a year that change nothing
MOST = 2.0  # a rise in profit and sales beyond this is no test of anything
FIGURE = {"profit": ("预测利润", "预期市盈率"), "sales": ("预测营收", "预期市销率"), "book": ("净资产", "市净率")}
SIGNED = {"cash", "mom", "sue", "rev", "rg", "pg", "iss"}  # worded by the figure's sign; the rest by the peers' median
times = lambda x: f"{x:.1f} 倍" if x >= 1 else f"{x:.2f} 倍"
share = lambda x: f"{x:.1%}" if abs(x) < 0.01 else f"{x:.0%}"
WORDS = {  # component -> (good, bad, the figure shown)
    "ep": ("市盈率低", "市盈率高", lambda x: times(1 / x) if x > 0 else "亏损"),
    "fep": ("预期市盈率低", "预期市盈率高", lambda x: times(1 / x) if x > 0 else "预计亏损"),
    "bp": ("市净率低", "市净率高", lambda x: times(1 / x)),
    "sp": ("过去 12 个月市销率低", "过去 12 个月市销率高", lambda x: times(1 / x)),
    "roe": ("ROE 高", "ROE 低", share),
    "opa": ("总资产盈利能力较强", "总资产盈利能力较弱", lambda x: f"营业利润占总资产 {share(x)}"),
    "cash": ("经营现金流多于利润", "利润的现金含量偏低", lambda x: f"差额占营收 {x:+.0%}" if abs(x) <= 1 else ""),
    "mom": ("近一年股价走强", "近一年股价走弱", lambda x: f"{x:+.0%}，不含最近一个月"),
    "sue": ("最新季度利润好于往年同期", "最新季度利润差于往年同期", lambda x: ""),
    "rev": ("分析师三个月内上调{}盈利预测", "分析师三个月内下调{}盈利预测", lambda x: f"相当于股价的 {x:+.1%}"),  # the year: phrase
    "ev": ("企业价值相对营业利润较低", "企业价值相对营业利润较高", lambda x: times(1 / x) if x > 0 else "营业亏损"),
    "dy": ("股息率高", "股息率低", lambda x: f"{x:.1%}"),
    "ep8": ("多年平均利润口径的市盈率低", "多年平均利润口径的市盈率高", lambda x: times(1 / x) if x > 0 else "多年平均亏损"),
    "prof8": ("8 年平均资产回报率高", "8 年平均资产回报率低", share),
    "vol": ("股价波动低于同行", "股价波动高于同行", lambda x: f"年化 {x:.0%}"),
    "rg": ("营收同比增长", "营收同比下降", lambda x: f"{x:+.0%}"),
    "pg": ("利润同比增长", "利润同比下降", lambda x: "已亏损" if x <= -1 else "增长 3 倍以上，上年同期基数低" if x > 3 else f"{x:+.0%}"),
    "iss": ("近一年股本减少", "近一年股本增加", lambda x: f"{np.expm1(x):+.1%}"),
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
    multiple now and the one the value reads, and whether that is the company's own (valuation.usual) or its industry's. None
    where there is none to read: of a profit the company hadn't in those months."""
    cap, unit = ([number(r, f"{k}{i}") for i in range(MONTHS + 1)] for k in ("cap", name))
    if not number(r, "share_multiple") > 0 or not unit[0] > 0 or not number(r, f"usual_{name}") > 0:
        return None
    known = [(c, u) for c, u in zip(cap[1:], unit[1:]) if c == c and u == u]
    own = len(known) >= 4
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


def multiple(r: dict) -> str:
    """The usual multiple in words, with what the industry's did over the same months, which the value leaves out."""
    m = driver(r)
    unit, name = FIGURE[m["name"]]
    loss = m["name"] == "sales" and not number(r, "profit0") > 0
    turned = m["name"] == "sales" and not loss and not number(r, "usual_profit") > 0
    if not m["own"]:
        return f"{'预计仍将亏损，' if loss else ''}上市时间较短，参照行业倍数估值：{name} {times(m['now'])}，行业水平 {times(m['usual'])}"
    lead, p, u = "预计仍将亏损，采用市销率估值：" if loss else "近六个月内曾预计亏损，历史市盈率不适用，采用市销率估值：" if turned else "", m["price"], m["unit"]
    price = "股价与近六个月均价基本持平" if abs(p) < SAME else f"股价较近六个月均价{'高' if p > 0 else '低'} {abs(p):.0%}"
    way, rate = ("上升", "升幅") if u > 0 else ("下降", "降幅")
    if abs(u) < SAME:
        text = f"同期{unit}基本不变"
    elif abs(p) >= SAME and p * u > 0 and abs(u) > abs(p):
        text = f"同期{unit}{rate}更大（{abs(u):.0%}）"
    else:
        text = ("而" if abs(p) >= SAME and p * u < 0 else "") + f"同期{unit}{'仅' if abs(p) >= SAME and p * u > 0 and abs(u) < abs(p) / 2 else ''}{way} {abs(u):.0%}"
    shared, mine = -number(r, "shared"), math.log(m["now"] / m["usual"])  # the industry's multiples and its own: above 0, up
    (moved, by), further = ("上升", "升幅") if shared > 0 else ("下降", "降幅"), shared * mine > 0 and abs(shared) > abs(mine)
    went = "" if not abs(shared) >= SAME else f"，{'而' if shared * mine < 0 else '但' if further else ''}行业估值{f'{by}更大（{abs(math.expm1(shared)):.0%}）' if further else f'{moved} {abs(math.expm1(shared)):.0%}'}"
    beside = "与近六个月均值" if times(m["now"]) == times(m["usual"]) else f"{'高' if m['now'] > m['usual'] else '低'}于近六个月均值"
    return f"{lead}{price}，{text}；{name} {times(m['now'])}，{beside} {times(m['usual'])}{'相同' if beside[0] == '与' else ''}{went}"


def cash(r: dict) -> str:
    """The cash flow's part, beside the price as the company report has it."""
    x = number(r, "cash") - 1
    return "现金流折现值" + ("与现价接近" if abs(x) < SAME else f"较现价{'高' if x > 0 else '低'} {abs(x):.0%}")


def business(r: dict) -> str:
    place = number(r, "strong")
    if 0.4 <= place <= 0.6:
        return "质量与动量综合得分处于全市场中游"
    return f"质量与动量综合得分居全市场{'前' if place >= 0.5 else '后'} {max(math.ceil(min(place, 1 - place) * 100), 1)}%"


def gap(r: dict) -> str:
    """The reason for the rating: what makes a quarter or more of the gap between value and price, the largest first, then the
    largest part against it where it makes a third of it. Where the two are close: what pulls each way. First, where today's
    price is half of the value or more, that it is: the two others tell little there (Tesla's 97%). "" for a row without the
    valuation's columns (lists from before this method)."""
    if not number(r, "over") > 0 or number(r, "tilt") != number(r, "tilt"):
        return ""
    pull = pulls(r)
    parts = {multiple: pull["multiple"], cash: pull["cash"], business: pull["strong"]}
    aim = sum(parts.values())
    way = 1 if aim >= 0 else -1
    least = max(abs(aim), SAME)
    ranked_ = sorted(parts, key=lambda k: -parts[k] * way)
    for_ = [k for k in ranked_ if parts[k] * way >= least / 4]
    against = [k for k in ranked_[::-1] if -parts[k] * way >= least / 3][:1]
    said = "。".join(k(r) for k in for_) or (multiple(r) if number(r, "share_multiple") > 0 else cash(r))
    mostly = f"估值以当前股价为主（权重 {r['share_today']:.0%}）。" if r["share_today"] >= 0.5 else ""
    return mostly + ("内在价值与股价接近。" if abs(aim) < SAME else "") + said + "".join(f"。但{k(r)}" for k in against)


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
        words, figure = "近一年股本未增加", ""
    if key == "fep" and number(r, "profit0") > 0:  # the valuation's own multiple: one figure on the card
        figure = times(forward(r))
    if key == "bp" and number(r, "book0") > 0:
        figure = times(number(r, "cap0") / number(r, "book0"))
    if key == "pg" and words == good and number(r, "np_ttm") <= 0:  # a smaller loss, or one good quarter, is no 利润增长
        words, figure = "最近业绩好于上年同期", ""
    if key == "rev":  # the fiscal year revised (universe.estimates, __main__.scored): Micron's next year is FY2028
        words = words.format(f" {int(r['rev_year'])} 财年" if number(r, "rev_year") > 0 else "下一财年")
    if key == "ep8" and x <= 0:
        words, figure = "多年平均利润为负", ""
    everyone = str(r.get("peers", "")).startswith("全市场")
    if key == "vol":
        words = words.replace("同行", "多数公司") if everyone else words
    peers = "" if key in SIGNED or key == "vol" or everyone or not figure else "同行中" + " " * words[0].isascii()
    text = f"{peers}{words}" + (f"（{figure}）" if figure else "")
    if key == "cash" and market == "us":  # the US's cash backing is over total assets (signals.CASH_SCALE)
        text = text.replace("差额占营收", "近 12 个月差额占总资产")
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
    x = turn(number(r, "over"), at, number(r, "share_today"))
    return (x, word) if abs(x) <= CARDS["near"] else None


def turn(over: float, at: float, share: float) -> float:
    """The price's own move that brings the year's return to `at`, all else equal: the value follows it by today's price's share."""
    need = 1 + (at - NORMAL) / CLOSES
    return (over / need) ** (1 / (1 - share)) - 1 if need > 0 and share < 1 else math.nan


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
    return ("上一财年经营活动未产生现金净流入" if came <= 0 else f"上一财年资本开支为经营现金流的 {went / came:.1f} 倍") + "：资金缺口依赖借款或现金储备，投资回报不及预期将损害股东价值"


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
        out.append(("亏损", "近 12 个月亏损：缺乏盈利支撑，经营不及预期时股价下行风险较大"))
    if fall <= CARDS["big_fall"]:
        why = "市场可能已反映盈利预测尚未计入的负面信息" + ("；A 股历史上同等跌幅后仍评为买入的公司，随后一年多数继续下跌" if market == "cn" and kind == "buy" else "")
        out.append((f"近六个月下跌 {-fall:.0%}", f"近六个月股价下跌 {-fall:.0%}：{why}"))
    if cut is not None and cut <= CARDS["cut"]:
        out.append((f"盈利预测下调 {-cut:.0%}", f"分析师三个月内将盈利预测下调 {-cut:.0%}：下调往往具有持续性"))
    elif m and m["now"] <= (1 - CARDS["repriced"]) * m["usual"] and not fall <= CARDS["big_fall"]:  # a young listing has no six months to fall in
        out.append(("", f"估值倍数较近六个月均值低 {1 - m['now'] / m['usual']:.0%}：若反映的是基本面预期恶化而非短期情绪，目标价存在高估风险"))
    high = f"盈利能力为多年均值的 {normal:.1f} 倍" if normal < 10 else "多年平均利润接近于零，当前盈利远高于常态"
    if peak(r):
        out.append(("", f"{high}：" + ("行业景气回落时，盈利与股价可能同步下行" if bool(r.get("cyclical", False)) else "高盈利水平的可持续性存疑")))
    if spent(r):
        out.append(("", spent(r)))
    if not r.get("fin_sector") and debt >= CARDS["heavy_debt"] and not owed < CARDS["owed"]:
        size = "资不抵债" if debt > 1 else f"资产负债率 {debt:.0%}"
        out.append(("", size + (f"，净债务相当于 {owed:.0f} 年的营业利润" if owed == owed else "") + "：利率上行或经营转弱时偿债压力较大"))
    if shares >= CARDS["dilution"]:
        out.append(("", f"近一年股本增加 {shares:.0%}：每股收益被摊薄"))
    if pe >= CARDS["dear"]:
        out.append(("", f"预期市盈率 {pe:.0f} 倍：增速放缓时估值回落空间较大"))
    if ahead >= CARDS["growth"]:
        out.append(("", f"盈利预测增速较高：预计第二年利润再增 {ahead:.0%}，若未兑现，内在价值与目标价将下调"))
    if near := line(r, kind):
        out.append(("", f"{NEAR}：股价再上涨约 {max(near[0], 0.01):.0%}，评级将下调至{near[1]}"))
    if swing >= CARDS["swing"]:
        out.append(("", f"年化波动率 {swing:.0%}：短期价格波动较大"))
    return out


def doubts(r: dict, market: str) -> list[str]:
    """What would prove a 卖出 wrong, the likeliest first: among it all the growth analysts forecast, of which the value counts half."""
    up, cut, ahead = number(r, "ret_6m"), revised(r), number(r, "said_profit_next0") / number(r, "said_profit0") - 1 if number(r, "said_profit0") > 0 else math.nan
    out = []
    if near := line(r, "sell"):
        out.append(f"{NEAR}：股价再下跌约 {max(-near[0], 0.01):.0%}，评级将上调至{near[1]}")
    if cut is not None and cut >= -CARDS["cut"]:
        out.append(f"分析师三个月内将盈利预测上调 {cut:.0%}：若持续上调，当前估值将趋于合理")
    if ahead >= CARDS["growth"]:
        out.append(f"分析师预测第二年利润增长 {ahead:.0%}，内在价值仅计入预测增长的一半：若全部兑现，盈利增长可消化当前估值")
    if not number(r, "profit0") > 0:
        out.append("尚未盈利：此类公司估值的不确定性较高，正面消息可能推动股价大幅上涨")
    if market != "cn" and up >= -CARDS["big_fall"]:  # price momentum has paid in the US and Hong Kong, not in China
        out.append(f"近六个月上涨 {up:.0%}：强势股的上涨趋势往往具有延续性")
    return out


def bare(words: str) -> str:
    return words.removeprefix("同行中").lstrip().replace("于同行", "").replace("于多数公司", "")


def needed(r: dict) -> str:
    """How much more profit and sales than we expect a 卖出 would need at the least to be a 持有, by the valuation's own arithmetic: the
    plainest test of one with no closer doubt. The least: a profit above the company's usual level fades in the cash flow, and
    estimates further apart count for less, so most need more."""
    need = 1 + (min(number(r, "sell_at"), number(r, "yield")) - NORMAL) / CLOSES
    have = [k for k in PAID if number(r, f"{k}0") > 0]
    share = lambda k: number(r, f"share_{k}") if number(r, f"share_{k}") > 0 else 0.0
    moves_ = share("multiple") * sum(k != "book" for k in have) / max(len(have), 1) + share("cash")
    more = (need / number(r, "over")) ** (1 / moves_) - 1 if need > 0 and moves_ > 0 and number(r, "profit0") > 0 else math.nan
    return f"盈利和营收需较本报告预测高出至少 {math.floor(more * 100)}%，评级才会上调至持有：若得以实现，则本评级判断有误" if 0.01 <= more <= MOST else ""


def card(r: dict, kind: str, market: str) -> dict:
    """The words of one name on a list: why, points, risk and flags (short, for the message)."""
    if kind == "sell":
        found = doubts(r, market)[:2]
        return {"why": gap(r), "points": weak(r, market), "risk": "；".join(found) or needed(r) or f"相对同行的优势：{bare(strong(r, market, 1))}", "flags": ""}
    found = risks(r, kind, market)
    text = "。".join(x for _, x in found[:2])
    if all(x.startswith(NEAR) for _, x in found):  # none, or only a rating close to its line
        least = weak(r, market, 1, every=True)
        text = "。".join(x for x in (text, QUIET + (f"，相对同行的短板为：{bare(least)}" if least else "")) if x)
    return {"why": gap(r), "points": strong(r, market), "risk": text, "flags": "、".join(x for x, _ in found[:2] if x)}
