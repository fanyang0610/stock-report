"""End-to-end dry run: a saved CN universe (the 400 largest, 2026-10-24) -> score -> the three ratings (a made-up valuation
that follows the score) -> lists CSV -> PDF + text summary + data/picks.csv, with one of your vetoes, HK's lists only from
the day before, and the same lists as US's; then the same day built again with a results review that found a hard red flag
on the top buy and a soft concern on a Hold name."""

from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from stockreport import deliver, lists, report, track, verdicts
from stockreport.render import back, gap, text_summary
from stockreport.render.testdata import test_report as fake_report
from stockreport.score import score

SAMPLES = Path(__file__).parent / "data"
DAY = date(2026, 10, 24)


def test_report_dry_run(tmp_path, monkeypatch):
    for module, attr, path in ((verdicts, "PATH", "verdicts.csv"), (track, "PICKS_LOG", "picks.csv"), (track, "SENT_LOG", "sent.csv"),
                               (track, "COHORTS", "cohorts.csv.gz"), (track, "MARKS", "marks.csv"), (lists, "PICKS", "picks.csv"),
                               (lists, "REPORTS", "reports"), (report, "REPORTS", "reports")):
        monkeypatch.setattr(module, attr, tmp_path / path)
    monkeypatch.setattr(report, "date", type("Day", (date,), {"today": staticmethod(lambda: DAY)}))  # built on its day
    monkeypatch.setattr(verdicts, "periods", lambda m: pd.Series(dtype=str))
    df = pd.read_csv(SAMPLES / "cn_universe_sample.csv", dtype={"code": str, "period": str}).set_index("code")
    scored = score(df, "cn", df[["deduct_ttm", "sue"]])
    place = scored["score"].rank(pct=True)
    over = 0.6 + 0.8 * place
    back = 0.075 + (over - 1) / 3
    scored = scored.assign(value=over * scored["price"], target=(1 + back) * scored["price"], expected=back, covered=True, strong=place, over=over, moved=0.05,
                           buy_at=0.125, sell_at=0.025, rating=np.select([back >= 0.125, back <= 0.025], ["买入", "卖出"], "持有"))
    top = scored.loc[scored["rating"] == "买入", "mcap"].idxmax()
    verdicts.add(top, "veto", "2026-12-31", "测试否决", DAY)

    out = lists.build(scored, "cn", DAY)
    folder = tmp_path / "reports" / DAY.isoformat()
    folder.mkdir(parents=True)
    out.to_csv(folder / "cn_lists.csv", index=False)
    out.to_csv(folder / "us_lists.csv", index=False)
    (tmp_path / "reports" / "2026-10-23").mkdir()
    old = out[out["list"] != "large"].drop(columns=["why", "points", "flags", "sure", "place", "of"])  # a file from before step 2
    old.assign(reason="值得买的理由", risk="负债率 78%").to_csv(tmp_path / "reports" / "2026-10-23" / "hk_lists.csv", index=False)
    report.save_failed(DAY, "cn", ["prices"])
    first_sell = out.loc[out["list"] == "sell", "code"].iloc[0]  # a research report that rates it otherwise
    monkeypatch.setattr(report.record, "recent", lambda m, d, n: {first_sell: {"date": "2026-10-20", "rating": "买入"}} if m == "cn" else {})
    pdf, summary, sent = report.build(DAY)

    buys, sell, hold = (out[out["list"] == k] for k in ("buy", "sell", "hold"))
    assert len(buys) == len(sell) == len(hold) == 10 and out.loc[out["list"] == "veto", "code"].tolist() == [top]
    lines = summary.splitlines()
    assert lines[0] == "股票报告 2026-10-24" and len(summary.encode("utf-8")) <= 4000 and "已截断" not in summary
    cn = summary.split("【A股】")[1].split("【美股】")[0]
    assert "注意：今日部分数据获取失败（prices）" in cn and "\n持有：" + "、".join(hold["name"]) in cn
    assert "\n卖出：" + "、".join(sell["name"]) in cn and f"\n买入：{buys['name'].iloc[0]} +" in cn and "历史：同一规则" in cn
    hk = summary.split("【港股】")[1]
    assert "注意：今日未能更新，沿用 2026-10-23 的名单" in hk and "\n卖出：" in hk
    html = (folder / "report.html").read_text(encoding="utf-8")
    assert "你的否决（至 2026-12-31）：测试否决" in html
    assert html.count('<div class="card">') == 90 and [html.count(f'class="back-pct {k}"') for k in ("buy", "hold", "sell")] == [30] * 3  # CN, US and HK
    assert html.count("12 个月目标价 <b>") == html.count("内在价值 <b>") == html.count(">最少买 ") == html.count(">复查 ") == 90  # on each card
    assert html.count("<h3>最大的十家公司") == 2 and ("名单，第 " in html or "取前 10" in html) and "三项估值的加权平均" in html and " 12.5% 以上；A 股市值前 800 只中评为买入的" in html
    was = html.split("<h2>港股")[1].split('class="back"')[0]  # the old file's cards: its words, and a 卖出's risks aren't doubts about it
    assert was.count("值得买的理由") == 31 and was.count("负债率 78%") == 20 and "上行风险" not in was and "None" not in was
    assert "个股报告（10-20）当时评为买入，按最新数据评为" in html
    assert not any(w in html + summary for w in ("建议配置", "只买 20 只", "持仓检查", "继续持有", "三种办法"))  # no portfolio, no advice on money
    assert pdf.stat().st_size > 10_000 and report.newest() == ("2026-10-24", pdf, summary)
    assert sent["ticker"].tolist() == buys["code"].tolist() * 3  # what this text names, in its order
    track.log_sent(DAY, sent)
    track.log_sent(DAY, sent[sent["market"] == "us"].iloc[1:])  # a second reply the same day with another US list: the last one counts
    assert track.load_sent().groupby("market").size().to_dict() == {"cn": 10, "hk": 10, "us": 9}
    logged = track.load()
    assert len(logged) == 60 and set(logged["market"]) == {"cn", "us"}  # today's lists only (HK's are from the day before)

    first, steady = buys.iloc[0]["code"], hold.iloc[0]["code"]
    hard = {"kind": "investigation", "words": "监管立案调查或欺诈认定", "hard": True, "quote": "关于公司收到立案告知书的公告",
            "date": "2026-10-20", "type": "公告"}
    fire = hard | {"kind": "other", "words": "其他负面事件", "hard": False, "quote": "关于全资子公司发生火灾的公告"}
    soft = hard | {"kind": "downturn", "words": "行业下行或产品价格下跌", "hard": False, "quote": "白酒批价下跌", "type": "新闻"}
    states = {"cn": {first: {"status": "done", "findings": [hard], "note": "测试点评"},
                     buys.iloc[1]["code"]: {"status": "done", "findings": [soft, fire], "note": ""},
                     steady: {"status": "done", "findings": [soft], "note": ""}}, "us": {first: {"status": "pending"}}}
    pdf, summary, _ = report.build(DAY, states)
    assert f"审核剔除：{buys['name'].iloc[0]}（监管立案调查或欺诈认定），由 " in summary.split("【A股】")[1].split("【美股】")[0]
    assert f"\n留意：{buys['name'].iloc[1]}：全资子公司发生火灾" in summary  # an event at a 买入's company, before its industry's weather
    assert "审核进行中 1 只" in summary.split("【美股】")[1].split("【港股】")[0]
    html = (folder / "report.html").read_text(encoding="utf-8")
    assert "关于公司收到立案告知书的公告" in html and "市场可能在担心：行业下行或产品价格下跌" in html.split('class="hold">持有')[1]
    assert html.count('class="back-pct buy"') == 30  # 10 buys a market: the next name took the removed one's place
    logged = track.load()
    assert logged.loc[(logged["market"] == "cn") & (logged["bucket"] == "removed"), "ticker"].tolist() == [first]
    stand_in = logged.loc[(logged["market"] == "cn") & (logged["bucket"] == "replacement"), "ticker"].tolist()
    assert len(stand_in) == 1 and first not in set(logged.loc[(logged["market"] == "cn") & (logged["bucket"] == "buy"), "ticker"])
    old.drop(columns=["target", "expected", "rating", "strong"]).to_csv(tmp_path / "reports" / "2026-10-23" / "hk_lists.csv", index=False)
    report.build(DAY)  # a market's last lists from before the present valuation have no target: its cards still show
    was = (folder / "report.html").read_text(encoding="utf-8").split("<h2>港股")[1].split('class="back"')[0]
    assert was.count('<div class="card">') == 30 and "内在价值 <b>" not in was and "None" not in was


