"""Tracking (PLAN.md, "Checks": the live scorecard).

data/picks.csv: every report's three ratings (each day's last build; bucket buy / hold / sell with the price, the
review's removals beside their replacements; the old v3 method's lists of 2026-10-17..21 are bucketed v3 buy / v3 hold /
v3 sell). data/sent.csv: the buys of each report sent to you, for the report's "changes" line.

Cohorts: the first report of each month (from START) starts one per market, read from data/picks.csv (the record of
every report's three ratings; sent.csv holds only the buys, and only on the days you asked): its Buy, Hold and Sell
names in equal amounts within each rating, the index fund with dividends (FUND), and for each rating the 预期 lines'
basket and broad group (baskets.py, from the day's snapshot: "basket" is the buys'; a cohort recorded before stage 45
gets the baskets, not the groups, which follow the rules of their day). They go to data/cohorts.csv.gz once the
report's day is over, and are held 12 months from the first close after the lists' prices (on or after the report's
day). At each month end and at 12 months each group's value, and its typical name's, is
written to data/cohort_marks.csv as observed and never recomputed, so the price files' rolling window can't erase it. A
name without a trade that day (suspended, delisted) is unresolved: it stays in its group at its last close, as MSCI
keeps a suspended constituent at its last price (stage 28; dropping it rescaled the rest, so a Sell name gone to zero
vanished from its basket), and its weight is shown. A delisting settles at what holders received where the prices
know it: the exchange's last close, which is the offer in a cash takeover or a privatization and, in CN, the price of
the 退市整理期's last day (the 通达信 packages carry those days). No free source gives a bankrupt's proceeds, so its last
close stands, shown as unresolved. Both files are a few hundred KB a year, outside cleanup's folders."""

import json
import logging
from datetime import date, timedelta

import pandas as pd

from stockreport import baskets, buys, expectations, lists
from stockreport.config import CONFIG, DATA

log = logging.getLogger(__name__)
PICKS_LOG = lists.PICKS
SENT_LOG = DATA / "sent.csv"  # the buys of each report sent to you
SENT = ["date", "market", "ticker", "name", "listed"]  # sent on `date`, from the market's lists of `listed`
COLUMNS = ["date", "market", "bucket", "ticker", "name", "price", "price_date", "score", "rank"]
COHORTS = DATA / "cohorts.csv.gz"
MARKS = DATA / "cohort_marks.csv"
MEMBER = ["market", "cohort", "priced", "group", "code", "name", "weight"]  # cohort: the report's day
MARK = ["market", "cohort", "start", "mark", "months", "group", "value", "names", "unresolved", "missing", "held",
        "typical", "recorded"]  # held: the unresolved names' share, at their last close; typical: the median name
WAIT = 5  # trading days a mark with unresolved names waits, so a failed fetch's gap is filled first (Yahoo refetches 10 days)
START = "2026-11-07"  # the first report of November built by the score as it stands (stage 6's inputs): docs/archive/STAGES-1-30.md, stage 8
FUND = {"cn": "510300", "us": "SPY", "hk": "02800"}  # 沪深300ETF, SPDR S&P 500, 盈富基金: prices with dividends
RATINGS = list(baskets.KINDS)
BASKET = {"buy": "basket", "hold": "hold_basket", "sell": "sell_basket"}
BROAD = {kind: f"{kind}_group" for kind in RATINGS}
GROUPS = RATINGS + ["fund"] + list(BASKET.values()) + list(BROAD.values())


def load() -> pd.DataFrame:
    return pd.read_csv(PICKS_LOG, dtype={"ticker": str, "price_date": str}) if PICKS_LOG.exists() \
        else pd.DataFrame(columns=COLUMNS)


def load_sent() -> pd.DataFrame:
    if not SENT_LOG.exists():
        return pd.DataFrame(columns=SENT)
    sent = pd.read_csv(SENT_LOG, dtype={"ticker": str}).reindex(columns=SENT)
    return sent.assign(listed=sent["listed"].fillna(sent["date"]))


