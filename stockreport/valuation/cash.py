"""The cash-flow side of the value (docs/PLAN.md, "The method"): what a company can pay its holders over the next ten
years and after them, discounted at the return the prices of companies like it ask today.

- The cash (Morningstar's stages): the profit the analysts forecast for two years, then ten years in all in which growth
  comes back to the economy's and an unusual profitability to the usual one. Growth has to be paid for: each year keeps its
  growth divided by the return the company earns on what it keeps, and that return moves to the discount rate by year ten,
  so growth after it adds no value. What is kept isn't lost: it is what makes the next year's profit larger.
- The rate (after Hommel, Landier and Thesmar): the rate at which each other company's cash equals its market value today,
  read for this company from those most like it. Its own price never enters: each company's rate leaves the company out."""

import numpy as np
import pandas as pd

ECONOMY = 0.045  # nominal growth in the long run
LEAD = 0.6  # of a growth lead over the economy, left a year later
UNUSUAL = 0.8  # of the distance between a company's profitability and its usual one, left a year later
REACHES = 0.5  # of what that distance loses in a year, in the profit
YEARS = 10
TRAITS = ["size", "equity_share", "roa", "volatility", "profit_growth", "sales_growth", "roe", "roe_5y", "margin",
          "sales_swing", "margin_swing", "profit_years", "growth_5y", "turnover", "profit_size", "sales_size", "beta", "analysts"]


def leads(sales_growth) -> np.ndarray:
    """The growth lead over the economy at the end of the forecasts, from the second year's sales growth."""
    return np.clip(sales_growth, -0.1, 1.0) - ECONOMY


def profits(first, second, lead, unusual=0.0) -> np.ndarray:
    """Profit in years 1 to 10 (rows): the two forecast years, then the economy's growth, what is left of the lead, and the
    profitability (`unusual`: the log of the second year's over the usual one) on its way back."""
    out = [first, second]
    for _ in range(YEARS - 2):
        lead, before, unusual = lead * LEAD, unusual, unusual * UNUSUAL
        out.append(out[-1] * (1 + ECONOMY + lead) * np.exp(REACHES * (unusual - before)))
    return np.array(out)


def kept(profit: np.ndarray, back, rate) -> list:
    """The share of each year's profit that stays in the company for the next year's growth. `back`: what it earns a year on
    its equity now. A profit that falls frees some of the capital under it."""
    top, out = np.maximum(back, rate), []
    for y in range(YEARS):
        growth = profit[y + 1] / profit[y] - 1 if y + 1 < YEARS else ECONOMY
        out.append(np.clip(growth / (top + (rate - top) * y / YEARS), -0.3, 1.0))
    return out


def paid(profit: np.ndarray, back, rate) -> tuple[list, np.ndarray]:
    """The value today of what is paid out each year, in its middle, and of the profit after year ten."""
    return [p * (1 - k) / (1 + rate) ** (y + 0.5) for y, (p, k) in enumerate(zip(profit, kept(profit, back, rate)))], \
        profit[-1] * (1 + ECONOMY) / (rate * (1 + rate) ** YEARS)


def worth(profit: np.ndarray, back, rate) -> np.ndarray:
    years, after = paid(profit, back, rate)
    return sum(years) + after


def implied(cap, profit: np.ndarray, back) -> np.ndarray:
    """The rate at which `worth` is the market value; missing outside 1% to 98%."""
    low, high = np.full(len(cap), 0.01), np.full(len(cap), 1.0)
    for _ in range(34):
        mid = (low + high) / 2
        above = worth(profit, back, mid) > cap
        low, high = np.where(above, mid, low), np.where(above, high, mid)
    return np.where((high > 0.98) | (low < 0.0101), np.nan, mid)


def near(traits: pd.DataFrame, industry: pd.Series, sector: pd.Series) -> np.ndarray:
    """How alike each two companies are: near in TRAITS, and nearer still in one industry or sector."""
    x = traits.dropna(axis=1, how="all")
    x = x.clip(x.quantile(0.02), x.quantile(0.98), axis=1)
    x = ((x - x.median()) / x.std().replace(0, 1)).fillna(0).to_numpy(float)
    apart = np.maximum((x ** 2).sum(1)[:, None] + (x ** 2).sum(1)[None] - 2 * x @ x.T, 0) / x.shape[1]
    same = lambda s: s.to_numpy()[:, None] == s.to_numpy()[None]
    return np.exp(-apart / 2) + 0.3 * same(industry) + 0.3 * same(sector)


def comparable(rates: pd.Series, traits: pd.DataFrame, industry: pd.Series, sector: pd.Series) -> pd.Series:
    """Each company's rate from the companies most like it (kernel ridge regression on the log rates). `rates`: the implied
    ones, missing where there is none. A company with a rate of its own is read with itself left out (the closed form)."""
    like = near(traits, industry, sector) + 100  # the 100: the market's own level, which all share
    y = np.log(rates.to_numpy(float))
    known = np.isfinite(y)
    inverse = np.linalg.inv(like[np.ix_(known, known)] + np.eye(known.sum()))
    weight = inverse @ y[known]
    out = like[:, known] @ weight
    out[known] = y[known] - weight / np.diag(inverse)
    return pd.Series(np.exp(out), rates.index)
