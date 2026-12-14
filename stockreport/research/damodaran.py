"""Damodaran's datasets (pages.stern.nyu.edu/~adamodar/pc/datasets, .xls read with xlrd, parsed in memory), refreshed
after each January and July update: country equity risk premiums; per region (US, China, Global) each industry's beta,
unlevered beta, debt to equity, tax rate, margins, sales to invested capital, cost of equity and of capital; the
interest-cover -> rating -> default-spread tables; and his own classification of every listed company into those
industries (indname.xls, 22 MB, kept by code for CN, HK and US listings and by name for the rest, whose home lines
ADRs match: stage 49b), so no industry map is typed by hand. And, each
month, the market premium on his home page (premium, stage 39), which the tables carry only as of January."""

import logging
import re
from datetime import date, datetime
from functools import lru_cache

import pandas as pd
import xlrd

from stockreport.fetch import Http, write
from stockreport.research import ROOT

log = logging.getLogger(__name__)
URL = "https://pages.stern.nyu.edu/~adamodar/pc/datasets/{}"
HOME = "https://pages.stern.nyu.edu/~adamodar/New_Home_Page/home.htm"
FOLDER = ROOT / "damodaran"
PREMIUM = FOLDER / "premium.csv"  # one row a month: date, erp, low, high, treasury, fetched
REGIONS = {"US": "", "China": "China", "Global": "Global"}  # region -> file suffix (US: betas.xls, margin.xls, ...)
MIN_FIRMS = 10  # a regional industry average over fewer firms is too thin to use: the global one replaces it
COLUMNS = {  # file stem -> (column name, header prefix), matched case-insensitively on the 'Industry Name' row
    "beta": [("firms", "number of firms"), ("beta", "beta"), ("de", "d/e ratio"), ("tax", "effective tax"),
             ("unlevered_beta", "unlevered beta"), ("cash_firm", "cash/firm value"),
             ("unlevered_beta_cash", "unlevered beta corrected")],
    "margin": [("gross_margin", "gross margin"), ("net_margin", "net margin"), ("op_margin", "pre-tax unadjusted"),
               ("ebitda_margin", "ebitda/sales")],
    "capex": [("capex_sales", "net cap ex/sales"), ("sales_to_capital", "sales/ invested capital")],
    "wacc": [("cost_of_equity", "cost of equity"), ("cost_of_debt", "cost of debt"), ("debt_weight", "d/(d+e)"),
             ("cost_of_capital", "cost of capital")]}
EXCHANGES = {"SHSE": "cn", "SZSE": "cn", "BJSE": "cn", "SEHK": "hk", "NasdaqGS": "us", "NasdaqGM": "us", "NasdaqCM": "us",
             "NYSE": "us", "NYSEAM": "us", "NYSEArca": "us"}


def due(today: date) -> date:
    """The latest refresh point: Damodaran updates his datasets in early January and the risk premiums again in July."""
    points = [date(today.year, 1, 15), date(today.year, 7, 15)]
    past = [p for p in points if p <= today]
    return past[-1] if past else date(today.year - 1, 7, 15)


def book(content: bytes) -> xlrd.book.Book:
    return xlrd.open_workbook(file_contents=content, on_demand=True)


def industry_sheet(content: bytes, spec: list[tuple[str, str]]) -> pd.DataFrame:
    """The 'Industry Averages' sheet: the header row starts with 'Industry Name'; data rows until a blank name."""
    s = book(content).sheet_by_name("Industry Averages")
    top = next(r for r in range(s.nrows) if str(s.cell_value(r, 0)).strip() == "Industry Name")
    heads = [str(h).strip().lower() for h in s.row_values(top)]
    cols = {name: next(i for i, h in enumerate(heads) if h.startswith(prefix)) for name, prefix in spec}
    rows = []
    for r in range(top + 1, s.nrows):
        name = str(s.cell_value(r, 0)).strip()
        if not name:
            break
        rows.append({"industry": name} | {k: pd.to_numeric(s.cell_value(r, i), errors="coerce") for k, i in cols.items()})
    return pd.DataFrame(rows)


