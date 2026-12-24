"""A company's accounts as the report and the valuation read them: the trailing twelve months, operating profit on one
definition for the three markets, the fiscal-year history with its ratios, the tax rate and the ten-year summary."""

import numpy as np
import pandas as pd

from stockreport.research.checks import cagr, div, fcf, roe_series, val

BALANCE = ["assets", "cur_assets", "cur_liab", "cash", "receivables", "inventory", "ppe", "goodwill", "intangibles",
           "liabilities", "debt", "lt_debt", "equity", "pref", "minority", "retained", "contract_liab", "cip", "nonop"]
FIN_OFF = ["ocf", "capex", "fcf", "debt", "cash", "net_debt", "roic", "ocf_to_profit", "gp", "gross_margin", "ebit_margin"]
SPARSE = ["invest_income", "fv_change", "interest_income"]  # the non-operating assets' income: empty when there is none
EBIT_KEYS = ["pretax", "interest", "op_income"] + SPARSE


def ttm(st: pd.DataFrame, key: str, sparse: bool = False) -> float | None:
    """Twelve months to the latest period: the fiscal year itself, or the year to date + the last fiscal year - the
    same months a year earlier (CN quarters, HK halves). A sparse line (SPARSE) left empty in a report is none that
    period, not the last period that had one (五粮液's 公允价值变动收益, last in 2023)."""
    if key not in st:  # a cache from before the line was read (a refresh that failed): unknown, not 0
        return None
    st = st.assign(**{key: st[key].fillna(0)}) if sparse else st.dropna(subset=[key])
    if st.empty:
        return None
    last = st.iloc[-1]
    if last["months"] == 12:
        return float(last[key])
    prior_end = (pd.Timestamp(last["period"]) - pd.DateOffset(years=1)).strftime("%Y-%m-%d")
    prior = st[(st["months"] == last["months"]) & (st["period"].str[:7] == prior_end[:7])]
    fy = st[(st["months"] == 12) & (st["period"] < last["period"])]
    if prior.empty or fy.empty:
        return None
    return float(last[key] + fy.iloc[-1][key] - prior.iloc[-1][key])


def latest_vs_prior(st: pd.DataFrame) -> dict:
    """earnings-review: the latest reported period against the same period a year earlier."""
    last = st.iloc[-1]
    prior = st[(st["months"] == last["months"]) &
               (st["period"].str[:7] == (pd.Timestamp(last["period"]) - pd.DateOffset(years=1)).strftime("%Y-%m"))]
    p = prior.iloc[-1] if len(prior) else None
    out = {"period": last["period"], "months": int(last["months"]), "basis": "year to date", "notice": last.get("notice")}
    for k in ("revenue", "ni", "gp", "ocf"):
        out[k], out[f"{k}_prior"] = val(last, k), val(p, k)
    return out


def progress(st: pd.DataFrame) -> dict | None:
    """What the company has reported of its current fiscal year (year-to-date statements: CN and HK): revenue and profit
    so far and the months, the last step's revenue and months, the same months a year earlier and the last full year's
    revenue. None when the latest report is the year's."""
    last = st.iloc[-1]
    m = int(last["months"] or 0)
    if not 0 < m < 12 or val(last, "revenue") is None:
        return None
    end, rows = pd.Timestamp(last["period"]), st[st["revenue"].notna()]
    same = rows[(rows["months"] == m) & (rows["period"].str[:7] == (end - pd.DateOffset(years=1)).strftime("%Y-%m"))]
    fy = rows[(rows["months"] == 12) & (pd.to_datetime(rows["period"]) > end - pd.DateOffset(years=1)) & (rows["period"] < last["period"])]
    ends = pd.to_datetime(rows["period"])
    before = rows[(rows["months"] < m) & (rows["months"] > 0) & (ends < end)
                  & (((end.year - ends.dt.year) * 12 + end.month - ends.dt.month) == m - rows["months"])]
    b = before.iloc[-1] if len(before) else None
    return {"period": last["period"], "months": m, "revenue": val(last, "revenue"), "ni": val(last, "ni"),
            "step": val(last, "revenue") - (b["revenue"] if b is not None else 0.0),
            "step_months": m - (int(b["months"]) if b is not None else 0),
            "prior": val(same.iloc[-1], "revenue") if len(same) else None, "year": val(fy.iloc[-1], "revenue") if len(fy) else None}


