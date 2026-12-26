"""Fake report used by `send --test` and the summary's size test: a full-size made-up report (per market 10 Buy, 10
Hold and 10 Sell names, a name the review removed; US names long and in English, the worst case for the summary's
size), all marked 测试数据."""

from datetime import date, timedelta

from stockreport.report import lines, words

_MARKETS = [("CN", "A股 CN", "CNY", "元"), ("US", "美股 US", "USD", "美元"), ("HK", "港股 HK", "HKD", "港元")]
_CN = "甲乙丙丁戊己庚辛壬癸子丑寅卯辰巳午未申酉戌亥"
_EVENT = {"review_kind": "event", "review_shown": "测试数据：虚构的事件（公告：「虚构的标题」）"}
_SOFT = {"review_kind": "soft", "review_shown": "市场可能在担心：测试数据（新闻：「虚构的标题」）"}


def _card(code: str, i: int, unit: str, grades: str, back: float, **more) -> dict:
    if code == "US":
        ticker, name = f"TS{chr(65 + i)}", f"Testing Manufacturing Group {i + 1:02d} Inc"
        short = f"{ticker} Testing Manufacturing Group {i + 1:02d}"
    else:
        ticker, name = f"{'9' if code == 'CN' else ''}{i + 1:05d}", f"测试{_CN[i % len(_CN)]}{'科技' if i < len(_CN) else '集团'}"
        short = name
    return {"rank": i % 10 + 1, "of": 99, "ticker": ticker, "name": name, "name_en": "", "short": short, "sector": "测试行业",
            "business": "测试数据：一家虚构的公司，生产和销售测试用的产品。", "price": 100.0 + i, "value": 100.0 * (1 + 3 * (back - 0.075)), "target": 100.0 * (1 + back - 0.02),
            "above": 3 * (back - 0.075), "up": back - 0.02, "dividend": 0.02, "expected": back, "grades": dict(zip(["估值", "质量", "动量"], grades)), "sure": "中", "recheck": "2099-01-01",
            "lot_text": f"100 股约 {10_000 + 100 * i:,} {unit}", "why": "测试数据：股价比近半年均价低 10%，预计利润却高了 5%；预期市盈率 9.0 倍，近半年平均 10.5 倍",
            "points": "测试数据：同行中 ROE 高（18%）；近一年股价走强（+20%）", "risk": "测试数据：半年跌了 32%：市场可能已经看到预测里还没有的坏消息",
            "review_kind": "ok", "review_shown": "近期公告、新闻和定期报告未见重大风险", "note": "测试数据：虚构的点评，只用文字。"} | more


def test_report(today: date | None = None) -> dict:
    today = today or date.today()
    data_date = (today - timedelta(days=1)).isoformat()
    markets = []
    for code, name, currency, unit in _MARKETS:
        buys, holds, sells = ([_card(code, i, unit, g, back, **(_SOFT if k == 1 and i % 3 == 0 else _EVENT if i == 3 else {})) for i in range(10 * k, 10 * k + 10)]
                              for k, (g, back) in enumerate((("ABA", 0.15), ("CBC", 0.07), ("EDE", 0.01))))
        removed = _card(code, 9, unit, "AAA", 0.3, reason="测试数据：被收购（虚构）", replaced_by=buys[-1]["short"], **{"from": "buy"})
        markets.append({
            "code": code, "name": name, "short": name.split()[0], "currency": currency, "unit": unit, "field": "测试市场", "lines": lines([]),
            "data_date": data_date, "rated": data_date, "stale": "", "review": "", "live": "", "cluster": "买入里 6 只是测试行业，常一起涨跌",
            "recheck": "2099-01-01", "alerts": [f"{buys[3]['short']}：测试数据，虚构的事件"],
            "watch": ["买入里 6 只是测试行业，常一起涨跌", *(f"{b['short']}半年跌 32%" for b in buys[:3])],
            "expect": {"note": "测试数据。", "table": [("结论（和同市场平均比）", ["虚构"] * 3)],
                       "short": "测试数据：同样的规则在 2099-2099 年平均每年：买入 +9%、持有 +9%、卖出 +9%；同市场平均 +9%，指数基金 +9%。三种的差别都还没有证明。"},
            "buys": buys, "holds": holds, "sells": sells, "vetoes": [], "removed": [removed],
            "large": [b | {"rating": "买入", "where": f"在买入名单，第 {b['rank']}"} for b in buys],
            "changes": {"since": data_date, "new": buys[:3], "gone": [h["short"] for h in holds[:3]]}})
    return {"title": "股票报告", "date": today.isoformat(), "test": True, "markets": markets, "storage_warning": "",
            **words({"cn": "A股", "us": "美股", "hk": "港股"})}
