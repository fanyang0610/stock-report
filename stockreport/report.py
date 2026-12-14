"""The report (PLAN.md, "Goal", "Cards" and "Report"): first each market's three ratings by name and what changed,
then per market (CN → US → HK) the 预期 line, the 20 Buy names (the portfolio), the 10 Hold and the 10 Sell, from each
market's lists CSV (a market without one for the day shows its newest earlier lists, with their date); the method and
the evidence at the back -> reports/<date>/report.pdf and summary.txt; the day's lists go to data/picks.csv.
On request (fresh()) the results review runs first and build() applies it (review.apply)."""

import json
import logging
import re
import time
from collections import Counter
from datetime import date
from pathlib import Path

import pandas as pd

from stockreport import deliver, expectations, lists, review, track, verdicts
from stockreport.cleanup import size_of
from stockreport.config import CONFIG, DATA, REPORTS
from stockreport.fetch import profiles
from stockreport.notes import SHORT, shorten
from stockreport.render import html_to_pdf, render_html, text_summary
from stockreport.research import record
from stockreport.score import NAMES

log = logging.getLogger(__name__)

MARKETS = {"cn": ("A股 CN", "CNY", "元", "沪深300ETF"), "us": ("美股 US", "USD", "美元", "标普500基金"),
           "hk": ("港股 HK", "HKD", "港元", "盈富基金")}
