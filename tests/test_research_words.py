"""The words' checks (AGENTS.md rule 2), the annual report's section cutting
on small samples, and the end-to-end dry run of one report from saved data with DeepSeek mocked."""

import json
import shutil
from pathlib import Path

import pytest

from stockreport import research
from stockreport.render import html_to_pdf
from stockreport.research import prompts, proofread, report, texts, words

DATA = Path(__file__).parent / "data" / "research_report"
K = {"rating": ("我们的评级", "持有"), "rev_cagr_5y": ("近 5 年营收年均增长", "+11.9%"), "pe_ttm": ("市盈率", "22.1倍"),
     "pb": ("市净率", "0.8倍"), "pe_peers": ("同行市盈率中位数", "21.5倍")}
LINES = [{"type": "年报", "date": "2026-04-17", "text": "公司营收增长15.3%，C919 订单饱满。"},
         {"type": "新闻", "date": "2026-11-01", "text": "某公司：维持高分红政策不变"},
         {"type": "年报", "date": "2026-02-01", "text": "We expect demand to stay strong next year."}]


@pytest.mark.parametrize("text, src, why", [
    ("营收增长{rev_cagr_5y}，估值{pe_ttm}", [], None),  # figures as keys
    ("近5年营收增长{rev_cagr_5y}", [], None),  # a horizon the keys' labels use
    ("营收增长11.9%", [], "figure"),  # a key's value written out
    ("营收增长15.3%，C919 订单饱满", [1], None),  # figures in the source it cites
    ("营收增长15%", [1], "figure"),  # rounded: not the source's figure
    ("营收增长15.3%", [2], "figure"),  # in a source it doesn't cite
    ("「维持高分红政策不变」", [2], None),
    ("「维持高分红政策大幅提高」", [2], "quote"),
    ("{brand_value}", [], "unknown key"),
    ("建议买入", [1], "rating word"),  # a rating other than code's
    ("维持持有的看法", [1], None),
    ("2025 年营收增长{rev_cagr_5y}", [], None),  # a year in the material
    ("2031 年营收翻三倍", [1], "figure"),
    ("行业竞争加剧", [], "no source"),
    ("营收增长十五%", [1], "figure"), ("营收将增长三分之一", [1], "figure"), ("利润翻番", [1], "figure"),
    ("增长约十五", [1], "figure"), ("营收接近一半来自海外", [1], "figure"), ("一体化程度高，两大品牌领先", [1], None),
    ("市盈率{pe_ttm}高于同行{pe_peers}", [], None),
    ("市盈率{pe_ttm}低于同行{pe_peers}", [], "contradicts"),
    ("市盈率{pe_ttm}，低于同行{pe_peers}", [], "contradicts"),  # the comparison after a comma
    ("市净率{pb}低于市盈率{pe_ttm}", [], "different measures"),
    ("公司称「we expect demand to stay strong next year」", [3], "English quote"),
])
def test_check(text, src, why):
    got = proofread.check(text, src, K, LINES, {"2025"})
    assert (got is None) if why is None else (got is not None and why in got)


def test_fill_drops_a_unit_written_after_a_key():
    assert proofread.fill("增长{rev_cagr_5y}%，市盈率{pe_ttm}倍", K) == "增长11.9%，市盈率22.1倍"
    assert proofread.fill("共{x}看多", {"x": ("", "42 家中 39 家看多")}) == "共42 家中 39 家看多"


CN = """第二节 公司简介和主要财务指标 ......5
第三节 管理层讨论与分析 ......8
第四节 公司治理 ......23
第三节 管理层讨论与分析
一、报告期内公司从事的业务情况
公司主要业务是茅台酒及系列酒的生产与销售。
√适用 □不适用
二、报告期内核心竞争力分析
公司拥有品质、品牌、工艺组成的核心竞争力。
三、公司关于公司未来发展的讨论与分析
(一)行业格局和趋势
行业进入调整期。
(二)可能面对的风险
一是宏观经济风险；二是安全风险。
第四节 公司治理
一、公司治理相关情况说明"""

