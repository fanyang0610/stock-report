"""The 预期 figures in plain words (docs/PLAN.md "What to expect"): each market's history run (backtest/qvm.py,
data/history/expect.json) per rating, the list against its basket first and then against the index fund, the typical
name beside the mean, the broad group beside the list, the share of periods ahead and an interval (baskets.py). The
words follow the evidence: an interval that includes zero is 还没有证明."""

import json

import pandas as pd

from stockreport import baskets
from stockreport.config import DATA
from stockreport.score import NAMES

PATH = DATA / "history" / "expect.json"  # written by the history run
EVIDENCE = {
    "cn": "已发表研究：A 股的价值（尤其 E/P）、业绩超预期后的漂移和低波动长期有效（低波动：Blitz、Hanauer、van Vliet 2021），"
          "中证红利低波按股息率和低波动选股；价格动量在 A 股 20 年不赚钱，所以 A 股的动量用业绩意外、利润和营收同比和分析师预测调整"
          "（含 A 股、港股的亚洲 7 个市场里，多数市场股价随预测调整同向：S&P DJI 2017）。",
    "us": "已发表研究：价值（含 EBIT/EV：Greenblatt、Gray-Carlisle）、质量（含净发行股份：quality-minus-junk 的派息一项）、动量（含利润和"
          "营收同比）和分析师预测调整在美国有几十年记录（预测调整：Chan、Jegadeesh、Lakonishok 1996），但公开后超额收益平均缩水过半"
          "（McLean-Pontiff 2016）。",
    "hk": "已发表研究：港股价值和质量的证据较多，恒生港股通红利低波按股息率和低波动选股，价格动量的证据不一；含港股的亚洲 7 个市场里，"
          "多数市场股价随分析师预测调整同向（S&P DJI 2017）。",
}
HELD = {  # what each market's history holds (stage 27; backtest/dead.py)
    "cn": "历史含 2019 年以来退市的 A 股（价格和当时公布的财报来自 Baostock；仍上市公司的财务数字是后来修订过的版本）",
    "hk": "历史含今天仍上市的港股和 2023 年以后退市、东方财富仍保留资料的港股，更早退市的不在里面",
    "us": "历史只含今天仍上市的美股（没有免费数据保留退市美股的股价）",
}
LACKS = {  # components and screens the live lists use that the history lacks (US EBIT/EV from SEC filings, stage 44)
    "cn": "分析师预测（预期 E/P、预测调整）、EBIT/EV、财务困境和应计利润筛选",
    "us": "分析师预测（预期 E/P、预测调整）、财务困境和应计利润筛选",
    "hk": "分析师预测（预期 E/P、预测调整）、EBIT/EV、财务困境和应计利润筛选",
}
REBUILT = ("买入的历史只重建了规则的一部分：个股研究的买入要用分析师预测，历史里没有，用价值评分排在前列（和今天研究评为买入的占比相同）"
           "的股票代替；两种投资逻辑（护城河：多年净资产回报高于股权成本；低估修复：按多年平均利润便宜且利润率或营收回升）用当时公布的年报"
           "重算；分析师预测调整和财务困境概率没有历史。完整的规则（研究评级、资本回报、预测调整）从第一份名单起实盘跟踪。")
STEPS = {"by score, no places": "去掉行业名额", "+ value stand-in": "用价值评分排前代替研究评级",  # backtest/buys.py's
         "+ only with a case": "只留投资逻辑成立的", "rule": "按逻辑强弱排序"}  # one change at a time from the old rule
HALVES = {"choose": "前一段", "check": "后一段"}


