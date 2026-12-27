"""Results review (docs/PLAN.md, "Results review"), the one DeepSeek step, on saved sources: real non-routine filing titles
and headlines of six names (2026-10-25) and DeepSeek's real answers to the checklist, and a passage of Kenvue's 10-Q. A
quote not in its source is rejected; a hard red flag removes a Buy or Hold name (the next name of its bench takes its
place) and is only noted on a Sell name; a soft concern only annotates; the company line comes back in the same call;
the review's order, the cache, the budget and the parsers of the sources."""

import json
import time
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from stockreport import notes, passages, review
from stockreport.events import classify
from stockreport.fetch import filings, news, profiles

SAMPLES = Path(__file__).parent / "data"
DAY = date(2026, 10, 25)
SOURCES = json.loads((SAMPLES / "review_sources_sample.json").read_text(encoding="utf-8"))
ANSWERS = json.loads((SAMPLES / "review_answers_sample.json").read_text(encoding="utf-8"))


def verified(market: str, code: str, answer: dict | None = None) -> tuple[list[dict], int, int]:
    return review.verify(answer or ANSWERS[code], review.lines_of(SOURCES[market][code]))


def test_an_opinion_on_internal_control_is_soft():
    """An adverse opinion on internal control (a material weakness) is a soft concern; a non-standard opinion on the
    accounts stays a hard red flag. FMX's 20-F (2026-04-24), as cut: its auditor's report on the accounts refers to the
    adverse opinion of its report on internal control."""
    fmx = ("We also have audited, in accordance with the standards of the Public Company Accounting Oversight Board "
           "(United States) (PCAOB), the Company's internal control over financial reporting as of December 31, 2025, "
           "based on criteria established in Internal Control-Integrated Framework issued by the Committee of Sponsoring "
           "Organizations of the Treadway Commission (2013 Framework) and our report dated April 24, 2026, expressed an "
           "adverse opinion thereon. Basis for Opinion These consolidated financial statements are the responsibility "
           "of the Company's management.")
    hk = ("In our opinion, except for the possible effects of the matter described in the Basis for Qualified Opinion "
          "section of our report, the consolidated financial statements give a true and fair view.")
    cn = "会计师事务所对公司2025年度财务报表出具了保留意见的审计报告，对内部控制出具了否定意见的审计报告。"
    cut = lambda text: [{"type": "定期报告", "date": "2026-04-24", "title": text, "doc": "20-F 2026-04-24"}]
    filed = lambda title: [{"type": "公告", "date": "2026-04-30", "title": title}]
    check = lambda quote, lines: [(f["kind"], f["hard"]) for f in review.verify(
        {"findings": [{"kind": "audit", "source": 1, "quote": quote}]}, lines)[0]]
    assert check("expressed an adverse opinion thereon", cut(fmx)) == [("control", False)]
    assert review.KINDS["control"][0] == "内部控制有重大缺陷或被出具非标准意见"  # what the card says
    assert check("Basis for Qualified Opinion", cut(hk)) == [("audit", True)]
    assert check("出具了保留意见的审计报告", cut(cn)) == [("audit", True)]  # on the accounts
    assert check("对内部控制出具了否定意见的审计报告", cut(cn)) == [("control", False)]
    assert check("关于2025年度内部控制审计报告被出具否定意见的公告", filed("关于2025年度内部控制审计报告被出具否定意见的公告")) \
        == [("control", False)]  # the ST that follows in CN has its own announcement, a hard flag
    assert check("关于公司2025年度财务报告被出具保留意见的公告", filed("关于公司2025年度财务报告被出具保留意见的公告")) \
        == [("audit", True)]


def test_a_company_s_own_finding_on_its_controls_is_soft():
    """NVIDIA's 10-Q of 2026-12-09: two material weaknesses."""
    text = "Item 4. " + "x " * 400 + "our disclosure controls and procedures were not effective as of October 25, 2026 due to material weaknesses"
    assert any("not effective" in p for p in passages.cut(text))
    assert passages.strict("control", "our disclosure controls and procedures were not effective") == ("control", False)
    assert passages.strict("control", "our internal control was effective") == (None, False)


