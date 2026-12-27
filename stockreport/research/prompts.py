"""What DeepSeek is asked for the report's words, and what it may cite: the fact sheet's figures by key, each with its
name and its value, and the numbered source lines."""

from stockreport.research import compare, money, names, pct, price, times

SOURCE_NAMES = {"定期报告": "定期报告", "年报": "年报", "业绩公告": "业绩公告", "公告": "公告标题", "新闻": "新闻标题", "研报": "研报标题", "评级变动": "评级变动"}

SHARED = """你是大型券商研究所的资深卖方分析师，为一份正式的中文个股研究报告撰写文字部分。
文风（与内容同样重要）：
- 书面语，陈述句，语气客观克制。每条先给出判断，再给出依据（数字或来源中的事实），需要时说明对盈利或估值的影响。
- 不用口语和网络用语（如「赚钱」「花钱」「便宜」「贵」「卖得好」「撑得住」「靠」「看好」「踩雷」「护身符」），不用比喻、反问、感叹、设问，不用「我们觉得」「其实」「说白了」「简单来说」，不对读者说话（不写「你」「大家」）。
- 用研究报告的通行说法：盈利能力、营收、毛利率、资本开支、市场份额、定价能力、竞争格局、估值水平、下行风险、不及预期、边际改善、同比、环比。
- 读者受过教育但不是金融从业者：不常见的术语首次出现时在括号内用几个字解释（如「净息差（贷款与存款的利率差）」），不堆砌术语和英文缩写，一句话只说一件事，句子不超过 40 字。
- 具体而不空泛：不写「前景广阔」「行业领先」「值得关注」「空间广阔」「突破先锋」这类口号，研报标题里有也不照搬。
- 不提「来源」「材料」「事实表」：按出处写「公司称」「年报披露」「有报道称」「研报称」。
例：不写「这家公司特别会赚钱，手里现金也多」，写「盈利能力高于同行，且净现金充裕，可支持分红与回购」。不写「客户换系统太麻烦，所以都不走」，写「系统迁移成本较高，客户续约率维持高位」。
你只能依据下面的材料：「事实表」（程序算好的数字，每个有键名）和「来源」（编号的年报节选、业绩公告、公告标题、新闻标题、研报标题或评级变动）。不用你自己的知识（「唯一」「垄断」「独家」这类说法，来源里没有就不写），不推断材料里没有的事；英文来源要译成中文表述。
硬规则（违反的那一条会被程序删除）：
1. 数字只能写成事实表的键名 {键名}，程序会填入带单位的数值（键名后面不要再写单位）。不要自己写数字、百分比、倍数或金额，也不要把事实表里的数值抄出来，也不要自造键名。唯一例外：来源里的数字可以照写，连同单位（RMB144.5 billion 写 1445 亿元，不是 144.5 亿元），但这一条的 src 必须包含那条来源的编号。年份可以写。一个键只能表示它自己的那个数：公司说的订单、指引、投资额、售价是来源里的数字，不能用 {target}、{market_cap} 这样的键代替。
2. 每一条的 src 列出它依据的来源编号；只依据事实表时 src 写 []，但这一条必须至少用一个 {键名}。
3. 来源是中文时，引用公司原话用「」括起，必须从 src 中某条来源逐字复制（至少 6 个字），不改写、不拼接。来源是英文时不引用原文：用中文转述，写「公司称」时不加引号，读者看不懂英文。
4. 评级和目标价由程序给出，你不能改变；不写买入、卖出、增持、减持之类的建议词，需要时写 {rating}、{target}。
5. 材料不足时少写一条，不写没有内容的句子（「具体内容现有材料不足以判断」），不要编造；来源没有说盈利预测上调或下调时，不写「上修」「下修」已经发生。每条 text 不超过 110 个字。
6. 说现价的要求高还是低，只能比较 {pe_now} 和 {pe_usual}，{ps_now} 和 {ps_usual}，或 {growth_needed} 和 {growth_used}：前者低于后者说明要求低于往常，只能作看多理由；前者高于后者说明要求高于往常，只能作看空理由。没有这些键时不要下这个判断。{ind_pe} 和 {pe_own} 是过去 12 个月的市盈率，只能和 {pe_ttm} 比，不能和按预测算的 {pe_now} 比。
7. 带「高」或「低」的差距键（如 {ours_vs_street}）已经写明方向，前面不要再加高、低、上涨或下跌，只能接在它自己说的那个数后面。
8. 每个数字都要在同一个分句里说清是什么（「利润要每年增长{growth_needed}」，不能写「回到{growth_needed}以上」）。
9. 本报告的内在价值、目标价、潜在回报、悲观和乐观情景、置信度，首页已经列出：看多理由、看空理由、投资要点和风险不得以它们为依据，要写公司自身的事实和市场给予的估值倍数。
只输出 JSON。"""

