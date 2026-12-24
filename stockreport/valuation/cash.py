"""The cash-flow side of the value (docs/PLAN.md, "The method"): what a company can pay its holders over the next ten
years and after them, discounted at the return investors get from companies like it.

- The cash (after Li, Ng and Swaminathan): the profit the analysts forecast for two years, then growth whose lead over
  the economy shrinks by 40% a year (what we measured on our own companies since 2010: a fifth to a third of a lead is
  left a year later); the share paid out moves in a straight line from today's to what the economy's growth needs;
  growth after year 10 adds no value.
- The rate (after Hommel, Landier and Thesmar): the rate at which each other company's cash equals its market value,
  over the last six month ends, read for this company from those most like it. Its own price never enters: each
  company's rate leaves the company out. They find it misses market prices by far less than the textbook rate from a
  stock's beta, and so do we in all three markets."""

import numpy as np
import pandas as pd

ECONOMY = 0.045  # nominal growth in the long run
KEPT = 0.6  # of a growth lead, from one year to the next
YEARS = 10
TRAITS = ["size", "equity_share", "roa", "volatility", "profit_growth", "sales_growth", "roe", "roe_5y", "margin",
          "sales_swing", "margin_swing", "profit_years", "growth_5y", "turnover", "profit_size", "sales_size", "beta", "analysts"]


def leads(sales_growth) -> np.ndarray:
    """The growth lead over the economy at the end of the forecasts, from the second year's sales growth."""
    return np.clip(sales_growth, -0.1, 1.0) - ECONOMY


def profits(first, second, lead) -> np.ndarray:
    """Profit in years 1 to 10 (rows): the two forecast years, then the economy's growth and what is left of the lead."""
    out = [first, second]
    for _ in range(YEARS - 2):
        lead = lead * KEPT
        out.append(out[-1] * (1 + ECONOMY + lead))
    return np.array(out)


def worth(profit: np.ndarray, kept, rate) -> np.ndarray:
    """The value today of what is paid out: `kept` is the share of profit not paid out now."""
    later = np.minimum(ECONOMY / rate, 1.0)
    paid = sum(p * (1 - kept + (kept - later) * y / YEARS) / (1 + rate) ** (y + 1) for y, p in enumerate(profit))
    return paid + profit[-1] * (1 + ECONOMY) / (rate * (1 + rate) ** YEARS)


def implied(cap, profit: np.ndarray, kept) -> np.ndarray:
    """The rate at which `worth` is the market value; missing outside 0.5% to 100%."""
    low, high = np.full(len(cap), 0.005), np.full(len(cap), 1.0)
    for _ in range(32):
        mid = (low + high) / 2
        above = worth(profit, kept, mid) > cap
        low, high = np.where(above, mid, low), np.where(above, high, mid)
    return np.where((high > 0.99) | (low < 0.00501), np.nan, mid)


def near(traits: pd.DataFrame, industry: pd.Series, sector: pd.Series) -> np.ndarray:
    """How alike each two companies are: near in TRAITS, and nearer still in one industry or sector."""
    x = traits.clip(traits.quantile(0.02), traits.quantile(0.98), axis=1)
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