US = """Item 1. Business 3
Item 1A. Risk Factors 9
Item 7. Management's Discussion 20
Item 1. Business
The Company designs, manufactures and markets smartphones and personal computers.
Item 1A. Risk Factors
The Company's business can be affected by economic conditions.
""" + "Long paragraph explaining the risk in detail and at length. " * 10 + """
Item 2. Properties
The Company's headquarters are in Cupertino.
Item 7. Management's Discussion and Analysis
Net sales grew because of iPhone and Services.
Item 8. Financial Statements"""

HK = "\n".join(["CONTENTS", " 4 CHAIRMAN’S STATEMENT", " 7 MANAGEMENT DISCUSSION AND ANALYSIS", "Chairman’s Statement",
                "We sustained healthy growth in 2025.", "BUSINESS REVIEW AND OUTLOOK", "AI improved our ad targeting.",
                "Management Discussion and Analysis", "Revenues grew on games and ads."]
               + [x for i in range(4) for x in ("Management Discussion and Analysis", "Revenues 751,766 660,257", f"Marketing services rose in part {'ABCD'[i]}.")]
               + ["Five Year Plan, with GDP surpassing a record level, and growth was steady.", "Directors’ Report",
                  "The directors present their report."])


def test_cut_cn_takes_the_mdna_topics_not_the_contents():
    got = texts.cut_cn(CN)
    assert got["business"].endswith("茅台酒及系列酒的生产与销售。") and "适用" not in got["business"]
    assert "核心竞争力" in got["moat"] and "宏观经济风险" in got["risks"] and "公司治理" not in got["outlook"]


def test_cut_us_takes_each_item_body_and_the_risk_headings():
    got = texts.cut_us(US, "10-K 2026-11-03")
    assert got["business"].startswith("The Company designs") and "Cupertino" not in got["business"]
    assert got["risks"] == "The Company's business can be affected by economic conditions."
    assert got["mdna"] == "Net sales grew because of iPhone and Services."


def test_cut_hk_keeps_a_heading_repeated_as_page_header_and_stops_at_the_next_section():
    got = texts.cut_hk(HK)
    assert got["chairman"].startswith("We sustained") and "Revenues grew" not in got["chairman"]
    assert "rose in part D." in got["mdna"] and "Five Year Plan" in got["mdna"] and "directors present" not in got["mdna"]
    assert "Discussion and Analysis" not in got["mdna"] and "751,766" not in got["mdna"]  # page headers, table rows
    assert got["outlook"].startswith("AI improved")


