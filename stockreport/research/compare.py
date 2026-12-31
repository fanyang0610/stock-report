"""The sentences code writes in the report, each with its computed figures (rating.py's valuation.json), in the written Chinese of
a broker's report: why the rating, how the price leads to the value and the value to the target, how both could be higher or
lower and how sure they are, what today's price assumes, and how our target stands to the brokers' average."""

from datetime import date, timedelta

from stockreport import reasons
from stockreport.research import money, names, pct, price, times
from stockreport.valuation import BUY, SELL

SIDE = {"multiple": "历史倍数法", "cash": "现金流折现法", "today": "当前股价"}
MARKET = {"cn": "A 股", "hk": "港股", "us": "美股"}
HELD = ("内在价值仍按公司披露的财务数据和分析师预测计算，未计入该事项的结果；罚款、经营限制或报表更正均可能使其下调。"
        "事项明朗之前，不给出评级和 12 个月目标价")
FAR = 0.40  # the cash-flow estimate's own typical miss: a gap beyond it says something


def gap(x: float) -> str:
    return "与现价基本持平" if abs(x) < 0.02 else f"较现价{'高' if x > 0 else '低'} {pct(abs(x), digits=0)}"


def cents(total: float, parts: dict) -> dict:
    """The parts as they are shown, adding up to the total as it is shown: what the rounding leaves goes to the largest."""
    out = {k: round(x, 2) for k, x in parts.items()}
    most = max(out, key=lambda k: abs(parts[k]))
    return out | {most: round(out[most] + round(total, 2) - sum(out.values()), 2)}


def steps(v: dict) -> dict:
    """The two walks in cents: from the price to the value, and from the price to the target."""
    walk, p = v["walk"], round(v["price"], 2)
    out = {"value": cents(round(v["fair_value"], 2) - p, walk["value"])}
    return out | ({"target": cents(round(v["target"], 2) - p, walk["target"])} if v.get("target") is not None else {})


def value_rows(v: dict) -> list[dict]:
    """The table from the price to the value: each part with its estimate, weight, what it puts on the price, and its bear and bull."""
    s, e, spans, p = steps(v)["value"], v["estimates"], v["around"]["ranges"], v["price"]
    said = {"multiple": "以市场近六个月付给公司的平均估值倍数计算", "cash": "未来十年及以后可分配给股东的现金，折算为当前价值"}
    rows = [{"name": SIDE["today"], "said": "市场当前定价，作为推导起点", "value": p, "share": e["today"]["share"], "amount": p, "span": spans["today"]}]
    rows += [{"name": SIDE[k], "said": said[k], "value": e[k]["value"], "share": e[k]["share"], "amount": s[k], "span": spans.get(k)} for k in said if e[k]["value"] is not None]
    moved = f"前述估值{'上调' if v['tilt'] > 0 else '下调'} {pct(abs(v['tilt']), digits=0)}" if abs(v["tilt"]) >= 0.005 else "不作调整"
    rows.append({"name": "质量与动量调整", "said": f"{reasons.business(v).removeprefix('质量与动量')}，{moved}", "amount": s["strong"]})
    return [x | dict(zip(("low", "high"), x.get("span") or ())) for x in rows]


def points(v: dict) -> list[tuple[str, str]]:
    """What code itself says for the company, or for a 卖出 against it: its card's words, as on the lists."""
    c = v.get("card") or {}
    return [("相对短板" if c["kind"] == "sell" else "相对优势", c["points"])] if c.get("points") else []


def risks(v: dict) -> list[tuple[str, str]]:
    """The card's risks, one a line; for a 卖出 what would prove it wrong."""
    c = v.get("card") or {}
    said = [x for x in (c.get("risk") or "").split("；" if c.get("kind") == "sell" else "。") if x]
    return [("", x) if "：" not in x or x.startswith(reasons.QUIET) else tuple(x.split("：", 1)) for x in said]