FIELD = {"cn": "A 股市值前 800 只", "us": "美股市值前 800 只", "hk": "流动性达标的港股"}  # the buys' field: the scored market
GUIDE = [  # page 1: how to read it, in five lines
    "<b>三种评级</b>，像券商分析师给股票评级一样只看股票本身，不看任何人的持仓：程序给每个市场的成分股逐只估计未来一年相对大盘的回报，"
    "排出名次（和摩根大通公布的评级分布一样，前 53% 评买入、后 12% 评卖出、中间评持有）；<b>买入</b> = 预计跑赢大盘，<b>持有</b> = 预计和大盘差不多，"
    "<b>卖出</b> = 预计跑输大盘。评级看 12 个月，每月第一份报告重新评级一次："
    "其余日子名单不变，只更新价格，审核发现硬风险的买入和持有由候补替换；重新评级时，已有评级的股票排名小幅下滑也保留。",
    "<b>买入 10 只</b>是排名最靠前、能买、投资逻辑也成立的股票："
    "<b>护城河，价格合理</b>（多年资本回报高于资本成本，现价不高于对照大盘的价值）或<b>低估修复</b>（按多年平均利润便宜、财务稳健、业绩有好转迹象），"
    "按排名先后，持有 12 个月，不分配金额；卡片写出逻辑、持有人能拿到的现金、现价隐含的假设、看错时的损失和什么会改变判断；<b>持有 10 只</b>是大公司里"
    "评为持有、股价和内在价值最接近（对照大盘的价值区间连同现价，跨度最小）的；<b>卖出 10 只</b>是大公司里排名最后的（每个行业最多 2 只），卡片写出原因；跌得多不算卖出理由。",
    "<b>评级 A–E</b>：价值（价格相对当前和多年平均的利润、资产贵不贵）、质量（赚钱能力、利润的现金支撑、多年回报、股价稳不稳、一年里有没有增发股份）、动量（利润和营收同比、"
    "股价和分析师预期在不在变好），都和同行业比：A 是同行最好的五分之一，E 是最差的五分之一。<b>风险</b>是亏损、负债率 70% 以上或半年跌超 30%；没有这些"
    "时写<b>短板</b>，即和同行比最弱的一项。",
    "<b>审核</b>：DeepSeek 读每只股票近期的公告、最新定期报告的相关段落和新闻，引文由程序核对；有硬风险的买入和持有会被换掉，"
    "卖出名单上的只做标注。这是唯一用 AI 的一步，其余全部由程序完成。",
    "<b>不是保证</b>：已发表研究里这类组合长期平均跑赢指数、约 4 成年份跑输；本程序自己的历史模拟里证明到什么程度，见每个市场的预期表"
    "（和同样行业、同样可选股票的对照组合比）；排名里的内在价值要用分析师预测，历史里重建不了，历史模拟只按评分排名，其余只能从第一份名单起实盘跟踪。"
    "历史模拟含 A 股 2019 年以来退市的公司，港股只含部分、美股不含退市公司，结果仍偏乐观。"
    "所有数字来自程序和公开数据，不构成投资建议。",
]
METHOD = [  # the back pages
    ("怎么打分", "每只股票按三类打分，各占三分之一，每项都和同行业比（银行、保险、券商等金融股另算；同行不足 10 只的和全市场比）："
     "价值（市盈率、未来 12 个月预期市盈率、市净率、市销率、EBIT/EV、股息率、按近 5-8 年平均利润算的市盈率，免得利润只高一年就显得便宜）；"
     "质量（盈利能力、利润的现金支撑、8 年平均资产回报率、股价波动、一年里股本的净变化：增发多的差、回购的好）；动量（利润和营收同比；美股、港股："
     "过去 12 个月除最近 1 个月的涨幅；A 股：最新季度扣非利润相对往年同期的意外；三个市场都加上分析师 3 个月内对下一个完整财年盈利预测的"
     "调整）。缺数据的一项按同行的中间算，数据少的股票不会因此更容易排到最前或最后。成分借自 Stockopedia（价值、质量、动量三类）、"
     "Seeking Alpha 量化评级、Alpha Architect 的量化价值（Gray-Carlisle）、Greenblatt 神奇公式、格雷厄姆的平均利润和红利低波指数，"
     "权重相等，不按回测调整。"),
    ("怎么排名", "每个市场的成分股（A 股、美股市值前 800 只，港股流动性达标的股票）各估一个未来一年相对大盘的回报，由两部分相加，"
     "每部分的权重是本程序历史上它一年里实际兑现的幅度（Grinold、Kahn 的做法：预期超额回报 = 预测能力 × 波动 × 信号），不按回测结果调："
     "一是评分在成分股里的位置，A 股每高 10 个百分位一年约多 0.7%，港股约 1.1%，美股约 0.3%（美股历史上没有测出稳定的效果，区间跨过 0）；"
     "二是内在价值和现价的差距在成分股里的位置。内在价值按同一套规则估（现金流折现；银行、保险、券商用超额收益模型；收息股用股息折现），"
     "再对照同类公司整体的估值水平；差距扣除评分已含的部分后，历史上每高 10 个百分位一年只多约 0.2%（过去的现金流折现重建不了，用按净资产回报算的简化估值测的，只有 4-6 个年份，误差很大）。"
     "只按位置计入，差距再大也只算到一端：估值高出现价一倍、两倍，更可能是模型的假设错了，一年里很少兑现（最大的 400 家公司一年内涨一倍"
     "或跌一半的各约 2%-5%）。分析师 12 个月的基准情形和投资逻辑的强弱还没有可检验的历史，不计入排名，只写在卡片和个股报告里；"
     "质量检查、估值区间宽窄、定期报告逾期也只作证据。不在成分股里的公司，评分按中位计，和成分股的名次线比。按估计的回报排名，"
     "前 53% 评买入、后 12% 评卖出、中间评持有：这是摩根大通公布的评级分布（2026 年 10 月，它覆盖的股票里增持 53%、中性 35%、减持 12%），"
     "它的评级也是对照所覆盖股票的平均回报。个股研究报告和名单用同一个函数评级。"),
    ("怎么选", "买入：评为买入的股票里，按排名先后选能买、投资逻辑成立的 10 只。护城河，价格合理：近 8-10 年里多数年份的资本回报（不含收购商誉；"
     "银行、保险、券商看净资产回报）高于资本成本，中位数也高出（晨星宽护城河：超额回报很可能持续 10 年以上；Mauboussin 2016：超额回报的"
     "大小和持续时间），现价不高于对照大盘的价值；不看股价动量，好公司常在股价下跌时变便宜。低估修复：按近 8 年平均利润算比同行一半以上"
     "便宜（不按一年的高点），财务困境概率在非金融股里属较安全的一半，并且有好转迹象（分析师 3 个月内上调预测，或最新财年利润率、营收回升）"
     "（Piotroski 2000：这类信号在大公司里主要用来排除输家）。分析师 3 个月内下调预测的两种都不算，投资逻辑已经动摇。两种都成立时写更强的"
     "一种：各自的指标在候选里排百分位、等权平均，护城河看超额回报的年份和幅度、毛利占总资产（Novy-Marx 2013）、利润率是否守住、营收增长；"
     "低估修复看平均利润的便宜程度、财务稳健和好转迹象。入选前当天重做完整的个股研究，评级和逻辑都一致才入选。只有这几种情况不进名单："
     "数据不全、审核发现硬风险或定期报告逾期未披露、投资逻辑动摇、太小买不了（港股小盘股、美股合伙企业）。美股同一行业最多 2 只，免得"
     "名单押在一个行业上（2022 年以来的历史里，10 只的名单波动比基金高约四分之一，加不加限制都差不多）；A 股、港股不加限制，历史上接近或低于基金的风险。"
     "名单只有 10 只，收益会明显偏离指数，好坏都可能。"),
    ("三种评级", "评级是相对大盘的，和摩根大通等券商的评级一样（跑赢 / 持平 / 跑输所覆盖股票的平均回报），三种名单来自同一个排名。买入 = 上面的 10 只。"
     "持有 = 大公司（A 股、美股市值前 400，港股是占市值 95% 的大中盘股）里评为持有的股票中，股价和价值最接近的 10 只（每个行业最多 2 只，"
     "不含买入和候补）：把对照大盘的价值区间和现价放在一起，跨度最小的在前。预计回报和大盘差不多，价值也支撑现价；区间宽、只是碰巧包住现价的，"
     "或价值远离现价的，都排在后面。卖出 = 同样的大公司里（不含买入和候补）"
     "评为卖出、排名最后的 10 只，每个行业最多 2 只，每只写出原因：排名、内在价值低于现价、分析师下调预测、应计利润高（利润里现金少）、"
     "增发多或财务风险高。跌得多不算卖出理由：股价走势已经算在评分的动量里。"
     "复查日都是评级后 12 个月，即评级的期限。评级每月第一份报告重新评定一次，像 MSCI、中证指数定期调整成分股："
     "两次评级之间名单不变，只更新价格；退市、停牌缺数据或被你否决的买入和持有由评级时排好的候补替换（买入按顺序，持有同行业优先，和中证指数的备选名单"
     "一样），审核剔除的也一样；卖出名单不补。重新评级时已有评级的股票有缓冲：买入排在前 12 名以内、持有和卖出在每个行业"
     "最多 2 只排好后的 12 名以内都保留，和 MSCI、中证指数的 20% 缓冲规则一样。"),
    ("审核（你请求报告时进行，唯一用 AI 的一步）", "DeepSeek 读每只股票近 90 天的非例行公告标题、程序从最新定期报告里截取的相关段落"
     "（审计意见、持续经营、立案调查、公司被收购）和近 30 天的新闻标题，每条结论都引用原文，由程序核对引文确实出自该来源。硬风险（监管"
     "立案调查或欺诈认定、非标审计意见或审计师辞任、持续经营疑虑或债务违约、退市/ST/停牌、已签署尚未完成的被收购或私有化（现金或换股）、"
     "制裁）只认公司自己的公告和定期报告：买入和持有被剔除（买入由候补的下一名替补，持有由同行业的下一名，没有则由下一名，列在「审核剔除」），卖出只标注；软风险"
     "只标注「市场可能在担心」。数据本身由程序和第二个数据源核对，AI 不读也不改任何数字。"),
    ("文字从哪里来", "所有数字都来自程序和公开数据。AI 点评只用文字，不含数字。公司业务：A 股、港股取自东方财富的公司资料（主营业务），"
     "美股取自雅虎财经的公司简介，审核时由 DeepSeek 写成一句中文（不含数字；没有时显示原句）。"),
]
COMMON = ("已发表的因子组合平均每年跑赢指数几个百分点，但约 4 成年份跑输（AAII 实盘组合 55% 的滚动年份跑赢）；"
          "证据针对整个组合，只买其中几只结果更分散。任何名单都不保证收益。")