def test_quotes_are_checked_against_their_sources():
    found, rejected, _ = verified("cn", "600576")  # 祥源文旅: its actual controller is under a CSRC investigation
    assert rejected == 0 and [(f["kind"], f["hard"], f["type"]) for f in found] == [
        ("investigation", True, "公告"), ("investigation", False, "新闻")]  # a headline alone is a soft concern
    assert found[0]["quote"] == "关于公司实际控制人收到立案告知书的公告"
    made_up = {"findings": [{"kind": "investigation", "source": 1, "quote": "关于公司收到中国证监会立案告知书的公告"},
                            {"kind": "audit", "source": 2, "quote": "南京银行2025年度财务报告被出具保留意见"}]}
    assert verified("cn", "601009", made_up)[:2] == ([], 2)  # neither is in 南京银行's sources: both rejected
    edited = {"findings": [{"kind": "guidance", "source": 1, "quote": "中国电信第三季度营收净利润大降"}]}
    assert verified("hk", "00728", edited)[:2] == ([], 1)  # one changed character is enough
    found, rejected, _ = verified("hk", "02650")  # the whole four-character title 「盈利警告」 counts as a quote
    assert rejected == 0 and found[0]["kind"] == "guidance" and found[0]["quote"] == "盈利警告"


def test_a_hard_flag_must_name_its_subject():
    lines = review.lines_of(SOURCES["cn"]["601009"])
    check = lambda kind, title, lines=lines: review.verify({"findings": [{"kind": kind, "source": 1, "quote": title}]}, lines)[0]
    filed = lambda title: [{"type": "公告", "date": "2026-10-20", "title": title}]
    heard = lambda title: [{"type": "新闻", "date": "2026-10-20", "title": title}]
    one = lambda kind, title, where=filed: check(kind, title, where(title))
    preferred = next(x["title"] for x in lines if "优先股停牌" in x["title"])
    assert check("delisting", preferred) == []  # its preferred shares, not the stock
    resign = next(x["title"] for x in lines if "董事辞任" in x["title"])
    assert not check("investigation", resign)[0]["hard"] and not check("audit", resign)[0]["hard"]  # no subject named
    assert check("management", resign) == []  # an ordinary director: routine
    assert one("audit", "关于会计师事务所辞任的公告")[0]["hard"]
    sub = one("going_concern", "科达制造股份有限公司关于法院受理子公司破产清算的公告")[0]  # a subsidiary's liquidation
    assert not sub["hard"] and sub["kind"] == "other"  # on the card as a concern; the company isn't removed
    assert one("going_concern", "关于公司及子公司部分债务逾期的公告")[0]["hard"]  # the company's own debts too
    assert one("going_concern", "关于公司股票可能被终止上市暨重整的风险提示公告")[0]["hard"]
    assert not one("takeover", "关于吸收合并全资子公司的公告")[0]["hard"]  # the company absorbing its own subsidiary
    assert one("takeover", "关于收到私有化要约暨预计于年底前完成的提示性公告")[0]["hard"]  # a live offer
    assert verified("cn", "688585")[0] == []  # a sponsor's supervision report on 上纬新材's completed tender offer
    assert one("delisting", "25-NSE: Delisting notice") == []  # which security?
    assert review.lines_of({"filings": [{"date": "2026-09-14", "kind": "risk", "title": "25-NSE: Delisting notice"}],
                            "headlines": []}) == []  # left out of the sources
    assert one("investigation", "关于公司不存在被立案调查情形的说明") == []
    for routine in ("8-K: Director or officer change", "关于副总经理辞职的公告", "公司全资子公司总经理辞职",
                    "中国石油天然气销售分公司原总经理、党委副书记钱治家接受审查调查", "Vice Chair to retire"):
        assert one("management", routine) == [], routine
    assert one("management", "公司总会计师离任暨总经理代行总会计师职责的公告")[0]["kind"] == "management"
    assert not one("investigation", "70后浙商大佬、祥源文旅实控人两度遭证监会立案", heard)[0]["hard"]  # a headline: soft


