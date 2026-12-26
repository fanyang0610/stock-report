"""The sentences code writes in the report, each with its computed figures (rating.py's valuation.json): why the rating,
how the value and the target arise, how it could be higher or lower and how sure it is, what today's price assumes, and why our target
differs from the brokers' average."""

import math
from datetime import date, timedelta

from stockreport.research import money, names, pct, price, times
from stockreport.valuation import BUY, SELL

SIDE = {"multiple": "平时的倍数", "cash": "现金流", "today": "今天的股价"}
MARKET = {"cn": "A 股", "hk": "港股", "us": "美股"}
HELD = ("内在价值照常按公司披露的账目和分析师预测算出，不含这件事的结果：罚款、经营限制或账目更正都可能让它变低；"
        "结果出来之前不给评级和 12 个月目标价")
FAR = 0.40  # the cash-flow estimate's own typical miss: a gap beyond it says something


def gap(x: float) -> str:
    return "和现价差不多" if abs(x) < 0.02 else f"比现价{'高' if x > 0 else '低'} {pct(abs(x), digits=0)}"


def rating_why(v: dict) -> str | None:
    """Page 1: why the rating is what it is."""
    if v.get("held"):
        return f"{v['reason'].split(': ')[0]}。{HELD}"
    if v.get("target") is None:
        return v.get("reason")
    buy, sell = v["buy_at"], v["sell_at"]
    line = lambda x: pct(x, digits=1)
    moved = [x for x in (f"今天这个市场达到 {line(BUY)} 的公司太少，买入线按名单需要的家数放低" if buy < BUY else None,
                         f"今天这个市场低于 {line(SELL)} 的公司太少，卖出线按名单需要的家数提高" if sell > SELL else None) if x]
    return (f"12 个月目标价加上股息，潜在回报 {pct(v['expected_return'], True)}；正常年份约 {line(v['normal'])}，{line(buy)} 及以上是买入，{line(sell)} 及以下而且目标价不高于现价是卖出，"
            f"其余是持有" + (f"（{'；'.join(moved)}）" if moved else ""))


def business(v: dict) -> str:
    """How the strength of the business moves the first two estimates (valuation.strength)."""
    place = v["strong"]
    return (f"它的质量和动量合计排全市场{'前' if place >= 0.5 else '后'} {max(math.ceil(min(place, 1 - place) * 100), 1)}%，所以前面的估计（股价除外）"
            + (f"调{'高' if v['tilt'] > 0 else '低'}了 {pct(abs(v['tilt']), digits=0)}" if abs(v["tilt"]) >= 0.005 else "不作调整"))


def basis(v: dict) -> list[tuple[str, str]]:
    """Page 1: how the value, the target and the rating arise, one step each, and what to know of them."""
    if v.get("fair_value") is None:
        return []
    e, q, over = v["estimates"], v["currency"], v["fair_value"] / v["price"] - 1
    got = [f"{'' if k == 'today' else '按'}{SIDE[k]} {price(e[k]['value'], q)}（占 {pct(e[k]['share'], digits=0)}）" for k in SIDE if e[k]["value"] is not None]
    out = [("今天值多少", f"{price(v['fair_value'], q)}，{gap(over)}。它是 {len(got)} 种估计的加权平均：{'，'.join(got)}；{business(v)}")]
    if v.get("target") is not None:
        out.append(("目标价", f"{price(v['target'], q)}，是 12 个月后股价该到的地方：现价 {price(v['price'], q)}，加上正常年份的回报 {pct(v['normal'], digits=1)}，"
                    f"再加上价值和现价差距的三分之一（{pct(over / 3, True)}，差距通常要约三年才走完）" + (f"，减去预计派出的股息 {price(v['dividend'], q)}" if v["dividend"] else "")))
        out.append((f"所以是{v['rating']}", rating_why(v)))
    out.append(("和现金流对照", cash_check(v)))
    n = v.get("analysts")
    if not v["forecast"]:
        out.append(("把握较小", "没有分析师预测它的盈利：价值按过去的业绩算，也不进每日名单"))
    elif n is not None and n < 3:
        out.append(("把握较小", f"只有 {n:.0f} 位分析师的预测"))
    return out + ([("暂定", provisional(v["provisional"], bool(v.get("released"))))] if v.get("provisional") else [])


