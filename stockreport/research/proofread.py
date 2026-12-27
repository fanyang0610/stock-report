"""The checks on the report's words. An item is dropped for an unknown key, a quote (「…」) not verbatim in a source it
cites, a rating word of its own, any other figure not in a source it cites (a year may be any source's or key's), a
figure on the wrong side of its sentence, or no source and no key."""

import math
import re
from datetime import date

from stockreport import quotes

KEY = re.compile(r"\{([a-z0-9_]+)\}")
QUOTE = re.compile(r"「([^」]+)」")
NUMBER = re.compile(r"\d+(?:[.,]\d+)*")
N = "零〇一二两三四五六七八九十百千万亿"  # Chinese numerals: a run before a unit, a run of two or more with 十 / 百 / 千 / 万 / 亿, or a
CN_FIGURE = re.compile(rf"[{N}]*[{N[:-2]}][{N}]*(?:%|％|个?百分点|个点|点|成|倍|分之|万元|亿|元|美元|港元)|百分之[{N}]+|"  # fraction word
                       rf"(?=[{N}]{{2}})[{N}]*[十百千万亿][{N}]*|翻番|翻倍|一半|过半|半数")
ENGLISH = {r"(?<!first )(?<!second )(?<!first-)(?<!second-)\bhalf\b(?!.year)": "一半|过半|半数", r"\bbillions\b|multi-billion": "十亿(?:美元|元)?"}  # an English source's words for a figure -> ours
MONTHS = "January February March April May June July August September October November December".split()
UNIT_AFTER = re.compile(r"(\{[a-z0-9_]+\})\s*(?:万亿|亿|万)?(?:元|美元|港元)|(\{[a-z0-9_]+\})\s*(?:%|倍)")  # a unit after a key
DATE = re.compile(r"(?:19|20)\d\d-\d\d-\d\d|(?:(?:19|20)\d\d *年 *)?\d{1,2} *月 *\d{1,2} *日|(?:19|20)\d\d *年 *\d{1,2} *月")
AHEAD_1_3 = re.compile(r"未来\s*1\s*[-至到]\s*3\s*年")  # the outlook's own horizon
RATING_WORDS = re.compile(r"买入|卖出|增持|减持|强烈推荐|建议(买|卖|持有)")
MODELS = ("会员费", "平台佣金", "高周转薄利", "其他")  # quality-screen's exemption C: the business models it names
AMOUNTS = {"target": "目标|我们|本报告", "street_target": "目标|市场|一致|券商", "price": "现价|股价|价格|收盘|当前", "market_cap": "市值",  # the keys that are an
           "high_52w": "52|最高|高点", "low_52w": "52|最低|低点", "revenue_ttm": "营收|收入|销售", "ni_ttm": "利润|净利|盈利|赚",  # amount of
           "latest_rev_growth": "营收|收入|销售", "latest_ni_growth": "利润|净利|盈利", "growth_needed": "撑|需|要|够|隐含|能否|接近|靠拢", "growth_used": "估值|我们|假设|用|本报告",
           **{f"{x}_growth_{i}": said for x, said in (("sales", "营收|收入|销售"), ("profit", "利润|净利|盈利")) for i in (2, 3)},
           "net_margin_5y": "净利", "gross_margin_5y": "毛利", "roe_latest": "ROE|净资产收益率", "roe_5y": "ROE|净资产收益率|平均",
           **dict.fromkeys(("pe_usual", "ps_usual", "usual_multiple"), "半年|六个月|6 ?个月|行业|一般|平时|平均|均值|历史|常态|回落至|回升至"), "pe_own": "年",
           **dict.fromkeys(("fair_value", "value_bear", "value_bull", "value_cash", "value_multiple"), "价值|估值|价格")}  # words that say which
GAPS = {"value_gap": "fair_value", "cash_gap": "value_cash", "upside": "target", "street_upside": "street_target"}  # each gap's own amount
VALUES = {"fair_value", "value_bear", "value_bull", "value_cash", "value_multiple", "target", "street_target"}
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