def log_sent(day: date, buys: pd.DataFrame) -> None:
    """Append the buys of a report sent to you on `day` (market, ticker, name, listed: as report.build returned them
    for that very text, not a file a later build may have rewritten): the record of what was sent, never rewritten
    (data/picks.csv keeps only each day's last build, sent or not). A later reply the same day replaces that day's
    rows of its markets: the record is the last text sent that day, so the next report's changes line counts against
    one list (two different texts on 2026-11-08 left 21 US names and read 新进 7 只，移出 8 只)."""
    new = buys.assign(date=day.isoformat()).reindex(columns=SENT)
    new["listed"] = new["listed"].fillna(new["date"])
    old = load_sent()
    old = old[(old["date"] != day.isoformat()) | ~old["market"].isin(new["market"])]
    pd.concat([old, new]).drop_duplicates(["date", "market", "ticker"]).to_csv(SENT_LOG, index=False)


def log_picks(today: date, final: dict[str, pd.DataFrame]) -> None:
    """Upsert the day's lists per market (frames with code, bucket, name, price, price_date, score and rank)."""
    new = pd.concat([f.assign(date=today.isoformat(), market=m, ticker=f["code"]) for m, f in final.items()])
    new = new.reindex(columns=list(dict.fromkeys([*new.columns, *COLUMNS])))
    old = load()
    old = old[(old["date"] != today.isoformat()) | ~old["market"].isin(final)]
    pd.concat([old, new[COLUMNS]]).to_csv(PICKS_LOG, index=False, float_format="%.6g")


def load_cohorts() -> pd.DataFrame:
    return pd.read_csv(COHORTS, dtype=str).astype({"weight": float}) if COHORTS.exists() \
        else pd.DataFrame(columns=MEMBER)


def load_marks() -> pd.DataFrame:
    if not MARKS.exists():
        return pd.DataFrame(columns=MARK)
    marks = pd.read_csv(MARKS, dtype={"cohort": str, "start": str, "mark": str, "missing": str})
    return marks if "typical" in marks else marks.assign(typical=float("nan"))[MARK]  # marks from before stage 45


def tracked(market: str, today: date, codes: list[str]) -> list[str]:
    """`codes` plus the fund and the names of the cohorts of the last 13 months, whose prices stay current."""
    c = load_cohorts()
    keep = c.loc[(c["market"] == market) & (c["cohort"] >= (today - timedelta(days=400)).isoformat()), "code"]
    return codes + sorted((set(keep) | {FUND[market]}) - set(codes))


def first_reports(picks: pd.DataFrame) -> pd.DataFrame:
    """Each market's first report of each month from START (columns market, month, date)."""
    p = picks[picks["bucket"].isin(RATINGS) & (picks["date"] >= START)]
    return p.assign(month=p["date"].str[:7]).groupby(["market", "month"])["date"].min().reset_index()


def comparisons(rows: pd.DataFrame, market: str, snap: pd.DataFrame, day: str = "", broad: bool = True) -> pd.DataFrame:
    """The baskets and (`broad`) the broad groups of a cohort's ratings (`rows`: bucket, ticker) from the snapshot of
    its `day` (baskets.py, as the history run builds them): group, code, name, weight. Buy's broad group since stage 51:
    the review's names with a case (buys.group), at the buys' places."""
    names = {kind: pd.Index(rows.loc[rows["bucket"] == kind, "ticker"]) for kind in RATINGS}
    taken = {"hold": names["buy"].union(names["sell"]), "sell": names["buy"]}
    parts = []
    for kind in RATINGS:
        if not len(names[kind]):
            continue
        at = baskets.places(snap, names[kind])
        sets = {BASKET[kind]: baskets.field(snap, kind, market)}
        if broad:  # a Buy since stage 51: the review's names with a case (buys.group)
            case = buys.group(market, day) if kind == "buy" else None
            sets[BROAD[kind]] = case.intersection(snap.index) if case is not None else \
                baskets.group(snap, kind, market, taken.get(kind, pd.Index([])))
        for group, codes in sets.items():
            w = baskets.weights(snap, codes, at)
            parts.append(pd.DataFrame({"group": group, "code": w.index.astype(str), "name": "", "weight": w.to_numpy()}))
    return pd.concat(parts) if parts else pd.DataFrame(columns=["group", "code", "name", "weight"])


