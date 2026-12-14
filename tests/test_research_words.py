"""Stage 11: the words' checks (AGENTS.md rule 2), the agreement with the screening, the annual report's section cutting
on small samples, and the end-to-end dry run of one report from saved data with DeepSeek mocked."""

import json
import shutil
from pathlib import Path

import pytest

from stockreport import research
from stockreport.render import html_to_pdf
from stockreport.research import compare, report, texts, words

DATA = Path(__file__).parent / "data" / "research_report"
K = {"rating": ("我们的评级", "持有"), "rev_cagr_5y": ("近 5 年营收年均增长", "+11.9%"), "pe_ttm": ("市盈率", "22.1倍"),
     "pb": ("市净率", "0.8倍"), "pe_peers": ("同行市盈率中位数", "21.5倍")}
LINES = [{"type": "年报", "date": "2026-04-17", "text": "公司营收增长15.3%，C919 订单饱满。"},
         {"type": "新闻", "date": "2026-11-01", "text": "某公司：维持高分红政策不变"}]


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
])
def test_check(text, src, why):
    got = words.check(text, src, K, LINES, {"2025"})
    assert (got is None) if why is None else (got is not None and why in got)


def test_fill_drops_a_unit_written_after_a_key():
    assert words.fill("增长{rev_cagr_5y}%，市盈率{pe_ttm}倍", K) == "增长+11.9%，市盈率22.1倍"
    assert words.fill("共{x}看多", {"x": ("", "42 家中 39 家看多")}) == "共42 家中 39 家看多"


def view(rating, fifth, momentum="C", value="C"):
    f = {"screening": {"rating": rating, "fifth": fifth, "in_universe": True, "g_momentum": momentum, "g_value": value,
                       "g_quality": "C", "g_growth": "C", "score_rank": 10, "universe": 800}, "peers": {}}
    return f


@pytest.mark.parametrize("ours, rating, fifth, agreement", [
    ("买入", None, "偏多", "一致"), ("持有", None, "中性", "一致"), ("买入", None, "中性", "部分一致"),
    ("持有", "卖出", "偏空", "部分一致"), ("买入", None, "偏空", "相反"), ("卖出", "买入", "偏多", "相反"), ("不评级", None, "中性", None)])
def test_agreement(ours, rating, fifth, agreement):
    assert compare.screening(view(rating, fifth), {"rating": ours, "type": "ordinary"}, 20.0)["agreement"] == agreement