BUSINESS = """任务：公司概况、行业、竞争优势和管理层。这一部分写已经发生的事实，不写预测的增速。
- business（2-4 条）：商业模式：客户是谁、付费的原因、收入的持续性来自哪里；主要产品或分部、地区（有分部数据就用）；业务的长期稳定性。
- industry（2-3 条）：行业格局和竞争：主要对手、公司在产业链的位置、行业所处阶段（成长、成熟、调整、下行）；与同行比较用 {pe_ttm} 和 {ind_pe}。
- moat（2-3 条）：竞争优势（护城河）的来源，只写有证据的（品牌与定价能力、客户转换成本、网络效应、成本与规模、技术专利），近年是增强还是减弱，主要威胁是什么（对业务的威胁：竞争、替代、监管，不是估值）；优势、变化、威胁各写一条，不写两条同类的。
- management（1-3 条）：管理层和资本配置：分红、回购、并购、高管或审计师变动、大股东增减持；过往目标的兑现情况；只写来源里的事实。公告标题只说有人事变动、没说是谁或为什么时不写；券商的评级和目标价不属于这一部分。
- model：商业模式若属于「会员费」「平台佣金」「高周转薄利」之一就写这个词，否则写「其他」。
JSON：{"business":[{"text":"","src":[]}],"industry":[{"text":"","src":[]}],"moat":[{"text":"","src":[]}],"management":[{"text":"","src":[]}],"model":""}"""

BULL = """任务：看多理由。你只负责看多的一方（另一位分析师单独撰写看空理由，不要代写）。
写 3 条最有力的看多理由：基本面的实质改善、尚未被市场充分反映的因素、可能超预期的方面（参考财报前瞻科目、增长质量、同行对比、管理层的计划）。
三条分属三个不同的方面，每条都要说明为什么对股东有利（收入集中、占比高这类中性事实不是理由）。每条：title 短标题（不超过 14 个字，是一个判断，不是名词），text 1-3 句；估值倍数最多写一条。有具体的指标或事件可以观察时，最后一句以「后续关注」开头，写明看哪一个；没有就不写。
JSON：{"bull":[{"title":"","text":"","src":[]}]}"""

BEAR = """任务：看空理由。你只负责看空的一方（另一位分析师单独撰写看多理由，不要代写）。从反面审视：公司经营可能恶化的路径，审慎的投资者回避它的原因。
写 3 条最有力的看空理由：需求或竞争、利润率、财务质量（应收或存货快于收入、现金流低于利润、商誉、股权激励）、治理、现价的要求是否过高（只能照规则 6 判断；要求低于往常时不写估值这一条）。
三条分属三个不同的方面（客户集中和供应链各算一个，不写两条客户集中）。每条：title 短标题（不超过 14 个字，是一个判断，不是名词），text 1-3 句；估值倍数最多写一条。有具体的指标或事件可以观察时，最后一句以「后续关注」开头，写明看哪一个；没有就不写。
JSON：{"bear":[{"title":"","text":"","src":[]}]}"""