def test_report_from_saved_data(tmp_path, monkeypatch):
    """End-to-end dry run: 贵州茅台's saved fact sheet, valuation and prices (2026-11-09), DeepSeek mocked; the words are
    checked and filled, the PDF renders and the text summary fits WeChat's 4,000 bytes."""
    home = tmp_path / "research" / "cn" / "600519"
    shutil.copytree(DATA / "600519", home)
    monkeypatch.setattr(research, "ROOT", tmp_path / "research")
    monkeypatch.setattr(report, "REPORTS", tmp_path / "reports")
    f, v = (json.loads((home / n).read_text()) for n in ("facts.json", "valuation.json"))
    lines = [{"type": "年报", "part": "主要业务", "date": "2026-04-17", "doc": "贵州茅台2025年年度报告",
              "text": "公司主要业务是茅台酒及系列酒的生产与销售。"},
             {"type": "新闻", "date": "2026-11-03", "text": "茅台品牌价值达583.80亿美元，蝉联全球烈酒品牌第一"}]
    item = lambda text, src=(1,), title="": {"title": title, "text": text, "src": list(src)}
    answers = {
        prompts.BUSINESS: {"business": [item("主要业务是茅台酒及系列酒的生产与销售"), item("行业龙头地位稳固", [])], "industry": [],
                         "moat": [item("品牌价值达583.80亿美元", [2])], "management": [], "model": "其他"},
        prompts.BULL: {"bull": [item("近5年营收年均增长{rev_cagr_5y}", [], "成长稳健")]},
        prompts.BEAR: {"bear": [item("市盈率{pe_ttm}，高于同行中位数{ind_pe}", [], "估值不低")]},
        prompts.THESIS: {"points": [item("护城河来自品牌", [2], "品牌")], "risks": [item("需求疲软，营收增长放缓到 3%", [1], "需求")],
                       "outlook": [], "catalysts": [], "change_view": [], "moves": [],
                       "brokers": [item("新闻称该品牌蝉联全球烈酒榜首，对应估值倍数一步", [2], "支持券商的事实")]}}

    class Fake:
        def __init__(self, model):
            self.calls = []

        def ask(self, system, user):
            return next(a for task, a in answers.items() if task in user)

        def cost(self):
            return {"model": "mock", "calls": 4}

    monkeypatch.setattr(words, "Client", Fake)
    v["street"] |= {"bridge": {"on": "profit", "theirs": 25.0, "usual": 19.0, "now": 20.0, "ahead": 70.0, "said": 72.0, "coming": 66.0,
                               "steps": {"forecast": -50.0, "multiple": -370.0, "value": 10.0, "pace": 20.0}}}
    v["street"] |= {"target": 1768.42, "upside": 0.217, "ours_vs_street": -0.22, "few": None, "beyond": 0.25}
    (home / "valuation.json").write_text(json.dumps(v, ensure_ascii=False))
    w = words.write(f, v, lines)
    assert w["status"] == "done" and w["moat"][0]["text"] == "品牌价值达 583.80亿美元"
    # the fake answers the repair round as the first, so its rewrite repeats a kept item: dropped too (2026-12-04)
    assert [d["why"] for d in w["dropped"]] == ["no source and no key", "repeats an earlier item", "figure not in a cited source: 3"]
    assert w["bear"][0]["text"].startswith("市盈率 22.1倍")
    doc = {"code": "600519", "market": "cn", "name": f["name"], "date": "2026-11-09", "lines": lines, "words": w,
           "sections": {"doc": "贵州茅台2025年年度报告", "date": "2026-04-17", "note": None, "parts": ["business"]},
           "review": {"findings": []}, "timings": {}}
    (home / "report.json").write_text(json.dumps(doc, ensure_ascii=False))
    pages = []
    monkeypatch.setattr(report, "html_to_pdf", lambda page, out: pages.append(page.read_text()) or html_to_pdf(page, out))
    pdf = report.render("cn", "600519")
    assert pdf.exists() and pdf.stat().st_size > 20_000
    for part in ("第一步：由现价推导内在价值", "第二步：由内在价值推导 12 个月目标价", "与券商平均目标价的差异", "支持券商的事实", "同行评分", "第 10 年", "敏感性分析：现金流折现值", "现价隐含的预期", "情景分析与置信度", "内在价值（悲观至乐观）"):
        assert part in pages[0], part  # how the one value arises and what stands around it
    assert "[2]" not in pages[0] and "文字依据" in pages[0]  # one line on what the words rest on, no list of references
    assert "<b>内在价值</b>" in pages[0] and "三项估值的加权平均" in pages[0] and "<h2>估值与目标价</h2>" in pages[0]  # the tags are tags, not text
    (home / "valuation.json").write_text(json.dumps(v | {"target": None}, ensure_ascii=False))
    report.render("cn", "600519")  # no 12-month target (an asset holder's case): the value is still shown
    assert "<h2>估值与目标价</h2>" in pages[1]
    (home / "valuation.json").write_text(json.dumps(v | {"fair_value": None, "target": None}, ensure_ascii=False))
    report.render("cn", "600519")  # without an intrinsic value nothing is forecast or valued: no empty page
    assert "<h2>估值与目标价</h2>" not in pages[2]
    (home / "valuation.json").write_text(json.dumps(v, ensure_ascii=False))
    text = report.summary(f, v, doc)
    assert len(text.encode("utf-8")) <= 4000 and f"评级：{v['rating']}" in text and "护城河来自品牌" in text
    assert text.endswith("不构成投资建议。")  # the disclaimer is never the line cut (2026-12-04: 00700's text lost it)
    long = doc | {"words": w | {"points": [{"title": f"要点{i}", "text": "品牌和渠道" * 30, "src": []} for i in range(40)]}}
    cut = report.summary(f, v, long)
    assert len(cut.encode("utf-8")) <= 4000 and "已截断" in cut and cut.endswith("不构成投资建议。")


@pytest.mark.parametrize("now, before, said", [(100.0, 80.0, "+25.0%"), (37.7, -723.5, "扭亏为盈"), (-50.0, -100.0, "亏损收窄 50.0%"),
                                               (-150.0, -100.0, "亏损扩大 50.0%"), (-10.0, 100.0, "由盈转亏"), (5.0, 0.0, None)])