def test_a_passage_of_the_periodic_report_is_a_source():
    """Kenvue's pending sale is only in its 10-Q's text: quoted from the passage code cut, it is a hard red flag; a
    legal note is a soft concern at most."""
    cut = passages.cut((SAMPLES / "filing_us_kvue_sample.txt").read_text(encoding="utf-8"))
    note = "We are subject to various investigations, claims and legal proceedings in the ordinary course of business."
    src = {"filings": [], "headlines": [{"date": "2026-11-01", "title": "Kenvue shares edge higher"}],
           "passages": {"title": "10-Q 2026-10-30", "date": "2026-10-30", "passages": cut + [note]}}
    lines = review.lines_of(src)
    assert [x["type"] for x in lines] == ["定期报告", "定期报告", "新闻"]
    assert review.ids_of(lines)[:2] == ["2026-10-30 10-Q 2026-10-30"] * 2  # the cache is redone for a new filing
    assert "[1] 2026-10-30 定期报告（10-Q 2026-10-30）段落：" in review.prompt(row("KVUE", "buy", 1, 0.9), "us", "buy", lines)
    sale = "Company shareholders will receive 1) 0.14625 shares of K-C common stock"
    found, rejected, altered = review.verify({"findings": [
        {"kind": "takeover", "source": 1, "quote": sale},
        {"kind": "investigation", "source": 2, "quote": "subject to various investigations, claims and legal proceedings"},
        {"kind": "takeover", "source": 1, "quote": "the Company will acquire all of the outstanding shares of Kenvue"}]}, lines)
    assert [(f["kind"], f["hard"], f["type"]) for f in found] == [("takeover", True, "10-Q 2026-10-30"),
                                                                  ("other", False, "10-Q 2026-10-30")]
    assert rejected == 1 and altered == 1  # a made-up quote; the legal note turned soft
    assert review.line({}, found).startswith("审核：被收购或私有化（协议已签署、尚未完成）（2026-10-30 10-Q：「Company")


def test_the_company_line_comes_with_the_review(tmp_path, monkeypatch):
    """A US name's business text goes into its one review call and the line comes back with the note; the next review
    request is warm; a line with a figure or in English is dropped (the card shows the source)."""
    monkeypatch.setattr(review, "CACHE", tmp_path / "review")
    monkeypatch.setattr(profiles, "PATH", str(tmp_path / "{}_profiles.csv.gz"))
    monkeypatch.setattr(review, "dotenv_values", lambda p: {"DEEPSEEK_API_KEY": "test"})
    pd.DataFrame({"code": ["MU"], "name_cn": ["美光科技"], "line": [None], "fetched": ["2026-10-20"], "source": [
        "Micron Technology, Inc. designs, develops, manufactures, and sells memory and storage products worldwide."]}
                 ).to_csv(tmp_path / "us_profiles.csv.gz", index=False, compression="gzip")
    asked = []
    monkeypatch.setattr(review, "ask", lambda client, content: asked.append(content) or
                        {"findings": [], "note": "存储芯片景气向上，估值仍低", "line": "设计、制造和销售存储芯片"})
    lists = {"us": pd.DataFrame([row("MU", "buy", 1, 0.9)])}
    sources = {"us": {"MU": {"filings": [], "headlines": [{"date": "2026-10-20", "title": "Micron beats estimates"}]}}}
    st = review.run(lists, sources, DAY, budget=None)["us"]["MU"]
    assert len(asked) == 1 and "公司业务介绍：Micron Technology, Inc. designs" in asked[0]
    assert st["line"] == "设计、制造和销售存储芯片" and profiles.load("us").at["MU", "line"] == "设计、制造和销售存储芯片"
    assert review.run(lists, sources, DAY, budget=None)["us"]["MU"]["status"] == "done" and len(asked) == 1  # warm
    assert notes.line("年营收超千亿元的存储芯片厂商") == "" and notes.line("Memory chips") == ""
    assert notes.line("「设计和制造存储芯片」") == "设计和制造存储芯片"


def row(code: str, lst: str, rank, score: float, **kw) -> dict:
    return {"list": lst, "code": code, "name": code, "rank": rank, "score": score, "sector": "s", "status": None,
            "reason": None, "vol_1y": 0.2} | kw


def states(*codes: str) -> dict:
    out = {}
    for code in codes:
        market = "hk" if code.startswith("0") and len(code) == 5 else "cn"
        found, rejected, _ = verified(market, code)
        out[code] = {"status": "done", "findings": found, "rejected": rejected, "note": ANSWERS[code]["note"]}
    return out