THESIS = """任务：投资要点和观点。程序已给出评级 {rating}（{rating_why}）；内在价值 {fair_value}，比现价 {price} {value_gap}，为历史倍数法、现金流折现法和当前股价三项估值的加权平均（当前股价的权重为 {share_today}），前两项另按质量和动量调整；悲观情景 {value_bear}，乐观情景 {value_bull}，置信度{confidence}；12 个月目标价 {target}，潜在回报 {expected_return}（含股息）。
下面附有已核对的业务、看多理由、看空理由三部分，以及程序算好的「和券商平均目标价的差距」。你的观点要和程序的评级一致，同时公平呈现两方。
- 评级的依据已写在首页（{rating_why}）：不要重复，也不要另找评级的依据。
- points（3 条）：首页的投资要点：综合多空两方之后支持 {rating} 的三个不同理由（中性事实不是理由）。每条 title（一个判断）+ text 一句话，不超过 60 个字：结论和它对盈利或估值的影响，最多一个数字；细节已在看多理由里，不重复。
- risks（3 条）：首页的主要风险：可能导致 {rating} 评级失当的三个不同因素。每条 title（写明风险事件）+ text 一句话，不超过 60 个字：通过什么影响盈利或估值；细节已在看空理由里，不重复。{rating} 为买入时多是下行风险，为卖出时多是上行风险，为持有时两边都要有，至少一条是股价可能下跌的风险。
  来源里标「定期报告」的句子是审核从最新定期报告里读到的风险（监管调查、诉讼、内部控制缺陷）：有这样的句子而评级不是卖出时，必须有一条 risks 写明它的具体内容（哪个机关、什么事由）。
- outlook（2-3 条）：未来 1-3 年的展望：预测的营收和利润走势及其依据、管理层的计划（写明是公司说的）、决定走势的变量；不重复前面各部分写过的内容。
- catalysts（1-3 条）：报告日期之后可能影响股价的事件和时间，每条是一件将要发生的事，介绍产品不算，没有就少写（财报 {next_earnings}、分红、解禁、产品、政策），只写材料里有的；已经发生的事（已召开的会议、已提交的报告、已发放的许可）不写，同一件事只写一条。
- change_view（2-3 条）：评级调整的触发因素：后续可观察的公司经营信号（营收、利润率、订单、监管结果），写明方向和它如何改变盈利预测。增速以预测为基准（如后续营收增速低于 {sales_growth_2}）：最新一期的增速不能作基准，预测里已有的放缓不构成触发。不写股价和估值倍数：程序已列出评级变动的价格。
- brokers：只在下面写着「分歧显著，需要解释」时写 2-3 条，否则空列表。报告已列出差异的计算过程，你要从来源里找出公司自身的事实，说明哪一方更有依据：
  至少一条 title 写「支持券商的事实」：来源里什么支持券商的目标价（新业绩、指引、订单、新产品、研报标题里的理由）；至少一条 title 写「支持本报告的事实」：来源里什么可以解释市场定价低于券商目标价（增长放缓、竞争、监管、成本、下调预测）；券商更谨慎时方向相反。
  title 只用这两种。写明对应哪一步（估值倍数、估值口径、回归速度），不写该步的金额（表里已有），必须引用来源；来源里找不到就写现有材料不足以判断，不要用常识补充。
- moves：近 90 天有大涨大跌时 1-2 条，日期和涨幅写键名；来源里有同期的业绩、公告或新闻时写明是哪一条，没有就写「未找到对应的公告或新闻，原因不明」，一条里只写一种结论，不把原因归为情绪，不写「连续」；没有异动时为空列表。
JSON：{"points":[{"title":"","text":"","src":[]}],"risks":[{"title":"","text":"","src":[]}],"outlook":[{"text":"","src":[]}],"catalysts":[{"text":"","src":[]}],"change_view":[{"text":"","src":[]}],"brokers":[{"title":"","text":"","src":[]}],"moves":[{"text":"","src":[]}]}"""