def countries(content: bytes) -> pd.DataFrame:
    """'ERPs by country': each country's total equity risk premium and country risk premium (rating-based), its
    sovereign rating and default spread."""
    s = book(content).sheet_by_name("ERPs by country")
    top = next(r for r in range(s.nrows) if str(s.cell_value(r, 0)).strip() == "Country")
    rows = []
    for r in range(top + 1, s.nrows):
        v = s.row_values(r)
        if not str(v[0]).strip():
            break
        rows.append({"country": str(v[0]).strip(), "region": v[1], "rating": v[2], "default_spread": v[3], "erp": v[4], "crp": v[5]})
    df = pd.DataFrame(rows)
    return df.assign(**{k: pd.to_numeric(df[k], errors="coerce") for k in ("default_spread", "erp", "crp")})


def ratings(content: bytes) -> pd.DataFrame:
    """The synthetic rating tables: interest cover from `low` to `high` -> rating and default spread, one table each for
    large non-financial firms, financial firms, smaller and riskier firms (and infrastructure)."""
    s, rows = book(content).sheet_by_index(0), []
    for r in range(s.nrows):
        for c in range(2, s.ncols):
            if str(s.cell_value(r, c)).strip() != "Rating is":
                continue
            label = next(str(s.cell_value(k, c - 2)) for k in range(r - 1, max(r - 4, -1), -1)
                         if str(s.cell_value(k, c - 2)).startswith("For "))  # "For large non-...", "For financial ..."
            kind = label.split()[1].lower()
            for k in range(r + 1, s.nrows):
                low, high, rating, spread = s.row_values(k)[c - 2:c + 2]
                if rating == "":
                    break
                rows.append({"table": kind, "low": low, "high": high, "rating": rating, "spread": spread})
    return pd.DataFrame(rows)


def code_of(ticker: str) -> tuple[str, str] | None:
    exchange, _, symbol = ticker.partition(":")
    market = EXCHANGES.get(exchange)
    if not market or not symbol:
        return None
    return market, symbol.zfill(5) if market == "hk" else symbol


def companies(content: bytes) -> tuple[pd.DataFrame, pd.DataFrame]:
    """His CN, HK and US listings by code; and every other listing by its name's key (abroad: the home lines of the ADRs
    he lists only at home, stage 49b)."""
    s, rows, other = book(content).sheet_by_name("By company name"), [], []
    for r in range(1, s.nrows):
        name, ticker, industry, sector, _, country, _, sub = s.row_values(r)[:8]
        row = {"industry": industry, "sector": sector, "country": country, "region": sub}
        if found := code_of(str(ticker)):
            rows.append({"market": found[0], "code": found[1]} | row)
        elif key := name_key(re.sub(r"\s*\([^()]*:[^()]*\)\s*$", "", str(name))):  # "Novo Nordisk A/S (CPSE:NOVO B)"
            other.append({"key": key} | row)
    return pd.DataFrame(rows).drop_duplicates(["market", "code"]), pd.DataFrame(other)


LEGAL = {"a", "s", "as", "ag", "plc", "ltd", "limited", "co", "company", "corp", "corporation", "inc", "incorporated",
         "sa", "nv", "n", "v", "se", "spa", "ab", "asa", "oyj", "the", "kk", "tbk", "pt", "bhd", "berhad", "adr", "ads",
         "sponsored", "cv", "sab", "de", "kgaa", "publ"}  # legal forms and ADR words, dropped from a name's key


def name_key(name: str) -> str:
    """A company name without case, punctuation and legal forms: SEC's "NOVO NORDISK A S" and Damodaran's "Novo Nordisk
    A/S" are both "novo nordisk"; "Taiwan Semiconductor Manufacturing Co Ltd" and "... Company Limited" one key."""
    name = re.sub(r"\s*/[a-z ]*/?\s*$", "", name.lower())  # SEC's state or country tag: "BANK OF MONTREAL /CAN/"
    words = re.sub(r"[^a-z0-9 ]", " ", name.replace(".", "").replace("&", " and ")).split()  # p.l.c., N.V.
    return " ".join(w for w in words if w not in LEGAL)


