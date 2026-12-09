"""Research stage 11, part 2: the research rating against the daily screening and our target against the street's
(PLAN.md "Against the daily screening", "Valuation and target price"), and the forecast table against the consensus.
- Agreement, by code: 一致, 部分一致 (one step apart), 相反 (Buy against Sell or 偏空, or the reverse). The screening's
  view is its rating when the stock is on the day's lists, else its fifth of the market's score (偏多 / 中性 / 偏空).
- Drivers, named from how the two are built: momentum and revisions weigh in the screening and not in a valuation; the
  screening ranks within the sector and research against the whole market; a fast grower's 10 years of cash flows
  against trailing and next-year figures; a cyclical's normalized against current earnings; news or filings the numbers can't see (the review's findings).
- The street: what its target needs in our DCF (the cost of capital, 5-year revenue growth, long-run margin) or, for
  a financial, the ROE it implies, against ours; the adjusted (non-GAAP) basis.
Each driver is a sentence with fact keys ({wacc}); words.py fills them in and DeepSeek writes the paragraph from them.
- The rating's basis (page 1 and the WeChat summary, by code; stage 49): the two numbers, each named for what it is
  (内在价值 and 12 个月目标价, stage 41's point), the market's centre the rating sets the value against, the multiples
  beside it and, where they land outside its range, the assumption in dispute; what cash the holder can receive, what
  the price assumes and what would prove the case wrong (the second review's test); the confidence's items; the checks
  that blocked a Buy or widened the band and the tail scenarios."""

from stockreport.research import CUR, growth, judge, money, pct, price, times, value
from stockreport.research.rating import ABSOLUTE

VIEW = {"买入": 1, "偏多": 1, "持有": 0, "中性": 0, "卖出": -1, "偏空": -1}
METHOD = {"dcf": "现金流折现", "dcf_normal": "正常化现金流折现", "pe_own": "自身历史市盈率", "pe_peers": "最接近公司的市盈率",
          "pe_normal": "正常化盈利的市盈率", "pb_own": "自身历史市净率", "pb_roe": "平均 ROE 的超额收益模型",
          "evs_peers": "最接近公司的企业价值/销售额", "ddm": "股息折现", "yield_own": "自身 5 年平均股息率",
          "excess_return": "超额收益模型"}
NAME = METHOD | {"regression": "账面数字回归"}
CHECK = {"quality_screen": "去劣筛选", "checklist_veto": "买入前清单", "dividend_uncovered": "股息的现金覆盖",
         "beneish": "Beneish M 值", "earnings_signals": "财报异常信号"}
SIGNAL = {"receivables_faster": "应收快于营收", "inventory_faster": "存货快于营收", "cash_below_profit_widening": "现金流低于利润且差距扩大"}
QUALITY = {"roe_10y": "10 年平均 ROE", "fcf_5y": "5 年自由现金流", "interest_cover": "利息保障倍数", "gross_margin_avg": "长期毛利率",
           "ocf_to_profit_5y": "经营现金流 / 净利润", "net_margin_avg": "长期净利率", "share_growth_5y": "5 年股本扩张"}
MARGIN_SOURCE = {"10-year average": "自身 10 年平均", "closest profitable companies' median": "业务最接近的盈利公司的中位数", "industry": "行业平均",
                 "own 8-year median": "自身 8 年中位数", "other line's 8-year median": "同一公司另一上市地的 8 年中位数",
                 value.BLEND: "自身 8 年中位数和业务最接近公司的中位数（按比例）"}


def long_margin(path: dict) -> float | None:
    """The long-run margin the value uses: year 10's, kept afterwards (stage 32, D4: NVIDIA's of 2026-11-29 was 53.5%,
    on its way to its 8-year median of 34.9%, which is the margin it moves towards, not the one it uses)."""
    return (path.get("margin") or [None])[-1] if path.get("margin") else path.get("target_margin")


def margin_parts(path: dict) -> tuple[str | None, str | None, str | None]:
    """The margin the long-run margin moves towards (a figure, where it differs from the one used), its source (with
    the closest companies' middle half), and how far and how long the gap that closes by its history's measure (stage
    37: gaps of its size that have lasted as long). Three keys for the words, so none is a clause written inside
    DeepSeek's own (stage 49c: Eli Lilly's 公司自身八年的中位数只有趋向自身 8 年中位数 26.3%)."""
    source, used, toward = MARGIN_SOURCE.get(path.get("margin_source")), long_margin(path), path.get("target_margin")
    if not source:
        return None, None, None
    figure = pct(toward) if toward is not None and used is not None and abs(used - toward) >= 0.0005 else None
    if path.get("margin_peers") and path.get("margin_quartiles"):
        low, high = path["margin_quartiles"]
        source += f"（三个市场里毛利率、研发占比和行业最接近的 {path['margin_peers']} 家，中间一半在 {pct(low)} 到 {pct(high)}）"
    n, gap = path.get("margin_spell"), path.get("margin_gap")
    if not n or abs(gap or 0) < 0.03:
        return figure, source, None
    return figure, source, (f"差距 {abs(gap) * 100:.1f} 个百分点，" + ("新出现" if n == 1 else f"已持续 {n} 年" + ("以上" if n == 3 else ""))
                            + "，按同类差距的历史速度收窄")


def margin_words(path: dict) -> str | None:
    """margin_parts in one phrase, for the lines code writes: 趋向<source> <figure>（peers）；<gap>."""
    figure, source, gap = margin_parts(path)
    if not source:
        return None
    if figure:
        name = MARGIN_SOURCE[path["margin_source"]]
        source = f"趋向{name} {figure}{source[len(name):]}"
    return f"{source}；{gap}" if gap else source