def test_a_profits_change_on_a_loss_is_said_in_words(now, before, said):
    # 688795 on the live test of 2026-12-04: a 7.24亿 loss to a 0.38亿 profit over nine months read as -105.2%
    assert prompts.change(now, before) == said


def test_a_point_that_repeats_an_earlier_one_is_dropped():
    lines = [{"type": "年报", "text": "公司依靠数据中心芯片和软件生态获得定价权"}]
    item = lambda title, text: {"title": title, "text": text, "src": [1]}
    log = []
    got = proofread.verify({"points": [item("生态护城河", "数据中心芯片和软件生态带来定价权"), item("软件生态", "数据中心芯片和软件生态带来定价权，难以替代"),
                                   item("客户粘性", "大客户长期合作")]}, {}, lines, set(), log)
    assert [x["title"] for x in got["points"]] == ["生态护城河", "客户粘性"] and log[0]["why"] == "repeats an earlier item"
    assert not proofread.alike("数据中心芯片带来定价权", "大客户长期合作，续约率高")
    copied = proofread.verify({"outlook": [item("", "数据中心芯片和软件生态带来定价权")]}, {}, lines, set(), log, ["软件生态 数据中心芯片和软件生态带来定价权"])
    assert copied["outlook"] == [] and log[-1]["why"] == "repeats an earlier item"  # NVIDIA, 2026-12-27: its outlook was a bull point again


def test_a_low_multiple_is_no_reason_against_the_company():
    k = {"rating": ("", "持有"), "pe_now": ("预测市盈率", "10.8倍"), "pe_usual": ("预测市盈率，近六个月均值", "12.0倍")}  # 腾讯
    said = "预测市盈率{pe_now}低于近六个月均值{pe_usual}"
    assert [bool(proofread.other_side(x, said, k)) for x in ("bull", "bear", "points", "risks", "outlook")] == [False, True, False, True, False]
    assert proofread.check("近五年平均毛利率{毛利率_5y}", [], k, [], set()) == "unknown key {毛利率_5y"  # 长鑫科技: shown as it stands


def test_claims_the_figures_or_sources_dont_bear_out_are_dropped():
    lines = [{"type": "年报", "date": "2026-03-18", "text": "毛利率由53%升至56%"}, {"type": "年报", "date": "2026-03-18", "text": "广告加载率低于同业"}]
    k = {"latest_ni_growth": ("年初至今净利润同比", "+6.7%"), "latest_rev_growth": ("年初至今营收同比", "+9.2%"),
         "profit_growth_2": ("2028 财年利润增长", "9.2%"), "sales_growth_2": ("2028 财年营收增长", "7.8%")}
    assert proofread.check("毛利率升至56%，利润增速快于营收", [1], k, lines, set())  # 腾讯: its risks said the opposite
    assert proofread.check("预测营收增长{sales_growth_2}、利润增长{profit_growth_2}，利润增速快于营收", [], k, lines, set()) is None
    assert proofread.check("广告加载率低于同业", [2], k, lines, set()) is None and proofread.check("资本回报高于同行", [1], k, lines, set())
    assert proofread.repeats("bear", {"title": "竞争与安全风险", "raw": "甲"}, {"title": "定价受竞争压制", "raw": "乙"})


def test_one_day_is_one_event_and_our_working_words_stay_out():
    lines = [{"type": "公告", "date": "2026-12-20", "text": "下次财报 2027-01-27"}, {"type": "公告", "date": "2026-10-31", "text": "关于召开第三季度业绩说明会的公告"}]
    k, item = {"next_earnings": ("下次财报日", "2027-01-27"), "net_margin_5y": ("近 5 年平均净利率", "2.8%")}, lambda text, src: {"title": "", "text": text, "src": src}
    log = []
    got = proofread.verify({"catalysts": [item("{next_earnings}发布财报", []), item("2027年1月27日披露季度业绩，关注利润率", [1]), item("第三季度业绩说明会即将召开", [2])]},
                           k, lines, proofread.material_dates(lines, k), log)
    assert len(got["catalysts"]) == 1 and [x["why"] for x in log] == ["repeats an earlier item", "already happened"]  # Microsoft, 长鑫科技
    assert proofread.check("来源称续约率维持稳定", [1], k, lines, set()) and proofread.check("毛利率{net_margin_5y}水平下", [], k, lines, set())  # Costco
    assert proofread.check("净利率仅{net_margin_5y}", [], k, lines, set()) is None