def test_the_screening_s_view_is_the_one_ranking_s():
    """Novo, off the lists and 买入 in the ranking both sides use, read 中性 by its score alone: a difference that isn't
    there (stage 53)."""
    ask = lambda listed, ranked, ours="买入": compare.screening(view(listed, "中性"), {"rating": ours}, 20.0, ranked=ranked)
    assert (ask(None, "买入")["view"], ask(None, "买入")["agreement"], ask(None, "买入")["drivers"]) == ("买入", "一致", [])
    assert ask("持有", "买入")["view"] == "持有" and "日期" in ask("持有", "买入")["drivers"][0]  # the month's list stands
    assert "只有评分" in ask(None, "不评级")["drivers"][0]  # the table couldn't rate it: the score's fifth
    flagged = compare.screening(view("买入", "看好"), {"rating": "不评级", "reason": "监管立案调查或欺诈认定: in December 2025 …"}, 20.0)
    assert flagged["agreement"] is None and flagged["drivers"][0].startswith("本报告不评级，原因是监管立案调查或欺诈认定；")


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
        words.BUSINESS: {"business": [item("主要业务是茅台酒及系列酒的生产与销售"), item("行业龙头地位稳固", [])], "industry": [],
                         "moat": [item("品牌价值达583.80亿美元", [2])], "management": [], "model": "其他"},
        words.BULL: {"bull": [item("近5年营收年均增长{rev_cagr_5y}", [], "成长稳健")]},
        words.BEAR: {"bear": [item("市盈率{pe_ttm}，高于同行中位数{ind_pe}", [], "估值不低")]},
        words.THESIS: {"points": [item("护城河来自品牌", [2], "品牌")], "risks": [item("需求疲软，营收增长放缓到 3%", [1], "需求")],
                       "outlook": [], "catalysts": [], "change_view": [], "vs_street": item("我们用的资本成本{wacc}", []),
                       "vs_screening": item("筛选的价值评级{scr_value}", []), "moves": []}}

    class Fake:
        def __init__(self, model):
            self.calls = []

        def ask(self, system, user):
            return next(a for task, a in answers.items() if user.startswith(task))

        def cost(self):
            return {"model": "mock", "calls": 4}

    monkeypatch.setattr(words, "Client", Fake)
    screen, street = compare.screening(f, v, 22.4), compare.street(f, v)
    w = words.write(f, v, lines, screen["keys"], street, screen)
    assert w["status"] == "done" and w["moat"][0]["text"] == "品牌价值达583.80亿美元"
    # the fake answers the repair round as the first, so its rewrite repeats a kept item: dropped too (2026-12-04)
    assert [d["why"] for d in w["dropped"]] == ["no source and no key", "repeats an earlier item", "figure not in a cited source: 3"]
    assert w["bear"][0]["text"].startswith("市盈率22.1倍")
    doc = {"code": "600519", "market": "cn", "name": f["name"], "date": "2026-11-09", "lines": lines, "words": w,
           "sections": {"doc": "贵州茅台2025年年度报告", "date": "2026-04-17", "note": None, "parts": ["business"]},
           "screen": screen | {"keys": None}, "review": {"findings": []}, "timings": {}}
    (home / "report.json").write_text(json.dumps(doc, ensure_ascii=False))
    pages = []
    monkeypatch.setattr(report, "html_to_pdf", lambda page, out: pages.append(page.read_text()) or html_to_pdf(page, out))
    pdf = report.render("cn", "600519")
    assert pdf.exists() and pdf.stat().st_size > 20_000
    assert "<b>可靠性</b>" in pages[0] and "<h2>预测与估值</h2>" in pages[0]  # stage 45: the tags are tags, not text
    (home / "valuation.json").write_text(json.dumps(v | {"target": None}, ensure_ascii=False))
    report.render("cn", "600519")  # no 12-month target (an asset holder's case): the value is still shown
    assert "<h2>预测与估值</h2>" in pages[1]
    (home / "valuation.json").write_text(json.dumps(v | {"fair_value": None, "target": None}, ensure_ascii=False))
    report.render("cn", "600519")  # without an intrinsic value nothing is forecast or valued: no empty page
    assert "<h2>预测与估值</h2>" not in pages[2]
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
    assert words.change(now, before) == said


def test_a_point_that_repeats_an_earlier_one_is_dropped():
    lines = [{"type": "年报", "text": "公司依靠数据中心芯片和软件生态获得定价权"}]
    item = lambda title, text: {"title": title, "text": text, "src": [1]}
    log = []
    got = words.verify({"points": [item("生态护城河", "数据中心芯片和软件生态带来定价权"), item("软件生态", "数据中心芯片和软件生态带来定价权，难以替代"),
                                   item("客户粘性", "大客户长期合作")]}, {}, lines, set(), log)
    assert [x["title"] for x in got["points"]] == ["生态护城河", "客户粘性"] and log[0]["why"] == "repeats an earlier item"
    assert not words.alike("数据中心芯片带来定价权", "大客户长期合作，续约率高")


def test_the_rating_s_reason_is_the_codes_and_alternatives_are_said_as_such():
    assert "{rating_why}" in words.THESIS and "不要自己另找评级的原因" in words.THESIS
    assert "用「或」" in words.SHARED  # implied growth or implied margin, not both (688795 wrote them as joint needs)


def test_a_gap_is_worded_with_its_direction():
    # 00700 read 比市场低-31.3%: a signed figure after a direction word
    assert words.gap(0.222) == "高 22.2%" and words.gap(-0.313) == "低 31.3%" and words.gap(None) is None


@pytest.mark.parametrize("need, implied, word", [({"share": 0.93}, None, "不高"), ({"share": 0.35}, None, "中等"),
                                                 ({"share": 0.08}, 0.6, "很高"), (None, 0.55, "不高"), (None, None, None)])