def day_rows(picks: pd.DataFrame, market: str, day: str) -> pd.DataFrame:
    rows = picks[(picks["date"] == day) & (picks["market"] == market) & picks["bucket"].isin(RATINGS)]
    return rows.drop_duplicates(["bucket", "ticker"])


def members(picks: pd.DataFrame, market: str, day: str, snap: pd.DataFrame | None) -> pd.DataFrame:
    """One cohort's rows (MEMBER): the day's Buy, Hold and Sell names, equal amounts within each; the fund; each
    rating's basket and broad group (none without the day's snapshot)."""
    rows = day_rows(picks, market, day)
    parts = [pd.DataFrame({"group": rows["bucket"], "code": rows["ticker"], "name": rows["name"],
                           "weight": 1 / rows.groupby("bucket")["ticker"].transform("size")}),
             pd.DataFrame({"group": ["fund"], "code": [FUND[market]], "name": [""], "weight": [1.0]})]
    if snap is not None:
        parts.append(comparisons(rows, market, snap, day))
    return pd.concat(parts).assign(market=market, cohort=day, priced=rows["price_date"].max())[MEMBER]


def snapshot(market: str, day: str) -> pd.DataFrame | None:
    path = DATA / "snapshots" / day / f"{market}.csv.gz"
    return pd.read_csv(path, dtype={"code": str}).set_index("code") if path.exists() else None


def record(today: date) -> pd.DataFrame:
    """Add the cohorts of the month-first reports whose day is over, and the Hold and Sell baskets a cohort recorded
    before stage 45 lacks; returns every cohort's rows."""
    have, picks = load_cohorts(), load()
    done, new = set(zip(have["market"], have["cohort"])), []
    for r in first_reports(picks).itertuples():
        if r.date >= today.isoformat():
            continue
        if (r.market, r.date) not in done:
            snap = snapshot(r.market, r.date)
            if snap is None:
                log.warning("cohort %s %s: no snapshot of the day, so no baskets", r.market.upper(), r.date)
            new.append(members(picks, r.market, r.date, snap))
            continue
        old = have[(have["market"] == r.market) & (have["cohort"] == r.date)]
        if "hold_basket" not in set(old["group"]) and (snap := snapshot(r.market, r.date)) is not None:
            add = comparisons(day_rows(picks, r.market, r.date), r.market, snap, r.date, broad=False)
            add = add[~add["group"].isin(old["group"])]
            if len(add):
                new.append(add.assign(market=r.market, cohort=r.date, priced=old["priced"].iloc[0])[MEMBER])
    if new:
        have = pd.concat([have, *new])
        save(have, COHORTS, compression="gzip", float_format="%.8g")
    return have


def save(df: pd.DataFrame, path, **kw) -> None:
    """Written whole and swapped in: the scorecard's files can't be rebuilt once the prices have moved on."""
    tmp = path.with_name(path.name + ".tmp")
    df.to_csv(tmp, index=False, **kw)
    tmp.replace(path)


def start(days: pd.Index, cohort: str, priced: str) -> str | None:
    """The cohort's first close: the first trading day after the report's day (the cohort is the day's last build, which
    an evening review may have changed after that day's close) and after the lists' prices."""
    after = days[days > max(cohort, priced)]
    return after[0] if len(after) else None


def due(days: pd.Index, first: str) -> list[str]:
    """The marks that have closed: each month's last trading day after the first close, then the 12-month close (the
    last trading day on or before its anniversary). A mark is due once a later close is in."""
    end = lists.anniversary(date.fromisoformat(first)).isoformat()
    held = list(days[(days > first) & (days <= end)])
    ends = [d for d, nxt in zip(held, held[1:] + [None]) if nxt is None or nxt[:7] != d[:7]]
    return [d for d in ends if (days > d).any()]