def test_a_hard_flag_removes_a_buy_or_a_hold_and_is_noted_on_a_sell_name():
    rows = pd.DataFrame([row("601225", "buy", 1, 0.95), row("600576", "buy", 2, 0.94, sector="t"),
                         row("601009", "buy", 3, 0.93), row("688585", "next", 4, 0.92),
                         row("00728", "next", 5, 0.91, sector="t"),
                         row("H1", "hold", 1, 0.5, vol_1y=0.15), row("H2", "hold", 2, 0.5, vol_1y=0.16),
                         row("H3", "hold_next", 3, 0.5, vol_1y=0.19, sector="u"), row("H4", "hold_next", 4, 0.5, vol_1y=0.18),
                         row("600576", "sell", 1, 0.10)])
    st = states("601225", "600576", "601009", "688585", "00728")
    st["H1"] = st["600576"]  # a Hold name with the same finding
    out = review.apply(rows, "cn", st)
    buys = out[out["list"] == "buy"]
    assert set(buys["code"]) == {"601225", "601009", "688585"} and buys["rank"].tolist() == [1, 2, 3]
    assert buys.set_index("code").at["688585", "replaces"] == "600576"  # the bench's next name (no sector
    assert "weight" not in buys  # places, no amounts); the scoreboard pairs them
    removed = out[out["list"] == "removed"].set_index("from")
    assert removed.at["buy", "code"] == "600576" and "立案告知书" in removed.at["buy", "reason"]
    assert removed.at["buy", "status"] == "由 688585 688585 替换"
    holds = out[out["list"] == "hold"]  # H1 off the Hold list; the next in line takes its place
    assert holds["code"].tolist() == ["H2", "H3"] and holds["rank"].tolist() == [1, 2]  # the lists' order
    assert removed.at["hold", "code"] == "H1" and holds.set_index("code").at["H3", "replaces"] == "H1"
    sell = out[out["list"] == "sell"].iloc[0]
    assert sell["review"].startswith("审核：监管立案调查或欺诈认定") and len(out[out["list"] == "sell"]) == 1
    assert not {"next", "hold_next"} & set(out["list"])
    mine = review.apply(rows, "cn", st, confirmed={c: {"until": "2026-12-31", "reason": "已读公告"} for c in ("600576", "H1")})
    assert "600576" in set(mine.loc[mine["list"] == "buy", "code"]) and "removed" not in set(mine["list"])
    kept = mine[(mine["list"] == "hold") & (mine["code"] == "H1")].iloc[0]
    assert kept["review"].endswith("（你已确认，至 2026-12-31：已读公告）")


def test_an_investigation_beside_sound_accounts_keeps_the_name_as_its_report_keeps_the_rating():
    said = "the U.S. Attorney's Office for the Northern District of California served NVIDIA with a grand jury subpoena"
    of = lambda quote: {"NVDA": {"status": "done", "read": ["passages"], "findings": [
        {"kind": "investigation", "words": "监管立案调查或欺诈认定", "hard": True, "quote": quote, "date": "2026-12-09", "type": "10-Q 2026-12-09"}]}}
    rows = pd.DataFrame([row("NVDA", "buy", 1, 0.9), row("AMAT", "next", 2, 0.8)])
    out = review.apply(rows, "us", of(said))
    assert out["code"].tolist() == ["NVDA"] and out.iloc[0]["review"].startswith("审核：正被监管机构调查") and out.iloc[0]["alert"] == "正被监管机构调查"
    assert review.apply(rows, "us", of("charged with accounting fraud")).set_index("list").at["buy", "code"] == "AMAT"


def test_a_soft_concern_only_annotates():
    rows = pd.DataFrame([row("00728", "buy", 1, 0.9), row("02650", "next", 2, 0.8), row("00728", "hold", 1, 0.5)])
    out = review.apply(rows, "hk", states("00728", "02650"))
    buy = out[out["list"] == "buy"].iloc[0]
    assert buy["code"] == "00728" and buy["review"].startswith("市场可能在担心：下调指引或业绩下滑")
    assert "removed" not in set(out["list"]) and buy["note"] and not any(ch.isdigit() for ch in buy["note"])
    assert out[out["list"] == "hold"].iloc[0]["review"].startswith("市场可能在担心：")  # kept, annotated
    read = {c: s | {"read": ["filings", "headlines", "passages"]} for c, s in states("601225").items()}
    clean = review.apply(pd.DataFrame([row("601225", "buy", 1, 0.9)]), "cn", read)
    assert clean.iloc[0]["review"] == "近期公告、新闻和定期报告未见重大风险"  # says what it read
    sell = {"601225": {"status": "done", "findings": [], "read": ["filings", "headlines"]}}  # no report cut for a Sell
    assert review.apply(pd.DataFrame([row("601225", "sell", 1, 0.1)]), "cn", sell).iloc[0]["review"] == "近期公告和新闻未见重大风险"
    pending = review.apply(pd.DataFrame([row("601225", "buy", 1, 0.9)]), "cn", {"601225": {"status": "pending"}})
    assert pending.iloc[0]["review"] == "审核进行中"