@lru_cache(maxsize=1)
def abroad_table(stamp: float) -> pd.DataFrame:  # read once per version of the file (a market's members ask ~160 times)
    return load("abroad")


def industry_abroad(name: str | None, home: str | None) -> dict:
    """For a US listing he doesn't classify (an ADR he lists only at home: Novo Nordisk under CPSE:NOVO B): the industry of
    his one listing outside CN, HK and the US with the same name key, in its home country when that is known. {} when
    none or several match. Checked on the 2026-12-07 US snapshot: 101 of the members he doesn't classify match, each its
    own home line read by hand (Novo, Toyota, Shell, SAP, HDFC Bank ...); none matches twice. His SIC codes are Capital
    IQ's, not SEC's (Shell: 2911 against SEC's 1311), so they don't confirm a match."""
    if not name or not (key := name_key(name)) or not (FOLDER / "abroad.csv.gz").exists():
        return {}
    t = abroad_table((FOLDER / "abroad.csv.gz").stat().st_mtime)
    t = t[t["key"] == key]
    if home:
        t = t[t["country"] == home]
    if len(t) != 1:
        return {}
    row = t.iloc[0]
    return industry_row(row["industry"], row["sector"], row["region"]) | {"country": row["country"], "abroad": True}


def update(today: date | None = None) -> bool:
    """Download and parse everything when the stored set predates the latest refresh point. True when refreshed."""
    today = today or date.today()
    stamp = FOLDER / "fetched.txt"
    if stamp.exists() and date.fromisoformat(stamp.read_text().strip()) >= due(today) and (FOLDER / "abroad.csv.gz").exists():
        return False
    http = Http(min_interval=1.0, timeout=120, headers={"User-Agent": "Mozilla/5.0"})
    FOLDER.mkdir(parents=True, exist_ok=True)
    get = lambda name: http.get(URL.format(name)).content
    write(countries(get("ctryprem.xls")), FOLDER / "countries.csv.gz")
    write(ratings(get("ratings.xls")), FOLDER / "ratings.csv.gz")
    for region, suffix in REGIONS.items():
        parts = [industry_sheet(get(f"{'betas' if stem == 'beta' and not suffix else stem}{suffix}.xls"), spec)
                 for stem, spec in COLUMNS.items()]
        merged = parts[0]
        for p in parts[1:]:
            merged = merged.merge(p, on="industry", how="outer")
        write(merged, FOLDER / f"industries_{region}.csv.gz")
    here, abroad = companies(get("indname.xls"))
    write(here, FOLDER / "companies.csv.gz")
    write(abroad, FOLDER / "abroad.csv.gz")
    stamp.write_text(today.isoformat())
    log.info("damodaran datasets refreshed")
    return True


def premium(content: str) -> dict:
    """The month's implied equity risk premium on his home page: the trailing twelve months' cash flows with adjusted
    payout, the measure behind his January tables (4.23% at the start of 2026, his March 2026 post), over the US
    Treasury yield it states. `low` and `high`: the lowest and highest of the five measures he gives beside it (trailing
    cash yield, ten years' average cash flows, net cash yield, normalized earnings and payout), the range he publishes.
    It is over the whole Treasury yield, so with a yield net of the US default spread it would count that spread twice."""
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>|&nbsp;", " ", content))
    m = re.search(r"Implied ERP on (\w+ \d{1,2}, \d{4}) ?= ?(.{20,400}?)\(with the US treasury rate of ([\d.]+) ?%", text)
    rates = [float(x) / 100 for x in re.findall(r"([\d.]+) ?% ?\(", m[2])] if m else []
    head = re.match(r"([\d.]+) ?% ?\(Trailing 12 month, with adjusted payout\)", m[2]) if m else None
    if not head or not all(0.01 < x < 0.15 for x in rates) or not 0 < float(m[3]) < 20:
        raise ValueError("Damodaran's home page: no implied premium in the form expected")
    return {"date": datetime.strptime(m[1], "%B %d, %Y").date().isoformat(), "erp": float(head[1]) / 100,
            "low": min(rates), "high": max(rates), "treasury": float(m[3]) / 100}