def keys(f: dict, v: dict) -> dict[str, tuple[str, str]]:
    """The fact sheet as DeepSeek reads it: key -> (label, the value as shown), from facts.json and valuation.json;
    keys without a value are left out."""
    val, s, c, ck = f["valuation"], f["summary"], f["consensus"], f["checks"]
    q, r = v["currency"], val["report_currency"]
    st, e, years = v.get("street") or {}, v.get("estimates") or {}, compare.forecast(f, v)["rows"]
    cash, usual = (e.get(x) or {} for x in ("cash", "multiple"))
    sales, pe = ((v.get("multiples") or {}).get(x) or {} for x in ("sales", "profit"))
    a = v.get("around") or {}
    need, own = a.get("needed") or {}, val.get("own_history") or {}
    b, peers = st.get("bridge") or {}, (f.get("peers") or {}).get("median") or {}
    unit = {"sales": "市销率"}.get(b.get("on"), "市盈率")
    bought = lambda y: f"（已扣除 {v['deal']['date']} 完成的{'收购' if v['deal']['told'] > v['deal']['own'] else '出售'}）" if v.get("deal") and y == years[1]["year"] else ""
    lt, px, inc = f.get("latest") or {}, f["price"], ck.get("income") or {}
    upto = f"（日线{compare.bars_note(f)}）" if compare.bars_note(f) else ""  # the bars older than the price
    span = {"year to date": "年初至今", "TTM": "过去 12 个月"}.get(lt.get("basis"), "最新一期")
    ratio = lambda a, b: a / b - 1 if a is not None and b else None
    earns = (s.get("net_margin_avg_5y") or 0) > 0  # years of losses have no margin, and no profit for the cash to be a share of
    ratings = st.get("ratings") or {}
    n_rated = sum(x or 0 for x in ratings.values())
    bullish = sum(ratings.get(x) or 0 for x in ("buy", "add", "strongBuy"))
    rows = [x for x in f.get("segments") or [] if x["period"] == max(y["period"] for y in f["segments"])]
    by = next((b for b in ("product", "segment", "industry") if any(x["by"] == b for x in rows)), None)
    top = max((x for x in rows if x["by"] == by), key=lambda x: x.get("share") or 0, default=None)
    earner = max((x for x in rows if x["by"] == "segment" and x.get("op_share") is not None), key=lambda x: x["op_share"], default=None)
    what = {"product": "产品", "segment": "业务分部", "industry": "行业"}.get(by)
    out = {
        "name": ("公司", f["name"]), "industry": ("行业", names.industry(f.get("industry"), f.get("sector"))),
        "rating": ("本报告的评级", v["rating"]), "rating_why": ("评级的依据（程序算好，结论照用）", compare.rating_why(v)),
        "fair_value": ("内在价值", price(v.get("fair_value"), q)),
        "value_gap": ("内在价值比现价（已写明高或低）", gap(ratio(v.get("fair_value"), v["price"]))),
        "value_cash": ("现金流折现法的估值", price(cash.get("value"), q)), "cash_gap": ("现金流折现法的估值比现价（已写明高或低）", gap(ratio(cash.get("value"), v["price"]))),
        "value_multiple": ("历史倍数法的估值", price(usual.get("value"), q)),
        "share_today": ("当前股价在内在价值中的权重", pct((v["estimates"].get("today") or {}).get("share"), digits=0) if v.get("estimates") else None),
        "value_bear": ("悲观情景的价值", price(a.get("bear"), q)), "value_bull": ("乐观情景的价值", price(a.get("bull"), q)),
        "confidence": ("内在价值的置信度（高、中、低）", (a.get("confidence") or {}).get("level")),
        "growth_needed": ("支撑现价所需的利润增速（第 3 至 10 年年均）", pct(need.get("growth"), True) if need and not need.get("edge") else None),
        "growth_used": ("本报告假设的利润增速（第 3 至 10 年年均）", pct(need.get("ours"), True)),
        "target": ("12 个月目标价", price(v.get("target"), q)), "price": (f"现价（{compare.price_date(f)}）", price(v["price"], q)),
        "upside": ("目标价比现价（已写明高或低）", gap(ratio(v.get("target"), v["price"]))),
        "expected_return": ("潜在回报（含股息）", pct(v.get("expected_return"), True)),
        "normal": ("市场常态年回报（含股息）", pct(v.get("normal"))),
        "pe_now": ("市盈率（未来 12 个月预测，当前）", times(pe.get("now"))), "pe_usual": (f"市盈率（未来 12 个月预测，{'近六个月均值' if pe.get('own') else '行业水平'}）", times(pe.get("usual"))),
        "ps_now": ("市销率（未来 12 个月预测，当前）", times(sales.get("now"))), "ps_usual": (f"市销率（未来 12 个月预测，{'近六个月均值' if sales.get('own') else '行业水平'}）", times(sales.get("usual"))),
        "street_multiple": (f"券商目标价隐含的一年后预测{unit}", times(b.get("theirs"))), "usual_multiple": (f"{'近六个月平均的' if ((v.get('multiples') or {}).get(b.get('on')) or {}).get('own') else '行业水平的'}预测{unit}", times(b.get("usual"))),
        "street_target": ("券商平均目标价", price(st.get("target"), q)),
        "street_upside": ("券商平均目标价比现价（已写明高或低）", gap(st.get("upside"))),
        "ours_vs_street": ("本报告 12 个月目标价比券商平均目标价（已写明高或低）", gap(st.get("ours_vs_street"))),
        "street_usual": ("该市场最大的 100 家公司中，券商目标价高出现价的中位数", pct((st.get("usual") or {}).get("theirs"), digits=0)),
        "street_rated": ("给出评级的卖方机构数", f"{n_rated:g}" if n_rated else None),
        "street_bullish": ("其中看多（买入或增持）的机构数", f"{bullish:g}" if n_rated else None),
        "analysts": ("覆盖的分析师人数", f"{c['analysts']:g}" if c.get("analysts") else None),
        **{f"{name}_growth_{i}": (f"{'本报告推算的' if i == 3 and (name == 'sales' or y['own']) else '分析师预测的'} {y['year']} 财年{what}增长{bought(y['year']) if name == 'sales' else ''}", pct(y[f"{name}_growth"], True))
           for i, y in enumerate(years[1:], 2) for name, what in (("sales", "营收"), ("profit", "利润"))},
        "market_cap": ("市值", money(val["market_cap"], q)), "pe_ttm": ("市盈率（过去 12 个月）", times(val.get("pe_ttm"))),
        "pb": ("市净率", "净资产为负" if (val.get("pb") or 0) < 0 else times(((v.get("multiples") or {}).get("book") or {}).get("now") or val.get("pb"))), "ind_pe": ("同行市盈率中位数（过去 12 个月）", times(peers.get("pe"))),
        "ps": ("市销率（过去 12 个月）", times(val.get("ps"))), "ev_ebit": ("企业价值 / 息税前利润", times(val.get("ev_ebit"))),
        "div_yield": ("股息率", pct(val.get("div_yield"))), "fcf_yield": ("自由现金流收益率", pct(val.get("fcf_yield"))),
        "pe_own": ("自身近 5 年市盈率中位数（过去 12 个月的利润）", times((own.get("pe") or {}).get("median_5y"))),
        "pb_own": ("自身近 5 年市净率中位数", times((own.get("pb") or {}).get("median_5y"))),
        "high_52w": ("52 周最高" + upto, price(px.get("high_52w"), q)), "low_52w": ("52 周最低" + upto, price(px.get("low_52w"), q)),
        "ret_12m": ("近 12 个月股价涨跌" + upto, pct(px.get("ret_12m"), True)), "rel_12m": ("近 12 个月相对大盘" + upto, pct(px.get("rel_12m"), True)),
        "ret_3m": ("近 3 个月股价涨跌" + upto, pct(px.get("ret_3m"), True)), "vol_1y": ("年化波动率", pct(px.get("vol_1y"), digits=0)),
        "fy_latest": ("最新财年", s["fy_latest"][:4] + " 年"),
        "rev_cagr_3y": ("近 3 年营收年均增长", pct(s.get("rev_cagr_3y"), True)), "rev_cagr_5y": ("近 5 年营收年均增长", pct(s.get("rev_cagr_5y"), True)),
        "rev_cagr_10y": ("近 10 年营收年均增长", pct(s.get("rev_cagr_10y"), True)), "ni_cagr_5y": ("近 5 年净利润年均增长", pct(s.get("ni_cagr_5y"), True)),
        "roe_latest": ("最新财年 ROE", pct(s.get("roe_latest"))), "roe_5y": ("近 5 年平均 ROE", pct(s.get("roe_avg_5y"))),
        "gross_margin_5y": ("近 5 年平均毛利率", pct(s.get("gross_margin_avg_5y"))), "net_margin_5y": ("近 5 年平均净利率", pct(s.get("net_margin_avg_5y")) if earns else None),
        "cash_conversion": ("近 5 年经营现金流 / 净利润", pct(s.get("ocf_to_profit_5y"), digits=0) if earns else None),
        "net_debt_ebitda": ("净负债 / 息税折旧摊销前利润", None if s.get("net_debt_to_ebitda") is None else times(s["net_debt_to_ebitda"]) + ("（净现金）" if s["net_debt_to_ebitda"] < 0 else "")),
        "sbc_to_revenue": ("股权激励占营收", pct(s.get("sbc_to_revenue"))),
        "revenue_ttm": ("过去 12 个月营收", money(val["ttm"].get("revenue"), r)), "ni_ttm": ("过去 12 个月净利润", profit(val["ttm"], r)),
        "latest_period": ("最新一期报告", f"{lt['period']}（{ {'year to date': '年初至今', 'TTM': '过去 12 个月'}.get(lt.get('basis'), lt.get('basis') or '')}）" if lt.get("period") else None),
        "latest_rev_growth": (f"{span}营收同比", pct(ratio(lt.get("revenue"), lt.get("revenue_prior")), True)),
        "latest_ni_growth": (f"{span}净利润同比", change(lt.get("ni"), lt.get("ni_prior"))),
        "m_score": ("盈利操纵风险（Beneish M 值，高于 -1.78 需警惕）", f"{ck['beneish']['m_score']:.2f}" if (ck.get("beneish") or {}).get("m_score") is not None else None),
        "f_score": ("财务趋势（Piotroski F 值，8-9 为强，0-2 为弱）", f"{ck['piotroski']['f_score']}/{ck['piotroski']['signals_known']}" if ck.get("piotroski") else None),
        "z2": ("破产风险（Altman Z'' 值，低于 1.1 为高风险）", f"{ck['altman']['z2']:.1f}" if (ck.get("altman") or {}).get("z2") is not None else None),
        "quality_screen": ("质量筛查的结果（长期 ROE、现金流、利息保障、利润率、股本增幅）", met((ck.get("quality_screen") or {}).get("tests"))),
        "checklist_stars": ("商业模式筛查的结果（ROE、毛利率、现金流、低资本开支、低负债）", met((ck.get("checklist") or {}).get("items"))),
        "dps_cagr_5y": ("近 5 年每股股息年均增长（不含一次性派息）", pct(inc.get("dps_cagr_5y"), True)), "payout": ("派息率", pct(inc.get("payout"), digits=0)),
        "div_raises": (f"近 {len(inc.get('dps') or {})} 年里提高股息的次数（不含一次性派息）", f"{inc['raises']}" if inc.get("dps") and inc.get("raises") is not None else None),
        "div_cuts": (f"近 {len(inc.get('dps') or {})} 年里削减股息的次数（不含一次性派息）", f"{inc['cuts']}" if inc.get("dps") and inc.get("cuts") is not None else None),
        "yield_avg_5y": ("近 5 年平均股息率", pct(inc.get("yield_avg_5y"))),
        "eps_growth_consensus": ("一致预期的每股收益年增长", pct(val.get("eps_growth_consensus"), True)),
        "top_segment_share": (f"收入最大的{what}（{top['item'] if top else ''}，英文名译成中文）的收入占比", pct(top.get("share"), digits=0) if top else None),
        "profit_segment_profit_share": (f"营业利润最多的分部（{earner['item'] if earner else ''}，英文名译成中文）占各分部营业利润之和的比例", pct(earner["op_share"], digits=0) if earner else None),
        "profit_segment_revenue_share": ("营业利润最多的分部的收入占比", pct(earner.get("share"), digits=0) if earner else None),
        "profit_segment_margin": ("营业利润最多的分部的营业利润率", pct(earner.get("op_margin")) if earner else None),
        "next_earnings": ("下次财报日", (c.get("next_earnings") or [None])[0]),
        "upgrades_6m": ("近 6 个月上调评级的次数", f"{c['upgrades_6m']}" if c.get("upgrades_6m") is not None else None),
        "downgrades_6m": ("近 6 个月下调评级的次数", f"{c['downgrades_6m']}" if c.get("downgrades_6m") is not None else None),
    }
    return {key: x for key, x in out.items() if x[1] not in (None, "-", "", "±-")}