def check(text: str, cites, k: dict, lines: list[dict], years: set, also: str = "") -> str | None:
    """Why an item can't be shown (None when it can): rule 2's checks on its text and its cited sources (`also`: figures it may
    write out besides, the big moves' own)."""
    text = " ".join(str(text or "").split()).replace("{{", "{").replace("}}", "}")
    if not text:
        return "empty"
    if unknown := [x for x in KEY.findall(text) if x not in k] or re.findall(r"[{}][^{}]*", KEY.sub("", text)):  # {毛利率_5y} too
        return f"unknown key {unknown[0]}"
    for m in TWICE.finditer(text):  # a direction word before a figure that carries its own sign: 跌-45.4%, 低-31.3%
        shown = (k.get(m.group(2)) or ("", ""))[1] or ""
        if shown[:1] in "+-" and m.group(1) != "增长" and not (m.group(1) in RISE and shown[:1] == "+"):  # 增长 is also a measure's name: fill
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
    full = quotes.norm(" ".join([*src, also])).replace(",", "")
    if EMPTY.search(text):
        return "speaks of the material, not of the company"
    if TOO_SURE.search(text):
        return f"too sure: {TOO_SURE.search(text).group(0)}"
    if THEIRS.search(text):
        return "the forecast is the analysts', not the company's"
    for claim, words, why in CLAIMS:
        if re.search(claim, text) and not re.search(words, " ".join([*src, *(k[key][0] for key in KEY.findall(text))]), re.I):
            return f"{why}, which no cited source says"
    for q in quoted(text):  # verbatim in a source line (code adds the line to the item's sources), and Chinese
        if len(re.findall(r"[A-Za-z]{2,}", q)) >= 4 and not re.search(r"[\u4e00-\u9fff]", q):
            return f"English quote: {q[:30]}"
        if not any(quotes.norm(q) in quotes.norm(x["text"]) for x in lines):
            return f"quote not in a source: {q[:30]}"
    bare = KEY.sub(" ", QUOTE.sub(lambda m: " " if m.group(1) in quoted(text) else m.group(0),
                                  UNIT_AFTER.sub(lambda m: m.group(1) or m.group(2), text)))
    bare = DATE.sub(lambda m: " " if quotes.norm(m.group(0)) in years else m.group(0), AHEAD_1_3.sub(" ", bare))  # a date the material has
    if RATING_WORDS.search(bare.replace(k["rating"][1], "") if "rating" in k else bare):  # code's own rating may be named
        return "rating word"
    named_in = {x for key in KEY.findall(text) for x in NUMBER.findall(k[key][0])}  # 商业模式 5 项, 警戒线 -1.78: the key's own name
    spans = [(m.group(0), bare[m.end():m.end() + 10]) for m in NUMBER.finditer(bare)] + [(x, "") for x in CN_FIGURE.findall(bare)]
    for n, after in spans:
        token = quotes.norm(n).replace(",", "")
        if re.fullmatch(r"(19|20)\d\d", token) and token in years:
            continue
        if token in named_in or any(re.search(e, " ".join(src), re.I) and re.fullmatch(c, token) for e, c in ENGLISH.items()):
            continue
        if re.match(r"\s*(至\s*\d+\s*)?(年|个月|天)", after) and token in horizons(k):  # 近 5 年, 12 个月, 第 3 至 10 年: the keys' own
            continue
        if not (sourced(token, after, full) if token[0].isdigit() else token in full):
            return f"figure not in a cited source: {n}"
    if not src and not KEY.search(text) and not quoted(text) and not any(quotes.norm(x) in years for x in DATE.findall(text)):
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
    if m := FASTER.search(text):  # 利润增速快于营收: of the year forecast it names, else of the latest accounts (腾讯 had it both ways)
        pair = next((x for x in ((f"profit_growth_{n}", f"sales_growth_{n}") for n in (1, 2, 3)) if set(x) <= set(KEY.findall(text))),
                    ("latest_ni_growth", "latest_rev_growth"))
        x, y = (value_of(k[key][1]) if key in k else None for key in pair)
        if None not in (x, y) and (x <= y if m.group(1) in "快高" else x >= y):
            return f"comparison contradicts the figures: {pair[0]} {k[pair[0]][1]} vs {pair[1]} {k[pair[1]][1]}"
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