def test_the_words_take_the_reports_own_spacing():
    assert proofread.spaced("近5年ROE为101.5%，现价141.83美元，推出Rubin平台，同比+93.3%（8-K）") == "近 5 年 ROE 为 101.5%，现价 141.83美元，推出 Rubin 平台，同比 +93.3%（8-K）"


def test_an_english_sources_dates_and_halves_are_known():
    # NVIDIA's export limits were dropped from its report (2026-12-27): "April 2025" was not read as 2025年4月
    lines = [{"type": "年报", "date": "2026-02-25", "text": "In April 2025, the USG required a license. More than half of our engineers work on software."}]
    years = proofread.material_dates(lines, {})
    said = lambda text: proofread.check(text, [1], {}, lines, years)
    assert said("2025年4月起出口须申请许可") is None and said("过半工程师从事软件工作") is None
    assert said("2025年5月起出口须申请许可") and said("工程师人数翻倍")


def test_the_rating_s_reason_is_the_codes():
    assert "{rating_why}" in prompts.THESIS and "不要另找评级的依据" in prompts.THESIS


def test_a_gap_is_worded_with_its_direction():
    # 00700 read 比市场低-31.3%: a signed figure after a direction word
    assert prompts.gap(0.222) == "高 22.2%" and prompts.gap(-0.313) == "低 31.3%" and prompts.gap(None) is None


def test_the_prompts_hold_the_new_rules():
    assert "只能比较 {pe_now} 和 {pe_usual}" in prompts.SHARED and "前面不要再加高" in prompts.SHARED
    assert "只能照规则 6 判断" in prompts.BEAR and "三项估值的加权平均" in prompts.THESIS and "不用口语" in prompts.SHARED
    assert "为持有时两边都要有，至少一条是股价可能下跌的风险" in prompts.THESIS


def test_a_rewrite_that_repeats_a_kept_item_is_dropped():
    lines = [{"type": "年报", "text": "公司依靠数据中心芯片和软件生态获得定价权"}]
    item = lambda title, text, src=(1,): {"title": title, "text": text, "src": list(src)}
    first = {"risks": [item("生态被替代", "客户转向自研芯片，数据中心芯片需求下降"), item("无来源", "需求会下降", ())]}
    again = {"risks": [item("自研替代", "客户转向自研芯片，数据中心芯片的需求下降"), item("监管", "出口限制收紧")]}

    class Fake:
        def __init__(self):
            self.n = 0

        def ask(self, system, user):
            self.n += 1
            return first if self.n == 1 else again
    dropped = []
    got = words.ask_checked(Fake(), "任务", "材料", {}, lines, set(), dropped)
    assert [x["title"] for x in got["risks"]] == ["生态被替代", "监管"]
    assert any(d["why"] == "repeats an earlier item" and "自研替代" in d["text"] for d in dropped)


@pytest.mark.parametrize("text, shown, why", [("近12个月股价跌{ret_12m}", "-45.4%", "direction twice"),
                                              ("比市场低{gap_key}", "-31.3%", "direction twice"),
                                              ("营收年增{gap_key}", "-5.0%", "direction twice"),
                                              ("营收年增{gap_key}", "+12.3%", None), ("近期股价涨跌{gap_key}", "-49.1%", None)])
def test_a_direction_word_before_a_signed_figure_is_caught(text, shown, why):
    # 00700 read 股价跌-45.4% and 比市场低-31.3% (the live tests of 2026-12-04)
    k = {"ret_12m": ("近 12 个月股价", shown), "gap_key": ("差距", shown)}
    got = proofread.check(text, [], k, [], set())
    assert (got or "").startswith(why) if why else got is None


