# The method before stage 47: the text stage 47 replaced, word for word

Stage 47 (docs/PLAN.md entry 47; docs/reviews/REVIEW-2026-12-06.md, R1-R3) rewrote the forecast after the analysts'
years and took the market ratio out of the value. The passages below were in docs/PLAN.md until then, unchanged
here; PLAN.md's "Forecast (code)" and "Valuation and target price (code)" have the rules now.

## From "Forecast (code)": years 3-10 (stages 13-38)

- Years 3-10: growth fades to the long-run rate, no higher than the risk-free rate (Damodaran); margins move from
  today's toward the company's own 8-year median (mature) or the industry's (young or loss-making); reinvestment by its
  sales-to-capital ratio. Since 2026-11-12 (your gap check, below): beyond the analysts' revenue forecasts, growth is
  the base rate (the median 5-year revenue growth of the same size fifth in the latest complete window, the window
  ending at the year base_rates already takes as the last full one: the largest fifth's CN 4.9% over 2019-2024, HK
  4.3% and US 6.9% over 2020-2025; the US middle fifth 8.3%) plus a share of the last consensus year's excess over it,
  to year 5, then falls to the long-run rate by year 10. Chan, Karceski and Lakonishok (2003) find profit growth no
  more persistent than chance and sales growth persistent in part (about twice the chance runs, more for large firms);
  of McKinsey's high-growth companies only 13% still grew 20% a year (real) ten years on (Cao, Jiang and Koller 2006).
  Since stage 14 the share is measured year by year (fade.growth_shares; backtest/persistence.py; BACKTEST.md section
  28): the slope, over the deciles' medians, of each following year's growth above the size fifth's median on one
  year's excess (the consensus year is one year's rate), non-increasing (pool-adjacent-violators: the US's thin years
  otherwise rise again): CN 0.25, 0.08, 0.08, 0.08, 0.05; US 0.30, 0.13, 0.13, 0.13, 0.13; HK 0.20, 0.08, 0.08, 0.06,
  0.02 in the years after it. A one-year excess and a three-year one keep about the same share the next year (CN 0.25
  and 0.23, US 0.30 and 0.21, HK 0.20 and 0.14), so the consensus year takes the one-year profile and a company
  without a consensus, which starts from its 3-year trend, the three-year one (CN 0.23-0.05, US 0.21-0.14, HK
  0.15-0.02). It replaces stage 13's single share (the 5-year rate after a 3-year excess: CN 0.09, HK 0.03, US 0.22,
  flat to year 5), which understated the first year and, in the US, overstated the later ones. The drop after a
  high-growth year stays: the history shows it (NVIDIA's 82% consensus year is followed by 30%, then 17%: the review
  had proposed an even fade from the consensus year, which no measure here supports). Past the revenue consensus,
  revenue grows that way from the last consensus year, not with the consensus profit (profit growth from a margin
  recovery isn't revenue growth). The margin (stage 14's and 26's rates, replaced in stage 37, above): from the last consensus year's, the gap to an own
  8-year median shrinks by the same share each year (Fama and French 2000's partial adjustment: profitability reverts
  about 38% a year, faster below the mean), the share measured per market and side (fade.margin_keep: the median share
  of a 3-point-or-larger gap to the 5 years' median before kept 3 years on, net of the market's drift, as an annual
  rate). Kept a year above / below: CN 0.92 / 0.85, US 0.85 / 0.59, HK 0.88 / 0.85, so a gap keeps 64% / 44%, 44% /
  7%, 54% / 44% by year 5. Net of the drift because each market's margins moved together over the decade (CN's
  fell, US's rose): as measured, CN margins above their median kept 18% by year 5 and below 96%, US above ~100% and
  below none, HK 28% and 83% (backtest/persistence.py prints both; the windows: 5 and 8 years, with and without the
  year measured; 3 years is the horizon every market measures with 3 or more start years, the US and HK tables having
  11 complete years). Survivors only: a company whose margin collapsed and that left the market is missing, so
  persistence above the median and recovery below it are both overstated. Our rates are slower than Fama and
  French's (their mean is fitted across firms; ours is the company's own median), except US margins below the
  median, which recover as fast. Since stage 26 (the review's F4), a gap that has lasted keeps its own rate: when the
  last 3 reported years are all 3 points or more on the side of the 8-year median the forecast starts from, the gap
  shrinks by fade.lasting_keep (kept a year above / below: CN 0.916, unchanged / 0.913; US 0.973 / 0.692; HK 0.884,
  unchanged / 0.886), on the sides where the measurement found lasting gaps keep more (docs/archive/STATUS-2026-11.md, stage 26, has the table).
  The anchor stays the own 8-year median: Fama and French (2000) find reversion toward expected profitability, and a
  gap that lasted has partly moved that level, which a slower fade toward the median expresses with no new input. An
  A+H line with under 5 years of margins reads its issuer's other line (rating.long_line): its margins for the young
  test and the median, its capital for sales to capital, its return on capital for the moat. Margins reached by year 5 as before: the young's mature-peer margin (Damodaran's
  target margin for a company without its own); a cyclical's normal year since stage 18 ("As built", Cyclical; until
  then its 10-year average margin by year 5 on the consensus revenue, with its excess growth carried on). PLAN.md's
  earlier "US 0.28 after 3 years" (Amazon's valuation, 2026-11-12) came from a script not kept and isn't reproduced
  (the review found 78-110% kept above the median): this measurement replaces it. The margin: a fast grower
  keeps its own median when it has the 5 years any company needs for that and none was a loss (an established margin);
  only a fast grower with a loss year takes mature peers', as the young do (2026-11-12: 比亚迪, with 10 profitable years
  at 3.0-7.5%, took 8.5% from the auto sector's profitable members, mostly parts makers, as its 乘用车 industry has 7
  members, under the 10-firm floor; the carmakers' own median is 3.7%. First written as 8 profitable years, the moat
  clause's; Novo Nordisk, profitable at 34-44% for decades but with 7 years in SEC's data, then took 10.7%: 5 years, the
  plan's minimum for a company's own history, is the consistent test). The latest window rather than every window pooled, because growth must be in today's nominal terms
  to match today's discount rates (Damodaran's consistency of growth and the riskless rate in one currency): the
  pooled China median (7.3%, 2009-2025) carries the 2010s' nominal growth into a CNY valuation discounted at a 1.6%
  yield. Its limits: one cross-section, covering the covid years, of today's listings only (survivors).

