"""Nominal GDP by year (stage 38: research/growth.py puts past revenues in today's money with it). The past: the World
Bank's figures (the US and China in their own currency, the world in US dollars from 1960), free, no key, refreshed
monthly. The years ahead: the IMF's World Economic Outlook, kept in config.toml [gdp] with its date, because its APIs
refuse programs (stage 38: the full dataset's answered 401, DataMapper's 403, so neither is called). It comes out in
April and October: a person updates config.toml then."""

from datetime import date, timedelta

import pandas as pd

from stockreport.config import CONFIG, DATA
from stockreport.fetch import Http

WORLD_BANK = "https://api.worldbank.org/v2/country/{}/indicator/{}"
SERIES = [("USA;CHN", "NY.GDP.MKTP.CN", 2007), ("WLD", "NY.GDP.MKTP.CD", 1960)]
MAX_AGE = 30  # days


def path():
    return DATA / "research" / "gdp.csv"


def actual(payload: list) -> pd.DataFrame:
    """The World Bank's rows: area, year, gdp (years without a figure left out)."""
    return pd.DataFrame([{"area": r["countryiso3code"], "year": int(r["date"]), "gdp": float(r["value"])}
                         for r in payload[1] or [] if r["value"] is not None])


def extend(have: pd.DataFrame, growth: dict[str, dict[str, float]] | None = None) -> pd.DataFrame:
    """The actual years, then the forecast ones carried on from the last of them (`forecast`)."""
    growth, rows = growth or CONFIG["gdp"]["growth"], []
    for area, g in have.groupby("area"):
        g = g.sort_values("year")
        rows += [{"area": area, "year": int(y), "gdp": x, "forecast": False} for y, x in zip(g["year"], g["gdp"])]
        y, level = int(g["year"].iloc[-1]), float(g["gdp"].iloc[-1])
        while (r := growth[area].get(str(y + 1))) is not None:
            y, level = y + 1, level * (1 + r)
            rows.append({"area": area, "year": y, "gdp": level, "forecast": True})
    return pd.DataFrame(rows)


def update(today: date) -> bool:
    """Fetch the actual years when the table is over MAX_AGE days old. True when refreshed."""
    if path().exists() and date.fromtimestamp(path().stat().st_mtime) > today - timedelta(days=MAX_AGE):
        return False
    http = Http(min_interval=2.0, timeout=60)
    have = pd.concat([actual(http.get(WORLD_BANK.format(area, series), params={
        "format": "json", "date": f"{first}:{today.year}", "per_page": 500}).json()) for area, series, first in SERIES])
    if set(have["area"]) != set(CONFIG["gdp"]["growth"]):
        raise RuntimeError(f"GDP: the World Bank gave {sorted(set(have['area']))}")
    path().parent.mkdir(parents=True, exist_ok=True)
    tmp = path().with_suffix(".tmp")
    have.sort_values(["area", "year"]).to_csv(tmp, index=False)
    tmp.replace(path())
    return True


def load() -> pd.DataFrame:
    """area, year, gdp and forecast: the saved actual years (fetched now when there are none yet) and config.toml's
    forecasts after them."""
    if not path().exists():
        update(date.today())
    return extend(pd.read_csv(path()))