def screening(facts: dict, val: dict, market_pe: float | None, findings: list[dict] | None = None) -> dict:
    """{view, agreement, drivers, keys}: the screening's view, the agreement and the drivers of a difference (findings:
    the report's own review's, which the screening's numbers can't see)."""
    sc, rating, kind = facts["screening"], val["rating"], val.get("type")
    view = sc.get("rating") or (sc.get("fifth") if sc.get("in_universe") else None)
    r, s = VIEW.get(rating) if rating in ("买入", "持有", "卖出") else None, VIEW.get(view)
    agreement = None if r is None or s is None else ("一致", "部分一致", "相反")[abs(r - s)]
    peers = (facts.get("peers") or {}).get("median") or {}
    keys = {"scr_view": ("筛选的看法", view or "不在筛选范围"), "scr_value": ("筛选价值评级", sc.get("g_value") or "-"),
            "scr_quality": ("筛选质量评级", sc.get("g_quality") or "-"),
            "scr_momentum": ("筛选动量评级", sc.get("g_momentum") or "-"),
            "scr_rank": ("筛选排名", f"第 {sc['score_rank']} 名（共 {sc['universe']} 只）" if sc.get("score_rank") else "-"),
            "ind_pe": ("同行市盈率中位数", times(peers.get("pe"))), "mkt_pe": ("全市场市盈率中位数", times(market_pe))}
    drivers = []
    if agreement and agreement != "一致":  # a gap of a rating or more (entry 49 (h)): what each side reads first
        d, g = r - s, {k: sc.get(f"g_{k}") or "" for k in ("value", "quality", "momentum")}  # the screening's three
        drivers.append("两边读的不同：筛选按同一市场里价值、质量、动量三项各占三分之一排名（{scr_value}、{scr_quality}、{scr_momentum}），"
                       "研究只读内在价值对照大盘高出（低于）现价的幅度 {fair_excess}，看的是公司今后的现金，不看动量"
                       + ("；研究自己的倍数也和内在价值不一致，分歧在" + val["dispute"]["words"] if val.get("dispute") else ""))
        if d < 0 and g["momentum"] in "AB" and g["momentum"] or d > 0 and g["momentum"] in ("D", "E"):
            drivers.append("动量：筛选的三项里动量（股价或业绩超预期、利润和营收增长、分析师上调）占三分之一，该股动量评级 {scr_momentum}；"
                           "研究的估值不看动量")
        expensive_sector = peers.get("pe") and market_pe and peers["pe"] > 1.2 * market_pe
        cheap_sector = peers.get("pe") and market_pe and peers["pe"] < 0.8 * market_pe
        if d < 0 and g["value"] in ("A", "B") or d > 0 and g["value"] in ("D", "E") or expensive_sector or cheap_sector:
            drivers.append("比较对象：筛选在同行业内排名（该股价值评级 {scr_value}），研究对比全市场和自身的现金流；"
                           "同行市盈率中位数 {ind_pe}，全市场 {mkt_pe}")
        if d < 0 and g["quality"] == "A":
            drivers.append("质量：筛选看重这一项（质量评级 {scr_quality}，含 5 年利润增长），研究看现价是否已经反映（内在价值对照大盘 {fair_excess}）")
        if d > 0 and g["quality"] in ("D", "E"):
            drivers.append("质量：筛选里这一项偏弱（质量评级 {scr_quality}），研究看现价相对价值（内在价值对照大盘 {fair_excess}）")
        if findings:
            drivers.append("公告和新闻：本报告的审核读到" + "、".join(dict.fromkeys(x["words"] for x in findings[:3])) +
                           "，这是筛选的数字看不到的")
        if kind == "fast_grower":
            drivers.append("快速成长：筛选看当前和明年的数字，研究看十年现金流，增长能持续多久决定价值")
        if kind == "cyclical":
            drivers.append("周期：研究用正常化利润（自身 10 年平均资本回报率乘现有资本，一致预期年份高出的部分另计），筛选用当前利润，周期高点时两者差得最远")
        if not drivers:
            drivers.append("估值：研究的内在价值对照大盘 {fair_excess}，筛选的价值项只占三分之一（价值评级 {scr_value}）")
    return {"view": view, "agreement": agreement, "drivers": drivers, "keys": keys,
            "reason": None if sc.get("in_universe") else sc.get("reason")}


def street(facts: dict, val: dict) -> list[str]:
    """Why our target differs from the street's: the drivers whose gap is material, most relevant first."""
    st, k = val.get("street") or {}, val.get("inputs") or {}
    if not st.get("target") or val.get("target") is None:
        return []
    need, rev, kind = st.get("implied") or {}, val.get("reverse") or {}, val["type"]
    out = ["差距：我们的 12 个月目标价 {target}，市场一致目标价 {street_target}，我们相对市场 {ours_vs_street}"]
    out.append("方法：我们的 12 个月目标价是基准情形（经营指标推一年、倍数不变），卖方的目标价通常还含倍数的变化；"
               "下面是我们的现金流折现要达到市场目标价需要的假设")
    d = (val.get("methods") or {}).get("dcf") or (val.get("methods") or {}).get("dcf_normal")
    if kind in ("bank", "insurer", "broker") and need.get("implied_roe") is not None:
        out.append("回报率：市场的目标价对应长期 ROE {street_roe}（按我们的股权成本 {cost_equity}），我们假设长期 ROE {roe_term}")
    margin = need.get("implied_margin")
    if d and margin is not None and abs(margin - long_margin(d["path"])) >= 0.03:
        out.append("利润率：我们的现金流折现要达到市场的目标价，长期营业利润率需要 {street_margin}，我们第 10 年及以后用 {target_margin}（{margin_source}）")
    if d and need.get("implied_growth_5y") is not None and val.get("forecast_growth_5y") is not None \
            and abs(need["implied_growth_5y"] - val["forecast_growth_5y"]) >= 0.03:
        out.append("增长：市场的目标价需要未来 5 年营收每年增长 {street_growth}（其余假设不变），我们预测 {forecast_growth}；"
                   "同等规模的公司里能做到的占 {base_street}")
    if d and need.get("implied_wacc") is not None and k.get("wacc") and abs(need["implied_wacc"] - k["wacc"]) >= 0.01:
        out.append("折现率：市场的目标价相当于资本成本 {street_wacc}，我们用 {wacc}（股权部分是无风险利率 {rf} 加 Damodaran 公布的"
                   "股权风险溢价和国别风险 {erp}）")
    c = facts["consensus"]
    if facts["market"] == "us" and kind != "reit" and (  # a REIT's consensus is FFO by convention (stage 9's note)
            (c.get("basis_gap_yahoo") or 0) > 0.2 or (facts["summary"].get("sbc_to_revenue") or 0) > 0.1):
        out.append("口径：市场常用经调整（非 GAAP）利润，不计股权激励（占营收 {sbc_to_revenue}），我们把它算作成本")
    if rev.get("implied_dividend_growth_5y") is not None and kind in ("income", "reit"):
        out.append("股息：现价对应未来 5 年股息每年增长 {implied_div_growth}，我们按一致预期的盈利和 5 年派息率")
    out.append("市场一致目标价普遍偏乐观：12 个月到期时，卖方目标价能达到的只有{target_hit_rate}（Bradshaw、Brown 和 Huang，2013）")
    return out


SPLIT = {"reported": "已披露的部分占全年预测的比例（以后各年假设相同，即各季按全年增速增长）", "last year": "去年同期占全年的比例",
         "even": "平均分到每个月"}