def rating_why(v: dict) -> str | None:
    """Page 1: which line the return meets, and the lines."""
    if v.get("held"):
        return f"{v['reason'].split(': ')[0]}。{HELD}"
    if v.get("target") is None:
        return v.get("reason")
    buy, sell, back = v["buy_at"], v["sell_at"], v["expected_return"]
    line = lambda x: pct(x, digits=1)
    met = (f"达到 {line(buy)} 的买入标准" if v["rating"] == "买入" else f"不高于 {line(sell)}，且目标价不高于现价，符合卖出标准" if v["rating"] == "卖出"
           else f"低于 {line(sell)}，但目标价高于现价，未达到卖出标准" if back <= sell else f"介于卖出线 {line(sell)} 与买入线 {line(buy)} 之间")
    moved = [x for x in (f"当日该市场达到 {line(BUY)} 的公司不足，买入线相应下调" if buy < BUY else None,
                         f"当日该市场低于 {line(SELL)} 的公司不足，卖出线相应上调" if sell > SELL else None) if x]
    return f"含股息的 12 个月潜在回报为 {pct(back, True)}，{met}；市场常态年回报约 {line(v['normal'])}" + (f"（{'；'.join(moved)}）" if moved else "")


def target_said(v: dict) -> str:
    """The walk from the price to the target in one line that adds up."""
    q, s = v["currency"], steps(v)["target"]
    signed = lambda x, what: f" {'+' if x >= 0 else '−'} {what} {price(abs(x))}"
    return (f"{price(v['target'], q)} = 现价 {price(v['price'])}{signed(s['normal'], f'{pct(v["normal"])} 的市场常态年回报')}"
            f"{signed(s['gap'], '内在价值与现价差距的三分之一')}" + (signed(s["dividend"], "预计股息") if v["dividend"] else "")
            + "。股价向内在价值回归通常约需三年，一年仅计入三分之一")


def basis(v: dict) -> list[tuple[str, str]]:
    """Page 1: the rating, the value and the target, a line each with its reason, and what to know of them."""
    if v.get("fair_value") is None:
        return []
    out = [("评级依据", rating_why(v))]
    out.append(("内在价值", f"{price(v['fair_value'], v['currency'])}，{gap(v['fair_value'] / v['price'] - 1)}。{v['card']['why']}"))
    if v.get("target") is not None:
        out.append(("目标价", target_said(v)))
    if v["estimates"]["cash"]["value"] is None or abs(v["estimates"]["cash"]["value"] / v["price"] - 1) > FAR:
        out.append(("现金流折现", cash_check(v)))
    n = v.get("analysts")
    if not v["forecast"]:
        out.append(("预测依据", "近期没有分析师盈利预测，内在价值基于历史业绩推算，公司不纳入每日名单"))
    elif n is not None and n < 3:
        out.append(("预测依据", f"仅有 {n:.0f} 位分析师提供盈利预测，估值的可靠性较低"))
    return out + ([("评级暂定", provisional(v["provisional"], bool(v.get("released"))))] if v.get("provisional") else [])


def around(v: dict) -> str | None:
    """Page 1 and the text message: the bear and the bull value and the confidence in one line."""
    if v.get("fair_value") is None:
        return None
    a, q = v["around"], v["currency"]
    return (f"悲观情景 {price(a['bear'], q)}，乐观情景 {price(a['bull'], q)}；目标价置信度{a['confidence']['level']}"
            f"（历史上同一置信度的公司，一年后股价与目标价的偏差中位数为 {pct(a['confidence']['miss'], digits=0)}）")


def scenarios(v: dict) -> str:
    """The bull and the bear value, and what each stands on."""
    a, q, used = v["around"], v["currency"], {k for k, e in v["estimates"].items() if e["value"] is not None and (e["share"] or 0) > 0}
    profits = "cash" in used or v["multiples"]["profit"]["now"] is not None
    def case(side: str, who: str, way: str, move: float) -> str:  # only what the company's own estimates rest on
        told = a["spread"][side] - 1
        return "，".join([f"利润按分析师{who}预测计入（较本报告预测 {pct(told, True, 0)}）"] * (abs(told) >= 0.005 and profits)
                        + [f"估值倍数取近六个月{who}值"] * ("multiple" in used)
                        + [f"当前股价{way} {pct(move, digits=0)}"] + [f"折现率{'上调' if side == 'bear' else '下调'} 1 个百分点"] * ("cash" in used))
    low, high = (a["ranges"]["today"][i] / v["price"] - 1 for i in (0, 1))
    return (f"悲观情景 {price(a['bear'], q)}：{case('bear', '最低', '下调', -low)}。乐观情景 {price(a['bull'], q)}：{case('bull', '最高', '上调', high)}。"
            "两者为假设同时成立时的测算，并非预测区间：历史上约三分之一的公司一年后股价落在该范围内")