def test_a_figure_keeps_its_unit_and_a_key_its_meaning():
    """理想汽车's revenue a tenth of itself, Baker Hughes' order guidance "raised to {target}"."""
    k = {"target": ("12 个月目标价（基准情形，今天的倍数不变）", "54.84美元"), "fcf_yield": ("自由现金流收益率", "-5.9%"),
         "rating_why": ("评级的原因", "预期一年回报排在前 3%，所以买入"), "rank": ("筛选排名", "第 5 名（共 393 只）")}
    lines = [{"type": "业绩公告", "date": None, "text": "Total revenue decreased by 22.3% from RMB144.5 billion to RMB112.3 billion; 8,085,478"}]
    why = lambda text: proofread.check(text, [1], k, lines, set())
    assert "144.5" in why("营收从144.5亿元下降") and "144.5" in why("营收从144.5下降")
    assert why("营收从1445亿元降到1,123亿元，降幅22.3%") is None and why("金额8,085,478") is None  # a table's unit is in its head
    assert why("订单指引上调到{target}以上").startswith("key for another figure") and why("我们的目标价是{target}") is None
    assert why("在成分股里排在前{rating_why}").startswith("a sentence inside") and why("排名靠前：{rating_why}") is None
    assert proofread.fill("若{fcf_yield}由负转正", k) == "若自由现金流收益率（-5.9%）由负转正"
    assert proofread.fill("自由现金流收益率{fcf_yield}", k) == "自由现金流收益率-5.9%" and proofread.fill("排名第{rank}", k) == "排名第 5 名（共 393 只）"


def test_an_amount_is_named_in_its_own_clause():
    k = {"price": ("现价", "16.10港元"), "target": ("目标价", "27.01港元")}
    assert proofread.check("目标价{price}，现价{target}。", [], k, [], set()).startswith("key for another figure")
    assert proofread.check("目标价{target}，现价{price}。", [], k, [], set()) is None


@pytest.mark.parametrize("text, gap, ok", [
    ("内在价值（对照大盘）比现价{fair_excess}。", "低 72.5%", True), ("内在价值比现价高{fair_excess}。", "高 26.3%", True),
    ("现价高出{fair_excess}。", "低 72.5%", False), ("现价比它高{fair_excess}。", "高 26.3%", False),
    ("现价比它低{fair_excess}。", "高 26.3%", False), ("内在价值对照大盘是现价的{fair_excess}。", "高 69.9%", False)])
def test_a_gap_that_names_its_side_follows_its_own_comparison(text, gap, ok):
    """招金矿业's 现价高出低 72.5% and 长实集团's 是现价的高 69.9%: the key says value against price, higher or lower."""
    found = proofread.check(text, [], {"fair_excess": ("内在价值（对照大盘）比现价", gap)}, [], set())
    assert (found is None) if ok else found.startswith("direction twice")


def test_each_figure_is_the_one_its_sentence_says():
    k = {"fair_value": ("内在价值（今天）", "403.47港元"), "value_cash": ("按现金流算的价值", "453.44港元"), "value_gap": ("内在价值比现价（已写明高或低）", "高 12.4%"),
         "cash_gap": ("按现金流算的价值比现价（已写明高或低）", "高 26.3%"), "pe_now": ("市盈率（未来 12 个月预测，今天）", "10.8倍"), "pe_usual": ("市盈率（未来 12 个月预测，过去六个月平均）", "12.1倍"),
         "pe_ttm": ("市盈率（过去 12 个月）", "11.8倍"), "ind_pe": ("同行市盈率中位数（过去 12 个月）", "21.0倍"), "growth_needed": ("撑住现价要利润第 3 到 10 年每年增长多少", "+8.5%"),
         "latest_rev_growth": ("最新一期营收同比", "+1.8%"), "latest_ni_growth": ("最新一期净利润同比", "-0.2%"), "confidence": ("内在价值的置信度", "低")}
    why = lambda text: proofread.check(text, [], k, [], set()) or ""
    assert "value_gap" in why("按现金流算的价值{value_cash}，比现价{value_gap}") and not why("按现金流算的价值{value_cash}，比现价{cash_gap}")  # 腾讯, 2026-12-24
    assert not why("内在价值{fair_value}，比现价{value_gap}")
    assert "different measures" in why("预测市盈率{pe_now}，同行中位数{ind_pe}") and not why("市盈率{pe_ttm}，同行中位数{ind_pe}")  # forecasts beside the past year: NVIDIA
    assert "pe_usual" in why("自身近 5 年市盈率中位数{pe_usual}") and not why("低于过去六个月平均的{pe_usual}")
    assert "growth_needed" in why("若{latest_rev_growth}回到{growth_needed}以上，担忧落空")
    assert proofread.fill("若{latest_rev_growth}和{latest_ni_growth}转弱", k) == "若最新一期营收同比（+1.8%）和最新一期净利润同比（-0.2%）转弱"
    log = []
    assert proofread.verify({"bear": [{"text": "内在价值的置信度{confidence}", "src": []}]}, k, [], set(), log)["bear"] == [] and log[0]["why"] == "our own result as a reason"


