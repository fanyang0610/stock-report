"""Filing rules (docs/PLAN.md, "Results review"): each filing classified by kind from its title (CN, HK: and HKEX's
category) or its form and 8-K items (US); routine ones are dropped from the review's sources (fetch/filings.recent)."""

import re

KINDS = {"earnings": "业绩", "deal": "交易", "risk": "风险", "capital": "股本", "holders": "增减持", "business": "经营",
         "other": "其他"}
# Title (CN; HK: title and HKEX's headline category) patterns, tried in this order after the routine ones.
# The exchange-mandated 股票交易异常波动 notice says nothing new about the company: routine.
RULES = {
    "cn": [("routine", r"法律意见|核查意见|股东会决议|股东大会决议|召开.*股东|股东.*通知|董事会.*决议|监事会|独立董事|工作细则|"
                       r"制度|章程|鉴证报告|保荐|路演|翌日披露|异常波动|专门委员会|职工代表|选举|聘任|授信|担保|套期保值|"
                       r"募集资金|摘要|英文|更正|工商变更|证券事务代表|会计师事务所|内部控制|社会责任|ESG|转股|赎回|融资券|公司债|"
                       r"会议资料|H股公告|已回购股份|通知债权人|资本债|永续债|中期票据|短期融资|债券.*(发行结果|付息|兑付|评级)"),
           ("deal", r"重大资产重组|重组|收购|出售|吸收合并|换股|要约|股权转让|资产置换|购买资产|控制权|分拆|私有化|筹划"),
           ("risk", r"立案|调查|处罚|警示|监管函|问询函|关注函|诉讼|仲裁|退市|终止上市|停牌|停业|\*?ST|无法表示|保留意见|否定意见|持续经营|冻结|"
                    r"违规|逾期|失信|破产|重整|减值"),
           ("earnings", r"业绩|预增|预减|预亏|扭亏|季度报告|年度报告|半年度报告|利润"),
           ("capital", r"回购|增发|向特定对象发行|定向发行|配股|可转换|可转债|股权激励|限制性股票|股票期权|员工持股|权益分派|"
                       r"利润分配|分红|送转|注销|解除限售|上市流通|发行.*股票"),
           ("holders", r"减持|增持|质押|权益变动|持股.*变动"),
           ("business", r"合同|中标|订单|协议|合作|批准|注册证|一致性评价|临床|投产|项目|专利|产品")],
    "hk": [("routine", r"通知信函|回條|董事名單|董事會召開日期|股東周年大會|股東特別大會|股東大會|投票結果|更換董事|"
                       r"董事委任|董事辭任|董事委員會|決議|環境、社會及管治|股份計劃|股份獎勵|購股權|章程|職權範圍|英文版面|"
                       r"法律意見|債券|理財|擔保|致.*股東|函件|任職資格|註冊辦事處|營業地點|聘任.*核數師|續聘|投資者關係|說明會|"
                       r"票據|^海外監管公告$"),
           ("earnings", r"盈利警告|盈利預告|業績"),
           ("deal", r"須予披露|主要交易|非常重大|關連交易|收購|出售|要約|私有化|合併|分拆|反收購|收購守則|協議安排|重組"),
           ("risk", r"停牌|暫停買賣|清盤|訴訟|調查|立案|處罰|處分|批評|紀律|除牌|更換核數師|核數師辭任|延遲|監管者|呈請|違約"),
           ("earnings", r"業績|盈利|虧損|年報|中期報告|季度報告|財務報表"),
           ("capital", r"購回|回購|配售|供股|發行股份|可換股|股息|派息|紅股|以股代息|股本"),
           ("holders", r"增持|減持|質押|抵押股份"),
           ("business", r"業務|合約|協議|合作|批准|項目|產品|營運|投資"),
           ("other", r"內幕消息")],
}
# Checked before the routine rules (which drop bond, guarantee and auditor titles): a default, overdue debt or an
# auditor resigning is a risk filing however it is titled
# Inside information, and a director's change in standing (an inquiry, a sanction: HK listing rule 13.51B(2)), is news whatever
# else the filing is tagged with: 先声药业's chairman under investigation was filed under 更換董事 too
NEWS = r"內幕消息|内幕消息|13\.51B\s*[(（]2[)）]"
ALARM = r"违约|違約|逾期|未能按期|无法兑付|無法兌付|(会计师事务所|會計師事務所|核數師|核数师|审计机构).{0,6}(辞任|辭任|辞职|辭職)"
# HK document types (HKEX's top-level category) that are never news
HK_ROUTINE = r"翌日披露報表|月報表|交易所買賣基金|債券及結構性產品|委任代表表格|展示文件|槓桿及反向|公司資料報表"
# US: 8-K items, then forms (an 8-K whose items are all routine, e.g. 7.01 Reg FD or 9.01 exhibits, is routine)
US_ITEMS = {"2.02": "earnings", "1.01": "deal", "1.02": "deal", "2.01": "deal", "5.01": "deal", "1.03": "risk",
            "1.05": "risk", "2.04": "risk", "2.05": "risk", "2.06": "risk", "3.01": "risk", "4.01": "risk",
            "4.02": "risk", "2.03": "capital", "3.02": "capital", "3.03": "capital", "5.02": "other"}
