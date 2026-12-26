"""The research report's charts as inline SVG (no chart library): the value and its estimates against the price, the
target and the brokers', the price against the index, ten years of revenue and margin (or ROE), and the P/E or P/B
against its own history."""

import math
from html import escape

import pandas as pd

from stockreport.research import CUR

W, H, PAD = 640, 220, (46, 16, 22, 34)  # width, height, padding left / top / right / bottom
LABEL = 150  # the comparison's label column
BLUE, GREY, RED, GREEN, INK = "#2f54eb", "#9aa1ab", "#c41d1d", "#389e0d", "#1f2329"


def frame(body: str, h: int = H) -> str:
    return (f'<svg viewBox="0 0 {W} {h}" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="PingFang SC, sans-serif" '
            f'font-size="11">{body}</svg>')


def text_width(s: str) -> float:
    """A line's width at the frame's 11px: a wide character (Chinese, full-width brackets) about 11, the rest about 6.2."""
    return sum(11.0 if ord(c) > 0x2E7F or c == "—" else 6.2 for c in s)


def scale(lo: float, hi: float, a: float, b: float):
    span = (hi - lo) or 1
    return lambda x: a + (x - lo) / span * (b - a)


def ticks(lo: float, hi: float, n: int = 4) -> list[float]:
    step = 10 ** math.floor(math.log10((hi - lo) / n or 1))
    step *= next(m for m in (1, 2, 2.5, 5, 10) if (hi - lo) / (step * m) <= n)
    return [step * i for i in range(math.ceil(lo / step), math.floor(hi / step) + 1)]


def axis_y(lo, hi, y, fmt) -> str:
    out = ""
    for t in ticks(lo, hi):
        out += (f'<line x1="{PAD[0]}" x2="{W - PAD[2]}" y1="{y(t):.1f}" y2="{y(t):.1f}" stroke="#eef0f3"/>'
                f'<text x="{PAD[0] - 6}" y="{y(t) + 4:.1f}" text-anchor="end" fill="{GREY}">{fmt(t)}</text>')
    return out


def line(xs, ys, color, width=1.6, dash="") -> str:
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
    return f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}"/>'


def legend(items, y=16) -> str:
    out, x = "", PAD[0]
    for label, color in items:
        out += f'<rect x="{x}" y="{y - 8}" width="10" height="3" fill="{color}"/><text x="{x + 14}" y="{y - 4}" fill="{INK}">{escape(label)}</text>'
        x += 24 + 12 * len(label)
    return out