def growth(prices: pd.DataFrame, codes: set[str], days: pd.Index) -> pd.DataFrame:
    """Growth of 1 by trading day and code, chained from close / prev_close (dividends included); a day without a row
    adds nothing, so a resumed name's first return runs from its last close."""
    p = prices[prices["code"].isin(codes)]
    daily = (p["close"] / p["prev_close"]).groupby([p["date"], p["code"]]).last().unstack()
    return daily.reindex(days).fillna(1.0).cumprod()


def traded(prices: pd.DataFrame, day: str) -> set[str]:
    """The codes with a price on `day`, less those with neither a trade nor a price change (suspended: 通达信 and Yahoo
    show the last close with volume 0). Volume alone won't do: Yahoo gives every HK row volume 0 on half days."""
    p = prices[prices["date"] == day]
    return set(p.loc[(p["volume"] > 0) | (p["close"] != p["prev_close"]), "code"])


def value(g: pd.DataFrame, live: set[str], group: pd.DataFrame, first: str, day: str) -> tuple[float, int, list[str], float, float]:
    """(value of 1 put in at the first close, names that traded that day, the unresolved names, their share of the
    group, the typical name's value) on `day`: every name's growth to its last close on or before `day` (growth carries a day without a trade at
    the last close; a name never priced since its list's price stays at it), at its weight. Each unresolved name is
    kept as code=its growth to its last close, for the record."""
    w = group.set_index("code")["weight"]
    grown = pd.Series({c: g.at[day, c] / g.at[first, c] if c in g.columns else 1.0 for c in w.index})
    out = [c for c in w.index if c not in live or c not in g.columns]
    missing = [f"{c}={grown[c]:.4f}" if c in g.columns else c for c in out]
    return (float((grown * w).sum() / w.sum()), len(w) - len(out), missing, float(w[out].sum() / w.sum()),
            baskets.median(grown, w))


def marks_for(cohort: pd.DataFrame, prices: pd.DataFrame, days: pd.Index, first: str, at: list[str]) -> list[dict]:
    """Each group's value at the given closes from the first close (MARK rows without `recorded`)."""
    g, out = growth(prices, set(cohort["code"]), days), []
    for day in at:
        live = traded(prices, day)
        for name, group in cohort.groupby("group"):
            v, n, missing, held, typical = value(g, live, group, first, day)
            out.append({"market": cohort["market"].iloc[0], "cohort": cohort["cohort"].iloc[0], "start": first,
                        "mark": day, "months": round((date.fromisoformat(day) - date.fromisoformat(first)).days / 30.44, 1),
                        "group": name, "value": v, "names": n, "unresolved": len(missing), "missing": " ".join(missing),
                        "held": held, "typical": typical})
    return out


def first_close(marks: pd.DataFrame, days: pd.Index, market: str, cohort: pd.DataFrame) -> str | None:
    """The cohort's first close: as its marks recorded it, else from the price file."""
    key, known = cohort["cohort"].iloc[0], marks.loc[(marks["market"] == market), ["cohort", "start"]]
    known = known.loc[known["cohort"] == key, "start"]
    return known.iloc[0] if len(known) else start(days, key, cohort["priced"].iloc[0])


def update(today: date, loaders: dict) -> pd.DataFrame:
    """Record new cohorts and every mark that has closed since (`loaders`: market -> its price table). A mark with an
    unresolved name waits until WAIT later closes are in, so a name a failed fetch missed is filled in first; one still
    without a price then is suspended or gone. A mark taken after the cohort's first close has left the price file's
    window (385 days) can't be valued: logged, left out."""
    cohorts, marks = record(today), load_marks()
    done, rows = set(zip(marks["market"], marks["cohort"], marks["mark"], marks["group"])), []
    for market, part in cohorts.groupby("market"):
        prices = loaders[market]()
        days = pd.Index(sorted(prices["date"].unique()))
        for key, cohort in part.groupby("cohort"):
            first = first_close(marks, days, market, cohort)
            lacks = {d: {g for g in set(cohort["group"]) if (market, key, d, g) not in done} for d in (due(days, first) if first else [])}
            todo = [d for d, groups in lacks.items() if groups]
            if todo and first not in days:
                log.warning("cohort %s %s: its first close %s is no longer in the prices", market.upper(), key, first)
            elif todo:
                for day in todo:
                    new = marks_for(cohort[cohort["group"].isin(lacks[day])], prices, days, first, [day])
                    if (days > day).sum() >= WAIT or not any(r["unresolved"] for r in new):
                        rows += new
    if rows:
        marks = pd.concat([marks, pd.DataFrame(rows).assign(recorded=today.isoformat())])[MARK]
        save(marks, MARKS, float_format="%.6g")
    return marks