US_FORMS = {"10-K": "earnings", "10-Q": "earnings", "20-F": "earnings", "40-F": "earnings", "6-K": "other",
            "SC TO-T": "deal", "SC TO-I": "capital", "SC 14D9": "deal", "PREM14A": "deal", "DEFM14A": "deal",
            "S-4": "deal", "NT 10-K": "risk", "NT 10-Q": "risk", "15-12B": "risk", "25-NSE": "risk"}


def classify(market: str, row: dict) -> str:
    """One kind per filing, by rules (KINDS or 'routine'); unmatched non-routine filings are 'other'."""
    if market == "us":
        form = (row.get("form") or "").removesuffix("/A")
        if form == "8-K":
            kinds = [US_ITEMS[i] for i in str(row.get("items") or "").split(",") if i in US_ITEMS]
            return min(kinds, key=list(KINDS).index) if kinds else "routine"
        return US_FORMS.get(form, "routine")
    if re.search(ALARM, row["title"]):
        return "risk"
    if market == "cn":
        return match("cn", row["title"])
    # HK: the title first (A+H issuers' reposts of their A-share filings without the prefix), else HKEX's category
    category = row.get("category") or ""
    if re.search(HK_ROUTINE, category.split(" - ")[0]):
        return "routine"
    kind = match("hk", re.sub(r"^海外監管公告\s*-?\s*", "", row["title"]))
    kind = match("hk", category) if kind == "other" else kind
    return "other" if kind == "routine" and re.search(NEWS, f"{row['title']} {category}") else kind


def match(market: str, text: str) -> str:
    for kind, pattern in RULES[market]:
        if re.search(pattern, text):
            return kind
    return "other"



# Late periodic reports, read from a filing's title only, never its text. US: Form 12b-25,
# whose title is "NT 10-Q: ..." (fetch/filings.us_title). HK: the issuer's announcement that its results will be
# published late (延遲刊發 ... 業績 / 年報). CN: the notice that a periodic report can't be disclosed on time (延期 /
# 无法按期 / 未能按期 ... 披露 ... 报告).
LATE = {"us": r"^NT (10-[KQ]|20-F)\b",
        "hk": r"(延遲|押後|延期)(刊發|刊登|公佈|公布|發佈|披露)[^，。]{0,30}(業績|年報|年度報告|中期報告|季度報告|財務報表|賬目|帳目)|"
              r"(業績|年報|年度報告|中期報告|季度報告)[^，。]{0,20}(延遲|押後|延期)(刊發|刊登|公佈|公布|發佈|披露)",
        "cn": r"(延期|推迟|无法|未能|不能)(按期|如期|及时|在法定期限内)?(披露|公布|发布)[^，。]{0,14}(报告|年报)"}
# What ends the delay: the periodic report itself (US: the form; CN: the report's own title; HK: the results announcement
# or the report). Results press releases (an 8-K item 2.02) and forecasts (业绩预告) don't: the 10-Q is what's missing.
FILED = {"us": r"^(10-[KQ]|20-F|40-F)(/A)?\b",
         "hk": r"業績公佈|業績公告|全年業績|中期業績|年報|年度報告|中期報告|季度報告|財務報表",
         "cn": r"(年度|半年度|季度|一季度|三季度|年)报告(（[^）]*）)?$"}


def is_late(market: str, title: str) -> bool:
    """The filing says a periodic report will be filed late."""
    return bool(re.search(LATE[market], title or ""))


def is_report(market: str, title: str) -> bool:
    """The filing is a periodic report (or, in HK, its results announcement), not a notice of lateness or a forecast."""
    title = title or ""
    return bool(re.search(FILED[market], title)) and not is_late(market, title) and not re.search(r"盈利預告|盈利警告|预告|說明會|说明会|摘要", title)
