# Evidence review, 2026-11-28: the Sell side in CN and HK, and US quality (Opus 5.5, read-only)

Stage 27 left two results of the history standing after the delisted names were put back (PLAN.md Status, stage 27):
Sell beats the index fund in CN and HK, and US quality runs against its published direction. This review reads the
published work on both before any rule changes (rule 11: method choices from published evidence; rule 12: never from
a backtest number). Nothing in the code or data was changed. Commit reviewed: 66fd58d (stages 23-28, branch
claude/lucid-shannon-5c6910). Stages 29 and 30 in PLAN.md carry the changes proposed.

Read in full: Liu, Stambaugh and Yuan (2019); Li, Liu, Liu and Wei (2024); Asness, Frazzini and Pedersen (2019);
Jensen, Kelly and Pedersen (2023); Hou, Mo, Xue and Zhang (2020). Read as abstracts or a publisher's summary only (the
full texts were paywalled or refused): Hsu, Kalesnik and Kose (2019); Eisdorfer, Goyal and Zhdanov (2018); Gao, Parsons
and Shen (2018); Gao, He and Wang (2019); Liu, Zhang, Tian and Chao (2023). The quality drawdown of 2023-2026 and the
low-volatility index's figures are secondary (press and search results); each is marked where used.

## Verdict

- **CN Sell: change it to the A-share model's short side.** The A-share research finds the expensive side by E/P, and
  retail optimism by abnormal turnover (Liu, Stambaugh and Yuan's CH-4). Level-based quality adds nothing beyond E/P
  there, and the distress anomaly has no support in emerging markets. So CN's Sell should rank on E/P and abnormal
  turnover, without the quality family and the failure logit (stage 29).
- **HK Sell: keep it.** In Hong Kong junk has not trailed quality in raw returns (1996-2016: 0.14% a month, t 0.36). It
  trails once its higher beta, small size and cheapness are held fixed (alpha 0.76%, t 3.12; large caps 1.02%, t 3.23).
  "Expensive and junk together" is exactly that conjunction. The history's lead over the fund fits high-beta names with
  a few large gains, and it is within the noise.
- **US quality: mostly the decade's documented quality drawdown, partly our ingredients.** Published quality's raw
  premium among large US stocks is small (0.16-0.22% a month, t 1.5-1.8). The sample holds two documented junk rallies,
  the second (November 2023 to June 2026) reportedly the worst for quality on AQR's record since 1957. But three of our
  seven ingredients carry no premium in the replication literature: margin stability, debt ÷ assets and 5-year profit
  growth. Change those, in every market since the evidence isn't US-only, add net share issuance (QMJ's payout leg),
  and check the components against the published factors over the same months in the same stage (stage 30).
- **Neither history result is strong evidence by itself.** CN's Sell is ahead of the fund in 47% of windows and HK's
  in 36%. Their means (+8.6%, +5.7% a year) come from a right tail (90th percentiles +45 and +47 points) and are about
  1 and 0.7 standard errors from zero. The history's Sell also lacks the failure logit, one of its three parts.

## What the history can say