def update_premium(today: date | None = None) -> bool:
    """Read the home page until it gives this month's premium, at most once a day. True when a new one was saved. A
    failure raises: the caller logs it, and the last saved premium stands with its date (mature)."""
    today = today or date.today()
    saved = pd.read_csv(PREMIUM) if PREMIUM.exists() else pd.DataFrame(columns=["date", "fetched"])
    tried = FOLDER / "premium_tried.txt"
    if (saved["date"].astype(str).str[:7] == today.isoformat()[:7]).any() or (
            tried.exists() and tried.read_text().strip() == today.isoformat()):
        return False
    FOLDER.mkdir(parents=True, exist_ok=True)
    tried.write_text(today.isoformat())
    row = premium(Http(min_interval=1.0, timeout=60, headers={"User-Agent": "Mozilla/5.0"}).get(HOME).text)
    if (saved["date"] == row["date"]).any():  # last month's still
        return False
    pd.concat([saved, pd.DataFrame([row | {"fetched": today.isoformat()}])]).to_csv(PREMIUM, index=False)
    log.info("damodaran: implied premium %.2f%% of %s", row["erp"] * 100, row["date"])
    return True


def mature() -> dict:
    """The premium of a market without default risk, over the whole government yield of one: the latest read from his
    home page, else his January table's (a country's premium less its country risk premium; every country's is the
    same), whose date he gives as January of the year it was fetched, with no range."""
    if PREMIUM.exists() and len(t := pd.read_csv(PREMIUM)):
        row = t.sort_values("date").iloc[-1]
        return {"erp": float(row["erp"]), "low": float(row["low"]), "high": float(row["high"]), "date": row["date"], "monthly": True}
    c, year = country("United States"), (FOLDER / "fetched.txt").read_text().strip()[:4]
    return {"erp": c["erp"] - c["crp"], "low": None, "high": None, "date": f"{year}-01", "monthly": False}


def load(name: str) -> pd.DataFrame:
    return pd.read_csv(FOLDER / f"{name}.csv.gz", dtype={"code": str})


NOT_OPERATING = r"Bank|Insur|Broker|Financial Svcs|Investment|Total Market|R\.E\.I\.T|Real Estate"


def debt_limit(region: str) -> float:
    """The largest debt share (of debt and equity at market value) of any operating industry with MIN_FIRMS companies in
    his table: 53% in the US (renewable energy) and 55% globally (cable TV) in January 2026. How a company's own risk
    moves with its debt is only known up to there (value.py)."""
    t = load(f"industries_{region}")
    return float(t.loc[~t["industry"].str.contains(NOT_OPERATING) & (t["firms"] >= MIN_FIRMS), "debt_weight"].max())


def industry_of(market: str, code: str) -> dict:
    """Damodaran's industry and region for one listing, with that region's industry row (beta, margins, sales to
    capital, cost of capital); {} when he doesn't classify it."""
    co = load("companies")
    hit = co[(co["market"] == market) & (co["code"] == code)]
    if hit.empty:
        return {}
    row = hit.iloc[0]
    return industry_row(row["industry"], row["sector"], row["region"]) | {"country": row["country"]}


def fund_house(market: str, code: str) -> bool:
    """He files it with the asset managers, whose accounts consolidate the funds they run (us.with_second)."""
    return (FOLDER / "companies.csv.gz").exists() and industry_of(market, code).get("industry") == "Investments & Asset Management"