def around(v: dict) -> str | None:
    """Page 1 and the text message: the bear and the bull value and the confidence in one line."""
    if v.get("fair_value") is None:
        return None
    a, q = v["around"], v["currency"]
    return (f"看差的情形值 {price(a['bear'], q)}，看好的情形值 {price(a['bull'], q)}；置信度{a['confidence']['level']}"
            f"（历史上这样的公司，一年后的股价离我们估的目标价通常差 {pct(a['confidence']['miss'], digits=0)}）")


def scenarios(v: dict) -> str:
    """The bull and the bear value, and what each stands on."""
    a, q, used = v["around"], v["currency"], {k for k, e in v["estimates"].items() if e["value"] is not None and (e["share"] or 0) > 0}
    profits = "cash" in used or v["multiples"]["profit"]["now"] is not None
    def case(side: str, who: str, way: str, move: float) -> str:  # only what the company's own estimates rest on
        told = a["spread"][side] - 1
        return "，".join([f"利润按{who}的分析师预测（{pct(told, True, 0)}）"] * (abs(told) >= 0.005 and profits)
                        + [f"市场按过去半年里（含今天）{who}的倍数出价"] * ("multiple" in used)
                        + [f"股价比今天{way} {pct(move, digits=0)}"] + [f"现金流的折现率{'高' if side == 'bear' else '低'} 1 个百分点"] * ("cash" in used))
    low, high = (a["ranges"]["today"][i] / v["price"] - 1 for i in (0, 1))
    return (f"看差的情形值 {price(a['bear'], q)}：{case('bear', '最低', '低', -low)}；看好的情形值 {price(a['bull'], q)}：{case('bull', '最高', '高', high)}。"
            "这是情形，不是预测：历史上一年后的股价大约三分之一落在这样的范围里")


def confidence(v: dict) -> str:
    """How sure the value is, by the two signs that foretold the miss in the past (valuation/around.py)."""
    c = v["around"]["confidence"]
    met = lambda k: "达标" if c["signs"][k] else "未达标"
    vol = "没有数据" if c["volatility"] is None else pct(c["volatility"], digits=0)
    out = (f"置信度{c['level']}：股价一年的波动 {vol}（35% 以内，{met('calm')}），市场给它的倍数半年里变动 {pct(c['moved'], digits=0)}（市销率、市净率、市盈率的平均，10% 以内，{met('steady')}）；"
           f"两项都达标为高，一项为中。历史上（{MARKET[v['market']]}，{c['from']}-{c['to']} 年）"
           f"置信度{c['level']}的公司，一年后的股价离按这个方法估的目标价通常差 {pct(c['miss'], digits=0)}")
    if lag := v["around"].get("lag"):
        out += (f"。近三个月股价 {pct(lag['price'], True, 0)}，分析师对 {lag['year']} 年利润的预测同期 {pct(lag['forecast'], True, 0)}："
                f"变的主要是市场愿意付的倍数（{'降' if lag['price'] < lag['forecast'] else '升'}了），不是盈利预测")
    return out


def cash_check(v: dict) -> str:
    """The cash-flow value by itself beside today's price: a check, with a warning where they are far apart."""
    x = v["estimates"]["cash"]["value"]
    if x is None:
        return "没有盈利预测或预计亏损，算不出现金流的价值"
    over = x / v["price"] - 1
    said = f"单看今后能分给股东的现金，每股值 {price(x, v['currency'])}，{gap(over)}"
    if abs(over) <= FAR:
        return f"{said}，在这种算法平时的误差以内"
    return said + ("。注意：现价要站得住，增长得比预测更快、更久，或者市场一直愿意付这么高的价" if over < 0 else
                   "。注意：现价显得很便宜，可能是市场不相信这些利润能兑现或持续，先看清楚原因")