def test_what_the_price_asks_is_said_from_the_base_rate(need, implied, word):
    # NVDA's text called its growth expectations too high where 93% of comparable companies reached what it needs
    got, share = words.asks(need, implied)
    assert got == word and (share is None) == (word is None)  # the word and its share, two keys (stage 49c)


def test_the_prompts_hold_the_new_rules():
    assert "只能照 {price_asks}" in words.SHARED and "前面不要再加高" in words.SHARED
    assert "只能照 {price_asks} 判断" in words.BEAR
    assert "为持有时两边都要有，至少一条是股价可能下跌的风险" in words.THESIS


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
    got = words.check(text, [], k, [], set())
    assert (got or "").startswith(why) if why else got is None


def test_a_figure_keeps_its_unit_and_a_key_its_meaning():
    """Stage 51's reports: 理想汽车's revenue a tenth of itself, Baker Hughes' order guidance "raised to {target}"."""
    k = {"target": ("12 个月目标价（基准情形，今天的倍数不变）", "54.84美元"), "fcf_yield": ("自由现金流收益率", "-5.9%"),
         "rating_why": ("评级的原因", "预期一年回报排在前 3%，所以买入"), "rank": ("筛选排名", "第 5 名（共 393 只）")}
    lines = [{"type": "业绩公告", "date": None, "text": "Total revenue decreased by 22.3% from RMB144.5 billion to RMB112.3 billion; 8,085,478"}]
    why = lambda text: words.check(text, [1], k, lines, set())
    assert "144.5" in why("营收从144.5亿元下降") and "144.5" in why("营收从144.5下降")
    assert why("营收从1445亿元降到1,123亿元，降幅22.3%") is None and why("金额8,085,478") is None  # a table's unit is in its head
    assert why("订单指引上调到{target}以上").startswith("key for another figure") and why("我们的目标价是{target}") is None
    assert why("在成分股里排在前{rating_why}").startswith("a sentence inside") and why("排名靠前：{rating_why}") is None
    assert words.fill("若{fcf_yield}由负转正", k) == "若自由现金流收益率（-5.9%）由负转正"
    assert words.fill("自由现金流收益率{fcf_yield}", k) == "自由现金流收益率-5.9%" and words.fill("排名第{rank}", k) == "排名第 5 名（共 393 只）"


def test_a_target_that_points_the_other_way_is_explained_and_a_value_of_nothing_has_a_report():
    from stockreport.research import compare
    v = {"rating": "卖出", "expected_return": 0.685, "market_return": 0.065}
    assert "+68.5%" in compare.target_line(v) and "不计入评级" in compare.target_line(v)
    assert compare.target_line(v | {"rating": "买入"}) is None and compare.target_line(v | {"rating": "持有"}) is None
    nothing = {"rating": "卖出", "currency": "CNY", "fair_value": 0.0, "fair_relative": 0.0, "bear": 0.0, "bull": 1.2}
    assert "1.20元" in compare.wrong_line(nothing)  # 南方航空: its value is 0, and its report failed on the division


def test_an_amount_is_named_in_its_own_clause():
    k = {"price": ("现价", "16.10港元"), "target": ("目标价", "27.01港元")}
    assert words.check("目标价{price}，现价{target}。", [], k, [], set()).startswith("key for another figure")
    assert words.check("目标价{target}，现价{price}。", [], k, [], set()) is None


@pytest.mark.parametrize("text, gap, ok", [
    ("内在价值（对照大盘）比现价{fair_excess}。", "低 72.5%", True), ("内在价值比现价高{fair_excess}。", "高 26.3%", True),
    ("现价高出{fair_excess}。", "低 72.5%", False), ("现价比它高{fair_excess}。", "高 26.3%", False),
    ("现价比它低{fair_excess}。", "高 26.3%", False), ("内在价值对照大盘是现价的{fair_excess}。", "高 69.9%", False)])
def test_a_gap_that_names_its_side_follows_its_own_comparison(text, gap, ok):
    """招金矿业's 现价高出低 72.5% and 长实集团's 是现价的高 69.9% (stage 51): the key says value against price, higher or lower."""
    found = words.check(text, [], {"fair_excess": ("内在价值（对照大盘）比现价", gap)}, [], set())
    assert (found is None) if ok else found.startswith("direction twice")
