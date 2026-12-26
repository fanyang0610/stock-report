"""What the valuation of a market's members reads, kept in their research folders: the same tables a research report's
valuation reads, downloaded by the same function (gather.inputs), so the lists and a report agree. The daily build
starts the refresh once its report is written (start, work): members never kept first, then those whose snapshot shows
a newer period than was asked for or whose results day has passed (told), then the oldest once a week; statements and
their second source monthly unless a report was filed. A refused source stops the day's refresh: the kept tables stand whatever their age."""

import fcntl
import logging
import subprocess
import sys
import time
from datetime import date, datetime, timedelta
from functools import lru_cache

import pandas as pd

from stockreport import valuation
from stockreport.config import DATA
from stockreport.config import ROOT as PROJECT
from stockreport.fetch import yahoo
from stockreport.research import gather, load, sheet

log = logging.getLogger(__name__)
WEEK, MONTH = 6, 30  # days a kept table is fresh: the consensus, summary and dividends; the statements
AGAIN = 4  # days after a results day when the forecasts are asked for once more: the analysts have answered by then
REFUSED = 5  # companies in a row that fail: the source is refusing us, not the company
LOCK = DATA / "research" / "keep.lock"
COLUMNS = ["code", "day", "asked", "period"]  # when refreshed, the snapshot's period then, the accounts' latest (empty:
# it failed)


def path(market: str):
    return DATA / "research" / f"kept_{market}.csv"


def table(market: str) -> pd.DataFrame:
    p = path(market)
    return pd.read_csv(p, dtype=str, keep_default_na=False).drop_duplicates("code", keep="last").set_index("code") if p.exists() else \
        pd.DataFrame(columns=COLUMNS[1:])


def share(market: str, codes) -> float:
    """The part of these companies whose valuation inputs are kept."""
    root, codes = DATA / "research" / market, list(codes)
    need = ("statements.csv.gz", "bonus.json" if market == "cn" else "monthly.csv.gz")  # a folder written before
    # a folder without bonus.json: its dividends would read as none
    return sum(all((root / c / n).exists() for n in need) for c in codes) / len(codes) if codes else 0.0


def wanted(market: str, today: date) -> dict[str, str]:
    """Each company to keep and its snapshot's period: the market's members, and an A+H member's line outside them."""
    from stockreport.research import listings
    snaps = {m: sheet.snapshot(m, today) for m in (("cn", "hk") if market in ("cn", "hk") else ("us",))}
    s = snaps[market]
    out = {} if s.empty else {c: str(p or "")[:10] for c, p in zip(s["code"], s["period"] if "period" in s else [""] * len(s))}
    if market in ("cn", "hk"):
        other, l = snaps["hk" if market == "cn" else "cn"], listings.load()
        theirs = l[(l["market"] != market) & l["code"].isin([] if other.empty else other["code"])]["org_code"].dropna()
        for c in l[(l["market"] == market) & l["org_code"].isin(theirs)]["code"]:
            out.setdefault(c, "")
    return out


def told(market: str, code: str, refreshed: date, today: date) -> bool:
    """Its results day (Yahoo's summary tells it) has passed since: its forecasts are asked for the next day and again on the
    fourth, for in its weekly turn alone Lennar's stayed those from before its results for five days."""
    p = DATA / "research" / market / code / "street.json"
    s = load(p) if p.exists() else {}
    past = [d for d in [*(s.get("next_earnings") or []), s.get("last_earnings")] if d and d < today.isoformat()]
    if not past:
        return False
    day = date.fromisoformat(max(past))
    return (refreshed - day).days < (AGAIN if (today - day).days >= AGAIN else 1)


def due(market: str, today: date) -> list[tuple[str, str, int, int]]:
    """(code, its snapshot's period, the age in days its statements may have, and its forecasts), in the order to refresh. A
    company that failed last time comes last, so a few that always fail can't stop the others (REFUSED)."""
    done, rows = table(market), []
    for code, period in wanted(market, today).items():
        r = done.loc[code] if code in done.index else None
        if r is not None and not r["period"]:
            rows.append((3, r["day"], code, period, -1, -1))
        elif r is None or not share(market, [code]):
            rows.append((0, "", code, period, MONTH, WEEK))
        elif period > str(r["asked"]):  # a report filed since
            rows.append((1, r["day"], code, period, -1, -1))
        elif told(market, code, date.fromisoformat(r["day"]), today):
            rows.append((1, r["day"], code, period, MONTH, -1))
        elif (today - date.fromisoformat(r["day"])).days > WEEK:  # asked already and the source lacks it: weekly
            rows.append((2, r["day"], code, period, WEEK if period > str(r["period"]) else MONTH, WEEK))
    return [tuple(x[2:]) for x in sorted(rows)]


