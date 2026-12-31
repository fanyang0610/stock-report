"""What to expect from each list, in plain words (docs/PLAN.md, "What to expect"): what the same rules returned over the
twelve months after each past month end (backtest/lists.py writes expect.json), beside the market's average stock and its
index fund. An interval that includes zero is 未得到验证."""

import json
from pathlib import Path

import pandas as pd

from stockreport.baskets import verdict

PATH = Path(__file__).with_name("expect.json")
NAMES = {"buy": "买入 10", "hold": "持有 10", "sell": "卖出 10"}
SAID = {"above": "历史上高于平均", "below": "历史上低于平均", "unproven": "与平均的差异未得到验证"}
EVIDENCE = {
    "cn": "已发表研究：A 股的盈利质量、业绩超预期后的漂移和低波动长期有效；价格动量在 A 股 20 年内未产生超额收益，因此 A 股的动量评分主要取自业绩和盈利预测的变化。",
    "us": "已发表研究：质量、动量和分析师预测调整在美国有数十年记录，但研究公开后超额收益平均缩水过半；2018-2026 年的美股大型公司中几乎未产生超额收益。",
    "hk": "已发表研究：港股质量的证据较多，价格动量的证据不一；在包括港股的亚洲 7 个市场中，多数市场的股价与分析师预测调整同向变动。",
}
HELD = {  # what each market's history holds (backtest/dead.py)
    "cn": "历史样本包括 2019 年以来退市的 A 股",
    "hk": "历史样本包括目前仍上市及 2023 年以后退市的港股，不含更早退市的公司",
    "us": "历史样本仅含目前仍上市的美股，不含此后破产或退市的公司，因此三类名单的历史回报均被高估，卖出名单尤其明显",
}
HOW = ("测算方法：每个月末按当时可得的数据、以同一规则评级和选股，各持有一年，含股息，未扣除交易成本。历史分析师预测没有免费数据，因此以当时过去一年的营收和利润代替，"
       "次年增长按过去一年营收增速的一部分推算，再按同一规则计入一半并扣减高增长之后的回落。相邻时段大部分重叠，95% 区间以整段重抽样计算；区间包含 0 时标为「未验证」。"
       "上市不足一年的公司目前参与评级，但不在历史样本中。历史表现不代表未来。")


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
    return (f"单只股票的评级失误并不罕见。历史上，一年后股价与目标价的偏差中位数，置信度高的公司为 {span('高')}，置信度低的为 {span('低')}。"
            f"买入名单历史上的潜在回报与实际年均回报：{came}。与同市场平均的比较，见各市场「历史」一行和附录。",
            "历史上一年后股价与目标价的偏差中位数（置信度高、中、低）：" + "；".join(
                f"{name} " + "、".join(f"{e[m]['miss'][k]:.0%}" for k in "高中低") for m, name in markets.items()) + "。")


def expect(market: str, fund: str) -> dict:
    """The market's line on page 1 and in the message (`short`), and the back page's table and note."""
    e = _measured()[market]
    said = {k: SAID[verdict(e[k])] for k in NAMES}
    end = str(pd.Period(e["last"], "M") + 12)
    row = lambda fn: [fn(e[k]) for k in NAMES]
    table = [("结论（与同市场平均相比）", list(said.values())), ("当时显示的潜在回报", row(lambda x: f"{x['shown']:+.1%}")), ("实际平均每年", row(lambda x: f"{x['mean']:+.1%}")),
             (f"十只的中位数（同市场 {e['typical']:+.1%}）", row(lambda x: f"{x['typical']:+.1%}")),
             (f"比同市场平均（{e['all']:+.1%}）", row(lambda x: f"{x['mean'] - e['all']:+.1%}")),
             ("　95% 区间", row(lambda x: f"{x['lo']:+.1%} ~ {x['hi']:+.1%}")),
             ("　领先的时段", row(lambda x: f"{x['ahead']:.0%}")),
             (f"比{fund}（{e['fund']:+.1%}）", row(lambda x: f"{x['mean'] - e['fund']:+.1%}")),
             (f"最差的一年（{fund} {e['fund_worst']:+.0%}）", row(lambda x: f"{x['worst']:+.0%}"))]
    less, more = e["buy"]["mean"] < e["all"], e["sell"]["mean"] > e["all"]  # the ratings the market went against
    against = "，".join(["买入名单的回报低于市场平均"] * less + ["卖出名单的回报高于市场平均"] * more)
    unproven = [NAMES[k][:2] for k in NAMES if verdict(e[k]) == "unproven"]
    short = (f"同一规则 {e['first'][:4]}-{end[:4]} 年的年均回报：" + "、".join(f"{NAMES[k][:2]} {e[k]['mean']:+.0%}" for k in NAMES)
             + f"；同市场平均 {e['all']:+.0%}，{fund} {e['fund']:+.0%}。"
             + (f"{against}。" if against else "")
             + ("三类名单与市场平均的差异均未得到验证。" if len(unproven) == 3 else f"{'、'.join(unproven)}名单与市场平均的差异未得到验证。" if unproven else ""))
    return {"short": short, "table": table, "note": f"{e['first']} 至 {e['last']} 共 {e['months']} 个月末。{HELD[market]}。{EVIDENCE[market]}"}