def ebit(market: str, x):
    """Operating profit (Damodaran's EBIT: operating income, the non-operating assets valued apart in the equity
    bridge) from a row, a dict of trailing figures or a frame of years (a column then). US filers: the operating income
    they report, when filed (their pretax profit carries equity stakes' fair-value changes, ASU 2016-01: Amazon's
    Anthropic stake, and interest earned on cash). CN: 营业利润 less 投资收益, 公允价值变动收益 and interest income,
    plus interest expense (research/cn.py). HK: pretax profit plus finance costs less interest income and the share of
    associates' and joint ventures' profit (research/hk.py: fair-value changes have no line of their own). Else, and
    where those lines are missing, pretax profit plus interest expense."""
    frame = isinstance(x, pd.DataFrame)
    get = lambda k: x[k] if k in x else None
    zero = lambda v: v.fillna(0) if isinstance(v, pd.Series) else 0.0 if v is None or v != v else v
    present = lambda v: v is not None and (frame or v == v)
    pretax, interest, op = get("pretax"), get("interest"), get("op_income")
    total = pretax + zero(interest) if present(pretax) else None
    if market == "us":
        core = op
    elif market == "cn":
        core = op - zero(get("invest_income")) - zero(get("fv_change")) - zero(get("interest_income")) + zero(interest) \
            if present(op) else None
    elif market == "hk":
        core = total - zero(get("interest_income")) - zero(get("invest_income")) if total is not None else None
    else:
        core = None
    if frame:
        return total if core is None else core if total is None else core.where(core.notna(), total)
    return core if present(core) else total


FLAT = 0.02  # goodwill moved by no more than its currencies do: a year without an acquisition


def bought_share(a: pd.DataFrame) -> float:
    """The part of a company's amortization of intangible assets that isn't a running cost: all of it, less what it
    pays every year for such assets outside acquisitions (software, licences), which stays a cost. That is the larger
    of what its cash flow statements show (`intangibles_paid`) and what its balance sheets do: the assets' change plus
    the amortization, in the years without an acquisition (goodwill within FLAT). Over the years' totals: Takeda pays
    for 37% of what it amortizes, Fiserv's software is 43% of its line. 0 without the amortization (CN, HK: their
    statements have one line for software, land use rights and what was bought; us.parse_statements)."""
    if "amortized" not in a or "finite" not in a:
        return 0.0
    a = a.tail(10).astype({k: float for k in ("amortized", "intangibles_paid", "finite", "goodwill")})
    part = lambda x, of: max(float(x.sum() / of.sum()), 0.0) if len(x) and of.sum() > 0 else None
    used = a[a["amortized"] > 0]
    paid = used[used["intangibles_paid"].notna()]
    added = a["finite"].diff() + a["amortized"]
    flat = a[(a["goodwill"].pct_change(fill_method=None).abs() <= FLAT) & added.notna() & (a["amortized"] > 0)]
    found = [x for x in (part(paid["intangibles_paid"], paid["amortized"]), part(added[flat.index], flat["amortized"])) if x is not None]
    return 1 - min(max(found, default=0.0), 1.0) if len(used) else 0.0


def amortized(a: pd.DataFrame) -> pd.Series:
    """Each year's amortization of intangible assets; a year whose filing has no line for it (AMD's 2022, the year it
    bought Xilinx) takes the rate its other years amortize the assets at, on the ones it began (or else ended) with."""
    line, held = a["amortized"].astype(float), a["finite"].astype(float)
    start = held.shift(1).fillna(held)
    both = (line > 0) & (start > 0)
    rate = line[both].sum() / start[both].sum() if both.any() else 0.0
    return line.fillna((start * min(rate, 1.0))).fillna(0.0)


def usual_restructuring(a: pd.DataFrame) -> float:
    """The restructuring charges of a company's last 10 years over their revenue."""
    if "restructuring" not in a:
        return 0.0
    a = a.tail(10)
    return div(a["restructuring"].astype(float).clip(lower=0).sum(), a["revenue"].sum()) or 0.0


def uneven(a: pd.DataFrame):
    """What a year's restructuring charge is above (or below) the company's usual share of its revenue. Damodaran
    ("Investment Valuation", ch. 9, one-time items): a charge that comes back every few years is an operating cost,
    spread over the years, not one year's. The ten years' total stays, so their
    average margin does: Air Products' 3.7bn exit from its projects made 2025 a loss and the company a cyclical."""
    return a["restructuring"].astype(float).fillna(0).clip(lower=0) - usual_restructuring(a) * a["revenue"] if "restructuring" in a else 0.0


