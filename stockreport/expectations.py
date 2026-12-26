"""What to expect from each list, in plain words (docs/PLAN.md, "What to expect"): what the same rules returned over the
twelve months after each past month end (backtest/lists.py writes expect.json), beside the market's average stock and its
index fund. An interval that includes zero is 还没有证明."""

import json
from pathlib import Path

import pandas as pd

from stockreport.baskets import verdict

PATH = Path(__file__).with_name("expect.json")
NAMES = {"buy": "买入 10", "hold": "持有 10", "sell": "卖出 10"}
SAID = {"above": "历史上高于平均", "below": "历史上低于平均", "unproven": "还没有证明有差别"}
EVIDENCE = {
    "cn": "已发表研究：A 股的盈利质量、业绩超预期后的漂移和低波动长期有效；价格动量在 A 股 20 年不赚钱，所以 A 股的动量主要看业绩和预测的变化。",
    "us": "已发表研究：质量、动量和分析师预测调整在美国有几十年记录，但公开后超额收益平均缩水过半；2018-2026 年的美股大公司里，几乎都没赚到超额收益。",
    "hk": "已发表研究：港股质量的证据较多，价格动量的证据不一；含港股的亚洲 7 个市场里，多数市场股价随分析师预测调整同向。",
}
HELD = {  # what each market's history holds (backtest/dead.py)
    "cn": "历史含 2019 年以来退市的 A 股",
    "hk": "历史含今天仍上市的港股和 2023 年以后退市的港股，更早退市的不在里面",
    "us": "历史只含今天仍上市的美股，后来破产、退市的都不在里面，所以三种名单都比实际好看，卖出尤其如此",
}
HOW = ("怎么算的：每个月末按当时能看到的数据、同样的规则评级和选股，各持有一年，含股息，没有扣交易成本。过去的分析师预测没有免费的记录，所以历史里用当时过去一年的营收和利润，"
       "下一年的增长按过去一年营收增速的一部分推算。相邻的时段大部分重叠，95% 区间按整段重抽样算；区间含 0 就写「还没有证明」。"
       "上市不满一年的公司现在参加评级，历史里没有。历史不代表未来。")


def _measured() -> dict:
    return json.loads(PATH.read_text(encoding="utf-8"))


def miss(market: str, level: str) -> dict:
    """How far, in the middle case, the price a year on was from the target of the market's companies at this level of
    confidence, and the years it was measured on."""
    e = _measured()[market]
    return {"miss": e["miss"][level], "from": e["first"][:4], "to": str(pd.Period(e["last"], "M") + 12)[:4]}


def misses(markets: dict[str, str]) -> tuple[str, str]:
    """Page 1's sentence on how far a target is off, and the back page's figures (`markets`: code -> name)."""
    e = _measured()
    span = lambda k: "{:.0%} 到 {:.0%}".format(*sorted(e[m]["miss"][k] for m in markets)[::len(markets) - 1]) if len(markets) > 1 else f"{e[[*markets][0]]['miss'][k]:.0%}"
    came = "、".join(f"{name} {e[m]['buy']['shown']:+.0%} 对 {e[m]['buy']['mean']:+.0%}" for m, name in markets.items())
    return (f"单只股票看错很常见。过去，一年后的股价和目标价，置信度高的公司通常差 {span('高')}，低的差 {span('低')}。"
            f"买入名单过去显示的潜在回报和后来实际赚到的（平均每年）：{came}。能不能胜过同市场的平均，见各市场的「过去」一行和附录。",
            "过去一年后的股价和目标价，处在中间的公司差多少（高、中、低）：" + "；".join(
                f"{name} " + "、".join(f"{e[m]['miss'][k]:.0%}" for k in "高中低") for m, name in markets.items()) + "。")


def expect(market: str, fund: str) -> dict:
    """The market's line on page 1 and in the message (`short`), and the back page's table and note."""
    e = _measured()[market]
    said = {k: SAID[verdict(e[k])] for k in NAMES}
    end = str(pd.Period(e["last"], "M") + 12)
    row = lambda fn: [fn(e[k]) for k in NAMES]
    table = [("结论（和同市场平均比）", list(said.values())), ("当时显示的潜在回报", row(lambda x: f"{x['shown']:+.1%}")), ("实际平均每年", row(lambda x: f"{x['mean']:+.1%}")),
             (f"十只里中间的那只（同市场 {e['typical']:+.1%}）", row(lambda x: f"{x['typical']:+.1%}")),
             (f"比同市场平均（{e['all']:+.1%}）", row(lambda x: f"{x['mean'] - e['all']:+.1%}")),
             ("　95% 区间", row(lambda x: f"{x['lo']:+.1%} ~ {x['hi']:+.1%}")),
             ("　领先的时段", row(lambda x: f"{x['ahead']:.0%}")),
             (f"比{fund}（{e['fund']:+.1%}）", row(lambda x: f"{x['mean'] - e['fund']:+.1%}")),
             (f"最差的一年（{fund} {e['fund_worst']:+.0%}）", row(lambda x: f"{x['worst']:+.0%}"))]
    less, more = e["buy"]["mean"] < e["all"], e["sell"]["mean"] > e["all"]  # the ratings the market went against
    against = "，".join(["买入的反而比平均赚得少"] * less + ["卖出的反而比平均涨得多"] * more)
    unproven = [NAMES[k][:2] for k in NAMES if verdict(e[k]) == "unproven"]
    short = (f"同样的规则在 {e['first'][:4]}-{end[:4]} 年平均每年：" + "、".join(f"{NAMES[k][:2]} {e[k]['mean']:+.0%}" for k in NAMES)
             + f"；同市场平均 {e['all']:+.0%}，{fund} {e['fund']:+.0%}。"
             + (f"{against}。" if against else "")
             + ("三种的差别都还没有证明。" if len(unproven) == 3 else f"{'、'.join(unproven)}的差别还没有证明。" if unproven else ""))
    return {"short": short, "table": table, "note": f"{e['first']} 至 {e['last']} 共 {e['months']} 个月末。{HELD[market]}。{EVIDENCE[market]}"}
