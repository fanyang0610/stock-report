# The method before stage 49: the text stage 49 replaced, word for word

Stage 49 (docs/PLAN.md entry 49; docs/reviews/REVIEW-2026-12-06.md, R7, R8, R9 and S6) values a company by its type's
discounted method alone, shows the multiples beside it, reads it against its market's centre for the rating and
sets the 12-month target as the base case. The passages below were in docs/PLAN.md until then, unchanged here;
"Valuation and target price (code)" and "Rating (code)", "Since stage 49", have the rules now.

## From "Rating (code)": under "Since stage 42b, revised in stage 48": its heading and the own P/E's outlook

**Since stage 42b, revised in stage 48: the own P/E is read by its outlook; financials' types follow one rule** (findings V7 and V9,
found by stage 42; research/combine.py, facts.py, market.py; measured by backtest/combine.py `own_growth` and
backtest/relative.py `groups`, BACKTEST.md section 42).
- **The own P/E's error is read by the outlook (stage 48; the rule of stage 42b, by the profit's growth alone, is in
  docs/archive/METHOD-BEFORE-48.md).** Stage 42b measured the error (ln of the 5-year median P/E over today's) by the
  profit now over the median profit of the months the median reads (the window ratio): the past multiple priced growth
  that is now in the profit. Finding R4 (REVIEW-2026-12-06): it priced the growth the company had then, so what matters
  is whether the growth ahead resembles it. Stage 48 measured the gap between the two (backtest/outlook.py `own`;
  BACKTEST.md section 48): the consensus's growth, ln(the second forecast year's EPS / the trailing EPS) a year to that
  year's end (signals.MIN_ANALYSTS or more estimates), less the window's, ln(window ratio) / 2.5 (its median sits about
  30 months back). Rows: CN's development companies at each month end from 2026-04 to 2026-09 (the brokers' archive's
  dated forecasts) and the frozen 2026-11-30; the US's and Hong Kong's at 2026-11-30 only (no dated forecasts before
  2026-10). The gap explains the error (rank -0.51 CN, -0.56 US, -0.53 HK; the window ratio alone +0.53, +0.68, +0.73);
  the question was whether it explains it **beyond stage 42b's fifths**. The rule, named before the measurement ran:
  count the own P/E by the gap's fifths in a market only where, within the window's fifths, the gap's rank correlation
  with the error has one sign in at least 4 of 5 fifths and is at least 0.2 in size pooled, and a gap fifth passes stage
  40's limits; else show it as context and count it nowhere. CN passes (every fifth negative, pooled -0.25); the US
  doesn't (-0.18, 4 of 5) nor Hong Kong (-0.09, 3 of 5), and the own P/B's error has no link anywhere (pooled -0.15 to
  -0.01). So:
  - CN: the own P/E counts in the gap's fifths 2-4 for non-financials (bounds -0.017, 0.089, 0.212, 0.412: the
    forecast near its window's growth; median value over price 1.18, 1.11, 0.90) and the 2nd for financials. The
    slowest fifth is biased (1.40: a past the analysts don't carry forward still looks cheap on its own history) and the
    fastest too (0.62, half-range 0.76). A company without MIN_ANALYSTS forecasts isn't counted (its gap can't be read).
  - The US and Hong Kong (the own P/E) and every market (the own P/B): shown as context with the reason (只作参考),
    counted nowhere. Their 12-month link didn't hold out anywhere either (BACKTEST.md section 41). This takes the own
    P/B out of banks', insurers', brokers' and holdings' ranges: their target rests on the excess-return model (C and
    JPM, 卖出 on their own P/B against it, are now 持有).
  - What can't be tested: whether a gap-conditioned own P/E predicts returns (no outcome exists after a dated forecast:
    the earliest is 2026-04), and the US's and HK's link through time (one date). The measurement says only that the gap
    removes the own P/E's bias where it passes.
  - A research report reads its gap the measurement's way (rating.own_outlook): the forecast from its line's row in the
    pricing market's snapshot, the window from its fact sheet (stage 42b's yearly steps).

