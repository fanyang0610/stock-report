"""The checks on the report's words. An item is dropped for an unknown key, a quote (「…」) not verbatim in a source it
cites, a rating word of its own, any other figure not in a source it cites (a year may be any source's or key's), a
figure on the wrong side of its sentence, or no source and no key."""

import math
import re

from stockreport import quotes

KEY = re.compile(r"\{([a-z0-9_]+)\}")
QUOTE = re.compile(r"「([^」]+)」")
NUMBER = re.compile(r"\d+(?:[.,]\d+)*")
N = "零〇一二两三四五六七八九十百千万亿"  # Chinese numerals: a run before a unit, a run of two or more with 十 / 百 / 千 / 万 / 亿, or a
CN_FIGURE = re.compile(rf"[{N}]*[{N[:-2]}][{N}]*(?:%|％|个?百分点|个点|点|成|倍|分之|万元|亿|元|美元|港元)|百分之[{N}]+|"  # fraction word
                       rf"(?=[{N}]{{2}})[{N}]*[十百千万亿][{N}]*|翻番|翻倍|一半|过半|半数")
UNIT_AFTER = re.compile(r"(\{[a-z0-9_]+\})\s*(?:万亿|亿|万)?(?:元|美元|港元)|(\{[a-z0-9_]+\})\s*(?:%|倍)")  # a unit after a key
DATE = re.compile(r"(?:19|20)\d\d-\d\d-\d\d|(?:(?:19|20)\d\d年)?\d{1,2}月\d{1,2}日|(?:19|20)\d\d年\d{1,2}月")
RATING_WORDS = re.compile(r"买入|卖出|增持|减持|强烈推荐|建议(买|卖|持有)")
MODELS = ("会员费", "平台佣金", "高周转薄利", "其他")  # quality-screen's exemption C: the business models it names
AMOUNTS = {"target": "目标|我们", "street_target": "目标|市场|一致", "price": "现价|股价|价格|收盘|当前", "market_cap": "市值",  # the keys that are an
           "high_52w": "52|最高|高点", "low_52w": "52|最低|低点", "revenue_ttm": "营收|收入|销售", "ni_ttm": "利润|净利|盈利|赚",  # amount of
           "latest_rev_growth": "营收|收入|销售", "latest_ni_growth": "利润|净利|盈利", "growth_needed": "撑|需|要|够", "growth_used": "估值|我们|假设|用",
           **{f"{x}_growth_{i}": said for x, said in (("sales", "营收|收入|销售"), ("profit", "利润|净利|盈利")) for i in (2, 3)},
           **dict.fromkeys(("pe_usual", "ps_usual", "usual_multiple"), "半年|六个月|6 ?个月|同行业|一般|平时|平均"), "pe_own": "年",
           **dict.fromkeys(("fair_value", "value_bear", "value_bull", "value_cash", "value_sales", "value_book", "value_profit"), "价值|估值|价格")}  # words that say which
GAPS = {"value_gap": "fair_value", "cash_gap": "value_cash", "upside": "target", "street_upside": "street_target"}  # each gap's own amount
VALUES = {"fair_value", "value_bear", "value_bull", "value_cash", "value_sales", "value_book", "value_profit", "target", "street_target"}
PAST, AHEAD = {"ind_pe", "pe_own"}, {"pe_now", "pe_usual", "ps_now", "ps_usual", "street_multiple", "usual_multiple"}  # multiples of the past year's figures, of forecasts
OURS = {"fair_value", "value_gap", "value_bear", "value_bull", "confidence", "target", "upside", "expected_return", "ours_vs_street"}  # page 1 says them
NAMED = re.compile(r"(?:若|如果|且|或|一旦|除非)\s*$")  # a figure right after it takes its name (fill)
REASON = re.compile(r"(?:^|[。；;，,：:（(、]|因为|由于|依据|依据是|原因是|理由是|即)\s*$")  # before a key that is a whole sentence
SCALE = {"万亿": 1e12, "萬億": 1e12, "trillion": 1e12, "亿": 1e8, "億": 1e8, "billion": 1e9, "bn": 1e9, "百万": 1e6, "百萬": 1e6,
         "million": 1e6, "mn": 1e6, "万": 1e4, "萬": 1e4, "thousand": 1e3, "千": 1e3}
UNIT = re.compile(r"\s*(" + "|".join(SCALE) + ")", re.I)


