"""Fake report used by `send --test` and the summary's size test: a full-size made-up report (per market 10 Buy, 10
Hold and 10 Sell names, a name the review removed; US names long and in English, the worst case for the summary's
size), all marked 测试数据."""

from datetime import date, timedelta

from stockreport.report import COMMON, GUIDE, METHOD

_MARKETS = [("CN", "A股 CN", "CNY", "元"), ("US", "美股 US", "USD", "美元"), ("HK", "港股 HK", "HKD", "港元")]
_CN = "甲乙丙丁戊己庚辛壬癸子丑寅卯辰巳午未申酉戌亥"


def _card(code: str, i: int, data_date: str, unit: str, grades: str, **more) -> dict:
    if code == "US":
        ticker, name = f"TS{chr(65 + i)}", f"Testing Manufacturing Group {i + 1:02d} Inc"
        short = f"{ticker} Testing Manufacturing Group {i + 1:02d}"
    else:
        ticker, name = f"{'9' if code == 'CN' else ''}{i + 1:05d}", f"测试{_CN[i % len(_CN)]}{'科技' if i < len(_CN) else '集团'}"
        short = name
    return {"rank": i + 1, "ticker": ticker, "name": name, "name_en": "", "short": short, "sector": "测试行业",
            "business": "测试数据：一家虚构的公司，生产和销售测试用的产品。", "price": 100.0 + i, "price_date": data_date,
            "score_rank": i + 1, "grades": dict(zip(["价值", "质量", "动量"], grades)),
            "lot_text": f"一手 100 股约 {10_000 + 100 * i:,} {unit}", "why": "测试数据：同行中市盈率低（PE 8.0）；同行中 ROE 高（18%）",
            "weak": "测试数据：近一年股价走弱（-20%）", "risk": "测试数据：负债率 72%", "recheck": "2099-01-01",
            "weakest": "动量 E", "risk_label": "风险", "risk_text": "测试数据：负债率 72%",
            "sell_why": "测试数据：近一年股价走弱（-20%）；负债率 72%", "review": "近期公告、新闻和定期报告未见重大风险", "review_kind": "ok",
            "review_shown": "近期公告、新闻和定期报告未见重大风险", "note": "测试数据：虚构的点评，只用文字。"} | more


def test_report(today: date | None = None) -> dict:
    today = today or date.today()
    data_date = (today - timedelta(days=1)).isoformat()
    markets = []
    for code, name, currency, unit in _MARKETS:
        buys = [_card(code, i, data_date, unit, "ABA", case_line="测试数据：护城河，价格合理：近 10 年里 9 年资本回报高于资本成本",
                      value_line="测试数据：对照大盘的价值 120，现价是它的 70%", bear_line="测试数据：看错时：情景最差的价值 80",
                      cash_line="测试数据：股息率 3.0%", assumes_line="测试数据：现价隐含未来 10 年每年增长 2%",
                      wrong_line="测试数据：利润率跌回 10 年低点就改评持有") for i in range(10)]
        soft = {"review": "市场可能在担心：测试数据（新闻：「虚构的标题」）", "review_kind": "soft",
                "review_shown": "市场可能在担心：测试数据（新闻：「虚构的标题」）"}
        holds = [_card(code, i, data_date, unit, "CBC", rank=i - 29,
                       reason="测试数据：预期一年回报（对照大盘）在 700 家里排前 66%（前 53% 是买入，最后 12% 是卖出）；股价和价值相对接近")
                 | (soft if i % 3 == 0 else {}) for i in range(30, 40)]
        removed = _card(code, 21, data_date, unit, "AAA", reason="测试数据：被收购（虚构）", status=f"由 {buys[-1]['short']} 替换",
                        **{"from": "buy"})
        markets.append({
            "code": code, "name": name, "short": name.split()[0], "currency": currency, "unit": unit, "field": "测试市场",
            "data_date": data_date, "recheck": "2099-01-01", "stale": "", "review": "",
            "expect": {"line": "测试数据：模拟回测数字为虚构。", "note": "测试数据。",
                       "table": [("结论（和对照组合比）", ["虚构"] * 3)], "hold": "测试数据：持有的模拟数字为虚构。",
                       "sell": "测试数据：卖出的模拟数字为虚构。", "detail": ["测试数据。"],
                       "short": "测试数据：历史模拟（简化版）：买入平均每年比基金多赚 9.9%（99% 的时候跑赢，最差一年 -27%，基金同期 "
                                "-20%）。", "rated": "持有少赚 0.5%、波动小于基金；卖出 63% 的时候跑输、平均少赚 4.4%。"},
            "buys": buys, "holds": holds, "sells": [_card(code, i, data_date, unit, "EDE", rank=i - 39) for i in range(40, 50)],
            "vetoes": [], "removed": [removed],
            "changes": {"since": data_date, "new": buys[:3], "gone": [h["short"] for h in holds[:3]]}})
    return {"title": "股票报告", "date": today.isoformat(), "test": True, "markets": markets, "guide": GUIDE,
            "method": METHOD, "common": COMMON, "storage_warning": ""}