@pytest.mark.parametrize("kind, type_, quote, said, page1", [
    ("other", "公告", "关于全资子公司发生火灾的公告", "近期事件", "全资子公司发生火灾"),
    ("other", "公告", "关于子公司被罚款1,200万元，已整改的公告", "近期事件", "关于子公司被罚款1,200万元"),
    ("management", "新闻", "先声药业任晋生正配合有关机关调查，配偶代行董事长职责", "近期事件", "高管任晋生正配合有关机关调查"),
    ("other", "公告", "內幕消息公告 - 潛在數據安全事件", "近期事件", "潛在數據安全事件"),
    ("investigation", "新闻", "某某股份被证监会立案调查", "近期事件", "某某股份被证监会立案调查"),  # soft only as no filing says it yet
    ("takeover", "新闻", "CrowdStrike's $43.9B all-stock acquisition of Zscaler", "近期事件", "有近期事件，见卡片"),
    ("customer", "新闻", "ASML Machine Delay Slows A Major Customer's AI Chip Ramp", "近期事件", "有近期事件，见卡片"),
    ("litigation", "10-Q 2026-10-29", "We are subject to formal and informal inquiries and investigations", "市场可能在担心", ""),  # every quarter's
    ("other", "新闻", "太平财险贵州分公司被罚103万元，农险、车险违规", "市场可能在担心", ""),
    ("guidance", "新闻", "第三季度净利同比下降23%", "市场可能在担心", "")])
def test_an_event_is_something_that_happened_at_the_company(kind, type_, quote, said, page1):
    found = [{"kind": "downturn", "words": "行业下行", "hard": False, "quote": "行业价格战", "date": "2026-12-01", "type": "新闻"},
             {"kind": kind, "words": review.KINDS[kind][0], "hard": False, "quote": quote, "date": "2026-12-11", "type": type_}]
    assert review.line({"status": "done"}, found).startswith(f"{said}：{review.KINDS[kind][0]}")
    assert review.alert(found, "先声药业") == page1
    if kind == "takeover":  # a headline's looser words still make it a takeover, never a hard one
        said = review.verify({"findings": [{"kind": kind, "quote": quote, "source": 1}]}, [{"type": type_, "title": quote, "date": "2026-12-22"}])[0]
        assert [(x["kind"], x["hard"]) for x in said] == [("takeover", False)]


def test_a_name_without_any_source_is_not_called_clean():
    assert review.line({"status": "done", "read": ["filings", "headlines"], "sources": []}, []) == "近期没有重要公告，也没有新闻"  # 九龙仓


def test_cache_is_redone_for_a_new_source_a_new_list_a_new_name_or_after_seven_days():
    ids = ["2026-10-20 a", "2026-10-21 b"]
    entry = {"date": "2026-10-20", "role": "buy", "name": "The Bank of Nova Scotia", "sources": ids}
    valid = lambda role, ids, day=DAY, name="The Bank of Nova Scotia": review.valid(entry, role, ids, day, name)
    assert valid("buy", ids[:1])  # a source that aged out of the window changes nothing
    assert not valid("buy", ids + ["2026-10-24 c"])  # a new headline or filing
    assert not valid("hold", ids)  # new to its list
    assert not valid("buy", ids, date(2026, 10, 28))  # over 7 days old
    assert not valid("buy", ids, name="Bank Nova Scotia Halifax Pfd 3")  # renamed: the note read the old name