def backing(x, cash, nonop):
    """The cash and the investments at book that don't back an insurer's claims: (cash, nonop) less what the company
    owes its insured, the investments first. Their income is in its operating income (Article 7), so counted as spare
    too they are counted twice (Damodaran: an asset whose income is in EBIT is not valued apart). The regulator's
    class names the carriers (kinds.carrier: all of their cash and investments stay in); this reads an insurer inside
    another business from its balance sheet: CVS's Aetna, GE's run-off policies, KKR's Global Atlantic, Apollo's
    Athene."""
    claims = x.get("claims")
    if claims is None:
        return cash, nonop
    if isinstance(claims, pd.Series):
        claims = claims.astype(float).fillna(0)
        return cash - (claims - nonop).clip(lower=0).clip(upper=cash.clip(lower=0)), (nonop - claims).clip(lower=0)
    claims = 0.0 if pd.isna(claims) else claims
    return cash - min(max(claims - nonop, 0.0), max(cash, 0.0)), max(nonop - claims, 0.0)


def operating(market: str, x):
    """Operating profit before the amortization of bought intangibles (EBITA), the profit the DCF, the returns on
    capital and the margins are read on: the price of companies already bought, as the write-downs of it are (Koller,
    Goedhart and Wessels, Valuation; Damodaran takes no such line out, but prices no purchase into the growth either:
    `x["bought"]`: the amount (bought_share)."""
    e, more = ebit(market, x), x.get("bought")
    return e if more is None or e is None else e + (more.fillna(0) if isinstance(more, pd.Series) else more)


def history(a: pd.DataFrame, dps: dict[str, float], kind: str, market: str = "cn", held: bool = False) -> list[dict]:
    """Up to 10 fiscal years with margins, returns, cash conversion, free cash flow and leverage (not for banks, insurers
    and brokers, whose debt, cash and operating cash flow are their business; nor a REIT's cash conversion, its profit
    carrying property revaluations). EPS is profit over the year's shares on today's basis. `held`: the float's cash and
    investments are operating assets, in the capital."""
    h = a.tail(10).copy()
    h["fcf"] = fcf(h) if fcf(h) is not None else np.nan
    h["gross_margin"], h["op_margin"], h["net_margin"] = h["gp"] / h["revenue"], h["op_income"] / h["revenue"], h["ni"] / h["revenue"]
    h["roe"], h["roa"], h["eps"] = roe_series(a).tail(10), h["ni"] / h["assets"], h["ni"] / h["shares"]
    tax_rate = (h["tax"] / h["pretax"]).clip(0, max(0.5, tax_record(h) or 0.0)).fillna(0.25)
    if market != "us":  # a US filer tags it (us.EXTRA): its pretax profit leaves out stakes' income, its profit doesn't
        h["minority_profit"] = h["pretax"] - h["tax"] - h["ni"]
    nonop = h["nonop"].astype(float).fillna(0) if "nonop" in h else pd.Series(0.0, h.index)  # the stakes whose income EBIT leaves out (valued apart in
    minority = h["minority"].fillna(0) if "minority" in h else 0.0  # operating profit is the whole group's, so is the
    # capital ("inclusive of minority interests": Damodaran, "Return on Capital (ROC), ROIC and ROE", 2007, p. 46)
    invested = h["equity"] + minority + h["debt"].fillna(0) - (0.0 if held else sum(backing(h, h["cash"].astype(float).fillna(0), nonop)))  # the bridge): out of capital too
    share = bought_share(a)
    h["bought"] = amortized(h) * share if share else 0.0
    h["bought_net"] = h["finite"].astype(float).fillna(0) * share if share else 0.0  # what is left of them at book
    operated = operating(market, h) + (h["impairments"].fillna(0) if "impairments" in h else 0.0) + uneven(h)  # before the year's
    # write-downs (Damodaran, "Return on Capital (ROC), ROIC and ROE", 2007, p. 43): capital already spent,
    # recurring in neither the margin nor the return (Smucker's 2025: -7.7% as filed)
    h["roic"] = (operated * (1 - tax_rate) / invested).where(invested > 0)
    h["ebit_margin"] = operated / h["revenue"]
    h["ocf_to_profit"], h["net_debt"] = h["ocf"] / h["ni"].where(h["ni"] > 0), h["debt"] - h["cash"]
    most = h["period"].map(lambda p: str(int(p[:4]) - (int(p[5:7]) < 6)))  # the calendar year most of the fiscal year fell in
    h["dps"] = most.map(dps)
    h[{"bank": FIN_OFF, "insurer": FIN_OFF, "broker": FIN_OFF, "reit": ["ocf_to_profit"]}.get(kind, [])] = np.nan
    keep = ["period", "currency", "revenue", "gp", "op_income", "ni", "ni_core", "eps", "dps", "ocf", "capex", "da", "fcf",
            "div_paid", "buyback", "assets", "equity", "minority", "minority_profit", "debt", "cash", "nonop", "net_debt", "goodwill", "claims", "bought", "bought_net", "shares", "gross_margin",
            "op_margin", "ebit_margin", "net_margin", "roe", "roa", "roic", "ocf_to_profit", "npl", "provision_cover", "car", "cet1", "nim",
            "solvency"]
    return h.reindex(columns=keep).dropna(axis=1, how="all").replace({np.nan: None}).to_dict("records")