def turns(v: dict) -> str | None:
    """The prices at which the rating changes, all else equal; beyond WIDE a move never comes alone."""
    if v.get("target") is None or v.get("held") or v["rating"] not in ("买入", "持有", "卖出"):
        return None
    over, share = v["fair_value"] / v["price"], v["estimates"]["today"]["share"]
    buys = reasons.turn(over, v["buy_at"], share)
    sells = reasons.turn(over, min(v["sell_at"], (v.get("dividend") or 0) / v["price"]), share)
    at = lambda x: price(v["price"] * (1 + x), v["currency"])
    up = f"升至约 {at(sells)}以上，下调至卖出" if sells <= WIDE else None
    said = {"买入": [f"升至约 {at(buys)}以上，评级下调至持有" if buys <= WIDE else None, up],
            "持有": [f"跌至约 {at(buys)}以下，评级上调至买入" if buys >= -WIDE else None, up],
            "卖出": [f"跌至约 {at(sells)}以下，评级上调至持有" if sells >= -WIDE else None]}[v["rating"]]
    return "其他条件不变时，股价" + ("；".join(x for x in said if x) or f"涨跌 {WIDE:.0%} 以内，评级不变") + "。"


def confidence(v: dict) -> str:
    """How sure the value is, by the two signs that foretold the miss in the past (valuation/around.py)."""
    c = v["around"]["confidence"]
    met = lambda k: "达标" if c["signs"][k] else "未达标"
    vol = "无数据" if c["volatility"] is None else pct(c["volatility"], digits=0)
    out = (f"目标价置信度{c['level']}：年化波动率 {vol}（标准为 35% 以内，{met('calm')}），估值倍数近六个月波动 {pct(c['moved'], digits=0)}（市销率、市净率、市盈率平均，标准为 10% 以内，{met('steady')}）；"
           f"两项均达标为高，一项达标为中，均未达标为低。{MARKET[v['market']]} {c['from']}-{c['to']} 年的历史回溯中，"
           f"置信度{c['level']}的公司一年后股价与本方法目标价的偏差中位数为 {pct(c['miss'], digits=0)}")
    if lag := v["around"].get("lag"):
        out += (f"。近三个月股价变动 {pct(lag['price'], True, 0)}，同期分析师对 {lag['year']} 年利润的预测变动 {pct(lag['forecast'], True, 0)}："
                f"股价变化主要来自估值倍数{'下降' if lag['price'] < lag['forecast'] else '上升'}，而非盈利预测调整")
    return out


def cash_check(v: dict) -> str:
    """The cash-flow value by itself beside today's price: a check, with a warning where they are far apart."""
    x = v["estimates"]["cash"]["value"]
    if x is None:
        return "缺少盈利预测或预计亏损，现金流折现法不适用"
    over = x / v["price"] - 1
    if abs(over) <= FAR:
        return f"单独测算的每股价值为 {price(x, v['currency'])}，{gap(over)}，处于该方法的常见误差范围内"
    c, r = v["estimates"]["cash"], v["around"].get("rates")
    said = f"单独测算的每股价值为 {price(x, v['currency'])}"
    if r and c["now"] is not None:
        said += (f"。以现价买入且盈利符合预测，长期年化回报约 {pct(c['now'])}，{'低' if over < 0 else '高'}于按相近公司推算的折现率 {pct(c['usual'])}"
                 f"（{MARKET[v['market']]}中位数 {pct(r['market'])}）")
    return f"{said}。该结果与现价相差较大，可靠性较低，权重为 {pct(c['share'], digits=0)}"


def rates(v: dict) -> str | None:
    """Where the cash flow's discount rate comes from (valuation.around.rates)."""
    if not (r := v["around"].get("rates")):
        return None
    beside = [x for x in (f"同行业中位数 {pct(r['industry'])}（{r['of']} 家）" if r["industry"] is not None else None, f"{MARKET[v['market']]}全市场中位数 {pct(r['market'])}",
                          f"本公司现价对应 {pct(r['own'])}（不参与计算）" if r["own"] is not None else None) if x]
    return (f"折现率 {pct(r['used'])}：以市场上其他公司现价所隐含的年回报率为依据，按规模、负债、增长、盈利能力、波动和行业的相近程度推算。对照：{'，'.join(beside)}")


