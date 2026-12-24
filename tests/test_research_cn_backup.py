"""The A-share statements' backup (research/cn_backup): Sina's and THS's responses cut small (tests/data/
research_cn_backup_sample.json, captured 2026-12-04) into cn.statement_rows' columns, against Eastmoney's rows for the
same fiscal year, captured the same day."""

import json
from pathlib import Path

import pandas as pd
import pytest

from stockreport.research import cn, cn_backup, gather

DATA = Path(__file__).parent / "data"
SINA = json.loads((DATA / "research_cn_backup_sample.json").read_text())
SAME = ["currency", "months", "revenue", "cogs", "gp", "sga", "rd", "op_income", "interest", "pretax", "tax", "ni", "eps",
        "ocf", "capex", "assets", "cur_assets", "cur_liab", "cash", "receivables", "inventory", "ppe", "goodwill",
        "intangibles", "liabilities", "debt", "lt_debt", "equity", "pref", "minority", "retained", "contract_liab", "cip",
        "invest_income", "fv_change", "interest_income", "nonop", "share_capital", "ni_core"]


def saved(url: str, **params) -> str:
    """cn_backup.ask answered from the sample."""
    if "10jqka" in url:
        return json.dumps(SINA[url.split("finance/")[1][:6]]["ths"])
    return json.dumps(SINA[params["paperCode"][2:]][params["source"]])


def busy(report: str, *args, **kwargs):
    raise RuntimeError(f"{report}: code=9701 服务器繁忙")


@pytest.mark.parametrize("code, kind", [("600519", "通用"), ("600036", "银行")])
def test_backup_rows_are_eastmoneys_columns_when_eastmoney_refuses(monkeypatch, code, kind):
    monkeypatch.setattr(cn_backup, "ask", saved)
    monkeypatch.setattr(cn, "datacenter", busy)
    df = cn.statements(code)
    s = SINA[code]["eastmoney"]
    em = cn.statement_rows(s["income"], s["balance"], s["cash"], [], layout=cn.LAYOUT[kind])
    assert list(df.columns) == list(em.columns) + ["org_type", "source"]
    assert df["org_type"].iloc[-1] == kind and df["source"].iloc[-1] == "Sina"
    got, want = (x.set_index("period").loc["2025-12-31"] for x in (df, em))
    for key in SAME:
        if pd.isna(want[key]):
            assert pd.isna(got[key]), key
        else:
            assert got[key] == (want[key] if key == "currency" else pytest.approx(want[key])), key
    assert "标准无保留" in got["opinion"] and got["notice"] == want["notice"]


def test_backup_depreciation_notice_and_signs(monkeypatch):
    monkeypatch.setattr(cn_backup, "ask", saved)
    inc, bal, cf, kind, p = cn_backup.statements("600519.SH")
    df = cn.statement_rows(inc, bal, cf, [], layout=p).set_index("period")
    # THS's three lines: 固定资产折旧 19.49亿 (right-of-use depreciation in it) + 无形资产摊销 2.90亿 + 长期待摊费用摊销 2063.77万
    assert df.at["2025-12-31", "da"] == pytest.approx(19.49e8 + 2.90e8 + 2063.77e4)
    s = SINA["600519"]["eastmoney"]  # Eastmoney's four lines, the right-of-use one apart
    em = cn.statement_rows(s["income"], s["balance"], s["cash"], []).set_index("period")
    assert df.at["2025-12-31", "da"] == pytest.approx(em.at["2025-12-31", "da"], rel=0.001)
    assert df.at["2025-09-30", "notice"] == ""  # stamped by 2026's third quarter: not its own date
    assert df.at["2025-12-31", "shares"] == df.at["2025-12-31", "share_capital"]  # no main indicators
    assert cn_backup.amount("-3013.78万") == pytest.approx(-30137800) and cn_backup.amount(False) is None
    flipped = {"20251231": {"head": {"data": [], "rCurrency": "CNY"}, "items": {"INTERESTEXPENSE": -5.0}}}
    first = {f"{k[:4]}-{k[4:6]}-{k[6:]}": v for k, v in flipped.items()}
    assert cn_backup.rows(first, {}, {}, {}, {}, "G")[0][0]["FE_INTEREST_EXPENSE"] == 5.0


def test_backup_templates():
    kinds = {code: cn_backup.layout(cn_backup.parse(SINA[code]["lrb"])) for code in SINA}
    assert kinds == {"600519": ("通用", "G"), "600036": ("银行", "B"), "601318": ("保险", "I"), "600030": ("证券", "S")}


def test_backup_stops_at_a_refusal_and_goes_on_without_ths(monkeypatch):
    asked = []

    def get(url, params=None, ok=(200,)):
        asked.append(url)
        return type("R", (), {"status_code": 403, "text": ""})()
    monkeypatch.setattr(cn_backup.http, "get", get)
    monkeypatch.setattr(cn_backup, "refused", set())
    with pytest.raises(RuntimeError, match="403"):
        cn_backup.statements("600519.SH")
    with pytest.raises(RuntimeError, match="not asked again"):
        cn_backup.statements("601899.SH")
    assert len(asked) == 1

    def without_ths(url, **params):
        if "10jqka" in url:
            raise RuntimeError("HTTP 403: refused")
        return saved(url, **params)
    monkeypatch.setattr(cn_backup, "ask", without_ths)
    cash = cn_backup.statements("600519.SH")[2]
    assert all("FA_IR_DEPR" not in r and r["NETCASH_OPERATE"] is not None for r in cash)


def test_backup_refuses_a_partial_answer(monkeypatch):
    def short(url, **params):
        text = saved(url, **params)
        if params.get("source") != "fzb":
            return text
        payload = json.loads(text)
        del payload["result"]["data"]["report_list"]["20251231"]  # the balance sheet lacks the latest period
        return json.dumps(payload)
    monkeypatch.setattr(cn_backup, "ask", short)
    with pytest.raises(RuntimeError, match="latest period"):
        cn_backup.statements("600519.SH")


def test_backup_table_is_reused_for_its_day_only(tmp_path):
    path = tmp_path / "statements.csv.gz"
    assert not gather.from_backup(path)
    pd.DataFrame({"period": ["2025-12-31"]}).to_csv(path, index=False)  # a cache from before the source column
    assert not gather.from_backup(path)
    pd.DataFrame({"period": ["2025-12-31"], "source": ["Sina"]}).to_csv(path, index=False)
    assert gather.from_backup(path)
    st = pd.DataFrame({"months": [12], "da": [1.0], "source": ["Sina"]})
    assert "取自同花顺" in gather.left_out({"statements": st, "prices": {}})[0]
    assert "折旧摊销无法取得" in gather.left_out({"statements": st.assign(da=float("nan")), "prices": {}})[0]