FASTER = re.compile(r"利润增速(?:持续|明显)?(快|高|慢|低)于(?:营收|收入)")
ASKED = (("pe_now", "pe_usual"), ("ps_now", "ps_usual"), ("growth_needed", "growth_used"))  # what today's price asks, and the usual


def other_side(field: str, text: str, k: dict) -> str | None:
    """A price that asks less than usual given as a reason against the company, or one that asks more as a reason for it
    (腾讯, 2026-12-27: a return above the one asked of its like was a main risk, the price's "optimism")."""
    rating = k.get("rating", ("", ""))[1]
    good = {"bull": True, "bear": False, "points": {"买入": True, "卖出": False}.get(rating), "risks": rating == "卖出"}.get(field)
    used = set(KEY.findall(text))
    dear = [value_of(k[a][1]) > value_of(k[b][1]) for a, b in ASKED if {a, b} <= used and None not in (value_of(k[a][1]), value_of(k[b][1]))]
    return "speaks for the other side" if good is not None and dear and all(x == good for x in dear) else None


OWN = r"(?:^|[ ，。；：（]|据|现有|已有|所给|提供的|上述|以上)"  # our working words open a clause: 原材料未回落 and 收入来源中 are the company's
EMPTY = re.compile(rf"{OWN}材料(?:中|里)?[均并尚暂]?(?:不足|未|没有)|未在材料|{OWN}来源(?:称|指出|显示|将|没有|未|中)")  # says that it has nothing to say
TOO_SURE = re.compile(r"安全边际|(?<!不)确定性(?:较|很)?[高强]|[较十]分?为?确定|必然|一定会|无忧|尚未(?:充分)?反映(?![在到][^，。；]{0,6}(?:预测|业绩|报表|利润|营收))")  # no report can promise it
THEIRS = re.compile(r"公司(?:预测|预计|指引|称)[^，。；]*\{(?:sales|profit)_growth_\d\}")  # the forecasts are the analysts' or ours
CLAIMS = (  # what the model likes to add from memory, a source's words for it, and why it is dropped without them
    (r"唯一|独家|(?<!反)垄断", r"唯一|独家|獨家|垄断|壟斷|\bsole\b|\bonly\b|exclusiv|monopol", "claims to be the only one"),
    (r"[高低优]于(?:同行|同业|行业)|领先(?:于)?(?:同行|同业)", r"同行|同业|同業|行业|行業|industry|peers|competitor", "compares with others"),
    (r"费用率|(?:商品|产品|收入)结构(?:的)?(?:改善|优化|升级)", r"费用率|結構|结构|\bmix\b|expense|SG&A", "explains the profit"))
MEETING = re.compile(r"说明会|业绩会|电话会|股东(?:周年)?大会|股东会")


def past(text: str, cites, lines: list[dict]) -> bool:
    """A meeting called more than a month before the newest source is no event ahead (长鑫科技's results meeting of October)."""
    days = [lines[i - 1]["date"] or "" for i in cites or [] if isinstance(i, int) and 1 <= i <= len(lines)]
    now = max((x["date"] or "" for x in lines), default="")
    if any(f"{y}-{int(m):02}" > now[:7] for y, m in re.findall(r"(20\d\d)\s*[-年]\s*(\d{1,2})", text)):  # it names its month, still ahead
        return False
    return bool(MEETING.search(text) and days and now and (date.fromisoformat(now) - date.fromisoformat(max(days) or now)).days > 30)


def quoted(text: str) -> list[str]:
    """The quotes to check verbatim: 「…」 of at least MIN_QUOTE characters (a shorter one is a term, read as words)."""
    return [q for q in QUOTE.findall(text) if len(quotes.norm(q)) >= quotes.MIN_QUOTE]


def material_dates(lines: list[dict], k: dict) -> set[str]:
    """The years and dates the material has (sources and keys): written, they aren't figures to check."""
    text = " ".join(f"{x['text']} {x['date'] or ''}" for x in lines) + " " + " ".join(" ".join(x) for x in k.values())
    out = set(re.findall(r"(?:19|20)\d\d", text)) | {quotes.norm(d) for d in DATE.findall(text)}
    for y, m, d in re.findall(r"((?:19|20)\d\d)-(\d\d)-(\d\d)", text):  # 2026-11-05 is also 11月5日
        out |= {f"{int(m)}月{int(d)}日", f"{y}年{int(m)}月{int(d)}日", f"{y}年{int(m)}月"}
    for month, day, year in re.findall(rf"({'|'.join(MONTHS)})\s+(?:(\d{{1,2}}),?\s+)?((?:19|20)\d\d)", text):  # April 2025: 2025年4月
        m = MONTHS.index(month) + 1
        out |= {f"{year}年{m}月"} | ({f"{year}年{m}月{int(day)}日", f"{m}月{int(day)}日"} if day else set())
    return out