## From "Rating (code)": the same heading's measurement with the new forms and "No tested method"

- **Measured again with the new forms** (development companies; stage 42's code reproduces stage 40's and 41's
  constants exactly on the same inputs, so every change is the forms'): each market's ratio moves 0.01 or less but the
  US financials' (0.87 to 0.91); the discounted method's groups change for financials (CN's 50 largest now pass at
  1.00 of their price, at 0.80 before: just under the limit, with a leasing firm and CNPC Capital valued as an insurer
  and a bank; the US's 50 largest narrower, -0.13 to 0.15 in logs); the regression's CN financials gain the 51st-200th
  and HK's 201st and smaller pass (1.22). The constants: combine.SPREADS, relative.ERRORS.
- **No tested method: 持有, not 不评级** (your decision of 2026-12-03, after asking whether 不评级 is common practice: it
  isn't, for this reason). Sell-side "not rated" is for conflicts, coverage changes or a company that can't be valued;
  an analyst covering NVIDIA gives a view. Where no method is measured for companies like it, or the combined range is
  wider than Morningstar's widest level, the price is the best estimate there is (a large market prices most companies
  about right), so the rating is 持有 with low confidence and no target, page 1 leading with what the price needs and
  every method's value marked as not counted. 不评级 stays for what can't be valued: no trustworthy price, a
  non-standard audit opinion or a hard red flag, no revenue to value, no method computed, missing data. On the
  development bench 不评级 falls from 20 to 4 (27 to 5 with the spot checks: NVIDIA, Amazon, Eli Lilly, TSMC, Palantir,
  Micron, Snowflake ...); no 买入 or 卖出 changes.

## From "Rating (code)": "Since 2026-12-04" and "Since stage 41" (the combination)

**Since 2026-12-04: a method's measured bias comes out of its value before the weights** (combine.rows). Each method's
estimate is its value x e^-q50, the median of its error in its group, so it sits inside its own range (value x e^-q75 to
x e^-q25) and the target carries no bias the range already allows for (Bates and Granger combine unbiased estimates).
The method's own figure stays on the page as 校正前. What today's price needs is worked out on the rating's basis, the
price times the market's ratio, as the street's target already was.

**Since stage 41: one range, rating and target from every measured method** (docs/reviews/REVIEW-2026-11-29.md, V7 and
V8; research/combine.py; measured by backtest/combine.py, BACKTEST.md section 40). It replaces one main method with
cross-checks voting, and the 12-month target that moved today's price a third of the way to the main method's value.
- **Each method's 12-month value** is what the next 12 months' figures support a year from now: a value today rolled
  forward at the cost of equity less the dividend yield (Morningstar's convention for its fair values). A discounted
  value is its own since stage 47 (stages 39-46: over its group's value over price); a multiple and the regression are
  prices already. The own
  history's P/E and P/B are now on the trailing profit and today's book, as their error is measured (bench.measures):
  a trailing multiple on next year's profit counts a grower's growth twice (entry 40's note). Their multiple is the
  median of the last 60 months', with at least 36 of them positive, as measured (bench.own_multiples); before, a
  history of 12 months, or the whole 10 years' median, stood in (Palantir: 33 months at a median P/E of 390). A value below 0 counts as
  0 (limited liability) and keeps its weight, so a DCF near 0 never switches off (entry 41's 万科 H): the step stage 38
  noted goes.
- **Each method's range** is the middle half of its measured error in its group: value x e^-q75 to value x e^-q25, where
  q are the quartiles of ln(value / price) of the development companies like it, on the same day (the method's "error"
  as stage 40 measured the regression's). The groups are stage 40's (relative.size_group: market, financial or not,
  rank by market value within the form, or a loss), the ten largest joined to the next forty for the methods measured
  here (combine.size: ten members, a third held out, never make ten companies). The limits are stage 40's: ten
  companies, a median value over price within Morningstar's narrowest band (0.80-1.25) and a middle half no wider than
  its widest (half of it over 75% of the value). A method whose group fails isn't counted and is shown with the reason
  ("a method with no error measured for that group doesn't count"). A discounted method's range also takes in its own
  scenarios (the comparable paths, the analysts' range, the moat): the wider of the two on each side. What was
  measured (backtest/combine.py `spreads`, the frozen tables of 2026-11-30, development members only): the main
  discounted method of each member against its group (today), the closest P/E and EV/Sales each member leaving itself out
  (today), and the own P/E and P/B at the past Junes of the bench's past panel with a 12-month outcome before
  2023-06-30 (the Junes of 2020-22 in Hong Kong and the US, 2022 in CN: 36 months of snapshots exist only from then). Results: BACKTEST.md section 40. Of note: the discounted method passes in few groups (CN's 51st-and-smaller
  are too wide, every market's loss-makers biased, the US's 50 largest valued at 0.73 of their price against the
  group), and the closest P/E is biased for the US's 50 largest (0.795, just under 0.80); the own history's financials are biased (banks
  were cheap against their own past at those dates).
- **Families:** methods that share an estimate are one source of evidence. Discounted (one rate, one forecast; until
  stage 47 one market ratio: only the type's main discounted method counts, the one each member was measured on; the others are
  shown), the market today (the closest companies' multiple and the regression: other companies' prices on the same
  day) and the own history. The reported figures every method reads (the trailing profit, the book) are facts, not
  estimates, so a P/E against peers and against its own past are two families. The EPS consensus is shared by the DCF's
  first years and a forward P/E, but it moves the DCF by 1-4% (the bench's eps_lo / eps_hi), so they stay apart.
- **Weights:** each counting method's is the inverse of its measured variance (sigma = the middle half / 1.349): the
  minimum-variance combination of independent estimates (Bates and Granger 1969; not read for this stage: it is the
  arithmetic of combining independent estimates, no choice rests on the paper). A family weighs as its best member
  (methods that move together add no information: as if perfectly correlated), shared by its members in proportion.
  The price's own error is in every method's measured error, so the weights are flatter than the methods' own errors
  would make them: the conservative side. Closeness to the price is not what is rewarded: the error is a group's
  spread around its prices, the same for every company in it.
- **The combination:** the weighted average of the 12-month values and of the ranges' ends, in levels. Averaging the
  ends is exact when the methods' errors move together and wider than needed when they don't, so the range is never
  narrower than the evidence. In levels a value moving toward 0 moves the result smoothly.
- **Lines that would step:** a P/E needs a profit and EV/Sales doesn't. P/E methods take their weight in proportion to
  the operating margin up to TAPER (5% CN, 6% HK, 9% US), or to the margin of the profit the P/E reads where that is
  lower (the trailing net profit for its own history's, the trailing or forward one for the closest companies'), and
  EV/Sales the rest of the operating margin's share: the top of the lowest fifth of the
  operating margin among the profitable development members, where the closest P/E's error is at its largest and
  nearest EV/Sales' (sigma 0.64 and 0.64 in CN, 0.73 and 0.91 in HK, 0.53 and 0.63 in the US), and above which it is
  lower in every fifth (0.25-0.43 against 0.38-0.79): `backtest.combine margins`. A net margin takes the same line:
  it wasn't measured apart (the closest companies' table has the operating profit). A first version tapered every P/E
  on the trailing net margin: Global Payments, Sony, Trimble and Vodafone (an operating profit, a trailing net loss, a
  forward profit) lost the forward P/E they were measured with and came out 不评级. A cyclical whose growth across the cycle is turning it into a growth company (value.cycle_share,
  0 at 20% and 1 at 25%) takes the operating multiples' weight in proportion, as its DCF takes the growing business's
  path, and its own cyclical checks the rest; at 25% it is typed a growth company with the same weights. At a net
  profit of 0 the group a company's errors are read in changed from its size group to the loss group, and the
  regression's 0/1 loss flag with it: both now move over the same net margin (combine.loss_share: 1 with a loss, 0 from
  TAPER, in proportion between), each group's weight and range in proportion, the flag read as that share (measured:
  section 40, `backtest.combine steps`). Whether the company is rated at all, and which families agree, is decided by
  the methods measured for at least half of its groups (combine.COVER): with only the shares, a method of the size group
  at a share of 0.1% alone rated 14 development companies (13 in the US) just above a net profit of 0 that were 不评级 just below it, and a family of 0.1% weight turned four
  持有 into 卖出 by making a second family. Half is where the company is more in the groups its method was measured in
  than in the others; the rating then appears or changes at a net margin of half TAPER, where the evidence has weight,
  not at 0.
- **The rating:** Morningstar's two-sided table on the combined value (judge.uncertainty and view: the level is the
  lowest whose 5-star discount covers the combined range's half-width, an earnings red flag one level up; the gaps
  against the market's return), and the price outside the combined range (买入: the range's low end beats the price
  carried at the market's return; 卖出: its high end falls short). 买入 and 卖出 also need two families or more, each on
  the same side of the price in its own value: else 持有, with why. A range whose half-width is over 75% of the value
  (Morningstar's widest level, "extreme": no row of the table covers it) gets 不评级 with the reason, as does a company
  with no counting method. The limit was set from the published scale before any spot check was looked at, and is the
  limit stage 40 put on a group's range. The checks that act stay: a failed quality screen, the checklist's veto or a
  recurring uncovered dividend turn 买入 into 持有; a non-standard audit opinion and the review's hard red flags give
  不评级.
- **Confidence:** 高 when each family's own range and value give the rating by themselves, 低 when only one family counts
  or they disagree, 中 otherwise.
- **The 12-month target** is the combined value, with the combined range; it says its weights and what each method
  assumes. With no counting method there is none, and none when one family alone would rate it 买入 or 卖出 (the
  table's margin reached and the price outside its range; entry 41(c): no independent method supports a target that far
  from the market): the rating is then 持有 with low confidence, the reason said and the method's range on the chart.
  Found by the stage review on NVIDIA (its own P/E alone at 554 against 157) and Amazon; it applies to every such
  company (11 development ones). Withholding it wherever a lone family's range misses the price was tried and
  dropped: a middle half leaves out half of all prices by construction, and 25 development companies lost their target. The street's target is compared
  with it (one number: the page no longer has a fair value beside a target).
- **Measured and live main method:** the members whose discounted error was measured take the type's first method with
  a value above 0 (rating.main_of, stage 39's ratio); a researched company takes the first found, a value of 0
  included, so nothing switches off at 0. They differ only for a company whose first method is worth 0 (cyclical,
  income and holding types have two); the stage review found none on the bench.
- **The pages:** page 1 has the rating with its confidence, the target and its range, the price with its date, the
  chart of every method's range and weight with the combined one, what the price needs, the basis (each family's weight,
  the methods left out and why, the disagreement), and DeepSeek's three points and risks. Each figure says whether it is
  an absolute value, against the market or a market price, and its date.


## From "Rating (code)": under "Since stage 39": "A stock against its market"

- **A stock against its market** (market.worth): since stage 47 the market's value over price is shown on page 1 beside
  the company's own, and nothing is divided by it: not the value, the ranges, the target or what the price needs
  ("Valuation and target price", Since stage 47). Stages 39-46's relative view, word for word:
  docs/archive/METHOD-BEFORE-47.md. The groups it is read in:
  - **Financials** are compared with financials and the rest with the rest, as each is valued in its own form: banks,
    insurers and brokers on book and ROE, the rest on cash flows (on 2026-11-30: US 0.87 and 0.50, CN 2.32 and 1.13).
    **Hong Kong** is split again by home, because the home moves the ratio most: China-based (Damodaran's country is
    China, or a CNY reporter: red chips too) 1.97 and the others 0.89 for non-financials, and 3.03 for China-based
    financials. A China-based issuer listed in the US is priced in Hong Kong, as its ADRs convert into its HK line.
    The other 8 Hong Kong financials with a value are under Damodaran's floor of 10. A thin group now takes
    its home's across forms (0.88, the same as the 8's own), then its market's; until stage 39 it took its form's across
    homes, which would set HSBC against mainland banks (2.61). Page 1 gives both forms' ratios.
  - **What one ratio can't take out** (BACKTEST.md section 38): the 50 largest US non-financials are at 0.41-0.45 of their
    price and the rest at 0.58-0.63, and HK's mainland non-financials go from 1.55 for the 10 largest to 2.64 for the 51st
    to 200th; CN has no such pattern. So large companies look dear against their total, and smaller ones cheap.
  - The benchmark (market_return, the required return of the stock's group): the riskless rate + the premium + the
    group's home's country risk, in the currency the target grows in.

## From "Rating (code)": "The guards of stage 46": its heading and the alarm

- **The guards of stage 46** (code: judge.alarm, judge.follow, judge.late, facts.latest_results, events.is_late).
  - *The alarm.* A 12-month target at least twice or at most half the price (your words: a target that doubles or halves
    the price in a year should trigger the alarm; of the 400 largest companies in each market's history frames, the
    share that rose 100% or more / fell 50% or more in 12 months was US 2.2% / 1.8%, CN 4.6% / 2.9%, HK 4.6% / 4.7%) sets
    confidence to 低, on every rating, and splits the move by type: profitable operating companies, next 12 months'
    consensus EPS against the trailing EPS and the forward P/E now and at the target; banks and insurers, book growth
    (trailing ROE less the payout) and P/B; loss-makers, consensus revenue growth and EV/sales; and the methods that
    carry the gap. The base case is today's trailing multiple on the driver a year on (trailing P/E on the next 12 months'
    consensus EPS; P/B on book a year on; EV/sales on the next 12 months' revenue), plus the dividend; the rating and the
    target follow it through the same table (the level's discount and premium; a quality block still stops a 买入), and
    the full target is the bull case (the bear case if the alarm was a fall). The base case only confirms or demotes: a
    买入 or 卖出 the forecast itself carries stays; one that rested on the multiple's move becomes 持有; a 持有 stays 持有
    (the full target's other gates, the price inside the range or the families in disagreement, are not the base case's
    to lift: the alarm promotes nothing). The EPS growth is on the consensus's own trailing basis (cons.eps0: adjusted EPS). A base case that is itself twice or half the price stands, with
    the alarm saying the forecast is the extreme part. No driver (an asset holder): 持有, the target kept as the bull or
    bear case. `held` is set only when the rating changed. The street's consensus is shown beside ours and triggers
    nothing (it can be slow to see an impairment; a threshold on it would be an invented rule). Stage 49 decides whether
    the base case stays as the target's rule. Novo Nordisk on 2026-12-06: target 99.45 (2.4x the price), street 42.75;
    EPS next 12 months -12% on the trailing (consensus basis), P/E 12.3x now and 29.6x at the target, the own-history P/E
    carrying 69% of the gap; base case 36.42, 持有 (was 买入), confidence 低.

## From "Rating (code)": the same heading's own history on today's basis and the street's "needs"

- **An own history on today's basis:** a sheet's own P/E and P/B are shown (and the P/E counted, in CN since stage 48)
  only where its last month's P/B is within a factor of 2 of today's (rating.own_basis): the book moves little in a few months, so a larger gap says the history's
  share count or book isn't today's (Credicorp's fiscal years carry 15 million shares against 79 million listed). The
  measurement read the snapshots' own multiples, not the sheets', so no constant changes.
- **The street's "needs"** (what our discounted method would need to reach the street's target, and the market-ratio
  line beside it) are shown only where that method counts in our target: where it has no weight they don't explain the
  gap, and 000960's "needs" 30% growth a year spoke for a method of no weight. The page says the target has no
  discounted part, so the method isn't used to explain the gap.