def assumes(v: dict, currency: str) -> dict | None:
    """What today's price takes for granted: rows of (what, at today's price, beside), and what they come to.
    `currency`: the accounts'."""
    if v.get("fair_value") is None:
        return None
    m, a, rows, out = v["multiples"], v["around"], [], []
    c, need = v["estimates"]["cash"], a["needed"]
    if c["now"] is not None and c["usual"] is not None:
        rows.append(("长期持有的年化回报（以现价买入，盈利符合预测）", pct(c["now"]), f"估值采用的折现率 {pct(c['usual'])}"))
    for k, what in (("profit", "市盈率（未来 12 个月预测利润）"), ("sales", "市销率（未来 12 个月预测营收）"), ("book", "市净率")):
        if m[k]["now"] is not None and m[k]["usual"] is not None:
            rows.append((what, times(m[k]["now"]), f"{'近六个月均值' if m[k]['own'] else '行业水平'} {times(m[k]['usual'])}"))
    if a.get("profit_needed"):
        ratio = a["profit_needed"] / a["profit_ahead"]
        rows.append((f"以{'历史' if m['profit']['own'] else '行业'}市盈率支撑现价所需的利润（未来 12 个月）", money(a["profit_needed"], currency), f"本报告预测 {money(a['profit_ahead'], currency)}"))
        out.append(f"按市盈率衡量，利润达到本报告预测的 {pct(ratio, digits=0)} 即可支撑现价" if ratio < 0.98 else f"按市盈率衡量，利润须较本报告预测高 {pct(ratio - 1, digits=0)} 才能支撑现价" if ratio > 1.02
                   else "按市盈率衡量，利润符合本报告预测即可支撑现价")
    if need:
        edge = {"most": "高于 ", "least": "低于 "}.get(need["edge"], "")
        rows.append(("以现金流折现支撑现价所需的利润增速（第 3 至 10 年年均）", edge + pct(need["growth"], True), f"本报告假设 {pct(need['ours'], True)}"))
        if need["growth"] < 0:
            out.append(f"按现金流折现衡量，即使第 3 至 10 年利润年均下降 {pct(-need['growth'])}{'以上' if need['edge'] == 'least' else ''}，仍可支撑现价")
            return {"rows": rows, "said": "。".join(out)}
        some = f"{MARKET[v['market']]}规模相近的 {need['of']} 家公司中，过去五年营收增速达到该水平的占 {pct(need['reached'], digits=0)}"
        out.append(f"按现金流折现衡量，现价隐含的增速{'高于' if need['growth'] > need['ours'] + 0.005 else '低于' if need['growth'] < need['ours'] - 0.005 else '接近'}本报告假设；{some}")
    return {"rows": rows, "said": "。".join(out)}


APART = 0.20  # how far the brokers' view is from ours, both beside their usual height, before it is a disagreement: about twice the
# middle company's (8% in the US, 14% in China and Hong Kong on 2026-12-26), one company in four
WIDE = 0.3  # the largest move of the price alone the report reckons with
STEPS = {"forecast": "业绩预测", "multiple": "估值倍数", "value": "估值口径", "pace": "回归速度"}