def horizons(k: dict) -> set[str]:
    return {x for label, _ in k.values() for x in re.findall(r"(\d+)(?=\s*(?:至\s*\d+\s*)?(?:年|个月|天))", label)}


def fill(text: str, k: dict) -> str:
    """The keys' values in place (each carries its unit, so a unit written after a key is dropped; a word the value
    starts with isn't written twice before it either: Con Edison's 比市场目标价高 + 高 17.2%)."""
    text = " ".join(str(text).split()).replace("{{", "{").replace("}}", "}")
    text = UNIT_AFTER.sub(lambda m: m.group(1) or m.group(2), text)
    out, at = "", 0
    for m in KEY.finditer(text):  # a word the value ends with isn't written twice (42 家中 39 家看多 + 看多)
        value = k[m.group(1)][1]
        tails = [value[-n:] for n in range(min(4, len(value)), 1, -1)] + ([value[-1]] if value[-1:] in "元倍%位家年次星个项" else [])
        tail = next((t for t in tails if not re.search(r"\d", t) and text.startswith(t, m.end())), "")
        heads = [value[:n] for n in range(min(4, len(value)), 1, -1)] + ([value[0] + "出", value[0]] if value[:1] in "高低" else [value[0]] if value[:1] in "第约" else [])
        head = next((h for h in heads if not re.search(r"\d", h) and text[at:m.start()].endswith(h)), "")
        said = k[m.group(1)][0].split("（")[0]  # a figure used as a noun takes its name (若{fcf_yield}回升: 若自由现金流收益率（2.1%）回升)
        noun = named(text, m) and re.match(r"[+-]?[\d.,]+(?:%|倍)$", value)
        lead = text[at:m.start() - len(head)]
        if day := re.match(r"(\d{4})-(\d\d)-(\d\d)", value):  # nor the date it starts with, however written (2026年11月4日单日上涨)
            y, mm, d = map(int, day.groups())
            lead = re.sub(rf"(?:{day.group(0)}|{y}\s*年\s*{mm}\s*月\s*{d}\s*日)\s*(?:单日|当日|前\s*5\s*个交易日)?(?:累计)?(?:上涨|下跌|涨跌)?\s*$", "", lead)
        if (moved := re.search(r"涨跌幅?(?:为)?\s*$", lead)) and value[0] in "+-":  # 股价涨跌-35.0%: 股价下跌 35.0%
            lead, value = lead[:moved.start()] + ("上涨" if value[0] == "+" else "下跌"), value[1:]
        if value[0] == "-" and lead.endswith("增长"):  # 利润增长-0.2%: 利润下降 0.2% (腾讯's flat forecast was dropped for it)
            lead, value = lead[:-2].removesuffix("负") + "下降", value[1:]
        if value[0] == "+" and re.search(r"(上涨|增长|增加|涨|增|高)\s*$", lead):  # 增长+71.7%: the word says it
            value = value[1:]
        out += lead + (f"{said}（{value}）" if noun else value)
        at = m.end() + len(tail)
    return out + text[at:]


def spaced(text: str) -> str:
    """The report's own spacing: a space between Chinese and a figure or a Latin word, none before a unit (近 5 年, 141.83美元)."""
    text = re.sub(r"(?<=[\u4e00-\u9fff])(?=[+-]?\d|[A-Za-z])|(?<=[A-Za-z0-9%])(?=[\u4e00-\u9fff])", " ", text)
    return re.sub(r"(?<=\d) (?=(?:元|美元|港元|亿|万|倍))", "", text).replace("A 股", "A股").replace("有报道称公司称", "有报道称公司")