def assumes(v: dict, currency: str) -> dict | None:
    """What today's price takes for granted: rows of (what, at today's price, beside), and what they come to.
    `currency`: the accounts'."""
    if v.get("fair_value") is None:
        return None
    m, a, rows, out = v["multiples"], v["around"], [], []
    c, need = v["estimates"]["cash"], a["needed"]
    if c["now"] is not None and c["usual"] is not None:
        rows.append(("买入的人每年能赚多少（按预测利润和之后放慢的增长）", pct(c["now"]), f"相近的公司 {pct(c['usual'])}"))
    for k, what in (("profit", "市盈率（未来 12 个月预测利润）"), ("sales", "市销率（未来 12 个月预测营收）"), ("book", "市净率")):
        if m[k]["now"] is not None and m[k]["usual"] is not None:
            rows.append((what, times(m[k]["now"]), f"{'过去半年平均' if m[k]['own'] else '同行业一般'} {times(m[k]['usual'])}"))
    if a.get("profit_needed"):
        ratio = a["profit_needed"] / a["profit_ahead"]
        rows.append(("按平时的市盈率，撑住现价要多少利润（未来 12 个月）", money(a["profit_needed"], currency), f"分析师预测 {money(a['profit_ahead'], currency)}"))
        out.append(f"利润只要有预测的 {pct(ratio, digits=0)} 就撑得住现价" if ratio < 0.98 else f"利润要比预测高 {pct(ratio - 1, digits=0)} 才撑得住现价" if ratio > 1.02
                   else "利润达到预测就撑得住现价")
    if need:
        edge = {"most": "超过 ", "least": "低于 "}.get(need["edge"], "")
        rows.append(("按现金流，撑住现价要利润第 3 到 10 年每年增长多少", edge + pct(need["growth"], True), f"我们用 {pct(need['ours'], True)}"))
        some = f"{MARKET[v['market']]}里规模相近的 {need['of']} 家公司，过去五年营收增长达到这个速度的占 {pct(need['reached'], digits=0)}"
        out.append(("按现金流，现价要求的增长比我们用的更快" if need["growth"] > need["ours"] + 0.005 else "按现金流，现价要求的增长比我们用的更慢"
                    if need["growth"] < need["ours"] - 0.005 else "按现金流，现价要求的增长和我们用的差不多") + f"；{some}")
    return {"rows": rows, "said": "。".join(out)}


CLOSE = 0.05  # a gap from the brokers' average this small needs no explanation
STEPS = {"multiple": "倍数", "value": "今天值多少", "pace": "一年走多远"}


