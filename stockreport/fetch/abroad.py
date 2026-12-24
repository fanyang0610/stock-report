"""Where the foreign companies listed in the US do their business (docs/PLAN.md, "The lists"): how much of a company's sales
its latest annual report shows outside its own country. A company run from the US that files a US company's annual
report (10-K) has no such share: it counts in full, as every American one. Read from SEC (submissions, and the annual
report's XBRL), one row a company, again every REFRESH_DAYS."""

import logging
import re
from datetime import date

import pandas as pd

from stockreport.config import DATA
from stockreport.fetch import nasdaq, sec, stale, upsert_each

log = logging.getLogger(__name__)
TABLE = DATA / "fundamentals" / "us_abroad.csv.gz"
REFRESH_DAYS = 90
US = "United States"
STATES = set("AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA "
             "RI SC SD TN TX UT VT VA WA WV WI WY DC PR".split())  # SEC's address codes; other countries have their own
EUROPE, ASIA = r"europe|emea|eucan", r"asia|apac"
LATIN, NORTH = r"latin america|south america|mercosur", r"north america|^(total )?americas"
# a country as Nasdaq and SEC write it: its ISO code, its name in the report, how filings name it, the region it is in
COUNTRIES = {
    "Canada": ("CA", "加拿大", "canad", NORTH), "Mexico": ("MX", "墨西哥", "mexic", LATIN), "Brazil": ("BR", "巴西", "brazil", LATIN),
    "Argentina": ("AR", "阿根廷", "argentin", LATIN), "Chile": ("CL", "智利", "chile", LATIN), "Colombia": ("CO", "哥伦比亚", "colombia", LATIN),
    "Peru": ("PE", "秘鲁", "peru", LATIN), "Uruguay": ("UY", "乌拉圭", "uruguay", LATIN), "Bermuda": ("BM", "百慕大", "bermuda", NORTH),
    "Cayman Islands": ("KY", "开曼群岛", "cayman", NORTH), "United Kingdom": ("GB", "英国", r"united kingdom|\bu\.?k\b|great britain", EUROPE),
    "Ireland": ("IE", "爱尔兰", "ireland|irish", EUROPE), "Netherlands": ("NL", "荷兰", "netherlands", EUROPE),
    "Switzerland": ("CH", "瑞士", "switzerland|swiss", EUROPE), "France": ("FR", "法国", "france", EUROPE), "Germany": ("DE", "德国", "german", EUROPE),
    "Italy": ("IT", "意大利", "italy", EUROPE), "Spain": ("ES", "西班牙", "spain|iberia", EUROPE), "Belgium": ("BE", "比利时", "belgium", EUROPE),
    "Denmark": ("DK", "丹麦", "denmark", EUROPE), "Norway": ("NO", "挪威", "norway", EUROPE), "Finland": ("FI", "芬兰", "finland", EUROPE),
    "Sweden": ("SE", "瑞典", "sweden", EUROPE), "Luxembourg": ("LU", "卢森堡", "luxembourg", EUROPE),
    "China": ("CN", "中国", r"china|\bprc\b", ASIA), "Hong Kong": ("HK", "中国香港", "hong kong", ASIA), "Taiwan": ("TW", "中国台湾", "taiwan", ASIA),
    "Japan": ("JP", "日本", "japan", ASIA), "South Korea": ("KR", "韩国", "korea", ASIA), "India": ("IN", "印度", "india", ASIA),
    "Singapore": ("SG", "新加坡", "singapore", ASIA), "Kazakhstan": ("KZ", "哈萨克斯坦", "kazakhstan", ASIA),
    "Australia": ("AU", "澳大利亚", "australia", ASIA), "Israel": ("IL", "以色列", "israel", "middle east|emea"),
    "South Africa": ("ZA", "南非", "south africa", "africa|emea")}
OWN = r"domicile|domestic"
AMERICA = r"united states|\bu\.?s\.?a?\b"
APART = r"exclud|except|other than|\bnon-|foreign"  # "Asia excluding Japan" is not Japan
PLACE = re.compile("|".join([EUROPE, ASIA, LATIN, NORTH, AMERICA, "middle east|africa|rest of|other|international", *(c[2] for c in COUNTRIES.values())]))


def home(listed: str | None, state: str | None, described: str | None, form: str | None) -> str:
    """The company's country: Nasdaq's, but the US for one run from there that files a 10-K (Ovintiv, in Denver, is
    Canadian to Nasdaq), and SEC's address for a foreign filer Nasdaq calls American (Fortis, Sea)."""
    abroad = state not in STATES
    if form == "10-K" and not abroad:
        return US
    if listed and listed != US:
        return listed
    where = str(described or "").split(", ")[-1]
    return where if form in ("20-F", "40-F") and abroad and where in COUNTRIES else US


