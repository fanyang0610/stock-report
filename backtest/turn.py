"""Stage 29: the history's daily share turnover for CN's abnormal turnover (docs/PLAN.md "Lists", Sell; Liu, Stambaugh
and Yuan 2019's PMO). Baostock's daily `turn` (the day's volume over the tradable shares of that day, in %) and volume
for every A-share the history's frame scores, listed and delisted, 2017-12 on. Only the extracted table is kept
(data/backtest/cn_turn.csv.gz); the part file is removed once it is written.

  uv run --group backtest python -m backtest.turn fetch   # Baostock, ~1,800 names (resumable)
  uv run --group backtest python -m backtest.turn rest    # stage 43: every other A-share, to the packages (~1 h)
  uv run python -m backtest.turn check                    # turnover's ratio against volume's, per month end
"""

import logging
import sys
from datetime import date, timedelta

import pandas as pd

from backtest import dead
from backtest.fetch import BT, write

log = logging.getLogger("backtest.turn")
PATH, PART = BT / "cn_turn.csv.gz", BT / "cn_turn.part.pkl"
REST, REST_PART = BT / "cn_turn_rest.csv.gz", BT / "cn_turn_rest.part.pkl"  # stage 43: the other A-shares, to the packages
FIELDS, START, END = "date,volume,turn,tradestatus", "2017-12-01", "2026-11-27"


def _daily(job: tuple[str, str]) -> dict:
    df = dead._query("query_history_k_data_plus", code=dead._baostock(job[0]), fields=FIELDS, start_date=START,
                     end_date=job[1], frequency="d", adjustflag="3")
    return {"job": job, "rows": df.assign(code=job[0])}


def fetch(rest: bool = False) -> None:
    """The frame's names to END; `rest` (stage 43, Liu, Stambaugh and Yuan's universe): every other A-share in
    Eastmoney's daily valuations, to the day before the 通达信 packages, which carry every name's volume after."""
    if rest:
        from backtest import panel
        val = pd.concat([pd.read_csv(p, dtype={"code": str}, usecols=["code"]) for p in (BT / "cn_val_daily").glob("*.csv.gz")])
        codes = sorted(set(val["code"][val["code"].str.match(panel.A_SHARE)]) - set(load()["code"]))
        end, path, part = (BT / "tdx_start.txt").read_text().strip(), REST, REST_PART
    else:
        codes, end, path, part = sorted(pd.read_pickle(BT / "qvm_cn.pkl")["code"].unique()), END, PATH, PART
    done = dead._collect([(c, end) for c in codes], _daily, part)
    d = pd.concat([r["rows"] for r in done if len(r["rows"])])
    d = d[d["tradestatus"] == "1"]
    for c in ("volume", "turn"):
        d[c] = pd.to_numeric(d[c], errors="coerce")
    write(d[["date", "code", "volume", "turn"]].dropna(), path)
    part.unlink(missing_ok=True)
    log.info("cn turnover: %d names, %d rows", d["code"].nunique(), len(d))


def load() -> pd.DataFrame:
    return pd.read_csv(PATH, dtype={"code": str, "date": str})


class Abnormal:
    """Abnormal turnover at any day of the history, as universe.abnormal_turnover reads it live: the last 30 days'
    average daily `column` (Baostock's turn, or its volume) over the last 365 days', on the days traded, at least 10
    and 120 of them."""

    def __init__(self, column: str = "turn"):
        d = load()
        self.wide = d.pivot(index="date", columns="code", values=column).sort_index()
        self.days = self.wide.index.to_numpy()

    def at(self, day: str, codes) -> pd.Series:
        last = date.fromisoformat(day)
        year = self.wide[(self.days > (last - timedelta(days=365)).isoformat()) & (self.days <= day)]
        month = year[year.index > (last - timedelta(days=30)).isoformat()]
        ratio = (month.mean() / year.mean()).where((month.count() >= 10) & (year.count() >= 120))
        return ratio.reindex(codes)


def check() -> None:
    """Abnormal turnover on Baostock's turn against the same ratio on volume (one share count over the year, as the
    live build reads it), at each month end of the history's frame: rank correlation among each month's 400 largest,
    the share of names whose ratio differs by more than 10%, and CN's Sell list under each (the frame's own E/P)."""
    from stockreport import lists
    f = pd.read_pickle(BT / "qvm_cn.pkl")
    turn, vol = Abnormal("turn"), Abnormal("volume")
    rows = []
    for d, g in f.groupby("date"):
        g = g.set_index("code")
        a, b = turn.at(d, g.index), vol.at(d, g.index)  # CN's frame dates are the month-end trading days
        big = g["float_value"].rank(ascending=False) <= 400
        both = big & a.notna() & b.notna()
        sell_a = set(lists.sells(g.assign(abturn=a), 10, market="cn").index)
        sell_b = set(lists.sells(g.assign(abturn=b), 10, market="cn").index)
        rows.append({"date": d, "corr": a[both].rank().corr(b[both].rank()), "off10": ((b / a - 1).abs() > 0.1)[both].mean(),
                     "same_sells": len(sell_a & sell_b)})
    r = pd.DataFrame(rows)
    print(r.to_string(index=False))
    print(r[["corr", "off10", "same_sells"]].describe().round(3).to_string())


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    {"fetch": fetch, "rest": lambda: fetch(rest=True), "check": check}[sys.argv[1]]()