def test_a_return_never_reads_as_the_other_side_of_a_rating_line():
    assert [back(x) for x in (0.1272, 0.12496, 0.125, 0.1504)] == ["+12.7%", "+12.4%", "+12.5%", "+15%"]
    assert [back(x) for x in (0.0251, 0.025, 0.0249, 0.0214, 0.0, -0.007, None)] == ["+2.6%", "+2.5%", "+2.5%", "+2.1%", "持平", "-0.7%", "–"]
    assert [gap(x) for x in (-0.0002, -0.09, 0.149)] == ["持平", "-9%", "+15%"]  # a price beside a price


def test_summary_fits():
    """A full three-market summary (10 Buy, 10 Hold and 10 Sell names, a removed buy, what to watch, the past) fits under
    WeChat's 4,000 bytes without cutting a line, with every market's buys by name: with every US name long and in English
    (the worst case), and with US names in Chinese as Eastmoney gives them, when every Hold and Sell name is shown."""
    worst, usual = fake_report(DAY), fake_report(DAY)
    for k in ("buys", "holds", "sells", "removed"):
        for p in usual["markets"][1][k]:
            p["short"] = f"{p['ticker']} 测试美股"
    for report_ in (worst, usual):
        summary = text_summary(report_, deliver.MAX_TEXT_BYTES)
        assert len(summary.encode("utf-8")) <= deliver.MAX_TEXT_BYTES and "已截断" not in summary
        for market in ("【A股】", "【美股】", "【港股】"):
            part = summary.split(market)[1].split("\n\n")[0]
            assert part.splitlines()[1].startswith("买入：") and part.splitlines()[1].count("、") == 9 and "审核剔除：" in part and "留意：" in part
            if report_ is usual:
                assert all(part.split(f"\n{word}：")[1].splitlines()[0].count("、") == 9 for word in ("持有", "卖出")) and "历史：" in part
        assert summary.splitlines()[-1].startswith("每只股票的评级理由")