def comparison(v: dict, sides: list[tuple[str, dict, list]], year: tuple[float, float] | None) -> str:
    """One row each, from low to high with a dot: our value (bear to bull), its estimates, the brokers' targets and the
    year's prices, with today's price and our 12-month target as lines. `sides`: (name, estimate, [bear, bull])."""
    a, st = v["around"], v.get("street") or {}
    rows = [("内在价值（悲观至乐观）", v["fair_value"], a["bear"], a["bull"], "#ffd8bf", "#d4380d")]
    rows += [(f"{name}（权重 {x['share']:.0%}）", x["value"], *span, "#c7d2fe", BLUE) for name, x, span in sides]
    if st.get("target"):
        rows.append(("券商目标价", st["target"], *(st.get("range") or (None, None)), "#b7eb8f", GREEN))
    if year:
        rows.append(("近一年股价区间", None, *year, "#e5e7eb", GREY))
    digits = 2 if v["price"] < 20 else 1 if v["price"] < 100 else 0
    show = lambda t: f"{t:,.{digits}f}"
    said = [(show(t) if t is not None else "") + (f"（{show(lo)} — {show(hi)}）" if lo is not None else "") for _, t, lo, hi, *_ in rows]
    lines = [(t, c, n) for t, c, n in ((v["price"], INK, "现价"), (v.get("target"), "#d4380d", "12 个月目标价")) if t]
    ends = [max(x for x in (t, hi) if x is not None) for _, t, _, hi, *_ in rows]
    top, right = max(ends + [t for t, *_ in lines]) * 1.05, W - PAD[2]
    for end, s in zip(ends, said):  # each row's figures, written after its furthest point, end inside the frame
        right = min(right, LABEL + (W - 10 - text_width(s) - LABEL) * top / end)
    x, step = scale(0, top, LABEL, max(right, LABEL + 120)), 19
    bottom, body, over = PAD[1] + len(rows) * step, "", ""
    for i, ((label, t, lo, hi, fill, dot), s, end) in enumerate(zip(rows, said, ends)):
        y = PAD[1] + i * step
        body += f'<text x="{LABEL - 8}" y="{y + 12}" text-anchor="end" fill="{INK}"{' font-weight="700"' if not i else ""}>{escape(label)}</text>'
        if lo is not None:
            body += f'<rect x="{x(lo):.1f}" y="{y + 1}" width="{max(x(hi) - x(lo), 1):.1f}" height="14" rx="2" fill="{fill}"/>'
        if t is not None:
            body += f'<circle cx="{x(t):.1f}" cy="{y + 8}" r="3.5" fill="{dot}"/>'
        over += f'<text x="{x(end) + 7:.1f}" y="{y + 12}" fill="{INK}" stroke="#fff" stroke-width="4" paint-order="stroke">{s}</text>'
    for i, (t, color, name) in enumerate(sorted(lines)):  # each label on its own row, ending at its line
        left = x(t) - LABEL > text_width(name) + 60
        body += (f'<line x1="{x(t):.1f}" x2="{x(t):.1f}" y1="{PAD[1] - 6}" y2="{bottom + 4 + 14 * i}" stroke="{color}" stroke-width="1.4" '
                 f'stroke-dasharray="{"" if color == INK else "4 3"}"/>')
        over += (f'<text x="{x(t) + (-4 if left else 4):.1f}" y="{bottom + 13 + 14 * i}" '
                 f'fill="{color}" stroke="#fff" stroke-width="4" paint-order="stroke" text-anchor="{"end" if left else "start"}">{name} {show(t)}</text>')
    return frame(body + over, bottom + 8 + 14 * len(lines))