SUFFIX = re.compile(r"(,?\s+(Inc\.?|Corp\.?|Corporation|Company|Co\.?|Ltd\.?|Limited|plc|PLC|N\.V\.|S\.A\.B\.? de C\.V\.?|"
                    r"S\.A\.?|AG|SE|Holdings?|Group|\(The\)|ADR)|-[A-C])+$")
CJK = re.compile(r"[一-鿿]")


SECTOR_ZH = {"Information Technology": "信息技术", "Consumer Discretionary": "可选消费", "Consumer Staples": "必需消费",
             "Industrials": "工业", "Financials": "金融", "Health Care": "医疗", "Utilities": "公用事业", "Energy": "能源",
             "Materials": "原材料", "Real Estate": "房地产", "Communication Services": "通信服务", "Other": "其他"}  # US: Damodaran's sectors


def cluster(buys: list[dict], market: str) -> str:
    """The shared bets (stage 51 (c); the lists check of 2026-11-15, F8), computed: the sector with the most names, and
    the largest group of one industry when it has 3 or more, which often move together (US industries are named by their
    companies: Nasdaq's English labels)."""
    sectors = Counter(b.get("sector") for b in buys if b.get("sector"))
    if len(buys) < 4 or not sectors:
        return ""
    top, k = sectors.most_common(1)[0]
    text = f"最集中的行业：{SECTOR_ZH.get(top, top)} {k} 只"
    industries = Counter(b.get("industry") for b in buys if b.get("industry"))
    if industries and (group := industries.most_common(1)[0])[1] >= 3:
        names_ = "、".join(b["short"] for b in buys if b.get("industry") == group[0])
        text += f"；同一细分行业 {group[1]} 只（{'' if market == 'us' else group[0] + '：'}{names_}），它们常一起涨跌"
    return text + "。"