def sourced(token: str, after: str, full: str) -> bool:
    """A written figure is in the cited sources, with its unit: the same digits beside the same scale word (or none in
    the source: a table's unit is in its head), or the same amount in another (RMB144.5 billion is 1445亿, not 144.5亿).
    """
    scale = lambda x: SCALE[m.group(1).lower()] if (m := UNIT.match(x)) else None
    said = scale(after)
    for m in NUMBER.finditer(full):
        there = scale(full[m.end():m.end() + 8])
        if m.group(0) == token and (there is None or there == (said or 1)):
            return True
        if said and there and re.fullmatch(r"[\d.]+", token + m.group(0)) and max(token.count("."), m.group(0).count(".")) < 2 \
                and math.isclose(float(token) * said, float(m.group(0)) * there, rel_tol=1e-9):
            return True
    return False


TWICE = re.compile(r"(?<!涨)(上涨|下跌|下降|增长|增加|减少|涨|跌|增|降|高|低)\s*\{(\w+)\}")  # 涨跌 is a change, no direction
SIDES = re.compile(r"((?<![比较对的])(?:现价|股价)(?:比[^，。；;！？]{0,12}?)?)?(高出?|低出?|的|是)\s*\{(\w+)\}")  # before a gap's key
RISE = {"上涨", "增长", "增加", "涨", "增", "高"}  # a rise word before a + figure reads right (营收年增+12%)


def check(text: str, cites, k: dict, lines: list[dict], years: set) -> str | None:
    """Why an item can't be shown (None when it can): rule 2's checks on its text and its cited sources."""
    text = " ".join(str(text or "").split()).replace("{{", "{").replace("}}", "}")
    if not text:
        return "empty"
    if unknown := [x for x in KEY.findall(text) if x not in k]:
        return f"unknown key {unknown[0]}"
    for m in TWICE.finditer(text):  # a direction word before a figure that carries its own sign: 跌-45.4%, 低-31.3%
        shown = (k.get(m.group(2)) or ("", ""))[1] or ""
        if shown[:1] in "+-" and not (m.group(1) in RISE and shown[:1] == "+"):
            return f"direction twice: {m.group(1)}{{{m.group(2)}}} is {shown}"
    for m in SIDES.finditer(text):  # a gap says which side is higher itself (内在价值比现价低 72.5%): 现价高出 + 低 72.5%, 是现价的 + 高 69.9%
        shown = (k.get(m.group(3)) or ("", ""))[1] or ""
        if re.match("[高低] ", shown) and (m.group(1) or m.group(2)[0] != shown[0]):
            return f"direction twice: {m.group(2)}{{{m.group(3)}}} is {shown}, {k[m.group(3)][0]}"
    for part in re.split(r"[。；;！？]", text):  # a key standing in for another amount (Baker Hughes' order guidance "raised to
        for m in KEY.finditer(part):  # {target}", a flat "sold at {high_52w} a square foot")
            clause = re.split("[，,]", part[:m.start()])[-1] + re.split("[，,]", part[m.end():])[0]  # 目标价{price}，现价{target}
            before = [x.group(1) for x in KEY.finditer(part[:m.start()]) if x.group(1) in VALUES]
            if before and before[-1] != GAPS.get(m.group(1), before[-1]):
                return f"key for another figure: {{{m.group(1)}}} is {k[m.group(1)][0]}, not {k[before[-1]][0]}'s"
            if m.group(1) in AMOUNTS and not named(part, m) and not re.search(AMOUNTS[m.group(1)], KEY.sub("", clause)):
                return f"key for another figure: {{{m.group(1)}}} is {k[m.group(1)][0]}"
            if m.group(1) == "rating_why" and not REASON.search(part[:m.start()]):
                return f"a sentence inside a sentence: {{{m.group(1)}}}"
    src = [lines[i - 1]["text"] for i in cites or [] if isinstance(i, int) and 1 <= i <= len(lines)]
    full = quotes.norm(" ".join(src)).replace(",", "")
    for q in quoted(text):  # verbatim in a source line (code adds the line to the item's sources), and Chinese
        if len(re.findall(r"[A-Za-z]{2,}", q)) >= 4 and not re.search(r"[\u4e00-\u9fff]", q):
            return f"English quote: {q[:30]}"
        if not any(quotes.norm(q) in quotes.norm(x["text"]) for x in lines):
            return f"quote not in a source: {q[:30]}"
    bare = KEY.sub(" ", QUOTE.sub(lambda m: " " if m.group(1) in quoted(text) else m.group(0),
                                  UNIT_AFTER.sub(lambda m: m.group(1) or m.group(2), text)))
    bare = DATE.sub(lambda m: " " if quotes.norm(m.group(0)) in years else m.group(0), bare)  # a date the material has
    if RATING_WORDS.search(bare.replace(k["rating"][1], "") if "rating" in k else bare):  # code's own rating may be named
        return "rating word"
    spans = [(m.group(0), bare[m.end():m.end() + 10]) for m in NUMBER.finditer(bare)] + [(x, "") for x in CN_FIGURE.findall(bare)]
    for n, after in spans:
        token = quotes.norm(n).replace(",", "")
        if re.fullmatch(r"(19|20)\d\d", token) and token in years:
            continue
        if re.match(r"\s*(年|个月)", after) and token in horizons(k):  # 近 5 年, 12 个月: the keys' own horizons
            continue
        if not (sourced(token, after, full) if token[0].isdigit() else token in full):
            return f"figure not in a cited source: {n}"
    if not src and not KEY.search(text) and not quoted(text):
        return "no source and no key"
    used = set(KEY.findall(text))
    if used & AHEAD and (used & PAST and "pe_ttm" not in used or "ps" in used):
        return "compares different measures: a multiple of the past twelve months vs one of forecasts"
    return contradicts(text, k)