def test_the_note_goes_when_code_changes_a_finding(tmp_path, monkeypatch):
    monkeypatch.setattr(review, "CACHE", tmp_path)
    monkeypatch.setattr(review, "ask", lambda client, content: ANSWERS["688585"])  # its takeover finding is dropped
    lines = review.lines_of(SOURCES["cn"]["688585"])
    assert review.review_one(None, "cn", row("688585", "sell", 1, 0.1), "sell", lines, DAY)["note"] == ""
    monkeypatch.setattr(review, "ask", lambda client, content: ANSWERS["00728"])  # kept as it was
    entry = review.review_one(None, "hk", row("00728", "buy", 1, 0.9), "buy", review.lines_of(SOURCES["hk"]["00728"]), DAY)
    assert entry["note"] == ANSWERS["00728"]["note"]


def test_a_verified_finding_stands_while_its_source_does(tmp_path, monkeypatch):
    """NVIDIA's subpoena was in one reading of its 10-Q and not in the next, and its rating with it."""
    monkeypatch.setattr(review, "CACHE", tmp_path)
    said = "in December 2025, the U.S. Attorney's Office served us with a grand jury subpoena seeking information"
    lines = [{"type": "定期报告", "date": "2026-12-09", "title": said + " concerning a customer.", "doc": "10-Q 2026-12-09"}]
    answers = [{"findings": [{"kind": "investigation", "source": 1, "quote": said}], "note": ""}] + [{"findings": [], "note": ""}] * 4
    monkeypatch.setattr(review, "ask", lambda client, content: answers.pop(0))
    nvda = row("NVDA", "buy", 1, 0.9)
    first = review.review_one(None, "us", nvda, "research", lines, DAY, report_read=True)["findings"]
    assert first[0]["hard"] and review.review_one(None, "us", nvda, "buy", lines, DAY, report_read=True)["findings"] == first
    unread = [{"type": "公告", "date": "2026-12-04", "title": "NT 10-Q: Late quarterly report notice", "kind": "other"}]
    assert first[0] in review.review_one(None, "us", nvda, "research", unread, DAY)["findings"]  # the SEC didn't answer: it still stands
    newer = [lines[0] | {"date": "2027-02-20", "doc": "10-K 2027-02-20", "title": "Our revenue grew and nothing else happened."}]
    kept = (tmp_path / "us" / "NVDA.json").read_text()
    assert review.review_one(None, "us", nvda, "buy", newer, DAY, report_read=True)["findings"] == []  # the next report doesn't say it
    (tmp_path / "us" / "NVDA.json").write_text(kept)
    assert review.review_one(None, "us", nvda, "buy", unread, DAY, report_read=True)["findings"] == []  # read, with no passage to show


def test_budget_leaves_slow_reviews_pending(tmp_path, monkeypatch):
    monkeypatch.setattr(review, "CACHE", tmp_path)
    monkeypatch.setattr(review, "dotenv_values", lambda p: {"DEEPSEEK_API_KEY": "test"})
    monkeypatch.setattr(review, "ask", lambda client, content: time.sleep(2 if "601009" in content else 0) or
                        ANSWERS["601009" if "601009" in content else "601225"])
    lists = {"cn": pd.DataFrame([row("601225", "buy", 1, 0.9), row("601009", "buy", 2, 0.8)])}
    sources = {"cn": {c: SOURCES["cn"][c] for c in ("601225", "601009")}}
    started = time.monotonic()
    st = review.run(lists, sources, DAY, budget=0.5)["cn"]
    assert time.monotonic() - started < 1.5 and st["601225"]["status"] == "done" and st["601009"]["status"] == "pending"
    time.sleep(2)  # the slow one finishes in its thread and saves its cache: the next request is warm
    assert review.run(lists, sources, DAY, budget=0.5)["cn"]["601009"]["status"] == "done"
    monkeypatch.setattr(review, "dotenv_values", lambda p: {})
    monkeypatch.setattr(review, "CACHE", tmp_path / "empty")
    assert review.run(lists, sources, DAY, budget=0.5)["cn"]["601225"]["status"] == "unavailable"  # no DeepSeek