def forecast_notes(cons: dict) -> list[str]:
    """What the forecasts rest on (stage 37): how many brokers have published since the results, whether the year's
    forecast still fits what is reported, and how a fiscal year is split into twelve-month windows."""
    out, fr, rest = [], cons.get("freshness") or {}, cons.get("remaining")
    since = fr.get("since")
    if fr.get("status") == "fresh":
        out.append(f"每股收益预测取最近一次业绩（{since}）后更新的 {fr['fresh']} 家券商的平均（有日期的共 {fr['brokers']} 家）；营收预测没有分券商的日期，是数据源的平均值。")
    elif fr.get("status") == "few":
        out.append(f"最近一次业绩（{since}）后只有 {fr['fresh']} 家券商更新了预测（有日期的共 {fr['brokers']} 家），每股收益取这 {fr['fresh']} 家的平均；"
                   "预测区间因此放宽到全部有日期的券商和数据源的平均。营收预测没有分券商的日期，是数据源的平均值。")
    elif fr.get("status") == "old":
        out.append(f"预测偏旧：最近一次业绩（{since}）后没有券商更新预测（有日期的共 {fr['brokers']} 家），仍用业绩前的平均值，没有用其他数字代替。")
    elif fr.get("status") == "undated":
        out.append("预测来源只给平均值，没有各家券商的日期，看不出有多少是最近一次业绩后更新的。")
    if rest and rest["old"]:
        out.append(f"营收预测和已披露的数字对不上，可能偏旧，也可能口径不同：{rest['year']} 财年的预测减去已披露的 {rest['months']} 个月，剩下 {12 - rest['months']} 个月的营收与最近一季的水平和"
                   "去年同期的规律都对不上（历史上约九成的公司年度在这个范围内）。仍用这个预测，没有用其他数字代替。")
    if cons.get("from"):  # stage 47: the forecast fiscal years, then the fade
        out.append("现金流折现用一致预期的每一个财年（营收和利润都有预测的财年；只有利润预测、且至少 3 位分析师给出的远期财年，营收按利润的增速、净利率不变），"
                   "之后营收增速从最后一个预测财年的增速逐年等步降到长期增速（第 10 个财年），再按月份折成从最新财报之后起算的 12 个月。")
    if cons.get("eps") and cons.get("split"):
        why = "" if cons["split"] != "even" else "（没有本财年已披露的数字）" if not cons.get("reported_months") else "（缺少可用的营收预测或去年同期数字）"
        out.append("12 个月预测按财年拆分：营收按" + SPLIT[cons["split"]] + why + {"own": "；利润按已披露的利润占全年预测的比例（以后各年相同）", "reported": "；利润先扣除已披露的部分，其余按营收的比例"}.get(
            cons.get("split_profit"), "，利润按营收的比例") + "。")
    return out


def forecast(facts: dict, val: dict) -> dict:
    """Three forward years (12-month windows from where the trailing figures end): ours from the valuation's own
    paths, and the consensus by fiscal year beside it. Amounts in the reporting currency."""
    cons, m, k = val.get("consensus") or {}, val.get("methods") or {}, val.get("inputs") or {}
    start = cons.get("from")
    if not start or val.get("fair_value") is None:
        return {}
    y, mo = int(start[:4]), int(start[5:7])
    cols = [f"{y + i}-{mo:02d} 至 {y + i + (mo + 10) // 12}-{(mo + 10) % 12 + 1:02d}" for i in range(3)]
    eps, rows, shares = list(cons.get("eps") or []), [], k.get("shares")
    d = m.get("dcf") or m.get("dcf_normal")
    if d:
        yr = d["years"]
        rows += [("营业收入", yr["revenue"][:3], "money"), ("营业利润（EBIT）", yr["ebit"][:3], "money"),
                 ("税后经营利润", yr["nopat"][:3], "money"), ("公司自由现金流", yr["fcff"][:3], "money")]
        if len(eps) == 2 and yr["nopat"][1] > 0:
            eps = eps[:2] + [eps[1] * yr["nopat"][2] / yr["nopat"][1]]
    er = m.get("excess_return")
    if er and shares:
        book, bvps = facts["valuation"]["book_common"], []
        for g in er["growth"][:3]:
            book *= 1 + g
            bvps.append(book / shares)
        rows += [("ROE", er["roe"][:3], "pct"), ("每股净资产", bvps, "per")]
        if len(eps) == 2:
            eps = eps[:2] + [er["roe"][2] * bvps[1]]
    if eps:
        n = min(len(cons.get("eps") or []), 3)
        rows.append((f"每股收益（第 1-{n} 年为一致预期）" if n > 1 else "每股收益（第 1 年为一致预期）" if n else "每股收益", eps[:3], "per"))
    dd = m.get("ddm")
    if dd:
        rows.append(("每股股息", [dd["dividend"] * k.get("fx", 1) * (1 + dd["growth_5y"]) ** i for i in range(3)], "per"))
    c, fr = facts["consensus"], cons.get("freshness") or {}  # the analysts behind the EPS, the revenue the value read
    fy = [{"year": yy, "eps": c["eps"][yy], "revenue": (cons.get("revenue_years") or {}).get(yy)} for yy in sorted(c["eps"])]
    return {"columns": cols, "rows": rows, "currency": k.get("currency"), "unit": CUR.get(k.get("currency"), ""),
            "consensus": fy, "consensus_currency": c.get("currency"), "source": c.get("source"),
            "analysts": fr["fresh"] if fr.get("status") in ("fresh", "few") else c.get("analysts"),
            "margin_source": margin_words((d or {}).get("path", {})), "notes": forecast_notes(cons) + cash_notes(d)}


def cash_notes(d: dict | None) -> list[str]:
    """From profit to cash (stage 47 (d)): how capacity and the pipeline enter the forecast, and how far a slowdown
    releases capital (value.released)."""
    if not d:
        return []
    x = (d.get("path") or {}).get("released")
    rule = (f"营收放缓时投入按公司自己过去 5 年的记录才减少：再投资占营收的比例从近 3 年的 {pct(x['start'])} 起，每年最多降 {pct(x['drop'])}"
            f"（{'它在增速放缓的年份里降得最多的一年' if x['slowdowns'] else '过去 5 年没有放缓的年份，取它降得最多的一年'}）") if x else \
        "公司的投入资本记录不足 5 年，再投资只按销售/资本比"
    how = ("公用事业的新投入按监管允许的回报、即资本成本计算销售/资本比" if str(d.get("s2c_source", "")).startswith("regulated")
           else "厂房和设备、营运资本和收购来的资产计入投入资本，收购商誉不计入（预测的增长来自现有业务，不含未宣布的收购）")
    return [f"从利润到现金：{how}，再投资 = 下一年营收的增加 ÷ 销售/资本比（{d['sales_to_capital']:.2f}）；{rule}。"
            "研发、一次买下的在研项目（买下时即费用化）和股权激励都已在营业利润里扣除（按财报口径，一致预期按最近 12 个月的口径差还原），"
            "所以不重复计算，也不再扣一次股权激励的摊薄。"]