SUMMARY = ("points", "risks", "brokers")  # page 1 sums up the cases written out later, and the brokers' part weighs their facts: these may repeat
COPIED = 0.7  # of two parts of the report: copied items shared 0.74 to 1.0 of their pairs, one subject seen twice at most 0.67


def dates(text: str) -> set[tuple]:
    """The days a text names, however written (2027-01-27, 2027 年 1 月 27 日)."""
    return {tuple(map(int, x)) for x in re.findall(r"((?:19|20)\d\d)\s*[-年]\s*(\d{1,2})\s*[-月]\s*(\d{1,2})", text)}


SUBJECT = re.compile("竞争|估值|股息|派息|回购|会员|内控|供应链")  # one title each of a part's three (Microsoft's bear case had competition twice)


def repeats(field: str, a: dict, b: dict) -> bool:
    """Two items of one part saying the same: alike, or titles that open alike (客户集中与自研芯片, 客户集中与供应链: NVIDIA's
    bear case said one thing twice), or of one day: each event ahead and each big move of the price is its own."""
    if field in ("moves", "catalysts") and (dates(a["text"]) or dates(b["text"])):
        return bool(dates(a["text"]) & dates(b["text"]))
    if field == "brokers":  # two titles for up to three items: only their texts can repeat
        a, b = ({"raw": i["raw"].removeprefix(i.get("title") or "")} for i in (a, b))
    x, y = (quotes.norm(i.get("title") or (i["raw"] if field == "moat" else ""))[:4] for i in (a, b))
    p, q = (quotes.norm(i["raw"])[:12] for i in (a, b))
    about = set(SUBJECT.findall(a.get("title") or "")) & set(SUBJECT.findall(b.get("title") or ""))
    return bool(alike(a["raw"], b["raw"]) or len(x) == 4 and x == y or len(p) == 12 and p == q or about)


def alike(a: str, b: str, share: float = 0.45) -> bool:
    """Two items saying the same thing: their character pairs mostly shared (NVIDIA's report gave one point twice). In
    live reports one point given twice shared 0.52 of its pairs, the most alike distinct items 0.32."""
    pairs = lambda t: {t[i:i + 2] for i in range(len(t) - 1)}
    x, y = pairs(quotes.norm(a)), pairs(quotes.norm(b))
    return bool(x and y) and len(x & y) / min(len(x), len(y)) >= share


def verify(answer: dict, k: dict, lines: list[dict], years: set, log_to: list, said: list[str] = ()) -> dict:
    """The answer's items that pass check(), each {title?, text (filled), raw (with keys), src}; dropped ones logged. `said`: the
    items of the parts written before, which a new one mustn't copy (NVIDIA's outlook was a bull point again, word for word)."""
    out, moves = {}, " ".join(" ".join(x) for key, x in k.items() if key.startswith("move"))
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
            why = check(joined, it.get("src"), k, lines, years, moves if field == "moves" else "") or other_side(field, joined, k)
            if not why and field == "catalysts" and past(joined, it.get("src"), lines):
                why = "already happened"
            if not why and field == "moat" and any(x.startswith(("ret_", "rel_", "vol_", "pe_", "ps_")) for x in KEY.findall(joined)):
                why = "a price is no advantage and no threat to the business"
            if not why and field in ("bull", "bear", "points", "risks") and OURS & set(KEY.findall(joined)):
                why = "our own result as a reason"
            if why:
                log_to.append({"field": field, "why": why, "text": joined})
                continue
            src = [i for i in it.get("src") or [] if isinstance(i, int) and 1 <= i <= len(lines)]
            for q in quoted(joined):  # a quote's own line
                at = next(i for i, x in enumerate(lines, 1) if quotes.norm(q) in quotes.norm(x["text"]))
                src += [at] if at not in src else []
            item = {"title": spaced(fill(it.get("title") or "", k)), "text": spaced(fill(it.get("text") or "", k)), "src": src, "raw": joined}
            before = [] if field in SUMMARY else [*said, *(x["raw"] for part in out.values() if isinstance(part, list) for x in part)]
            if any(repeats(field, item, x) for x in kept) or any(alike(joined, x, COPIED) for x in before):
                log_to.append({"field": field, "why": "repeats an earlier item", "text": joined, "item": item})
                continue
            kept.append(item)
        out[field] = (kept[0] if kept else None) if single else kept
    return out
