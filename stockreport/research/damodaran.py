"""Damodaran's classification of every listed company into his industries and sectors (indname.xls, 22 MB, read with xlrd
in memory, refreshed after each January and July update), kept by code for CN, HK and US listings and by name for the
rest, whose home lines ADRs match, so no industry map is typed by hand."""

import logging
import re
from datetime import date
from functools import lru_cache

import pandas as pd
import xlrd

from stockreport.fetch import Http, write
from stockreport.research import ROOT

log = logging.getLogger(__name__)
URL = "https://pages.stern.nyu.edu/~adamodar/pc/datasets/indname.xls"
FOLDER = ROOT / "damodaran"
EXCHANGES = {"SHSE": "cn", "SZSE": "cn", "BJSE": "cn", "SEHK": "hk", "NasdaqGS": "us", "NasdaqGM": "us", "NasdaqCM": "us",
             "NYSE": "us", "NYSEAM": "us", "NYSEArca": "us"}


def due(today: date) -> date:
    """The latest refresh point: Damodaran updates his datasets in early January and the risk premiums again in July."""
    points = [date(today.year, 1, 15), date(today.year, 7, 15)]
    past = [p for p in points if p <= today]
    return past[-1] if past else date(today.year - 1, 7, 15)


def code_of(ticker: str) -> tuple[str, str] | None:
    exchange, _, symbol = ticker.partition(":")
    market = EXCHANGES.get(exchange)
    if not market or not symbol:
        return None
    return market, symbol.zfill(5) if market == "hk" else symbol


def companies(content: bytes) -> tuple[pd.DataFrame, pd.DataFrame]:
    """His CN, HK and US listings by code; and every other listing by its name's key (abroad: the home lines of the
    ADRs he lists only at home)."""
    s, rows, other = xlrd.open_workbook(file_contents=content, on_demand=True).sheet_by_name("By company name"), [], []
    for r in range(1, s.nrows):
        name, ticker, industry, sector, _, country = s.row_values(r)[:6]
        row = {"industry": industry, "sector": sector, "country": country}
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
    """For a US listing he doesn't classify (an ADR he lists only at home: Novo Nordisk under CPSE:NOVO B): the
    industry of his one listing outside CN, HK and the US with the same name key, in its home country when that is
    known. {} when none or several match. His SIC codes are Capital IQ's, not SEC's (Shell: 2911 against SEC's 1311),
    so they don't confirm a match."""
    if not name or not (key := name_key(name)) or not (FOLDER / "abroad.csv.gz").exists():
        return {}
    t = abroad_table((FOLDER / "abroad.csv.gz").stat().st_mtime)
    t = t[t["key"] == key]
    if home:
        t = t[t["country"] == home]
    if len(t) != 1:
        return {}
    row = t.iloc[0]
    return {"industry": row["industry"], "sector": row["sector"]}


def update(today: date | None = None) -> bool:
    """Download and parse everything when the stored set predates the latest refresh point. True when refreshed."""
    today = today or date.today()
    stamp = FOLDER / "fetched.txt"
    if stamp.exists() and date.fromisoformat(stamp.read_text().strip()) >= due(today) and (FOLDER / "abroad.csv.gz").exists():
        return False
    http = Http(min_interval=1.0, timeout=120, headers={"User-Agent": "Mozilla/5.0"})
    FOLDER.mkdir(parents=True, exist_ok=True)
    here, abroad = companies(http.get(URL).content)
    write(here, FOLDER / "companies.csv.gz")
    write(abroad, FOLDER / "abroad.csv.gz")
    stamp.write_text(today.isoformat())
    log.info("damodaran datasets refreshed")
    return True


def load(name: str) -> pd.DataFrame:
    return pd.read_csv(FOLDER / f"{name}.csv.gz", dtype={"code": str})


def industry_of(market: str, code: str) -> dict:
    """Damodaran's industry and sector for one listing; {} when he doesn't classify it."""
    co = load("companies")
    hit = co[(co["market"] == market) & (co["code"] == code)]
    if hit.empty:
        return {}
    row = hit.iloc[0]
    return {"industry": row["industry"], "sector": row["sector"]}


def fund_house(market: str, code: str) -> bool:
    """He files it with the asset managers, whose accounts consolidate the funds they run (us.with_second)."""
    return (FOLDER / "companies.csv.gz").exists() and industry_of(market, code).get("industry") == "Investments & Asset Management"


SIC_MIN = 5  # sectors: at least this many classified companies share the SIC prefix, and a majority of them one sector


def sectors(market: str, snap: pd.DataFrame, sic: pd.Series | None = None) -> pd.Series:
    """Damodaran's sector (S&P Capital IQ's eleven, as GICS) for each listing of a market's snapshot (index: code;
    `name`): his own classification by code; for a US listing he lists only at home, his line with the same name key
    (industry_abroad, as research's members); else (US, `sic`: SEC's SIC code per listing) the sector that a majority
    of the snapshot's classified listings sharing its SIC code carry, on 4 digits, then 3, then 2, at least SIC_MIN of
    them (Berkshire Hathaway, SIC 6331: insurance carriers, Financials). NaN where none."""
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


def industry_like(market: str, code: str, snap: pd.DataFrame) -> dict:
    """For a listing Damodaran doesn't classify (on any of its issuer's lines): the industry a majority of its market's
    classified members sharing its industry in the day's snapshot carry, when at least 5 do (HSBC and Standard
    Chartered: 8 of HK's 8 综合性银行 he classifies are Bank (Money Center)). {} when no industry has a majority."""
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
    return {"industry": name, "sector": sector,
            "inferred": f"{counts.iloc[0]} of the {len(peers)} classified members of its snapshot industry ({mine})"}