def needs(x: dict, main: str, shares: dict) -> str:
    """What the discounted method would need to reach another family's value, in its own terms (with the base rate: the share
    of companies like it today that grew that fast)."""
    n, share = x.get("needs") or {}, shares.get(x["method"])
    if main in ("dcf", "dcf_normal"):
        parts = ([f"未来 5 年营收每年增长 {pct(n['implied_growth_5y'], True)}" + (f"（规模和增速相近的公司中做到的占 {pct(share, digits=0)}）"
                  if share is not None else "")] if n.get("implied_growth_5y") is not None else []) + \
                ([f"长期营业利润率 {pct(n['implied_margin'])}"] if n.get("implied_margin") is not None else [])
        return "或".join(parts)
    if main in ("excess_return", "pb_roe") and n.get("implied_roe") is not None:
        return f"长期 ROE {pct(n['implied_roe'])}"
    if main == "ddm" and n.get("implied_dividend_growth_5y") is not None:
        return f"未来 5 年股息每年增长 {pct(n['implied_dividend_growth_5y'], True)}"
    return ""


LEVEL = {"low": "窄", "medium": "中等", "high": "宽", "very high": "很宽", "extreme": "极宽"}  # Morningstar's uncertainty
# levels, said as the value range's width: "不确定性高" beside 置信度高 (the families agree) read as a contradiction
MARKET = {"cn": "A股", "hk": "港股", "us": "美股"}  # the market whose members a stock's group is drawn from


YEAR_BASIS = {"industry": "同行业公司", "group": "同组公司"}


def year_figure(v: dict) -> str | None:
    """The year's bar as a figure alone, for the words (stage 49c: a key that is a whole clause got written inside
    DeepSeek's own, Farmer Mac's 低于同组中位同行业公司基准情形的中位水平)."""
    return None if v.get("year_bar") is None else pct(v["year_bar"], v.get("year_basis") in YEAR_BASIS)


def year_peers(v: dict) -> str | None:
    """Whose figure the year's bar is (year_figure's)."""
    if v.get("year_bar") is None:
        return None
    return f"{YEAR_BASIS[v['year_basis']]}基准情形的中位水平" if v.get("year_basis") in YEAR_BASIS else "大盘的要求回报"


def year_bar(v: dict) -> str | None:
    """What the year's check read (rating.build, stages 49b-49c): its industry's or group's median base case, else the
    market's required return."""
    if v.get("year_bar") is None:
        return None
    if v.get("year_basis") in YEAR_BASIS:
        return (f"{YEAR_BASIS[v['year_basis']]}基准情形的中位水平 {pct(v['year_bar'], True)}（分析师的一致预期普遍偏乐观，"
                "和同类公司比抵消共同的部分）")
    return f"大盘的要求回报 {pct(v['year_bar'])}"


def threshold(v: dict, lead: bool = True) -> str:
    """Price over the value against its market (Morningstar's table, stage 49) and the level's two sides; `lead` False:
    without the words the fact key follows."""
    u, r = v["uncertainty"], v.get("price_to_fair")
    return (f"现价相当于内在价值（对照大盘）的 {r:.2f} 倍" if lead else f"{r:.2f} 倍") + \
        f"；价值区间{LEVEL[u['level']]}，{u['buy']:.2f} 倍以下买入、{u['sell']:.2f} 倍以上卖出"


def rating_why(v: dict) -> str | None:
    """Page 1: why the rating is what it is, in one line beside it."""
    u, r = v.get("uncertainty"), v.get("price_to_fair")
    if v.get("fair_value") is None or not u:
        return v.get("reason")
    if v.get("held") == "late":
        return "按估值是买入，但最新的定期报告未按期披露（见页首），报告提交之前不给买入，所以持有"
    if v.get("state") == "blocked":
        return "按估值到了买入线，但没有通过质量检查（见评级依据），所以持有"
    if v.get("state") == "alarm":
        return (f"按内在价值（对照大盘）是{v['first']}，但差距超出一年里股价几乎不会有的幅度（见页首警报），12 个月基准情形"
                "按同一张表给不出同样的评级，所以持有")
    if v.get("state") == "year":
        bar = year_bar(v)
        return (f"按内在价值（对照大盘）是{v['first']}，但 12 个月基准情形的预期回报 {pct(v['expected_return'], True)}（含股息）"
                f"{'低于' if v['first'] == '买入' else '高于'}{bar}：持有的这一年里方向相反，所以持有")
    head, width = f"现价是内在价值（对照大盘）的 {r:.2f} 倍", LEVEL[u["level"]]
    if v["rating"] == "买入":
        return f"{head}，低于买入线 {u['buy']:.2f} 倍（价值区间{width}）"
    if v["rating"] == "卖出":
        return f"{head}，高于卖出线 {u['sell']:.2f} 倍（价值区间{width}）"
    return f"{head}：买入要在 {u['buy']:.2f} 倍以下、卖出要在 {u['sell']:.2f} 倍以上（价值区间{width}），所以持有"


DRIVER = {"earnings": "每股收益（未来 12 个月一致预期对过去 12 个月）", "book": "每股净资产（ROE 中没分掉的部分）",
          "sales": "营收（未来 12 个月一致预期对过去 12 个月）"}
MULTIPLE = {"earnings": "市盈率", "book": "市净率", "sales": "企业价值 / 营收"}
WIDENED = {"group": "同类公司（同市场、金融或非金融、规模、盈亏）上，内在价值对照大盘和股价的差距实测太散或有系统性偏差",
           "beneish": "Beneish M 值偏高", "earnings_signals": "财报异常信号"}


SIZE = {"1-50": "市值前 50", "51-200": "市值第 51 到 200", "201+": "市值第 200 名以后", "loss": "亏损或接近亏损"}


def group_name(v: dict) -> str:
    """The members the market's centre is drawn from: its market, home (HK), error group, main method and form (stage 49)."""
    k = v["inputs"]
    mk = k.get("market") or {}
    home = {True: "内地", False: "非内地"}.get(mk.get("china"), "")
    form = {True: "金融股", False: "非金融公司"}.get(mk.get("financial"), "成分股")
    words = "、".join(x for x in (SIZE.get(mk.get("group"), ""), f"按{METHOD[mk['main']]}估值" if mk.get("main") in METHOD else "") if x)
    return MARKET.get(k.get("priced_in"), "") + home + (words + "的" if words else "") + form