def business(market: str, code: str, table: pd.DataFrame) -> str:
    """What the company does, in one line: the review's line (notes.line: a US text, or a long CN/HK one), else the
    source's first sentence (CN/HK as written, cut with … past notes.SHORT; US in English, cut past 150 characters)."""
    if code not in table.index:
        return ""
    line, text = table.at[code, "line"], profiles.first(table.at[code, "source"])
    if isinstance(line, str) and line != "-":
        return line
    if market == "us":
        return text if len(text) <= 150 else text[:text.rfind(", ", 0, 150) if ", " in text[:150] else 150] + "…"
    cut = shorten(text.replace(",", "，"), SHORT)
    return cut if cut == text.replace(",", "，") else cut.rstrip("。") + "…"


def risk(r: dict) -> tuple[str, str, str]:
    """The card's risk line: 风险 for a loss, heavy debt or a big fall (score.card_lines), else 短板, the weakest
    component; and a Sell card's reasons, without a fact the weak line already shows (负债率高（88%） and 负债率 88%)."""
    text, weak = r.get("risk") or "", r.get("weak") or ""
    label, text = ("短板", text.removeprefix("最弱一项：")) if text.startswith("最弱一项：") else ("风险", text)
    figure = lambda x: (m := re.search(r"[\d.]+%", x)) and m.group() in weak and x[:3] in weak
    extra = [x for x in text.split("；") if x and x not in weak and not figure(x)]
    return label, text, "；".join([weak] * bool(weak) + extra)


def names(market: str, code: str, name, table: pd.DataFrame) -> tuple[str, str, str]:
    """The card's name, the English name under a US Chinese one (美光科技 / Micron Technology Inc), and the summary's
    short name (US: the ticker and the Chinese name, else the English one without Inc, Corp...)."""
    name, zh = name if isinstance(name, str) and name else code, table["name_cn"].get(code)
    if market != "us":
        return name, "", name
    if isinstance(zh, str) and CJK.search(zh):
        zh = re.sub(r"\(.*?\)|（.*?）|-[A-Z]$", "", zh).strip()
        return zh, SUFFIX.sub("", name), f"{code} {zh}"
    return name, "", f"{code} {SUFFIX.sub('', name)}"


