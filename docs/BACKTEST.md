# Backtest, calibration and signal tracking (Phase 9, 2026-10-18)

v1 and v2 were run point-in-time on every month end: CN 2019-01 to 2026-09 (93 dates), US 2018-01 to 2026-09
(105), HK 2016-10 to 2026-09 (120). Parameters were chosen on the in-sample dates (up to 2023-12) and checked on
the out-of-sample dates (2024-01 to 2026-09; 12-month returns exist for the first 21 of them). Code:
`backtest/` (outside the app); every table below can be rebuilt (see "Rerun"). Generated tables:
data/backtest/results.md.

## 1. Verdict

- **Switch rule (A4): not met with the size floor you chose; met without it.**
  - With buys limited to the largest companies (config now, section 13), v2 beats v1 on both the 12-month rank
    correlation and the buy − sell spread only in CN. In HK its buy − sell falls below v1's (+27.1% against
    +30.6%). Its 高 picks were right 55% of the time, its 低 picks 57% (only 7 picks).
  - Without the floor, v2 passed in CN and HK, not in the US (v1's rank correlation is higher). Its 高 picks were
    right 67% of the time (81), its 低 picks 33% (3).
  - **Your decision (2026-10-18): v1 keeps the report.** v2 stays in shadow mode with the size floor, and
    `track --signal` collects live evidence before the switch is revisited.
- **What it is a test of.** There is no free consensus history (section 2), so both methods ran without
  consensus: v1 without its forward lens and check 2, v2 on its ROE path. The US and HK universes are today's
  listings, and CN misses the companies delisted since (section 9).
- **How strong.** Every 12-month number has wide error bands (t-statistics mostly 0.5-2.5, for overlapping
  windows). v2's edge comes from its sells (CN −19% against the universe over 12 months, HK −12%) and from HK's
  rank correlation. In CN neither method ranked stocks usefully over 12 months after 2023: the rank correlation
  is about 0 for both (it was +0.13 for v2 and +0.08 for v1 in 2019-2023). At 1 and 3 months both stay positive.
- **Calibration changed five values** (config.toml `[v2]`, section 4). The biggest is how fast excess returns
  fade. In A-shares and HK, a company's ROE above the market's keeps only ~20% (CN) and ~10% (HK) of its lead after
  5-10 years. Even ROE jumps that held 3 years were gone by year 5-6 in CN. v2 had assumed most of it lasts.
- **Your three review questions (section 6).**
  - Momentum in the buy ranking helps in- and out-of-sample: it is now 0.5 sd next to v2's upside.
  - The industry-relative floor stays. A market-wide floor or no floor did no better in-sample and worse out of
    sample.
  - The steady/cyclical history split is the best-calibrated base-rate grouping in CN. 中际旭创 keeps the steady
    rate (12% today; such breaks kept 6% after 2023).
- **Checks 1-2 (section 7).** Check 1 stays: in CN and HK the names it removed trailed their replacements by 22
  and 8 points over 12 months; in the US it cost 16 points. Check 2 and the analyst split of check 1 could not be
  measured: no consensus history, and the 2026 window had no such case. Both stay, and `track --signal` now
  measures them on every snapshot.
- **News test (section 8).** Moves with news did not continue and moves without news did not reverse. News should
  label moves, not enter the score.
- **US review (section 12, after your question on the US buys).**
  - v2 is mostly a value screen. In the backtest its ranking correlates 0.65-0.84 with plain earnings yield. What
    it adds beyond plain earnings and book yield is not significant (out of sample: CN +0.018, US −0.063, HK
    −0.023), though its buckets beat plain-cheapness buckets in CN and HK.
  - Three biases are fixed: foreign listings now carry their country's premium; the US keeps a 10-year fade;
    the expected-return rule, which favoured short-duration stocks, is gone.
  - Today's US buys: Incyte, Merck, Ecopetrol, Target, ORIX. MSFT (+64%) and META (+60%) now qualify but rank
    lower on momentum; NVDA (+97%) and TSM (+67%) fail the momentum floor.
- **Size floor (section 13, your choice).** Buys now come only from the 300 largest companies (CN, US) or the 200
  largest (HK), and US buys only from US listings.
  - In-sample buy returns are about the same on average (CN +1.4, HK +5.3, US −6.8 points). Out of sample they
    fall in every market: CN −5.8, US −4.7, HK −6.8 points.
  - Today's buys are large, familiar names: Merck, Applied Materials, Schwab; 万华化学, 上港集团; 中信股份,
    中国太保.

## 2. Data, point-in-time

| | CN (main test) | US (secondary) | HK (secondary) |
|---|---|---|---|
| Dates | month ends 2019-01..2026-09 | 2018-01..2026-09 (A4 says 2016: the SEC table starts with FY2015, so growth exists from early 2017 and the universe has under 300 names until 2017-12; built from 2016-10, scored from 2018-01) | 2016-10..2026-09 |
| Prices, returns | Eastmoney valuation history daily (2018-01-02 on; its CHANGE_RATE is close ÷ ex-rights prev-close: identical to the 通达信 packages on all 197,636 overlapping rows), 通达信 daily packages from 2021-08-13 (the archive's first day) | Yahoo month-end total returns (current candidates) | Yahoo month-end total returns (current candidates) |
| Fundamentals | 业绩报表 every quarter since 2009, used after its NOTICE_DATE; balance sheets when that period's results were out | annual SEC/Yahoo reports after the filing date (no quarterly history: trailing = last fiscal year) | Eastmoney main indicators, public 90 days after the period (A4) |
| Universe | Eastmoney's stocks that day, listed ≥ 1 year, ¥50m turnover (通达信 period only), ST names out (通达信 names, 2021-08+), top 800 by market value: 738-800 a date | today's candidates with 2 annual reports, top 800: 314 (2018) to 733 | today's candidates, top 410 by market value (the HK$20m turnover screen needs volumes the monthly table lacks; ~410 pass it today): 337-394 |
| Industry | 申万 L2 of that day (change history) | today's Nasdaq industry | today's Eastmoney industry |
| Consensus | none, except 2026-01..09 (section 8) | none | none |
| Discount rate | ChinaBond 10-year history | FRED DGS10 | US 10-year − today's HK-US gap (no free HK history) |

What doesn't exist for free (probed 2026-10-18):
- **Consensus history.** The research-report archive labels its EPS fields relative to today: a 2019-2023 report
  shows no forecast and a 2024 report only FY2026. RPT_RES_PROFITPREDICT and RPT_WEB_RESPREDICT hold the current
  years only. The Tushare token has no API access.
- **CNINFO's whole history.** The market-wide announcement query stops after ~80 pages a day.

Downloads: ~2.8 GB of 通达信 packages, parsed in memory, never stored. data/backtest is 0.89 GB, so data/ + reports/
is 0.95 GB.

## 3. v1 vs v2 out of sample (2024-01..2026-09)

Rank correlation (IC) of the upside with later returns, mean over dates (t-statistic). Buckets: average return
of the 5 picks minus the equal-weight universe. Rows:
- v2: calibrated, config.toml now, including the US review;
- v2 (Phase 8): the first guesses;
- E/P and B/P: plain benchmarks that rank on earnings or book yield, buying the 5 cheapest (2 per industry) and
  selling the 5 dearest among the 400 largest.

| | IC 1m | IC 3m | IC 12m | buy 12m | sell 12m | buy − sell 12m | buy hit 12m | buy vs index 12m |
|---|---|---|---|---|---|---|---|---|
| **CN** v1 | +0.031 (1.2) | +0.040 (1.0) | −0.009 (−0.2) | −0.9% | +3.0% | −4.0% (−0.2) | 37% | +6.7% |
| CN v2 | +0.045 (1.0) | +0.075 (1.2) | −0.003 (0.0) | −7.8% | −19.2% | +11.4% (0.7) | 41% | −0.1% |
| CN v2 (no size floor) | +0.045 | +0.075 | −0.003 | −2.0% | −19.2% | +17.2% (1.3) | 48% | +5.7% |
| CN v2 (Phase 8) | +0.042 | +0.063 | −0.029 | −9.5% | −10.8% | +1.3% | 36% | −1.8% |
| CN E/P | +0.045 | +0.068 | −0.041 | −13.8% | −21.4% | +7.6% | 29% | −6.1% |
| CN B/P | +0.038 | +0.064 | −0.003 | −17.3% | +24.8% | −42.1% | 25% | −9.7% |
| **US** v1 | +0.018 (1.0) | +0.039 (1.7) | +0.076 (1.6) | +2.7% | +1.3% | +1.4% (0.1) | 50% | +5.8% |
| US v2 | +0.013 (0.6) | +0.036 (1.1) | +0.060 (1.0) | +0.4% | −9.0% | +9.3% (0.6) | 40% | +3.5% |
| US v2 (no size floor) | +0.013 | +0.036 | +0.060 | +5.1% | −9.0% | +14.1% (1.0) | 56% | +8.2% |
| US v2 (Phase 8) | +0.012 | +0.035 | +0.064 | +4.2% | −8.4% | +12.7% | 52% | +7.3% |
| US E/P | +0.023 | +0.049 | +0.075 | +14.1% | +13.4% | +0.7% | 66% | +17.2% |
| US B/P | +0.035 | +0.076 | +0.160 (2.5) | +21.2% | −8.4% | +29.6% (1.4) | 74% | +24.3% |
| **HK** v1 | +0.043 (2.4) | +0.067 (2.5) | +0.049 (1.5) | +8.5% | −22.1% | +30.6% (1.3) | 49% | +14.8% |
| HK v2 | +0.048 (2.1) | +0.087 (2.6) | +0.099 (2.5) | +15.3% | −11.8% | +27.1% (1.4) | 56% | +21.6% |
| HK v2 (no size floor) | +0.048 | +0.087 | +0.099 | +22.1% | −11.8% | +33.9% (1.7) | 59% | +28.4% |
| HK v2 (Phase 8) | +0.042 | +0.079 | +0.083 | +14.0% | −13.0% | +27.0% | 67% | +20.3% |
| HK E/P | +0.072 | +0.116 | +0.116 | −12.3% | −5.6% | −6.7% | 28% | −6.0% |
| HK B/P | +0.057 | +0.090 | +0.110 | −10.8% | −22.3% | +11.5% | 28% | −4.5% |

In-sample (for reference), IC 12m and buy − sell 12m:

| | v1 | v2 | E/P | B/P |
|---|---|---|---|---|
| CN | +0.084 / −4.4% | +0.135 / +4.7% (no floor +3.3%) | +0.087 / −10.5% | +0.152 / −4.5% |
| US | −0.003 / −3.4% | +0.056 / −1.7% (no floor +5.1%) | −0.039 / 0.0% | −0.027 / +17.1% |
| HK | +0.074 / +12.1% | +0.131 / +7.2% (no floor +1.9%) | +0.080 / −14.6% | +0.092 / −0.9% |

- **Ranking:** v2 ranks about as well as the better of plain earnings and book yield, not better.
- **Buckets:** in CN and HK, v2's (quality screen, confidence, momentum) beat plain cheapness in both samples.
  In the US, plain book yield's buckets were far better out of sample (+29.6% against +14.1%), though not in
  the ranking in-sample.
- **US caveat:** today's listings only (section 9), so it says little.

## 4. Calibration (config.toml `[v2]`)

All changes together (including the US review and the size floor), averaged over the three markets:

| | in-sample | out of sample |
|---|---|---|
| IC 12m | +0.094 → +0.107 | +0.039 → +0.052 |
| buy 12m | 3.4% → 2.7% | 2.9% → 2.6% (8.4% without the floor) |
| buy − sell 12m | 5.2% → 3.4% | 13.7% → 15.9% (21.7% without the floor) |

v1: IC +0.052 in-sample / +0.039 out of sample, buy − sell 1.4% / 9.4%.

Return grids re-ran v2 with one value changed at a time; the score is the in-sample 12-month IC averaged over
the three markets (buy-bucket return for the momentum settings). A value replaces the Phase 8 guess only if it
gains at least 0.005 IC (or 1 point of buy return) in-sample; it should then not lose out of sample. The panel
studies use the yearly history (CN 2009-2025 from the backtest tables, US and HK 2015-2025). Section 5 has
their numbers.

| Parameter | Phase 8 | In-sample evidence | Chosen | Out of sample |
|---|---|---|---|---|
| φ (long-run share of excess ROE) | 0.15 + 0.45 × stability + 0.2 × margin, all markets | Panel: the share of a normal excess ROE still there after k years is CN 0.70, 0.54, 0.44, 0.37, 0.31, 0.24, 0.21, 0.18 (k = 1-8) and flat across stability and margin; HK 0.54, 0.34, 0.26 (k = 1-3); US 0.90, 0.78, 0.77. Returns: lower φ +0.002 IC (CN, HK prefer it; the US prefers the formula) | CN, HK: flat 0.2; US: unchanged | flat 0.2 everywhere: +0.025 IC |
| Fade years (after year 3) | 10 | Returns: 3 years +0.006 IC (CN +0.008, HK +0.011, US −0.002), in the joint run with the other choices; CN's panel curve is near its floor within ~6 years. Per market (US review): the US in-sample prefers 10 (0.056 vs 0.053) | CN, HK 3; US 10 | CN, HK +0.002 IC each |
| Country premium (US: foreign listings) | none | Foreign listings: 22% of the US universe, 33% of v2's US buys; those lost 7.3% (79) in-sample and 4.8% (35) out of sample against +3.7% / +7.0% for US buys. The country's median implied return over home listings' (5+ listings, the rest pooled), weight 0 / 0.5 / 1: buy 12m in-sample −0.0% / −0.8% / −0.9% | 1 (your choice; no in-sample gain) | buy 12m +4.3% / +6.4% / +5.1%; foreign buys −5.2% → +0.4%, their share 28% → 23% |
| Expected return ≥ required ± 2 points for buys and sells | on | The same 20-60% upside is ~2.4 points a year on a low P/B and ~1.1 on a high P/B: the rule favours short duration (MSFT +37% and META +32% failed it). Off: US buy 12m in-sample +1.7% → −0.9%, CN 5.1% → 4.9%, HK unchanged | off (your choice; no in-sample gain) | US buy 12m 5.9% → 5.1%, CN −1.3% → −2.0% |
| Persistence floor under a new regime (PHI_NEW) | 0.5 | Panel, breaks that kept half their jump after 3 years, share of the new excess left after k years: CN in-sample 0.49 / 0.08 / −0.01 / 0.06 (k = 4-7), HK 0.36 at k = 4, US 1.08 at k = 4 (today's listings only) | CN 0.05, HK 0.1, US 0.5 | CN 0.58 / 0.20 / 0.06 / −0.05; HK 0.20 / 0.11 / 0.25; US 0.92 / 0.86 / 0.89 / 0.94 |
| Own last boom (log-odds) | ±0.5 | Panel: coefficient ~0 in every market; out-of-sample log loss = the base rate's | 0 | — |
| Buys only from the largest companies (CN, US 300; HK 200), US buys from US listings | none | Section 13. Buy 12m in-sample about the same (CN +1.4, HK +5.3, US −6.8 points) | on (your choice) | buy 12m lower in every market (CN −5.8, US −4.7, HK −6.8 points) |
| Momentum weight in the buy ranking | 0 | Buy return 12m: 0 → 3.4%, 0.25 → 4.8%, 0.5 → 5.7%, 1.0 → 5.3% | 0.5 | 2.9% → 5.8% |
| λ (industry premium) | 0.5 | 0: +0.001 IC; 1.0: −0.002 | 0.5 (no gain) | 0 would have been +0.011 |
| Discount rate | implied | configured −0.032 IC (US −0.045, HK −0.046) | implied (your default) | configured would have been +0.013 |
| Anchor weights | intrinsic/peer/own 0.6/0.3/0.1, cyclical 0.5/0.1/0.4 | intrinsic only ±0.000; more peer −0.006; more own −0.005; equal −0.007 | unchanged | intrinsic only +0.002 |
| History weight and cycle rules | (1.0, 0, 0.3, 0.6), band 0.3-0.7 | Panel: halving the cycle factors forecasts the next 3 years' ROE better (MAE 8.40 vs 8.59 points pooled; 10.11 vs 10.33 out of sample); returns: −0.011 IC | unchanged (the value's job is ranking) | — |
| Consensus haircut | 10/25/50% | not testable (no consensus history) | unchanged | — |
| Momentum floor | industry z ≥ −0.5 | section 6 | unchanged | — |
| Base-rate grouping | steady / cyclical | section 6 | unchanged | — |

Confidence and the 12-month expectation (A2.5), out of sample:

| | 高 | 中 | 低 |
|---|---|---|---|
| Buy and sell picks right (12 months), all markets | 55% (107 picks; 67% of 81 without the size floor) | 62% (516) | 57% (7) |
| Any valued stock: sign of the upside right (CN / US / HK) | 51% / 55% / 57% | 53% / 57% / 51% | 55% / 56% / 52% |
| β, share of the log gap closed in 12 months (CN / US / HK) | +0.14 / −0.01 / +0.19 | +0.09 / +0.10 / +0.16 | −0.01 / +0.01 / +0.01 |

β is small: a +50% upside has meant about +4% over the universe in the next 12 months (CN, HK 高/中), and ~0 at
低. β by archetype, out of sample: financials +0.09-0.10 in every market; steady −0.02 to +0.03; growth −0.05 to
+0.04. Before Phase 10 prints a 12-month expectation, it should use β by band and market. Confidence orders β
in CN and HK, but not the hit rate of the sign, and not in the US.

## 5. Panel studies

**Regime base rates** (up-breaks; "kept" = at least half of the ROE jump 3 years later). Base rates fell sharply
after 2023: CN 24% in-sample → 10% out of sample, US 64% → 38%, HK 18% → 20%. Every model overpredicts out of
sample (CN predicted 23%, realized 10%). Production measures the base rates on every run from all known
outcomes, so they follow such drift. Out-of-sample log loss (lower is better):

| Grouping | CN | US | HK |
|---|---|---|---|
| all episodes | 0.389 | 0.807 | 0.499 |
| steady / cyclical (v2) | **0.373** | 0.821 | 0.500 |
| any loss in 5 years | 0.381 | 0.811 | **0.496** |
| 2+ revenue down years | 0.385 | **0.802** | 0.498 |
| new ROE ≥ 35% | 0.378 | 0.808 | 0.503 |
| logistic on all evidence | 0.354 | 0.943 | 0.482 |

Evidence one at a time (in-sample logistic, out-of-sample log loss against the base rate):
- **CN:** cyclical history helps (0.373 vs 0.389), then the level of the new ROE (higher lasts less, 0.377) and
  ROE volatility (0.383).
- **US:** nothing helps.
- **HK:** revenue acceleration and ROE volatility help marginally.
- **The stock's own earlier episode:** no power anywhere, hence weight 0.
- **Untested:** consensus durability, revisions, 业绩预告 type and the capex gauge, which need consensus or have
  under 10 yearly observations. They keep their first-guess weights.

The full logistic model is better calibrated in CN and HK but worse in the US. It isn't adopted: its gain in
CN rests on two collinear terms (jump size and new level).

**Normal ROE** as a forecast of the next 3 years' average ROE, mean absolute error in points (CN, in / out of
sample): today's ROE 7.65 / 8.07, 10-year mean 10.18 / 11.45, v2's normal 7.62 / 7.98. Normalization beats
both benchmarks, but only narrowly against today's ROE.

## 6. Your review questions (2026-10-18)

**Momentum in the buy ranking** (v2's buys ranked by confidence-weighted upside + w × momentum z; buy return
over the universe at 12 months / share beating it):

| w (industry floor) | CN in | US in | HK in | CN out | US out | HK out |
|---|---|---|---|---|---|---|
| 0 (Phase 8) | +3.9% / 57% | +1.3% / 47% | +4.9% / 50% | −9.5% / 36% | +4.2% / 52% | +14.0% / 67% |
| 0.25 | +7.2% / 62% | +1.0% / 47% | +6.3% / 56% | −9.2% / 38% | +7.1% / 55% | +12.1% / 66% |
| **0.5 (chosen)** | +6.1% / 60% | +1.8% / 48% | +9.2% / 58% | −7.1% / 39% | +4.4% / 53% | +20.0% / 66% |
| 1.0 | +7.3% / 61% | +2.3% / 51% | +6.3% / 57% | −7.8% / 38% | +5.6% / 53% | +29.6% / 67% |

Consensus revisions in the ranking can't be tested historically. In the 2026 window (section 8), the 1-month
FY2027 revision had a 1-month IC of +0.057 (t 1.0, 8 dates).

**The momentum floor** (w = 0 / w = 0.5; buy return 12m averaged over the markets):

| Floor | in, w 0 | out, w 0 | in, w 0.5 | out, w 0.5 |
|---|---|---|---|---|
| industry-relative z ≥ −0.5 (v2) | 3.4% | 2.9% | **5.7%** | 5.8% |
| whole market z ≥ −0.5 | 4.2% | 2.1% | 4.2% | 4.4% |
| no floor | 4.2% | −0.2% | 3.2% | 5.0% |

At w = 0 the market floor and no floor gain 0.8 points in-sample (under the 1-point bar) and lose out of sample.
With momentum in the ranking, the industry floor is best in-sample. NVDA stays out of the buys: its momentum is
still below its industry's.

**The base-rate history group for 中际旭创.** In CN the steady/cyclical split is the best-calibrated simple
grouping out of sample (table above):
- In-sample steady-history breaks kept 19%, cyclical-history ones 32%.
- After 2023 steady-history breaks kept 6% and cyclical ones 19%.
- Pooling all episodes ("all", 17% today) or splitting on losses is worse.

So 中际旭创 keeps the steady base rate, 12% from today's whole panel.

## 7. Checks 1-2 (v1)

Names the checks removed from v1's buy and hold picks, against the names that took their places. Return over the
universe; n = name-dates.

| | 1 month | 3 months | 12 months |
|---|---|---|---|
| CN excluded / replacements | +2.1% / −1.8% (50) | −0.4% / +2.4% (45) | **−20.7% / +1.3% (42)** |
| US | −0.8% / −0.2% (42) | −2.6% / −0.5% (42) | +6.7% / −9.2% (38) |
| HK | −1.0% / +1.0% (99) | −2.3% / +4.0% (99) | **−0.7% / +7.0% (96)** |

- **Check 1 stays.** Every exclusion above is check 1's, because check 2 needs consensus. Check 1 avoided 22 points
  of underperformance in CN and 8 in HK over 12 months, and cost 16 in the US (38 name-dates). v2 ignores the
  checks: its normal earnings are its answer.
- **Check 1 split by analysts: not measurable.** No consensus history. In the 2026 window the 10 names check 1
  removed (江波龙, 德明利, 佰维存储, ...) had fewer than 3 brokers in the archive, or brokers expecting next year's
  EPS below the last 12 months.
- **Check 2 stays as it is.** It never changed a pick: in the 2026 window it flagged 0-3 candidates a month, none
  in the top 5. It agrees with v2's own logic (earnings analysts expect to fall back aren't normal earnings).
- **Live tracking.** `track --signal` now recomputes v1's picks with and without the checks on every saved
  snapshot. It reports the excluded names against the replacements, and splits check 1 by "3+ analysts expect
  next year's EPS ≥ the last 12 months". The answer builds from today's snapshots on.

## 8. News test, revisions and the 2026 consensus window (CN)

**News test (A2.8).**
- Sample: 2,400 one-day moves beyond 2.5 standard deviations against the CSI 300, top-800 stocks, 2021-08 to
  2026-07, half up and half down.
- "With news": an announcement on CNINFO the day before or the day of the move that names results, a forecast,
  a contract or award, M&A, a buyback, holder buying or selling, a placement, an investigation, an inquiry
  letter, a dividend, a project or capacity. The company's own "abnormal trading" notice doesn't count. 630 moves
  had news, 1,770 didn't.
- Results: return after the move in its direction, over the CSI 300 (t):

| | 5 days | 20 days | 60 days |
|---|---|---|---|
| in-sample, up with news (135) | −0.6% (−1.2) | −1.9% (−2.1) | −3.2% (−2.2) |
| in-sample, up without news (398) | +0.3% (0.8) | +0.2% (0.3) | +0.1% (0.1) |
| in-sample, down with news (182) | +0.8% (1.7) | −0.1% | −0.9% |
| in-sample, down without news (357) | −0.2% | −0.8% (−1.4) | −0.8% |
| out of sample, up with news (125) | −0.5% | −0.7% | +2.4% (1.5) |
| out of sample, up without news (542) | +1.3% (3.4) | +1.8% (2.6) | +2.5% (2.5) |
| out of sample, down with news (188) | 0.0% | −0.5% | +1.0% |
| out of sample, down without news (473) | +0.1% | −0.3% | −1.8% (−2.1) |

- Verdict: the A2.8 pattern doesn't hold. In-sample, up-moves with news reversed. After 2023, up-moves without
  news continued and down-moves without news bounced. So attribution doesn't enter the score. Phase 11's event
  layer should label moves (with or without a matching event) and leave values alone.

**2026 consensus window.** Point-in-time consensus for 2026-01..09: per stock, the median of each broker's newest
report in the trailing 120 days. Years 1-3 are FY2026-28; FY2025 forecasts are gone from the archive, so year 1
is blank before a stock's FY2025 report. About 185 stocks a month had 3+ brokers in two consecutive months.
- Rank IC, 1 month / 3 months: v1 +0.017 / +0.067, v2 +0.048 / +0.185 (6-8 dates, t ≤ 1); FY2027 revision over
  the month +0.057 (t 1.0) / +0.037. Too short to calibrate anything.
- Weekly consensus snapshots (Phase 7) give live revisions from 2026-11-15; `track --signal` scores them as they
  come.

## 9. Limits

- **No consensus history.** The switch rule was evaluated on the no-forecast versions of v1 and v2. The
  forecast-dependent pieces weren't tested before 2026, and the 2026 window is too short to test them:
  - v1: the forward lens and check 2;
  - v2: consensus years 1-3 and their haircut, analyst confirmation of regime breaks, revisions in the ranking.

  They go to `track --signal` on the live snapshots (section 11). Confidence is mostly 低 in the backtest (53-63%
  of stocks; production 29-36%).
- **Survivorship.**
  - CN: Eastmoney's tables drop delisted companies (乐视网 and 康得新 are missing from 2019 rows). In the
    通达信 period, 0-170 A-shares traded on a month end (70 on average) are missing from Eastmoney's table that
    day: 0.9% of the market's turnover on average, at most 2.6%. They can't be valued (no fundamentals). The
    same gap before 2021-08 can't be seen.
  - US and HK: today's listings only, which overstates persistence and base rates (US breaks kept ~90% of their
    new excess).
- **US** has annual numbers only (growth = fiscal year on year), and the universe is thin before 2018.
- **HK** fundamentals are lagged 3 months. The universe is the top 410 by market value: 307 of today's 407
  production names are in it.
- **No turnover screen or ST data before 2021-08** (CN). Industries for US/HK are today's.
- **Overlapping 12-month windows.** The t-statistics count n ÷ 12 independent observations. In-sample 12-month
  returns of 2023 dates run into 2024.
- **A4's sector premium from each sector's own historical implied return wasn't run.** λ from 0 to 1 moved the
  IC by at most 0.003, so the industry premium barely matters for ranking.

## 10. Today's v2 lists after calibration (2026-10-18 snapshot, `v2 --date 2026-10-18`)

| | Phase 8 | Phase 9 (with the US review) |
|---|---|---|
| NVDA | +74% 中 (p 54%) | +97% 中 (p 66%: the own-boom penalty is gone); fails the momentum floor |
| MU | +71% 低 | +103% 低 (p 33% → 45%; US floor 0.5) |
| TSM | +67% 高 | +67% 高; fails the momentum floor |
| MSFT / META | +37% 高 / +32% 高, failed the expected-return rule | +64% 高 / +60% 中, buy candidates ranked 22nd and 30th |
| 中际旭创 | −20% 中 | −56% 低 (V_new 1,741 → 731: CN breaks fade; p 22%) |
| 江波龙 / 佰维存储 | −29% / +133% | −39% / +10% |
| Toyota / CTSH / OMC | +44% 高 / +68% 高 buy / +129% 低 | +36% (Japan's premium) / +67% / +129% 低 |
| AAPL / 贵州茅台 / 腾讯 | −27% / −18% / +24% | −27% / −34% / −5% (lower φ: CN/HK franchises are worth less) |

Buys with the size floor (section 13); holds and sells are unchanged by it:
- **CN:** 招商证券, 保利发展, 上港集团, 万华化学, 中信特钢.
- **US:** Merck, Target, Charles Schwab, Applied Materials, Cummins.
- **HK:** 中国太平, 中银航空租赁, 中国海外发展, 中信股份, 中国太保.

Before the floor:
- **CN:** 天华新能, 九安医疗, 招商证券, 青岛银行, 财通证券.
- **US:** Incyte, Merck, Ecopetrol, Target, ORIX.
- **HK:** 中国太平, 中银航空租赁, 中国民航信息网络, 碧桂园服务, 德翔海运.

The CN market-implied return fell from 7.7% to 6.1%: with less persistence the same prices imply a lower return.

## 11. Signal tracking and rerun

`uv run python -m stockreport track --signal` scores every saved snapshot with v2 columns, using the same code
as the backtest (stockreport/signal.py):
- v1's and v2's rank IC at 1, 3 and 12 months;
- the buckets against the equal-weight snapshot universe and the index;
- v2 buys by confidence;
- checks 1-2, excluded against replacements, with the analyst split;
- the forecast-dependent pieces the backtest couldn't test: v2's rank correlation among stocks with 3+
  analysts, with the haircut (history weight ≥ 0.5) and without it; analyst-confirmed regime breaks we call
  cheap against those we call dear; the rank correlation of the 4-week consensus revision (from 2026-11-15),
  the evidence for putting revisions in the buy ranking.

It is blank until the first snapshot (2026-10-18) is a month old.

Rerun (≈1.5 h; data/backtest ≈ 0.7 GB):

```
uv run python -m backtest.fetch sw eastmoney tdx reports   # point-in-time CN tables
uv run python -m backtest.run build cn|us|hk               # snapshots, v1, v2 inputs per month end
uv run python -m backtest.calibrate grid|grid2|grid3|grid4 cn|us|hk
uv run python -m backtest.panels_run cn|us|hk              # regime, persistence, normal-ROE panels
uv run python -m backtest.news sample                      # CNINFO, ~50 min
uv run python -m backtest.calibrate compare                # v1 vs v2 (Phase 8 and config.toml)
uv run python -m backtest.report                           # data/backtest/results.md
```

## 12. US review (2026-10-18, after your question on the US buys)

You asked why the US buys were small or foreign names (CPAY, ORIX, Ecopetrol, CTSH, Franklin), with no large
compounders and no AI leaders.

**What v2 is.** Today's US upside rank-correlates with earnings yield 0.49 and book yield 0.41, with ROE 0.02,
momentum −0.22 and size −0.09. In the backtest, without consensus, the correlation with earnings yield is
0.65-0.84 a date. What v2 ranks beyond plain earnings and book yield:

| | CN | US | HK |
|---|---|---|---|
| in-sample | +0.027 (0.7) | +0.045 (2.5) | −0.028 (−0.8) |
| out of sample | +0.018 (0.9) | −0.063 (−1.7) | −0.023 (−0.3) |

The valuation machinery has not shown an edge over plain cheapness. v2's buckets add value in CN and HK
(section 3).

**Biases found and changed:**

| Bias | Evidence | Change |
|---|---|---|
| Foreign listings valued at the US rate | 22% of the US universe, 33% of v2's US buys; those trailed US buys by 11 points in-sample and 12 out of sample | Country premium (config `country_lambda` = 1): the listing country's median implied return over home listings', for countries with 5+ valued listings; the rest pooled. Today: Japan +0.7 points, UK and Ireland +1.1, China +1.9, Brazil +2.5, Canada −0.9, the pool (Colombia, Mexico, Taiwan, ...) +1.1. Ecopetrol's +1.1 is small for Colombian risk; such names would need an external per-country risk premium. |
| Expected return ≥ required + 2 points | The same 20-60% upside is ~2.4 points a year on a low P/B, ~1.1 on a high P/B. MSFT and META failed it at +37% / +32%. | Removed, for buys and sells; the upside thresholds (+20% / −25%) are the margin. |
| A 3-year fade chosen on CN and HK | It cut MSFT +64% → +37%, NVDA +97% → +42%, META +60% → +32%. The US in-sample preferred 10 years. | Fade per market: CN, HK 3; US 10. |

**Effect in the US backtest:**

| | in-sample | out of sample |
|---|---|---|
| IC 12m | 0.054 → 0.056 | 0.067 → 0.060 |
| buy 12m | +0.7% → −0.9% | +3.1% → +5.1% |
| buy − sell 12m | 6.8% → 5.1% | 11.4% → 14.1% |
| foreign buys' share (no country premium → premium) | 22% → 18% | 28% → 23% |

The two rule changes you chose don't pay in-sample, and do out of sample. Neither moved the US switch result:
v1's IC is still higher (0.076).

**Not changed, and why:**
- **Asset-light compounders with small books** (AAPL P/B 45, MA 45, LLY 35, COST 12) stay 27-67% below price
  under any fade. A residual-income value starts from book value, and buybacks shrink it. Growth is capped at
  15% fading to 4%, and the prices imply 120-300% ROE for 10 years. This is a limit of book-based valuation.
  Their confidence is usually 低, and a sell needs deterioration, so v2 rarely sells them (WMT is a sell on its
  net-margin screen).
- **NVDA (+97%), TSM (+67%), UNH and AVGO** fail the industry-relative momentum floor (section 6).
- **The ranking is size-neutral.** The largest companies sit closest to v2's value, and momentum now counts
  in the ranking. So MSFT (+64% 高) ranks 22nd of 72 buy candidates and META 30th, behind names with larger
  upside or stronger momentum.

**Today's US lists:**
- **Buy:** Incyte +70% 中, Merck +52% 高, Ecopetrol +54% 中, Target +26% 高, ORIX +27% 高.
- **Hold:** Allstate, Progressive, Itaú, Viper Energy, Amer Sports.
- **Sell:** Salesforce, RTX, Welltower, Ericsson, Phillips 66.

**What the US test can't settle.** The universe is today's survivors: small stocks beat large ones with an IC
of +0.14, t 3.4, a look-ahead effect. The data is annual and has no consensus. Plain book yield did best out
of sample. So the backtest can't say whether v2's skepticism about the US compounders is right. Holding the
market's compounders and AI leaders would be a quality/growth objective, not a parameter of this engine.

## 13. Size floor (2026-10-18, your choice)

Buys now come only from the 300 largest companies in CN and the US and the 200 largest in HK (config
`buy_largest_n`), and US buys only from US listings (`buy_home_only`). Holds and sells are unchanged. The
valuation is unchanged too; the rule only decides where buys may come from. Before, 13 of 15 buys sat outside
their market's 100 largest. The ranking took the biggest estimated gaps, and those come most often from smaller,
thinly covered companies whose estimates are noisiest (section 12).

**Backtest, buy return over the universe at 12 months (share beating it):**

| | CN | US | HK |
|---|---|---|---|
| in-sample, no floor | +4.9% (62%) | −0.9% (46%) | +4.1% (57%) |
| in-sample, floor | +6.3% (62%) | −7.7% (36%) | +9.4% (66%) |
| out of sample, no floor | −2.0% (48%) | +5.1% (56%) | +22.1% (59%) |
| out of sample, floor | −7.8% (41%) | +0.4% (40%) | +15.3% (56%) |

- In-sample the floor helps CN and HK. It hurts the US, whose test universe (today's listings) flatters smaller
  companies.
- Out of sample it costs buy return in every market. The switch rule now passes only in CN (section 1).
- So the floor buys comprehensibility at a measured cost after 2023, not a return edge. Large companies weren't
  safer in the backtest either: the 100 largest lagged the market by 20+ points over 12 months 29-45% of the
  time, like any stock.

**Today's buys** (upside, confidence, rank by market value):

| | |
|---|---|
| CN | 招商证券 +24% 高 #100; 保利发展 +115% 中 #250; 上港集团 +57% 高 #120; 万华化学 +43% 高 #62; 中信特钢 +44% 高 #248 |
| US | Merck +52% 高 #31; Target +26% 高 #240; Charles Schwab +62% 中 #99; Applied Materials +59% 高 #36; Cummins +69% 高 #235 |
| HK | 中国太平 +33% 高 #151; 中银航空租赁 +72% 高 #188; 中国海外发展 +58% 高 #79; 中信股份 +68% 高 #35; 中国太保 +42% 高 #45 |

Two of them are developers (保利发展, 中国海外发展). v2 sees cheap books and steady history there; the market
prices China property risk that v2's data can't see.

MSFT (+64%) and META (+60%) are within the floor but still rank behind these on upside plus momentum. NVDA
(+97%) and TSM (+67%) still fail the momentum floor.

## 14. Valuation v3 (Phase 13, 2026-10-20; backtest/v3.py)

v3 without consensus (the company's own trend) on the same cached month-end snapshots as v1 (section 2), with
base rates from the history public on each date: CN 申万 level 1 on the annual results since 2009, US SEC frames
since CY2009 (every filer, dead companies included), HK the Eastmoney history since 2015 (survivors). The first
HK dates (2016-10..2018) have too little history for base rates and get no values. v1 here reproduces section 3
exactly. Phase 9's v2 scripts (calibrate.py, studies.py, panels_run.py, report.py) were removed with v2; git
history has them.

**Calibration** (in-sample, a value replaces the default only for ≥ 0.005 more 12-month rank correlation, as in
Phase 9; one at a time, then jointly for the US). Default: 5-year fade, 10% tolerance, long-run ROE = the
largest third's median.

| Parameter | CN in-sample IC 12m | US | HK | Chosen |
|---|---|---|---|---|
| fade years 3 / 5 / 10 / 15 | **0.128** / 0.121 / 0.105 / 0.091 | 0.018 / 0.022 / 0.031 / **0.039** | **0.123** / 0.118 / 0.106 / 0.096 | CN 3, HK 3, US 15 |
| tolerance 0 / 10% / 25% | 0.122 / 0.121 / 0.116 | 0.015 / 0.022 / **0.036** | 0.120 / 0.118 / 0.113 | US 25%, else 10% |
| long-run ROE market / r | 0.121 / 0.110 | 0.022 / **0.038** | 0.118 / 0.118 | US r, else market |
| HK haircut 0 / 10 / 20 / 30% | | | 0.118 / 0.119 / 0.119 / 0.120 | 0 (no value clears the bar) |

US jointly: fade 15 0.039; + tolerance 25% 0.048; + long-run ROE r 0.048; all three **0.052** (chosen; out of sample
0.074, buy − sell −56.1%, against 0.120 and −2.9% for the default). The US in-sample correlations are weak
(t < 1), so this choice mostly follows noise.

**v1 vs v3 vs the plain benchmarks**, 12 months (rank IC, t; buckets vs the equal-weight universe):

| | in IC | out IC (t) | out buy | out sell | out buy − sell |
|---|---|---|---|---|---|
| CN v1 | +0.084 | −0.009 (−0.2) | −0.9% | +3.0% | −4.0% |
| CN v3 | +0.128 | −0.040 (−0.5) | −9.8% | +2.0% | −11.8% |
| CN E/P / B/P | +0.087 / +0.152 | −0.041 / −0.003 | | | +7.6% / −42.1% |
| US v1 | −0.003 | +0.076 (1.6) | +2.7% | +1.3% | +1.4% |
| US v3 | +0.052 | +0.074 (1.7) | +8.7% | +64.8% | −56.1% |
| US E/P / B/P | −0.039 / −0.027 | +0.075 / +0.160 | | | +0.7% / +29.6% |
| HK v1 | +0.074 | +0.049 (1.5) | +8.5% | −22.1% | +30.6% |
| HK v3 | +0.123 | +0.141 (2.1) | +2.0% | +4.9% | −2.9% |
| HK E/P / B/P | +0.080 / +0.092 | +0.116 / +0.110 | | | −6.7% / +11.5% |

- **Done-when (1) is not met.** v3 beats v1 on rank correlation out of sample only in HK (US a tie), on buy − sell
  in no market, and the better of plain E/P and B/P only in HK. It stays in shadow.
- **Ranking vs buckets.** v3's ranking is competitive (HK best of all four; in-sample better than v1 everywhere),
  but its buckets lose: with one discount rate per market, the largest upsides are low-P/B financials and state
  companies, the largest downsides high-P/B growth names, and after 2023 the growth names kept rising (US sells
  +65% over the universe). v3's upside ranks stocks almost exactly as the return the price implies at base-rate
  earnings does (rank correlation 0.97-0.98 on 2026-10-19), and by industry that implied return runs from ~4.5-6%
  (software, semiconductors, staples) to 11-17% (banks, insurers, construction) against one rate per market (CN
  5.0%, US 6.8%, HK 7.6%).
**Industry risk premium (your call, 2026-10-20).** One rate per market turned each industry's pricing into
upside (above). Each stock's rate = the market's + λ × its industry's premium (the median rate its stocks' prices
imply at base-rate earnings, over the market's; 5+ stocks, else the parent sector's; −3..+6 points), measured
within each market. In-sample (other values as chosen above), rank IC 12m / buy − sell 12m:

| λ | CN | US | HK |
|---|---|---|---|
| 0 | 0.128 / +2.8% | 0.052 / −12.1% | 0.123 / +3.1% |
| 0.25 | 0.129 / +7.3% | 0.051 / −10.6% | 0.124 / +1.9% |
| 0.5 | 0.134 / +4.1% | **0.052 / −9.0%** | **0.123 / +7.8%** |
| 0.75 | **0.135 / +4.1%** | 0.051 / −14.5% | 0.118 / +13.6% |
| 1.0 | 0.134 / +3.7% | 0.050 / −13.8% | 0.105 / +15.6% |

Rule (λ targets the levels and the lists, so the bucket spread decides): the best in-sample buy − sell among the λ
whose in-sample rank correlation is within 0.005 of the best: CN 0.75, HK 0.5, US 0.5. US foreign listings also
carry half their country's premium (Phase 9's country premium; in-sample IC 0.052 → 0.060 at 0.5, 0.058 at 1; with
the country field the backtest's US buys are US listings only, as configured).

**v3 with the premiums, out of sample, 12 months** (v1, E/P and B/P as above):

| | IC (t) | buy | sell | buy − sell (t) |
|---|---|---|---|---|
| CN v3 | +0.016 (0.3) | −5.3% | −16.8% | +11.4% (1.1) |
| US v3 | +0.032 (0.9) | +3.4% | +50.6% | −47.2% (−0.9) |
| HK v3 | +0.120 (2.4) | +9.2% | −13.0% | +22.2% (2.0) |

- **Item (1):** CN meets it (beats v1 on both, and E/P and B/P); HK beats v1 and E/P on rank correlation but trails
  v1's buy − sell (+22.2% against +30.6%); the US fails. The better of E/P and B/P is beaten in two of three (CN, HK).
- **The US sells:** the median US sell trailed the universe (−5%), but Micron was a sell on 11 of the 21 dates
  and rose ~450% over the universe within 12 months each time (the 2024-26 memory boom); Corning +174% (7 dates).
  Without Micron US buy − sell is −1.6%, without both +15.3%. The US in-sample correlations are weak (t < 1), and
  the US out-of-sample rank correlation is lower with every in-sample choice than with the defaults (0.120).

- Rerun (~6 min; ~25 min for the grids): `uv run python -m backtest.v3 compare` (data/backtest/v3_results.md) and
  `uv run python -m backtest.v3 grid|lambda|country cn|us|hk` (data/backtest/v3_<grid>_<market>.csv), on the snapshots built by
  `uv run python -m backtest.run build cn|us|hk`.

## 15. Trend first (Phase 13, 2026-10-20; trend.py, outliers.py, backtest/v3.py)

Your call (2026-10-20): read the business trend first, then let valuation ask whether the price already reflects
it, measured separately per market, and tested in- and out of sample before adopting anything. Every number
below is on the same frames as section 14 (v3 without consensus, the industry premium as chosen), so v3's values
and rank correlations are unchanged; what changes is the lists. Rule for adopting: Phase 9's bar in-sample (+0.005
rank correlation, or +1 point of 12-month buy − sell) and then not losing out of sample.

**The evidence** (trend.py, point-in-time): votes of +1 / −1 outside a dead band for revenue growth acceleration
(latest fiscal year over the mean of the two before, ±5 points), profit growth acceleration (growth as the change
over the mean absolute level, ±20 points), the ROE trend (latest over years 2-3 before, ±2 points), 12-1 month
momentum over the market's median (±10 points) and the 4-week consensus revision (±2%, live only). Class: improving
at a vote sum ≥ 2, deteriorating ≤ −2 (≥ 1 / ≤ −1 with price votes only).

**1. Do improving companies keep their growth and ROE longer?** No. On every start public today (the base-rate
panels, business votes only; `persistence`, data/backtest/v3_persistence.md):

| | starts (imp / stable / det) | kept 5% a year, 5 years: imp / stable / det | median years at 10%: imp / det | ROE change in 3 years: imp / det |
|---|---|---|---|---|
| CN | 8,246 / 38,201 / 15,644 | 36% / 44% / 34% | 1.7 / 1.0 | −5.9 / −2.9 points |
| US | 5,949 / 23,595 / 5,241 | 37% / 47% / 48% | 1.6 / 3.2 | −6.2 / +0.2 points |
| HK | 2,464 / 10,946 / 3,242 | 25% / 29% / 23% | 0.9 / 0.9 | −7.4 / −4.4 points |

Within the same growth × ROE cell, improvers kept 5% growth for 3 years as often as deteriorators in CN (+0.00),
less often in the US (−0.15) and HK (−0.07). A year that just accelerated is usually a high base: profit and
ROE revert. Splitting the base-rate cells by this band (in place of size) lowered the in-sample rank correlation
(CN 0.131 vs 0.135, US 0.060 vs 0.060, HK 0.119 vs 0.123; out of sample 0.014 / 0.030 / 0.134 vs 0.016 / 0.032 /
0.120), so it was not adopted and was removed from the app after the test (commit 2e1c2a9 has it).

**2. Your thesis, cell by cell** (12-month return over the universe, in % per date; cheap = v3 upside ≥ 20%,
expensive ≤ −25%; data/backtest/v3_map_cells_<market>.csv):

| | price trend: expensive, rising / falling | cheap, rising / falling | business trend: cheap, improving / deteriorating |
|---|---|---|---|
| CN in / out | +1.2 / −3.4 · +9.4 / −2.4 | +3.5 / +0.2 · −5.4 / −3.1 | −2.2 / +7.1 · +4.6 / −3.9 |
| US in / out | −0.9 / −2.4 · +5.1 / +0.1 | −3.1 / +4.0 · −1.7 / −1.8 | −1.4 / +1.8 · +1.6 / −2.0 |
| HK in / out | +2.0 / −6.1 · +3.1 / +0.1 | +6.9 / −2.9 · −0.2 / +1.1 | +4.5 / −3.3 · +3.9 / −1.6 |

- "Expensive but rising: don't sell" holds in all three markets in both samples.
- "Cheap but deteriorating is a value trap" holds in HK in both samples; in CN and the US it reversed in-sample
  (cheap and deteriorating did better: CN +7.1% against −2.2%), and held out of sample (2024-26, the AI boom).

**3. The trend × valuation map** (shadow.buckets; `map`, data/backtest/v3_map_<market>.csv). Buy: improving (or
stable too) at upside ≥ 20%; a cheap but deteriorating stock is never a buy; an expensive improver is a hold, never
a sell; a strict sell needs a deteriorating trend. Votes counted: all, business only, or price only. 12-month buy −
sell against the universe:

| | v2 rules (before) in / out | best map variant in-sample | its in / out | adopted |
|---|---|---|---|---|
| CN | +4.1% / +11.4% | price votes, buys improving | +3.4% / −6.3% | no (no in-sample gain) |
| US | −7.0% / −47.2% | price votes, buys stable too | +1.3% / −24.5% | **yes** (+8.3 in, +22.7 out) |
| HK | +7.8% / +22.2% | price votes, buys stable too | +10.1% / −2.8% | no (lost 25 points out of sample) |

The other variants: business or all votes lost in-sample in CN (−4.9% to −8.5%) and HK (−7.9% to +4.5%); in the
US they gained less than price votes (−3.8% to −5.5% against −7.0%). The US gain comes from not selling high-momentum names: Micron, a sell on 11 of 21 dates
with v2's rules, is an improver every time. Every t-statistic here is under 1.

**4. The trend in the ranking**: upside percentile + w × class. CN with price votes and w = 0.1: rank
correlation 0.140 in / 0.021 out against 0.135 / 0.016 (+0.005 both, at the bar; CN's buy ranking already adds
0.5 × momentum). The US lost in-sample at every w; HK gained in-sample (up to +0.021) and lost out of sample at
every w. Nothing adopted.

**5. CN, an emotional market (your question, 2026-10-20; `cn`, data/backtest/v3_cn_signals.md).** The A-share
signals a-stock-data documents that the backtest can see point-in-time: limit-up days in 3 months (speculative
heat), abnormal turnover (1-month over 12-month traded value; packages from 2021-08 only), the month's largest
daily return and volatility, the 1-month return, and the latest 业绩预告. Rank correlation, in / out of sample:

| | 1 month | 12 months |
|---|---|---|
| limit-up days | −0.049 (t −3.3) / −0.056 (t −1.8) | −0.072 (t −2.1) / −0.028 |
| abnormal turnover | −0.068 (29 dates) / −0.036 | −0.043 / −0.057 |
| largest daily return | −0.054 / −0.042 | −0.104 / +0.032 |
| volatility | −0.061 / −0.046 | −0.136 / +0.050 |
| 1-month return | −0.031 / −0.046 | +0.025 / −0.010 |
| 业绩预告 tone | +0.010 / +0.022 | −0.033 / +0.068 |

Heat is the one signal with the same sign in both samples at both horizons. By cell, an expensive stock with 2+
limit-up days trailed the universe by 6.0% (in) and 4.4% (out) over 12 months, against +0.2% / +6.7% for an
expensive calm one; for cheap stocks it flips. As a sell rule (strict sells need 2+ / 3+ limit-up days instead of
v2's weakness) it gained in-sample (+9.2% / +8.8% against +4.1%) and lost out of sample (−7.1% / −10.6% against
+11.4%: v2's sells, weak momentum, falling profit or a screen failure, did −16.8%). Not adopted; removed from the
app after the test (commit 2263b4f has it). Northbound flows, margin balances, shareholder counts, lock-up
expiries, institutional visits and the 龙虎榜 have no point-in-time history here; they can be collected from now.

**6. Outliers checked, not normalized (your rule; `outliers`, data/backtest/v3_outliers.md).** Every valued stock
beyond ±100% or labelled gets a verdict (outliers.py): 行业 (its industry is off as a whole: check the method for the
industry), 数据错误 (a figure 20%+ off its second source, revenue too for own-trend growth, or a deep-dive veto:
out of the lists), 证据支持 (the trend explains the price, or a deal / risk / capital filing in 30 days: kept, risk
flagged), else 需复核 (your review list, with what the value rests on). The backtest has no second sources, filings
or deep dives in the past, so its verdicts are 行业 / 证据支持 by the trend / 需复核. Outliers are 24-39% of valued
stock-dates. 12 months later (out of sample; the market was "right" when a cheap one trailed or an expensive one beat
the universe):

| | cheap: 行业 / 证据支持 / 需复核 | expensive: 行业 / 证据支持 / 需复核 |
|---|---|---|
| CN | −4.5% / −1.6% / −0.6% | +22.9% / +3.3% / +1.4% |
| US | −3.5% / −2.2% / −1.5% | +4.5% / −1.3% / −9.5% |
| HK | +2.6% / −5.4% / +3.5% | +2.2% / −2.6% / −9.7% |

Out of sample the market was right about whole industries that looked expensive (CN +22.9%: semiconductors +39%,
communications equipment +98%, electronic components +77%; expensive software fell 16-20%) and about cheap stocks whose trend was deteriorating (证据支持, the value-trap flag: −1.6% / −2.2% /
−5.4%); v3 was right about unexplained expensive outliers in the US and HK (−9.5% / −9.7%). In-sample several of
these signs differ (e.g. CN cheap outliers +1.8% to +2.5%). `track --signal` now reports the same split live.

**7. v1, v3 and the plain benchmarks with the lists as adopted, out of sample, 12 months** (v3's rank correlation
is the same in both rows; the US row is the only change from section 14):

| | rank IC v3 / v1 / better of E/P, B/P | buy − sell v3 before / v3 now / v1 / E/P / B/P |
|---|---|---|
| CN | +0.016 / −0.009 / −0.003 | +11.4% / +11.4% / −4.0% / +7.6% / −42.1% |
| US | +0.032 / +0.076 / +0.160 | −47.2% / **−24.5%** / +1.4% / +0.7% / +29.6% |
| HK | +0.120 / +0.049 / +0.116 | +22.2% / +22.2% / +30.6% / −6.7% / +11.5% |

What didn't work: the business trend as a buy filter in CN and the US, the trend band in the base rates, the trend
in the ranking, the HK map, and the CN heat sell rule. What did: price momentum protecting expensive names from the
sell list (adopted in the US), and the evidence verdicts, which separate whole-industry anomalies (a method
question) from single stocks (a review list) without changing any value.

- Rerun (~6 min for compare; seconds for the rest, on the saved frames): `uv run python -m backtest.v3 compare`,
  then `map cn|us|hk`, `persistence`, `outliers`, `cn`.

## 16. Industry checks and the thin US cell (Phase 13, 2026-10-20, your call: one more round)

Your rule: an industry that is off as a whole points at the method for that industry; a few stocks off are
individuals, checked with evidence. For each industry beyond ±30% today, the part of the method that drives it
(counterfactual medians on the 2026-10-19 snapshot, one component changed at a time), the fix tested in the
backtest, and how the industry did over the next 12 months on past dates when its median was beyond ±30%
(equal-weight industry return over the universe; "market right" when an expensive industry beat it or a cheap one
trailed it).

**Fixes tested** (`fixes` grid, in-sample / out of sample; 12-month rank IC and list buy − sell; bar as Phase 9):

| | CN | US | HK |
|---|---|---|---|
| base | 0.135 / 0.016 · +4.1% / +11.4% | 0.060 / 0.032 · +1.3% / −24.5% | 0.123 / 0.120 · +7.8% / +22.2% |
| no ROE drift in the base-rate path | 0.118 / 0.016 · +0.1% / +9.7% | 0.057 / 0.029 · −3.5% / −12.7% | 0.101 / 0.115 · +7.0% / +14.5% |
| pooled tail hazard, 100 company-years | 0.135 / 0.018 · +4.8% / +12.4% | 0.061 / 0.033 · **+2.6% / −24.0%** | 0.123 / 0.120 · +8.0% / +21.4% |
| pooled tail hazard, 300 | 0.135 / 0.020 · +4.1% / +12.0% | 0.062 / 0.032 · +0.7% / −23.0% | 0.122 / 0.120 · +8.8% / +24.6% |
| industry-level cells (CN 申万 L2, HK level 2) | 0.131 / 0.016 · −0.0% / +1.6% | — | 0.121 / 0.125 · −2.3% / +13.7% |

- **The thin US cell** (technology, 10-20% growth, ROE 8-15%, large: 63 starts) had no company fall behind 13%
  growth in years 5-9 with ~20-27 at risk, so the tail extension carried a zero hazard to 30 years and CACI,
  AMETEK and Roper sat at the 30-year cap. Pooled tail: when fewer than 100 company-years were at risk behind a
  cell's last 3 measured years, its 10-30 year hazard is the market's at the same growth rate. Adopted in the US
  (lists +1.3 points in-sample, +0.5 out; rank IC unchanged); CN and HK don't clear the bar and keep their own
  tails. Today: CACI +447% → +76%, AMETEK +350% → +43%, Roper +290% → +88% (durations 10-13 years); US stocks
  at the cap 22 → 1; beyond ±100% 6.9% → 6.4%.
- **No ROE drift** explains US energy (integrated oil −53% → −21%, E&P −50% → −6% today) but lowers the
  ranking in every market: not adopted (removed after the test; commit 6f780fe has it).
- **Industry-level cells** don't move CN semiconductors (median −44% either way) and lower the lists: not adopted.
- **Analysts' 3 years kept** (durations of at least 3 for covered stocks; Method 16's draft said so, the build
  counts the duration from today) closes most of CN tech's gap today but can't be tested at 12 months (no
  consensus history). On the CN 2026 consensus window (4-6 dates, covered stocks) it was mixed: 1-month IC −0.023
  vs −0.037, 3-month +0.173 vs +0.191, top − bottom fifth over 3 months +4.1% vs −1.9%. Your call; commit 6f780fe
  has the switch.

**Each industry beyond ±30% today:**

| market | industry | median | what drives it (counterfactual median) | when off before: in / out (dates) | reading |
|---|---|---|---|---|---|
| CN | 半导体 | −55% | analysts' 37% growth against a base-rate duration of 0.9 years (analysts' 3 years kept: −36%) | +10.7% (46) / +39.5% (13) | market right in both samples: v3 undervalues the industry |
| CN | 通信设备 | −56% | analysts' 40% growth, duration 0.9 (−36%) | — / +75.5% (2) | new; market right so far |
| CN | 元件 | −44% | analysts' years truncated (−1%) | — / +64.2% (3) | new |
| CN | 自动化设备 | −53% | analysts' years (−32%) | −6.0% (25) / +37.5% (3) | v3 right in-sample |
| CN | 电子化学品Ⅱ | −49% | analysts' years (−28%) | — | new |
| CN | 通用设备 | −49% | analysts' years (−22%) | −4.3% (12) / +51.0% (2) | v3 right in-sample |
| CN | 军工电子Ⅱ | −38% | analysts' years (−17%) | −8.8% (6) / +13.1% (5) | mixed |
| CN | 软件开发 | −57% | the price needs 15% growth for 17 years; no fix moves it | +0.1% (30) / +2.1% (21) | neither: the industry went sideways |
| CN | 乘用车 | +32% | 5 stocks, falling prices (momentum −37%) | — | new |
| US | Integrated oil | −53% | the energy cell's ROE drift (no drift: −21%) | +4.9% (20) / +9.7% (20) | market right in both |
| US | Oil & Gas Production | −50% | ROE drift (−6%) | −4.1% (26) / −5.6% (20) | v3 right in both |
| US | Semiconductors | −49% | analysts' 36% growth, duration 1.6 (−39%) | +3.4% (25) / +121.6% (4) | market right |
| US | Prepackaged Software | −35% | analysts' years (−20%) | +2.0% (53) / −13.9% (21) | mixed; v3 right out of sample |
| US | Life Insurance | +38% | the rate: prices imply 12% against 9.3% used (λ = 1: 0%) | — / −7.3% (1) | new |
| HK | 软件服务 | −31% | the rate: prices imply 5.7% against 6.5% used (λ = 1: 0%) | −3.8% (35) / −6.5% (21) | v3 right in both |
| HK | 银行 | +35% | the rate: prices imply 12% against 9.9% (λ = 1: 0%) | −4.2% (53) / −1.2% (21) | market right in both: cheap banks stayed cheap |
| HK | 建筑 | +37% | the rate: 17% against 9.8% | −7.4% (54) / +0.4% (19) | market right in-sample |
| HK | 其他金融 | +38% | the rate: 13% against 10.3% | +18.5% (2) / +31.4% (5) | v3 right (few dates) |
| HK | 保险 | +48% | the rate: 17% against 10.6% | +0.0% (22) / +24.5% (7) | v3 right out of sample |

What it says about the method, by group: (1) growth industries (CN tech, US semis and software) are where base
rates override analysts most; the record says the market was right in semiconductors in both CN and the US, v3 in
HK software and (out of sample) US software. (2) Energy: the chained ROE drift carries the 2015-2020 bust forward;
it was wrong for integrated oil and right for E&P. (3) Financials and construction in HK: only half the industry
premium is taken as risk; history sides with the market for banks and construction and with v3 for insurers.

**Stocks beyond ±100% today, by verdict** (your rule: individuals are checked, not normalized):

| | beyond ±100% | 数据错误 | 行业 | 证据支持 | 需复核 (unexplained) |
|---|---|---|---|---|---|
| CN | 37 (4.8%) | 0 | 4 | 18 | 15 (2.0%) |
| US | 50 (6.4%) | 2 | 9 | 20 | 19 (2.4%) |
| HK | 27 (7.8%) | 2 | 8 | 7 | 10 (2.9%) |

The largest remaining driver among unexplained US names is growth at the 40% cap (11 of 50; 5 are recoveries from a
depressed first analyst year: airlines, Stellantis), testable only with consensus history.

With the pooled tail, the US row of section 15's last table becomes: rank IC +0.061 in-sample / +0.033 out of sample, lists +2.6% / −24.0% (CN and HK unchanged); the US outlier split in data/backtest/v3_outliers.md moves by 1-2 points.

- Rerun: `uv run python -m backtest.v3 fixes cn|us|hk` (data/backtest/v3_fixes_<market>.csv).

## 17. Common sense first (Phase 13, 2026-10-20, your calls: US quarterly data, R&D, fit first; no patch rules)

Your points: the US is the most efficient market with the best data, so a sound method should explain US prices
best; a backtest that succeeds too well may be overfit; Micron, AMD and Eli Lilly are dominant and won't halve
soon, troubled carmakers won't double; a business in trouble deserves a limited fair value from the method itself,
not an exclusion rule. Checks in this order, each period run once (backtest/sense.py): fit, then what a gap has
meant, then returns.

**1. US quarterly results** (`backtest.fetch sec`: each company's companyfacts once, every 10-Q/10-K period by its
filing date, data/backtest/us_quarterly.csv.gz, 878 companies). The Phase 9 US snapshots had annual reports only,
up to 15 months stale; CN saw every quarter. On 2025-01, 594 of 815 US names have a newer quarterly report; Micron's
EPS is 3.50, not the 0.70 of its year to August 2024 that made it a v3 sell on 6 dates before it rose 4-10×.

| US | within ±30% | large beyond ½ / 2× | rank IC 12m | buy − sell (mean) | buy − sell (median) |
|---|---|---|---|---|---|
| annual reports (Phase 9) | 34.6% / 36.4% | 32.6% / 33.2% | 0.061 / 0.033 | +2.6% / −24.0% | +5.0% / +8.0% |
| quarterly reports (adopted) | 35.8% / 37.6% | 31.0% / 31.2% | 0.057 / 0.042 | +3.1% / +5.4% | +4.2% / +10.2% |

In-sample / out of sample; "large" = the top third by market value. Against the others on the same quarterly
snapshots, out of sample: v1 rank IC 0.091, buy − sell +24.0%; E/P 0.085 / −3.3%; B/P 0.141 / +14.1% (in-sample
all three were at or below zero: −0.005, −0.030, −0.024). The −24% out of sample, driven by Micron and AMD, was a test-data bug.

**2. R&D as an investment** (written off evenly over 5 years: book + the unwritten R&D, earnings + R&D − write-off;
R&D from SEC for 519 US companies). Fit +0.5 / +0.8 points, rank IC +0.003 / +0.007, buy − sell median −1 point out
of sample; today it lifts the US share beyond ±100% from 6.4% to 8.0% and makes the troubled carmakers look cheaper
still (Ford +82% → +111%, Stellantis +239% → +591%). Not adopted (commit 814b67f has it).

**3. The exclusion rule, removed.** "A business in trouble is never a buy" (814b67f) was a patch on one symptom.
Measured before removal: about neutral on buys, but its first form ("and a healthy one is never a sell") cost CN and
HK 6-28 points: the expensive healthy stocks v3 sold did trail (HK out of sample: median −10% to −41%).

**4. What a gap has meant over the next 12 months** (all valued stocks, by v3's gap):

| | US: beat the market / halved / doubled | CN | HK |
|---|---|---|---|
| valued under ½ the price, in | 41% / 1.0% / 2.8% | 35% / 8.2% / 6.0% | 36% / 11.5% / 5.6% |
| valued under ½ the price, out | 42% / 1.6% / 6.5% | 41% / 2.3% / 11.0% | 36% / 4.6% / 12.1% |
| within ±20%, out | 39% / 0.5% / 2.9% | 33% / 0.0% / 6.9% | 37% / 0.8% / 6.3% |
| valued over 2× the price, in | 49% / 1.2% / 6.3% | 52% / 2.0% / 1.9% | 49% / 3.3% / 1.9% |
| valued over 2× the price, out | 43% / 0.9% / 3.1% | 41% / 0.0% / 3.7% | 43% / 1.3% / 5.1% |

Share of the log gap closed within 12 months (per-date slope of log excess return on the log gap): US +0.014 /
−0.004, CN +0.054 / −0.009, HK +0.036 / +0.051, none significant except CN's P/B < 1.5 stocks out of sample
(+0.069, t 2.5). A +100% gap has meant about 0-3% over the universe in a year. Your rule holds in data: the size of
v3's gap is not a near-term price move in any market; in CN and HK its direction carries some information, in the
US hardly any. Healthy businesses valued under ½ halved 1-2% of the time in the US (as often as any healthy
business), 3-12% in CN and HK; troubled ones valued over 2× beat the market 36-46% of the time out of sample.

**5. One cause behind your examples: v3 squeezes every company toward its book value.** Today the median v3 upside
of stocks priced under book is US +60%, CN +44%, HK +44%; of stocks over 4× book US −13%, CN −56%, HK −58%. The
same split runs through the backtest (fit within ±30%: P/B > 4 US 32-34%, CN 25-33%, HK 5-7%). Troubled
businesses sit at the bottom of P/B, dominant growers at the top. What drives each end today:

| | median upside | without analysts | what lifts / sinks the value |
|---|---|---|---|
| US, in trouble, upside ≥ +50% (20) | +76% | −45% | analysts' year-1 EPS 2.4× the reported 12 months (GM: $13.53 adjusted for 2026, half of it reported, against $2.22 reported; Pfizer $2.95 vs $0.76) |
| CN, in trouble, ≥ +50% (34) | +93% | +71% | P/B 0.83; ROE 4.2% against a 5.6% rate recovers to the market's long-run ROE |
| HK, in trouble, ≥ +50% (23) | +100% | +87% | P/B 0.37; the same recovery on a book the market prices at a third |
| healthy, upside ≤ −40%: US 142, CN 146, HK 47 | −57% / −63% / −56% | about the same | P/B 4.6-9.4; base-rate growth durations of 0.8-1.6 years for 14-36% growth |

**6. Structural fixes tested for that cause, none adopted** (scratch tests on the 2026-10-19 snapshots and the base-rate panels):

- *Health-aware base rates.* Business health (levels: revenue growth ±5%, profit growth ±20% or a loss, ROE vs
  8%) adds nothing beyond the growth and ROE bands: ROE 3 and 5 years after a start is within ±0.5 points of the
  cell's average for troubled, neutral and healthy companies alike, in all three markets. Troubled companies'
  ROE was back to 8%+ in years 3-5 in 28% (US), 23% (CN), 19% (HK) of cases, against 45% / 43% / 32% for all;
  the cells already carry that.
- *A health risk premium.* The rate the price implies over the rate v3 uses differs by 0-1 point between troubled
  and healthy businesses (US +2.0 vs +1.6, CN +0.4 vs +0.4, HK +1.0 vs +0.1): no premium to measure.
- *No forced convergence after the measured decade* (ROE stays where similar companies were in year 10). The data
  says convergence is real: the share of a company's ROE distance from the average still there after 10 years is
  25% in the US (18% after 15) and 8% in CN. Fit falls (US 44% → 40%, CN 42% → 32%, HK 42% → 29% within ±30%).
- *What the market pays for fundamentals* (log P/B on ROE, growth, health and size with sector intercepts): R² 0.55
  US, 0.58 CN, 0.36 HK; fit 43% / 44% / 39% (v3 44% / 42% / 42%); the same names stay far off (Stellantis +897%,
  中国建筑 +278%, Apple −60%).

The names off in both methods are the ones priced far from their book: deep under it (Stellantis 0.18×, Chinese
builders and developers ~0.3×) and far over it. Accounting book and reported or adjusted earnings miss what the
market sees there (assets it doesn't believe, recoveries it doubts, assets that never reach the balance sheet).

- Rerun: `uv run python -m backtest.fetch sec` (once; resumable), `uv run python -m backtest.run build us`,
  `uv run python -m backtest.sense build us|cn|hk` (a few minutes each), `uv run python -m backtest.sense us|cn|hk
  [annual|final]`.

## 18. Picking by funnel and score (Phase 13, PLAN.md Method 17, 2026-10-20; backtest/funnel.py)

Your target: a buy beats its market's index (S&P 500, CSI 300, Hang Seng) over 6 months without a blow-up (25%+ below
its start at any month-end within the 6 months); sells trail the index. Stock returns include dividends, the indexes
don't (1-2 points easier over 6 months). In-sample from v3's first valued month (US 2019-02, CN 2019-01, HK 2019-06) to
2023-12, out of sample 2024-01..2026-03 (27 starts). Ranges: 5-95% of a block bootstrap over dates (6-month blocks).
The funnel, inputs, weightings and reading of the pass bar were written into PLAN.md and committed (ba4478b) before
the score was run once.

**Verdict: the funnel and score fail the registered bar.** HK passes every item; the US and CN don't, and the bar needs
two markets. Nothing is built in the app; today's v3 lists stay.

**1. The bar** (6-month returns, the index's and the worst month-end now in the backtest: panel.HORIZONS, `worst_6m`).
Rebuilt with the committed code; the draft's scratch figures came from frames built minutes before the exclusion
rule was removed (CN then 53% / 6.7%).

| 6 months, out of sample (in-sample) | US | CN | HK |
|---|---|---|---|
| today's v3 buys beat the index | 68.9% (47.5%) | 50.4% (51.3%) | 63.7% (64.0%) |
| their blow-ups | 3.7% (11.2%) | 8.1% (7.3%) | 2.2% (12.4%) |
| all stocks: beat the index / blow-ups | 46.1% / 7.8% (49.2% / 10.4%) | 41.7% / 11.3% (45.1% / 18.6%) | 44.1% / 13.3% (52.0% / 24.3%) |
| v1 buys beat the index | 50.4% (48.5%) | 37.8% (49.7%) | 50.4% (57.8%) |

**2. Each input alone** (valued stocks; top fifth / bottom fifth by the input, share that beat the index without a
blow-up; in-sample, then out of sample):

| | US in | US out | CN in | CN out | HK in | HK out |
|---|---|---|---|---|---|---|
| valuation (v3's gap) | 52.1 / 48.4 | 49.0 / 46.3 | 50.1 / 41.8 | 44.3 / 44.9 | 56.7 / 44.5 | 51.3 / 40.1 |
| 6-month price trend | 50.0 / 47.8 | 50.6 / 41.3 | 46.8 / 35.9 | 42.6 / 40.2 | 53.1 / 41.2 | 40.7 / 43.8 |
| quality (v1 z) | 46.8 / 51.2 | 43.6 / 47.4 | 44.1 / 42.2 | 43.4 / 41.0 | 49.5 / 49.8 | 43.5 / 42.0 |
| health (trend.health) | 49.0 / 49.5 | 48.6 / 44.5 | 47.6 / 43.3 | 46.3 / 40.3 | 49.2 / 47.7 | 39.1 / 46.1 |
| business (quality + health without momentum) | 48.1 / 51.2 | 45.3 / 48.2 | 44.5 / 43.7 | 43.5 / 40.3 | 47.4 / 51.3 | 40.0 / 42.1 |
| low volatility | 39.8 / 52.0 | 43.9 / 50.4 | 52.4 / 37.1 | 39.8 / 48.8 | 58.3 / 42.8 | 50.7 / 38.3 |
| low debt (non-financials) | 48.8 / 49.6 | 45.2 / 43.4 | 41.5 / 40.9 | 38.9 / 39.2 | 44.8 / 49.8 | 43.7 / 43.5 |

Blow-ups, top / bottom fifth in-sample: valuation US 11.5 / 11.0%, CN 8.8 / 28.5%, HK 15.2 / 32.0%; low volatility US
5.2 / 16.7%, CN 3.7 / 32.8%, HK 10.1 / 35.7%. Valuation and the trend helped in every market in-sample; low volatility
cut blow-ups everywhere but in the US also cut the beat rate (high-volatility US stocks beat the index more often), and
in CN out of sample it reversed (2024-26 rewarded volatile small caps). Revisions: no history (CN's 2026 window has
3 starts with 6 months of prices).

**3. Confidence calibrated: it isn't.** Rank IC of v3's gap with the 6-month return over the index within each level,
高 / 中 / 低: in-sample US 0.019 / 0.005 / 0.043, CN 0.050 / 0.060 / 0.090, HK 0.013 / 0.023 / 0.069; out of sample US
0.063 / 0.022 / 0.005, CN 0.021 / 0.046 / −0.006, HK 0.084 / 0.092 / 0.108. 高 does not rank better than 低 in-sample in
any market, so confidence leaves the score.

**4. Overlaps** (in-sample mean per-date rank correlation): quality and low debt 0.33 / 0.52 / 0.59 (US / CN / HK;
quality's z contains debt: debt dropped); health and the trend 0.31-0.36 (health's momentum vote: removed in
"business"); valuation and low volatility −0.07 / 0.45 / 0.30 (cheap stocks are calm in CN and HK); valuation and
confidence 0.11-0.26.

**5. What preceded blow-ups** (blow-up rate with the sign over the market's, in-sample / out of sample):

| sign | US | CN | HK |
|---|---|---|---|
| volatility, top fifth | 1.81× / 2.10× | 1.81× / 1.66× | 1.62× / 1.99× |
| a loss over 12 months | 1.71× / 2.13× | 1.31× / 1.74× | 1.54× / 1.79× |
| 6-month trend, bottom fifth | 1.39× / 1.63× | 1.18× / 1.06× | 1.40× / 1.20× |
| CN: 2+ limit-up days in 3 months | | 1.61× / 1.89× | |
| P/B over 4 | 0.96× / 1.36× | 1.63× / 1.70× | 1.63× / 2.14× |
| debt, top fifth (non-financials) | 0.97× / 0.97× | 0.89× / 1.11× | 1.04× / 1.08× |
| health ≤ −1 | 1.23× / 1.16× | 0.83× / 1.12× | 1.00× / 0.85× |
| smallest fifth | 1.14× / 0.91× | 1.04× / 1.13× | 1.08× / 1.34× |
| v3 gap beyond ±100% | 1.06× / 0.92× | 0.46× / 0.31× | 0.67× / 0.51× |

The funnel's blow-up stage (registered signs: log volatility, a loss, the 6-month trend, CN limit-up days; logistic fit
in-sample; out above twice the market's in-sample rate): US 1.7% / 0.9% of stocks set aside, their blow-ups 26.1% /
29.1% against 10.2% / 7.7% (in practice none of them valued by v3: they are loss-makers); CN 8.5% / 9.5%, 42.3% / 22.0%
against 16.4% / 10.2%; HK 3.4% / 2.7%, 56.4% / 23.9% against 23.1% / 13.0%. It finds the blow-ups out of sample too
(2-4×), and costs little: the names it sets aside beat the index about as often or less (CN out of sample more: 46.7%
against 41.2%).

**6. The score, run once.** Inputs per market (in-sample alone test): US valuation, trend; CN valuation, trend,
business, low volatility; HK valuation, trend, low volatility. Chosen in-sample by the funnel survivors' top fifth
(beat without a blow-up): US valuation-led 48.6% (equal 47.8%), CN equal 56.8% (risk-led 57.2%, within 0.5),
HK valuation-led 64.6% (equal 64.0%).

| 6 months, out of sample (in-sample) | US | CN | HK |
|---|---|---|---|
| buys beat the index | 54.1% (54.2%), range 41-63% | 51.1% (57.7%), 32-64% | 64.4% (72.7%), 55-71% |
| their blow-ups | 4.4% (9.8%), 2-9% | 2.2% (3.7%), 0-4% | 1.5% (8.0%), 0-4% |
| today's v3 buys: beat / blow-ups | 68.9% / 3.7% (47.5% / 11.2%) | 50.4% / 8.1% (51.3% / 7.3%) | 63.7% / 2.2% (64.0% / 12.4%) |
| both periods together: buys / today's v3 buys | 54.2% / 8.1% vs 54.2% / 8.8% | 55.6% / 3.2% vs 51.0% / 7.6% | 70.0% / 5.9% vs 63.9% / 9.0% |
| sells trailed the index (today's v3 sells) | 60.0% (53.3%) | 62.2% (59.3%) | 59.3% (50.4%) |
| all valued: top fifth vs bottom fifth over the index, out | +1.7% vs −1.5%; blow-ups 5.3% vs 10.5% | +0.7% vs +5.1%; 5.6% vs 16.7% | +4.0% vs +0.4%; 3.1% vs 22.2% |
| the same, in-sample | +3.0% vs +0.4%; 10.3% vs 10.6% | +4.4% vs −1.7%; 8.8% vs 27.7% | +7.5% vs +3.2%; 10.7% vs 36.5% |
| sub-periods where the top fifth wins on both | 3 of 4 (not 2019-20) | 3 of 4 (not 2024-26) | 3 of 4 (not 2019-20) |
| side checks: buys beat the index at 12 months, out | 54.3% (today's 65.7%) | 44.8% (48.6%) | 58.1% (59.0%) |

The pass bar, item by item (registered reading in PLAN.md Method 17):

| | US | CN | HK |
|---|---|---|---|
| out: buys beat the index ≥ 55% | fail (54.1%) | fail (51.1%) | pass (64.4%) |
| out: blow-ups ≤ half the market's | fail (4.4% > 3.9%) | pass (2.2% ≤ 5.65%) | pass (1.5% ≤ 6.65%) |
| out: at least as good as today's v3 buys on both | fail | pass | pass (+0.7 points; 2 blow-ups against 3) |
| in-sample, the same direction | pass | pass | pass |
| top fifth beats bottom fifth, both samples | pass | fail (out: mean return; beat rate 43.5% vs 42.2%) | pass |
| 3 of 4 sub-periods | pass | pass | pass |
| at least two markets | fail: HK only | | |

Costs and turnover: buys turn over 26-42% a month; one round trip (US 0.2%, CN 0.3%, HK 0.6%, assumed) moves the
beat rate by 0-0.7 points. Gaps beyond +100% among the buys: US 49%, CN 14-35%, HK 33-63%; resting on the gap alone
(the other inputs below their median): US 0, CN 0, HK 4 of 410.

**The rank itself** (your question: the weighted score's rank, not only its top 5). Each input is a percentile among the
day's valued stocks, the score their weighted average, the buys the 5 best-ranked survivors of the funnel. The funnel's
survivors by score fifth (top → bottom), beat the index / blow-ups:

| 6 months | US in | US out | CN in | CN out | HK in | HK out |
|---|---|---|---|---|---|---|
| top fifth | 48.8% / 9.0% | 54.4% / 4.0% | 56.7% / 5.6% | 49.3% / 3.6% | 65.4% / 7.6% | 58.0% / 2.2% |
| second | 47.7% / 8.1% | 44.6% / 5.1% | 53.8% / 9.0% | 46.1% / 5.1% | 55.0% / 16.7% | 49.1% / 6.8% |
| middle | 46.3% / 6.5% | 37.4% / 6.4% | 49.9% / 15.6% | 36.0% / 7.1% | 53.7% / 17.4% | 44.5% / 6.3% |
| fourth | 47.9% / 7.8% | 41.2% / 7.2% | 46.8% / 21.5% | 40.7% / 9.7% | 52.2% / 23.3% | 40.0% / 12.0% |
| bottom fifth | 48.3% / 8.5% | 38.4% / 6.6% | 41.1% / 25.7% | 38.7% / 13.5% | 44.8% / 34.2% | 41.7% / 17.1% |
| median over the index, top / bottom | −0.4% / −0.6% | +2.0% / −5.3% | +2.6% / −5.0% | −0.4% / −6.0% | +5.7% / −2.8% | +4.0% / −5.3% |

The rank sorts blow-ups in every market and both samples, and the beat rate in CN and HK in both samples; in the US
only out of sample (in-sample every fifth beat the index 46-49% of the time). The top fifth (30-40 names a month) beat
the index 49-58% of the time out of sample, so 5-name lists drawn from it sit near the 55% line. Today's ranking with
every input (2026-10-19, scratch, not built): the review page and reports/2026-10-19/m17_ranking.csv; the top of CN
and HK is mostly banks and brokers (cheap, calm, rising).

**7. Survivorship.** CN is close to point-in-time (it misses ~0.9% of turnover, section 9) and is where the score
improved most on today's lists (both samples, both measures), so survivors don't make the design. In the US about
3.8% of the 800 largest SEC filers a year stop filing (2009-2023, mostly takeovers): even if each had been a blow-up,
the 6-month blow-up rates would be under ~2 points higher. HK can't be measured.

**8. Today (2026-10-19, not built; scratch).** The funnel and score would buy US: Microsoft, Qualcomm, Sandisk, MetLife,
Applied Materials; CN: 招商证券, 中国移动, 成都银行, 上港集团, 招商银行; HK: 中信股份, 民生银行, 工商银行, 海尔智家,
中国海外发展. Your examples: MU (score 75th percentile), AMD (28th), LLY (38th) are not sells; GM and Ford rank high
on value but fail the quality screen, Stellantis is set aside as a blow-up risk (chance 23% against 21%): none a buy.
保利发展 (67th) and 中国太平 / 中国人寿 (81st / 79th) drop out of the buys; 绿的谐波 is set aside as a blow-up risk (51%).

- Rerun: `uv run python -m backtest.run build us|cn|hk` (the 6-month columns; about a minute each), `uv run python -m
  backtest.sense build us|cn|hk` (the frames, ~2 min), then `uv run python -m backtest.funnel checks|score us|cn|hk`.

## 19. Stage 1 of the new plan: the signal score against the ship bar (2026-10-22; backtest/stage1.py)

The test docs/PLAN.md registers, run once on the month-end frames (CN 2019-01..2026-09, 87 starts with 6-month returns;
US 2018-01.., 99; HK 2016-10.., 114), after the definitions were committed (714e1a7). The benchmark is each market's index
fund with dividends reinvested (SPY, 2800.HK, 510300.SS adjusted closes): the backtest snapshots carry no dividend yields,
so the plan's stopgap (price index + dividend yield) couldn't be built. Lists pay a round trip of costs. The harness
reproduces Method 17's all-stock beat and blow-up rates (CN 45.1/18.6 and 41.7/11.3, exactly; US out-of-sample blow-ups
7.9 vs 7.8).

**Verdict: the bar fails in every market, in both runs below; the report doesn't switch.**

Two runs. The first (stage1.py `bar`) scored a fresh 10-name list each month held 6 months. The stage review found that the
plan registers the buys held or sold by the holding rule, with random lists held the same way; the second run
(stage1_hold.py, committed before it ran, d2a8c56) does that. Both are below; the plan's own definition is the second.

**Which signals entered** (top fifth − bottom fifth on the mean 6-month return, positive in 3+ of 2019-20, 2021-22, 2023,
2024-26): CN accruals, 12-1 momentum, 6-month trend, no loss, no CN heat (E/P 1/4, B/P 2/4, volatility 2/4 stayed out);
US B/P and the 6-month trend only (volatility and losses were negative in all four: risky US stocks did better); HK E/P,
B/P, accruals, both trends, low volatility, no loss and low issuance.

| 6 months, after costs, over the index fund | CN | US | HK |
|---|---|---|---|
| score's 10 buys: mean (sub-periods positive) | +6.0% (4/4) | −1.0% (1/4) | +4.6% (4/4) |
| share of 1,000 random lists from the same funnel beaten | 100% | 77% | 100% |
| random lists' median | +0.5% | −1.4% | +1.0% |
| best single signal | 12-1 momentum +3.5% | 12-1 momentum −0.7% | 12-1 momentum +8.1% |
| 25%+ falls: buys / random lists | 16.3% / 13.4% | 8.7% / 7.4% | 6.1% / 14.7% |
| beat the index fund | 52.9% | 45.7% | 55.7% |
| expected-return line slope, sub-periods up | 4/4 | 4/4 | 3/4 |
| items failed | 4 (falls) | 1, 2, 3, 4 | 3 (a simpler signal did better) |

HK's item 3 sends the simpler signal: the 12-1 momentum list, checked against items 1, 2 and 4, has the returns (+8.1%,
4/4, all random lists beaten) and fails item 4 (25%+ falls 22.7% against 14.7%).

**The registered holding-rule portfolio** (keep a name while it is in the funnel at or above the median score, fill
to 10 from the top, at most 2 per industry; random portfolios fill at random and sell by the same rule; 25%+ falls per
entered name):

| 6 months from every start, after costs, over the index fund | CN | US | HK |
|---|---|---|---|
| score portfolio: mean (sub-periods positive) | +4.0% (4/4) | +0.7% (2/4) | +3.2% (3/4) |
| random portfolios' median / share beaten | +2.6% / 78% | −0.7% / 90% | +2.0% / 81% |
| best single signal | 12-1 momentum +0.6% | plain E/P −0.2% | 12-1 momentum +5.4% |
| 25%+ falls per entry: score / random | 14.0% / 13.8% | 13.3% / 7.0% | 3.4% / 11.7% |
| a year over the fund; max drawdown (fund's) | +6.7%; −32% (−32%) | +0.6%; −31% (−24%) | +5.6%; −35% (−47%) |
| items failed | 2, 4 | 1, 2, 4 | 2, 3 |

The random portfolios sell by the score too ("held the same way"), so they share part of its skill: in CN and HK the
funnel (large, profitable for 3 years, no extreme blow-up chance) plus that sell rule already beat the index fund by
2-2.6 points per 6 months; the score's buying order adds 1-1.4 points more, which isn't enough to separate it from luck
at the 90% line.

**What it says.** In CN and HK the evidence-based signals pick lists that beat the index fund and every random list,
in every sub-period; what pays (momentum) also crashes more often. The HK score, with low volatility and value in it,
cut the falls to under half the random lists' rate at a lower return. In the US nothing beat SPY: equal-weight lists of
large companies trailed the cap-weighted index over 2018-2026 (random lists −1.4% per 6 months), and the score adds
little. The holding-rule portfolio (reported, not deciding): CN +6.7% a year over the index fund (5 names +10.0%),
drawdown −32% like the fund's; HK +5.6% (5 names +8.4%), −35% against −47%; US +0.6% (5 names −2.7%), −31% against −24%.
Avoid lists: CN beat the index 32% of the time with 29% falls (the 400 largest: 44%, 16%), HK 37% and 38% (48%, 18%);
the US avoid list did no worse than the rest on return.

Rerun: `uv run python -m backtest.run build cn|us|hk`, then `uv run python -m backtest.stage1 frame|bar cn|us|hk`
(data/backtest/index_etf.csv.gz: the index funds' daily adjusted closes from Yahoo, fetched 2026-10-22).

**The stage review** (a fresh-context agent, .claude/agents/stage-reviewer.md) confirmed the verdict item by item and
found the first run's deviation; also: inputs are winsorized at 2/98% (ties at the extremes: 1-2 names a date at the
momentum cap inside the funnel, small); two look-aheads that favour passing (the blow-up fit on 2019-23 outcomes applied
to those dates; signals chosen on the whole sample), so they don't weaken the fail; US negative-book buyback stocks (MCD,
LOW) land at the bottom of B/P and in the avoid list, a definition to fix if the US ever ships.

**The corrected test** (your OK 2026-10-22; the three corrections in docs/PLAN.md, committed before one run, aea2862;
backtest/stage1_fix.py). Risk signals judged on falls entered everywhere they were offered (volatility, a loss, CN heat:
the risky side fell 25%+ more often in 3-4 of 4 sub-periods in every market); return signals as before. Holding-rule
portfolios; random portfolios use no score:

| 6 months from every start, after costs, over the index fund | CN | US | HK |
|---|---|---|---|
| score (signals) | +1.8% (accruals, both trends, volatility, loss, heat) | −2.3% (B/P, 6m trend, volatility, loss) | +3.2% (as before) |
| sub-periods positive | 3/4 (2024-26 −7.5%) | 2/4 | 3/4 |
| random portfolios' median / share beaten | +0.2% / 79% | −1.1% / 18% | +1.5% / 86% |
| 25%+ falls per entry: score / random | 10.3% / 12.4% | 7.7% / 6.7% | 3.4% / 10.5% |
| a year over the fund; max drawdown (fund's) | +2.9%; −16% (−32%) | −4.8%; −25% (−24%) | +5.6%; −35% (−47%) |
| expected-return line, sub-periods up | 4/4 | 0/4 | 3/4 |
| items failed | 2 | 1, 2, 4, 5 | 2 |
| avoid list: trailed the 400 largest and fell more, sub-periods | 4/4 (falls 33% vs 16%) | 2/4 | 2/4 |

**Verdict: fails; the report doesn't switch.** CN and HK fail only item 2: their portfolios beat the index fund with
smaller drawdowns and fewer falls than random picks, but beat 79% and 86% of random portfolios from the same funnel,
under the 90% line. The stage review (fresh context) reproduced both percentiles and found the corrections implemented as
registered, with no sign of tuning (they cut both ways: CN +4.0% -> +1.8% per 6 months, the US 90% -> 18% of random
portfolios). Its reading, which replaces a kinder one here: in CN the score's edge sat in the trend signals and reversed
in 2024-26 (-7.5% against -1.7% for random portfolios; the line's slope there +0.006, flat), so CN looks short of edge,
not only of statistical power; HK looks under-powered (29 names entered in 119 months). The line to clear sits at about
+2.8% (CN) and +3.5% (HK) per 6 months over random picks, 4-5% a year: a 10-name, low-turnover portfolio over these
years can't confirm an edge of the size the plan expects. Signals were chosen on the whole sample, which flatters the
score. CN's avoid-list pass is largely in-sample by construction (the blow-up fit and the risk signals were chosen on
the same falls; high-volatility stocks fall 25%+ more often almost mechanically): not standalone evidence. In the US the
risk signals made it worse: in 2018-2026 the riskier US stocks did better, and nothing beat SPY. This is the third run
on the same data; no further variant is run on it for stage 1.


## 20. Stage 3: the earnings engine (2026-10-22; backtest/earn_panel.py, earnings.py, implied.py, stage3.py)

The test docs/PLAN.md registers (Evaluation, "Stage 3's test"), committed before the build (0ae169c); the build
committed before the test's one run (048fb96; the implied-return values, which involve no returns, were built 45 s
before that commit, from the same code). The first (b)-(d) run stopped at its first rank correlation, before printing any
result (pandas' Spearman needs scipy, which isn't a dependency); a41ae2f computes it as Pearson on the date's ranks and
the run went once. Panels: CN 业绩报表 2009-2025 (5,237 companies), US SEC frames 2009-2025 (15,908 filers, dead ones
included; re-read with each fact's period end, gross profit, operating income and operating cash flow:
data/backtest/us_frames_ext.csv.gz, 3.6 MB) with us_annual for the 1,091 candidates' own inputs, HK 2015-2026 (2,924
companies). The implied return covers 99.7% (CN), 95.6% (US) and 98.7% (HK) of the frames' stock-months; its median is
7.1%, 3.0% and 5.5%.

**Verdict: fails. The engine doesn't enter the score, no buy list ships, and the report doesn't switch.** (a) fails in
every market, (b) and (c) in every market, and (d) is unchanged from stage 1 in CN and HK (item 2) and fails all five
items in the US.

**(a) Forecast accuracy** (mean |forecast − actual earnings| ÷ book at the base year, each capped at 1; the 800 largest
books a year; forecasts on 30 June after the base year with that day's fit):

| against "margin persists, revenue at the sector median growth" (financials: ROE persists) | CN | US | HK |
|---|---|---|---|
| 1 year: model / benchmark (base years model lower) | 0.063 / 0.052, +22% (0/15) | 0.105 / 0.099, +5.5% (3/15) | 0.161 / 0.086, +88% (0/11) |
| 3 years: model / benchmark (base years model lower) | 0.101 / 0.104, −2.5% (5/11) | 0.155 / 0.158, −2.2% (5/11) | 0.199 / 0.158, +26% (1/7) |
| median error, 1 year / 3 years: model vs benchmark | 0.034 vs 0.025 / 0.059 vs 0.056 | 0.055 vs 0.043 / 0.090 vs 0.080 | 0.078 vs 0.034 / 0.104 vs 0.082 |
| (a) | fail | fail | fail |

At 3 years the CN and US models are slightly lower pooled but lower in only 5 of 11 base years (the bar: half), and at 1
year they are worse in nearly every year. Where it loses (looked at after the run, nothing changed): at 1 year it is the
margin forecast (CN base year 2018: 0.058 with the model's margin and the benchmark's growth, 0.055 the other way round,
benchmark 0.054; the US alike); the growth forecast is about neutral. The margin's reversion is fit on every company,
and the 800 largest revert more slowly. In HK the flat loss flag does it: the fit sets it near −0.32 of margin (small
companies with deep losses), so a large company at −1.5% is forecast near −36% (base year 2023, the 700 largest
non-financials: model about 0.15 against 0.075, the same with the benchmark's growth). A size-aware loss term would be a different model; by the rules it isn't
run on this data. HK's base years ran 2015-2025 (1 year) and 2017-2023 (3 years), wider than the registration's "at
most" 2016-2024 and 2018-2022, because March-year companies have fits and outcomes earlier and later; the primary
definition ("every base year with a fit and an outcome") is what ran, and on the narrower ranges the model is worse in
every year at 1 year and in 4 of 5 at 3 years: the same verdict.

**(b) The signal across all stocks** (the frames' stocks with the implied return, E/P, B/P and a 6-month return):

| | CN | US | HK |
|---|---|---|---|
| top − bottom fifth, mean 6-month return: sub-periods positive (2019-20, 21-22, 23, 24-26) | 2/4 (−10.2, +5.0, +14.2, −8.9 points) | 4/4 (+0.7, +1.5, +2.7, +2.4) | 2/4 (−11.6, +11.5, +8.0, −3.0) |
| mean rank correlation: all (sub-periods positive) | 0.051 (2/4) | 0.022 (3/4) | 0.059 (3/4) |
| higher than plain E/P: spread, rank correlation | 1/4, 3/4 | 4/4, 4/4 | 2/4, 2/4 |
| higher than plain B/P: spread, rank correlation | 1/4, 1/4 | 1/4, 3/4 | 2/4, 2/4 |
| rank correlation with 12-1 momentum / 6m trend (E/P's; B/P's) | −0.22 / −0.17 (−0.16 / −0.17; −0.29 / −0.22) | −0.16 / −0.12 (−0.12 / −0.15; −0.26 / −0.19) | −0.14 / −0.12 (−0.08 / −0.10; −0.22 / −0.17) |
| (b) | fail | fail (doesn't beat B/P) | fail |

It is a value signal, distinct from trend: it runs against momentum, between E/P and B/P. In CN it has no steady edge
of its own: like plain E/P and B/P it lost in 2019-20 and 2024-26. In the US it is the steadiest value signal (positive
in every sub-period, above E/P in all four) but not above B/P's spread.

**(c) In the score** (holding-rule portfolios, 6 months over the index fund after costs; 25%+ falls per entry):

| | CN | US | HK |
|---|---|---|---|
| implied return enters (top − bottom positive) | no (2/4): score unchanged | yes (4/4): replaces B/P | no (2/4): score unchanged |
| return, stage 1's score → new | +1.8% → +1.8% | −2.3% → −1.0% | +3.2% → +3.2% |
| 25%+ falls per entry | 10.3% → 10.3% | 7.7% → 13.9% | 3.4% → 3.4% |
| sub-periods one better and the other no worse | 0/4 | 2/4 (2023, 2024-26; more falls in 2021-22) | 0/4 |
| (c) | fail | fail | fail |

**(d) The ship bar with the new score** (stage1_fix.py's items): CN and HK are stage 1's score, so stage 1's result
(CN +1.8% per 6 months, beat 79.1% of random portfolios; HK +3.2%, 85.6%; both fail item 2). US: −1.0% (2/4
sub-periods), beat 53.7% of random portfolios, falls 13.9% against 6.6%, dominated by plain E/P and 12-1 momentum, the
line sloping down in every sub-period: fails all five items. The harness reproduced stage 1's corrected score and
portfolio exactly in every market (CN +1.8% / 79.1%, US −2.3% / 18.1%, HK +3.2% / 85.6%).

**Also seen, recorded and not fixed (the engine isn't adopted):** financials and the rest aren't on one scale. The ROE
model gives financials a median implied return of 8.1% in the US (others 2.5%) and 9.7% in HK (4.6%), so the US new
score's buys are 43% financials over the sample (15% of valued stocks) and 9 of 10 on 2026-09 (Elevance through SIC
6324). In the US 9.9% of stock-months sit at the 0.5% floor (the price is above the value even near 0%), tied at the
bottom. The stage review traced this to the fade's anchor rather than the ROE model: non-financials fade to the median
company-year of every filer in their sector, small loss-makers included (US on 2026-09: healthcare −0.3%, technology
1.5%, the market 3.5%), while financials fade to an ROE of about 11%; so NVIDIA (ROE 84%), Pfizer and Abbott sit at the
floor. In CN, the main test, the two groups are on one scale (financials 7.9%, others 7.0%) and (b) still fails. The CN
and HK panels hold survivors (9 of 5,237 and 19 of 2,924 companies end by 2022; 业绩报表 drops delisted names), and HK
industries and US SIC codes are today's; the US frames include dead filers.

**The stage review** (a fresh-context agent, .claude/agents/stage-reviewer.md) re-ran every part from the committed code
with writes disabled: the (a) and (b)-(d) logs and the implied-return tables came out identical. It confirmed the code
matches the registration (panels, flags, fit timing, training-only winsorizing, payout, the solve and fade, each part's
sets and pass rules; (d) line for line stage1_fix.bar), found no look-ahead in the stage-3 code (fits on outcomes public
by 30 June, medians and long-run levels on rows public by the date), no rule aimed at names, no app, config or test
change (5,997 lines; pytest 112 passed), and that the scipy fix and HK's wider base years change nothing (on the
registration's ranges: 1 year worse in 9 of 9 years, 3 years in 4 of 5). The implied return is a value composite (rank
correlation with B/P 0.70 / 0.59 / 0.62, with E/P 0.54 / 0.50 / 0.52 in CN / US / HK), distinct from trend. Its main
finding: the engine's levels are wrong (the fade anchor above, and HK's large wrong-signed sector-median coefficients on
raw inputs: Swire 39.7%), so the fail says more about this specification than about forecasting earnings as such; US
(c) rests on 1-7 entries per sub-period. Its verdict: section 20's fail matches the evidence.

Rerun (data/backtest/s1_<market>_result.pkl and _fix.pkl from stage 1 must exist):
`uv run python -m backtest.earn_panel fetch` (the frames, ~5 min), `uv run python -m backtest.implied build cn|us|hk`,
`uv run python -m backtest.earnings accuracy cn|us|hk` (a), `uv run python -m backtest.stage3 run cn|us|hk` (b-d).


## 21. Stage 1 of the 2026-10-24 plan: the history run (2026-10-24; backtest/qvm.py)

docs/PLAN.md's history run: the app's own code (stockreport.score and stockreport.lists, the same functions the daily
build calls) on every month-end snapshot (CN 2019-01.., US 2018-01.., HK 2016-10..), each month's 20-, 10- and 5-name
portfolio (the largest 300 / 200, US home listings, at most 2 per sector, equal amounts) held 12 months with a round
trip of costs (0.3% CN, 0.2% US, 0.6% HK) against the index fund with dividends (510300.SS, SPY, 2800.HK). A cohort's
12 months run month end to month end (CN: month-end trading days). The largest fall is the overlapping
(Jegadeesh-Titman) portfolio's: 1/12 of the money in each of the last 12 cohorts. CN momentum is the SUE from the new
quarterly 扣非 table (data/history/cn_deduct.csv.gz). These numbers fill the report's 预期 line
(data/history/expect.json) and look for bugs; they decide nothing.

It ran three times; the tables are the last run. Two fresh-context stage reviews found faults in the build, none of
them about returns. The first review found four. The families weren't equal in effect: a family was the plain mean of
its components' percentiles, so one-component momentum spread nearly twice as wide as three-component quality and
drove the score; Stockopedia ranks each family before combining, and now so does score.py. The score treated
deposit-taking lenders and lessors as ordinary companies, applying cash backing and debt to AmEx, NU, SoFi and 江苏金租.
The SUE's spread included the quarter itself. And the holding rule re-tested daily after the first year. The second
review found the same spread effect inside a family: a financial's one or two components outranked others'
three-component means, so financials filled about half of each top 50. Value and quality, whose components differ for
financials, are now ranked among financials and among the rest. The 20-name results of the three runs, a year over
the fund: CN +2.5% / +2.4% / +2.9%, US −2.2% / −2.4% / −2.9%, HK +6.3% / +6.7% / +6.3%.

| 12 months from each month end, after costs | CN (510300) | US (SPY) | HK (2800) |
|---|---|---|---|
| windows | 81 (2019-01..2025-09) | 93 (2018-01..2025-09) | 108 (2016-10..2025-09) |
| 20 names: mean return / the fund's | +9.5% / +6.6% | +12.9% / +15.9% | +11.8% / +5.5% |
| over the fund (windows ahead) | **+2.9% (59%)** | **−2.9% (24%)** | **+6.3% (68%)** |
| 10th / 90th percentile over the fund | −12.1% / +13.7% | −14.8% / +14.4% | −8.2% / +25.5% |
| worst 12 months (the fund's; start) | −15.9% (−13.8%; 2021-08) | −14.6% (−6.9%; 2019-03) | −22.8% (−11.8%; 2018-01) |
| largest fall, overlapping portfolio (the fund's) | −24.9% (−36.5%) | −23.9% (−23.9%) | −30.3% (−47.2%) |
| over the fund by sub-period: 2019-20 / 2021-22 / 2023 / 2024-26 | −4.1 / +6.1 / +10.5 / +3.1 | −9.5 / +3.2 / −9.5 / +4.2 | +6.2 / +11.6 / +11.1 / +8.7 |
| 10 names: over the fund, windows ahead, 10th / 90th pct, worst | +4.1%, 58%, −9.0 / +21.3, −30.0% | −4.0%, 23%, −17.9 / +19.0, −33.8% | +8.0%, 61%, −11.9 / +32.5, −24.8% |
| 5 names: the same | +4.8%, 70%, −13.3 / +19.9, −39.1% | −5.4%, 23%, −21.2 / +13.2, −40.9% | +11.2%, 55%, −14.2 / +46.9, −29.4% |

**The family check** (each family's top fifth minus its bottom fifth among all the snapshot's stocks, mean 12-month
return; in brackets the sub-periods positive of 4):

| | CN | US | HK |
|---|---|---|---|
| value | −1.3% (2) | +1.3% (3) | +0.3% (2) |
| quality | +1.0% (2) | −1.1% (1) | +0.2% (2) |
| momentum | +3.2% (2; SUE) | −2.6% (2) | +7.3% (3) |
| the score | +1.7% (2) | −0.4% (3) | +5.4% (3) |

CN's components (first run): E/P −2.5%, B/P −3.5%, S/P −1.2%, ROE −2.3%, cash backing +2.9%, debt +1.4%, SUE +3.0%.

**What it says.** CN: the 20-name portfolio beat the CSI 300 fund by 2.9 points a year, ahead in 59% of 12-month
windows, with a largest fall of −25% against the fund's −37%; it lost in 2019-20, the growth rally. HK: +6.3 points a
year, ahead in 68%, falls well below the fund's; most of the edge is price momentum. US: 2.9 points a year behind SPY,
ahead in 24%: equal-weight large-company lists trailed the cap-weighted index over 2018-2026 (the old stage 1's random
lists: −1.4 points per 6 months), and in these years quality and momentum ran backwards. CN and HK are in line with the
plan's honest expectations (a few points a year, behind the fund in about 4 windows of 10); the US is below them.
Fewer names widen the range: HK's 10th-90th percentile spread over the fund is 34 points with 20 names, 44 with 10 and
61 with 5; the worst 12 months against the fund go from −25% (20) to −30% (10) and −39% (5) in CN, and from −20% to
−34% and −41% in the US.

**Families against their published direction**, so I looked for a bug: CN value over the whole sample (−1.3%), US
quality (−1.1%) and US momentum (−2.6%). None found. CN's top value fifth is banks, property, utilities and steel and its
bottom fifth pharma, IT and electronics (2020-06 and 2023-06 checked), the signs of every component are as defined
(stockreport/signals.py; tests/test_score.py), and the sub-periods swing the way the A-share market did (value −23
points in 2019-20, +19 and +24 in 2021-22 and 2023, −14 in 2024-26). US quality and momentum are short samples with a
survivor tilt: the frames hold today's listings, so the low-quality and falling stocks in them are the ones that
survived (US E/P alone ran −6.7% in the first run, the stage review's figure). The families stay (the published
evidence is far longer than these 8 years), and the report's 预期 section names every family that ran backwards here.

**Limits.** All three markets hold today's listings: Eastmoney drops delisted A-shares (3 of the 1,792 CN codes in the
frames are gone from today's quotes), and US and HK use today's candidates, sectors and Nasdaq industries; the numbers
are flattered, and the report says so for every market. CN 扣非 figures are Eastmoney's latest (restated) ones under the
first notice date (China Life's FY2022 shows the restated 66.8bn), so the CN SUE has some look-ahead for companies that
restated. The snapshots were built before stage 1: ROE, debt and 12-1 momentum in them are winsorized at 2/98% (ties at
the extremes), a stock without growth figures was dropped, US gross profit has no Yahoo fill (83% of stock-months
against 98% live) and liabilities ÷ assets is present for 65% (86% live). The live build has none of these. The history
run counts reports noticed before the formation day, the live build those noticed by today.

**The stage reviews** (fresh-context agents, .claude/agents/stage-reviewer.md). The first confirmed the first run's
numbers to the decimal, found no choice made on a backtest result and no rule written for a name, and found the four
faults above, the survivor and restatement points, and two claims this section and the plan made that didn't hold (CN
"point-in-time with delisted names"; "the report says so" when it didn't). The second confirmed every fix, the second
run's numbers and that the history frames use the live definitions (0 disagreements on the financial flags), and found
the spread inside a family (fixed in the third run) and that SIC 6199 also takes in Coinbase, Circle and BitMine:
Coinbase is a retail broker like Robinhood, which Nasdaq already lists among brokers, so it stays a financial; Circle
(stablecoin reserves) and BitMine (an ether treasury) hold balance sheets that are their product. A few lenders and
insurers are filed under codes shared with non-lenders and stay scored as ordinary companies (Equitable, SIC 6411; Ares
Capital, no SIC; Annaly, a mortgage REIT; HK 中国信达): known gaps, no name rules. Spot checks: China Life and China
Taiping sit at the top on insurance investment gains (trailing EPS well above next year's consensus), 荣昌生物 on one
licensing quarter, 招商证券 on a doubled broker profit, NTRA (a loss-maker) on gross profit, cash and momentum; each
is where the method puts it, and the kind of case stage 2's review is for. HK's universe after the turnover floor is ~394
names, so "the 400 largest" is all of it, and most HK avoid names are 2024-25 listings already down 46-85% in six months.
The third review confirmed the grouped ranking is the same live and in the history frames (0 mismatches over 954
date-family checks), every number above to the decimal, and that financials are now 24% / 12% / 14% of the live top 50
(CN / US / HK) against 10% / 14% / 11% of each universe; it found the grade legend still describing market-wide
fifths (fixed) and an older US share-count fault (Monster Beverage), left for a follow-up.

**The US index core** (added 2026-10-25, PLAN.md "Lists"; the same run's US numbers, recomputed with the split): half
in SPY and half in the 20 names, each cohort split at the start, would have been 1.5 points a year behind SPY (the 20
names alone: 2.9), ahead in the same 24% of windows, with a worst 12 months against SPY of −10.1% (alone −20.1%), a
worst 12 months of −11.5% (SPY −15.5%, from 2021-09) and a largest fall of −21.7% (SPY −23.9%). The fund pays no cost
here, and the overlapping portfolio mixes the two monthly (a monthly rebalance), a simplification. CN and HK are
unchanged by it (`uv run python -m backtest.qvm run us` left their numbers and the US list's identical). The step's
review recomputed these from data/backtest/qvm_us.pkl (to 16 digits) and found holding each split unchanged for 12
months instead of the monthly mix moves the largest fall from −21.68% to −21.65%. (The step's commit message says "worst
12 months −12%": it is −11.5%.)

Rerun: `uv run python -m backtest.qvm frame cn|us|hk` (the score on each snapshot of `backtest.run build`;
data/backtest/qvm_<market>.pkl), then `uv run python -m backtest.qvm run cn|us|hk` (prints the tables, writes
data/history/expect.json).

## 22. Stage 3: the list built like its index (2026-10-26; backtest/qvm.py)

The same history run as section 21 with stage 3's method: value, quality and momentum ranked within sectors, and the 20
names built like S&P DJI's QVM index, sector-neutral (docs/PLAN.md, "Lists": each sector's places and money by its
index weight, its top fifth by score qualifying, the largest index weight × score taken, UCITS 5/10/40). No free index
history exists, so the parent is a stand-in: each stock's market value at the month end × today's float factor (its
index weight today ÷ its share of market value: the CSI 300 and SPY files; HK its HK-listed shares ÷ all its shares),
the largest 300 (CN), 500 (US: home listings and today's S&P 500 names) and 200 (HK). The portfolio is held at the
list's weights; "10" and "5" are its 10 and 5 largest positions, scaled to the whole. The snapshots have no consensus
estimates (CN's only from 2026-01, after the last 12-month window starts), so this score has no forward E/P and no
revisions. These numbers fill the report's 预期 line; they decided nothing (the construction was chosen from the
published designs before this run; docs/PLAN.md "Lists").

| 12 months from each month end, after costs | CN (510300) | US (SPY) | HK (2800) |
|---|---|---|---|
| windows | 81 (2019-01..2025-09) | 93 (2018-01..2025-09) | 108 (2016-10..2025-09) |
| 20 names: mean return / the fund's | +13.8% / +6.6% | +14.5% / +15.9% | +8.8% / +5.5% |
| over the fund (windows ahead) | **+7.2% (67%)** | **−1.3% (32%)** | **+3.3% (58%)** |
| section 21's 20 names (equal amounts, 2 a sector) | +2.9% (59%) | −2.9% (24%) | +6.3% (68%) |
| 10th / 90th percentile over the fund | −4.4% / +28.6% | −10.0% / +10.9% | −6.7% / +15.0% |
| worst 12 months (the fund's; start) | −28.0% (−27.3%; 2021-10) | −19.7% (−11.2%; 2021-08) | −28.2% (−27.3%; 2021-09) |
| largest fall, overlapping portfolio (the fund's) | −36.9% (−36.5%) | −24.5% (−23.9%) | −38.2% (−47.2%) |
| section 21's largest fall | −24.9% | −23.9% | −30.3% |
| over the fund by sub-period: 2019-20 / 2021-22 / 2023 / 2024-26 | +3.7 / +1.2 / −0.3 / +22.4 | −1.0 / −2.9 / −7.4 / +5.8 | +5.0 / +6.5 / +7.2 / +1.0 |
| 10 largest positions: over the fund, ahead, 10th / 90th pct, worst | +6.7%, 58%, −9.2 / +25.8, −17.9% | −0.0%, 40%, −13.0 / +15.4, −21.6% | +2.5%, 52%, −7.9 / +17.3, −26.4% |
| 5 largest: the same | +6.0%, 60%, −9.9 / +22.8, −28.7% | +2.4%, 52%, −13.1 / +16.4, −30.1% | +0.4%, 49%, −14.6 / +16.1, −39.9% |
| the index's 10 largest held, per list (their share of the money) | 1.6 (13%) | 2.3 (21%) | 3.9 (30%) |

**The family check** (top fifth minus bottom fifth, now ranked within sectors; sub-periods positive of 4): CN value
+0.3% (2), quality +0.9% (2), momentum (SUE) +2.2% (2), the score +2.3% (2); US value +2.6% (3), quality −1.5% (1),
momentum −1.7% (2), the score +1.5% (4); HK value 0.0% (3), quality +3.1% (3), momentum +7.9% (4), the score +6.9%
(3). Within sectors CN value turns from −1.3% (section 21) to +0.3% and US value from +1.3% to +2.6%: much of the
market-wide value spread was a bet on cheap sectors (banks, property and steel against IT and pharma in CN). US
quality and momentum still run against their published direction here (short sample, survivors); the report names them.

**What it says.** The lists now move with their index: in CN and HK the worst 12 months are within a point of the
fund's (in section 21 they were 2 and 11 points worse, while CN's largest fall was 12 points smaller), and the largest
fall matches the CSI 300's and SPY's; HK's stays well below the Hang Seng's (−38% against −47%). In the US the gap to
SPY is about halved (−2.9 → −1.3 points a year, ahead in 32% of windows instead of 24%): the rest is the score
itself in these years (quality and momentum backwards) and the history's missing analyst data. Without forward E/P
and revisions the history's US lists rarely hold the expensive leaders (2026-09: none of NVIDIA, Amazon, Meta), while
the live list on 2026-10-26 holds all three at 10% each (docs/archive/STATUS-2026-11.md), so the history understates how close
the live list stays to the index. CN's +7.2 points come mostly from 2024-26 (+22.4), and that mostly from one name:
中际旭创, the CSI 300's AI optical-module leader, held at up to 10% while its price multiplied (about 14 of the 22
points; next 洛阳钼业 3, 澜起科技 and 药明康德 2 each), so CN's average leans on one stock's run; HK's edge is smaller than section 21's
because the list now holds the index's large financials and telecoms instead of two names a sector. Fewer names widen
the range: the worst 12 months against the fund go from −14% (20 names) to −18% (10) and −29% (5) in CN, from −19% to
−22% and −30% in the US, from −15% to −26% and −40% in HK.

**Limits.** All of section 21's (today's listings only; CN's restated 扣非 figures under the first notice date), plus:
the float factors are today's, applied to every month (state and founder holdings change slowly, but this looks
ahead); the stand-in index is the largest by float-adjusted value, not the index's actual members then; the HK frames
have no turnover floor (no daily volumes), so a few thinly traded secondary listings that the live build's floor keeps
out count at their whole company's value: Fast Retailing's depositary receipts (06288) were held in 5 of 120 months at
10%, and Manulife and Prudential are in the frames too. The US stand-in admits names the S&P 500 can't hold (the MLP
Enterprise Products is 3.2% of the 2026-09 list), and CN's 2026 frames carry forward E/P on about 3% of rows (the
archive window), after the last 12-month window starts.

The US index core (section 21's last paragraph) was removed in stage 3: docs/PLAN.md "Lists" says why.

Rerun: as section 21 (`uv run python -m backtest.qvm frame cn|us|hk`, then `run`); the float factors come from the
newest live snapshot and the index files, so run the daily build first.

## 23. Stage 3 redone: the whole market, the best scores, equal amounts, four families (2026-11-01; backtest/qvm.py)

(Stage 16, 2026-11-13: this section's tables are the four-family method's; section 26 has the three-family figures,
which the 预期 lines now use.)

The same history run with stage 3's redo (docs/PLAN.md, "The score" and "Lists"): four families ranked within sectors
(value with dividend yield; quality with 8-year profitability, margin stability and low volatility; growth: revenue and
profit growth and the 5-year profit growth over book; momentum), and the 20 names taken from the whole snapshot (the
800 largest; HK all in the frames) that can be bought (HK: not in the last 5% of the free-float value, Hang Seng's
SmallCap band; no partnerships), each sector's places by its share of the free-float value then (CN market value ×
today's CSI 300 float factor, the median outside it; HK × today's HK-listed share; US market value), its best scores,
equal amounts. The snapshots have no consensus estimates and Yahoo keeps no history of EBIT, debt, cash and accruals,
so this score has no forward E/P, revisions or EBIT/EV, and Quantitative Value's screen doesn't run here (no distress
probability, no accruals); the long-run components come from the annual reports public by each month end (US from
FY2015, so 5 years only from 2020). "10" and "5" are the list's 10 and 5 best scores. These numbers fill the report's
预期 line; they decided nothing: the design was chosen from the published recipes before this run (docs/archive/STAGES-1-30.md, stage
3). After the first run, the stage review's fixes (the distress inputs winsorized, US 8-year profitability on ROA only,
HK small caps and partnerships not bought) were made for their own reasons and the run repeated; these are its numbers.
Run again 2026-11-02 after exact score ties were given a fixed order (the larger free-float value, then the lower
code, scores compared at 12 decimals; docs/PLAN.md, "Lists"): before, a tie went to whichever row came first, or to
a float's last bit. The table has the new figures. Over the fund: CN +4.2% (62%) → +4.3% (63%), US +1.9% (54% → 53%;
worst 12 months −17.2% → −18.0%), HK +5.6% (71%) → +5.5% (68%); single sub-periods moved up to 1.3 points (US 2023
+7.2 → +8.5); the family check is unchanged. CN once more on 2026-11-02, the free-float factor fixed (each member's
value at the CSI file's date, not today's; docs/PLAN.md, "Lists"): +4.3% (63%) → +3.8% (65%), the frames rebuilt
(`frame cn`), the family check unchanged. All three frames rebuilt on 2026-11-02 evening for section 24 (each stock's
volatility kept): CN and US identical; HK's float factors came from that day's newer snapshot, which moved HK's 2019-20
from +10.0 to +9.8, the 10 best +5.1% (57%) → +5.2% (56%) and the 5 best +3.9% → +4.1%; the 20 names' +5.5% (68%)
held (5.50 → 5.47). Run again 2026-11-07 after stage 6 (docs/PLAN.md, "The score": the long-run figures on total
assets in every market, the 8-year ROA and the 5-year profit growth over assets; CN's annual 扣非 the amount each report
states, from 2009; HK's annual figures in the reporting currency; the history has no forward E/P or EBIT/EV, so the
stage's other two changes don't reach it), the frames rebuilt with the newest snapshot's float factors (11-07; on 11-02
a newer snapshot moved HK's 20 names by 0.03 points). Over the fund: CN +3.8% (65%) → +2.2% (53%), US +1.9% (53%) →
+1.5% (54%), HK +5.5% (68%) → +6.6% (69%). A first version of the stage (ROE kept, a year without positive equity
counted as −50%) gave CN +4.4% (67%) and HK +5.8% (72%); it was replaced for the fault docs/PLAN.md describes, not for
these numbers. The family check: CN quality +1.9% → +1.5%, growth +0.4% → 0.0%, the score +1.8% → +1.6%; US growth
−1.5% → −1.6%, the score −4.1% → −4.3%; HK quality −2.9% → −1.1%, the score +5.3% → +6.2%; the rest within 0.1 points.
The component spreads in the paragraph below are the 11-01 run's, not redone. Run again for stage 7 (section 25): the
dividend yield missing rather than 0 (the snapshots carry no dividends), which changed 5% of CN's month-lists, 9% of the
US's and 2% of HK's, by one name (two in one US and one HK month; CN ahead in 53% → 54% of windows; every mean within
0.1 points), and the family check within sectors. The table has these figures.

| 12 months from each month end, after costs | CN (510300) | US (SPY) | HK (2800) |
|---|---|---|---|
| windows | 81 (2019-01..2025-09) | 93 (2018-01..2025-09) | 108 (2016-10..2025-09) |
| 20 names: mean return / the fund's | +8.8% / +6.6% | +17.3% / +15.9% | +12.1% / +5.5% |
| over the fund (windows ahead) | **+2.2% (54%)** | **+1.5% (54%)** | **+6.6% (69%)** |
| section 22's (the index-weighted list) | +7.2% (67%) | −1.3% (32%) | +3.3% (58%) |
| 10th / 90th percentile over the fund | −9.4% / +15.8% | −8.5% / +11.2% | −7.2% / +22.0% |
| worst 12 months (the fund's; start) | −25.3% (−27.3%; 2021-10) | −16.3% (−10.6%; 2021-06) | −30.2% (−20.3%; 2021-03) |
| largest fall, overlapping portfolio (the fund's) | −35.6% (−36.5%) | −23.4% (−23.9%) | −40.3% (−47.2%) |
| over the fund by sub-period: 2019-20 / 2021-22 / 2023 / 2024-26 | +1.2 / +0.6 / −0.9 / +6.9 | −1.5 / +1.2 / +7.3 / +6.4 | +12.0 / +4.6 / +11.9 / +7.0 |
| 10 best scores: over the fund, ahead, worst against the fund | −0.4%, 31%, −27.2% | +2.1%, 53%, −25.1% | +5.6%, 60%, −20.0% |
| 5 best scores: the same | −4.9%, 40%, −34.3% | +3.0%, 56%, −31.9% | +6.5%, 55%, −23.2% |
| the market's 10 largest held, per list (their share of the money) | 0.3 (1%) | 1.4 (7%) | 2.5 (13%) |

**The family check** (stage 7: top fifth minus bottom fifth within each sector (peer group) and month, the sectors
weighted by their share of the month's stocks, mean 12-month return; sub-periods positive of 4; section 25): CN value
+0.4% (2), quality +1.8% (3), growth 0.0% (2), momentum (SUE) +2.2% (2), the score +2.0% (3); US value +2.2% (3),
quality −9.6% (0), growth −1.5% (2), momentum −1.7% (2), the score −4.1% (1); HK value −0.4% (2), quality −1.2% (2),
growth +5.9% (3), momentum +7.6% (4), the score +5.8% (3). By component (the 11-01 run, fifths across the market), US:
low volatility −14.5%, margin stability −9.7%, 5-year profit growth −8.7%, 8-year ROA −8.3%, E/P −4.9%, S/P +7.1%, B/P
+4.4%; CN: low volatility +1.9%; HK: revenue growth +6.8%, margin stability −11.0% (the dividend yield's spreads,
CN −5.3% and HK +6.0%, are deleted: with every yield 0 they only sorted sectors by their size; section 25). US quality runs well
against its published direction (section 22: −1.5% without the new parts). I looked for a bug and found none: the
signs are right (lower volatility ranks higher; a steadier margin ranks higher), the long-run figures are taken only
from reports filed by each month end, and each component is computed as in the live build. What the sample is: today's
US listings only, so the high-volatility companies that failed in 2018-2026 aren't in it while those that rose are, the
classic way survivorship flatters risky stocks, over a decade led by high-volatility technology (the S&P 500 Low
Volatility index trailed the S&P 500 by several points a year then). That explanation is plausible, not tested. Low
volatility and quality have decades of evidence across countries (Blitz-Hanauer-van Vliet in China, where it holds here
too; quality-minus-junk in 24 countries), so the family stays, and the report's 预期 line says this history ran
against it.

**What it says.** Picking each sector's best scores from the whole market in equal amounts puts the US list ahead of
SPY in this history (+1.5 points a year, ahead in 54% of windows; section 22: −1.3, 32%), with SPY's largest fall
(−23% against −24%), despite US quality running backwards here: the value and growth families and the sector places
carry it. CN's lead is smaller than section 22's (+2.2 against +7.2)
because the list no longer holds 中际旭创 at up to 10% (section 22's 2024-26 lead was mostly that one name); it is now
spread (2024-26 +6.9). HK's is larger (+6.6, ahead in 69%): the list holds the best of the large and mid caps rather
than the index's large financials and telecoms. The lists hold few of the market's 10 largest companies (CN 0.3, US
1.4, HK 2.5 a month); their worst 12 months were 6 (US) and 10 (HK) points worse than the funds' and in CN 2 points
better, the cost of 20 names in equal amounts; the largest falls stay at or below the funds'. Fewer names widen the
range in CN and the US: the worst 12 months against the fund go from −17% (20 names) to −27% (10) and −34% (5) in CN,
from −15% to −25% and −32% in the US; in HK −22% for 20, −20% for 10, −23% for 5.

**Limits.** All of sections 21 and 22's (today's listings only; CN's restated 扣非 figures under the first notice date;
the float factors are today's, applied to every month; the HK frames have no turnover floor), plus: the HK frames have
no issuer dedupe (the live build keeps one line per issuer), so both Swire Pacific A (00019) and B (00087) can be held;
the live score's forward E/P, revisions, EBIT/EV and the screen aren't in it.

Rerun: `uv run python -m backtest.qvm frame cn|us|hk`, then `run cn|us|hk` (the float factors come from the newest live
snapshot and the CSI 300 file, so run the daily build first).

## 24. Stage 5: the Hold and Sell ratings (2026-11-02; backtest/qvm.py)

(Stage 16, 2026-11-13: this section's tables are the four-family method's; section 26 has the three-family figures,
which the 预期 lines now use.)

Each month end, the live rules (stockreport.lists) on section 23's frames, rebuilt with each stock's 1-year
volatility (section 23's note: HK's 10 and 5 best moved slightly): **Hold** = the 10 lowest 1-year volatilities among
the 400 largest in the middle fifth of the score (the 40th to the 60th percentile from the top), at most 2 per sector,
not that month's buys or their bench (Quantitative Value's screen has no inputs in the history, so it doesn't run);
**Sell** = the 10 lowest scores among the 400 largest, at most 2 per sector (the avoid list until stage 5). Equal
amounts, held 12 months after a round trip of costs, against the fund, as the buys. The rules were fixed in the code
(lists.holds, config.toml) before this run and written into docs/PLAN.md ("Lists") after it, unchanged; the stage
review then had the buys' bench left out of Hold too (a name can't be both), which moved only HK's Hold (−2.3% →
−2.2%). These numbers fill the 预期 lines and decide nothing. Run again 2026-11-07 on stage 6's frames (section 23):
Hold CN −1.0% → −0.8%, US −6.2% → −6.4%, HK −2.2% → −1.8%; Sell CN +1.4% → +3.0%, US +1.5% → +1.7%, HK −0.5% → +0.7%.
Again for stage 7 (section 25; the dividend yield missing): Hold CN −0.8% → −0.7%, US −6.4% → −6.5%; Sell HK +0.7% →
+0.6%; the rest within 0.1 points. The table has these figures, and each held year's own largest fall.

| 12 months from each month end, after costs | CN (510300) | US (SPY) | HK (2800) |
|---|---|---|---|
| windows | 81 (2019-01..2025-09) | 93 (2018-01..2025-09) | 108 (2016-10..2025-09) |
| Hold 10: mean return / the fund's | +5.8% / +6.6% | +9.4% / +15.9% | +3.7% / +5.5% |
| Hold over the fund (windows ahead) | **−0.7% (53%)** | **−6.5% (35%)** | **−1.8% (44%)** |
| Hold: half the windows within this of the fund | 15.1% | 12.3% | 9.7% |
| Hold: 10th / 90th percentile over the fund | −26.4% / +22.0% | −20.2% / +11.4% | −17.6% / +15.3% |
| Hold: volatility, overlapping portfolio (the fund's) | 13.6% (18.9%) | 13.6% (16.4%) | 14.0% (21.5%) |
| Hold: worst 12 months; largest fall (the fund's) | −21.6%; −15.6% (−36.5%) | −13.2%; −19.1% (−23.9%) | −35.6%; −36.6% (−47.2%) |
| Hold: each held year's largest fall, median (the fund's) | −7.5% (−10.4%) | −8.9% (−8.3%) | −9.4% (−15.0%) |
| Hold: the worst held year's (the fund's, same months; start) | −22.9% (−27.7%; 2021-10) | −22.3% (−19.4%; 2019-10) | −35.2% (−18.4%; 2019-06) |
| Sell 10: mean return / the fund's | +9.6% / +6.6% | +17.5% / +15.9% | +6.1% / +5.5% |
| Sell over the fund (windows behind) | **+3.0% (52%)** | **+1.7% (55%)** | **+0.6% (61%)** |
| Sell: 10th / 90th percentile over the fund | −19.5% / +21.8% | −17.1% / +26.6% | −27.0% / +41.0% |
| Sell: volatility (the fund's) | 28.1% (18.9%) | 21.9% (16.4%) | 33.8% (21.5%) |
| Sell: worst 12 months; largest fall | −33.5%; −44.9% | −22.6%; −28.0% | −50.9%; −58.1% |
| Sell: each held year's largest fall, median (the fund's) | −17.6% (−10.4%) | −12.4% (−8.3%) | −25.2% (−15.0%) |
| Sell: the worst held year's (the fund's, same months; start) | −36.1% (−21.6%; 2021-09) | −35.8% (−19.4%; 2019-11) | −50.6% (−21.6%; 2023-07) |

**What it says.** As a list of 10, Hold is the stable one: its volatility was 0.7-0.8 times the fund's and its
largest fall much smaller in CN (−16% against −37%) and HK (−37% against −47%). It trailed the fund in these mostly
rising years, most in the US (−6.5 points a year: steady names in a decade led by high-volatility technology, as
section 23's US quality family showed). It doesn't track the fund: half its 12-month windows were more than 10-17
points away from it, since low-volatility stocks move less than the market both ways. Single names are another
matter: on 2026-11-02 every US Hold (16-23%) and HK Hold (19-29%) and 8 of the 10 CN Holds had a higher 1-year
volatility than their index, and a steady slide can have a low daily volatility (中国旺旺 fell from HK$5.32 to 2.88 in a
year at 29%). Sell trailed the fund in most windows (52-61%), but on
average in none of the three (CN +3.0, US +1.7, HK +0.6), with 1.3-1.6 times the fund's
volatility, and in all three markets Sell's average was above Hold's. **Limits.** All of section 23's, and one that bears hardest on Sell: the frames hold today's listings
only, so the companies that failed or were delisted, which come mostly from the bottom of the score (losses, falling
prices, distress: Campbell, Hilscher and Szilagyi 2008), are missing; that flatters Sell most. The US score itself ran
against its published direction in this sample (section 23: the top fifth −4.1% against the bottom fifth), which shows
here as US Sell ahead of SPY. Nothing is changed for it (AGENTS.md rules 3 and 12); the 预期 lines give these numbers.

Rerun: as section 23 (`frame`, then `run`; the Hold and Sell rows print after the 20, 10 and 5 names).

## 25. Stage 7: what the report says to expect (2026-11-07; backtest/qvm.py)

(Stage 16, 2026-11-13: this section's tables are the four-family method's; section 26 has the three-family figures,
which the 预期 lines now use.)

Four corrections to what the history tells the report, and one comparison; no list rule changed (docs/archive/STAGES-1-30.md, stage 7).
- **Dividend yield missing, not 0.** The month-end snapshots carry no dividends (backtest/panel.py set every stock's to
  0), so each sector's yields were one value and its percentile depended only on the sector's size (section 23's
  dividend spreads, CN −5.3% and HK +6.0%, sorted sectors by size: deleted). Now missing, skipped like any missing
  component (historical dividends aren't recovered). It changed 5% of CN's month-lists, 9% of the US's and 2% of HK's,
  by one name (two in one US and one HK month); every mean moved 0.1 points or less, a few tail figures up to 1.1 (CN
  Hold's 10th percentile −25.3% → −26.4%, HK Sell's largest fall −57.5% → −58.1%; sections 23-24 have them).
- **The family check within sectors**, as the score ranks: each family's top fifth minus its bottom fifth inside each
  peer group (signals.peers; the small sectors' "全市场" group as one) and month, the groups weighted by their share of
  the month's stocks (a group with no top or bottom fifth for a family drops out of that one: 0.5% of the US stocks),
  then the mean over months. Before, the fifths were cut across the whole market. On the same frames the
  two differ by at most 0.7 points (HK growth +6.6% → +5.9%; CN the score +1.6% → +2.0%); no family changed sign
  except HK value (0.0% → −0.4%). Section 23 has the figures.
- **Each held year's own largest fall.** The 预期 line's fall was the overlapping portfolio's (1/12 in each of the last
  12 monthly lists) over the whole history, which no single buyer holds. Now each month's list held 12 months: its
  largest fall from a peak at month-end marks, before costs, against the fund's over the same months. The 预期 lines
  give the median year's and the worst year's, and say they are month-end (a fall inside a month is deeper).
- **A neutral basket**: each month, the 20 names' sector places (lists.slots, as the buys get them), each sector's money
  spread equally over every name in it that can be bought (lists.buyable; CN and US ~600 names a month, HK ~220), held
  12 months with the same costs. The 20 names' lead over the fund = the basket's lead (equal amounts and the places) +
  the 20 names' lead over the basket (the picks), over the same windows.

| 12 months from each month end, after costs | CN (510300) | US (SPY) | HK (2800) |
|---|---|---|---|
| 20 names over the fund (windows ahead) | +2.2% (54%) | +1.5% (54%) | +6.6% (69%) |
| neutral basket over the fund (windows ahead) | +3.2% (65%) | +3.0% (65%) | −0.1% (39%) |
| **the picks: 20 names over the basket (windows ahead)** | **−1.0% (36%)** | **−1.5% (43%)** | **+6.8% (75%)** |
| each held year's largest fall, month-end, median: 20 names (the fund's) | −12.3% (−10.4%) | −8.7% (−8.3%) | −11.0% (−15.0%) |
| the worst held year's: 20 names (the fund's over the same months; start) | −29.9% (−27.7%; 2021-11) | −26.0% (−19.4%; 2019-05) | −32.9% (−22.6%; 2021-03) |
| the same for the basket: median; worst (the fund's) | −9.8%; −25.5% (−27.7%) | −9.5%; −25.4% (−19.4%) | −14.8%; −34.6% (−39.6%) |
| 10 best scores: median; worst held year's fall | −13.3%; −32.2% | −10.3%; −34.4% | −12.5%; −37.5% |
| 5 best scores: the same | −15.0%; −35.0% | −10.3%; −36.5% | −15.0%; −46.1% |

(Hold and Sell: section 24's table.)

**What it says.** In HK the picks are the lead: the basket only matched the fund (−0.1 points a year), and the 20 names
beat the basket by 6.8 points, in 75% of windows. In CN and the US it is the other way: the basket beat the funds by 3.2
and 3.0 points a year, and the 20 names trailed the basket by 1.0 and 1.5 points (ahead in 36% and 43% of windows), so
in this history all of their lead over the fund came from holding each sector's names in equal amounts, and picking the
best scores cost a little. That fits the family check: the US score's top fifth trailed its bottom fifth (−4.1%), and
in CN, where the score's top fifth did lead (+2.0%), the very top did worse than the rest of it (10 best −0.4%, 5 best
−4.9% over the fund). A buyer's year: in a typical year the list fell 9-12% from a peak at some month end (CN 2 points more
than the fund, the US about the same, HK less: −11% against −15%); in its worst year 26-33%, 2-10 points more than the
fund in the same months (CN's and HK's from 2021, the US's over the 2020 crash).

**Limits.** All of sections 23 and 24's. The basket holds hundreds of mid-sized names, where "today's listings only"
flatters most (the mid caps that failed since aren't in it), so its lead over the funds, and so the picks' shortfall
against it in CN and the US, are likely overstated; plausible, not tested. The live score has forward E/P, revisions,
EBIT/EV and the screen, which the history can't run. It decides nothing (AGENTS.md rules 3 and 12: the method changes
for a bug or new published evidence, not a backtest figure); the report's back pages give it per market.

Rerun: as section 23 (`frame`, then `run`; the basket and the held-year falls print with the 20, 10 and 5 names).

## 26. Stage 16: three families, the average-profit P/E, missing components at the middle (2026-11-13; backtest/qvm.py)

The history run again for stage 16 (docs/PLAN.md, "The score"): growth's three measures moved (profit and revenue
growth into momentum, the 5-year profit growth over assets into quality), the E/P on the 5-8-year average profit in
value (each year in the quote currency at the month's rate: US the month's Yahoo FX, as the snapshot's own figures, HK
Yahoo's daily <CUR>CNY=X), a missing component counted at the middle of its family instead of skipped, and no
long-run figures from a history whose latest year is more than 2 years old. The method was set from the published
evidence before this run and nothing was changed after it; these numbers fill the 预期 lines and decide nothing
(AGENTS.md rules 3 and 12). "Before" is the four-family method rerun the same evening on the same data (the frames
rebuilt with the 11-13 snapshot's float factors and today's history tables): CN and the US reproduce sections 23-25;
HK's 20 names moved from section 23's +6.6% (69%) to +6.5% (66%) on the newer inputs alone. The history still has no
forward E/P, revisions, EBIT/EV or dividends, so those four components are at the middle for every stock here, as before
they were skipped for every stock (for those four, the same order either way); the average-profit E/P is present for CN 100%, US 80%
and HK 65% of the rows (the US history starts in FY2015 and HK's annual figures need 5 years).

| 12 months from each month end, after costs | CN (510300): before → after | US (SPY): before → after | HK (2800): before → after |
|---|---|---|---|
| windows | 81 (2019-01..2025-09) | 93 (2018-01..2025-09) | 108 (2016-10..2025-09) |
| 20 names over the fund (windows ahead) | +2.2% (54%) → **+1.0% (48%)** | +1.5% (54%) → **+2.5% (59%)** | +6.5% (66%) → **+3.6% (61%)** |
| 20 names: mean return (the fund's) | +8.8% → +7.6% (+6.6%) | +17.3% → +18.4% (+15.9%) | +12.0% → +9.1% (+5.5%) |
| 10th / 90th percentile over the fund | −9.4% / +15.8% → −8.2% / +8.9% | −8.5% / +11.2% → −8.7% / +13.6% | −6.9% / +21.9% → −11.0% / +17.5% |
| worst 12 months (the fund's; start) | −25.3% → −27.1% (−27.3%; 2021-10) | −16.3% → −15.1% (−10.6%; 2021-06) | −30.7% (−20.3%; 2021-03) → −28.0% (−39.6%; 2021-10) |
| largest fall, overlapping portfolio (the fund's) | −35.6% → −31.2% (−36.5%) | −23.4% → −24.0% (−23.9%) | −40.6% → −38.1% (−47.2%) |
| over the fund by sub-period: 2019-20 / 2021-22 / 2023 / 2024-26 | +1.2 / +0.6 / −0.9 / +6.9 → −3.4 / +2.7 / +1.6 / +3.8 | −1.5 / +1.2 / +7.3 / +6.4 → +0.3 / +1.4 / +7.0 / +8.5 | +11.8 / +4.4 / +14.7 / +6.0 → +9.7 / +5.4 / +11.1 / +0.5 |
| each held year's largest fall: median (the fund's) | −12.3% → −11.0% (−10.4%) | −8.7% → −8.1% (−8.3%) | −10.9% → −11.3% (−15.0%) |
| the worst held year's (start; the fund's over the same months) | −29.9% → −29.3% (2021-11; −27.7%) | −26.0% (2019-05) → −27.5% (2019-04; −19.4%) | −32.9% (2021-03; −22.6%) → −31.3% (2021-04; −26.0%) |
| 10 best scores: over the fund, ahead, worst against the fund | −0.4%, 31%, −27.2% → −2.9%, 41%, −30.1% | +2.1%, 53%, −25.1% → +2.2%, 61%, −17.7% | +5.3%, 57%, −20.0% → +4.4%, 56%, −21.8% |
| 5 best scores: the same | −4.9%, 40%, −34.3% → −6.3%, 37%, −48.5% | +3.0%, 56%, −31.9% → +1.8%, 54%, −21.6% | +6.2%, 54%, −26.9% → +4.0%, 51%, −28.7% |
| neutral basket over the fund (ahead; unchanged: no score in it) | +3.2% (65%) | +3.0% (65%) | +0.0% (39%) |
| **the picks: 20 names over the basket (ahead)** | −1.0% (36%) → **−2.2% (33%)** | −1.5% (43%) → **−0.5% (49%)** | +6.5% (71%) → **+3.6% (62%)** |
| Hold 10 over the fund (windows ahead); volatility (the fund's) | −0.7% (53%) → **+0.5% (58%)**; 13.6% → 14.1% (18.9%) | −6.5% (35%) → **−6.5% (29%)**; 13.6% → 14.1% (16.4%) | −1.8% (44%) → **+0.1% (44%)**; 14.0% → 15.0% (21.5%) |
| Hold: each held year's largest fall, median; the worst | −7.5% → −8.2%; −22.9% → −22.9% | −8.9% → −8.4%; −22.3% → −21.0% | −9.4% → −10.3%; −35.2% → −31.7% |
| Sell 10 over the fund (windows behind); volatility | +3.0% (52%) → **+3.4% (51%)**; 28.1% → 28.4% | +1.7% (55%) → **−1.7% (59%)**; 21.9% → 21.5% | +0.6% (61%) → **+3.2% (63%)**; 33.8% → 32.3% |
| Sell: each held year's largest fall, median; the worst | −17.6% → −18.1%; −36.1% → −33.8% | −12.4% → −12.7%; −35.8% → −34.7% | −25.2% → −23.2%; −50.6% → −47.7% |

**The family check** (top fifth minus bottom fifth within each peer group and month, as section 25; sub-periods
positive of 4), before → after: CN value +0.4% → +0.7% (2 → 2), quality +1.8% → +0.8% (3 → 2), growth 0.0% (2) → gone,
momentum +2.2% → +1.8% (2 → 2), the score +2.0% → +1.7% (3 → 3); US value +2.2% → +0.7% (3 → 2), quality −9.6% →
−9.9% (0 → 0), growth −1.5% (2) → gone, momentum −1.7% → −0.1% (2 → 2), the score −4.1% → −6.0% (1 → 0); HK value
−0.4% → −0.8% (2 → 2), quality −1.2% → −2.1% (2 → 2), growth +5.9% (3) → gone, momentum +7.6% → +9.5% (4 → 3), the
score +5.8% → +3.1% (3 → 3). US quality still runs against its published direction (section 23's reading: today's
listings over a decade led by high-volatility technology); its new part, the 5-year profit growth, had a −8.7% spread
there on its own (section 23's component spreads). No bug was found in the new parts: the average profit takes only
annual reports public by each month end, converted at that month's rate, and the stale-history rule only removes
figures.

**What it says.** The changes moved the history in both directions: the 20 names' lead over the fund fell in CN
(+2.2 → +1.0 points a year) and HK (+6.5 → +3.6), and rose in the US (+1.5 → +2.5, ahead in 59% of windows). In HK the
growth family had the second-largest spread of this history (+5.9%), and its parts now count for less of the score
(revenue and profit growth a half of momentum, the 5-year growth a seventh of quality), which is where HK's lead fell;
momentum, now holding them, has the largest spread (+9.5%). In the US the picks' shortfall against the neutral basket
nearly closed (−1.5 → −0.5) and Sell now trails the fund (−1.7%, behind in 59%), as a Sell rating should, though the
US score's own top-minus-bottom spread is more negative (−6.0%). Hold now matches the fund in CN and HK (+0.5, +0.1)
with less volatility. None of this decides the method (docs/PLAN.md, "How decisions are made"): the change follows the
review's finding and the published recipes, and our 81-108 windows are short against them.

**Limits.** All of sections 23-25's. The average-profit E/P uses total profit over today's market value, so in the
history a month's market value is set against the years before it at their own share counts; its HK coverage is 65%
of the rows, and US 80%, against 95% and 96% live.

Rerun: as section 23 (`frame`, then `run`).

## 27. Stage 17: the buffer and the new Sell (2026-11-15; backtest/qvm.py)

The history run again for stage 17 (docs/PLAN.md, "Lists"): each month's three lists keep the month before's names
within the buffer (lists.buffered: MSCI's and CSI's 20%), Sell is the expensive, low-quality and distressed
(lists.junk) instead of the score's bottom, and a name has one rating (Hold leaves out the Sell names). The rules were
set from the published evidence before this run and nothing was changed after it; the numbers fill the 预期 lines and
decide nothing (AGENTS.md rules 3 and 12). "Before" is stage 16's code on the same frames (it reproduces section 26
exactly); "new Sell, no buffer" is this code with the buffer set to 0, to tell the two changes apart. The score is
stage 16's in all three. The history has no failure logit (no history of liabilities and cash), so its Sell is chosen
on the value and quality families only, the third part at the middle for every stock.

| 12 months from each month end, after costs | CN (510300): before → no buffer → after | US (SPY) | HK (2800) |
|---|---|---|---|
| 20 names over the fund (windows ahead) | +1.0% (48%) → same → **+1.7% (51%)** | +2.5% (59%) → same → **+2.4% (60%)** | +3.6% (61%) → same → **+3.3% (58%)** |
| the picks: 20 names over the neutral basket (ahead) | −2.2% (33%) → **−1.5% (32%)** | −0.5% (49%) → **−0.6% (47%)** | +3.6% (62%) → **+3.3% (63%)** |
| 20 names: worst 12 months (the fund's) | −27.1% → **−24.8%** (−27.3%) | −15.1% → **−18.4%** (−10.6%) | −28.0% → **−29.3%** (−39.6%) |
| Hold 10 over the fund (ahead); volatility (the fund's) | +0.5% (58%) → same → **+0.7% (60%)**; 14.1% → 14.6% (18.9%) | −6.5% (29%) → **−6.6% (30%)**; 14.1% → 14.2% (16.4%) | +0.1% (44%) → **−0.1% (45%)**; 15.0% → 14.5% (21.5%) |
| **Sell 10 over the fund (windows behind)** | +3.4% (51%) → +4.9% (59%) → **+4.0% (57%)** | −1.7% (59%) → +3.1% (45%) → **+5.1% (38%)** | +3.2% (63%) → +10.7% (58%) → **+9.2% (59%)** |
| Sell: 10th / 90th percentile over the fund | −15.4% / +31.5% → **−21.0% / +42.3%** | −18.6% / +13.9% → **−15.7% / +22.7%** | −26.4% / +42.8% → **−31.2% / +65.5%** |
| Sell: volatility (the fund's) | 28.4% → 31.2% → **32.0%** (18.9%) | 21.5% → 23.2% → **23.2%** (16.4%) | 32.3% → 33.1% → **33.5%** (21.5%) |
| Sell: each held year's largest fall, median; the worst | −18.1%; −33.8% → **−20.9%; −39.6%** | −12.7%; −34.7% → **−14.0%; −26.1%** | −23.2%; −47.7% → **−20.8%; −61.1%** |

**The buffer.** It changes the Buy and Hold history little (Buy CN +0.7, US −0.1, HK −0.3 points a year; Hold within
0.2), as it should: it only keeps a name a while longer near its cut. The neutral basket has no score in it and is
unchanged (CN +3.2%, US +3.0%, HK +0.0% over the fund).

**The new Sell.** In this history the expensive, low-quality names beat the fund on average, by more than the score's
bottom did: CN +4.0%, US +5.1%, HK +9.2% a year. In CN and HK they still trailed the fund in most windows (57%, 59%)
with the average lifted by a few large gains (the 90th percentile +42% and +66% over the fund); in the US they were
ahead in 62%. The buffer isn't the cause (without it: +4.9%, +3.1%, +10.7%).

**Why the history can't judge this list.** Three things, each of which flatters exactly this list:
- Survivors only. The frames hold today's listings (CN: Eastmoney drops delisted A-shares; US and HK today's names), so
  every company that went bankrupt, was delisted or taken private for little is missing, and those are
  overwhelmingly expensive, loss-making, highly indebted companies: the Sell list's kind. Shumway ("The delisting bias
  in CRSP data", JF 1997) found US delistings for performance lost about 30% in the delisting month alone, returns
  that survivor-only data never shows. A loss-making name that is still listed today is one that recovered.
- No failure logit. The live Sell's third part, the likeliest to fail (Campbell, Hilscher and Szilagyi 2008), isn't in
  the history; what is left is value and quality, and quality's low-volatility part (a seventh of it) then favours
  the most volatile names in Sell, which are the survivors' biggest rebounds.
- A decade led by expensive growth. US quality ran against its published direction here (−9.9% a year, section 26),
  so in this sample "low quality" earned more; US value's spread was +0.7%.
The published evidence for the rule (Novy-Marx 2013; Asness, Frazzini and Pedersen 2019; Campbell, Hilscher and
Szilagyi 2008) uses CRSP data with the dead companies and their delisting returns, over 40-50 years.

**What the report says.** The Sell 预期 line gives these figures as they are, that trailing isn't falling, that the
history leaves out the dead companies, which are the kind the Sell list picks, so it flatters this list most, and that
it has no failure probability, so its Sell is chosen on value and quality alone. A test with the dead companies would
need a US history that keeps delisted names and their last returns (the SEC frames keep dead filers, but the price
history here has none); none is free for CN or HK.

Rerun: as section 23 (`frame`, then `run`); the "no buffer" column with `buffer = 0.0` in config.toml.

**After stage 17b** (2026-11-22, the main checkout at b9a2da5, frames rebuilt from its data; this run writes the live
`data/history/expect.json`): HK's Hold and Sell drawn from Buy's band, the buffer counted after the sector cap. 20
names over the fund CN +1.7% (51%), US +2.3% (60%), HK +3.2% (60%); the picks over the neutral basket −1.5%, −0.7%,
+3.2%. Hold CN +1.6% (ahead 60%), US −6.9% (28%), HK −1.6% (46%). Sell over the fund CN +4.1% (behind 57%), US +4.0%
(38%), HK +5.8% (66%): HK's Sell, now from the larger names, lags in more windows and by more in the median, with
fewer of the small survivors' rebounds; the caveats above stand. It decides nothing.

**After stage 17d** (2026-11-22, main at f300ed4, frames rebuilt; it writes the live `data/history/expect.json`):
momentum's top fifth isn't rated Sell. Buy and Hold unchanged. Sell over the fund CN +6.6% (behind 60%), US −0.1%
(48%), HK +5.4% (68%), against +4.1%, +4.0% and +5.8% after 17b. The caveats above stand; it decides nothing.

## 28. Stage 14: how long margins, growth and excess returns last (2026-11-14; backtest/persistence.py)

The check behind the research DCF's long-run rules (PLAN.md "Forecast" and "As built", stable period). Published
evidence sets each rule; this measures it in the screening's history tables (today's listings only: survivors, so
persistence above the median and recovery below it are overstated). Section 26 is stage 16's (its own branch).
Margins: US operating margin, CN 扣非 net margin, HK net margin (the CN and HK tables carry no operating profit);
a gap of 3+ points to the company's median of the 5 or 8 years (with or without the year measured); median share kept
h years on (in brackets the slope over the gap's deciles, observations and start years), as measured and net of the
market's drift (the median company's distance from its own median h years on). Growth: the slope, over the deciles'
medians, of the growth above the size fifth's median in year t+h on the past 1 or 3 years' excess. Excess returns:
return on equity against today's stable cost of equity (the yield + Damodaran's mature premium). The last line per
market is what the DCF uses.

```
uv run python -m backtest.persistence

CN margins (扣非 net margin), 5590 companies, years 2009-2025; gap of at least 3%; median kept share (slope over the gap's deciles) [obs, start years]
  as measured
    w=5 with now above  0.88 (0.86) [6984,12]   0.58 (0.68) [6329,11]   0.38 (0.56) [5673,10]   0.24 (0.47) [4933,9]   0.10 (0.42) [4100,8]
    w=5 with now below  0.97 (0.56) [13647,12]   0.92 (0.41) [11772,11]   0.90 (0.31) [9967,10]   0.92 (0.27) [8329,9]   0.93 (0.25) [7061,8]
    w=5 w/o  now above  0.89 (0.88) [8288,11]   0.63 (0.73) [7371,10]   0.44 (0.63) [6474,9]   0.31 (0.54) [5552,8]   0.18 (0.49) [4566,7]
    w=5 w/o  now below  0.98 (0.63) [15867,11]   0.94 (0.49) [13471,10]   0.94 (0.39) [11302,9]   0.95 (0.35) [9342,8]   0.96 (0.33) [7791,7]
    w=8 with now above  0.85 (0.84) [5294,9]   0.52 (0.60) [4620,8]   0.33 (0.48) [4004,7]   0.19 (0.41) [3341,6]   0.09 (0.38) [2549,5]
    w=8 with now below  0.95 (0.59) [11770,9]   0.90 (0.45) [9677,8]   0.86 (0.34) [7864,7]   0.87 (0.30) [6235,6]   0.84 (0.25) [4872,5]
    w=8 w/o  now above  0.86 (0.85) [5197,8]   0.59 (0.66) [4452,7]   0.40 (0.55) [3759,6]   0.32 (0.54) [2998,5]   0.19 (0.52) [2131,4]
    w=8 w/o  now below  0.96 (0.63) [11424,8]   0.92 (0.48) [9288,7]   0.90 (0.38) [7413,6]   0.90 (0.34) [5602,5]   0.86 (0.27) [4133,4]
  net of the market's drift
    w=5 with now above  1.03 (0.93) [6984,12]   0.81 (0.77) [6329,11]   0.67 (0.69) [5673,10]   0.60 (0.63) [4933,9]   0.52 (0.60) [4100,8]
    w=5 with now below  0.79 (0.52) [13647,12]   0.69 (0.36) [11772,11]   0.61 (0.25) [9967,10]   0.58 (0.19) [8329,9]   0.54 (0.16) [7061,8]
    w=5 w/o  now above  1.08 (0.97) [8288,11]   0.92 (0.84) [7371,10]   0.77 (0.78) [6474,9]   0.70 (0.71) [5552,8]   0.64 (0.68) [4566,7]
    w=5 w/o  now below  0.75 (0.58) [15867,11]   0.66 (0.42) [13471,10]   0.61 (0.31) [11302,9]   0.59 (0.27) [9342,8]   0.56 (0.23) [7791,7]
    w=8 with now above  1.06 (0.95) [5294,9]   0.84 (0.73) [4620,8]   0.66 (0.64) [4004,7]   0.62 (0.60) [3341,6]   0.52 (0.57) [2549,5]
    w=8 with now below  0.72 (0.54) [11770,9]   0.63 (0.40) [9677,8]   0.56 (0.27) [7864,7]   0.52 (0.23) [6235,6]   0.50 (0.18) [4872,5]
    w=8 w/o  now above  1.13 (0.98) [5197,8]   0.93 (0.81) [4452,7]   0.79 (0.70) [3759,6]   0.74 (0.71) [2998,5]   0.65 (0.71) [2131,4]
    w=8 w/o  now below  0.69 (0.58) [11424,8]   0.62 (0.41) [9288,7]   0.56 (0.32) [7413,6]   0.54 (0.27) [5602,5]   0.50 (0.20) [4133,4]

CN revenue growth: excess over the size fifth's median kept in year t+h (slope over deciles) [obs]
  past 1y excess: h1 0.25 [60944]  h2 0.08 [55490]  h3 0.08 [50222]  h4 0.09 [45146]  h5 0.05 [40212]
  past 3y excess: h1 0.23 [51833]  h2 0.13 [46501]  h3 0.11 [41285]  h4 0.09 [36257]  h5 0.05 [31382]

CN return on equity above today's stable cost of equity 5.8%: share above h years on (all firm-years: 65% above)
  5 of 5 years above: h1 0.84 [20116]  h2 0.75 [18546]  h3 0.69 [16718]  h4 0.64 [14676]  h5 0.59 [12497]
  4 of 5 years above: h1 0.53 [7293]  h2 0.51 [6470]  h3 0.49 [5533]  h4 0.48 [4601]  h5 0.46 [3889]
  3 of 5 years above: h1 0.40 [5804]  h2 0.42 [4990]  h3 0.42 [4214]  h4 0.41 [3645]  h5 0.41 [3093]
  0-2 of 5 years above: h1 0.23 [14554]  h2 0.28 [12363]  h3 0.30 [10615]  h4 0.32 [9050]  h5 0.33 [7686]
  5 of 5, median excess under 10%: h1 0.81 [10060]  h2 0.71 [9088]  h3 0.65 [8118]  h4 0.60 [7140]  h5 0.56 [6106]
  5 of 5, median excess over 10%: h1 0.88 [10056]  h2 0.78 [9458]  h3 0.72 [8600]  h4 0.67 [7536]  h5 0.63 [6391]
  5 of 5, share of the excess kept, net of drift: h1 0.83 [19523]  h2 0.74 [18015]  h3 0.68 [16238]  h4 0.65 [14232]  h5 0.63 [12109]

CN used: margin gap kept a year above 0.916 below 0.850 (5 years: 0.64 / 0.44); growth shares after one year's excess [0.249, 0.082, 0.081, 0.081, 0.053], after three years' [0.226, 0.131, 0.114, 0.092, 0.054]; excess return kept a year 0.911 (year 11: 0.36, year 25: 0.10)

US margins (operating margin), 1150 companies, years 2015-2025; gap of at least 3%; median kept share (slope over the gap's deciles) [obs, start years]
  as measured
    w=5 with now above  1.00 (1.01) [1010,6]   0.89 (0.91) [790,5]   0.72 (0.78) [594,4]   0.80 (1.06) [397,3]   1.19 (1.21) [200,2]
    w=5 with now below  0.44 (0.21) [710,6]   0.19 (0.04) [595,5]   0.03 (-0.02) [481,4]   0.04 (-0.03) [361,3]   0.08 (-0.02) [258,2]
    w=5 w/o  now above  1.01 (1.04) [1089,5]   0.94 (1.00) [813,4]   0.83 (0.90) [561,3]   0.91 (0.91) [328,2]   1.16 (1.12) [120,1]
    w=5 w/o  now below  0.51 (0.29) [726,5]   0.24 (0.11) [586,4]   0.05 (0.02) [444,3]   0.02 (0.02) [287,2]   0.03 (-0.02) [160,1]
    w=8 with now above  0.96 (1.00) [560,3]   0.90 (0.82) [337,2]   0.72 (0.61) [145,1]        -              -      
    w=8 with now below  0.59 (0.25) [346,3]   0.31 (0.13) [227,2]   0.13 (0.04) [104,1]        -              -      
    w=8 w/o  now above  1.04 (1.02) [401,2]   1.04 (0.91) [170,1]        -              -              -      
    w=8 w/o  now below  0.64 (0.53) [241,2]   0.42 (0.57) [115,1]        -              -              -      
  net of the market's drift
    w=5 with now above  0.88 (0.95) [1010,6]   0.68 (0.83) [790,5]   0.51 (0.67) [594,4]   0.57 (0.95) [397,3]   0.91 (1.08) [200,2]
    w=5 with now below  0.58 (0.24) [710,6]   0.31 (0.07) [595,5]   0.19 (0.01) [481,4]   0.19 (0.00) [361,3]   0.27 (0.02) [258,2]
    w=5 w/o  now above  0.86 (0.97) [1089,5]   0.72 (0.92) [813,4]   0.61 (0.80) [561,3]   0.70 (0.80) [328,2]   0.86 (0.99) [120,1]
    w=5 w/o  now below  0.70 (0.33) [726,5]   0.40 (0.16) [586,4]   0.21 (0.07) [444,3]   0.16 (0.05) [287,2]   0.25 (0.02) [160,1]
    w=8 with now above  0.79 (0.92) [560,3]   0.68 (0.74) [337,2]   0.54 (0.50) [145,1]        -              -      
    w=8 with now below  0.82 (0.31) [346,3]   0.54 (0.20) [227,2]   0.35 (0.11) [104,1]        -              -      
    w=8 w/o  now above  0.82 (0.95) [401,2]   0.81 (0.82) [170,1]        -              -              -      
    w=8 w/o  now below  0.90 (0.60) [241,2]   0.63 (0.66) [115,1]        -              -              -      

US revenue growth: excess over the size fifth's median kept in year t+h (slope over deciles) [obs]
  past 1y excess: h1 0.30 [7257]  h2 0.06 [6288]  h3 0.10 [5378]  h4 0.20 [4533]  h5 0.15 [3749]
  past 3y excess: h1 0.21 [5534]  h2 0.16 [4632]  h3 0.25 [3810]  h4 0.20 [2977]  h5 0.14 [2177]

US return on equity above today's stable cost of equity 9.3%: share above h years on (all firm-years: 61% above)
  5 of 5 years above: h1 0.91 [1681]  h2 0.91 [1383]  h3 0.89 [1091]  h4 0.88 [796]  h5 0.87 [525]
  4 of 5 years above: h1 0.77 [847]  h2 0.76 [686]  h3 0.75 [539]  h4 0.73 [405]  h5 0.75 [255]
  3 of 5 years above: h1 0.64 [667]  h2 0.66 [546]  h3 0.67 [416]  h4 0.69 [299]  h5 0.69 [189]
  0-2 of 5 years above: h1 0.34 [1799]  h2 0.42 [1451]  h3 0.44 [1129]  h4 0.45 [833]  h5 0.48 [545]
  5 of 5, median excess under 13%: h1 0.87 [845]  h2 0.87 [706]  h3 0.83 [572]  h4 0.82 [424]  h5 0.82 [280]
  5 of 5, median excess over 13%: h1 0.95 [836]  h2 0.95 [677]  h3 0.95 [519]  h4 0.94 [372]  h5 0.93 [245]
  5 of 5, share of the excess kept, net of drift: h1 0.92 [1627]  h2 0.87 [1339]  h3 0.87 [1054]  h4 0.82 [769]  h5 0.79 [507]

US used: margin gap kept a year above 0.848 below 0.594 (5 years: 0.44 / 0.07); growth shares after one year's excess [0.304, 0.128, 0.128, 0.128, 0.128], after three years' [0.212, 0.202, 0.202, 0.202, 0.144]; excess return kept a year 0.954 (year 11: 0.60, year 25: 0.31)

HK margins (net margin), 2945 companies, years 2015-2025; gap of at least 3%; median kept share (slope over the gap's deciles) [obs, start years]
  as measured
    w=5 with now above  0.69 (0.64) [2562,6]   0.41 (0.52) [2027,5]   0.20 (0.50) [1517,4]   0.07 (0.38) [1118,3]   0.10 (0.61) [646,2]
    w=5 with now below  0.94 (0.77) [4810,6]   0.87 (0.62) [4018,5]   0.89 (0.54) [3183,4]   0.93 (0.56) [2280,3]   0.98 (0.63) [1524,2]
    w=5 w/o  now above  0.75 (0.72) [2690,5]   0.47 (0.52) [2044,4]   0.35 (0.50) [1444,3]   0.17 (0.41) [961,2]   0.28 (0.61) [394,1]
    w=5 w/o  now below  0.94 (0.83) [4958,5]   0.91 (0.77) [3917,4]   0.91 (0.62) [2886,3]   0.97 (0.63) [1798,2]   0.83 (0.62) [904,1]
    w=8 with now above  0.72 (0.54) [1240,3]   0.46 (0.34) [780,2]   0.40 (0.20) [354,1]        -              -      
    w=8 with now below  0.97 (0.85) [2789,3]   0.93 (0.74) [1805,2]   0.86 (0.62) [864,1]        -              -      
    w=8 w/o  now above  0.84 (0.68) [896,2]   0.66 (0.62) [419,1]        -              -              -      
    w=8 w/o  now below  0.99 (0.92) [1907,2]   0.95 (0.83) [895,1]        -              -              -      
  net of the market's drift
    w=5 with now above  0.81 (0.66) [2562,6]   0.62 (0.56) [2027,5]   0.53 (0.57) [1517,4]   0.44 (0.45) [1118,3]   0.56 (0.68) [646,2]
    w=5 with now below  0.79 (0.75) [4810,6]   0.66 (0.58) [4018,5]   0.59 (0.49) [3183,4]   0.57 (0.50) [2280,3]   0.57 (0.57) [1524,2]
    w=5 w/o  now above  0.97 (0.77) [2690,5]   0.76 (0.59) [2044,4]   0.69 (0.57) [1444,3]   0.57 (0.48) [961,2]   0.68 (0.68) [394,1]
    w=5 w/o  now below  0.72 (0.78) [4958,5]   0.64 (0.71) [3917,4]   0.61 (0.56) [2886,3]   0.60 (0.57) [1798,2]   0.54 (0.57) [904,1]
    w=8 with now above  0.96 (0.59) [1240,3]   0.79 (0.39) [780,2]   0.71 (0.26) [354,1]        -              -      
    w=8 with now below  0.73 (0.81) [2789,3]   0.65 (0.70) [1805,2]   0.59 (0.57) [864,1]        -              -      
    w=8 w/o  now above  1.06 (0.74) [896,2]   0.89 (0.68) [419,1]        -              -              -      
    w=8 w/o  now below  0.73 (0.87) [1907,2]   0.68 (0.79) [895,1]        -              -              -      

HK revenue growth: excess over the size fifth's median kept in year t+h (slope over deciles) [obs]
  past 1y excess: h1 0.20 [18639]  h2 0.06 [16099]  h3 0.09 [13677]  h4 0.06 [11421]  h5 0.02 [9321]
  past 3y excess: h1 0.14 [14611]  h2 0.08 [12131]  h3 0.06 [9853]  h4 0.04 [7685]  h5 0.02 [5579]

HK return on equity above today's stable cost of equity 8.2%: share above h years on (all firm-years: 42% above)
  5 of 5 years above: h1 0.75 [2243]  h2 0.64 [1946]  h3 0.56 [1604]  h4 0.52 [1223]  h5 0.49 [807]
  4 of 5 years above: h1 0.44 [1567]  h2 0.39 [1307]  h3 0.36 [1062]  h4 0.33 [787]  h5 0.30 [522]
  3 of 5 years above: h1 0.33 [1688]  h2 0.31 [1417]  h3 0.27 [1119]  h4 0.26 [832]  h5 0.29 [540]
  0-2 of 5 years above: h1 0.16 [8607]  h2 0.19 [6802]  h3 0.19 [5132]  h4 0.21 [3609]  h5 0.21 [2254]
  5 of 5, median excess under 10%: h1 0.76 [1122]  h2 0.66 [956]  h3 0.59 [770]  h4 0.55 [579]  h5 0.51 [383]
  5 of 5, median excess over 10%: h1 0.75 [1121]  h2 0.62 [990]  h3 0.53 [834]  h4 0.50 [644]  h5 0.48 [424]
  5 of 5, share of the excess kept, net of drift: h1 0.82 [2136]  h2 0.64 [1862]  h3 0.59 [1541]  h4 0.54 [1178]  h5 0.52 [776]

HK used: margin gap kept a year above 0.884 below 0.850 (5 years: 0.54 / 0.44); growth shares after one year's excess [0.2, 0.075, 0.075, 0.063, 0.015], after three years' [0.145, 0.082, 0.06, 0.037, 0.017]; excess return kept a year 0.878 (year 11: 0.24, year 25: 0.04)
```

## 29. Stage 26: a margin gap that has lasted (2026-11-23; backtest/persistence.py)

The question (the review's F4; stage 14 asked it of growth): does a margin gap to the company's median that has lasted 3
years keep a larger share 3 years on than a gap that opened in the last year? Stage 14's method: gaps of 3 points or
more, the median share kept, net of the market's drift. Two gap definitions: to the 5 years' median before the year
(stage 14's rate) and to the 8-year median ending with it (the forecast's anchor; the US and HK tables have one start
year for it at this horizon). Intervals are 90%, resampling companies. CN and HK are today's listings only (survivors).
The US reads SEC's frames: net margin, dead filers kept, the 1,100 largest filers by revenue each year.

| Market, side | Lasting [gaps, start years] | New [gaps] | Difference, 5 years before (90%) | Difference, 8-year median (90%) | Kept a year, before → after |
|---|---|---|---|---|---|
| CN above | 0.73 [1,270, 9] | 0.79 [3,153] | -0.06 (-0.12, +0.03) | +0.03 (-0.06, +0.15) | 0.916 (unchanged) |
| CN below | 0.69 [2,636, 9] | 0.53 [5,066] | +0.16 (+0.11, +0.22) | +0.23 (+0.16, +0.28) | 0.850 → 0.913 |
| US above (frames) | 0.77 [207, 9] | 0.42 [1,006] | +0.36 (+0.23, +0.51) | +0.47 (+0.24, +0.63) | 0.838 → 0.973 |
| US below (frames) | 0.53 [167, 9] | 0.21 [866] | +0.32 (+0.17, +0.47) | +0.36 (+0.20, +0.52) | 0.603 → 0.692 |
| US above (operating margin) | 0.99 [86, 3] | 0.57 [289] | +0.42 (+0.21, +0.65) | +0.46 (-0.08, +0.85), 1 start year | not used |
| US below (operating margin) | 0.46 [64, 3] | 0.19 [262] | +0.27 (-0.15, +0.55) | too few | not used |
| HK above | 0.89 [214, 3] | 0.57 [804] | +0.32 (+0.18, +0.45) | -0.07 (-0.52, +0.25), 1 start year | 0.884 (unchanged) |
| HK below | 0.75 [751, 3] | 0.48 [1,188] | +0.27 (+0.15, +0.39) | +0.34 (+0.16, +0.51), 1 start year | 0.850 → 0.886 |

Reading: a side changes when both intervals are above zero: CN below, US above and below, HK below. CN above and HK
above keep stage 14's rate. The annual rate fits the median share kept at each horizon with 3 start years and 30 gaps,
on the 8-year median (CN and US horizons 1-7); HK's tables allow that median under 3 horizons, so HK below reads the 5
years before, horizons 1-3. Limits: survivors in CN and HK; net rather than operating margin in the US; HK's rate
extrapolated from 3 years; one rate per market and side, though a gap's size changes the share kept (gaps of 10 points
or more keep less in the US and CN, more in HK).

    uv run python -m backtest.persistence [cn|us|hk]

## 30. Stage 27: a survivor-free history (2026-11-28; backtest/dead.py, backtest/qvm.py)

The method review of 2026-11-23 (F6) read three results of the history as what a survivor-only history produces: the
score's picks no better than a sector-matched basket in CN and the US, US quality against its published direction,
and Sell beating the index fund in CN and HK. This stage puts back the names the free sources keep (PLAN.md "Data
sources", "Delisted names"), changes nothing in the score or the lists, and reruns the history. "Before" is the same
code with `SURVIVORS_ONLY=1` on the same day's data (2026-11-28). The inputs moved since stage 17d's run of 2026-11-22
(CN Hold +1.6% then, +2.2% today; HK's 20 names +3.2% then, +2.6% today), so the before is today's.

What enters:
- CN: the A-shares that left from 2018-12 (Baostock: 244, 241 of them traded after 2019-01), with their daily prices and their quarterly results by
  publication date; 71 of them reach within 80% of the 800th market value on some month end, and 49 of those enter
  a month's 800 (962 name-months, 1.3% of the rows). Into the lists: Buy 11 of 1,860 name-months (中航机电, 退市易见,
  中航产融, 海通证券: two mergers, a fraud delisting, a voluntary delisting), Hold 14 (海通证券), Sell 1 (中潜退).
- HK: the names Eastmoney's list and results keep and Tencent prices, that stopped trading before Yahoo's last month (192: 13 in 2023, 39 in 2024, 79 in
  2025, 61 in 2026; the 52 that last traded from 2026-03 include suspensions);
  31 enter (1,006 name-months, 2.2%). Buy 7 name-months (东风集团, 海通证券), Hold 34 (恒生银行, 天瑞水泥, 九台农商
  and the same), Sell 8 (嘉文世纪, 中国恒大). Most are privatisations and mergers, settled at their last price.
- US: none can be priced. The SEC frames' large filers (revenue $1bn+) that stopped filing, classified from their
  filing lists, give the yearly rate of bankruptcy within 12 months of a month end (2018-01..2023-12, by the filer's
  last published year): 1.81% for those with a loss or negative equity (453 of 25,039 filer-months), 0.066% for the
  rest (57 of 85,890); takeovers 3.1% and 2.3%. Each list's share of loss-making or negative-equity names sets its
  rate, and that share of the money earns Shumway's delisting return (−30% NYSE/AMEX, 1997; −55% Nasdaq, Shumway and
  Warther 1999; and a total loss) instead of the list's.

| 12 months from each month end, after costs | CN (510300): before → after | HK (2800): before → after | US (SPY): survivors → bankruptcies put back (Nasdaq; total loss) |
|---|---|---|---|
| 20 names over the fund (windows ahead) | +1.7% (51%) → **+1.4% (48%)** | +2.6% (57%) → **+3.3% (60%)** | +2.2% (59%) → **+2.1%**; +2.1% |
| the neutral basket over the fund | +3.2% → **+2.9%** | −0.1% → **+0.0%** | +3.0% (not corrected) |
| the picks: 20 names over the basket (ahead) | −1.5% (28%) → **−1.5% (31%)** | +2.7% (62%) → **+3.3% (63%)** | −0.8% (46%) |
| Hold 10 over the fund (ahead) | +2.2% (63%) → **+1.5% (64%)** | −1.6% (46%) → **−1.7% (44%)** | −6.9% (27%) → **−6.9%**; −7.0% |
| **Sell 10 over the fund (windows behind)** | +6.7% (60%) → **+7.7% (58%)** | +6.4% (62%) → **+6.0% (63%)** | +0.8% (47%) → **+0.3%**; +0.0% |
| Sell: 10th / 90th percentile over the fund | −19.7% / +45.4% → −19.4% / +45.4% | −23.5% / +56.0% → −22.1% / +52.3% | −19.8% / +19.0% |
| families' top fifth − bottom fifth: value, quality, momentum | +0.7, +0.8, +1.9 → +0.3, +1.1, +2.1 | −1.2, −1.6, +9.3 → −1.5, −1.6, +8.9 | +0.7, −9.9, −0.1 (not corrected) |

**What it says.**
- The dead names change the history little, because the score's field is the 800 largest (CN, US) and the liquid
  half (HK): large companies rarely fail. In CN 1.3% of the rows are delisted names, in HK 2.2%; US bankruptcies among
  $1bn+ filers run at 0.07-1.8% a year.
- The basket's lead shrinks a little in CN (+3.2% → +2.9%), as F6 expected, but the picks stay behind it (−1.5%): in CN
  the score still doesn't pick within sectors in this history; the 20 names' lead over the fund comes from the places
  and equal amounts. In HK the picks lead the basket by more (+3.3%). The US picks stay −0.8% behind it.
- Sell still beats the fund in CN (+7.7%, behind in 58% of the windows) and HK (+6.0%, 63%), and the US Sell's small
  lead goes to about zero (+0.3%; +0.0% if every bankrupt name lost everything). Survivorship was not why CN and HK's Sell beat the fund:
  the delisted names that reached the 800 were mostly merged or restructured large companies, and few looked expensive
  and weak when they entered. US quality still runs against its published direction (−9.9 points a year).
- The history decides nothing (PLAN.md "How decisions are made"); these numbers fill the 预期 lines, which now say what
  each market's history holds. The two results that stand after the dead names are put back, Sell beating the fund in
  CN and HK and US quality's sign, go to an evidence review of each market's published work (docs/archive/STATUS-2026-11.md, stage 27).

Limits: CN's delisted names have no 扣非 profit (their 扣非 E/P is at the middle) and Baostock's own P/E and P/B (the
snapshot's check against Eastmoney's skips them); their net profit includes minority interests and may be restated
(not documented); Baostock gives 主营收入 only half-yearly, so Q1 and Q3 revenue is net
profit over net margin (over 主营收入 where both exist: median 1.00, 90th percentile 1.05). HK's earlier delistings (2016-2022) are
not in any free source found. A delisted name stays flat after its last trading day (the convention for every
stopped stock; CN's last days are its 退市整理期 prices, HK's privatisations settle near the offer, but a suspended
HK name whose listing is later cancelled, 中国恒大, loses what is left, which flat leaves out). HK monthly returns come
from Tencent's raw and back-adjusted closes on each name's whole series (a month's return is the adjusted move over
the share scale times the month before's close; the scale from the recent months' adjusted over raw moves), checked
against Yahoo on live names (12-month returns within 0.1-1 point a year on 0700, 0941, 1398). The US correction is
an estimate, not a bound: only the delisting return is bounded (the total loss); the frequency isn't, as an
expensive, low-quality Sell list may fail more often than its loss-making share says, and the 237 filers that ended
otherwise (some in distress) are left out; no dead US name is ranked into a list, and takeovers' premiums are left out.

Rerun: `uv run --group backtest python -m backtest.dead cn-prices`, `cn-annual`, `cn-results` (Baostock, ~1 hour at
two sessions), `uv run python -m backtest.dead hk-prices` (~10 min) and `us-filers` (~3 min); then for each market
`backtest.run build`, `backtest.qvm frame`, `backtest.qvm run` (the US: `frame` and `run`). `SURVIVORS_ONLY=1` gives
the before.

**Carried from stages 25 and 26** (measured, written in docs/archive/STATUS-2026-11.md):
- Stage 25's comparable windows (fade.revenue_table via fade.cn_dead): CN failed windows 0.01% → 2.39% (122 companies);
  the 50%+ growth band 0% → 5.6%, its mean 10-year revenue multiple 4.88 → 4.64; the smallest size fifth fails 3.2%,
  the largest 1.4%. The path mean's lift over one path on the other DCF types: on the same 11 cached companies median
  +10.6% → +9.8%; 茅台 +19.6% → +18.7%, 中国神华 +22.6% → +21.0%, 五粮液 +16.6% → +15.4%, 恒瑞 +10.6% → +9.8%.
- Stage 26's lasting margin gaps in CN with the delisted names: the sides hold (below lasting 0.69 vs new 0.54 at 3
  years, interval +0.09 to +0.20 and +0.16 to +0.28 on the two definitions; above's still spans zero); the rates move
  by under 0.01 (stage 14's above 0.916 → 0.909, below 0.850 → 0.854; lasting below 0.913 → 0.914).

## 31. Stage 28: E/P on the scaled average profit (2026-11-28; backtest/qvm.py)
The history rerun on stage 27's frames (delisted CN and HK names in, the US bankruptcies put back analytically) after
stage 28's change to the value family's E/P on the long-run profit: the 8-year average ROA × the latest fiscal year's
total assets over today's market value (Damodaran's scaled average), in place of the average of the yearly amounts.
The history has no EBIT/EV (Yahoo keeps no history of it), so stage 28's EBIT change doesn't enter it, nor does the
live tracker's. Same data, same day; before = stage 27's figures (section 30).

| | CN before → after | US | HK |
|---|---|---|---|
| 20 names over the fund, a year (share of windows ahead) | +1.4% (48%) → +0.6% (37%) | +2.2% (59%) → +1.9% (56%) | +3.3% (60%) → +2.6% (56%) |
| 10 highest scores | −2.2% → −2.3% | +2.4% → +2.5% | +3.4% → +2.9% |
| 5 highest scores | −6.2% → −5.7% | +1.5% → +2.9% | +3.2% → +1.6% |
| the picks over the sector-matched basket | −1.5% → −2.2% | −0.8% → −1.0% | +3.3% → +2.6% |
| Hold over the fund | +1.5% → +1.4% | −6.9% → −6.1% | −1.7% → −1.9% |
| Sell over the fund (trailing is right) | +7.7% → +8.6% | +0.8% → +0.8% | +6.0% → +5.7% |
| value family, top fifth minus bottom fifth | +0.34 → +0.18 points | +0.69 → +0.17 | −1.49 → −1.92 |

The other families are unchanged (they don't read ep8); ep8's coverage in the frames is CN 99%, US 79%, HK 64% of rows.
Every change is within the noise of 81-108 overlapping windows (a 20-name list's yearly excess has a spread near
10 points; section 21). The change isn't kept or dropped on these numbers (PLAN.md rule 12): it fixes a measurement
error the method review named (F7: old profit set against today's larger company) with a published form, and the
history neither confirms nor refutes it. The 预期 lines read the after figures.

## 32. Stage 29: CN Sell on E/P and abnormal turnover (2026-11-29; backtest/turn.py, backtest/qvm.py)
(E/P among the peers; section 34 replaces it with E/P across the market, and has the current figures.)

The CN history rerun on stage 27's frames after stage 29's change to CN's Sell measure: the mean of E/P's percentile
among the peers (the score's own p_ep, 扣非 TTM) and 1 − abnormal turnover's percentile among the scored market, with
no quality family and no failure logit (PLAN.md "Lists", Sell, CN). Abnormal turnover is the last 30 days' average
daily share turnover over the last 365 days', from Baostock's daily `turn` (the day's volume over that day's tradable
shares) for the 1,822 names the frames score, listed and delisted, 2017-12 to 2026-11-27 (data/backtest/cn_turn.csv.gz,
3.56 million rows, 39 MB); present on 99.9% of the frames' rows. The frames' scores are unchanged (the largest
difference from stage 28's frame is 0). Same data, same day; before = stage 28's figures (section 31). US and HK
aren't rerun: nothing they read changed.

| CN | before (section 31) | after |
|---|---|---|
| Sell over the fund, a year (trailing is right) | +8.6% | +3.0% |
| windows with Sell ahead of the fund | 47% | 49% |
| Sell's 10th / 90th percentile over the fund | −18.3 / +45.4 | −17.9 / +31.8 |
| Sell's own mean 12-month return (fund +6.6%) | +15.2% | +9.6% |
| Sell's volatility (fund 18.9%) | 30.4% | 25.0% |
| Sell's largest fall, overlapping portfolio (fund −36.5%) | −50.3% | −44.9% |
| Hold over the fund | +1.35% | +1.30% |
| 20 names over the fund | +0.6% (37%) | +0.6% (37%) |

Hold moves only because it leaves out the Sell names; Buy and the families' spreads don't change. Sell still leads the
fund on average here, within the noise (its mean about 0.4 standard errors from zero by the review's rough count,
~7.7 independent years and a 10th-90th spread near 50 points). Not kept or dropped on these numbers (PLAN.md rule 12):
the rule follows the A-share research (Liu, Stambaugh and Yuan 2019; Li, Liu, Liu and Wei 2024), and the 预期 line
reads the after figures.

The turnover's base, checked on the same table (`backtest.turn check`): at each of the 93 month ends, abnormal
turnover on Baostock's `turn` against the same ratio on volume alone (one share count over the year). Among each
month's 400 largest their rank correlation is 0.90 on average (0.80-0.98); 17% of names differ by more than 10%; the
two Sell lists share 8.6 of 10 names on average (6 at the least). A lock-up's expiry or a placement within the year
moves the volume's ratio and not the share turnover's, so the live build divides each day's volume by that day's
tradable shares (Eastmoney's FREE_SHARES_A, equal to Baostock's base within 0.04% on 1,773 names on 2026-11-27).

  uv run --group backtest python -m backtest.turn fetch   # Baostock's daily turn for the frames' names (~30 min)
  uv run python -m backtest.turn check                    # the turnover's base: turn against volume
  uv run python -m backtest.qvm frame cn && uv run python -m backtest.qvm run cn

## 33. Stage 30: quality ingredients with a published premium (2026-11-29; backtest/published.py, backtest/qvm.py)
Two parts. (a) The US measurement check before the change, against the published factors. (b) The change in every
market and the history rerun. Neither decides anything (PLAN.md rule 12): the change follows the replication
literature (Hsu, Kalesnik and Kose 2019; Jensen, Kelly and Pedersen 2023; Hou, Mo, Xue and Zhang 2020; docs/reviews/
REVIEW-2026-11-28-sell-quality.md part 3). It was written into PLAN.md before either run.

**(a) The US quality components beside AQR's QMJ and French's RMW.** Each component's top fifth minus bottom fifth on
the next month's return. A month-end portfolio earns the following month. The fifths are taken over the history
frame's percentiles, which are already within each peer group. Equal weights and value weights (the month end's
market value). All names, and those headquartered in the United States, which drops most foreign filers. The months
run 2018-02 to 2026-09 (104; the 8-year ROA and margin stability 90, the 5-year growth 78). The published series are
for the same months: AQR's "Quality Minus Junk: Factors, Monthly" (USA, file of 2026-11-27) and French's RMW (5
factors 2x3, CRSP 202609), downloaded by hand with your OK of 2026-11-29 (data/backtest/published/). The components
that left are from stage 29's frame and the new ones from stage 30's. "A year" is 12 × the monthly mean, and the
sub-periods are means a year.

| all names | weights | a year | corr QMJ | corr RMW | QMJ's sign | 2019-20 | 2021-22 | 2023 | 2024-26 |
|---|---|---|---|---|---|---|---|---|---|
| gross profit ÷ assets | equal | +0.6% | 0.24 | 0.13 | 54% | +0.9 | +0.4 | −2.9 | −2.1 |
| | value | +10.4% | 0.04 | 0.08 | 50% | +14.7 | +7.8 | +9.9 | +7.5 |
| cash backing | equal | +0.5% | −0.32 | −0.27 | 40% | +4.3 | −2.2 | +7.1 | −3.9 |
| | value | −0.1% | −0.23 | −0.32 | 46% | +7.6 | −8.7 | +12.3 | −6.5 |
| 8-year ROA | equal | −6.5% | 0.51 | 0.30 | 69% | −4.6 | −0.1 | −8.4 | −11.7 |
| | value | +4.6% | 0.20 | 0.24 | 61% | +13.6 | +8.7 | +3.5 | −3.6 |
| low volatility | equal | −12.6% | 0.70 | 0.42 | 77% | −20.0 | −2.5 | −29.6 | −14.4 |
| | value | −7.3% | 0.76 | 0.54 | 73% | −0.6 | +11.8 | −32.2 | −23.1 |
| *out:* debt ÷ assets | equal | −2.6% | −0.10 | −0.13 | 59% | −1.6 | −3.1 | −2.5 | −4.1 |
| | value | −3.9% | −0.21 | −0.26 | 46% | −17.4 | −6.7 | +1.1 | +6.9 |
| *out:* margin stability | equal | −7.2% | 0.46 | 0.31 | 61% | +1.3 | −2.2 | −15.5 | −13.1 |
| | value | −6.5% | 0.50 | 0.49 | 62% | +7.0 | +9.8 | −2.5 | −28.5 |
| *out:* 5-year profit growth | equal | −6.5% | 0.05 | 0.08 | 49% | −37.3 | −4.7 | +2.9 | −2.8 |
| | value | −2.5% | −0.15 | −0.08 | 50% | −29.3 | −9.7 | +10.4 | +5.2 |
| *in:* net share issuance | equal | +0.9% | 0.51 | 0.49 | 59% | −5.2 | +10.5 | −12.6 | +3.3 |
| | value | +4.0% | 0.37 | 0.30 | 64% | +2.7 | +17.5 | −19.3 | +4.8 |
| quality, stage 29 (7 parts) | equal | −7.4% | 0.52 | 0.28 | 64% | −8.2 | −5.8 | −10.9 | −13.0 |
| | value | −0.9% | 0.31 | 0.25 | 51% | +4.1 | −2.8 | +3.2 | −7.2 |
| quality, stage 30 (5 parts) | equal | −6.2% | 0.67 | 0.37 | 69% | −11.4 | +2.3 | −18.5 | −9.2 |
| | value | +4.4% | 0.63 | 0.46 | 65% | +9.8 | +10.3 | −7.0 | −4.4 |
| US-headquartered: quality, stage 29 | equal / value | −7.0% / −1.0% | 0.53 / 0.34 | 0.28 / 0.31 | | | −6.2 / −2.0 | | |
| US-headquartered: quality, stage 30 | equal / value | −5.8% / +3.5% | 0.69 / 0.64 | 0.40 / 0.50 | | | +4.6 / +11.6 | | |
| AQR QMJ (US) | | +1.0% | 1 | 0.74 | 100% | −7.6 | +19.7 | −3.5 | −8.2 |
| French RMW | | +1.9% | 0.74 | 1 | 75% | +0.5 | +15.7 | +4.1 | −6.6 |

What it says:
- The published factor was weak over these months: QMJ earned +1.0% a year and RMW +1.9%. Its one strong stretch is
  2021-22 (+19.7%, +15.7%).
- The measurement tracks it month by month. Low volatility (0.70-0.76), the 8-year ROA and margin stability (0.2-0.5)
  and net issuance (0.37-0.51) move with QMJ. Our level is lower than QMJ's: QMJ is size-neutral and long-short over
  the whole CRSP market, ours is fifths of the 800 largest within sectors.
- Three components ran against QMJ in 2021-22 under both weightings: cash backing, debt and the 5-year growth. Debt
  and the growth leave in this stage.
- Cash backing was traced for a fault and none was found: the sign is right (operating cash flow above profit reads
  well), the figures come only from filings made by each month end, and the live build computes it the same way.
  The gap is in the definition. Net profit minus operating cash flow counts stock compensation and write-downs as
  negative accruals. QMJ's accruals are the balance-sheet ones (the working-capital change less depreciation), which
  don't. On 2021-12, 32% of cash backing's top fifth were loss-makers against 10% of the market: Snowflake's +78% of
  revenue, Bristol-Myers' acquired-research charge, and software companies paying in stock. In 2022 these led the
  fall. Cash backing is kept, as the item says; this is a finding, not a fault.
- Equal weights reward small names over this decade's junk runs: most components are lower equal-weighted than
  value-weighted. Headquarters barely matters: the US-headquartered rows are within a point or two of all names.

**(b) The history rerun after the change** (the frames rebuilt with net issuance and the five-part family; same
data; before = stage 29's expect.json, CN from section 32, the US and HK from section 31). Issuance is present on 100%
of CN's frame rows (every scored A-share has listed a year), 98% of the US's and 62% of HK's (2016: none, the first
year without a year-earlier report; from 2018 61-70%: an EPS whose rounding can move the count by more than 1% leaves
it out).

| 12 months from each month end, after costs | CN (510300) before → after | US (SPY) | HK (2800) |
|---|---|---|---|
| windows | 81 | 93 | 108 |
| 20 names over the fund (windows ahead) | +0.6% (37%) → **+3.5% (70%)** | +1.9% (56%) → **+3.8% (55%)** | +2.6% (56%) → **+3.6% (60%)** |
| 10th / 90th percentile over the fund | −9.5 / +8.9 → −7.4 / +14.0 | −9.1 / +13.5 → −9.6 / +18.4 | −10.2 / +15.5 → −10.2 / +20.1 |
| largest fall, overlapping portfolio | −33.8% → −19.9% | −24.2% → −25.0% | −38.2% → −33.8% |
| by sub-period: 2019-20 / 2021-22 / 2023 / 2024-26 | −3.7 / +2.8 / −2.5 / +5.0 → −1.1 / +7.8 / +4.7 / +3.1 | +0.5 / −0.4 / +7.4 / +7.4 → −0.7 / +2.0 / +6.5 / +13.9 | +6.8 / +4.2 / +10.9 / −0.5 → +9.4 / +6.2 / +12.2 / −1.0 |
| each held year's largest fall: median; worst | −10.9 / −29.3 → −10.2 / −25.6 | −8.3 / −28.7 → −8.9 / −27.5 | −11.5 / −31.6 → −12.0 / −27.2 |
| the picks: 20 names over the neutral basket (ahead) | −2.2% (30%) → +0.6% (58%) | −1.0% (42%) → +0.9% (39%) | +2.6% (59%) → +3.6% (71%) |
| Hold 10 over the fund (ahead); volatility | +1.3% (58%) → +0.1% (58%); 13.5% → 13.6% | −6.1% (30%) → −5.6% (35%); 14.0% → 14.2% | −1.9% (43%) → −2.9% (40%); 15.3% → 16.6% |
| Sell 10 over the fund (ahead); volatility | +3.0% (49%), unchanged: CN Sell reads no quality | +0.8% (53%) → **−5.2% (32%)**; 21.1% → 21.8% | +5.7% (36%) → +4.3% (37%); 32.7% → 31.9% |
| family check, quality: top fifth − bottom fifth | +1.1% → +2.7% | −9.9% → −7.9% | −1.6% → +0.3% |
| the score's top fifth − bottom fifth | +2.1% → +2.9% | −6.0% → −4.6% | +3.2% → +3.6% |

The US Sell figure with the bankruptcies put back (dead.py, the total-loss case) is −5.9% (ahead 30%). The US
quality spread stays negative, as the item expected if the decade's drawdown is the cause (part (a): QMJ itself earned
about 1% a year over these months). The other figures moved the way a measure closer to the published factor would
move them, but 81-108 overlapping windows can't tell that from luck. Nothing was kept or changed on them, and the 预期
lines read the after figures.

  uv run --group backtest python -m backtest.fetch bonus        # CN bonus shares since 2017 (one table, ~10 requests)
  uv run --group backtest python -m backtest.published          # part (a); reads the stage 29 frame if kept
  uv run python -m backtest.qvm frame cn|us|hk && uv run python -m backtest.qvm run cn|us|hk

## 34. CN Sell's E/P across the market (2026-11-29; backtest/qvm.py)
CN's Sell measure now ranks E/P (扣非 TTM) across the scored market instead of among the peers, as Liu, Stambaugh and
Yuan (2019) sort it (they also split by size; this list doesn't), with losses at the bottom (PLAN.md "Lists", Sell, CN). The frame keeps each name's E/P (c_ep,
present on every row); its scores are unchanged (the largest difference is 0), and so are Buy, the families' spreads
and the US and HK. Same data; before = section 32's Sell and section 33's Hold.

| CN (81 windows, 2019-01..2025-09) | before | after |
|---|---|---|
| Sell over the fund, a year (trailing is right) | +3.0% | **+6.4%** |
| windows with Sell ahead of the fund | 49% | 63% |
| Sell's 10th / 90th percentile over the fund | −17.9 / +31.8 | −14.7 / +30.1 |
| Sell's own mean 12-month return (fund +6.6%) | +9.6% | +13.0% |
| Sell's volatility (fund 18.9%) | 25.0% | 26.6% |
| Sell's largest fall, overlapping portfolio | −44.9% | −40.5% |
| Hold over the fund (windows ahead); volatility | +0.1% (58%); 13.6% | +0.6% (59%); 13.7% |

In this history the new Sell led the fund by more, the opposite of what a Sell should do. The rule wasn't chosen or
kept on it (PLAN.md rule 12): it follows how the source sorts E/P. The windows overlap, the list is 10 equal amounts
held 12 months, and the source's sorts are value-weighted groups of hundreds of stocks over 1 month (2000-2016). So
this history neither confirms the source's result for these names nor rules it out. The 预期 line reads the after
figures. Hold moves only because it leaves out the Sell names.

  uv run python -m backtest.qvm frame cn && uv run python -m backtest.qvm run cn

## 35. Stage 36: a test bench for valuations (2026-11-30; backtest/bench.py)

The bench measures the research valuation (PLAN.md "Single-stock research") the same way before and after each of
stages 37-41. It decides nothing by itself: it finds faults, shows bias, and later sets how much each method counts
(stage 41) and what the report says about reliability (stage 42). Closeness to the price is reported, not aimed at.
"Before" is today's code (main at stage 35) on the inputs frozen below. Commands:

    uv run python -m backtest.bench sample            # the companies and their split (drawn once)
    uv run python -m backtest.bench facts             # fact sheets built once and frozen (network, paced, resumable)
    uv run python -m backtest.bench values --label before
    uv run python -m backtest.bench past --label before

Tables go to data/backtest/bench/ (values_<label>.csv/.md, past_<label>.csv.gz/.md). Stage 42 alone adds `--heldout`
to `values` and `past`, once; no run before it computes a held-out company or year.

### The sample and the split

- **Drawn** by code with seed 36 from the scored companies of the 2026-11-30 screening snapshot, per market: 12
  loss-makers (profit below 0), 12 fast growers (revenue growth 20% or more) and 36 others, oversampled where the
  review found the problems (V3-V8). Within each group the companies are sorted by sector and size and taken at equal
  steps from a random start, so every sector and size is reached in proportion; each company carries its sampling
  weight (the group's count over its draws) for totals. Plus 10 per market from the official listings that the
  screening doesn't score (US: SEC's ticker file without funds, units, warrants and notes), and every company already
  in data/research as a third group, spot checks only, never in the tables.
- **Split by code alone:** a company is held out when the SHA-256 of `36:<market>:<code>` falls in its lowest third
  (`bench.held`), whatever the sample, the date or any value; 32.6-33.5% of each market's listings. The same rule splits
  the companies of the past tests. The last years are held out too: a development result reads no price after
  2023-06-30 (`OUTCOME_END`); every later outcome window is held out.
- **A+H issuers:** the split is by listed line, drawn before any value was seen, so an issuer can have a line on each
  side (688180 held, 01877 development; 688981 / 00981; 601328 / 03328; 01055 / 600029; 02318 / 601318; 600036 /
  03968). Such a company counts as development: stage 42's held-out set (values and past) leaves out any company with a
  line in development (`bench.held_company`).

| | CN dev / held | US dev / held | HK dev / held |
|---|---|---|---|
| scored: losses | 10 / 2 | 10 / 2 | 9 / 3 |
| scored: fast growers | 8 / 4 | 8 / 4 | 9 / 3 |
| scored: others | 20 / 16 | 22 / 14 | 18 / 18 |
| unscored | 5 / 5 | 10 / 0 | 6 / 4 |
| spot checks (data/research) | 5 / 3 | 7 / 4 | 4 / 1 |

The scored draws include financials (CN 6, US 10, HK 6), real estate (2, 1, 4) and cyclical sectors (10, 3, 6); size
runs from about ¥20bn, $13bn and HK$3bn to the largest. The US draw has one real-estate company, so REITs rest on the
spot check O. All 10 US unscored companies fell in development by chance (the rule held out 32.6% of US listings).

- **Frozen inputs:** each company's fact sheet is built once with today's code (`facts.build`, paced; a 403 or 501
  from any source stops the run) and copied with its caches into data/backtest/bench/frozen/research/; the inputs
  every company shares (rates.csv, fx, the history tables, Damodaran's tables, the listings and the snapshot of each
  build day) are copied beside them. `values` runs in a child process whose data root is that folder
  (`STOCKREPORT_DATA`, read by stockreport/config.py), with the network blocked, so a later stage values the same
  inputs. A company whose fact sheet couldn't be built stays in the count with its reason (data/backtest/bench/facts_log_*.csv).
  An A+H issuer's other line, which the rating reads for its margins, peers and history (`rating.other_lines`), is
  frozen too (`facts --others`, 32 lines), so the before is today's code for those companies as well.
- **A later stage that reads a new input** (stage 39's dated Damodaran tables, say) adds it to `SHARED` or the frozen
  folder once and reruns `values --label before` on the same frozen root before its own change, so before and after
  differ only by the code. `check_hooks` stops a run when a function the bench patches is renamed.

### What the past can test

Inputs as they were known then, per market (section 2 has the sources):

| Input | CN | US | HK |
|---|---|---|---|
| Prices, total returns | daily, 2018-12 on, delisted A-shares kept (stage 27) | monthly, 2015-10 on, today's candidates only: no delisted company can be priced | monthly, 2015-10 on, 192 names that stopped trading kept |
| Statements by publication date | quarterly results since 2009 after their notice date | SEC annual and quarterly figures after their filing date | Eastmoney's indicators, public 90 days after the period (a rule, not a date) |
| Restatements | not kept: one value per period, as the source holds it today | the same | the same |
| Dated forecasts | none before 2026-01 (the consensus window, section 8; brokers' reports from 2026-02-03) | none before 2026-10 | none before 2026-10 |
| Dividends | not in the past snapshots (0 on every row) | the same | the same |
| Net debt, cash | not in the past snapshots (debt ratio only) | liabilities only | debt ratio only |
| 10-year yield | ChinaBond, daily | FRED DGS10 | US 10-year less today's HK gap |
| Damodaran's tables (premiums, industry margins, sales to capital) | the latest only | the same | the same |
| Industry labels | 申万, dated | today's Nasdaq industry | today's Eastmoney industry |
| Base rates, fades, comparable paths | measured on the history tables over all years, so at a past date they would read later years | the same | the same |

Per method of today's code (rating.NAMES):

| Method | Tested in the past? |
|---|---|
| DCF (every DCF type: ordinary, fast grower, loss-making, cyclical's normal year, holding) | **No.** Years 1-2 are the consensus, which has no dated history in any market; the margin targets, sales to capital and the rate read Damodaran's latest tables; the growth base rates, the fades and the comparable paths are measured over years that include the later ones. Its no-consensus branch (the 3-year trend) is a different forecast for the companies the consensus covers, so it would test another method. |
| Excess-return model, P/B on average ROE | **No:** the consensus EPS (excess return), and the cost of equity's premium (Damodaran's dated history isn't kept) with fades measured on later years (both). |
| Dividend discount, yield against own history | **No:** no dividends in the past snapshots. |
| EV/Sales against peers | **No:** net debt and cash aren't in the US and HK past snapshots. |
| PEG against peers | **No:** consensus growth. |
| Own P/E on normalized EPS | **No:** 10 years of margins aren't in every market's snapshots. |
| **P/E and P/B against own history** | **Yes**, on trailing EPS and today's book (today's code uses the next 12 months' consensus and the book a year on where it has them; without a consensus it uses the trailing EPS, as here). The own median and quartiles over the 60 month ends before the date, from the snapshots, with at least 36 of them, so the first tested date is 2020-06 in the US and HK and 2022-06 in CN. Its range is the quartiles (rating's multiple scenarios). |
| **P/E against peers** (and P/B, P/S) | **Yes**, on trailing figures: the industry's median when it has 10 members that date, else the sector's (value.peer_medians' rule). `peers_combined` is their geometric mean. |
| Simple measures | **E/P, B/P, S/P** on the same dates and names (S/P without financials). |

Dates: one a year, at the end of June (after every market's annual reports): CN 2019-2025, US 2018-2025 (the US
scores start in 2018), HK 2017-2025. Outcomes: the total return 12 and 36 months later less the equal-weight average
of the same sector's names that date (the sector average uses every name, held-out companies included, as a market
fact). Development: 12 months from CN 2019-2022, US 2018-2022, HK 2017-2022; 36 months from CN 2019-2020, US
2018-2020, HK 2017-2020. Each statistic is the mean over dates; its 90% interval resamples whole blocks of dates
(1 year for 12 months, 3 for 36) and needs two blocks' dates, so no 36-month result has one. With 3 or 4 dates an
interval says little.

### Before: the past (development companies and years)

"Rank corr": Spearman's correlation of value over price (or the measure) with the excess return; "cheap − dear
third": the mean excess return of the cheapest third less the dearest; "typical": the thirds' medians; "in range":
the share of prices a year later inside the own multiple's quartiles.

**CN**, 12 months unless marked

| method | dates | names a date | rank corr (90%) | cheap − dear (90%) | typical cheap / dear | in range (90%) | 36m: dates, rank corr, cheap − dear |
|---|---|---|---|---|---|---|---|
| ep | 4 | 498 | +0.06 (+0.00..+0.11) | -0.7% (-8.2%..+5.7%) | -5.1% / -8.9% |  | 2, +0.09, -1.7% |
| bp | 4 | 498 | +0.09 (-0.05..+0.23) | -0.8% (-14.0%..+12.4%) | -3.5% / -7.8% |  | 2, +0.05, -11.1% |
| sp | 4 | 452 | +0.06 (-0.05..+0.18) | +2.0% (-9.3%..+10.8%) | -6.1% / -8.2% |  | 2, +0.01, -3.7% |
| pe_peers | 4 | 475 | +0.05 (-0.06..+0.12) | +0.8% (-10.0%..+8.7%) | -5.0% / -8.6% |  | 2, +0.08, +7.9% |
| pb_peers | 4 | 498 | +0.05 (-0.13..+0.24) | -1.6% (-16.8%..+12.0%) | -5.7% / -6.4% |  | 2, +0.03, -8.3% |
| ps_peers | 4 | 452 | +0.06 (-0.08..+0.19) | +1.5% (-12.0%..+10.1%) | -7.9% / -7.6% |  | 2, +0.05, +0.3% |
| peers_combined | 4 | 498 | +0.06 (-0.09..+0.21) | +1.2% (-14.0%..+13.3%) | -5.6% / -7.5% |  | 2, +0.06, -0.4% |
| pe_own | 1 | 248 | +0.09 | +10.0% | +1.8% / -2.1% | 34% |  |
| pb_own | 1 | 281 | +0.06 | +8.8% | +1.3% / -1.4% | 30% |  |

**US**, 12 months unless marked

| method | dates | names a date | rank corr (90%) | cheap − dear (90%) | typical cheap / dear | in range (90%) | 36m: dates, rank corr, cheap − dear |
|---|---|---|---|---|---|---|---|
| ep | 5 | 391 | -0.02 (-0.14..+0.08) | -4.9% (-12.7%..+3.6%) | -3.5% / -1.6% |  | 3, -0.00, -8.6% |
| bp | 5 | 391 | -0.01 (-0.13..+0.11) | -1.7% (-12.3%..+8.4%) | -2.6% / -2.8% |  | 3, -0.01, -6.4% |
| sp | 5 | 345 | +0.03 (-0.10..+0.14) | +2.5% (-8.3%..+12.4%) | -2.0% / -3.4% |  | 3, +0.05, +8.2% |
| pe_peers | 5 | 354 | -0.02 (-0.13..+0.07) | +0.4% (-6.9%..+8.3%) | -4.1% / -4.6% |  | 3, -0.01, -1.9% |
| pb_peers | 5 | 384 | -0.02 (-0.16..+0.11) | +2.2% (-7.7%..+12.5%) | -3.2% / -4.1% |  | 3, -0.03, -0.5% |
| ps_peers | 5 | 345 | +0.02 (-0.12..+0.15) | +1.2% (-10.9%..+13.4%) | -3.1% / -4.3% |  | 3, +0.04, +7.7% |
| peers_combined | 5 | 391 | +0.00 (-0.15..+0.13) | +1.5% (-11.9%..+14.9%) | -3.3% / -5.2% |  | 3, +0.03, +2.6% |
| pe_own | 3 | 255 | +0.14 (+0.11..+0.17) | +9.1% (+5.5%..+12.8%) | +1.1% / -7.7% | 37% (+32.6%..+40.7%) | 1, +0.09, +10.2% |
| pb_own | 3 | 288 | +0.15 (+0.08..+0.23) | +11.2% (+4.8%..+17.6%) | +1.4% / -12.1% | 29% (+23.7%..+34.3%) | 1, +0.18, +27.9% |

**HK**, 12 months unless marked

| method | dates | names a date | rank corr (90%) | cheap − dear (90%) | typical cheap / dear | in range (90%) | 36m: dates, rank corr, cheap − dear |
|---|---|---|---|---|---|---|---|
| ep | 6 | 248 | +0.04 (-0.03..+0.11) | -5.4% (-13.9%..+3.1%) | -4.3% / -5.5% |  | 4, +0.07, -9.4% |
| bp | 6 | 248 | +0.05 (-0.06..+0.18) | -3.7% (-15.7%..+7.8%) | -4.3% / -7.0% |  | 4, +0.06, -8.7% |
| sp | 6 | 213 | +0.04 (-0.06..+0.15) | -1.9% (-13.4%..+9.6%) | -7.4% / -7.8% |  | 4, +0.03, +2.6% |
| pe_peers | 6 | 225 | +0.05 (-0.05..+0.16) | -1.8% (-11.3%..+7.4%) | -3.2% / -4.9% |  | 4, +0.01, -13.5% |
| pb_peers | 6 | 247 | +0.03 (-0.10..+0.17) | -2.8% (-13.0%..+7.5%) | -4.6% / -6.7% |  | 4, +0.01, -13.4% |
| ps_peers | 6 | 213 | +0.03 (-0.07..+0.15) | -3.5% (-16.1%..+8.3%) | -6.5% / -6.8% |  | 4, +0.06, -1.7% |
| peers_combined | 6 | 248 | +0.04 (-0.08..+0.17) | -2.6% (-15.8%..+8.8%) | -4.6% / -6.1% |  | 4, +0.04, -8.8% |
| pe_own | 3 | 168 | +0.00 (-0.08..+0.09) | -4.8% (-12.9%..+3.4%) | -2.6% / -2.4% | 29% (+28.2%..+30.4%) | 1, +0.07, +1.9% |
| pb_own | 3 | 192 | +0.02 (-0.08..+0.12) | -3.4% (-11.1%..+4.3%) | -6.1% / -5.8% | 25% (+23.7%..+26.8%) | 1, +0.09, +9.4% |

### Before: today's values (development companies)

Value over price is the rating's fair value (the main method's value, a year on as the rating states it) over the frozen price; "under_1/3" and "over_3" are the shares below a third and above three times the price; the slopes are of log value over price; "vw_total" weighs each company by its market value and sampling weight. Sensitivities are each company's change in that value.

#### What was valued (development companies)

| market | group | error | no value: 不评级 | valued |
|---|---|---|---|---|
| cn | scored | 0 | 2 | 35 |
| cn | unscored | 1 | 0 | 4 |
| hk | scored | 0 | 0 | 35 |
| hk | unscored | 0 | 1 | 5 |
| us | scored | 2 | 1 | 36 |
| us | unscored | 1 | 0 | 9 |

#### Value over price by type

| market | type | n | median | p25 | p75 | under_1/3 | over_3 |
|---|---|---|---|---|---|---|---|
| cn | bank | 2 | 1.55 | 1.53 | 1.56 | 0.00 | 0.00 |
| cn | broker | 1 | 0.75 | 0.75 | 0.75 | 0.00 | 0.00 |
| cn | cyclical | 6 | 1.75 | 0.95 | 1.83 | 0.00 | 0.17 |
| cn | fast_grower | 8 | 0.70 | 0.52 | 1.95 | 0.12 | 0.12 |
| cn | income | 1 | 1.30 | 1.30 | 1.30 | 0.00 | 0.00 |
| cn | loss_making | 6 | 0.48 | 0.13 | 0.77 | 0.50 | 0.17 |
| cn | ordinary | 15 | 1.08 | 0.60 | 2.30 | 0.13 | 0.13 |
| cn | pre_revenue | 0 |  |  |  |  |  |
| hk | bank | 1 | 1.10 | 1.10 | 1.10 | 0.00 | 0.00 |
| hk | broker | 1 | 0.99 | 0.99 | 0.99 | 0.00 | 0.00 |
| hk | cyclical | 1 | 9.33 | 9.33 | 9.33 | 0.00 | 1.00 |
| hk | fast_grower | 7 | 1.59 | 1.19 | 2.57 | 0.00 | 0.29 |
| hk | holding | 1 | 2.48 | 2.48 | 2.48 | 0.00 | 0.00 |
| hk | insurer | 2 | 1.87 | 1.70 | 2.05 | 0.00 | 0.00 |
| hk | loss_making | 11 | 0.61 | 0.31 | 0.78 | 0.27 | 0.00 |
| hk | ordinary | 16 | 1.63 | 0.82 | 2.68 | 0.06 | 0.12 |
| hk | pre_revenue | 0 |  |  |  |  |  |
| us | bank | 3 | 1.11 | 1.11 | 1.24 | 0.00 | 0.00 |
| us | cyclical | 2 | 1.50 | 1.46 | 1.53 | 0.00 | 0.00 |
| us | fast_grower | 2 | 1.13 | 1.05 | 1.21 | 0.00 | 0.00 |
| us | income | 5 | 1.29 | 0.71 | 1.31 | 0.00 | 0.00 |
| us | insurer | 2 | 1.21 | 1.09 | 1.34 | 0.00 | 0.00 |
| us | loss_making | 6 | 1.48 | 0.68 | 2.41 | 0.17 | 0.17 |
| us | ordinary | 24 | 1.00 | 0.50 | 1.49 | 0.12 | 0.12 |
| us | pre_revenue | 0 |  |  |  |  |  |
| us | reit | 1 | 0.93 | 0.93 | 0.93 | 0.00 | 0.00 |

#### Value over price by size (thirds of the market's development sample)

| market | size | n | median | p25 | p75 | under_1/3 | over_3 |
|---|---|---|---|---|---|---|---|
| cn | low | 14 | 1.58 | 0.71 | 2.59 | 0.07 | 0.21 |
| cn | mid | 11 | 1.04 | 0.71 | 1.49 | 0.09 | 0.00 |
| cn | high | 14 | 0.65 | 0.32 | 1.72 | 0.29 | 0.14 |
| hk | low | 13 | 1.04 | 0.66 | 1.80 | 0.08 | 0.08 |
| hk | mid | 13 | 0.74 | 0.38 | 1.96 | 0.15 | 0.15 |
| hk | high | 14 | 1.54 | 1.00 | 2.42 | 0.07 | 0.14 |
| us | low | 16 | 1.10 | 0.66 | 1.58 | 0.12 | 0.12 |
| us | mid | 14 | 0.94 | 0.66 | 1.19 | 0.07 | 0.07 |
| us | high | 15 | 1.30 | 1.03 | 1.40 | 0.07 | 0.07 |

#### Value over price by growth (thirds of the market's development sample)

| market | growth | n | median | p25 | p75 | under_1/3 | over_3 |
|---|---|---|---|---|---|---|---|
| cn | low | 12 | 1.53 | 0.74 | 2.59 | 0.08 | 0.25 |
| cn | mid | 13 | 1.04 | 0.66 | 1.58 | 0.15 | 0.08 |
| cn | high | 14 | 0.76 | 0.51 | 1.79 | 0.21 | 0.07 |
| hk | low | 13 | 1.10 | 0.85 | 2.48 | 0.15 | 0.08 |
| hk | mid | 13 | 1.52 | 0.64 | 2.25 | 0.08 | 0.15 |
| hk | high | 13 | 0.99 | 0.38 | 1.59 | 0.08 | 0.15 |
| us | low | 14 | 1.02 | 0.69 | 1.58 | 0.14 | 0.14 |
| us | mid | 14 | 1.20 | 0.90 | 1.76 | 0.00 | 0.14 |
| us | high | 14 | 0.97 | 0.70 | 1.30 | 0.14 | 0.00 |

#### Value over price by margin (thirds of the market's development sample)

| market | margin | n | median | p25 | p75 | under_1/3 | over_3 |
|---|---|---|---|---|---|---|---|
| cn | low | 12 | 0.73 | 0.45 | 1.10 | 0.25 | 0.08 |
| cn | mid | 13 | 1.30 | 0.70 | 2.08 | 0.15 | 0.23 |
| cn | high | 14 | 1.47 | 0.58 | 1.86 | 0.07 | 0.07 |
| hk | low | 13 | 0.61 | 0.34 | 0.66 | 0.23 | 0.00 |
| hk | mid | 13 | 1.80 | 1.52 | 4.51 | 0.00 | 0.31 |
| hk | high | 14 | 1.45 | 1.00 | 2.42 | 0.07 | 0.07 |
| us | low | 15 | 0.97 | 0.67 | 2.33 | 0.07 | 0.20 |
| us | mid | 15 | 0.93 | 0.44 | 1.34 | 0.20 | 0.00 |
| us | high | 15 | 1.29 | 1.09 | 1.44 | 0.00 | 0.07 |

#### Per market: spread, slopes of log value over price (per tenfold size, per 10 points of growth and of margin) and the value-weighted total against the price (with the sampling weights, and without)

| market | n | median | p25 | p75 | under_1/3 | over_3 | slope_size | slope_growth | slope_margin | vw_total | vw_unweighted |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | 39 | 1.04 | 0.54 | 1.88 | 0.15 | 0.13 | -0.35 | -0.11 | 0.19 | 2.36 | 2.30 |
| hk | 40 | 1.14 | 0.63 | 2.24 | 0.10 | 0.12 | 0.16 | 0.05 | 0.21 | 1.60 | 1.58 |
| us | 45 | 1.11 | 0.71 | 1.47 | 0.09 | 0.09 | -0.29 | -0.02 | 0.05 | 1.12 | 1.18 |

#### Sensitivity of the value (share change): the 10-year yield +1 point (the value the rating uses, and the absolute view on the published premium), EPS forecasts at the analysts' own low and high, the long-run margin at its source's quartiles, and revenue growth 21% against 19% (the type line)

| market | change | n | median | p10 | p90 | abs_median |
|---|---|---|---|---|---|---|
| cn | rate_up | 39 | -0.02 | -0.14 | 0.01 | 0.02 |
| cn | rate_up_absolute | 39 | -0.18 | -0.30 | -0.09 | 0.18 |
| cn | eps_lo | 28 | -0.02 | -0.14 | 0.00 | 0.02 |
| cn | eps_hi | 28 | 0.04 | 0.00 | 0.19 | 0.04 |
| cn | margin_lo | 39 | -0.32 | -0.79 | -0.06 | 0.32 |
| cn | margin_hi | 39 | 0.32 | 0.06 | 0.93 | 0.32 |
| cn | line_jump | 36 | 0.08 | 0.00 | 0.27 | 0.11 |
| cn | share whose type flips (19% to 21%) | 36 | 0.67 |  |  |  |
| hk | rate_up | 40 | -0.01 | -0.18 | 0.01 | 0.02 |
| hk | rate_up_absolute | 39 | -0.15 | -0.27 | -0.06 | 0.15 |
| hk | eps_lo | 27 | -0.02 | -0.11 | 0.00 | 0.02 |
| hk | eps_hi | 27 | 0.03 | 0.00 | 0.17 | 0.03 |
| hk | margin_lo | 40 | -0.42 | -0.81 | -0.08 | 0.42 |
| hk | margin_hi | 40 | 0.42 | 0.08 | 0.94 | 0.42 |
| hk | line_jump | 36 | 0.00 | -0.05 | 0.96 | 0.04 |
| hk | share whose type flips (19% to 21%) | 36 | 0.53 |  |  |  |
| us | rate_up | 45 | -0.02 | -0.16 | 0.01 | 0.02 |
| us | rate_up_absolute | 41 | -0.12 | -0.24 | 0.00 | 0.12 |
| us | eps_lo | 38 | -0.01 | -0.04 | -0.00 | 0.01 |
| us | eps_hi | 38 | 0.01 | 0.00 | 0.05 | 0.01 |
| us | margin_lo | 45 | -0.19 | -0.67 | 0.00 | 0.19 |
| us | margin_hi | 45 | 0.19 | 0.00 | 0.94 | 0.19 |
| us | line_jump | 39 | 0.07 | -0.34 | 1.79 | 0.15 |
| us | share whose type flips (19% to 21%) | 39 | 0.79 |  |  |  |

#### How far the methods disagree (each company's highest method value over its lowest; a cross-check whose view differs from the main method's)

| market | with_2+_methods | max/min_median | max/min_p90 | over_2x | a_view_differs |
|---|---|---|---|---|---|
| cn | 38 | 1.95 | 6.62 | 0.50 | 0.69 |
| hk | 38 | 2.16 | 10.54 | 0.55 | 0.58 |
| us | 38 | 1.73 | 5.14 | 0.37 | 0.63 |

#### Spot checks (already in data/research; not in the tables)

| market | code | split | type | main | rating | price | fair_value | vp |
|---|---|---|---|---|---|---|---|---|
| cn | 000858 | dev | income | dcf | 买入 | 72.13 | 118.93 | 1.65 |
| cn | 002594 | dev | fast_grower | dcf | 持有 | 75.30 | 143.34 | 1.90 |
| cn | 600036 | held | bank | excess_return | 买入 | 42.09 | 62.42 | 1.48 |
| cn | 600276 | held | ordinary | dcf | 卖出 | 48.78 | 35.13 | 0.72 |
| cn | 600519 | dev | ordinary | dcf | 持有 | 1460.39 | 1813.41 | 1.24 |
| cn | 601088 | dev | income | ddm | 持有 | 49.57 | 53.07 | 1.07 |
| cn | 601318 | dev | insurer | excess_return | 持有 | 56.42 | 68.43 | 1.21 |
| cn | 688180 | held | loss_making | dcf | 持有 | 26.66 | 11.78 | 0.44 |
| cn | 688235 | held | fast_grower | dcf | 卖出 | 296.17 | 151.81 | 0.51 |
| cn | 688795 | dev | loss_making | dcf | 卖出 | 318.71 | 68.34 | 0.21 |
| hk | 00700 | dev | ordinary | dcf | 持有 | 357.60 | 469.74 | 1.31 |
| hk | 00823 | dev | reit | ddm | 买入 | 39.72 | 53.79 | 1.35 |
| hk | 01167 | dev | pre_revenue |  | 不评级 | 3.94 |  |  |
| hk | 01211 | dev | fast_grower | dcf | 持有 | 59.40 | 105.35 | 1.77 |
| hk | 02318 | held | insurer | excess_return | 持有 | 53.85 | 63.89 | 1.19 |
| hk | 03968 | dev | bank | excess_return | 持有 | 51.70 | 58.47 | 1.13 |
| us | AAPL | dev | ordinary | dcf | 卖出 | 358.54 | 278.82 | 0.78 |
| us | AMZN | dev | ordinary | dcf | 卖出 | 254.12 | 155.72 | 0.61 |
| us | BABA | held | ordinary | dcf | 买入 | 89.68 | 138.19 | 1.54 |
| us | JPM | held | bank | excess_return | 持有 | 322.96 | 381.73 | 1.18 |
| us | LLY | dev | fast_grower | dcf | 卖出 | 1392.38 | 792.32 | 0.57 |
| us | MU | held | cyclical | dcf_normal | 持有 | 646.95 | 760.06 | 1.17 |
| us | NVDA | dev | fast_grower | dcf | 买入 | 150.49 | 562.10 | 3.74 |
| us | NVO | dev | fast_grower | dcf | 买入 | 41.07 | 148.59 | 3.62 |
| us | O | dev | reit | ddm | 持有 | 60.51 | 61.77 | 1.02 |
| us | PLTR | dev | fast_grower | dcf | 卖出 | 172.17 | 28.83 | 0.17 |
| us | SNOW | dev | loss_making | dcf | 卖出 | 276.29 | 91.65 | 0.33 |
| us | TSM | held | ordinary | dcf | 买入 | 353.34 | 511.65 | 1.45 |

### What today's code can't answer

What the tables say, read as faults and bias, not as a target (closeness to the price isn't aimed at):
- **The rate barely moves the value.** With every 10-year yield one point higher, the value the rating uses moves by
  −1% to −2% (median), because the market's implied return is re-solved from the same prices (V1); the absolute view
  on the published premium moves −12% (US) to −18% (CN). Stage 39's change should show here.
- **The type line is a step.** Moving 3-year growth from 19% to 21% changes the type of 53-79% of the companies it is
  tried on (ordinary to fast grower) and their value by a median 0-8%, in the US from −34% to +179% (10th-90th
  percentile) (V4). Stage 38 should take this to about zero.
- **The long-run margin dominates the forecasts.** The margin at its source's quartiles moves the value ±19% (US) to
  ±42% (HK) at the median; the analysts' own EPS range moves it 1-4%. Forecast ranges exist for 28 of 39 CN
  companies, 27 of 40 HK and 38 of 45 US.
- **Methods disagree a lot.** The highest method's value is 1.73-2.16 times the lowest at the median and over twice
  it for 37-55% of companies; a cross-check's view differs from the main method's for 58-69% (V7).
- **By group:** CN and HK loss-makers are valued at about half their price (median 0.48 and 0.61; half of CN's under a
  third of it), the US's 6 at 1.48; the low-margin third at 0.61-0.97. The value-weighted total is 1.12 times the
  price in the US, 1.60 in HK and 2.36 in CN (39-45 companies a market, so wide; companies without a value are left
  out of it). The slopes on size, growth and margin come from 39-45 companies each: direction, not precision.

What today's code can't answer:
- **Any test of its main methods against later returns:** every DCF type, the excess-return and dividend models,
  EV/Sales and PEG need inputs that weren't kept as known then (the table above). Only the own-history and peer
  multiples are tested, and the own-history ones on 1 (CN) to 3 (US, HK) development dates. The live log's first
  12-month results settle in November 2027.
- **Range coverage for the DCF types:** no past runs, so how often later prices fall inside its bear-bull range is
  unknown; the own multiples' quartiles held 25-37% of prices a year on (an interquartile range should hold about
  half if the multiple were stable), which says a range from one input's quartiles is too narrow.
- **Some companies:** PulteGroup (PHM) fails with a TypeError (no operating income in SEC's figures; stage 37(e)); 4
  are 不评级 (pre-revenue, or 万科's emphasis-of-matter audit opinion); 3 fact sheets couldn't be built (葛洲坝, merged
  in 2021, still in CNINFO's list; BIDU and WWB: no share count in their statements).
- **36-month intervals:** the development years give 2-4 dates, fewer than two 3-year blocks.
- **US survivorship:** the past US panel holds today's candidates only, so the dead are missing from both the
  measures and the sector averages.

## 36. Stage 37: the forecast inputs (2026-11-30; backtest/inputs.py, backtest/bench.py)

PLAN.md "Forecast" has the rules, their reasons and sources. This section has what they rest on and what they change.
No held-out company's value was computed, except the spot checks, which the bench always values and lists apart. The
peers, recovered and remaining tests predict development companies only (`bench.held`). **The margin-gap rates (fade) use
every company of the history tables, held-out ones and the years to 2025 included**, as in stages 14 and 26: they are
market facts, but stage 42's check isn't independent of them (noted in entry 42). The spot checks
are listed apart, and no constant was set on them (one was known before its bound was set: see below). Commands:

    uv run python -m backtest.inputs remaining|recovered
    STOCKREPORT_DATA=data/backtest/bench/frozen uv run python -m backtest.inputs peers|fade
    uv run python -m backtest.bench inputs37 [--market m] [--part i/n]   # the inputs added to the frozen sheets, once
    uv run python -m backtest.bench values --label after37

### Frozen inputs added

`inputs37` saves stage37.json beside each of the 263 frozen fact sheets (95 CN, 79 US, 89 HK; the sheets themselves
aren't changed, so older code still gives its values): Eastmoney's dated brokers (its F10 page: CN, and an A+H issuer's
H line from its A line's), the reported part of the fiscal year, and the day of the latest results. The three R&D tables
are copied beside them. `bench.upgraded` applies them as `facts.build` does now. They were fetched on 2026-11-30, the
day the sheets were built. PHM's sheet was built again with the new code (its first one is facts_before37.json), since
its own inputs changed. `values --label before37`, run before any change, equals stage 36's `before` on all 160 rows.

### The rest of a year's revenue (forecasts.remaining)

The rest of the year's revenue over the lower (low) and the higher (high) of the last quarter's pace and last year's
rest grown as the year so far; years to 2025. The rule uses the 5th and 95th percentiles. 5% was picked before these
were measured, but 688795 (0.35) was known from the review, and 1% was considered again after the measurement; the case
is outside both. The US has no quarterly history here and takes CN's bounds. Neither says how often a *forecast* this
far out was wrong: dated forecasts weren't kept.

| market | months | company-years | low 5% | high 95% | low 1% | high 99% |
|---|---|---|---|---|---|---|
| cn | 3 | 36784 | 0.8500 | 1.7000 | 0.6100 | 3.5900 |
| cn | 6 | 39371 | 0.7800 | 1.4700 | 0.5400 | 2.7900 |
| cn | 9 | 37974 | 0.7900 | 1.5200 | 0.5000 | 2.9600 |
| hk | 3 | 3051 | 0.7100 | 1.8000 | 0.3200 | 4.7400 |
| hk | 6 | 15036 | 0.6400 | 1.7100 | 0.2800 | 4.5600 |
| hk | 9 | 3038 | 0.6500 | 1.5900 | 0.2300 | 2.8200 |

### Which companies predict a margin (research/peers.py)

A profitable company's operating margin, itself left out, against the median of different peers, on the 2026-11-30
snapshots (non-financial, with a gross margin, a known R&D share and Damodaran's industry, and ten companies or more
in every pool; held-out companies can be peers, as a market fact, never the one predicted). "Inside the quartiles" should be half. Numbers after the rule are the companies taken.

| rule | companies | mean error | median error | bias (median) | inside the quartiles | mean error, R&D 10%+ |
|---|---|---|---|---|---|---|
| market industry's median (before) | 450 | 0.0903 | 0.0660 | 0.0056 | 0.4689 | 0.1168 |
| industry, gross, 5 | 450 | 0.0673 | 0.0438 | -0.0021 | 0.3600 | 0.1056 |
| industry, gross, 10 | 450 | 0.0686 | 0.0466 | -0.0022 | 0.4267 | 0.1005 |
| industry, gross, 20 | 450 | 0.0760 | 0.0519 | 0.0022 | 0.4556 | 0.1026 |
| industry, gross+rd, 5 | 450 | 0.0641 | 0.0448 | -0.0029 | 0.3422 | 0.0842 |
| industry, gross+rd, 10 | 450 | 0.0692 | 0.0478 | -0.0037 | 0.4244 | 0.0926 |
| industry, gross+rd, 20 | 450 | 0.0755 | 0.0534 | 0.0014 | 0.4733 | 0.0974 |
| sector, gross, 5 | 450 | 0.0724 | 0.0454 | -0.0006 | 0.3378 | 0.1183 |
| sector, gross, 10 | 450 | 0.0667 | 0.0411 | -0.0012 | 0.4400 | 0.1079 |
| sector, gross, 20 | 450 | 0.0665 | 0.0429 | -0.0005 | 0.4711 | 0.1054 |
| sector, gross+rd, 5 | 450 | 0.0627 | 0.0415 | -0.0008 | 0.3200 | 0.0986 |
| sector, gross+rd, 10 | 450 | 0.0608 | 0.0406 | -0.0023 | 0.4556 | 0.0924 |
| sector, gross+rd, 20 | 450 | 0.0617 | 0.0421 | -0.0016 | 0.4667 | 0.0906 |
| every company, gross, 5 | 450 | 0.0791 | 0.0531 | 0.0039 | 0.3600 | 0.1170 |
| every company, gross, 10 | 450 | 0.0733 | 0.0465 | 0.0032 | 0.4422 | 0.1108 |
| every company, gross, 20 | 450 | 0.0712 | 0.0457 | 0.0026 | 0.4644 | 0.1052 |
| every company, gross+rd, 5 | 450 | 0.0701 | 0.0437 | -0.0016 | 0.3044 | 0.1063 |
| every company, gross+rd, 10 | 450 | 0.0632 | 0.0363 | 0.0005 | 0.3911 | 0.0930 |
| every company, gross+rd, 20 | 450 | 0.0634 | 0.0392 | -0.0023 | 0.4600 | 0.0914 |
| home market if 10 or more, sector + industry 0.2, gross+rd, 10 | 450 | 0.0622 | 0.0422 | 0.0004 | 0.4733 | 0.0940 |
| home market if 20 or more, sector + industry 0.2, gross+rd, 10 | 450 | 0.0613 | 0.0434 | 0.0002 | 0.4711 | 0.0915 |
| home market if 30 or more, sector + industry 0.2, gross+rd, 10 | 450 | 0.0608 | 0.0425 | 0.0010 | 0.4689 | 0.0915 |
| home market if 60 or more, sector + industry 0.2, gross+rd, 10 | 450 | 0.0602 | 0.0423 | -0.0012 | 0.4689 | 0.0897 |
| sector + industry 0.1, gross+rd, 5 | 450 | 0.0607 | 0.0429 | 0.0003 | 0.3133 | 0.0918 |
| sector + industry 0.1, gross+rd, 10 | 450 | 0.0594 | 0.0385 | 0.0002 | 0.4444 | 0.0882 |
| sector + industry 0.1, gross+rd, 20 | 450 | 0.0616 | 0.0415 | -0.0016 | 0.4844 | 0.0894 |
| sector + industry 0.2, gross+rd, 5 | 450 | 0.0587 | 0.0417 | 0.0005 | 0.3400 | 0.0871 |
| sector + industry 0.2, gross+rd, 10 | 450 | 0.0587 | 0.0404 | -0.0001 | 0.4467 | 0.0867 |
| sector + industry 0.2, gross+rd, 20 | 450 | 0.0627 | 0.0446 | -0.0016 | 0.5067 | 0.0912 |
| sector + industry 0.3, gross+rd, 5 | 450 | 0.0621 | 0.0438 | 0.0006 | 0.3378 | 0.0880 |
| sector + industry 0.3, gross+rd, 10 | 450 | 0.0606 | 0.0414 | -0.0001 | 0.4289 | 0.0864 |
| sector + industry 0.3, gross+rd, 20 | 450 | 0.0640 | 0.0427 | -0.0006 | 0.5133 | 0.0931 |

- **Gross margin does most of the work**; R&D helps mainly where it is large. The sector beats the one industry at 10
  and 20 companies. Starting with the home market is no better at any minimum. The chosen rule (sector, industry counted as
  0.2, both measures, 10 companies) has the lowest mean error, tied with 5 companies, whose quartiles hold a third of
  the companies. The weights 0.1-0.3 and 5-20 companies are within 0.5 points of each other, mostly noise.
- A first version counted an unknown R&D as 0 (Lilly, Pfizer, Adobe and Tencent among them; found by the stage review):
  its 649 companies gave 6.4 points against 10.1, and the same choice.
- **This isn't the group the rule is used on**, and a profitable company's gross margin is part of the margin it
  predicts. So the gross margin was also tested on past loss-makers that settled into profit (a positive median net
  margin over the years around t + 3 or t + 5), read at t from the companies profitable then:

| market | years on | rule | cases | companies | mean error | median error | bias (median) | cases with a low gross margin | their mean error | their bias |
|---|---|---|---|---|---|---|---|---|---|---|
| cn | 3 | industry's median | 1800 | 1052 | 0.0665 | 0.0573 | 0.0371 | 841 | 0.0647 | 0.0424 |
| cn | 3 | 10 closest, today's gross margin | 1800 | 1052 | 0.0569 | 0.0347 | 0.0039 | 841 | 0.0529 | -0.0007 |
| cn | 3 | 10 closest, 5-year median gross margin | 1800 | 1052 | 0.0610 | 0.0401 | 0.0147 | 841 | 0.0626 | 0.0229 |
| cn | 3 | 10 closest, 5-year best gross margin | 1800 | 1052 | 0.0716 | 0.0523 | 0.0299 | 841 | 0.0784 | 0.0471 |
| cn | 5 | industry's median | 1388 | 841 | 0.0675 | 0.0576 | 0.0333 | 598 | 0.0665 | 0.0391 |
| cn | 5 | 10 closest, today's gross margin | 1388 | 841 | 0.0593 | 0.0360 | -0.0011 | 598 | 0.0550 | -0.0065 |
| cn | 5 | 10 closest, 5-year median gross margin | 1388 | 841 | 0.0622 | 0.0415 | 0.0076 | 598 | 0.0625 | 0.0141 |
| cn | 5 | 10 closest, 5-year best gross margin | 1388 | 841 | 0.0705 | 0.0506 | 0.0210 | 598 | 0.0761 | 0.0376 |
| hk | 3 | industry's median | 834 | 475 | 0.0864 | 0.0536 | 0.0312 | 239 | 0.0752 | 0.0289 |
| hk | 3 | 10 closest, today's gross margin | 834 | 475 | 0.0871 | 0.0416 | 0.0104 | 239 | 0.0718 | 0.0026 |
| hk | 3 | 10 closest, 5-year median gross margin | 834 | 475 | 0.0890 | 0.0437 | 0.0168 | 239 | 0.0774 | 0.0254 |
| hk | 3 | 10 closest, 5-year best gross margin | 834 | 475 | 0.0953 | 0.0520 | 0.0264 | 239 | 0.0886 | 0.0375 |
| hk | 5 | industry's median | 621 | 348 | 0.0836 | 0.0526 | 0.0321 | 164 | 0.0760 | 0.0277 |
| hk | 5 | 10 closest, today's gross margin | 621 | 348 | 0.0890 | 0.0426 | 0.0133 | 164 | 0.0767 | 0.0063 |
| hk | 5 | 10 closest, 5-year median gross margin | 621 | 348 | 0.0950 | 0.0508 | 0.0160 | 164 | 0.0858 | 0.0290 |
| hk | 5 | 10 closest, 5-year best gross margin | 621 | 348 | 0.0958 | 0.0568 | 0.0275 | 164 | 0.0973 | 0.0490 |

- In CN today's gross margin is the closest at both horizons, with almost no bias, and also where it is 3 points or
  more under its 5-year median. The industry's median (the old kind of rule) is 3.3-3.7 points too high, so the lower
  values of CN loss-makers below are a correction of that. The check was made because those values fell so far: an
  older, higher gross margin looked like the fix, and the history says it would be worse.
- **Not established in HK:** the typical error is lower with today's gross margin, the mean error isn't. Not testable in
  the US (its tables hold today's largest since 2015). Net margins stand in for operating ones; R&D has no history;
  the sectors are today's; only companies that recovered are counted (a target margin is a margin given success).

### How a margin gap closes (fade.margin_fade)

Net of the market's drift, gaps of 3 points or more. "Used: general" is a group whose share isn't a fade, or with too
few companies. The shares are after the pull towards the general one. The margins are net (CN 扣非,
US and HK net profit), so a company's operating-margin gap is looked up after its marginal tax. A trial that put only the
size after tax (not the 3 points that count as lasting) moved 38 of 152 companies, 0.3% at the median, 10 of them by over 2%
and one by 29% (01972), and changed one rating. General rates, stage 14's → these: CN 0.909 / 0.854 → 0.875 / 0.867, US
0.840 / 0.602 → 0.872 / 0.678, HK unchanged. They also set the market's implied return (2026-11-30): US 7.13% → 7.24%,
US financials 8.46% → 8.59%, CN financials 12.57% → 12.53%, the others unchanged.

| market | side | group | companies | kept each year | then a year | used |
|---|---|---|---|---|---|---|
| cn | above | every gap |  | 1.00 / 0.82 / 0.65 / 0.60 / 0.51 | 0.875 |  |
| cn | above | 3-6 points, 1 years | 1268 | 1.00 / 0.97 / 0.76 / 0.74 / 0.58 |  | yes |
| cn | above | 3-6 points, 2 years | 539 | 1.00 / 0.86 / 0.74 / 0.68 / 0.52 |  | yes |
| cn | above | 3-6 points, 3+ years | 347 | 1.00 / 0.86 / 0.55 / 0.37 / 0.37 |  | yes |
| cn | above | 6-12 points, 1 years | 646 | 1.00 / 0.77 / 0.53 / 0.53 / 0.53 |  | yes |
| cn | above | 6-12 points, 2 years | 515 | 1.00 / 0.85 / 0.72 / 0.63 / 0.58 |  | yes |
| cn | above | 6-12 points, 3+ years | 403 | 1.00 / 0.82 / 0.71 / 0.56 / 0.38 |  | yes |
| cn | above | 12+ points, 1 years | 350 | 0.92 / 0.58 / 0.44 / 0.38 / 0.34 |  | yes |
| cn | above | 12+ points, 2 years | 379 | 0.90 / 0.64 / 0.56 / 0.52 / 0.44 |  | yes |
| cn | above | 12+ points, 3+ years | 299 | 0.98 / 0.85 / 0.67 / 0.67 / 0.63 |  | yes |
| cn | below | every gap |  | 0.72 / 0.63 / 0.56 / 0.53 / 0.49 | 0.867 |  |
| cn | below | 3-6 points, 1 years | 1725 | 0.68 / 0.61 / 0.59 / 0.59 / 0.59 |  | yes |
| cn | below | 3-6 points, 2 years | 884 | 0.65 / 0.64 / 0.64 / 0.64 / 0.57 |  | yes |
| cn | below | 3-6 points, 3+ years | 695 | 0.66 / 0.64 / 0.64 / 0.56 / 0.56 |  | yes |
| cn | below | 6-12 points, 1 years | 1245 | 0.73 / 0.64 / 0.57 / 0.55 / 0.55 |  | yes |
| cn | below | 6-12 points, 2 years | 1005 | 0.79 / 0.77 / 0.77 / 0.74 / 0.64 |  | yes |
| cn | below | 6-12 points, 3+ years | 896 | 0.85 / 0.83 / 0.82 / 0.79 / 0.79 |  | yes |
| cn | below | 12+ points, 1 years | 1228 | 0.53 / 0.45 / 0.29 / 0.23 / 0.14 |  | yes |
| cn | below | 12+ points, 2 years | 1372 | 0.73 / 0.59 / 0.43 / 0.32 / 0.23 |  | yes |
| cn | below | 12+ points, 3+ years | 1166 | 0.75 / 0.62 / 0.55 / 0.52 / 0.52 |  | yes |
| us | above | every gap |  | 0.67 / 0.55 / 0.50 / 0.50 / 0.50 | 0.872 |  |
| us | above | 3-6 points, 1 years | 377 | 0.72 / 0.64 / 0.53 / 0.53 / 0.53 |  | yes |
| us | above | 3-6 points, 2 years | 170 | 0.78 / 0.76 / 0.76 / 0.76 / 0.66 |  | yes |
| us | above | 3-6 points, 3+ years | 78 | 0.95 / 0.82 / 0.82 / 0.82 / 0.66 |  | yes |
| us | above | 6-12 points, 1 years | 223 | 0.52 / 0.41 / 0.39 / 0.37 / 0.37 |  | yes |
| us | above | 6-12 points, 2 years | 145 | 0.65 / 0.62 / 0.57 / 0.57 / 0.57 |  | yes |
| us | above | 6-12 points, 3+ years | 94 | 0.84 / 0.70 / 0.66 / 0.64 / 0.56 |  | yes |
| us | above | 12+ points, 1 years | 151 | 0.30 / 0.22 / 0.20 / 0.20 / 0.20 |  | yes |
| us | above | 12+ points, 2 years | 112 | 0.64 / 0.38 / 0.38 / 0.38 / 0.38 |  | yes |
| us | above | 12+ points, 3+ years | 68 | 0.81 / 0.73 / 0.73 / 0.61 / 0.61 |  | yes |
| us | below | every gap |  | 0.49 / 0.33 / 0.24 / 0.24 / 0.14 | 0.678 |  |
| us | below | 3-6 points, 1 years | 298 | 0.57 / 0.31 / 0.31 / 0.24 / 0.14 |  | yes |
| us | below | 3-6 points, 2 years | 95 | 0.82 / 0.55 / 0.55 / 0.24 / 0.14 |  | yes |
| us | below | 3-6 points, 3+ years | 48 | 0.72 / 0.49 / 0.23 / 0.23 / 0.14 |  | yes |
| us | below | 6-12 points, 1 years | 207 | 0.38 / 0.21 / 0.16 / 0.16 / 0.14 |  | yes |
| us | below | 6-12 points, 2 years | 94 | 0.78 / 0.63 / 0.49 / 0.24 / 0.14 |  | yes |
| us | below | 6-12 points, 3+ years | 59 | 0.68 / 0.55 / 0.39 / 0.24 / 0.14 |  | yes |
| us | below | 12+ points, 1 years | 182 | 0.14 / 0.12 / 0.12 / 0.12 / 0.12 |  | yes |
| us | below | 12+ points, 2 years | 110 | 0.49 / 0.33 / 0.24 / 0.24 / 0.14 |  | general |
| us | below | 12+ points, 3+ years | 59 | 0.48 / 0.44 / 0.40 / 0.24 / 0.14 |  | yes |
| hk | above | every gap |  | 0.97 | 0.884 |  |
| hk | above | 3-6 points, 1 years | 391 | 1.00 |  | yes |
| hk | above | 3-6 points, 2 years | 156 | 1.00 |  | yes |
| hk | above | 3-6 points, 3+ years | 60 | 1.00 |  | yes |
| hk | above | 6-12 points, 1 years | 319 | 0.98 |  | yes |
| hk | above | 6-12 points, 2 years | 181 | 1.00 |  | yes |
| hk | above | 6-12 points, 3+ years | 92 | 1.00 |  | yes |
| hk | above | 12+ points, 1 years | 602 | 0.67 |  | yes |
| hk | above | 12+ points, 2 years | 412 | 0.84 |  | yes |
| hk | above | 12+ points, 3+ years | 220 | 1.00 |  | yes |
| hk | below | every gap |  | 0.72 | 0.850 |  |
| hk | below | 3-6 points, 1 years | 544 | 0.64 |  | yes |
| hk | below | 3-6 points, 2 years | 257 | 0.68 |  | yes |
| hk | below | 3-6 points, 3+ years | 131 | 0.69 |  | yes |
| hk | below | 6-12 points, 1 years | 437 | 0.67 |  | yes |
| hk | below | 6-12 points, 2 years | 373 | 0.74 |  | yes |
| hk | below | 6-12 points, 3+ years | 227 | 0.77 |  | yes |
| hk | below | 12+ points, 1 years | 761 | 0.67 |  | yes |
| hk | below | 12+ points, 2 years | 854 | 0.79 |  | yes |
| hk | below | 12+ points, 3+ years | 645 | 0.80 |  | yes |

### Before and after (development companies)

Value over price, before → after. The last four columns (without 万科 H, whose value sits at 0: below) show what each change adds **on top of the other three**: the
mean log change of the value with it on against with it switched back, and in brackets the mean size of that change
(one-off script, not committed: stage 36's even months, peers and fade.py's rates put back one at a time). The run
with nothing switched back equals `after37` exactly. They don't add up to the move where the changes act together.
(a) fresh brokers, (b) windows, (c) the young's margin, (d) margin gaps. (e) is PHM alone.

#### By market

| market | n | median | middle half | under 1/3 | over 3 | median move | a | b | c | d |
|---|---|---|---|---|---|---|---|---|---|---|
| cn | 39 → 39 | 1.04 → 1.08 | 0.54-1.88 → 0.37-1.91 | 0.15 → 0.26 | 0.13 → 0.13 | -2% | -0.02 (0.04) | -0.02 (0.02) | -0.23 (0.34) | -0.04 (0.04) |
| hk | 40 → 40 | 1.14 → 1.07 | 0.63-2.24 → 0.54-2.30 | 0.10 → 0.15 | 0.12 → 0.12 | +0% | +0.00 (0.01) | -0.01 (0.01) | -0.16 (0.26) | -0.00 (0.02) |
| us | 45 → 45 | 1.11 → 1.08 | 0.71-1.47 → 0.70-1.45 | 0.09 → 0.13 | 0.09 → 0.07 | -2% | +0.00 (0.00) | -0.01 (0.01) | -0.03 (0.12) | -0.03 (0.04) |

#### By type

| market | type | n | median | middle half | under 1/3 | over 3 | median move | a | b | c | d |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | bank | 2 → 2 | 1.55 → 1.55 | 1.53-1.56 → 1.53-1.56 | 0.00 → 0.00 | 0.00 → 0.00 | -0% | -0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| cn | broker | 1 → 1 | 0.75 → 0.75 | 0.75-0.75 → 0.75-0.75 | 0.00 → 0.00 | 0.00 → 0.00 | +0% | -0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| cn | cyclical | 6 → 6 | 1.75 → 1.76 | 0.95-1.83 → 0.95-1.83 | 0.00 → 0.00 | 0.17 → 0.17 | +0% | +0.00 (0.00) | -0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| cn | fast_grower | 8 → 8 | 0.70 → 1.21 | 0.52-1.95 → 0.46-2.28 | 0.12 → 0.25 | 0.12 → 0.12 | -1% | +0.02 (0.02) | -0.00 (0.01) | +0.08 (0.40) | -0.07 (0.07) |
| cn | income | 1 → 1 | 1.30 → 1.13 | 1.30-1.30 → 1.13-1.13 | 0.00 → 0.00 | 0.00 → 0.00 | -13% | -0.07 (0.07) | +0.00 (0.00) | +0.00 (0.00) | -0.06 (0.06) |
| cn | loss_making | 6 → 6 | 0.48 → 0.20 | 0.13-0.77 → 0.12-0.28 | 0.50 → 0.83 | 0.17 → 0.17 | -37% | +0.00 (0.00) | -0.01 (0.01) | -1.58 (1.66) | +0.00 (0.00) |
| cn | ordinary | 15 → 15 | 1.08 → 1.08 | 0.60-2.30 → 0.49-2.19 | 0.13 → 0.20 | 0.13 → 0.13 | -8% | -0.07 (0.08) | -0.04 (0.04) | +0.00 (0.00) | -0.07 (0.07) |
| hk | bank | 1 → 1 | 1.10 → 1.09 | 1.10-1.10 → 1.09-1.09 | 0.00 → 0.00 | 0.00 → 0.00 | -1% | -0.01 (0.01) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| hk | broker | 1 → 1 | 0.99 → 0.99 | 0.99-0.99 → 0.99-0.99 | 0.00 → 0.00 | 0.00 → 0.00 | -0% | -0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| hk | cyclical | 1 → 1 | 9.33 → 9.33 | 9.33-9.33 → 9.33-9.33 | 0.00 → 0.00 | 1.00 → 1.00 | +0% | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| hk | fast_grower | 7 → 7 | 1.59 → 2.46 | 1.19-2.57 → 1.20-3.00 | 0.00 → 0.14 | 0.29 → 0.29 | +3% | -0.00 (0.00) | +0.00 (0.00) | -0.13 (0.55) | +0.01 (0.01) |
| hk | holding | 1 → 1 | 2.48 → 2.73 | 2.48-2.48 → 2.73-2.73 | 0.00 → 0.00 | 0.00 → 0.00 | +10% | +0.00 (0.00) | -0.00 (0.00) | +0.00 (0.00) | +0.09 (0.09) |
| hk | insurer | 2 → 2 | 1.87 → 1.83 | 1.70-2.05 → 1.64-2.01 | 0.00 → 0.00 | 0.00 → 0.00 | -3% | -0.03 (0.03) | +0.01 (0.01) | +0.00 (0.00) | +0.00 (0.00) |
| hk | loss_making | 11 → 11 | 0.61 → 0.45 | 0.31-0.78 → 0.27-0.56 | 0.27 → 0.36 | 0.00 → 0.00 | -20% | +0.01 (0.01) | -0.04 (0.04) | -0.41 (0.50) | +0.00 (0.00) |
| hk | ordinary | 16 → 16 | 1.63 → 1.66 | 0.82-2.68 → 0.83-2.36 | 0.06 → 0.06 | 0.12 → 0.12 | +2% | +0.01 (0.01) | -0.00 (0.00) | -0.08 (0.08) | -0.01 (0.05) |
| us | bank | 3 → 3 | 1.11 → 1.15 | 1.11-1.24 → 1.14-1.25 | 0.00 → 0.00 | 0.00 → 0.00 | +2% | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.01 (0.02) |
| us | cyclical | 2 → 2 | 1.50 → 1.46 | 1.46-1.53 → 1.43-1.50 | 0.00 → 0.00 | 0.00 → 0.00 | -2% | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | -0.02 (0.02) |
| us | fast_grower | 2 → 2 | 1.13 → 1.25 | 1.05-1.21 → 1.20-1.29 | 0.00 → 0.00 | 0.00 → 0.00 | +11% | +0.00 (0.00) | -0.00 (0.00) | +0.09 (0.09) | +0.01 (0.03) |
| us | income | 5 → 5 | 1.29 → 1.30 | 0.71-1.31 → 0.70-1.31 | 0.00 → 0.00 | 0.00 → 0.00 | -0% | +0.00 (0.00) | +0.00 (0.01) | +0.00 (0.00) | -0.00 (0.00) |
| us | insurer | 2 → 2 | 1.21 → 1.33 | 1.09-1.34 → 1.14-1.51 | 0.00 → 0.00 | 0.00 → 0.00 | +7% | +0.00 (0.00) | -0.00 (0.00) | +0.00 (0.00) | +0.07 (0.07) |
| us | loss_making | 6 → 6 | 1.48 → 0.69 | 0.68-2.41 → 0.36-1.84 | 0.17 → 0.17 | 0.17 → 0.00 | -20% | +0.00 (0.00) | -0.03 (0.03) | -0.37 (0.73) | -0.02 (0.02) |
| us | ordinary | 24 → 24 | 1.00 → 0.97 | 0.50-1.49 → 0.62-1.49 | 0.12 → 0.21 | 0.12 → 0.12 | -3% | +0.00 (0.00) | -0.00 (0.01) | +0.04 (0.04) | -0.06 (0.06) |
| us | reit | 1 → 1 | 0.93 → 0.93 | 0.93-0.93 → 0.93-0.93 | 0.00 → 0.00 | 0.00 → 0.00 | +0% | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | -0.00 (0.00) |

#### By size (thirds)

| market | size | n | median | middle half | under 1/3 | over 3 | median move | a | b | c | d |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | high | 14 → 14 | 0.65 → 0.94 | 0.32-1.72 → 0.31-1.85 | 0.29 → 0.29 | 0.14 → 0.21 | -0% | -0.01 (0.03) | -0.02 (0.02) | -0.37 (0.66) | -0.03 (0.03) |
| cn | low | 14 → 14 | 1.58 → 1.60 | 0.71-2.59 → 0.50-2.35 | 0.07 → 0.21 | 0.21 → 0.14 | -4% | -0.00 (0.01) | -0.00 (0.00) | -0.17 (0.19) | -0.04 (0.04) |
| cn | mid | 11 → 11 | 1.04 → 0.69 | 0.71-1.49 → 0.41-1.47 | 0.09 → 0.27 | 0.00 → 0.00 | -4% | -0.07 (0.08) | -0.03 (0.03) | -0.12 (0.12) | -0.06 (0.06) |
| hk | high | 14 → 14 | 1.54 → 1.52 | 1.00-2.42 → 1.01-2.59 | 0.07 → 0.07 | 0.14 → 0.21 | +2% | +0.00 (0.01) | +0.00 (0.00) | +0.05 (0.05) | -0.01 (0.05) |
| hk | low | 13 → 13 | 1.04 → 0.76 | 0.66-1.80 → 0.48-2.54 | 0.08 → 0.08 | 0.08 → 0.08 | +0% | +0.01 (0.01) | -0.02 (0.02) | -0.26 (0.39) | +0.01 (0.01) |
| hk | mid | 13 → 13 | 0.74 → 0.64 | 0.38-1.96 → 0.29-2.04 | 0.15 → 0.31 | 0.15 → 0.08 | -13% | +0.00 (0.00) | -0.01 (0.02) | -0.30 (0.37) | +0.01 (0.01) |
| us | high | 15 → 15 | 1.30 → 1.15 | 1.03-1.40 → 0.95-1.33 | 0.07 → 0.07 | 0.07 → 0.00 | -2% | +0.00 (0.00) | -0.01 (0.01) | -0.10 (0.24) | -0.04 (0.05) |
| us | low | 16 → 16 | 1.10 → 1.17 | 0.66-1.58 → 0.65-1.62 | 0.12 → 0.12 | 0.12 → 0.12 | -0% | +0.00 (0.00) | -0.00 (0.01) | +0.07 (0.07) | -0.02 (0.05) |
| us | mid | 14 → 14 | 0.94 → 0.94 | 0.66-1.19 → 0.44-1.19 | 0.07 → 0.21 | 0.07 → 0.07 | -2% | +0.00 (0.00) | -0.01 (0.01) | -0.05 (0.05) | -0.03 (0.03) |

#### By growth (thirds)

| market | growth | n | median | middle half | under 1/3 | over 3 | median move | a | b | c | d |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | high | 14 → 14 | 0.76 → 0.61 | 0.51-1.79 → 0.23-2.01 | 0.21 → 0.36 | 0.07 → 0.07 | -3% | -0.00 (0.03) | -0.02 (0.02) | -0.06 (0.35) | -0.04 (0.04) |
| cn | low | 12 → 12 | 1.53 → 1.45 | 0.74-2.59 → 0.67-2.48 | 0.08 → 0.17 | 0.25 → 0.25 | -0% | -0.01 (0.01) | -0.00 (0.00) | -0.07 (0.09) | -0.02 (0.02) |
| cn | mid | 13 → 13 | 1.04 → 0.69 | 0.66-1.58 → 0.52-1.57 | 0.15 → 0.23 | 0.08 → 0.08 | -0% | -0.06 (0.07) | -0.02 (0.03) | -0.56 (0.56) | -0.06 (0.06) |
| hk | high | 13 → 13 | 0.99 → 0.99 | 0.38-1.59 → 0.44-2.46 | 0.08 → 0.23 | 0.15 → 0.15 | +1% | -0.00 (0.00) | -0.02 (0.03) | -0.11 (0.39) | +0.00 (0.00) |
| hk | low | 13 → 13 | 1.10 → 1.09 | 0.85-2.48 → 0.73-2.72 | 0.15 → 0.15 | 0.08 → 0.08 | +2% | +0.01 (0.01) | -0.00 (0.00) | -0.10 (0.11) | -0.01 (0.06) |
| hk | mid | 13 → 13 | 1.52 → 1.46 | 0.64-2.25 → 0.63-2.20 | 0.08 → 0.08 | 0.15 → 0.15 | -4% | +0.00 (0.01) | -0.00 (0.01) | -0.28 (0.28) | +0.00 (0.00) |
| us | high | 14 → 14 | 0.97 → 0.94 | 0.70-1.30 → 0.36-1.27 | 0.14 → 0.21 | 0.00 → 0.00 | +0% | +0.00 (0.00) | -0.02 (0.02) | -0.14 (0.24) | +0.00 (0.03) |
| us | low | 14 → 14 | 1.02 → 1.10 | 0.69-1.58 → 0.68-1.59 | 0.14 → 0.14 | 0.14 → 0.07 | -2% | +0.00 (0.00) | -0.00 (0.01) | -0.03 (0.06) | -0.01 (0.01) |
| us | mid | 14 → 14 | 1.20 → 1.11 | 0.90-1.76 → 0.88-1.64 | 0.00 → 0.07 | 0.14 → 0.14 | -3% | +0.00 (0.00) | +0.00 (0.00) | +0.06 (0.06) | -0.08 (0.09) |

#### By margin (thirds)

| market | margin | n | median | middle half | under 1/3 | over 3 | median move | a | b | c | d |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | high | 14 → 14 | 1.47 → 1.49 | 0.58-1.86 → 0.57-1.84 | 0.07 → 0.07 | 0.07 → 0.07 | -0% | +0.01 (0.01) | +0.00 (0.00) | +0.00 (0.00) | -0.04 (0.04) |
| cn | low | 12 → 12 | 0.73 → 0.48 | 0.45-1.10 → 0.22-1.88 | 0.25 → 0.50 | 0.08 → 0.17 | -4% | +0.00 (0.01) | -0.01 (0.01) | -0.74 (1.10) | -0.01 (0.01) |
| cn | mid | 13 → 13 | 1.30 → 1.13 | 0.70-2.08 → 0.52-2.06 | 0.15 → 0.23 | 0.23 → 0.15 | -9% | -0.08 (0.09) | -0.04 (0.04) | +0.00 (0.00) | -0.08 (0.08) |
| hk | high | 14 → 14 | 1.45 → 1.47 | 1.00-2.42 → 1.00-2.60 | 0.07 → 0.07 | 0.07 → 0.14 | +2% | +0.00 (0.01) | +0.00 (0.00) | +0.00 (0.00) | -0.01 (0.05) |
| hk | low | 13 → 13 | 0.61 → 0.45 | 0.34-0.66 → 0.25-0.55 | 0.23 → 0.38 | 0.00 → 0.00 | -21% | +0.01 (0.01) | -0.03 (0.03) | -0.56 (0.63) | +0.00 (0.00) |
| hk | mid | 13 → 13 | 1.80 → 2.04 | 1.52-4.51 → 1.46-2.73 | 0.00 → 0.00 | 0.31 → 0.23 | +2% | -0.00 (0.00) | +0.00 (0.00) | +0.04 (0.19) | +0.01 (0.01) |
| us | high | 15 → 15 | 1.29 → 1.31 | 1.09-1.44 → 1.10-1.42 | 0.00 → 0.00 | 0.07 → 0.07 | -0% | +0.00 (0.00) | +0.00 (0.00) | +0.06 (0.06) | -0.01 (0.04) |
| us | low | 15 → 15 | 0.97 → 1.00 | 0.67-2.33 → 0.37-1.86 | 0.07 → 0.20 | 0.20 → 0.13 | -3% | +0.00 (0.00) | -0.02 (0.02) | -0.14 (0.30) | -0.03 (0.03) |
| us | mid | 15 → 15 | 0.93 → 0.83 | 0.44-1.34 → 0.42-1.20 | 0.20 → 0.20 | 0.00 → 0.00 | -2% | +0.00 (0.00) | +0.00 (0.01) | +0.00 (0.00) | -0.06 (0.06) |

| | CN | US | HK |
|---|---|---|---|
| value-weighted total over price (sampling weights) | 2.36 → 2.33 | 1.12 → 1.04 | 1.60 → 1.75 |
| slope of log value over price per tenfold size | -0.35 → -0.39 | -0.29 → -0.35 | +0.16 → +0.33 |
| per 10 points of growth | -0.11 → -0.03 | -0.02 → -0.02 | +0.05 → +0.04 |
| per 10 points of margin | +0.19 → +0.53 | +0.05 → +0.05 | +0.21 → +0.29 |
| long-run margin at its quartiles: median size of the move | 32% → 28% | 19% → 18% | 42% → 27-28% |
| highest method over lowest, median | 1.95 → 2.24 | 1.73 → 1.85 | 2.16 → 2.35 |

This table is from values_after37.md, so its US column counts PHM (46 companies; the median is then 1.11).

What moved each group:
- **(c) moves the most, and only the young.** The loss-makers' median falls in all three markets (CN 0.48 → 0.20, HK
  0.61 → 0.45, US 1.48 → 0.69): their closest profitable companies earn less than their industry's median did. Fast
  growers with a loss year go both ways (CN's median 0.70 → 1.21, HK's 1.59 → 2.46, with a single company moving a
  median of 7-8). In CN the history above backs the direction. In HK and the US it doesn't settle it. A value far
  below the price also rests on the rate and the growth method (stages 38 and 39).
- **(d) takes ordinary companies down** (on average CN -7%, US -6%, HK -1%): margins above their median fade faster than
  at stage 26's rates. The largest moves are big gaps that have just opened or lasted a short time: 永鼎股份 600105 -42% (a forecast
  operating margin 21 points above its median), 太古地产 01972 -37% (31 points), T-Mobile -37%. It raises Amazon 10%.
  Financials read the general rate (their ROE, and the market's implied return): under 4% for all but Heritage Insurance
  (HRTG) +16%.
- **(a) moves a few companies a lot and most hardly at all**: in CN 300136 -35%, 300567 -23%, 301269 -15%, where the
  brokers since the results forecast less than the six-month average; in HK 02865 +13% and 00981 +12%. Of the 47 CN
  development lines (the spot checks among them) 24 have 3 or more fresh brokers, 11 one or two, 5 none and 7 no
  dates. It can't move the US, or the HK lines on Yahoo's average.
- **(b) moves values by 1-2% on average**, 3-4% for CN's ordinary companies and the loss-makers of HK and the US: less
  of next year's larger quarters falls into a fast grower's windows. The largest, apart from 万科 H: 300567 -23%, 301269
  -16%, Honda -13%, 云知声 -11%. An earlier version, with one pattern of profit this year and revenue's later, moved
  the dividend model wrongly (PLAN.md); that was fixed before these tables.
- **(e)** PHM had no value (a TypeError); now 158.73 against 134.49, 持有. With 4 years of operating margins (Yahoo's)
  it counts as young and takes its closest companies' 12.4%, though it has been profitable for ten years: the test
  reads operating margins only. Its R&D is unknown and only 3 of the 10 are homebuilders: sector-wide matching by gross
  margin can bring in companies from other industries.
- **Trimble's** 2026 forecast, dropped because its year ended on 2026-01-02, counts again (28.40 → 26.52 in all, 持有).
- **Ratings:** 15 of 128 rated development companies change: 6 from 持有 to 买入, 8 from 持有 to 卖出 and 1 from 卖出 to
  持有. The largest change by itself is (c) for 9, (d) for 3, (a) for 2 and (b) for 1.
- **The spread isn't smaller.** More companies are under a third of the price (CN 0.15 → 0.26, HK 0.10 → 0.15, US 0.09
  → 0.13); the methods disagree a little more: the DCF moved, the multiples didn't. Closeness to the price isn't the
  aim, and nothing was changed because of it.
- **A jump at zero, not new:** 万科 H (02202, price 1.81) owes 309bn against 18bn of market value, so its DCF sits at
  about 0: 0.0001 now (0.002 before). With (b) switched off the DCF is 0, EV/Sales stands in (rating.main_of) and the
  value is 11.89. It was 12.24 in an earlier run, with the unknown R&D counted as 0. Noted in entry 41, which combines the methods.

### The spot checks (never in the tables; held ones were valued as in stage 36)

| market | code | split | type | price | before | after | rating | a | b | c | d |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | 688180 | held | loss_making | 26.66 | 11.78 | 11.54 | 持有 → 卖出 | -0.00 | -0.01 | -0.02 | +0.00 |
| cn | 002594 | dev | fast_grower | 75.30 | 143.34 | 138.57 | 持有 | -0.01 | -0.02 | +0.00 | -0.01 |
| cn | 000858 | dev | income | 72.13 | 118.93 | 116.69 | 买入 | -0.01 | +0.00 | +0.00 | -0.01 |
| cn | 600036 | held | bank | 42.09 | 62.42 | 62.08 | 买入 | -0.00 | +0.00 | +0.00 | -0.00 |
| cn | 600276 | held | ordinary | 48.78 | 35.13 | 35.57 | 卖出 | +0.02 | -0.00 | +0.00 | -0.01 |
| cn | 600519 | dev | ordinary | 1460.39 | 1813.41 | 1821.63 | 持有 | +0.00 | +0.00 | +0.00 | -0.00 |
| cn | 601088 | dev | income | 49.57 | 53.07 | 52.62 | 持有 | -0.01 | -0.00 | +0.00 | +0.00 |
| cn | 601318 | dev | insurer | 56.42 | 68.43 | 69.98 | 持有 | +0.02 | +0.01 | +0.00 | +0.00 |
| cn | 688235 | held | fast_grower | 296.17 | 151.81 | 208.34 | 卖出 | +0.01 | +0.00 | +0.30 | +0.00 |
| cn | 688795 | dev | loss_making | 318.71 | 68.34 | 73.86 | 卖出 | +0.06 | -0.10 | +0.11 | +0.00 |
| us | SNOW | dev | loss_making | 276.29 | 91.65 | 33.26 | 卖出 | +0.00 | +0.03 | -1.00 | -0.02 |
| us | AAPL | dev | ordinary | 358.54 | 278.82 | 275.13 | 卖出 | +0.00 | +0.00 | +0.00 | -0.01 |
| us | AMZN | dev | ordinary | 254.12 | 155.72 | 168.75 | 卖出 | +0.00 | -0.02 | +0.00 | +0.10 |
| us | BABA | held | ordinary | 89.68 | 138.19 | 136.52 | 买入 | +0.00 | -0.02 | +0.00 | +0.01 |
| us | JPM | held | bank | 322.96 | 381.73 | 380.36 | 持有 | +0.00 | -0.00 | +0.00 | -0.00 |
| us | LLY | dev | fast_grower | 1392.38 | 792.32 | 749.87 | 卖出 | +0.00 | -0.01 | +0.00 | -0.04 |
| us | MU | held | cyclical | 646.95 | 760.06 | 752.78 | 持有 | +0.00 | +0.00 | +0.00 | -0.01 |
| us | NVDA | dev | fast_grower | 150.49 | 562.10 | 432.05 | 买入 | +0.00 | -0.04 | +0.00 | -0.22 |
| us | NVO | dev | fast_grower | 41.07 | 148.59 | 144.60 | 买入 | +0.00 | +0.00 | +0.00 | -0.03 |
| us | O | dev | reit | 60.51 | 61.77 | 61.59 | 持有 | +0.00 | -0.00 | +0.00 | -0.00 |
| us | PLTR | dev | fast_grower | 172.17 | 28.83 | 36.15 | 卖出 | +0.00 | -0.02 | +0.26 | -0.02 |
| us | TSM | held | ordinary | 353.34 | 511.65 | 476.32 | 买入 | +0.00 | -0.03 | +0.00 | -0.04 |
| hk | 00700 | dev | ordinary | 357.60 | 469.74 | 471.29 | 持有 | +0.00 | -0.00 | +0.00 | +0.00 |
| hk | 00823 | dev | reit | 39.72 | 53.79 | 53.79 | 买入 | +0.00 | +0.00 | +0.00 | +0.00 |
| hk | 01211 | dev | fast_grower | 59.40 | 105.35 | 104.15 | 持有 | -0.01 | -0.02 | +0.00 | +0.02 |
| hk | 02318 | held | insurer | 53.85 | 63.89 | 64.92 | 持有 | +0.02 | +0.01 | +0.00 | +0.00 |
| hk | 03968 | dev | bank | 51.70 | 58.47 | 58.38 | 持有 | -0.00 | +0.00 | +0.00 | +0.00 |

- **688795 (68.34 → 73.86, 卖出):** its 2 brokers since Q3's results forecast more (2027 EPS 2.50 against the average's
  1.48), +6%. Its 2026 revenue forecast is marked (0.54bn left for Q4, after 1.55bn in Q3), and the windows use last
  year's pattern, -9%. Its closest companies (海光, 圣邦, Marvell, AMD and others) earn 17.6%, against 15.9%, +12%. The
  fresh EPS sits beside an older revenue average (no free source has revenue by broker), so the second window's
  margin (25%) is overstated, and fades to 17.6% by year 5.
- **NVIDIA (562.10 → 432.05, 买入):** its operating-margin gap of 24 points (18 after tax) has lasted 3 years or more.
  Such gaps keep 35% by year 10 (from year 1) where stage 26 kept 78%, so the year-10 margin is 43% instead of 54%,
  -20%. The windows take 4%. Its forecasts have no dates. Its value still rests on the growth paths (stage 38) and the
  rate (stage 39).
- **Novo Nordisk (148.59 → 144.60, 买入):** (d) -3%: a new 3-point gap below its median. It is still 3.5 times its
  price: the growth band's step (stage 38). The rest-of-year check doesn't run on it (no figures for last year's same
  months), so its forecast isn't marked.
- **君实生物 A (688180, held; 11.78 → 11.54) goes from 持有 to 卖出**, the one spot check whose rating changes. Its value
  moves 2%, and with (c) switched off it is 持有. Its closest companies' margin quartiles are narrower (6.5-28.7%
  against 10.4-46.2%), so bear to bull is 4.4-15.0 instead of 1.4-16.7 and its uncertainty very high instead of extreme.
  卖出 then starts at 1.75 times fair value instead of 4, and the price (26.66) is 2.45 times.
- **Snowflake (91.65 → 33.26):** (c): its closest profitable companies (Okta, Workday, Guidewire, Synopsys and others) earn 9.6%.
  **Palantir (28.83 → 36.15)** and **百济神州 A (151.81 → 208.34):** (c) raises them (Palantir's earn 32.6%: Fortinet,
  Salesforce, Microsoft and others).
- **Amazon +8%** and **TSMC -7%** ((b) and (d)), **Lilly -5%** ((b) and (d)). The rest move by under 4%.

### What this can't answer

- Whether fresh forecasts, the windows or the bounds make *forecasts* more accurate: no dated consensus was kept before 2026.
- Whether (c) helps in the US, or with R&D, on companies that were young: there is no history of either.
- The held-out companies: stage 42.

## 37. Stage 38: one growth model for every company (2026-12-01; backtest/growth.py, backtest/bench.py)

PLAN.md "Forecast" ("Since stage 38") has the model, its reasons, sources and limits. This section has what the choices
rest on and what they change. Only development companies are predicted or tabled (`bench.held`); the spot checks are
listed apart. **The held-out companies' own past years are among the comparable companies**, as market facts (noted in
entry 42). Every choice was made before any valuation was run with it, except those of the stage review's fixes (the last
part of "Nothing steps" and "Whose margin after a loss?": a test or the review's figures decided them, no spot check)
and three, each after seeing a value: the range a
growing company's share rises over (Micron's value), when a DCF gives way (the values that fell to about 0; the rule
first tried was taken out again), and keeping the analysts and the moat in the bear and bull (Tencent's rating changed
when its range lost them, for a reason that has nothing to do with growth). Commands:

    STOCKREPORT_DATA=data/backtest/bench/frozen uv run python -m backtest.growth compare|average|cycle|losses
    uv run python -m backtest.bench values --label after38

`values --label before38`, run before any change, equals `after37` on all 160 rows. One input was added to the frozen
root, the World Bank's GDP table (`research/gdp.csv`, 2026-12-01), which the earlier code doesn't read; the IMF's growth
ahead is in config.toml. backtest/growth.py reads the frozen listings to know which US filers are held out. Its first
runs read the main checkout's copy, where 17 tickers differ: the same draw then predicted 736 US companies instead of
753, so the US figures moved.

### The weights

A past company-year stands in for a company and its outcome, revenue over GDP 5 and 10 (HK 7) years on, is compared with the spread of
what its comparable companies did, its own rows left out, by the continuous ranked probability score (lower is better)
of the log multiples; a failure counts as 0.1 times. The table has each rule's score less the chosen one's (100
companies, 5 times the gap in growth, 3 times in size, one year's growth): above 0 is worse. In brackets is the standard
error, with each company counted once.

All:

| rule | CN (838 companies), 5 years | US (753 companies), 5 years | HK (1000 companies), 5 years | CN, 10 years | US, 10 years | HK, 7 years |
|---|---|---|---|---|---|---|
| 60 companies | +0.0019 (0.0008) | +0.0018 (0.0017) | +0.0014 (0.0008) | +0.0032 (0.0011) | +0.0038 (0.0017) | +0.0015 (0.0010) |
| 200 companies | -0.0018 (0.0008) | +0.0024 (0.0019) | -0.0007 (0.0010) | -0.0019 (0.0011) | +0.0018 (0.0021) | -0.0005 (0.0011) |
| 400 companies | -0.0020 (0.0013) | +0.0082 (0.0033) | +0.0018 (0.0019) | -0.0010 (0.0017) | +0.0066 (0.0036) | +0.0024 (0.0021) |
| speed 1 | +0.0009 (0.0011) | +0.0042 (0.0016) | -0.0003 (0.0013) | +0.0004 (0.0015) | +0.0050 (0.0018) | +0.0018 (0.0015) |
| speed 2 | +0.0007 (0.0007) | +0.0014 (0.0009) | -0.0005 (0.0008) | +0.0004 (0.0010) | +0.0018 (0.0010) | +0.0006 (0.0008) |
| speed 10 | -0.0006 (0.0005) | +0.0003 (0.0006) | -0.0001 (0.0004) | +0.0003 (0.0008) | +0.0004 (0.0006) | -0.0001 (0.0004) |
| no size reach | +0.0010 (0.0009) | -0.0045 (0.0033) | +0.0003 (0.0015) | +0.0013 (0.0008) | -0.0021 (0.0031) | +0.0010 (0.0020) |
| size alone | +0.0067 (0.0028) | +0.0152 (0.0036) | +0.0052 (0.0026) | +0.0046 (0.0033) | +0.0157 (0.0040) | +0.0065 (0.0028) |
| growth alone | +0.0188 (0.0043) | +0.0209 (0.0094) | +0.0108 (0.0032) | +0.0245 (0.0051) | +0.0277 (0.0092) | +0.0113 (0.0039) |
| 2 years' growth | +0.0020 (0.0024) | -0.0002 (0.0028) | -0.0037 (0.0022) | +0.0024 (0.0029) | -0.0016 (0.0029) | -0.0013 (0.0025) |
| 3 years' growth | -0.0007 (0.0027) | +0.0003 (0.0030) | -0.0021 (0.0024) | -0.0058 (0.0034) | -0.0024 (0.0033) | -0.0031 (0.0028) |
| bands (stage 25) | -0.0005 (0.0030) | +0.0039 (0.0071) | +0.0047 (0.0033) | +0.0006 (0.0037) | +0.0012 (0.0068) | +0.0038 (0.0043) |

Largest tenth:

| rule | CN (182 companies), 5 years | US (120 companies), 5 years | HK (110 companies), 5 years | CN, 10 years | US, 10 years | HK, 7 years |
|---|---|---|---|---|---|---|
| 60 companies | +0.0022 (0.0014) | +0.0004 (0.0013) | +0.0028 (0.0013) | +0.0019 (0.0023) | +0.0012 (0.0012) | +0.0016 (0.0023) |
| 200 companies | -0.0010 (0.0014) | +0.0017 (0.0017) | -0.0006 (0.0009) | +0.0030 (0.0022) | +0.0037 (0.0020) | +0.0001 (0.0029) |
| 400 companies | -0.0010 (0.0020) | +0.0039 (0.0024) | -0.0006 (0.0009) | +0.0059 (0.0028) | +0.0060 (0.0026) | +0.0001 (0.0029) |
| speed 1 | +0.0025 (0.0016) | +0.0016 (0.0012) | -0.0005 (0.0008) | +0.0041 (0.0022) | +0.0024 (0.0014) | +0.0009 (0.0019) |
| speed 2 | +0.0013 (0.0011) | +0.0003 (0.0006) | -0.0002 (0.0006) | +0.0024 (0.0015) | +0.0009 (0.0009) | +0.0008 (0.0008) |
| speed 10 | -0.0008 (0.0010) | -0.0007 (0.0005) | +0.0001 (0.0001) | -0.0003 (0.0014) | +0.0001 (0.0009) | +0.0000 (0.0002) |
| no size reach | +0.0001 (0.0010) | -0.0018 (0.0021) | +0.0025 (0.0011) | +0.0002 (0.0011) | -0.0004 (0.0025) | -0.0062 (0.0041) |
| size alone | +0.0026 (0.0028) | +0.0047 (0.0028) | -0.0001 (0.0013) | +0.0070 (0.0032) | +0.0055 (0.0023) | +0.0013 (0.0030) |
| growth alone | +0.0304 (0.0079) | +0.0073 (0.0133) | +0.0537 (0.0086) | +0.0236 (0.0087) | +0.0261 (0.0152) | +0.0270 (0.0143) |
| 2 years' growth | +0.0008 (0.0019) | +0.0004 (0.0021) | +0.0004 (0.0009) | +0.0052 (0.0026) | +0.0022 (0.0014) | -0.0026 (0.0032) |
| 3 years' growth | -0.0002 (0.0026) | +0.0019 (0.0022) | -0.0003 (0.0006) | +0.0059 (0.0034) | +0.0021 (0.0020) | -0.0075 (0.0036) |
| bands (stage 25) | +0.0014 (0.0032) | -0.0014 (0.0060) | +0.0185 (0.0066) | +0.0087 (0.0044) | +0.0031 (0.0062) | -0.0053 (0.0139) |

20%+ over gdp:

| rule | CN (272 companies), 5 years | US (264 companies), 5 years | HK (205 companies), 5 years | CN, 10 years | US, 10 years | HK, 7 years |
|---|---|---|---|---|---|---|
| 60 companies | +0.0018 (0.0019) | +0.0028 (0.0033) | +0.0007 (0.0023) | +0.0015 (0.0026) | +0.0069 (0.0036) | +0.0021 (0.0025) |
| 200 companies | -0.0016 (0.0020) | -0.0026 (0.0039) | +0.0029 (0.0026) | -0.0008 (0.0026) | -0.0037 (0.0043) | +0.0001 (0.0028) |
| 400 companies | -0.0015 (0.0032) | -0.0001 (0.0066) | +0.0043 (0.0054) | -0.0019 (0.0042) | -0.0027 (0.0076) | -0.0000 (0.0055) |
| speed 1 | +0.0019 (0.0025) | +0.0001 (0.0030) | +0.0015 (0.0029) | -0.0003 (0.0036) | +0.0023 (0.0035) | -0.0002 (0.0030) |
| speed 2 | +0.0002 (0.0016) | +0.0001 (0.0016) | +0.0004 (0.0014) | -0.0016 (0.0023) | +0.0006 (0.0019) | -0.0003 (0.0013) |
| speed 10 | -0.0003 (0.0012) | -0.0012 (0.0008) | -0.0000 (0.0002) | +0.0011 (0.0016) | -0.0007 (0.0009) | -0.0001 (0.0002) |
| no size reach | -0.0019 (0.0012) | -0.0034 (0.0072) | -0.0071 (0.0053) | -0.0008 (0.0019) | -0.0005 (0.0071) | -0.0073 (0.0070) |
| size alone | +0.0085 (0.0065) | +0.0106 (0.0069) | +0.0093 (0.0075) | +0.0036 (0.0074) | +0.0102 (0.0081) | +0.0029 (0.0069) |
| growth alone | +0.0083 (0.0074) | +0.0502 (0.0200) | -0.0011 (0.0088) | +0.0137 (0.0093) | +0.0500 (0.0201) | -0.0087 (0.0108) |
| 2 years' growth | -0.0014 (0.0049) | -0.0105 (0.0058) | +0.0022 (0.0053) | -0.0010 (0.0062) | -0.0071 (0.0069) | +0.0017 (0.0057) |
| 3 years' growth | -0.0083 (0.0059) | -0.0034 (0.0062) | +0.0041 (0.0060) | -0.0050 (0.0076) | -0.0079 (0.0075) | -0.0088 (0.0067) |
| bands (stage 25) | -0.0086 (0.0060) | +0.0202 (0.0160) | +0.0059 (0.0103) | -0.0060 (0.0083) | +0.0247 (0.0156) | -0.0132 (0.0136) |

- **Size and growth both matter.** Over 5 years size alone is worse for all companies in all three markets (2.4, 4.2 and 2.0
  standard errors in CN, the US and HK), and so is growth alone (4.4, 2.2 and 3.4), most for the largest of CN and HK
  (3.8 and 6.2). A first run, before the faults below were fixed, had growth alone best for the
  largest 2% of the US: 128 rows from 38 companies, some of them breaks in the data, not growth.
- **The number and the weight on growth hardly matter:** 2 and 10 are within 1.8 standard errors of 5 for all companies.
  60 companies are worse over the last horizon (2.9, 2.2 and 1.5), and 400 in the US (2.5 at 5 years) and for the
  largest of CN and the US at the last horizon (2.1 and 2.3). 200 is slightly better in CN (2.2 at 5 years). Theising, Wied and Ziggel (2022) also find that their class's size
  matters little.
- **The weights don't predict better than stage 25's bands overall.** For all companies the bands are within 1.4
  standard errors in every market. For the largest, the weights do better in HK at 5 years (2.8) and not at 7, and in
  CN at 10 years (2.0). A first run, on the history before its faults
  were fixed and other samples, had the weights better in the US by about 2 standard errors; that didn't hold. The
  reason for the weights is that nothing steps.
- **Three years' growth is slightly better over the last horizon** in all three markets (1.7, 0.7 and 1.1 standard
  errors) and isn't used (PLAN.md).
- **The size limit isn't there to predict better.** Without it, the US is slightly better (1.4 standard errors at 5
  years, 0.7 at 10). With it, HK's largest are better at 5 years (2.3) and worse at 7 (1.5). Entry 38(b) asks for it.

Without a size limit, how many times smaller than the company its smallest comparable company is, for the middle 80%
of companies by size. The limit of 3 follows the 90th percentile:

| market | median | 90th percentile | 95th |
|---|---|---|---|
| cn | 1.21 | 1.55 | 2.05 |
| us | 1.52 | 3.11 | 5.76 |
| hk | 1.65 | 3.41 | 6.71 |

### Mean, trimmed mean or median

The comparable companies' revenue multiple over the last measured year (10; HK 7), over the company-years
predicted, summed, against what those companies did: 1 is right. In brackets are the 5th and 95th percentiles of 400
resamples of companies. The start years are the same on both sides, so it doesn't test whether the next decade is like
the last.

| market | companies predicted | n | mean | trimmed 10% each side | trimmed top 10% | median |
|---|---|---|---|---|---|---|
| cn | all | 2477 | 0.84 (0.70-1.00) | 0.55 (0.45-0.66) | 0.50 (0.42-0.59) | 0.46 (0.38-0.56) |
| cn | small third | 1062 | 0.71 (0.55-0.99) | 0.42 (0.32-0.57) | 0.38 (0.29-0.52) | 0.34 (0.25-0.46) |
| cn | middle third | 984 | 1.04 (0.94-1.13) | 0.74 (0.67-0.81) | 0.66 (0.61-0.72) | 0.63 (0.58-0.69) |
| cn | large third | 827 | 1.06 (0.98-1.15) | 0.82 (0.76-0.88) | 0.74 (0.68-0.80) | 0.72 (0.67-0.78) |
| cn | largest tenth | 250 | 1.06 (0.97-1.15) | 0.90 (0.83-0.98) | 0.81 (0.75-0.88) | 0.81 (0.75-0.89) |
| cn | 20%+ over GDP | 940 | 0.91 (0.70-1.16) | 0.56 (0.43-0.73) | 0.50 (0.38-0.66) | 0.44 (0.33-0.59) |
| cn | 0-20% over GDP | 1391 | 1.01 (0.94-1.09) | 0.73 (0.68-0.78) | 0.66 (0.61-0.71) | 0.63 (0.59-0.68) |
| cn | below GDP | 1647 | 0.71 (0.51-0.96) | 0.46 (0.32-0.65) | 0.41 (0.30-0.57) | 0.38 (0.28-0.55) |
| us | all | 1862 | 1.02 (0.73-1.45) | 0.36 (0.27-0.51) | 0.32 (0.24-0.47) | 0.26 (0.18-0.37) |
| us | small third | 798 | 1.01 (0.67-1.74) | 0.18 (0.12-0.30) | 0.16 (0.10-0.26) | 0.07 (0.04-0.11) |
| us | middle third | 672 | 1.09 (0.91-1.27) | 0.74 (0.63-0.86) | 0.66 (0.55-0.77) | 0.63 (0.53-0.74) |
| us | large third | 553 | 1.00 (0.93-1.07) | 0.86 (0.80-0.93) | 0.78 (0.73-0.85) | 0.81 (0.76-0.87) |
| us | largest tenth | 144 | 0.98 (0.89-1.08) | 0.89 (0.81-0.97) | 0.81 (0.74-0.90) | 0.82 (0.75-0.91) |
| us | 20%+ over GDP | 857 | 0.85 (0.57-1.48) | 0.25 (0.18-0.42) | 0.22 (0.15-0.37) | 0.13 (0.09-0.22) |
| us | 0-20% over GDP | 1107 | 1.10 (0.95-1.28) | 0.69 (0.60-0.79) | 0.62 (0.54-0.71) | 0.60 (0.52-0.69) |
| us | below GDP | 1299 | 1.19 (0.75-1.93) | 0.33 (0.22-0.51) | 0.29 (0.20-0.46) | 0.24 (0.16-0.39) |
| us | $50m revenue or more | 1373 | 1.07 (0.95-1.17) | 0.76 (0.68-0.84) | 0.68 (0.62-0.76) | 0.66 (0.59-0.72) |
| us | $300m or more, below GDP | 698 | 1.17 (1.09-1.25) | 0.91 (0.84-0.97) | 0.82 (0.76-0.88) | 0.85 (0.80-0.91) |
| us | $300m or more, 0-20% over GDP | 763 | 1.01 (0.96-1.07) | 0.85 (0.81-0.90) | 0.77 (0.73-0.82) | 0.79 (0.75-0.84) |
| us | $300m or more, 20%+ over GDP | 391 | 1.03 (0.78-1.35) | 0.69 (0.53-0.88) | 0.62 (0.47-0.79) | 0.56 (0.40-0.72) |
| hk | all | 1342 | 1.06 (0.92-1.24) | 0.59 (0.51-0.69) | 0.54 (0.45-0.62) | 0.51 (0.43-0.59) |
| hk | small third | 523 | 1.14 (0.88-1.55) | 0.41 (0.32-0.55) | 0.37 (0.29-0.49) | 0.32 (0.24-0.43) |
| hk | middle third | 534 | 0.98 (0.86-1.11) | 0.72 (0.64-0.81) | 0.64 (0.56-0.72) | 0.62 (0.55-0.71) |
| hk | large third | 458 | 0.97 (0.92-1.03) | 0.86 (0.81-0.91) | 0.78 (0.74-0.84) | 0.81 (0.76-0.86) |
| hk | largest tenth | 149 | 0.96 (0.88-1.04) | 0.89 (0.81-0.97) | 0.81 (0.75-0.88) | 0.84 (0.77-0.92) |
| hk | 20%+ over GDP | 571 | 1.10 (0.85-1.42) | 0.53 (0.40-0.67) | 0.47 (0.37-0.61) | 0.42 (0.33-0.54) |
| hk | 0-20% over GDP | 743 | 0.94 (0.81-1.06) | 0.68 (0.61-0.77) | 0.62 (0.54-0.69) | 0.62 (0.54-0.70) |
| hk | below GDP | 1024 | 1.11 (0.85-1.41) | 0.59 (0.47-0.74) | 0.53 (0.41-0.67) | 0.50 (0.40-0.64) |

- **The mean is the only one that isn't too low nearly everywhere.** Its range leaves out 1 in CN's small third and
  companies growing below GDP (0.71 both: too low) and, most clearly, in US companies of $300m or more growing below GDP
  (1.17, 1.09-1.25: too high). With this many groups some would by chance. Nothing was fitted to them; entry 42 checks the two growing below GDP on the held-out companies.
- A few companies with extreme growth swing the totals (US shells' 10-year multiples reach 1,741). A first run on 2,500
  company-years gave CN 1.06 (0.99-1.14): its sample missed them, so its range looked too sure.

In the valuations of the development companies whose main method is the DCF (medians and middle halves; "thin" is under
100 effective companies):

| market | companies | mean over median | top 10% of paths' part of the mean | median path worth 0 | thin | over 0.5% of weight held to a limit | most held |
|---|---|---|---|---|---|---|---|
| cn | 33 | 1.24 (1.12-1.27) | 27% (22%-33%) | 2 | 1 | 1 | 3% |
| hk | 36 | 1.09 (1.05-1.18) | 24% (18%-33%) | 7 | 4 | 11 | 3% |
| us | 37 | 1.06 (1.02-1.14) | 21% (17%-29%) | 6 | 1 | 4 | 1% |

The spot checks valued by a DCF (per share, before the 12 months' roll; "like" is the effective number of companies,
"as large" how many were at least as large at a start, and "limit" the most a path may multiply revenue by to year 10):

| market | code | mean | median | top 10% | companies | like | as large | held to a limit | limit |
|---|---|---|---|---|---|---|---|---|---|
| cn | 688180 | 12.42 | 10.36 | 30% | 126 | 100 | 1509 | 0% | 58.6x |
| cn | 002594 | 112.49 | 109.83 | 16% | 23 | 20 | 6 | 3% | 2.6x |
| cn | 000858 | 123.24 | 108.31 | 20% | 119 | 100 | 232 | 0% | 15.0x |
| cn | 600276 | 36.44 | 33.32 | 19% | 123 | 100 | 259 | 0% | 15.0x |
| cn | 600519 | 1918.13 | 1651.26 | 24% | 124 | 100 | 60 | 3% | 7.1x |
| cn | 601088 | 71.47 | 64.71 | 19% | 92 | 74 | 24 | 2% | 4.0x |
| cn | 688235 | 197.04 | 174.54 | 20% | 128 | 100 | 186 | 0% | 11.6x |
| cn | 688795 | 70.01 | 53.77 | 29% | 133 | 100 | 1023 | 0% | 58.6x |
| us | SNOW | 30.49 | 27.30 | 21% | 131 | 100 | 447 | 0% | 27.5x |
| us | AAPL | 203.50 | 191.52 | 17% | 20 | 17 | 3 | 4% | 2.4x |
| us | AMZN | 107.62 | 106.26 | 14% | 10 | 6 | 2 | 38% | 1.5x |
| us | BABA | 115.21 | 109.70 | 16% | 78 | 65 | 22 | 2% | 5.4x |
| us | LLY | 492.68 | 445.33 | 22% | 128 | 100 | 41 | 1% | 8.4x |
| us | MU | 629.25 | 611.10 | 16% | 122 | 100 | 52 | 1% | 9.6x |
| us | NVDA | 173.27 | 156.94 | 19% | 20 | 17 | 3 | 6% | 2.5x |
| us | NVO | 83.79 | 78.29 | 19% | 125 | 100 | 96 | 0% | 9.6x |
| us | PLTR | 35.45 | 26.10 | 32% | 138 | 100 | 325 | 1% | 27.5x |
| us | TSM | 302.49 | 272.20 | 20% | 66 | 54 | 18 | 4% | 4.6x |
| hk | 00700 | 462.17 | 455.08 | 15% | 29 | 24 | 5 | 13% | 2.9x |
| hk | 01211 | 84.99 | 81.85 | 15% | 23 | 20 | 6 | 3% | 2.6x |

### Faults found in the history

Found by looking at which company sets each limit: financials among the companies (Ping An and Prudential set limits),
HK's RMB counters and share classes counted twice, and Tigo Energy's revenue tagged 1,000 times too high in every year.
All are fixed in `growth.panel`: 136 financials leave CN; 77 duplicate lines and then 206 financials leave HK; the
units test takes Tigo and Glucotrack out of the US, and 578 financials leave it. PLAN.md has the rules and what remains: Prudential, filers whose
number changed, and revenue that changed definition. The effect on the values is the "history" column below.

### Do a growing cyclical's good years last?

Economy-driven cyclicals (value.CYCLICAL_INDUSTRIES; today's listings; spot checks and held-out companies left out) in a
year whose net margin was 3 points or more above its average of up to 10 years: what was left 3 and 5 years later, by
revenue growth across the cycle (70 companies; medians, with the 5th and 95th percentiles of resampled companies).

| years on | growth across the cycle | good years | companies | gap kept | profit | revenue |
|---|---|---|---|---|---|---|
| 3 | up to 6% | 57 | 27 | 0.89 (0.38-1.28) | 0.91 (0.67-1.21) | 0.96 (0.78-1.23) |
| 3 | 6-12% | 47 | 28 | 0.19 (-0.20-0.82) | 0.48 (0.39-0.95) | 0.92 (0.83-1.19) |
| 3 | 12-20% | 36 | 22 | 0.49 (0.04-0.79) | 0.82 (0.54-0.99) | 1.14 (1.00-1.24) |
| 3 | 20-25% | 8 | 8 | 0.07 (-0.81-2.33) | 0.48 (0.21-2.19) | 1.23 (0.85-1.35) |
| 3 | 25% or more | 27 | 17 | -0.13 (-0.67-0.84) | 0.64 (0.43-0.90) | 1.04 (0.90-1.45) |
| 5 | up to 6% | 40 | 19 | 1.13 (0.29-1.77) | 1.09 (0.55-1.90) | 1.37 (0.64-1.99) |
| 5 | 6-12% | 23 | 17 | 0.18 (0.06-1.88) | 0.83 (0.40-1.62) | 1.21 (1.09-1.81) |
| 5 | 12-20% | 18 | 10 | 0.17 (-0.26-0.84) | 0.79 (0.35-1.14) | 1.25 (1.05-1.83) |
| 5 | 20-25% | 2 | 2 | 0.98 (0.73-1.23) | 1.35 (1.29-1.41) | 1.33 (1.28-1.39) |
| 5 | 25% or more | 10 | 6 | 0.03 (-2.32-1.56) | 0.94 (-0.52-1.08) | 1.70 (1.19-1.78) |

Good years don't last longer in faster-growing cyclicals, and the groups are small (2-28 companies), so it can't show
where the share should start. The first version started it at the market's norm, with no source: it made Micron (a spot
check) 47% a growing business and nearly doubled its value (752.78 → 1,455.86), because a peak year raises both the
measure and the forecasts it is valued on. The range became the one this plan already cites, Lynch's 20-25% (Micron
674.74). The change came after seeing that value, so it is said here; the source and this table, not Micron's value,
are the reason.

### Whose margin after a loss?

Whose margin a company with losses settles on was left as it was before the stage review, whose figures showed that its
growth rule was a step. So it was tested: company-years in CN (from 2009) and HK (from 2015) with 5 years' net margins
or more of the last 8 and a positive median. One rule reads the company's own 8-year median; the other, the median of
the 10 profitable companies closest in gross margin and industry that year. Each is compared with the median margin
around 3 and 5 years later (losses counted). The last column is the peers' error less its own: **above 0, its own
predicts better** (the standard error in brackets, each company counted once).

| market | years on | group | company-years | companies | its own median's error | its peers' error | peers' less its own (standard error) |
|---|---|---|---|---|---|---|---|
| cn | 3 | a loss now, 3 points or more | 1687 | 973 | 0.1951 | 0.1956 | -0.0039 (0.0021) |
| cn | 3 | a loss now, under 3 points | 277 | 242 | 0.0891 | 0.0936 | +0.0032 (0.0028) |
| cn | 3 | a past loss, grew 0-10% | 781 | 461 | 0.0844 | 0.0964 | +0.0122 (0.0025) |
| cn | 3 | a past loss, grew 10-20% | 628 | 391 | 0.0867 | 0.0965 | +0.0103 (0.0030) |
| cn | 3 | a past loss, grew 20-25% | 202 | 164 | 0.0962 | 0.1033 | +0.0064 (0.0041) |
| cn | 3 | a past loss, grew 25% or more | 880 | 382 | 0.1162 | 0.1188 | +0.0054 (0.0034) |
| cn | 3 | a past loss, grew below 0 | 988 | 518 | 0.1305 | 0.1390 | +0.0090 (0.0026) |
| cn | 5 | a loss now, 3 points or more | 1071 | 698 | 0.1728 | 0.1725 | -0.0041 (0.0028) |
| cn | 5 | a loss now, under 3 points | 152 | 137 | 0.0946 | 0.0982 | +0.0027 (0.0029) |
| cn | 5 | a past loss, grew 0-10% | 530 | 343 | 0.1008 | 0.1093 | +0.0081 (0.0029) |
| cn | 5 | a past loss, grew 10-20% | 415 | 278 | 0.1089 | 0.1170 | +0.0069 (0.0035) |
| cn | 5 | a past loss, grew 20-25% | 141 | 123 | 0.1081 | 0.1165 | +0.0070 (0.0041) |
| cn | 5 | a past loss, grew 25% or more | 653 | 291 | 0.1424 | 0.1515 | +0.0116 (0.0036) |
| cn | 5 | a past loss, grew below 0 | 731 | 409 | 0.1400 | 0.1457 | +0.0064 (0.0028) |
| hk | 3 | a loss now, 3 points or more | 557 | 342 | 0.3578 | 0.3386 | -0.0180 (0.0068) |
| hk | 3 | a loss now, under 3 points | 150 | 122 | 0.1240 | 0.1311 | +0.0056 (0.0064) |
| hk | 3 | a past loss, grew 0-10% | 141 | 109 | 0.2142 | 0.2107 | +0.0050 (0.0122) |
| hk | 3 | a past loss, grew 10-20% | 99 | 76 | 0.1887 | 0.1947 | +0.0084 (0.0087) |
| hk | 3 | a past loss, grew 20-25% | 23 | 22 | 0.2065 | 0.2289 | +0.0208 (0.0090) |
| hk | 3 | a past loss, grew 25% or more | 112 | 74 | 0.2297 | 0.2202 | -0.0146 (0.0151) |
| hk | 3 | a past loss, grew below 0 | 192 | 137 | 0.3014 | 0.2995 | -0.0074 (0.0137) |
| hk | 5 | a loss now, 3 points or more | 251 | 203 | 0.3645 | 0.3321 | -0.0315 (0.0111) |
| hk | 5 | a loss now, under 3 points | 75 | 68 | 0.1343 | 0.1586 | +0.0245 (0.0100) |
| hk | 5 | a past loss, grew 0-10% | 61 | 55 | 0.2552 | 0.2724 | +0.0179 (0.0102) |
| hk | 5 | a past loss, grew 10-20% | 44 | 38 | 0.2078 | 0.2175 | +0.0108 (0.0136) |
| hk | 5 | a past loss, grew 20-25% | 7 | 7 | 0.1301 | 0.1164 | -0.0137 (0.0245) |
| hk | 5 | a past loss, grew 25% or more | 57 | 46 | 0.3652 | 0.3634 | -0.0053 (0.0249) |
| hk | 5 | a past loss, grew below 0 | 66 | 59 | 0.3117 | 0.3201 | +0.0140 (0.0182) |
| cn | 3 | a past loss, all | 3479 | 911 | 0.1066 | 0.1146 | +0.0108 (0.0018) |
| cn | 5 | a past loss, all | 2470 | 713 | 0.1252 | 0.1329 | +0.0091 (0.0020) |
| hk | 3 | a past loss, all | 567 | 268 | 0.2420 | 0.2406 | -0.0007 (0.0086) |
| hk | 5 | a past loss, all | 235 | 157 | 0.2852 | 0.2929 | +0.0083 (0.0089) |

- **A past loss year:** in CN its own median is closer at every growth rate, 25% or more included (3 years on +0.0108,
  6.0 standard errors, and 5 years on +0.0091, 4.6, over all rates). HK's is no different at 3 years and 0.9 at 5. So growth doesn't decide whose
  margin it is, and a past loss year no longer takes anything from its own median.
- **A loss now of 3 points or more:** the peers' is closer (CN 1.9 and 1.5 standard errors, HK 2.6 and 2.8). **Under 3
  points,** its own is, most clearly in HK over 5 years (2.5). So the share from its peers rises from 0 at no loss to all of it at 3
  points. Where the lines between them should be wasn't tested.
- Limits: net margins; the US can't be tested (its tables start in 2015 and hold today's largest); gross margin alone
  for the peers; today's sectors.

### Nothing steps

- **The old line:** the bench's 19% to 21% test moves only the past 3 years' growth. Before, the value changed by a
  median of 0.11 (CN), 0.05 (HK) and 0.18 (US), and by 0.94, 0.86 and 2.16 at the 90th percentile. Now it changes by 0 for
  every one of the 132 companies tested, spot checks included, though 81 of them change name there (ordinary to fast grower).
- **What the stage review found:** a version whose median and 90th percentile were 0, 0 and 0 and 0, 0.12 and 0.22 (CN,
  HK and the US) still had steps, which the report of those two figures hid. Growth was tested before the payout, so 8 dividend payers (PG&E
  -83%, Kimberly-Clark -39%, 中国神华 +38%, Blackstone +14%) changed their main method at 20%. And a past loss year counted
  from 20% to 25% growth, so 12 companies' values moved by 7% to 208% between 19% and 21% (国泰航空 100%, Live Nation
  77%). The payout now comes first; the growth rule for a past loss year is gone (next part). Against the version reviewed, 6 of 152
  values move by more than 5%, 4 of them HK companies with a past loss year, and 2 ratings change. The other fixes: the 10 nearest
  companies all count (one had no weight), and a company's growth is set against its own year's GDP growth as the
  history's is (it was the years' average: 4.1% in the US, against 6.0% in 2026).
- **A real move:** growth now comes from the forecast, so the growth where the paths start was moved itself, on the 104
  development companies valued by a DCF (one-off script). The value changes by a median of 0.9% from 17% to 19%, 0.8%
  from 19% to 21% and 0.7% from 21% to 23% (90th percentile: 4.8%, 4.1% and 5.0%). The largest single changes are 0.39,
  0.47 and 0.20 (in logs). Revenue 1% higher where the paths start moves it by a median of 0.1% (90th percentile 1.1%;
  the largest 0.11).
- **The limits do step** where a company passes a record holder's size (over 10 years, the US's fall from 9.6 times at
  $100bn to 4.8 at $200bn and 3.1 from $300bn, CN's from 11.3 at ¥100bn to 3.3 from ¥1,000bn). They hold few paths, so it
  hardly shows: moving the revenue where the paths start by a point at a time, from -10% to +10%, the largest
  single-point change in the value is 0.5% for NVIDIA, Apple, Amazon, TSMC, Lilly, Tencent and BYD A (one-off script).
- **A cyclical at 25%:** its DCF is continuous there, but its cross-checks change (entry 41).
- tests/test_research_growth.py walks across each old growth band in steps of a tenth of a point, and each old size
  fifth in steps of half a percent.

### Before and after (development companies)

Value over price, before → after. The later columns are what each change adds: the mean log change of the value with it
on against with it switched back, with the mean size of that change in brackets, on companies with the same main method
and a value over 2% of the price both ways. They come from a one-off script, not committed. **The run with nothing
switched back equals `after38` on all 157 valued rows.** They don't add up: the changes act together.
- **G** is the growth model as a whole. Stage 37's growth rules (its bands, the one path and its base rates) put back in
  the new code give `before38` within 0.5% for 129 of 152 values and within 2% for 133; the others differ by the
  changes that aren't growth.
- The rest switch off one part of the new model: **pace** (matching on growth as well as size), **reach** (the size
  limit), **limits**, **mean** (the mean instead of the median), **history** (the faults fixed), **GDP ahead** (the
  IMF's growth instead of the last five years'), **paths** (the types that had one path, on the mean of the paths
  instead of the new central path), **young** (the long-run margin without the old steps at a loss and at 20% growth),
  **cyclical** (its share in proportion) and **payout first** (dividend payers before growth: no effect at the
  companies' real growth).

#### By market

| market | n | median | middle half | under 1/3 | over 3 | median move | G | pace | reach | limits | mean | history | GDP ahead | paths | young | cyclical | payout first |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | 39 | 1.08 → 0.93 | 0.37-1.91 → 0.34-2.03 | 0.26 → 0.26 | 0.13 → 0.10 | +9% | +0.11 (0.13) | +0.02 (0.06) | +0.00 (0.00) | -0.00 (0.00) | +0.16 (0.16) | -0.00 (0.01) | -0.03 (0.03) | +0.03 (0.04) | -0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| hk | 40 | 1.07 → 1.18 | 0.54-2.30 → 0.50-1.86 | 0.15 → 0.15 | 0.12 → 0.15 | +0% | +0.07 (0.15) | -0.00 (0.07) | -0.04 (0.05) | -0.00 (0.00) | +0.13 (0.15) | -0.04 (0.06) | -0.00 (0.03) | +0.01 (0.02) | -0.08 (0.08) | +0.00 (0.00) | +0.00 (0.00) |
| us | 46 | 1.11 → 0.91 | 0.72-1.44 → 0.37-1.20 | 0.13 → 0.24 | 0.07 → 0.07 | -10% | -0.01 (0.19) | -0.04 (0.07) | +0.00 (0.00) | -0.00 (0.00) | +0.06 (0.07) | -0.00 (0.01) | -0.05 (0.16) | +0.01 (0.04) | -0.04 (0.04) | +0.00 (0.00) | +0.00 (0.00) |
#### By type

| market | type | n | median | middle half | under 1/3 | over 3 | median move | G | pace | reach | limits | mean | history | GDP ahead | paths | young | cyclical | payout first |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | bank | 2 | 1.55 → 1.55 | 1.53-1.56 → 1.53-1.56 | 0.00 → 0.00 | 0.00 → 0.00 | +0% | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| cn | broker | 1 | 0.75 → 0.75 | 0.75-0.75 → 0.75-0.75 | 0.00 → 0.00 | 0.00 → 0.00 | +0% | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| cn | cyclical | 6 | 1.76 → 1.98 | 0.95-1.83 → 1.18-2.07 | 0.00 → 0.00 | 0.17 → 0.17 | +17% | +0.17 (0.17) | +0.00 (0.00) | +0.00 (0.00) | -0.00 (0.00) | +0.25 (0.25) | +0.00 (0.01) | -0.04 (0.04) | +0.05 (0.06) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| cn | fast_grower | 8 | 1.21 → 0.57 | 0.46-2.28 → 0.25-1.82 | 0.25 → 0.38 | 0.12 → 0.00 | -2% | +0.03 (0.08) | +0.02 (0.07) | +0.00 (0.00) | +0.00 (0.00) | +0.11 (0.12) | -0.01 (0.02) | -0.03 (0.04) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| cn | income | 1 | 1.13 → 1.35 | 1.13-1.13 → 1.35-1.35 | 0.00 → 0.00 | 0.00 → 0.00 | +20% | +0.18 (0.18) | +0.12 (0.12) | +0.00 (0.00) | +0.00 (0.00) | +0.22 (0.22) | -0.00 (0.00) | -0.03 (0.03) | -0.01 (0.01) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| cn | loss_making | 6 | 0.20 → 0.25 | 0.12-0.28 → 0.16-0.49 | 0.83 → 0.67 | 0.17 → 0.17 | -4% | -0.04 (0.04) | +0.01 (0.07) | +0.00 (0.00) | +0.00 (0.00) | +0.12 (0.12) | +0.00 (0.01) | -0.01 (0.02) | +0.00 (0.00) | -0.01 (0.01) | +0.00 (0.00) | +0.00 (0.00) |
| cn | ordinary | 15 | 1.08 → 1.09 | 0.49-2.19 → 0.47-2.50 | 0.20 → 0.20 | 0.13 → 0.13 | +13% | +0.19 (0.19) | +0.03 (0.07) | +0.00 (0.00) | -0.00 (0.00) | +0.20 (0.20) | -0.00 (0.01) | -0.03 (0.03) | +0.05 (0.08) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| hk | bank | 1 | 1.09 → 1.09 | 1.09-1.09 → 1.09-1.09 | 0.00 → 0.00 | 0.00 → 0.00 | +0% | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| hk | broker | 1 | 0.99 → 0.99 | 0.99-0.99 → 0.99-0.99 | 0.00 → 0.00 | 0.00 → 0.00 | +0% | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| hk | cyclical | 1 | 9.33 → 10.56 | 9.33-9.33 → 10.56-10.56 | 0.00 → 0.00 | 1.00 → 1.00 | +13% | +0.12 (0.12) | +0.00 (0.00) | +0.00 (0.00) | -0.00 (0.00) | +0.17 (0.17) | -0.03 (0.03) | -0.04 (0.04) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| hk | fast_grower | 7 | 2.46 → 1.40 | 1.20-3.00 → 1.29-1.66 | 0.14 → 0.14 | 0.29 → 0.14 | -36% | +0.06 (0.10) | +0.01 (0.07) | +0.01 (0.01) | -0.00 (0.00) | +0.15 (0.15) | -0.02 (0.02) | -0.03 (0.03) | +0.00 (0.00) | -0.49 (0.49) | +0.00 (0.00) | +0.00 (0.00) |
| hk | holding | 1 | 2.73 → 2.84 | 2.73-2.73 → 2.84-2.84 | 0.00 → 0.00 | 0.00 → 0.00 | +4% | +0.04 (0.04) | -0.00 (0.00) | +0.00 (0.00) | -0.00 (0.00) | +0.05 (0.05) | -0.01 (0.01) | -0.02 (0.02) | -0.01 (0.01) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| hk | insurer | 2 | 1.83 → 1.83 | 1.64-2.01 → 1.64-2.01 | 0.00 → 0.00 | 0.00 → 0.00 | +0% | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| hk | loss_making | 11 | 0.45 → 0.44 | 0.27-0.56 → 0.21-0.53 | 0.36 → 0.36 | 0.00 → 0.00 | -0% | -0.11 (0.14) | +0.03 (0.13) | -0.14 (0.14) | +0.00 (0.00) | +0.02 (0.07) | -0.14 (0.16) | +0.02 (0.03) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| hk | ordinary | 16 | 1.66 → 1.66 | 0.83-2.36 → 0.77-2.46 | 0.06 → 0.06 | 0.12 → 0.25 | +6% | +0.19 (0.23) | -0.03 (0.04) | -0.02 (0.02) | -0.00 (0.00) | +0.20 (0.22) | -0.00 (0.02) | -0.00 (0.04) | +0.03 (0.04) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| us | bank | 3 | 1.15 → 1.15 | 1.14-1.25 → 1.14-1.25 | 0.00 → 0.00 | 0.00 → 0.00 | +0% | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| us | cyclical | 2 | 1.46 → 1.30 | 1.43-1.50 → 1.26-1.35 | 0.00 → 0.00 | 0.00 → 0.00 | -11% | -0.12 (0.12) | +0.00 (0.00) | +0.00 (0.00) | -0.00 (0.00) | +0.20 (0.20) | +0.01 (0.02) | -0.22 (0.22) | -0.03 (0.03) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| us | fast_grower | 2 | 1.25 → 1.07 | 1.20-1.29 → 1.02-1.11 | 0.00 → 0.00 | 0.00 → 0.00 | -15% | -0.16 (0.16) | +0.02 (0.02) | +0.00 (0.00) | -0.00 (0.00) | +0.10 (0.10) | +0.01 (0.01) | -0.18 (0.18) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| us | income | 5 | 1.30 → 0.66 | 0.70-1.31 → 0.37-1.31 | 0.00 → 0.20 | 0.00 → 0.00 | +0% | +0.10 (0.13) | +0.05 (0.05) | +0.00 (0.00) | -0.00 (0.00) | +0.09 (0.09) | -0.01 (0.01) | +0.05 (0.09) | +0.14 (0.17) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| us | insurer | 2 | 1.33 → 1.33 | 1.14-1.51 → 1.14-1.51 | 0.00 → 0.00 | 0.00 → 0.00 | +0% | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| us | loss_making | 6 | 0.69 → 0.58 | 0.36-1.84 → 0.28-1.03 | 0.17 → 0.50 | 0.00 → 0.17 | -13% | +0.31 (0.43) | +0.01 (0.03) | +0.01 (0.02) | -0.01 (0.01) | +0.07 (0.09) | +0.00 (0.01) | +0.02 (0.26) | +0.00 (0.00) | -0.34 (0.34) | +0.00 (0.00) | +0.00 (0.00) |
| us | ordinary | 25 | 1.05 → 0.74 | 0.67-1.45 → 0.31-1.10 | 0.20 → 0.28 | 0.12 → 0.08 | -15% | -0.10 (0.19) | -0.09 (0.11) | +0.00 (0.00) | +0.00 (0.00) | +0.05 (0.07) | -0.00 (0.02) | -0.08 (0.19) | -0.02 (0.04) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| us | reit | 1 | 0.93 → 0.93 | 0.93-0.93 → 0.93-0.93 | 0.00 → 0.00 | 0.00 → 0.00 | +0% | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
#### By size

| market | size | n | median | middle half | under 1/3 | over 3 | median move | G | pace | reach | limits | mean | history | GDP ahead | paths | young | cyclical | payout first |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | high | 14 | 0.94 → 0.68 | 0.31-1.85 → 0.33-1.71 | 0.29 → 0.29 | 0.21 → 0.14 | +8% | +0.07 (0.08) | +0.02 (0.05) | +0.00 (0.00) | -0.00 (0.00) | +0.12 (0.12) | -0.01 (0.01) | -0.03 (0.03) | +0.00 (0.00) | -0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| cn | low | 14 | 1.60 → 1.95 | 0.50-2.35 → 0.85-2.76 | 0.21 → 0.21 | 0.14 → 0.14 | +18% | +0.17 (0.20) | +0.03 (0.08) | +0.00 (0.00) | -0.00 (0.00) | +0.22 (0.22) | -0.00 (0.01) | -0.03 (0.04) | -0.01 (0.01) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| cn | mid | 11 | 0.69 → 0.76 | 0.41-1.47 → 0.31-1.49 | 0.27 → 0.27 | 0.00 → 0.00 | +5% | +0.06 (0.08) | +0.01 (0.04) | +0.00 (0.00) | -0.00 (0.00) | +0.14 (0.15) | -0.00 (0.01) | -0.02 (0.02) | +0.12 (0.13) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| hk | high | 14 | 1.52 → 1.56 | 1.01-2.59 → 1.01-2.09 | 0.07 → 0.07 | 0.21 → 0.14 | +1% | +0.07 (0.09) | -0.02 (0.02) | +0.00 (0.00) | -0.00 (0.00) | +0.08 (0.10) | +0.00 (0.01) | +0.00 (0.03) | +0.00 (0.01) | -0.13 (0.13) | +0.00 (0.00) | +0.00 (0.00) |
| hk | low | 13 | 0.76 → 0.76 | 0.48-2.54 → 0.46-1.61 | 0.08 → 0.08 | 0.08 → 0.23 | +9% | +0.18 (0.27) | +0.04 (0.13) | -0.13 (0.13) | -0.00 (0.00) | +0.24 (0.27) | -0.12 (0.14) | -0.00 (0.03) | +0.03 (0.03) | -0.03 (0.03) | +0.00 (0.00) | +0.00 (0.00) |
| hk | mid | 13 | 0.64 → 0.69 | 0.29-2.04 → 0.24-1.65 | 0.31 → 0.31 | 0.08 → 0.08 | -4% | -0.05 (0.10) | -0.04 (0.05) | -0.00 (0.01) | +0.00 (0.00) | +0.07 (0.09) | -0.01 (0.01) | -0.00 (0.03) | +0.00 (0.01) | -0.06 (0.06) | +0.00 (0.00) | +0.00 (0.00) |
| us | high | 16 | 1.15 → 0.90 | 0.85-1.32 → 0.64-1.16 | 0.12 → 0.25 | 0.00 → 0.00 | -13% | +0.03 (0.21) | -0.03 (0.05) | -0.00 (0.00) | -0.00 (0.00) | +0.06 (0.07) | -0.00 (0.01) | -0.02 (0.17) | +0.04 (0.06) | -0.13 (0.13) | +0.00 (0.00) | +0.00 (0.00) |
| us | low | 16 | 1.17 → 0.90 | 0.65-1.62 → 0.45-1.47 | 0.12 → 0.19 | 0.12 → 0.19 | -11% | -0.05 (0.20) | -0.03 (0.07) | +0.01 (0.01) | -0.00 (0.00) | +0.09 (0.10) | -0.01 (0.02) | -0.11 (0.15) | -0.02 (0.04) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| us | mid | 14 | 1.02 → 0.91 | 0.71-1.20 → 0.32-1.09 | 0.14 → 0.29 | 0.07 → 0.00 | -4% | -0.03 (0.13) | -0.07 (0.10) | +0.00 (0.00) | +0.00 (0.00) | +0.02 (0.04) | +0.01 (0.01) | -0.02 (0.17) | -0.00 (0.03) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
#### By growth

| market | growth | n | median | middle half | under 1/3 | over 3 | median move | G | pace | reach | limits | mean | history | GDP ahead | paths | young | cyclical | payout first |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | high | 14 | 0.61 → 0.57 | 0.23-2.01 → 0.22-1.68 | 0.36 → 0.43 | 0.07 → 0.00 | -1% | +0.04 (0.08) | +0.02 (0.07) | +0.00 (0.00) | +0.00 (0.00) | +0.13 (0.14) | -0.01 (0.02) | -0.03 (0.03) | -0.00 (0.01) | -0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| cn | low | 12 | 1.45 → 1.64 | 0.67-2.48 → 0.63-2.79 | 0.17 → 0.25 | 0.25 → 0.25 | +8% | +0.15 (0.16) | +0.05 (0.06) | +0.00 (0.00) | -0.00 (0.00) | +0.17 (0.17) | -0.00 (0.01) | -0.03 (0.03) | -0.01 (0.01) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| cn | mid | 13 | 0.69 → 0.93 | 0.52-1.57 → 0.56-1.87 | 0.23 → 0.08 | 0.08 → 0.08 | +20% | +0.15 (0.15) | -0.00 (0.03) | +0.00 (0.00) | -0.00 (0.00) | +0.18 (0.18) | +0.00 (0.00) | -0.02 (0.02) | +0.09 (0.10) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| hk | high | 13 | 0.99 → 0.99 | 0.44-2.46 → 0.43-1.40 | 0.23 → 0.23 | 0.15 → 0.08 | -4% | -0.01 (0.11) | +0.01 (0.06) | +0.00 (0.00) | -0.00 (0.00) | +0.09 (0.11) | -0.01 (0.01) | -0.01 (0.03) | +0.00 (0.00) | -0.25 (0.25) | +0.00 (0.00) | +0.00 (0.00) |
| hk | low | 13 | 1.09 → 1.17 | 0.73-2.72 → 0.57-2.84 | 0.15 → 0.08 | 0.08 → 0.23 | +7% | +0.20 (0.30) | -0.04 (0.06) | -0.14 (0.14) | -0.00 (0.00) | +0.26 (0.27) | -0.12 (0.14) | +0.01 (0.04) | +0.03 (0.05) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| hk | mid | 13 | 1.46 → 1.46 | 0.63-2.20 → 0.55-2.15 | 0.08 → 0.15 | 0.15 → 0.15 | +0% | +0.02 (0.05) | +0.03 (0.08) | -0.00 (0.00) | -0.00 (0.00) | +0.04 (0.06) | -0.00 (0.02) | -0.00 (0.02) | +0.00 (0.01) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| us | high | 14 | 0.94 → 0.52 | 0.36-1.27 → 0.23-0.97 | 0.21 → 0.50 | 0.00 → 0.00 | -13% | +0.09 (0.27) | +0.00 (0.06) | -0.00 (0.00) | -0.00 (0.00) | +0.08 (0.09) | +0.00 (0.01) | +0.02 (0.20) | +0.07 (0.08) | -0.10 (0.10) | +0.00 (0.00) | +0.00 (0.00) |
| us | low | 15 | 1.05 → 0.86 | 0.69-1.57 → 0.40-1.16 | 0.13 → 0.27 | 0.07 → 0.00 | -9% | -0.04 (0.12) | -0.02 (0.07) | +0.00 (0.00) | -0.00 (0.00) | +0.06 (0.08) | +0.01 (0.01) | -0.04 (0.17) | -0.03 (0.03) | -0.05 (0.05) | +0.00 (0.00) | +0.00 (0.00) |
| us | mid | 14 | 1.16 → 1.09 | 0.89-1.64 → 0.76-1.48 | 0.07 → 0.00 | 0.14 → 0.14 | -12% | -0.13 (0.15) | -0.10 (0.10) | +0.00 (0.00) | +0.00 (0.00) | +0.05 (0.06) | -0.01 (0.01) | -0.10 (0.13) | -0.01 (0.03) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
#### By margin

| market | margin | n | median | middle half | under 1/3 | over 3 | median move | G | pace | reach | limits | mean | history | GDP ahead | paths | young | cyclical | payout first |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | high | 14 | 1.49 → 1.55 | 0.57-1.84 → 0.79-2.03 | 0.07 → 0.07 | 0.07 → 0.07 | +16% | +0.18 (0.19) | +0.02 (0.07) | +0.00 (0.00) | -0.00 (0.00) | +0.18 (0.18) | -0.01 (0.01) | -0.04 (0.04) | -0.01 (0.01) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| cn | low | 12 | 0.48 → 0.42 | 0.22-1.88 → 0.21-1.09 | 0.50 → 0.50 | 0.17 → 0.08 | -2% | +0.02 (0.08) | +0.01 (0.05) | +0.00 (0.00) | -0.00 (0.00) | +0.12 (0.13) | -0.00 (0.01) | -0.01 (0.02) | +0.03 (0.03) | -0.01 (0.01) | +0.00 (0.00) | +0.00 (0.00) |
| cn | mid | 13 | 1.13 → 1.35 | 0.52-2.06 → 0.40-2.02 | 0.23 → 0.23 | 0.15 → 0.15 | +8% | +0.10 (0.10) | +0.03 (0.04) | +0.00 (0.00) | -0.00 (0.00) | +0.17 (0.17) | -0.00 (0.01) | -0.03 (0.03) | +0.07 (0.08) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| hk | high | 14 | 1.47 → 1.53 | 1.00-2.60 → 1.01-2.68 | 0.07 → 0.07 | 0.14 → 0.21 | +2% | +0.08 (0.12) | -0.03 (0.06) | +0.00 (0.00) | -0.00 (0.00) | +0.13 (0.15) | +0.00 (0.01) | -0.00 (0.03) | -0.00 (0.01) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| hk | low | 13 | 0.45 → 0.44 | 0.25-0.55 → 0.19-0.50 | 0.38 → 0.38 | 0.00 → 0.00 | -0% | -0.09 (0.12) | +0.03 (0.12) | -0.12 (0.12) | +0.00 (0.00) | +0.02 (0.06) | -0.13 (0.14) | +0.02 (0.03) | -0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| hk | mid | 13 | 2.04 → 1.65 | 1.46-2.73 → 1.46-2.09 | 0.00 → 0.00 | 0.23 → 0.23 | +3% | +0.18 (0.20) | +0.00 (0.02) | -0.03 (0.03) | -0.00 (0.00) | +0.18 (0.19) | -0.02 (0.02) | -0.01 (0.03) | +0.03 (0.04) | -0.23 (0.23) | +0.00 (0.00) | +0.00 (0.00) |
| us | high | 16 | 1.31 → 1.14 | 1.07-1.41 → 0.79-1.32 | 0.00 → 0.12 | 0.06 → 0.06 | -13% | -0.06 (0.14) | -0.04 (0.07) | +0.00 (0.00) | -0.00 (0.00) | +0.07 (0.07) | -0.00 (0.01) | -0.09 (0.14) | +0.03 (0.07) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |
| us | low | 15 | 1.00 → 0.71 | 0.37-1.86 → 0.24-1.09 | 0.20 → 0.40 | 0.13 → 0.13 | -17% | +0.01 (0.31) | -0.08 (0.09) | +0.01 (0.01) | -0.00 (0.00) | +0.10 (0.11) | +0.00 (0.02) | -0.05 (0.25) | -0.01 (0.03) | -0.13 (0.13) | +0.00 (0.00) | +0.00 (0.00) |
| us | mid | 15 | 0.83 → 0.74 | 0.42-1.25 → 0.42-1.09 | 0.20 → 0.20 | 0.00 → 0.00 | +0% | +0.02 (0.12) | +0.00 (0.05) | +0.00 (0.00) | -0.00 (0.00) | +0.02 (0.05) | +0.00 (0.01) | -0.01 (0.11) | -0.01 (0.03) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) |

| | CN | US | HK |
|---|---|---|---|
| value-weighted total over price (sampling weights) | 2.33 → 2.44 | 1.04 → 0.87 | 1.75 → 1.54 |
| slope of log value over price per tenfold size | -0.39 → -0.13 | -0.35 → -0.27 | +0.33 → -0.02 |
| per 10 points of growth | -0.03 → -0.10 | -0.02 → -0.03 | +0.04 → -0.22 |
| per 10 points of margin | +0.53 → +0.18 | +0.05 → -0.12 | +0.29 → +0.23 |
| highest method over lowest, median | 2.24 → 2.16 | 1.85 → 2.31 | 2.35 → 2.37 |

What moved each group (closeness to the price wasn't the aim, and nothing was changed for it):
- **CN and HK rise most in the types that had one path:** ordinary companies (G: +0.19 in both) and cyclicals (+0.17 and
  +0.12). Their growth after the consensus was the size fifth's median plus a small share of their own excess; it is
  now the mean of what comparable companies did, and a mean of skewed paths is above their median (the "mean" column:
  +0.20 for ordinary companies in both markets). The "paths" column is small (+0.03 to +0.05 for CN's and HK's ordinary
  companies and CN's cyclicals): the new central path is
  that mean already, so valuing each path adds little but the floor at 0 and failures.
- **The US falls (median move -10%):** growth ahead is 4.1% a year where the last five years had 7.6%, which lowers
  cyclicals by 0.22, fast growers by 0.18 and ordinary companies by 0.08 on average. The ordinary average hides moves of 0.19
  either way, because lower growth raises the value of a company whose new capital earns less than it costs (GPN, Honda
  and D). Matching on growth takes another 0.09 from ordinary companies, whose slow growers now draw on slow growers; the
  mean adds 0.05.
- **Fast growers:** CN's median (1.21 → 0.57) is 8 companies, whose values move -2% at the median; one is 南方航空
  (3.37 → 0.18, its cross-check). **HK's fall most (2.46 → 1.40, median move -36%), almost all from the margin ("young", -0.49 on
  average):** 国泰航空 (-1.84: 131.17 → 24.53), 09901 (-0.66) and 06699 (-0.44) had a loss year on record and grew 20% or more, so
  they took their peers' margin. They keep their own 8-year median now, which the test above backs in CN and leaves open
  in HK. In the US, 50% of the fastest-growing third is now under a third of the price (21% before), though its G is +0.09 on average: the
  few large falls are the changes below.
- **Size:** CN's slope on size falls from -0.39 to -0.13 and HK's from +0.33 to -0.02: similar companies now come from
  any size near the company's own, not from a fifth. **Margin:** CN's and HK's slopes flatten (+0.53 → +0.18 and +0.29 → +0.23),
  and the US's turns from +0.05 to -0.12. **Growth:** HK's turns from +0.04 to -0.22, with the fast growers above.
- **Single companies behind group figures:** HK loss-makers' reach and history (-0.14 each) are one company, 00672
  (-1.35 and -1.48; 0.00 and +0.01 without it). The US loss-makers' margin ("young", -0.34) and growth (+0.31) are mostly Honda
  (-1.28 and +1.22) and ArcelorMittal (-0.74): a small trailing loss now keeps most of the own 8-year median. 08290 is
  a penny stock (0.08 → 0.36 at a price of 0.03).
- **The main method changes for 9 of 125:** 7 had a DCF of exactly 0, or below, with another method standing in: 601866,
  GPN, CNH, AGM, GEL, 00981 (now a cyclical, 28% of it growing: it is typed as its A line, whose revenue grew 21% a
  year across the cycle) and D. Now a few
  good outcomes keep a near-zero DCF as the main method (AGM 252.21 → 0.03; it is a lender typed an ordinary company).
  The other two: 南方航空, a fast grower whose cross-check was EV/Sales, is now on P/E (16.37 → 0.88), and 688126 is on
  EV/Sales (0.00 → 12.88). A DCF giving way when the expected cash flows leave holders nothing was tried, after seeing
  these values: it put most of the seven back, but moved eight growth and loss-making companies to a multiple (Honda
  11.89 → 355.17 on EV/Sales) and left two without a rating, 12 changes in all. The averaging alone was kept: it is stage 25's
  rule for every type and adds no rule of its own. Entry 41 has both.
- **Ratings: 31 of 125 change:** 14 from 持有 to 卖出, 7 from 买入 to 持有, 6 from 卖出 to 持有, 3 from 持有 to 买入 and
  1 (D) from 买入 to 卖出. With stage 37's growth rules put back, 20 of the 31 keep their earlier rating; the median
  instead of the mean, pace and the GDP ahead give back 8 each, the one path 5 and the old steps of "young" 3 (they
  overlap). **Five move the value by less than 10%**
  (000999, 002064, UTL, BALL and 00268): the one range rule (the paths' quartiles, with the analysts and the moat) gives
  another uncertainty level, so other lines for 买入 and 卖出. Stage 41 sets the range again.

### The spot checks (never in the tables; held-out ones were valued as in stage 36)

| market | code | split | type | price | before | after | rating | G | pace | reach | limits | mean | history | GDP ahead | paths | young | cyclical | payout first |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | 688180 | held | loss_making | 26.66 | 11.54 | 13.20 | 卖出 → 持有 | +0.13 | +0.02 | +0.00 | +0.00 | +0.18 | -0.00 | -0.03 | +0.00 | +0.00 | +0.00 | +0.00 |
| cn | 002594 | dev | fast_grower | 75.30 | 138.57 | 117.90 | 持有 | -0.16 | -0.00 | +0.04 | -0.00 | +0.02 | -0.01 | -0.04 | +0.00 | +0.00 | +0.00 | +0.00 |
| cn | 000858 | dev | income | 72.13 | 116.69 | 126.76 | 买入 | +0.08 | -0.06 | +0.00 | +0.00 | +0.13 | -0.00 | -0.04 | -0.00 | +0.00 | +0.00 | +0.00 |
| cn | 600036 | held | bank | 42.09 | 62.08 | 62.08 | 买入 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| cn | 600276 | held | ordinary | 48.78 | 35.57 | 38.47 | 卖出 → 持有 | +0.08 | -0.01 | +0.00 | +0.00 | +0.09 | -0.01 | -0.03 | -0.01 | +0.00 | +0.00 | +0.00 |
| cn | 600519 | dev | ordinary | 1460.39 | 1821.63 | 1979.64 | 持有 | +0.08 | +0.01 | +0.00 | -0.01 | +0.15 | +0.01 | -0.04 | -0.01 | +0.00 | +0.00 | +0.00 |
| cn | 601088 | dev | income | 49.57 | 52.62 | 52.62 | 持有 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| cn | 601318 | dev | insurer | 56.42 | 69.98 | 69.98 | 持有 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| cn | 688235 | held | fast_grower | 296.17 | 208.34 | 209.43 | 卖出 | +0.01 | -0.02 | +0.00 | +0.00 | +0.12 | -0.01 | -0.03 | +0.00 | +0.00 | +0.00 | +0.00 |
| cn | 688795 | dev | loss_making | 318.71 | 73.86 | 74.41 | 卖出 | +0.01 | +0.11 | +0.00 | +0.00 | +0.26 | +0.01 | -0.03 | +0.00 | +0.00 | +0.00 | +0.00 |
| us | SNOW | dev | loss_making | 276.29 | 33.26 | 32.72 | 卖出 | -0.02 | +0.03 | +0.00 | +0.00 | +0.11 | -0.01 | -0.08 | +0.00 | +0.00 | +0.00 | +0.00 |
| us | AAPL | dev | ordinary | 358.54 | 275.13 | 217.78 | 卖出 | -0.23 | +0.00 | +0.04 | -0.02 | +0.06 | -0.00 | -0.18 | +0.00 | +0.00 | +0.00 | +0.00 |
| us | AMZN | dev | ordinary | 254.12 | 168.75 | 115.49 | 卖出 | -0.38 | -0.00 | -0.03 | -0.03 | +0.01 | -0.02 | -0.11 | -0.00 | +0.00 | +0.00 | +0.00 |
| us | BABA | held | ordinary | 89.68 | 136.52 | 124.89 | 买入 | -0.09 | +0.00 | +0.03 | -0.01 | +0.05 | +0.01 | -0.12 | -0.02 | +0.00 | +0.00 | +0.00 |
| us | JPM | held | bank | 322.96 | 380.36 | 380.36 | 持有 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| us | LLY | dev | fast_grower | 1392.38 | 749.87 | 521.04 | 卖出 | -0.36 | -0.03 | +0.02 | -0.00 | +0.10 | +0.02 | -0.20 | +0.00 | +0.00 | +0.00 | +0.00 |
| us | MU | held | cyclical | 646.95 | 752.78 | 674.74 | 持有 | -0.11 | +0.00 | +0.00 | -0.00 | +0.03 | +0.00 | -0.09 | -0.03 | +0.00 | +0.00 | +0.00 |
| us | NVDA | dev | fast_grower | 150.49 | 432.05 | 185.34 | 买入 → 持有 | -0.85 | -0.00 | +0.03 | -0.02 | +0.10 | -0.00 | -0.18 | +0.00 | +0.00 | +0.00 | +0.00 |
| us | NVO | dev | fast_grower | 41.07 | 144.60 | 85.22 | 买入 | -0.53 | -0.11 | +0.00 | +0.00 | +0.07 | -0.02 | -0.24 | +0.00 | +0.00 | +0.00 | +0.00 |
| us | O | dev | reit | 60.51 | 61.59 | 61.59 | 持有 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| us | PLTR | dev | fast_grower | 172.17 | 36.15 | 38.04 | 卖出 | +0.05 | +0.12 | -0.00 | -0.00 | +0.31 | -0.01 | -0.19 | +0.00 | +0.00 | +0.00 | +0.00 |
| us | TSM | held | ordinary | 353.34 | 476.32 | 319.58 | 买入 → 持有 | -0.40 | +0.00 | +0.04 | -0.02 | +0.11 | +0.02 | -0.20 | -0.02 | +0.00 | +0.00 | +0.00 |
| hk | 00700 | dev | ordinary | 357.60 | 471.29 | 501.31 | 持有 → 买入 | +0.06 | -0.00 | -0.00 | -0.01 | +0.02 | +0.03 | -0.03 | -0.05 | +0.00 | +0.00 | +0.00 |
| hk | 00823 | dev | reit | 39.72 | 53.79 | 53.79 | 买入 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| hk | 01167 | dev | pre_revenue | 3.94 |  |  | 不评级 | - | - | - | - | - | - | - | - | - | - | - |
| hk | 01211 | dev | fast_grower | 59.40 | 104.15 | 91.25 | 持有 | -0.13 | -0.00 | +0.03 | -0.00 | +0.04 | -0.01 | -0.03 | +0.00 | +0.00 | +0.00 | +0.00 |
| hk | 02318 | held | insurer | 53.85 | 64.92 | 64.92 | 持有 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |
| hk | 03968 | dev | bank | 51.70 | 58.38 | 58.38 | 持有 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 |

- **NVIDIA (432.05 → 185.34, 买入 → 持有).** Its forecast ends after one year, at $551bn and growing 82%. The bands
  compared it with 45 companies from the two largest size fifths that had grown 50% or more a year over 3 years. Their
  revenue grew 3.92 times on average over the 9 years after that, which gives $2,157bn in year 10. By distance, without the
  size limit, it is 1.95 times: the closest companies by size and growth together, mostly large ones. The size limit
  makes it 1.76 (20 companies, like 17 at equal weight, 3 as large at a start); the IMF's 4.1% a year instead of the
  last five years' 7.6%, 1.32; and the limits, 1.27 (6% of the paths are held, at most 2.5 times), $702bn in year 10. Matched on
  size alone it is the same 1.27: there aren't 100 companies of its size, so growth no longer narrows them. Most of the fall, 3.92 to
  1.95, is the companies compared, V3's finding (NVIDIA was 144 times their median revenue).
- **Novo Nordisk (144.60 → 85.22, 买入).** Its forecast ends after one year, at $46bn and 6.1% lower. Its past three
  years' 20.4% had put it in the 20-50% growth band, 118 companies whose revenue then grew 2.22 times. By distance, with
  its forecast's growth, it is 1.61; with the IMF's growth ahead, 1.21 (125 companies, like 100). The limits don't touch it. Matched on
  size alone it would be 1.35: its forecast takes 10% off the value (0.11 in logs). That is V4's finding.
- **688795 (73.86 → 74.41, 卖出):** hardly changed (G +0.01). Its mean is well above its median, and the top 10% of its
  paths supply nearly 30% of it (the table above). **Palantir (36.15 → 38.04)** and **Snowflake (33.26 → 32.72)** too.
- **The other large US companies fall for the same reasons:** Amazon (168.75 → 115.49; 10 companies, like 6, 2 as large;
  38% of its paths are held to the limit, because its revenue is already 0.61% of world output and the highest on file
  is 0.67%; without any limits it would be 3% higher), TSMC (476.32 → 319.58, 买入 → 持有), Lilly (749.87 → 521.04) and
  Apple (275.13 → 217.78).
- **Micron (752.78 → 674.74, 持有)** stays on its normal year (its revenue grew 14% a year across the cycle).
- **Tencent (471.29 → 501.31, 持有 → 买入):** 29 companies like it, 5 as large; 13% of the paths held to a limit. HK's
  history is survivors only (1.6% of its windows failed, 14% of the US's), so its values can be too high, and 买入 ratings there are the
  most exposed; the history can't measure it (entry 42). **恒瑞 A (35.57 → 38.47)** and **君实生物 A (11.54 → 13.20)** go from 卖出 to 持有 (both held out).
- Banks, insurers, REITs and 中国神华 (valued on its dividends) don't move: their methods have no growth paths.

### What this can't answer

- Whether the model is better at valuing companies: no past forecasts or rates exist to test it on, so it was tested on
  revenue, not value.
- Whether the weights match a forecast as well as a realized growth rate: the history has only the latter.
- Whether the next decade is like the last: the history's start years are 2010-2015 (HK 2016-2018).
- The HK history's survivor bias: both sides of every test here are survivors.
- The held-out companies: stage 42, whose check isn't independent of this history (entry 42).

## 38. Stage 39: discount rates and one set of cash-flow rules (2026-12-01; backtest/rules.py, backtest/bench.py)

PLAN.md "Valuation and target price" and "Rating" ("Since stage 39") have the rules, their reasons and sources. This
section has what they rest on and what they change. Only development companies are valued on their own, predicted or
tabled; each market's total values every member, held-out ones too, as the solved rate it replaces did (noted in entry
42). Commands:

    STOCKREPORT_DATA=data/backtest/bench/frozen uv run python -m backtest.rules rates|sheets|persist|effects|slopes
    uv run python -m backtest.bench values --label after39

`values --label before39`, run before any change, equals `after38` on all 160 rows apart from run times. Three inputs
were added once to the frozen root, and the earlier code reads none of them: Damodaran's premium of 2026-12-01
(research/damodaran/premium.csv), the US members' statements (`inputs39`: SEC, 676 of 678 non-financials, 99.0% of their
value; not Exxon and Canadian National) and CN's revenue forecasts (`inputs39 --market cn`: Eastmoney, 674 of 714, 98%
of their value). No source refused a request. The bench now stops if its data root isn't the frozen folder spelled in
full: `value_one` knows a company's sheet by its path, so under a relative path or a link it read the sheet as stage 36
built it, without stage 37's inputs (NVIDIA 138.55 instead of 134.29, in a check, not in a bench run).

### What the rate rests on

- US cost of equity = 3.9500% + beta x 4.4600% in all 96 industries (largest miss 6e-17); his US premium is 4.46% and the US default spread 0.23%, so the Treasury yield behind it is 4.18%
- the most common US industry cost of debt, 5.2913% (47 of 96), is that riskless rate + 0.23% + 1.11%
- So his US premium of 4.46% belongs with the Treasury yield less the US default spread. Beside the full yield, as the
  absolute view had it, it counts 0.23 points twice. His monthly premium (4.62% on 2026-12-01) is over the full yield.

How an equity's beta goes with debt across his operating industries of 10 companies or more (January 2026). In all three
tables, one equity beta for every industry is closer to its own than one business beta relevered for its debt, most of
all where debt is highest:

| table | industries | beta and D/E (rank corr.) | unlevered beta and D/E | error, one equity beta | error, one business beta | most debt: one equity beta | most debt: one business beta | largest debt share |
|---|---|---|---|---|---|---|---|---|
| US | 73 | -0.404 | -0.730 | 0.198 | 0.262 | 0.260 | 0.382 | 0.531 |
| Global | 82 | -0.566 | -0.789 | 0.225 | 0.308 | 0.217 | 0.379 | 0.554 |
| China | 64 | -0.425 | -0.754 | 0.266 | 0.452 | 0.281 | 0.703 | 0.701 |

The scored development companies with a cost of capital (98): the debt over the largest share in those tables (the
region's: 53% in the US, 55% elsewhere), the cost of debt held at the cost of equity, and debt without an interest
figure (given the BBB behind his most common cost of debt; it had been AAA):

| market | companies | debt_over_the_limit | debt_cost_capped | debt_without_interest | of_those_D_E_over_10 | lowest_over_riskless_unlimited | lowest_over_riskless |
|---|---|---|---|---|---|---|---|
| cn | 34 | 6 | 13 | 0 | 0 | 0.016 | 0.029 |
| hk | 31 | 5 | 10 | 0 | 0 | 0.020 | 0.024 |
| us | 33 | 4 | 6 | 5 | 5 | 0.021 | 0.026 |

Financials' books over nominal GDP, a year over 5 years, each company's median window, by size third (growth.books). The
sign of size differs by market, so no size rule is used:

| market | companies | start_years | q25 | median | q75 | median, small third | median, mid third | median, large third |
|---|---|---|---|---|---|---|---|---|
| us | 428 | 2009-2020 | -0.033 | 0.012 | 0.090 | 0.074 | 0.018 | -0.013 |
| cn | 84 | 2009-2020 | 0.014 | 0.060 | 0.094 | 0.038 | 0.056 | 0.071 |
| hk | 130 | 2015-2021 | -0.103 | -0.027 | 0.041 | -0.074 | -0.076 | 0.027 |

### The market's total: every member, from the daily tables

A total from the bench's companies alone isn't known well enough to set a stock against. Its 90% range over resamples of
the companies, with their sampling weights (`before39`'s values):

| market | form | companies | total | low | high |
|---|---|---|---|---|---|
| us | other | 33 | 0.821 | 0.692 | 0.966 |
| us | financial | 4 | 1.163 | 1.098 | 1.264 |
| cn | other | 32 | 2.614 | 0.881 | 5.325 |
| cn | financial | 3 | 1.159 | 0.854 | 1.562 |
| hk | other | 31 | 1.716 | 0.961 | 2.747 |
| hk | financial | 4 | 1.232 | 1.079 | 1.707 |

So every member is valued from the daily tables by the report's own functions (research/market.py). Against their full
fact sheets, the development companies' value-weighted totals were 0.66 (US), 0.56 (CN) and 0.81 (HK) of the sheets' for
non-financials in the first version. Swapping one part of the full sheet in at a time showed why (one-off runs, not
saved): past operating margins read as net ones (they now go back through the company's own bridge, as a consensus
year's profit does: 0.70, 0.84 and 1.01); a peer group and US dividends left out (0.74, 0.84 and 0.99); and the US's
filings, kept by the weekly SEC step (0.96). The limit on debt's weight then took CN to 0.76, because China State
Construction (601668, 45% of that total) had hidden the gap: 0.62 without it. CN's revenue forecasts brought it to the
0.87 below. Now (`no_revenue`: the full sheet without its revenue forecasts, so without its profit forecasts too):

| market | form | against_full | n | median_ratio | p10 | p90 | weighted | weighted_90% | same_type |
|---|---|---|---|---|---|---|---|---|---|
| cn | other | no_revenue | 28 | 0.85 | 0.51 | 1.01 | 0.88 | 0.75-0.93 |  |
| cn | other | light | 26 | 0.95 | 0.52 | 1.20 | 0.87 | 0.77-0.93 | 0.96 |
| cn | financial | no_revenue | 3 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00-1.00 |  |
| cn | financial | light | 3 | 0.96 | 0.93 | 0.99 | 0.97 | 0.94-0.99 | 1.00 |
| hk | other | no_revenue | 30 | 0.82 | 0.33 | 1.24 | 0.98 | 0.91-1.07 |  |
| hk | other | light | 30 | 0.92 | 0.35 | 1.70 | 0.96 | 0.81-1.09 | 0.93 |
| hk | financial | no_revenue | 4 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00-1.00 |  |
| hk | financial | light | 4 | 0.93 | 0.86 | 1.02 | 0.91 | 0.87-1.02 | 0.75 |
| us | other | no_revenue | 32 | 1.00 | 0.82 | 1.18 | 0.99 | 0.94-1.04 |  |
| us | other | light | 32 | 0.99 | 0.82 | 1.17 | 0.96 | 0.91-1.02 | 0.91 |
| us | financial | no_revenue | 3 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00-1.00 |  |
| us | financial | light | 3 | 0.98 | 0.97 | 1.00 | 1.00 | 0.97-1.00 | 1.00 |

What is left is mostly the long-term stakes the tables don't have (with the sheets' stakes CN's total goes from 0.87 to
0.94). **A CN stock therefore looks about 15% cheaper against its market than full sheets would show (90% range 8% to
30%), and a US or HK one about 4%.** Those ranges are wide: CN's three largest companies are 59% of its total (0.81-0.90
without one of them).

### How long high returns last

Mauboussin and Callahan (2023, read in full but its reference list) sort companies into fifths by one year's return on
capital adjusted for intangibles: the top fifth's lead over the bottom one falls from 35 to 15 points over 2017-2022
(43% kept). Our rule (value.moat, fade.excess_keep) keeps 79% in the US over 5 years. Before choosing either, their
measure was built on our data and changed one step at a time (return on equity, without financials but where said, 5
years on):

| market | companies | measure | kept_5y | a_year | n | start_years |
|---|---|---|---|---|---|---|
| us | SEC frames, every filer | one year's fifths, 2017 to 2022 (the study: 0.43, adjusted ROIC) | 0.67 | 0.92 | 3002.00 | 1.00 |
| us | SEC frames, every filer | one year's fifths, every start year | 0.55 | 0.89 | 34715.00 | 12.00 |
| us | SEC frames, every filer | 2 points over the hurdle in one year | 0.53 | 0.88 | 1651.00 | 8.00 |
| us | SEC frames, every filer | over it in each of the last 5 years | 0.68 | 0.93 | 785.00 | 8.00 |
| us | SEC frames, every filer | the same, net of the market's drift: the rule | 0.67 | 0.92 | 785.00 | 8.00 |
| us | SEC frames, the largest each year | one year's fifths, 2017 to 2022 (the study: 0.43, adjusted ROIC) | 0.55 | 0.89 | 691.00 | 1.00 |
| us | SEC frames, the largest each year | one year's fifths, every start year | 0.53 | 0.88 | 7918.00 | 12.00 |
| us | SEC frames, the largest each year | 2 points over the hurdle in one year | 0.75 | 0.95 | 682.00 | 8.00 |
| us | SEC frames, the largest each year | over it in each of the last 5 years | 0.83 | 0.96 | 440.00 | 8.00 |
| us | SEC frames, the largest each year | the same, net of the market's drift: the rule | 0.80 | 0.96 | 440.00 | 8.00 |
| us | today's listings (by ticker, so with financials) | one year's fifths, 2017 to 2022 (the study: 0.43, adjusted ROIC) | 0.84 | 0.97 | 878.00 | 1.00 |
| us | today's listings (by ticker, so with financials) | one year's fifths, every start year | 0.55 | 0.89 | 5308.00 | 6.00 |
| us | today's listings (by ticker, so with financials) | 2 points over the hurdle in one year | 0.91 | 0.98 | 486.00 | 2.00 |
| us | today's listings (by ticker, so with financials) | over it in each of the last 5 years | 0.97 | 0.99 | 300.00 | 2.00 |
| us | today's listings (by ticker, so with financials) | the same, net of the market's drift: the rule | 0.79 | 0.95 | 300.00 | 2.00 |
| us | fade.excess_keep, with financials | the rule as it runs | 0.79 | 0.95 |  |  |
| cn | the history table | one year's fifths, every start year | 0.27 | 0.77 | 48854.00 | 12.00 |
| cn | the history table | 2 points over the hurdle in one year | 0.09 | 0.62 | 3848.00 | 8.00 |
| cn | the history table | over it in each of the last 5 years | 0.09 | 0.62 | 3040.00 | 8.00 |
| cn | the history table | the same, net of the market's drift: the rule | 0.59 | 0.90 | 3040.00 | 8.00 |
| cn | fade.excess_keep, with financials | the rule as it runs | 0.59 | 0.90 |  |  |
| hk | the history table | one year's fifths, every start year | 0.11 | 0.65 | 13104.00 | 6.00 |
| hk | the history table | 2 points over the hurdle in one year | -0.15 | 0.00 | 731.00 | 2.00 |
| hk | the history table | over it in each of the last 5 years | -0.06 | 0.00 | 432.00 | 2.00 |
| hk | the history table | the same, net of the market's drift: the rule | 0.41 | 0.84 | 432.00 | 2.00 |
| hk | fade.excess_keep, with financials | the rule as it runs | 0.48 | 0.86 |  |  |

- **The same window and measure:** 0.55 among the largest US filers (the population our rules are used on), against
  their 0.43. Over every start year it is 0.53. The 0.12 left can't be reproduced: their return is on capital adjusted
  for intangibles, for which there is no data here.
- **The step that matters is the selection:** a lead that has already lasted 5 years lasts longer (0.80) than a lead in
  one year (0.53 for the fifths), as it should.
- **The US rule stands.** Today's listings give 0.79 on 2 start years and 300 companies. The largest filers each year,
  those since gone included, give 0.80 without financials on 8 start years and 440 companies (with financials 0.79, 481
  companies: a one-off run). A first reading, that today's listings make returns look longer-lasting, was wrong: the
  0.67 of every SEC filer comes from the small ones. Of the largest, those without a listed ticker today keep 0.66, but
  they are 131 of 1,783 cases (a one-off run).
- CN and HK fade faster by every measure. Without the market's drift their leads nearly vanish (0.09 and -0.06), because
  returns fell across both markets in those years; the rule takes the drift off.
- Nothing here supports excess returns that last longer than the rule's, and the study's fade is faster.

### What each cash-flow rule adds

Each market's 100 largest non-financial members that aren't held out, and its financials, at the published rate. Each
rule was switched alone, and the totals compare the same members both times. One company fewer counts where it has no
value with a rule switched:

| market | form | rule | members | value_over_price | effect | share_of_value |
|---|---|---|---|---|---|---|
| us | financial | as it is | 58 | 0.834 | 0.000 | 0.000 |
| us | financial | no excess return on new capital after year 10 | 58 | 0.818 | -0.016 | -0.019 |
| us | financial | excess return lasts 15 years after year 10 (its odds come true) | 58 | 0.835 | 0.001 | 0.001 |
| us | financial | excess return on new capital never ends (where there is one) | 58 | 0.855 | 0.021 | 0.026 |
| us | financial | no growth after year 10 | 58 | 0.806 | -0.027 | -0.033 |
| us | financial | growth after year 10 at the government yield (until stage 39) | 58 | 0.837 | 0.004 | 0.005 |
| us | other | as it is | 99 | 0.456 | 0.000 | 0.000 |
| us | other | no excess return on new capital after year 10 | 99 | 0.419 | -0.037 | -0.081 |
| us | other | excess return lasts 15 years after year 10 (its odds come true) | 99 | 0.457 | 0.001 | 0.002 |
| us | other | margins never fade to their own median | 99 | 0.506 | 0.050 | 0.109 |
| us | other | excess return on new capital never ends (where there is one) | 99 | 0.501 | 0.044 | 0.097 |
| us | other | no growth after year 10 | 99 | 0.412 | -0.044 | -0.096 |
| us | other | growth after year 10 at the government yield (until stage 39) | 99 | 0.465 | 0.009 | 0.020 |
| us | other | one path instead of the mean over comparable companies' | 99 | 0.461 | 0.005 | 0.011 |
| us | other | stakes valued apart left out | 99 | 0.446 | -0.011 | -0.023 |
| cn | financial | as it is | 45 | 2.244 | 0.000 | 0.000 |
| cn | financial | no excess return on new capital after year 10 | 45 | 2.225 | -0.020 | -0.009 |
| cn | financial | excess return lasts 15 years after year 10 (its odds come true) | 45 | 2.245 | 0.000 | 0.000 |
| cn | financial | excess return on new capital never ends (where there is one) | 45 | 2.281 | 0.037 | 0.016 |
| cn | financial | no growth after year 10 | 45 | 2.206 | -0.039 | -0.017 |
| cn | financial | growth after year 10 at the government yield (until stage 39) | 45 | 2.269 | 0.025 | 0.011 |
| cn | other | as it is | 97 | 1.196 | 0.000 | 0.000 |
| cn | other | no excess return on new capital after year 10 | 97 | 1.178 | -0.018 | -0.015 |
| cn | other | excess return lasts 15 years after year 10 (its odds come true) | 97 | 1.196 | 0.001 | 0.001 |
| cn | other | margins never fade to their own median | 96 | 1.370 | 0.170 | 0.142 |
| cn | other | excess return on new capital never ends (where there is one) | 97 | 1.235 | 0.039 | 0.033 |
| cn | other | no growth after year 10 | 97 | 1.169 | -0.027 | -0.023 |
| cn | other | growth after year 10 at the government yield (until stage 39) | 97 | 1.213 | 0.018 | 0.015 |
| cn | other | one path instead of the mean over comparable companies' | 90 | 1.228 | -0.001 | -0.001 |
| cn | other | stakes valued apart left out | 97 | 1.196 | 0.000 | 0.000 |
| hk | financial | as it is | 22 | 2.866 | 0.000 | 0.000 |
| hk | financial | no excess return on new capital after year 10 | 22 | 2.854 | -0.012 | -0.004 |
| hk | financial | excess return lasts 15 years after year 10 (its odds come true) | 22 | 2.866 | 0.000 | 0.000 |
| hk | financial | excess return on new capital never ends (where there is one) | 22 | 2.897 | 0.031 | 0.011 |
| hk | financial | no growth after year 10 | 22 | 2.828 | -0.038 | -0.013 |
| hk | financial | growth after year 10 at the government yield (until stage 39) | 22 | 2.890 | 0.023 | 0.008 |
| hk | other | as it is | 100 | 1.817 | 0.000 | 0.000 |
| hk | other | no excess return on new capital after year 10 | 100 | 1.798 | -0.019 | -0.010 |
| hk | other | excess return lasts 15 years after year 10 (its odds come true) | 100 | 1.818 | 0.001 | 0.000 |
| hk | other | margins never fade to their own median | 99 | 1.799 | -0.022 | -0.012 |
| hk | other | excess return on new capital never ends (where there is one) | 100 | 1.878 | 0.061 | 0.034 |
| hk | other | no growth after year 10 | 100 | 1.776 | -0.041 | -0.023 |
| hk | other | growth after year 10 at the government yield (until stage 39) | 100 | 1.844 | 0.027 | 0.015 |
| hk | other | one path instead of the mean over comparable companies' | 97 | 1.867 | 0.026 | 0.014 |
| hk | other | stakes valued apart left out | 100 | 1.817 | 0.000 | 0.000 |

What the US's statements say beside the model (CN's and HK's daily tables have no capital spending, dividends paid or
buybacks), and what the R&D that keeps growing after year 10 would be worth: it is expensed, and again taken off as
reinvestment. The lives are a span to size it. No source for them was read, so it isn't corrected:

| measure | us | cn | hk |
|---|---|---|---|
| members | 100.000 | 100.000 | 100.000 |
| model reinvestment / NOPAT, years 1-3 | 0.090 | 0.343 | 1.042 |
| reported (capex - depreciation) / NOPAT | 0.229 |  |  |
| reported dividends / profit | 0.295 |  |  |
| reported buybacks / profit | 0.440 |  |  |
| R&D growth charged twice, 3-year life / value | 0.013 | 0.007 | 0.005 |
| R&D growth charged twice, 5-year life / value | 0.019 | 0.011 | 0.008 |
| R&D growth charged twice, 10-year life / value | 0.033 | 0.020 | 0.014 |

An index model of the US's members as one firm, in the way an implied premium is solved (his spreadsheet wasn't read; its
structure is our reading of "trailing 12 month, with adjusted payout"). At our growth, with new capital earning its cost,
it gives 0.46, as the DCFs do:

| market | index model | growth, 5 years | value_over_price |
|---|---|---|---|
| us | analysts' growth, then today's return on new capital for ever | 0.155 | 1.121 |
| us | our DCFs' growth, then today's return on new capital for ever | 0.020 | 0.632 |
| us | analysts' growth, then new capital earns its cost | 0.155 | 0.809 |
| us | our DCFs' growth, then new capital earns its cost | 0.020 | 0.464 |
| us | inputs: earnings yield 4.2%, ROE 28%, payout 74%, rate 9.47%, riskless 4.62%, stable growth 4.14% |  |  |

- **No rule takes the US's value down by itself.** Excess returns on new capital that never end add 10% and margins that
  never fade 11%; both fade at measured rates, and the study above fades faster. Growth after year 10 at the government
  yield adds 2%, the mean over the paths instead of one path moves the total by 1%, and the R&D charged twice is 1-3%.
  The model reinvests less than the companies do (9% of operating profit after tax in years 1-3 against 23%) and so pays
  out more. US financials are at 0.83.
- **What is left is expected growth and returns on new investment.** Damodaran's premium is solved from analysts' growth
  (15.5% a year for 5 years here) and goes with returns that don't fall to their cost: 1.12. Our growth alone takes that
  to 0.63, and returns that fall to their cost take it to 0.46. Analysts' growth is known to be optimistic (La Porta 1996;
  Chan, Karceski and Lakonishok 2003, cited in "Forecast"), so neither rule was changed. A premium solved from generous
  cash flows is high for cautious ones: that is why the market's own ratio is shown and divided out.
- **The weakest part is the largest companies' growth (stage 38's).** In the US history they grew little, in today's
  money:

| revenue, $bn | companies | windows | total revenue, a year | median company, a year |
|---|---|---|---|---|
| 1-5 | 676 | 2593 | 0.066 | 0.051 |
| 5-20 | 392 | 1602 | 0.054 | 0.034 |
| 20-50 | 141 | 566 | 0.021 | 0.011 |
| 50-100 | 59 | 205 | 0.002 | 0.006 |
| 100+ | 40 | 206 | 0.024 | 0.029 |

  Few companies were as large (40 at $100bn or more, 2010-2015 starts, among them oil companies whose revenue fell in
  2014-16), so growth no longer narrows the group. Amazon, with revenue up 15%, gets -2.1% a year for 5 years (its member
  sheet, without revenue forecasts: a one-off run). It takes the US's total down most:

| market | by market value | share of value | value_over_price | median |
|---|---|---|---|---|
| us | 1-10 | 0.355 | 0.410 | 0.402 |
| us | 11-50 | 0.225 | 0.448 | 0.383 |
| us | 51-200 | 0.234 | 0.629 | 0.490 |
| us | 201-681 | 0.186 | 0.584 | 0.499 |
| cn | 1-10 | 0.232 | 1.181 | 1.092 |
| cn | 11-50 | 0.223 | 1.151 | 0.877 |
| cn | 51-200 | 0.258 | 1.079 | 0.897 |
| cn | 201-703 | 0.288 | 1.131 | 0.857 |
| hk | 1-10 | 0.460 | 1.548 | 1.399 |
| hk | 11-50 | 0.313 | 2.080 | 1.778 |
| hk | 51-200 | 0.209 | 2.636 | 1.994 |
| hk | 201-262 | 0.018 | 2.955 | 1.260 |

  So against its total, a US company outside the 50 largest looks cheap and the largest look dear. In HK's mainland
  group the 10 largest are at 1.55 and those from 51st to 200th at 2.64; CN has no such pattern. Dividing by one total
  can't take this out. Entry 42 checks it.
- **CN and HK are worth more than their prices** (non-financials 1.20 and 1.82 here, financials 2.24 and 2.87), at a
  riskless rate of 1.0% for CNY and a cost of equity of 6.5%. The same rules, switched one by one, move them little:
  margins that never fade would add 14% to CN's, and nothing else moves either by more than 4%. The market may ask for more than a premium over a low
  CNY yield, or the rules may credit too much; this stage can't tell which. Their ratio is divided out by group.

### Before and after (development companies)

Value over price, before → after. "After" is the value the rating reads: at the published rate, over the ratio of its
market's group; "absolute" is the same value before that. The later columns are what each change adds: the mean log
change of the rating's value with it on against with it switched back (its market's members too), with the mean size in
brackets, on companies with the same main method and a value over 2% of the price both ways. They come from one-off copies of the
code, not committed. **The control, with nothing switched back, equals `after39` on all 157 fact sheets: the values, the
absolute values, the market's ratios, the rates, the ratings, the types and the main methods.** They don't add up: the
changes act together.
- **rate + market** is the new code at each company's old solved cost of equity, not set against its market: the old
  method with the other new rules on. **net yield** uses the whole yield, **Dec premium** January's 4.23%, and the rest
  switch off one rule each: the **debt cost cap**, the limit on **debt weight**, BBB for **missing interest**, the
  **growth limit** after year 10 and **book growth** (financials on the old size fifth). The moat's hurdle at the new
  rate moved nothing (0.00 in every market) and has no column.

#### By market

| market | n | median | absolute | middle half | under 1/3 | over 3 | median move | rate + market | net yield | Dec premium | debt cost cap | debt weight | missing interest | growth limit | book growth |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | 39 | 0.93 → 0.90 | 1.21 | 0.34-2.03 → 0.31-1.64 | 0.26 → 0.28 | 0.10 → 0.13 | -17% | -0.17 (0.17) | +0.03 (0.05) | -0.02 (0.02) | +0.05 (0.06) | +0.00 (0.07) | +0.00 (0.00) | +0.00 (0.01) | +0.00 (0.00) |
| hk | 40 | 1.18 → 0.97 | 1.84 | 0.50-1.86 → 0.52-1.50 | 0.15 → 0.15 | 0.15 → 0.10 | -20% | -0.15 (0.29) | +0.01 (0.06) | -0.01 (0.03) | +0.16 (0.17) | +0.04 (0.11) | +0.01 (0.01) | +0.01 (0.01) | -0.00 (0.00) |
| us | 46 | 0.91 → 1.22 | 0.74 | 0.37-1.20 → 0.51-1.70 | 0.24 → 0.17 | 0.07 → 0.09 | +37% | +0.26 (0.31) | +0.01 (0.03) | -0.01 (0.02) | +0.07 (0.08) | -0.02 (0.03) | -0.01 (0.02) | +0.01 (0.02) | -0.00 (0.00) |

#### By type

| market | type | n | median | absolute | middle half | under 1/3 | over 3 | median move | rate + market | net yield | Dec premium | debt cost cap | debt weight | missing interest | growth limit | book growth |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | bank | 2 | 1.55 → 1.44 | 3.34 | 1.53-1.56 → 1.44-1.44 | 0.00 → 0.00 | 0.00 → 0.00 | -7% | -0.07 (0.07) | -0.01 (0.01) | +0.01 (0.01) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | -0.00 (0.00) | +0.00 (0.00) |
| cn | broker | 1 | 0.75 → 0.69 | 1.60 | 0.75-0.75 → 0.69-0.69 | 0.00 → 0.00 | 0.00 → 0.00 | -8% | -0.07 (0.07) | -0.00 (0.00) | +0.01 (0.01) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.01 (0.01) | -0.00 (0.00) |
| cn | cyclical | 6 | 1.98 → 1.67 | 1.89 | 1.18-2.07 → 1.21-4.04 | 0.00 → 0.00 | 0.17 → 0.33 | -17% | -0.17 (0.17) | +0.00 (0.03) | -0.00 (0.01) | +0.24 (0.25) | +0.04 (0.04) | +0.00 (0.00) | +0.00 (0.01) | +0.00 (0.00) |
| cn | fast_grower | 8 | 0.57 → 0.47 | 0.54 | 0.25-1.82 → 0.21-1.50 | 0.38 → 0.38 | 0.00 → 0.00 | -17% | -0.18 (0.18) | +0.03 (0.06) | -0.02 (0.02) | +0.00 (0.01) | +0.04 (0.04) | +0.00 (0.00) | -0.00 (0.01) | +0.00 (0.00) |
| cn | income | 1 | 1.35 → 1.10 | 1.25 | 1.35-1.35 → 1.10-1.10 | 0.00 → 0.00 | 0.00 → 0.00 | -18% | -0.18 (0.18) | +0.12 (0.12) | -0.02 (0.02) | -0.01 (0.01) | +0.04 (0.04) | +0.00 (0.00) | -0.00 (0.00) | +0.00 (0.00) |
| cn | loss_making | 6 | 0.25 → 0.24 | 0.19 | 0.16-0.49 → 0.15-0.49 | 0.67 → 0.67 | 0.17 → 0.17 | -1% | -0.12 (0.12) | +0.01 (0.01) | -0.01 (0.01) | +0.06 (0.06) | +0.03 (0.03) | +0.00 (0.00) | +0.01 (0.01) | +0.00 (0.00) |
| cn | ordinary | 15 | 1.09 → 0.90 | 1.02 | 0.47-2.50 → 0.39-1.78 | 0.20 → 0.27 | 0.13 → 0.13 | -17% | -0.19 (0.19) | +0.05 (0.08) | -0.03 (0.04) | +0.00 (0.02) | -0.05 (0.12) | +0.00 (0.00) | +0.00 (0.01) | +0.00 (0.00) |
| hk | bank | 1 | 1.09 → 1.04 | 3.16 | 1.09-1.09 → 1.04-1.04 | 0.00 → 0.00 | 0.00 → 0.00 | -4% | +0.00 (0.00) | -0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | -0.00 (0.00) | -0.01 (0.01) |
| hk | broker | 1 | 0.99 → 0.89 | 2.69 | 0.99-0.99 → 0.89-0.89 | 0.00 → 0.00 | 0.00 → 0.00 | -10% | -0.06 (0.06) | -0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | -0.01 (0.01) |
| hk | cyclical | 2 | 5.30 → 1.82 | 3.59 | 2.66-7.93 → 0.94-2.71 | 0.50 → 0.50 | 0.50 → 0.50 | -25% | +0.25 (0.26) | +0.17 (0.17) | -0.07 (0.07) | -0.02 (0.02) | -0.20 (0.32) | +0.01 (0.01) | +0.01 (0.01) | +0.00 (0.00) |
| hk | fast_grower | 7 | 1.40 → 1.13 | 1.88 | 1.29-1.66 → 0.97-1.35 | 0.14 → 0.14 | 0.14 → 0.00 | -21% | -0.23 (0.23) | -0.03 (0.05) | +0.01 (0.01) | -0.01 (0.01) | +0.08 (0.08) | +0.01 (0.01) | -0.00 (0.01) | +0.00 (0.00) |
| hk | holding | 1 | 2.84 → 2.47 | 2.19 | 2.84-2.84 → 2.47-2.47 | 0.00 → 0.00 | 0.00 → 0.00 | -13% | -0.12 (0.12) | +0.05 (0.05) | +0.01 (0.01) | -0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | -0.00 (0.00) | +0.00 (0.00) |
| hk | insurer | 2 | 1.83 → 1.50 | 4.55 | 1.64-2.01 → 1.37-1.63 | 0.00 → 0.00 | 0.00 → 0.00 | -17% | -0.18 (0.18) | -0.02 (0.02) | +0.01 (0.01) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | -0.00 (0.00) | +0.00 (0.01) |
| hk | loss_making | 11 | 0.44 → 0.51 | 0.97 | 0.21-0.53 → 0.33-0.74 | 0.36 → 0.36 | 0.00 → 0.00 | +13% | -0.12 (0.48) | +0.03 (0.10) | -0.03 (0.06) | +0.62 (0.62) | +0.02 (0.14) | +0.01 (0.01) | +0.01 (0.02) | +0.00 (0.00) |
| hk | ordinary | 15 | 1.66 → 1.30 | 2.48 | 0.98-2.78 → 0.91-2.12 | 0.00 → 0.00 | 0.27 → 0.20 | -24% | -0.22 (0.23) | +0.00 (0.03) | +0.00 (0.01) | -0.01 (0.01) | +0.07 (0.09) | +0.01 (0.01) | +0.01 (0.01) | +0.00 (0.00) |
| us | bank | 3 | 1.15 → 1.25 | 1.08 | 1.14-1.25 → 1.18-1.28 | 0.00 → 0.00 | 0.00 → 0.00 | -2% | +0.07 (0.07) | -0.00 (0.00) | +0.01 (0.01) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.01 (0.04) |
| us | cyclical | 2 | 1.30 → 1.76 | 0.88 | 1.26-1.35 → 1.74-1.78 | 0.00 → 0.00 | 0.00 → 0.00 | +35% | +0.33 (0.33) | +0.00 (0.01) | -0.00 (0.01) | -0.00 (0.00) | +0.00 (0.00) | +0.01 (0.01) | -0.00 (0.01) | +0.00 (0.00) |
| us | fast_grower | 2 | 1.07 → 1.60 | 0.80 | 1.02-1.11 → 1.54-1.65 | 0.00 → 0.00 | 0.00 → 0.00 | +50% | +0.42 (0.42) | -0.01 (0.01) | +0.01 (0.01) | -0.00 (0.00) | +0.00 (0.00) | +0.01 (0.01) | +0.01 (0.01) | +0.00 (0.00) |
| us | income | 5 | 0.66 → 0.66 | 0.33 | 0.37-1.31 → 0.30-2.34 | 0.20 → 0.40 | 0.00 → 0.20 | +79% | +0.24 (0.46) | +0.06 (0.06) | -0.05 (0.05) | -0.00 (0.00) | +0.00 (0.00) | -0.08 (0.08) | -0.01 (0.03) | +0.00 (0.00) |
| us | insurer | 2 | 1.33 → 1.23 | 1.29 | 1.14-1.51 → 1.09-1.36 | 0.00 → 0.00 | 0.00 → 0.00 | -6% | +0.04 (0.04) | -0.00 (0.00) | +0.01 (0.01) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | +0.00 (0.00) | -0.05 (0.05) |
| us | loss_making | 6 | 0.58 → 0.92 | 0.87 | 0.28-1.03 → 0.51-2.00 | 0.50 → 0.00 | 0.17 → 0.17 | +49% | +0.10 (0.33) | -0.00 (0.06) | -0.01 (0.04) | +0.50 (0.51) | +0.01 (0.04) | +0.00 (0.01) | +0.02 (0.02) | +0.00 (0.00) |
| us | ordinary | 25 | 0.74 → 1.03 | 0.52 | 0.31-1.10 → 0.34-1.64 | 0.28 → 0.24 | 0.08 → 0.08 | +36% | +0.31 (0.31) | +0.00 (0.02) | -0.01 (0.02) | +0.01 (0.02) | -0.04 (0.04) | -0.01 (0.02) | +0.01 (0.02) | +0.00 (0.00) |
| us | reit | 1 | 0.93 → 1.66 | 0.83 | 0.93-0.93 → 1.66-1.66 | 0.00 → 0.00 | 0.00 → 0.00 | +79% | +0.58 (0.58) | +0.00 (0.00) | -0.01 (0.01) | -0.00 (0.00) | +0.00 (0.00) | +0.01 (0.01) | -0.04 (0.04) | +0.00 (0.00) |

#### By size (thirds of each market)

| market | size | n | median | absolute | middle half | under 1/3 | over 3 | median move | rate + market | net yield | Dec premium | debt cost cap | debt weight | missing interest | growth limit | book growth |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | low | 13 | 1.87 → 1.54 | 1.39 | 0.82-2.89 → 0.66-2.41 | 0.23 → 0.23 | 0.15 → 0.15 | -17% | -0.16 (0.16) | +0.01 (0.03) | -0.01 (0.02) | +0.03 (0.04) | +0.04 (0.04) | +0.00 (0.00) | +0.00 (0.01) | +0.00 (0.00) |
| cn | mid | 13 | 0.78 → 1.07 | 1.21 | 0.40-1.94 → 0.32-1.63 | 0.23 → 0.31 | 0.00 → 0.08 | -16% | -0.18 (0.18) | +0.05 (0.07) | -0.03 (0.04) | +0.13 (0.14) | -0.01 (0.08) | +0.00 (0.00) | +0.01 (0.01) | +0.00 (0.00) |
| cn | high | 13 | 0.61 → 0.56 | 0.91 | 0.27-1.57 → 0.21-1.44 | 0.31 → 0.31 | 0.15 → 0.15 | -17% | -0.15 (0.15) | +0.03 (0.05) | -0.01 (0.01) | -0.00 (0.01) | -0.03 (0.09) | +0.00 (0.00) | -0.00 (0.01) | +0.00 (0.00) |
| hk | low | 14 | 0.98 → 0.94 | 1.76 | 0.47-2.01 → 0.67-1.61 | 0.07 → 0.14 | 0.21 → 0.21 | -20% | -0.27 (0.27) | -0.01 (0.05) | -0.00 (0.02) | +0.35 (0.36) | +0.03 (0.11) | +0.01 (0.01) | +0.01 (0.01) | +0.00 (0.00) |
| hk | mid | 13 | 0.69 → 0.53 | 1.04 | 0.24-1.40 → 0.35-1.22 | 0.31 → 0.23 | 0.08 → 0.00 | -25% | -0.08 (0.41) | +0.02 (0.09) | -0.02 (0.05) | +0.10 (0.13) | +0.05 (0.15) | +0.01 (0.01) | +0.01 (0.01) | +0.00 (0.00) |
| hk | high | 13 | 1.66 → 1.26 | 2.56 | 0.99-2.20 → 0.89-1.76 | 0.08 → 0.08 | 0.15 → 0.08 | -13% | -0.10 (0.19) | +0.03 (0.05) | -0.01 (0.02) | -0.01 (0.01) | +0.04 (0.06) | +0.00 (0.00) | +0.00 (0.01) | -0.00 (0.00) |
| us | low | 16 | 0.90 → 1.03 | 0.73 | 0.45-1.47 → 0.37-1.85 | 0.19 → 0.19 | 0.19 → 0.19 | +33% | +0.14 (0.31) | +0.01 (0.04) | -0.02 (0.04) | +0.08 (0.08) | -0.04 (0.06) | -0.02 (0.03) | +0.01 (0.02) | -0.01 (0.01) |
| us | mid | 15 | 0.89 → 1.03 | 0.64 | 0.28-1.09 → 0.38-1.61 | 0.33 → 0.27 | 0.00 → 0.00 | +44% | +0.34 (0.34) | -0.00 (0.01) | +0.00 (0.01) | +0.02 (0.02) | -0.01 (0.01) | +0.00 (0.01) | +0.01 (0.02) | -0.00 (0.00) |
| us | high | 15 | 0.94 → 1.25 | 0.74 | 0.74-1.18 → 1.01-1.68 | 0.20 → 0.07 | 0.00 → 0.07 | +36% | +0.29 (0.30) | +0.02 (0.03) | -0.01 (0.02) | +0.13 (0.13) | -0.00 (0.01) | -0.01 (0.02) | +0.00 (0.02) | +0.00 (0.01) |

#### By growth (thirds of each market)

| market | growth | n | median | absolute | middle half | under 1/3 | over 3 | median move | rate + market | net yield | Dec premium | debt cost cap | debt weight | missing interest | growth limit | book growth |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | low | 13 | 1.35 → 1.10 | 1.60 | 0.56-2.36 → 0.56-4.07 | 0.23 → 0.23 | 0.23 → 0.31 | -16% | -0.15 (0.15) | +0.05 (0.06) | -0.03 (0.03) | +0.10 (0.10) | -0.05 (0.11) | +0.00 (0.00) | +0.00 (0.01) | -0.00 (0.00) |
| cn | mid | 13 | 1.46 → 1.23 | 1.40 | 0.78-1.87 → 0.66-1.54 | 0.08 → 0.15 | 0.08 → 0.08 | -16% | -0.16 (0.16) | +0.01 (0.04) | -0.01 (0.02) | +0.04 (0.05) | +0.04 (0.04) | +0.00 (0.00) | +0.00 (0.01) | +0.00 (0.00) |
| cn | high | 13 | 0.54 → 0.45 | 0.51 | 0.22-1.75 → 0.19-1.45 | 0.46 → 0.46 | 0.00 → 0.00 | -17% | -0.18 (0.18) | +0.04 (0.05) | -0.02 (0.02) | +0.01 (0.02) | +0.02 (0.06) | +0.00 (0.00) | +0.00 (0.01) | +0.00 (0.00) |
| hk | low | 13 | 1.17 → 1.04 | 2.13 | 0.57-2.84 → 0.60-2.47 | 0.08 → 0.00 | 0.23 → 0.23 | -15% | -0.03 (0.31) | +0.05 (0.07) | -0.02 (0.03) | +0.11 (0.12) | -0.01 (0.10) | +0.01 (0.01) | +0.01 (0.01) | -0.00 (0.00) |
| hk | mid | 13 | 1.46 → 1.25 | 1.80 | 0.55-2.15 → 0.50-1.76 | 0.15 → 0.15 | 0.15 → 0.08 | -20% | -0.22 (0.30) | +0.01 (0.07) | -0.01 (0.03) | +0.21 (0.23) | +0.03 (0.12) | +0.01 (0.01) | +0.01 (0.01) | +0.00 (0.00) |
| hk | high | 13 | 0.99 → 0.89 | 1.31 | 0.43-1.40 → 0.33-1.13 | 0.23 → 0.31 | 0.08 → 0.00 | -21% | -0.20 (0.24) | -0.02 (0.05) | +0.00 (0.02) | +0.16 (0.17) | +0.09 (0.09) | +0.01 (0.01) | +0.01 (0.01) | -0.00 (0.00) |
| us | low | 15 | 0.86 → 0.84 | 0.61 | 0.40-1.16 → 0.36-1.62 | 0.27 → 0.27 | 0.00 → 0.07 | +37% | +0.20 (0.36) | +0.01 (0.03) | -0.01 (0.02) | +0.02 (0.03) | +0.01 (0.01) | -0.02 (0.03) | +0.01 (0.02) | +0.00 (0.00) |
| us | mid | 14 | 1.09 → 1.44 | 0.84 | 0.76-1.48 → 1.04-1.98 | 0.00 → 0.00 | 0.14 → 0.14 | +35% | +0.33 (0.33) | +0.00 (0.02) | -0.00 (0.01) | -0.00 (0.00) | -0.04 (0.04) | -0.01 (0.02) | +0.01 (0.02) | +0.00 (0.01) |
| us | high | 14 | 0.52 → 0.95 | 0.47 | 0.23-0.97 → 0.31-1.49 | 0.50 → 0.29 | 0.00 → 0.00 | +32% | +0.22 (0.24) | +0.02 (0.03) | -0.02 (0.03) | +0.14 (0.15) | -0.03 (0.04) | -0.01 (0.02) | +0.01 (0.02) | -0.01 (0.01) |

#### By margin (thirds of each market)

| market | margin | n | median | absolute | middle half | under 1/3 | over 3 | median move | rate + market | net yield | Dec premium | debt cost cap | debt weight | missing interest | growth limit | book growth |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | low | 13 | 0.28 → 0.29 | 0.22 | 0.18-0.78 → 0.14-1.07 | 0.54 → 0.54 | 0.08 → 0.15 | -8% | -0.15 (0.15) | +0.01 (0.01) | -0.01 (0.01) | +0.16 (0.16) | +0.04 (0.04) | +0.00 (0.00) | +0.01 (0.01) | +0.00 (0.00) |
| cn | mid | 13 | 1.35 → 1.10 | 1.25 | 0.54-2.02 → 0.45-1.66 | 0.15 → 0.23 | 0.15 → 0.15 | -17% | -0.19 (0.19) | +0.06 (0.08) | -0.04 (0.04) | +0.01 (0.02) | -0.04 (0.11) | +0.00 (0.00) | +0.00 (0.01) | +0.00 (0.00) |
| cn | high | 13 | 1.57 → 1.44 | 1.75 | 0.93-2.08 → 0.76-1.63 | 0.08 → 0.08 | 0.08 → 0.08 | -17% | -0.15 (0.15) | +0.02 (0.05) | -0.00 (0.02) | -0.01 (0.01) | +0.01 (0.05) | +0.00 (0.00) | -0.00 (0.00) | +0.00 (0.00) |
| hk | low | 14 | 0.45 → 0.50 | 0.87 | 0.20-0.54 → 0.32-0.81 | 0.36 → 0.36 | 0.07 → 0.07 | -8% | -0.14 (0.45) | +0.02 (0.09) | -0.03 (0.05) | +0.52 (0.52) | +0.03 (0.13) | +0.01 (0.01) | +0.01 (0.01) | +0.00 (0.00) |
| hk | mid | 13 | 1.65 → 1.30 | 2.22 | 1.46-2.09 → 1.13-1.56 | 0.00 → 0.00 | 0.15 → 0.15 | -25% | -0.21 (0.21) | -0.00 (0.04) | +0.01 (0.01) | -0.01 (0.01) | +0.02 (0.12) | +0.01 (0.01) | +0.01 (0.01) | -0.00 (0.00) |
| hk | high | 13 | 1.40 → 1.04 | 2.48 | 0.99-2.84 → 0.89-2.41 | 0.08 → 0.08 | 0.23 → 0.08 | -20% | -0.11 (0.20) | +0.02 (0.05) | -0.01 (0.02) | -0.01 (0.01) | +0.07 (0.07) | +0.00 (0.00) | +0.00 (0.01) | -0.00 (0.00) |
| us | low | 16 | 0.79 → 1.03 | 0.68 | 0.26-1.16 → 0.37-1.85 | 0.38 → 0.19 | 0.12 → 0.12 | +41% | +0.21 (0.30) | +0.01 (0.03) | -0.01 (0.03) | +0.22 (0.22) | -0.02 (0.04) | -0.01 (0.02) | +0.02 (0.02) | +0.00 (0.00) |
| us | mid | 15 | 0.74 → 0.96 | 0.48 | 0.42-1.02 → 0.54-1.65 | 0.20 → 0.20 | 0.00 → 0.07 | +42% | +0.32 (0.39) | +0.01 (0.03) | -0.01 (0.02) | -0.00 (0.00) | -0.01 (0.01) | -0.02 (0.03) | +0.01 (0.02) | +0.00 (0.00) |
| us | high | 15 | 1.15 → 1.25 | 0.87 | 0.78-1.33 → 1.10-1.72 | 0.13 → 0.13 | 0.07 → 0.07 | +32% | +0.25 (0.26) | +0.00 (0.02) | -0.01 (0.02) | -0.00 (0.00) | -0.02 (0.03) | -0.01 (0.01) | +0.00 (0.01) | -0.01 (0.01) |

- **The rate is the largest change.** The median cost of equity goes from 6.3% to 6.5% in CN, from 9.6% to 6.5% in HK
  and from 7.3% to 9.5% in the US, so absolute values rise in HK and fall in the US (by 0.40 and 0.34 in logs, with the
  other rules on). Dividing by the market's ratio (CN 1.13, HK's mainland non-financials 1.97, US non-financials 0.50)
  takes most of it back: the rating's value moves by -0.17, -0.15 and +0.26 on average.
- **The US rises (median 0.91 → 1.22):** its largest companies set the total at 0.50, and the sampled companies, most of
  them smaller, are above it. Its ratings have fewer 卖出 (16 → 10) and more 买入 (2 → 6). **HK falls (1.18 → 0.97)** and
  CN hardly moves (0.93 → 0.90): the solved rate had set both at their price.
- **The debt cost cap moves loss-makers most** (+0.62 in HK and +0.50 in the US, on average; at most 0.01 for ordinary
  companies): a company whose profit doesn't cover its interest had a cost of debt of up to the riskless rate + 19
  points, above its cost of equity, beside the paths that already fail. Honda goes from 0.14 to 2.26 of its price,
  +1.91 of the log change from the cap (its DCF is a thin slice of equity under its debt), HTOO (+1.11), 02221 (+2.26) and
  09866 (+1.24). CN's cyclicals' +0.24 is mostly 603260 (+1.00).
- **The debt-weight limit** averages near zero (CN +0.00, HK +0.04, US -0.02), because the market's own total moves
  with it, but moves single companies a lot: China State Construction (601668) 16.21 → 6.42 of its price (-0.67 of it)
  and 02689 10.57 → 3.60 (-0.51). It is there because the published industries stop at that share, not for them.
- **The net yield and December's premium** move absolute values (+0.15 and -0.09 in CN, +0.13 and -0.08 in HK, +0.05 and
  -0.07 in the US) and the rating's hardly (+0.03 at most), because they move the market's total too. **The growth limit,
  book growth and missing interest** move it by 0.01 or less in every market (Unitil, UTL, has -0.26 from missing
  interest; US insurers -0.05 from book growth).
- **By size, growth and margin:** the bench's slopes, all companies and those worth over 0.1 of the price both times.
  Near-zero values set some of them alone: GEL and CNH the US's slope on growth (-0.03 → +0.46; -0.15 → -0.05 without
  values under 0.1) and China Southern (600029) CN's on size (-0.13 → -0.50; -0.11 → -0.22). Without them no slope moves
  by more than 0.11. The fastest-growing third of the US goes from 0.52 to 0.95 of its price: the cap (+0.14 on
  average) and the rate and market (+0.22):

| market | slope on | companies | n | before | rank corr. before | after | rank corr. after |
|---|---|---|---|---|---|---|---|
| cn | size | all | 39 | -0.13 | -0.16 | -0.50 | -0.17 |
| cn | size | over 0.1 both times | 35 | -0.11 | -0.20 | -0.22 | -0.18 |
| cn | growth | all | 39 | -0.10 | -0.24 | -0.22 | -0.30 |
| cn | growth | over 0.1 both times | 35 | -0.17 | -0.35 | -0.19 | -0.40 |
| cn | margin | all | 39 | 0.18 | 0.31 | 0.19 | 0.29 |
| cn | margin | over 0.1 both times | 35 | 0.11 | 0.22 | 0.08 | 0.18 |
| hk | size | all | 40 | -0.02 | 0.12 | -0.21 | 0.09 |
| hk | size | over 0.1 both times | 36 | -0.10 | 0.15 | -0.12 | 0.15 |
| hk | growth | all | 39 | -0.22 | -0.21 | -0.39 | -0.31 |
| hk | growth | over 0.1 both times | 35 | -0.23 | -0.27 | -0.25 | -0.32 |
| hk | margin | all | 40 | 0.23 | 0.50 | 0.16 | 0.45 |
| hk | margin | over 0.1 both times | 36 | 0.16 | 0.47 | 0.16 | 0.45 |
| us | size | all | 46 | -0.27 | -0.00 | -0.24 | 0.09 |
| us | size | over 0.1 both times | 43 | -0.53 | -0.12 | -0.45 | -0.03 |
| us | growth | all | 43 | -0.03 | -0.04 | 0.46 | 0.04 |
| us | growth | over 0.1 both times | 40 | -0.15 | -0.15 | -0.05 | -0.06 |
| us | margin | all | 46 | -0.12 | 0.16 | -0.02 | 0.07 |
| us | margin | over 0.1 both times | 43 | 0.14 | 0.24 | 0.12 | 0.13 |

- **The main method changes for 1 of 125:** China Southern's DCF went from 0 to just above it, so it is the main method
  again (0.18 → 0.00 of its price). Near-zero DCFs are entry 41's. **No company gains or loses its value.** The largest
  moves are the thin slices of equity above: the size of the log move is 0.22 at the median, 0.58 at the 90th percentile
  and 2.76 at most (Honda).
- **Ratings: 25 of 125 change:** 11 from 卖出 to 持有, 7 from 买入 to 持有, 5 (all US) from 持有 to 买入 and 2 from 持有
  to 卖出. Two move the value by less than 10% (601881 and FITB).

### The 1-point rate test

Every government yield one point higher: the value the rating reads (`rate_up`), the absolute value and, from this
stage, the market's own ratio. In `before39` the absolute value was the view on Damodaran's published premium and an
industry beta.

| run | market | change | n | median | p10 | p90 | abs_median |
|---|---|---|---|---|---|---|---|
| before39 | cn | rate_up | 39 | -0.02 | -0.18 | 0.01 | 0.02 |
| before39 | cn | rate_up_absolute | 39 | -0.19 | -0.34 | -0.10 | 0.19 |
| before39 | hk | rate_up | 40 | -0.03 | -0.12 | 0.00 | 0.03 |
| before39 | hk | rate_up_absolute | 40 | -0.16 | -0.33 | -0.11 | 0.16 |
| before39 | us | rate_up | 46 | -0.03 | -0.19 | 0.01 | 0.04 |
| before39 | us | rate_up_absolute | 45 | -0.13 | -0.33 | -0.03 | 0.13 |
| after39 | cn | rate_up | 39 | -0.02 | -0.19 | 0.07 | 0.05 |
| after39 | cn | rate_up_absolute | 37 | -0.19 | -0.35 | -0.12 | 0.19 |
| after39 | cn | rate_up_market | 39 | -0.17 | -0.17 | -0.17 | 0.17 |
| after39 | hk | rate_up | 40 | 0.02 | -0.18 | 0.09 | 0.07 |
| after39 | hk | rate_up_absolute | 40 | -0.16 | -0.31 | -0.11 | 0.16 |
| after39 | hk | rate_up_market | 40 | -0.18 | -0.18 | -0.15 | 0.18 |
| after39 | us | rate_up | 46 | -0.02 | -0.22 | 0.07 | 0.04 |
| after39 | us | rate_up_absolute | 44 | -0.15 | -0.34 | -0.08 | 0.15 |
| after39 | us | rate_up_market | 46 | -0.14 | -0.14 | -0.13 | 0.14 |

A higher yield lowers absolute values by 15-19% at the median and each market's ratio by 14-18%, so the value the rating
reads moves by 2% at the median (4-7% in size). A stock whose cash flows come sooner than its market's gains: the
solved rate did the same by construction, and it is now done in the value, not in the rate.

### The absolute values by market, and each group's ratio

| market | n | median | p25 | p75 | under_1/3 | over_3 | slope_size | slope_growth | slope_margin | vw_total | vw_unweighted |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | 37 | 1.21 | 0.33 | 1.95 | 0.27 | 0.16 | -0.36 | -0.22 | 0.36 | 1.78 | 1.78 |
| hk | 40 | 1.84 | 0.98 | 2.79 | 0.07 | 0.23 | -0.05 | -0.41 | 0.16 | 2.53 | 2.51 |
| us | 45 | 0.74 | 0.24 | 1.04 | 0.31 | 0.07 | -0.33 | 0.42 | -0.02 | 0.67 | 0.68 |

| price_in_market | market_ratio | companies |
|---|---|---|
| cn | 1.13 | 38 |
| cn | 2.32 | 3 |
| hk | 0.89 | 10 |
| hk | 1.97 | 28 |
| hk | 3.03 | 4 |
| us | 0.50 | 41 |
| us | 0.87 | 5 |

### The spot checks (never in the tables; held-out ones were valued as in stage 36)

The change columns are each change's log effect on the rating's value, as above.

| market | code | split | type | price | before | after | absolute | its market | rating | rate + market | net yield | Dec premium | debt cost cap | debt weight | missing interest | growth limit | book growth |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | 688180 | held | loss_making | 26.66 | 13.20 | 18.01 | 20.41 | 1.13 | 持有 | -0.18 | +0.01 | -0.01 | +0.47 | +0.04 | +0.00 | +0.01 | +0.00 |
| cn | 002594 | dev | fast_grower | 75.30 | 117.90 | 99.06 | 112.29 | 1.13 | 持有 | -0.16 | -0.02 | +0.01 | -0.01 | +0.04 | +0.00 | +0.01 | +0.00 |
| cn | 000858 | dev | income | 72.13 | 126.76 | 105.18 | 119.23 | 1.13 | 买入 → 持有 | -0.16 | -0.06 | +0.02 | -0.01 | +0.04 | +0.00 | -0.01 | +0.00 |
| cn | 600036 | held | bank | 42.09 | 62.08 | 58.43 | 135.56 | 2.32 | 买入 | -0.06 | -0.01 | +0.01 | +0.00 | +0.00 | +0.00 | -0.01 | +0.01 |
| cn | 600276 | held | ordinary | 48.78 | 38.47 | 32.19 | 36.49 | 1.13 | 持有 → 卖出 | -0.16 | -0.05 | +0.02 | -0.01 | +0.04 | +0.00 | -0.00 | +0.00 |
| cn | 600519 | dev | ordinary | 1460.39 | 1979.64 | 1618.24 | 1834.38 | 1.13 | 持有 | -0.16 | -0.06 | +0.01 | -0.01 | +0.04 | +0.00 | -0.02 | +0.00 |
| cn | 601088 | dev | income | 49.57 | 52.62 | 42.42 | 48.08 | 1.13 | 持有 | -0.17 | -0.10 | +0.01 | -0.01 | +0.04 | +0.00 | -0.07 | +0.00 |
| cn | 601318 | dev | insurer | 56.42 | 69.98 | 64.57 | 149.81 | 2.32 | 持有 | -0.08 | -0.01 | +0.01 | +0.00 | +0.00 | +0.00 | -0.00 | +0.00 |
| cn | 688235 | held | fast_grower | 296.17 | 209.43 | 177.11 | 200.76 | 1.13 | 卖出 | -0.16 | -0.03 | +0.01 | -0.01 | +0.04 | +0.00 | +0.01 | +0.00 |
| cn | 688795 | dev | loss_making | 318.71 | 74.41 | 66.66 | 75.56 | 1.13 | 卖出 | -0.17 | -0.01 | +0.00 | +0.05 | +0.04 | +0.00 | +0.01 | +0.00 |
| us | SNOW | dev | loss_making | 276.29 | 32.72 | 48.29 | 24.25 | 0.50 | 卖出 | +0.39 | -0.01 | +0.01 | -0.00 | +0.00 | +0.01 | +0.02 | +0.00 |
| us | AAPL | dev | ordinary | 358.54 | 217.78 | 307.83 | 154.55 | 0.50 | 卖出 → 持有 | +0.39 | -0.01 | +0.01 | -0.00 | +0.00 | +0.01 | -0.02 | +0.00 |
| us | AMZN | dev | ordinary | 254.12 | 115.49 | 178.45 | 89.60 | 0.50 | 卖出 | +0.46 | -0.02 | +0.02 | -0.00 | +0.00 | +0.01 | +0.01 | +0.00 |
| us | BABA | held | ordinary | 89.68 | 124.89 | 86.26 | 169.68 | 1.97 | 买入 → 持有 | -0.36 | -0.07 | +0.02 | -0.02 | +0.12 | +0.01 | -0.01 | +0.00 |
| us | JPM | held | bank | 322.96 | 380.36 | 365.69 | 317.33 | 0.87 | 持有 | +0.06 | +0.00 | +0.00 | +0.00 | +0.00 | +0.00 | -0.01 | -0.03 |
| us | LLY | dev | fast_grower | 1392.38 | 521.04 | 725.11 | 364.06 | 0.50 | 卖出 | +0.37 | -0.01 | +0.00 | -0.00 | +0.00 | +0.00 | -0.00 | +0.00 |
| us | MU | held | cyclical | 646.95 | 674.74 | 1184.95 | 594.94 | 0.50 | 持有 → 买入 | +0.57 | -0.03 | +0.04 | -0.00 | +0.00 | +0.01 | +0.01 | +0.00 |
| us | NVDA | dev | fast_grower | 150.49 | 185.34 | 267.46 | 134.29 | 0.50 | 持有 | +0.41 | -0.01 | +0.01 | -0.00 | +0.00 | +0.01 | -0.01 | +0.00 |
| us | NVO | dev | fast_grower | 41.07 | 85.22 | 110.30 | 55.38 | 0.50 | 买入 | +0.26 | -0.04 | -0.01 | -0.00 | +0.00 | +0.01 | +0.02 | +0.00 |
| us | O | dev | reit | 60.51 | 61.59 | 90.11 | 45.24 | 0.50 | 持有 → 买入 | +0.38 | -0.01 | +0.00 | -0.00 | +0.00 | +0.01 | +0.02 | +0.00 |
| us | PLTR | dev | fast_grower | 172.17 | 38.04 | 58.76 | 29.50 | 0.50 | 卖出 | +0.44 | -0.01 | +0.02 | -0.00 | +0.00 | +0.01 | +0.02 | +0.00 |
| us | TSM | held | ordinary | 353.34 | 319.58 | 479.52 | 240.76 | 0.50 | 持有 | +0.42 | -0.02 | +0.01 | -0.00 | +0.00 | +0.01 | +0.01 | +0.00 |
| hk | 00700 | dev | ordinary | 357.60 | 501.31 | 370.07 | 727.93 | 1.97 | 买入 → 持有 | -0.29 | -0.04 | +0.01 | -0.02 | +0.12 | +0.01 | -0.01 | +0.00 |
| hk | 00823 | dev | reit | 39.72 | 53.79 | 47.93 | 42.45 | 0.89 | 买入 → 持有 | -0.12 | -0.02 | +0.01 | -0.00 | +0.01 | +0.00 | +0.00 | +0.00 |
| hk | 01167 | dev | pre_revenue | 3.94 | - | - | - | 1.97 | 不评级 | - | - | - | - | - | - | - | - |
| hk | 01211 | dev | fast_grower | 59.40 | 91.25 | 70.01 | 137.71 | 1.97 | 持有 | -0.26 | -0.03 | +0.01 | -0.02 | +0.12 | +0.01 | +0.01 | +0.00 |
| hk | 02318 | held | insurer | 53.85 | 64.92 | 56.95 | 172.56 | 3.03 | 持有 | -0.12 | -0.01 | +0.01 | +0.00 | +0.00 | +0.00 | -0.00 | +0.00 |
| hk | 03968 | dev | bank | 51.70 | 58.38 | 52.97 | 160.52 | 3.03 | 持有 | -0.09 | -0.01 | +0.00 | +0.00 | +0.00 | +0.00 | -0.00 | +0.01 |

- **NVIDIA 185.34 → 267.46 (持有):** its absolute value is 134.29 (0.89 of its price of 150.49) at 9.5%, against a US
  market at 0.50. **Novo Nordisk 85.22 → 110.30 (买入):** 55.38, 1.35 of its price, on the same ratio. **Micron 674.74 →
  1,184.95 (持有 → 买入)** and **Realty Income (O) 61.59 → 90.11 (持有 → 买入):** as these. **Apple 217.78 → 307.83
  (卖出 → 持有):** 154.55, 0.43 of its price. **Lilly, Amazon, Snowflake and Palantir stay 卖出.**
- **688795 74.41 → 66.66 (卖出):** its absolute value hardly changes (75.56) and its market's ratio is 1.13. The cap adds
  5%. **君实生物 (688180) 13.20 → 18.01:** +0.47 from the cap.
- **Tencent 501.31 → 370.07 and Alibaba 124.89 → 86.26 (both 买入 → 持有):** their absolute values are 727.93 and
  169.68 (2.04 and 1.89 of their prices), and HK's mainland non-financials are at 1.97. **Ping An H 64.92 → 56.95 and
  China Merchants Bank H 58.38 → 52.97 (持有)** are against mainland financials at 3.03. **Link 53.79 → 47.93 (买入 →
  持有)** is against Hong Kong's own non-financials (0.89).
- **五粮液 126.76 → 105.18 (买入 → 持有) and 恒瑞 38.47 → 32.19 (持有 → 卖出):** mostly the rate and CN's ratio (-0.16).

### What this can't answer

- **Whether a market is cheap.** The ratio is the rules' error and the market's price together (the US's 0.50, CN's
  1.13, HK's mainland 1.97 and its banks' 3.03), and dividing by it assumes neither carries over to one stock. It removes
  only what all members share: the tilts by size above and by kind of company stay.
- **The members' tables miss the stakes** (above): CN's total is about 13% low and the others' 4%, measured on 26 to 32
  companies, with wide ranges. The US's eight filers without revenue in their latest SEC statement (Novartis, Sanofi and
  L3Harris among them) take the daily tables, as Exxon and Canadian National do. The US's and HK's members have no
  revenue forecasts in the frozen inputs; the daily build keeps them once
  merged (checked on two saved replies, NVIDIA's and CCB's, and live on MSFT).
- **Beta.** Levi and Welch (2017) don't measure Hong Kong, and their evidence is about the risk a stock shares with its
  market. How far beta is paid for isn't settled, and 1 for all is our choice: a lower one for some (safe, low-beta
  companies) or a higher one for others can't be ruled out.
- **The premium.** His five measures on the day run from 3.55% to 6.08%. A point on the rate moves an absolute value by
  15-19%, so the range is worth about 20% on either side, and the rating's value much less.
- **The cash-flow rules against prices** were measured on one day (2026-11-30). Nothing here says whether a stock worth
  more than its market by these rules later earns more: the past can't be valued this way (section 35).

## 39. Stage 40: market-based methods beside the DCF (2026-12-02; backtest/relative.py, backtest/bench.py)

PLAN.md "Valuation and target price" ("Since stage 40") has the two methods, their reasons and their sources. This section
has what they rest on. Every error is a company's price against a value from companies other than itself. Only development
companies are predicted or valued on their own, and no spot check is; held-out companies count in the fits and among the
peers as market facts (as in sections 37 and 38). Commands, the first five with the frozen inputs:

    STOCKREPORT_DATA=$PWD/data/backtest/bench/frozen uv run python -m backtest.relative forms|groups|multiples|classes|sheets
    uv run python -m backtest.relative published
    uv run python -m backtest.bench past --label stage40
    uv run python -m backtest.bench values --label after40

`values --label before40`, run before any change, equals `after39` on all 160 rows apart from run times. No input was
added to the frozen root. The past's tables (data/backtest's frames, balance sheets and prices) are read from the main
data folder whatever the data root. Past frames take Damodaran's industry and country, and Hong Kong's reporting
currencies and results, from the frozen files; the frames are the same from either root. "Today" is the frozen snapshot of
2026-11-30. The past is the Junes from 2018 (CN: 2019) to 2023, with total assets only once public (CN by the day the
period's results were, Hong Kong's 90 days after the period; the US frames have theirs). Errors are the log of value over
price. Delisted A-shares have no total assets and are left out: 1.6% of the past CN rows have none.

**A fault found on the way.** The first version took total assets as book over (1 less the debt ratio). That leaves
out the minorities and fails near a zero equity: 万科's came out at 12 times its market value for 24, and Live Nation's value
from its fact sheet was 2.85 times the one from the daily tables. The sheets' check found it by its largest gaps (the US's median was
0.99). Every measurement below was run again on reported total assets. No group passed or failed differently.

**A second one, found by the stage review:** forward growth, one of the four measures the ten companies are picked on, was one
definition for the company (every forecast year on its sheet) and another for the others (the table's: Hong Kong's from the last reported
year). They were 0.13 apart at the median in Hong Kong and up to 1.13, where the errors below took the table's on both sides. Both sides now use the same
forecast years (2 in Hong Kong, 3 elsewhere), and a company in the daily table is measured by its own row there, as in these measurements (11 of
the US sheets lacked a gross margin that their rows have). Only Hong Kong's measured forward P/E moved (0.29 → 0.31), but 31 of the bench's checks did, 26 of them development companies'. The multiples, the industries' comparison and the bench were run again.

### Which regression

Ten folds by a hash of the code: each company is predicted by a fit without its fold. `at_or_below_0` is the share of
predictions at zero or below; the bias columns are the median log error by the company's place by market value among
its form (1-10, 11-50, 51-200, the rest). Non-financials with a gross margin, so that every form has the same companies:

| market | when | regression | predictions | at_or_below_0 | median_error | p90_error | bias | bias_1+ | bias_11+ | bias_51+ | bias_201+ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | today | levels, constant (as published) | 465 | 0.00 | 0.42 | 0.79 | 0.26 | -0.16 | -0.37 | -0.19 | 0.38 |
| cn | today | levels, constant, Theil-Sen | 465 | 0.00 | 0.36 | 0.75 | 0.17 | -0.05 | -0.33 | -0.22 | 0.28 |
| cn | today | levels, no constant, Theil-Sen | 465 | 0.00 | 0.47 | 1.63 | -0.34 | 0.13 | -0.34 | -0.32 | -0.34 |
| cn | today | price-scaled, no constant | 465 | 0.00 | 0.52 | 1.40 | -0.08 | 0.28 | -0.14 | -0.08 | -0.08 |
| cn | today | logs, no size (shipped) | 465 | 0.00 | 0.43 | 1.14 | 0.07 | 0.28 | 0.03 | 0.01 | 0.07 |
| cn | today | the same, no sector | 465 | 0.00 | 0.50 | 1.30 | 0.09 | 0.32 | -0.13 | -0.01 | 0.13 |
| cn | today | the same, Theil-Sen | 465 | 0.00 | 0.44 | 1.14 | 0.04 | 0.30 | 0.03 | 0.03 | 0.05 |
| cn | today | the same, with gross profit | 465 | 0.00 | 0.46 | 1.03 | 0.06 | 0.14 | 0.06 | 0.01 | 0.06 |
| cn | today | the same, held to the 1st and 99th percentile | 465 | 0.00 | 0.44 | 1.13 | 0.04 | 0.20 | 0.07 | -0.06 | 0.06 |
| cn | today | review's prototype | 465 | 0.00 | 0.34 | 0.73 | 0.07 | -1.15 | -0.57 | -0.26 | 0.21 |
| cn | today | review's prototype, no size | 465 | 0.00 | 0.42 | 1.02 | 0.08 | 0.20 | 0.18 | 0.01 | 0.09 |
| cn | today | industry P/E, harmonic mean | 399 | 0.00 | 0.44 | 1.69 | -0.11 | 0.48 | 0.19 | 0.04 | -0.23 |
| cn | past | levels, constant (as published) | 2212 | 0.01 | 0.43 | 0.93 | 0.28 | -0.29 | -0.52 | -0.31 | 0.40 |
| cn | past | levels, constant, Theil-Sen | 2212 | 0.01 | 0.40 | 0.88 | 0.23 | -0.24 | -0.56 | -0.34 | 0.36 |
| cn | past | levels, no constant, Theil-Sen | 2212 | 0.01 | 0.60 | 1.44 | -0.43 | -0.01 | -0.58 | -0.62 | -0.38 |
| cn | past | price-scaled, no constant | 2212 | 0.00 | 0.57 | 1.31 | -0.19 | -0.01 | -0.34 | -0.36 | -0.14 |
| cn | past | logs, no size (shipped) | 2212 | 0.00 | 0.41 | 1.05 | 0.04 | -0.11 | -0.12 | -0.06 | 0.07 |
| cn | past | the same, no sector | 2212 | 0.00 | 0.49 | 1.18 | 0.02 | -0.05 | -0.26 | -0.09 | 0.06 |
| cn | past | the same, Theil-Sen | 2212 | 0.00 | 0.41 | 1.05 | 0.04 | -0.11 | -0.14 | -0.07 | 0.07 |
| cn | past | the same, with gross profit | 2212 | 0.00 | 0.40 | 1.01 | 0.03 | -0.06 | -0.08 | -0.07 | 0.06 |
| cn | past | the same, held to the 1st and 99th percentile | 2212 | 0.00 | 0.41 | 1.07 | 0.04 | -0.25 | -0.10 | -0.04 | 0.07 |
| cn | past | review's prototype | 2212 | 0.00 | 0.33 | 0.83 | 0.07 | -1.03 | -0.69 | -0.30 | 0.18 |
| cn | past | review's prototype, no size | 2212 | 0.00 | 0.40 | 1.03 | 0.04 | -0.15 | -0.10 | -0.05 | 0.09 |
| cn | past | industry P/E, harmonic mean | 2018 | 0.00 | 0.45 | 1.31 | -0.13 | -0.04 | 0.03 | -0.07 | -0.15 |
| hk | today | levels, constant (as published) | 227 | 0.00 | 0.47 | 1.29 | 0.33 | 0.29 | -0.16 | 0.10 | 0.58 |
| hk | today | levels, constant, Theil-Sen | 227 | 0.00 | 0.45 | 1.28 | 0.31 | 0.31 | -0.14 | 0.06 | 0.54 |
| hk | today | levels, no constant, Theil-Sen | 227 | 0.01 | 0.51 | 1.71 | -0.25 | 0.31 | -0.15 | -0.06 | -0.40 |
| hk | today | price-scaled, no constant | 227 | 0.01 | 0.52 | 1.46 | -0.16 | 0.11 | -0.05 | -0.03 | -0.32 |
| hk | today | logs, no size (shipped) | 227 | 0.00 | 0.40 | 1.29 | 0.03 | 0.27 | -0.14 | -0.01 | 0.09 |
| hk | today | the same, no sector | 227 | 0.00 | 0.45 | 1.23 | 0.06 | -0.14 | -0.04 | 0.04 | 0.16 |
| hk | today | the same, no home | 227 | 0.00 | 0.41 | 1.23 | 0.05 | 0.32 | -0.07 | 0.04 | 0.13 |
| hk | today | the same, Theil-Sen | 227 | 0.00 | 0.40 | 1.28 | 0.01 | 0.24 | -0.14 | -0.02 | 0.07 |
| hk | today | the same, with gross profit | 227 | 0.00 | 0.39 | 1.32 | 0.03 | 0.08 | -0.12 | 0.00 | 0.13 |
| hk | today | the same, held to the 1st and 99th percentile | 227 | 0.00 | 0.42 | 1.31 | 0.00 | -0.01 | -0.15 | 0.01 | 0.13 |
| hk | today | review's prototype | 227 | 0.00 | 0.46 | 1.14 | 0.02 | -1.11 | -0.66 | -0.05 | 0.38 |
| hk | today | review's prototype, no size | 227 | 0.00 | 0.45 | 1.26 | 0.05 | -0.44 | -0.05 | 0.08 | 0.00 |
| hk | today | industry P/E, harmonic mean | 184 | 0.00 | 0.44 | 1.54 | -0.19 | 0.05 | -0.24 | -0.11 | -0.26 |
| hk | past | levels, constant (as published) | 1190 | 0.06 | 0.68 | 1.40 | 0.45 | -1.18 | -0.15 | 0.26 | 0.85 |
| hk | past | levels, constant, Theil-Sen | 1190 | 0.02 | 0.66 | 1.31 | 0.46 | -1.35 | -0.33 | 0.26 | 0.93 |
| hk | past | levels, no constant, Theil-Sen | 1190 | 0.05 | 0.66 | 1.67 | -0.23 | -1.16 | -0.50 | -0.29 | -0.07 |
| hk | past | price-scaled, no constant | 1190 | 0.00 | 0.60 | 1.58 | -0.15 | -1.18 | -0.48 | -0.17 | 0.04 |
| hk | past | logs, no size (shipped) | 1190 | 0.00 | 0.50 | 1.31 | 0.04 | -0.55 | -0.32 | -0.02 | 0.25 |
| hk | past | the same, no sector | 1190 | 0.00 | 0.56 | 1.34 | 0.03 | -0.65 | -0.23 | 0.00 | 0.23 |
| hk | past | the same, no home | 1190 | 0.00 | 0.53 | 1.31 | 0.03 | -0.59 | -0.34 | -0.02 | 0.27 |
| hk | past | the same, Theil-Sen | 1190 | 0.00 | 0.50 | 1.31 | 0.04 | -0.54 | -0.30 | -0.01 | 0.28 |
| hk | past | the same, with gross profit | 1190 | 0.00 | 0.50 | 1.27 | 0.05 | -0.59 | -0.27 | -0.00 | 0.27 |
| hk | past | the same, held to the 1st and 99th percentile | 1190 | 0.00 | 0.51 | 1.33 | 0.01 | -0.67 | -0.30 | -0.03 | 0.26 |
| hk | past | review's prototype | 1190 | 0.00 | 0.51 | 1.30 | 0.10 | -1.52 | -0.73 | -0.00 | 0.57 |
| hk | past | review's prototype, no size | 1190 | 0.00 | 0.57 | 1.50 | 0.08 | -0.76 | -0.36 | 0.08 | 0.28 |
| hk | past | industry P/E, harmonic mean | 1044 | 0.00 | 0.49 | 1.55 | -0.17 | -1.18 | -0.24 | -0.22 | 0.01 |
| us | today | levels, constant (as published) | 418 | 0.08 | 0.55 | 1.35 | 0.26 | -0.01 | -0.14 | 0.22 | 0.34 |
| us | today | levels, constant, Theil-Sen | 418 | 0.01 | 0.41 | 1.03 | 0.17 | -0.19 | -0.29 | 0.09 | 0.26 |
| us | today | levels, no constant, Theil-Sen | 418 | 0.03 | 0.41 | 1.54 | -0.16 | -0.19 | -0.28 | -0.02 | -0.18 |
| us | today | price-scaled, no constant | 418 | 0.00 | 0.41 | 1.08 | -0.10 | -0.52 | -0.53 | -0.11 | -0.07 |
| us | today | logs, no size (shipped) | 418 | 0.00 | 0.40 | 1.08 | 0.01 | 0.22 | -0.34 | -0.08 | 0.06 |
| us | today | the same, no sector | 418 | 0.00 | 0.44 | 1.19 | 0.00 | -0.08 | -0.38 | -0.04 | 0.05 |
| us | today | the same, Theil-Sen | 418 | 0.00 | 0.39 | 1.08 | 0.01 | 0.22 | -0.34 | -0.11 | 0.06 |
| us | today | the same, with gross profit | 418 | 0.00 | 0.39 | 1.02 | 0.05 | 0.16 | -0.31 | -0.13 | 0.11 |
| us | today | the same, held to the 1st and 99th percentile | 418 | 0.00 | 0.39 | 1.01 | 0.03 | -0.07 | -0.38 | -0.06 | 0.07 |
| us | today | review's prototype | 418 | 0.00 | 0.44 | 1.08 | 0.04 | -0.99 | -0.83 | -0.35 | 0.21 |
| us | today | review's prototype, no size | 418 | 0.00 | 0.45 | 1.16 | -0.01 | -0.15 | -0.40 | -0.09 | 0.10 |
| us | today | industry P/E, harmonic mean | 377 | 0.00 | 0.35 | 0.97 | -0.12 | -0.02 | -0.26 | -0.08 | -0.12 |
| us | past | levels, constant (as published) | 1674 | 0.13 | 0.53 | 1.44 | 0.17 | 0.08 | 0.10 | 0.01 | 0.38 |
| us | past | levels, constant, Theil-Sen | 1674 | 0.02 | 0.49 | 1.25 | 0.20 | -0.14 | -0.06 | -0.00 | 0.43 |
| us | past | levels, no constant, Theil-Sen | 1674 | 0.03 | 0.48 | 1.28 | -0.04 | -0.14 | -0.07 | -0.09 | 0.03 |
| us | past | price-scaled, no constant | 1674 | 0.00 | 0.46 | 1.14 | -0.14 | -0.34 | -0.27 | -0.18 | -0.07 |
| us | past | logs, no size (shipped) | 1674 | 0.00 | 0.44 | 1.12 | 0.01 | -0.11 | -0.07 | -0.04 | 0.08 |
| us | past | the same, no sector | 1674 | 0.00 | 0.44 | 1.15 | 0.03 | -0.14 | -0.08 | -0.02 | 0.11 |
| us | past | the same, Theil-Sen | 1674 | 0.00 | 0.43 | 1.12 | 0.01 | -0.10 | -0.06 | -0.03 | 0.07 |
| us | past | the same, with gross profit | 1674 | 0.00 | 0.41 | 1.03 | 0.02 | 0.17 | -0.01 | -0.05 | 0.07 |
| us | past | the same, held to the 1st and 99th percentile | 1674 | 0.00 | 0.44 | 1.12 | 0.02 | -0.04 | -0.08 | -0.03 | 0.09 |
| us | past | review's prototype | 1674 | 0.00 | 0.44 | 1.10 | -0.02 | -0.52 | -0.37 | -0.20 | 0.24 |
| us | past | review's prototype, no size | 1674 | 0.00 | 0.47 | 1.24 | 0.02 | 0.13 | -0.06 | -0.10 | 0.13 |
| us | past | industry P/E, harmonic mean | 1495 | 0.00 | 0.43 | 1.19 | -0.12 | -0.30 | -0.10 | -0.14 | -0.09 |

Financials (banks, insurers and brokers):

| market | when | regression | predictions | at_or_below_0 | median_error | p90_error | bias | bias_1+ | bias_11+ | bias_51+ | bias_201+ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | today | levels, constant (as published) | 45 | 0.07 | 0.35 | 1.77 | -0.16 | -0.05 | -0.08 | -0.41 |  |
| cn | today | levels, no constant | 45 | 0.00 | 0.32 | 1.15 | -0.24 | -0.06 | -0.09 | -0.42 |  |
| cn | today | price-scaled, book and profit | 45 | 0.00 | 0.16 | 0.78 | -0.09 | -0.03 | -0.07 | -0.24 |  |
| cn | today | log P/B on the return on book (shipped) | 45 | 0.00 | 0.14 | 0.73 | 0.00 | 0.05 | 0.02 | -0.11 |  |
| cn | today | industry P/B, harmonic mean | 45 | 0.00 | 0.23 | 0.58 | 0.05 | -0.42 | 0.08 | 0.05 |  |
| cn | past | levels, constant (as published) | 180 | 0.00 | 0.23 | 0.62 | 0.10 | 0.15 | 0.05 | 0.30 |  |
| cn | past | levels, no constant | 180 | 0.00 | 0.25 | 0.73 | -0.06 | 0.15 | -0.09 | 0.08 |  |
| cn | past | price-scaled, book and profit | 180 | 0.00 | 0.27 | 0.72 | -0.02 | 0.47 | -0.06 | 0.13 |  |
| cn | past | log P/B on the return on book (shipped) | 180 | 0.00 | 0.28 | 0.74 | 0.05 | 0.51 | 0.02 | 0.21 |  |
| cn | past | industry P/B, harmonic mean | 180 | 0.00 | 0.22 | 0.63 | 0.05 | 0.22 | -0.01 | 0.19 |  |
| hk | today | levels, constant (as published) | 25 | 0.04 | 0.27 | 0.86 | 0.10 | -0.09 | 0.22 |  |  |
| hk | today | levels, no constant | 25 | 0.08 | 0.20 | 1.01 | -0.02 | -0.09 | -0.02 |  |  |
| hk | today | price-scaled, book and profit | 25 | 0.00 | 0.16 | 0.92 | 0.05 | 0.00 | 0.09 |  |  |
| hk | today | log P/B on the return on book (shipped) | 25 | 0.00 | 0.14 | 1.19 | -0.01 | -0.07 | 0.04 |  |  |
| hk | today | the same, no home | 25 | 0.00 | 0.28 | 1.02 | 0.18 | 0.13 | 0.24 |  |  |
| hk | today | industry P/B, harmonic mean | 25 | 0.00 | 0.24 | 1.47 | -0.09 | -0.18 | 0.03 |  |  |
| hk | past | levels, constant (as published) | 189 | 0.01 | 0.55 | 1.49 | 0.44 | 0.02 | 0.50 | 1.63 |  |
| hk | past | levels, no constant | 189 | 0.03 | 0.34 | 1.31 | -0.27 | 0.04 | -0.31 | -0.14 |  |
| hk | past | price-scaled, book and profit | 189 | 0.01 | 0.34 | 0.99 | -0.13 | 0.14 | -0.20 | -0.03 |  |
| hk | past | log P/B on the return on book (shipped) | 189 | 0.00 | 0.32 | 0.95 | -0.04 | 0.19 | -0.08 | 0.15 |  |
| hk | past | the same, no home | 189 | 0.00 | 0.31 | 0.96 | -0.01 | 0.21 | -0.06 | 0.30 |  |
| hk | past | industry P/B, harmonic mean | 189 | 0.00 | 0.32 | 0.89 | -0.13 | -0.14 | -0.16 | 0.13 |  |
| us | today | levels, constant (as published) | 59 | 0.00 | 0.27 | 0.61 | 0.13 | -0.15 | -0.07 | 0.17 |  |
| us | today | levels, no constant | 59 | 0.00 | 0.25 | 0.87 | -0.09 | -0.13 | -0.15 | -0.08 |  |
| us | today | price-scaled, book and profit | 59 | 0.00 | 0.24 | 0.71 | -0.05 | 0.00 | -0.07 | -0.03 |  |
| us | today | log P/B on the return on book (shipped) | 59 | 0.00 | 0.29 | 0.68 | 0.02 | 0.05 | -0.03 | 0.04 |  |
| us | today | industry P/B, harmonic mean | 59 | 0.00 | 0.33 | 0.79 | -0.16 | -0.01 | -0.26 | -0.08 |  |
| us | past | levels, constant (as published) | 280 | 0.00 | 0.31 | 0.80 | 0.09 | -0.03 | 0.00 | 0.33 |  |
| us | past | levels, no constant | 280 | 0.01 | 0.30 | 1.12 | -0.13 | 0.05 | -0.13 | -0.18 |  |
| us | past | price-scaled, book and profit | 280 | 0.00 | 0.32 | 0.93 | -0.06 | 0.16 | -0.04 | -0.15 |  |
| us | past | log P/B on the return on book (shipped) | 280 | 0.00 | 0.30 | 0.86 | 0.06 | 0.26 | 0.05 | -0.03 |  |
| us | past | industry P/B, harmonic mean | 280 | 0.00 | 0.36 | 0.98 | -0.04 | 0.36 | -0.03 | -0.13 |  |

- **Amounts or logs.** The published least squares gives 8% of US non-financials a value of zero or less today, and 13%
  on past dates. In logs none are, and the errors are smaller in the US and Hong Kong on both sides. **In CN they aren't**:
  0.43 against 0.42 today, 0.36 with the paper's Theil-Sen, and its large errors are smaller (a 90th percentile of 0.79
  against 1.14). The published form wins there with its constant, which makes smaller companies look cheap: beyond
  the 200th it is 0.38 too high in CN today, 0.58 in Hong Kong and 0.34 in the US, against 0.07, 0.09 and 0.06 for this one.
- **No size.** The review's prototype is the best in CN (0.34 today) and fails at the largest: the 10 largest's
  bias is -0.99 (US), -1.15 (CN) and -1.11 (Hong Kong) today, and -0.15, +0.20 and -0.44 without its size term (3 or 4 companies each).
- **What else was tried on the shipped form:** Theil-Sen and the 1st and 99th percentile move the median error by 0.02 or
  less. Gross profit helps the US on past dates (0.41 against 0.44) and hurts CN today (0.46 against 0.43), and 19-22% of past US
  companies don't report it. Without the sector it is worse in every market but the past US. Hong Kong's home helps its non-financials a little (0.40
  against 0.41 today, 0.50 against 0.53 past) and its financials today (0.14 against 0.28, 25 companies), not in the past (0.32 against 0.31).
- **Financials:** no form is the best everywhere. Price over book on the return on book is what the entry asked for, and
  among the best in CN and Hong Kong today.

### Its error by group, and where it is used

The shipped functions (relative.gaps), each development company valued by a fit without it. `value over price` is the
median; `half range` is half the middle half of prices, over the value. A group is `allowed` when it has 10
companies or more on both sides, a median from 0.80 to 1.25 on both, and a half range of 0.75 or less on both. A company needs
both its group and its fifth of growth. By group (a loss, else the place by market value among its form):

| market | form | group | today: companies | today: median error | today: value over price | today: half range | past: companies | past: median error | past: value over price | past: half range | allowed |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | financial | 1-10 | 3 | 0.04 | 1.04 | 0.05 | 6 | 0.60 | 1.67 | 0.38 | fewer than 10 |
| cn | financial | 11-50 | 23 | 0.09 | 1.02 | 0.09 | 35 | 0.26 | 1.02 | 0.28 | yes |
| cn | financial | 51-200 | 19 | 0.19 | 0.90 | 0.28 | 9 | 0.32 | 1.24 | 0.08 | fewer than 10 |
| cn | financial | loss | 0 |  |  |  | 2 | 0.42 | 0.77 | 0.27 | fewer than 10 |
| cn | other | 1-10 | 3 | 0.88 | 1.34 | 0.39 | 5 | 1.14 | 2.64 | 0.30 | fewer than 10 |
| cn | other | 11-50 | 21 | 0.40 | 1.07 | 0.38 | 40 | 0.48 | 0.82 | 0.57 | yes |
| cn | other | 51-200 | 90 | 0.39 | 1.01 | 0.39 | 183 | 0.44 | 0.91 | 0.48 | yes |
| cn | other | 201+ | 309 | 0.45 | 1.05 | 0.45 | 653 | 0.40 | 1.06 | 0.38 | yes |
| cn | other | loss | 43 | 0.64 | 1.15 | 0.58 | 96 | 0.60 | 1.07 | 0.55 | yes |
| hk | financial | 1-10 | 5 | 0.10 | 0.91 | 0.01 | 6 | 0.31 | 1.25 | 0.25 | fewer than 10 |
| hk | financial | 11-50 | 18 | 0.19 | 1.00 | 0.18 | 35 | 0.29 | 0.94 | 0.32 | yes |
| hk | financial | 51-200 | 0 |  |  |  | 12 | 0.59 | 1.06 | 0.47 | fewer than 10 |
| hk | financial | loss | 2 | 1.40 | 0.89 | 0.85 | 5 | 1.30 | 0.27 | 1.65 | fewer than 10 |
| hk | other | 1-10 | 3 | 0.30 | 1.25 | 0.22 | 9 | 1.02 | 0.36 | 1.41 | fewer than 10 |
| hk | other | 11-50 | 27 | 0.32 | 0.83 | 0.47 | 56 | 0.52 | 0.77 | 0.57 | biased |
| hk | other | 51-200 | 92 | 0.36 | 0.98 | 0.33 | 165 | 0.50 | 0.97 | 0.53 | yes |
| hk | other | 201+ | 70 | 0.41 | 1.09 | 0.38 | 179 | 0.51 | 1.27 | 0.38 | biased |
| hk | other | loss | 42 | 0.65 | 1.07 | 0.52 | 85 | 0.67 | 1.12 | 0.70 | yes |
| us | financial | 1-10 | 5 | 0.28 | 1.05 | 0.24 | 7 | 0.25 | 1.28 | 0.16 | fewer than 10 |
| us | financial | 11-50 | 24 | 0.26 | 0.99 | 0.26 | 40 | 0.28 | 1.05 | 0.29 | yes |
| us | financial | 51-200 | 31 | 0.28 | 1.05 | 0.28 | 27 | 0.36 | 0.99 | 0.38 | yes |
| us | financial | loss | 0 |  |  |  | 10 | 0.32 | 0.91 | 0.27 | fewer than 10 |
| us | other | 1-10 | 4 | 0.66 | 1.19 | 0.58 | 8 | 0.34 | 0.91 | 0.33 | fewer than 10 |
| us | other | 11-50 | 27 | 0.40 | 0.70 | 0.45 | 50 | 0.36 | 0.86 | 0.42 | biased |
| us | other | 51-200 | 94 | 0.41 | 0.97 | 0.42 | 186 | 0.39 | 0.96 | 0.42 | yes |
| us | other | 201+ | 269 | 0.37 | 1.05 | 0.32 | 280 | 0.43 | 1.09 | 0.39 | yes |
| us | other | loss | 40 | 0.98 | 0.82 | 1.31 | 125 | 0.71 | 1.09 | 0.66 | too wide |

By growth (each date's fifths of its form's members, the slowest first). **All 15 of the non-financials' pass.** Financials' fifths are 4 to 16 companies today:

| market | form | fifth | today: companies | today: median error | today: value over price | today: half range | past: companies | past: median error | past: value over price | past: half range | allowed |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | financial | 1 | 9 | 0.12 | 0.91 | 0.26 | 23 | 0.31 | 1.09 | 0.31 | fewer than 10 |
| cn | financial | 2 | 9 | 0.25 | 1.02 | 0.26 | 24 | 0.28 | 1.13 | 0.29 | fewer than 10 |
| cn | financial | 3 | 7 | 0.16 | 0.90 | 0.18 | 23 | 0.23 | 1.04 | 0.23 | fewer than 10 |
| cn | financial | 4 | 10 | 0.10 | 1.03 | 0.07 | 28 | 0.41 | 1.12 | 0.41 | yes |
| cn | financial | 5 | 10 | 0.14 | 0.96 | 0.13 | 26 | 0.23 | 0.93 | 0.35 | yes |
| cn | other | 1 | 96 | 0.55 | 0.98 | 0.57 | 316 | 0.44 | 1.01 | 0.45 | yes |
| cn | other | 2 | 86 | 0.41 | 1.12 | 0.39 | 322 | 0.39 | 1.09 | 0.37 | yes |
| cn | other | 3 | 91 | 0.37 | 1.08 | 0.34 | 334 | 0.44 | 1.12 | 0.40 | yes |
| cn | other | 4 | 99 | 0.39 | 1.05 | 0.29 | 323 | 0.43 | 1.03 | 0.44 | yes |
| cn | other | 5 | 94 | 0.59 | 1.08 | 0.62 | 352 | 0.43 | 0.95 | 0.45 | yes |
| hk | financial | 1 | 5 | 0.33 | 1.10 | 0.19 | 23 | 0.32 | 1.09 | 0.27 | fewer than 10 |
| hk | financial | 2 | 4 | 0.19 | 1.15 | 0.08 | 24 | 0.34 | 1.05 | 0.33 | fewer than 10 |
| hk | financial | 3 | 4 | 0.37 | 0.89 | 0.20 | 23 | 0.35 | 1.03 | 0.38 | fewer than 10 |
| hk | financial | 4 | 5 | 0.05 | 0.95 | 0.05 | 25 | 0.27 | 1.00 | 0.28 | fewer than 10 |
| hk | financial | 5 | 7 | 0.10 | 0.97 | 0.62 | 26 | 0.30 | 0.90 | 0.45 | fewer than 10 |
| hk | other | 1 | 47 | 0.43 | 0.93 | 0.47 | 154 | 0.41 | 0.96 | 0.49 | yes |
| hk | other | 2 | 48 | 0.34 | 1.12 | 0.32 | 167 | 0.57 | 1.15 | 0.59 | yes |
| hk | other | 3 | 41 | 0.33 | 0.94 | 0.36 | 156 | 0.56 | 1.14 | 0.49 | yes |
| hk | other | 4 | 44 | 0.38 | 1.02 | 0.39 | 159 | 0.50 | 1.10 | 0.49 | yes |
| hk | other | 5 | 54 | 0.50 | 1.09 | 0.51 | 162 | 0.62 | 0.99 | 0.66 | yes |
| us | financial | 1 | 12 | 0.30 | 1.26 | 0.24 | 36 | 0.35 | 1.25 | 0.25 | biased |
| us | financial | 2 | 7 | 0.28 | 1.11 | 0.19 | 31 | 0.25 | 0.97 | 0.26 | fewer than 10 |
| us | financial | 3 | 16 | 0.24 | 0.95 | 0.22 | 34 | 0.30 | 1.05 | 0.29 | yes |
| us | financial | 4 | 12 | 0.28 | 0.93 | 0.36 | 34 | 0.25 | 1.09 | 0.19 | yes |
| us | financial | 5 | 13 | 0.20 | 1.01 | 0.50 | 35 | 0.45 | 0.80 | 0.66 | biased |
| us | other | 1 | 89 | 0.32 | 1.06 | 0.30 | 253 | 0.39 | 1.07 | 0.38 | yes |
| us | other | 2 | 84 | 0.42 | 0.84 | 0.43 | 258 | 0.42 | 0.95 | 0.42 | yes |
| us | other | 3 | 90 | 0.36 | 0.94 | 0.37 | 250 | 0.40 | 0.96 | 0.41 | yes |
| us | other | 4 | 88 | 0.39 | 0.87 | 0.39 | 240 | 0.40 | 0.97 | 0.43 | yes |
| us | other | 5 | 83 | 0.50 | 1.22 | 0.50 | 234 | 0.52 | 1.15 | 0.49 | yes |

By sales, which the price can't move, and then by market value, loss-makers included. By market value, part of the tilt is the test's own: a
company priced far above its accounts is likelier to be among the largest. By sales, the 11th to 50th non-financials come out at 1.27 to 1.45 times their price today, and 1.26 to 1.49 on past dates: too high. CN's 51st to 200th do too
(1.46 and 1.28), though by market value they pass (1.01 and 0.91), and the US's lean the same way (1.18 and 1.15). So a company with large
sales for its market value reads high in every market, and stage 41's weights should know it.

| market | form | sales | today: companies | today: median error | today: value over price | today: half range | past: companies | past: median error | past: value over price | past: half range | allowed |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | financial | 1-10 | 4 | 0.03 | 1.01 | 0.02 | 4 | 0.67 | 1.96 | 0.16 | fewer than 10 |
| cn | financial | 11-50 | 24 | 0.12 | 1.11 | 0.13 | 34 | 0.23 | 1.06 | 0.23 | yes |
| cn | financial | 51-200 | 17 | 0.18 | 0.83 | 0.29 | 12 | 0.48 | 0.62 | 0.57 | biased |
| cn | other | 1-10 | 7 | 0.80 | 2.22 | 0.06 | 9 | 0.70 | 2.02 | 0.16 | fewer than 10 |
| cn | other | 11-50 | 25 | 0.40 | 1.40 | 0.23 | 35 | 0.50 | 1.49 | 0.26 | biased |
| cn | other | 51-200 | 92 | 0.51 | 1.46 | 0.31 | 141 | 0.44 | 1.28 | 0.31 | biased |
| cn | other | 201+ | 342 | 0.43 | 0.96 | 0.50 | 624 | 0.41 | 0.94 | 0.46 | yes |
| hk | financial | 1-10 | 6 | 0.12 | 0.89 | 0.09 | 9 | 0.27 | 1.24 | 0.12 | fewer than 10 |
| hk | financial | 11-50 | 19 | 0.18 | 1.03 | 0.14 | 33 | 0.31 | 0.94 | 0.34 | yes |
| hk | financial | 51-200 | 0 |  |  |  | 12 | 0.60 | 0.71 | 0.62 | fewer than 10 |
| hk | other | 1-10 | 5 | 0.96 | 2.62 | 0.27 | 9 | 0.75 | 2.12 | 0.17 | fewer than 10 |
| hk | other | 11-50 | 29 | 0.37 | 1.27 | 0.27 | 41 | 0.52 | 1.26 | 0.40 | biased |
| hk | other | 51-200 | 94 | 0.32 | 1.00 | 0.31 | 160 | 0.48 | 1.11 | 0.45 | yes |
| hk | other | 201+ | 106 | 0.50 | 0.89 | 0.54 | 169 | 0.58 | 0.82 | 0.72 | yes |
| us | financial | 1-10 | 6 | 0.29 | 1.09 | 0.16 | 7 | 0.50 | 1.54 | 0.18 | fewer than 10 |
| us | financial | 11-50 | 22 | 0.29 | 1.10 | 0.19 | 41 | 0.27 | 1.11 | 0.25 | yes |
| us | financial | 51-200 | 32 | 0.28 | 0.93 | 0.24 | 26 | 0.34 | 0.83 | 0.46 | yes |
| us | other | 1-10 | 5 | 0.78 | 1.72 | 0.24 | 10 | 0.39 | 1.14 | 0.38 | fewer than 10 |
| us | other | 11-50 | 26 | 0.44 | 1.45 | 0.18 | 55 | 0.47 | 1.47 | 0.33 | biased |
| us | other | 51-200 | 102 | 0.42 | 1.18 | 0.38 | 180 | 0.42 | 1.15 | 0.36 | yes |
| us | other | 201+ | 301 | 0.39 | 0.93 | 0.40 | 291 | 0.42 | 0.89 | 0.48 | yes |

| market | form | size | today: companies | today: median error | today: value over price | today: half range | past: companies | past: median error | past: value over price | past: half range | allowed |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | financial | 1-10 | 3 | 0.04 | 1.04 | 0.05 | 6 | 0.60 | 1.67 | 0.38 | fewer than 10 |
| cn | financial | 11-50 | 23 | 0.09 | 1.02 | 0.09 | 35 | 0.26 | 1.02 | 0.28 | yes |
| cn | financial | 51-200 | 19 | 0.19 | 0.90 | 0.28 | 10 | 0.33 | 1.23 | 0.08 | yes |
| cn | other | 1-10 | 3 | 0.88 | 1.34 | 0.39 | 5 | 1.14 | 2.64 | 0.30 | fewer than 10 |
| cn | other | 11-50 | 21 | 0.40 | 1.07 | 0.38 | 40 | 0.48 | 0.82 | 0.57 | yes |
| cn | other | 51-200 | 96 | 0.42 | 1.01 | 0.40 | 185 | 0.44 | 0.92 | 0.48 | yes |
| cn | other | 201+ | 346 | 0.47 | 1.08 | 0.45 | 678 | 0.41 | 1.07 | 0.39 | yes |
| hk | financial | 1-10 | 5 | 0.10 | 0.91 | 0.01 | 6 | 0.31 | 1.25 | 0.25 | fewer than 10 |
| hk | financial | 11-50 | 20 | 0.21 | 1.00 | 0.24 | 36 | 0.31 | 0.92 | 0.35 | yes |
| hk | financial | 51-200 | 0 |  |  |  | 12 | 0.59 | 1.06 | 0.53 | fewer than 10 |
| hk | other | 1-10 | 3 | 0.30 | 1.25 | 0.22 | 9 | 0.93 | 0.39 | 1.33 | fewer than 10 |
| hk | other | 11-50 | 29 | 0.32 | 0.90 | 0.46 | 60 | 0.52 | 0.75 | 0.58 | biased |
| hk | other | 51-200 | 102 | 0.36 | 0.99 | 0.35 | 180 | 0.53 | 0.97 | 0.57 | yes |
| hk | other | 201+ | 100 | 0.44 | 1.10 | 0.46 | 205 | 0.55 | 1.30 | 0.38 | biased |
| us | financial | 1-10 | 5 | 0.28 | 1.05 | 0.24 | 7 | 0.24 | 1.27 | 0.16 | fewer than 10 |
| us | financial | 11-50 | 24 | 0.26 | 0.99 | 0.26 | 40 | 0.29 | 1.05 | 0.29 | yes |
| us | financial | 51-200 | 31 | 0.28 | 1.05 | 0.28 | 27 | 0.35 | 0.98 | 0.37 | yes |
| us | other | 1-10 | 4 | 0.66 | 1.19 | 0.58 | 8 | 0.34 | 0.91 | 0.33 | fewer than 10 |
| us | other | 11-50 | 28 | 0.41 | 0.71 | 0.44 | 51 | 0.35 | 0.86 | 0.40 | biased |
| us | other | 51-200 | 99 | 0.42 | 0.91 | 0.47 | 192 | 0.40 | 0.95 | 0.43 | yes |
| us | other | 201+ | 303 | 0.39 | 1.05 | 0.34 | 308 | 0.45 | 1.09 | 0.42 | yes |

On fact sheets (development companies, every group, for this check only) against the daily tables: eight in ten non-financials are within
13% of each other in every market, and the largest gap is 1.41 times. Two have no regression value: RVMD, without sales, and IRM, a REIT.

| market | form | companies | median sheet over table | p10 | p90 | largest | no value |
|---|---|---|---|---|---|---|---|
| cn | financial | 3 | 1.00 | 1.00 | 1.01 | 1.01 | 0 |
| cn | other | 34 | 0.98 | 0.92 | 1.02 | 1.21 | 0 |
| hk | financial | 4 | 0.98 | 0.95 | 1.00 | 1.05 | 0 |
| hk | other | 31 | 0.99 | 0.91 | 1.05 | 1.41 | 0 |
| us | financial | 4 | 0.98 | 0.95 | 1.00 | 1.06 | 0 |
| us | other | 32 | 0.99 | 0.87 | 1.02 | 1.27 | 2 |

Today's price is inside today's range for 48% of CN's, 54% of Hong Kong's and 56% of the US's development companies in the groups used (473, 134 and 388
of them). The range was measured on them, so about half is expected: this isn't an independent check (entry 42 has one).

### The closest companies' multiple

Non-financials with the multiple and ten comparable companies; EV/Sales only for those with an operating loss. `median_error`, `mean_error`,
`p90_error` and `bias` are in logs. `papers_mean`, `papers_iqr` and `papers_mad` are Liu, Nissim and Thomas's and Cooper and Lambertides's measure, the
price less the value, over the price. "Industry" is the market's own industry with 10 members or more, else its sector, forward for
P/E. The US's and Hong Kong's frozen members have no revenue forecasts, so only CN has a forward EV/Sales.

| peers | market | multiple | companies | median_error | mean_error | p90_error | bias | papers_mean | papers_iqr | papers_mad |
|---|---|---|---|---|---|---|---|---|---|---|
| industry, median (P/E: forward) | us | P/E, forward | 410 | 0.26 | 0.40 | 0.84 | 0.01 | -0.11 | 0.52 | 0.39 |
| industry, harmonic mean | us | P/E, forward | 410 | 0.27 | 0.40 | 0.82 | -0.07 | -0.02 | 0.50 | 0.37 |
| closest 5, median | us | P/E, forward | 410 | 0.26 | 0.38 | 0.81 | -0.01 | -0.13 | 0.53 | 0.40 |
| closest 10, median | us | P/E, forward | 410 | 0.26 | 0.37 | 0.76 | 0.01 | -0.11 | 0.52 | 0.38 |
| closest 10, harmonic mean | us | P/E, forward | 410 | 0.26 | 0.38 | 0.77 | -0.08 | -0.02 | 0.48 | 0.35 |
| closest 20, median | us | P/E, forward | 410 | 0.24 | 0.37 | 0.77 | 0.02 | -0.10 | 0.49 | 0.36 |
| closest 10 by business and growth, median | us | P/E, forward | 410 | 0.26 | 0.38 | 0.80 | 0.00 | -0.11 | 0.53 | 0.38 |
| closest 10 by business, growth and margin, median | us | P/E, forward | 410 | 0.24 | 0.39 | 0.79 | 0.02 | -0.15 | 0.48 | 0.42 |
| industry, median (P/E: forward) | us | EV/Sales, operating loss, trailing | 30 | 1.19 | 1.47 | 3.56 | -0.19 | -1.84 | 1.67 | 2.59 |
| industry, harmonic mean | us | EV/Sales, operating loss, trailing | 30 | 1.40 | 1.61 | 3.34 | -0.54 | -0.94 | 1.26 | 1.87 |
| closest 5, median | us | EV/Sales, operating loss, trailing | 30 | 0.46 | 0.89 | 1.99 | -0.08 | -0.92 | 0.83 | 1.45 |
| closest 10, median | us | EV/Sales, operating loss, trailing | 30 | 0.77 | 1.02 | 2.27 | -0.10 | -0.60 | 1.36 | 1.22 |
| closest 10, harmonic mean | us | EV/Sales, operating loss, trailing | 30 | 0.92 | 1.12 | 2.65 | -0.25 | -0.45 | 1.29 | 1.17 |
| closest 20, median | us | EV/Sales, operating loss, trailing | 30 | 0.68 | 1.06 | 2.82 | -0.10 | -0.85 | 1.40 | 1.46 |
| closest 10 by business and growth, median | us | EV/Sales, operating loss, trailing | 30 | 0.69 | 1.11 | 2.45 | -0.09 | -1.21 | 1.37 | 1.82 |
| closest 10 by business, growth and margin, median | us | EV/Sales, operating loss, trailing | 30 | 0.84 | 1.17 | 2.89 | -0.23 | -0.79 | 1.12 | 1.47 |
| industry, median (P/E: forward) | cn | P/E, forward | 381 | 0.33 | 0.52 | 1.25 | -0.01 | -0.15 | 0.65 | 0.52 |
| industry, harmonic mean | cn | P/E, forward | 381 | 0.37 | 0.53 | 1.20 | -0.09 | -0.04 | 0.67 | 0.48 |
| closest 5, median | cn | P/E, forward | 381 | 0.29 | 0.41 | 0.91 | 0.02 | -0.11 | 0.58 | 0.42 |
| closest 10, median | cn | P/E, forward | 381 | 0.30 | 0.42 | 0.93 | 0.02 | -0.09 | 0.58 | 0.41 |
| closest 10, harmonic mean | cn | P/E, forward | 381 | 0.29 | 0.43 | 0.90 | -0.05 | -0.02 | 0.62 | 0.39 |
| closest 20, median | cn | P/E, forward | 381 | 0.33 | 0.46 | 1.05 | -0.00 | -0.07 | 0.62 | 0.43 |
| closest 10 by business and growth, median | cn | P/E, forward | 381 | 0.32 | 0.47 | 1.11 | -0.00 | -0.12 | 0.64 | 0.47 |
| closest 10 by business, growth and margin, median | cn | P/E, forward | 381 | 0.33 | 0.46 | 1.04 | 0.03 | -0.14 | 0.66 | 0.47 |
| industry, median (P/E: forward) | cn | EV/Sales, operating loss, trailing | 43 | 0.71 | 0.85 | 1.66 | -0.32 | -0.11 | 1.14 | 0.77 |
| industry, harmonic mean | cn | EV/Sales, operating loss, trailing | 43 | 0.87 | 1.02 | 2.00 | -0.68 | 0.21 | 0.80 | 0.66 |
| closest 5, median | cn | EV/Sales, operating loss, trailing | 43 | 0.45 | 0.67 | 1.49 | -0.33 | 0.12 | 0.64 | 0.52 |
| closest 10, median | cn | EV/Sales, operating loss, trailing | 43 | 0.49 | 0.67 | 1.50 | -0.40 | 0.17 | 0.65 | 0.50 |
| closest 10, harmonic mean | cn | EV/Sales, operating loss, trailing | 43 | 0.63 | 0.73 | 1.45 | -0.63 | 0.34 | 0.55 | 0.47 |
| closest 20, median | cn | EV/Sales, operating loss, trailing | 43 | 0.56 | 0.74 | 1.56 | -0.48 | 0.16 | 0.56 | 0.57 |
| closest 10 by business and growth, median | cn | EV/Sales, operating loss, trailing | 43 | 0.72 | 0.91 | 1.92 | -0.33 | -0.06 | 1.01 | 0.73 |
| closest 10 by business, growth and margin, median | cn | EV/Sales, operating loss, trailing | 43 | 0.77 | 0.98 | 2.01 | -0.69 | 0.22 | 0.76 | 0.66 |
| industry, median (P/E: forward) | cn | EV/Sales, operating loss, forward | 34 | 0.56 | 0.72 | 1.42 | -0.29 | -0.02 | 0.87 | 0.63 |
| industry, harmonic mean | cn | EV/Sales, operating loss, forward | 34 | 0.80 | 0.89 | 1.61 | -0.76 | 0.22 | 0.66 | 0.62 |
| closest 5, median | cn | EV/Sales, operating loss, forward | 34 | 0.38 | 0.50 | 1.06 | -0.06 | 0.04 | 0.60 | 0.42 |
| closest 10, median | cn | EV/Sales, operating loss, forward | 34 | 0.42 | 0.53 | 1.00 | -0.33 | 0.13 | 0.57 | 0.43 |
| closest 10, harmonic mean | cn | EV/Sales, operating loss, forward | 34 | 0.61 | 0.61 | 1.01 | -0.55 | 0.28 | 0.49 | 0.43 |
| closest 20, median | cn | EV/Sales, operating loss, forward | 34 | 0.53 | 0.63 | 1.20 | -0.37 | 0.12 | 0.64 | 0.52 |
| closest 10 by business and growth, median | cn | EV/Sales, operating loss, forward | 34 | 0.54 | 0.66 | 1.05 | -0.35 | -0.01 | 0.92 | 0.57 |
| closest 10 by business, growth and margin, median | cn | EV/Sales, operating loss, forward | 34 | 0.62 | 0.77 | 1.76 | -0.41 | 0.16 | 0.65 | 0.58 |
| industry, median (P/E: forward) | hk | P/E, forward | 154 | 0.33 | 0.46 | 0.93 | -0.02 | -0.13 | 0.66 | 0.47 |
| industry, harmonic mean | hk | P/E, forward | 154 | 0.37 | 0.49 | 1.00 | -0.18 | 0.01 | 0.62 | 0.44 |
| closest 5, median | hk | P/E, forward | 154 | 0.28 | 0.41 | 0.78 | 0.01 | -0.11 | 0.55 | 0.41 |
| closest 10, median | hk | P/E, forward | 154 | 0.31 | 0.41 | 0.78 | -0.03 | -0.10 | 0.58 | 0.42 |
| closest 10, harmonic mean | hk | P/E, forward | 154 | 0.34 | 0.44 | 0.88 | -0.11 | -0.00 | 0.53 | 0.40 |
| closest 20, median | hk | P/E, forward | 154 | 0.29 | 0.44 | 0.93 | -0.03 | -0.12 | 0.57 | 0.45 |
| closest 10 by business and growth, median | hk | P/E, forward | 154 | 0.31 | 0.42 | 0.88 | -0.02 | -0.11 | 0.56 | 0.44 |
| closest 10 by business, growth and margin, median | hk | P/E, forward | 154 | 0.30 | 0.41 | 0.86 | -0.07 | -0.10 | 0.58 | 0.42 |
| closest 10 of both homes, median | hk | P/E, forward | 154 | 0.32 | 0.41 | 0.77 | -0.07 | -0.07 | 0.55 | 0.41 |
| industry, median (P/E: forward) | hk | EV/Sales, operating loss, trailing | 39 | 0.51 | 0.87 | 1.92 | -0.42 | 0.22 | 0.94 | 0.49 |
| industry, harmonic mean | hk | EV/Sales, operating loss, trailing | 39 | 1.53 | 1.67 | 3.44 | -1.53 | 0.60 | 0.49 | 0.65 |
| closest 5, median | hk | EV/Sales, operating loss, trailing | 39 | 0.55 | 0.78 | 1.38 | -0.49 | 0.10 | 0.79 | 0.61 |
| closest 10, median | hk | EV/Sales, operating loss, trailing | 39 | 0.57 | 0.75 | 1.33 | -0.37 | 0.10 | 0.86 | 0.54 |
| closest 10, harmonic mean | hk | EV/Sales, operating loss, trailing | 39 | 0.81 | 1.13 | 2.49 | -0.81 | 0.35 | 0.77 | 0.56 |
| closest 20, median | hk | EV/Sales, operating loss, trailing | 39 | 0.55 | 0.81 | 1.46 | -0.37 | 0.09 | 0.91 | 0.58 |
| closest 10 by business and growth, median | hk | EV/Sales, operating loss, trailing | 39 | 0.68 | 0.86 | 1.81 | -0.42 | 0.04 | 0.82 | 0.66 |
| closest 10 by business, growth and margin, median | hk | EV/Sales, operating loss, trailing | 39 | 0.53 | 0.83 | 1.93 | -0.36 | 0.13 | 0.87 | 0.56 |
| closest 10 of both homes, median | hk | EV/Sales, operating loss, trailing | 39 | 0.54 | 0.80 | 1.45 | -0.21 | 0.01 | 1.01 | 0.60 |

Pairs, on the same companies (90% ranges over 4,000 resamples of the companies):

| market | multiple | mean size of the log error: of | less that of | difference (90% range) |
|---|---|---|---|---|
| us | P/E, forward | closest 5, median | closest 10, median | +0.010 (-0.002 to +0.021) |
| us | P/E, forward | closest 20, median | closest 10, median | -0.006 (-0.017 to +0.003) |
| us | P/E, forward | closest 10, median | closest 10, harmonic mean | -0.003 (-0.013 to +0.007) |
| us | P/E, forward | closest 10, median | industry, median (P/E: forward) | -0.023 (-0.042 to -0.003) |
| us | P/E, forward | closest 10 by business and growth, median | closest 10, median | +0.009 (-0.008 to +0.025) |
| us | EV/Sales, operating loss, trailing | closest 5, median | closest 10, median | -0.128 (-0.221 to -0.036) |
| us | EV/Sales, operating loss, trailing | closest 20, median | closest 10, median | +0.037 (-0.021 to +0.099) |
| us | EV/Sales, operating loss, trailing | closest 10, median | closest 10, harmonic mean | -0.098 (-0.182 to -0.023) |
| us | EV/Sales, operating loss, trailing | closest 10, median | industry, median (P/E: forward) | -0.447 (-0.566 to -0.331) |
| us | EV/Sales, operating loss, trailing | closest 10 by business and growth, median | closest 10, median | +0.094 (-0.009 to +0.198) |
| cn | P/E, forward | closest 5, median | closest 10, median | -0.007 (-0.025 to +0.011) |
| cn | P/E, forward | closest 20, median | closest 10, median | +0.042 (+0.027 to +0.057) |
| cn | P/E, forward | closest 10, median | closest 10, harmonic mean | -0.018 (-0.029 to -0.007) |
| cn | P/E, forward | closest 10, median | industry, median (P/E: forward) | -0.100 (-0.128 to -0.073) |
| cn | P/E, forward | closest 10 by business and growth, median | closest 10, median | +0.054 (+0.033 to +0.074) |
| cn | EV/Sales, operating loss, trailing | closest 5, median | closest 10, median | -0.007 (-0.065 to +0.043) |
| cn | EV/Sales, operating loss, trailing | closest 20, median | closest 10, median | +0.066 (+0.028 to +0.104) |
| cn | EV/Sales, operating loss, trailing | closest 10, median | closest 10, harmonic mean | -0.055 (-0.120 to +0.016) |
| cn | EV/Sales, operating loss, trailing | closest 10, median | industry, median (P/E: forward) | -0.180 (-0.273 to -0.085) |
| cn | EV/Sales, operating loss, trailing | closest 10 by business and growth, median | closest 10, median | +0.237 (+0.133 to +0.341) |
| cn | EV/Sales, operating loss, forward | closest 5, median | closest 10, median | -0.026 (-0.094 to +0.045) |
| cn | EV/Sales, operating loss, forward | closest 20, median | closest 10, median | +0.104 (+0.050 to +0.159) |
| cn | EV/Sales, operating loss, forward | closest 10, median | closest 10, harmonic mean | -0.083 (-0.144 to -0.019) |
| cn | EV/Sales, operating loss, forward | closest 10, median | industry, median (P/E: forward) | -0.188 (-0.287 to -0.091) |
| cn | EV/Sales, operating loss, forward | closest 10 by business and growth, median | closest 10, median | +0.125 (+0.053 to +0.198) |
| hk | P/E, forward | closest 5, median | closest 10, median | +0.005 (-0.022 to +0.033) |
| hk | P/E, forward | closest 20, median | closest 10, median | +0.028 (+0.004 to +0.054) |
| hk | P/E, forward | closest 10, median | closest 10, harmonic mean | -0.034 (-0.061 to -0.009) |
| hk | P/E, forward | closest 10, median | industry, median (P/E: forward) | -0.052 (-0.087 to -0.021) |
| hk | P/E, forward | closest 10 by business and growth, median | closest 10, median | +0.015 (-0.012 to +0.045) |
| hk | EV/Sales, operating loss, trailing | closest 5, median | closest 10, median | +0.032 (-0.053 to +0.118) |
| hk | EV/Sales, operating loss, trailing | closest 20, median | closest 10, median | +0.066 (+0.007 to +0.131) |
| hk | EV/Sales, operating loss, trailing | closest 10, median | closest 10, harmonic mean | -0.389 (-0.674 to -0.155) |
| hk | EV/Sales, operating loss, trailing | closest 10, median | industry, median (P/E: forward) | -0.125 (-0.278 to +0.020) |
| hk | EV/Sales, operating loss, trailing | closest 10 by business and growth, median | closest 10, median | +0.111 (-0.004 to +0.234) |

- **Five, ten or twenty.** For P/E five and ten can't be told apart in any market; twenty is worse in CN and Hong Kong (+0.042 and +0.028).
  Margin and size help measurably only in CN (+0.054 without them; +0.009 in the US and +0.015 in Hong Kong, whose ranges hold 0). For the US's 30 loss-makers five is
  better, in no other market. Ten is kept: Cooper and Lambertides's number (and five as good when their growth is within a
  point of the company's, in 80% of cases), and Damodaran's floor.
- **The harmonic mean or the median.** Liu, Nissim and Thomas find the harmonic mean better. On their measure these data agree: its mean error is -0.02 in
  the US and CN and 0.00 in Hong Kong (P/E, ten companies), and the median's -0.09 to -0.11. In logs the harmonic mean
  is too low (-0.05 to -0.11, EV/Sales -0.25 to -0.81) and the median isn't for P/E (-0.03 to +0.02). For EV/Sales the median is
  too low too (-0.10 to -0.40). No conflict: two measures.
- **EV/Sales for loss-makers says little:** a median error of 0.77 (US), 0.49 (CN; 0.42 forward) and 0.57 (Hong Kong) is
  a price typically 1.5 to 2.2 times too high or low, on 30 to 43 companies.

Whose industries decide "the same business" (forward P/E, ten companies, only those Damodaran classes), run after Novo Nordisk, which he
doesn't class, was set beside tobacco companies, which the US source calls health care. No market's is clearly better (each 90% range holds 0 or ends at it), and Damodaran leaves out many
companies, so each market's own stays:

| market | companies | own: median error | his: median error | own: mean error | his: mean error | his less own, mean (90% range) | members he doesn't class |
|---|---|---|---|---|---|---|---|
| us | 319 | 0.252 | 0.267 | 0.372 | 0.356 | -0.016 (-0.032 to +0.000) | 129 of 656 |
| cn | 357 | 0.303 | 0.274 | 0.415 | 0.410 | -0.005 (-0.030 to +0.020) | 48 of 718 |
| hk | 129 | 0.312 | 0.306 | 0.403 | 0.428 | +0.025 (-0.000 to +0.054) | 67 of 351 |

### Against later returns

The bench's past test (development companies, returns to 2023-06-30; thirds against their sector's average; intervals from blocks of
whole dates). The regression is the shipped one in every group, each company valued by a fit without it. The rows for E/P, B/P and the other measures equal
stage 36's. At 36 months there are too few dates for an interval. **The regression's gap doesn't predict 12-month returns in any market** (rank correlations -0.006, 0.025 and 0.046 in
the US, CN and Hong Kong, every range across 0). Nor do E/P and B/P, but for CN's E/P, barely (0.058, from 0.002 to 0.113). (The full table in past_stage40.md has the US's
own-history P/E and P/B at 0.141 and 0.154 with ranges above 0, on 3 dates, too few to mean much.) The forward multiples can't be tested: the first dated forecasts here are from 2026.

| market | horizon | method | dates | names/date | rank_corr | rank_corr_90% | cheap_minus_dear | cheap_minus_dear_90% |
|---|---|---|---|---|---|---|---|---|
| cn | 12m | ep | 4 | 498.500 | 0.058 | +0.002..+0.113 | -0.007 | -0.082..+0.057 |
| cn | 12m | bp | 4 | 498.500 | 0.092 | -0.049..+0.234 | -0.008 | -0.140..+0.124 |
| cn | 12m | regression | 4 | 488.250 | 0.025 | -0.099..+0.149 | -0.031 | -0.150..+0.088 |
| cn | 36m | ep | 2 | 496.000 | 0.085 |  | -0.017 |  |
| cn | 36m | bp | 2 | 496.000 | 0.046 |  | -0.111 |  |
| cn | 36m | regression | 2 | 481.500 | 0.029 |  | -0.107 |  |
| us | 12m | ep | 5 | 390.600 | -0.021 | -0.138..+0.084 | -0.049 | -0.127..+0.036 |
| us | 12m | bp | 5 | 390.600 | -0.008 | -0.126..+0.106 | -0.017 | -0.123..+0.084 |
| us | 12m | regression | 5 | 374.600 | -0.006 | -0.178..+0.165 | 0.010 | -0.130..+0.146 |
| us | 36m | ep | 3 | 348.333 | -0.003 |  | -0.086 |  |
| us | 36m | bp | 3 | 348.333 | -0.011 |  | -0.064 |  |
| us | 36m | regression | 3 | 334.000 | 0.016 |  | -0.002 |  |
| hk | 12m | ep | 6 | 248.333 | 0.040 | -0.034..+0.114 | -0.054 | -0.139..+0.031 |
| hk | 12m | bp | 6 | 248.333 | 0.051 | -0.059..+0.177 | -0.037 | -0.157..+0.078 |
| hk | 12m | regression | 6 | 244.500 | 0.046 | -0.074..+0.170 | -0.009 | -0.137..+0.105 |
| hk | 36m | ep | 4 | 248.750 | 0.065 |  | -0.094 |  |
| hk | 36m | bp | 4 | 248.750 | 0.058 |  | -0.087 |  |
| hk | 36m | regression | 4 | 244.000 | -0.011 |  | -0.120 |  |

**Part of the published result isn't found here, so the study was built as it was, then changed one thing at a time** (rule 12). Every
month end from 2018 (CN: 2019) to 2023-05, non-financials, every company in the fit, development companies' returns. The
signal is value over price; the spread is the cheapest fifth (or third) less the dearest, in % a month (`thirds, 12 months` in % over the 12
months), with 90% ranges from blocks of 12 months. The paper's are fifths, from its least squares with a constant: in the US
+0.42% equal-weighted and +0.55% by value (1987-2012), then +0.26% and +0.23% (1993-2016, not significant); +1.23% and +1.24% in emerging markets, China among them. With its Theil-Sen in the US, 8.2% a year equal-weighted and 5.8% by value (0.68% and 0.48% a month).

| market | signal | months | companies | fifths, next month, % | the same by value, % | against the sector, % | thirds, % | thirds, 12 months, against the sector, % | by value, without the 50 largest, % |
|---|---|---|---|---|---|---|---|---|---|
| us | as built: levels, a constant, least squares | 65 | 324.65 | -0.09 (-0.58 to +0.67) | -0.87 (-1.38 to -0.26) | -0.11 (-0.60 to +0.68) | -0.00 (-0.37 to +0.58) | +0.46 (-2.58 to +7.11) | -0.14 (-0.70 to +0.80) |
| us | Theil-Sen instead of least squares | 65 | 324.65 | +0.72 (+0.06 to +1.48) | -0.34 (-1.02 to +0.53) | +0.60 (-0.06 to +1.36) | +0.49 (-0.04 to +1.10) | +5.74 (-0.15 to +13.98) | +0.22 (-0.49 to +1.12) |
| us | only book, profit and sales (their footnote 40) | 65 | 324.65 | -0.13 (-0.72 to +0.46) | -0.44 (-1.05 to +0.08) | -0.01 (-0.49 to +0.54) | -0.16 (-0.63 to +0.39) | -0.75 (-4.49 to +5.97) | -0.13 (-0.72 to +0.44) |
| us | no constant | 65 | 324.65 | -0.21 (-0.72 to +0.52) | +0.03 (-0.75 to +0.82) | -0.17 (-0.67 to +0.59) | -0.11 (-0.58 to +0.50) | -2.72 (-9.09 to +5.44) | -0.20 (-0.74 to +0.58) |
| us | this stage's regression | 65 | 324.65 | +0.15 (-0.60 to +1.02) | -0.08 (-0.63 to +0.58) | +0.17 (-0.60 to +1.14) | +0.11 (-0.46 to +0.80) | +0.69 (-8.92 to +12.54) | -0.29 (-0.81 to +0.31) |
| us | book over price, the same companies | 65 | 324.65 | +0.36 (-0.42 to +1.44) | -0.12 (-1.15 to +1.27) | +0.16 (-0.44 to +0.99) | +0.10 (-0.57 to +1.02) | -0.73 (-8.85 to +8.13) | -0.22 (-1.09 to +0.83) |
| us | profit over price, the same companies | 65 | 324.65 | -0.56 (-1.02 to +0.03) | -0.10 (-0.91 to +0.70) | -0.32 (-0.68 to +0.28) | -0.34 (-0.83 to +0.24) | -3.87 (-8.92 to +2.18) | -0.47 (-0.81 to +0.13) |
| cn | as built: levels, a constant, least squares | 53 | 441.79 | -0.46 (-1.60 to +0.60) | -0.42 (-1.84 to +0.86) | +0.02 (-0.68 to +0.51) | -0.35 (-1.17 to +0.38) | -2.23 (-8.37 to +2.95) | -0.56 (-1.62 to +0.39) |
| cn | Theil-Sen instead of least squares | 53 | 441.79 | -0.26 (-1.46 to +0.76) | -0.25 (-1.62 to +0.85) | +0.16 (-0.61 to +0.61) | -0.28 (-1.14 to +0.41) | -2.23 (-8.29 to +2.76) | -0.38 (-1.56 to +0.54) |
| cn | only book, profit and sales (their footnote 40) | 53 | 441.79 | -0.40 (-1.20 to +0.62) | -0.55 (-1.59 to +0.68) | -0.01 (-0.48 to +0.46) | -0.11 (-0.65 to +0.55) | -0.27 (-4.05 to +3.26) | -0.53 (-1.33 to +0.30) |
| cn | no constant | 53 | 441.79 | -0.28 (-1.62 to +0.60) | -0.48 (-2.74 to +1.09) | +0.15 (-0.67 to +0.49) | -0.09 (-1.37 to +0.74) | -2.24 (-8.42 to +2.02) | -0.28 (-1.64 to +0.72) |
| cn | this stage's regression | 53 | 441.79 | +0.00 (-1.24 to +0.53) | -0.29 (-2.53 to +1.07) | -0.05 (-1.23 to +0.48) | -0.02 (-0.99 to +0.40) | -6.53 (-14.60 to -0.56) | -0.07 (-1.52 to +0.55) |
| cn | book over price, the same companies | 53 | 441.79 | -0.44 (-2.69 to +1.19) | -0.74 (-3.63 to +1.48) | +0.09 (-1.14 to +0.73) | -0.32 (-2.25 to +0.95) | -3.42 (-14.46 to +5.13) | -0.36 (-2.87 to +1.55) |
| cn | profit over price, the same companies | 53 | 441.79 | -0.49 (-1.33 to +0.37) | -0.88 (-2.55 to +0.53) | -0.15 (-0.68 to +0.25) | -0.29 (-1.28 to +0.42) | -2.15 (-6.59 to +1.82) | -0.50 (-1.64 to +0.53) |
| hk | as built: levels, a constant, least squares | 65 | 213.35 | +0.46 (-1.04 to +1.86) | +0.10 (-1.82 to +1.82) | +0.22 (-0.95 to +1.27) | +0.27 (-0.90 to +1.43) | -2.36 (-10.92 to +2.43) | +0.19 (-1.52 to +1.98) |
| hk | Theil-Sen instead of least squares | 65 | 213.35 | +0.40 (-1.05 to +1.81) | +0.39 (-0.98 to +1.83) | +0.12 (-1.13 to +1.24) | +0.43 (-0.61 to +1.36) | +0.25 (-6.78 to +4.44) | +0.34 (-0.93 to +1.48) |
| hk | only book, profit and sales (their footnote 40) | 65 | 213.35 | +0.24 (-1.19 to +1.66) | -0.27 (-2.00 to +1.31) | +0.08 (-1.05 to +1.10) | +0.20 (-1.11 to +1.40) | -3.41 (-14.48 to +2.81) | -0.30 (-1.77 to +1.19) |
| hk | no constant | 65 | 213.35 | +0.12 (-1.46 to +1.54) | -0.43 (-2.82 to +1.64) | -0.01 (-1.16 to +0.86) | +0.26 (-1.06 to +1.60) | -2.43 (-10.66 to +2.76) | -0.47 (-2.18 to +1.22) |
| hk | this stage's regression | 65 | 213.35 | +0.42 (-0.86 to +1.72) | +0.19 (-1.58 to +1.86) | +0.47 (-0.79 to +1.79) | +0.29 (-0.88 to +1.49) | +4.32 (-9.76 to +17.20) | +0.69 (-0.69 to +1.92) |
| hk | book over price, the same companies | 65 | 213.35 | -0.00 (-2.20 to +2.34) | +0.06 (-2.43 to +2.34) | -0.28 (-1.95 to +1.31) | +0.11 (-1.86 to +2.04) | -0.01 (-15.65 to +11.85) | +0.19 (-2.07 to +2.40) |
| hk | profit over price, the same companies | 65 | 213.35 | -0.14 (-1.96 to +1.59) | +0.10 (-2.92 to +2.43) | -0.23 (-1.55 to +0.88) | -0.05 (-1.53 to +1.50) | -5.67 (-17.56 to +3.90) | -0.28 (-2.45 to +1.73) |

| market | signal | fifths, next month, to 2020, % | fifths, next month, from 2021, % | the same by value, to 2020, % | the same by value, from 2021, % |
|---|---|---|---|---|---|
| us | as built: levels, a constant, least squares | -0.22 (-1.23 to +0.44) | +0.08 (-0.44 to +0.75) | -1.01 (-1.76 to -0.60) | -0.68 (-1.61 to +0.22) |
| us | Theil-Sen instead of least squares | +0.38 (-0.84 to +1.21) | +1.13 (+0.68 to +1.80) | -0.88 (-1.73 to -0.65) | +0.34 (-0.28 to +1.50) |
| us | only book, profit and sales (their footnote 40) | -0.40 (-1.27 to +0.00) | +0.20 (-0.53 to +0.73) | -0.75 (-1.46 to -0.32) | -0.06 (-0.70 to +0.92) |
| us | no constant | -0.70 (-1.24 to -0.35) | +0.39 (-0.05 to +1.40) | -0.44 (-1.08 to +0.31) | +0.61 (+0.01 to +1.93) |
| us | this stage's regression | -0.44 (-1.50 to +0.14) | +0.88 (+0.06 to +1.80) | -0.41 (-1.10 to -0.33) | +0.32 (-0.34 to +1.47) |
| us | book over price, the same companies | -0.28 (-1.18 to -0.10) | +1.15 (+0.38 to +2.65) | -1.03 (-2.18 to -0.87) | +1.01 (+0.31 to +3.11) |
| us | profit over price, the same companies | -1.04 (-1.46 to -0.53) | +0.03 (-0.33 to +0.73) | -0.55 (-1.21 to +0.04) | +0.47 (-0.24 to +1.95) |
| cn | as built: levels, a constant, least squares | -2.27 (-2.55 to -1.45) | +1.05 (+0.03 to +1.63) | -2.59 (-3.02 to -1.75) | +1.38 (+0.23 to +2.08) |
| cn | Theil-Sen instead of least squares | -2.12 (-2.38 to -1.13) | +1.28 (+0.36 to +1.81) | -2.30 (-2.69 to -1.44) | +1.45 (+0.36 to +1.97) |
| cn | only book, profit and sales (their footnote 40) | -1.90 (-1.94 to -0.75) | +0.84 (-0.07 to +1.54) | -2.27 (-2.53 to -1.47) | +0.87 (-0.20 to +1.76) |
| cn | no constant | -2.05 (-2.65 to -1.44) | +1.18 (-0.13 to +1.78) | -3.18 (-4.39 to -2.25) | +1.76 (+0.20 to +2.88) |
| cn | this stage's regression | -1.41 (-1.70 to -0.89) | +1.17 (-0.27 to +1.63) | -3.17 (-4.15 to -1.92) | +2.10 (+0.63 to +2.65) |
| cn | book over price, the same companies | -3.49 (-4.54 to -3.02) | +2.09 (+0.43 to +2.80) | -4.65 (-5.73 to -3.14) | +2.49 (+0.99 to +3.46) |
| cn | profit over price, the same companies | -1.32 (-2.15 to -0.76) | +0.20 (-0.94 to +1.35) | -2.85 (-3.77 to -1.88) | +0.75 (-0.68 to +2.20) |
| hk | as built: levels, a constant, least squares | -1.18 (-2.42 to +0.56) | +2.51 (+2.20 to +3.16) | -2.05 (-3.20 to +0.12) | +2.77 (+2.11 to +3.45) |
| hk | Theil-Sen instead of least squares | -1.30 (-2.20 to +0.12) | +2.50 (+2.12 to +3.27) | -1.28 (-1.91 to -0.16) | +2.47 (+1.81 to +3.44) |
| hk | only book, profit and sales (their footnote 40) | -1.39 (-2.66 to +0.48) | +2.26 (+1.63 to +2.99) | -2.25 (-3.31 to -0.11) | +2.18 (+1.20 to +2.90) |
| hk | no constant | -1.56 (-3.00 to +0.37) | +2.20 (+0.95 to +3.22) | -2.88 (-4.59 to -0.21) | +2.61 (+1.10 to +3.90) |
| hk | this stage's regression | -1.18 (-2.30 to +0.27) | +2.41 (+1.37 to +3.15) | -1.86 (-2.81 to -0.15) | +2.73 (+1.67 to +3.86) |
| hk | book over price, the same companies | -2.60 (-4.46 to -0.09) | +3.23 (+1.09 to +5.30) | -2.62 (-4.43 to -0.39) | +3.40 (+1.88 to +5.15) |
| hk | profit over price, the same companies | -1.86 (-3.37 to +0.56) | +1.99 (-0.71 to +4.04) | -3.10 (-4.96 to -0.19) | +4.06 (+1.05 to +5.60) |

- **The US by value:** -0.87% a month (-1.38% to -0.26%), below the published range. Equal-weighted (-0.09%, -0.58% to +0.67%) holds
  both published figures. Without the 50 largest the one by value is -0.14% (-0.70% to +0.80%), which holds them too. The paper says the same of its own: a few of the largest companies decide a value-weighted average. That range is wide enough to hold almost any
  result, so it is consistent with this cause and doesn't prove it. **With Theil-Sen the US agrees with the paper:** +0.72% equal-weighted (+0.06% to
  +1.48%) for its 0.68%, and by value -0.34% (-1.02% to +0.53%), which holds its 0.48%. On the shipped form Theil-Sen changes no error (above), and no choice rests on returns.
- **CN:** -0.46% equal-weighted (-1.60% to +0.60%), below the emerging markets' +1.23%. To 2020 it is -2.27% and
  from 2021 +1.05%. Book over price over the same companies does the same (-3.49%, then +2.09%). So the years in which cheap stocks lost are consistent with it. Those later years alone are no evidence for it, the paper gives no figure for China, and the gap
  from the emerging markets' isn't explained any further. **The shipped regression went the wrong way over 12 months:** the cheapest third less the dearest is -6.53% against the sector (-14.60% to
  -0.56%), and its next-month fifths were -1.41% to 2020 (-1.70% to -0.89%) and +1.17% after (-0.27% to +1.63%).
- **Hong Kong** isn't in the paper. Its spreads are near zero with wide ranges (as built +0.46%, -1.04% to +1.86%), and its history has only companies that are still listed.
- **Not tested:** their 28 accounts against 5 and the year before's sales here (their footnote 40: three accounts give about half
  the alpha, and here three accounts differ little from six). Their universe has the small companies, where Hou and
  others find the largest spreads (0.92% a month, against 0.46% for the big ones). Our history can't go back further.

### Before and after (development companies)

The only figures that change are the closest companies' check, where a company has one, and what follows from it. Types, rates,
market ratios, absolute values and prices are equal on all 160 rows. Of the 132 development rows 125 had a value before and 124 have
one after. The value the rating reads changes for two: 沪硅产业 (688126), whose main method is EV/Sales (0.56 → 0.38 of its price), and 粤电力A
(000539), which has none any more (不评级): its DCF was 0 and its stand-in, EV/Sales, is now 0 as well. The ten closest power companies
sell at 1.73 times next year's sales, less than its debt and minorities; the industry's median gave 4 times its price. The median value over price goes from 0.90 to 0.83 in CN and is
0.83 both times without it; Hong Kong's 0.97 and the US's 1.22 don't change. No regression moves any of these (a test).

**Ratings: 7 of 125 change.** 粤电力A goes from 持有 to 不评级, and 沪硅产业 to 卖出: its value is lower and its ten companies' multiples are
closer together, so its uncertainty level is no longer the widest, whose 卖出 needs four times the value. The other five follow the cross-check votes: 600105, TRMB and 09678
go from 持有 to 卖出 (the check no longer votes 买入 against the DCF), 600579 from 卖出 to 持有 and SONY from 买入 to 持有 (the check now
votes the other way). Some method's view changes for 35 of the 132. At least one cross-check differs from the main method in 63% (CN; before, 62%), 61% (Hong Kong; 58%) and 57% (US; 57%) of those with one.

The check's move, with each change switched on in turn. "Forward or trailing on both sides" keeps the
industry's companies and puts both sides on the same basis (P/E: forward, or trailing without a forecast; EV/Sales: trailing), then rolls the value a year on; "the 10 closest" then swaps the
companies (and EV/Sales to forward in CN where both sides have forecasts). **The control, the old rule recomputed, equals `before40` on all 83 checks.** The two steps are
means, in logs, over the checks above zero both times:

| market | check | before | after | at 0 after | value over price | median move | mean: forward or trailing on both sides, then a year on | mean: the 10 closest | 90th percentile size of move | largest |
|---|---|---|---|---|---|---|---|---|---|---|
| cn | EV/Sales | 6 | 6 | 1 | 0.70 → 0.51 | -0.09 | -0.16 | +0.22 | 0.59 | 688361 +0.59 |
| cn | P/E | 23 | 21 | 0 | 1.35 → 1.01 | -0.18 | -0.29 | +0.05 | 0.93 | 000039 -1.53 |
| hk | EV/Sales | 9 | 9 | 1 | 1.16 → 0.79 | -0.30 | -0.27 | +0.13 | 0.56 | 09866 +0.57 |
| hk | P/E | 19 | 19 | 0 | 1.11 → 0.93 | -0.19 | -0.21 | -0.03 | 0.50 | 00688 -0.73 |
| us | EV/Sales | 4 | 4 | 0 | 3.18 → 1.80 | -0.31 | -0.11 | -0.21 | 0.87 | HMC -0.88 |
| us | P/E | 22 | 22 | 0 | 1.39 → 1.02 | -0.26 | -0.23 | -0.03 | 0.49 | ZTS -0.96 |

| market | check | type | before | after | at 0 after | value over price | median move | mean: forward or trailing on both sides, then a year on | mean: the 10 closest | 90th percentile size of move | largest |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | EV/Sales | loss_making | 6 | 6 | 1 | 0.70 → 0.51 | -0.09 | -0.16 | +0.22 | 0.59 | 688361 +0.59 |
| cn | P/E | fast_grower | 8 | 8 | 0 | 1.32 → 0.98 | -0.14 | -0.19 | +0.02 | 0.75 | 002371 -1.20 |
| cn | P/E | ordinary | 15 | 13 | 0 | 1.46 → 1.01 | -0.28 | -0.36 | +0.07 | 0.87 | 000039 -1.53 |
| hk | EV/Sales | loss_making | 9 | 9 | 1 | 1.16 → 0.79 | -0.30 | -0.27 | +0.13 | 0.56 | 09866 +0.57 |
| hk | P/E | fast_grower | 7 | 7 | 0 | 1.02 → 0.79 | -0.19 | -0.16 | -0.03 | 0.42 | 01304 -0.49 |
| hk | P/E | ordinary | 12 | 12 | 0 | 1.27 → 1.11 | -0.24 | -0.24 | -0.03 | 0.52 | 00688 -0.73 |
| us | EV/Sales | loss_making | 4 | 4 | 0 | 3.18 → 1.80 | -0.31 | -0.11 | -0.21 | 0.87 | HMC -0.88 |
| us | P/E | fast_grower | 2 | 2 | 0 | 1.19 → 1.36 | +0.14 | -0.32 | +0.46 | 0.16 | DASH +0.16 |
| us | P/E | ordinary | 20 | 20 | 0 | 1.39 → 1.02 | -0.26 | -0.22 | -0.08 | 0.50 | ZTS -0.96 |

| market | check | size_third | before | after | at 0 after | value over price | median move | mean: forward or trailing on both sides, then a year on | mean: the 10 closest | 90th percentile size of move | largest |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | EV/Sales | high | 2 | 2 | 0 | 0.46 → 0.51 | +0.10 | -0.32 | +0.42 | 0.57 | 688361 +0.59 |
| cn | EV/Sales | low | 2 | 2 | 0 | 0.56 → 0.88 | +0.25 | +0.06 | +0.18 | 0.53 | 600579 +0.58 |
| cn | EV/Sales | mid | 2 | 2 | 1 | 3.28 → 0.83 | -0.40 | -0.28 | -0.12 | 0.40 | 688052 -0.40 |
| cn | P/E | high | 8 | 8 | 0 | 1.32 → 0.76 | -0.34 | -0.30 | -0.22 | 1.30 | 000039 -1.53 |
| cn | P/E | low | 8 | 7 | 0 | 1.39 → 1.12 | +0.28 | -0.15 | +0.10 | 0.73 | 300613 -0.93 |
| cn | P/E | mid | 7 | 6 | 0 | 1.58 → 1.08 | -0.13 | -0.46 | +0.36 | 0.49 | 600105 -0.60 |
| hk | EV/Sales | high | 3 | 3 | 0 | 0.68 → 0.55 | -0.21 | -0.25 | +0.24 | 0.53 | 09866 +0.57 |
| hk | EV/Sales | low | 3 | 3 | 0 | 1.70 → 1.08 | +0.07 | -0.35 | +0.28 | 0.40 | 09678 -0.45 |
| hk | EV/Sales | mid | 3 | 3 | 1 | 1.69 → 0.79 | -0.47 | -0.20 | -0.27 | 0.53 | 02419 -0.55 |
| hk | P/E | high | 6 | 6 | 0 | 1.33 → 1.14 | -0.23 | -0.32 | +0.02 | 0.53 | 00688 -0.73 |
| hk | P/E | low | 7 | 7 | 0 | 0.92 → 0.56 | -0.36 | -0.24 | -0.07 | 0.51 | 06666 -0.54 |
| hk | P/E | mid | 6 | 6 | 0 | 1.09 → 0.93 | -0.13 | -0.07 | -0.04 | 0.24 | 02245 -0.30 |
| us | EV/Sales | high | 1 | 1 | 0 | 5.33 → 2.29 | -0.84 | -0.05 | -0.79 | 0.84 | MT -0.84 |
| us | EV/Sales | low | 2 | 2 | 0 | 0.68 → 0.85 | +0.22 | -0.21 | +0.43 | 0.22 | U +0.22 |
| us | EV/Sales | mid | 1 | 1 | 0 | 10.53 → 4.36 | -0.88 | +0.03 | -0.91 | 0.88 | HMC -0.88 |
| us | P/E | high | 7 | 7 | 0 | 1.12 → 0.90 | -0.15 | -0.16 | +0.02 | 0.33 | SONY -0.43 |
| us | P/E | low | 8 | 8 | 0 | 1.75 → 1.34 | -0.37 | -0.28 | -0.05 | 0.52 | ZBH -0.57 |
| us | P/E | mid | 7 | 7 | 0 | 1.46 → 1.02 | -0.26 | -0.25 | -0.06 | 0.60 | ZTS -0.96 |

| market | check | growth_third | before | after | at 0 after | value over price | median move | mean: forward or trailing on both sides, then a year on | mean: the 10 closest | 90th percentile size of move | largest |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | EV/Sales | high | 2 | 2 | 0 | 1.43 → 1.16 | +0.09 | -0.36 | +0.45 | 0.57 | 688361 +0.59 |
| cn | EV/Sales | low | 2 | 2 | 0 | 0.56 → 0.88 | +0.25 | +0.06 | +0.18 | 0.53 | 600579 +0.58 |
| cn | EV/Sales | mid | 2 | 2 | 1 | 2.31 → 0.19 | -0.39 | -0.21 | -0.18 | 0.39 | 688126 -0.39 |
| cn | P/E | high | 8 | 8 | 0 | 1.32 → 0.98 | -0.14 | -0.19 | +0.02 | 0.75 | 002371 -1.20 |
| cn | P/E | low | 8 | 7 | 0 | 1.22 → 1.01 | -0.13 | -0.33 | +0.11 | 1.17 | 000039 -1.53 |
| cn | P/E | mid | 7 | 6 | 0 | 1.70 → 1.04 | -0.42 | -0.40 | +0.03 | 0.60 | 688122 -0.60 |
| hk | EV/Sales | high | 3 | 3 | 0 | 0.68 → 0.55 | -0.21 | -0.29 | +0.09 | 0.40 | 09678 -0.45 |
| hk | EV/Sales | low | 3 | 3 | 1 | 3.86 → 0.97 | -0.19 | -0.30 | +0.11 | 0.51 | 02419 -0.55 |
| hk | EV/Sales | mid | 3 | 3 | 0 | 0.94 → 0.79 | -0.38 | -0.24 | +0.18 | 0.53 | 09866 +0.57 |
| hk | P/E | high | 6 | 6 | 0 | 0.99 → 0.67 | -0.24 | -0.17 | -0.03 | 0.43 | 01304 -0.49 |
| hk | P/E | low | 6 | 6 | 0 | 1.22 → 1.04 | -0.25 | -0.28 | -0.07 | 0.63 | 00688 -0.73 |
| hk | P/E | mid | 6 | 6 | 0 | 1.12 → 1.00 | -0.13 | -0.18 | +0.02 | 0.32 | 00268 -0.35 |
| us | EV/Sales | high | 1 | 1 | 0 | 0.31 → 0.39 | +0.22 | -0.22 | +0.44 | 0.22 | GKOS +0.22 |
| us | EV/Sales | low | 2 | 2 | 0 | 7.93 → 3.33 | -0.86 | -0.01 | -0.85 | 0.88 | HMC -0.88 |
| us | EV/Sales | mid | 1 | 1 | 0 | 1.04 → 1.30 | +0.22 | -0.20 | +0.43 | 0.22 | U +0.22 |
| us | P/E | high | 7 | 7 | 0 | 1.05 → 0.90 | -0.16 | -0.27 | +0.01 | 0.73 | ZTS -0.96 |
| us | P/E | low | 8 | 8 | 0 | 1.69 → 1.20 | -0.26 | -0.22 | -0.00 | 0.43 | RS -0.49 |
| us | P/E | mid | 7 | 7 | 0 | 1.29 → 0.98 | -0.26 | -0.20 | -0.10 | 0.42 | SONY -0.43 |

| market | check | margin_third | before | after | at 0 after | value over price | median move | mean: forward or trailing on both sides, then a year on | mean: the 10 closest | 90th percentile size of move | largest |
|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | EV/Sales | high | 2 | 2 | 1 | 3.28 → 0.83 | -0.40 | -0.28 | -0.12 | 0.40 | 688052 -0.40 |
| cn | EV/Sales | low | 2 | 2 | 0 | 0.42 → 0.31 | -0.24 | -0.07 | -0.17 | 0.36 | 688126 -0.39 |
| cn | EV/Sales | mid | 2 | 2 | 0 | 0.60 → 1.08 | +0.59 | -0.18 | +0.77 | 0.59 | 688361 +0.59 |
| cn | P/E | high | 8 | 6 | 0 | 1.36 → 0.76 | -0.39 | -0.22 | -0.35 | 1.07 | 002371 -1.20 |
| cn | P/E | low | 8 | 8 | 0 | 0.92 → 0.94 | -0.08 | -0.36 | +0.18 | 0.75 | 000039 -1.53 |
| cn | P/E | mid | 7 | 7 | 0 | 1.58 → 1.12 | -0.11 | -0.28 | +0.25 | 0.60 | 688122 -0.60 |
| hk | EV/Sales | high | 3 | 3 | 0 | 1.16 → 0.97 | -0.38 | -0.24 | +0.12 | 0.57 | 09866 +0.57 |
| hk | EV/Sales | low | 3 | 3 | 1 | 0.68 → 0.32 | -0.30 | -0.21 | -0.09 | 0.36 | 01548 -0.38 |
| hk | EV/Sales | mid | 3 | 3 | 0 | 1.70 → 1.08 | +0.07 | -0.35 | +0.28 | 0.40 | 09678 -0.45 |
| hk | P/E | high | 6 | 6 | 0 | 1.20 → 0.98 | -0.24 | -0.28 | +0.01 | 0.40 | 01304 -0.49 |
| hk | P/E | low | 7 | 7 | 0 | 1.11 → 0.93 | -0.35 | -0.20 | -0.07 | 0.44 | 06666 -0.54 |
| hk | P/E | mid | 6 | 6 | 0 | 1.12 → 1.00 | -0.11 | -0.16 | -0.03 | 0.53 | 00688 -0.73 |
| us | EV/Sales | high | 1 | 1 | 0 | 5.33 → 2.29 | -0.84 | -0.05 | -0.79 | 0.84 | MT -0.84 |
| us | EV/Sales | low | 2 | 2 | 0 | 0.68 → 0.85 | +0.22 | -0.21 | +0.43 | 0.22 | U +0.22 |
| us | EV/Sales | mid | 1 | 1 | 0 | 10.53 → 4.36 | -0.88 | +0.03 | -0.91 | 0.88 | HMC -0.88 |
| us | P/E | high | 7 | 7 | 0 | 1.32 → 1.02 | -0.16 | -0.26 | +0.01 | 0.60 | ZTS -0.96 |
| us | P/E | low | 8 | 8 | 0 | 1.71 → 1.09 | -0.33 | -0.23 | -0.02 | 0.43 | RS -0.49 |
| us | P/E | mid | 7 | 7 | 0 | 1.29 → 0.99 | -0.25 | -0.21 | -0.09 | 0.49 | ZBH -0.57 |

- **P/E falls by 16% to 23% in every market** (a median move of -0.18 in CN, -0.19 in Hong Kong and -0.26 in the US, in logs), nearly all of it from using one basis (means of -0.29, -0.21 and -0.23): the old one put a trailing multiple, with the
  peers' growth in it, on next year's profit, and counted that growth twice. The ten companies move its mean by -0.03 to +0.05, with large moves
  for single companies. The largest is 中集集团 (000039, 43.67 → 9.44): its industry's median trailing P/E gives way to ten machinery companies at 13.45 times next year's earnings. 002371 is next (791.54 → 237.91).
- **EV/Sales** moves most at the US's industrial loss-makers, whose broad sector had sold at higher multiples: Honda (355.17 → 147.11, a thin equity under its debt) and ArcelorMittal (MT). CN's is
  forward where both sides have forecasts.
- **Two CN companies lose their P/E check** (陆家嘴 and 国网英大: 6 and 2 comparable companies; the old rule had no floor), none gains one. Two EV/Sales checks come to 0, where the debt and minorities are worth more than the sales at the closest companies' multiple: 粤电力A's and 万科 H's (02202, 12.24 → 0).
- **By size, growth and margin:** every third's P/E falls but CN's smallest (+0.28); by type, every group but the US's two fast growers (+0.14), whose closest companies sell at higher multiples than their industries. The slopes of the value the rating reads move by 0.02 at most:

| market | slope on | companies | n | before | rank corr. before | after | rank corr. after |
|---|---|---|---|---|---|---|---|
| cn | size | all | 38 | -0.46 | -0.14 | -0.48 | -0.15 |
| cn | size | over 0.1 both times | 34 | -0.19 | -0.15 | -0.21 | -0.15 |
| cn | growth | all | 38 | -0.20 | -0.27 | -0.20 | -0.25 |
| cn | growth | over 0.1 both times | 34 | -0.18 | -0.36 | -0.17 | -0.35 |
| cn | margin | all | 38 | 0.21 | 0.35 | 0.22 | 0.36 |
| cn | margin | over 0.1 both times | 34 | 0.10 | 0.24 | 0.12 | 0.26 |
| hk | size | all | 40 | -0.21 | 0.09 | -0.21 | 0.09 |
| hk | size | over 0.1 both times | 38 | -0.08 | 0.18 | -0.08 | 0.18 |
| hk | growth | all | 39 | -0.39 | -0.31 | -0.39 | -0.31 |
| hk | growth | over 0.1 both times | 37 | -0.18 | -0.26 | -0.18 | -0.26 |
| hk | margin | all | 40 | 0.16 | 0.45 | 0.16 | 0.45 |
| hk | margin | over 0.1 both times | 38 | 0.16 | 0.49 | 0.16 | 0.49 |
| us | size | all | 46 | -0.24 | 0.09 | -0.24 | 0.09 |
| us | size | over 0.1 both times | 43 | -0.45 | -0.03 | -0.45 | -0.03 |
| us | growth | all | 43 | 0.46 | 0.04 | 0.46 | 0.04 |
| us | growth | over 0.1 both times | 40 | -0.05 | -0.06 | -0.05 | -0.06 |
| us | margin | all | 46 | -0.02 | 0.07 | -0.02 | 0.07 |
| us | margin | over 0.1 both times | 43 | 0.12 | 0.13 | 0.12 | 0.13 |

### The spot checks (never in the tables; held-out ones were valued as in stage 36)

Their fair values and ratings are the same before and after. Only their cross-check changes, and the regression is new:

| market | code | rating | price | fair value (same before and after) | closest companies' check, 12 months | regression, 12 months (middle half) | its group |
|---|---|---|---|---|---|---|---|
| cn | 000858 | 持有 | 72.13 | 105.18 |  | 88.47 (64.24 to 159.59) | 11-50 |
| cn | 002594 | 持有 | 75.30 | 99.06 | 120.45 → 55.38 (P/E) | 63.69 (46.25 to 114.89) | 11-50 |
| cn | 600036 | 买入 | 42.09 | 58.43 |  | none: its group or growth fifth isn't allowed | 1-10 |
| cn | 600276 | 卖出 | 48.78 | 32.19 | 44.60 → 31.51 (P/E) | 37.05 (26.90 to 66.83) | 11-50 |
| cn | 600519 | 持有 | 1,460.39 | 1,618.24 | 1,340.64 → 1,223.41 (P/E) | none: its group or growth fifth isn't allowed | 1-10 |
| cn | 601088 | 持有 | 49.57 | 42.42 |  | none: its group or growth fifth isn't allowed | 1-10 |
| cn | 601318 | 持有 | 56.42 | 64.57 |  | none: its group or growth fifth isn't allowed | 1-10 |
| cn | 688180 | 持有 | 26.66 | 18.01 | 19.24 → 26.19 (EV/Sales) | 21.53 (11.13 to 36.21) | loss |
| cn | 688235 | 卖出 | 296.17 | 177.11 | 183.60 → 166.35 (P/E) | 95.76 (69.53 to 172.75) | 11-50 |
| cn | 688795 | 卖出 | 318.71 | 66.66 | 115.77 → 91.34 (EV/Sales) | 213.15 (110.17 to 358.52) | loss |
| hk | 00700 | 持有 | 357.60 | 370.07 | 753.41 → 371.77 (P/E) | none: its group or growth fifth isn't allowed | 1-10 |
| hk | 00823 | 持有 | 39.72 | 47.93 |  | none: a REIT |  |
| hk | 01167 | 不评级 | 3.94 |  |  | none: no rating |  |
| hk | 01211 | 持有 | 59.40 | 70.01 | 58.81 → 42.61 (P/E) | none: its group or growth fifth isn't allowed | 11-50 |
| hk | 02318 | 持有 | 53.85 | 56.95 |  | none: its group or growth fifth isn't allowed | 1-10 |
| hk | 03968 | 持有 | 51.70 | 52.97 |  | none: its group or growth fifth isn't allowed | 1-10 |
| us | AAPL | 持有 | 358.54 | 307.83 | 284.39 → 191.62 (P/E) | none: its group or growth fifth isn't allowed | 1-10 |
| us | AMZN | 卖出 | 254.12 | 178.45 | 224.87 → 187.46 (P/E) | none: its group or growth fifth isn't allowed | 1-10 |
| us | BABA | 持有 | 89.68 | 86.26 | 180.34 → 50.86 (P/E) | none: its group or growth fifth isn't allowed | 1-10 |
| us | JPM | 持有 | 322.96 | 365.69 |  | none: its group or growth fifth isn't allowed | 1-10 |
| us | LLY | 卖出 | 1,392.38 | 725.11 | 1,774.99 → 1,013.05 (P/E) | none: its group or growth fifth isn't allowed | 1-10 |
| us | MU | 买入 | 646.95 | 1,184.95 |  | none: its group or growth fifth isn't allowed | 11-50 |
| us | NVDA | 持有 | 150.49 | 267.46 | 586.67 → 271.24 (P/E) | none: its group or growth fifth isn't allowed | 1-10 |
| us | NVO | 买入 | 41.07 | 110.30 | 137.94 → 52.74 (P/E) | 98.07 (71.21 to 153.80) | 51-200 |
| us | O | 买入 | 60.51 | 90.11 |  | none: a REIT |  |
| us | PLTR | 卖出 | 172.17 | 58.76 | 77.04 → 34.09 (P/E) | none: its group or growth fifth isn't allowed | 11-50 |
| us | SNOW | 卖出 | 276.29 | 48.29 | 164.00 → 162.01 (EV/Sales) | none: its group or growth fifth isn't allowed | loss |
| us | TSM | 持有 | 353.34 | 479.52 | 890.94 → 437.62 (P/E) | none: its group or growth fifth isn't allowed | 1-10 |

- **NVIDIA:** its P/E check goes from 586.67 to 271.24: ten companies (Broadcom, TSMC, ASML, Microsoft and others) at 17.28 times
  next year's earnings, not the industry's trailing P/E on next year's profit. It is among the ten largest, so it has no
  regression value. Apple, Amazon, Moutai and Tencent have none for the same reason; Micron and Palantir are 11th to 50th.
- **Novo Nordisk:** 137.94 → 52.74, with three tobacco companies among the ten (above). The regression gives 98.07 (71.21 to 153.80) a year on, at 41.07 now.
- **688795:** EV/Sales goes from 115.77 to 91.34, on ten chip companies. The regression gives 213.15 (110.17 to 358.52) at a price of 318.71,
  inside its range. **Tencent:** 753.41 → 371.77, at 10.54 times next year's earnings. **Alibaba:** 180.34 → 50.86 (6.98 times): it is
  compared in Hong Kong now, by its Hong Kong line's sector (without that line it had no check at first).

### What this can't answer

- **Whether either method predicts returns.** The regression's test has 4 to 6 yearly dates a market, and the published
  result can't be confirmed or denied here. The forward multiples can't be tested at all until dated forecasts cover years.
- **The ten largest.** Three to nine development companies a market and form aren't enough, so they have no regression value.
- **Financials.** Their growth fifths are small, so the passing ones (the US's third and fourth, CN's fourth and fifth, none in
  Hong Kong) are patchy and say little about growth itself.
- **Survivors.** The US's and Hong Kong's past frames start from companies listed today, with today's sectors; CN's have the delisted ones, except in
  the regression, which needs total assets they don't have.
- **Next year's profit** in a report is its fact sheet's (fresh brokers, the reported part), and the multiples' error is measured on the daily table's. Its ratio to the table's
  is 0.97, 0.99 and 0.99 at the median in CN, Hong Kong and the US, and 0.54-1.10, 0.85-1.01 and 0.69-1.00 for the middle nine tenths, so a live value's error is larger than shown, most of all in CN:

| market | companies | next year's profit, sheet over table: p5 | median | p95 |
|---|---|---|---|---|
| cn | 28 | 0.54 | 0.97 | 1.10 |
| hk | 22 | 0.85 | 0.99 | 1.01 |
| us | 32 | 0.69 | 0.99 | 1.00 |

- **The measured range** is the past and today together. The groups' limits read each side apart, but the range is one, and
  the past in Hong Kong has only survivors.
- **The business.** The US source's industries are broad and sometimes wrong (tobacco as health care), and Damodaran's, tested on the
  same companies, aren't clearly better.
- **EV/Sales for loss-makers** is measured on 30-43 companies a market and is wide. Entry 41 decides its weight.

## 40. Stage 41: one range, rating and target (2026-12-02; backtest/combine.py, backtest/bench.py)

PLAN.md "Rating (code)" ("Since stage 41") has the rules, their reasons and their sources; this section has what they rest
on. Only development companies are measured (no held-out company, no spot check, no outcome after 2023-06-30). Commands,
with the frozen inputs:

    STOCKREPORT_DATA=$PWD/data/backtest/bench/frozen uv run python -m backtest.combine errors|spreads|margins|steps
    uv run python -m backtest.bench values --label after41

`values --label before41` was run on stage 40's commit before any change: it equals `after40` on all 160 rows and every
column apart from run times (missing values counted equal). The tables below were made by these commands; the before/after figures are read from
data/backtest/bench/values_before41.csv and values_after41.csv.

### Each method's error in its group (the evidence for the weights and the ranges)

The error is ln(value / price) on the same day: for the main discounted method, each member's value over price over its
group's (market.worth), the view the rating reads; for the closest companies' P/E and EV/Sales, each member priced by its
ten closest leaving itself out, as relative.multiple prices a company; for the own P/E and P/B, the 5-year median multiple
on the trailing profit or today's book at the past Junes with a 12-month outcome by 2023-06-30 (Hong Kong and the US
2020-22, CN 2022: 36 of 60 months of snapshots exist only from then). The groups are stage 40's (relative.size_group), the
10 largest joined to the next 40: no 1-10 group of any method reached 10 development companies. A group is kept under stage
40's limits (relative.allowed): 10 companies, exp(median) within 0.80-1.25, half the middle half of prices over the value at
most 0.75. Sigma is the middle half over 1.349.

| method | market | form | group | companies | q25 | median | q75 | sigma | value_over_price | half_range | allowed |
|---|---|---|---|---|---|---|---|---|---|---|---|
| discounted | cn | financial | 1-50 | 26 | -0.65 | -0.23 | 0.21 | 0.64 | 0.80 | 0.56 | biased |
| discounted | cn | financial | 51-200 | 18 | -1.44 | -0.83 | -0.41 | 0.76 | 0.44 | 1.35 | biased |
| discounted | cn | other | 1-50 | 24 | -0.47 | -0.12 | 0.53 | 0.74 | 0.89 | 0.51 | yes |
| discounted | cn | other | 51-200 | 86 | -0.87 | -0.09 | 0.36 | 0.92 | 0.92 | 0.85 | too wide |
| discounted | cn | other | 201+ | 305 | -1.06 | -0.19 | 0.33 | 1.03 | 0.83 | 1.08 | too wide |
| discounted | cn | other | loss | 37 | -3.43 | -1.95 | -0.77 | 1.97 | 0.14 | 14.32 | biased |
| discounted | hk | financial | 1-50 | 21 | -0.15 | -0.09 | 0.08 | 0.17 | 0.91 | 0.12 | yes |
| discounted | hk | other | 1-50 | 30 | -0.61 | -0.12 | 0.25 | 0.63 | 0.89 | 0.53 | yes |
| discounted | hk | other | 51-200 | 92 | -0.52 | 0.06 | 0.61 | 0.83 | 1.06 | 0.57 | yes |
| discounted | hk | other | 201+ | 70 | -0.80 | -0.25 | 0.34 | 0.85 | 0.78 | 0.76 | biased |
| discounted | hk | other | loss | 33 | -1.95 | -1.20 | -0.58 | 1.02 | 0.30 | 2.63 | biased |
| discounted | us | financial | 1-50 | 29 | -0.51 | 0.02 | 0.17 | 0.50 | 1.03 | 0.41 | yes |
| discounted | us | financial | 51-200 | 29 | -0.12 | 0.09 | 0.34 | 0.34 | 1.10 | 0.21 | yes |
| discounted | us | other | 1-50 | 32 | -0.82 | -0.31 | -0.07 | 0.56 | 0.73 | 0.60 | biased |
| discounted | us | other | 51-200 | 95 | -0.39 | 0.01 | 0.51 | 0.67 | 1.01 | 0.44 | yes |
| discounted | us | other | 201+ | 271 | -0.64 | -0.03 | 0.43 | 0.79 | 0.97 | 0.62 | yes |
| discounted | us | other | loss | 37 | -1.38 | -0.37 | 0.53 | 1.41 | 0.69 | 1.69 | biased |
| evs_peers | cn | other | 1-50 | 24 | -0.58 | -0.11 | 0.22 | 0.59 | 0.89 | 0.49 | yes |
| evs_peers | cn | other | 51-200 | 85 | -0.43 | -0.18 | 0.25 | 0.50 | 0.84 | 0.38 | yes |
| evs_peers | cn | other | 201+ | 281 | -0.26 | 0.11 | 0.50 | 0.56 | 1.11 | 0.34 | yes |
| evs_peers | cn | other | loss | 35 | -0.84 | -0.39 | -0.08 | 0.56 | 0.68 | 0.61 | biased |
| evs_peers | hk | other | 1-50 | 29 | -0.86 | -0.28 | 0.36 | 0.91 | 0.76 | 0.84 | biased |
| evs_peers | hk | other | 51-200 | 91 | -0.53 | 0.04 | 0.53 | 0.79 | 1.04 | 0.56 | yes |
| evs_peers | hk | other | 201+ | 67 | -0.45 | 0.24 | 0.74 | 0.88 | 1.27 | 0.54 | biased |
| evs_peers | hk | other | loss | 41 | -0.99 | -0.37 | 0.11 | 0.82 | 0.69 | 0.90 | biased |
| evs_peers | us | other | 1-50 | 31 | -0.62 | -0.40 | -0.09 | 0.40 | 0.67 | 0.39 | biased |
| evs_peers | us | other | 51-200 | 93 | -0.55 | -0.16 | 0.25 | 0.59 | 0.85 | 0.48 | yes |
| evs_peers | us | other | 201+ | 269 | -0.25 | 0.08 | 0.43 | 0.51 | 1.08 | 0.32 | yes |
| evs_peers | us | other | loss | 40 | -0.94 | -0.03 | 0.57 | 1.12 | 0.97 | 1.00 | too wide |
| pb_own | cn | financial | 1-50 | 29 | 0.17 | 0.24 | 0.35 | 0.13 | 1.27 | 0.07 | biased |
| pb_own | cn | financial | 51-200 | 4 | 0.24 | 0.29 | 0.37 | 0.09 | 1.34 | 0.05 | fewer than 10 |
| pb_own | cn | financial | 201+ | 1 | 0.25 | 0.25 | 0.25 | 0.00 | 1.29 | 0.00 | fewer than 10 |
| pb_own | cn | other | 1-50 | 20 | -0.09 | 0.10 | 0.37 | 0.34 | 1.11 | 0.20 | yes |
| pb_own | cn | other | 51-200 | 58 | -0.33 | 0.00 | 0.25 | 0.43 | 1.00 | 0.31 | yes |
| pb_own | cn | other | 201+ | 145 | 0.01 | 0.16 | 0.36 | 0.26 | 1.17 | 0.15 | yes |
| pb_own | cn | other | loss | 15 | -0.37 | -0.17 | 0.03 | 0.30 | 0.85 | 0.24 | yes |
| pb_own | hk | financial | 1-50 | 31 | 0.20 | 0.32 | 0.49 | 0.21 | 1.38 | 0.10 | biased |
| pb_own | hk | financial | 51-200 | 7 | 0.37 | 0.57 | 0.62 | 0.19 | 1.77 | 0.08 | fewer than 10 |
| pb_own | hk | financial | 201+ | 1 | 0.24 | 0.32 | 0.40 | 0.12 | 1.38 | 0.06 | fewer than 10 |
| pb_own | hk | financial | loss | 1 | 0.22 | 0.22 | 0.22 | 0.00 | 1.25 | 0.00 | fewer than 10 |
| pb_own | hk | other | 1-50 | 32 | -0.17 | 0.22 | 0.39 | 0.41 | 1.24 | 0.25 | yes |
| pb_own | hk | other | 51-200 | 105 | -0.08 | 0.22 | 0.46 | 0.40 | 1.25 | 0.22 | yes |
| pb_own | hk | other | 201+ | 82 | 0.18 | 0.35 | 0.55 | 0.27 | 1.42 | 0.13 | biased |
| pb_own | hk | other | loss | 36 | -0.23 | 0.10 | 0.47 | 0.52 | 1.11 | 0.32 | yes |
| pb_own | us | financial | 1-50 | 24 | -0.05 | 0.04 | 0.24 | 0.21 | 1.04 | 0.13 | yes |
| pb_own | us | financial | 51-200 | 20 | -0.07 | 0.12 | 0.22 | 0.21 | 1.13 | 0.13 | yes |
| pb_own | us | financial | loss | 3 | -0.03 | -0.01 | 0.08 | 0.08 | 0.99 | 0.05 | fewer than 10 |
| pb_own | us | other | 1-50 | 30 | -0.38 | -0.17 | -0.00 | 0.28 | 0.84 | 0.23 | yes |
| pb_own | us | other | 51-200 | 95 | -0.24 | -0.07 | 0.08 | 0.24 | 0.93 | 0.18 | yes |
| pb_own | us | other | 201+ | 181 | -0.19 | -0.00 | 0.19 | 0.28 | 1.00 | 0.19 | yes |
| pb_own | us | other | loss | 31 | -0.24 | -0.01 | 0.14 | 0.28 | 0.99 | 0.20 | yes |
| pe_own | cn | financial | 1-50 | 29 | 0.15 | 0.32 | 0.44 | 0.21 | 1.38 | 0.11 | biased |
| pe_own | cn | financial | 51-200 | 4 | 0.19 | 0.23 | 0.33 | 0.11 | 1.26 | 0.06 | fewer than 10 |
| pe_own | cn | other | 1-50 | 20 | -0.10 | 0.04 | 0.28 | 0.28 | 1.04 | 0.17 | yes |
| pe_own | cn | other | 51-200 | 52 | -0.22 | -0.01 | 0.27 | 0.37 | 0.99 | 0.24 | yes |
| pe_own | cn | other | 201+ | 135 | -0.06 | 0.17 | 0.37 | 0.32 | 1.18 | 0.19 | yes |
| pe_own | hk | financial | 1-50 | 30 | 0.14 | 0.31 | 0.57 | 0.32 | 1.37 | 0.15 | biased |
| pe_own | hk | financial | 51-200 | 6 | 0.00 | 0.05 | 0.28 | 0.21 | 1.05 | 0.12 | fewer than 10 |
| pe_own | hk | financial | 201+ | 1 | 0.18 | 0.29 | 0.39 | 0.16 | 1.33 | 0.08 | fewer than 10 |
| pe_own | hk | other | 1-50 | 31 | -0.19 | 0.10 | 0.38 | 0.42 | 1.11 | 0.26 | yes |
| pe_own | hk | other | 51-200 | 101 | -0.22 | 0.12 | 0.50 | 0.53 | 1.13 | 0.32 | yes |
| pe_own | hk | other | 201+ | 78 | 0.00 | 0.27 | 0.56 | 0.41 | 1.31 | 0.21 | biased |
| pe_own | us | financial | 1-50 | 23 | -0.03 | 0.17 | 0.34 | 0.27 | 1.18 | 0.16 | yes |
| pe_own | us | financial | 51-200 | 20 | 0.03 | 0.25 | 0.43 | 0.30 | 1.29 | 0.16 | biased |
| pe_own | us | other | 1-50 | 29 | -0.24 | 0.04 | 0.25 | 0.36 | 1.04 | 0.24 | yes |
| pe_own | us | other | 51-200 | 86 | -0.20 | -0.02 | 0.19 | 0.29 | 0.99 | 0.20 | yes |
| pe_own | us | other | 201+ | 166 | -0.28 | 0.04 | 0.27 | 0.40 | 1.04 | 0.28 | yes |
| pe_peers | cn | other | 1-50 | 24 | -0.29 | 0.02 | 0.36 | 0.48 | 1.02 | 0.32 | yes |
| pe_peers | cn | other | 51-200 | 83 | -0.29 | 0.02 | 0.19 | 0.35 | 1.02 | 0.25 | yes |
| pe_peers | cn | other | 201+ | 271 | -0.34 | 0.03 | 0.27 | 0.45 | 1.03 | 0.32 | yes |
| pe_peers | cn | other | loss | 3 | -0.64 | -0.57 | -0.06 | 0.43 | 0.56 | 0.42 | fewer than 10 |
| pe_peers | hk | other | 1-50 | 26 | -0.50 | -0.11 | 0.12 | 0.46 | 0.89 | 0.38 | yes |
| pe_peers | hk | other | 51-200 | 87 | -0.34 | -0.06 | 0.24 | 0.43 | 0.94 | 0.31 | yes |
| pe_peers | hk | other | 201+ | 66 | -0.34 | 0.02 | 0.32 | 0.49 | 1.02 | 0.34 | yes |
| pe_peers | hk | other | loss | 3 | 0.25 | 0.58 | 0.96 | 0.52 | 1.78 | 0.20 | fewer than 10 |
| pe_peers | us | other | 1-50 | 31 | -0.50 | -0.23 | 0.09 | 0.44 | 0.80 | 0.37 | biased |
| pe_peers | us | other | 51-200 | 93 | -0.28 | -0.08 | 0.18 | 0.34 | 0.92 | 0.24 | yes |
| pe_peers | us | other | 201+ | 270 | -0.16 | 0.05 | 0.36 | 0.38 | 1.05 | 0.24 | yes |
| pe_peers | us | other | loss | 11 | -0.44 | -0.09 | 0.23 | 0.49 | 0.92 | 0.38 | yes |

What it says. The discounted method is usable in few groups: CN's 51st-and-smaller non-financials are too wide (half-range
0.85 and 1.08), every market's loss-makers are biased (their DCFs are 0.14-0.69 of the price against the group), the US's 50
largest are at 0.73 of their price against their group (stage 39's size tilt, measured again here) and HK's 201st-and-smaller
at 0.78. The closest P/E passes everywhere it has 10 companies except the US's 50 largest (exp(median) 0.795): its spread
(sigma 0.34-0.49) is narrower than EV/Sales' (0.50-0.79). The own history passes for most non-financial groups (sigma
0.24-0.53; Hong Kong's 201st-and-smaller fail at 1.31 and 1.42) and fails for CN's and Hong Kong's financials and the US's
51st-200th financials' P/E (1.27-1.38: their own past multiples were above their price at those Junes). Its errors are measured at fewer dates (one to three Junes) than the others' (one
day), so its sigma has more sampling error than its count of companies suggests.

**Weights.** Each counting method weighs 1/sigma^2 (the minimum-variance weights for independent estimates; Bates and
Granger 1969 was not read for this stage and no choice rests on the paper beyond that arithmetic). A family weighs as its
best member (methods of one family move together: as if perfectly correlated, a second adds nothing), shared among its
members in proportion. Two estimates are independent here when they share no estimate: the discounted methods share one
rate, one forecast and one market ratio, so only the type's main one counts (the others are shown as "shared"); the
closest companies' multiples and the regression read other companies' prices on the same day (the market family); the
own history reads the company's own past prices. The trailing profit and the book are reported facts every family reads.
The price's own noise is in every measured error, so the sigmas are wider and closer together than the methods' own:
the weights are flatter than true inverse-variance ones, the conservative side.

**Where a P/E stops being better than EV/Sales** (`margins`: the closest companies' errors of the profitable development
members by fifth of the operating margin):

| market | fifth | companies | margin_from | margin_to | sigma_pe | sigma_evs | mean_abs_pe | mean_abs_evs |
|---|---|---|---|---|---|---|---|---|
| cn | 1 | 77 | 0.000 | 0.046 | 0.636 | 0.643 | 0.529 | 0.618 |
| cn | 2 | 76 | 0.047 | 0.089 | 0.365 | 0.531 | 0.415 | 0.505 |
| cn | 3 | 76 | 0.089 | 0.136 | 0.334 | 0.376 | 0.321 | 0.339 |
| cn | 4 | 76 | 0.136 | 0.226 | 0.337 | 0.528 | 0.403 | 0.503 |
| cn | 5 | 76 | 0.231 | 0.716 | 0.405 | 0.520 | 0.376 | 0.461 |
| hk | 1 | 36 | 0.007 | 0.061 | 0.734 | 0.914 | 0.900 | 0.998 |
| hk | 2 | 35 | 0.064 | 0.098 | 0.300 | 0.504 | 0.368 | 0.845 |
| hk | 3 | 36 | 0.100 | 0.171 | 0.406 | 0.792 | 0.359 | 0.648 |
| hk | 4 | 35 | 0.172 | 0.278 | 0.290 | 0.626 | 0.325 | 0.529 |
| hk | 5 | 36 | 0.294 | 16.609 | 0.412 | 0.648 | 0.389 | 0.797 |
| us | 1 | 81 | 0.005 | 0.091 | 0.529 | 0.633 | 0.505 | 0.718 |
| us | 2 | 80 | 0.094 | 0.157 | 0.321 | 0.532 | 0.303 | 0.443 |
| us | 3 | 81 | 0.158 | 0.217 | 0.288 | 0.408 | 0.284 | 0.370 |
| us | 4 | 80 | 0.217 | 0.301 | 0.250 | 0.481 | 0.282 | 0.439 |
| us | 5 | 81 | 0.302 | 0.755 | 0.430 | 0.630 | 0.370 | 0.474 |

In the lowest fifth (operating margin up to 4.6% in CN, 6.1% in HK, 9.1% in the US) the P/E's sigma is at its largest and
nearest EV/Sales' (CN 0.636 against 0.643; HK 0.734 against 0.914; US 0.529 against 0.633); above it the P/E's is lower in
every fifth (0.25-0.43 against 0.38-0.79). TAPER is the top of the lowest fifth, rounded: 5%, 6% and 9%. A P/E's weight
rises in proportion to the margin up to it and EV/Sales takes the rest, so neither switches on or off.

**How wide is too wide** was set before any spot check was looked at, from Morningstar's published Uncertainty Ratings
(judge.LEVELS): their widest level, "extreme", asks a 75% discount for 5 stars, so a range whose half-width is over 75% of
the value fits no row of the table and gets 不评级. It is the same limit stage 40 put on a group's middle half (relative.WIDEST).

### The lines where a value used to step (`steps`)

Each development company valued with its trailing net profit at +0.01% and -0.01% of revenue (the rest of its sheet as
it is), once with the group and the regression's loss flag switching at 0 (a 0/1 switch, in the stage 41 combination)
and once as now (combine.loss_share and COVER); and each cyclical with its growth across the cycle at 25% less and more
0.01 points. The step is ln(value above / value below); "valued both" counts the companies with a target on both sides
(the others are 不评级, or 持有 with no target, on one side or both).

| line | how | market | companies | valued_both | median_abs_step | p90_abs_step | over_5pct | rating_changes |
|---|---|---|---|---|---|---|---|---|
| cycle growth 25% | stage 38's share | cn | 6 | 6 | 0.000 | 0.000 | 0 | 0 |
| cycle growth 25% | stage 38's share | hk | 2 | 1 | 0.000 | 0.000 | 0 | 0 |
| cycle growth 25% | stage 38's share | us | 2 | 2 | 0.000 | 0.000 | 0 | 0 |
| net profit 0 | switch (before) | cn | 37 | 31 | 0.158 | 0.613 | 28 | 6 |
| net profit 0 | switch (before) | hk | 36 | 18 | 0.213 | 0.611 | 16 | 12 |
| net profit 0 | switch (before) | us | 40 | 18 | 0.188 | 0.311 | 18 | 15 |
| net profit 0 | taper (stage 41) | cn | 37 | 34 | 0.001 | 0.008 | 0 | 0 |
| net profit 0 | taper (stage 41) | hk | 36 | 27 | 0.001 | 0.008 | 0 | 0 |
| net profit 0 | taper (stage 41) | us | 40 | 18 | 0.001 | 0.001 | 0 | 0 |

With the 0/1 switch the value stepped by a median of 16-21% and the rating changed for 33 companies (CN 6, Hong Kong 12,
US 15; in the US mostly 不评级 just below 0 and rated just above). With the taper no rating changes, no step is over 5% and
the median is 0.1%. At the cycle line nothing moves: a cyclical's share in the growing business is 1 by 25%
(value.cycle_share) and its operating multiples take their full weight there, as a growth company's do. Before COVER, 14
development companies (13 in the US) were rated just above 0 and 不评级 just below on a method of 0.1% share, and a family
of 0.1% weight turned 4 持有 into 卖出; Live Nation's value moved 24% over 0.02 points of margin, where its one method
measured on both sides weighed as little as the size group's at 0.11% (it now has one family and no target).

### The bench before and after (160 companies; 132 development ones in the tables)

**Control.** Where the type's main discounted method is the same before and after (122 development companies), its
12-month value after equals the fair value before on every one (to 1e-9): the methods' values didn't move; what moved is
how they are put together. Three rows fail as before (no fact sheet: 600068, BIDU; a share count).

#### Ratings before (rows) and after (columns), development companies

| market | before | after 买入 | after 持有 | after 卖出 | after 不评级 |
|---|---|---|---|---|---|
| cn | 不评级 | 0 | 1 | 0 | 2 |
| cn | 买入 | 0 | 3 | 0 | 1 |
| cn | 卖出 | 0 | 11 | 3 | 0 |
| cn | 持有 | 2 | 15 | 2 | 1 |
| hk | 不评级 | 0 | 0 | 0 | 1 |
| hk | 买入 | 0 | 3 | 0 | 0 |
| hk | 卖出 | 0 | 6 | 2 | 0 |
| hk | 持有 | 0 | 24 | 0 | 5 |
| us | 不评级 | 0 | 0 | 0 | 1 |
| us | 买入 | 1 | 3 | 0 | 1 |
| us | 卖出 | 0 | 7 | 0 | 4 |
| us | 持有 | 0 | 26 | 0 | 4 |

#### Why each rating stands (state) and its confidence

| market | blocked | no_method | one_family | resolved | too_wide | unresolved | 高 | 中 | 低 |
|---|---|---|---|---|---|---|---|---|---|
| cn | 1 | 2 | 3 | 33 | 0 | 0 | 10 | 6 | 21 |
| hk | 0 | 5 | 5 | 29 | 0 | 1 | 9 | 5 | 21 |
| us | 2 | 8 | 3 | 30 | 1 | 2 | 11 | 12 | 14 |

What moved the ratings. Of the 33 卖出 before, 24 are 持有 now, 5 stay and 4 are 不评级. Most were a DCF near 0 or far
below the price (stage 38's mean of paths floored at 0; stage 39's ratio) with the market and own-history families near
the price; the DCF alone no longer sells (CNH, AGM, 601866, 688052, 688220, D). Of the 12 买入, 9 are 持有 for the same
reason the other way, 2 are 不评级 and 1 stays. 16 development companies are 不评级: a CN bank and broker (their own
history and their discounted groups are biased); six US and two Hong Kong loss-makers, and BTMD (an operating profit, a
net loss): the DCF and EV/Sales fail for loss-makers in every market and the US's regression too, while the loss groups
pass the own P/B, which the operating types don't use, and in the US the closest P/E, which a loss can't use; two of
Hong Kong's 201st-and-smaller non-financials, for which no method passing their group could be given; MT and GEL,
whose net margins (1.6% and 3.9%) put them more than half in the loss group, where none of their methods is measured
(combine.COVER), and the Hong Kong cyclical 02689 (net margin 4.8%), whose one method, the regression, is measured
only in the loss group, a fifth of it;
and UTL, a DCF alone whose range is wider than 75% of the value. One family alone never buys or sells: 11 companies whose one family would have are 持有 with no target (entry 41(c));
families on opposite sides gave 持有 3 times (two US banks, a Hong Kong grower).

#### Mean weight of each family and number of families counting (development; 不评级 count 0)

| market | discounted | market today | own history | families |
|---|---|---|---|---|
| cn | 0.01 | 0.60 | 0.28 | 1.43 |
| hk | 0.20 | 0.53 | 0.12 | 1.59 |
| us | 0.16 | 0.36 | 0.23 | 1.69 |

| type | discounted | market today | own history | families |
|---|---|---|---|---|
| bank | 0.27 | 0.17 | 0.40 | 1.33 |
| broker | 0.50 | 0.00 | 0.00 | 0.50 |
| cyclical | 0.12 | 0.75 | 0.03 | 1.30 |
| fast_grower | 0.06 | 0.63 | 0.31 | 2.18 |
| holding | 0.30 | 0.00 | 0.70 | 2.00 |
| income | 0.26 | 0.58 | 0.00 | 1.50 |
| insurer | 0.57 | 0.00 | 0.43 | 1.25 |
| loss_making | 0.00 | 0.62 | 0.00 | 0.62 |
| ordinary | 0.12 | 0.49 | 0.32 | 2.13 |
| pre_revenue | 0.00 | 0.00 | 0.00 | 0.00 |
| reit | 1.00 | 0.00 | 0.00 | 1.00 |

The discounted family counts little in CN (1% on average): its error passes only for the 50 largest non-financials (the
51st and smaller are too wide), so CN's targets rest on the market today and the own history. In Hong Kong and the US it
has a sixth to a fifth.

#### What moved: ln(value the rating reads after / before), medians by group (development)

| market | companies | median move | ln(value/price) before | after | 不评级 after |
|---|---|---|---|---|---|
| cn | 42 | 0.14 | -0.19 | 0.25 | 0.10 |
| hk | 41 | 0.02 | -0.03 | 0.15 | 0.15 |
| us | 49 | -0.02 | 0.20 | 0.08 | 0.20 |

| type | companies | median move | ln(value/price) before | after | 不评级 after |
|---|---|---|---|---|---|
| bank | 6 | -0.32 | 0.25 | 0.01 | 0.17 |
| broker | 2 | 0.00 | -0.24 | -0.12 | 0.50 |
| cyclical | 10 | -0.10 | 0.54 | 0.37 | 0.10 |
| fast_grower | 17 | 0.21 | 0.12 | 0.24 | 0.00 |
| holding | 1 | -0.61 | 0.90 | 0.29 | 0.00 |
| income | 6 | -0.03 | -0.16 | 0.27 | 0.17 |
| insurer | 4 | 0.00 | 0.31 | 0.10 | 0.00 |
| loss_making | 24 | 1.30 | -0.73 | 0.26 | 0.38 |
| ordinary | 55 | -0.00 | 0.08 | 0.13 | 0.07 |
| pre_revenue | 3 |  |  |  | 1.00 |
| reit | 1 | 0.00 | 0.50 | 0.50 | 0.00 |

| size | companies | median move | ln(value/price) before | after | 不评级 after |
|---|---|---|---|---|---|
| small | 43 | 0.02 | -0.04 | 0.18 | 0.26 |
| mid | 43 | 0.21 | -0.17 | 0.22 | 0.09 |
| large | 43 | -0.03 | 0.20 | 0.05 | 0.12 |

| margin third | companies | median move | ln(value/price) before | after | 不评级 after |
|---|---|---|---|---|---|
| low | 43 | 0.82 | -0.69 | 0.35 | 0.30 |
| mid | 43 | -0.03 | 0.22 | 0.07 | 0.07 |
| high | 43 | 0.00 | 0.20 | 0.19 | 0.09 |

Each group's move. Loss-makers and the lowest third of margins moved most (median +1.30 and +0.82 in logs): their DCFs
were near 0 (a value over price of 0.48 at the median before) and now count at their measured weight, if at all, beside
EV/Sales and the regression, which price them as the market does. Banks moved down (-0.32): their excess-return values
were above their price (+0.25 in logs at the median) and the own P/B and the regression, nearer it, now weigh most.
Cyclicals moved down (-0.10): dcf_normal counts little and the regression prices them on today's accounts. The control
holds in every group.

#### Coverage of today's price (in-sample: the ranges were measured on these companies)

| market | companies with a range | price carried a year inside it | median half-range | 90th pct half-range | median ln(target / price carried) |
|---|---|---|---|---|---|
| cn | 34 | 0.53 | 0.36 | 0.58 | 0.19 |
| hk | 30 | 0.73 | 0.41 | 0.70 | 0.09 |
| us | 34 | 0.71 | 0.35 | 0.57 | -0.01 |

Today's price carried a year at the cost of equity falls inside the combined range for 53% (CN), 73% (Hong Kong) and 71%
(US) of the development companies with a range (one family alone that would buy or sell has none, entry 41(c)): about the half a middle-half range should hold, a little more where the
families' ranges are averaged in levels (wider than needed when they disagree). It is in-sample: the ranges were measured
on these companies (the own history at past dates). The target sits above the carried price by a median of 19% in CN, 9%
in Hong Kong and -1% in the US (in logs): the groups' median errors (CN's own P/E of the 201st-and-smaller +0.17) are within
the limits and aren't taken out, and an average in levels is above one in logs. No rated range is over the 75% limit; the
median half-range is 0.35-0.41 of the value.

#### Slopes of ln(value / price) on size, growth and margin (development; `rules.slopes(("before41", "after41"))`)

| market | slope on | companies | n | before | rank corr. before | after | rank corr. after |
|---|---|---|---|---|---|---|---|
| cn | size | all | 33 | -0.51 | -0.19 | -0.12 | -0.11 |
| cn | size | over 0.1 both times | 30 | -0.07 | -0.11 | -0.07 | -0.03 |
| cn | growth | all | 33 | -0.25 | -0.34 | -0.06 | -0.25 |
| cn | growth | over 0.1 both times | 30 | -0.14 | -0.35 | -0.05 | -0.25 |
| cn | margin | all | 33 | 0.19 | 0.26 | -0.05 | -0.25 |
| cn | margin | over 0.1 both times | 30 | 0.11 | 0.18 | -0.06 | -0.33 |
| hk | size | all | 30 | 0.16 | 0.25 | -0.18 | 0.03 |
| hk | size | over 0.1 both times | 29 | 0.49 | 0.37 | -0.03 | 0.13 |
| hk | growth | all | 29 | -0.18 | -0.26 | -0.08 | -0.09 |
| hk | growth | over 0.1 both times | 28 | -0.21 | -0.27 | -0.10 | -0.09 |
| hk | margin | all | 30 | 0.14 | 0.43 | 0.06 | 0.13 |
| hk | margin | over 0.1 both times | 29 | 0.16 | 0.52 | 0.07 | 0.19 |
| us | size | all | 34 | -0.03 | 0.09 | -0.43 | -0.22 |
| us | size | over 0.1 both times | 32 | -0.65 | -0.03 | -0.54 | -0.25 |
| us | growth | all | 32 | 0.29 | -0.09 | -0.04 | -0.00 |
| us | growth | over 0.1 both times | 30 | -0.06 | -0.15 | -0.07 | -0.08 |
| us | margin | all | 34 | -0.01 | 0.12 | 0.03 | 0.17 |
| us | margin | over 0.1 both times | 32 | 0.23 | 0.16 | 0.13 | 0.11 |

(The companies with a value both times: one family alone now has none.) The margin tilt is gone in CN and nearly in
Hong Kong (0.19 and 0.14 per 10 points of margin before, -0.05 and 0.06 after): a DCF near 0 for thin margins set it. The
US's size tilt grew in rank (-0.03 to -0.25 among those over 0.1 of the price): its
50 largest have neither a discounted value nor the closest P/E counting (both biased there), so they rest on their own
history and the regression where it has a group. Stage 42 checks the tilt on the held-out companies.

#### Spot checks (not in the tables above)

| market | code | type | price | rating before | value before | rating after | target after | low | high | state | confidence | weights |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| cn | 688180 | loss_making | 26.66 | 持有 | 18.01 | 持有 | 21.53 | 11.13 | 36.21 | resolved | 低 | {"regression": 1.0} |
| cn | 002594 | fast_grower | 75.30 | 持有 | 99.06 | 持有 | 89.21 | 64.58 | 110.63 | resolved | 中 | {"dcf": 0.116, "pe_own": 0.631, "pe_peers": 0.149, "evs_peers": 0.008, "regression": 0.096} |
| cn | 000858 | income | 72.13 | 持有 | 105.18 | 持有 | 96.04 | 63.19 | 163.53 | resolved | 高 | {"dcf": 0.453, "regression": 0.547} |
| cn | 600036 | bank | 42.09 | 买入 | 58.43 | 不评级 |  |  |  | no_method |  | {} |
| cn | 600276 | ordinary | 48.78 | 卖出 | 32.19 | 持有 | 63.58 | 47.16 | 74.93 | resolved | 中 | {"dcf": 0.097, "pe_own": 0.673, "pe_peers": 0.152, "regression": 0.078} |
| cn | 600519 | ordinary | 1460.39 | 持有 | 1618.24 | 持有 | 1670.20 | 1219.67 | 1988.72 | resolved | 高 | {"dcf": 0.097, "pe_own": 0.673, "pe_peers": 0.23} |
| cn | 601088 | income | 49.57 | 持有 | 42.42 | 持有 | 42.42 | 24.97 | 67.87 | resolved | 低 | {"ddm": 1.0} |
| cn | 601318 | insurer | 56.42 | 持有 | 64.57 | 不评级 |  |  |  | no_method |  | {} |
| cn | 688235 | fast_grower | 296.17 | 卖出 | 177.11 | 卖出 | 152.78 | 101.50 | 228.68 | resolved | 中 | {"dcf": 0.297, "pe_peers": 0.465, "regression": 0.237} |
| cn | 688795 | loss_making | 318.71 | 卖出 | 66.66 | 持有 | 213.15 | 110.17 | 358.52 | resolved | 低 | {"regression": 1.0} |
| us | SNOW | loss_making | 276.29 | 卖出 | 48.29 | 不评级 |  |  |  | no_method |  | {} |
| us | AAPL | ordinary | 358.54 | 持有 | 307.83 | 持有 | 309.65 | 241.15 | 393.64 | resolved | 低 | {"pe_own": 1.0} |
| us | AMZN | ordinary | 254.12 | 卖出 | 178.45 | 持有 |  |  |  | one_family | 低 | {"pe_own": 1.0} |
| us | BABA | ordinary | 89.68 | 持有 | 86.26 | 持有 | 97.46 | 71.75 | 136.59 | resolved | 中 | {"dcf": 0.192, "pe_own": 0.438, "pe_peers": 0.37} |
| us | JPM | bank | 322.96 | 持有 | 365.69 | 持有 | 269.27 | 212.95 | 317.63 | unresolved | 低 | {"pb_own": 0.846, "excess_return": 0.154} |
| us | LLY | fast_grower | 1392.38 | 卖出 | 725.11 | 持有 | 2092.86 | 1629.92 | 2660.54 | resolved | 低 | {"pe_own": 1.0} |
| us | MU | cyclical | 646.95 | 买入 | 1184.95 | 不评级 |  |  |  | no_method |  | {} |
| us | NVDA | fast_grower | 150.49 | 持有 | 267.46 | 持有 |  |  |  | one_family | 低 | {"pe_own": 1.0} |
| us | NVO | fast_grower | 41.07 | 买入 | 110.30 | 买入 | 110.42 | 87.99 | 142.50 | resolved | 中 | {"dcf": 0.098, "pe_own": 0.524, "pe_peers": 0.278, "regression": 0.099} |
| us | O | reit | 60.51 | 买入 | 90.11 | 持有 | 90.11 | 58.62 | 170.89 | resolved | 低 | {"ddm": 1.0} |
| us | PLTR | fast_grower | 172.17 | 卖出 | 58.76 | 不评级 |  |  |  | no_method |  | {} |
| us | TSM | ordinary | 353.34 | 持有 | 479.52 | 持有 | 531.91 | 414.25 | 676.19 | resolved | 低 | {"pe_own": 1.0} |
| hk | 00700 | ordinary | 357.60 | 持有 | 370.07 | 持有 | 441.54 | 336.64 | 639.30 | resolved | 高 | {"dcf": 0.192, "pe_own": 0.438, "pe_peers": 0.37} |
| hk | 00823 | reit | 39.72 | 持有 | 47.93 | 不评级 |  |  |  | no_method |  | {} |
| hk | 01167 | pre_revenue | 3.94 | 不评级 |  | 不评级 |  |  |  |  |  | {} |
| hk | 01211 | fast_grower | 59.40 | 持有 | 70.01 | 持有 | 72.68 | 54.14 | 106.41 | resolved | 中 | {"dcf": 0.233, "pe_own": 0.347, "pe_peers": 0.378, "regression": 0.043} |
| hk | 02318 | insurer | 53.85 | 持有 | 56.95 | 持有 | 56.95 | 41.44 | 77.36 | resolved | 低 | {"excess_return": 1.0} |
| hk | 03968 | bank | 51.70 | 持有 | 52.97 | 持有 | 52.97 | 42.41 | 68.05 | resolved | 低 | {"excess_return": 1.0} |

The spot checks' moves:
- NVIDIA and Amazon 持有 with no target, Eli Lilly 持有 (2,093): the own P/E alone (their DCF and closest P/E aren't
  measured for the US's 50 largest; the regression's 1-10 group never passed). Their 5-year median P/E (65 for NVIDIA, 40
  for Amazon) was paid when the profit was a fraction of today's; on today's profit it gives 3.8, 2.2 and 1.5 times the
  price. For NVIDIA and Amazon that one method alone would buy (the table's margin reached, the price under its range), so
  no target is given (entry 41(c), found by the stage review); for Eli Lilly it would hold (its uncertainty is very
  high), so its target stands. Stage 42 checks whether this error grows
  with the profit's 5-year growth.
- Palantir 不评级 (was 卖出): 33 months of history, under the 36 the own history was measured with, and its group (11-50)
  passes none of the others. 600036 招商银行 (was 买入), 601318 中国平安, MU (was 买入), 00823 Link REIT and Snowflake
  (was 卖出) are 不评级 for no measured method in their groups.
- 688795 摩尔线程 卖出 → 持有 (213, 110-359, low): the regression alone (EV/Sales and the closest P/E aren't measured for
  CN loss-makers); the DCF (67) is shown, not counted.
- 600276 恒瑞医药 卖出 → 持有 (64 against 48.78, under the table's margin): its own P/E weighs 67% and the closest P/E
  15%; the DCF (32 before) counts 10%.
- 600519 贵州茅台 持有 (1,670, high confidence: all three families near the price). 00700 腾讯 持有 (442, high). 002594
  比亚迪 and 01211 持有, NVO 买入 (110 against 41: DCF, own P/E and closest P/E on the same side). O (Realty Income) 买入 →
  持有: the dividend model alone. JPM 持有 with the families on opposite sides.

### Faults found on the way, and the stage review

- The own P/E put a trailing multiple on next year's profit (NVIDIA 933 against a price of 150; entry 40's note): now on the
  trailing profit, as measured. It took a median of 12 months or the whole 10 years where the measurement took the last
  60 with 36 or more: now as measured (Palantir's 33 months at a P/E of 390 no longer count).
- A first taper on the trailing net margin for every P/E removed the forward P/E of Global Payments, Sony, Trimble and
  Vodafone (an operating profit, a net loss, a forward profit) and left them 不评级: each P/E now tapers on the profit it
  reads.
- Reports: page 1 said a DCF "counts in the target" at 0 weight; the closest companies' note printed the method's range in
  prices as multiples; the regression's note said it has no part in the target; the discounted family was called a DCF
  for banks; an unrated page had no methods and crashed on the street's line; 不评级 reasons were in English.
- The stage review (Sonnet) found that one family alone that would buy or sell still gave a target (NVIDIA 554 against
  157, Amazon 547 against 254): entry 41(c) says none when none can be supported, so it is now 持有 with no target (11
  development companies). Withholding it wherever a lone family's range misses the price was tried and dropped: a
  middle half leaves out half of all prices by construction, and 25 companies lost their target. It also found that the
  members' discounted error is measured on their first method above 0 (rating.main_of) while a researched company counts
  a DCF of 0; they differ only where the first method is worth 0, and none did on the bench. COVER and the per-P/E
  margin were written after the bench showed the faults above: structural, and nothing in them is set on returns.
- Not done: the regression isn't weighted by sales (stage 40's note: it reads high for companies with large sales); the
  own history's error against the profit's 5-year growth (NVIDIA, Amazon, Eli Lilly) is for stage 42 to check; the US's
  50 largest non-financials have neither the DCF nor the closest P/E counting, so most can get no 买入 or 卖出; SPREADS
  is pasted from stage41_spreads.md (the review found them identical); Bates and Granger (1969) wasn't read.


## 41. Stage 42: the held-out check (2026-12-02; backtest/heldout.py, backtest/bench.py)

The one run on the held-out companies and years (entry 42, V9). Nothing was rerun after a change made because of these
results; the analysis was written down before the run (the session's notes). The held-out set: the sample's held-out
companies none of whose lines is in development (bench.held_company), 62 (CN 21, HK 21, US 20); the past panel's
held-out rows: held-out companies at every June, and development companies at the Junes whose window ends after
2023-06-30. "Before" is stage 36's commit (dc0c61e, the method before stage 36) on the same frozen inputs, in its own
worktree; "after41" is stage 41's code (51381bb). Commands:

    uv run python -m backtest.bench values --heldout --label after41     # and in a dc0c61e worktree: --label before
    uv run python -m backtest.bench past --heldout --label after41       # likewise
    STOCKREPORT_DATA=$PWD/data/backtest/bench/frozen uv run python -m backtest.heldout members|families|values|growth|own_growth

Tables: data/backtest/bench/heldout/ (values_*.csv, past_*.csv.gz/.md, members.csv.gz, families.md, values.md,
growth.md, own_growth.md).

**Controls.** Stage 36's code on today's frozen root equals its saved values_before.csv on all 160 development rows and
every column, so the frozen inputs haven't moved under it. The held-out past panels of both codes are identical but for
the regression column (stage 40's). **A coding fault on the way:** `values --heldout` stopped at its company filter
(pandas no longer takes `&` between a Series and a list) before valuing any company, in both codes; fixed (bench.py
values_child), no method change, and the first run that valued anything is the one below.

**Not independent:** the margin-gap rates (stage 37), the comparable paths (stage 38), each market's ratio (stage 39),
the regression's fits and the closest companies' pools (stage 40) all read held-out companies as market facts. HK's
history is survivors only (nothing here measures that: HK's 买入 would be the most exposed). The held-out years share
the development years' Damodaran tables and today's industry labels. The IMF Outlook is October 2026's, the latest.

### (a) The held-out companies' values: before and after

ln(value / price): "before" is the rating's fair value (stage 36), "after41" the combined 12-month target; the
interval is a 90% bootstrap over companies. "inside": the price carried a year at the cost of equity (price x (1 + ke),
which reproduces stage 41's development 53%, 73% and 71% exactly) inside the combined range; "target_carried": median
ln(target / that price); "size_rank_corr": ln(value / price) against ln(market value).

| label | market | companies | error | valued | median | median_90% | q25 | q75 | median_abs | under_1/3 | over_3 | with_range | inside | inside_90% | target_carried | half_range | size_rank_corr |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| before | cn | 21 | 0 | 21 | 0.22 | -0.00..+0.57 | -0.16 | 0.63 | 0.57 | 0.10 | 0.05 | 0 |  |  |  |  | 0.30 |
| before | hk | 21 | 0 | 21 | 0.34 | +0.07..+0.52 | -0.34 | 1.12 | 0.53 | 0.05 | 0.29 | 0 |  |  |  |  | -0.14 |
| before | us | 20 | 0 | 20 | 0.12 | -0.46..+0.40 | -0.56 | 0.47 | 0.56 | 0.05 | 0.05 | 0 |  |  |  |  | -0.14 |
| after41 | cn | 21 | 0 | 19 | 0.15 | -0.02..+0.24 | -0.11 | 0.30 | 0.24 | 0.05 | 0.00 | 19 | 0.79 | +0.63..+0.95 | 0.08 | 0.38 | -0.07 |
| after41 | hk | 21 | 0 | 15 | 0.05 | -0.20..+0.20 | -0.22 | 0.23 | 0.24 | 0.00 | 0.00 | 15 | 0.80 | +0.60..+0.93 | -0.04 | 0.44 | -0.34 |
| after41 | us | 20 | 0 | 15 | 0.15 | -0.13..+0.52 | -0.14 | 0.56 | 0.25 | 0.00 | 0.07 | 15 | 0.47 | +0.27..+0.67 | 0.07 | 0.30 | -0.16 |

Ratings (after41), why each stands, confidence, and before (rows) against after41 (columns):

| market | 不评级 | 卖出 | 持有 |
|---|---|---|---|
| cn | 2 | 2 | 17 |
| hk | 5 | 0 | 16 |
| us | 3 | 1 | 16 |

| market | blocked | no_method | one_family | resolved | unresolved |
|---|---|---|---|---|---|
| cn | 0 | 2 | 0 | 18 | 1 |
| hk | 0 | 5 | 1 | 15 | 0 |
| us | 1 | 3 | 2 | 11 | 3 |

| market | none | 中 | 低 | 高 |
|---|---|---|---|---|
| cn | 2 | 2 | 9 | 8 |
| hk | 5 | 3 | 12 | 1 |
| us | 3 | 6 | 7 | 4 |

| market | before | 不评级 | 卖出 | 持有 |
|---|---|---|---|---|
| cn | 买入 | 1 | 0 | 3 |
| cn | 卖出 | 0 | 1 | 3 |
| cn | 持有 | 1 | 1 | 11 |
| hk | 买入 | 2 | 0 | 4 |
| hk | 卖出 | 1 | 0 | 4 |
| hk | 持有 | 2 | 0 | 8 |
| us | 买入 | 0 | 0 | 2 |
| us | 卖出 | 1 | 1 | 1 |
| us | 持有 | 2 | 0 | 13 |

- **Bias and error:** on the same 49 companies (the 13 不评级 after41 left out of both), the typical gap to the price
  fell from 0.46-0.54 in logs (before) to 0.24-0.25 (after41), and the share under a third or over three times the price
  from 7-40% to 0-7% (the table's before row has all 62: 0.53-0.57 and 5-29%). The gap measured here is to the price,
  which stage 41's ranges are built from, so this says the targets are closer to what the market pays, not that they
  are right. The median is +0.15 (CN, -0.02 to +0.24), +0.05 (HK) and +0.15 (US, -0.13 to +0.52): every interval takes
  in 0.
- **Coverage:** 79% (63-95%) in CN, 80% (60-93%) in HK and 47% (27-67%) in the US of the held-out companies with a range,
  against 53%, 73% and 71% in-sample. A middle-half range should hold about half; averaged in levels they are wider
  where families disagree. Only HK's interval takes in its in-sample figure: CN's ranges hold more on held-out
  companies than in-sample (wide, if anything), and the US's hold fewer (47% against 71%, its interval below the
  in-sample figure): the US ranges are narrower than their development coverage said, though about the half a
  middle-half range should hold.
- **Ratings:** no 买入 among the 62; 3 卖出 (688256 寒武纪, 300751 迈为股份, DDOG), each with two or more families valuing it
  below the price; 10 不评级 (no measured method: a CN broker and bank, four small HK companies and a loss-maker, a US
  loss-maker and two companies just above a profit of 0, below); one family alone that would buy or sell, so no target,
  3; families on opposite sides 4.
- **The US size tilt** (stage 39, 41): rank -0.16 (-0.56 to +0.28) on held-out companies, CN -0.07, HK -0.34: not
  confirmed and not ruled out with 15-19 companies.

### Each method against its constants (held-out members of each market)

The same measurement as backtest/combine.py and backtest/relative.py, the selection flipped to the held-out members
(about a third of each market): the discounted method and the closest companies' P/E and EV/Sales today; the own P/E
and P/B at the past panel's Junes (held-out companies at the Junes the constants were measured at, "same Junes", and
every company at 2023-25, "later Junes"); the regression today and at the Junes to 2023. For each group the live code
counts: held-out quartiles beside the constant's, the share of held-out errors inside the constant's middle half (half,
if the constant is right) and whether the group would pass stage 40's limits on the held-out side alone.

| method | market | form | group | when | held | rows | q25 | median | q75 | median_90% | c_q25 | c_median | c_q75 | c_n | inside | limits |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| discounted | cn | other | 1-50 | today | 12 | 12 | -1.33 | -0.31 | 0.47 | -1.28..+0.42 | -0.47 | -0.12 | 0.53 | 24 | 0.25 | biased |
| discounted | hk | other | 1-50 | today | 11 | 11 | -0.86 | -0.72 | -0.26 | -0.88..+0.13 | -0.61 | -0.12 | 0.25 | 30 | 0.09 | biased |
| discounted | hk | other | 51-200 | today | 29 | 29 | -0.33 | 0.18 | 0.45 | -0.24..+0.26 | -0.52 | 0.06 | 0.61 | 92 | 0.69 | yes |
| discounted | hk | financial | 1-50 | today | 10 | 10 | -0.21 | 0.03 | 0.23 | -0.25..+0.23 | -0.15 | -0.09 | 0.08 | 21 | 0.30 | yes |
| discounted | us | other | 201+ | today | 135 | 135 | -0.72 | -0.04 | 0.36 | -0.27..+0.10 | -0.64 | -0.03 | 0.43 | 271 | 0.52 | yes |
| discounted | us | other | 51-200 | today | 47 | 47 | -0.70 | -0.18 | 0.09 | -0.53..-0.03 | -0.39 | 0.01 | 0.51 | 95 | 0.47 | yes |
| discounted | us | financial | 1-50 | today | 19 | 19 | -0.12 | 0.09 | 0.17 | -0.04..+0.10 | -0.51 | 0.02 | 0.17 | 29 | 0.68 | yes |
| discounted | us | financial | 51-200 | today | 16 | 16 | 0.05 | 0.19 | 0.49 | +0.11..+0.39 | -0.12 | 0.09 | 0.34 | 29 | 0.56 | yes |
| evs_peers | cn | other | 1-50 | today | 11 | 11 | -0.86 | -0.28 | -0.07 | -0.88..-0.02 | -0.58 | -0.11 | 0.22 | 24 | 0.45 | biased |
| evs_peers | cn | other | 201+ | today | 122 | 122 | -0.27 | 0.01 | 0.36 | -0.04..+0.15 | -0.26 | 0.11 | 0.50 | 281 | 0.52 | yes |
| evs_peers | cn | other | 51-200 | today | 33 | 33 | -0.79 | -0.32 | 0.19 | -0.58..-0.18 | -0.43 | -0.18 | 0.25 | 85 | 0.39 | biased |
| evs_peers | hk | other | 51-200 | today | 28 | 28 | -0.43 | -0.17 | 0.39 | -0.33..+0.27 | -0.53 | 0.04 | 0.53 | 91 | 0.57 | yes |
| evs_peers | us | other | 201+ | today | 134 | 134 | -0.12 | 0.07 | 0.34 | -0.01..+0.18 | -0.25 | 0.08 | 0.43 | 269 | 0.64 | yes |
| evs_peers | us | other | 51-200 | today | 47 | 47 | -0.84 | -0.34 | 0.07 | -0.57..-0.17 | -0.55 | -0.16 | 0.25 | 93 | 0.47 | biased |
| pb_own | cn | other | 1-50 | later Junes | 37 | 82 | -0.03 | 0.20 | 0.43 | +0.10..+0.27 | -0.09 | 0.10 | 0.37 | 20 | 0.46 | yes |
| pb_own | cn | other | 1-50 | same Junes | 5 | 5 | -0.15 | -0.04 | 0.04 | -0.35..+0.10 | -0.09 | 0.10 | 0.37 | 20 | 0.60 | fewer than 10 |
| pb_own | cn | other | 201+ | later Junes | 417 | 869 | 0.06 | 0.24 | 0.49 | +0.22..+0.27 | 0.01 | 0.16 | 0.36 | 145 | 0.46 | biased |
| pb_own | cn | other | 201+ | same Junes | 76 | 76 | -0.00 | 0.20 | 0.40 | +0.17..+0.29 | 0.01 | 0.16 | 0.36 | 145 | 0.43 | yes |
| pb_own | cn | other | 51-200 | later Junes | 162 | 325 | -0.04 | 0.15 | 0.41 | +0.12..+0.18 | -0.33 | 0.00 | 0.25 | 58 | 0.53 | yes |
| pb_own | cn | other | 51-200 | same Junes | 28 | 28 | -0.12 | 0.05 | 0.23 | -0.03..+0.12 | -0.33 | 0.00 | 0.25 | 58 | 0.61 | yes |
| pb_own | cn | other | loss | later Junes | 87 | 123 | -0.09 | 0.13 | 0.42 | +0.06..+0.18 | -0.37 | -0.17 | 0.03 | 15 | 0.24 | yes |
| pb_own | cn | other | loss | same Junes | 12 | 12 | -0.36 | -0.00 | 0.35 | -0.32..+0.35 | -0.37 | -0.17 | 0.03 | 15 | 0.33 | yes |
| pb_own | hk | other | 1-50 | later Junes | 52 | 102 | -0.16 | 0.07 | 0.32 | +0.00..+0.16 | -0.17 | 0.22 | 0.39 | 32 | 0.59 | yes |
| pb_own | hk | other | 1-50 | same Junes | 10 | 18 | 0.09 | 0.15 | 0.32 | +0.11..+0.26 | -0.17 | 0.22 | 0.39 | 32 | 0.72 | yes |
| pb_own | hk | other | 51-200 | later Junes | 143 | 317 | -0.08 | 0.11 | 0.44 | +0.07..+0.16 | -0.08 | 0.22 | 0.46 | 105 | 0.50 | yes |
| pb_own | hk | other | 51-200 | same Junes | 45 | 105 | -0.10 | 0.12 | 0.36 | +0.05..+0.21 | -0.08 | 0.22 | 0.46 | 105 | 0.60 | yes |
| pb_own | hk | other | loss | later Junes | 50 | 72 | -0.15 | 0.19 | 0.64 | -0.01..+0.38 | -0.23 | 0.10 | 0.47 | 36 | 0.44 | yes |
| pb_own | hk | other | loss | same Junes | 10 | 15 | -0.25 | 0.07 | 0.41 | -0.17..+0.37 | -0.23 | 0.10 | 0.47 | 36 | 0.60 | yes |
| pb_own | us | other | 1-50 | later Junes | 51 | 120 | -0.29 | -0.05 | 0.13 | -0.09..-0.00 | -0.38 | -0.17 | -0.00 | 30 | 0.42 | yes |
| pb_own | us | other | 1-50 | same Junes | 13 | 32 | -0.28 | -0.07 | 0.09 | -0.20..+0.01 | -0.38 | -0.17 | -0.00 | 30 | 0.53 | yes |
| pb_own | us | other | 201+ | later Junes | 383 | 933 | -0.19 | 0.01 | 0.21 | -0.00..+0.03 | -0.19 | -0.00 | 0.19 | 181 | 0.48 | yes |
| pb_own | us | other | 201+ | same Junes | 95 | 211 | -0.17 | 0.04 | 0.21 | +0.01..+0.08 | -0.19 | -0.00 | 0.19 | 181 | 0.49 | yes |
| pb_own | us | other | 51-200 | later Junes | 156 | 338 | -0.23 | -0.06 | 0.09 | -0.08..-0.02 | -0.24 | -0.07 | 0.08 | 95 | 0.50 | yes |
| pb_own | us | other | 51-200 | same Junes | 39 | 81 | -0.24 | -0.08 | 0.11 | -0.14..-0.00 | -0.24 | -0.07 | 0.08 | 95 | 0.44 | yes |
| pb_own | us | other | loss | later Junes | 73 | 95 | -0.30 | -0.03 | 0.21 | -0.10..+0.02 | -0.24 | -0.01 | 0.14 | 31 | 0.37 | yes |
| pb_own | us | other | loss | same Junes | 24 | 36 | -0.41 | -0.03 | 0.31 | -0.22..+0.10 | -0.24 | -0.01 | 0.14 | 31 | 0.31 | yes |
| pb_own | us | financial | 1-50 | later Junes | 48 | 126 | -0.19 | -0.10 | 0.02 | -0.12..-0.06 | -0.05 | 0.04 | 0.24 | 24 | 0.35 | yes |
| pb_own | us | financial | 1-50 | same Junes | 18 | 45 | -0.02 | 0.10 | 0.22 | +0.07..+0.15 | -0.05 | 0.04 | 0.24 | 24 | 0.56 | yes |
| pb_own | us | financial | 51-200 | later Junes | 33 | 80 | -0.12 | -0.02 | 0.10 | -0.05..+0.01 | -0.07 | 0.12 | 0.22 | 20 | 0.51 | yes |
| pb_own | us | financial | 51-200 | same Junes | 2 | 6 | -0.15 | -0.07 | 0.07 | -0.25..+0.19 | -0.07 | 0.12 | 0.22 | 20 | 0.33 | fewer than 10 |
| pe_own | cn | other | 1-50 | later Junes | 35 | 80 | -0.07 | 0.22 | 0.53 | +0.08..+0.34 | -0.10 | 0.04 | 0.28 | 20 | 0.31 | yes |
| pe_own | cn | other | 1-50 | same Junes | 5 | 5 | -0.11 | -0.11 | -0.05 | -0.39..+0.03 | -0.10 | 0.04 | 0.28 | 20 | 0.40 | fewer than 10 |
| pe_own | cn | other | 201+ | later Junes | 400 | 836 | -0.14 | 0.12 | 0.42 | +0.09..+0.15 | -0.06 | 0.17 | 0.37 | 135 | 0.40 | yes |
| pe_own | cn | other | 201+ | same Junes | 69 | 69 | -0.01 | 0.16 | 0.36 | +0.09..+0.24 | -0.06 | 0.17 | 0.37 | 135 | 0.55 | yes |
| pe_own | cn | other | 51-200 | later Junes | 153 | 310 | -0.18 | 0.05 | 0.28 | +0.00..+0.08 | -0.22 | -0.01 | 0.27 | 52 | 0.52 | yes |
| pe_own | cn | other | 51-200 | same Junes | 27 | 27 | -0.03 | 0.26 | 0.44 | +0.05..+0.38 | -0.22 | -0.01 | 0.27 | 52 | 0.48 | biased |
| pe_own | hk | other | 1-50 | later Junes | 48 | 95 | -0.19 | 0.03 | 0.35 | -0.04..+0.12 | -0.19 | 0.10 | 0.38 | 31 | 0.52 | yes |
| pe_own | hk | other | 1-50 | same Junes | 9 | 17 | -0.26 | -0.07 | 0.34 | -0.20..+0.07 | -0.19 | 0.10 | 0.38 | 31 | 0.41 | fewer than 10 |
| pe_own | hk | other | 51-200 | later Junes | 132 | 297 | -0.17 | 0.03 | 0.33 | +0.00..+0.07 | -0.22 | 0.12 | 0.50 | 101 | 0.64 | yes |
| pe_own | hk | other | 51-200 | same Junes | 43 | 101 | -0.11 | 0.13 | 0.37 | +0.05..+0.25 | -0.22 | 0.12 | 0.50 | 101 | 0.65 | yes |
| pe_own | us | other | 1-50 | later Junes | 49 | 117 | -0.21 | -0.00 | 0.26 | -0.06..+0.03 | -0.24 | 0.04 | 0.25 | 29 | 0.50 | yes |
| pe_own | us | other | 1-50 | same Junes | 13 | 32 | -0.25 | -0.08 | 0.13 | -0.16..+0.04 | -0.24 | 0.04 | 0.25 | 29 | 0.59 | yes |
| pe_own | us | other | 201+ | later Junes | 371 | 897 | -0.21 | -0.01 | 0.19 | -0.03..-0.00 | -0.28 | 0.04 | 0.27 | 166 | 0.59 | yes |
| pe_own | us | other | 201+ | same Junes | 85 | 193 | -0.11 | 0.07 | 0.33 | +0.02..+0.13 | -0.28 | 0.04 | 0.27 | 166 | 0.55 | yes |
| pe_own | us | other | 51-200 | later Junes | 157 | 344 | -0.18 | -0.03 | 0.12 | -0.05..-0.01 | -0.20 | -0.02 | 0.19 | 86 | 0.57 | yes |
| pe_own | us | other | 51-200 | same Junes | 37 | 77 | -0.23 | -0.06 | 0.16 | -0.11..+0.00 | -0.20 | -0.02 | 0.19 | 86 | 0.48 | yes |
| pe_own | us | financial | 1-50 | later Junes | 48 | 126 | -0.22 | -0.08 | 0.08 | -0.12..-0.04 | -0.03 | 0.17 | 0.34 | 23 | 0.33 | yes |
| pe_own | us | financial | 1-50 | same Junes | 18 | 45 | 0.04 | 0.24 | 0.41 | +0.15..+0.32 | -0.03 | 0.17 | 0.34 | 23 | 0.49 | biased |
| pe_peers | cn | other | 1-50 | today | 12 | 12 | -0.50 | -0.18 | 0.13 | -0.40..+0.11 | -0.29 | 0.02 | 0.36 | 24 | 0.33 | yes |
| pe_peers | cn | other | 201+ | today | 117 | 117 | -0.31 | 0.04 | 0.30 | -0.05..+0.10 | -0.34 | 0.03 | 0.27 | 271 | 0.50 | yes |
| pe_peers | cn | other | 51-200 | today | 33 | 33 | -0.39 | -0.07 | 0.11 | -0.30..+0.04 | -0.29 | 0.02 | 0.19 | 83 | 0.39 | yes |
| pe_peers | hk | other | 1-50 | today | 10 | 10 | -0.70 | -0.57 | -0.45 | -0.70..-0.45 | -0.50 | -0.11 | 0.12 | 26 | 0.40 | biased |
| pe_peers | hk | other | 201+ | today | 34 | 34 | 0.03 | 0.21 | 0.53 | +0.12..+0.35 | -0.34 | 0.02 | 0.32 | 66 | 0.50 | yes |
| pe_peers | hk | other | 51-200 | today | 28 | 28 | -0.22 | -0.03 | 0.29 | -0.12..+0.14 | -0.34 | -0.06 | 0.24 | 87 | 0.46 | yes |
| pe_peers | us | other | 201+ | today | 132 | 132 | -0.21 | 0.04 | 0.24 | -0.03..+0.12 | -0.16 | 0.05 | 0.36 | 270 | 0.58 | yes |
| pe_peers | us | other | 51-200 | today | 47 | 47 | -0.46 | -0.23 | 0.02 | -0.27..-0.09 | -0.28 | -0.08 | 0.18 | 93 | 0.45 | biased |
| pe_peers | us | other | loss | today | 2 | 2 | -0.38 | -0.09 | 0.20 |  | -0.44 | -0.09 | 0.23 | 11 | 0.00 | fewer than 10 |
| regression | cn | other | 11-50 | same Junes | 18 | 36 | -0.46 | 0.02 | 0.41 | -0.17..+0.26 | -0.59 | -0.15 | 0.32 | 48 | 0.44 | yes |
| regression | cn | other | 11-50 | today | 9 | 9 | -0.64 | 0.03 | 0.11 | -0.64..+0.11 | -0.59 | -0.15 | 0.32 | 48 | 0.44 | fewer than 10 |
| regression | cn | other | 201+ | same Junes | 327 | 817 | -0.35 | 0.08 | 0.44 | +0.03..+0.11 | -0.36 | 0.06 | 0.43 | 745 | 0.50 | yes |
| regression | cn | other | 201+ | today | 137 | 137 | -0.32 | 0.12 | 0.42 | -0.03..+0.21 | -0.36 | 0.06 | 0.43 | 745 | 0.51 | yes |
| regression | cn | other | 51-200 | same Junes | 88 | 207 | -0.50 | -0.15 | 0.29 | -0.21..-0.06 | -0.48 | -0.07 | 0.37 | 213 | 0.53 | yes |
| regression | cn | other | 51-200 | today | 36 | 36 | -0.54 | -0.08 | 0.21 | -0.39..+0.10 | -0.48 | -0.07 | 0.37 | 213 | 0.50 | yes |
| regression | cn | other | loss | same Junes | 54 | 76 | -0.49 | 0.10 | 0.48 | -0.10..+0.25 | -0.52 | 0.10 | 0.66 | 125 | 0.61 | yes |
| regression | cn | other | loss | today | 25 | 25 | -0.67 | -0.04 | 0.39 | -0.49..+0.24 | -0.52 | 0.10 | 0.66 | 125 | 0.64 | yes |
| regression | cn | financial | 11-50 | same Junes | 15 | 43 | -0.10 | 0.14 | 0.64 | +0.06..+0.34 | -0.29 | 0.02 | 0.18 | 42 | 0.40 | yes |
| regression | cn | financial | 11-50 | today | 11 | 11 | 0.15 | 0.47 | 0.62 | +0.18..+0.65 | -0.29 | 0.02 | 0.18 | 42 | 0.18 | biased |
| regression | hk | other | 51-200 | same Junes | 57 | 221 | -0.40 | -0.02 | 0.37 | -0.08..+0.04 | -0.45 | -0.03 | 0.49 | 194 | 0.58 | yes |
| regression | hk | other | 51-200 | today | 29 | 29 | -0.20 | 0.19 | 0.44 | -0.03..+0.34 | -0.45 | -0.03 | 0.49 | 194 | 0.62 | yes |
| regression | hk | other | loss | same Junes | 20 | 34 | -1.13 | -0.01 | 0.63 | -0.49..+0.39 | -0.63 | 0.12 | 0.75 | 113 | 0.44 | too wide |
| regression | hk | other | loss | today | 14 | 14 | -0.45 | -0.26 | 0.84 | -0.44..+0.78 | -0.63 | 0.12 | 0.75 | 113 | 0.50 | biased |
| regression | us | other | 201+ | same Junes | 131 | 514 | -0.37 | 0.02 | 0.39 | -0.02..+0.06 | -0.30 | 0.07 | 0.52 | 386 | 0.53 | yes |
| regression | us | other | 201+ | today | 134 | 134 | -0.36 | -0.02 | 0.25 | -0.07..+0.05 | -0.30 | 0.07 | 0.52 | 386 | 0.63 | yes |
| regression | us | other | 51-200 | same Junes | 76 | 241 | -0.39 | -0.08 | 0.20 | -0.16..-0.02 | -0.45 | -0.04 | 0.32 | 219 | 0.59 | yes |
| regression | us | other | 51-200 | today | 47 | 47 | -0.55 | -0.18 | 0.12 | -0.36..-0.02 | -0.45 | -0.04 | 0.32 | 219 | 0.53 | yes |
| regression | us | financial | 11-50 | same Junes | 19 | 86 | -0.07 | 0.14 | 0.34 | +0.08..+0.20 | -0.27 | 0.04 | 0.31 | 51 | 0.57 | yes |
| regression | us | financial | 11-50 | today | 15 | 15 | -0.20 | 0.09 | 0.23 | -0.19..+0.22 | -0.27 | 0.04 | 0.31 | 51 | 0.73 | yes |
| regression | us | financial | 51-200 | same Junes | 8 | 18 | -0.44 | -0.25 | 0.27 | -0.39..+0.01 | -0.34 | 0.01 | 0.30 | 47 | 0.28 | fewer than 10 |
| regression | us | financial | 51-200 | today | 17 | 17 | -0.05 | 0.22 | 0.35 | +0.10..+0.33 | -0.34 | 0.01 | 0.30 | 47 | 0.53 | yes |

Every counting group together (rows inside the constant's middle half):

| method | market | when | rows | inside |
|---|---|---|---|---|
| discounted | cn | today | 12 | 0.25 |
| discounted | hk | today | 50 | 0.48 |
| discounted | us | today | 217 | 0.53 |
| evs_peers | cn | today | 166 | 0.49 |
| evs_peers | hk | today | 28 | 0.57 |
| evs_peers | us | today | 181 | 0.60 |
| pb_own | cn | later Junes | 1399 | 0.45 |
| pb_own | cn | same Junes | 121 | 0.47 |
| pb_own | hk | later Junes | 491 | 0.51 |
| pb_own | hk | same Junes | 138 | 0.62 |
| pb_own | us | later Junes | 1692 | 0.47 |
| pb_own | us | same Junes | 411 | 0.47 |
| pe_own | cn | later Junes | 1226 | 0.42 |
| pe_own | cn | same Junes | 101 | 0.52 |
| pe_own | hk | later Junes | 392 | 0.61 |
| pe_own | hk | same Junes | 118 | 0.62 |
| pe_own | us | later Junes | 1484 | 0.56 |
| pe_own | us | same Junes | 347 | 0.53 |
| pe_peers | cn | today | 162 | 0.46 |
| pe_peers | hk | today | 72 | 0.47 |
| pe_peers | us | today | 181 | 0.54 |
| regression | cn | same Junes | 1179 | 0.50 |
| regression | cn | today | 218 | 0.50 |
| regression | hk | same Junes | 255 | 0.56 |
| regression | hk | today | 43 | 0.58 |
| regression | us | same Junes | 859 | 0.55 |
| regression | us | today | 213 | 0.61 |

- **The constants hold out in the large groups.** Every counting group of a method and market together, 42-62% of
  held-out errors fall inside the constants' middle halves (half expected), but for CN's discounted method (12 companies,
  25%): the closest P/E 46-54%, the regression 50-61%, the own P/E 42-62%, the
  own P/B 45-62%.
- **Misses** (the held-out median's interval excludes the constant's median, or the group fails a limit; every such
  row is marked in the table's last column): the
  discounted method's 50 largest in CN (12 companies, 25% inside) and HK (11, 9% inside; a median of -0.72 against
  -0.12: CLP, 00002, rests on it alone); the market family's 51st-200th, CN's EV/Sales (-0.32 against -0.18) and the
  US's EV/Sales and P/E (-0.34 and -0.23 against -0.16 and -0.08: held-out mid-sized US companies priced below what
  their ten closest imply); CN financials' regression today (+0.47, 11 companies); CN's own P/B for the 201st and
  smaller at the later Junes (+0.24: over the 1.25 limit, drifting with time); also HK's closest P/E for the 50 largest
  (-0.57 against -0.11, 10 companies), CN's EV/Sales for the 50 largest (-0.28, 11), CN's own P/E for the 51st-200th at
  the same Junes (+0.26, 27), the US financials' own P/E at the same Junes (+0.24, 18) and HK loss-makers' regression
  (too wide at the past Junes, biased today, 14-20 companies). Entry 42: the groups aren't changed on
  held-out results; these stand as the known limits of the current constants.
- **The discounted method by size (every group):** the US's 50 largest non-financials are at 1.01-1.12 of their price
  among the 10 held out (0.73 on development: stage 39's size tilt isn't confirmed); HK's 50 largest at 0.46-0.51
  (confirmed, larger) and its 201st and smaller at 1.69 (0.78 on development). Small groups move a lot between halves of
  a market.
- **The regression by sales** (stage 40's note): companies large by sales read high in every market on held-out
  companies too (by sales, CN's 11th-200th 1.28-1.46 of the price, HK's 11th-50th 1.39, the US's 10 largest 1.97 at the
  past Junes); by growth fifth no pattern; US loss-makers today 1.81 (10 companies).

### The past: the link with later returns (held-out companies and years)

`past --heldout` (after41; before is the same but without the regression). 12-month rows have 7-9 dates, 36-month rows
5-7; the 90% intervals resample whole years.

#### CN: 7 dates (2019, 2020, 2021, 2022, 2023, 2024, 2025), 1213 companies

| horizon | method | dates | names/date | rank_corr | rank_corr_90% | cheap_minus_dear | cheap_minus_dear_90% | cheap_median | dear_median | cheap_mean | dear_mean | in_range | in_range_90% |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 12m | ep | 7 | 462.571 | 0.069 | +0.001..+0.135 | 0.004 | -0.062..+0.066 | -0.027 | -0.098 | -0.002 | -0.006 |  |  |
| 12m | bp | 7 | 462.571 | 0.114 | +0.050..+0.176 | 0.025 | -0.033..+0.079 | -0.025 | -0.094 | 0.008 | -0.017 |  |  |
| 12m | sp | 7 | 422.143 | 0.061 | +0.003..+0.126 | 0.007 | -0.045..+0.061 | -0.040 | -0.089 | 0.000 | -0.007 |  |  |
| 12m | regression | 7 | 458.286 | 0.061 | -0.022..+0.145 | 0.006 | -0.062..+0.072 | -0.032 | -0.085 | -0.004 | -0.010 |  |  |
| 12m | pe_peers | 7 | 425.000 | 0.040 | -0.029..+0.108 | -0.011 | -0.082..+0.058 | -0.046 | -0.074 | -0.014 | -0.003 |  |  |
| 12m | pb_peers | 7 | 462.000 | 0.075 | +0.006..+0.143 | 0.013 | -0.053..+0.072 | -0.044 | -0.089 | -0.000 | -0.013 |  |  |
| 12m | ps_peers | 7 | 422.143 | 0.034 | -0.020..+0.089 | 0.010 | -0.046..+0.060 | -0.052 | -0.095 | 0.008 | -0.002 |  |  |
| 12m | peers_combined | 7 | 462.571 | 0.057 | -0.017..+0.129 | 0.009 | -0.063..+0.071 | -0.038 | -0.083 | 0.002 | -0.007 |  |  |
| 12m | pe_own | 4 | 377.500 | -0.017 | -0.062..+0.026 | -0.025 | -0.059..+0.019 | -0.034 | -0.028 | 0.019 | 0.044 | 0.340 | +0.314..+0.363 |
| 12m | pb_own | 4 | 428.500 | -0.021 | -0.133..+0.076 | -0.046 | -0.144..+0.049 | -0.046 | -0.017 | 0.010 | 0.057 | 0.289 | +0.263..+0.312 |
| 36m | ep | 5 | 549.400 | 0.156 |  | 0.147 |  | -0.032 | -0.191 | 0.055 | -0.091 |  |  |
| 36m | bp | 5 | 549.400 | 0.224 |  | 0.156 |  | -0.023 | -0.238 | 0.043 | -0.113 |  |  |
| 36m | sp | 5 | 502.600 | 0.158 |  | 0.130 |  | -0.043 | -0.200 | 0.045 | -0.085 |  |  |
| 36m | regression | 5 | 542.400 | 0.178 |  | 0.151 |  | -0.036 | -0.169 | 0.056 | -0.095 |  |  |
| 36m | pe_peers | 5 | 514.600 | 0.152 |  | 0.121 |  | -0.065 | -0.183 | 0.034 | -0.087 |  |  |
| 36m | pb_peers | 5 | 548.800 | 0.186 |  | 0.143 |  | -0.035 | -0.209 | 0.048 | -0.096 |  |  |
| 36m | ps_peers | 5 | 502.600 | 0.112 |  | 0.087 |  | -0.059 | -0.160 | 0.048 | -0.039 |  |  |
| 36m | peers_combined | 5 | 549.400 | 0.160 |  | 0.131 |  | -0.018 | -0.160 | 0.071 | -0.060 |  |  |
| 36m | pe_own | 2 | 396.000 | 0.041 |  | 0.139 |  | -0.042 | -0.088 | 0.127 | -0.012 |  |  |
| 36m | pb_own | 2 | 452.500 | -0.069 |  | -0.082 |  | -0.099 | -0.029 | 0.046 | 0.128 |  |  |

#### US: 8 dates (2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025), 820 companies

| horizon | method | dates | names/date | rank_corr | rank_corr_90% | cheap_minus_dear | cheap_minus_dear_90% | cheap_median | dear_median | cheap_mean | dear_mean | in_range | in_range_90% |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 12m | ep | 8 | 399.750 | 0.033 | -0.047..+0.107 | -0.010 | -0.054..+0.034 | -0.015 | -0.061 | 0.006 | 0.016 |  |  |
| 12m | bp | 8 | 399.750 | 0.046 | -0.055..+0.148 | 0.043 | -0.048..+0.147 | -0.013 | -0.059 | 0.026 | -0.017 |  |  |
| 12m | sp | 8 | 353.875 | 0.059 | -0.075..+0.175 | 0.078 | -0.034..+0.190 | -0.007 | -0.073 | 0.042 | -0.036 |  |  |
| 12m | regression | 8 | 378.750 | 0.073 | -0.051..+0.189 | 0.071 | -0.031..+0.175 | -0.000 | -0.075 | 0.047 | -0.024 |  |  |
| 12m | pe_peers | 8 | 365.250 | 0.043 | -0.048..+0.124 | 0.044 | -0.012..+0.095 | -0.024 | -0.058 | 0.009 | -0.035 |  |  |
| 12m | pb_peers | 8 | 388.375 | 0.024 | -0.071..+0.121 | 0.032 | -0.055..+0.134 | -0.012 | -0.061 | 0.020 | -0.012 |  |  |
| 12m | ps_peers | 8 | 353.875 | 0.044 | -0.079..+0.147 | 0.038 | -0.046..+0.111 | -0.027 | -0.071 | 0.024 | -0.014 |  |  |
| 12m | peers_combined | 8 | 399.750 | 0.055 | -0.058..+0.155 | 0.055 | -0.045..+0.156 | -0.009 | -0.063 | 0.040 | -0.015 |  |  |
| 12m | pe_own | 6 | 336.667 | 0.045 | -0.053..+0.165 | -0.011 | -0.094..+0.069 | -0.042 | -0.044 | -0.023 | -0.012 | 0.360 | +0.296..+0.419 |
| 12m | pb_own | 6 | 369.500 | 0.069 | -0.059..+0.204 | 0.057 | -0.074..+0.199 | -0.011 | -0.042 | 0.060 | 0.003 | 0.285 | +0.241..+0.331 |
| 36m | ep | 6 | 427.833 | 0.022 | -0.024..+0.102 | -0.081 | -0.084..+0.015 | -0.114 | -0.144 | 0.014 | 0.095 |  |  |
| 36m | bp | 6 | 427.833 | 0.121 | +0.089..+0.177 | 0.199 | +0.190..+0.319 | -0.085 | -0.255 | 0.109 | -0.090 |  |  |
| 36m | sp | 6 | 379.500 | 0.087 | +0.014..+0.193 | 0.338 | +0.155..+0.521 | -0.049 | -0.226 | 0.209 | -0.128 |  |  |
| 36m | regression | 6 | 407.333 | 0.126 | +0.096..+0.211 | 0.268 | +0.201..+0.416 | -0.078 | -0.289 | 0.155 | -0.113 |  |  |
| 36m | pe_peers | 6 | 384.833 | 0.058 | +0.026..+0.127 | 0.111 | +0.081..+0.205 | -0.106 | -0.229 | 0.038 | -0.074 |  |  |
| 36m | pb_peers | 6 | 416.667 | 0.096 | +0.058..+0.157 | 0.233 | +0.152..+0.388 | -0.095 | -0.247 | 0.102 | -0.130 |  |  |
| 36m | ps_peers | 6 | 379.500 | 0.108 | +0.046..+0.191 | 0.262 | +0.150..+0.374 | -0.090 | -0.262 | 0.169 | -0.093 |  |  |
| 36m | peers_combined | 6 | 427.833 | 0.114 | +0.060..+0.194 | 0.289 | +0.213..+0.413 | -0.044 | -0.251 | 0.180 | -0.109 |  |  |
| 36m | pe_own | 4 | 362.250 | 0.010 |  | -0.028 |  | -0.207 | -0.249 | -0.087 | -0.058 |  |  |
| 36m | pb_own | 4 | 406.250 | 0.082 |  | 0.110 |  | -0.198 | -0.276 | 0.043 | -0.067 |  |  |

#### HK: 9 dates (2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025), 487 companies

| horizon | method | dates | names/date | rank_corr | rank_corr_90% | cheap_minus_dear | cheap_minus_dear_90% | cheap_median | dear_median | cheap_mean | dear_mean | in_range | in_range_90% |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 12m | ep | 9 | 173.556 | 0.014 | -0.054..+0.085 | -0.040 | -0.099..+0.024 | -0.028 | -0.047 | -0.016 | 0.024 |  |  |
| 12m | bp | 9 | 173.556 | 0.063 | -0.025..+0.144 | -0.019 | -0.103..+0.059 | -0.034 | -0.065 | -0.011 | 0.008 |  |  |
| 12m | sp | 9 | 147.333 | 0.041 | -0.025..+0.108 | 0.014 | -0.061..+0.084 | -0.040 | -0.059 | -0.011 | -0.025 |  |  |
| 12m | regression | 9 | 170.778 | 0.006 | -0.061..+0.064 | -0.008 | -0.062..+0.039 | -0.038 | -0.035 | -0.001 | 0.007 |  |  |
| 12m | pe_peers | 9 | 155.556 | -0.034 | -0.109..+0.037 | -0.047 | -0.096..+0.003 | -0.052 | -0.024 | -0.012 | 0.035 |  |  |
| 12m | pb_peers | 9 | 171.778 | 0.028 | -0.064..+0.110 | 0.017 | -0.042..+0.070 | -0.043 | -0.076 | 0.005 | -0.012 |  |  |
| 12m | ps_peers | 9 | 147.333 | 0.002 | -0.067..+0.066 | -0.038 | -0.102..+0.020 | -0.064 | -0.033 | -0.031 | 0.006 |  |  |
| 12m | peers_combined | 9 | 173.556 | -0.004 | -0.097..+0.080 | -0.031 | -0.097..+0.036 | -0.047 | -0.036 | -0.014 | 0.016 |  |  |
| 12m | pe_own | 6 | 147.167 | -0.018 | -0.070..+0.032 | -0.061 | -0.104..-0.024 | -0.041 | -0.040 | -0.032 | 0.029 | 0.300 | +0.264..+0.331 |
| 12m | pb_own | 6 | 170.667 | -0.056 | -0.156..+0.044 | -0.032 | -0.094..+0.037 | -0.052 | -0.028 | -0.032 | 0.000 | 0.273 | +0.245..+0.301 |
| 36m | ep | 7 | 197.000 | 0.080 | -0.020..+0.176 | -0.011 | -0.198..+0.160 | -0.101 | -0.192 | 0.007 | 0.018 |  |  |
| 36m | bp | 7 | 197.000 | 0.152 | +0.049..+0.278 | 0.014 | -0.210..+0.251 | -0.047 | -0.207 | 0.058 | 0.044 |  |  |
| 36m | sp | 7 | 167.143 | 0.087 | -0.003..+0.192 | 0.104 | +0.000..+0.233 | -0.177 | -0.252 | 0.021 | -0.082 |  |  |
| 36m | regression | 7 | 193.429 | 0.110 | -0.016..+0.261 | 0.078 | -0.076..+0.250 | -0.053 | -0.175 | 0.071 | -0.006 |  |  |
| 36m | pe_peers | 7 | 172.857 | 0.067 | -0.077..+0.209 | 0.022 | -0.157..+0.205 | -0.108 | -0.155 | 0.051 | 0.029 |  |  |
| 36m | pb_peers | 7 | 195.286 | 0.126 | -0.009..+0.302 | 0.076 | -0.125..+0.324 | -0.096 | -0.255 | 0.059 | -0.016 |  |  |
| 36m | ps_peers | 7 | 167.143 | 0.078 | -0.008..+0.209 | -0.016 | -0.203..+0.214 | -0.171 | -0.209 | -0.022 | -0.006 |  |  |
| 36m | peers_combined | 7 | 197.000 | 0.105 | -0.026..+0.274 | 0.080 | -0.102..+0.306 | -0.085 | -0.183 | 0.031 | -0.049 |  |  |
| 36m | pe_own | 4 | 187.250 | 0.099 |  | 0.090 |  | -0.068 | -0.129 | 0.062 | -0.027 |  |  |
| 36m | pb_own | 4 | 217.000 | 0.035 |  | 0.007 |  | -0.159 | -0.150 | -0.026 | -0.033 |  |  |

- **No method's 12-month link holds out.** The US's own P/E and P/B, the only ones above 0 on development (+0.14 and
  +0.15, on 3 dates), are +0.05 (-0.05 to +0.17) and +0.07 (-0.06 to +0.20); Hong Kong's own P/E goes the wrong way
  (cheapest third less dearest -6.1%, -10.4% to -2.4%). CN's B/P (+0.11, +0.05 to +0.18) and E/P (+0.07, +0.00 to
  +0.14), the simple measures, are the only 12-month links with intervals above 0. Over 36 months the US's B/P, S/P,
  regression and peers have positive intervals (no 36-month interval exists on development to compare).
- **The combined value can't be tested in the past:** its discounted methods and the closest companies' forward
  multiples need dated forecasts, which start in 2026; so the report can't say that its targets have predicted returns.
- **The own multiples' quartiles** held 27-36% of the prices a year on (half for a stable multiple), as on development.

### The own history and the profit's growth (entry 42's check; a method fault)

The own P/E's error (ln of its value over the price, what combine.SPREADS measures) against the profit's growth over
the years before (60 months where the snapshots have it, else 48 or 36; CN's start in 2019), with the median error in
the slowest, middle and fastest fifth of growth, and whether later 12-month excess returns follow the error:

| rows | method | market | n | Junes | rank corr (growth, error) | error, fifth 1 | error, fifth 3 | error, fifth 5 | growth, fifth 1 | growth, fifth 5 | excess 12m, fifth 5 | rank corr (error, excess), fifth 5 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| development | pe_own | cn | 245 | 2022 | 0.55 | -0.13 | 0.12 | 0.51 | -0.13 | 0.57 | -0.05 | 0.12 |
| development | pe_own | hk | 441 | 2020, 2021, 2022 | 0.49 | -0.32 | 0.24 | 0.47 | -0.12 | 0.37 | -0.09 | -0.01 |
| development | pe_own | us | 618 | 2020, 2021, 2022 | 0.49 | -0.34 | 0.03 | 0.28 | -0.08 | 0.34 | -0.02 | 0.28 |
| development | pb_own | cn | 279 | 2022 | 0.09 | 0.09 | 0.14 | 0.29 | -0.02 | 0.23 | -0.10 | 0.09 |
| development | pb_own | hk | 520 | 2020, 2021, 2022 | 0.10 | 0.16 | 0.30 | 0.31 | -0.00 | 0.24 | -0.12 | -0.12 |
| development | pb_own | us | 694 | 2020, 2021, 2022 | 0.21 | -0.11 | -0.00 | 0.08 | -0.02 | 0.20 | -0.06 | 0.19 |
| held out | pe_own | cn | 1256 | 2022, 2023, 2024, 2025 | 0.62 | -0.36 | 0.10 | 0.46 | -0.11 | 0.39 | -0.03 | 0.05 |
| held out | pe_own | hk | 757 | 2020, 2021, 2022, 2023, 2024, 2025 | 0.51 | -0.33 | 0.07 | 0.38 | -0.18 | 0.31 | -0.05 | -0.03 |
| held out | pe_own | us | 1617 | 2020, 2021, 2022, 2023, 2024, 2025 | 0.40 | -0.25 | 0.01 | 0.13 | -0.08 | 0.32 | -0.05 | -0.11 |
| held out | pb_own | cn | 1463 | 2022, 2023, 2024, 2025 | 0.34 | 0.06 | 0.14 | 0.45 | -0.03 | 0.19 | -0.04 | -0.09 |
| held out | pb_own | hk | 885 | 2020, 2021, 2022, 2023, 2024, 2025 | 0.30 | 0.04 | 0.15 | 0.39 | -0.02 | 0.20 | -0.08 | -0.06 |
| held out | pb_own | us | 1810 | 2020, 2021, 2022, 2023, 2024, 2025 | 0.25 | -0.13 | -0.00 | 0.08 | -0.01 | 0.21 | -0.07 | -0.13 |

On development first, then on held-out rows, the own P/E's error grows with the profit's past growth in every market
(rank +0.49 to +0.55; held out +0.40 to +0.62): a company whose profit grew fastest comes out 1.14-1.66 times its price
(top fifth's median) and one whose profit fell 0.70-0.88 times, while the constants put a group's median near 1. Later
returns don't make up the gap: the fastest fifth's median excess return is -2% to -9%, while its median value is 14-66%
above the price; inside that fifth a larger error goes with a higher return in some markets and years (development US
+0.28, CN +0.12) and a lower one in others (held-out US -0.11), so no conditional link is shown either way. Part of the
error is mechanical (ln of the past P/E over today's falls as the profit rises, whatever the cause); what matters is
that the constants, measured over all growth, misplace the fastest and slowest fifths: a calibration miss of the stated
ranges, not proof that these companies are mispriced. The past multiple priced growth that is now in the profit: the method double-counts it, as
stage 40 found for the peers' trailing-on-forward multiple. The own P/B shows less (development +0.09 to +0.21, held out
+0.25 to +0.34). This is the method's known weakness written in entry 41 for NVIDIA, Amazon and Eli Lilly, now measured;
on the held-out reports it makes Novo Nordisk a 买入 at 2.7 times its price (its own P/E, 143 against 41, weighs 52%)
and puts Microsoft (718 against 493, the own P/E alone) and Salesforce (546 against 198) far above their prices. It
goes to stage 42b (PLAN.md), so stages 36-42 aren't merged yet.

### Stage 38's growth model on held-out companies

backtest/growth.py `average` with the held-out companies predicted (their start years are the development ones', so
shared luck isn't tested): the comparable companies' mean revenue multiple against what happened (1 is right; 90% of
resampled companies).

| market | companies predicted | n | mean | trimmed 10% each side | trimmed top 10% | median |
|---|---|---|---|---|---|---|
| cn | all | 1387 | 1.17 (1.01-1.43) | 0.76 (0.65-0.90) | 0.69 (0.58-0.84) | 0.64 (0.55-0.74) |
| cn | small third | 677 | 1.37 (1.03-1.85) | 0.82 (0.62-1.12) | 0.74 (0.54-1.05) | 0.66 (0.50-0.91) |
| cn | middle third | 572 | 0.96 (0.84-1.09) | 0.68 (0.60-0.77) | 0.61 (0.54-0.69) | 0.59 (0.52-0.66) |
| cn | large third | 457 | 0.95 (0.87-1.04) | 0.74 (0.67-0.81) | 0.67 (0.61-0.74) | 0.65 (0.60-0.72) |
| cn | largest tenth | 145 | 0.96 (0.87-1.08) | 0.81 (0.73-0.92) | 0.74 (0.67-0.82) | 0.73 (0.66-0.81) |
| cn | 20%+ over GDP | 715 | 1.15 (0.88-1.49) | 0.72 (0.58-0.88) | 0.65 (0.51-0.84) | 0.57 (0.45-0.72) |
| cn | 0-20% over GDP | 1020 | 0.97 (0.87-1.07) | 0.70 (0.63-0.77) | 0.64 (0.57-0.70) | 0.61 (0.55-0.67) |
| cn | below GDP | 1099 | 1.33 (1.08-1.61) | 0.84 (0.66-1.10) | 0.75 (0.59-0.96) | 0.70 (0.57-0.89) |
| us | all | 482 | 0.74 (0.63-0.90) | 0.45 (0.37-0.55) | 0.40 (0.33-0.49) | 0.37 (0.29-0.46) |
| us | small third | 203 | 0.65 (0.48-0.88) | 0.28 (0.21-0.39) | 0.24 (0.19-0.35) | 0.18 (0.13-0.27) |
| us | middle third | 184 | 0.86 (0.77-0.96) | 0.72 (0.65-0.80) | 0.65 (0.58-0.72) | 0.65 (0.59-0.73) |
| us | large third | 167 | 0.94 (0.82-1.05) | 0.81 (0.71-0.91) | 0.73 (0.64-0.83) | 0.76 (0.66-0.86) |
| us | largest tenth | 70 | 0.97 (0.87-1.09) | 0.88 (0.80-0.99) | 0.81 (0.72-0.90) | 0.82 (0.73-0.91) |
| us | 20%+ over GDP | 260 | 0.72 (0.58-0.92) | 0.35 (0.28-0.47) | 0.31 (0.25-0.39) | 0.23 (0.18-0.30) |
| us | 0-20% over GDP | 376 | 0.81 (0.62-1.06) | 0.62 (0.48-0.80) | 0.56 (0.42-0.72) | 0.56 (0.43-0.72) |
| us | below GDP | 364 | 0.71 (0.52-0.99) | 0.41 (0.31-0.57) | 0.37 (0.27-0.52) | 0.36 (0.27-0.51) |
| us | $50m revenue or more | 435 | 0.85 (0.74-0.97) | 0.63 (0.54-0.72) | 0.56 (0.49-0.64) | 0.55 (0.48-0.63) |
| us | $300m or more, below GDP | 280 | 0.72 (0.49-1.09) | 0.57 (0.38-0.87) | 0.51 (0.36-0.77) | 0.53 (0.36-0.79) |
| us | $300m or more, 0-20% over GDP | 301 | 0.96 (0.89-1.02) | 0.82 (0.77-0.87) | 0.74 (0.69-0.79) | 0.76 (0.71-0.81) |
| us | $300m or more, 20%+ over GDP | 180 | 0.77 (0.64-0.93) | 0.53 (0.43-0.65) | 0.47 (0.39-0.58) | 0.43 (0.36-0.53) |
| hk | all | 665 | 0.84 (0.59-1.23) | 0.47 (0.32-0.72) | 0.42 (0.30-0.62) | 0.40 (0.27-0.61) |
| hk | small third | 255 | 0.74 (0.44-1.47) | 0.27 (0.17-0.52) | 0.24 (0.14-0.51) | 0.21 (0.13-0.43) |
| hk | middle third | 267 | 1.04 (0.88-1.22) | 0.74 (0.64-0.87) | 0.67 (0.57-0.78) | 0.64 (0.55-0.75) |
| hk | large third | 236 | 0.98 (0.89-1.08) | 0.85 (0.78-0.94) | 0.78 (0.71-0.85) | 0.80 (0.73-0.88) |
| hk | largest tenth | 67 | 1.03 (0.92-1.17) | 0.95 (0.85-1.09) | 0.88 (0.78-0.99) | 0.90 (0.79-1.03) |
| hk | 20%+ over GDP | 297 | 0.77 (0.49-1.33) | 0.39 (0.24-0.69) | 0.35 (0.22-0.61) | 0.32 (0.19-0.55) |
| hk | 0-20% over GDP | 341 | 1.32 (1.22-1.44) | 0.93 (0.86-0.99) | 0.84 (0.78-0.90) | 0.84 (0.78-0.90) |
| hk | below GDP | 523 | 0.77 (0.44-1.40) | 0.40 (0.24-0.73) | 0.36 (0.22-0.66) | 0.35 (0.19-0.63) |

Neither bias found on development holds out: CN's companies growing below GDP are too high (1.33, 1.08-1.61; 0.71 on
development) and the US's $300m-or-more below GDP are 0.72 (0.49-1.09; 1.17). The mean's error for a whole market is
-26% to +17% with wide intervals (heavy tails); the largest tenth, whose values reports read most, is right in every
market (0.96-1.03). Nothing follows for the method.

### (b) Reading the reports

21 held-out reports chosen by code (per market, the first 7 by sha256 of "42:market:code") and the spot checks
(688795, 688180 君实生物, 600036 and 03968 招商银行, NVIDIA, Novo Nordisk, Palantir, Snowflake, JPMorgan), rebuilt
offline from the frozen fact sheets with stage 41's code (no network, no DeepSeek, so the AI sections say 暂不可用).
Each was read as figures, sources and dates (price, its date and source against the others, statements' period,
consensus and its freshness, every method's range and weight, the street lines with their keys filled), and pages 1
of 600098, GFS and Novo Nordisk as images (scale 1.6). 牧原股份 isn't among the frozen companies and wasn't built (it
would need a live build of today's data). Findings and outcomes:

| finding | companies | outcome |
|---|---|---|
| The own P/E far above the price where the profit grew (and below where it fell) | NVO 买入 at +173%; MSFT, CRM; NVDA without a target; 000738's own family 卖出 | method fault, measured above: stage 42b |
| A US bank the members type a bank (Nasdaq's "Major Banks") is typed an operating company in its own report, which reads only Damodaran's industry: State Street ("Investments & Asset Management") and the foreign banks' ADRs he doesn't classify (Itaú; Santander, HDFC, UBS, ICICI, ING, Barclays, Bradesco among the members) | STT: target 335 against 165 (regression 708, DCF up to 1,310), stopped from 买入 only by a quality check; ITUB 13.85 against 7.66 | coding fault, not fixed here: fixing it alone carries the next fault into reports; stage 42b |
| The members' rule (market.form) reads Damodaran's "Financial Svcs. (Non-bank & Insurance)" as an insurer: 13 US members (AXP, CME, ICE, Nasdaq, Capital One, Coinbase, SoFi, Synchrony, Affirm, Tradeweb, Rocket, Chime, Corebridge), 4 in HK, 2 in CN are valued on book | 06069, COIN | coding fault; fixing it moves 19 members between the regression's forms, whose errors were measured on them, so it needs the measurement again: stage 42b |
| An unrated company just above a profit of 0 said "no method measured for its group" while its methods were shown with weights (COVER) | GFS, NRG; MT, GEL, 02689 on development | wording fixed: it now gives the net margin and the loss group's share (GFS: 2.8%, 69%) |
| The street lines' "what the street's target needs" read the DCF on the market-relative basis, also where the DCF has no weight, so a target near ours "needs" 30% growth a year | 000960, 03692, 01860, NEE | reported to stage 42b (pages) |
| One family alone gives a target far from the price, with 持有 | 600098 +75% (the regression), 00002 -29% (the DCF) | as entry 41(c) rules (no target only where one family alone would buy or sell); unchanged |
| A bank's rating reads its excess-return value over its group's ratio | 03968: 160.52 absolute, HK mainland financials at 3.03 times their price, so 52.97 | as stage 39 rules; the ratio hides why mainland financials' book returns look so high, which no cash-flow rule explains |
| Typing: a gas and power utility (600098) and a tin miner typed cyclicals, valued by the regression alone | 600098, 000960, 600256 | as the type rules say; their cyclical methods aren't measured |
| Prices and dates: CN and HK from Tencent on 2026-11-30, US from Yahoo on 2026-11-27 (the last US trading day), the others' prices beside them; statements to 2026-09-30 (CN, US) | all | right |

### What follows (entry 42(c))

- **Method fault:** the own history's error grows with the profit's growth (above). Stage 42b, before 43, with its
  evidence, its model and effort, and a fresh held-out set; this stage doesn't ask to merge.
- **The report's line on reliability** and the stage 32 warnings stay until stage 42b: the held-out result says the
  targets are as close to the price as the development ranges said, and that nothing here shows they predict returns.
- **Fixed here, no method change:** the bench's held-out filter, bench.issuers on the frozen listings (the same 62
  companies), and the unrated reason near a profit of 0.
- **The stage review** (Sonnet, once) found the coverage and bias readings too kind, the before/after gap on different
  companies, missing groups in the misses' list and the live listings; the text above is corrected and every figure in
  it was read again from data/backtest/bench/heldout/.

## 42. Stage 42b: the own history and the profit's growth; financials' types; a fresh held-out check (2026-12-03; backtest/combine.py, backtest/relative.py, backtest/fresh.py)

Entry 42b (V7, V9), after stage 42's held-out check (section 41). The rules and their reasons: PLAN.md "Rating (code)",
"Since stage 42b". Commands (the data root at the bench's frozen inputs, spelled in full):

    STOCKREPORT_DATA=$PWD/data/backtest/bench/frozen uv run python -m backtest.combine errors|own_growth|spreads
    STOCKREPORT_DATA=$PWD/data/backtest/bench/frozen uv run python -m backtest.relative groups
    uv run python -m backtest.bench values --label after42b
    STOCKREPORT_DATA=<checkout>/data/backtest/bench/frozen PYTHONPATH=<checkout> uv run python backtest/fresh.py values --label L
    STOCKREPORT_DATA=$PWD/data/backtest/bench/frozen uv run python -m backtest.fresh table|members

Tables: data/backtest/bench/stage42b_* (errors, spreads, own_growth, groups, regression_errors), values_after42b.*,
fresh42b/ (values_*.csv, values.md, members.csv.gz, families.md). Stage 40's and 41's tables are kept as they were.

**Control.** Stage 42's code (691898b) on the same frozen inputs reproduces stage 40's regression groups
(stage40_groups.md, byte for byte) and stage 41's spreads (stage41_spreads.md's constants): every change below is
this stage's rules.

### (a) The own P/E by its profit's growth (development rows only)

Stage 42's measurement (the profit's 5-year growth, section 41) and the published ways to handle it were read first:
Damodaran's slides on earnings multiples (read in full: a PEG doesn't neutralize growth, the link isn't linear) and
the forward multiple's history (needs dated forecasts, which start in 2026: not measurable). The measure chosen is the
fundamental the multiple's own months read: the profit now over the median of the positive trailing profits in the 60
months its median P/E is taken from (36 or more; combine.window_ratio). On the development rows (past_stage40, the
Junes of 2020-22, 2022 in CN), its link with the own P/E's error (ln of value over price):

| market | rows | companies | with a ratio | rank corr (ratio, error) |
|---|---|---|---|---|
| cn | 248 | 248 | 248 | 0.55 |
| hk | 504 | 214 | 504 | 0.56 |
| us | 766 | 313 | 766 | 0.66 |

(stage 42's 5-year growth: +0.55, +0.49, +0.49, on fewer rows: a profit below 0 five years before has no growth rate.)
The error by fifth of that ratio (each market's bounds CUTS from these rows, both forms), with stage 40's limits:

| by | market | form | group | companies | rows | q25 | median | q75 | value_over_price | half_range | allowed |
|---|---|---|---|---|---|---|---|---|---|---|---|
| profit fifth | cn | other | 1 | 45 | 45 | -0.48 | -0.15 | -0.04 | 0.86 | 0.29 | yes |
| profit fifth | cn | other | 2 | 38 | 38 | -0.12 | 0.06 | 0.20 | 1.06 | 0.15 | yes |
| profit fifth | cn | other | 3 | 40 | 40 | -0.03 | 0.16 | 0.30 | 1.18 | 0.14 | yes |
| profit fifth | cn | other | 4 | 41 | 41 | -0.05 | 0.10 | 0.36 | 1.10 | 0.18 | yes |
| profit fifth | cn | other | 5 | 49 | 49 | 0.22 | 0.44 | 0.75 | 1.55 | 0.17 | biased |
| profit fifth | cn | financial | 1 | 5 | 5 | 0.04 | 0.08 | 0.16 | 1.08 | 0.06 | fewer than 10 |
| profit fifth | cn | financial | 2 | 12 | 12 | 0.23 | 0.27 | 0.36 | 1.31 | 0.05 | biased |
| profit fifth | cn | financial | 3 | 9 | 9 | 0.30 | 0.41 | 0.43 | 1.51 | 0.05 | fewer than 10 |
| profit fifth | cn | financial | 4 | 8 | 8 | 0.04 | 0.21 | 0.49 | 1.23 | 0.17 | fewer than 10 |
| profit fifth | cn | financial | 5 | 1 | 1 | 0.69 | 0.69 | 0.69 | 1.99 | 0.00 | fewer than 10 |
| profit fifth | hk | other | 1 | 67 | 86 | -0.73 | -0.33 | -0.10 | 0.72 | 0.49 | biased |
| profit fifth | hk | other | 2 | 64 | 86 | -0.04 | 0.18 | 0.37 | 1.19 | 0.18 | yes |
| profit fifth | hk | other | 3 | 58 | 68 | 0.04 | 0.22 | 0.48 | 1.25 | 0.17 | yes |
| profit fifth | hk | other | 4 | 66 | 86 | 0.05 | 0.32 | 0.51 | 1.38 | 0.17 | biased |
| profit fifth | hk | other | 5 | 60 | 88 | 0.13 | 0.55 | 0.83 | 1.74 | 0.22 | biased |
| profit fifth | hk | financial | 1 | 10 | 17 | -0.38 | -0.18 | 0.05 | 0.84 | 0.26 | yes |
| profit fifth | hk | financial | 2 | 12 | 12 | 0.12 | 0.22 | 0.34 | 1.24 | 0.09 | yes |
| profit fifth | hk | financial | 3 | 20 | 31 | 0.17 | 0.28 | 0.48 | 1.33 | 0.11 | biased |
| profit fifth | hk | financial | 4 | 12 | 17 | 0.23 | 0.41 | 0.71 | 1.51 | 0.15 | biased |
| profit fifth | hk | financial | 5 | 9 | 13 | 0.48 | 0.62 | 0.82 | 1.87 | 0.09 | fewer than 10 |
| profit fifth | us | other | 1 | 105 | 133 | -0.83 | -0.46 | -0.14 | 0.63 | 0.58 | biased |
| profit fifth | us | other | 2 | 107 | 127 | -0.19 | -0.03 | 0.08 | 0.97 | 0.14 | yes |
| profit fifth | us | other | 3 | 100 | 134 | -0.17 | 0.00 | 0.14 | 1.00 | 0.16 | yes |
| profit fifth | us | other | 4 | 112 | 136 | -0.07 | 0.14 | 0.34 | 1.15 | 0.18 | yes |
| profit fifth | us | other | 5 | 94 | 129 | 0.22 | 0.47 | 0.75 | 1.59 | 0.17 | biased |
| profit fifth | us | financial | 1 | 15 | 18 | -0.32 | -0.16 | 0.12 | 0.85 | 0.25 | yes |
| profit fifth | us | financial | 2 | 20 | 30 | -0.06 | 0.02 | 0.27 | 1.02 | 0.15 | yes |
| profit fifth | us | financial | 3 | 14 | 17 | 0.09 | 0.23 | 0.44 | 1.26 | 0.14 | biased |
| profit fifth | us | financial | 4 | 15 | 20 | 0.19 | 0.27 | 0.39 | 1.31 | 0.07 | biased |
| profit fifth | us | financial | 5 | 14 | 22 | 0.29 | 0.50 | 0.85 | 1.65 | 0.16 | biased |

The fastest fifth is 1.55-1.74 times its price in every market; the slowest 0.63-0.72 in HK and the US; within a fifth
the size groups barely differ (stage42b_own_growth.md has both), and the fifths' middle halves are narrower than the
size groups' (half-range: median 0.17, from 0.09 to 0.29, for the 13 fifths that count, against 0.24, from 0.17 to
0.31, for the 9 size groups that counted). So the own P/E's groups are its fifths, a fifth failing the
limits doesn't count, and the size groups go for this method (combine.SPREADS["pe_own"]). The own P/B is unchanged
(book growth's rank +0.09 to +0.21, section 41).

### (b) Financials' types: one rule

facts.kind_of now types both a fact sheet and its market's members (market.form): the market's own class for banks
and insurers (SEC's SIC 60 and 63; HK's 金融-银行 and 金融-保险; CN's template or 申万, whose codes the past snapshots
carry), else Damodaran's industry; brokers by his Brokerage, or the market's class where he doesn't classify; SIC 6798
a REIT. On 2026-11-30's members it changes 19 US members (the 13 "Non-bank & Insurance" insurers, Capital One and HSBC
to banks, BlackRock, SEI and Cboe from brokers, Berkshire to an insurer), 10 HK (six securities firms typed banks for
"投资银行业" now brokers; four non-bank lenders from insurers) and 3 CN (东方财富 a broker; 江苏金租 and 中油资本 general).
Of the 263 bench fact sheets only State Street and Itaú change type, both to banks. In the past frames the old rule
had also typed 建设银行, 中国银行, 中信建投, 中国银河, 中国人保 and three more CN financials Damodaran doesn't list as
general (their past flag was off); a first version of the new rule read the past snapshots' 申万 codes (SW48, SW49) as
"other" and made 浦发银行 and 14 others general: fixed before the constants below were measured.

Each market's ratio (market.worth, the frozen snapshot of 2026-11-30), stage 42's code against this stage's:

| market | form | home | before: ratio (valued/members) | after |
|---|---|---|---|---|
| cn | all |  | 1.476 (778/795) | 1.474 (777/795) |
| cn | other |  | 1.134 (703/718) | 1.132 (704/720) |
| cn | financial |  | 2.320 (75/77) | 2.325 (73/75) |
| hk | all |  | 2.095 (375/393) | 2.084 (376/393) |
| hk | all | not China-based | 0.882 (84/91) | 0.880 (85/91) |
| hk | all | China-based | 2.352 (291/302) | 2.340 (291/302) |
| hk | other |  | 1.790 (338/351) | 1.788 (341/355) |
| hk | other | not China-based | 0.886 (76/79) | 0.882 (77/81) |
| hk | other | China-based | 1.967 (262/272) | 1.966 (264/274) |
| hk | financial |  | 2.613 (37/42) | 2.590 (35/38) |
| hk | financial | not China-based | 0.882 (84/91) | 0.880 (85/91) |
| hk | financial | China-based | 3.030 (29/30) | 3.002 (27/28) |
| us | all |  | 0.537 (778/787) | 0.531 (778/787) |
| us | other |  | 0.502 (681/687) | 0.493 (694/700) |
| us | financial |  | 0.868 (97/100) | 0.908 (84/87) |

The re-measured constants (development companies): the discounted method's CN financials' 50 largest now pass (median
1.00 of the price, -0.43 to 0.28; 0.80 before, failing by a hair, with a leasing firm and CNPC Capital valued as an
insurer and a bank); the US financials' 50 largest narrower (-0.13 to 0.15, from -0.51 to 0.17) and 51st-200th
-0.17 to 0.26 (from -0.12 to 0.34); the other methods' groups move 0.01-0.02. The regression (relative.ERRORS): CN
non-financials' 11th-50th -0.53/-0.11/0.33 (from -0.59/-0.15/0.32), CN financials gain the 51st-200th, HK's 201st and
smaller now pass (median 1.22). Stage42b_spreads.md and stage42b_groups.md have every group.

### (c) The street's "needs"

What our discounted method would need to reach the street's target (and the market-ratio line beside it) is computed
and shown only where that method counts in the target (000960, 03692, 01860, NEE had them on a method of no weight).

### The development bench, before and after

Stage 41/42's code (values_after41.csv) against this stage's on the same 132 development companies (spot checks apart),
with the rule you set on 2026-12-03 (no tested method: 持有, low confidence, no target; PLAN "Since stage 42b"):

| code | market | companies | 买入 | 持有 | 卖出 | 不评级 | error | with a target | median | median_abs | max_abs |
|---|---|---|---|---|---|---|---|---|---|---|---|
| stage 41/42 (after41) | cn | 42 | 2 | 30 | 5 | 4 | 1 | 34 | 0.25 | 0.40 | 1.00 |
| stage 41/42 (after41) | hk | 41 | 0 | 33 | 2 | 6 | 0 | 30 | 0.15 | 0.30 | 1.57 |
| stage 41/42 (after41) | us | 49 | 1 | 36 | 0 | 10 | 2 | 34 | 0.08 | 0.18 | 4.00 |
| 42b (after42b) | cn | 42 | 0 | 35 | 4 | 2 | 1 | 35 | 0.15 | 0.35 | 1.01 |
| 42b (after42b) | hk | 41 | 0 | 38 | 2 | 1 | 0 | 31 | 0.05 | 0.30 | 1.44 |
| 42b (after42b) | us | 49 | 1 | 45 | 0 | 1 | 2 | 34 | 0.14 | 0.19 | 3.09 |

Ratings that change (spot checks included): 不评级 to 持有 22 (no tested method or a range too wide, now 持有 without a
target: NVIDIA, Amazon, Eli Lilly, TSMC, Palantir, Micron, Snowflake, Honda ...; 601963 重庆银行, 601881 中国银河, 600036
and 601318 with a target, CN financials' discounted group now measured); 买入 to 持有 3 (300613 and ZM: the own P/E
out, fastest fifth; 605499); 卖出 to 持有 1 (688122); 持有 to 买入 1 (ZTS, 199.8 against 82.4: its own P/E, second fifth,
and the closest P/E agree). Novo Nordisk stays 买入 (fourth fifth, 107 against 41). 不评级: 20 to 4 on the development
companies, 27 to 5 with the spot checks; those left: three without revenue to value, 万科 (audit opinion), 01167.
**A data fault the stage review found:** Credicorp's fiscal years carry 15.0 million shares against about 79 million
listed, so its own P/B ran at about 0.3 against 2.5 today; an interim run of this stage rated it 卖出 (152 against 361)
on that history once the US financials' ranges narrowed. A sheet's own history now counts only where its last month's
P/B is within a factor of 2 of today's (rating.own_basis; the book moves little in a few months): Credicorp is 持有 on
its excess-return value (384 against 361), and GEL, HTOO, TANH lose their own multiples too (P/B 3.4, 8.6 and 3.3 times
off). Among all frozen sheets the check sets aside those and, on held-out or fresh companies not rerun, NRG and 00017.
The largest gaps are those of before: GLLD (a Bank of Montreal exchange-traded note the
unscored draw picked up, valued on BMO's accounts at 22 times its $5 price: a listing fault, not a valuation one,
written in PLAN), SMIC 00981 卖出 (-1.44), and loss-makers on their DCF.

### (d) The fresh held-out check, run once

Drawn by code (backtest/fresh.py `draw`): today's (2026-12-03) scored members held out as companies, outside
bench.sample and its issuers, the first 20 per market by sha256("42b:market:code"); their fact sheets built that day
with this stage's code and frozen beside the bench's (the shared tables stay the bench's of 2026-11-30; today's
snapshot added). **No A-share sheet could be built:** Eastmoney's statements (RPT_F10_FINANCE_MAINFINADATA) answered
9701 "busy" for every A-share at four tries from 08:50 to 13:51 (as on stage 41's day), so the check covers Hong Kong
and the US, 40 companies; CN's held-out evidence is stage 42's alone. Valued once by stage 36's code (dc0c61e,
"before36"), stage 42's (691898b, "before42b") and this stage's ("after42b"), each in its own checkout on the same frozen
sheets, with section 41's table:

| label | market | companies | error | valued | median | median_90% | q25 | q75 | median_abs | under_1/3 | over_3 | with_range | inside | inside_90% | target_carried | half_range | size_rank_corr |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| before36 | hk | 20 | 0 | 19 | 0.61 | +0.17..+0.80 | 0.09 | 0.90 | 0.80 | 0.16 | 0.16 | 0 |  |  |  |  | -0.48 |
| before36 | us | 20 | 0 | 20 | 0.01 | -0.26..+0.27 | -0.46 | 0.42 | 0.47 | 0.05 | 0.00 | 0 |  |  |  |  | -0.52 |
| before42b | hk | 20 | 0 | 14 | 0.18 | -0.02..+0.23 | -0.06 | 0.26 | 0.22 | 0.00 | 0.00 | 14 | 0.71 | +0.50..+0.93 | 0.10 | 0.40 | -0.39 |
| before42b | us | 20 | 0 | 18 | 0.08 | -0.07..+0.29 | -0.08 | 0.31 | 0.28 | 0.00 | 0.06 | 18 | 0.67 | +0.50..+0.83 | -0.01 | 0.35 | -0.62 |
| after42b | hk | 20 | 0 | 16 | 0.18 | +0.05..+0.38 | 0.04 | 0.46 | 0.31 | 0.00 | 0.06 | 16 | 0.69 | +0.50..+0.88 | 0.12 | 0.42 | -0.44 |
| after42b | us | 20 | 0 | 18 | -0.02 | -0.17..+0.17 | -0.20 | 0.27 | 0.24 | 0.00 | 0.06 | 18 | 0.72 | +0.56..+0.89 | -0.11 | 0.34 | -0.70 |

| market | 不评级 | 卖出 | 持有 |
|---|---|---|---|
| hk | 2 | 1 | 17 |
| us | 2 | 3 | 15 |

| market | no_method | none | one_family | resolved | too_wide |
|---|---|---|---|---|---|
| hk | 0 | 1 | 2 | 16 | 1 |
| us | 2 | 0 | 0 | 18 | 0 |

| market | none | 中 | 低 | 高 |
|---|---|---|---|---|
| hk | 2 | 2 | 9 | 7 |
| us | 2 | 5 | 2 | 11 |

| row_0 | rating | 不评级 | 卖出 | 持有 |
|---|---|---|---|---|
| hk | 不评级 | 2 | 0 | 1 |
| hk | 买入 | 0 | 0 | 1 |
| hk | 卖出 | 0 | 1 | 0 |
| hk | 持有 | 0 | 0 | 15 |
| us | 不评级 | 2 | 0 | 0 |
| us | 卖出 | 0 | 2 | 0 |
| us | 持有 | 0 | 1 | 15 |

Like for like:

| market | companies | before36 median | before36 median_abs | before36 max_abs | before42b median | before42b median_abs | before42b max_abs | after42b median | after42b median_abs | after42b max_abs |
|---|---|---|---|---|---|---|---|---|---|---|
| hk | 14 | 0.51 | 0.68 | 3.36 | 0.18 | 0.22 | 0.80 | 0.13 | 0.24 | 0.82 |
| us | 18 | 0.01 | 0.44 | 1.38 | 0.08 | 0.28 | 1.11 | -0.02 | 0.24 | 1.13 |

Every fresh company, stage 42's code against this stage's:

| market | code | name | type | before42b | after42b | price | target_before42b | target_after42b | state | confidence |
|---|---|---|---|---|---|---|---|---|---|---|
| hk | 01347 | None | cyclical | 不评级 | 不评级 | 78.90 |  |  | too_wide |  |
| hk | 02577 | None | loss_making | 持有 | 持有 | 26.70 | 12.05 | 11.78 | resolved | 低 |
| hk | 02580 | None | ordinary | 持有 | 持有 | 7.12 |  | 11.02 | resolved | 低 |
| hk | 00017 | None | pre_revenue | 不评级 | 不评级 | 2.00 |  |  |  |  |
| hk | 00083 | None | ordinary | 持有 | 持有 | 10.39 | 8.18 | 9.00 | resolved | 高 |
| hk | 03323 | None | cyclical | 持有 | 持有 | 2.79 |  | 11.18 | resolved | 低 |
| hk | 01157 | None | income | 持有 | 持有 | 5.18 | 6.34 | 6.34 | resolved | 高 |
| hk | 01626 | None | cyclical | 不评级 | 持有 | 21.52 |  |  | one_family | 低 |
| hk | 03618 | None | bank | 持有 | 持有 | 6.41 | 8.44 | 8.51 | resolved | 低 |
| hk | 06693 | None | fast_grower | 卖出 | 卖出 | 32.00 | 17.49 | 17.49 | resolved | 中 |
| hk | 00586 | None | ordinary | 持有 | 持有 | 7.17 | 12.43 | 13.28 | resolved | 低 |
| hk | 00868 | None | ordinary | 持有 | 持有 | 7.57 | 8.04 | 8.94 | resolved | 高 |
| hk | 03858 | None | ordinary | 持有 | 持有 | 32.82 |  |  | one_family | 低 |
| hk | 00826 | None | ordinary | 持有 | 持有 | 2.33 | 2.75 | 2.43 | resolved | 高 |
| hk | 00968 | None | cyclical | 持有 | 持有 | 1.70 | 1.91 | 1.86 | resolved | 低 |
| hk | 00101 | None | ordinary | 持有 | 持有 | 6.09 | 7.33 | 8.47 | resolved | 高 |
| hk | 00322 | None | ordinary | 持有 | 持有 | 13.43 | 12.15 | 13.67 | resolved | 高 |
| hk | 01030 | None | ordinary | 持有 | 持有 | 1.28 | 2.37 | 2.33 | resolved | 低 |
| hk | 01199 | None | ordinary | 持有 | 持有 | 6.60 | 8.02 | 7.01 | resolved | 中 |
| hk | 00151 | None | ordinary | 买入 | 持有 | 2.25 | 3.98 | 3.78 | resolved | 高 |
| us | TLN | None | income | 不评级 | 不评级 | 385.77 |  |  | no_method |  |
| us | SCHW | None | broker | 持有 | 卖出 | 92.36 | 84.64 | 78.24 | resolved | 中 |
| us | FFIV | None | ordinary | 持有 | 持有 | 331.72 | 310.04 | 253.47 | resolved | 中 |
| us | SWKS | None | cyclical | 不评级 | 不评级 | 77.30 |  |  | no_method |  |
| us | MEDP | None | fast_grower | 持有 | 持有 | 630.52 | 667.77 | 637.07 | resolved | 高 |
| us | MLM | None | ordinary | 持有 | 持有 | 541.60 | 722.14 | 486.06 | resolved | 高 |
| us | PEG | None | income | 持有 | 持有 | 76.56 | 62.42 | 62.07 | resolved | 高 |
| us | FTAI | None | fast_grower | 持有 | 持有 | 177.87 | 238.78 | 240.91 | resolved | 高 |
| us | SGI | None | ordinary | 持有 | 持有 | 63.14 | 83.70 | 79.67 | resolved | 高 |
| us | ED | None | income | 持有 | 持有 | 119.38 | 114.24 | 114.42 | resolved | 高 |
| us | ARCC | None | income | 持有 | 持有 | 19.05 | 58.01 | 59.05 | resolved | 低 |
| us | GEV | None | ordinary | 持有 | 持有 | 819.28 | 636.78 | 636.07 | resolved | 高 |
| us | EXPD | None | ordinary | 持有 | 持有 | 207.40 | 198.77 | 191.52 | resolved | 高 |
| us | EIX | None | income | 持有 | 持有 | 63.53 | 93.53 | 91.30 | resolved | 中 |
| us | SO | None | income | 卖出 | 卖出 | 95.89 | 52.46 | 52.79 | resolved | 中 |
| us | CBOE | None | broker | 卖出 | 卖出 | 368.84 | 255.48 | 218.44 | resolved | 高 |
| us | BJ | None | ordinary | 持有 | 持有 | 100.18 | 137.38 | 133.34 | resolved | 低 |
| us | ICLR | None | ordinary | 持有 | 持有 | 211.50 | 235.55 | 222.09 | resolved | 高 |
| us | TXT | None | ordinary | 持有 | 持有 | 83.26 | 132.29 | 125.31 | resolved | 中 |
| us | WDAY | None | ordinary | 持有 | 持有 | 176.15 | 322.59 | 196.73 | resolved | 高 |

- **Bias and error:** with this stage's code the typical gap to the price is 0.31 (HK) and 0.24 (US) in logs (stage
  42's code 0.22 and 0.28; stage 36's 0.80 and 0.47); like for like 0.24 and 0.24 (stage 42's 0.22 and 0.28): in HK
  this stage shows no gain over stage 42's code on these companies, in the US a small one; the gain over stage 36's is
  large in both. The samples are small: 16 and 18 companies with a value. HK's median is +0.18 (+0.05 to
  +0.38), above the price, as stage 42's code (+0.18); the US's -0.02 (-0.17 to +0.17).
- **Coverage:** 69% (HK, 50-88%) and 72% (US, 56-89%) of the prices carried a year fall in the combined range, more
  than the half a middle half should hold: the ranges are wide, if anything (stage 42's held-out companies: 80% and
  47%).
- **Ratings:** no 买入; 卖出 06693 赤峰黄金, Southern Co, Cboe and Schwab (new: the narrower US financials' range; its
  regression no longer counts at its new rank); 00151 中国旺旺 买入 to 持有 (its own P/E out); 不评级 4 (01347 too wide,
  00017 pre-revenue, TLN and SWKS no measured method).
- **The own P/E rule at work:** Workday (target 323 to 197, price 176), Martin Marietta (722 to 486, price 542) and 中国旺旺
  lose their own P/E (fastest fifth); nothing else moves more than 0.13 in logs.
- **Size:** the value over price falls with size: rank -0.70 (-0.86 to -0.43) in the US and -0.44 (-0.75 to -0.02) in
  HK, with stage 42's code -0.62 and -0.39, so not this stage's; on development -0.19 (US), +0.11 (HK), -0.31 (CN), on
  stage 42's held-out companies -0.16, -0.34, -0.07, every interval but these three taking in 0. The fresh US's
  largest third (mostly the 51st-200th) is at -0.14 in logs against +0.26 for the smallest.
- **As run:** the tables are stage 42b's code before three changes made after the run and not rerun: the 持有 rule, the
  Cboe typing fix and the share-basis check (Cboe and the other companies they touch are named below).
- **The report's fifth against the measured one:** a report reads its profits by fiscal year, the measurement by
  monthly trailing profit. On the frozen sheets at the latest snapshot the two ratios rank alike (0.88-0.91) and put a
  company in the same fifth 57-70% of the time, within one fifth 86-94%; of the 27 the measurement puts in the fastest
  fifth, the report puts 21 there. The live snapshots (from 2026-10) can't give 60 months yet.
- **The 持有 rule** (set after the run, from your question, not from these results; not rerun): TLN, SWKS and 01347
  (no tested method, a range too wide) would be 持有 without a target; 00017 (no revenue) stays 不评级.
- **A typing slip found here, fixed, not rerun:** Cboe (SIC 6200, not classified by Damodaran) was typed a broker
  because a fact sheet passed the industry inferred from similar companies (damodaran.industry_like) to the rule, which
  the members don't; a sheet now passes Damodaran's own class only. Among all 303 frozen sheets it changes Cboe alone
  (to general); the fresh tables keep it as run.

**The members' check on the fresh day's snapshot** (`fresh members`: the held-out third of each market's members, the
methods measured today; the same companies as stage 42's check three days later, so it says how the constants travel
in time, not on new companies):

| method | market | when | rows | inside |
|---|---|---|---|---|
| discounted | cn | today | 23 | 0.35 |
| discounted | hk | today | 51 | 0.51 |
| discounted | us | today | 216 | 0.51 |
| evs_peers | cn | today | 168 | 0.48 |
| evs_peers | hk | today | 29 | 0.59 |
| evs_peers | us | today | 182 | 0.57 |
| pe_peers | cn | today | 164 | 0.48 |
| pe_peers | hk | today | 73 | 0.49 |
| pe_peers | us | today | 183 | 0.51 |
| regression | cn | today | 225 | 0.52 |
| regression | hk | today | 79 | 0.58 |
| regression | us | today | 213 | 0.60 |

The US's 51st-200th (every method):

| method | market | form | group | when | held | rows | q25 | median | q75 | median_90% | c_q25 | c_median | c_q75 | c_n | inside | limits |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| discounted | us | other | 51-200 | today | 44 | 44 | -0.70 | -0.20 | 0.12 | -0.53..-0.02 | -0.37 | 0.03 | 0.53 | 97 | 0.45 | yes |
| evs_peers | us | other | 51-200 | today | 44 | 44 | -0.78 | -0.27 | 0.08 | -0.50..-0.05 | -0.53 | -0.18 | 0.25 | 94 | 0.50 | biased |
| pe_peers | us | other | 51-200 | today | 44 | 44 | -0.46 | -0.22 | 0.08 | -0.27..-0.06 | -0.28 | -0.08 | 0.16 | 94 | 0.41 | yes |
| regression | us | other | 51-200 | today | 44 | 44 | -0.48 | -0.20 | 0.12 | -0.35..+0.00 | -0.45 | -0.04 | 0.31 | 221 | 0.55 | yes |

Every method's held-out US 51st-200th sit 0.12-0.24 in logs below their constants (the discounted -0.20 against +0.03,
EV/Sales -0.27 against -0.18, P/E -0.22 against -0.08, the regression -0.20 against -0.04), as stage 42's check found
for the market family: with the fresh US's largest third, the US's mid-large companies' values come out 10-20% under
their prices on companies not used to set the constants. The groups aren't changed on held-out results; the reports'
line on reliability says it.

**Reports read** (offline from the frozen sheets with this stage's code, no network, no DeepSeek; State Street from a
sheet built live on 2026-12-03, since its frozen one keeps the type it was built with): Novo Nordisk, State Street,
NVIDIA, JPMorgan, 招商银行, Schwab, and by hash three fresh companies a market (中国建材, 重庆农商行, 赤峰黄金; Textron,
Talen, PSEG). Prices, dates and sources were right in all (Tencent, Yahoo and Eastmoney beside each other, the latest
taken). Findings and outcomes:

| finding | companies | outcome |
|---|---|---|
| A bank typed an operating company (target 307 against 165) | State Street | fixed by (b): a bank, 持有, 157 against 166 |
| Unrated for want of a tested method | NVIDIA (and the 21 others) | 持有, low confidence, no target, page 1 led by what the price needs (your rule) |
| The own P/E far above the price where the P/E fell with the price, not with growth | Novo Nordisk 买入 at 107 against 41 (own P/E 48%, fourth fifth) | open: a past-growth measure can't see a de-rating on lower expected growth; written as a known limit in PLAN (no rule from one company) |
| The market-ratio line called a bank's discounted method a DCF | JPMorgan, Schwab, 招商银行 | wording fixed: 折现估值 (and the key absolute_value) |
| One method alone far from the price still gives a target when its range is "extreme" | 中国建材 11.18 against 2.79 (the regression alone, 持有) | as entry 41(c) rules (no target only where one family alone would buy or sell); as stage 42 found for 600098 |
| A broker's target well under the street's | Schwab 卖出 78 against 92 (street 114) | as measured: book-based methods for a broker, the US financials' narrower range |
| An own history on another share count (found by the stage review) | Credicorp 卖出 at 152 against 361 in an interim run | fixed: rating.own_basis (above); 持有 |
| Typing, ratings and the street lines of the fresh companies | the six fresh ones | sensible: 重庆农商行 a bank (excess return), 赤峰黄金 卖出 with two families below the price, Textron 持有 +51% (own P/E 60%), Talen 持有 without a target (no tested method), PSEG 持有 |

#### CN's part, run once on 2026-12-04

The 20 A-shares of the draw above, which couldn't be built on the day, once Eastmoney's statements answered again (the
cause was the page size: PLAN.md Status of 2026-12-04). All 20 sheets built from Eastmoney's own statements, with 42b's
code and the smaller page, and frozen with the day's snapshot in a copy of the bench (so they are a day later than HK's
and the US's, and their statements' own source is the same as stage 42's). Valued once by the same three codes (dc0c61e,
691898b, 36d77f9, 42b's own: not the report fixes merged on 12-04), each exported from git to a folder of its own. The
values: data/backtest/bench/fresh42b_cn/ (not in git).

| label | market | companies | error | valued | median | median_90% | q25 | q75 | median_abs | under_1/3 | over_3 | with_range | inside | inside_90% | target_carried | half_range | size_rank_corr |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| before36 | cn | 20 | 0 | 20 | 0.39 | +0.08..+0.68 | 0.01 | 0.77 | 0.51 | 0.00 | 0.10 | 0 |  |  |  |  | -0.25 |
| before42b | cn | 20 | 0 | 15 | 0.15 | +0.09..+0.23 | 0.05 | 0.23 | 0.21 | 0.00 | 0.00 | 15 | 0.93 | +0.80..+1.00 | 0.09 | 0.28 | -0.77 |
| after42b | cn | 20 | 0 | 17 | 0.16 | +0.11..+0.23 | 0.09 | 0.25 | 0.21 | 0.00 | 0.00 | 17 | 0.76 | +0.59..+0.94 | 0.10 | 0.33 | -0.48 |

Like for like (the 14 companies every code values): median 0.51 / 0.18 / 0.16, typical gap 0.67 / 0.22 / 0.18, largest
1.32 / 0.40 / 0.46 (stage 36's, stage 42's, this stage's).

- **Bias and error:** as in HK: the typical gap is 0.21 in logs against stage 36's 0.51, no change from stage 42's code
  (0.18 against 0.22 like for like), and the values sit above the prices (median +0.16, +0.11 to +0.23).
- **Coverage:** 76% (59-94%) of the prices carried a year fall in the range (stage 42's code 93%).
- **Ratings:** 19 持有, 1 卖出 (盛美上海, target 167 against 266). 3 持有 without a target, one family only (华锡有色, 天孚通信,
  达仁堂). The three banks stage 42's code didn't rate (北京银行, 齐鲁银行, 农业银行) now have targets, 北京银行's 50% above
  its price.
- **Size:** the value over price falls with size here too (rank -0.48; stage 42's code -0.77).

### What follows (entry 42b (d))

- **No method fault new to the fresh check.** The size lean (values falling with size; the US's 51st-200th 10-20% under
  their prices on companies not used to set the constants) is stage 42's known limit, now measured twice; the reports'
  reliability line says it. CN's version of 42b was checked on development companies only on the day (no A-share sheet
  could be built); its fresh part was run on 2026-12-04 (above).
- **The report's line on reliability** is set from sections 41 and 42 (compare.RELIABILITY, the back page), and the
  stage 32 warnings are gone (page 1 and the screening cards).


## 43. Stage 43: CN Sell's gap explained, losses, each market's Sell rule (2026-12-04; backtest/lsy.py, backtest/sell.py, backtest/qvm.py)
Findings S1-S3 of the 2026-11-29 review. Liu, Stambaugh and Yuan ("Size and value in China", JFE 2019; NBER w24458, read
in full with your yes of 2026-12-03) and their published CH-4 series (Stambaugh's page, `CH_4_fac_update_20211231.csv`,
monthly 2000-01..2021-12, kept in data/backtest/published/) were downloaded into their own folders.

**(a) The reproduction.** As the paper builds it (sections 5.1 and 7.1, appendix A): A-shares of the main boards and
the GEM (60, 00, 30); out those listed under six months, with under 120 trading days in the last 250 or under 15 in the
last 20, and the smallest 30% by value at the month end; split at the median value and at the 30th/70th percentiles of
E/P (losses included: the lowest E/P, so growth) and, separately, of abnormal turnover (the last 20 trading days'
average daily volume over total shares, over the last 250 days'); six value-weighted portfolios held a month; VMG =
½(S/V + B/V) − ½(S/G + B/G), PMO the same with low turnover long. Our data: every A-share's month-end value and shares
from Eastmoney (data/backtest/cn_val_daily and cn_val_month, delisted names from Baostock), daily returns
(cn_daily_dead.npz), and every name's daily volume: Baostock's for the frame's 1,822 names (stage 29), Baostock's for
the other 2,658 to the 通达信 packages' start (`backtest.turn rest`, new, 1.9 million rows, 2026-12-03), the packages'
after. Panel: 92 formation months 2019-01..2026-09, 3,400-5,200 names (data/backtest/lsy_cn.pkl).

"The most recently reported net profit excluding nonrecurrent gains/losses" read three ways, against the published
series over the 35 months both have (2019-02..2021-12):

| E/P's profit | MKT corr. | SMB corr. | VMG corr. | VMG mean ours / published | PMO corr. | PMO mean ours / published |
|---|---:|---:|---:|---:|---:|---:|
| trailing 12 months | 0.996 | 0.980 | 0.955 | −0.60% / +0.25% | 0.989 | +0.04% / +0.10% |
| the latest report's year to date | 0.996 | 0.980 | 0.972 | −0.20% / +0.25% | 0.989 | +0.04% / +0.10% |
| **the latest quarter alone** | 0.996 | 0.980 | **0.994** | +0.13% / +0.25% | 0.989 | +0.04% / +0.10% |

So the rebuild is the paper's (tracking sd 0.44% a month for VMG and MKT, 0.50% for PMO); the paper's E/P is the
latest quarter's 扣非 profit. Not as built: our share counts are the total of all classes for the weights too (the
paper weights by A shares; A+H banks weigh more here); a delisted name's last month ends at its last trade.

The factors, mean a month (t):

| | VMG | PMO | SMB |
|---|---:|---:|---:|
| published, 2000-2016 (the paper's years) | +1.11% (4.2) | +0.92% (3.5) | +0.82% (2.5) |
| published, 2017-2021 (after the paper) | +1.05% (2.2) | +0.41% (1.1) | −0.54% (−1.2) |
| rebuilt, 2019-02..2026-09 (92 months) | +0.63% (1.3) | +0.52% (1.3) | +0.35% (0.8) |

By calendar year (points a year, 95% interval from the year's months), published to 2018, rebuilt from 2019:
VMG 2017 +30.9 (+14.9, +46.9), 2018 +17.2 (−7.2, +41.5), 2019 −5.0 (−30.2, +20.2), 2020 +1.1, 2021 +8.4, 2022 +9.0,
2023 +12.7 (−1.8, +27.1), 2024 +15.8, 2025 −0.1, 2026 (9 months) +16.3; 2000-2016 from −3.3 (2015) to +41.0 (2003),
positive in 16 of 17. PMO 2017 +1.1, 2018 +16.5 (+5.1, +27.9), 2019 −0.5, 2020 −13.2 (−38.6, +12.1), 2021 +15.0, 2022
+20.3, 2023 +2.5, 2024 +23.8 (+6.6, +40.9), 2025 +4.5, 2026 −4.3; 2000-2016 positive in 15 of 17 (−10.8 in 2014,
−1.9 in 2000). Every year's interval but a few includes zero: single years can't settle it. The paper's result holds
after its sample in the published series (VMG to 2021) and, weaker, in the rebuild to 2026.

**(b) From the paper to our list, one step at a time.** One measure throughout: the Sell side's return less its field's
(the same companies and weights), points a year, before costs; 1 month = the mean month × 12, 12 months = the mean of the
overlapping monthly cohorts; t Newey-West (0 and 11 lags). 92 cohorts for 1 month, 81 for 12 (2019-01..2025-09).

| step | E/P 1m | E/P 12m | turnover 1m | turnover 12m |
|---|---:|---:|---:|---:|
| 0 the paper: A-shares less the smallest 30%, 2×3 with size, value weights, 30% legs, its inputs | −4.2 (−1.3) | −2.0 (−1.7) | −3.9 (−1.4) | −1.2 (−1.3) |
| 1 the companies: the 800 largest (the history's frame) | +0.2 (0.0) | +2.0 (0.7) | −0.1 (0.0) | +0.2 (0.2) |
| 2 the 400 largest | +1.3 (0.2) | +2.4 (0.6) | +0.6 (0.2) | +1.1 (0.7) |
| 3 equal weights | +1.6 (0.3) | +2.1 (0.8) | −0.7 (−0.2) | +1.1 (0.9) |
| 4 one sort (no size split) | +1.0 (0.2) | +1.7 (0.7) | −1.2 (−0.4) | +0.7 (0.6) |
| 5 our inputs: E/P on 扣非 TTM, turnover 30 over 365 days on tradable shares | +2.8 (0.5) | +2.3 (0.8) | −2.3 (−0.7) | +0.4 (0.4) |

| step (one measure: the mean of the two ranks, lists.junk before stage 43) | 1 month | 12 months |
|---|---:|---:|
| 6 the average of the two ranks, weakest 30% | +0.9 (0.2) | +1.2 (0.5) |
| 7 10 names | −4.0 (−0.5) | +1.8 (0.6) |
| 8 at most 2 a sector | −7.4 (−1.1) | +2.7 (1.2) |
| 9a momentum's top fifth out, no buffer | | +3.5 (1.6) |
| 9 the buffer too: the live list | −7.0 (−1.0) | +4.7 (2.1) |
| 11 against the fund: the list less CSI 300 (price index) | | +8.8 (3.8) |
| of which the 400, equal amounts, less CSI 300 | | +4.1 (4.6) |
| the live list since stage 43 (a loss on its normal year) | −9.6 (−1.3) | +3.8 (1.8) |

The gap, explained as far as it goes:
- **The companies** (step 1) remove the paper's effect: across the paper's universe the Sell legs lagged in our years
  (−4.2 and −3.9 a year over a month), among the 800 largest they don't (+0.2, −0.1), and they don't among the 400
  either. Weights, the size split and our inputs move it by a few points within the noise.
- **The holding period** (1 month to 12) turns the 10-name list from lagging (−7.0, t −1.0) to leading (+4.7).
- **10 names, the cap, momentum's exclusion and the buffer** take the 12-month lead from +1.2 (the weakest 30%) to
  +4.7: none of these steps is significant alone.
- **The benchmark** adds +4.1: the 400 largest, equal amounts, led CSI 300 by that much (S2's +4.0).
- **The right tail:** the live list's typical name +3.4 (1.8) over the field's median, 52% above it; without each
  cohort's top 5% of the field's returns −1.6 (−0.9). 200 random lists under the live rules with the measure's
  persistence (rank autocorrelation 0.79, seed 43): mean −0.1, 5th-95th −4.3 to +4.3; 3.5% at or above +4.7 (S2: 1.5%). The rule since stage 43: its typical name +2.3 (1.3), 49% above the field's median, without the top 5% −2.6 (−2.1);
  200 random lists (autocorrelation 0.78): 8.5% at or above its +3.8.
- **Unexplained:** with all steps the lead isn't significant, and the 1-month to 12-month flip has no explanation here
  beyond the tail. The paper's own years can't be rebuilt (our data start in 2018); the published series covers them.

**The US and HK by the same steps** (12 months, less the field, equal amounts; field = Hold's and Sell's; `sell
markets`; the US and HK rules didn't change):

| | CN before | CN since stage 43 | US | HK |
|---|---:|---:|---:|---:|
| weakest 30% by the live measure | +1.2 (0.5) | +1.2 (0.4) | +0.6 (0.4) | +0.5 (0.2) |
| weakest tenth | +0.9 (0.4) | +0.6 (0.2) | +1.9 (0.7) | +2.7 (0.5) |
| 10 names | +1.8 (0.6) | +1.2 (0.4) | +4.7 (0.7) | +4.1 (0.6) |
| at most 2 a sector | +2.7 (1.2) | +1.3 (0.5) | +3.1 (0.6) | +3.4 (0.5) |
| momentum's top fifth out, no buffer | +3.5 (1.6) | +2.3 (1.1) | −3.7 (−1.8) | +2.4 (0.4) |
| the live list | +4.7 (2.1) | +3.8 (1.8) | −3.1 (−1.5) | +2.7 (0.4) |
| its typical name less the field's | +3.4 (1.8) | +2.3 (1.3) | −6.1 (−2.6) | −1.1 (−0.2) |
| without the field's top 5% | −1.6 (−0.9) | −2.6 (−2.1) | −7.4 (−2.5) | −7.1 (−2.4) |
| the field, equal amounts, less the fund | +4.1 (4.6) | +4.1 (4.6) | −0.2 (−0.1) | +5.4 (2.5) |
| the live list less the fund | +8.8 (3.8) | +7.9 (3.4) | −3.2 (−1.5) | +8.1 (0.9) |

HK's Sell led its fund mostly by the benchmark (its large and mid caps, equal amounts, led the Tracker Fund by +5.4);
the US's lagged its fund only after momentum's exclusion (+3.1 → −3.7: the year's strongest winners among the junk are
what rose; Asness 1997's reason for the exclusion). In all three, the names without the year's top winners lag: the
weakest names are skewed, a few rise a lot.

**(c) Losses.** CN's live list (12 months, less the 400) with E/P's losses treated four ways (variants of the same
history, run once each):

| a loss's E/P | list less the field | loss-makers on the list |
|---|---:|---:|
| ranked by its size (before stage 43) | +4.7 (2.1) | 64% |
| every loss tied at the bottom (the paper's sort and dummy) | +5.2 (2.5) | 64% |
| **its normal year's profit; a loss-making normal year at the bottom, tied (stage 43)** | +3.8 (1.8) | 34% |
| every name on its normal year | +3.2 (0.8) | 33% |

Broad groups in the 400 largest, 12 months less the field (names a month): loss-makers in cyclical sectors (research's
materials, energy and transport, 申万 有色金属, 钢铁, 基础化工, 建筑材料, 煤炭, 石油石化, 交通运输) 6.9, +3.8 (0.5);
other loss-makers 21.7, −2.8 (−0.8); loss-makers with a profitable normal year 18.5, +0.0 (0.0); with a loss-making
normal year or none 10.1, −2.6 (−0.5); profitable cyclicals 68.8, +3.8 (1.0); other profitable 293.2, −0.5 (−0.6). None
is significant; the signs are what the normal year predicts (a trough year isn't a dear price), and hog producers
(农林牧渔) aren't in the cyclical set (the research module's sectors).

**(d) Candidates for each market's Sell, named before they ran** (the weakest tenth of Hold's and Sell's field, 12
months less the field: mean (t) | typical name | share of cohorts behind; earlier and later halves of the cohorts). The
history has no failure logit, so safety couldn't be a candidate alone.

CN (81 cohorts; earlier 2019-01..2022-04, later 2022-05..2025-09):

| candidate | group | earlier | later |
|---|---|---|---|
| live before stage 43: E/P (TTM, a loss by its size) and turnover (30/365) | weakest tenth | +5.7 (2.2) \| +7.6 \| 38% | −3.7 (−2.0) \| −5.2 \| 71% |
| | momentum's top fifth out | +5.9 (3.1) \| +7.3 \| 32% | −3.0 (−1.3) \| −4.4 \| 63% |
| | the 10 names | +6.3 (2.2) \| +6.2 \| 35% | +3.0 (1.0) \| +0.6 \| 44% |
| LSY value leg: E/P on the latest quarter | weakest tenth | +4.0 (2.7) \| +2.8 \| 35% | −0.5 (−0.1) \| −2.6 \| 46% |
| | momentum out | +5.2 (3.3) \| +4.2 \| 32% | −0.4 (−0.1) \| −2.2 \| 46% |
| | the 10 names | +2.5 (1.3) \| +1.8 \| 42% | −7.7 (−0.9) \| −5.7 \| 56% |
| LSY turnover leg: abnormal turnover 20/250 | weakest tenth | +2.8 (1.2) \| +3.6 \| 50% | −1.6 (−1.0) \| −2.1 \| 68% |
| | momentum out | +3.1 (1.2) \| +3.9 \| 48% | −2.0 (−1.3) \| −2.3 \| 66% |
| | the 10 names | +0.3 (0.1) \| +1.5 \| 57% | −3.0 (−0.8) \| −1.7 \| 66% |
| LSY both legs, the paper's inputs, ranks averaged | weakest tenth | +5.7 (1.7) \| +7.8 \| 38% | −4.3 (−2.3) \| −5.3 \| 63% |
| | momentum out | +5.8 (2.2) \| +7.0 \| 35% | −3.2 (−1.7) \| −4.0 \| 68% |
| | the 10 names | +2.7 (1.3) \| +3.1 \| 45% | −1.2 (−0.8) \| −3.0 \| 56% |
| live, losses on the normal year (c; the rule since stage 43) | weakest tenth | +4.9 (1.5) \| +5.8 \| 45% | −3.7 (−1.5) \| −5.8 \| 63% |
| | momentum out | +5.2 (2.0) \| +6.4 \| 35% | −2.2 (−0.9) \| −4.6 \| 61% |
| | the 10 names | +1.9 (0.9) \| +3.0 \| 52% | +5.7 (1.6) \| +1.7 \| 44% |
| the whole score (S&P DJI's QVM worst decile) | weakest tenth | +4.1 (1.1) \| +0.4 \| 42% | −3.4 (−0.9) \| −4.3 \| 73% |
| | momentum out | +4.2 (1.1) \| +0.6 \| 45% | −3.5 (−1.0) \| −4.4 \| 73% |
| | the 10 names | +8.1 (2.0) \| −0.1 \| 40% | −1.8 (−0.3) \| −4.3 \| 63% |

US (93 cohorts; earlier 2018-01..2021-10, later 2021-11..2025-09):

| candidate | group | earlier | later |
|---|---|---|---|
| live: value, quality (safety at the middle) | weakest tenth | −1.0 (−0.3) \| −2.5 \| 61% | +4.7 (1.6) \| +2.1 \| 30% |
| | momentum out | +1.2 (0.3) \| −1.3 \| 52% | −1.2 (−0.6) \| −3.0 \| 55% |
| | the 10 names | −1.4 (−0.4) \| −6.1 \| 59% | −4.6 (−3.2) \| −6.2 \| 74% |
| the whole score | weakest tenth | +1.3 (0.7) \| +0.3 \| 46% | −2.7 (−2.4) \| −3.4 \| 68% |
| | momentum out | +1.5 (0.8) \| +0.5 \| 43% | −3.6 (−2.6) \| −3.9 \| 79% |
| | the 10 names | +2.8 (0.8) \| +1.0 \| 48% | −5.6 (−2.0) \| −5.7 \| 62% |
| value family | weakest tenth | +1.5 (0.3) \| +1.8 \| 46% | +1.5 (0.3) \| +0.7 \| 40% |
| | momentum out | +2.5 (0.9) \| +2.7 \| 48% | −2.4 (−0.7) \| −0.2 \| 55% |
| | the 10 names | +1.0 (0.3) \| +3.2 \| 52% | −1.8 (−0.4) \| +0.8 \| 47% |
| quality family | weakest tenth | −5.1 (−4.3) \| −4.9 \| 87% | +5.7 (2.0) \| +5.1 \| 32% |
| | momentum out | −4.0 (−2.2) \| −2.4 \| 80% | +3.4 (1.6) \| +3.7 \| 40% |
| | the 10 names | −6.0 (−2.1) \| −3.9 \| 67% | −0.2 (−0.2) \| +1.0 \| 60% |

HK (109 cohorts; earlier 2016-10..2021-03, later 2021-04..2025-10):

| candidate | group | earlier | later |
|---|---|---|---|
| live: value, quality (safety at the middle) | weakest tenth | +8.0 (0.9) \| +2.1 \| 44% | −2.5 (−0.6) \| −5.4 \| 69% |
| | momentum out | +7.0 (0.8) \| +0.1 \| 56% | −4.2 (−1.0) \| −3.3 \| 64% |
| | the 10 names | +15.2 (1.4) \| +4.7 \| 41% | −9.6 (−2.3) \| −6.8 \| 73% |
| the whole score | weakest tenth | +1.2 (0.3) \| −4.2 \| 54% | −3.6 (−1.4) \| −2.8 \| 65% |
| | momentum out | +1.4 (0.4) \| −4.2 \| 54% | −3.5 (−1.3) \| −2.5 \| 65% |
| | the 10 names | +14.2 (1.8) \| −3.7 \| 37% | −3.4 (−0.9) \| −4.5 \| 60% |
| value family | weakest tenth | +11.2 (2.4) \| +8.8 \| 26% | −4.4 (−0.9) \| −7.1 \| 76% |
| | momentum out | +9.4 (3.0) \| +7.7 \| 31% | −10.6 (−4.5) \| −5.5 \| 85% |
| | the 10 names | +12.0 (2.4) \| +9.8 \| 26% | −11.6 (−4.9) \| −6.5 \| 91% |
| quality family | weakest tenth | +6.2 (1.0) \| +0.9 \| 50% | −3.5 (−1.1) \| −3.8 \| 64% |
| | momentum out | +4.9 (1.0) \| −2.3 \| 46% | −3.8 (−1.1) \| −3.4 \| 64% |
| | the 10 names | +5.8 (1.2) \| +0.8 \| 54% | −7.0 (−1.7) \| −5.8 \| 71% |

The choice, by the rule set before these ran (written into PLAN.md entry 43 with the results): a group shows that its names lag when, in the
earlier half, its mean and its typical name are both below the field's; the one that lagged most is chosen and
checked once on the later half. CN: no group lagged in the earlier half (every candidate led, +2.8 to +5.9). HK: none
either (+1.2 to +11.2). US: the live measure's weakest tenth (−1.0, typical −2.5) and the quality family's (−5.1,
−4.9; momentum out −4.0, −2.4) did; quality lagged most, and the later check reverses it (+5.7, t 2.0; +3.4 momentum
out). The US's live 10 names lagged in both halves (−1.4 and −4.6, typical −6.1 and −6.2), but its group didn't
(+4.7 later) and the 10 don't stay close to it: the lag is the draw's (momentum's exclusion, above), not the measure's.
Every market's halves point opposite ways, so the earlier and later years are two regimes rather than a test: the
earlier years (2016/2018/2019 to 2021-22) favoured the expensive and the weak, the later ones didn't. Neither half was
unseen: the review of 2026-11-29 ran the whole period.

**The rule after stage 43, CN's history** (stage 27's frames with c_ep8 kept; scores unchanged, largest difference 0;
Buy, the families and the US and HK unchanged):

| CN (81 windows, 2019-01..2025-09; after costs, the fund with dividends) | before (section 34) | after |
|---|---:|---:|
| Sell over the fund, a year | +6.4% | +5.5% |
| windows with Sell ahead of the fund | 63% | 59% |
| Sell's 10th / 90th percentile over the fund | −14.7 / +30.1 | −18.3 / +33.6 |
| Sell's own mean 12-month return (fund +6.6%) | +13.0% | +12.1% |
| Sell's volatility (fund 18.9%) | 26.6% | 30.4% |
| Sell's largest fall, overlapping portfolio (fund −36.5%) | −40.5% | −47.8% |
| Hold over the fund (windows ahead) | +0.6% (59%) | +0.8% (58%) |

**Today's names** (the snapshot of 2026-12-03, rebuilt as a review with the 2026-12-01 ratings in the buffer; the old
rule on the same data gives the live list but for 2 names of data drift since 12-01): out 温氏股份 and 牧原股份 (hog
producers' trough-year losses: normal-year P/E 29.1 and 18.1), 软通动力 (a loss, normal-year P/E 29.7) and 芯原股份
(a loss in a loss-making normal year: now tied with the other such losses, and 电子's two places go to 盛科通信 and
华虹宏力, which trade more above their usual); in 华虹宏力 (P/E 449), 中国稀土 (123), 麦格米特 (3,200) and 斯菱智驱 (293).
Hold unchanged.

  uv run --group backtest python -m backtest.turn rest   # the other A-shares' volume, to the packages (~50 min, Baostock)
  uv run python -m backtest.lsy panel                    # every A-share's month ends: data/backtest/lsy_cn.pkl (~5 min)
  uv run python -m backtest.lsy factors                  # the rebuilt factors against the published ones, by year
  uv run python -m backtest.sell steps|markets|extras|losses|candidates
  uv run python -m backtest.qvm frame cn && uv run python -m backtest.qvm run cn

## 44. Stage 44: the US score, where its skill went and the faults found (2026-12-05; backtest/us_score.py, backtest/panel.py, backtest/fetch.py sec-balance)
Finding S4 of docs/reviews/REVIEW-2026-11-29.md: the US score's top fifth trailed its bottom fifth (−4.0 points a year
over 12 months, rank correlation 0.00). The candidates were written down before any result ran (PLAN.md, Status "Stage
44"), except cash backing's scale, named after the first run showed its rank correlation (said so where it is used).
Points of 12-month return a year; top fifth − bottom fifth within peer groups (each name's percentile among its peers,
as the score ranks); the return less its peer group's mean; t Newey-West with 12 lags (overlapping windows: still
flattering); formation months 2018-01..2025-10 (94).

**(b) The faults, one at a time** (each row adds one change to the row above; the same SEC, price and frame data,
today's copy, except the first row):

| US frame | names 2018-01 / 2022-01 / 2026-09 | score equal (t) | value-weighted | rank corr (t) | quality equal | low vol. equal |
|---|---|---:|---:|---:|---:|---:|
| as of stage 43 (snapshots of 2026-10-22) | 363 / 636 / 764 | −4.5 (−1.9) | −1.0 | 0.00 (−0.1) | −7.7 | −14.2 |
| the same code on today's data | 420 / 673 / 773 | −4.1 (−1.8) | −0.7 | 0.01 (0.2) | −7.7 | −14.1 |
| the history's books fixed (panel.us_books) | 725 / 786 / 772 | −3.5 (−1.1) | +2.0 | 0.01 (0.6) | −5.0 | −9.9 |
| + the latest report whole, EBIT/EV from SEC, cash backing over assets | 725 / 786 / 772 | −2.3 (−0.8) | +8.7 | 0.02 (0.9) | −4.6 | −10.0 |

- **The history's books** (backtest/panel.us_books). The snapshots took their annual reports from history.us_books,
  which keeps a stock's own P/B history comparable: it leaves out a year with a book at or below 0, every year before a
  share or book jump (a later stock-paid merger), and every year without SEC's shares-outstanding tag. A month end's
  figures need none of that, and the live build keeps all three. Of the 796 live names of 2026-10-18, 118 were missing
  from the history's last snapshot, 15 of the 100 largest: META, BRK.B, XOM, V, MA, PM, ACN, CME, UPS, CMCSA, REGN
  (68 never tag the count: 63 tag the diluted weighted count, used now; V, BRK.B, BP, BIDU and STZ tag neither and
  stay out), MCD, AZO, LOW, TDG (book at or below 0: dropped or scored on an older year with its share count), PANW,
  LITE, PBR (a later jump cut the years before). 2018-01 held 363 names of the 800. Now 746 of the 796 are in, 2018-01
  holds 725, and the rest of the gap is foreign banks without a revenue tag (HSBC, NVS, SAN, SMFG) and the five
  above. On the same latest period the history's figures match the live build's: profit, revenue, gross profit, cash
  flow, equity and assets 96-100% within 1% (581 names); 164 names' latest period is older in the history, 151 of them
  Yahoo-filled foreign filers whose half-years the SEC history doesn't have.
- **The latest report whole.** `groupby("code").last()` took each column's newest non-blank value, so a 10-Q without
  gross profit got an older quarter's (gross profit ÷ assets on an old numerator): 10-15% of names a month (137 of
  878 on 2026-09-30). Each stock's latest annual and quarterly report is now taken whole; its gross profit missing
  is missing (gpa coverage 82% → 76%).
- **52/53-week years** (history.us_annual, shared with the live build): a fiscal year ending in the first days of
  January shared its label with the next year to December 31 and was dropped as its duplicate (JNJ's 2016 and 2022;
  114 company-years, 29 companies). The year is now the year a week before the end. Live, the 8-year ROA of 16 names
  changes (JNJ, CDNS, LHX, ILMN, TDY, ...); no list does.
- **Cash backing's scale** (signals.CASH_SCALE): over revenue it had no source; Sloan (1996), Hribar and Collins
  (2002) and QMJ scale accruals by total assets. Named after the first run showed its rank correlation, so the change
  rests on the source's scale alone. On the frame with the books fixed (third row): over revenue equal −0.3 (t −0.1),
  value +2.6, rank corr −0.03 (t −3.1); over assets +2.5 (1.0), +13.7 (2.7), 0.00 (−0.2) (the final frame: +2.6,
  +13.8, the table below). Earlier half rank corr −0.02 → +0.01, later −0.04 → −0.01. Its top fifth holds loss-makers
  either way (36% over revenue, 33% over assets; 11% of the market). CN and HK keep revenue: their flows are year to
  date, and peers often stand on different lengths (on 28 of 93 CN month ends under 90% of the names share one, as few
  as 52%; in HK half the month ends, typically 64%), which revenue over the same months cancels and assets wouldn't.
- Checked without a fault: the dates (every SEC row carries its first filing date; the 677 annual rows filed over 400
  days after their year end are earlier years first filed as comparatives after a listing, the conservative date),
  ADR units (the latest count per listed unit maps every year), currencies (flows at the month's FX, as before),
  financials (us_financial), missing components at the middle. Not fixable here: delisted US names (no free price;
  stage 27's correction for the lists), today's sectors on past dates, and 20-F filers' half-years.
- **CN and HK (e):** the books step, the year label and the mixing are US code. HK's and CN's history holds every one
  of the 100 largest live names (one recent HK listing aside). Their cash backing keeps revenue.

**(a) Where it is, after the fixes** (`us_score where`):

| | equal | t | value-weighted | t | rank corr | t |
|---|---:|---:|---:|---:|---:|---:|
| E/P | −3.2 | −0.9 | +0.1 | 0.0 | 0.02 | 0.5 |
| B/P | −1.1 | −0.3 | +5.6 | 0.9 | −0.01 | −0.3 |
| S/P | +1.7 | 0.4 | +4.5 | 1.0 | 0.03 | 0.6 |
| EBIT/EV (new here) | −0.4 | −0.1 | +3.9 | 0.7 | 0.03 | 0.7 |
| normal-year E/P | +3.0 | 1.0 | +16.5 | 3.0 | 0.06 | 2.1 |
| **value** | −0.9 | −0.2 | +6.6 | 1.0 | 0.02 | 0.4 |
| gross profit ÷ assets | −3.3 | −1.0 | −4.3 | −0.7 | 0.02 | 0.7 |
| cash backing | +2.6 | 1.1 | +13.8 | 2.7 | 0.00 | −0.2 |
| 8-year ROA | −1.6 | −0.4 | +5.9 | 1.1 | 0.00 | 0.1 |
| low volatility | −10.0 | −1.9 | −16.7 | −1.9 | 0.00 | −0.1 |
| net issuance | +0.6 | 0.2 | −2.3 | −0.3 | 0.06 | 2.0 |
| **quality** | −4.6 | −1.4 | −5.8 | −0.9 | 0.02 | 0.7 |
| 12-1 momentum | +0.6 | 0.2 | +8.5 | 1.7 | 0.00 | 0.1 |
| **momentum** | +1.2 | 0.3 | +6.1 | 1.0 | 0.00 | 0.1 |
| **score** | −2.3 | −0.8 | +8.7 | 1.7 | 0.02 | 0.9 |
| score, without each date's top 1% of returns | +0.9 | 0.5 | +11.7 | 2.7 | 0.03 | 1.3 |
| score, without each date's top 5% | +3.9 | 2.5 | +11.9 | 2.8 | 0.05 | 2.3 |
| score, earlier half (2018-01..2021-10) | −7.5 | −2.2 | +4.7 | | −0.03 | |
| score, later half (2021-11..2025-09) | +2.5 | 1.5 | +12.6 | | 0.07 | |
| score, larger half by size / smaller half | −0.7 / −2.6 | | +8.9 / −2.6 | | 0.04 / 0.01 | |

- The year's largest winners carry it (a diagnostic of where the spread comes from, not a result to quote: trimming
  winners after the fact flatters any ranking): 42% of each date's top 1% of 12-month returns sat in the score's bottom fifth
  among their peers, 10% in its top fifth; without the top 5% the score leads (+3.9, t 2.5; value-weighted +11.9, t
  2.8) and quality leads (+3.5, t 1.8). Low volatility is the largest drag (−10.0 equal, −16.7 value-weighted) and
  turns positive without the top 5% (+2.7).
- By formation year the score swings from −16 (2020: the 2020-21 junk rally, quality −20, momentum −19) to +9 (2025);
  by sector no group carries it alone (Basic Materials, Energy, Finance negative; Utilities, Real Estate positive).
- Larger names show the skill value-weighted (+8.9), the smaller half doesn't (−2.6).

**(a) Against published series, the same months** (`us_score published`; the next month's return, top fifth − bottom
fifth within peers, 12 × the monthly mean, 2018-02..2026-09, 104 months; funds' returns from Yahoo, fetched once,
data/backtest/published/us_factor_etfs.csv.gz; French's momentum factor not downloaded: it needs your OK):

| ours (equal-weighted) | a year | correlation with | published, a year (t) |
|---|---:|---|---:|
| value family | −2.9% | French HML 0.77 | HML −0.6% (−0.1); VLUE − SPY −0.2%; IWD − IWF −5.9% (−1.3) |
| EBIT/EV | −3.1% | HML 0.59 | |
| 12-1 momentum / momentum family | +5.0% / +2.2% | MTUM − SPY 0.71 / 0.65 | MTUM − SPY +0.7% (0.2) |
| low volatility | −9.2% | SPLV − SPY 0.72 | SPLV − SPY −7.1% (−1.8); USMV − SPY −5.1% (−1.8) |
| quality family | −3.6% | QUAL − SPY 0.27 (QMJ 0.67 in section 33) | QUAL − SPY −0.7%; QMJ +1.0%, RMW +1.9% (section 33) |

Every measure moves with its published series month by month, and every published US tilt earned about nothing or
lost over these months; low volatility lost most in both. So the US score's missing skill is the decade's, not a
measurement fault: the published factors themselves had no premium in large US stocks over 2018-2026, and the year's
largest winners, which the published factors also miss (volatile, expensive, low-quality names), carry the negative
spreads. Hou, Xue and Zhang ("Replicating anomalies", RFS 2020) and Jensen, Kelly and Pedersen (JF 2023) find the
long-run premia mostly among small stocks and over decades; eight years of large caps can't show them.

**(c) The components the history lacked.** EBIT/EV is now in the US history: operating income (trailing 12 months)
and EV = market value + debt + minorities + preferred stock − cash and short-term investments, from each 10-Q/10-K
as first filed (backtest/fetch.py sec-balance: 1,167 companies' SEC companyfacts, once, paced, parsed in memory;
data/backtest/us_balance.csv.gz, 36,471 period ends). Against the live build's Yahoo figures on the same latest
quarter (533 names): EBIT equal in all, cash 85% within 5%, debt a median 13% below Yahoo's (Yahoo's total debt
counts leases), EV 79% within 5% and 93% within 20%, and EBIT/EV's ranks correlate 0.98 (447 names). Present on 61%
of the frame's rows (non-financials with a 10-Q/10-K and a cash line; 20-F filers have none). Forward E/P and the
revisions: no free dated US consensus was found (one search: FactSet's point-in-time set on AWS Data Exchange is
listed free but needs an AWS account and a subscription, yours to decide; I/B/E/S and Capital IQ are paid). Our own
weekly consensus starts 2026-10-19 and the month-end snapshots are kept from 2026-10-31 (stage 33), so the first
12-month result for forward E/P is due 2027-10-31, for the revisions (which need the consensus 91 days earlier)
2028-01-31; a few years of them are needed before a spread means anything.

**(d) Decided.** The faults are fixed (the books, the latest report, the year label, cash backing's scale). No other
method change: no candidate has evidence for large US stocks held 12 months that our history could add to, and the
published tilts' flat decade is no reason to drop them (rule 12; a tilt towards the index is not the answer, your
2026-10-31 decision). The US page's 预期 lines read the rerun below at once after the merge; stage 45 words them
(entry 45 now says what this stage found).

**The history rerun** (93 windows, 2018-01..2025-09, after costs, SPY with dividends):

| US | as of stage 43 | old code, today's data | after stage 44 |
|---|---:|---:|---:|
| 20 names over SPY (windows ahead) | +3.8% (55%) | +4.1% (54%) | **−2.9% (29%)** |
| 10th / 90th percentile over SPY | −9.6 / +18.4 | −8.4 / +20.4 | −14.1 / +8.2 |
| by sub-period 2019-20 / 2021-22 / 2023 / 2024-26 | −0.7 / +2.0 / +6.5 / +13.9 | +0.4 / +3.5 / +5.1 / +13.8 | −10.7 / −1.6 / −0.1 / +3.6 |
| largest fall, overlapping portfolio (SPY −23.9%) | −25.0% | −24.6% | −26.6% |
| neutral basket over SPY (ahead) | +3.0% (65%) | +2.7% (56%) | −1.6% (34%) |
| the 20 names over the basket (ahead) | +0.8% (39%) | +1.5% (44%) | −1.4% (39%) |
| Hold over SPY (ahead); volatility (SPY 16.4%) | −5.6% (35%); 14.2% | −6.1% (33%); 13.9% | −7.2% (32%); 13.8% |
| Sell over SPY (ahead); volatility | −5.2% (32%); 21.8% | −6.1% (30%); 21.0% | +4.4% (44%); 23.5% |
| Sell with the bankruptcies put back (Nasdaq returns) | −5.6% | −6.5% | +3.8% |
| family check, top − bottom fifth: value / quality / momentum / score | +0.2 / −7.9 / −0.1 / −4.6 | +1.8 / −7.7 / −0.9 / −4.1 | −1.0 / −4.7 / +1.2 / −2.3 |

The neutral basket (every buyable name of the 20's sectors in equal amounts) trailed SPY once the universe held the
large names it had lost: equal weights trailed cap weights in this decade, as the published equal-weighted S&P 500
did (RSP − SPY over the same 93 windows −3.6% a year, ahead 27%). The old +2.7% to +3.0% came from the faulty
universe, and so did most of the old 20 names' lead. The Sell list now leads SPY on average (the year's winners
among the junk, as in section 43: its 90th percentile is +37.8).

**Today's names** (the live snapshot of 2026-12-05 rescored with the code before and after, the 2026-12-01 ratings in
the buffer; the rescored "before" equals the snapshot's score for every name): Buy: out Ameriprise (cash backing's
percentile 0.85 → 0.59: its total assets carry clients' separate accounts, so its cash surplus is small against them;
score rank 13 → 29) and Sanofi (0.77 → 0.61; rank 23 → 25); in Corebridge (Ameriprise's sector place, next by score)
and Encompass Health (0.62 → 0.83; rank 26 → 20). Hold: out Costco (cash backing 0.23 → 0.81, rank 374 → 238) and Con
Edison (rank 297 → 276), which rose out of Hold's middle band (36%-64% of the ranks for a current Hold), and Mondelez
(quality 0.65 → 0.52, rank 385 → 483), whose place went to steadier names; in Illinois Tool Works, Realty Income and
Southern. Sell unchanged. The year label changes 16 names' 8-year ROA and no list.

  uv run python -m backtest.fetch sec-balance            # US operating income, debt, cash by filing date (~10 min, SEC)
  uv run python -m backtest.run build us && uv run python -m backtest.qvm frame us && uv run python -m backtest.qvm run us
  uv run python -m backtest.us_score where|published     # the tables above

## 45. Stage 45: what to expect, on fair comparisons (2026-12-05; stockreport/baskets.py, backtest/qvm.py)
Findings S3 and S5 of docs/reviews/REVIEW-2026-11-29.md. No score or list rule changed. Frames: CN as rebuilt in stage
43 (its c_ep8), the US as in stage 44, HK as in stage 30. Definitions: PLAN.md "What to expect" (the basket is the
list's sector places over every name it could be drawn from; the broad group at the same places; 95% intervals from a
circular block bootstrap in blocks of 24 months, fixed before any was computed). Points of 12-month return a year, mean
[95% interval] share of windows ahead; list, basket and group after one round trip of costs, the fund without. The broad group leaves out the other ratings' names (not the bench, which `track` doesn't record). CN 81
windows (formed 2019-01..2025-09), US 93 (2018-01..2025-09), HK 108 (2016-10..2025-09).

| market, rating | list − basket | list − fund | typical − basket's | group − basket | basket − fund |
|---|---|---|---|---|---|
| CN buy | +0.6 [-2.5, +4.1] 58% | +3.5 [+0.7, +6.2] 70% | +3.8 [+1.3, +6.9] 77% | +0.7 [-1.4, +3.2] 62% | +2.9 [+0.5, +5.2] 67% |
| CN hold | +1.2 [-6.0, +7.9] 60% | +0.8 [-14.9, +15.5] 58% | +2.0 [-2.3, +6.3] 54% | +2.0 [+0.3, +3.9] 64% | -0.4 [-9.4, +7.8] 53% |
| CN sell | +0.4 [-4.8, +6.3] 49% | +5.5 [+1.6, +8.6] 59% | +0.1 [-4.5, +4.8] 52% | +0.2 [-3.4, +4.2] 48% | +5.1 [-1.3, +11.5] 60% |
| US buy | -1.4 [-4.5, +1.4] 39% | -2.9 [-7.6, +1.3] 29% | +1.3 [-2.0, +4.1] 55% | -0.6 [-3.2, +1.5] 40% | -1.6 [-4.5, +2.2] 34% |
| US hold | -1.8 [-5.2, +1.0] 43% | -7.2 [-12.4, -2.3] 32% | +0.1 [-2.6, +2.4] 53% | +0.0 [-0.6, +0.8] 54% | -5.4 [-8.5, -2.4] 24% |
| US sell | +5.2 [-5.3, +17.7] 46% | +4.4 [-6.0, +17.7] 44% | -5.6 [-12.2, +0.3] 34% | +2.8 [-3.7, +11.6] 49% | -0.7 [-3.2, +1.3] 41% |
| HK buy | +3.6 [+0.3, +7.1] 71% | +3.6 [-1.6, +8.5] 60% | +4.0 [+0.1, +8.7] 62% | +3.0 [-0.4, +6.4] 68% | -0.0 [-3.5, +4.1] 41% |
| HK hold | -3.8 [-8.6, +1.0] 37% | -2.9 [-8.6, +2.7] 40% | -0.9 [-3.6, +1.7] 42% | -1.6 [-3.4, +0.3] 37% | +1.0 [-2.9, +5.1] 46% |
| HK sell | +1.7 [-9.8, +17.8] 39% | +4.3 [-10.7, +25.3] 37% | -1.3 [-10.2, +11.0] 39% | +1.0 [-7.7, +13.3] 39% | +2.6 [-2.0, +8.1] 46% |

The score's rank correlation with the next 12 months, each formation month with 12 months (CN 81, US 94, HK 109): CN
+0.079 [+0.036, +0.131], US +0.020 [-0.030, +0.068], HK +0.082 [+0.030, +0.132].

- **Most of the lead isn't stock picking (S5).** CN's Buy list leads CSI 300 by +3.5, of which its basket alone is
  +2.9; the picks add +0.6, not proven. HK's basket matched the Tracker Fund, and its +3.6 over it is the picks, whose
  interval over the basket (but not over the fund) is above zero. The US basket trailed SPY by 1.6 (equal weights
  trailed cap weights, section 44), and the picks trailed the basket by 1.4, neither proven.
- **Intervals above zero:** HK Buy over its basket (+0.3 at the low end, on about 4.5 blocks: still narrow), CN Buy
  over the fund, CN Sell over the fund (its basket's own lead, +5.1, not proven). Hold: no list differs from its basket;
  the US Hold list and its basket trailed SPY. Sell: no list differs from its basket.
- **The typical name** reads differently from the mean where returns are skewed: CN Buy's typical name led its
  basket's by +3.8 while the mean led by +0.6; the US Sell's typical name trailed by 5.6 while the mean led by 5.2.
- **S3's limit stands:** with about 8 independent years the intervals are wide (Sell: about ±5 to ±18), so a real
  difference of a few points a year can't be told from zero. The live record (`track`) needs 48 finished 12-month
  cohorts for its own interval.
- **US Sell on stage 44's frame** (`backtest.sell candidates`, rerun because stage 43's US sentence was measured on the
  old frame): the live measure's weakest tenth +4.8 then +3.0 against the field (earlier, later halves); without
  momentum's top fifth, the group the names are drawn from, +5.1 then −0.0, its typical name −4.5 then −2.0; its 10
  names +13.5 then −1.0 (stage 43: −1.4 and −4.6). No candidate's weakest tenth lagged on the mean in both halves; the
  page says that, and that the typical name was weak in both. The group's typical name also trails its basket's (−4.1,
  interval below zero; on the page's table). CN's candidates are unchanged (same frame); HK's too.
- **HK Buy's one concluded figure is marginal** (stage review, rerun here): its lower bound over the basket is +0.51
  with blocks of 12 months, +0.28 with 24 (the one set before the results), +0.14 with 30 and −0.00 with 36; CN Buy over
  the fund runs the other way (−0.2 with 12, +0.7 with 24). The block stays as set; the page's note says a concluded
  figure can be chance among the nine.

  uv run python -m backtest.qvm run cn|us|hk     # the comparisons, into data/history/expect.json
  uv run python -m backtest.sell candidates



## 47. Stage 47: the DCF on the forecasts, profit to cash, one basis for the rate (2026-12-07; backtest/forecast.py, backtest/fresh.py, backtest/combine.py)
Findings R1-R3 of docs/reviews/REVIEW-2026-12-06.md. The rules: PLAN.md "Forecast" and "Valuation and target price",
both "Since stage 47". Commands: `uv run python -m backtest.forecast split|fade|margins|reinvest|members [--market M]`.

### The untouched sample (drawn before any result ran; not opened)
`uv run python -m backtest.fresh draw --seed 47` (data/backtest/bench/sample_fresh47.csv): 20 companies a market from
the members' snapshot of 2026-12-06, none in the bench, stage 42's held-out companies or stage 42b's fresh sample, nor an
issuer of one; the first 20 by sha256("47:<market>:<code>"). Seed 47. Its results stay unopened until stage 49's check.
- CN: 002353, 601991, 688114, 300346, 600909, 688411, 600989, 600236, 002409, 600566, 688578, 600498, 002261, 000062,
  000429, 300972, 002463, 600141, 600388, 601208
- HK: 01316, 02096, 00867, 00189, 00027, 02696, 01658, 03306, 02590, 00772, 09868, 00836, 01359, 03931, 00917, 03393,
  03900, 02157, 00152, 00179
- US: SPG, ABEV, SNA, IFF, PEP, XOM, HLT, LPLA, LH, EL, ARES, TEAM, LAMR, ES, APP, SITM, JAZZ, SOFI, PSA, GD

### (a) Every forecast year, and a year only the EPS forecast reaches (`split`)
No free long-term growth estimate exists: Yahoo's earningsTrend has 0q, +1q, 0y and +1y only, and Nasdaq's and
Eastmoney's pages stop at their years. So the US and HK forecast is Yahoo's two years of revenue and EPS, then Nasdaq's
further EPS years with 3 estimates or more; CN's is Eastmoney's three of both. How should a year with an EPS forecast
and no revenue forecast split into revenue and margin? Where Eastmoney gives three years of both (134 companies of the
bench's frozen CN and HK sheets), each rule's third-year revenue growth against the analysts' own, from the first two
years' revenue and all three years' EPS (log errors; fast growers: second-year revenue growth over 28%; margin moving:
second-year EPS and revenue growth more than 10 points apart):

| rule | companies | median |error| | 90th pct | median error | fast growers (17) median | fast mean | margin moving (43) median |
|---|---|---|---|---|---|---|---|
| net margin held: revenue grows as the profit does | 134 | 0.037 | 0.159 | 0.036 | 0.150 | 0.153 | 0.112 |
| the year before's split of profit growth kept (revenue's share in 0-1) | 134 | 0.012 | 0.062 | -0.005 | 0.048 | 0.064 | 0.036 |
| the year before's revenue growth | 134 | 0.011 | 0.052 | 0.004 | 0.052 | 0.078 | 0.021 |
| the fade's step from the last revenue year (F1) | 134 | 0.009 | 0.045 | 0.000 | 0.022 | 0.051 | 0.012 |
| the fade's step, no faster than the profit (chosen) | 134 | 0.009 | 0.033 | -0.002 | 0.022 | 0.032 | 0.012 |

The first version (net margin held) was chosen before this measurement; the spot checks showed its fault (Amazon's
FY2028 revenue +32% from its EPS, about 14% on the fade: its margin widens) and the five rules were then measured
together. The chosen rule is the fade's own step, no faster than the profit: the same median as the fade alone and the
smallest tails (the fade alone overshoots after an extreme year: Cambricon's 107% for the analysts' 64%, after 121%).
A limit of the test: the analysts' third year is Eastmoney's, CN and HK companies only; Nasdaq's US years can't be
tested this way (no US revenue consensus past Yahoo's second year).

### (b) The fade against outcomes (`fade`)
(Since stage 51 F1 no longer sets the path: growth after the forecasts keeps the share companies have kept, section 51,
"How long fast growth lasts".)

Stage 38's history, the first n years' realized growth taken as a perfect forecast (n = 3 CN, 2 US and HK, the
consensus's reach), then each rule to year 10 (HK 7) against what the company did; failures kept at their last revenue.
Median log error of the year-10 revenue, and revenue summed over all companies predicted over done (90% range):

| market | group | companies | F1 (chosen) | F2 | comparables' mean | F1 summed | comparables summed |
|---|---|---|---|---|---|---|---|
| CN | all | 1162 | -0.13 | -0.07 | +0.47 | 3638 (97-10498) | 1.27 (1.18-1.38) |
| CN | largest tenth | 116 | -0.17 | -0.17 | +0.13 | 1.02 (0.79-1.40) | 0.94 (0.83-1.08) |
| CN | year n 20%+ over GDP | 285 | +0.79 | +1.13 | +0.56 | 8886 | 1.32 |
| US | all | 950 | +0.07 | +0.10 | +0.36 | 26694 | 1.75 (1.32-2.25) |
| US | largest tenth | 93 | +0.16 | +0.16 | +0.13 | 1.37 (1.08-1.83) | 1.03 (0.92-1.16) |
| US | year n 20%+ over GDP | 205 | +0.93 | +1.40 | +0.64 | 45086 | 1.92 |
| HK | all | 986 | +0.16 | +0.15 | +0.36 | 128 (9-296) | 1.09 (0.83-1.39) |
| HK | largest tenth | 105 | +0.03 | +0.06 | +0.15 | 1.37 (1.15-1.66) | 1.05 (0.95-1.17) |
| HK | year n 20%+ over GDP | 249 | +1.45 | +1.87 | +0.58 | 353 | 1.37 |

F1 is closer at the median in every market and for every size; summed, a few explosive perfect-foresight starts (a
realized year of +300%) dominate, which the limits on a path cap in the DCF and analysts' forecasts don't show. After a
year 20% or more over GDP F1 overshoots more than the comparables do: a realized year is noisier than a forecast (the
known weakness of stage 38's test), so this is where the limits and the comparable spread matter. F2 (Damodaran's
growth held to year 5, then equal steps) is no better at the median and worse after fast years. Damodaran's three
stages were read (Investment Valuation, ch. 12; his paper on valuing young companies): high growth, a transition and
stable growth, the transition's length the analyst's call; equal steps over the years left to 10 is the simplest form.

### (c) Margins after a gap (`margins`)
Gaps of 6 points or more from the own 8-year median (10 years on: from the 5 years before, the only anchor with start
years that far back), the median share kept, net of the market's drift (as reported in brackets):

| market | side | 3 years | 5 years | 10 years | companies (5 years) |
|---|---|---|---|---|---|
| CN | above | 0.60 (0.37) | 0.48 (0.20) | 0.48 (0.15) | 813 |
| CN | below | | 0.45 (0.69) | 0.47 (0.86) | 1695 |
| US | above | | 0.45 (0.52) | 0.38 (0.47) | 235 |
| US | below | | 0.10 | 0.09 | |
| HK | above | | 0.60 (0.40) | (no 10-year windows) | 293 |
| HK | below | | 0.54 | | |

Stage 37's shares to year 5 match (CN above: 0.51 at 5), but its rate after year 5 (0.875 a year) leaves 0.26 at year
10 where 0.48 was kept: what is left at year 5 stays. So the forecast holds year 5's share to year 10 (fade.HELD = 5).
The entry's question, a gap that rose while revenue grew faster than the median company's (M1): CN 0.41 against 0.48
for every gap at 5 years, the US 0.60 against 0.45, HK 0.54 against 0.60; with 20%+ growth CN 0.35. No consistent
sign across markets, so growth sets nothing. The target stays the own 8-year median: the anchor these shares are
measured on.

### (d) Profit to cash (`reinvest`)
US filers (SEC's annual figures, 2015-2026, the only table with capital spending): after revenue growth fell from 15%
or more to 5% or less, capital spending over revenue in that year and the next eight against the year before's
(medians, quartiles), and how far the sales-to-capital rule cut net reinvestment in the same year:

| growth before | growth after | company-years | companies | capex share, year 0 over the year before | capex share, year 1 over the year before | capex share, year 2 over the year before | capex share, year 3 over the year before | capex share, year 4 over the year before | capex share, year 5 over the year before | capex share, year 6 over the year before | capex share, year 7 over the year before | capex share, year 8 over the year before | the rule's net reinvestment, year 0 over the year before |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 15%+ | 5% or less | 585 | 455 | 1.15 (0.90-1.46; n 574) | 1.15 (0.83-1.59; n 538) | 1.13 (0.74-1.67; n 494) | 1.07 (0.73-1.50; n 362) | 1.00 (0.64-1.40; n 235) | 1.04 (0.67-1.54; n 202) | 1.12 (0.67-1.67; n 150) | 1.00 (0.68-1.50; n 80) | 1.12 (0.70-1.53; n 25) | 0.12 |
| 25%+ | 5% or less | 298 | 249 | 1.25 (0.92-1.64; n 290) | 1.26 (0.82-1.81; n 273) | 1.27 (0.79-1.92; n 254) | 1.15 (0.78-1.90; n 186) | 1.10 (0.66-1.51; n 119) | 1.03 (0.65-1.66; n 99) | 1.05 (0.65-1.75; n 74) | 1.00 (0.74-1.90; n 48) | 1.03 (0.70-1.53; n 17) | 0.06 |
| 15%+ | 0% or less | 377 | 309 | 1.20 (0.91-1.63; n 369) | 1.18 (0.81-1.66; n 347) | 1.15 (0.71-1.75; n 320) | 1.09 (0.61-1.70; n 228) | 1.02 (0.57-1.54; n 144) | 1.05 (0.61-1.84; n 122) | 1.19 (0.66-1.72; n 88) | 1.18 (0.72-1.72; n 43) | 1.08 (0.72-1.57; n 14) | 0.08 |

Capital spending doesn't follow a slowdown down: 1.00-1.15 times its share before it in each of the eight years
measured, the later ones on fewer companies (150 at 6 years, 80 at 7, 25 at 8). The old rule released 88% of the reinvestment at once. The floor (value.released) is the company's
own record, as the entry asks: its net investment over revenue in the last 3 years, falling by at most its largest
one-year fall in a slowdown year of the last 5, held to year 10 (the stage review asked whether the evidence reaches
that far: to year 7 on 80 or more companies, year 8 on 25). Its limits: the evidence is US capital spending, the floor
net investment (acquisitions as booked, so a serial acquirer's purchases count, and a lumpy year counts through the
3-year average: Lilly's 2023); CN and HK tables have no capital spending to test it on.

**Lilly**, the check case, its 10-Q to 2026-09-30 (nine months, $m, 2026 / 2025): purchases of property and equipment
8,437 / 5,294; acquired in-process R&D 7,541 / 2,381, expensed in the statement of operations (asset acquisitions; the
cash line 7,548); acquisitions net of cash 10,692 / 549; depreciation and amortization 1,588 / 1,411; stock pay 562 /
490; operating cash flow 27,420 / 13,588. In the forecast: IPR&D and R&D are inside operating profit (counted once);
plants and businesses bought are invested capital, so they are in the record (net investment 11.1%, 15.9%, 37.9%, 20.9%,
20.5% of revenue, 2021-2025), which starts the floor at 24.7% of revenue; its one slowdown year (2022) saw the share
rise, so it never falls, and reinvestment is 25.4bn in year 1 (the rule's 13.9bn) and 55.2bn by year 10. Our annual
table has no capital spending for Lilly in its fiscal years (the 10-Q has it): stage 48's data check.

### (e) Each market's members, one change at a time (`members`)
Value over price, value-weighted (the sum of values over the sum of market values), development and every other
member valued by the rules a researched company is (market.py); the first row is the main checkout's saved table
(read only), valued by the rules before this stage:

| market | step | group | valued | value over price | median |
|---|---|---|---|---|---|
| us | before stage 47 (main checkout, 2026-12-06) | non-financial | 697 | 0.48 | 0.47 |
| us | before stage 47 (main checkout, 2026-12-06) | financial | 79 | 0.90 | 0.95 |
| us | forecast years and fade | non-financial | 696 | 0.65 | 0.53 |
| us | forecast years and fade | financial | 79 | 0.90 | 0.95 |
| us | + margins held from year 5 | non-financial | 696 | 0.68 | 0.54 |
| us | + margins held from year 5 | financial | 79 | 0.90 | 0.95 |
| us | + reinvestment (all of stage 47) | non-financial | 683 | 0.55 | 0.41 |
| us | + reinvestment (all of stage 47) | financial | 79 | 0.90 | 0.95 |
| us | rate: his lowest premium | non-financial | 687 | 0.66 | 0.48 |
| us | rate: his lowest premium | financial | 79 | 1.05 | 1.13 |
| us | rate: his highest premium | non-financial | 678 | 0.44 | 0.32 |
| us | rate: his highest premium | financial | 79 | 0.76 | 0.81 |
| cn | before stage 47 (main checkout, 2026-12-06) | non-financial | 704 | 1.15 | 0.88 |
| cn | before stage 47 (main checkout, 2026-12-06) | financial | 72 | 2.35 | 2.02 |
| cn | forecast years and fade | non-financial | 703 | 1.13 | 0.83 |
| cn | forecast years and fade | financial | 72 | 2.35 | 2.02 |
| cn | + margins held from year 5 | non-financial | 702 | 1.18 | 0.86 |
| cn | + margins held from year 5 | financial | 72 | 2.35 | 2.02 |
| cn | + reinvestment (all of stage 47) | non-financial | 683 | 0.89 | 0.56 |
| cn | + reinvestment (all of stage 47) | financial | 72 | 2.35 | 2.02 |
| cn | rate: his lowest premium | non-financial | 695 | 1.11 | 0.72 |
| cn | rate: his lowest premium | financial | 72 | 2.95 | 2.52 |
| cn | rate: his highest premium | non-financial | 679 | 0.68 | 0.43 |
| cn | rate: his highest premium | financial | 72 | 1.81 | 1.56 |
| hk | before stage 47 (main checkout, 2026-12-06) | non-financial | 338 | 1.85 | 1.54 |
| hk | before stage 47 (main checkout, 2026-12-06) | financial | 33 | 2.90 | 2.87 |
| hk | before stage 47 (main checkout, 2026-12-06) | non-financial, China-based | 262 | 2.06 | 1.87 |
| hk | before stage 47 (main checkout, 2026-12-06) | non-financial, other | 76 | 0.82 | 0.80 |
| hk | forecast years and fade | non-financial | 333 | 1.91 | 1.61 |
| hk | forecast years and fade | financial | 33 | 2.90 | 2.87 |
| hk | forecast years and fade | non-financial, China-based | 257 | 2.10 | 1.90 |
| hk | forecast years and fade | non-financial, other | 76 | 0.97 | 0.76 |
| hk | + margins held from year 5 | non-financial | 333 | 1.95 | 1.65 |
| hk | + margins held from year 5 | financial | 33 | 2.90 | 2.87 |
| hk | + margins held from year 5 | non-financial, China-based | 257 | 2.14 | 1.89 |
| hk | + margins held from year 5 | non-financial, other | 76 | 0.99 | 0.73 |
| hk | + reinvestment (all of stage 47) | non-financial | 329 | 1.56 | 1.25 |
| hk | + reinvestment (all of stage 47) | financial | 33 | 2.90 | 2.87 |
| hk | + reinvestment (all of stage 47) | non-financial, China-based | 254 | 1.73 | 1.43 |
| hk | + reinvestment (all of stage 47) | non-financial, other | 75 | 0.73 | 0.47 |
| hk | rate: his lowest premium | non-financial | 330 | 1.96 | 1.52 |
| hk | rate: his lowest premium | financial | 33 | 3.62 | 3.57 |
| hk | rate: his lowest premium | non-financial, China-based | 255 | 2.17 | 1.79 |
| hk | rate: his lowest premium | non-financial, other | 75 | 0.87 | 0.54 |
| hk | rate: his highest premium | non-financial | 329 | 1.20 | 0.95 |
| hk | rate: his highest premium | financial | 33 | 2.25 | 2.22 |
| hk | rate: his highest premium | non-financial, China-based | 254 | 1.32 | 1.08 |
| hk | rate: his highest premium | non-financial, other | 75 | 0.59 | 0.38 |
| hk | currency: CNY reporters at the HKD riskless rate | non-financial | 327 | 1.04 | 0.82 |
| hk | currency: CNY reporters at the HKD riskless rate | financial | 33 | 1.96 | 1.90 |
| hk | currency: CNY reporters at the HKD riskless rate | non-financial, China-based | 252 | 1.11 | 0.90 |
| hk | currency: CNY reporters at the HKD riskless rate | non-financial, other | 75 | 0.73 | 0.47 |

What moved it: the forecast years and the fade raised the US (0.48 to 0.65: each member's path now fades from its own
forecast or trend instead of following its comparable companies' mean) and left CN and HK about where they were; holding
the margin from year 5 added 2-4%; the reinvestment floor took 15-25% off (US 0.68 to 0.55, CN 1.18 to 0.89, HK 1.95 to
1.56): companies keep investing after growth slows, as (d) shows. The rate at Damodaran's lowest and highest measure of
the premium spans US 0.66-0.44, CN 1.11-0.68, HK 1.96-1.20. In Hong Kong the currency
moves most: CNY reporters (its China-based members, mostly) valued at the HKD riskless rate, the currency they are
priced in, instead of China's (with stable growth on it), take China-based non-financials from 1.73 to 1.11 of their
price and its financials from 2.90 to 1.96; the others don't move. Damodaran's rule is the cash flows' currency's
riskless rate (CNY's, about 2 points below HKD's), which the rules keep: this stage changes no rate. Whether a CNY
reporter priced in Hong Kong is discounted at the rate of the currency its buyers hold is a method choice for stage
49's intrinsic value, to be measured against outcomes there.

**The gap left:** the US's non-financial members are worth 0.55 of their price by these rules, CN's 0.89, HK's 1.56
(China-based 1.73, the others 0.73); financials 0.90, 2.35 and 2.90 (unchanged: valued on book and ROE). Not explained
by any one step above, and not closed: the rate isn't solved from prices and the cash flows aren't tuned. What it may
hold, untested: the US's largest companies valued well below their price (stage 39 found the 50 largest at 0.41-0.45
against 0.58-0.63 for the rest), the members' forecasts from the daily tables (no revenue consensus for CN and US members,
so the fade starts from their trend; no Nasdaq EPS years); in HK most of the China-based gap is the currency's rate
(1.11 at HKD's, above). The outside check, Morningstar's published price over fair value for its
coverage, wasn't read: its pages couldn't be opened here. Page 1 shows the market's figure beside the company's own.

### (f) The bench, before and after
Development companies (frozen tables of 2026-11-30; `uv run python -m backtest.bench values --label before47`, run
from the commit before this stage, and `--label after47`): the main discounted method's 12-month value over price,
absolute both times (before: the rating's `absolute`, the value before it was divided by its group's ratio), its median
move in logs, the combined target over price and the ratings changed. Medians; thirds within each market.

| market | n | DCF/price before | after | DCF moved (median log) | target/price before | target/price after | rating changed |
|---|---|---|---|---|---|---|---|
| cn | 42 | 1.23 | 0.54 | -0.35 | 1.15 | 1.15 | 2 |
| hk | 41 | 2.19 | 1.05 | -0.35 | 1.17 | 1.10 | 1 |
| us | 49 | 0.76 | 0.55 | 0.00 | 1.17 | 1.00 | 3 |

| market | type | n | DCF/price before | after | DCF moved (median log) | target/price before | target/price after | rating changed |
|---|---|---|---|---|---|---|---|---|
| cn | bank | 2 | 3.34 | 3.34 | 0.00 | 1.33 | 1.33 | 1 |
| cn | broker | 1 | 1.60 | 1.60 | 0.00 | 0.69 | 1.60 | 0 |
| cn | cyclical | 6 | 1.89 | 1.59 | -0.21 | 1.34 | 1.34 | 0 |
| cn | fast_grower | 8 | 0.54 | 0.35 | -0.66 | 1.01 | 1.01 | 0 |
| cn | income | 1 | 1.25 | 0.54 | -0.84 | 1.00 | 1.00 | 0 |
| cn | loss_making | 7 | 0.08 | 0.01 | -2.90 | 1.48 | 1.48 | 0 |
| cn | ordinary | 15 | 1.21 | 0.92 | -0.49 | 1.12 | 1.12 | 0 |
| cn | pre_revenue | 1 |  |  |  |  |  | 0 |
| hk | bank | 1 | 3.16 | 3.16 | 0.00 | 1.16 |  | 0 |
| hk | broker | 1 | 2.69 | 2.69 | 0.00 | 0.99 |  | 0 |
| hk | cyclical | 2 | 3.59 | 3.16 | -0.10 | 1.43 | 1.43 | 0 |
| hk | fast_grower | 7 | 1.62 | 0.59 | -0.83 | 1.13 | 1.15 | 0 |
| hk | holding | 1 | 2.19 | 1.09 | -0.70 | 1.32 | 0.85 | 0 |
| hk | insurer | 2 | 3.78 | 4.55 | 0.00 | 1.39 |  | 0 |
| hk | loss_making | 11 |  | 0.83 |  |  |  | 0 |
| hk | ordinary | 15 | 2.13 | 1.17 | -0.36 | 1.17 | 1.08 | 1 |
| hk | pre_revenue | 1 |  |  |  |  |  | 0 |
| us | bank | 3 | 1.08 | 1.10 | 0.00 | 1.04 | 0.96 | 1 |
| us | cyclical | 2 | 0.88 | 0.83 | -0.07 | 1.35 | 0.97 | 0 |
| us | fast_grower | 2 | 0.80 | 1.00 | 0.22 | 1.37 | 1.23 | 0 |
| us | income | 5 | 0.75 | 0.33 | -0.05 | 1.49 | 0.93 | 0 |
| us | insurer | 2 | 1.29 | 1.29 | 0.00 | 1.03 | 0.98 | 0 |
| us | loss_making | 6 |  | 0.41 |  |  |  | 0 |
| us | ordinary | 25 | 0.53 | 0.52 | -0.27 | 1.16 | 1.07 | 0 |
| us | pre_revenue | 1 |  |  |  |  |  | 0 |
| us | reit | 1 | 0.83 | 0.83 | 0.00 | 1.72 | 0.85 | 0 |

| market | size third | n | DCF/price before | after | DCF moved (median log) | target/price before | target/price after | rating changed |
|---|---|---|---|---|---|---|---|---|
| cn | small | 14 | 1.75 | 0.67 | -0.66 | 1.22 | 1.22 | 0 |
| cn | mid | 13 | 0.96 | 0.50 | -0.49 | 1.13 | 1.10 | 0 |
| cn | large | 14 | 1.25 | 0.57 | -0.18 | 1.03 | 1.16 | 1 |
| hk | small | 14 | 4.60 | 1.00 | -1.06 | 0.96 | 0.96 | 0 |
| hk | mid | 13 | 1.75 | 0.83 | -0.36 | 1.13 | 1.13 | 1 |
| hk | large | 14 | 2.48 | 2.18 | -0.35 | 1.21 | 1.11 | 0 |
| us | small | 16 | 0.61 | 0.57 | 0.00 | 1.23 | 1.14 | 0 |
| us | mid | 15 | 0.79 | 0.54 | 0.00 | 1.09 | 1.02 | 0 |
| us | large | 16 | 0.74 | 0.56 | -0.04 | 1.08 | 0.96 | 1 |

| market | growth third | n | DCF/price before | after | DCF moved (median log) | target/price before | target/price after | rating changed |
|---|---|---|---|---|---|---|---|---|
| cn | slow | 14 | 1.60 | 1.36 | -0.29 | 1.18 | 1.22 | 0 |
| cn | mid | 13 | 1.48 | 0.92 | -0.24 | 1.16 | 1.12 | 1 |
| cn | fast | 14 | 0.57 | 0.35 | -0.57 | 1.06 | 1.06 | 0 |
| hk | slow | 14 | 2.16 | 1.10 | -0.48 | 1.02 | 1.02 | 0 |
| hk | mid | 13 | 2.56 | 1.35 | -0.20 | 1.39 | 1.17 | 1 |
| hk | fast | 13 | 1.93 | 0.83 | -0.46 | 1.08 | 1.15 | 0 |
| us | slow | 15 | 0.62 | 0.35 | -0.10 | 1.21 | 1.00 | 0 |
| us | mid | 14 | 0.83 | 0.60 | -0.04 | 1.17 | 1.12 | 1 |
| us | fast | 14 | 0.74 | 0.53 | 0.00 | 1.08 | 0.98 | 0 |

- **The DCF fell most in CN and HK** (median -0.35 in logs), most for fast growers (CN -0.66, HK -0.83) and small
  companies: the comparable companies' mean, which (b) shows overshoots at the median (CN +0.47, HK +0.36), no longer
  sets the path, and the reinvestment floor holds capital that the old rule released. The US median didn't move
  (0.00): the fade from the forecast and the floor offset each other there, as the members' steps show (e).
- **The targets barely moved, and 3 ratings changed** (CN 601838 持有 to 买入, US C 持有 to 卖出, HK 01797 卖出 to
  持有), all through the combination: its discounted errors (combine.SPREADS, stage 42b's) were measured on values
  divided by the group's ratio, so a value no longer divided keeps an error measured for another basis. 601838, a bank,
  shows it: its excess-return value (3.35 of its price) used to be divided by CN financials' 2.35. The US targets fell
  (1.17 to 1.00 of the price) for the same reason: the US DCF counts in two groups under the old errors, now at about
  0.55 of the price. Stage 49 re-sets the combination (the errors measured again are below); stages 47-49 merge
  together, so no report reads this state.
- Spot checks (not in the tables): data/backtest/bench/values_after47.md.

### The discounted method's group errors, measured again (`combine errors`, `spreads`)
ln(value / price) of each development member's main discounted value, frozen tables of 2026-11-30, by market,
form and group (stage 40's limits: ten companies, a median value over price within 0.80-1.25, a middle half no
wider than 75% of the value). Stage 42b's (over the group's ratio, as the rating then read it), then stage 47's
(the value itself):

Stage 42b:

| method | market | form | group | companies | q25 | median | q75 | sigma | value_over_price | half_range | allowed |
|---|---|---|---|---|---|---|---|---|---|---|---|
| discounted | cn | financial | 1-50 | 26 | -0.43 | 0.00 | 0.28 | 0.52 | 1.00 | 0.39 | yes |
| discounted | cn | financial | 51-200 | 16 | -1.48 | -1.06 | -0.62 | 0.63 | 0.35 | 1.25 | biased |
| discounted | cn | other | 1-50 | 24 | -0.47 | -0.12 | 0.53 | 0.74 | 0.89 | 0.51 | yes |
| discounted | cn | other | 51-200 | 86 | -0.93 | -0.08 | 0.37 | 0.96 | 0.92 | 0.92 | too wide |
| discounted | cn | other | 201+ | 306 | -1.05 | -0.20 | 0.33 | 1.03 | 0.82 | 1.07 | too wide |
| discounted | cn | other | loss | 37 | -3.43 | -1.95 | -0.77 | 1.97 | 0.14 | 14.31 | biased |
| discounted | hk | financial | 1-50 | 20 | -0.33 | -0.10 | 0.08 | 0.31 | 0.91 | 0.24 | yes |
| discounted | hk | other | 1-50 | 30 | -0.60 | -0.11 | 0.25 | 0.63 | 0.89 | 0.53 | yes |
| discounted | hk | other | 51-200 | 92 | -0.52 | 0.06 | 0.61 | 0.83 | 1.07 | 0.57 | yes |
| discounted | hk | other | 201+ | 72 | -0.88 | -0.26 | 0.32 | 0.89 | 0.77 | 0.84 | biased |
| discounted | hk | other | loss | 33 | -1.95 | -1.20 | -0.58 | 1.02 | 0.30 | 2.63 | biased |
| discounted | us | financial | 1-50 | 28 | -0.13 | 0.09 | 0.15 | 0.20 | 1.10 | 0.14 | yes |
| discounted | us | financial | 51-200 | 21 | -0.17 | -0.01 | 0.26 | 0.32 | 0.99 | 0.21 | yes |
| discounted | us | other | 1-50 | 31 | -0.78 | -0.29 | -0.05 | 0.54 | 0.75 | 0.57 | biased |
| discounted | us | other | 51-200 | 97 | -0.37 | 0.03 | 0.53 | 0.67 | 1.03 | 0.43 | yes |
| discounted | us | other | 201+ | 280 | -0.63 | -0.02 | 0.43 | 0.79 | 0.98 | 0.62 | yes |
| discounted | us | other | loss | 37 | -1.36 | -0.35 | 0.55 | 1.41 | 0.70 | 1.66 | biased |

Stage 47:

| method | market | form | group | companies | q25 | median | q75 | sigma | value_over_price | half_range | allowed |
|---|---|---|---|---|---|---|---|---|---|---|---|
| discounted | cn | financial | 1-50 | 26 | 0.42 | 0.84 | 1.12 | 0.52 | 2.33 | 0.17 | biased |
| discounted | cn | financial | 51-200 | 16 | -0.63 | -0.22 | 0.22 | 0.63 | 0.81 | 0.54 | yes |
| discounted | cn | other | 1-50 | 24 | -0.74 | -0.23 | 0.36 | 0.82 | 0.79 | 0.70 | biased |
| discounted | cn | other | 51-200 | 81 | -1.26 | -0.24 | 0.15 | 1.05 | 0.79 | 1.33 | biased |
| discounted | cn | other | 201+ | 301 | -1.61 | -0.53 | 0.16 | 1.31 | 0.59 | 2.08 | biased |
| discounted | cn | other | loss | 30 | -3.80 | -1.81 | -1.11 | 2.00 | 0.16 | 20.93 | biased |
| discounted | hk | financial | 1-50 | 20 | 0.62 | 0.87 | 1.16 | 0.41 | 2.39 | 0.11 | biased |
| discounted | hk | other | 1-50 | 30 | -0.78 | 0.00 | 0.55 | 0.99 | 1.00 | 0.80 | too wide |
| discounted | hk | other | 51-200 | 90 | -0.34 | 0.29 | 0.82 | 0.86 | 1.34 | 0.48 | biased |
| discounted | hk | other | 201+ | 71 | -0.82 | -0.20 | 0.59 | 1.04 | 0.82 | 0.86 | too wide |
| discounted | hk | other | loss | 31 | -3.08 | -1.18 | 0.27 | 2.48 | 0.31 | 10.48 | biased |
| discounted | us | financial | 1-50 | 28 | -0.23 | -0.01 | 0.05 | 0.20 | 0.99 | 0.15 | yes |
| discounted | us | financial | 51-200 | 21 | -0.27 | -0.11 | 0.17 | 0.32 | 0.90 | 0.23 | yes |
| discounted | us | other | 1-50 | 31 | -1.63 | -0.89 | -0.51 | 0.83 | 0.41 | 1.72 | biased |
| discounted | us | other | 51-200 | 95 | -1.42 | -0.74 | -0.09 | 0.98 | 0.48 | 1.52 | biased |
| discounted | us | other | 201+ | 271 | -1.75 | -0.94 | -0.35 | 1.04 | 0.39 | 2.17 | biased |
| discounted | us | other | loss | 35 | -2.41 | -0.97 | -0.30 | 1.57 | 0.38 | 4.92 | biased |

The method passes in 3 groups (CN's financials 51-200, the US's financials 1-200) instead of 9: without the
ratio every non-financial group carries its market's gap (the US's at 0.39-0.48 of the price). combine.SPREADS
keeps stage 42b's until stage 49, which decides what the combination becomes (entry 49's first note); the
constants for stage 47's are at the end of data/backtest/bench/stage47_spreads.md.

### Spot checks (rebuilt 2026-12-07 from the worktree's sheets; ZTS on its frozen sheet)
Each name's DCF value over its price (the main discounted method's, 12 months on), beside the US members' 0.55 (ZTS:
0.58 on its frozen snapshot); with the floor off for comparison; the forecast years; growth in years 1, 4 and 10; the
margin in years 1, 5 and 10; reinvestment in year 1 against the sales-to-capital rule's. All 持有 (NVO and ZTS by
stage 46's alarm; NVDA, LLY, AMZN and TSM because no method's error passes in the US's 50 largest).

| name | DCF / price | without the floor | forecast years | growth 1 / 4 / 10 | margin 1 / 5 / 10 | reinvestment year 1 (rule) |
|---|---|---|---|---|---|---|
| NVO | 1.26 | 1.31 | FY2026-27 Yahoo, FY2028 Nasdaq (3) | -5.9% / 1.9% / 3.2% | 39.3% / 41.9% / 42.3% | 30.6bn (3.0bn) DKK |
| LLY | 0.21 | 0.36 | FY2026-27 Yahoo, FY2028 Nasdaq (3) | 19.0% / 11.8% / 4.1% | 50.4% / 36.0% / 36.0% | 25.4bn (13.9bn) |
| NVDA | 1.65 | 1.74 | FY2027-28 Yahoo, FY2029-30 Nasdaq (10, 3) | 76.6% / 4.5% / 4.1% | 60.6% / 51.7% / 48.9% | 110.1bn (110.1bn) |
| ZTS | 0.62 | | FY2026-27 Yahoo, FY2028 Nasdaq (7) | -1.8% / 1.7% / 4.1% | 34.7% / 35.4% / 35.4% | 0.46bn (0.08bn) |
| AMZN | 0.38 | 0.52 | FY2026-27 Yahoo, FY2028-29 Nasdaq (9, 4) | 16.3% / 4.5% / 4.1% | 15.4% / 13.2% / 12.7% | 86.5bn (43.0bn) |
| TSM | 0.81 | 1.03 | FY2026-27 Yahoo, FY2028 Nasdaq (3) | 43.0% / 19.2% / 4.8% | 57.5% / 47.2% / 47.1% | 1,465bn (1,465bn) TWD |

- **NVDA and AMZN** reach the largest share of world output on file within the analysts' years (NVIDIA's FY2029
  revenue $1.0tn, Amazon's $1.1tn by FY2028 on the fade), so from year 4 they grow with that line (4.5-4.8%); before
  the limit fix they were cut back to it (-9.5% and -29.7% in year 4).
- **LLY**: its value is a fifth of its price. Two rules make it: the margin's gap to its own 8-year median (25.2%)
  keeps 45% by year 5 (54% to 36%), and the floor holds reinvestment at 24.7% of revenue (its record; its one slowdown
  year raised the share) while growth fades to 4%, so free cash flow is 6.4bn in year 5 on 47bn of operating profit
  after tax. The US evidence holds the floor through year 8 on fewer companies each year (d), and Lilly's record
  (37.9% in 2023, its acquisitions) is stage 48's data check to confirm.
- **NVO**: the floor binds in year 1 only (30.6bn against the rule's 3.0bn; its record falls 17 points of revenue in a
  slowdown year, so it is released quickly); its value is 1.26 of its price, the alarm's base case keeps it 持有.
- **TSM**: the floor holds its 19.5% of revenue (its record shows no fall in a slowdown year), 0.81 against 1.03
  without it.

### Sources
Read: Damodaran, Investment Valuation, ch. 10 (reinvestment, sales to capital) and ch. 12 (the transition to stable
growth); his paper on valuing young and growth companies; Lilly's 10-Q to 2026-09-30. Not opened: the simple Ginzu's
spreadsheet (a download), Mauboussin's "Measuring the Moat" and Koller's Valuation (no free copy found), Morningstar's
price over fair value (couldn't be opened).


## 48. Stage 48: multiples that know the outlook, one-offs, types and peers; the pharma data check (2026-12-07; backtest/outlook.py, backtest/combine.py, backtest/relative.py, backtest/bench.py)

Commands (data root the frozen bench):

    STOCKREPORT_DATA=$PWD/data/backtest/bench/frozen uv run python -m backtest.outlook own       # (a)
    STOCKREPORT_DATA=$PWD/data/backtest/bench/frozen uv run python -m backtest.outlook oneoffs   # (b)
    STOCKREPORT_DATA=$PWD/data/backtest/bench/frozen uv run python -m backtest.combine errors     # (d), for stage 49
    STOCKREPORT_DATA=$PWD/data/backtest/bench/frozen uv run python -m backtest.combine spreads
    STOCKREPORT_DATA=$PWD/data/backtest/bench/frozen uv run python -m backtest.relative groups
    uv run python -m backtest.bench values --label before48   # stage 47's code (merge 223d8fd), then this stage's: after48

### (a) The own P/E and P/B against the outlook

e = ln(5-year median multiple / today's); gap = the consensus's EPS growth a year (to the second forecast year's end,
MIN_ANALYSTS or more) less the window's growth, ln(window ratio) / 2.5. Rows: CN's development companies at the month
ends 2026-04..09 (the brokers' archive) and 2026-11-30; the US and HK at 2026-11-30 only. The rule, written before the
run (the session's shared note): the gap counts in a market only if, within stage 42b's window fifths, its rank with the
error has one sign in at least 4 of 5 fifths and is at least 0.2 in size pooled, and a gap fifth passes stage 40's
limits. CN passes; the US (-0.18) and HK (3 of 5) don't; the own P/B has no link. Files: stage48_own.csv.gz, stage48_own.md.

| method | market | rows | companies | with a forecast | rank (window ratio, error) | rank (forecast growth, error) | rank (gap, error) | rank (gap, error) within the fifths |
|---|---|---|---|---|---|---|---|---|
| pe_own | cn | 2137 | 349 | 968 | 0.53 | -0.34 | -0.51 | -0.25 |
| pe_own | us | 392 | 392 | 372 | 0.68 | -0.33 | -0.56 | -0.18 |
| pe_own | hk | 137 | 137 | 107 | 0.73 | -0.17 | -0.53 | -0.09 |
| pb_own | cn | 2456 | 402 | 968 | -0.30 | -0.23 | 0.15 | -0.09 |
| pb_own | us | 408 | 408 | 343 | -0.12 | 0.03 | 0.04 | -0.01 |
| pb_own | hk | 168 | 168 | 107 | -0.19 | 0.05 | 0.08 | -0.15 |

Within stage 42b's fifths:

| method | market | fifth | rows | rank (gap, error) | median error |
|---|---|---|---|---|---|
| pe_own | cn | 1 | 252 | -0.65 | -0.23 |
| pe_own | cn | 2 | 187 | -0.37 | 0.00 |
| pe_own | cn | 3 | 165 | -0.10 | 0.12 |
| pe_own | cn | 4 | 159 | -0.43 | 0.25 |
| pe_own | cn | 5 | 205 | -0.39 | 0.26 |
| pe_own | us | 1 | 76 | -0.65 | -0.45 |
| pe_own | us | 2 | 57 | -0.24 | -0.07 |
| pe_own | us | 3 | 82 | 0.10 | -0.03 |
| pe_own | us | 4 | 96 | -0.13 | 0.08 |
| pe_own | us | 5 | 61 | -0.38 | 0.49 |
| pe_own | hk | 1 | 22 | -0.44 | -0.35 |
| pe_own | hk | 2 | 17 | -0.20 | 0.05 |
| pe_own | hk | 3 | 25 | 0.30 | -0.03 |
| pe_own | hk | 4 | 16 | 0.15 | 0.18 |
| pe_own | hk | 5 | 27 | -0.28 | 0.70 |
| pb_own | cn | 1 | 252 | -0.21 | 0.23 |
| pb_own | cn | 2 | 187 | -0.31 | 0.09 |
| pb_own | cn | 3 | 165 | -0.06 | 0.05 |
| pb_own | cn | 4 | 159 | -0.26 | 0.10 |
| pb_own | cn | 5 | 205 | -0.19 | -0.18 |
| pb_own | us | 1 | 72 | 0.04 | 0.00 |
| pb_own | us | 2 | 51 | -0.04 | 0.03 |
| pb_own | us | 3 | 73 | 0.04 | -0.07 |
| pb_own | us | 4 | 92 | 0.04 | -0.07 |
| pb_own | us | 5 | 55 | -0.28 | -0.05 |
| pb_own | hk | 1 | 22 | 0.01 | 0.31 |
| pb_own | hk | 2 | 17 | -0.11 | 0.38 |
| pb_own | hk | 3 | 25 | 0.40 | -0.06 |
| pb_own | hk | 4 | 16 | 0.21 | 0.01 |
| pb_own | hk | 5 | 27 | -0.23 | 0.09 |

The own P/E by fifth of the gap (today's rows set the bounds, every date's rows the errors; companies counted once in the limits):

| method | market | form | gap fifth | gap from | gap to | companies | rows | q25 | median | q75 | value_over_price | half_range | allowed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pe_own | cn | other | 1 |  | -0.02 | 56 | 168 | 0.14 | 0.33 | 0.62 | 1.40 | 0.17 | biased |
| pe_own | cn | other | 2 | -0.02 | 0.09 | 79 | 198 | -0.04 | 0.16 | 0.35 | 1.18 | 0.17 | yes |
| pe_own | cn | other | 3 | 0.09 | 0.21 | 89 | 196 | -0.12 | 0.11 | 0.29 | 1.11 | 0.19 | yes |
| pe_own | cn | other | 4 | 0.21 | 0.41 | 79 | 171 | -0.37 | -0.11 | 0.21 | 0.90 | 0.32 | yes |
| pe_own | cn | other | 5 | 0.41 |  | 71 | 149 | -0.99 | -0.48 | -0.15 | 0.62 | 0.76 | biased |
| pe_own | cn | financial | 1 |  | -0.02 | 16 | 48 | 0.11 | 0.25 | 0.45 | 1.29 | 0.13 | biased |
| pe_own | cn | financial | 2 | -0.02 | 0.09 | 17 | 30 | -0.16 | -0.04 | 0.08 | 0.96 | 0.12 | yes |
| pe_own | cn | financial | 3 | 0.09 | 0.21 | 3 | 4 | 0.04 | 0.14 | 0.28 | 1.15 | 0.10 | fewer than 10 |
| pe_own | cn | financial | 4 | 0.21 | 0.41 | 4 | 4 | -0.16 | -0.00 | 0.12 | 1.00 | 0.15 | fewer than 10 |
| pe_own | us | other | 1 |  | -0.08 | 63 | 63 | 0.05 | 0.30 | 0.61 | 1.34 | 0.20 | biased |
| pe_own | us | other | 2 | -0.08 | 0.01 | 58 | 58 | -0.06 | 0.05 | 0.32 | 1.05 | 0.17 | yes |
| pe_own | us | other | 3 | 0.01 | 0.13 | 66 | 66 | -0.17 | -0.02 | 0.19 | 0.98 | 0.18 | yes |
| pe_own | us | other | 4 | 0.13 | 0.31 | 68 | 68 | -0.20 | -0.07 | 0.12 | 0.93 | 0.16 | yes |
| pe_own | us | other | 5 | 0.31 |  | 70 | 70 | -0.86 | -0.42 | -0.06 | 0.66 | 0.65 | biased |
| pe_own | us | financial | 1 |  | -0.08 | 12 | 12 | -0.12 | 0.17 | 0.50 | 1.18 | 0.26 | yes |
| pe_own | us | financial | 2 | -0.08 | 0.01 | 16 | 16 | -0.12 | -0.05 | 0.04 | 0.95 | 0.08 | yes |
| pe_own | us | financial | 3 | 0.01 | 0.13 | 8 | 8 | -0.21 | -0.08 | -0.02 | 0.93 | 0.11 | fewer than 10 |
| pe_own | us | financial | 4 | 0.13 | 0.31 | 6 | 6 | -0.16 | 0.01 | 0.22 | 1.01 | 0.18 | fewer than 10 |
| pe_own | us | financial | 5 | 0.31 |  | 5 | 5 | -0.64 | -0.32 | -0.32 | 0.72 | 0.26 | fewer than 10 |
| pe_own | hk | other | 1 |  | -0.17 | 19 | 19 | 0.38 | 0.76 | 0.98 | 2.14 | 0.15 | biased |
| pe_own | hk | other | 2 | -0.17 | -0.00 | 14 | 14 | 0.11 | 0.31 | 0.48 | 1.36 | 0.14 | biased |
| pe_own | hk | other | 3 | -0.00 | 0.10 | 21 | 21 | -0.08 | 0.05 | 0.50 | 1.05 | 0.24 | yes |
| pe_own | hk | other | 4 | 0.10 | 0.31 | 19 | 19 | -0.22 | 0.11 | 0.33 | 1.12 | 0.27 | yes |
| pe_own | hk | other | 5 | 0.31 |  | 21 | 21 | -0.60 | -0.29 | -0.00 | 0.75 | 0.41 | biased |
| pe_own | hk | financial | 1 |  | -0.17 | 3 | 3 | 0.26 | 0.46 | 0.82 | 1.58 | 0.16 | fewer than 10 |
| pe_own | hk | financial | 2 | -0.17 | -0.00 | 7 | 7 | -0.41 | -0.40 | -0.16 | 0.67 | 0.16 | fewer than 10 |
| pe_own | hk | financial | 4 | 0.10 | 0.31 | 2 | 2 | -0.24 | -0.19 | -0.14 | 0.83 | 0.06 | fewer than 10 |
| pe_own | hk | financial | 5 | 0.31 |  | 1 | 1 | -0.36 | -0.36 | -0.36 | 0.70 | 0.00 | fewer than 10 |

Installed: combine.GAP_CUTS (CN) and SPREADS["pe_own"] for CN's passing fifths; combine.CONTEXT for the rest. Not
testable: returns after a dated forecast (none exist yet), and the US's and HK's link through time (one date).

### (b) One-offs: how often each case fires (frozen sheets, development and spot companies)

| market | currency | no forecast or spread | none | restated | unexplained |
|---|---|---|---|---|---|
| cn | 0 | 26 | 24 | 1 | 0 |
| hk | 0 | 17 | 24 | 0 | 6 |
| us | 1 | 11 | 34 | 0 | 13 |

| market | code | name | spot | case | fired | revenue gap | profit gap | spread | found | currencies |
|---|---|---|---|---|---|---|---|---|---|---|
| cn | 600036 | 招商银行 | True | restated | profit | -0.00 | 0.02 | 0.01 | 非经常性损益 2.2e+08 |  |
| us | BX | Blackstone Inc. | False | unexplained | revenue | 0.09 | -0.20 | 0.03 |  |  |
| us | D | DOMINION ENERGY, INC | False | unexplained | revenue | 0.05 | -0.16 | 0.02 |  |  |
| us | PHM | PULTEGROUP INC/MI/ | False | unexplained | revenue, profit | 0.03 | 0.05 | 0.01 |  |  |
| us | SJM | J M SMUCKER Co | False | unexplained | revenue | 0.02 | -0.80 | 0.01 |  |  |
| us | SPGI | S&P Global Inc. | False | unexplained | revenue | 0.11 | -0.04 | 0.05 |  |  |
| us | ZTS | Zoetis Inc. | False | unexplained | revenue | 0.02 | -0.02 | 0.02 |  |  |
| us | ZM | Zoom Communications, Inc. | False | unexplained | profit | -0.01 | 1.44 | 0.02 |  |  |
| us | SOBO | South Bow Corp | False | unexplained | profit | 0.00 | 0.19 | 0.05 |  |  |
| us | AGM | FEDERAL AGRICULTURAL MORTGAGE CORP | False | unexplained | profit | -0.03 | 0.09 | 0.00 |  |  |
| us | HRTG | Heritage Insurance Holdings, Inc. | False | unexplained | profit | 0.00 | 0.20 | 0.03 |  |  |
| us | AMZN | AMAZON COM INC | True | unexplained | profit | -0.04 | 0.60 | 0.02 |  |  |
| us | NVO | NOVO NORDISK A S | True | currency | revenue, profit | 0.07 | 0.11 | 0.05 |  | USD |
| us | O | REALTY INCOME CORP | True | unexplained | revenue | 0.06 | -0.68 | 0.05 |  |  |
| us | PLTR | Palantir Technologies Inc. | True | unexplained | profit | -0.15 | 0.12 | 0.03 |  |  |
| hk | 00293 | 国泰航空 | False | unexplained | profit | -0.05 | 0.38 | 0.19 |  |  |
| hk | 02611 | 国泰海通 | False | unexplained | revenue | 0.52 | 0.00 | 0.09 |  |  |
| hk | 01530 | 三生制药 | False | unexplained | revenue, profit | 0.92 | 2.24 | 0.10 |  |  |
| hk | 00001 | 长和 | False | unexplained | profit | -0.01 | 0.52 | 0.09 |  |  |
| hk | 03328 | 交通银行 | False | unexplained | profit | -0.01 | 0.05 | 0.01 |  |  |
| hk | 03968 | 招商银行 | True | unexplained | profit | -0.02 | 0.02 | 0.01 |  |  |

Frozen sheets carry no US tags (us.UNUSUAL is new), so the US's explained cases can't show here (the stage review's
point). End to end on SEC's data instead: Amazon's companyfacts through us.latest give stakes marked up of $0.7bn
(listed) and $63.3bn (unlisted) over the year to 2026-09; on its frozen sheet the investigation fires on profit (+60%
over the forecast, spread 2%), finds them, and restates its trailing profit from $134.8bn to $86.8bn. Novo Nordisk's
frozen sheet has no quarters (case: currency); its live sheet has five, and its quarter to 2026-03-31 (DKK 18.0bn over
the others' median) has no year-before quarter listed, so it isn't restated (a first version did; the review found that
with five quarters a season can't be ruled out). The bench's counts are the same under the stricter rule.

### (c) Who changes type (the lower of the past's and the consensus's growth)

| market | code | change |
|---|---|---|
| cn | 600029 | type fast_grower->ordinary; |
| cn | 000999 | type fast_grower->ordinary; |
| cn | 002594 | type fast_grower->ordinary; |
| cn | 605499 | type fast_grower->ordinary; |
| us | NVO | type fast_grower->ordinary; |
| hk | 02865 | type loss_making->cyclical; |
| hk | 00293 | type fast_grower->ordinary; |
| hk | 09901 | type fast_grower->ordinary; |
| hk | 01530 | type fast_grower->ordinary; |
| hk | 01211 | type fast_grower->ordinary; |

### (d) Peers by Damodaran's industry, then his sector

Median |ln(value / price)|, non-financial development rows, stage 47 against stage 48 (same companies and dates):

| method | market | rows | stage 47 | stage 48 | median 47 | median 48 |
|---|---|---|---|---|---|---|
| closest P/E | cn | 356 | 0.30 | 0.30 | 0.02 | 0.02 |
| closest P/E | hk | 150 | 0.31 | 0.30 | 0.02 | -0.01 |
| closest P/E | us | 323 | 0.26 | 0.22 | -0.02 | 0.00 |
| EV/Sales | cn | 399 | 0.38 | 0.39 | 0.02 | 0.02 |
| EV/Sales | hk | 181 | 0.59 | 0.68 | 0.02 | 0.00 |
| EV/Sales | us | 339 | 0.38 | 0.39 | -0.05 | 0.03 |

The regression (median |error|, 90th percentile), the market's sectors (42b) against his industries (48):

| market | when | rows | 42b | 48 | p90 42b | p90 48 |
|---|---|---|---|---|---|---|
| cn | past | 2211 | 0.41 | 0.40 | 1.03 | 1.07 |
| cn | today | 468 | 0.45 | 0.43 | 1.08 | 1.14 |
| hk | past | 1272 | 0.53 | 0.54 | 1.33 | 1.37 |
| hk | today | 237 | 0.39 | 0.44 | 1.31 | 1.27 |
| us | past | 1814 | 0.42 | 0.41 | 1.10 | 1.09 |
| us | today | 444 | 0.40 | 0.40 | 1.09 | 1.04 |

The groups' limits measured again, not installed (stage 49): stage48_groups.md, stage48_regression_errors.csv.gz,
stage48_errors.csv.gz, stage48_spreads.md. Of 157 companies, Novo Nordisk's closest ten went from a sector with Altria
and Philip Morris to drug makers (Amgen, Vertex, Regeneron, AbbVie, Alnylam, Neurocrine, United Therapeutics, Exelixis,
Biogen, Incyte; live sheet).

### The bench before and after (values_before48, values_after48; 157 companies valued, frozen 2026-11-30)

88 values or ratings move. Causes (a company can have several): the regression's level 75, the closest EV/Sales 58,
the closest P/E 56, the own P/E no longer counted 17 (US and HK; 1 newly counted in CN), a one-off flag 13, a type
10, the own P/B no longer counted 5. Ratings: 4 move, all 卖出 to 持有 (002851: its own P/E no longer counted, outside the
gap's middle fifths, and its peers; 002371: its peers; C and JPM: the own P/B). The largest moves:

| market | code | type | value before | value after | change | rating | why |
|---|---|---|---|---|---|---|---|
| hk | 06666 | ordinary | 0.85 | 1.68 | 0.99 | 持有 | pe_peers (industry peers); evs_peers (industry peers); regression (industry level) |
| cn | 600105 | ordinary | 25.26 | 44.59 | 0.77 | 持有 | own P/E now counted; pe_peers (industry peers); evs_peers (industry peers); regression (industry level) |
| us | NVO | ordinary | 36.35 | 60.89 | 0.67 | 持有 | type fast_grower->ordinary; own P/E no longer counted; pe_peers (industry peers); evs_peers (industry peers); regression (industry level); one-off: currency |
| cn | 605077 | fast_grower | 13.21 | 21.43 | 0.62 | 持有 | own P/E no longer counted; pe_peers (industry peers); evs_peers (industry peers); regression (industry level) |
| us | SONY | ordinary | 25.55 | 37.24 | 0.46 | 持有 | pe_peers (industry peers); evs_peers (industry peers) |
| cn | 600517 | ordinary | 5.05 | 7.24 | 0.43 | 持有 | pe_peers (industry peers); evs_peers (industry peers); regression (industry level) |
| cn | 603260 | cyclical | 30.72 | 43.56 | 0.42 | 持有 | regression (industry level) |
| us | VOD | ordinary | 14.51 | 20.45 | 0.41 | 持有 | pe_peers (industry peers); evs_peers (industry peers) |
| cn | 000958 | fast_grower | 3.08 | 4.29 | 0.39 | 持有 | pe_peers (industry peers); evs_peers (industry peers); regression (industry level) |
| cn | 002371 | fast_grower | 370.79 | 498.06 | 0.34 | 卖出->持有 | pe_peers (industry peers); evs_peers (industry peers); regression (industry level) |
| us | HRTG | insurer | 30.88 | 40.93 | 0.33 | 持有 | own P/B dropped; one-off: unexplained |
| cn | 002064 | cyclical | 18.14 | 12.31 | -0.32 | 持有 | regression (industry level) |
| us | MCD | ordinary | 317.88 | 224.88 | -0.29 | 持有 | own P/E no longer counted; pe_peers (industry peers); evs_peers (industry peers); regression (industry level) |
| us | ZTS | ordinary | 78.89 | 101.73 | 0.29 | 持有 | own P/E no longer counted; pe_peers (industry peers); evs_peers (industry peers); regression (industry level); one-off: unexplained |
| cn | 002851 | ordinary | 38.94 | 49.71 | 0.28 | 卖出->持有 | own P/E no longer counted; pe_peers (industry peers); evs_peers (industry peers); regression (industry level) |

Spot checks (live sheets, not rules): Novo Nordisk ordinary (was a fast grower), full target 83.0 against 41.23 (2.0x),
so stage 46's alarm makes it 持有 on its base case (36.4), confidence 低 (main's last report, 2026-12-06, before the
alarm: 买入 at 99.5); Eli Lilly and NVIDIA fast growers, 持有 without a measured method, as before;
Zoetis on the bench 101.7 against 82.45 (was 78.9), 持有 (its live sheet couldn't be rebuilt: SEC needs .env's agent).

### (e) The pharma data check

Findings in PLAN.md, "Data sources", "Drug makers". Probes: SEC companyfacts and the 10-K / 20-F instances of Eli Lilly
and Novo Nordisk; FDA's Orange Book zip (HTTP 200, 1.1 MB) and the Purple Book's downloads page; ClinicalTrials.gov API
v2 (Lilly: 381 studies, 238 as lead); China's CDE registry (HTTP 202 with a bot challenge); Wong, Siah and Lo (2019,
PMC copy) and BIO, Informa and QLS (2021, its PDF). Lilly's capex: $1.85bn, $3.45bn, $5.06bn, $7.84bn (2022-2025) under
PaymentsToAcquireOtherPropertyPlantAndEquipment, now read; 14 of 98 US bench sheets had none in their last 3 years.

## 49. Stage 49: the intrinsic value against its group, the base-case target, every company rated (2026-12-07; backtest/converge.py, backtest/combine.py `relative`)
Findings R7, R8, R9 and S6 of docs/reviews/REVIEW-2026-12-06.md. The rules: PLAN.md "Valuation and target price" and
"Rating", both "Since stage 49"; the text they replaced: docs/archive/METHOD-BEFORE-49.md. The candidates and both
amendments were written in the shared notes before each run (stage-49-candidates.md). Commands:

    uv run python -m backtest.converge                                                          # M1
    STOCKREPORT_DATA=$PWD/data/backtest/bench/frozen uv run python -m backtest.combine relative  # the error table
    uv run python -m backtest.bench values --label after49        # and --heldout; backtest/fresh.py values --label after49
    uv run python -m backtest.fresh build|values|table --seed 47  # the untouched sample (values: --label before49|after49)
    STOCKREPORT_DATA=$PWD/data/backtest/bench/frozen uv run python -m backtest.heldout values   # and backtest.fresh table

Removed with the combination (nothing reads them): combine.SPREADS, measured, rows, rate, families, COVER and the own
P/E's fifths in the app (backtest/combine.py keeps window_ratio and outlook for stage 48's tables), backtest.combine
`spreads`, backtest.heldout `constant` and `families`, backtest.fresh `members` (stage 42b's check of those constants;
its families.md stays as the record), judge.view, gap and alarm. judge.follow stays in stage 49's terms (the third
amendment, below).

### M1: how fast prices close the gap to a value that reads no price (backtest/converge.py)
Frankel and Lee (1998) value a company from its book and ROE (V_h) and find V/P predicts returns, more over 36 months
than 12. Our panel has no dated forecasts before 2026-01 and no dividends (dps_ttm empty at every June), so V_h is
taken at the payout's bounds: 0 (the book grows at ROE) and 1 (V = E/r). r: the date's 10-year rate + 5 points. Per
yearly date of the development panel, the slope of the sector-relative log return on the sector-relative ln(V/P)
(both winsorized 1%/99%): the share of the gap closed over the horizon. Mean over dates, bench.block_interval's 90%.

| market | V_h, payout 0: 12m slope (90%) | payout 1 | B/P | E/P | 36m, payout 0 | dates |
|---|---|---|---|---|---|---|
| CN | +0.014 (-0.014..+0.038) | +0.018 (-0.022..+0.051) | +0.022 | +0.018 | +0.056 | 4 |
| US | -0.003 (-0.025..+0.017) | -0.010 (-0.046..+0.023) | -0.002 | -0.007 | +0.005 | 5 |
| HK | +0.008 (-0.023..+0.042) | +0.008 (-0.030..+0.047) | +0.001 | +0.008 | -0.001 | 6 |

The rule written before the run (the lower of the two bounds' 12-month lower ends, if above 0) gives r = 0 in every
market: the 12-month target keeps today's multiple. Frankel and Lee's 12-month effect is small too; ours can't be told
from 0 on 4-6 dates. What it can't test: our DCF's own V/P (no dated DCF in the past), and horizons past 36 months.

### The intrinsic value's error against its market (backtest/combine.py `relative`)
ln((value / price) / the centre), the development members on the bench's frozen day, by market, form and group; stage
40's limits (ten companies, a median value over price within 0.80-1.25, a middle half no wider than the widest level).

First, against the form's value-weighted ratio of sums: every non-financial group's median at 0.64-0.90 of it (a mean
of a right-skewed ratio, pulled up by a few members valued far above their price). Amended before anything else ran:
the value-weighted median. Against the form's (and HK home's) median (stage49_iv_errors_form.md):

| market | non-financial 1-50 | 51-200 | 201+ | loss | financial 1-50 | 51-200 |
|---|---|---|---|---|---|---|
| US | 0.86, too wide (0.83) | 1.00, yes | 0.79, biased | 0.79, biased (2.25) | 1.11, yes | 1.01, yes |
| CN | 1.15, yes | 1.14, too wide (0.92) | 0.85, too wide (1.43) | 0.24, biased | 1.02, yes | 0.35, biased |
| HK | 0.88, yes | 1.08, yes | 0.90, too wide (1.05) | 0.23, biased | 0.86, yes | - |

(median value over price against the centre, then the limit failed and the half-range.) The bench run on this centre
(below, "first run") rated 36 of 127 development companies 卖出, most of them loss-makers and the smallest: the groups
this table had measured biased. One level up covers a group's spread, not its bias. Amended (written before the
rerun): the centre is the error group's own (combine.group), its form's where fewer than ten are valued. Against the
group's centre (stage49_iv_errors_groups.md; after the REIT fix below, _groups_reit.md):

| market | non-financial 1-50 | 51-200 | 201+ | loss | financial 1-50 | 51-200 |
|---|---|---|---|---|---|---|
| US | 0.89, yes (0.59) | 1.04, yes (0.67) | 1.03, too wide (1.11) | 1.90, biased (0.78) | 1.11, yes | 0.95, yes |
| CN | 0.87, yes (0.61) | 1.23, too wide (0.86) | 0.98, too wide (1.37) | 0.82, too wide (9.74) | 1.02, yes | 0.74, biased |
| HK | 0.86, yes (0.69) | 0.94, yes (0.66) | 0.78, biased (1.10) | 0.51, biased (17.5) | 0.86, yes | - |

The bias of the smallest and of CN's loss-makers is gone; the loss group's spread stays very wide (the DCF of a
loss-maker rests on a margin it hasn't reached), and the US loss group (96 members near a loss, net margin under
4.5%) now reads cheap against a centre its largest members set (measured again after the spot pages showed REITs
placed by revaluation losses, below: 3 US REITs left the loss group for 201+, the loss group's median 2.03 to 1.90; no
group's pass or fail changed). Not tuned further (rule 12): each failing group
widens one level. What it can't say: whether the loss group's gap is the model's or the market's (no outcome yet).

The spot pages and the members' ratings then showed the centre mixing methods (fourth amendment, written before the
rerun): Realty Income and Link REIT 买入 on a dividend model near their price, against centres DCF-valued companies set.
Members' value over price by main method on the frozen day (non-financials): US DCF median 0.38, dividend model 0.72;
CN 0.52 and 0.72; HK 1.20 and 0.70. Rated by the rule, 33 of the US's 53 dividend-model members came out 买入 against 42
of 593 on the DCF, and in CN's financial form banks and insurers (the excess-return model) 15 买入 of 36, brokers (the
book model) 9 卖出 of 39. Each method has its own unexplained gap to prices, so the centre is now drawn from the members
valued by the same main method (the method fixes the form), within the market, HK home and error group; thin, the
method's across groups, then the form's group, then the form's. Against it (stage49_iv_errors.md; groups of ten or
more shown, every thinner one widens):

| market | method | 1-50 | 51-200 | 201+ | loss |
|---|---|---|---|---|---|
| US | DCF | 0.85, yes (0.64) | 1.09, too wide (0.76) | 1.00, too wide (1.13) | 1.84, biased (1.13) |
| US | normal-year DCF | - | - | 1.20, too wide (3.08) | - |
| US | dividend model | - | - | 0.98, yes (0.21) | - |
| US | excess-return | 1.11, yes (0.08) | 0.97, yes (0.18) | - | - |
| CN | DCF | 0.89, yes (0.41) | 1.31, biased (0.59) | 0.92, too wide (1.20) | 0.46, biased (8.55) |
| CN | normal-year DCF | - | 1.09, too wide (1.36) | 1.11, too wide (0.90) | 1.56, biased (0.53) |
| CN | excess-return | 1.29, biased (0.07) | - | - | - |
| CN | book model | 0.93, yes (0.23) | 0.62, biased (0.52) | - | - |
| HK | DCF | 0.95, yes (0.67) | 1.17, yes (0.55) | 0.71, biased (1.00) | 0.42, biased (17.5) |
| HK | normal-year DCF | - | 1.01, too wide (0.95) | - | - |
| HK | excess-return | 1.00, yes (0.10) | - | - | - |

The dividend model's and the excess-return model's groups sit at their centres with narrow middle halves; the DCF's
loss and smallest groups stay biased or very wide, as against the form; CN's largest banks and insurers sit at 1.29 of
the value-weighted median their biggest set (the median bank is valued higher against its price than the biggest).
More groups are thin now (the normal-year DCF's and the dividend model's in CN and HK, the book model's outside CN):
they widen, as stage 40's ten-company limit says.

### The development bench: four runs, the amendments written before each rerun
The bench's 132 development companies (spot checks apart) on the frozen day, stage 48's code ("before49", 7aa437b) and
this stage's. Each amendment was written in the shared notes before anything reran, and said so here: prompted by a
run, fixing a fault the run showed, never set on a count.

- **First run** (the form's centre): 36 of 127 rated 卖出, 14 买入, most 卖出 in the groups the error table had measured
  biased (loss-makers: CN price over relative value 4.99, US 2.09; the smallest: CN 1.29, HK 2.81) and DCF values of 0
  (utilities, airlines). Second amendment: the group's centre (above).
- **Second run** (the group's centre): 18 买入, 31 卖出 of 127; 10 of the 买入 and 28 of the 卖出 rested on the alarm's gap
  (the value against its group at twice the price or more, or half or less), most at the extreme level on a DCF of a
  fifth of the price or less (Smucker's 1/85, Global Payments' 1/72), and 300613 买入 with a base case of 0.61 of its
  price. Page 1's alarm line says the model is then likelier wrong than the market. Third amendment: stage 46's
  demotion stays in stage 49's terms (judge.follow): under the alarm a 买入 or 卖出 stands only where the 12-month base
  case gives the same through the same table; else 持有, confidence 低. The first candidate (the demotion goes) was
  withdrawn.
- **Third run** (values_after49_run3.csv): 8 买入, 112 持有, 4 卖出, 37 held on the alarm. Its spot pages showed four
  faults (below), fixed, and REITs placed in the loss group; the fourth run (values_after49_run4.csv) moved one rating
  (Zoom, at the alarm's edge). The members' ratings then showed the centre mixing methods: the fourth amendment (above).
- **Fifth run** (the method's centre, values_after49_run5.csv): 6 买入, 116 持有, 2 卖出, 5 不评级; the stage review then
  found 卖出 beside their own 12-month base case well above the price (Amazon +39%, Palantir +64%, 东方甄选 +80%) and
  买入 beside a year below the market's return (KMB, SOBO, Tencent). Fifth amendment (written before the rerun): outside
  the alarm too, a 买入 stands only where the base case's expected return (with the dividend) is at least the market's
  required return, a 卖出 only where it is at most that; else 持有 (state "year"). The threshold is the required return
  page 1 already shows, the Goal's index fund's expected return; no count was a target.
- **Final run** (values_after49.csv):

| code | market | companies | 买入 | 持有 | 卖出 | 不评级 | error | held: alarm + year | with a target | ln(target/price) median | median_abs | ln(price/relative) median |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| before49 | cn | 42 | 1 | 37 | 1 | 2 | 1 |  | 33 | 0.15 | 0.29 |  |
| before49 | hk | 41 | 0 | 40 | 0 | 1 | 0 |  | 21 | 0.15 | 0.22 |  |
| before49 | us | 49 | 0 | 46 | 0 | 1 | 2 |  | 33 | 0.03 | 0.21 |  |
| after49 | cn | 42 | 1 | 38 | 0 | 2 | 1 | 16 + 0 | 34 | 0.27 | 0.29 | -0.28 |
| after49 | hk | 41 | 2 | 38 | 0 | 1 | 0 | 11 + 1 | 33 | 0.24 | 0.27 | 0.03 |
| after49 | us | 49 | 0 | 44 | 1 | 2 | 2 | 12 + 3 | 42 | 0.08 | 0.09 | -0.30 |

(before49's target is its combined value; after49's the 12-month base case, so the two target columns measure different
things: the base case's median is the consensus's next-12-month growth, CN's the highest.) Of the 124 rated: 31 高 or
中 confidence, 93 低; 39 held on the alarm (state "alarm") and 4 by the year's check (state "year"); the alarm on 51% (US) to 64% (CN); a named dispute on 55-70%
(the long-run margin 48, growth 21, the multiple 4, the dividend 3, ROE 1); a group widening on 55% (HK) to 92% (CN). Before stage 49, 38 of the 123 持有 had no
value (no tested method, one family only, or a range too wide: 持有 on the price). Now each reads its value.

Ratings that change, and why (value over price, its centre, then price over the value against the centre, with the
level's line):
- 持有 to 买入: 601881 中国银河 (book model 1.58x against brokers' 1.20: 0.76, low level's 0.80), 06031 (2.49x against
  1.52: 0.61, medium), 01336 新华保险 (excess-return 5.40x against 3.19: 0.59, high); each with a year above the
  market's required return.
- 持有 to 卖出: GEL (DCF value 0, the 12-month base case 0.04 of the price: both agree, so neither the alarm nor the
  year's check holds it).
- Held by the year's check (持有, were 买入 or 卖出 in the fifth run; the base case over the price, before the dividend):
  TRMB (0.51 by the value, medium; 1.07), KMB (0.52, high; 0.96), SOBO (0.61, medium; 0.93), 东方甄选 01797 卖出 (1.64,
  medium; 1.80). Of the spots, Amazon 卖出 (1.39), Palantir 卖出 (1.64) and Tencent 买入 (0.98); of the held-out, 03692
  卖出.
- 买入 to 持有: 601838 成都银行 (excess-return 3.29x against banks' and insurers' 2.37: 0.72, medium after its group's
  widening). 卖出 to 持有: 300136 (DCF 0.11x of the price; the base case +20% disagrees: the alarm).
- 持有 to 不评级: Loews (L): no discounted method computes (stage 42b's reason).
- The method's centre moved six against the run before it: 601838 and 601963 (banks against banks and insurers, not
  brokers too) 买入 to 持有; 601881 (a broker against brokers) 卖出 to 买入; EOG and MCD to 持有 (their groups, the
  normal-year DCF's and the DCF's 51-200, now widen); KMB 持有 under the alarm to 买入 (against the dividend model's
  0.71, not the DCF's 0.38).
- 39 companies' ratings were held on the alarm, among them Smucker, Global Payments, Dominion, Vodafone, Zimmer Biomet,
  CNH, Sony, Avery Dennison, Zoom, SMIC, 600029: most a DCF of a tenth of the price or less (below, "open").

### Faults the spot pages showed, fixed before the final run (each moved no rating but Zoom's, at the alarm's edge)
- **The financials' base case** (judge.base, stage 46's): book a year on grew at the ROE less the payout ratio, a
  ratio of profit taken off a return on book: Ping An's book fell 40% a year (02318's 12-month target 32.52 against
  53.85). Now the ROE on the profit not paid out. It set no alarm in any run (the nearest: FITB 0.51, 02388 0.52) and
  held no financial's rating; the financials' targets rise.
- **The base case's multiple** was the reported trailing P/E, the growth the consensus's own basis: Amazon's line read
  "+39.4% at P/E 20.4x" (20.4x on a profit its stakes' gains inflate; 34.9x on the consensus's basis). The target's
  arithmetic was right; the multiple shown is now the one it implies.
- **The drug line** keyed on Damodaran's industry, which an ADR he lists only at home lacks (Novo Nordisk): now the
  sheet's own industry where he has none (Nasdaq's "Pharmaceutical Preparations", Eastmoney's 制药, 生物制品).
- **REITs in the loss group:** the loss test read a REIT's net profit, which carries property revaluations (value.inputs
  already takes no interest cover from it): Link REIT (00823) was set against HK loss-makers' centre (0.36) and put
  under the alarm on that alone, and VTR, SUI and AHR sat in the US loss group. A REIT is now placed by its size
  (combine.loss_share, relative.group_of); the error table was measured again (above: no flag changed).
- A 卖出's "what would prove it wrong" named the value's low end; it names the high end now.

### Faults the stage review found, fixed before the final run
- DeepSeek's prompt lost stage 48's state words: a rating held on the alarm reached it as no state. It now gets the
  alarm's and the year's, and the prompt asks for the reason whenever the rating isn't the value's own.
- Page 1's reliability line typed "about 0.5 to 1.5 of the price" for the largest companies' middle half; the measured
  middle halves are wider (ln 0.41-0.67 either side, by market). The figure is gone; the line says the groups differ
  and that a failed group widens.
- The rating's horizon and the year's figures could point opposite ways: the fifth amendment (above).

### (g) The untouched sample (seed 47): how it was used
Its CN and HK companies' sheets were built on 2026-12-07 at 19:56 into this checkout's copy of the data (40 of 40;
paced, no 403). The US needs SEC_USER_AGENT from .env, which this stage could not read, so its 20 US companies stay
unopened. Stage 42b (d)'s table: ln of the value over the price; the price carried a year needs the cost of equity,
which this run didn't keep, so those columns are blank.

- **The result fixed in advance:** the first valuation, at 19:59:44, on the code of the second amendment (the group's
  centre, no demotion under the alarm), kept as untouched47/values_after49_run2.csv. The third amendment had been
  written in the shared notes at 19:58:06, before this run's results existed, from the second bench run; its rule
  wasn't in the code yet.
- **One revaluation, at 20:43, on the third amendment's code** (values_after49.csv): a check that the amendment
  written before the first result works as written, not independent evidence. The values are the same; only the
  ratings move, the alarm now holding 12.
- **Changes made after these tables were seen, and what prompted each** (each written in the shared notes before
  anything reran):
  - the financials' book growth, the P/E shown beside the base case, the drug line and a 卖出's "what would prove it
    wrong": the spot pages (Ping An, Amazon, Novo);
  - REITs out of the loss group: the spot pages (Link REIT) and the bench's US REITs; the untouched sample has no REIT;
  - the fourth amendment (the centre by method): the members' ratings on the bench's day (Realty Income, Link REIT;
    the dividend-model and the brokers' counts);
  - the fifth (the year's own figures): the stage review, from the bench and the spot pages (Amazon, Palantir,
    东方甄选, KMB, SOBO, Tencent).
  None was chosen by looking at the untouched results.
- **Not rerun since:** the untouched ratings are the third amendment code's, not the final code's. The values (the
  first table) don't change under the later changes in CN and HK (they act on targets, centres and ratings); the
  ratings would. So the final rule's ratings have no clean out-of-sample test yet; its values have this one.

| label | market | companies | valued | median | median_90% | q25 | q75 | median_abs | under_1/3 | over_3 | half_range |
|---|---|---|---|---|---|---|---|---|---|---|---|
| before49 | cn | 20 | 12 | 0.17 | +0.00..+0.39 | -0.01 | 0.41 | 0.23 | 0.00 | 0.08 | 0.33 |
| before49 | hk | 20 | 13 | 0.22 | -0.13..+0.37 | -0.13 | 0.37 | 0.22 | 0.00 | 0.08 | 0.39 |
| after49, first (fixed) | cn | 20 | 20 | -0.15 | -0.40..+0.19 | -1.51 | 0.27 | 0.44 | 0.30 | 0.05 | 0.30 |
| after49, first (fixed) | hk | 20 | 20 | 0.67 | +0.23..+1.11 | -0.01 | 1.28 | 1.17 | 0.20 | 0.35 | 0.37 |

(The 20:43 revaluation's values are the same, row for row.) The rated number, ln(price over the value against its
group), the same in both runs: CN median -0.29 (q25 -1.10, q75 1.07), HK -0.48 (-0.86, 0.05); the alarm on 70% (CN)
and 55% (HK). Ratings:

| run | CN 买入 | 卖出 | 持有 | HK 买入 | 卖出 | 持有 | held on the alarm | blocked | confidence 低 |
|---|---|---|---|---|---|---|---|---|---|
| first, 19:59 (fixed) | 4 | 6 | 10 | 3 | 2 | 15 | - | 7 | 29 of 40 |
| check, 20:43 (third amendment) | 1 | 0 | 19 | 2 | 0 | 18 | 12 | 7 | 29 of 40 |

Every company is valued now (25 of 40 before, the rest 持有 on the price). What it says: out of sample the value spreads
as on the bench (half the companies at twice or half their group's level). The first run rated 8 卖出 and 7 买入 of
40 on such gaps; the alarm, written before that result, holds 12 of them.

Like with like, the development bench's CN and HK companies on the same code (the bench's second and third runs ran
on the same code as the untouched sample's two, minutes apart; values_after49_run2.csv and _run3.csv):

| code | bench CN+HK: 买入 or 卖出 of rated | untouched CN+HK |
|---|---|---|
| second amendment (the untouched result fixed in advance) | 32 of 79, 41% (11 买入, 21 卖出) | 15 of 40, 38% (7 买入, 8 卖出) |
| third amendment (the alarm's demotion) | 6 of 79, 8% | 3 of 40, 8% |
| final (fourth and fifth amendments) | the final bench, below | not run |

On the same code the shares agree; the bench's 6% at the end is the later changes' (the method's centre and the
year's check), not a difference between the bench and the sample. Within the 41% and 38%, the bench has more 卖出
(27% of names against 20%): about one standard error of a 40-name draw (7 points), so nothing to explain.

### The held-out and fresh companies, rerun (a check, labelled so)
Stage 41's held-out companies (heldout/values_after49.csv) and stage 42b's fresh ones (fresh42b/, now with CN sheets
frozen since), section 41's and 42's tables:

| check | label | market | companies | valued | median | q25 | q75 | median_abs | under_1/3 | inside | half_range |
|---|---|---|---|---|---|---|---|---|---|---|---|
| held-out | after41 | cn | 21 | 19 | 0.15 | -0.11 | 0.30 | 0.24 | 0.05 | 0.79 | 0.38 |
| held-out | after41 | hk | 21 | 15 | 0.05 | -0.22 | 0.23 | 0.24 | 0.00 | 0.80 | 0.44 |
| held-out | after41 | us | 20 | 15 | 0.15 | -0.14 | 0.56 | 0.25 | 0.00 | 0.47 | 0.30 |
| held-out | after49 | cn | 21 | 21 | -0.22 | -0.86 | 0.22 | 0.61 | 0.24 | 0.33 | 0.32 |
| held-out | after49 | hk | 21 | 20 | -0.16 | -1.27 | 0.49 | 0.99 | 0.30 | 0.33 | 0.50 |
| held-out | after49 | us | 20 | 19 | -0.43 | -1.02 | 0.02 | 0.55 | 0.21 | 0.20 | 0.30 |
| fresh | after42b | hk | 20 | 16 | 0.18 | 0.04 | 0.46 | 0.31 | 0.00 | 0.69 | 0.42 |
| fresh | after42b | us | 20 | 18 | -0.02 | -0.20 | 0.27 | 0.24 | 0.00 | 0.72 | 0.34 |
| fresh | after49 | cn | 20 | 20 | -0.31 | -0.55 | 0.56 | 0.56 | 0.10 | 0.25 | 0.31 |
| fresh | after49 | hk | 20 | 19 | 0.39 | -1.46 | 1.30 | 1.38 | 0.32 | 0.21 | 0.37 |
| fresh | after49 | us | 20 | 18 | -1.03 | -1.23 | -0.39 | 1.03 | 0.50 | 0.00 | 0.31 |

The rated number, ln(price over the value against its group), medians: held-out CN -0.42, HK 0.05, US -0.47; fresh CN
-0.33, HK -0.46, US 0.14; the alarm on 43-70%. Ratings: held-out 5 买入, 57 持有 (18 held on the alarm, 1 by the year's check: 03692 卖出); fresh 5
买入, 54 持有, 1 不评级 (12 held). What changed is what the table measures: until stage 48 the value was a combination
weighted toward methods that land near the price, so it sat near the price (median_abs 0.22-0.31) and its range held
the price carried a year 47-80% of the time; the intrinsic value reads no price, so it sits where the model puts it
(the US's DCF at about a third to two thirds of the price, as stage 47 found) and its range, the value's own scenarios,
holds next year's price 0-33% of the time. That range is not a range for the year's price and the page doesn't say it
is: the 12-month target is the base case.

### The spot checks, page 1 read (data/backtest/bench/stage49_spots.md)
Seventeen companies on the bench's frozen day, at least one per type and market, valued by the final code (after the
fifth amendment; the run before it: stage49_spots_run5.md) with no network; the code's page-1 lines read (DeepSeek's words need .env, which this stage didn't read). Every page says the
cash the holder can receive (the next dividend and the first year's free cash flow a share), what the price assumes
(the reverse solve on it) and what would prove the case wrong; the drug makers' (Novo, Lilly, Zoetis, BeiGene) say what
the model can't see until stage 54. Price over the value against its group, then the rating:
- US: NVO 0.31 持有 (the alarm: 3.2x; the base case -11.5% disagrees), LLY 2.59 持有 (the alarm; the base case +50%),
  NVDA 0.42 持有 (the alarm; the base case +80%, short of the very high level's line), ZTS 0.59 持有 (extreme level after
  its red flags and group), AMZN 1.48 持有 (卖出 by the value at medium's 1.35; the year's check: its base case +39.4%
  with the dividend, at today's 34.9x on the consensus's basis, against the market's 9.5%), TSM 0.64 买入, JPM 1.11 持有, O 1.15 持有 (against the dividend model's 0.72).
- HK: 00700 0.76 持有 (买入 by the value at the low level; the year's check: -0.9% against 6.5%), 02318 1.17 持有,
  00823 0.52 持有 (买入 by the value; the year's check: +5.9% with its 9.6% dividend against 9.7%; confidence 低: Hong
  Kong has under ten dividend-model members based outside the mainland, so its size group's 0.50 sets its centre).
- CN: 600519 0.79 持有 (high level after its red flags), 600036 0.87 持有, 601088 0.68 买入 (against CN's dividend
  model's 0.64), 688235 1.28 持有, 688795 0.54 持有 (very high), 601318 1.05 持有.

### The members' table and its time
market.values now keeps, per member, the type, main method, value over price, its range's ends, the base case over
price, the dividend yield, the loss share and the error group (tests/test_stage49.py: a member's card and its research
report on one sheet and day give the same numbers). Valuing every member took about a tenth longer than keeping one
method's value (about 3.3 minutes for the three markets on the bench's day), so the 06:30 run keeps every member, not a
shortlist.

### Open (not fixed here; for the stage that owns it)
The first three were taken up by stage 49b (section 49b); they are kept here as written.
- **A DCF of a tenth of the price or less at indebted acquirers and utilities** (Smucker 0.24 against 126.86, Global
  Payments, Zimmer Biomet, CNH, Dominion, China Southern 600029): their own 5-year sales to capital
  carries acquired goodwill (Smucker 0.64 after Hostess, Global Payments 0.22), so modelled growth earns less than its
  cost and the operations fall below the debt. The alarm holds them (持有, 低) and page 1 names the assumption; the value
  page still shows a number a reader will find odd. Damodaran measures a return on new investment without acquisition
  goodwill where growth is organic: a DCF stage's question (stage 47's sales-to-capital rule), not this one's.
- **ADRs Damodaran lists only at home** (Novo Nordisk) take the total market's industry inputs: an ADR-to-home-ticker
  map would give them their industry.
- **The consensus's optimism in the year's check:** the base case is the consensus's next-year growth at today's
  multiple, and that growth runs high, most in CN (bench medians of the base case over price: CN 1.31, HK 1.26, US
  1.08), so the check holds a 卖出 more often than a 买入 (members on the bench's day: 卖出 20 to 7 in CN, 28 to 7 in
  HK, 27 to 1 in the US; 买入 56 to 56, 25 to 23, 56 to 42). Reading the year against its group's base case would
  cancel the shared optimism; untested, for the research record to show whether it costs.
- **Whether the value against its group predicts the year** is untested: M1 found no convergence within a year for
  Frankel and Lee's value on our panel; the dated forecasts stage 46's record keeps will test ours as they mature.

## 49b. Stage 49b: the valuation's open faults; the clean out-of-sample test (2026-12-08)
Stage 49's "Open" above. The rules: PLAN.md "Forecast" (since stage 49b), "Data" (an ADR's industry) and "Rating"
(the year's own figures). The candidates, each written in the shared notes before its run, and the amendments, each
written before the rerun it prompted: stage-49b-candidates.md. Commands:

    uv run python -m backtest.bench values --label after49b         # and --heldout; backtest.fresh values --label after49b
    STOCKREPORT_DATA=$PWD/data/backtest/bench/frozen uv run python -m backtest.combine relative   # the error table
    uv run python -m backtest.fresh build --seed 47                  # the untouched sample's US half (SEC_USER_AGENT)
    PYTHONPATH=$PWD uv run python -m backtest.fresh values --seed 47 --label after49b   # once, on the final code

One change at a time on the bench (values_after49 -> _a1 -> _a -> _ab -> after49b_run1 -> after49b): A1 alone, then
U, then B1, then C1; then the two amendments the bench prompted (A1b, R) and one fault (F), then IV_ERRORS remeasured.
A3 and A4 need lines the frozen sheets don't carry (stage 48's `unusual`, the statements' impairments), so they were
measured on live rebuilds and move nothing on the bench.

### (a) Near-zero DCFs
Diagnosis before any change (the DCF's inputs dumped for the frozen sheets): Smucker's own sales to capital 0.64
(capital 12.4bn with 5.2bn of goodwill), reinvestment 0.57bn a year against NOPAT 0.47bn; Global Payments 0.22
(goodwill 17bn of 36bn), Zimmer Biomet 0.41; Dominion 0.225 at a 23.5% margin (new capital 4.2% after tax against a
7.2% cost); CNH: captive-finance debt (26.8bn) against the machinery business's EBIT; China Southern: no goodwill, an
airline earning 1-2% on its capital with lease debt of 221bn.

Source read: Damodaran, "Return on Capital (ROC), ROIC and ROE: Measurement and Implications" (2007), pp. 40-45
(goodwill: mismeasured assets, growth assets, synergy, overpayment; growth assets don't belong in capital invested;
practitioners net all of it or none; P&G with Gillette: 10.63% with goodwill, 26.15% without) and p. 43 (operating
income before goodwill amortization and write-offs); rate-of-return regulation: Bluefield (1923), Hope Natural Gas
(1944).

| change | what it does | values moved > 5% (bench) | ratings moved |
|---|---|---|---|
| A1 organic capital | own sales to capital and the floor's net investment without goodwill | 31: GPN 0.00 -> 0.20, SJM 0.00 -> 0.09, ZBH 0.09 -> 0.18, DHR 0.12 -> 0.28, SNX 0.48 -> 0.94, 605077 0.23 -> 1.03, 00001 1.04 -> 1.94, 01910 0.61 -> 0.96; LYV 0.23 -> 0.00 (below) | ZM 持有 -> 买入, TSM 买入 -> 持有 |
| U regulated returns | a utility's new capital earns its cost | D 0.04 -> 0.12; 600642 0.53 -> 0.33 (below) | none |
| B1 ADR industry | his home row by name | HMC, CNI, MT (0.20 -> 1.05), SOBO, GLLD | none |
| C1 group's year | no value moves | none | 601881, 000858, ZM 买入 -> 持有; DHR 持有 -> 卖出 |
| A1b, U-US, R and F, one run (after49b_run1) | below | 57 in all: LYV 0.00 -> 0.16 (A1b); 600642 0.33 -> 0.72 (U-US); UTL 0.00 -> 0.24, D 0.12 -> 0.16 (R); VOD 0.08 -> 0.48, 00293 0.34 -> 1.01, 06666 0.28 -> 0.80, 00788 0.50 -> 1.06, 688122 0.02 -> 0.09 (F; the rest mostly small CN and HK companies, through the members' centres too) | NVDA 持有 -> 买入, 603766 -> 买入, 01530 -> 卖出, BABA and 06031 off 买入 |
| IV_ERRORS remeasured | US DCF 51-200 and 201+, normal-year 51-200 now pass stage 40's limits | none | MCD 持有 -> 卖出 |

(value over price; development and held companies.) Amendments, each written before the rerun:
- **A1b** (Live Nation): its capital without goodwill is negative (customers' prepaid tickets), so A1 sent it to the
  industry's 1.39, at which its 3.2% margin made growth destroy value. A business run on its customers' money needs
  little capital: its own capital with goodwill (stage 47's measure) comes before the industry's.
- **U-US** (600642, and Yangtze Power 卖出 on the live check): Hope and Bluefield set the US regime; China's
  generators sell at benchmark tariffs (Yangtze Power's own record has new capital at 8% against 5.2%) and Hong
  Kong's Scheme of Control permits a return on fixed assets, not a cost of capital. Their own record stands.
- **R** (Unitil 0 with U): the floor from the record (stage 47) kept reinvesting 0.17bn a year against a 0.09bn NOPAT;
  a regulated utility's spending enters its rate base and earns its cost, so counting the outflow without its return
  was the error.
- **F** (a fault in stage 47's floor, found reading 02189 and Vodafone, whose one-path DCF was above the price while the
  mean over the comparable paths was near 0): the floor followed the year before's actual share, so a comparable
  path's one-year rebound (02189's: four falling years, then +87%, 165% of revenue reinvested by the rule) held that
  share for every later year. Written first as a cap at the record's start; that broke stage 47's sourced rule (a
  sustained high-growth share persists after a slowdown: its test and the 585 company-years behind it), so before any
  run it became a cap at the record's highest share. 02189 stays near 0 by its own record (66% of revenue reinvested
  in 2024, no capital released in a slowdown).

**A3 and A4: write-downs** (live; frozen sheets have no such lines). Smucker after A1: 9.58 against 135.16. Its
trailing EBIT 818m, pretax 432m, net 236.9m (tax 45%), and a basis gap of 1.0bn held off every forecast year: the
Hostess write-downs (961.7m in its quarter to 2026-01-31). sec.ttm read them as none (its later 10-Qs tag no zero, so
no year-to-date period): fixed (sec.occurred), and the aggregate tag put first. A first reading, no tax shield on a
write-down, was rejected on Smucker's own 10-K (it reconciles 65.3m of tax on the non-deductible part only): the
write-down is tax-effected at the marginal rate, as adjusted figures do. Tax 45% -> 31%, the gap 1.0bn -> 0.28bn,
value 9.58 -> 38.6 (A3); its margin history before each year's write-downs moved its 8-year median 12.3% -> 14.0%,
value 38.6 -> 43.9 (A4); the report on the final code: 44.99 (range 15.42-67.58), 持有, confidence 中.

What stays near zero on the bench (20 of 151 development companies below a tenth of the price, 27 before; 30 below a
quarter, 39 before), each with its cause, none of this stage's rules:
- loss-makers and the CN fast growers whose own record has new capital earning about its cost (300567, 688122,
  301269, 688220: prices at 50-100 times earnings need a return the record doesn't show); the loss group's spread was
  measured very wide in stage 49 and stays so;
- debt close to the operations' value: Dominion (operations about 51bn against 54bn of debt, minority and preferred;
  its existing capital earns about 5.3% after tax against a 7.4% cost at an equity beta of 1), Genesis Energy, CNH's
  captive finance (stage 50 (b)'s question), China Southern's lease debt (its page: the price needs a 9.5% long-run
  margin against our 3.5%), 601866 (a container lessor with 107bn of debt);
- Farmer Mac (AGM), a lender typed as an operating company (margin 313%): a type fault, for the stage that owns the
  type rules;
- 02189 and 01735: their own records (above; a 1-2% margin at 50% growth).

**After the stage review** (the amendments written in the shared notes as the final runs started; the bench rerun on
the final code, values_after49b against values_after49b_prescope: nothing moved):
- **U's scope**: Damodaran's two regulated industries, Utility (General) and Utility (Water), not his Utilities sector.
  His Power (42 US companies) mixes rate-regulated utilities (Duke, Southern, Eversource) with merchant generators
  (Constellation, NRG, Vistra, Talen, AES) and no free field tells them apart, so it keeps its own record. Dominion and
  Unitil are Utility (General); the bench has no US Power company valued on the rule.
- **sec.occurred's last quarter**: a fiscal year tagged without its nine months gives its last quarter as the year less
  its tagged quarters, else the whole year (a write-down only the 10-K tags). The reading applies to every item stage
  48 reads (gains, stakes' marks, restructuring, impairments): a gain tagged only in its quarter now counts too. Not
  measured apart: the frozen sheets carry none of these lines.

### (b) ADRs Damodaran lists only at home
His company list (indname.xls, the version stored) carries 35,851 companies outside CN, HK and the US with their
industry, sector and country; a US listing he doesn't classify takes the row whose name matches its own once legal
suffixes, punctuation and SEC's state tags are dropped, unique, in its home country where Yahoo gives one (his SIC is
Capital IQ's, not SEC's: a SIC test rejected 12 true matches and was dropped). 115 US listings matched; 101 checked
by hand, none of those wrong; the other 14, and any listing whose home country Yahoo doesn't give, rest on the name
being unique in his list. Novo Nordisk: Drugs (Pharmaceutical) for Denmark (it had taken the total market's inputs).

### (c) The consensus's optimism and the year's check
- CN, measured: FY2026 EPS forecasts of February-April 2026 (Eastmoney's report archive) against the consensus of
  2026-12-07 (three quarters reported): median ln -0.087 (1,198 companies), mean -0.128, 69% cut; by analysts: five or
  fewer -0.134, six to twelve -0.087, thirteen or more -0.059; later forecasts less (May-June -0.064, August-September
  -0.018). The archive's older rows can't be dated to a fiscal year reliably (its EPS slots are relative to the day
  it's read), so no earlier year was measured.
- US, read at the source: Easton and Sommers (2007), I/B/E/S's first median consensus for year t+1 at least 14 days
  after year t's announcement, 1993-2003: mean error -0.041 (2000) to -0.003 (2003) of price, -0.020 overall; the
  implied return 2.84 points too high equal-weighted, 1.60 value-weighted; optimism falls with size.
- HK: no study found; the dated archive starts 2026-10, so nothing measurable yet.
- Chosen (written before running): read the base case's return against its group's (market.year: the value-weighted
  median of the members' base case with the dividend, the group the value is read against). Rejected: lowering
  growth by a measured average (US and HK have no measurement on our data; it leaves the spread of the bias).
  Effect on the bench: 601881 and 000858 买入 -> 持有 (CN groups' years 18-33% against CN's ~6.5% required return),
  ZM 买入 -> 持有, DHR 持有 -> 卖出; state "year" 7 -> 8 of 151. Limit: a company with fewer analysts than its
  group carries more optimism than the group's.

### (d) The dispersion, and whether stage 51 can rank Buys on it
The error table (combine `relative`, development members; ln of the value over price against its group's centre;
half-range in brackets, stage 40's measure):

| market | DCF 1-50 | 51-200 | 201+ | loss |
|---|---|---|---|---|
| US, stage 49 | 0.85, yes (0.64) | 1.09, too wide (0.76) | 1.00, too wide (1.13) | 1.84, biased (1.13) |
| US, 49b | 0.93, yes (0.41) | 0.98, yes (0.42) | 0.99, yes (0.58) | 2.09, biased (0.65) |
| CN, stage 49 | 0.89, yes (0.41) | 1.31, biased (0.59) | 0.92, too wide (1.20) | 0.46, biased (8.55) |
| CN, 49b | 1.12, yes (0.34) | 1.07, too wide (0.76) | 0.96, too wide (1.23) | 0.31, biased (16.5) |
| HK, stage 49 | 0.95, yes (0.67) | 1.17, yes (0.55) | 0.71, biased (1.00) | 0.42, biased (17.5) |
| HK, 49b | 1.00, yes (0.47) | 1.07, yes (0.47) | 0.74, biased (0.88) | 0.42, biased (16.8) |

IV_ERRORS now passes the US's DCF 51-200 and 201+ and its normal-year DCF 51-200 (they widen no longer). Against how
far the same members' prices moved in the year to the frozen day (every member, not only development ones; half the
interquartile range of ln, the value against its group's centre and ln(1 + the 12-month return)):

| market | DCF 1-50 | 51-200 | 201+ | loss | dividend model | excess return |
|---|---|---|---|---|---|---|
| US value | 0.31 | 0.46 | 0.48 | 0.93 | 0.17-0.19 | 0.08-0.18 |
| US price | 0.13 | 0.14 | 0.14 | 0.17 | 0.09 | 0.08-0.10 |
| CN value | 0.41 | 0.59 | 0.74 | 1.19 | 0.10 | 0.10 |
| CN price | 0.14 | 0.22 | 0.20 | 0.18 | 0.05 | 0.10 |
| HK value | 0.40 | 0.55 | 0.65 | 1.22 | 0.15 | 0.16 |
| HK price | 0.21 | 0.22 | 0.23 | 0.34 | 0.16 | 0.13 |

Share of DCF-valued members at twice or half their group's level: US 17-36%, CN 35-46%, HK 35-52% (loss groups
62-70%). **Verdict: no, not for the DCF.** Its spread around its group is two to four times a year's price moves, and
M1 found no closing of such gaps within a year, so ranking Buys by the size of the DCF's gap would rank mostly the
model's error. The dividend and excess-return models' spreads are about a year's moves. What stage 51 must do: use the
value as a test, not a ranking (the price at or below the value by its uncertainty level, as entry 51 already says,
and the alarm's demotion kept), and rank the ten by the case's own measures (the moat and returns on capital, the
balance sheet, the evidence of recovery), not by value over price. Written in PLAN entry 51.

### (e) The untouched sample's US half, once, on the final code
Stage 47's untouched sample (seed 47, drawn 2026-12-06, unopened until stage 49), its US half's sheets built
2026-12-08 (`backtest.fresh build --seed 47`, 20 of 20) and valued once, offline, after every fix above
(`backtest.fresh values --seed 47 --label after49b`); beside the bench's development companies on the same code.
Value over price:

| set | companies | valued | median | quartiles | below 0.1 | below 0.25 | over 3 | alarm | 买入 | 持有 | 卖出 | 不评级 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| untouched, US | 20 | 19 | 0.55 | 0.37-0.75 | 1 | 3 | 0 | 2 | 1 | 16 | 2 | 1 |
| bench, US | 57 | 53 | 0.66 | 0.26-0.97 | 5 | 13 | 3 | 24 | 1 | 49 | 3 | 2 |
| untouched, CN (check) | 20 | 20 | 1.12 | 0.29-1.63 | 2 | 5 | 1 | 13 | 0 | 20 | 0 | 0 |
| untouched, HK (check) | 20 | 20 | 1.90 | 1.15-4.11 | 0 | 1 | 7 | 11 | 0 | 20 | 0 | 0 |
| bench, CN | 48 | 45 | 0.95 | 0.25-1.56 | 10 | 11 | 7 | 25 | 2 | 43 | 0 | 2 |
| bench, HK | 46 | 44 | 1.31 | 0.76-2.56 | 5 | 6 | 7 | 21 | 1 | 42 | 1 | 2 |

(CN and HK were valued on stage 49's code before; their rows here are a check, not this test.) The US half: 买入 Ares
Management; 卖出 Hilton (0.34) and Public Storage (0.53, its dividend model); the one value below a tenth, SiTime
(0.009), is a cyclical whose normal year reads its own record, losses in 6 of 8 years (2023-2025 among them): a
stated cause, held at 持有 by the alarm. The US values sit lower against the price than the bench's (0.55 against
0.66, a narrower spread, fewer alarms): the US DCF's known level, which stage 49 reads against the group's centre.

**A fault it showed, fixed and labelled (the test not rerun):** Exxon was typed pre-revenue (不评级, "no revenue").
It re-registered as a holding company in 2026 (ExxonMobil Holdings, a new SEC registration; the old one filed its
delisting 2026-07-02): SEC's file under the new one held one 10-Q (98 concepts, no annual report) and Yahoo's trailing
year its profit (operating income 48bn) without a revenue line. Fixed: an operating profit with no revenue is revenue
unknown, not none: 不评级 for the missing revenue (facts.unavailable), the type's tests not run; and sec.complete adds
the newest annual report when a filer's file holds 10-Qs only (Exxon's new registration has none yet). Its report
on the fixed code: 不评级, "缺少估值所需的12个月收入". Not fixed: its history under the old registration (free data
doesn't link the two; a hand-made map would be a per-company assumption).

### The held-out and fresh checks (stage 49's code against this stage's)
`values --heldout` and `backtest.fresh values` (stage 42b's 60), labelled checks, not tests of this stage:

| set | market | median value/price, 49 -> 49b | below 1/3 | 买入 | 卖出 | alarm |
|---|---|---|---|---|---|---|
| held-out | CN | 0.80 -> 1.03 | 0.24 -> 0.14 | 3 -> 1 | 0 -> 0 | 12 -> 10 |
| held-out | HK | 0.86 -> 1.08 | 0.30 -> 0.14 | 1 -> 0 | 0 -> 2 | 9 -> 9 |
| held-out | US | 0.65 -> 0.75 | 0.21 -> 0.16 | 1 -> 1 | 0 -> 0 | 10 -> 12 |
| fresh 42b | CN | 0.74 -> 1.28 | 0.10 -> 0.05 | 2 -> 1 | 0 -> 0 | 9 -> 9 |
| fresh 42b | HK | 1.47 -> 2.17 | 0.32 -> 0.26 | 1 -> 1 | 0 -> 0 | 14 -> 13 |
| fresh 42b | US | 0.36 -> 0.53 | 0.50 -> 0.28 | 2 -> 0 | 0 -> 3 | 9 -> 7 |

Ratings moved: held-out 603658, 601166, MSFT, 02388 off 买入 (the year against its group, C1), APH to 买入, 00270
and 03692 to 卖出; fresh 601169, SWKS, EXPD off 买入 (C1), GE Vernova to 卖出 (its year against its group), and
PSEG and Con Edison to 卖出: regulated utilities (Utility (General)) whose value went from near zero (0.01 and 0.12,
held at 持有 by the alarm) to 19.94 and 37.49 against 76.56 and 119.38. What remains is the cost of capital at an
equity beta of 1 (PLAN "The company's own risk"), above what their existing assets earn: open, not this stage's.

### Spot pages (page 1 read; reports/2026-12-08, final code)
NVO 51.02 against 40.91, 持有 (alarm: 2.4x its group; now Drugs (Pharmaceutical)); LLY 266.58 against 1,428.54, 持有
(alarm); NVDA 212.77 against 130.87, 持有 暂定 (its NT 10-Q of 2026-12-04: no 买入 until filed, stage 46's rule);
ZTS 62.85 against 83.32, 持有, confidence 高; SJM 44.99 against 135.16, 持有; D 7.06 against 68.82, 持有 (alarm;
page 1 now names the margin and the return the price implies, 3.0% against 9.7%, not a growth figure: the reverse
solve had found +57.6% a year from the unpaid first year, fixed); 600029 0.00 against 5.06, 持有 (alarm; the price
needs a 9.5% long-run margin against 3.5%); 00002 33.45 against 79.55, 持有. A fault seen, not this stage's: CLP's
risk paragraph repeats a fact phrase inside DeepSeek's sentence ("同类公司里只有现价对增长的要求很高（同类公司里 1%
做到过）做到过"): the words' fact-key fill, for the stage that owns the words.

## 49c. Stage 49c: utilities' cash flows, the year against its industry, the moat without goodwill, lenders (2026-12-09)
Stage 49b's "Open". The rules: PLAN.md "Forecast" (a US utility's new capital), "Rating" (the dividend model's cover,
the main method, the alarm, the year's own figures), "The company's own risk" (utilities' betas) and "Types" (a
lender). The candidates, each written in the shared notes before its run (stage-49c-candidates.md): U1-U4, Y1, Y2,
M1, L1, C1. Commands:

    uv run python -m backtest.bench values --label after49c         # and --heldout; backtest.fresh values --label after49c

One change at a time (values_after49b -> c_u1 -> c_u2 -> c_u3 -> c_y1 -> c_y2 -> c_m1 -> c_l1 -> c_c1 -> after49c).
The untouched sample (seed 47) was spent by stage 49b: nothing here is out of sample. The bench, the held-out set
and the fresh 42b set are the development sets they were.

### (a) Utilities valued near zero
Diagnosis before any change (the frozen sheets' methods dumped): Southern's dividend model paid its dividend times
min(cover, 1), with the cover its 5-year free cash flow over its dividends, before any borrowing: -0.45, so 0. Its
DCF was 0 too: in Damodaran's Power industry, not one of 49b's two regulated industries, so its own sales to capital
(new capital earning 6.0% after tax against 7.7%) and the reinvestment floor (10.7bn a year against a 6.75bn NOPAT).
PSEG (Utility (General), regulated already): the dividend model 0 by the same cover, the DCF main at 0.26, because its
dividends were 153% of its FCFE and stage 19 sent that to the DCF. So new capital funded by debt and new shares at the
regulated structure was counted as cash lost, three ways:

- **U1, the cover reads FCFE** (judge.fcfe): free cash flow plus the debt raised over the same 5 years (Damodaran,
  Investment Valuation ch. 14; his Con Edison illustration, ch. 13, reads dividends as a share of FCFE). Fresh: Southern
  0 -> 0.82 of the price, Edison 0 -> 1.44 (its dividend: the consensus EPS x the 5-year GAAP payout, 4.46 against 3.51
  paid: the wildfire charges and the 2025 recovery gain are in that payout, not changed: the stage-15 rule's own
  question); held-out Guangdong Investment (00270) 0.39 -> 0.69, 卖出 -> 持有; bench Blackstone 1.26 -> 1.49.
- **U2, rate regulation from the filer's 10-K** (us.rate_regulated, value.rate_regulated): in his Utilities sector, a
  US company whose latest 10-K tags a regulatory asset or liability (ASC 980) takes 49b's regulated sales to capital
  and no floor. SEC's 2025 10-Ks: Duke, Edison, NextEra, AEP, Xcel, Entergy, PG&E, Dominion, Con Edison, PSEG, AES and
  Southern tag one; Constellation, Vistra, NRG and Talen none. Main values unchanged; the DCF cross-checks: Southern 0
  -> 0.15, Edison 0.02 -> 0.48, NextEra 0 -> 0.09, PG&E 0 -> 0.05.
- **U3, above 110% of FCFE the dividend model stays main** (judge.main_order): with U1 it pays the dividend FCFE
  covers, which is Damodaran's FCFE model; the DCF stood in for it at the cost of capital on the operations, leaving
  the equity a thin remainder. Fresh PSEG dcf -> ddm, 0.26 -> 0.67, 卖出 -> 持有; held-out CLP (00002) 0.45 -> 0.62;
  fresh 600329 0.53 -> 0.47.
- **C1, missing capex is missing** (found after U3, before its run): Dominion, Con Edison and Unitil stayed DCF-main
  because their history's free cash flow was the operating cash flow. Dominion tags capex only as
  PaymentsForProceedsFromProductiveAssets (12.65bn in 2025), Con Edison moved to PaymentsForConstructionInProcess
  from 2023, NextEra's is in its own taxonomy; checks.fcf counted a year without capex as none. sec.py reads the two
  us-gaap concepts; a year without capex is missing; 5-year sums need all five. The frozen sheets hold their history
  as built: no move on the bench; live below.
- **U4, a regulated rate base's growth earns its cost** (found on C1's live rebuilds, before its run): with capex
  right, Dominion's FCFE with its debt is -12.0bn over 2021-25 and Con Edison's -1.8bn: they also issued shares and sold
  businesses (Dominion's gas utilities, Con Edison's clean-energy businesses) to grow the rate base. For a
  rate-regulated company the FCFE is its operating cash flow less depreciation, no debt added: the growth beyond
  depreciation, with the debt and the shares that fund it, earns its cost (Hope, Bluefield; the DCF's regulated sales to
  capital says the same). Dominion 12.81bn against 11.00bn of dividends (0.86), Con Edison 6.65bn against 5.49bn,
  Southern 15.29bn against 14.70bn: all within 80-110%, the dividend model main. The frozen sheets lack depreciation
  (the history didn't keep it): no move on the bench. This is the rule least supported by measurement: written after
  these names' cash flows were read, shown only on one live run each (illustrations, not evidence). Its source is
  the regulation itself (an allowed return at the cost of capital) and Damodaran's capex = depreciation where nothing
  grows, not these names' values.

**Beta, decided before any run, not changed:** Damodaran's January 2026 regression betas are 0.24 (Utility (General)),
0.41 (Water), 0.48 (Power); his Con Edison illustration of 2001 used 0.90 for the same business. His price-to-book
tables (Utility (General) 1.81 on a 10.4% return on equity, Power 2.28 on 12.4%) at 4-5% stable growth imply a cost
of equity of 7.6-8.0% against beta 1's 9.47%. A measure that moved from 0.90 to 0.24 can't set a ten-year rate; Levi
and Welch (2017) find exposures "reasonably indistinguishable" for a cost of equity; and the 1.5-2 points lift a
dividend model by about half (k - g of 5.0 against 3.3 points), the alarm's range, not the near-zero values, which
came from the cash flows.

**Which utilities move, and why not the others.** US: Southern, Edison, PSEG, Dominion, Con Edison (U1-U4: the cash
flows); Duke 120.06 against 130.67 live, its dividend model already main. NextEra: its capex isn't in SEC's standard
data, so after C1 its general FCFE is missing; its regulated cash (operating cash flow less depreciation) needs no
capex, and its dividends are under 80% of it; what it doesn't pay goes into its rate base, so its dividend model stays
main (the stage review's round: its DCF read 8.16 against 85.39 for a moment; 60.98 on the dividend model). NRG and Talen,
merchant generators, keep their record (no regulatory balances). CN: 申能 (600642) stays on its DCF at 0.72: its
dividends are 26% of its FCFE (cash kept, Damodaran's rule), its dividend model 0.98 a cross-check; 广州发展 (600098)
is typed cyclical (1.25, unchanged). HK: CLP's dividend model main (U3), Guangdong Investment's up (U1). U2 and U4 are
US only: China's generators sell at benchmark tariffs and Hong Kong's Scheme of Control permits a return on fixed
assets that isn't a cost of capital (49b's reason).

### (b) The year's check and the alarm
- **Y1, the year against its industry** (decided before the run: the base case is the consensus's growth at today's
  multiple, and what an industry shares cancels within it; the DCF group mixed utilities with megacaps). Damodaran's
  industry with at least ten base cases among the market's members, else 49b's group. Bench: 五粮液 and Zoom 持有 ->
  买入, NVIDIA and TSMC 买入 -> 持有; held-out 603898 持有 -> 买入; fresh 300394 买入 -> 持有. Con Edison stayed 卖出:
  US Utility (General)'s year is 21.6% (11 members; the consensus's next-year growth at today's multiples), its own
  8.7% + 3.3%.
- **Y2, the alarm read the value itself too: withdrawn** (see "Amendment" below). It held McDonald's (0.38), Danaher
  (0.33), Con Edison (0.31) and GE Vernova (0.30) 卖出 -> 持有 and New China Life (01336, 5.40x) 买入 -> 持有, and put
  the alarm on about two thirds of the development sets (bench 73 -> 102 of 160 as its own step).

### (c) The moat without acquired goodwill (M1)
Each history year's return on capital times its capital over its capital less goodwill (value.organic_returns; with
goodwill where that isn't positive), as 49b's sales to capital. Of the frozen sheets with goodwill, 112 read a
different moat; 12 gain one: Salesforce, Danaher, Enbridge, Global Payments, Jacobs, Martin Marietta, Smucker, TD
Synnex, T-Mobile, Trimble, 蓝色光标 and PCCW (00008) (their share of years above the cost 0.0-0.5 -> 0.6-1.0); none
loses one; edges rise most where goodwill is most of the capital (CGI 0.07 -> 1.30, 海尔智家 0.28 -> 0.78, BJ's 0.17
-> 0.55, Amphenol 0.09 -> 0.43); Zimmer Biomet, Viatris and CNH stay without one. Values: bench Smucker 0.09 -> 0.11, Danaher 0.30
-> 0.33, Trimble, Ball, Avery; held-out Jacobs 0.48 -> 0.56, CGI 1.34 -> 1.54, Elevance 0.71 -> 0.79; fresh ICON 0.49
-> 0.56, Somnigroup 0.62 -> 0.72; Zoom 买入 -> 持有 (its group's centre). The fade (the market's measured share kept a
year) bounds the large edges. Limit: CN and HK members' capital has no goodwill line.

### (d) Lenders, the words
- **L1** (revised before its run: SEC's lender group 61 holds AmEx, Nu, Rocket, ORIX, Coinbase, Affirm, Synchrony,
  SoFi and Chime, an exchange and neobanks among them): a company in Damodaran's Financials sector, not classed by its
  market as a bank, insurer or broker, whose interest expense is above its revenue is valued as a bank (facts.lender:
  its revenue is net of the cost of the money it lends, Farmer Mac's 0.41bn against 1.22bn). Farmer Mac: an operating
  company at a 313% margin -> a bank, its excess-return model 247.05 against 167.51, 持有. No bench or members' move.
- **W1**: CLP's risk paragraph set the whole `price_asks` clause where its share belonged ("同类公司里只有现价对增长的要求
  很高（同类公司里 1% 做到过）做到过"). The key is now the word alone (很高/中等/不高) and `price_asks_share` its share.

### The three sets (stage 49b's code against this stage's)

| set | market | median value/price, 49b -> 49c | below 1/3 | 买入 | 卖出 | alarm |
|---|---|---|---|---|---|---|
| bench | CN | 0.72 -> 0.72 | 0.31 -> 0.31 | 2 -> 3 | 0 -> 0 | 25 -> 23 |
| bench | HK | 1.40 -> 1.40 | 0.16 -> 0.16 | 1 -> 1 | 1 -> 2 | 21 -> 18 |
| bench | US | 0.69 -> 0.69 | 0.30 -> 0.30 | 3 -> 1 | 3 -> 2 | 26 -> 25 |
| held-out | CN | 1.03 -> 1.03 | 0.14 -> 0.14 | 1 -> 0 | 0 -> 0 | 10 -> 9 |
| held-out | HK | 1.08 -> 1.08 | 0.14 -> 0.14 | 0 -> 0 | 2 -> 1 | 9 -> 9 |
| held-out | US | 0.73 -> 0.77 | 0.20 -> 0.20 | 1 -> 1 | 0 -> 0 | 12 -> 12 |
| fresh 42b | CN | 1.28 -> 1.28 | 0.05 -> 0.05 | 1 -> 0 | 0 -> 1 | 9 -> 8 |
| fresh 42b | HK | 2.17 -> 2.17 | 0.26 -> 0.26 | 1 -> 0 | 0 -> 0 | 13 -> 12 |
| fresh 42b | US | 0.51 -> 0.62 | 0.35 -> 0.20 | 0 -> 0 | 3 -> 1 | 7 -> 5 |

(The code after both amendments, label after49c4. The merged commit's alarm column read 33, 32, 36, 13, 12, 13, 14,
16, 10; after the first amendment, after49c2: 25, 21, 26, 10, 9, 12, 9, 13, 6.)

Of the fresh set's three 卖出 (PSEG, Con Edison, GE Vernova), PSEG's is gone by its cash flows (U3); Con Edison's
frozen sheet lacks the depreciation U4 reads, so it stays 卖出 there (live: 持有 on its dividend model). The bench's Dominion (0.16) and Unitil (0.24) don't move: their frozen sheets lack the
depreciation U4 reads and Dominion's the capex C1 reads; the live rebuilds do.

### Spot pages (page 1 read; reports/2026-12-09, final code, live data)
Southern 77.88 against 95.31, 持有 暂定 (its dividend model; 49b: 0, the alarm); Con Edison 78.21 against 119.95,
持有 (the dividend model main by U4; 49b: its DCF 37.49, 卖出); PSEG 49.36 against 75.96, 持有 暂定 (49b: 19.94, 卖出);
Dominion 74.24 against 67.79, 持有 暂定 (the dividend model main; a 买入 by value, held first by the quality screen's
5-year free cash flow, after the review by its year, +17.9% against its industry's +21.6%; its DCF 7 a cross-check;
49b: 7.06, the alarm); Duke 120.06 against 130.67, 持有; Farmer Mac a bank, 247.05 against 167.51,
持有 (its year +13.5% against its industry's +18.3%), confidence 低; 申能 6.86 against 9.79, 持有; CLP 47.37 against
79.95, 持有 (its dividend model). Controls: Novo Nordisk 51.04 against 40.74, 持有 (the alarm, 2.3x against its group);
Eli Lilly 272.13 against 1,424.10, 持有 (the alarm, 0.29 against its group; read with the widened alarm, which
also named the value itself, 0.19); NVIDIA
213.72 against 129.86, 持有 暂定 (its late 10-Q; its year +88.3% against semiconductors' +90.0%).
Faults found on these pages and fixed (the words, W1's cause): three keys were clauses written inside DeepSeek's
own sentences, the base-rate judgement (CLP), the year's bar (Farmer Mac: 低于同组中位同行业公司基准情形的中位水平) and
the margin's source (Eli Lilly: 中位数只有趋向自身 8 年中位数 26.3%): each is now a figure and its words as separate
keys; and a direction word written before a gap that starts with it (Con Edison and Duke: 高高 17.2%) is dropped at the
fill. The four reports rerun read clean.

### The stage review (Sonnet, fresh context) and what was done
- The cash checks contradicted the value (high): the quality screen's 5-year free cash flow, the checklist's three
  negative years and the uncovered dividend still read free cash flow after growth capex, blocking a 买入 for every
  regulated utility (Southern, Con Edison, Dominion and PSEG failed the screen on that line alone). Fixed: a
  rate-regulated company's blocks read operating cash flow less depreciation (judge.checks, judge.regulated_cash),
  the same premise as its value. PSEG, without depreciation in its statements, keeps the general reading.
- U4 rests on live runs of the names it was written after (high): agreed and said so in this section and in PLAN
  ("illustrations"); nothing here is out of sample.
- The regulated FCFE required capex it doesn't use (NextEra): fixed; that exposed the <80% branch sending NextEra to
  its DCF (8.16): a rate-regulated company stays on its dividend model (judge.main_order).
- The members' table has no ASC 980 answer (its utilities take the two industries' rule): a limit, written in PLAN.
- The alarm on about two thirds of the companies (medium): kept at the review, withdrawn after the merge (Amendment).
- A year with no capex: the checklist's free-cash-flow item now needs all five years (as the screen does); a missing
  year in the uncovered count isn't counted. history.py's multi-year tables keep fillna(0): the screening's, stage 50's.
- A stale page line said the dividend model isn't used above 110% (compare.py): fixed.
- The alarm counts: the Y2 figures are its own step's; the table's are 49b -> 49c end to end (both right; labelled).

### Amendment (2026-12-09, after the merge): the alarm on the value itself withdrawn
The widening (Y2) came from a misread brief: the "2x or 1/2 is an alarm" rule was said of the 12-month estimate
(Novo's doubled target), and stage 46's base-case alarm has read that since. The value itself sits at about 0.4 of the
price across the US members (stage 38's known DCF level), so the widened alarm fired on two thirds of the companies
and stopped picking out an estimate that looks wrong. Removed alone (rule 12), the alarm on the value against its
group and on the 12-month base case kept; rerun as after49c2 against the merged commit:

| set | alarm | confidence 低 / 中 / 高 | 买入 | 卖出 |
|---|---|---|---|---|
| bench (160) | 101 -> 72 (49b: 72) | 116/20/15 -> 97/35/19 (49b: 97/35/19) | 4 -> 5 | 2 -> 4 |
| held-out (62) | 38 -> 31 (49b: 31) | 43/12/7 -> 40/14/8 (49b: 41/13/8) | 3 -> 3 | 1 -> 1 |
| fresh 42b (60) | 40 -> 28 (49b: 29) | 41/11/7 -> 33/18/8 (49b: 35/17/7) | 1 -> 1 | 0 -> 2 |

Ratings back, each its first rating standing once the alarm no longer holds it; the year's check (the 12-month base
case with its dividend, against the industry's year, else its group's) agrees with each, so none is held:

| company | set | value / price | against its group | base case / price | its year | the bar | rating |
|---|---|---|---|---|---|---|---|
| McDonald's | bench | 0.38 | 0.67 | 1.05 | +7.3% | +15.1% (Restaurant/Dining) | 持有 -> 卖出 |
| Danaher | bench | 0.33 | 0.57 | 1.10 | +10.4% | +43.8% (Healthcare IT) | 持有 -> 卖出 |
| New China Life (01336) | bench | 5.40 | 1.69 | 1.13 | +21.3% | +15.5% (its group) | 持有 -> 买入 |
| Con Edison | fresh | 0.31 | 0.58 | 1.09 | +12.0% | +21.6% (Utility (General)) | 持有 -> 卖出 |
| GE Vernova | fresh | 0.30 | 0.54 | 1.08 | +8.1% | +55.8% (Electrical Equipment) | 持有 -> 卖出 |

Con Edison's 卖出 is the frozen sheet's (no depreciation, so U4 can't apply); live it is 持有 on its dividend model.
Five that the widened alarm held are now held by the year's check instead, still 持有 (Amazon, 兴业银行 601166, 601169,
600329, 01651). The other moves are alarm and confidence only (banks and insurers valued at 2-5x their price, loss-makers at
0.2-0.5). Y2's line above says what it did; "about two thirds" no longer describes the alarm. The 49b -> 49c table
above was the amended code's until the second amendment (below), whose table replaces it. (This section first named
01336 China Taiping; it is New China Life, 新华保险.)

### Second amendment (2026-12-10): the base case on the consensus's own basis, held at the forward P/E
**The cause, confirmed.** The industry and group years read the members' 12-month base cases. A member's consensus is
the snapshot's, with no reported quarters, so forecasts.trailing_eps fell back to reported profit per share and
judge.base set it against an adjusted forecast. On the 2026-12-07 snapshot: Danaher's GAAP 6.16 against its
consensus's 8.59 for this year (the consensus's own step to next year +8%, the members' row +50%); Thermo Fisher 19.09
against 25.26; Waters 1.00 against 14.65 (+1,536%); Yum and GE Vernova the other way (GAAP gains: -48%, -36%). Who took
the fallback: every US and HK member with an earnings base case (699, 289); on the bench's frozen research sheets 11 of
99 US (NVIDIA and PSEG among them) and 62 of 111 HK; CN's 115 and its members are on reported profit, which is
Eastmoney's own basis (研报一致预期 forecasts 归母净利润).

**B, one basis or none** (run after49c3; written before the run in the shared notes). forecasts.trailing_eps no longer
returns reported profit against a non-Eastmoney consensus; without a trailing figure on the consensus's basis,
consensus_years takes the next 12 months back a year at the consensus's own step from this fiscal year to the next
(one basis, a full year, centred on this fiscal year's end rather than today); without both years, no base case.
CN members carry Eastmoney's source, as the research sheets do.

**What remained, and F** (run after49c4, after B). The base cases still above +100% were 13 US, 10 HK and 116 CN, and
every one grew from a depressed year at today's P/E on it: Merck's FY2026 consensus 2.83 against 9.06 (its own
acquired-research charge: +220%), Incyte, AMD, MongoDB; in CN the trailing year to September carries last year's
fourth-quarter write-downs the forecasts leave out (东阳光 0.003 against 0.435 for this year, 洋河 0.041 against 1.024).
Today's P/E on a depressed year, held on the recovered one, prices the recovery twice: a fault of the construction, in
every market. F: the base case holds today's forward P/E on the next 12 months a year on (judge.base, step
"forward"), so no trailing figure enters; where the consensus doesn't reach a year past the next 12 months (Hong
Kong's Yahoo: two years), B's step. Measured on the snapshot before the run: US above +100% 12 -> 1, CN's median +35.5%
-> +17.3%.

The members' years (worktree data, snapshot 2026-12-07; value-weighted medians, as market.year):

| | before | B | B + F |
|---|---|---|---|
| US market (base cases) | +20.8% (699) | +15.3% (697) | +16.6% (699) |
| US above +40% / +100% | 219 / 97 | 54 / 13 | 42 / 2 (Boeing, Humana) |
| Healthcare Information and Technology (Danaher's) | +44.9% | +10.4% | +10.7% |
| Electrical Equipment (GE Vernova's) | +55.8% | +29.0% | +23.6% |
| Restaurant/Dining (McDonald's) | +16.1% | +14.6% | +13.7% |
| Utility (General) (Con Edison's) | +21.6% | +11.1% | +12.2% |
| Drugs (Pharmaceutical) | +72.2% | +15.2% | +17.6% |
| Semiconductor (US) | +90.0% | +66.4% | +41.0% |
| HK market; median; above +100% | +15.2%; +22.3%; 35 | +14.4%; +16.9%; 10 | unchanged (two years) |
| CN market; median; above +100% | +17.7%; +37.4%; 116 | unchanged | +14.6%; +19.8%; 6 |

The bench's own frozen members read Danaher's industry +43.8% -> +10.5%, GE Vernova's +55.8% -> +25.6%, McDonald's
+15.1% -> +14.0%, Con Edison's +21.6% -> +11.9%. What remains is not a fault: CN's +19.8% median (+14.6% by value) is
the consensus's own forecast growth, optimistic (stage 49b: CN FY forecasts cut a median 8.7% by December) and highest
among small companies; semiconductors' +41-45% is the consensus's AI-cycle growth; Hong Kong's 10 tails (昭衍新药, 零跑,
科伦博泰, 信义光能...) are depressed years without a third consensus year, each under the base-case alarm. No median was
set or trimmed.

| set | alarm, after49c2 -> B -> B+F | confidence 低/中/高 | 买入 | 卖出 |
|---|---|---|---|---|
| bench (160) | 72 -> 69 -> 66 | 97/35/19 -> 95/37/19 -> 93/38/20 | 5 -> 5 -> 5 | 4 -> 4 -> 4 |
| held-out (62) | 31 -> 31 -> 30 | 40/14/8 throughout | 3 -> 3 -> 1 | 1 -> 1 -> 1 |
| fresh 42b (60) | 28 -> 27 -> 25 | 33/18/8 -> 33/18/8 -> 32/19/8 | 1 -> 0 -> 0 | 2 -> 1 -> 2 |

Every rating that moved (its year, the bar it is checked against; the base case over the price):

| step | company | set | base case | rating | why |
|---|---|---|---|---|---|
| B | Genesis Energy | bench | 0.04 -> none | 卖出 -> 持有 | its base case was reported profit against another basis; under the alarm (value 0.00 of its group) a 卖出 needs a base case that agrees |
| B | 东方甄选 01797 | bench | 1.80 -> 1.15 | 持有 -> 卖出 | +14.5% against its group's +17.7%; the inflated base case had held it |
| B | 奥克斯电气 02580 | fresh | 1.62 -> 1.20 | 买入 -> 持有 | under the alarm (2.90x its group) +36.8% doesn't carry a 买入 |
| B | Con Edison | fresh | 1.09 | 卖出 -> 持有 | its industry's year fell (+21.6% -> +11.1%) to below its own |
| F | Kimberly-Clark | bench | 0.96 -> 1.11 | 持有 -> 买入 | +17.7% against its group's +11.9% |
| F | Micron | bench | 2.43 -> 1.16 | 买入 -> 持有 | under the alarm (2.36x its group) +16.1% doesn't carry a 买入 (the trailing P/E on its memory peak) |
| F | 广汇能源 600256 | held-out | 1.99 -> 1.20 | 买入 -> 持有 | under the alarm (2.48x) +29.5% doesn't carry it |
| F | 好莱客 603898 | held-out | 1.09 | 买入 -> 持有 | +9.3% against its industry's +10.4% (the CN years moved) |
| F | 达仁堂 600329 | fresh | 1.32 -> 1.14 | 持有 -> 卖出 | +18.1% against Drugs' +18.7% |
| F | Con Edison | fresh | 1.09 -> 1.07 | 持有 -> 卖出 | +9.9% against Utility (General)'s +11.9% |
| F | GE Vernova | fresh | 1.08 -> 1.34 | 卖出 -> 持有 | +34.5% against Electrical Equipment's +25.6% |

McDonald's (+8.1% against +14.0%) and Danaher (+10.42% against +10.54%) stay 卖出 with their years agreeing; Danaher's
margin is a tenth of a point, so its 卖出 rests on the value and on a year no better than its industry's, not on a year
clearly worse. New China Life stays 买入 (+21.3% against +15.5%). Con Edison's fresh-set 卖出 is the frozen sheet's
(no depreciation for U4); live it is 持有 on its dividend model. Open: Hong Kong's base case keeps the fiscal step
until a third consensus year is read.

## 49d. Stage 49d: one appraisal for the lists' table and the research report (2026-12-12 and 13)
Stage 51's check found every Buy finalist it tested 买入 in the members' table and 持有 in its own research report. The
cause, the design and what it touches are in PLAN.md entry 49d, written before the code; the rules are in "Rating"
(the members' table) and "Storage". Snapshot of 2026-12-07 at the closes of 2026-12-11. Nothing here is out of sample: no
rule of valuation was chosen on these figures. Commands:

    uv run python -m stockreport run                                # refreshes the kept inputs, then values the members
    uv run python -m backtest.bench values --label after49d         # and --heldout; backtest.fresh values --label after49d

### The cause: two sets of inputs
The table valued a light sheet made of the daily tables; the report a full one. With the report's inputs put into the
light sheet one group at a time on stage 51's 13 finalists, type, method, value, range, level and base case came out equal
on 13 of 13, so the rules were already the same and the inputs alone differed: the years' accounts, the analysts' count and
range, the dividend yield, the earnings flags. Now one function downloads a valuation's inputs (facts.inputs), one composes
the sheet (facts.build), one values it (rating.read) and one rates it (judge.verdict), for both.

### Agreement, before and after
Stage 51's finalists and 30 members a market drawn at random (seed 49). After: every report built from its own download in
a data folder that had none of the refresh's files, so a fault of the refresh would show.

| the table and the report agree on | | rating | type | level |
|---|---|---|---|---|
| CN finalists (7) | before -> after | 1 -> 7 | 4 -> 7 | 3 -> 7 |
| HK finalists (6) | | 3 -> 6 | 3 -> 6 | 4 -> 6 |
| US finalists (18) | | 9 -> 18 | 17 -> 18 | 9 -> 18 |
| CN random (30) | | 26 -> 30 | 23 -> 30 | 13 -> 30 |
| HK random (30) | | 24 -> 30 | 24 -> 30 | 16 -> 30 |
| US random (30) | | 26 -> 30 | 27 -> 30 | 18 -> 30 |

A sample can't show every case, so the rating step was also run on every member: the report's own code (rating.build) on
each kept sheet, with no request, against the table's row. All 1,971 agree on
rating, type, value, level, centre and bar (three US companies have no share count in either; Norfolk Southern, under a
takeover, is 评级暂停 in both). The first pass found one
more fault, YPF's, below. That check shares the kept inputs, so it says nothing of the downloads; and the sample above had
been used to find faults, so it isn't a test any more. Hence a fresh draw on the final code: 30 other members a market
(seed 50), each report from its own download: the rating and the type agree on 90 of 90, the level on 89, the value within
1% on all that have one but 中国信达 (01359: 4.60 of the price in the table, 0.55 in its report, 持有 in both). Its cause is
Yahoo's lost revenue line, next.

**What can still differ**, each by design or by the clock: a HK or CN report announced late or released since the last
refresh (its filings list is read per report); analysts' figures and prices newer than the kept ones (they are refreshed
weekly, the report's daily); a share count changed since the snapshot (美的 cancelled 1.9% between this snapshot's day
and the report's); an A+H issuer's other line outside the snapshot, at its last month-end close in the table. The quality screen no longer differs: it is in the table (`block`).

### Found, not fixed here: Yahoo's revenue line has been empty since 2026-12-08
Yahoo's fundamentals timeseries sends no TotalRevenue and no DilutedEPS for any company since 2026-12-08 (it also failed
for the US and Hong Kong on 12-01, for a day): in the live daily tables revenue is there for 98-99% of the companies
asked on 12-07 and for none asked on 12-08 and 12-09. Two effects, in the live reports since that day, whatever this stage
does:
- **No second source for revenue.** 中国信达's kept file is of 12-07 and has Yahoo's revenue, 85% off Eastmoney's, so its
  latest year's is left out (the cross-check's rule); its report downloaded the file today, without the line, and kept it.
- **No trailing revenue for US filers of annual 20-F and 40-F reports**, and a few others SEC's file doesn't cover: most of
  the 39 US companies without a rating below.

Tried on a copy: Yahoo still sends OperatingRevenue, the same figure in 199 of 207 company-years of the 52 companies whose
kept files have both (Alibaba's is 4% lower, Novo's 2.4 times as high: the two need a rule). With it 10 of 12 of those US
companies rate (Exxon, HSBC, Novartis, TotalEnergies, Phillips 66, CN Rail, L3Harris, UBS, Sanofi and PulteGroup 持有; Royal
Bank of Canada and Loews still lack a line). A separate task: it changes the daily screening's source too, and the
files kept since 12-08 have to be asked for again (one or two requests a company).

### Faults found on the way, each with its own cause
- **The refresh lost ten US companies' share counts** (Visa, Berkshire, Constellation, Tyson, Ryan, Ares, Hershey, Formula
  One, Warner Music, Coca-Cola Consolidated): it asked without the line's quote, which tells a multi-class filer's
  class. Reports reading the kept file would have failed too. The first "after" sample hid it, because its reports reused
  the refresh's files; hence the clean folder above.
- **A US line's share count** where it isn't one ordinary share (64 companies): market value over price, from Tencent in a
  report and from the screening in the table. Against 35 ADRs' true ratios the screening's is a median 0.1% off (mean
  1.3%), Tencent's 0.7% (2.2%; Toyota, Eni and Diageo about 10%; Ares 27% below the screening's). Both read the
  screening's. América Móvil's level turned on it (a half-range of 19.9% against 20.1%).
- **An ADR priced in Hong Kong** was rated in its US size group in the table (NetEase 卖出 against its report's 持有): ten
  companies. New column `place`.
- **Hong Kong's statements lost 1-2% of their lines** in every report, others each time: pages sorted by date alone.
  Sorted by date and item, and every member's statements asked for again: a figure changed in about four of five, and
  three names moved in or out of 买入 (李宁 02331 and 06031 in, 青岛银行 03866 out).
- **A company that is its own industry's median** was below its own bar by the last digit (600018): compared to 9
  decimals.
- **An earn-out notice read as new results** (业绩承诺, 业绩补偿; 000034): its report dropped the newer forecasts and read
  0.24 of the price where the table read 0.18.
- **A forecast in a currency without a rate** (YPF's revenue, in pesos) made its value "not a number": 卖出 in its report,
  no rating in the table. Not read now; 持有 in both.
- **Five companies that always fail would have stopped every day's refresh at the same place** (found by the stage's
  review): the five failures in a row that end a day's refresh weren't recorded, so they came first again. Recorded now,
  they come last.
- **The refresh inside the daily build** would have kept launchd's job open on a Mac that slept, and the next day's report
  would have been missed: it is a process of its own now, until midnight, one at a time (tried on a copy of the live
  data: it outlives the build, a second one waits, no company is asked twice).
- **Infinite margins** (03858, 02171) and **an equity tag of 0** (Brookfield Infrastructure, whose report crashed) now read
  as missing.

### The members' ratings
| | 买入 | 持有 | 卖出 | 不评级 | 买入 in both |
|---|---|---|---|---|---|
| CN (794), before -> after | 21 -> 19 | 724 -> 750 | 18 -> 21 | 31 -> 4 | 7 |
| HK (388) | 19 -> 10 | 335 -> 351 | 10 -> 16 | 24 -> 11 | 3 |
| US (789) | 38 -> 35 | 693 -> 661 | 37 -> 45 | 21 -> 48 | 16 |

Of the members that would be 买入, a failed check holds 66 in CN, 31 in HK and 58 in the US, nearly all the quality screen, which the old table
couldn't compute. **Hong Kong has exactly ten 买入 names, so stage 51's 10 a market has none to spare there.** Not rated: 48 of the
US's 789; 39 for want of a figure (revenue 24, operating profit 6, a bank's or an insurer's lines 6, a
share count 3), about 5% of the market's value, most of them for the lost revenue line above and not this stage (the old
code gives the same reason on the five tried); seven have no revenue yet, one is under investigation and one under a
takeover.

### The research reports' ratings that moved
Own values didn't move, but 000034's (above) and América Móvil's count; the centres did, as they are now medians of full
sheets. On the 121 reports:

| company | value / price | its group's centre | base case + dividend | the bar | rating |
|---|---|---|---|---|---|
| 兴业银行 601166 | 4.29 | 2.42 -> 2.48 | +11.3% | 14.2% -> 9.6% | 持有 -> 买入: its year no longer below its industry's |
| 丽珠集团 000513 | 1.67 | 0.81 -> 0.88 | +28.0% | 18.8% -> 21.2% | 持有 -> 买入: no longer twice its group, out of the alarm |
| 上港集团 600018 | 1.81 | 0.84 -> 0.99 | +6.0% | 23.2% -> 6.0% | 持有 -> 买入: out of the alarm; it is its industry's median |
| 国博电子 688375 | 0.42 | 0.81 -> 0.88 | +28.8% | 45.2% -> 33.3% | 卖出 -> 持有: under half its group, so under the alarm |
| 乐舒适 02698 | 0.63 | 0.79 -> 1.16 | +20.1% | 21.8% -> 23.7% | 持有 -> 卖出: far below its group's new centre |
| Microsoft | 0.95 | 0.64 -> 0.58 | +22.3% | 22.6% -> 22.3% | 持有 -> 买入: it is its industry's median |
| América Móvil | 0.70 | 0.57 -> 0.55 | +15.1% | 12.9% -> 13.4% | 持有 -> 买入: the count puts its range at 低 |
| NetApp | 0.82 | 0.54 -> 0.58 | +15.6% | 14.0% -> 11.5% | 买入 -> 持有: less above its group |
| Brookfield Infrastructure | | | | | crashed -> 不评级 (no trailing revenue) |

### The older sets
On the same inputs the new code changes nothing: 282 companies, no rating, state, type, method, level, value or target
moved (after49d against after49c4). Their frozen members have light data only, so the centres' move was put on them: each
group's centre and year moved by today's change in that group (the light table against the full one, one snapshot).
No value, target, type or method moved. Ratings moved on 6 of the bench's 160, 2 of the held-out set's 62 and none of the
fresh set's 60:

| company (its price on the set's date) | its group's centre | rating |
|---|---|---|
| 安集科技 688019 | 0.81 -> 0.89 | 持有 -> 卖出: further below its group |
| 中国银河 601881 | 1.20 -> 1.25 | 持有 -> 买入: its year no longer below its industry's |
| 中国神华 601088 | 0.64 -> 0.93 | 买入 -> 持有: priced like its group |
| TANH | 1.59 -> 2.13 | 持有 -> 卖出: further below its group |
| 三一重工 06031 | 1.77 -> 1.68 | 持有 -> 买入: further above its group |
| 新华保险 01336 | 3.19 -> 3.39 | 买入 -> 持有: less above its group |
| 兴业银行 601166 (held-out) | 2.35 -> 2.41 | 持有 -> 买入: its year no longer below its industry's |
| Microsoft (held-out) | 0.68 -> 0.61 | 持有 -> 买入: further above its group |

### Cost, and what WeChat waits for
- The first download: CN 796 companies in 2 h 25 min (7,847 requests), HK 439 in 1 h 45 min (5,039), US 789 in 4 h 7 min
  (6,627): 8.3 hours once, one market after another. Then weekly or on a new filing: 5.9, 3.8 and 12.7 s a company,
  40-45 minutes a day, about 690 Yahoo requests on the 3,200 the build made already. Valuing the members takes no
  request: CN 3 min, HK 1.5, US 3.
- The first day was rehearsed on a copy of the live data (the old tables, no inputs kept): nine reports in the three
  markets came out, reading the old table's centres, and BP was refused as before.
- It starts after the morning's report is written, and its lock is its own. With three downloads running the keyword's text was
  ready in 1.0 s and its PDF in 2.0 s (without DeepSeek's review, at most 20 s more). 13,138 writes by two processes, 70
  killed, beside 52,383 reads: every file whole.
- data/ takes 1.2 GB and reports/ 168 MB with every company kept, of the 2 GB allowed.

## 50. Stage 50: the score's measures: sectors, balance sheets, tax, cyclicals (2026-12-09; backtest/measures.py, stockreport/cycle.py)

Each change alone, in the entry's order, each against the one before it: on the history (the month-end frames, the
score and the live list rules; `measures frame` with the later changes undone, `measures effect`) and on the
2026-12-08 snapshot (the build's inputs scored again, the three lists by the live rules without the buffer, as a
review builds them; `measures snapshot`). Decisions are in PLAN.md entry 50.

  uv run python -m backtest.measures sectors [us cn hk]          # (a) the peer test
  uv run python -m backtest.measures fetch-tax ; ... tax           # (c) SEC's yearly tax frames; pre- against after-tax
  uv run python -m backtest.measures cyclical [us cn hk]         # (d) cyclicals' later returns
  uv run python -m backtest.measures frame <m> <label> [undo ...] ; effect <m> <labels> ; snapshot <m> <undo before> <undo after>

### (a) Which sectors place companies with their real peers
The test is Bhojraj, Lee and Oler (2003, "What's my line?"; read as cited in the literature, not at the source): how
much of the cross-section's variation the groups explain (adjusted R² on group dummies, each month), for the next
month's return and the ratios the score ranks. The groups are the score's: each scheme's sector with financials
apart. Only listings every scheme classifies, today's classification on every month (as the history's sectors
already are).

| US (1,038 listings, 120 months) | return | P/B | P/S | E/P | ROE | gross margin | debt/assets | groups |
|---|---|---|---|---|---|---|---|---|
| Nasdaq's sectors (the build's) | 0.109 | 0.242 | 0.168 | 0.124 | 0.036 | 0.189 | 0.207 | 12.9 |
| Damodaran's sectors | **0.120** | 0.239 | 0.169 | 0.118 | **0.043** | 0.216 | **0.237** | 12.0 |
| Fama-French 12 (SEC SIC; Ken French's Siccodes12) | 0.101 | 0.246 | **0.222** | **0.131** | 0.040 | **0.273** | 0.207 | 13.0 |

Months Damodaran's beat Nasdaq's: return 72%, P/B 40%, P/S 67%, E/P 40%, ROE 74%, gross margin 99%, debt 100%. SIC's
twelve lose on co-movement (42% of months) and debt; they win on P/S and margins. Damodaran's (S&P Capital IQ's eleven
sectors, as GICS) put the stocks that move together together, and fix the faults the review named: Altria, BAT and
Philip Morris move from Health Care to Consumer Staples, Ciena from Utilities to IT, and Cheniere (an LNG exporter)
from Utilities to Energy. Coverage on 2026-12-08: 613 of 737 by his code, 91 ADRs by his home line's name (stage 49b's match, as
research's members), 32 by the majority of classified names sharing their SEC SIC code (4, 3 or 2 digits, at least
5, more than half; only his and his lines' sectors vote, not an earlier pass's fills: after the stage review, which
moved no name on the snapshot or in the US history), 1 (MPLX) unclassified ("Other"). Faults of the fallback: Alibaba, PDD and Trip.com (SIC 7389,
business services) land in IT where GICS has them in Consumer Discretionary.

CN 申万 level 1 against Damodaran's (1,690 listings, 93 months): 申万 explains more of every series in every month
(return 0.203 against 0.121; it has 32 groups to his 12). HK Eastmoney's sectors (the Hang Seng classification, 12
groups) against his: within ±0.01 on every series, the two agree name by name. No fault found: both stay.

| History, US | value spread | score spread | rank corr | buy 20 excess a year | ahead |
|---|---|---|---|---|---|
| Nasdaq's sectors | -0.95 | -2.28 | 0.020 | -2.9% | 29% |
| Damodaran's | -1.21 | -3.42 | 0.009 | -0.4% | 31% |

(spreads: top fifth less bottom fifth within peers, points of 12-month return.) Within the noise of a score that
stage 44 found has no US skill; the choice rests on the peer test, as the entry asks. Snapshot, US: Buy 5 in, 5 out
(in: Lockheed, Expeditors, Allstate, Verizon, Vodafone; out: Cheniere, now #400 among Energy, Reliance (steel) and FEMSA
by their sectors' places, Gen Digital, Texas Instruments); Hold 2 and Sell 2 changed.

### (b) EBIT/EV where the cash isn't the company's
EBIT/EV over market value on 2026-12-08, US, outside the score's financials: Ameriprise 0.08 (its bank's and
insurer's cash), Apollo and Equitable negative (Athene, the policies), KKR 0.62 (Global Atlantic), Franklin 1.97 and
Invesco 1.87 (their consolidated funds' debt); the insurance brokers about 1.2 and T. Rowe 0.90, as an operating
company's. All 17 are in SEC's finance and insurance codes (SIC 6000-6499, universe.fin_sector, the distress screen's
financial sector). A balance-sheet test was looked for and not found: EV over market value at the extremes outside
that sector is airlines, utilities, property and builders (real debt), plus CITIC and Fosun in HK, conglomerates that
consolidate a bank or insurers, which neither SIC nor Damodaran (Diversified) marks. Damodaran's Financials sector
would add Visa, Mastercard, PayPal and the payment processors, whose cash is their own. Rule: EBIT/EV only outside the
financial sector, as Greenblatt and Gray and Carlisle leave financial firms out, and Crawford, Gray and Vogel (JPM
2019, read at the source) and Loughran and Wellman (2011) drop them. CN's and HK's financial sectors already held the
score's financials (HK adds its 金融 sector's non-lenders).

Captive finance (CNH, GM, Ford, Deere, Caterpillar, PACCAR): EV over market value 2.4-3.7 for GM, Ford and CNH; the
finance arm's debt funds receivables whose income EBIT already holds. No free tagged figure separates it: SEC's
companyfacts tag CNH's receivables as NotesReceivableNet (22.3bn), GM's and Ford's and Deere's under their own names;
research's segment table gives the finance segment's revenue (CNH: 2.7bn) and not its debt. Not changed (rule 3: no
per-company figures); the fix is in PLAN.md's Open.

History: no change (the US frames' EV for those 17 is mostly missing or middling: buy 20 -0.4% -> -0.3%; HK's history
has no EBIT). Snapshot: no list changes in any market; Franklin #24 -> #20, Invesco #377 -> #280, T. Rowe #106 -> #138,
the brokers down 20-50 places.

### (c) EV over after-tax EBIT
Read first: Greenblatt's reason for EBIT is to compare operating earnings without the distortions of different tax
rates and debt (The Little Book's appendix, read in secondary sources only); Crawford, Gray and Vogel (2019, read at
the source) find the enterprise multiple's premium is mispricing (expectation errors), not risk, and give no reason
about tax; their sample, as Loughran and Wellman's and Gray and Carlisle's, has US-domiciled firms only (no ADRs), where
statutory rates are near one another. Equinor's case (an ADR taxed 78%) was never in their samples.
Test (US only: the CN and HK tables keep no yearly tax): the normal rate is tax over pretax profit summed over the
last 5 calendar years (at least 3; SEC's frames, a year read from the April after it; 84% of rows known, the rest the
peers' median), EBIT × (1 − rate) over EV ranked among the peers, against the next 12 months' return less the peers'.

| | top-bottom fifth (t) | rank corr (t) |
|---|---|---|
| pre-tax EBIT/EV, every name | -1.07 (-0.25) | 0.025 (0.53) |
| after-tax | -1.59 (-0.35) | 0.020 (0.42) |
| pre-tax, rate 10+ points from the peers' median (23% of rows) | -1.21 (-0.34) | 0.000 |
| after-tax, the same names | -3.64 (-0.96) | -0.004 |

After-tax doesn't rank better, here least where rates differ: not adopted. Equinor's own rate is not in us-gaap frames
(an IFRS 20-F filer), so the history says nothing about it.

### (d) Cyclicals at a peak
Who: the names research's test types cyclical on each date (stockreport/cycle.py, which the daily build uses too:
value.kind_of's test on the annual history, profit to shareholders over revenue in place of the operating margin, the
downturn test, trough branch and other types' precedence left out; Damodaran's industry today, a dual-listed SOE's A
share by industry_like as research does). On 2026-12-08 it types 79 US, 158 CN and 33 HK listings; research's members'
tables 76, 124 and 29, of which 69, 114 and 27 are the same names. At a peak: trailing E/P at
least 1.5 times the normal year's (ep8). The change: a cyclical's trailing E/P, forward E/P and EBIT/EV percentiles
are ep8's.

| among cyclicals | US | CN | HK |
|---|---|---|---|
| companies (share of rows) | 94 (6.2%) | 326 (17.2%) | 55 (5.1%) |
| value family as built: top-bottom (t), rank corr | 5.6 (0.5), 0.078 | 3.5 (0.6), 0.112 | 10.9 (0.6), 0.025 |
| normal year: top-bottom (t), rank corr | 6.9 (0.8), 0.061 | 6.7 (1.7), 0.119 (t 2.3) | -23.5 (-3.2), -0.063 |
| at a peak, 12 months against the peers | -5.7% (the rest +5.9%) | -3.1% (+4.0%) | +15.6% (+2.3%) |

The US and CN agree with the published basis (Graham and Dodd; Anderson and Brooks 2006: an 8-year average earnings
yield nearly doubled the value spread in UK stocks; Damodaran's normalization): peaks lag. HK disagrees, and why was
looked for: its cyclicals at a peak are mostly the state resource companies (中煤能源, 中国铝业, 中国石油, 东方海外,
中国有色矿业, 中海油, 兖矿, 中远海能), led by peak years every year 2020-2025 (coal and oil prices that held, the
state-owned re-rating, dividends). Their A shares, for those with one, led their CN peers by 12.5% at the same dates,
the H shares by 19.9%: the same companies in one stretch, not a market's own rule. Adopted in all three markets
(rule 3: an ingredient from the published evidence, not from one market's backtest). What the history says, plainly:
CN supports it; the US is mixed (peaks lag, but the rank correlation among cyclicals falls); HK contradicts it, and
the only explanation found is about eight companies over 2020-25. Dropping it in HK for them would tune the rule to
those companies and years (rule 12), so it stays there, not proven, and the forward record watches it.

| History, (d) alone | value spread | score spread | rank corr | buy 20 excess | ahead |
|---|---|---|---|---|---|
| US before / after | -1.24 / -1.14 | -3.49 / -3.48 | 0.008 / 0.009 | -0.3% / -0.1% | 31% / 30% |
| CN | 0.18 / 0.77 | 2.85 / 3.63 | 0.079 / 0.079 | +3.5% / +4.9% | 70% / 69% |
| HK | -1.90 / -3.17 | 3.65 / 2.83 | 0.082 / 0.080 | +3.8% / +3.5% | 59% / 60% |

Snapshot (typed by stockreport/cycle.py, as the build and the history; the stage review found the build first read
the previous day's members' table instead): US Buy Micron out (#48 -> #99; forward P/E 3.7 at the memory peak),
STMicro in; Sell Baker Hughes in, Natera out. CN Buy 云铝股份 out (#10 -> #28), 天山铝业 in; Hold 中国联通 in, 公牛集团 out.
HK Buy 中国海洋石油 out (#1 -> #19) and 中国铝业 (#56 -> #143), 兖矿能源 and 洛阳钼业 in; Hold 中国神华 and 招商局港口 in,
中国石化 and 中银航空租赁 out. CF Industries stays #3 and Equinor #1 (their normal years are cheap too: Equinor's 8-year
profit, after its 78% tax, among Energy's). Of the review's names (S3), both are typed cyclical by this test (research's
fuller rule types neither): 卫星化学 falls #6 -> #36 in CN; 中远海控 stays #2 in CN and goes #3 -> #1 in HK: at today's
price its 8-year profit is cheap among its peers too.

### The history rerun (final code; data/history/expect.json, before in data/backtest/expect_before_stage50.json)
| 12 months against the fund | US | CN | HK |
|---|---|---|---|
| Buy 20, before -> after | -2.9% -> -0.1% (ahead 29% -> 30%) | +3.5% -> +4.9% (70% -> 69%) | +3.6% -> +3.5% (60%) |
| Hold 10 | -7.2% -> -6.6% | +0.8% -> +0.2% | -2.9% -> -2.5% |
| Sell 10 | +4.4% -> +4.1% | +5.5% -> +5.5% | +4.3% -> +4.5% |
| the score's rank correlation | 0.020 -> 0.009 | 0.079 -> 0.079 | 0.082 -> 0.080 |

A fault fixed on the way (backtest/panel.py Monthly): HK's monthly prices and the delisted names' table (stage 27) both
held seven codes by 2026-12 (00804, 01765 ...), which stopped the HK history loading; the delisted table now adds only
the names the monthly table lacks.

## 51. Stage 51: Buy, 10 per market, two ways in (2026-12-10; backtest/buys.py, stockreport/buys.py)

The live rule is in PLAN.md "Lists", Buys (stage 51). The history rebuilds the parts that need no dated forecasts;
the stand-ins and the steps were written in the stage's candidates note before any result, and nothing was changed
after (no tuning). The pool (research's 买入) rests on the consensus's forecasts, which no market has dated before
2025-06 (CN's broker archive: 6 formation months with a year's result, one year, not evidence), so the margin of
safety, the year's check, the revisions and the forward growth can't be rebuilt; nor the distress screen's inputs or
research's moat on invested capital in CN and HK.

  uv run python -m backtest.buys run us|cn|hk     # the steps, the limits, expect.json's "buys"
  uv run python -m backtest.qvm run us|cn|hk      # 预期: the ten by the rebuilt rule at the market's limit

- **Stand-ins.** The pool: H1 the value family's top share of the date's names, the share today's pool is of the
  members (2026-12-09: US 65 of 724, CN 47 of 794, HK 23 of 374); H0 every buyable name (no value test). The moat: the
  return on equity public by the date (fade.return_table) against today's cost of equity (fade.hurdle: US 9.63%, CN
  6.48%, HK 8.77%) in most of at least 8 of the last 10 years in CN, 5 in the US and HK (their tables start in 2015).
  The recovery: the normal E/P's sector percentile and the turn from the annual tables; no distress history, so
  strength isn't tested. Ten names, equal amounts only as the way a list is measured; the cost of a round trip each
  year (US 0.2%, CN 0.3%, HK 0.6%).
- **The steps, one change at a time** from the old Buy's ten best scores with sector places ("old top 10"): the ten
  best scores without places; + the value stand-in for the pool; + only names with a case; the rule (+ ordered by the
  case's strength, at the market's limit). Excess is the 12-month return over the fund's, a year, on formation dates.

| 12-month excess over the fund | US choose 2019-06..21 | US check 2022-25 | CN choose 2019-01..21 | CN check | HK choose 2019-09..21 | HK check |
|---|---|---|---|---|---|---|
| old 20 (sector places, equal) | -1.2% | +1.6% | +4.7% | +5.1% | +11.3% | +4.7% |
| old top 10 | -7.9% | -0.3% | +4.1% | +2.3% | +13.2% | +8.5% |
| by score, no places | -5.0% | +2.9% | +3.9% | +2.0% | +19.9% | +9.9% |
| + value stand-in | -3.7% | +3.9% | -0.1% | +13.9% | +7.2% | -2.1% |
| + only with a case | +4.0% | +3.2% | -0.1% | +14.3% | +14.2% | -2.5% |
| H0 (cases alone, no value test) | +7.7% | +2.9% | -4.4% | +0.6% | +8.2% | -4.4% |
| **the rule** (H1 by strength; US at most 2 a sector) | **+9.0%** | **-2.3%** | **+3.6%** | **+10.3%** | **+10.2%** | **-2.9%** |

- **What it shows.**
  - The cases filter (+ only with a case) is small and never clearly negative: US +7.7 points in the choosing years,
    -0.7 in the check; CN 0 and +0.4; HK +7.0 and -0.4.
  - Ordering by the case's strength instead of the score is inconsistent: US +5.0 and -5.5, CN +3.7 and -4.0, HK
    -4.0 and -0.4. Not proven either way; the live rule ranks by the case's strength as entry 51 sets it, and the
    record tracks it.
  - The value stand-in moves results most, and both ways: US +1.3 and +1.0, CN -4.0 and +11.9, HK -12.7 and -12.0.
- **A worse result (rule 12): HK.** The rule trails the old top 10 by 3.0 points a year in the choosing years and
  11.4 in the check. The gap is the stand-in for the pool (-12.7 and -12.0 at that step), not the cases or the order
  (the cases add +7.0 and -0.4, the order -4.0 and -0.4). HK's cheapest 6% on the value family (about 23 names)
  trailed its best scores over 2019-25; the live pool
  is research's 买入, a margin of safety against an intrinsic value that compares each company with its own group, not
  the value family's top. So HK's history says the stand-in lagged, not that research's 买入 does: that part can only
  be tracked forward. Nothing explains it further on this data; the rule isn't called proven in any market.
- **HK again after 49c's second amendment:** the pool's share fell to 15 of 362 rated members; the rule's ten then
  +11.4% a year over the fund in the choosing years and -2.7% in the check (7.5 names a date), the steps as above. US
  and CN wait for their post-amendment counts (Status "Stage 51").
- **The risk check (entry 51 (c)).** Limits per sector (the score's sector, the shared exposure the data carry): none,
  4, 3, 2. Near the market's risk: the overlapping portfolio's annualized volatility at most 1.2 times the fund's and
  its worst 12 months no worse than 1.2 times the fund's worst (ten equal names of typical large-company volatility,
  30%, and correlation, 0.3, run about 1.1 times the market: Elton and Gruber's arithmetic). Chosen on the formation
  dates to 2021, checked once on 2022-25:

| Volatility over the fund's; worst 12 months (fund) | none | 4 | 3 | 2 |
|---|---|---|---|---|
| US choose | 1.36; -17.4% (-18.2%) | 1.36 | 1.36 | 1.28; -13.9% |
| US check | 1.45; -12.9% (-8.2%) | 1.45 | 1.46 | 1.47; -12.9% |
| CN choose | 1.03; -19.6% (-27.3%) | 1.03 | 1.03 | 1.04 |
| CN check | 0.98; -10.6% (-20.9%) | 0.98 | 0.98 | 0.97 |
| HK choose | 0.99; -27.2% (-39.6%) | 0.99 | 0.99 | 0.99 |
| HK check | 0.88; -14.7% (-26.4%) | 0.88 | 0.88 | 0.88 |

  CN and HK are near the market's risk with no limit: none. The US is past it at every limit (ten names run 1.3-1.5
  times the fund whatever the limit: US technology's weight, not one sector's crowding), so the rule's fallback, 2,
  set before the results; it doesn't bring the list to the market's risk, and the page says so ("怎么选").
- **预期 (expect.json, backtest/qvm.py):** the ten by the rule at the market's limit, each month 2019-2025, against
  their basket and the fund; the Buy's broad group is the stand-in pool's names with a case. US +2.3% a year over the
  fund (unproven), CN +7.3% (above), HK +2.1% (unproven). Each 预期 line says which parts are rebuilt
  and that research's rating is tracked only from the first list (expectations.REBUILT, buy_note).


### Amended 2026-12-13: one ranking for the rating and the three lists (entry 51 (h)-(m))

Everything above is the rule until this amendment (the pool: research's 买入 behind a margin of safety; the order: the
case's strength). Since it, the members' ranking decides. What follows measures its weights, its history and the
valuation fixes found on the way.

  uv run python -m backtest.rank                  # what each part of the estimate has earned in a year
  uv run python -m backtest.buys run us|cn|hk     # the Buy's steps and limits under the ranking
  uv run python -m backtest.qvm run us|cn|hk      # 预期: the three lists from the ranking's bands

**The frames.** This section's earlier tables were run on frames copied before stage 50 finished (data/ isn't in git),
so they measured the score before stage 50's changes. From here the frames are stage 50's final ones, and their rank
correlations are its own (US 0.009, CN 0.079, HK 0.080). The two tables aren't comparable line by line; every live
figure comes from here.

**The ranking's weights** (config [rating]). The slope of the 12-month log return, less its date's mean, on each part's
percentile, date by date; the interval resamples blocks of 24 months (baskets.figure).

| | the score alone (month-ends) | 95% | rank correlation | the gap alone (yearly dates) | the two's correlation | weights: score, gap |
|---|---|---|---|---|---|---|
| CN | +0.075 (81) | +0.028 to +0.129 | +0.079 | +0.038 (4) | 0.50 | **0.066, 0.017** |
| US | +0.017 (94) | -0.033 to +0.068 | +0.009 | +0.010 (5) | 0.44 | **0.010, 0.017** |
| HK | +0.107 (109) | +0.039 to +0.171 | +0.080 | +0.074 (6) | 0.49 | **0.099, 0.017** |

- Read it as: the best-scored CN company against the worst earned about 7.5% more over the next year.
- Each weight is what the part earned beside the other (alone = own + correlation x the other's): the two overlap by
  half, and adding both in full would count the overlap twice.
- **The gap has one weight for the three markets,** the mean over all 15 dates (9 above 0), because 4-6 dates a market
  can't tell markets apart. It isn't proven: by year -0.29, -0.02, -0.35, +0.06, +0.34, +0.14 (2017-2022). Its sign
  rests on Frankel and Lee's study, which found the gap pays over two to three years more than in one; the size is
  ours. At most it moves an estimate by 0.85% of a year's return.
- **A correction on the way.** The first version read each market's joint regression on its own few dates: CN 0.016, US
  0.023, HK 0.020. That gave the gap its largest weight in the US, where alone it earned least, only because the US
  score had lost 5% a year on those five dates. Changed for that reason, before today's lists were read.
- The US score's interval crosses 0: the US pages say its ranking has no measured skill.

**The Buy's history under the ranking.** The value gap can't be rebuilt, so the score's part ranks alone in the live bands
(买入: the top 53%); the moat's fair price is stood in for by the cheaper half on the value family. 12-month excess over
the fund, a year:

| | US choose 2019-21 | US check 2022-25 | CN choose | CN check | HK choose | HK check |
|---|---|---|---|---|---|---|
| old top 10 (sector places) | -7.9% | -0.3% | +4.1% | +2.3% | +11.6% | +8.5% |
| by score, no places | -5.0% | +2.9% | +3.9% | +2.0% | +16.7% | +9.9% |
| + only with a case | +3.1% | +1.3% | +4.0% | +2.0% | +18.7% | +10.4% |
| + the moat at a fair price: **the rule** | +3.4% | +1.2% | **+4.0%** | **+2.0%** | **+19.3%** | **+10.5%** |
| the rule, 2 a sector (live in the US) | **+0.8%** | **+1.5%** | +4.3% | +2.5% | +19.4% | +8.3% |
| volatility over the fund's, the live rule | 1.03 | 1.23 | 1.11 | 1.01 | 1.07 | 0.83 |

- **HK's contradiction above is gone, and its cause confirmed.** The first rule trailed the old one by 3.0 and 11.4 points;
  that gap was its stand-in for the pool, the cheapest 4-6% on the value family. Ranking the whole field ends it: the
  rule now leads the old one by 7.7 and 2.0.
- **The US limit.** By the rule set before the first run the choosing dates now need no limit (1.04 times the fund's
  volatility without one), and on the check dates none helps (1.23-1.25 at every limit). The limit of 2 stays as the
  approved design sets it: it cost 2.6 points a year on the choosing dates and gained 0.3 on the check dates, neither
  beyond chance, and it keeps ten names out of one sector.

**The three lists against their baskets and the fund** (12 months, a year, after costs; 95% intervals):

| | US | CN | HK |
|---|---|---|---|
| Buy over its basket | +2.4% (-1.6 to +5.8) | +2.2% (-0.1 to +4.6) | +6.4% (-1.0 to +12.5) |
| Buy over the fund | +1.2% (-0.1 to +2.5) | +2.9% (-1.8 to +7.3) | **+14.1% (+8.1 to +20.2)** |
| Hold over its basket | -0.1% (-3.5 to +2.8) | +1.4% (-4.2 to +7.2) | **-3.9% (-7.5 to -0.1)** |
| Hold over the fund | **-5.7% (-10.3 to -1.6)** | +1.8% (-11.7 to +14.3) | -3.2% (-10.3 to +2.8) |
| Hold's volatility over the fund's | 0.8 | 0.9 | 0.7 |
| Sell over its basket | -0.2% (-7.7 to +9.3) | +1.5% (-2.6 to +5.4) | +5.3% (-1.5 to +14.5) |
| Sell over the fund | -3.1% (-10.3 to +7.3) | +2.4% (-3.9 to +8.4) | +6.7% (-3.8 to +21.4) |
| a typical Sell over the fund | **-9.3% (-12.6 to -5.4)** | **-13.1% (-19.2 to -7.3)** | **-10.0% (-16.2 to -3.9)** |

- **Buy leads its basket and its fund in every market; only HK's lead over the fund has an interval clear of zero, and that
  is less than proof.** 7.7 points of HK's 14.1 are its basket's own lead over the fund, the other 6.4 (the selection)
  include zero, the delisted names are missing (below), and HK's check years had been read before the rule was
  redesigned. The page gives the basket's part beside the total. The US lead is small and its score has no skill of its
  own there; the cases carry it (the step "+ only with a case"), and the live US ranking leans on the value gap (0.017
  against the score's 0.010), which this history can't rebuild: its weight comes from Frankel-Lee values, not from the
  DCF (the page says so).
- **Sell: the typical name lags the fund by 9 to 13 points a year in every market, the list's average doesn't in CN and
  HK.** The two don't conflict: ten volatile names include a few that double, and an average counts them in full
  (Harvey and Siddique's skewness; stage 43's losses say the same). The 预期 line gives both, so "expected to lag" is
  said of a typical name and never of a fall.
- HK's history leaves out the names delisted before 2023, and these frames hold restated figures: the levels flatter the
  lists (qvm.py's docstring), the comparison with the basket less so.

**Values near zero** (entry 51 (m)), every member before and after the two fixes, on 2026-12-13's snapshot:

| | valued | value under a tenth of the price | median value over price | spread (p75 - p25 of its log) | moved by over 5% of the price | ratings changed |
|---|---|---|---|---|---|---|
| US | 710 | 40 -> 33 | 0.64 -> 0.64 | 0.83 -> 0.81 | 26 (25 up) | 16 of 735 |
| CN | 781 | 100 -> 95 | 0.89 -> 0.90 | 1.47 -> 1.45 | 40 (30 up) | 6 of 795 |
| HK | 375 | 24 -> 23 | 1.50 -> 1.56 | 1.32 -> 1.30 | 30 (19 up) | 4 of 393 |

Uber 0.00 -> 0.86 of its price, Marvell 0.00 -> 1.17, Salt Lake Industry 0.08 -> 1.33, Lilly 0.21 -> 0.23. The rest near
zero have three other causes, none of them a one-line fault: companies priced on businesses their accounts don't show
yet (Tesla, the loss-making chip makers); heavy builders whose capital is spent before its revenue arrives (China's
nuclear and wind generators, its contractors), where the floor counts the spending and no forecast counts the plant;
and companies with a lender inside (GM, CNH: the finance arm's debt taken off in full). By its place, such a value
counts as the bottom of the ranking, at most 0.85% of a year's return; the page shows it as the long-run case. The two
structural ones are named for stage 53.

**Values far above the price** (entry 51 (n)), every member at each step on 2026-12-13's snapshot: V/P is the
intrinsic value over the price; "spread" the p75 less the p25 of its log.

| | step | median V/P | under a tenth | over 3 times | over 5 times | spread | moved by over 5% of the price |
|---|---|---|---|---|---|---|---|
| HK (375 valued) | figures read wrongly (cycle average, dividend path, currency, missing debt, deposits) | 1.56 -> 1.56 | | 90 -> 86 | 32 -> 32 | 1.30 -> 1.20 | |
| | the subsidiaries' other owners, the company's own tax | 1.56 -> 1.48 | 27 -> 26 | 86 -> 82 | 32 -> 24 | 1.20 -> 1.21 | 141 (23 up) |
| | how long fast growth lasts | 1.48 -> 1.40 | 26 -> 24 | 82 -> 76 | 24 -> 22 | 1.21 -> 1.21 | 174 (42 up) |
| CN (781) | figures read wrongly | 0.90 -> 0.89 | | 63 -> 57 | 13 -> 12 | | |
| | other owners, own tax | 0.89 -> 0.85 | 97 -> 98 | 57 -> 47 | 12 -> 8 | 1.44 -> 1.40 | 220 (42 up) |
| | how long fast growth lasts | 0.85 -> 0.80 | 98 -> 103 | 47 -> 43 | 8 -> 6 | 1.40 -> 1.48 | 250 (18 up) |
| US (710) | figures read wrongly | 0.64 -> 0.64 | | 10 -> 6 | 4 -> 1 | | |
| | other owners, own tax | 0.64 -> 0.64 | 35 -> 34 | 6 -> 4 | 1 -> 1 | 0.81 -> 0.81 | 59 (11 up) |
| | how long fast growth lasts | 0.64 -> 0.62 | 34 -> 34 | 4 -> 4 | 1 -> 1 | 0.81 -> 0.80 | 71 (9 up) |

- Figures read wrongly: Infosys 39.6 -> 0.66, Weyerhaeuser 35.5 -> 0.75, Genmab 4.2 -> 0.67, Synchrony 5.1 -> 2.4, Ford
  1.33 -> 0.56, American Express 1.40 -> 0.94, 洋河 8.5 -> 0.70, 中国中铁 H 2.19 -> 0.25; up: Pfizer 0.39 -> 0.82, 新奥能源
  0.17 -> 2.79.
- Other owners and own tax: 复星国际 12.6 -> 5.1, 中航科工 11.2 -> 3.8, 联想控股 17.5 -> 10.4, 天齐锂业 H 14.1 -> 7.1,
  深圳控股 7.2 -> 1.1, 华润置地 6.4 -> 4.1, KKR 3.6 -> 1.8, Equinor 2.9 -> 1.2, Equitable 3.7 -> 2.6.
- How long fast growth lasts: 迪哲医药 12.5 -> 3.6, 基石药业 8.3 -> 2.3, 剑桥科技 7.8 -> 5.3, 新易盛 5.3 -> 3.8, 建滔积层板
  3.5 -> 2.2, 沪电股份 2.3 -> 1.7, CRDO 2.0 -> 1.2, Ciena 1.0 -> 0.5, ASML 1.1 -> 0.8; up: 滔搏 4.4 -> 6.3, Apollo 0.9 ->
  1.5. NVIDIA unchanged at 1.9.
- None of these was chosen by a list or a return: each is a line read wrongly, or a path that history contradicts. The
  history above rests on the score alone and doesn't move. The ratings are ranks, so their shares can't move either.

**How long fast growth lasts** (`uv run python -m backtest.forecast persist`). Each half of the companies is predicted from
the other half's shares (HK from China's); revenue 8 years on (HK 7) against what the company did, as logs, and summed
over the group (predicted over done; 1 is right). "Equal steps" is the rule of stages 47-50.

| | growth in the year, against the economy's | companies | median error: equal steps, measured | typical size of the error | summed |
|---|---|---|---|---|---|
| US | 3-10 points above | 676 | +0.16, +0.03 | 0.29, 0.27 | 1.07, 0.93 |
| | 10-20 above | 405 | +0.37, +0.09 | 0.47, 0.33 | 1.24, 0.92 |
| | 20 or more above | 355 | **+1.01, +0.24** | 1.03, 0.56 | 56, 0.99 |
| | 5 years running above | 158 | +0.10, 0.00 | 0.32, 0.33 | 1.31, 1.01 |
| | 3-10 below | 604 | +0.02, +0.12 | 0.27, 0.26 | 0.93, 1.03 |
| | 10-20 below | 331 | -0.29, -0.08 | 0.43, 0.33 | 0.63, 0.79 |
| | 20 or more below | 215 | -1.04, -0.49 | 1.05, 0.64 | 0.27, 0.46 |
| CN | 3-10 above | 1604 | +0.08, -0.08 | 0.43, 0.45 | 0.81, 0.69 |
| | 10-20 above | 1597 | +0.35, -0.01 | 0.57, 0.48 | 1.04, 0.73 |
| | 20 or more above | 1861 | **+1.31, +0.37** | 1.33, 0.68 | 67, 1.07 |
| | 5 years running above | 387 | +0.50, +0.18 | 0.71, 0.62 | 2.55, 1.02 |
| | 3-10 below | 1563 | -0.16, -0.01 | 0.47, 0.43 | 0.60, 0.70 |
| | 10-20 below | 1377 | -0.43, -0.08 | 0.63, 0.51 | 0.42, 0.60 |
| | 20 or more below | 1207 | -1.09, -0.29 | 1.15, 0.64 | 0.21, 0.45 |
| HK | 3-10 above | 168 | +0.40, +0.24 | 0.44, 0.39 | 1.32, 1.11 |
| | 10-20 above | 164 | +0.57, +0.19 | 0.62, 0.39 | 1.47, 1.00 |
| | 20 or more above | 190 | **+1.64, +0.59** | 1.64, 0.74 | 79, 1.44 |
| | 20 or more below | 135 | -0.71, +0.20 | 0.81, 0.57 | 0.34, 0.81 |

The gain is largest where the old rule erred most, after a very fast or a very bad year, and the typical error is
smaller or the same in 16 of 18 groups. It still overshoots after a year 20 points above the economy (1.3 to 1.8 times
at the median) and stays too low after a steep fall, less so than before.

**Lines read on another basis, write-downs and pipelines** (the last fixes of entry 51 (n)), every member before and after:

| | valued | median V/P | under a tenth | over 3 times | moved by over 5% of the price | ratings changed |
|---|---|---|---|---|---|---|
| US | 710 -> 709 | 0.62 -> 0.63 | 34 -> 31 | 4 -> 4 | 49 (43 up) | 23 of 735 |
| CN | 781 | 0.80 | 103 | 43 | 0 | 0 |
| HK | 375 | 1.40 | 24 | 76 -> 75 | 12 (2 up) | 0 |

Shell 0.60 -> 0.83, Halliburton 0.29 -> 0.56, MKS 0.36 -> 0.98, Agnico Eagle 0.52 -> 0.79, Diageo 0.41 -> 0.59, Williams 0.08 ->
0.87 (0.01 on the first two fixes alone: off its cycle's average, its DCF counted the pipelines' new capital as earning
less than it costs); down: Dow 0.86 -> 0.62, Roblox 0.51 -> 0.35. One member lost its value: Brookfield Infrastructure,
whose equity no source gives.

**A typical year is the reinvestment floor's ceiling too** (entry 51 (m), completed 2026-12-14 on reading 招金矿业's report),
every member before and after:

| | median V/P | under a tenth | over 3 times | over 5 times | spread | moved by over 5% of the price | ratings changed |
|---|---|---|---|---|---|---|---|
| US | 0.63 -> 0.65 | 31 -> 26 | 4 -> 4 | 1 -> 1 | 0.77 -> 0.76 | 67, all up | 20 of 735 |
| CN | 0.80 -> 0.85 | 103 -> 87 | 43 -> 44 | 6 -> 6 | 1.48 -> 1.32 | 222, all up | 4 of 795 |
| HK | 1.40 -> 1.47 | 24 -> 22 | 75 -> 76 | 22 -> 23 | 1.21 -> 1.10 | 129, all up | 2 of 393 |

招金矿业 0.05 -> 0.43, 理想汽车 0.39 -> 1.27, 一汽解放 0.14 -> 1.22, 剑桥科技 0.05 -> 0.78, 大唐发电 H 0.65 -> 1.76, ONEOK 0.21 ->
0.49, Vodafone 0.40 -> 0.80, Fidelity National Financial 0.97 -> 2.60. The lists: Franklin Templeton for Ovintiv (US Buy),
Haleon for Kinder Morgan (US Hold), 浙能电力 for 华能蒙电 (CN Hold), 康方生物 for 招金矿业 (HK Sell).

**The methods' error groups** (combine.IV_ERRORS: which values carry no extra range) measured again on the final values:
in HK the DCF now passes at every size (before this last fix at places 51-200 only), in CN its places 51-200 and the
cyclicals' 201+ and loss groups; in the US the cyclicals at 51-200 (ten companies) fail, at 1.37 of their centre against
the 1.25 allowed. The limits are stage 40's, unchanged, and no fix was chosen by them.

**Today's ratings and lists** (the snapshot of 2026-12-13, built 2026-12-14). Each market's members by rating:

| | ranked | 买入 | 持有 | 卖出 | not rated |
|---|---|---|---|---|---|
| US | 708 | 375 (53%) | 248 (35%) | 85 (12%) | 27 |
| CN | 781 | 414 (53%) | 273 (35%) | 94 (12%) | 14 |
| HK | 375 | 199 (53%) | 131 (35%) | 45 (12%) | 18 |

Each market has ten Buys (buyable, with a case: 172 names in the US, 240 in CN and 41 in HK have one), ten Holds and ten
Sells, with three next Buys and five spare Holds. All 114 names' own research reports, built the same day, give the
table's rating; their values differ from the table's by more than 3% at 24 of them (at most 10%, but for one near 0: the report reads the
day's price and the latest quarter, the table the snapshot's).

- US Buy: NVIDIA, Steel Dynamics, CVS, Equinor, TSMC, Target, Best Buy, Franklin Templeton, PayPal, EMCOR. Hold: Itaú, Sun Life, Ambev,
  Diageo, Veeva, PACCAR, CPKC, Haleon, PSEG, Exelon. Sell: Tesla, Palo Alto, Rocket, Cloudflare, Rocket Lab,
  Robinhood, Baker Hughes, Natera, Targa, Alcon.
- CN Buy: 中国化学, 中国重汽, 视源股份, 东航物流, 万华化学, 华新建材, 生益科技, 中远海控, 璞泰来, 德业股份. Hold: 交通银行, 中信银行,
  中国神华, 招商港口, 大唐发电, 浙能电力, 中国外运, 中国中免, 中材科技, 昆仑万维. Sell: 南方航空, 中国国航, 百利天恒, 上纬新材, 沪硅产业,
  芯源微, 张江高科, 常山北明, 光启技术, 联影医疗.
- HK Buy: 兖矿能源, 中国太平, 长实集团, 德翔海运, 中国海外发展, 建滔集团, 建滔积层板, 中远海控, 先声药业, 长飞光纤光缆. Hold:
  九龙仓集团, 信和置业, 交通银行, 中信银行, 中国中车, 周大福创建, 蜜雪集团, 阿里巴巴, 中国神华, 腾讯音乐. Sell: 晶泰控股, 理想汽车,
  地平线机器人, 国富量子, 怡俊集团, 小鹏集团, 英诺赛科, 中环智算, 中国儒意, 康方生物.
- Eli Lilly 持有 (0.24 of its price, 0.41 against its market), Novo Nordisk 买入 (1.33 and 2.33), NVIDIA 买入 (1.97 and
  3.45). Until this stage all three were 持有 on the alarm.

## 53. Stage 53: the last value faults, on every member (2026-12-14)

  uv run python -m backtest.forecast invested   # what companies go on investing after growth slows (the last step below)

Each step valued every member before and after, nothing else changed. V/P is the intrinsic value over the price; the
spread is the p75 less the p25 of its log; "moved" is by more than 5% of the price. A rating is a rank, so its shares
can't move, only who holds them. (a)-(f) on the snapshot of 2026-12-13, (g) on that of 2026-12-14.

| step | market | median V/P | under a tenth | over 3 times | over 5 times | spread | moved (up) | ratings changed |
|---|---|---|---|---|---|---|---|---|
| (a) a cyclical's profit reaches its normal year by year 5, in equal steps | US | 0.65 -> 0.65 | 26 -> 27 | 4 -> 4 | 1 -> 1 | 0.76 -> 0.76 | 8 (8) | 6 |
| | CN | 0.85 -> 0.86 | 87 -> 84 | 44 -> 44 | 6 -> 6 | 1.32 -> 1.33 | 39 (29) | 2 |
| | HK | 1.47 -> 1.45 | 22 -> 22 | 76 -> 76 | 23 -> 22 | 1.10 -> 1.10 | 18 (12) | 2 |
| (b) profit before the amortization of what was bought with a company | US | 0.65 -> 0.70 | 27 -> 21 | 4 -> 5 | 1 -> 1 | 0.76 -> 0.72 | 198 (187) | 58 |
| | CN | 0.86 -> 0.86 | 84 -> 87 | 44 -> 43 | 6 -> 6 | 1.33 -> 1.34 | 69 (37) | 2 |
| | HK | 1.45 -> 1.47 | 22 -> 22 | 76 -> 77 | 22 -> 23 | 1.10 -> 1.08 | 48 (31) | 0 |
| (c) the cost of capital weighs debt against the value found, not the price | US | 0.70 -> 0.72 | 21 -> 18 | 5 -> 3 | 1 -> 1 | 0.72 -> 0.64 | 107 (76) | 26 |
| | CN | 0.86 -> 0.88 | 87 -> 71 | 43 -> 37 | 6 -> 4 | 1.34 -> 1.22 | 167 (50) | 4 |
| | HK | 1.47 -> 1.44 | 22 -> 22 | 77 -> 66 | 23 -> 13 | 1.08 -> 1.01 | 141 (11) | 0 |
| (d) one-time items: more write-down tags, an uneven restructuring, debt retired, a business sold | US | 0.72 -> 0.72 | 18 -> 16 | 3 -> 4 | 1 -> 1 | 0.64 -> 0.64 | 25 (17) | 16 |
| (e) a normal year on the capital without goodwill | US | 0.72 -> 0.72 | 16 -> 16 | 4 -> 4 | 1 -> 1 | 0.64 -> 0.64 | 10 (9) | 4 |
| | CN | 0.88 -> 0.88 | 71 -> 71 | 37 -> 37 | 4 -> 4 | 1.22 -> 1.22 | 7 (6) | 2 |
| | HK | 1.44 -> 1.44 | 22 -> 22 | 66 -> 66 | 13 -> 13 | 1.01 -> 1.01 | 3 (2) | 0 |
| (f) investments that back insurance claims aren't spare cash; a pipeline isn't priced by a commodity | US | 0.72 -> 0.72 | 16 -> 17 | 4 -> 4 | 1 -> 1 | 0.64 -> 0.64 | 8 (1) | 12 |
| | CN | 0.88 -> 0.87 | 71 -> 72 | 37 -> 37 | 4 -> 4 | 1.22 -> 1.22 | 1 (0) | 0 |
| (g) what a company goes on investing after its growth slows | US | 0.72 -> 0.74 | 17 -> 13 | 4 -> 4 | 1 -> 1 | 0.64 -> 0.64 | 173 (165) | 32 |
| | CN | 0.88 -> 0.98 | 71 -> 48 | 37 -> 39 | 4 -> 4 | 1.14 -> 1.04 | 338 (313) | 12 |
| | HK | 1.39 -> 1.59 | 23 -> 16 | 66 -> 72 | 14 -> 16 | 1.02 -> 1.01 | 196 (171) | 4 |

(d) touches no CN or HK member, (f) none in HK. Over the stage: values under a tenth of the price 26 to 13 in the US, 87
to 48 in CN and 22 to 16 in HK (15, 49 and 17 after steps (h) to (j) and the last build); the spread 0.76 to 0.64, 1.32 to 1.04 and 1.10 to 1.01.

- (a) 兖矿能源 H's revenue no longer doubles in a year; with (c) its value falls from 6.80 to 4.40 times its price.
- (c) 兖矿能源 and 海螺水泥 had a 4% cost of capital because their debt was weighed against a price far below the value the
  DCF itself found; 海螺水泥 8.16 -> 6.86, CoreWeave 19.96 -> 16.78.
- (d) Charter 2.64 -> 3.27, Global Payments 1.30 -> 1.74, Diamondback 0.52 -> 0.89, Lilly 0.26 -> 0.31; down, where a
  business sold had lifted the forecasts: Martin Marietta 0.59 -> 0.39, Occidental 0.44 -> 0.36.
- (e) Dow 0.86 -> 1.12, Baker Hughes 0.26 -> 0.34, Intel 0.51 -> 0.57.
- (f) Apollo 1.76 -> 0.57, Equitable 2.25 -> 1.44, KKR 1.64 -> 0.91, CVS 2.41 -> 2.19, GE 0.45 -> 0.34; Targa 0.19 -> 0.41.

### What companies go on investing after growth slows (step (g))

Found reading the Sells of 2026-12-14: 联影医疗, 张江高科 and 广州发展 were forecast to put 14-145% of revenue into new capital
every year to year 10, at 1% growth, and never to have a free cash flow. Stage 47's floor held net investment's share of
revenue at a typical year's, less the company's own largest one-year fall.

**Stage 47's evidence, done again.** It measured US *capital spending*: over revenue, 1.00 to 1.15 times the year before's
for eight years after growth fell. The members' statements give the same (the US 1.13, 1.16, 1.14, 1.05 in years 1-4).
But the floor was put on *net* investment, spending less depreciation, and depreciation follows: over revenue it rises to
1.2 times in the US and 1.4 in CN and HK, so the net share falls while the spending holds. No conflict between the two:
a right figure, applied to another quantity.

**Net investment over revenue, over a typical year's** (the record's 5-year median, 3% of revenue or more; where revenue
then grew slower than in the record; medians, number of records):

| | companies | start years | 1 year on | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| CN | 696 | 29 | 0.68 (4346) | 0.60 | 0.53 | 0.50 (3496) | 0.44 | 0.41 | 0.37 | 0.36 (2462) | 0.35 | 0.36 (2015) |
| US | 273 | 5 | 0.60 (498) | 0.44 | 0.37 | 0.24 (80) | | | | | | |
| HK | 248 | 7 | 0.59 (667) | 0.56 | 0.52 | 0.45 (290) | 0.45 | 0.72 (88) | | | | |
| CN, no fall on record | 445 | 27 | 0.77 (971) | 0.62 | 0.53 | 0.50 (806) | 0.50 | 0.45 | 0.43 | 0.41 (592) | 0.33 | 0.33 (475) |

A company's own largest fall says nothing about what comes: those without one, whom the floor held at the full share for
ever, fell like the others.

**Which forecast misses least.** Each averaged over the years its record is followed (US 3 or more, HK 4, CN 5), against
what came, as a share of revenue: the median and the mean miss. Only investment is predicted here; no value, price or
return was looked at to choose.

| | CN (3409 records) | US (206) | HK (297) |
|---|---|---|---|
| stage 47's floor | 7.7%, 11.9% | 5.1%, 9.3% | 10.1%, 15.0% |
| what the growth needs (sales to capital), alone | 5.9%, 9.4% | 5.5%, 9.8% | 10.5%, 15.0% |
| the record, falling as above, alone | 5.5%, 8.8% | 5.7%, 8.7% | 6.7%, 10.3% |
| the larger of the two | 6.5%, 9.7% | 5.7%, 9.3% | 7.4%, 11.3% |
| **their mean (chosen)** | **5.1%, 8.2%** | **5.3%, 8.9%** | **7.6%, 11.0%** |

- The larger of the two was the first rule written (the floor with the new curve). It was tested before use and too high
  (CN 11.0% of revenue against the 7.8% that came); the mean was added then. In CN, the one market with enough records,
  a regression weighs the two 0.49 and 0.47. Bates and Granger (1969): two forecasts of one thing, averaged.
- After a record of *shrinking* capital companies didn't shrink on: 3.2% of revenue in CN, 1.5% in the US, 3.5% in HK.
  The record then adds nothing (it had turned 速腾聚创's pre-listing preferred shares into cash every year: 6.7 times its
  price, now near its old value).
- One curve, CN's, for all three markets: the US and HK misses above are measured with it. The US's own shares fall faster
  (four years, 5 start years) and HK's record alone misses less than the mean (297 records, 7 start years): too few to
  set a curve or a rule by. It holds US and HK values down a little, in every company of a market alike, and a rating
  compares companies within their market.
- Limits: today's listings only; the US measures four years, so years 5-10 are CN's; companies with under 5 years of
  accounts keep the growth rule alone, and so does a regulated utility, whose spending earns its cost.
- 联影医疗 0.27 -> 0.52, 广州发展 0.01 -> 1.00, 张江高科 0.00 -> 0.11, Lilly 0.31 -> 0.39, Meta 0.99 -> 1.15; Novo 1.29 ->
  1.26, NVIDIA 1.94 -> 1.96, Tesla 0.07 -> 0.07.

### The dividend a holder can expect (step (h))

  uv run python -m backtest.forecast dividends

Found reading the Buy cards: CVS, which pays 2.66 a share, read 4.92 over the next 12 months, 生益科技 4.04 against 1.20 for its last
year. The line was next year's forecast profit x the 5-year average payout, as if a company closed the whole gap to its
usual payout at once (and, in the US, with a payout of reported profit on an adjusted forecast). Each member's fiscal
years with a dividend the year before and five years' payout; the year's own profit, so only the payout rule is tested;
the miss as a share of the last dividend (median, mean):

| | company-years | companies | the last dividend | the usual payout (until now) | the share of the gap closed | the miss with it |
|---|---|---|---|---|---|---|
| CN | 2074 | 527 | 23%, 40% | 19%, 34% | **0.64** | **18%, 31%** |
| US | 1993 | 455 | 8%, 16% | 28%, 51% | **0.07** | **8%, 16%** |
| HK | 820 | 207 | 17%, 31% | 21%, 38% | **0.41** | **15%, 28%** |

- Companies smooth their dividends (Lintner 1956); American ones almost wholly. The line is now the last dividend moved
  by that share of the gap. The card and the 12-month return read it.
- **The dividend model keeps the usual payout.** Tried with the smoothed dividend on every member: Ambev fell from 0.70 to
  0.17 of its price, Corning 1.12 to 0.37, Eversource 1.28 to 0.84, because what a company keeps beyond its slow dividend
  was counted nowhere. It belongs to the holder, so the value pays it out, and no value moves in this step.

**A special dividend isn't a year's (step (j)).** Found on the closing check's cards: Host Hotels led to a Buy on a dividend of
1.67, of which 0.72 was paid once, and a REIT is worth its dividends. Cutting a payment that stands out (above 1.5, 2 or 3
times the ones around it and the one a year before) was tried first on every payer and **doesn't work**: a company that paid a
big one often pays another (CME, Progressive), and the cut missed the next year by more than leaving it in (mean 0.65 and
0.68 against 0.60 and 0.65 at 1.5 and 2 times; HK worse at each). What the market quotes does: the indicated dividend, the
payment now x the payments a year, here the lower of the last two, so one special isn't taken as the rate, plus what is paid
beyond the payments around it in the same season every year, as far as it was the year before (HSBC's final: without this
part it read 2.00 for 3.75 paid, and the US mean miss was 16.6%) (`facts.indicated`). What was paid over the following 12 months, from the same day in each of the 8 years before
(`uv run python -m backtest.forecast dividends`, the second table; the miss as a share of the last 12 months' sum):

| | company-years | the last 12 months' sum: median, mean | indicated: median, mean |
|---|---|---|---|
| US | 3,773 | 8.6%, 18.0% | 7.1%, 16.3% |
| US REITs | 244 | 6.3%, 15.6% | 4.9%, 13.4% |

It also mends a window that caught three of four payments (Scotiabank 2.40, paying 3.20; Simon 6.70, paying 9.00). HK stays on
the 12 months' sum: most pay an interim and a larger final, and the few quarterly payers there are missed by more with it
(median 41% against 13%). On every US member: Host Hotels 1.20 to 0.65 of its price (off the Buy list, Magna in), Simon 0.54 to
0.73, UDR 0.79 to 0.87, GFL 0.22 to 0.17; the median 0.742 to 0.741; nobody else by 5% of the price; four ratings at a
boundary changed. CN and HK don't move.

**A health insurer's claims (step (i)).** Gross profit, where a filer tags none, was revenue less the cost of goods. UnitedHealth,
CVS, Cigna and Elevance tag their members' medical claims on a line of their own, so their gross margins read 89%, 45%,
22% and 89%, and UnitedHealth's gross profit 127% of its assets, at the top of the US quality family. With the claims a
cost: 19%, 14%, 9% and 15%. The history's frames hold the old figure for these four of about 700 companies a date; not
rerun.

**The methods' error groups** (combine.IV_ERRORS: which values carry no extra range) measured again on the final values.
Now passing: the US's loss-makers (1.07 of their centre, a half range of 0.74) and HK's cyclicals at 51-200. Now failing:
CN's DCF at 51-200 (1.29 of its centre against the 1.25 allowed) and the US's dividend model at 51-200 (1.30, ten
companies). The limits are stage 40's, and no fix was chosen by them.