def appraisal(v: dict) -> list[str]:
    """The two numbers, each with what it means (stage 41's point, entry 49 (b)), the market's centre the rating sets the
    value against, and the multiples beside the value with the assumption in dispute where they land outside its range."""
    q, main, mk, b = v["currency"], v["main"], v["inputs"].get("market") or {}, v.get("base") or {}
    out = [f"内在价值 {price(v['fair_value'], q)}（{METHOD[main]}；区间 {price(v['bear'], q)} 至 {price(v['bull'], q)}）：公司今后能付给股东的现金，"
           "按要求回报折现到今天，不看股价；区间来自它自己的情景（分析师预测的高低、护城河有无"
           + ("、可比公司走过的增长路径）" if ((v.get("methods") or {}).get(main) or {}).get("paths") else "、利润率和增长的高低）")]
    if mk.get("centre"):
        out.append(f"对照大盘：同一套规则给{group_name(v)}逐只估值，一半市值的公司估值低于现价的 {mk['centre']:.2f} 倍（市值加权的中位数，"
                   f"{mk['valued']} 只，{mk['snapshot']}），本股 {v['market_view']['company']:.2f} 倍；评级读两者之比，即内在价值（对照大盘）"
                   f"{price(v['fair_relative'], q)}。这套规则和市场定价的差距还没有解释清楚，对亏损和较小的公司还偏低，所以不用它判断整个市场"
                   "或某一类公司的贵贱，只比较本股和同类")
    if v.get("target") is not None:
        out.append(f"12 个月目标价 {price(v['target'], q)}：基准情形，{DRIVER[b['driver']]}一年后 {pct(b['growth'], True)}，乘今天的"
                   f"{MULTIPLE[b['driver']]} {times(b.get('now'))}，另有股息 {pct(b['dividend_yield'])}。倍数不向内在价值回归：在我们的历史数据上，"
                   "按账面和 ROE 重建的价值（Frankel 和 Lee 1998 的方法）一年内没有可测出的回归，所以内在价值的差距是更长期的情形，不算进一年的目标价")
    else:
        out.append("12 个月目标价：没有可以向前推一年的经营指标（按资产估值的公司），不给")
    rows = [r for r in v.get("rows") or [] if r["family"] != "discounted"]
    if rows:
        out.append("倍数（只作对照，不计入内在价值）：" + "、".join(f"{NAME.get(r['method'], r['method'])} {price(r['value'], q)}" for r in rows))
    vo, dp = v.get("voice"), v.get("dispute")
    if dp:
        shares = (v.get("base_rates") or {}).get("share_at_least") or {}
        need = needs({"needs": dp["needs"], "method": "multiples"}, main, shares)
        ours = dp["ours"]
        used = (f"我们用 5 年营收每年 {pct(ours['growth'], True)}、长期营业利润率 {pct(ours['margin'])}" if main in ("dcf", "dcf_normal") and ours.get("growth") is not None
                else f"我们用长期 ROE {pct(ours['roe'])}" if ours.get("roe") is not None else "")
        out.append(f"倍数合起来（同类公司今天的价格只算一种）{price(vo['value'], q)}，落在内在价值区间之外：分歧在{dp['words']}"
                   + (f"——{METHOD[main]}要达到它，需要{need}" if need else "") + (f"；{used}" if used else ""))
    elif vo:
        out.append(f"倍数合起来（同类公司今天的价格只算一种）{price(vo['value'], q)}，在内在价值区间之内，两者一致")
    return out


def cash_line(v: dict) -> str:
    """What cash the holder can receive (the second review's test): the next dividend and, for a DCF, the first year's
    free cash flow a share, the part not paid out kept in the company."""
    q, k, d = v["currency"], v["inputs"], (v.get("methods") or {}).get(v["main"]) or {}
    div = v.get("dividend_next") or 0.0
    line = f"持有人能拿到的现金：未来 12 个月股息 {price(div, q)}（股息率 {pct(div / v['price'])}）"
    if d.get("years") and k.get("shares"):
        fcf = d["years"]["fcff"][0] / k["shares"] / k["fx"]
        line += f"；公司第 1 年的自由现金流每股 {price(fcf, q)}，没分掉的留在公司里，也属于股东"
    return line


def assumes_line(v: dict) -> str | None:
    """What the current price assumes, in the main method's terms (the reverse DCF on the price a buyer pays)."""
    rv, k, main = v.get("reverse") or {}, v["inputs"], v["main"]
    share = ((v.get("base_rates") or {}).get("share_at_least") or {}).get("implied")
    if main in ("dcf", "dcf_normal") and rv.get("implied_growth_5y") is not None:
        return (f"现价假设：未来 5 年营收每年 {pct(rv['implied_growth_5y'], True)}（我们预测 {pct(v.get('forecast_growth_5y'), True)}"
                + (f"；规模和增速相近的公司里做到的占 {pct(share, digits=0)}" if share is not None else "") + "），其余假设不变；"
                f"换个角度，现价对应的年回报 {pct(rv['implied_return']) if rv.get('implied_return') is not None else '低于 1%'}，要求回报 {pct(k['cost_equity'])}")
    if main in ("dcf", "dcf_normal") and (rv.get("note") or "").startswith("a regulated utility"):
        return (f"现价假设：现价对应的年回报 {pct(rv['implied_return']) if rv.get('implied_return') is not None else '低于 1%'}，"
                f"要求回报 {pct(k['cost_equity'])}（受监管的公用事业，新投入只赚资本成本，增长快慢不改变价值，分歧在回报率）")
    if rv.get("implied_roe") is not None:
        return f"现价假设：长期 ROE {pct(rv['implied_roe'])}（按我们的股权成本 {pct(k['cost_equity'])}；明年的一致预期 {pct(rv.get('roe_next'))}）"
    if rv.get("implied_dividend_growth_5y") is not None:
        return f"现价假设：未来 5 年股息每年增长 {pct(rv['implied_dividend_growth_5y'], True)}"
    return None


def wrong_line(v: dict) -> str:
    """What would prove the case wrong: next year's driver beyond the consensus's other end, the assumption in dispute
    moving the market's way, and the value's low end."""
    q, b, c = v["currency"], v.get("base") or {}, v.get("consensus") or {}
    lo, hi = c.get("range") or (None, None)
    sell = v["rating"] == "卖出"
    end = hi if sell else lo
    what = DRIVER.get(b.get("driver"), "")
    line = "什么会证明判断错了：" + (f"未来 12 个月的{what.split('（')[0]}{'高于' if sell else '低于'}一致预期的{'高端' if sell else '低端'}（{pct(end - 1, True)}）"
                                       if what and end is not None else "公司的业绩明显偏离一致预期")
    if v.get("dispute"):
        line += f"，或{v['dispute']['words']}朝倍数的方向变化"
    return line + (f"；内在价值的上沿 {price(v['bull'], q)} 是情景里最好的组合" if sell else f"；内在价值的下沿 {price(v['bear'], q)} 是情景里最差的组合")


ITEMS = {"analysts": "分析师人数和预测分歧", "history": "历史年数", "range": "价值区间宽度", "agreement": "内在价值和倍数是否一致"}


def confidence_line(v: dict) -> str:
    """The confidence and its items (entry 49 (d)), each with its figure."""
    i = v["confidence_items"]
    a = i["analysts"]
    words = {"analysts": f"{a['analysts']} 位分析师" + (f"，明年每股收益的预测高低各差 {pct(a['spread'], digits=0)}" if a["spread"] is not None else "，看不到预测的高低"),
             "history": f"{i['history']['years']} 年连续历史", "range": f"情景区间{LEVEL[i['range']['level']]}",
             "agreement": "倍数在内在价值区间之内" if i["agreement"]["ok"] else "倍数在区间之外" if i["agreement"]["voice"] is not None else "没有可比的倍数"}
    extra = "；估值警报" if v.get("alarm") else "；定期报告未按期披露" if v.get("late") else ""
    return f"置信度{v['confidence']}：" + "；".join(f"{ITEMS[key]}——{words[key]}（{'达标' if x['ok'] else '不达标'}）" for key, x in i.items()) + extra + \
        "（四项都达标为高，两项以上不达标为低）"