HIGHEST_TAX = 0.78  # Norway's company and petroleum taxes together, the highest statutory rate on a listed company's profit


def tax_record(a: pd.DataFrame) -> float | None:
    """The tax a company pays on its profit: its taxes over its pretax profit before the years' write-downs (a
    goodwill write-down isn't deductible), the sum of its last 10 years with a profit; None with under 5 such years.
    Above the statutory rate for ten years, it is a tax of its own business: Norway's petroleum tax (Equinor 69%),
    China's land appreciation tax (华润置地 42%), mining royalties on profit (BHP 38%)."""
    a = a[(a["pretax"] > 0) & a["tax"].notna()].tail(10)
    if len(a) < 5:
        return None
    down = a["impairments"].fillna(0).clip(lower=0).sum() if "impairments" in a else 0.0
    return min(max(float(a["tax"].sum() / (a["pretax"].sum() + down)), 0.0), HIGHEST_TAX)


def summary(a: pd.DataFrame, kind: str, market: str = "cn") -> dict:
    """The keyed figures the report's words cite most: growth, margins, returns, cash and leverage (not for banks,
    insurers and brokers, whose debt, cash and operating cash flow are their business; a REIT's profit carries property
    revaluations, so no profit-based cover or cash conversion)."""
    t, out = a.iloc[-1], {}
    for n in (3, 5, 10):
        if len(a) > n:
            old = a.iloc[-1 - n]
            out[f"rev_cagr_{n}y"], out[f"ni_cagr_{n}y"] = cagr(val(t, "revenue"), val(old, "revenue"), n), cagr(val(t, "ni"), val(old, "ni"), n)
    five, roe = a.tail(5), roe_series(a)
    operating = ebit(market, {k: val(t, k) for k in EBIT_KEYS})
    ebitda = None if operating is None else operating + (val(t, "da") or 0)
    if kind in ("bank", "insurer", "broker"):
        a = a.assign(ocf=np.nan, capex=np.nan, debt=np.nan, cash=np.nan, gp=np.nan)
        t, five = a.iloc[-1], a.tail(5)
    reit = kind == "reit"
    return out | {
        "years": len(a), "fy_latest": t["period"], "roe_latest": float(roe.iloc[-1]) if pd.notna(roe.iloc[-1]) else None,
        "roe_avg_5y": float(roe.tail(5).mean()),
        "gross_margin_avg_5y": float((five["gp"] / five["revenue"]).mean()), "net_margin_avg_5y": float((five["ni"] / five["revenue"]).mean()),
        "fcf_5y": None if (f := fcf(five)) is None or f.isna().any() else float(f.sum()),  # a year missing: no sum
        "ocf_to_profit_5y": None if reit else div(five["ocf"].sum(min_count=1), five["ni"].sum()),
        "net_debt": None if val(t, "debt") is None else val(t, "debt") - (val(t, "cash") or 0),
        "net_debt_to_ebitda": None if reit else div(None if val(t, "debt") is None else val(t, "debt") - (val(t, "cash") or 0), ebitda),
        "interest_cover": div(operating, val(t, "interest")) if (val(t, "interest") or 0) > 0 and not reit else None,
        "sbc_to_revenue": div(val(t, "sbc"), val(t, "revenue"))}