def card(r: dict, market: str, table: pd.DataFrame) -> dict:
    unit, lot = MARKETS[market][2], r.get("lot")
    lot_text = "一手股数未知" if pd.isna(lot) else (f"1 股约 {r['lot_cost']:,.0f} {unit}" if lot == 1 else
                                                 f"一手 {lot:,.0f} 股约 {r['lot_cost']:,.0f} {unit}")
    fams = {f: r.get(f"f_{f}") for f in NAMES}
    weakest = min((f for f in fams if pd.notna(fams[f])), key=fams.get, default=None)
    ranks = {k: int(r[k]) for k in ("rank", "score_rank") if r.get(k) is not None}  # floats after the CSV
    name, name_en, short = names(market, r["code"], r["name"], table)
    label, risk_text, sell_why = risk(r)
    review_text, reason = r.get("review") or "", r.get("reason") or ""
    dup = reason and (review_text in reason or reason in review_text)  # a removed name's reason is the finding
    return r | ranks | {
        "ticker": r["code"], "name": name, "name_en": name_en, "lot_text": lot_text, "business": business(market, r["code"], table),
        "short": short,
        "grades": {NAMES[f]: r.get(f"g_{f}") for f in NAMES},
        "weakest": f"{NAMES[weakest]} {r[f'g_{weakest}']}" if weakest else "",
        "risk_label": label, "risk_text": risk_text,
        "sell_why": "；".join(x for x in (reason if r.get("list") == "sell" else "", sell_why) if x),  # lists.sells' reason
        "review_kind": ("hard" if review_text.startswith(("审核：", "数据存疑")) else "soft" if review_text.startswith("市场可能在担心")
                        else "ok" if review_text.endswith("未见重大风险") else "wait" if review_text else ""),
        "review_shown": "" if dup else review_text}


def live(market: str) -> str:
    """The live scorecard in one line (track.py), or "" if it fails: it never stops the report."""
    try:
        return live_line(market, track.load_cohorts(), *track.standing(track.load_marks(), market))
    except Exception:
        log.exception("%s scorecard line failed", market.upper())
        return ""


def live_line(market: str, cohorts: pd.DataFrame, t: pd.DataFrame, gone: int, held: dict[str, float] | None = None) -> str:
    """Each cohort's newest month-end mark, as the 预期 table compares them: each rating against its 对照组合 first, then
    against the fund (the average over the cohorts with both figures), and the names without a trade, kept at their last close, with their
    share of each rating (`held`, track.standing; None: marks recorded before stage 28, which left them out); before
    the first mark, when it comes."""
    fund, mine = MARKETS[market][3], cohorts.loc[cohorts["market"] == market, "cohort"]
    if mine.empty:
        return ""
    if t.empty:
        return (f"实盘记录：从 {mine.min()} 起，每月第一份报告的名单各持有 12 个月，按月末收盘价（含股息，未扣交易成本）和对照组合、{fund}比，"
                f"第一个月末之后有数字。")

    def vs(a: str, b: str, name: str, word: str = "领先", note: str = "") -> str:
        d = (t[a] - t[b]).dropna() if {a, b} <= set(t.columns) else pd.Series(dtype=float)
        if d.empty:
            return ""
        count = f"{len(d)} 批中 {int((d < 0 if word == '跑输' else d > 0).sum())} 批{word}" if len(d) > 1 else ""
        why = "；".join(x for x in (count, note) if x)
        return f"{name}{'多' if d.mean() >= 0 else '少'}赚 {abs(d.mean()):.1%}" + (f"（{why}）" if why else "")

    months = f"{t['months'].min():.1f}" + (f"-{t['months'].max():.1f}" if len(t) > 1 else "")
    word = dict(buy="买入", hold="持有", sell="卖出")
    said = lambda base, note: "，".join(p for p in (vs(g, base(g), word[g], *(("跑输", note) if g == "sell" else ()))
                                                    for g in track.RATINGS) if p)
    basket, index = said(track.BASKET.get, "卖出跑输才算判断对"), said(lambda g: "fund", "")
    text = (f"实盘记录（月末收盘价，含股息，未扣交易成本）：{len(t)} 批名单，已持有 {months} 个月"
            + (f"；比对照组合：{basket}" if basket else "") + (f"；比{fund}：{index}" if index else "") + "。")
    shares = "、".join(f"{dict(buy='买入', hold='持有', sell='卖出')[g]} {x:.0%}" for g, x in (held or {}).items())
    kept = f"停牌或退市的 {gone} 只按最后收盘价计" + (f"（占{shares}）" if shares else "") + "。"
    out = "" if not gone else kept if held is not None else f"停牌或退市的 {gone} 只未计入。"  # marks before stage 28
    return (text + out + ("各批平均。" if len(t) > 1 else "")) if basket or index else ""