def test_live_line_leaves_out_missing_figures():
    """A group without a value that month (every name unresolved) drops out of the line; nothing half-written."""
    cohorts = pd.DataFrame({"market": ["hk"], "cohort": ["2026-11-07"]})
    t = pd.DataFrame({"cohort": ["2026-11-07"], "start": ["2026-11-09"], "mark": ["2026-12-31"], "months": [1.7],
                      "buy": [0.03], "hold": [float("nan")], "sell": [-0.03], "basket": [0.01], "fund": [0.005]})
    line = report.live_line("hk", cohorts, t, 1, {"sell": 0.1})
    assert "持有领先" not in line and "、。" not in line  # a rating without its figure is left out
    assert "比对照组合：买入领先 2.0%；比盈富基金：买入领先 2.5%" in line and "未扣交易成本" in line  # the basket first, then the fund
    assert "停牌或退市的 1 只按最后收盘价计（占卖出 10%）。" in line
    assert report.live_line("hk", cohorts, t.assign(buy=float("nan"), sell=float("nan")), 0) == ""
    assert "第一个月末之后" in report.live_line("hk", cohorts, pd.DataFrame(), 0)
    assert "停牌或退市的 1 只未计入。" in report.live_line("hk", cohorts, t, 1, None)  # an older mark


def test_the_buys_shared_bets_are_one_computed_sentence():
    buys = [{"sector": "Information Technology", "industry": "Semiconductors", "short": f"T{k}"} for k in range(3)]
    buys += [{"sector": "Information Technology", "industry": "Software", "short": "G"}]
    buys += [{"sector": "Financials", "industry": "Banks", "short": f"F{k}"} for k in range(2)]
    assert report.cluster(buys, "us") == "买入里 4 只是信息技术，3 只在同一细分行业（T0、T1、T2），股价走势关联度较高"
    assert report.cluster(buys[3:] + [{"sector": "Energy", "short": "E"}], "cn") == ""  # nothing shared worth a line