def buy_note(e: dict) -> str:
    """The rebuilt Buy against the rule to stage 50 (its 10 best scores) in each half of the history (backtest/buys.py,
    expect.json's "buys"), and where the gap of a half it lags comes from: the step of the chain that moves it most."""
    b = e.get("buys") or {}
    rule = f"H1 cap {b.get('limit') or '-'}"
    if not all((b.get(h) or {}).get(rule) and b[h].get("old top 10") for h in HALVES):
        return ""
    gap = {h: b[h][rule]["excess"] - b[h]["old top 10"]["excess"] for h in HALVES}
    said = "；".join(f"{HALVES[h]}（{b[h][rule]['first'][:4]}-{b[h][rule]['last'][:4]}）{'多' if g >= 0 else '少'}赚 {abs(g):.1%}"
                     for h, g in gap.items())
    out = f"和旧规则（评分前 10 名、按行业名额）比，这条重建的规则每年：{said}，{'两段不一致，没有证明更好' if (gap['choose'] >= 0) != (gap['check'] >= 0) else '两段都多赚' if gap['check'] >= 0 else '两段都少赚'}。"
    if (worse := [h for h, g in gap.items() if g < 0]):
        h = worse[-1]
        chain = ["old top 10", *[k for k in STEPS if k != "rule"], rule]
        moves = {STEPS.get(k, STEPS["rule"]): b[h][k]["excess"] - b[h][j]["excess"] for j, k in zip(chain, chain[1:]) if b[h].get(k)}
        step = min(moves, key=moves.get)
        out += (f"{HALVES[h]}落后主要来自「{step}」这一步（每年 {moves[step]:+.1%}）"
                + ("：研究评级本身在历史里无法重建，只能实盘跟踪。" if step == STEPS["+ value stand-in"] else "。"))
    return out


SELL_NOTE = {  # stages 43 and 45 (docs/BACKTEST.md sections 43, 45): why the page doesn't call Sell names expected to lag
    "cn": "它引用的研究（Liu、Stambaugh、Yuan 2019）按论文的做法在 2019 年以来的全部 A 股上重做，和作者公布的结果走势一致：卖方一侧"
          "持有 1 个月确实跑输；换成市值前 400 的大公司、持有 12 个月，就不再跑输。所以这里不说它们预计跑输。",
    "us": "按这条规则排在最弱十分之一的大公司，平均收益没有在前后两段历史里都跑输（典型一只两段都偏弱，是少数大涨的股票拉高了平均），"
          "证据不足，所以这里不说它们预计跑输。",
    "hk": "按这条规则排在最弱十分之一的大公司，在前后两段历史里没有都跑输，证据不足，所以这里不说它们预计跑输。",
}
NO_SKILL = ("美股的评分排名在这段历史里没有显示出选股能力（排名先后和之后 12 个月的收益几乎无关）：已发表的价值、动量、质量、低波动"
            "倾斜在 2018-2026 年的美股大公司里自己就几乎没赚钱或亏钱，我们的指标大体跟着它们走。")  # stage 44, BACKTEST.md section 44
KINDS = {"buy": "买入 10", "hold": "持有 10", "sell": "卖出 10"}
VERDICT = {"buy": {"above": "历史上跑赢", "below": "历史上跑输", "unproven": "还没有证明跑赢"},
           "hold": {"above": "历史上跑赢", "below": "历史上跑输", "unproven": "还没有证明有差别"},
           "sell": {"above": "历史上反而跑赢", "below": "历史上跑输", "unproven": "还没有证明会跑输"}}
FUND = {"above": "历史上跑赢", "below": "历史上跑输", "unproven": "还没有证明"}  # a figure against the index fund
BRIEF = {"above": "跑赢", "below": "跑输", "unproven": "未证明"}  # the WeChat text's words


def signed(x: float | None) -> str:
    return "–" if x is None else "0.0%" if abs(x) < 0.0005 else f"{x:+.1%}"


def interval(f: dict) -> str:
    return "–" if f.get("lo") is None else f"{signed(f['lo'])} ~ {signed(f['hi'])}"


def more(x: float, who: str) -> str:
    return f"和{who}差不多" if abs(x) < 0.0005 else f"比{who}{'多' if x > 0 else '少'}赚 {abs(x):.1%}"