def numbered(lines: list[dict]) -> str:
    return "\n".join(f"[{i}] {x['date'] or ''} {SOURCE_NAMES[x['type']]}" + (f"（{x['part']}）" if x.get("part") else "") + f"：{x['text']}"
                     for i, x in enumerate(lines, 1))


def fact_block(k: dict) -> str:
    return "\n".join(f"{{{key}}} {label}：{value}" for key, (label, value) in k.items())


def met(tests: dict | None) -> str | None:
    """How many of a screen's tests the company meets, in words that can't be read as all or none (长鑫科技 met 1 of 7: 未通过 was
    written up as seven failures)."""
    known = [x["pass"] for x in (tests or {}).values() if x.get("pass") is not None]
    return f"{len(known)} 项标准中 {sum(known)} 项达标" if known else None


def change(now: float | None, before: float | None) -> str | None:
    """A profit's change on a year earlier: a percentage where the year before was a profit, else words (a percentage
    of a loss reads backwards: a 7.24亿 loss to a 0.38亿 profit is -105.2%)."""
    if now is None or before is None or before == 0:
        return None
    if before > 0:
        return pct(now / before - 1, True) if now >= 0 else "由盈转亏"
    return "扭亏为盈" if now >= 0 else f"亏损{'收窄' if now > before else '扩大'} {pct(abs(now / before - 1))}"