def drug_line(v: dict) -> str | None:
    """Drug makers (entry 49 (i)): what the general model can't see until stage 54."""
    if not v.get("drug"):
        return None
    return ("药企：通用模型看不到决定药企价值的几件事——一种药的销量和价格各自怎么变、专利和市场独占期何时到期、在研管线的成败；"
            "这些在后续阶段补上之前，估值只按公司整体的预测和历史，这几项的风险不在区间里")


def views(v: dict, index: str) -> list[str]:
    """The intrinsic value's rate, made only of published figures (stage 39), the return the price implies, and the
    forms' centres side by side (the rating compares a stock only with its own form)."""
    k, main = v["inputs"], v["main"]
    p, gp, mk = k["premium"], k.get("groups") or {}, k.get("market") or {}
    r = (v.get("reverse") or {}).get("implied_return")
    span = f"，他同时给出的五种算法在 {pct(p['low'], digits=2)} 到 {pct(p['high'], digits=2)} 之间" if p.get("low") is not None else ""
    out = [f"{METHOD[main]}的折现率：要求回报 {pct(k['cost_equity'])}，它是无风险利率 {pct(k['rf'], digits=2)}，加 Damodaran "
           f"{p['date']} 公布的成熟市场股权风险溢价 {pct(p['erp'], digits=2)}{span}，再加国别风险 {pct(k['crp'], digits=2)}，不从股价倒推；"
           f"现价隐含年回报 {pct(r) if r is not None else '低于 1%'}"]
    if mk.get("financial") is not None and gp.get("financial") and gp.get("other"):
        place, home = MARKET.get(k.get("priced_in"), index), {True: "内地", False: "非内地"}.get(mk.get("china"), "")
        out.append(f"分组比较：{place}{home}金融股的中位水平是现价的 {gp['financial']:.2f} 倍，{home}其他公司 {gp['other']:.2f} 倍。两组的差距"
                   f"来自市场定价，也来自估值方法（金融股按账面估值），所以本股只和{group_name(v)}比")
    return out


def method_basis(v: dict, m: str) -> str:
    """Which view a method's figures are on: a discounted value is absolute (stage 47: never divided by the market's
    value over price), a multiple is a market price."""
    return "绝对估值，按公布的数字折现" if m in ABSOLUTE else "市场价格"


NONE = {"reit": "REIT 的利润含物业重估，不用这个方法", "snapshot": "当天没有可用的市场数据", "accounts": "缺少它要用的账面数字或行业",
        "members": "同一估值方式的公司太少", "failed": "这次计算出错，其他部分不受影响", "error": "这一组公司（规模、盈亏和营收增速）的误差没有测过，或者太大、有系统性偏差"}


def regression(v: dict) -> list[str]:
    """What the market pays for accounts like its own (relative.implied): its basis, its measured range and what it isn't."""
    x, q = v.get("regression"), v["currency"]
    if not x:
        return []
    if x.get("value") is None:
        return [f"按账面数字看市场怎么定价（回归）：没有给出，{NONE[x['reason']]}。"]
    place = MARKET[x["market"]] + ("银行、保险和券商" if x["financial"] else "公司")
    accounts = "净资产和净资产回报率" if x["financial"] else "总资产、净资产、利润、营收、营收增速和行业"
    return [f"按账面数字看市场怎么定价（回归）：账面数字相同的{place}，市场今天会给 {price(x['value'], q)}，同组公司（规模、盈亏相近）的股价有一半"
            f"落在 {price(x['low'], q)} 到 {price(x['high'], q)} 之间；一年后约 {price(x['value_12m'], q)}（{price(x['low_12m'], q)} 到 "
            f"{price(x['high_12m'], q)}），按要求回报减股息滚动。口径：用{accounts}解释 {x['members']} 家公司的市值（{x['snapshot']}），本公司各地上市的"
            f"股票都不参与计算，不用分析师预测；它本来就是市场价格。范围来自 {x['measured']} 家公司的实测误差。",
            "它和最接近公司的倍数同属“同类公司今天的价格”，只作对照，不计入内在价值。它说明市场怎么给类似的公司定价，"
            "不是对回报的预测：用过去的数据检验，它和股价的差距没有预测出之后的回报。"]


def closest(x: dict) -> str:
    """The companies behind a closest companies' multiple, its basis and its middle half."""
    home = {True: "内地", False: "非内地"}.get(x.get("home"), "")
    return (f"{MARKET[x['market']]}同行业大类（按行情数据源的分类，个别公司可能归错）里业务、增速、利润率和规模最接近的 {x['count']} 家{home}公司：{'、'.join(x['names'])}；"
            f"{'未来 12 个月预测' if x['forward'] else '过去 12 个月'}的倍数，中间一半在 {times(x['low'])} 到 {times(x['high'])}")


def basis(f: dict, v: dict, index: str) -> list[str]:
    """The rating's basis on page 1, each line by code with its figures."""
    if v.get("fair_value") is None:
        return []
    u = v["uncertainty"]
    out = appraisal(v) + [x for x in (cash_line(v), assumes_line(v), wrong_line(v), confidence_line(v)) if x]
    out += [x for x in (None if needs_first(v) else price_needs(v), path_value(v)) if x]  # lead() has it there
    out += [provisional(v["provisional"], bool(v.get("released")))] if v.get("provisional") else []
    if value.labelled(f) and v["type"] != "pre_revenue":  # the label alone says nothing: the accounts type it
        out.append("名称带 -B/-U 标记（尚未盈利的生物科技）：已有收入，按财务数字分类估值；在研管线本身没有估值，免费数据估不了")
    out += views(v, index)
    if v.get("fcfe_payout") is not None:  # the income type valued on its free cash flow (Damodaran's 80-110% rule)
        out.append(f"近 5 年股息为股权自由现金流的 {pct(v['fcfe_payout'], digits=0) if v['fcfe_payout'] != float('inf') else '无穷倍'}"
                   f"（Damodaran：低于 80% 时不用股息折现，留存的现金也属于股东），折现方法用{METHOD[v['main']]}")
    for a in (v.get("acts") or {}).get("block") or []:
        if v["state"] == "blocked":
            out.append(f"{CHECK[a['check']]}：{explain(a, f)}，不给买入（按估值是买入）")
    for a in (v.get("acts") or {}).get("widen") or []:
        out.append(f"{CHECK[a['check']]}：{explain(a, f)}，价值区间放宽一档")
    if "group" in (v.get("widened") or []):
        out.append(f"价值区间放宽一档：{WIDENED['group']}")
    if v.get("widened"):
        out.append(f"放宽后价值区间{LEVEL[u['level']]}（情景本身{LEVEL[u['level_scenarios']]}）")
    lag = v.get("forecast_lag")
    if lag:  # sluggish forecasts (Guay, Kothari and Shu 2011): the implied return leans on a consensus not yet revised
        out.append(f"近 3 个月股价 {pct(lag['price_3m'], True)}，{lag['year']} 年一致预期同期 {pct(lag['revision_3m'], True)}，"
                   f"两者背离 {pct(abs(lag['gap']), digits=0)}：分析师预测调整慢于股价，现价隐含回报可能"
                   + ("因预测尚未下调而偏高" if lag["gap"] < 0 else "因预测尚未上调而偏低") + "（Guay、Kothari 和 Shu 2011），评级可能随预测修正而变动")
    for t in v.get("tail") or []:
        line = {"vie": "VIE（协议控制）结构失效", "delisting": "美国退市"}[t["risk"]]
        if t["value"] is None:
            out.append(f"尾部情景：{line}——美国存托股可转换为港股 {t['line']}，不按价值损失计")
        elif t.get("breakeven") is not None:
            out.append(f"尾部情景：{line}，以价值归零为界；一年内发生的概率超过 {pct(t['breakeven'], digits=0)} 时，评级会降一档")
        else:
            out.append(f"尾部情景：{line}，以价值归零为界（已是卖出）")
    return out