def street(v: dict) -> dict | None:
    """Our target beside the brokers' average: {line: page 1 and the text, rows: [(step, what it is, its amount)], main: the
    step that explains most} (rating.bridge). None without either target."""
    st, q = v.get("street") or {}, v["currency"]
    if not st.get("target") or v.get("target") is None:
        return None
    far, b = st["ours_vs_street"], st.get("bridge")
    line = f"券商平均目标价 {price(st['target'], q)}（比现价{'高' if st['upside'] >= 0 else '低'} {pct(abs(st['upside']), digits=0)}）"
    if abs(far) < CLOSE:
        return {"line": f"{line}，和我们的 {price(v['target'], q)} 相差不到 5%，看法接近", "rows": [], "main": None}
    line += f"，我们的 {price(v['target'], q)} 比它{'高' if far > 0 else '低'} {pct(abs(far), digits=0)}"
    if not b:
        return {"line": line, "rows": [], "main": None}
    profit, e, steps = b["on"] == "profit", v["estimates"], b["steps"]
    unit, what = ("市盈率", "利润") if profit else ("市销率", "营收")
    theirs, usual, grown = times(b["theirs"]), times(b["usual"]), b["ahead"] / b["coming"] - 1
    much = f"比未来 12 个月{'高' if grown > 0 else '低'} {pct(abs(grown), digits=0)}" if abs(grown) >= 0.005 else "和未来 12 个月差不多"
    paid = f"市场过去半年平均付 {usual}" if v["multiples"][b["on"]]["own"] else f"它上市不久，按同行业一般的 {usual}"
    others = "、".join(f"{SIDE[k]}（占 {pct(e[k]['share'], digits=0)}）" for k in ("cash", "today") if e[k]["value"] is not None)
    over = v["fair_value"] / v["price"] - 1
    rows = [("multiple", f"券商的目标价相当于一年后预测{unit} {theirs}；{paid}"),
            ("value", f"券商看的是一年以后的 12 个月，那时的预测{what}{much}；我们估的是今天值多少，除了平时的倍数，还计入{others}"),
            ("pace", f"我们的目标价从现价出发：加上正常年份的回报 {pct(v['normal'], digits=1)} 和价值与现价差距（{pct(over, True, 0)}）的三分之一，减去股息")]
    main = max(steps, key=lambda k: steps[k] * (1 if far > 0 else -1))
    short = {"multiple": f"券商的目标价相当于一年后预测{what}的 {theirs}，{paid}",
             "value": f"他们看的是再往后一年的{what}（{much}），我们估的是今天值多少，还计入{others}",
             "pace": "我们只算一年里大约能走完的三分之一差距，没有假设股价一年就到价值"}[main]
    return {"line": f"{line}，主要因为{short}", "rows": [(STEPS[k], said, steps[k]) for k, said in rows], "main": STEPS[main]}


def forecast(f: dict, v: dict) -> dict:
    """The three fiscal years the value reads, with their growth, and what the forecasts rest on."""
    years, c = v.get("forecast") or [], f["consensus"]
    grown = lambda k, i: years[i][k] / years[i - 1][k] - 1 if i and min(years[i][k] or 0, years[i - 1][k] or 0) > 0 else None
    rows = [y | {"sales_growth": grown("sales", i), "profit_growth": grown("profit", i)} for i, y in enumerate(years)]
    fr, notes = c.get("freshness") or {}, []
    if fr.get("status") == "old":
        notes.append(f"预测偏旧：最近一次业绩（{fr['since']}）后没有券商更新预测（有日期的共 {fr['brokers']} 家）。")
    elif fr.get("status") in ("fresh", "few"):
        notes.append(f"最近一次业绩（{fr['since']}）后更新过预测的券商有 {fr['fresh']} 家（有日期的共 {fr['brokers']} 家）。")
    elif rows:
        notes.append("预测来源只给平均值，没有各家券商的日期，看不出有多少是最近一次业绩后更新的。")
    if rows:
        notes.append(f"第三年的{'营收和利润' if rows[2]['own'] else '营收'}没有分析师预测，按前一年增速的八成推算（在 -8% 和 +48% 之间）"
                     f"{'；前一年预计亏损，亏损按不变算' if rows[2]['own'] and rows[1]['profit'] <= 0 else ''}。")
    if d := v.get("deal"):
        more = d["told"] > d["own"]
        did = "收购" if more else "出售"
        notes.append(f"{rows[0]['year']} 年的数字已折算成 {d['date']} 完成{did}后的公司。分析师对这一年营收的原始预测是 {money(d['first'], f['valuation']['report_currency'])}，下一年{'增长' if d['told'] >= 0 else '下降'} {pct(abs(d['told']), digits=0)}，"
                     f"大部分是{did}带来的，不是公司自己的{'增长' if more else '萎缩'}；估值只按每股利润的变化计入 {pct(d['own'], True, 0)}。")
    return {"rows": rows, "analysts": v.get("analysts"), "notes": notes}