def save_failed(today: date, market: str, failed: list[str], backups: list[str] | None = None) -> None:
    """Remember a market's failed fetch steps and what its backups gave for the day's report (empty lists clear them)."""
    path = REPORTS / today.isoformat() / "fetch_failed.json"
    state = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state | {market: failed, f"{market}_backup": backups or []}, ensure_ascii=False),
                    encoding="utf-8")


def stale_line(day: str, today: date, failed: list[str], backups: list[str]) -> str:
    """The market's data note: old lists, the backups used (Yahoo blocked), the steps whose cache was used."""
    if day != today.isoformat():
        return f"今日未能更新，沿用 {day} 的名单"
    parts = ([f"Yahoo 受阻，{'；'.join(backups)}"] if backups else []) + \
        ([f"部分数据获取失败（{'、'.join(failed)}），沿用上次的缓存数据"] if failed else [])
    text = "；".join(parts)
    return f"今日{' ' if text[:1].isascii() else ''}{text}" if text else ""


def latest_lists(market: str, today: date) -> Path | None:
    """Today's lists CSV for the market, else the newest earlier one."""
    found = [p for p in sorted(REPORTS.glob(f"????-??-??/{market}_lists.csv")) if p.parent.name <= today.isoformat()]
    return found[-1] if found else None


def changes(market: str, day: str, buys: list[dict], log: pd.DataFrame, table: pd.DataFrame) -> dict:
    """The buys new since the last report sent to you before `day` (data/sent.csv), and the names gone from it."""
    past = log[(log["market"] == market) & (log["date"] < day)]
    if past.empty:
        return {}
    last = past[past["date"] == past["date"].max()]
    now = {b["ticker"] for b in buys}
    return {"since": last["date"].iloc[0], "new": [b for b in buys if b["ticker"] not in set(last["ticker"])],
            "gone": [names(market, t, n, table)[2] for t, n in zip(last["ticker"], last["name"]) if t not in now]}


def section(market: str, rows: pd.DataFrame, day: str, today: date, failed: list[str], log: pd.DataFrame,
            backups: list[str] | None = None) -> dict:
    name, currency, unit, _ = MARKETS[market]
    rows, table = rows.astype(object).where(rows.notna(), None), profiles.load(market)
    cards = {k: [card(r, market, table) for r in rows[rows["list"] == k].to_dict("records")]
             for k in ("buy", "hold", "sell", "veto", "removed")}
    for p in cards["removed"]:  # the name that took its place, as the cards name it
        p["replaced_by"] = next((b["short"] for b in cards[p.get("from") or "buy"] if b.get("replaces") == p["ticker"]), "")
    try:  # a research report of the last 30 days that disagrees: one line on the card (never stops the report)
        recent = record.recent(market, today, CONFIG["router"]["recent_days"])
    except Exception:
        log.exception("%s research log unreadable", market.upper())
        recent = {}
    for kind, word in (("buy", "买入"), ("hold", "持有"), ("sell", "卖出")):
        for p in cards[kind]:
            r = recent.get(p["ticker"])
            if r and r["rating"] in ("买入", "持有", "卖出") and r["rating"] != word:
                p["research"] = f"个股报告（{r['date'][5:]}）：{r['rating']}，与本榜不同，原因见该报告"
    return {"code": market.upper(), "name": name, "short": name.split()[0], "currency": currency, "unit": unit, "day": day,
            "expect": expectations.expect(market, MARKETS[market][3]), "live": live(market), "field": FIELD[market], "big": lists.big_words(market),
            "data_date": max((c["price_date"] for c in cards["buy"] if c["price_date"]), default=day),
            "recheck": cards["buy"][0]["recheck"] if cards["buy"] else "",
            "rated": next((c["rated"] for k in ("buy", "hold", "sell") for c in cards[k] if c.get("rated")), ""),
            "cluster": cluster(cards["buy"], market),
            "stale": stale_line(day, today, failed, backups or []),
            "buys": cards["buy"], "holds": cards["hold"], "sells": cards["sell"],
            "vetoes": cards["veto"],
            "removed": cards["removed"],
            "changes": changes(market, today.isoformat(), cards["buy"], log, table), "review": review_status(cards)}