def named(text: str, m: re.Match) -> bool:
    """A figure that fill() gives its own name: right after 若, 且 or 或, or joined by 和 to one that has it."""
    if NAMED.search(text[:m.start()]):
        return bool(re.fullmatch(r"\{\w+\}", m.group(0)))
    last = next((x for x in reversed(list(KEY.finditer(text[:m.start()]))) if re.fullmatch(r"\s*[和与、]\s*", text[x.end():m.start()])), None)
    return last is not None and named(text, last)


HIGHER = re.compile(r"(远|明显|显著)?(高于|超过|大于|高出)")
LOWER = re.compile(r"(远|明显|显著)?(低于|小于|不及|落后于)")


def value_of(shown: str) -> float | None:
    """The number in a key's shown value (+11.9% -> 11.9, 22.1倍 -> 22.1, 1,453.00元 -> 1453), None for text."""
    m = re.fullmatch(r"\s*([+-]?[\d,]+(?:\.\d+)?)\s*(%|倍|万亿|亿)?.*", shown or "")
    if not m:
        return None
    return float(m.group(1).replace(",", "")) * {"万亿": 1e12, "亿": 1e8}.get(m.group(2), 1)


def contradicts(text: str, k: dict) -> str | None:
    """A comparison between two keys that their values contradict ({a} 高于 {b} while a < b): the words can't be
    checked for meaning, but a direction between two of code's figures can."""
    for clause in re.split(r"[。；;！？]", text):
        found = [(m.start(), m.group(1)) for m in KEY.finditer(clause)]
        for (i, a), (j, b) in zip(found, found[1:]):
            between = clause[i:j]
            x, y = value_of(k[a][1]), value_of(k[b][1])
            if x is None or y is None or not (HIGHER.search(between) or LOWER.search(between)):
                continue
            ma, mb = (re.search(r"市盈率|市净率|市销率|股息率|ROE|利润率|增长|资本成本|股权成本", k[key][0]) for key in (a, b))
            if ma and mb and ma.group(0) != mb.group(0):
                return f"compares different measures: {k[a][0]} vs {k[b][0]}"
            if HIGHER.search(between) and x <= y or LOWER.search(between) and x >= y:
                return f"comparison contradicts the figures: {a} {k[a][1]} vs {b} {k[b][1]}"
    return None


def quoted(text: str) -> list[str]:
    """The quotes to check verbatim: 「…」 of at least MIN_QUOTE characters (a shorter one is a term, read as words)."""
    return [q for q in QUOTE.findall(text) if len(quotes.norm(q)) >= quotes.MIN_QUOTE]


def material_dates(lines: list[dict], k: dict) -> set[str]:
    """The years and dates the material has (sources and keys): written, they aren't figures to check."""
    text = " ".join(f"{x['text']} {x['date'] or ''}" for x in lines) + " " + " ".join(" ".join(x) for x in k.values())
    out = set(re.findall(r"(?:19|20)\d\d", text)) | {quotes.norm(d) for d in DATE.findall(text)}
    for d in re.findall(r"(?:19|20)\d\d-(\d\d)-(\d\d)", text):  # 2026-11-05 is also 11月5日
        out.add(f"{int(d[0])}月{int(d[1])}日")
    return out