| | CN (2019-01..2025-09, 81 windows) | HK (2016-10..2025-09, 108) |
|---|---|---|
| Sell over the fund, mean a year | +8.6% | +5.7% |
| windows ahead of the fund | 47% | 36% |
| 10th / 90th percentile over the fund | −18.3 / +45.4 | −21.8 / +47.1 |
| volatility (the fund's) | 30.4% (18.9%) | 32.7% (21.5%) |
| largest fall, overlapping portfolio | −50% | −66% |
| the sector-matched equal-weight basket over the fund | +2.9% | +0.0% |
| rough standard errors from zero | ~1.0 | ~0.7 |

From stage 28's run (its data/history/expect.json; BACKTEST.md section 31). "Ahead" is the share of 12-month windows
with a positive excess (backtest/qvm.py). The standard errors are rough: the spread taken
from the 10th-90th range as if normal, ~7.7 and ~9.9 independent years (the windows' months plus 11, over 12). The
history's Sell is value and quality only: it has no failure logit (no history of liabilities and cash; BACKTEST.md
section 27). Equal weights alone beat the CSI 300 by 2.9 points a year here (the basket), so part of any 10-name CN
list's lead is its weighting.

US quality: top fifth minus bottom fifth −9.9 points a year (2018-01..2025-09 windows, within sectors, equal weights,
today's listings only), negative in all 4 sub-periods (BACKTEST.md sections 26, 30). By component (section 23, across the
market): low volatility −14.5, margin stability −9.7, 5-year profit growth −8.7, 8-year ROA −8.3. The US history has no
delisted names; stage 27's bankruptcy correction moved the US Sell by 0.5 points, so survivorship can explain at most a
point or two of the spread.

## 1. CN: the expensive, low-quality and distressed

### What the A-share research finds
- **Liu, Stambaugh and Yuan, "Size and value in China" (JFE 2019; read in NBER w24458).**
  - Sample and filters: A-shares 2000-2016 from WIND. The smallest 30% are dropped: 83% of reverse mergers take shells
    from them, and about 30% of such a stock's value is its shell value (section 3).
  - E/P is China's value measure. It subsumes B/M and C/P in Fama-MacBeth regressions, and the E/P-based factor (VMG)
    earns 1.14% a month (t 4.34).
  - Ten anomalies have significant CAPM alphas: size, value (EP, BM, CP), profitability (ROE), volatility (1-month
    volatility, MAX), the 1-month reversal and turnover (Table 6). Investment, accruals and illiquidity aren't
    significant in China, and there is no momentum. Past returns over every window reverse: the 1-year losers' lead is
    6% a year, not significant.
  - The three-factor model explains ROE and volatility through value. ROE loads on VMG (t 9.43) and its CH-3 alpha is
    −0.36% (t −0.88). Volatility and MAX "behave similarly to value (growth) stocks", alphas ≤ 0.27% (Table 7).
  - What CH-3 leaves is abnormal turnover, the last month's over the last year's: 1.28% a month (t 2.86). The fourth
    factor, PMO (long the low, short the high), earns 12% a year. With it all ten anomalies are explained (section 7).
  - Their reason: individuals held 88% of free-float shares in 2015, and shorting is costly. So optimism shows as
    trading and overpricing persists, while pessimists can't trade at all.
- **Li, Liu, Liu and Wei, "Replicating and digesting anomalies in the Chinese A-share market" (Management Science
  2024; accepted manuscript).**
  - Method: 469 anomalies, 2000-07 to 2019-06, mainboard breakpoints and value weights (equal weights over-weight
    microcaps). ST and PT stocks, negative book equity, financials and stocks under 5 yuan are out.
  - 83% fail on raw spreads.
  - Value: B/M isn't significant in either period. Quarterly E/P (1 month) and net debt to price are; after 2007 only
    5-year sales growth is. In the non-SOE sample after 2007, 14 value variables are.
  - Profitability levels fail: quarterly ROE 0.49% a month, not significant. Changes in ROE and ROA (earnings momentum)
    and the SUE (0.93% a month, t above 3) are robust. The q-factor model's ROE factor, sorted jointly with investment,
    earns 0.54% (t 2.36).
  - Trading frictions dominate: trading volume, price, spreads, illiquidity. Idiosyncratic volatility and MAX matter
    only at 1 month.
  - CH-3, CH-4 and the q-factor model fit best over the whole period; after 2007 the q-factor does, and in the non-SOE
    sample CH-4 and the q-factor do.
- **Distress across countries.** Eisdorfer, Goyal and Zhdanov ("Distress anomaly and shareholder risk: international
  evidence", Financial Management 2018; abstract): the anomaly exists in developed countries, not in emerging ones.
  It is stronger with lower barriers to arbitrage and more transparency. Gao, Parsons and Shen ("Global relation between
  financial distress and equity returns", RFS 2018; CFA Digest summary): 38 countries, 1992-2013, Moody's KMV default
  probabilities; the low returns of the distressed are concentrated among small companies in North America and Europe.
- **Distress in China** (abstracts only). Gao, He and Wang ("In search of distress risk in China's stock market",
  Global Finance Journal 2019): momentum proxies for distress risk in China, and size and B/M effects aren't driven by
  it. Liu, Zhang, Tian and Chao ("Financial distress and jump tail risk", International Review of Economics & Finance
  2023) find distressed A-shares earn low returns and tie it to jump tail risk. Their weighting and size groups aren't
  in the abstracts. So China-specific evidence is mixed, and no study read tests a US-estimated failure model among
  large A-shares.
- **Shell value** is a small-cap matter: LSY's bottom 30%, and the reverse-merger premium of Lee, Qu and Shen ("Gate
  fees", Review of Finance 2023). The Sell field, the 400 largest of ~5,000 A-shares, is far above it.

### Why these names don't trail in CN, as far as the evidence explains
1. **The one robust CN value signal is diluted.** The Sell's value third is the value family's seven components (six
   in the history, which has no EBIT/EV). Four are E/P-like: E/P, forward E/P, EBIT/EV and the average-profit E/P.
   The other three are weak in A-shares: LSY find B/P subsumed by E/P, and S/P and the dividend yield aren't among Li
   et al.'s 6 significant value variables of 68. Its quality third adds ROE, cash backing, debt, the 8-year ROA, margin
   stability, low volatility and 5-year growth. In China ROE and volatility carry E/P's information (LSY), and accruals,
   level profitability and B/M don't separate value-weighted returns (LSY, Li et al.). So two-thirds of the history's
   Sell measure is weak in A-shares.
2. **Overpricing in A-shares shows as trading, which Sell doesn't read.** CH-4's short leg is the abnormal-turnover
   surge (LSY section 7). Retail optimism is the channel the A-share work names, and it predicts low returns beside E/P.
3. **The live failure logit leans the wrong way in China** (not in the history). There is no distress anomaly in
   emerging markets (Eisdorfer, Goyal and Zhdanov). Among the logit's inputs, a falling price and high volatility mark
   a name as distressed, while in China past losers outperform over every window (LSY; significant at 1 month).
4. **Not explained by the literature:** the equal-weight lead over the CSI 300 (the basket, +2.9 points) and the right
   tail. These are the history's construction and its noise, not the A-share evidence.

### Which Sell definition the evidence supports: change (stage 29)
The A-share short side is the low-E/P, high-abnormal-turnover stock outside the smallest 30%: CH-4's VMG and PMO short
legs. It is published for China, explains all ten A-share anomalies LSY test (ROE and volatility among them), and is
among the best models in Li et al.'s independent replication. So CN's Sell measure becomes the mean of two percentiles:
E/P (扣非 TTM, LSY's EP) and abnormal turnover, with no quality third and no failure logit. Kept:
- the field (the 400 largest), 2 a sector, the buffer and the review calendar;
- momentum's top fifth off Sell: CN's momentum is the SUE, among the most robust A-share anomalies (Li et al.);
- the buys' failure screen, a protection.
The limits: LSY's sample ends in 2016 and Li et al.'s in 2019. Both test 1-month holding returns, while the rating is
reviewed monthly and the 预期 line holds names 12 months. Li et al. find share turnover itself insignificant (RMB volume
is), noting the contrast with PMO.

## 2. HK: the expensive, low-quality and distressed

### What the research finds
- **Asness, Frazzini and Pedersen, "Quality minus junk" (Review of Accounting Studies 2019; publisher's version,
  Table 16).** Hong Kong, 1996-07 to 2016-12:
  - QMJ's raw return 0.14% a month (t 0.36); its four-factor alpha 0.76% (t 3.12), with loadings −0.36 on the market,
    −0.38 on size and −0.52 on value.
  - Large caps: raw 0.31% (t 0.73), alpha 1.02% (t 3.23). Small caps: raw −0.04%, alpha 0.50% (t 1.56).
  - So in HK junk is high-beta, small and cheap. It has matched quality in raw returns and trailed it only with those
    exposures held fixed. (US 1957-2016 for comparison: raw 0.29%, t 3.62, Table 4.)
- **Distress.** Hong Kong is an MSCI developed market, where Eisdorfer, Goyal and Zhdanov find the anomaly. Gao,
  Parsons and Shen find it concentrated in small companies, and HK's Sell field is the top 95% of HK-listed value. The
  evidence for the failure logit among HK large and mid caps is thin but not contrary. No HK-specific distress study was
  found.

### Why they don't trail, and which definition the evidence supports: keep
- AFP's HK result is the reason. Junk's higher beta (QMJ −0.36 on the market) and the right tail of high-volatility
  names lift its raw mean, while it trails after risk (the history: volatility 32.7% against 21.5%, ahead in only 36%
  of windows, mean +5.7% about 0.7 standard errors from zero).
- Junk in HK is cheap on average (−0.52 on value). So requiring "expensive and junk together" keeps the junk whose
  alpha AFP measure once value is held fixed. This is the conjunction Novy-Marx's profitable value also sorts on
  (cited in PLAN.md "Lists", Sell).
- No published HK evidence points to a different Sell. CH-4's turnover factor is China's model; nothing read tests it
  in HK. Keep HK's rule; no stage.

## 3. US quality over the last decade

### The published premium, in raw returns
- AFP (Table 4, US 1957-2016): QMJ raw 0.29% a month (t 3.62), four-factor alpha 0.60% (t 9.95). Most of the alpha
  comes from its negative loadings: market −0.20, size −0.26, value −0.37. Large caps: raw 0.16% (t 1.75), alpha 0.58%
  (t 8.17) (Table 16). In severe bull markets: raw 0.18% (t 1.14) (Table 6).
- Hou, Mo, Xue and Zhang ("Security analysis: an investment perspective", working paper, December 2020; US 1967-2018,
  NYSE breakpoints, value weights, no financials):
  - the QMJ decile spread is 0.33% a month (t 1.66); among big stocks 0.22% (t 1.53);
  - by leg: profitability 0.37% (t 2.11), growth 0.18% (t 1.12), safety 0.20% (t 0.96), payout 0.47% (t 2.79);
  - the growth score loads −1.12 (t −12) on the investment factor: it "ends up capturing past growth (investment)".
- Jensen, Kelly and Pedersen ("Is there a replication crisis in finance?", JF 2023; 153 factors, 93 countries):
  - quality, profitability and low risk replicate;
  - low leverage and size are the themes that don't: low leverage's CAPM alphas are insignificant, though it hedges
    value and low risk in the tangency portfolio;
  - alphas after the original samples are 47% lower (0.49% → 0.26% a month), as expected after publication.
- So a raw, equal-weighted spread among the 800 largest US stocks expects a small positive premium at best. In a strong
  bull market led by high-beta stocks it can be negative for years.

### The decade
- Secondary figures: Porter Stansberry's reading of AQR's monthly QMJ data ("The market's most reliable warning light
  is flashing red", RealClearMarkets, 2026-10-28) and CoinDesk's report of it (reprinted by KuCoin the same day).
  - Long quality and short junk lost 36% from November 2023 to June 2026, the worst run since 1957; the 12 months to May
    2026 were its worst 12 months.
  - July 2026's +14.3% was its largest month.
  - In the two years after the 2020 bubble, quality beat junk by 41%.
  - Not verified against AQR's file. AQR's data page lists the U.S. and 23 international markets, dated 2026-09-30.
- Low volatility: the S&P 500 Low Volatility index returned about 9.2% a year over the 10 years to 2024 against the
  S&P 500's 13.8% (S&P DJI's January 2025 factor dashboard, as quoted in search results; not read directly).
- So the window (returns 2018-2026) holds two documented junk runs and a low-volatility decade-long lag. The
  direction of our spread, and its worst components (low volatility, the 8-year ROA), fit that.

### Our ingredients against the replication literature
Hsu, Kalesnik and Kose ("What is quality?", FAJ 2019; abstract and publisher's summary) test seven quality categories
across regions. Profitability, accounting quality, payout/dilution and investment carry a premium. Capital structure,
earnings stability and growth in profitability don't (Japan is the exception, where none does). Against that and the
two studies above:

| US quality ingredient | category | published support | the history's spread |
|---|---|---|---|
| gross profit ÷ assets | profitability | Novy-Marx 2013; HKK; HMXZ's profitability leg | not reported |
| cash backing | accounting quality | Sloan 1996; HKK | not reported |
| 8-year ROA | profitability | HKK (profitability); Gray and Carlisle's franchise power | −8.3 |
| low volatility | low risk / safety | JKP's low-risk theme; AFP's safety | −14.5 |
| liabilities ÷ assets | capital structure | none: HKK; JKP low leverage; HMXZ safety leg t 0.96 | not reported |
| margin stability | earnings stability | none: HKK; its source is Gray and Carlisle's book | −9.7 |
| 5-year profit growth over assets | growth in profitability | weak: HKK none; HMXZ t 1.12, a proxy for past investment; AFP's leg t 2.46 | −8.7 |

Three of seven ingredients lack a premium in raw returns, and two of them are among the history's most negative.
Payout (net share issuance) is the leg the family lacks. It is in AQR's published QMJ, HKK find it robust, it is HMXZ's
strongest leg, and in China composite equity issuance is significant after 2007 (Li et al.: −0.68% a month).

### Our measurement against the published one
- Equal weights within sectors against value weights: smaller names, where the junk runs were strongest, count more.
- Today's listings only: the junk that failed is missing. This is worth a point or two at most (stage 27's bankruptcy
  rate among $1bn+ filers).
- Fifths against QMJ's 30% legs within size halves: a wider spread both ways.
- One sign that the period isn't the whole story: our quality was negative in all four sub-periods, including 2021-22,
  when the published QMJ had one of its strongest two-year runs (+41%, secondary). Only a month-by-month comparison with
  the published series can show whether a component runs against it where it shouldn't. That would be a fault to fix,
  not a decade to wait out.

### Answer: change the ingredients, and check the measurement in the same stage (stage 30)
The negative spread is mostly the decade's documented drawdown on a factor whose raw premium among large US stocks is
small. But the family carries three ingredients without published premia. The change follows that evidence, not the
history. Because the evidence isn't US-only, it applies in every market:
- out: margin stability, debt ÷ assets and the 5-year profit growth;
- in: net share issuance (QMJ's payout);
- kept: profitability, cash backing, the 8-year ROA and low volatility.
Before the change, the US components' monthly spreads go beside AQR's US QMJ and French's RMW for the same months. A
component running opposite the published factor where that factor was strong is traced for a fault. Expect the US
spread to stay negative in this history if the drawdown is the cause; that is no reason for a further change.

## Not proposed
- **CN quality in the score (Buy):** LSY's result that ROE carries E/P's information also bears on the score's CN
  quality family. But Li et al. find the q-factor's ROE significant after 2007 when sorted jointly with investment, so
  the evidence doesn't say to drop it. Stage 30's ingredient change applies; nothing more.
- **Sell measured against the field's equal-weight average instead of the fund:** it would explain the CN lead (the
  basket's +2.9 points), but it changes no list and no expectation's meaning (rule 12).
- **Investment (asset growth) in quality:** HKK count it, but JKP find investment displaced once the other themes are
  held. It would add a theme rather than fix one.
- **Abnormal turnover in HK or US Sell:** CH-4 is China's model. Nothing read tests it there.
- **Dropping low volatility:** it is the most negative US component here, but low risk replicates as a theme (JKP), and
  its 2014-2024 lag is documented. A decade's result is no reason (rule 12).

## Sources
- Liu, J., R. F. Stambaugh and Y. Yuan (2019), "Size and value in China", Journal of Financial Economics 134(1),
  48-69; NBER w24458, https://www.nber.org/papers/w24458.pdf (read in full).
- Li, Z., L. X. Liu, X. Liu and K. C. J. Wei (2024), "Replicating and digesting anomalies in the Chinese A-share
  market", Management Science 70(8), 5066-5090; accepted manuscript,
  https://ira.lib.polyu.edu.hk/bitstream/10397/115240/1/Li_Replicating_Digesting_Anomalies.pdf (read in full).
- Asness, C. S., A. Frazzini and L. H. Pedersen (2019), "Quality minus junk", Review of Accounting Studies 24(1),
  34-112; https://research-api.cbs.dk/ws/portalfiles/portal/60211462/lasse_heje_pedersen_et_al_quality_minus_junk_publishersversion.pdf
  (read in full: Tables 4, 6, 16).
- Jensen, T. I., B. Kelly and L. H. Pedersen (2023), "Is there a replication crisis in finance?", Journal of Finance
  78(5), 2465-2518; https://research-api.cbs.dk/ws/portalfiles/portal/95651880/theis_ingerslev_jensen_et_al_is_there_a_replication_crisis_in_finance_publishersversion.pdf
  (read in full).
- Hou, K., H. Mo, C. Xue and L. Zhang (2020), "Security analysis: an investment perspective", working paper, December
  2020; https://www.bwl.uni-mannheim.de/media/Lehrstuehle/bwl/Area_Finance/Finance_Area_Seminar/HWS_2021/Hou_Paper.pdf
  (read: section 3.4).
- Hsu, J., V. Kalesnik and E. Kose (2019), "What is quality?", Financial Analysts Journal 75(2), 44-61;
  https://rpc.cfainstitute.org/research/financial-analysts-journal/2019/0015198x-2019-1567194 (abstract and
  summaries; full text not read).
- Eisdorfer, A., A. Goyal and A. Zhdanov (2018), "Distress anomaly and shareholder risk: international evidence",
  Financial Management 47(3), 553-581;
  https://pure.psu.edu/en/publications/distress-anomaly-and-shareholder-risk-international-evidence/ (abstract).
- Gao, P., C. A. Parsons and J. Shen (2018), "Global relation between financial distress and equity returns", Review
  of Financial Studies 31(1), 239-277; CFA Digest summary,
  https://rpc.cfainstitute.org/research/cfa-digest/2018/07/dig-v48-n7-2 (summary only).
- Gao, L., W. He and Q. Wang (2019), "In search of distress risk in China's stock market", Global Finance Journal 42;
  https://ideas.repec.org/a/eee/glofin/v42y2019ics1044028317302028.html (abstract).
- Liu, X., Y. Zhang, M. Tian and Y. Chao (2023), "Financial distress and jump tail risk: evidence from China's listed
  companies", International Review of Economics & Finance 85, 316-336;
  https://econpapers.repec.org/RePEc:eee:reveco:v:85:y:2023:i:c:p:316-336 (abstract).
- Lee, C. M. C., Y. Qu and T. Shen (2023), "Gate fees: the pervasive effect of IPO restrictions on Chinese equity
  markets", Review of Finance 27(3), 809-849 (search summary only; cited for where shell value sits).
- Stansberry, P. (2026-10-28), "The market's most reliable warning light is flashing red", RealClearMarkets,
  https://www.realclearmarkets.com/articles/2026/10/28/the_markets_most_reliable_warning_light_is_flashing_red_1213848.html;
  and its CoinDesk report reprinted by KuCoin,
  https://www.kucoin.com/news/flash/qmj-factor-signals-largest-junk-stock-bubble-in-70-years-preceding-major-bear-markets
  (secondary readings of AQR's data).
- AQR, "Quality minus junk: factors, monthly", https://www.aqr.com/insights/datasets/quality-minus-junk-factors-monthly
  (the data page; the file not downloaded).
- S&P Dow Jones Indices, S&P 500 factor dashboard, January 2025,
  https://spglobal.com/spdji/en/documents/performance-reports/dashboard-sp-500-factor-2025-01.pdf (figures as quoted in
  search results; not read directly).