def test_a_loss_from_outside_the_business_says_so():
    t = {"ni": -120.9e9, "op_income": -4.1e9, "pretax": -120.5e9}  # Anthropic, the twelve months to September 2026
    assert prompts.profit(t, "USD") == "-1,209亿美元（其中营业以外的损失 1,164亿美元）"
    assert prompts.profit({"ni": 10e9, "op_income": 12e9, "pretax": 12.5e9}, "USD") == "100亿美元" and prompts.profit({"ni": None}, "USD") is None
    assert proofread.fill("2026-11-03单日{move1}", {"move1": ("近 90 天的异动", "2026-11-03 单日 -13.2%")}) == "2026-11-03 单日 -13.2%"  # one date
    assert proofread.fill("2026年11月3日单日下跌{move1}，原因不明", {"move1": ("近 90 天的异动", "2026-11-03 单日 -13.2%")}) == "2026-11-03 单日 -13.2%，原因不明"
    assert proofread.fill("利润增长{profit_growth_2}", {"profit_growth_2": ("2027 财年利润增长", "-0.2%")}) == "利润下降0.2%"


def test_a_filled_key_doesnt_repeat_the_words_before_it():
    from stockreport.research import proofread
    k = {"gap": ("", "高 17.2%"), "share": ("", "1%"), "word": ("", "很高")}
    assert proofread.fill("目标价比市场目标价高{gap}", k) == "目标价比市场目标价高 17.2%"  # Con Edison's 高高
    assert proofread.fill("比市场低{gap}", k) == "比市场低高 17.2%"  # another word: left for the check that reads it
    assert proofread.fill("同类公司里只有{share}做到过，要求{word}", k) == "同类公司里只有1%做到过，要求很高"


@pytest.mark.parametrize("text, source, ok", [  # the review before v10.0: checks that took a sentence for another
    ("监管结果不确定性较高", "监管", True), ("业绩确定性较高", "业绩", False),
    ("监管结果尚未反映在预测中", "监管", True), ("利好尚未充分反映", "利好", False),
    ("公司面临反垄断调查", "The FTC opened an antitrust investigation", True), ("公司在该领域形成垄断", "The company leads", False),
    ("原材料价格未回落", "原材料", True), ("电池材料需求不足", "电池", True), ("收入来源中广告占比最高", "广告", True),
    ("现有材料不足以判断", "业绩", False), ("需求变化，材料中未说明", "业绩", False),
    ("过半收入来自中国", "Revenue rose in the first half of the year", False), ("过半收入来自中国", "More than half of revenue is from China", True)])
def test_a_check_reads_the_sentence_it_was_written_for(text, source, ok):
    assert (proofread.check(text, [1], {}, [{"type": "年报", "date": "2026-12-20", "text": source}], set()) is None) == ok


def test_a_meeting_ahead_two_facts_for_the_brokers_and_a_negative_growth():
    lines = [{"date": "2026-10-30", "text": "通知"}, {"date": "2026-12-20", "text": "新闻"}]
    assert not proofread.past("2027年3月召开股东会", [1], lines) and proofread.past("业绩说明会即将召开", [1], lines)
    one, two = ({"title": "支持券商的事实", "raw": f"支持券商的事实 {x}"} for x in ("新一代芯片订单饱满", "公司上调全年资本开支"))
    assert not proofread.repeats("brokers", one, two) and proofread.repeats("brokers", one, one)
    assert proofread.fill("预计营收负增长{g}", {"g": ("营收", "-5.0%")}) == "预计营收下降5.0%"