def standing(marks: pd.DataFrame, market: str) -> tuple[pd.DataFrame, int, dict[str, float] | None]:
    """Each cohort's newest mark (one row per cohort with start, mark, months and the groups' returns), how many
    different names of the three ratings are unresolved in them, and each rating's unresolved share (the average over
    the cohorts; only those above zero; None when a newest mark was recorded before stage 28, which left them out)."""
    m = marks[marks["market"] == market]
    if m.empty:
        return pd.DataFrame(), 0, {}
    m = m[m["mark"] == m.groupby("cohort")["mark"].transform("max")]
    wide = m.pivot_table(index=["cohort", "start", "mark", "months"], columns="group", values="value")
    gone = {x.split("=")[0] for x in " ".join(m.loc[m["group"].isin(RATINGS), "missing"].fillna("")).split()}
    rated = m[m["group"].isin(RATINGS)]
    if "held" not in rated or rated["held"].isna().any():  # a mark from before stage 28 left those names out
        return wide.sub(1).reset_index().reindex(columns=["cohort", "start", "mark", "months", *GROUPS]), len(gone), None
    held = rated.groupby("group")["held"].mean()
    share = {g: float(held[g]) for g in RATINGS if held.get(g, 0) > 0}
    return wide.sub(1).reset_index().reindex(columns=["cohort", "start", "mark", "months", *GROUPS]), len(gone), share


def loaders() -> dict:
    from stockreport.fetch import tdx, yahoo
    return {"cn": tdx.load_prices, "us": lambda: yahoo.load_prices("us"), "hk": lambda: yahoo.load_prices("hk")}


def returns(marks: pd.DataFrame, kind: str) -> pd.DataFrame:
    """One rating's marks as returns, by (cohort, mark): the list's, its basket's, its broad group's and the fund's, and
    the typical names' (list_mid, basket_mid, group_mid), as baskets.compare reads them."""
    parts = {"list": kind, "basket": BASKET[kind], "group": BROAD[kind], "fund": "fund"}
    t = {}
    for name, group in parts.items():
        m = marks[marks["group"] == group].set_index(["cohort", "mark"])
        t[name] = m["value"] - 1
        if name != "fund":
            t[f"{name}_mid"] = m["typical"] - 1
    return pd.DataFrame(t).sort_index()


def finished(marks: pd.DataFrame) -> pd.DataFrame:
    """The marks that close a cohort's 12 months: each cohort's latest mark within a week of its first close's
    anniversary."""
    if marks.empty:
        return marks
    end = marks["start"].map(lambda d: lists.anniversary(date.fromisoformat(d)))
    left = (end - marks["mark"].map(date.fromisoformat)).map(lambda x: x.days)
    full = marks[left.between(0, 6)]
    return full[full["mark"] == full.groupby("cohort")["mark"].transform("max")]


def against_history(market: str, marks: pd.DataFrame) -> list[str]:
    """The finished 12-month cohorts' comparisons beside the history's (data/history/expect.json), the 预期 figures."""
    runs = json.loads(expectations.PATH.read_text(encoding="utf-8")) if expectations.PATH.exists() else {}
    past = runs.get(market, {}).get("compare", {})
    done = finished(marks[marks["market"] == market])
    n = done["cohort"].nunique()
    out = [f"{market.upper()} 12-month cohorts finished: {n}; an interval needs {2 * baskets.BLOCK} (until then: not proven)."]
    said = lambda f: "-" if not f or f.get("mean") is None else \
        f"{f['mean']:+.1%}" + ("" if f.get("lo") is None else f" [{f['lo']:+.1%}, {f['hi']:+.1%}]") + f", ahead {f['ahead']:.0%}"
    for kind in RATINGS:
        live = baskets.compare(returns(done, kind).droplevel("mark")) if n else {}
        for key, name in (("basket", "list - basket"), ("fund", "list - fund"), ("typical", "typical - basket's"),
                          ("group", "group - basket"), ("basket_fund", "basket - fund")):
            h = past.get(kind, {}).get(key)
            out.append(f"  {kind:4s} {name:20s} live {said(live.get(key)):34s} history {said(h)}")
    return out