def test_the_cards_are_reviewed_first_in_their_order_then_the_benches(tmp_path, monkeypatch):
    """Within the keyword reply's budget what the cards show comes first: every market's Buy, then Hold, then Sell
    names, then the benches (small point (a) of 2026-11-02)."""
    monkeypatch.setattr(review, "CACHE", tmp_path)
    monkeypatch.setattr(review, "dotenv_values", lambda p: {"DEEPSEEK_API_KEY": "test"})
    monkeypatch.setitem(review.CFG, "workers", 1)
    asked = []
    monkeypatch.setattr(review, "ask", lambda client, content: asked.append(content.split()[0].removeprefix("股票：")) or
                        {"findings": [], "note": ""})
    lists = {"cn": pd.DataFrame([row("688585", "next", 2, 0.8), row("600576", "sell", 1, 0.1),
                                 row("601009", "hold", 1, 0.5), row("601225", "buy", 1, 0.9)]),
             "hk": pd.DataFrame([row("02650", "sell", 1, 0.1), row("00728", "buy", 1, 0.9)])}
    sources = {m: {c: SOURCES[m][c] for c in rows["code"]} for m, rows in lists.items()}
    review.run(lists, sources, DAY, budget=None)
    assert asked == ["601225", "00728", "601009", "600576", "02650", "688585"]


def test_source_parsers():
    cn = filings.parse_cn(json.loads((SAMPLES / "review_cninfo_600576_sample.json").read_text(encoding="utf-8")))
    assert cn[1]["title"] == "关于公司实际控制人收到立案告知书的公告" and cn[1]["date"] == "2026-10-10"
    assert classify("cn", cn[1]) == "risk" and cn[1]["url"].startswith("http://static.cninfo.com.cn/finalpage/")
    hk = filings.parse_hk(json.loads((SAMPLES / "review_hkex_02650_sample.json").read_text(encoding="utf-8")))
    warning = next(x for x in hk if x["title"] == "盈利警告")
    assert warning["date"] == "2026-08-07" and classify("hk", warning) == "earnings"
    assert classify("hk", next(x for x in hk if x["title"] == "翌日披露報表")) == "routine"  # dropped by filings.recent
    for market, title in (("cn", "关于公司债券未能按期足额兑付本息的公告"), ("cn", "关于新增债务逾期及担保逾期的公告"),
                          ("cn", "关于会计师事务所辞任的公告"), ("hk", "有關債券違約之公告")):
        assert classify(market, {"title": title}) == "risk", title  # not dropped as bond, guarantee or auditor routine
    us = filings.parse_us(json.loads((SAMPLES / "review_sec_eonr_sample.json").read_text(encoding="utf-8")), 1934152)
    restated = next(x for x in us if x["items"] == "4.02")
    assert restated["title"] == "8-K: Non-reliance on previous financial statements" and classify("us", restated) == "risk"
    em = news.parse_em(json.loads((SAMPLES / "news_em_00728_sample.json").read_text(encoding="utf-8")), "2026-10-20")
    assert em[0]["date"] >= "2026-10-20" and all(x["title"] for x in em)
    data = ["云铝股份：融资净偿还1205.65万元，融资余额20.22亿元", "中国石油大宗交易成交376.80万元", "港股通连续净买入股名单",
            "南向资金今日净卖出近17亿港元 阿里巴巴遭卖出居前", "云铝股份10月15日盘中跌幅达5%"]  # real 2026-10 headlines
    assert all(news.DATA_ITEMS.search(t) for t in data)
    assert not any(news.DATA_ITEMS.search(t) for t in ("中国电信第三季度营收净利润双降", "港股PCB概念股走弱，覆铜板缺货涨价"))
    rss = news.parse_rss((SAMPLES / "news_yahoo_mnst_sample.xml").read_text(encoding="utf-8"), "2026-10-01")
    assert len(rss) == 6 and rss[0]["date"] >= rss[-1]["date"] and "&amp;" not in "".join(x["title"] for x in rss)


def test_a_card_names_the_controls_found_wanting_beside_an_investigation():
    """Nvidia's 10-Q of 2026-12-09 says both, and its card said only the first."""
    say = lambda kind, hard, quote: {"kind": kind, "words": review.KINDS[kind][0], "hard": hard, "quote": quote, "date": "2026-12-09", "type": "10-Q 2026-12-09"}
    found = [say("control", False, "our disclosure controls were not effective"), say("litigation", False, "a derivative lawsuit was filed"),
             say("investigation", True, "served us with a grand jury subpoena")]
    said = review.line({"status": "done"}, found)
    assert said.startswith("审核：正被监管机构调查") and "内部控制有重大缺陷" in said and "lawsuit" not in said