def table(comp: dict, fund: str) -> list[tuple[str, list[str]]]:
    """The comparison table's rows: (label, one cell per rating)."""
    cells = lambda fn: [fn(kind, comp[kind]) for kind in KINDS]
    mean = lambda name: cells(lambda _, c: signed(c[name]["mean"]))
    ci = lambda name: cells(lambda _, c: interval(c[name]))
    ahead = lambda name: cells(lambda _, c: f"{c[name]['ahead']:.0%}")
    return [("结论（和对照组合比）", cells(lambda k, c: VERDICT[k][baskets.verdict(c["basket"])])),
            ("比对照组合，平均每年", mean("basket")), ("　95% 区间", ci("basket")), ("　领先对照组合的时段", ahead("basket")),
            ("典型一只比对照组合的典型一只", mean("typical")), ("名单所在大组比对照组合", mean("group")),
            ("　大组的典型一只比对照组合的典型一只", mean("group_typical")),
            (f"比{fund}，平均每年", mean("fund")), ("　95% 区间", ci("fund")), (f"　领先{fund}的时段", ahead("fund")),
            (f"典型一只比{fund}", mean("typical_fund")), (f"对照组合比{fund}（买法本身）", mean("basket_fund"))]


def dead_line(e: dict, fund: str) -> str:
    """US: the history has only today's listings, so the large companies' bankruptcies are put back at Shumway's
    delisting returns (backtest/dead.py us_correction)."""
    d = (e.get("dead") or {}).get("sell")
    if not d:
        return "历史里只有今天仍上市的公司，后来破产、退市的都不在里面，模拟里的卖出比实际好看。"
    return (f"按已发表的退市损失把大公司破产放回历史，卖出{more(d['Nasdaq']['excess'], fund)}（最坏按全部亏光算"
            f"{more(d['total loss']['excess'], fund)}）。")