def lead(v: dict) -> list[str]:
    """Page 1's first lines: the red flags beside a rating, a late filing, the latest results, and 暂定 without a value
    (with one: basis)."""
    prov = provisional(v["provisional"], bool(v.get("released"))) if v.get("provisional") and v.get("fair_value") is None else None
    return [x for x in (risk_line(v), late_line(v), released_line(v), prov) if x]


def risk_line(v: dict) -> str | None:
    """An investigation, a sanction or weak controls the company's own reports tell of, and that no figure here counts it. The words
    of the report itself stand on the risk page."""
    if not v.get("risks") or v.get("fair_value") is None:
        return None
    said = "；".join(f"{x['words']}（{x['doc']}{'' if x['date'] in x['doc'] else '，' + x['date']}）" for x in v["risks"])
    return f"重大风险：{said}。本报告的数字没有算进它的结果：罚款、经营限制或账目更正都可能让价值变低。原文见后面的“风险”"


def released_line(v: dict) -> str | None:
    """Page 1's latest-results line (gather.latest_results): which figures come from a release and which wait for the report."""
    x = v.get("released")
    if not x:
        return None
    return (f"最新业绩：{x['date']} 发布了截至 {x['period']} 的季度业绩，营收和利润已按它计算（{x['source']} 的滚动 12 个月数据）；"
            f"资产负债表和现金流仍是截至 {x['filed']} 的，正式报告提交前评级暂定")


def late_line(v: dict) -> str | None:
    """Page 1's late-filing line (timing.late): the periodic report is announced late and not filed yet."""
    x = v.get("late")
    if not x:
        return None
    return (f"定期报告未按期披露：{x['date']} 公告“{names.filing(x['title'])}”，报告至今未提交，本报告用的是上一期的数字。迟交的公司业绩通常更差，公告后股价还会继续走弱，"
            "但多数公司会在宽限期内补交（研究样本里 86% 的公告这样说），所以评级不变")


def dividend(f: dict) -> str | None:
    """What of the last twelve months' dividends the value counts on, where that is less (company.lasting)."""
    x = f["valuation"]
    paid, counted, p, q = x.get("dps_12m") or 0, x.get("dps_next"), x["price"], x["quote_currency"]
    if not paid and f["checks"].get("income", {}).get("dps") and str(f.get("listed") or "") > str(date.fromisoformat(f["built"][:10]) - timedelta(365)):
        return "上市不到一年，还没有除过息；公司往年派息，潜在回报没有计入今后的股息"
    if not paid or counted is None or counted > 0.98 * paid:
        return None
    return (f"过去 12 个月派息 {price(paid, q)}（股息率 {pct(paid / p)}），能指望再派的只算 {price(counted, q)}（{pct(counted / p)}）：一次性派息不算；"
            f"高于未来利润{'' if f['market'] == 'cn' else '和前一年股息'}的部分不算；股息率超过 9% 的部分只算三分之一，过去这么高的股息大多没有再派满")


def price_date(f: dict) -> str:
    """The price's date as page 1 and the text show it: its own trading date , or 停牌 and the last trading date."""
    q = f.get("quote") or {}
    if not q:
        return f["price"]["date"]  # a fact sheet without a price check: the bars' date
    return f"停牌，最后交易日 {q['date']}" if q.get("suspended") else q["date"]


def bars_note(f: dict) -> str:
    """The daily bars' date where it is older than the price's: their returns, 52-week range and moves end there."""
    q, day = f.get("quote") or {}, f["price"]["date"]
    return f"截至 {day}" if q and day < q["date"] else ""


def provisional(p: dict, read: bool = True) -> str:
    """Results released after the fact sheet's figures (timing.release): the rating is provisional (暂定)."""
    what = f"{p['date']} 发布了新的业绩（{names.filing(p['title'])}）" if p.get("title") else f"下次财报日 {p['date']} 已过"
    return (f"评级暂定：{what}，本报告的财务数据截至 {p['period']}，早于这次发布；新的定期报告读入后评级会更新"
            + ("" if read else "；这一季的数字没有读入（构建用到的数据源里没有），估值仍用已提交报告的数字"))