def outside(items: list[tuple[str, float]], country: str) -> float | None:
    """The share of a table of sales by place (its parts add up to the whole) earned outside `country`: all but the
    lines that name it, else but the region it is in. None for a table whose lines aren't places."""
    names = [(name.lower().replace("[member]", "").strip(), share) for name, share in items]
    if country not in COUNTRIES or not names or not all(PLACE.search(n) for n, _ in names):
        return None
    _, _, own, region = COUNTRIES[country]
    found = lambda pattern: [s for n, s in names if re.search(pattern, n) and not re.search(APART, n)]
    return min(1.0, max(0.0, 1 - sum(found(f"{own}|{OWN}") or found(region))))


def tagged(facts: list[dict], country: str) -> tuple[float | None, float | None]:
    """Without a full table: (the sales of the single countries the report names beside its own, the US's), as shares
    of the total. At least that much is outside; what isn't named is not counted."""
    from stockreport.research.segments import AXES, REVENUE
    best, iso = (None, None), COUNTRIES.get(country, ("",))[0]
    for c in REVENUE:
        whole = {f["end"]: f["value"] for f in facts if f["concept"] == c and not f["dims"] and f["value"] > 0}
        if not whole:
            continue
        end = max(whole)
        by = {next(iter(f["dims"].values())): f["value"] / whole[end] for f in facts
              if f["concept"] == c and f["end"] == end and len(f["dims"]) == 1 and next(iter(f["dims"])) in AXES["region"]}
        named = {k.split(":")[1]: v for k, v in by.items() if k.startswith("country:") and k != f"country:{iso}"}
        if named and (best[0] is None or sum(named.values()) > best[0]):
            best = (min(1.0, sum(named.values())), named.get("US"))
    return best


def company(http, job: tuple[str, int, str | None, date]) -> dict:
    code, cik, listed, today = job
    s = http.get(sec.SUBMISSIONS.format(cik=cik)).json()
    at = (s.get("addresses") or {}).get("business") or {}
    form = next((f for f in s["filings"]["recent"]["form"] if f in sec.ANNUAL_FORMS), None)
    country = home(listed, at.get("stateOrCountry"), at.get("stateOrCountryDescription"), form)
    row = {"code": code, "home": country, "form": form, "abroad": 1.0 if country == US else 0.0, "us": None, "shown": country == US}
    if country == US and listed in (US, "", None):
        return row
    from stockreport.research import segments
    facts, labels, _ = segments.annual_facts(code, today)
    table = segments.breakdowns(facts, labels) if facts else pd.DataFrame(columns=segments.COLUMNS)
    country = listed if country == US else country  # an address in the US beside a table: Freedom Holding, 84% Kazakhstan
    for by in ("region", "segment"):
        t = table[(table["by"] == by) & table["share"].notna()]
        t = t[t["period"] == t["period"].max()]
        share = outside(list(zip(t["item"], t["share"])), country)
        if share is not None:
            us = [s for n, s in zip(t["item"], t["share"]) if re.search(AMERICA, n.lower()) and not re.search(APART, n.lower())]
            return row | {"home": country, "abroad": share, "us": min(1.0, sum(us)) if us else None, "shown": True}
    if row["home"] == US:
        return row
    share, us = tagged(facts, country)
    return row if share is None else row | {"abroad": share, "us": us, "shown": True}


def update(today: date, codes: list[str]) -> None:
    ciks = sec.load_ciks()
    listed = nasdaq.load_list().drop_duplicates("code").set_index("code")["country"]
    todo = [(c, int(ciks[c]), listed.get(c) if isinstance(listed.get(c), str) else None, today)
            for c in stale(TABLE, codes, today, REFRESH_DAYS, spread=True) if c in ciks.index]
    upsert_each(TABLE, sec.make_http, company, todo, today, 4, "business abroad")


def load() -> pd.DataFrame:
    """By code: home, abroad (1 for an American company; a foreign one whose report shows no country's sales has 0), us."""
    if not TABLE.exists():
        return pd.DataFrame(columns=["home", "abroad", "us", "shown"])
    return pd.read_csv(TABLE, dtype={"code": str}).set_index("code")[["home", "abroad", "us", "shown"]]


def line(r: dict) -> str:
    """A foreign company's line on its card."""
    if r.get("home") in (None, US) or pd.isna(r.get("home")):
        return ""
    name = COUNTRIES.get(r["home"], ("", r["home"]))[1]
    if str(r.get("shown")) != "True":
        return f"总部在{name}，年报里读不到分国家的收入"
    us = f"，其中美国 {r['us']:.0%}" if r.get("us") is not None and pd.notna(r.get("us")) else ""
    share = "几乎全部" if r["abroad"] >= 0.995 else f"至少 {r['abroad']:.0%} "
    return f"总部在{name}，{share}的收入来自当地以外{us}"