def industry_row(industry: str, sector: str, region: str) -> dict:
    region = {"United States": "US", "China": "China"}.get(region, "Global")
    stats = lambda reg: (t := load(f"industries_{reg}"))[t["industry"] == industry]
    found = stats(region)
    if found.empty or not found.iloc[0]["firms"] >= MIN_FIRMS:  # a thin regional sample (China's REITs: none): global
        region, found = "Global", stats("Global")
    return {"industry": industry, "sector": sector, "region": region} | (found.iloc[0].drop("industry").to_dict() if len(found) else {})


SIC_MIN = 5  # sectors: at least this many classified companies share the SIC prefix, and a majority of them one sector


def sectors(market: str, snap: pd.DataFrame, sic: pd.Series | None = None) -> pd.Series:
    """Damodaran's sector (S&P Capital IQ's eleven, as GICS) for each listing of a market's snapshot (index: code; `name`):
    his own classification by code; for a US listing he lists only at home, his line with the same name key
    (industry_abroad, as research's members); else (US, `sic`: SEC's SIC code per listing) the sector that a majority of
    the snapshot's classified listings sharing its SIC code carry, on 4 digits, then 3, then 2, at least SIC_MIN of them
    (Berkshire Hathaway, SIC 6331: insurance carriers, Financials). NaN where none (stage 50: the score's US peer sectors;
    docs/PLAN.md, "Peers")."""
    co = load("companies")
    out = co[co["market"] == market].drop_duplicates("code").set_index("code")["sector"].reindex(snap.index)
    if market != "us":
        return out
    for code in out.index[out.isna()]:
        out[code] = industry_abroad(snap.at[code, "name"], None).get("sector")
    if sic is None:
        return out
    sic = sic.reindex(snap.index)
    for digits in (4, 3, 2):
        prefix = (sic // 10 ** (4 - digits)).where(sic.notna())
        known = pd.DataFrame({"prefix": prefix, "sector": out}).dropna()
        counts = known.groupby(["prefix", "sector"]).size()
        total = counts.groupby(level=0).sum()
        top = counts.groupby(level=0).idxmax().map(lambda k: k[1])
        lead = counts.groupby(level=0).max()
        ok = top[(total >= SIC_MIN) & (lead * 2 > total)]
        fill = prefix[out.isna()].map(ok)
        out = out.fillna(fill)
    return out


SNAPSHOT_INDUSTRY = {"hk": "industry_type"}  # the snapshot's finest industry field per market (Eastmoney's for HK)


def industry_like(market: str, code: str, snap: pd.DataFrame, home: str | None) -> dict:
    """For a listing Damodaran doesn't classify (on any of its issuer's lines): the industry a majority of its market's
    classified members sharing its industry in the day's snapshot carry, when at least 5 do (HSBC and Standard
    Chartered: 8 of HK's 8 综合性银行 he classifies are Bank (Money Center)); its region from its home (Yahoo's
    profile). {} when no industry has a majority, said in the fact sheet as before."""
    key = SNAPSHOT_INDUSTRY.get(market, "industry")
    if snap.empty or key not in snap or not (snap["code"] == code).any():
        return {}
    mine = snap.loc[snap["code"] == code, key].iloc[0]
    co = load("companies")
    co = co[co["market"] == market]
    peers = co[co["code"].isin(snap.loc[snap[key] == mine, "code"])]
    counts = peers["industry"].value_counts()
    if pd.isna(mine) or len(counts) == 0 or counts.iloc[0] < 5 or counts.iloc[0] * 2 <= len(peers):
        return {}
    name = counts.index[0]
    sector = peers.loc[peers["industry"] == name, "sector"].iloc[0]
    region = {"United States": "United States", "China": "China"}.get(home or "", "Global")
    return industry_row(name, sector, region) | {
        "country": None, "inferred": f"{counts.iloc[0]} of the {len(peers)} classified members of its snapshot industry ({mine})"}


def country(name: str) -> dict:
    df = load("countries")
    hit = df[df["country"] == name]
    return hit.iloc[0].to_dict() if len(hit) else {}