GROWTH = ("fast_grower", "loss_making")
def lead(v: dict) -> list[str]:
    """Page 1's first lines: a late filing, the alarm, the latest results, a one-off, 暂定 without a value, what today's
    price needs for fast growers and loss-makers, and a drug maker's note."""
    prov = provisional(v["provisional"], bool(v.get("released"))) if v.get("provisional") and v.get("fair_value") is None else None  # with a value: basis()
    return [x for x in (late_line(v), alarm_line(v), released_line(v), one_off_line(v), prov,
                        price_needs(v) if needs_first(v) else None, drug_line(v)) if x]


def alarm_line(v: dict) -> str | None:
    """Page 1's alarm (stages 46, 49 and 49c): the value itself or against its market twice the price or more, or half or
    less, or a base case that doubles or halves it. Confidence 低; the assumption in dispute; the street's figure shown, not a
    trigger."""
    a = v.get("alarm")
    if not a:
        return None
    q, x, t, own = v["currency"], a["value_over_price"], a.get("target_over_price"), a.get("intrinsic_over_price")
    out, far = [], lambda r: r is not None and (r >= judge.ALARM_PRICE or r <= 1 / judge.ALARM_PRICE)
    times = lambda r: '是现价的 %.1f 倍' % r if r > 1 else '只有现价的 %.2f 倍' % r
    if far(x) or far(own):
        what = (f"内在价值（对照大盘）{times(x)}" if far(x) else "") + ("，" if far(x) and far(own) else "") + \
               (f"内在价值本身{times(own)}" if far(own) else "")
        out.append(f"估值警报：{what}。这是长期价值，不是一年的预测；"
                   "最大的 400 家公司一年内涨一倍或跌一半的各约 2%-5%，差距这么大时，模型的假设比市场更可能出错")
    if t is not None and (t >= judge.ALARM_PRICE or t <= 1 / judge.ALARM_PRICE):
        out.append(f"12 个月基准情形是现价的 {t:.2f} 倍：经营指标的预测本身就是极端的")
    if v.get("dispute"):
        out.append(f"分歧在{v['dispute']['words']}（见评级依据）")
    if a.get("street"):
        out.append(f"市场一致目标价 {price(a['street'], q)}")
    return "；".join(out) + "。置信度低"


def released_line(v: dict) -> str | None:
    """Page 1's latest-results line (stage 46 (c), facts.latest_results): which trailing figures come from a release
    and which cash flows the missing filing leaves in doubt."""
    x = v.get("released")
    if not x:
        return None
    names = {"revenue": "营收", "op_income": "营业利润", "ni": "净利润（每股收益随之）", "ocf": "经营现金流", "capex": "资本开支", "da": "折旧摊销"}
    return (f"最新业绩：{x['date']} 发布了截至 {x['period']} 的季度业绩，过去 12 个月的{'、'.join(names[k] for k in x['figures'])}已按发布的数字"
            f"（{x['source']} 的滚动 12 个月数据）计算；资产负债表和现金流量仍是截至 {x['filed']} 的已提交报告，"
            f"{'、'.join(names[k] for k in x['doubt'])}不含最新一季，自由现金流和再投资比例因此存疑；报告提交前评级暂定")


def one_off_line(v: dict) -> str | None:
    """Page 1's one-off line (stage 48, oneoff.py): the trailing figures above the year's forecast by more than the
    forecasts' spread, and what the filings showed: the item and the restated figures, or the gap left in the range."""
    x = v.get("one_off")
    if not x or x.get("case") in (None, "none"):
        return None
    names = {"revenue": "营收", "profit": "利润"}
    cur = x["report"]
    gap = "、".join(f"{names[k]}高 {pct(x[k], digits=0)}" for k in x["fired"])
    head = (f"一次性项目核查：过去 12 个月比 {x['year']} 财年一致预期{gap}，超过分析师预测本身的分歧（{pct(x['spread'], digits=0)}）")
    items = {"非经常性损益": "非经常性损益", "gains": "出售资产和股权投资的收益", "quarter out of pattern": "季度数字异常",
             "restructuring": "重组费用", "impairments": "减值"}
    if x["case"] == "restated":
        what = "；".join(f"{items[i['item']]} {money(i['amount'], cur)}" + (f"（{i['quarter']} 当季营收比其他季度中位数高出的部分）" if i.get("quarter") else "")
                        for i in x["found"] if not i.get("named_only"))
        now = "、".join(f"{ {'revenue': '营收', 'ni': '净利润', 'op_income': '营业利润'}[k] } {money(val, cur)}" for k, val in x["restated"].items())
        return f"{head}。公告里找到：{what}；估值用剔除后的过去 12 个月数字（{now}）"
    why = f"；预测以 {'、'.join(x['currencies'])} 计、财报以 {cur} 计，按今天的汇率比较，差距可能来自汇率" if x["currencies"] else ""
    return f"{head}。公告里没有找到对应的一次性项目{why}：用过去 12 个月数字的估值方法把这个差距放进区间的下沿"


def late_line(v: dict) -> str | None:
    """Page 1's late-filing line (stage 46, judge.late): the periodic report is announced late and not filed yet."""
    x = v.get("late")
    if not x:
        return None
    return (f"定期报告未按期披露：{x['date']} 公告“{x['title']}”，报告至今未提交。提交之前不给买入，置信度低；"
            "迟交的公司业绩通常更差，公告后股价还会继续走弱（Bartov 和 Konchitchki 2017），但多数公司会在宽限期内补交（他们的样本里 86% 的公告这样说），所以只是不给买入")


