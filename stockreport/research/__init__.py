"""Single-stock research (PLAN.md "Single-stock research", stages 9-12). Stage 9: per-stock data fetched on demand into
data/research/<market>/<code>/ (small extracted tables; raw responses are parsed in memory), Damodaran's datasets,
the listings name resolution reads, and the fact sheet (`research CODE --facts`)."""

import json
import logging
import math
import os
import time
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import date
from pathlib import Path

import pandas as pd

from stockreport.config import CONFIG, DATA
from stockreport.fetch import write

log = logging.getLogger(__name__)
ROOT = DATA / "research"
# One row per report period, in the reporting currency: the fiscal year (months 12) or the year to date. Shared by the
# three markets' statements so the checks and the fact sheet read one layout. equity is the parent's, with its preferred
# shares and perpetual securities (pref), which book value per common share leaves out. invest_income, fv_change and
# interest_income are the income of the non-operating assets (nonop: stakes and financial investments at book, cash
# apart) that sheet.ebit takes out of operating profit where a market's tables carry them. securities (US): the short-term
# investments SEC's standard tags carry, already in cash (empty: none tagged; us.with_second). impairments (US): the
# year's tagged write-downs, pre-tax (us.IMPAIRMENTS; sheet.history's operating profit is before them, stage 49b). deposits
# (US, CN): what customers have deposited (facts.lender, stage 51). minority_profit (US): the profit that belongs to the
# other owners of the subsidiaries (HK, CN: pretax - tax - ni, sheet.history; stage 51, value.minorities). amortized,
# intangibles_paid, finite (US, stage 53): the year's amortization of intangible assets, what was paid for such assets
# outside acquisitions and the amortized ones at book (sheet.bought_share). restructuring (US, stage 53): the year's
# charge (sheet.uneven). claims (US, stage 53): what it owes its insured (sheet.backing).
KEYS = ["revenue", "cogs", "gp", "sga", "rd", "op_income", "interest", "pretax", "tax", "ni", "ni_core", "eps", "da",
        "ocf", "capex", "div_paid", "buyback", "sbc", "assets", "cur_assets", "cur_liab", "cash", "receivables",
        "inventory", "ppe", "goodwill", "intangibles", "liabilities", "debt", "lt_debt", "equity", "pref", "minority",
        "retained", "shares", "contract_liab", "cip", "invest_income", "fv_change", "interest_income", "nonop", "securities",
        "impairments", "deposits", "minority_profit", "amortized", "intangibles_paid", "finite", "restructuring", "claims"]
STATEMENT = ["period", "months", "currency", "notice"] + KEYS
# When each market's annual report is due: what a company without one is told (NoAnnual).
ANNUAL_DUE = {"cn": "A股年报在次年 4 月 30 日前发布", "hk": "港股年报在财年结束后 4 个月内发布",
              "us": "美股年报（10-K）在财年结束后 60-90 天内发布"}


class NotYet(RuntimeError):
    """A report that isn't possible yet, though every source answered: its message (code: reason) says what is missing
    and when a report may be possible, and is sent as it is, not as 数据源出错."""


class NoAnnual(NotYet):
    """No full fiscal year's statements yet (a company just listed)."""

    def __init__(self, market: str, code: str):
        super().__init__(f"{code}: 还没有完整财年的年报（新上市公司常见），而估值要用年报的利润表、资产负债表和现金流量表。"
                         f"首份年报发布后可以再发一次：{ANNUAL_DUE[market]}。")


def folder(market: str, code: str) -> Path:
    path = ROOT / market / code
    path.mkdir(parents=True, exist_ok=True)
    return path


KEPT: ContextVar[bool] = ContextVar("kept", default=False)


@contextmanager
def kept():
    """While a market's members are valued (market.values): every company's tables are read as the daily build keeps them
    (keep.refresh), whatever their age, and nothing is downloaded; a table that isn't kept is missing."""
    token = KEPT.set(True)
    try:
        yield
    finally:
        KEPT.reset(token)


def level() -> int:
    """A missing table's log level: a warning in a report; not while a market's members are read, where it is common."""
    return logging.DEBUG if KEPT.get() else logging.WARNING


def fresh(path: Path, days: int) -> bool:
    """A cached table written within `days` days (0: today only); any, while the kept tables are read (kept)."""
    if KEPT.get():
        return path.exists()
    return path.exists() and (date.today() - date.fromtimestamp(path.stat().st_mtime)).days <= days


def cached(path: Path, days: int, make):
    """The table or dict at `path` (.csv.gz or .json) if fresh, else make() saved there. A failed refresh keeps the
    stale cache when there is one (rule 4: never fail the whole report)."""
    if fresh(path, days):
        return load(path)
    if KEPT.get():
        raise FileNotFoundError(f"{path} isn't kept")
    try:
        value = make()
    except Exception as e:
        if path.exists():
            log.warning("%s: refresh failed (%s); its cache of %s is used", path, e, date.fromtimestamp(path.stat().st_mtime))
            return load(path)
        raise
    save(path, value)
    return value


def save(path: Path, value) -> None:
    if isinstance(value, pd.DataFrame):
        write(value, path)
    else:
        tmp = path.with_suffix(f".{os.getpid()}.tmp")  # as fetch.write: whole or not at all
        tmp.write_text(json.dumps(clean(value), ensure_ascii=False, indent=1))
        tmp.replace(path)


def load(path: Path):
    if path.suffix == ".json":
        return json.loads(path.read_text())
    return pd.read_csv(path, dtype={"code": str, "period": str, "date": str, "month": str, "notice": str, "org_code": str})


def clean(value):
    """JSON-safe: NaN and inf become null, numpy numbers plain floats."""
    if isinstance(value, dict):
        return {str(k): clean(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [clean(v) for v in value]
    if hasattr(value, "item"):
        value = value.item()
    return None if isinstance(value, float) and not math.isfinite(value) else value


def num(value) -> float | None:
    """A number from a source field ("1,234", "", None, "-"): None when it isn't one."""
    try:
        out = float(str(value).replace(",", ""))
    except (TypeError, ValueError):
        return None
    return out if math.isfinite(out) else None


def days(key: str) -> int:
    return CONFIG["research"][key]


def stamp() -> str:
    return time.strftime("%Y-%m-%d %H:%M")


CUR = {"CNY": "元", "HKD": "港元", "USD": "美元"}


def number(x) -> bool:
    return isinstance(x, (int, float)) and x == x


def pct(x, sign: bool = False, digits: int = 1) -> str:
    return "-" if not number(x) else f"{x:+.{digits}%}" if sign else f"{x:.{digits}%}"


def times(x) -> str:
    return "-" if not number(x) else f"{x:.1f}倍"


def money(x, currency: str | None = None) -> str:
    """An amount in Chinese units: 1.82万亿元, 1,816亿元, 3.5亿美元."""
    if not number(x):
        return "-"
    unit, a = CUR.get(currency, currency or ""), abs(x)
    text = f"{x / 1e12:.2f}万亿" if a >= 1e12 else f"{x / 1e8:,.0f}亿" if a >= 1e10 else f"{x / 1e8:.1f}亿" if a >= 1e8 \
        else f"{x / 1e4:,.0f}万" if a >= 1e4 else f"{x:,.2f}"
    return text + unit


def price(x, currency: str | None = None) -> str:
    return "-" if not number(x) else f"{x:,.2f}{CUR.get(currency, currency or '')}"