def price(daily: pd.DataFrame, code: str, index_code: str, index_name: str) -> str:
    """The last two years, the stock and the index rebased to 100."""
    d = daily.pivot_table(index="date", columns="code", values="close").sort_index()
    d = d[[c for c in (code, index_code) if c in d]].dropna().tail(500)
    if len(d) < 20 or code not in d:
        return ""
    d = d / d.iloc[0] * 100
    lo, hi = float(d.min().min()) * 0.97, float(d.max().max()) * 1.03
    x, y = scale(0, len(d) - 1, PAD[0], W - PAD[2]), scale(lo, hi, H - PAD[3], PAD[1] + 8)
    xs = [x(i) for i in range(len(d))]
    body = axis_y(lo, hi, y, lambda t: f"{t:.0f}") + line(xs, [y(v) for v in d[code]], BLUE, 1.8)
    if index_code in d:
        body += line(xs, [y(v) for v in d[index_code]], GREY, 1.2)
    for i in range(0, len(d), max(len(d) // 6, 1)):
        body += f'<text x="{xs[i]:.1f}" y="{H - 12}" text-anchor="middle" fill="{GREY}">{d.index[i][:7]}</text>'
    return frame(body + legend([("本股", BLUE), (index_name, GREY)]))


def history(rows: list[dict], kind: str) -> str:
    """Revenue bars with the operating margin (financials: ROE) as a line, by fiscal year. A margin beyond 100% either way (a start-up's
    -40,000%) stands at the edge with its figure, so the other years can be read."""
    rows = [r for r in rows if r.get("revenue")]
    if len(rows) < 3:
        return ""
    fin = kind in ("bank", "insurer", "broker")
    key = "roe" if fin else "ebit_margin" if any(r.get("ebit_margin") is not None for r in rows) else "net_margin"
    rev = [r["revenue"] for r in rows]
    m = [r.get(key) for r in rows]
    at = [None if v is None else min(max(v, -1.0), 1.0) for v in m]
    unit, div = ("亿", 1e8) if max(rev) < 1e12 else ("万亿", 1e12)
    y = scale(0, max(rev) / div * 1.1, H - PAD[3], PAD[1] + 8)
    known = [v for v in at if v is not None]
    lo, hi = min(known + [0]), max(known + [0.01]) * 1.15
    y2 = scale(lo, hi, H - PAD[3], PAD[1] + 8)
    bw = (W - PAD[0] - PAD[2]) / len(rows)
    body = axis_y(0, max(rev) / div * 1.1, y, lambda t: f"{t:,.0f}" if div == 1e8 else f"{t:.1f}")
    pts, over = [], ""
    for i, r in enumerate(rows):
        x0 = PAD[0] + i * bw
        body += (f'<rect x="{x0 + bw * 0.18:.1f}" y="{y(r["revenue"] / div):.1f}" width="{bw * 0.64:.1f}" '
                 f'height="{H - PAD[3] - y(r["revenue"] / div):.1f}" fill="#c7d2fe"/>'
                 f'<text x="{x0 + bw / 2:.1f}" y="{H - 12}" text-anchor="middle" fill="{GREY}">{r["period"][:4]}</text>')
        if m[i] is not None:
            pts.append((x0 + bw / 2, y2(at[i])))
            over += (f'<text x="{x0 + bw / 2:.1f}" y="{y2(at[i]) - 6:.1f}" text-anchor="middle" fill="{RED}" font-size="10" '
                     f'stroke="#fff" stroke-width="3" paint-order="stroke">{m[i]:.0%}</text>')
    body += line([p[0] for p in pts], [p[1] for p in pts], RED, 1.6)
    label = {"roe": "ROE", "ebit_margin": "营业利润率", "net_margin": "净利率"}[key]
    return frame(body + over + legend([(f"营收（{unit}{CUR.get(rows[-1].get('currency'), '')}）", "#c7d2fe"), (label, RED)]))


def band(series: dict, key: str) -> str:
    """The P/E (or P/B) by month over its own history, with its median and the range half of the months lie in. A month without a
    profit leaves a gap, and one whose profit was next to nothing (Gartner 2018: 3,300 times) runs out of the frame's top."""
    s = pd.Series(series.get(key) or [], index=series.get("month") or [], dtype=float)
    s = s.where(s > 0).groupby(level=0).last()
    if (known := s.dropna()).size < 24:
        return ""
    s = s.reindex(pd.period_range(known.index[0], known.index[-1], freq="M").astype(str))
    low, med, high = (float(q) for q in known.quantile([0.25, 0.5, 0.75]))
    lo, hi = float(known.min()) * 0.9, min(float(known.max()) * 1.1, 3 * high)
    x, y = scale(0, len(s) - 1, PAD[0], W - PAD[2]), scale(lo, hi, H - PAD[3], PAD[1] + 8)
    body = axis_y(lo, hi, y, lambda t: f"{t:.0f}" if hi > 10 else f"{t:.1f}")
    for v, dash in ((med, "4 3"), (high, "2 3"), (low, "2 3")):
        body += line([x(0), x(len(s) - 1)], [y(v), y(v)], GREY, 1, dash)
    at = pd.Series(range(len(s)), s.index)[s.notna()]
    for _, run in at.groupby((at.diff() > 1).cumsum()):
        body += line([x(i) for i in run], [y(min(s.iloc[i], hi)) for i in run], BLUE, 1.6)
    for i in range(0, len(s), max(len(s) // 6, 1)):
        body += f'<text x="{x(i):.1f}" y="{H - 12}" text-anchor="middle" fill="{GREY}">{s.index[i]}</text>'
    name = {"pe": "市盈率", "pb": "市净率"}[key]
    out = "；触及上沿的月份利润接近零，倍数不具参考意义" if known.max() > hi else ""
    return frame(body + legend([(f"{name}（中位数 {med:.1f} 倍，两条虚线之间为中间 50% 的月份{out}）", BLUE)]))