## From "Rating (code)", stage 39: a stock against its market (stages 39-46)

- **A stock against its market** (market.worth, rating.against): the absolute value ÷ its group's value over price is
  its value if the whole group sold at the value these rules give it, so a stock priced like its group comes out at its
  price. Only discounted methods are divided: a multiple is a market price already. **The rating, the fair value, its
  range and the target read this relative view.** The reports' job is to say whether a stock should beat its market's index
  fund over the next year. The ratio holds both an expensive or cheap market and what our rules get wrong for
  every member, and neither should turn every stock into a 买入 or a 卖出. A market's own value over price says
  little about its next year. The cross-checks on multiples are relative too, so all methods speak of one thing. **The absolute view stays
  beside it on page 1, in the text and for DeepSeek** (its value, the rate and its parts, the return the price implies),
  with the ratio, what it rests on and which of the two the rating reads. Without a ratio the rating uses the absolute
  value, said; where a multiple is the main method, neither applies, said.
  - **What is compared with the rating's value is on its basis:** what the main method would need to reach a cross-check
    or the street's target (brought back a year and multiplied by the ratio, rating.build). **What describes today's price
    alone stays absolute, and its labels say so:** what the price needs, the return and the rates it implies, and the
    sensitivity grid. The stage's review found the street's needs still absolute, so they contradicted the gap
    they explained. On 2026-12-01 NVIDIA's value was 15% above the street's target, which "needed" revenue to grow 25.0% a year
    against our 14.1% (10.5% on the same basis); Tencent's was 39% below it, with 3.4% against our 8.6% (now 17.2%). No
    value, range, target or rating reads them.