def horizons(k: dict) -> set[str]:
    return {x for label, _ in k.values() for x in re.findall(r"(\d+)\s*(?:年|个月)", label)}


def fill(text: str, k: dict) -> str:
    """The keys' values in place (each carries its unit, so a unit written after a key is dropped; a word the value
    starts with isn't written twice before it either: Con Edison's 比市场目标价高 + 高 17.2%)."""
    text = " ".join(str(text).split()).replace("{{", "{").replace("}}", "}")
    text = UNIT_AFTER.sub(lambda m: m.group(1) or m.group(2), text)
    out, at = "", 0
    for m in KEY.finditer(text):  # a word the value ends with isn't written twice (42 家中 39 家看多 + 看多)
        value = k[m.group(1)][1]
        tails = [value[-n:] for n in range(min(4, len(value)), 1, -1)] + ([value[-1]] if value[-1:] in "元倍%位家年次星个" else [])
        tail = next((t for t in tails if not re.search(r"\d", t) and text.startswith(t, m.end())), "")
        heads = [value[:n] for n in range(min(4, len(value)), 1, -1)] + ([value[0] + "出", value[0]] if value[:1] in "高低" else [value[0]] if value[:1] in "第约" else [])
        head = next((h for h in heads if not re.search(r"\d", h) and text[at:m.start()].endswith(h)), "")
        said = k[m.group(1)][0].split("（")[0]  # a figure used as a noun takes its name (若{fcf_yield}回升: 若自由现金流收益率（2.1%）回升)
        noun = named(text, m) and re.match(r"[+-]?[\d.,]+(?:%|倍)$", value)
        lead = text[at:m.start() - len(head)]
        if day := re.match(r"\d{4}-\d\d-\d\d", value):  # nor the date it starts with
            lead = re.sub(rf"{day.group(0)}\s*(?:单日|当日)?\s*$", "", lead)
        out += lead + (f"{said}（{value}）" if noun else value)
        at = m.end() + len(tail)
    return out + text[at:]


def alike(a: str, b: str, share: float = 0.45) -> bool:
    """Two items saying the same thing: their character pairs mostly shared (NVIDIA's report gave one point twice). In
    live reports one point given twice shared 0.52 of its pairs, the most alike distinct items 0.32."""
    pairs = lambda t: {t[i:i + 2] for i in range(len(t) - 1)}
    x, y = pairs(quotes.norm(a)), pairs(quotes.norm(b))
    return bool(x and y) and len(x & y) / min(len(x), len(y)) >= share


def verify(answer: dict, k: dict, lines: list[dict], years: set, log_to: list) -> dict:
    """The answer's items that pass check(), each {title?, text (filled), raw (with keys), src}; dropped ones logged."""
    out = {}
    for field, items in answer.items():
        if isinstance(items, str):  # only the business model's word is a bare string; any other string is dropped
            if field == "model" and items in MODELS:
                out[field] = items
            elif items:
                log_to.append({"field": field, "why": "not an item", "text": items})
            continue
        single = isinstance(items, dict)
        kept = []
        for it in [items] if single else items or []:
            if not isinstance(it, dict):
                continue
            joined = f"{it.get('title') or ''} {it.get('text') or ''}".strip()
            why = check(joined, it.get("src"), k, lines, years) or ("our own result as a reason" if field in ("bull", "bear", "points", "risks") and OURS & set(KEY.findall(joined)) else None) or ("repeats an earlier item" if any(alike(joined, x["raw"]) for x in kept) else None)
            if why:
                log_to.append({"field": field, "why": why, "text": joined})
                continue
            src = [i for i in it.get("src") or [] if isinstance(i, int) and 1 <= i <= len(lines)]
            for q in quoted(joined):  # a quote's own line
                at = next(i for i, x in enumerate(lines, 1) if quotes.norm(q) in quotes.norm(x["text"]))
                src += [at] if at not in src else []
            kept.append({"title": fill(it.get("title") or "", k), "text": fill(it.get("text") or "", k), "src": src,
                         "raw": joined})
        out[field] = (kept[0] if kept else None) if single else kept
    return out