@lru_cache(1)
def members(today: date) -> pd.DataFrame:
    return valuation.snapshots(today)


def one(market: str, code: str, today: date, accounts: int, forecasts: int) -> str:
    """Refresh one company's kept tables; its accounts' latest period."""
    from stockreport.research import facts, folder, save, sources
    f, r = folder(market, code), members(today)
    row = r.loc[f"{market}:{code}"] if f"{market}:{code}" in r.index else None
    if not all(facts.fresh(f / f"{n}.csv.gz", WEEK) for n in ("dividends", "monthly", "splits")):
        for n, t in sources.actions(market, code, today).items():
            save(f / f"{n}.csv.gz", t)
    quote = {"price": float(row["price"]), "mcap": None if pd.isna(row["mcap"]) else float(row["mcap"]), "date": row["snapshot"]} \
        if row is not None and row["price"] > 0 else None  # a line's share class is told by it (us.with_classes)
    g = gather.inputs(market, code, today, accounts, forecasts, forecasts, quote)
    if market == "us" and (new := gather.results(market, g, today)):  # a quarter released before SEC's data has it
        gather.latest_results(market, code, g, new, today)
    return str((g["latest"] if market == "us" else load(f / "statements.csv.gz").sort_values("period").iloc[-1])["period"])


def refresh(market: str, today: date, until: datetime | None = None) -> int:
    """Refresh what is due, until then; how many companies were. Each is recorded as it is done, so a stopped run resumes."""
    jobs, done, failed, started = due(market, today), 0, [], time.monotonic()

    def record(*rows) -> None:
        pd.DataFrame(rows, columns=COLUMNS).to_csv(path(market), mode="a", header=not path(market).exists(), index=False)
    for code, period, *ages in jobs:
        if until and datetime.now() >= until:
            log.warning("%s: the day is over: %d of %d companies refreshed, the rest tomorrow", market, done, len(jobs))
            break
        if yahoo.blocked():
            log.warning("%s: Yahoo is blocked: %d of %d companies refreshed, the kept tables stand", market, done, len(jobs))
            break
        try:
            latest = one(market, code, today, *ages)
        except Exception as e:
            if yahoo.blocked():
                continue  # the loop's test says so and stops
            log.warning("%s %s: its valuation inputs couldn't be refreshed: %s: %s", market, code, type(e).__name__, e)
            failed.append([code, today.isoformat(), period, ""])
            if len(failed) >= REFUSED:
                log.warning("%s: %d companies in a row failed: %d of %d refreshed, the kept tables stand", market, REFUSED, done, len(jobs))
                record(*failed)  # last tomorrow: five that always fail would stop every day's refresh at the same place
                break
            continue
        if yahoo.blocked():  # its Yahoo tables are missing or old: asked again
            continue
        record(*failed, [code, today.isoformat(), period, latest])  # the source answers: what failed before it is the company's
        done, failed = done + 1, []
    if jobs:
        log.info("%s: %d of %d companies' valuation inputs refreshed in %.0fs", market, done, len(jobs), time.monotonic() - started)
    return done


def start() -> None:
    """Start the day's refresh in a process of its own: the daily build ends with its report. (launchd starts no second
    build while one is running: a refresh inside it, on a Mac that slept, would cost the next day's report.)"""
    subprocess.Popen([sys.executable, "-m", "stockreport", "research", "--keep"], cwd=PROJECT, start_new_session=True,
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def work() -> int:
    """Every market's refresh, then its members' values on the new inputs; until midnight, as the next build starts its
    own. One at a time (data/research/keep.lock): a second waits, then does what is still due."""
    lock = open(LOCK, "w")
    fcntl.flock(lock, fcntl.LOCK_EX)
    today = date.today()
    until = datetime.combine(today + timedelta(days=1), datetime.min.time())
    for market in ("cn", "hk", "us"):
        try:
            done = refresh(market, today, until)
            valuation.values(market, today, anew=done > 0)
        except Exception:
            log.exception("%s: the members' valuation inputs couldn't be refreshed", market.upper())
    return 0