def needs_first(v: dict) -> bool:
    """Page 1 leads with what the price needs: a fast grower or loss-maker, or a company without a value (stage 42b)."""
    return v.get("type") in GROWTH or v.get("fair_value") is None


RELIABILITY = ("<b>可靠性</b>：内在价值不看股价。它和同类公司中枢的差距在用来定规则的公司上实测过（BACKTEST.md 第 49 节）："
               "最大的公司离中枢较近，较小和亏损的公司散得多，实测没过限度的组评级区间放宽一档。"
               "按账面和 ROE 重建的价值，在我们的历史数据上一年内看不出向它回归，所以内在价值的差距是更长期的情形，"
               "12 个月目标价只按明年的经营指标和今天的倍数。内在价值能不能预测一年的回报还没有检验过：要用按日期保存的预测，从 2026 年起才有。")


def price_date(f: dict) -> str:
    """The price's date as page 1 and the text show it: its own trading date (D1), or 停牌 and the last trading date."""
    q = f.get("quote") or {}
    if not q:
        return f["price"]["date"]  # a fact sheet built before stage 32: the bars' date
    return f"停牌，最后交易日 {q['date']}" if q.get("suspended") else q["date"]


def bars_note(f: dict) -> str:
    """The daily bars' date where it is older than the price's: their returns, 52-week range and moves end there."""
    q, day = f.get("quote") or {}, f["price"]["date"]
    return f"截至 {day}" if q and day < q["date"] else ""


def price_needs(v: dict) -> str | None:
    """What the price a buyer pays needs (comparables.needs; stage 47: no longer the price times the market's value over
    price): year 10's revenue at the forecast's long-run margin and at twice it, each with the share of comparable
    companies that reached that revenue."""
    rows = [x for x in (v.get("reverse") or {}).get("needs") or [] if x.get("multiple") is not None]
    if not rows:
        return None
    d = (v.get("methods") or {}).get("dcf") or (v.get("methods") or {}).get("dcf_normal") or {}
    base = "正常年份" if (d.get("path") or {}).get("normal") else "今天"
    def one(x: dict) -> str:
        return f"{x['multiple']:.1f} 倍、长期营业利润率 {pct(x['margin'])}" + \
            (f"（同类公司里做到这一营收的占 {pct(x['share'])}）" if x.get("share") is not None else "")
    return f"现价需要：10 年后营收达到{base}的 " + one(rows[0]) + ("；或 " + one(rows[-1]) if len(rows) > 1 else "")


HISTORY = {"us": "美国的历史含后来退市的公司；换了申报编号的公司（如 2015 年的 Google）看起来像被收购，没有计入",
           "cn": "A 股的历史含 2012 年以后退市的公司，更早退市的缺失",
           "hk": "港股的历史只含今天仍上市的公司，失败的公司缺失，平均值可能偏高"}


def path_quartiles(v: dict) -> tuple[float, float] | None:
    """The middle half of the paths' values (comparables.spread), today as the intrinsic value is."""
    p = (((v.get("methods") or {}).get(v.get("main")) or {}).get("paths"))
    return (p["p25"], p["p75"]) if p and p["mean"] else None


def path_value(v: dict) -> str | None:
    """The expected value over the comparable companies' revenue paths (growth.group, comparables.spread): who they are,
    how few for the largest, the mean beside the median and what the top of the paths supplies, and the history's
    limits."""
    p, mid = ((v.get("methods") or {}).get(v.get("main")) or {}).get("paths"), path_quartiles(v)
    if not mid:
        return None
    d = v["methods"][v["main"]]
    q, scale, years = v["currency"], d["value"] / p["mean"], f"{p['starts'][0]}-{p['starts'][1]}"
    tail = f"（第 {p['years'] + 1} 年起按本模型递减）" if p["years"] < 10 else ""
    line = (f"{METHOD[v['main']]}的期望价值 {price(d['value'], q)}：以公司自己的预测路径为中心，历史上规模和增速最接近的 {p['firms']} 家公司（{years} 年起步，越接近权重越大）"
            f"后来真实走过的 {p['years']} 年营收路径{tail}给出上下的分布和中途失败的可能，按可能性平均；中间一半的路径值 {price(mid[0], q)} 至 {price(mid[1], q)}，"
            f"中位数 {price(p['median'] * scale, q)}" + (f"，最好的 10% 路径占平均值的 {pct(p['top_part'], digits=0)}" if p["top_part"] is not None else ""))
    if d["value"] > mid[1]:
        line += "，少数大赢家把平均值拉到了中间一半之上"
    if p["thin"]:
        line += (f"；历史上这样规模的公司很少：按相近程度折算只相当于 {p['effective']:.0f} 家（一般是 {growth.COMPANIES} 家），起步时和它一样大或更大的只有 "
                 f"{p['larger']} 家，把握更低")
    if p["limited"] >= 0.005:
        line += f"；{pct(p['limited'], digits=0)} 的路径压在上限以内：不快过历史上同样大或更大的公司，也不超过全球产出占比的最高纪录（路径期内最多 {p['limit']:.1f} 倍）"
    if p.get("growing"):
        line += f"；跨周期增长接近成长企业，{pct(p['growing']['share'], digits=0)} 按成长企业估值，其余按正常年份"
    if p["failed_share"] > 0:
        line += f"；其中 {pct(p['failed_share'])} 中途失败，按变卖价值计"
    return line + f"。{HISTORY[p['market']]}；同一家公司的几个起点互相重叠，不是独立样本"


def provisional(p: dict, read: bool = True) -> str:
    """Results released after the fact sheet's figures (judge.release): the rating is provisional (暂定)."""
    what = f"{p['date']} 发布了新的业绩（{p['title']}）" if p.get("title") else f"下次财报日 {p['date']} 已过"
    return (f"评级暂定：{what}，本报告的财务数据截至 {p['period']}，早于这次发布；新的定期报告读入后评级会更新"
            + ("" if read else "；这一季的数字没有读入（构建用到的数据源里没有），估值仍用已提交报告的数字"))


def explain(a: dict, f: dict) -> str:
    """A check's finding in words."""
    c = f["checks"]
    if a["check"] == "quality_screen":
        return "未通过：" + "、".join(QUALITY.get(x, x) for x in c["quality_screen"]["failed"])
    if a["check"] == "earnings_signals":
        e = c.get("earnings_signals") or {}
        return "、".join(SIGNAL[x] for x in SIGNAL if e.get(x))
    if a["check"] == "beneish":
        return f"{c['beneish']['m_score']:.2f}，高于 -1.78（快速增长也会抬高它）"
    if a["check"] == "checklist_veto":
        return "自由现金流连续 3 年为负"
    return f"近 5 年有 {c['income']['uncovered_years_5y']} 年股息高于自由现金流"