def expect(market: str, fund: str) -> dict:
    """The market page's verdict (`line`), table and notes, Hold's and Sell's paragraphs under their headings, the
    summary's buys (`short`) and Hold and Sell (`rated`), and the back page's details; "not run yet" where the history
    run hasn't written this market's comparisons."""
    runs = json.loads(PATH.read_text(encoding="utf-8")) if PATH.exists() else {}
    e = runs.get(market, {})
    if "compare" not in e:
        none = "历史模拟尚未运行。"
        return {"line": none, "table": [], "note": "", "short": none, "rated": "", "hold": none,
                "sell": none + SELL_NOTE[market], "detail": [EVIDENCE[market]]}
    comp, n10, r = e["compare"], e["portfolios"]["10"], e["ratings"]
    fell = lambda x: (f"持有的一年里从高点的最大跌幅（按月末价格），一般 {-x['fall_median']:.0%}（{fund} {-x['fall_fund_median']:.0%}），"
                      f"最差 {-x['fall_worst']:.0%}（{fund}同期 {-x['fall_worst_fund']:.0%}）")
    word = {k: VERDICT[k][baskets.verdict(comp[k]["basket"])] for k in KINDS}
    b = {k: comp[k]["basket"] for k in KINDS}
    brief = {k: BRIEF[baskets.verdict(b[k])] for k in KINDS}
    to_fund = {k: baskets.verdict(comp[k]["fund"]) for k in KINDS}
    lucky = ("有结论的比较也要小心：三个市场共九个这样的比较，区间偏窄，其中一个离开 0 可能是碰巧。"
             if any(baskets.verdict(b[k]) != "unproven" for k in KINDS) else "")
    no_skill = NO_SKILL if market == "us" and baskets.verdict(e["rank_corr"]) != "above" else ""
    end = str(pd.Period(e["last"], "M") + 12)
    line = ("过去每月建仓、持有一年，和对照组合（同样的行业名额，把名单能选的股票全部等额买入）比，平均每年："
            + "；".join(f"{KINDS[k]} 只{'多' if b[k]['mean'] >= 0 else '少'}赚 {abs(b[k]['mean']):.1%}，{word[k]}" for k in KINDS)
            + f"。买入{more(comp['buy']['fund']['mean'], fund)}（{FUND[to_fund['buy']]}），其中对照组合本身"
              f"{more(comp['buy']['basket_fund']['mean'], fund)}（这是买法，不是选股）。" + no_skill)
    note = (f"历史模拟：{e['first']} 至 {e['last']} 每月建仓、各持有 12 个月（最后一批到 {end}），共 {e['windows']} 个时段，相邻时段大部分"
            f"重叠。95% 区间：把连续 {baskets.BLOCK} 个月的结果整段重抽样算出（仍偏窄），含 0 就写「还没有证明」。大组是名单从中挑出的"
            "那一组，按名单的行业名额算：买入 = 投资逻辑成立的候选，持有 = 大公司里评分居中的五分之一，卖出 = 大公司里规则最弱的十分"
            f"之一。名单、对照组合和大组都扣一次交易成本。{lucky}{REBUILT}历史里缺{LACKS[market]}；{HELD[market]}。模拟偏乐观，不是保证。"
            f"买入 10 只最差的一个 12 个月 {n10['worst']:+.0%}（{fund}同期 {n10['worst_fund']:+.0%}）；{fell(n10)}。{buy_note(e)}")
    h, x = r["hold"], r["sell"]
    calm = h["vol"] / h["fund_vol"]
    short = (f"历史 {e['first'][:4]}-{end[:4]}：买入比对照组合每年 {signed(b['buy']['mean'])}（{brief['buy']}），比{fund} "
             f"{signed(comp['buy']['fund']['mean'])}（{BRIEF[to_fund['buy']]}）；最差一年 {n10['worst']:+.0%}（基金 "
             f"{n10['worst_fund']:+.0%}）；研究评级部分只能实盘跟踪。" + ("评分在历史里没显示出选股能力。" if no_skill else ""))
    rated = (f"持有比对照 {signed(b['hold']['mean'])}（{brief['hold']}），卖出 {signed(b['sell']['mean'])}（{brief['sell']}）。")
    hold = (f"历史模拟里持有 10 只{more(comp['hold']['fund']['mean'], fund)}（{FUND[to_fund['hold']]}）；股价波动是{fund}的 "
            f"{calm:.1f} 倍；{fell(h)}。10 只合起来每月的涨跌通常比大盘{'小' if calm < 1 else '大'}，大盘涨得多时会落后。")
    sell = (f"历史模拟里卖出 10 只自己平均每年 {x['mean']:+.1%}（{fund} {x['fund_mean']:+.1%}；和基金比：{FUND[to_fund['sell']]}），"
            f"波动是{fund}的 {x['vol'] / x['fund_vol']:.1f} 倍；{fell(x)}。跑输不等于下跌。"
            + (dead_line(e, fund) if market == "us" else "") + SELL_NOTE[market])
    p = e["portfolios"]
    detail = [f"只买前 5 只：最差的 12 个月相对基金 {p['5']['worst_excess']:+.0%}（10 只 {n10['worst_excess']:+.0%}），名单越短结果越分散。"
              f"每月建仓、同时持有 12 批的组合，整段历史里从高点的最大跌幅 {-n10['drawdown']:.0%}（{fund} {-e['fund_drawdown']:.0%}）。"]
    backwards = [f"{NAMES[k]}（前五分之一比后五分之一每 12 个月少 {-v:.1%}）"
                 for k, v in ((k, e.get("families", {}).get(f"f_{k}", 0)) for k in NAMES) if v <= -0.0005]
    if backwards:
        detail.append(f"这段历史里{'、'.join(backwards)}与已发表研究的方向相反；已发表研究的样本长得多，方法不变。")
    return {"line": line, "table": table(comp, fund), "note": note, "short": short, "rated": rated, "hold": hold,
            "sell": sell, "detail": detail + [EVIDENCE[market]]}