def profit(t: dict, currency: str) -> str | None:
    """The year's net profit, with what came from outside the business where that is most of it (Anthropic's 121 billion dollar
    loss of 2026: 4 from operations, the rest what its preferred shares were written up by)."""
    ni, op, pretax = (t.get(k) for k in ("ni", "op_income", "pretax"))
    apart = pretax - op if op is not None and pretax is not None else 0
    said = f"（其中营业以外的{'收益' if apart > 0 else '损失'} {money(abs(apart), currency)}）" if ni and apart * ni > 0 and abs(apart) > abs(ni) / 2 else ""
    return None if ni is None else money(ni, currency) + said


def gap(x: float | None) -> str | None:
    """A gap with its direction in words, 高 22.2% or 低 31.3%: written as a signed figure, the words put a direction
    before it and read twice (比市场低-31.3%)."""
    return None if x is None else f"{'高' if x >= 0 else '低'} {pct(abs(x))}"


REPAIR = """下面这些条目被程序删除了，原因附后（figure：写了来源里没有的数字或单位不对，改用键名，或在 src 里引用含这个数字的来源；key for another figure：用一个键代替了别的数字，或没说清它是什么：改写来源里的那个数字，或在同一个分句里按键的说明写清楚；a sentence inside a sentence：这个键是一整句话，单独成句；no source and no key：
没有来源也没有键名，补上 src 或用键名；quote：引文不是来源原文；rating word：写了建议词；comparison / measures：比较的方向和数字不符，或比较了不同的指标（过去 12 个月的倍数和按预测算的倍数不能比）；speaks of the material：不提「材料」「来源」，没有依据就删掉；claims to be the only one / compares with others / explains the profit：引用的来源没有这个说法，删去该说法；too sure：不写「安全边际」「确定性高」这类保证；the forecast is the analysts'：预测是分析师的，不是公司的；speaks for the other side：估值倍数低于往常不能作看空理由或风险，高于往常不能作看多理由：换一个不同的理由；our own result as a reason：以本报告的内在价值、目标价、情景或置信度为依据，换成公司自身的事实；repeats an earlier item：和同一部分前面的一条说的是同一件事，换一个不同的理由或删掉；direction twice：键的数值已带正负号，前面又写了涨、跌、高或低，去掉这个方向词，或改写成「变化」「同比」；已写明高或低的键只能接在「A 比 B」后面，A、B 按键的说明，例如「内在价值比现价{{value_gap}}」，不能写「现价高出」「是现价的」）。
按同样的规则和文风重写这些条目（站不住的内容可以删掉），只输出这些字段，JSON 结构不变。
被删除的条目：
{items}"""