def street(v: dict) -> dict | None:
    """Our target beside the brokers' average: {line: page 1 and the text, rows: [(step, what it is, its amount)], main: the
    step that explains most, only where the two really disagree} (rating.bridge). None without either target. Brokers' targets run
    high for nearly every company, so a disagreement is what is left beyond that (valuation.around.brokers)."""
    st, q = v.get("street") or {}, v["currency"]
    if not st.get("target") or v.get("target") is None:
        return None
    usual, far, b = st.get("usual"), st.get("beyond"), st.get("bridge")
    line = (f"券商平均目标价 {price(st['target'], q)}，{gap(st['upside'])}；本报告目标价 {price(v['target'], q)}，{gap(v['target'] / v['price'] - 1)}")
    if usual:
        line += (f"。券商目标价普遍偏乐观：{MARKET[v['market']]}市值最大的 100 家公司中，券商目标价较现价的溢价中位数为 {pct(usual['theirs'], digits=0)}，本方法为 {pct(usual['ours'], digits=0)}。"
                 + ("剔除这一系统性差异后，双方观点基本一致" if abs(far) < 0.02 else
                    f"剔除这一系统性差异后，券商对该公司的看法比本报告{'乐观' if far > 0 else '谨慎'} {pct(abs(far), digits=0)}，"
                    + (f"分歧显著（中位数为 {pct(usual['apart'], digits=0)}）" if abs(far) >= APART else f"属正常分歧（中位数为 {pct(usual['apart'], digits=0)}）")))
    if not b:
        return {"line": line, "rows": [], "main": None}
    profit, e, amounts = b["on"] == "profit", v["estimates"], cents(round(v["target"], 2) - round(st["target"], 2), b["steps"])
    unit, what = ("市盈率", "利润") if profit else ("市销率", "营收")
    theirs, grown, less = times(b["theirs"]), b["ahead"] / b["coming"] - 1, b["ahead"] / b["said"] - 1
    counted = (f"分析师预测一年后{what}低于过去 12 个月，本报告全额计入" if b.get("fall") else f"分析师对一年后{what}的预测，本报告仅计入预测增长的一半") + ("，并扣减高增长后的回落" if b["on"] == "profit" and (v.get("counted") or {}).get("lost", [0, 0])[1] >= 0.01 else "") + (f"，{what}低 {pct(-less, digits=0)}" if less < -0.005 else f"，{what}高 {pct(less, digits=0)}" if less > 0.005 else "，两者基本一致")
    much = f"较未来 12 个月{'高' if grown > 0 else '低'} {pct(abs(grown), digits=0)}" if abs(grown) >= 0.005 else "与未来 12 个月基本持平"
    paid = f"{'近六个月市场均值' if v['multiples'][b['on']]['own'] else '行业水平'}为 {times(b['usual'])}"
    others = "和".join(f"{SIDE[k]}（{pct(e[k]['share'], digits=0)}）" for k in ("cash", "today") if e[k]["value"] is not None)
    rows = [("forecast", counted), ("multiple", f"券商目标价隐含一年后预测{unit} {theirs}；{paid}"),
            ("value", f"券商以一年后的{what}为基础（{much}）；本报告估算当前价值，并计入{others}"),
            ("pace", f"本报告自现价起算，计入市场常态年回报 {pct(v['normal'])} 和三分之一的价值差距，扣除股息")]
    main = max(amounts, key=lambda k: amounts[k] * (-1 if far > 0 else 1)) if usual and abs(far) >= APART else None
    if main:
        line += {"forecast": f"，主要源于业绩预测：{counted}", "multiple": f"，主要源于估值倍数：券商目标价隐含一年后预测{unit} {theirs}，{paid}",
                 "value": f"，主要源于估值口径：券商以一年后的{what}为基础（{much}），本报告估算当前价值，并计入{others}",
                 "pace": "，主要源于回归速度：本报告假设一年内仅完成三分之一的价值回归"}[main]
    return {"line": line, "rows": [(STEPS[k], said, amounts[k]) for k, said in rows], "main": STEPS.get(main)}


def forecast(f: dict, v: dict) -> dict:
    """The three fiscal years, ours and the analysts', with their growth, how ours come from theirs, and what theirs rest on."""
    years, c = v.get("forecast") or [], f["consensus"]
    grown = lambda k, i: years[i][k] / years[i - 1][k] - 1 if i and min(years[i][k] or 0, years[i - 1][k] or 0) > 0 else None
    rows = [y | {f"{k}_growth": grown(k, i) for k in ("sales", "profit", "said_sales", "said_profit")} for i, y in enumerate(years)]
    fr, n, how, notes = c.get("freshness") or {}, v.get("analysts"), v.get("counted") or {}, []
    if how.get("base") is not None:
        notes.append("本报告以过去 12 个月的业绩为起点（尚未公布的部分采用分析师预测），将分析师预测的增长计入一半（港股的历史记录显示，兑现的不到一半），预测的下降全额计入。")
        if (how.get("lost") or [0])[0] >= 0.01:
            notes.append(f"公司过去两年利润和营收的增幅远超一般大公司，历史上此类利润随后会部分回落，因此未来 12 个月和其后 12 个月的利润另分别扣减约 {pct(how['lost'][0], digits=0)} 和 {pct(how['lost'][1], digits=0)}。")
    since = fr.get("since")
    if how.get("within"):
        notes.append(f"分析师预测取近 {how['within']} 天内 {n:.0f} 家券商最新预测的中位数"
                     + (f"，均早于最近一次业绩（{since}），时效性较弱。" if since and how["newest"] < since else "。"))
    elif rows:
        notes += [f"分析师预测取 {n:.0f} 位分析师的均值。"] * bool(n)
        notes.append(f"最近一次业绩（{since}）发布后暂无券商更新预测（可查日期的共 {fr['brokers']} 家），预测时效性较弱。" if fr.get("status") == "old"
                     else f"最近一次业绩（{since}）发布后，{fr['fresh']} 家券商更新了预测（可查日期的共 {fr['brokers']} 家）。" if fr.get("status") in ("fresh", "few")
                     else "预测来源仅提供平均值，各券商的更新日期不可得。")
    if none := "和".join([w for k, w in (("own_sales", "营收"), ("own", "利润")) if rows and rows[2][k]]):
        notes.append(f"第三年的{none}暂无分析师预测，按前一年增速的八成推算（限于 -8% 至 +48%）"
                     f"{'；前一年预计亏损，假设亏损额不变' if rows[2]['own'] and rows[1]['profit'] <= 0 else ''}。")
    if d := v.get("deal"):
        more = d["told"] > d["own"]
        did = "收购" if more else "出售"
        notes.append(f"{rows[0]['year']} 年数据已按 {d['date']} 完成{did}后的口径调整。分析师对该年营收的原始预测为 {money(d['first'], f['valuation']['report_currency'])}，次年{'增长' if d['told'] >= 0 else '下降'} {pct(abs(d['told']), digits=0)}，"
                     f"主要来自{did}而非内生{'增长' if more else '收缩'}；估值仅按每股利润的变化计入 {pct(d['own'], True, 0)}。")
    return {"rows": rows, "notes": notes}