def review_status(cards: dict) -> str:
    """The section's line on the review when not every name was reviewed (empty when all were, or no review ran)."""
    lines = [c["review"] for k in ("buy", "hold", "sell") for c in cards[k] if c.get("review")]
    counts = {s: sum(x.startswith(s) for x in lines) for s in ("审核进行中", "审核暂不可用")}
    return "；".join(f"{s} {n} 只" for s, n in counts.items() if n) + ("（完成后下次请求即可看到）" if counts["审核进行中"] else "")


def read_lists(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype={"code": str, "price_date": str, "recheck": str, "period": str})


def fresh(today: date, budget: float | None) -> tuple[Path, str, pd.DataFrame]:
    """The report on request: each market's newest lists reviewed (within `budget` seconds; None: until done), then
    built with the review applied."""
    started, lists_, sources = time.monotonic(), {}, {}
    for market in MARKETS:
        if path := latest_lists(market, today):
            lists_[market], sources[market] = read_lists(path), review.load_sources(market, path.parent.name)
    out = build(today, review.run(lists_, sources, today, budget))
    log.info("reviewed report built in %.1fs", time.monotonic() - started)
    return out


def build(today: date, states: dict | None = None) -> tuple[Path, str, pd.DataFrame]:
    """Write report.html/.pdf and summary.txt for the day, with the results review applied when given (states: market
    -> code -> review state); returns the PDF path, the summary and the buys it names (market, ticker, name, listed:
    the lists' date), which the sender logs once the text has gone out (track.log_sent)."""
    out = REPORTS / today.isoformat()
    status = out / "fetch_failed.json"
    failed = json.loads(status.read_text(encoding="utf-8")) if status.exists() else {}
    markets, logged, sent = [], {}, track.load_sent()
    for market in MARKETS:
        path = latest_lists(market, today)
        if not path:
            continue
        rows = read_lists(path)
        period = rows.drop_duplicates("code").set_index("code")["period"] if "period" in rows else pd.Series(dtype=str)
        confirmed = {c: v for c, v in verdicts.active(market, today, period).items() if v["verdict"] == "confirm"}
        rows = review.apply(rows, market, None if states is None else states.get(market, {}), confirmed)
        if path.parent.name == today.isoformat():  # the scoreboard follows removed names against their replacements
            replacing = rows[rows["list"].isin(["buy", "hold"]) & rows["replaces"].notna()].assign(list="replacement")
            logged[market] = pd.concat([rows[rows["list"].isin(["buy", "hold", "sell", "removed"])], replacing]).rename(
                columns={"list": "bucket"})
        markets.append(section(market, rows, path.parent.name, today, failed.get(market, []), sent,
                               failed.get(f"{market}_backup", [])))
    if not markets:
        raise SystemExit(f"no lists CSV in {REPORTS}; run `run` first")
    if logged and today == date.today():  # a past day's record isn't rewritten by re-rendering its report
        track.log_picks(today, logged)
    size_gb = (size_of(DATA) + size_of(REPORTS)) / 1e9
    report = {"title": "股票报告", "date": today.isoformat(), "markets": markets, "guide": GUIDE, "method": METHOD,
              "common": COMMON,
              "storage_warning": (f"注意：data/ + reports/ 已占用 {size_gb:.1f} GB，超过 {CONFIG['storage']['warn_gb']} GB 上限。"
                                  if size_gb > CONFIG["storage"]["warn_gb"] else "")}
    out.mkdir(parents=True, exist_ok=True)
    pdf = html_to_pdf(render_html(report, out / "report.html"), out / "report.tmp.pdf").replace(out / "report.pdf")
    buys = pd.DataFrame([{"market": m["code"].lower(), "ticker": b["ticker"], "name": b["name"], "listed": m["day"]}
                         for m in markets for b in m["buys"]], columns=["market", "ticker", "name", "listed"])
    summary = text_summary(report, deliver.MAX_TEXT_BYTES)
    (out / "summary.tmp").write_text(summary, encoding="utf-8")
    (out / "summary.tmp").replace(out / "summary.txt")  # the listener may send the report at any moment
    return pdf, summary, buys


def newest() -> tuple[str, Path, str] | None:
    """(date, PDF, summary) of the newest complete report, or None."""
    for folder in sorted(REPORTS.glob("????-??-??"), reverse=True):
        pdf, summary = folder / "report.pdf", folder / "summary.txt"
        if pdf.exists() and summary.exists():
            return folder.name, pdf, summary.read_text(encoding="utf-8")
    return None