def scorecard() -> int:
    """Each cohort's ratings against their baskets, broad groups and the fund: its month-end marks and its value at the
    newest close; then the finished 12-month cohorts beside the history's figures."""
    from stockreport.research import record
    today, load_prices = date.today(), loaders()
    marks, cohorts = update(today, load_prices), load_cohorts()
    if cohorts.empty:
        print(f"No cohort yet: the first report of each month from {START} starts one (data/picks.csv).")
        print("\n" + record.show(today))
        return 1
    pct = lambda x: "-" if pd.isna(x) else f"{x:+.1%}"  # a dash keeps the columns apart (groups before stage 45)
    print("Scorecard: the first report of each month, held 12 months from the first close after it; equal amounts "
          "within each rating.\nPer rating: the list, its basket (the same sector places, every name the list could be "
          "drawn from), the broad group its\nnames come from, and the index fund with dividends (510300 / SPY / "
          "2800.HK). typical = the median name less the basket's.\nValues at month-end closes since the first close, "
          "before costs (the history's figures are after one round trip, the\nfund's not); unresolved = names with no "
          "trade that day (suspended, delisted), kept at their last close.\n")
    for market in [m for m in FUND if m in set(cohorts["market"])]:
        part = cohorts[cohorts["market"] == market]
        prices = load_prices[market]()
        days = pd.Index(sorted(prices["date"].unique()))
        for key, cohort in part.groupby("cohort"):
            rows = marks[(marks["market"] == market) & (marks["cohort"] == key)]
            first = first_close(marks, days, market, cohort)
            sizes = cohort.groupby("group").size().reindex(GROUPS, fill_value=0)
            print(f"{market.upper()} cohort {key} (lists priced {cohort['priced'].iloc[0]}; "
                  + ", ".join(f"{g} {n}" for g, n in sizes.items() if n) + f"): first close {first or 'after ' + max(key, cohort['priced'].iloc[0]) + ', not in yet'}")
            if first in days and days[-1] > first:  # the newest close, shown but not kept
                now = marks_for(cohort, prices, days, first, [days[-1]])
                rows = pd.concat([rows, pd.DataFrame(now).assign(recorded="now")])
            if rows.empty:
                print("  no close since the first one yet\n")
                continue
            months = rows.drop_duplicates("mark", keep="last").set_index("mark")["months"]
            for kind in RATINGS:
                t = returns(rows.drop_duplicates(["mark", "group"], keep="last"), kind).droplevel("cohort")
                show = pd.DataFrame({"months": months.reindex(t.index), kind: t["list"].map(pct),
                                     "basket": t["basket"].map(pct), "group": t["group"].map(pct), "fund": t["fund"].map(pct),
                                     "list-basket": (t["list"] - t["basket"]).map(pct),
                                     "typical": (t["list_mid"] - t["basket_mid"]).map(pct),
                                     "group-basket": (t["group"] - t["basket"]).map(pct),
                                     "list-fund": (t["list"] - t["fund"]).map(pct)})
                u = rows[(rows["group"] == kind) & (rows["unresolved"] > 0)].drop_duplicates("mark", keep="last").set_index("mark")
                show["unresolved"] = [f"{int(u.at[d, 'unresolved'])} ({u.at[d, 'held']:.0%})" if d in u.index
                                      and pd.notna(u.at[d, "held"]) else "" for d in t.index]
                print(show.reset_index(names="mark").to_string(index=False))
            print()
        print("\n".join(against_history(market, marks)) + "\n")
    print(record.show(today))
    return 0