def lead(v: dict) -> list[str]:
    """Page 1's first lines: the red flags beside a rating, a late filing, the latest results, and 暂定 without a value
    (with one: basis)."""
    prov = "评级暂定：" + provisional(v["provisional"], bool(v.get("released"))) if v.get("provisional") and v.get("fair_value") is None else None
    return [x for x in (risk_line(v), late_line(v), released_line(v), prov) if x]


def risk_line(v: dict) -> str | None:
    """An investigation, a sanction or weak controls the company's own reports tell of, and that no figure here counts it. The words
    of the report itself stand on the risk page."""
    if not v.get("risks") or v.get("fair_value") is None:
        return None
    said = "；".join(f"{x['words']}（{x['doc']}{'' if x['date'] in x['doc'] else '，' + x['date']}）" for x in v["risks"])
    return f"重大风险：{said}。本报告的估值未计入其结果：罚款、经营限制或报表更正均可能使内在价值下调。原文见“风险因素”一节。"


def released_line(v: dict) -> str | None:
    """Page 1's latest-results line (gather.latest_results): which figures come from a release and which wait for the report."""
    x = v.get("released")
    if not x:
        return None
    return (f"最新业绩：{x['date']} 发布了截至 {x['period']} 的季度业绩，营收和利润已据此更新（{x['source']} 的滚动 12 个月数据）；"
            f"资产负债表和现金流数据仍截至 {x['filed']}，正式报告提交前评级为暂定")


def late_line(v: dict) -> str | None:
    """Page 1's late-filing line (timing.late): the periodic report is announced late and not filed yet."""
    x = v.get("late")
    if not x:
        return None
    return (f"定期报告未按期披露：{x['date']} 公告“{names.filing(x['title'])}”，报告至今未提交，本报告采用上一期数据。研究显示，延迟披露的公司后续业绩和股价表现通常偏弱，"
            "但多数公司会在宽限期内补交（研究样本中 86% 的公告如此表示），评级维持不变")


def dividend(f: dict) -> str | None:
    """What of the last twelve months' dividends the value counts on, where that is less (company.lasting)."""
    x = f["valuation"]
    paid, counted, p, q = x.get("dps_12m") or 0, x.get("dps_next"), x["price"], x["quote_currency"]
    if not paid and f["checks"].get("income", {}).get("dps") and str(f.get("listed") or "") > str(date.fromisoformat(f["built"][:10]) - timedelta(365)):
        return "上市不足一年，尚无除息记录；公司往年派息，潜在回报未计入未来股息"
    if not paid or counted is None or counted > 0.98 * paid:
        return None
    return (f"过去 12 个月派息 {price(paid, q)}（股息率 {pct(paid / p)}），估值计入的可持续股息为 {price(counted, q)}（{pct(counted / p)}）：剔除一次性派息；"
            f"高于未来利润{'' if f['market'] == 'cn' else '和前一年股息'}的部分不计；上限为现价的 9%，因历史上股息率更高的公司次年大多下调派息")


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
    what = f"{p['date']} 已发布新业绩（{names.filing(p['title'])}）" if p.get("title") else f"预定财报日 {p['date']} 已过"
    return (f"{what}，本报告的财务数据截至 {p['period']}，早于本次发布；评级将在读取新的定期报告后更新"
            + ("" if read else "；所用数据源尚未收录该季度数据，估值仍基于已提交的报告"))
