"""Report rendering: Jinja2 HTML → PDF via headless Chrome, plus the WeChat text summary."""

import math
import subprocess
import tempfile
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from stockreport.valuation import BUY, SELL

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

_env = Environment(
    loader=FileSystemLoader(Path(__file__).parent),
    autoescape=select_autoescape(["html", "j2"]),
)
_env.filters["num"] = lambda x: f"{x:,.2f}" if x is not None else "–"


def gap(x: float | None) -> str:
    """A value or target beside the price: whole percents, a decimal within 1% of it."""
    if x is None:
        return "–"
    return f"{x:+.0%}" if abs(x) >= 0.01 else f"{x:+.1%}" if abs(x) >= 0.0005 else "持平"


def back(x: float | None) -> str:
    """A potential return: whole percents, a decimal within 1% of the two lines where the rating changes, 12.5% and 2.5%, never
    rounded across one: 12.46% is a 持有 and reads +12.4%, 2.51% too and reads +2.6%."""
    if x is None or abs(x) < 0.0005:
        return gap(x)
    for line, way in ((BUY, math.floor), (SELL, math.ceil)):
        if abs(x - line) < 0.01:
            shown = round(x, 3)
            return f"{way(round(x * 1000, 6)) / 1000 if abs(shown - line) < 1e-6 else shown:+.1%}"
    return gap(x)


_env.filters["gap"] = gap
_env.filters["back"] = back


def render_html(report: dict, out: Path) -> Path:
    html = _env.get_template("report.html.j2").render(r=report)
    out.write_text(html, encoding="utf-8")
    return out


def html_to_pdf(html: Path, pdf: Path) -> Path:
    # --no-pdf-header-footer drops Chrome's own date/URL/page-number lines (Chrome 155 still honours it).
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run(
            [CHROME, "--headless", "--disable-gpu", "--no-first-run", f"--user-data-dir={profile}",
             "--no-pdf-header-footer", f"--print-to-pdf={pdf.resolve()}", html.resolve().as_uri()],
            check=True, capture_output=True, timeout=120,
        )
    if not pdf.exists() or pdf.stat().st_size == 0:
        raise RuntimeError(f"Chrome produced no PDF at {pdf}")
    return pdf


def fit_bytes(lines: list[str], limit: int) -> str:
    """Join lines, dropping whole lines from the end until the text fits in `limit` UTF-8 bytes."""
    text = "\n".join(lines)
    if len(text.encode("utf-8")) <= limit:
        return text
    tail = "…（已截断，完整内容见 PDF）"
    while lines and len("\n".join(lines + [tail]).encode("utf-8")) > limit:
        lines = lines[:-1]
    return "\n".join(lines + [tail])


def text_summary(report: dict, limit: int = 4000) -> str:
    """The WeChat message: what the ratings mean, then per market the 10 Buy names with their potential return, the 10 Hold
    and the 10 Sell names, what the review removed, what changed since the last report sent, what to watch and what the
    same rules did in the past; at the end where the rest is. Over 97% of `limit` it is shortened in steps (LEVELS), never
    the Buy names; fit_bytes is the last guard."""
    for level in range(LEVELS):
        text = "\n".join(summary_lines(report, level))
        if len(text.encode("utf-8")) <= limit * 0.97:
            break
    return fit_bytes(text.splitlines(), limit)


LEVELS = 7  # 1: the names gone become a count; 2: US Hold and Sell by ticker; 3: three things to watch a market; 4: US Hold
# and Sell by count; 5: every market's; 6: the past in a word


def summary_lines(report: dict, level: int = 0) -> list[str]:
    due = sorted({m["recheck"] for m in report["markets"] if m.get("recheck")})  # one date for all, else each market's own
    lines = [f"{'【测试数据】以下为虚构数据，仅用于测试发送。' if report.get('test') else ''}{report['title']} {report['date']}",
             "评级标准：12 个月潜在回报（含股息）达到 12.5% 为买入；不高于 2.5% 且目标价不高于现价为卖出；其余为持有。市场常态年回报约 7.5%。" + (f"评级到 {due[0]} 复查。" if len(due) == 1 else "")]
    for m in report["markets"]:
        us = m["code"] == "US"
        join = lambda items: "、".join(p["ticker"] if us and level >= 2 else p["short"] for p in items)
        lines += ["", f"【{m['short']}】数据 {m['data_date'][5:]}" + (f"，评级到 {m['recheck']} 复查" if len(due) > 1 and m.get("recheck") else "")]
        lines += [f"注意：{m['stale']}"] if m.get("stale") else []
        lines.append("买入：" + "、".join(p["short"] + (f" {back(p['expected'])}" if p.get("expected") is not None else "") for p in m["buys"]))
        for word, items in (("持有", m["holds"]), ("卖出", m["sells"])):
            lines.append(f"{word}：" + ("无" if not items else f"{len(items)} 只，名单见 PDF" if level >= (4 if us else 5) else join(items)))
        if m["removed"]:
            lines.append("审核剔除：" + "；".join(f"{p['short']}（{p['reason'].split('（')[0].split('：')[0]}）"
                                             + (f"，由 {p['replaced_by']} 补上" if p.get("replaced_by") else "") for p in m["removed"]))
        if ch := m.get("changes"):
            new = "、".join(p["short"] for p in ch["new"]) if level < 1 and len(ch["new"]) <= 5 else ""
            gone = "、".join(ch["gone"]) if level < 1 and len(ch["gone"]) <= 5 else ""
            lines.append(f"变化：与 {ch['since'][5:]} 的买入名单相比，" + (f"新进 {len(ch['new'])} 只" + (f"（{new}）" if new else "") + f"，移出 {len(ch['gone'])} 只"
                                                              + (f"（{gone}）" if gone else "") if ch["new"] or ch["gone"] else "无变化"))
        found, seen = m.get("alerts") or [], m.get("watch") or []
        if watch := found + (seen[:max(0, 3 - len(found))] if level >= 3 else seen):  # what the review found is never cut
            lines.append("留意：" + "；".join(watch))
        lines += [m["review"]] if m.get("review") else []
        lines += [f"历史：{m['expect']['short']}"] if level < 6 else []
    return lines + ["", "每只股票的评级理由、主要风险、内在价值、目标价和最低买入金额，以及各市场市值最大十家公司的评级，见 PDF。单只股票的评级失误并不罕见；历史回报未包含已退市的美股和较早退市的港股，因此偏高。不构成投资建议。"]
