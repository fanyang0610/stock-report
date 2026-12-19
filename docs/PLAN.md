# Plan

## Status
- Live: WeChat runs main from the main checkout. With stages 50-53 merged, the 06:30 `run` builds the screening (Buy 10 /
  Hold 10 / Sell 10 per market, CN, US, HK) and, after it, every member's valuation; the keyword reply and `send` review
  it first; any other message goes to the router and, for a listed company, to a research report. The router and the
  research report read the code at each message; the lists' names change at the month's first report ("Lists").
- Earlier entries: the Status entries before stage 32 (2026-10-24 to 2026-11-29, stages 1-30 and the changes between
  them) are in docs/archive/STATUS-2026-11.md, word for word, and the entries of stages 1-30 in
  docs/archive/STAGES-1-30.md; "Stages" has one line for each. The open points are those of the Stages 32-45 entry.

- **Stages 46-54 (the fix plan from the method review of 2026-12-06): adopted 2026-12-06 and revised the same day
  after a second review of the plan; stage 46 done and merged into main 2026-12-06, stages 47, 48 and 49 done 2026-12-07 and 49b 2026-12-08 (on
  their branch, not merged; 49b inserted 2026-12-08 for stage 49's open valuation faults and the clean out-of-sample
  test), the merge point of 47-49b, since merged into main with 49c and 49d; stage 50 done 2026-12-09 and 51 (with 52 in it)
  2026-12-14, and 53 the same day; 50-53 were merged into main as one and went live on 2026-12-19.** The review is docs/reviews/REVIEW-2026-12-06.md (findings
  R1-R12 on research valuation, S1-S6 on the screening). The stages, their models and efforts, and what the revision
  changed are at the end of "Stages". Your count from the same day: 10 Buy, 10 Hold and 10 Sell in each market. Stage 46
  is a merge point; 47-49b are merged together, then 50-53, then 54.

- **Stage 46: alarms, 暂定 on every path, the latest results, late filings, the research record (R8, R10, R11),
  2026-12-06.** No valuation method and no list changed. What a research report says now: a target twice the price or
  more (or half or less) sets confidence 低 and leads page 1 with the decomposition, the base case and the street's figure,
  and the rating follows the base case (Novo: 持有, was 买入 at +141%); every path carries 暂定; a late NT 10-Q (NVIDIA,
  2026-12-04) or its HK and CN counterparts blocks a 买入 and says so; a US name's trailing revenue, operating profit and
  net profit take a quarter released after the filing (NVIDIA's quarter to 2026-10) while the cash flows stay the filed
  period's. `track` and the back page count how many reports have matured at 3, 6 and 12 months. Not done: CN's 业绩快报
  and HK have no released-quarter source in the build (the plan's rule: stop there). The rules and the evidence are in
  "Rating (code)", the record in "Track record". Open: the base case's place in the target is stage 49's; the HK and CN
  late-notice patterns are tested on titles only.

- **Stage 47: the DCF on the forecasts, profit to cash, one basis for the rate (R1, R2, R3), 2026-12-07.** On the
  branch with stage 46, not merged: stages 47-49 are merged together, so no report changes yet. The DCF now runs on
  every forecast year (CN Eastmoney's three; US and HK Yahoo's two, then Nasdaq's EPS years: their revenue on the fade,
  no faster than the profit), fades in equal steps to the stable rate by year 10, and holds year 5's share of a margin
  gap to year 10. The comparable paths are centred on that path and set the range, the failures and the limits; a path
  the analysts took past a limit grows with it, never cut back. Reinvestment never falls below the company's own record
  (Lilly: 24.7% of revenue held, 25.4bn in year 1 against the old rule's 13.9bn). The market's value over price is
  shown beside the company's on page 1 and divided into nothing. `research CODE --value` prints the years, the fade,
  the margins and profit to cash. On the bench (development companies, frozen
  2026-11-30) the DCF's median value over price fell from 1.23 to 0.54 in CN, 2.19 to 1.05 in HK and 0.76 to 0.55 in
  the US (absolute both times), most for fast growers and small companies; 3 of 132 ratings moved, all through the
  combination's errors measured for the old basis, which stage 49 re-sets.
  Open: the members' gap, traced and written, isn't explained: US non-financials 0.55 of their price, CN 0.89, HK 1.56
  (China-based 1.73, 1.11 at the HKD riskless rate: the currency's rate is stage 49's choice). combine.SPREADS still
  holds the discounted errors measured on divided values; stage 47's (3 groups pass, not 9) wait for stage 49. The
  untouched sample (seed 47, BACKTEST.md section 47) waits for stage 49's check. Lilly's annual capital spending is
  missing from our table (stage 48's data check). The reinvestment floor moves values most (Lilly 0.21 of its price
  with it, 0.36 without; members 15-25% lower): its evidence is US capital spending, held through year 8 on fewer
  companies each year (25 at year 8), and untested in CN and HK.

- **Stage 48: multiples that know the outlook, one-offs, types and peers; the pharma data check (R4, R5, R6, R12),
  2026-12-07.** On the branch with stages 46-47, not merged (47-49 are merged together): no report changes yet.
  (a) The own P/E's error is explained by the gap between the consensus's growth and its window's beyond stage 42b's
  fifths in CN only (within them rank -0.25, every fifth the same sign; the US -0.18, HK -0.09; the own P/B none), by
  the rule named before the run: CN counts it in the gap's middle fifths (value over price 1.18, 1.11, 0.90), the US
  and HK, and the own P/B everywhere, show it as context. What can't be tested: returns after a dated forecast (the first
  is 2026-04), and the US's and HK's link through time. (b) A trailing year above the year's forecast by more than the
  forecasts' spread is investigated from what the filings tag (CN's 非经常性损益, US gains and stake marks, the quarters'
  pattern, the currency); a found item is restated and named on page 1 (Amazon, from SEC's data: $63.9bn of stakes
  marked up, its trailing profit $134.8bn to $86.8bn), an unexplained gap lowers the trailing methods' low end (Novo:
  its DKK 18bn quarter to 2026-03 can't be told from a season in Yahoo's five quarters). On the bench few are explained: revenue triggers are mostly
  definitions, profit triggers real one-offs no free tag reads in HK. (c) The type reads the lower of the past's and
  the consensus's growth: 10 of 157 bench companies change type, 9 fast growers to ordinary (Novo, BYD in both
  markets, Cathay Pacific ...). (d) The closest companies and the regression take Damodaran's industry, then his sector: Novo's ten are
  drug makers, not tobacco; the closest P/E's error fell in the US (0.26 to 0.22), EV/Sales' rose in HK (0.59 to 0.68).
  (e) Free and reliable for drug makers: yearly sales by drug in US and 20-F XBRL, US exclusivity (Orange and Purple
  Books), the pipeline by phase (ClinicalTrials.gov), published success rates; not: realized prices, non-US expiry, CN's
  trial registry ("Data sources", "Drug makers"). Lilly's capex was under a tag we didn't read: read now ($7.84bn in
  2025). On the bench 88 of 157 values move, mostly through the peers; 4 ratings move (卖出 to 持有: 002851, 002371, C,
  JPM). Novo on its live sheet: its full target 83 is twice its price, so stage 46's alarm makes it 持有 on the base
  case (36.4), confidence 低; that target rests 60% on its peers' P/E while its consensus falls (stage 49's question).
  Open: the trigger's spread is 0-3% for 9 of the 13 unexplained US names, so revenue defined another way widens
  their trailing methods' range by its gap (2-11%); utilities' capex
  tags; the errors measured again for stage 49 (entry 49's note).

- **Stage 49: intrinsic value and the 12-month target; every large company rated (R7, R8, R9, S6), 2026-12-07.** On
  the branch with stages 46-48, not merged (47-49 are merged together): no report changes yet, and the lists don't
  change (stage 51 reads the members' table this stage keeps). What a research report says now: 内在价值 is the type's
  discounted method's value today and reads no price; the multiples are shown beside it and averaged into nothing, and a
  large gap names the assumption in dispute (the long-run margin, growth, the multiple, the dividend, ROE). 12 个月目标价
  is stage 46's base case at today's multiple: on our panel prices close no measurable share of the gap to a value that
  reads no price within a year (M1, Frankel and Lee's value, 4-6 dates a market), so the multiple stays and the page
  says so. The rating reads the value against its group: value over price, over the value-weighted median of its
  market's members valued by the same main method in its size group (or the loss group), through Morningstar's table,
  one level wider for each red flag and where that group's error failed stage 40's limits; nothing switches off. Two
  checks on the year held: under stage 46's alarm (twice or half) a 买入 or 卖出 stands only where the base case carries
  it through the table; elsewhere only where the base case's return, with the dividend, isn't on the other side of the
  market's required return. Confidence reads four items (analysts, history, range, agreement; the multiples count
  once). The bench (132 development companies, frozen 2026-11-30): 3 买入, 120 持有, 1 卖出, 5 不评级 (before: 1, 123,
  1, 4), 39 held on the alarm and 4 by the year's check, 93 of 124 at 低; the names that move and why are in
  BACKTEST.md section 49. Novo, Lilly and NVIDIA 持有 on the alarm, Zoetis 持有, Amazon 持有 (卖出 by the value, its
  year +39%), TSMC 买入. The untouched sample (seed 47), CN and HK only (the US needs SEC_USER_AGENT): its result fixed
  in advance is the first run's (the second amendment's code: 7 买入, 8 卖出, 25 持有 of 40, as the bench's CN and HK on
  the same code, 38% against 41% at 买入 or 卖出); every later change was prompted by the bench, the spot pages or the
  stage review, none by it, and the final rule's ratings have no clean out-of-sample test yet. Faults fixed on the way:
  the financials' base case (book grew at the ROE less the payout ratio: Ping An's fell 40% a year), the P/E shown
  beside it, the drug line for ADRs, REITs in the loss group, DeepSeek's lost state words, a typed range on page 1.
  Members rated 买入 on the bench's day: 56 of 794 CN, 23 of 380 HK, 42 of 780 US (stage 51's note). Open: a DCF near
  0 at indebted acquirers and utilities (goodwill in their sales to capital: a DCF stage's question), ADRs Damodaran
  lists only at home, the alarm on about half the companies, the consensus's optimism in the year's check (it holds a
  卖出 more often than a 买入), and whether the value against its group predicts the year (the research record will
  tell).

- **Stage 53: the last value faults, the closing check, the documents (all findings), 2026-12-14.** Merged into main
  with stages 50-52 on 2026-12-19, your yes the same day; the names were re-rated that day, not at the month's first
  report. Added before the merge: a red flag withholds
  the rating, not the intrinsic value, and three faults the live data showed (entry 53, s to v). Entry 53 has each fault, BACKTEST.md section 53 every member before
  and after.
  - **The values:** the two faults stage 51 left (the amortization of what was bought with a company; a cyclical's jump to
    its normal year) and nine more found on the way: the cost of capital weighed against the price, one-time items, a
    cyclical's return read with goodwill, investments behind insurance claims, how much a company goes on investing after
    its growth slows, the dividend over the next 12 months, a special dividend
    counted as every year's, health insurers' claims, and a price kept from before the open, which had dropped 26 finalists
    from a build run in the evening. The closing check found five more outside the values (entry 53, n-r): control
    weaknesses the review passed over, a red flag that came and went with the reading, the screening's view in a research
    report, two misprinted figures, and five Canadian banks left unrated. Values under a tenth of the price: US 26 to 15,
    CN 87 to 49, HK 22 to 17. No gate, cap or constant was added to hide a value, and nothing was chosen by a return.
  - **Closing check:** three builds of all markets on 2026-12-14, one with every Yahoo request refused: 10 Buy, 10 Hold and
    10 Sell each time. All 90 cards read; every listed name and reserve (114) gets the same rating and price from its own
    research report (before the last review: NVIDIA and Altria, then first and tenth on Buy, were removed by it, and Magna
    and Comfort Systems, rated 买入, took their places). Over 60 research reports made, some 35 summaries read and
    the reports' text searched for broken figures; 德业股份's, Novo's, Lilly's, Zoetis's and NVIDIA's read through. Ratings asked about: LLY 持有, NVO 买入, ZTS 买入; NVDA ranks 买入 but
    is 不评级 while its subpoena stands. 德业股份's fire is on its card and the first risk of its report. The keyword's review
    and PDF take 3 to 8 s. Storage 1.46 GB. Odd but reported figures left: Sun Life's revenue -71% (IFRS investment gains),
    Altria's flag about 2019-20. Left open: Deutsche Bank's years since 2023 (its filing tags no plain profit figure) and
    14 US members whose statements carry no share count (BP, Phillips 66, Fox) stay unrated (rule 5). Nothing sent.
  - **The review of 2026-12-06, every finding:**
    - R1 the DCF used one forecast year: fixed (47). R2 margins to the 8-year median: changed (47: part of a gap is held, as
      measured). R3 rate and cash flows on different bases: fixed (47, 49: nothing is divided by a market ratio; 53: the
      rate's weights). R4 the own P/E after the outlook turned: explained, and out of the value (48, 49). R5 one-offs:
      fixed where a filing tags them (48, 53); HK has no free tag. R6 types and peers: changed (48, 50, 53).
    - R7 the full gap as a 12-month target: fixed (49: two numbers). R8 no alarm: added (46), then replaced: a far value is
      one part of a place, with its range and its reason on the page (49c's amendment, 51). R9 the largest weren't rated:
      fixed (49, 49d). R10 暂定 and late filings: fixed (46). R11 no track record: the record runs (46); **open** until its
      first 12 months, November 2027. R12 pharma without its drugs: **open**, stage 54.
    - S1 the picks add little: changed (51); Buy leads its basket in all three markets, not beyond chance: **open** until
      live years decide. S2 sector places: gone (51). S3 a cyclical at its peak: fixed (50, 51), on published evidence. S4
      balance sheets and taxes misread: fixed (50, 51, 53); **open:** a lender inside an industrial company (Ford, GM), its
      fix in stage 50's entry. S5 the lists' shape: 10, 10 and 10 (51). S6 the two halves disagree: fixed (49d, 51: one
      ranking, one appraisal).

- **Stage 51: one ranking per market for the ratings and the three lists (S1, S2, S3, S5, S6; takes in stage 52),
  2026-12-14.** Merged with stages 50-53 on 2026-12-19.
  Built first as Buy with two cases behind research's 买入 (2026-12-10); that left HK three names, and the user asked for
  the cause to be fixed, not the count ("i need systematic and fundamental solutions"). Now:
  - **The rating is a place,** not a pass: each member's expected return over the year against its market (the score's
    percentile and the value's, each weighted by what it earned in our history) ranks the market; the top 53% are 买入,
    the bottom 12% 卖出, J.P. Morgan's published distribution. The stars' bands, the alarm and the blocks are evidence on
    the page. A report shows the company's place, each part and its weight.
  - **The lists come from that ranking, ten each in every market:** Buy the best-ranked with a case (a moat at a fair
    price, or a recovery), each confirmed by its own report; Sell the lowest-ranked; Hold the middle names whose price
    and value agree most closely. On 2026-12-13's snapshot every one of the 90 names and their benches has the same
    rating in its own report built the same day.
  - **The values were repaired at their source** (entry 51 (l)-(n)): Yahoo's revenue line, values near zero, values far
    above the price, the subsidiaries' other owners, a company's own tax, and how long fast growth lasts. Values over
    five times the price: CN 13 to 6, HK 32 to 23, US 4 to 1; under a tenth of it: CN 100 to 87, HK 24 to 22, US 40 to
    26.
  - **The history** (BACKTEST.md section 51), a year over the index fund: Buy US +1.2%, CN +2.9%, HK +14.1%; only HK's
    interval is clear of zero, and over half of it is its basket's own lead (selection +6.4%, not proven). A typical Sell name lags by 9 to 13 points in every market; Hold's lag in the US is proven (-5.7%). **The US
    ranking has no measured skill:** its score shows none, and the value gap that now weighs more there can't be rebuilt
    for the past; its page says both.
  - **Thirty research reports were read** (Lilly 持有, Novo and NVIDIA 买入, and three names from each list): figures given
    another's meaning, two reports that failed and a target that points away from its rating are fixed (entry 51).
  - **The fresh-eyes review** (2026-12-14): the code follows the method and the figures recompute. Taken from it: the US
    page's words on its weights, HK's "proven", an amount named in its own clause. Kept, with the reason: the 12-month
    target stays out of the rating (no dated consensus to test it) and a report says where the two point apart; the US
    limit of 2 a sector stays as the approved design has it (BACKTEST.md section 51: no gain or loss beyond chance).
  - Open, for stage 53: two faults in the values, each with its fix in entry 51 (the amortization of what was bought with a
    company: 54 US companies; a cyclical's step to its normal year); companies whose value still looks odd, each with its
    cause ("Left as they are"), and the review's: Targa, a US Sell at 0.11 of its price, is a gatherer the pipeline rule
    doesn't reach; too-low values behind Sells deserve the same reading as the too-high ones behind Buys got;
    HK's 建滔集团 and 建滔积层板, parent and subsidiary, are one bet in two names; AGENTS.md's goal and rule 4 said
    Buys are in order of the case's strength (the estimated return since 2026-12-19, with your yes).

- **Stage 50: the score's measures: sectors, balance sheets, tax, cyclicals (R6, S3, S4), 2026-12-09.** Merged
  with stages 51-53 on 2026-12-19; the names change
  at the month's first report (lists.standing). (a) US peers are Damodaran's sectors, not Nasdaq's (tobacco with
  staples, Ciena with IT, Cheniere with Energy), on a peer test (Bhojraj, Lee and Oler); CN and HK passed it and stay.
  (b) EBIT/EV isn't read in the financial sector (asset managers' and brokers' consolidated client money: Ameriprise's
  EV/EBIT was 0.6). (c) After-tax EBIT/EV ranked no better: pre-tax stays. (d) A cyclical's trailing and forward
  profit read as its normal year (8-year scaled profit): Micron, CNOOC, 中国铝业 and 云铝股份 leave Buy; HK's history
  contradicted it (the state resource companies of 2020-25) and the US's is mixed: kept on the published evidence,
  not called proven. One test types a cyclical in the build and the history (stockreport/cycle.py; the stage review
  found the build reading the previous day's members' table, typed by research's fuller rule). Snapshot of 2026-12-08, all
  four: US Buy 6 in and 6 out, CN 1, HK 2; Hold and Sell 2-3 each in the US, CN Hold 1, HK Hold 2. History, Buy 20 a year
  against the fund: US -2.9% -> -0.1%, CN +3.5% -> +4.9%, HK +3.6% -> +3.5%; the US score still has no measurable
  skill (rank correlation 0.009). A fault fixed in the history: HK's delisted-names table doubled seven codes.
  Open: (1) captive finance (GM, Ford, CNH, Deere): the arm's debt is in EV and, in research, in the bridge, against
  income EBIT already holds; no free tagged figure separates it (SEC tags vary by company; the segment table has the
  arm's revenue only). The fix: read the finance segment's debt and receivables from the annual report's XBRL
  instance (its segment-dimensioned facts, the parser stage 54 builds for drug sales) and treat that debt as the
  arm's raw material, as a financial's. (2) The US's SIC fallback puts Alibaba, PDD and Trip.com in IT. (3) HK's
  conglomerates that consolidate a bank or insurers (CITIC, Fosun) keep an EBIT/EV that means little.

- **Stage 49b: the valuation's open faults; the clean out-of-sample test (R1, R3, R8), 2026-12-08.** On the branch
  with stages 46-49, not merged. The DCF's own sales to capital and its reinvestment floor read capital without
  acquired goodwill (Damodaran 2007, read at the source), else with it, before the industry's; a US utility in
  Damodaran's two regulated industries earns its cost on new capital (Hope, Bluefield) and takes no floor; a US filer's tagged write-downs are added back after the
  marginal tax wherever a recurring rate is read (tax, interest cover, the consensus's basis gap, each history year's
  margin); an ADR Damodaran lists only at home takes his home row; the year's check reads the base case against its
  group's, so the consensus's shared optimism (measured in CN: -8.7% over the year; Easton and Sommers in the US)
  cancels; and a fault in stage 47's floor (a path's one-year rebound held for every later year) is fixed. The bench:
  values below a tenth of the price 27 -> 20 of 151, the alarm 44 -> 35; ratings 买入 4, 卖出 4, 持有 134, 不评级 6;
  the US's DCF groups now pass stage 40's limits. Smucker on the bench 0.24 -> 11.70 (its frozen sheet has no
  write-down lines), its live report 44.99 against 135.16; Novo its own industry; Dominion 7.06 with its cause on page 1
  (its debt and a cost of capital above what its assets earn). (d): the DCF's spread around its group is two to four
  times a year's price moves, so stage 51 ranks Buys by the case's own measures and uses the value as a test (entry
  51). (e), the untouched sample's US half, run once on the final code: 19 of 20 valued, median value 0.55 of the
  price (the bench's US 0.66), one below a tenth (SiTime: losses in 6 of its 8 years, held by the alarm), the alarm on
  2 (the bench 24 of 57); 买入 1, 持有 16, 卖出 2, 不评级 1. That one was a fault, fixed and labelled, not rerun: Exxon
  typed as having no revenue (it re-registered as a holding company in 2026; SEC's file under the new registration has
  one 10-Q and Yahoo's trailing year no revenue line), now 不评级 for the missing revenue. Open: a US utility's cost of
  capital at an equity beta of 1 (the price implies 3% for Dominion; on the fresh check PSEG and Con Edison, out of the
  near-zero alarm, now rate 卖出 at a quarter to a third of their price); Exxon's history under its old registration
  (free data doesn't link the two); Farmer Mac typed as an operating company; CLP's risk words repeating a fact phrase;
  the moat's return series still carries goodwill.

- **Stage 49c: utilities' cash flows, the year against its industry, the moat without goodwill, lenders, 2026-12-09.**
  On its branch, not merged (stage 50 ran beside it). US regulated utilities' values near zero came from their cash
  flows, not their beta: the dividend model's cover now reads FCFE (with the debt raised), dividends above 110% of FCFE
  stay on the dividend model (Damodaran's FCFE model), a year without capex is missing rather than none (Dominion's and
  Con Edison's capex tags), and a rate-regulated company (ASC 980's balances in its 10-K, which also tells Southern's
  and Duke's regulated Power from Constellation's or Vistra's merchant generation) has FCFE of its operating cash flow
  less depreciation: its rate base's growth earns its cost, in its value and in its blocks alike. Live, as
  illustrations (the rule was written after these names' cash flows were read; the frozen sets can't show it):
  Southern 77.88 against 95.31, Con Edison 78.21 against 119.95, PSEG 49.36 against 75.96, Dominion 74.24 against
  67.79, NextEra 60.98 against 85.39, all 持有 (PSEG and Con Edison were 卖出). Beta
  stays 1 (his utility betas moved 0.90 -> 0.24; the prices imply 7.6-8.0% against our 9.47%). The year's check reads
  the company's Damodaran industry (ten base cases) before its group. The alarm is unchanged (the value against its
  group, the 12-month base case): a widening to the value itself at 2x or 1/2 of the price came from a misread brief
  (the 2x-or-1/2 rule was said of the 12-month estimate, which stage 46's alarm already reads) and was removed after
  the merge; it had put the alarm on two thirds of the companies. The 12-month base case holds today's forward P/E
  on the next 12 months a year on and never sets reported profit against an adjusted forecast (second amendment:
  the members' years had read Danaher's industry at +44.9%, now +10.7%; the US market's +20.8%, now +16.6%). The moat reads returns without acquired goodwill (12 companies gain one, none loses);
  a lender whose interest expense is above its revenue is a bank (Farmer Mac: 247.05 against 167.51). Keys that were
  whole clauses are split so DeepSeek's sentences don't repeat them. BACKTEST.md section 49c. Open: Edison's dividend
  model reads a payout of GAAP profit with its wildfire charges and recovery gain (1.44 of the price on the fresh set);
  NextEra's capex is outside SEC's standard data; the frozen bench sheets lack depreciation, so U4 shows only live.

- **Stage 49d: one appraisal for the lists' table and the research report, 2026-12-13, merged into main the same day.**
  Stage 51's check found its Buy
  finalists 买入 in the members' table and 持有 in their own reports. The rules were the same; the inputs weren't: the
  table valued a light sheet made of the daily tables. Now the daily build keeps every member's valuation inputs
  (keep.py: each company weekly or on a new filing, 40-45 minutes a day, a background process the build starts once its
  report is written), and
  the table and the report compose, value and rate a company with the same functions on them. They agree on rating, type
  and level on all 121 sampled companies (the rating: 89 before), and the report's rating code gives the table's rating
  on all 1,971 members; a fresh draw of 90 others, on the final code, agrees on all 90 ratings. Own values didn't move (but two, each a fault); the groups' centres did, so of the 121 reports eight
  changed rating (兴业银行, 丽珠集团, 上港集团, Microsoft and América Móvil to 买入; 国博电子 and NetApp to 持有; 乐舒适 to
  卖出). Members rated 买入: CN 19, HK 10, US 35. The first build after the merge downloads the inputs once, about 8
  hours in the background; until nine in ten are kept the last table stands. Faults fixed on the way, Hong Kong's
  statements losing 1-2% of their lines among them, are in entry 49d; BACKTEST.md section 49d. Open, a
  task of its own: Yahoo's revenue line has been empty since 2026-12-08, so revenue has no second source and most of the 39
  US companies without a rating (Exxon, Novartis, HSBC) are without one for that; its OperatingRevenue stands in.

- **Stages 32-45 (the fix plan from the method review of 2026-11-29): adopted 2026-11-29; all done.** All are on main
  (43-45 merged 2026-12-06, with data/history/expect.json and the stage 43-44 backtest files; the files they replaced
  are in data/backtest/before_stage45_merge_2026-12-06). The review is
  docs/reviews/REVIEW-2026-11-29.md; the stages are at the end of "Stages"; what each finding came to is in the closing
  note under "Stage 45" below.
  The 预期 figures and words changed at the merge. The names rated 2026-12-01 stand (your choice, no re-rating at the
  merge) until the first `run` of January 2027 re-rates them by itself (lists.standing).

- **Stage 32: right price, dates and labels; rule 12 (D1, D3, D4, D8), 2026-11-29.** No valuation method, score or
  list rule changed.
  - Rule 12 (AGENTS.md) has entry 32(a)'s text; "How decisions are made", "Checks" and the stage reviewer's question 2
    say the same.
  - Price (D1): `sheet.price_choice` keeps each source's price with its own trading date (CN's valuation table, Yahoo's
    last bar, Tencent's quote: dates checked in all three markets, 20261127161452 / 2026/11/27 / 2026-11-27) and takes
    the latest. Two sources of that date a large gap apart, or a price older than the market's last trading day (its
    index's Tencent quote: sh000300, hkHSI, us.INX) for a stock that isn't suspended, give 不评级 with the reason
    (`rating.flags`). A quote with no volume at the previous close is no trade (a-stock-data's test): with the last
    trade older than the market's day the stock is 停牌, shown with its last trading date, and keeps its rating. Splits
    and 送转 after the bars' last day restate the bars' 52-week levels; a split is never compared as a gap. Known gap:
    US and HK splits come from Yahoo's split table, fetched with the bars, so a split after stale bars isn't known until
    they refresh (its bars' figures still carry their date; the share count of a US line that isn't one ordinary share
    is the screening's, restated by the same table: facts.units); stage 33's backup bars close it. A sheet with a price problem is built again on the next request (its saved quotes asked for again, stage 51),
    not reused all day.
    `quote_check` compares Tencent only on the price's own date. Page 1, the header and the text show the price's
    date; the returns, 52-week range and unusual moves say 截至 the bars' date where it is older.
  - Results (D3): the filing list is read on every build; results after the statements' period (judge.release's
    test) refetch the statements, the consensus and the street's figures whatever their age, once a day while the
    source lacks them; 暂定 stays until they arrive.
  - Labels (D4): the long-run margin shown is year 10's (kept afterwards), the margin it moves towards named apart
    (趋向自身 8 年中位数 34.9%) in the words, the street comparison and the pages. A target behind fewer than 3
    analysts (MIN_ANALYSTS; Yahoo's count for Yahoo's target, Nasdaq's largest estimate count for its own) is named as one or two analysts' target, with its date
    where Yahoo's moves give one, and isn't compared as a consensus. The band key no longer starts with 现价相当于合理价值的
    (DeepSeek's sentences put it before the key: written twice). The 12-month target says it is today's price moved a
    third of the way (in logs) to fair value.
  - Warnings until stages 42 and 45: fast growers and loss-makers (page 1 leads with it and with what the price needs;
    the text; the screening card's research line, from the log's new `type` column), other DCF types (the discount
    rate is being rebuilt), CN's Sell section (the rule differs from LSY 2019 and is being re-checked; its names led the
    fund in our history). The log still records every rating.
  - Rebuilt here: NVDA 150.49 of 11-27 (Tencent and Yahoo agree; was 125.53 of 11-20), 买入 暂定 (results of 11-17,
    SEC's figures still end 2026-07-26 after the refetch), target 244.34, margin 53.9% from year 10 towards 34.9%,
    consensus 234.00 (Nasdaq, 19). 688795 305.00 of 11-27 (Eastmoney and Tencent agree), 卖出, one analyst's 904.48 not
    called a consensus. Pages 1, 5-6 and the daily report's CN Sell page read as rendered. The research words were not
    written (no DeepSeek key here), so DeepSeek's use of the band key is checked by its value only; the daily report's
    review states came from the saved review.
  - Tests: tests/test_research_price.py (NVIDIA's and 688795's cases, a same-day conflict, an old price, a suspended
    stock, a split, the three date formats, the refetch, the margin, one analyst's target, the phrase, the warnings);
    the dry run checks the CN Sell note and the card's warning.
  - The fresh-context review (one, on Sonnet): fixed the CN quote check reading Yahoo's date for Tencent's, the moves
    line's date, the card warning's test, and a price problem kept all day; the US/HK split gap is written above and in
    stage 33. Not checked: a build during the CN or HK pre-open (the index's quote may carry the day's date before the
    stock trades), which can't be seen on a Sunday: stage 33 checks it on a trading day.

- **Stage 33: backup sources for both reports; month-end data (D2, D7), 2026-11-29/30.** No score, list rule or
  valuation method changed.
  - Inputs: "Data sources" has the table of Yahoo's inputs (what uses each, whether it changes a list or a rating, its
    backup) and the verification of Tencent's bars against Yahoo's on 12 US and 10 HK names, the indexes and two CN
    names, with every mismatch explained (CTVA's missing dividend, TSM's ADR dividends 2-4% low, HK half-day ticks,
    HSBC's dividend Yahoo lacks, 03636's split-day dividend). FX: the ECB's rates (within 0.3% of Yahoo's), else the last
    saved with its date. No free second source of HK consensus (Nasdaq: EPS only; Eastmoney: no HK rows;
    data/history/hk_consensus.csv.gz is our own weekly snapshot of Yahoo's). US revenue forecasts: Equibles (free key,
    100 calls a day) is wired (research/us.equibles: used only while Yahoo's summary is missing; your key went into the
    main checkout's .env on 2026-11-30 and a call read NVDA's FY2027-28 revenue correctly); Alpha Vantage (25 a day) is
    the fallback candidate.
  - The switch (fetch/yahoo.YahooHttp): a 403 is remembered in data/yahoo_blocked.json, every Yahoo call fails at once
    until `fetch.yahoo_retry_hours` (3) have passed, one call then tries again, and each block's start and end go to
    data/yahoo_blocks.csv (so whether the blocks stop is on record; their cause stays unproven).
  - The daily build: US and HK prices from Tencent when Yahoo's fail (tencent.update_prices, fetch.backed): the latest
    day from the batch quotes, bars only for a stock with a gap or a corporate action (a quote's previous close that
    moved: seen on HII, NEE, YUM and four HK ex-dates on 11-27), one at a time, stopping at Tencent's first throttle;
    a stock still without the day is left out (rule 5) and named while at most 5% of the market. Close as traded,
    previous close the total return implies, so price, market value, momentum and volatility share the rows' one source
    and adjustment; Yahoo's bars replace the backup's days for every stock when it answers again (backup_days). FX from
    the ECB; share counts, HK-listed shares, the HK consensus and Yahoo's fundamentals keep their saved rows. A stock
    taking bars has its first new day run from the stored close, so a switch isn't a move (02525: Tencent's 11-26
    close 11.60, Yahoo's 11.91). Only the gap days are marked for Yahoo to replace. An
    estimate-trend row older than 14 days gives no revision (the middle), counted in the run's output. The report's
    data line says what came from where ("今日 Yahoo 受阻，价格来自腾讯（2026-11-27）…"). Drift alarms ran.
  - Research: Yahoo's summary is optional (facts.street_of: its cache up to 7 days, else only the company profile);
    a value input Yahoo alone gives (US revenue forecasts, an HK line's consensus that isn't its A line's, CN revenue
    forecasts Eastmoney lacks) missing gives 不评级 with the reason (facts.unavailable, rating.flags); what's left out
    is said on page 1 and in the text; the prices come from Tencent's bars (2 years daily, ~11 years monthly, dividends
    and splits from the 2-year daily window, older splits from the saved split table, older dividends left out and
    said); a value input counts as missing only where the value uses it (revenue forecasts feed the DCF types, not a
    bank's, insurer's, broker's or REIT's) and where the daily build's saved Yahoo table shows analysts; Equibles'
    forecasts are used only while Yahoo's summary is missing; an HK reporting currency from the daily build's saved table, else the report stops and
    the WeChat reply names the missing input (jobs.answer). A quote before the market's first trade (CN 09:25, HK
    09:20, US 09:30 local) dates nothing, so a pre-open build can't call a stock 停牌 or its price old (guarded, not
    seen on a trading day). Stage 32's refetch test crashed on HK statements (no notice date: NaN): fixed (judge.release).
  - Load: the weekly per-company refreshes take the oldest seventh a day besides those due (fetch.stale), so the
    11-22/11-29 mornings of 3,400+ companies spread over the week; none waits longer.
  - Month-end snapshots (D7): cleanup keeps each market's last of every finished month for good (~16 MB a year).
  - Checked with every Yahoo call failing (data/yahoo_blocked.json set), on a copy of 11-29's data with the last
    trading day removed, dated 2026-11-30: CN, US and HK lists built; against main's normal 11-29 lists the same 20/10/10
    names in every market. US: 1,089 of 1,101 stocks from 19 batch quotes, 12 left out (event stocks whose bars were
    throttled: ASR AU BAX COLB CW EVR FTV GIB HII NEE YUM, and SKYD.WS, which Yahoo lacks too), 787 scored (788);
    HK: 1,183 from quotes, 16 of 18 by bars, 394 scored (393: 00699, which Yahoo has no bars for). Score-level
    differences, each explained: forward EPS blends fiscal years by date (a day later); CN revisions' 91-day window;
    SEC's weekly refresh due in the copy (108 US companies' figures, CRWD then off Yahoo's stale second source by 20%);
    the 12 left out shift US size ranks; HK fundamentals at the ECB's HKD rate, 0.1-0.3% from Yahoo's. Found: SNDK's
    Yahoo row of 11-27 implies -9.6% after its 1-for-8 split of 11-20 while the closes went 73.61 to 85.36 (+16%) and
    Tencent shows no event, a 70-point gap in its 12-month return; Yahoo's data, not resolved here.
    Research with Yahoo down, one uncached company per market: 600900 a full report, 持有, 47 s (37 s after the
    review's fixes); 00388 不评级 (its EPS consensus), 60-70 s; KO 不评级 (revenue forecasts), 70 s. Daily report page 1
    and KO's page 1 read as rendered. 02525 got +9.8% on the switch day for Yahoo's +7.0% before the review's fix.
  - Tencent throttles its bars (501 with a challenge page after ~600 calls in 110 s, again after ~300 at 0.6 s, the
    second for over 25 minutes; quotes kept answering): why the backup rests on the batch quotes. A US or HK market
    behind by several days needs bars for every stock and can take several runs.
  - The fresh-context review (one, on Sonnet) found: research's monthly dividends and splits invented (00388's report
    had DPS 1.5 times, payout 1.16, false cuts; 600900 five false splits); the switch day as a move (02525 +9.8% for
    Yahoo's +7.0%); a block starting mid-step swallowed and the replacement markers deleted; fc.yahoo.com's 404 ending
    a block in the log; a new stock marking a year of backup days; 不评级 where the value doesn't use the forecasts;
    Equibles changing a normal-day input; a coarse HK quote tolerance. All fixed and checked here (00388 rebuilt: its
    four real dividends, payout 0.77, no splits; 600900's rating unchanged; tests for each). Also a weekend run with
    Yahoo blocked: no new trading day, nothing added (it raised before).
  - Not checked: DeepSeek's words (no key here); the US 10-year yield in the test build (no FRED key in the worktree:
    that step kept its cache); a build during the CN or HK pre-open on a trading day (guarded only); Tencent's US quote
    at 06:30 Beijing, during US after-hours; whether Yahoo's blocks stop (yahoo_blocks.csv
    will show).
- **Stage 34: the router and newly listed companies (D5, D6), 2026-11-30.** No score, list or valuation method changed.
  - A message that is exactly a listed US ticker without a mark (ant, ANT, nvda; router.bare) is offered beside
    DeepSeek's reading: the report starts only when DeepSeek names that company (nvda); help and the screening intent
    keep their meaning (help, HELP); any other reading asks, the ticker's company first, with the one DeepSeek read
    (ant: "1 Anthropic PBC（ANT）", "- 蚂蚁集团（688688）：未上市，不能研究", not choosable). $ANT starts at once (layer
    2, as before). With DeepSeek down the ticker leads the search box's suggestions as a question.
  - `unsupported: "unlisted"` is respected beside any intent: nothing is started; a company the listings name exactly
    (loose names: "PBC" joined Inc and Ltd) is asked about, since DeepSeek's knowledge can predate a listing
    (Anthropic asks "你是指 Anthropic PBC（ANT）吗"), else the 还没有上市 reply. The search box isn't used then: it offered
    First Watch Restaurant Group for "Ant Group".
  - A trading record (listings.traded, read once per listener run, about a minute, from the daily build's tables): an A share is in the
    day's quotes table, which keeps suspended stocks (002717, last trade 10-12) and 北交所's; an HK line's Eastmoney
    listing date has come (its profiles list IPOs days ahead). Listings without one are never confirmed; a code or full
    name naming one is answered without AI: "蚂蚁集团（688688）还没有上市（或已退市），没有交易记录，不能研究。" (the
    same reply for a delisted A share: CNINFO's list has no field telling them apart). A dead code whose exact name trades
    under another code is asked about as that line (北交所's old 43/83/87 codes: 430047 asks 诺思兰德（920047）). It is
    read at each run rather than at the weekly listings build, so a new listing counts the morning after its first day (920067 华晟智能, listed
    after 11-22's listings).
  - A company whose report can't be made yet, though every source answered (research.NotYet), is told what is missing
    and when: no full fiscal year (NoAnnual, with each market's annual-report deadline) or no daily bars yet ("新上市的
    股票通常几个交易日后才有，过几天可以再发一次"; 北交所: no source, Tencent gives its last day only). 数据源出错 stays for
    a request that failed. A company listed this month has no month-end close: sheet.own_multiples crashed on it (ANT),
    now an empty history.
  - Checked on the real router in the worktree, nothing sent (deepseek-flash, 2026-11-30): $ANT starts; ant and ANT
    asked about ANT (DeepSeek read them as unclear, or as 蚂蚁集团 unlisted, varying run to run; both outcomes as
    specified); nvda and 茅台 start; 688688 and 蚂蚁集团 get 还没有上市 with no AI; Anthropic asks ANT; help gets the help;
    now asks ServiceNow (DeepSeek: unclear); 平安 asks 中国平安 / 平安银行; 华晟智能 starts. DeepSeek down: ant, ANT, help
    and now ask with the ticker first; 茅台 asks 贵州茅台. ANT's full report built (21.7 s; its three fiscal years from
    Yahoo, SEC has none yet). 09941 (listed 11-24) built its fact sheet; 02966 (11-27) and 920067 get the NotYet text.
    Tests: each message's exact outcome with DeepSeek mocked, the trading record, both NotYet replies.
  - The fresh-context review (one, on Sonnet) found: Tencent's symbol for 北交所 codes was sh920xxx (the 9 tested
    before 92, since stage 33; also in research/sources.tencent's quote), so the 北交所 reply rested on a wrong symbol;
    the old 北交所 codes told 未上市; unsupported readings asking the search box for nothing. All fixed and checked
    here: with bj920000 Tencent's fqkline gives one bar for any range or count (probed 2026-11-30), so fewer than two
    bars count as none (also a first day) and 920067 gets the 北交所 text; 430047 asks 920047. Left as is: NoAnnual
    can't tell a new company from a source that returned no fiscal year (its text says 新上市公司常见, not that it is new).
  - Not checked: a real company reaching NoAnnual (none found: new listings here had prospectus years from Eastmoney or
    Yahoo); the replies as WeChat shows them (nothing sent). 北交所 research has no daily bars at all: told so now, a
    source is still missing. tencent.update_quotes (CN backup quotes) still prefixes only sh/sz; its codes are the
    screened universe, which has no 北交所 stock.

- **Stage 45: what to expect, on fair comparisons; the closing check (S3, S5), 2026-12-06.** No score, list or
  valuation rule changed. The rules and reasons: "What to expect"; the numbers: BACKTEST.md section 45;
  stockreport/baskets.py, expectations.py.
  - **(a) The 预期 figures:** every rating against its basket (the same sector places, every name the list could be drawn
    from), then the fund, with the broad group, the typical name, the share of periods ahead and a 95% interval (blocks
    of 24 months); an interval holding zero is 还没有证明. Today's (points a year; against the basket / the fund): CN Buy
    +0.6 (unproven) / +3.5, Hold +1.2 / +0.8, Sell +0.4 / +5.5; US Buy −1.4 / −2.9, Hold −1.8 / −7.2, Sell +5.2 / +4.4; HK
    Buy +3.6 (above zero: +0.3 to +7.1) / +3.6, Hold −3.8 / −2.9, Sell +1.7 / +4.3. Eight of the nine list-less-basket
    figures aren't proven. The US page says its ranking has shown no skill here. Stage 43's US Sell sentence was
    measured on the frame before stage 44's fixes; on today's the 10 names no longer lag in both halves, so the sentence
    now rests on the weakest tenth, which lagged in neither (BACKTEST.md 45).
  - **(b) `track`** prints each cohort's ratings against their baskets, groups and fund, and the finished 12-month cohorts
    beside the history's figures by the same code; the market page's 实盘记录 line reads baskets first. The November and
    December cohorts got Hold's and Sell's baskets (not groups).
  - **(c) Documents:** both READMEs (Sell "expected to lag" and the survivors-only line were wrong), their sample caption,
    this file, the market and back pages. **Not edited: AGENTS.md** (yours): its goal line still says Sell is "expected
    to go down", and its Layout line doesn't name baskets.py or expectations.py.
  - **(d) The closing check** (2026-12-05/06, nothing sent): a full build with Yahoo answering (41 min; its one failed
    step was the US 10-year yield, for a key my worktree's .env lacked); one with every Yahoo request blocked on a copy
    with Friday's US and HK prices removed (22 min; no Yahoo request, Tencent's prices and the ECB's rates, the same
    lists. Each market's build ended in an error at its last print line, after writing its lists and snapshot, because the
    copied data folder was outside the project: the test setup, not the app); research
    reports for all 11 company types across the three markets (600519, 601088, 600030, 02318, 00823, 01167, 00001,
    NVDA, SNOW, JPM, MU: all built; 02318 took 808 s, 667 s of it gathering sources); stage 34's router messages with
    DeepSeek and without, all as specified; data/ + reports/ 1.0 GB; 595 tests pass. Both PDFs read page by page.
  - **Faults the check found, fixed:** a company without a target got a 预测与估值 heading over a blank page; the back
    page's reliability paragraph showed its <b> tags as text (both live since stage 41-42b).
  - **Found, not fixed:** 01167's 不评级 reason and its screening line are in English; US reports show an empty
    short-interest row ("做空股数（）"); a DeepSeek line can repeat a date; a no-target report has no forecast at all
    (the README still promises a 3-year forecast).
  - **Closing note, the review's findings:**
    - D1 wrong price or date: fixed (stage 32). D2 Yahoo can stop both reports: fixed (33; A-share statements' backup
      12-04). D3 results newer than the figures: fixed (32). D4 labels: fixed (32). D5 router: fixed (34). D6 newly
      listed company: fixed (34); 北交所 research still has no daily bars (open, 34). D7 live test inputs deleted: fixed
      (33: month-end snapshots kept). D8 rule 12: reworded (32). D9 plan too long: changed (35 archived the old entries; this file has grown back to about
      4,400 lines, open).
    - V1 discount rate: changed (39: published rate, never solved from prices). V2 rate set on other rules: changed (39).
      V3 comparables for the largest: changed (38: one growth model with stated limits); the size lean remains (42, said
      on the page). V4 type steps: changed (38: types only describe). V5 margins: changed (37). V6 old forecasts: fixed
      (37). V7 disagreeing methods: changed (40-42b: market methods; 买入/卖出 need two families; the own P/E by profit
      growth). V8 one number: changed (41: ranges). V9 never tested whole: partly (36 bench, 42 and 42b held-out); open:
      no link to later returns shown, the first 12-month results come in November 2027.
    - S1 CN Sell and its paper: explained, losses fixed, not called expected to lag (43). S2 history against paper:
      explained in part (43); why one month and 12 differ is not. S3 ten names can't settle it: explained without a fix;
      intervals now shown (45); open until years of live cohorts. S4 US score: explained, four faults fixed (44), said on
      the US page (45). S5 the lead isn't picking: fixed in reporting (45: the basket first).
  - **Stage review (Sonnet, once):** the figures match expect.json; no tuning; the interval's arithmetic holds. Fixed
    after it: the WeChat footer still said the history can't test Sell; figures against the fund carried no verdict (US
    Hold's lag, interval below zero, was only in the table); the history's broad group left out the bench and `track`'s
    didn't (history rerun: only group figures moved, by at most 0.4, no verdict changed); the 实盘记录 line didn't say it
    is before costs; the WeChat 预期 sentence was long enough that a day with notes dropped Hold's and Sell's; the US
    Sell sentence now says the typical name was weak; the table shows the group's typical name; HK Buy's verdict is
    marginal (BACKTEST.md 45) and its note says one of nine can be chance; D9 and the blocked run were described too
    well. Left for you: the US Buy heading still says 预计跑赢大盘 (the rating's meaning, yours) on a page that says its
    ranking has shown no skill.
  - **Merge (your yes needed):** merging also copies this branch's data/history/expect.json (without it the report says
    历史模拟尚未运行) and data/backtest/us_balance.csv.gz, snap_us.pkl, qvm_us.pkl and qvm_cn.pkl into main's data/.
    At once: the 预期 table and words, the Sell wording, the 实盘记录 line, the research page fixes, and, from the next
    daily build, the US score in the snapshot research compares with (stage 44's cash backing; the standing cards keep
    their review's grades). At the month's first report (January): CN Sell's names (43) and US Buy and
    Hold (44). A re-rate that day instead (as 2026-11-29) would move on 12-05's data: CN 2 Buy, 2 Hold, 3 Sell; US 3
    Buy, 2 Hold; HK 3 Buy, 2 Hold, and Sell 1 out, 2 in (HK's is price drift alone).

- **Stage 44: The US score (S4), 2026-12-05.** Nothing changes on WeChat until stages 43-45 are merged; then the US
  预期 lines at once (from the rerun below) and the US Buy and Hold names at the month's first report. The numbers:
  BACKTEST.md section 44; backtest/us_score.py (where, published), backtest/fetch.py sec-balance, backtest/panel.py.
  - **Named before the results:** where (the largest winners, small names, the decade's published factors, one sector,
    one stretch of years) and faults (survivors only, negative books, dates, stale and foreign filers' figures, ADR
    units, currencies, share counts, sectors, financials, missing components, live against history, the universe's
    size). Cash backing's scale was named after the first run showed its rank correlation.
  - **Faults found and fixed:** (1) the history's books (panel.us_books) used history.us_books's P/B-history rules:
    no year with a book at or below 0, none without SEC's share tag, none before a later merger. 118 of the 796 live
    names were missing from the history's last snapshot (META, BRK.B, XOM, V, MA, PM, ACN, CME, UPS, MCD, AZO, LOW ...)
    and 2018-01 held 363 names; now 746 and 725 (the diluted count where the share tag is missing). (2) Each stock's
    latest annual and quarterly report is taken whole: groupby.last had filled a newer report's blanks with older
    figures, mostly gross profit (10-15% of names a month). (3) history.us_annual (shared with the live build): a
    52/53-week year ending in early January is the year before's, no longer dropped as the next year's duplicate (16
    live names' 8-year ROA). (4) Cash backing over total assets in the US (signals.CASH_SCALE; "The score", Quality):
    the source's scale, not revenue; CN and HK keep revenue (year-to-date flows). On the same period the history's
    figures match the live build's (96-100% within 1%). HK and CN don't share faults 1-3.
  - **Where the skill went (after the fixes):** the score's top fifth over its bottom fifth is −2.3 equal-weighted (t
    −0.8), +8.7 value-weighted (t 1.7), rank correlation +0.02 (t 0.9). Without each date's top 5% of returns +3.9 (t
    2.5) and +11.9 (t 2.8), a diagnostic of where the spread comes from, not a result: 42% of the top 1% sat in the
    score's bottom fifth. Low volatility is the largest drag
    (−10.0, −16.7). Each measure moves with its published series over the same months (value with French's HML 0.77,
    momentum with MSCI USA Momentum's lead 0.71, low volatility with the S&P 500 Low Volatility's 0.72), and those
    earned about nothing or lost: HML −0.6% a year, MTUM − SPY +0.7%, QUAL − SPY −0.7%, SPLV − SPY −7.1%, USMV − SPY
    −5.1%. The gap is explained: the published US tilts had no premium in large stocks over 2018-2026, and the year's
    largest winners carry the negative spreads. Not a measurement fault.
  - **(c)** EBIT/EV is in the US history from SEC filings as first filed (1,167 companies; against Yahoo on the same
    quarter EV 79% within 5%, EBIT/EV's ranks 0.98). No free dated US consensus found (FactSet's point-in-time set on
    AWS Data Exchange is listed free but needs an AWS account: yours to decide); forward E/P's first 12-month result
    from our own month-end snapshots is due 2027-10-31, the revisions' 2028-01-31.
  - **(d) Decided:** the four faults fixed; no other method change (no evidence for large US stocks held 12 months
    beyond the published series', and a tilt to the index is not the answer, your 2026-10-31 decision). Entry 45 now
    says how the US page words this.
  - **History rerun (US, 93 windows):** the 20 names over SPY +3.8% (55% ahead) → −2.9% (29%); the neutral basket +3.0%
    → −1.6% (RSP − SPY over the same windows −3.6%: equal weights trailed in this decade; the old universe had hidden
    it); the picks over the basket +0.8% → −1.4%; Hold −5.6% → −7.2%; Sell −5.2% → +4.4%; the family check's score
    −4.6 → −2.3. The old code on today's data gives +4.1%: the change is the fixes, not the data. **Today (2026-12-05
    snapshot):** Buy: Ameriprise and Sanofi out, Corebridge and Encompass Health in; Hold: Costco, Con Edison and
    Mondelez out, Illinois Tool Works, Realty Income and Southern in; Sell unchanged (all from cash backing's scale).
  - **Stage review (Sonnet, once):** figures match the scripts; the faults are real and fixed. Fixed after it: cash
    backing's reason rests on the source's scale (the loss-maker share barely moves, 36% → 33%), CN's and HK's on
    measured mixed year-to-date lengths; the trimmed-winners result is a diagnostic, kept off the US page (entry 45).
    Not acted on: shares outstanding filled by the diluted count within a company (small, not measured).
  - **Not done / open:** French's momentum factor (a manual download; the funds stand in); CN's and HK's cash backing
    on trailing flows; delisted US names (no free price); 20-F filers' half-years; V, BRK.B, BP, BIDU, STZ and foreign
    banks without a revenue tag stay out of the history.

- **Stage 43: Sell, the gap explained, losses, each market's rule (S1, S2, S3), 2026-12-04.** Nothing changes on
  WeChat until stages 43-45 are merged; then the text at once and CN's Sell names at the month's first report. The
  rules and reasons: "Lists", Sell, "Stage 43"; the numbers: BACKTEST.md section 43; backtest/lsy.py, backtest/sell.py.
  - **(a) Reproduced:** Liu, Stambaugh and Yuan's VMG and PMO rebuilt as the paper builds them (read in full; every
    A-share's month ends 2019-2026, the other 2,658 names' volume fetched from Baostock) match their published series
    over the 35 months both have: correlation 0.994 (VMG, on the latest quarter's 扣非 profit, the paper's E/P), 0.989
    (PMO), 0.996 (market). Published 2000-2016 VMG +1.11% a month (t 4.2), PMO +0.92% (3.5); 2017-2021 +1.05% (2.2)
    and +0.41% (1.1); rebuilt 2019-2026 +0.63% (1.3) and +0.52% (1.3).
  - **(b) The gap:** the paper's Sell legs lag over a month across its universe (−4.2 and −3.9 points a year, t −1.3
    and −1.4); among the 800 or 400 largest they don't; over 12 months the 10-name list leads by +4.7 (t 2.1), of which
    no step is significant alone; the benchmark adds +4.1. Without each year's top 5% of returns the list lags (−1.6),
    and 3.5% of 200 random lists with the same persistence did as well. The US's lag comes from momentum's exclusion,
    HK's lead from its benchmark. Not explained: why one month and 12 differ, beyond the right tail.
  - **(c) Losses:** a CN loss-maker's E/P is now its normal year's profit over its value (the score's ep8); a loss in a
    loss-making normal year sits at the bottom with every such loss (the paper's sort). The list's loss-makers fall from
    64% to 34% of names; in the history its lead over the field goes from +4.7 to +3.8 (t 2.1 to 1.8), and without each
    year's top 5% of returns it lags by −2.6 (t −2.1; −1.6 before).
  - **(d) Each market's rule:** no candidate's weakest tenth lagged in the earlier half and again in the later one, in
    any market (CN and HK: none even in the earlier half; the US quality family's −5.1 reversed to +5.7). So each
    market keeps its rule (CN with the loss fix), and the page no longer calls Sell names expected to lag: the headings,
    page 1, the summary, the review's card and each market's note say they are the rule's weakest names and that our
    history hasn't shown such names lag (report.SELL_NOTE).
  - **History rerun (CN):** Sell over the fund +6.4% → +5.5% (59% of windows ahead), volatility 30.4%; Hold +0.8%; Buy
    and the families unchanged. **Today (2026-12-03 snapshot):** 温氏股份, 牧原股份, 软通动力 and 芯原股份 leave CN Sell;
    华虹宏力, 中国稀土, 麦格米特 and 斯菱智驱 enter; Hold unchanged.
  - **Stage review (Sonnet, once):** the CN live-list figures had been computed with the old rule but the command
    then ran the new one (backtest/sell.py now keeps `before` and the rule since stage 43 apart, and the documents
    show both: the new list +3.8, its typical name +2.3, −2.6 without the top 5%, 8.5% of random lists as good); the
    back page still said the weakest fifth lags before saying it isn't proven (reworded as the borrowed research's
    finding, the stage 43 result right after it); a loss-maker without a normal year ranks at the bottom (kept: its
    trailing year is a loss, as the paper sorts it; said in lists.cn_ep and the back page); one date. All fixed.
  - **Not done / open:** the paper's own years can't be rebuilt from our data (the published series covers them); the
    weights use all share classes; AGENTS.md's goal line still says Sell is "expected to go down" (yours to word);
    stage 45 rewrites the 预期 lines and folds SELL_NOTE into them.

- **A-share statements: the cause of "9701 服务器繁忙", and a backup (outside the stages), 2026-12-04.** No valuation,
  score or list rule changed. Rules followed: 1 (free data), 5 (never invent: a figure a source lacks stays blank and the
  report says so), 12 (a fault fixed).
  - **Cause.** Not a busy server: Eastmoney's 主要财务指标 (RPT_F10_FINANCE_MAINFINADATA) now refuses a page of 100 rows or
    more with code 9701 (50 answered; 100, 200 and 500 refused, again 5 hours later; the statement tables took 200).
    Research asked for 200, so every A-share report failed (seen 2026-12-02 and 12-03). The screening's 扣非 table asks for
    500: it would have failed at the next open reporting period (January). Both now ask for 50 (eastmoney.MAIN_PAGE);
    the quarter 2026-09-30 came back whole (5,806 rows in 174 s) with all 5,727 held values identical. A first run of
    that table now takes ~2.5 hours, not 17 minutes.
  - **Backup (research/cn_backup)**, when Eastmoney's statements or indicators fail for any reason: Sina's income
    statement, balance sheet, cash flow and key indicators (a-stock-data §6.4) and THS's cash-flow supplement for
    depreciation and amortization, in cn.statement_rows' columns, the layout told by the income statement's lines. Sina,
    not THS, for the statements: exact yuan under field codes, with currency, audit opinion and publish date; THS rounds
    to 万 / 亿. Two seconds between requests; a 401, 403 or 501 stops that host for the rest of the process. A Sina answer
    whose latest period isn't in all three statements is refused (a missing balance sheet would value it as without debt).
    A backup table is reused for its day only, and replaces an older Eastmoney one. Page 1 says the statements came from
    Sina, and, when THS failed too, that depreciation is missing (net debt / EBITDA is then net debt / EBIT, and the
    Beneish score isn't computed).
  - **Compared** with Eastmoney's rows of the same day, the field mapping matched value by value: 600519, 601088, 000333,
    601899, 300059 (通用), 600036, 601398 (银行), 601318, 601601 (保险), 600030 (证券); the 470 company-periods from 2015.
    - The same in every period: currency, revenue, cost, gross profit, SG&A, R&D, operating and pretax profit, tax,
      profit, EPS, operating cash flow, capex, assets, current assets and liabilities, liabilities, equity, minority,
      debt, long-term debt, goodwill, intangibles, inventory, retained earnings, share capital, contract liabilities,
      investment income. Interest expense, property, receivables and preferred stock differ in at most a few periods.
    - Notice date: Sina stamps a period with the latest report that printed it, so it is kept only within 125 days of the
      period's end (the latest report's, which the sheet uses), else blank. A-shares' own P/E history reads Eastmoney's
      valuation table, not these dates.
    - Shares: no 主要财务指标, so 股本 stands in for today's count (Zijin's par is CNY 0.1: a tenth). The sheet takes
      today's count from the valuation table and each year's from 股本's ratios, so per-share figures are unaffected.
    - 扣非净利润: as first reported, not restated (平安 2022: 84.2bn against 111.4bn; 太保 2022 likewise); 10 of 470
      periods differ by over 1%, 20 by less, 3 are blank.
    - Depreciation and amortization: THS's three lines to four significant figures, the right-of-use assets' depreciation
      inside its fixed-asset line: equal in 104 periods, within 1% in 105, over 1% apart in 22 (ICBC 2026 Q3 +22%; banks'
      isn't used), blank in 2, only in the backup in 4.
    - Cash: 63 periods differ by over 1%, 11 by less. 48 are 2015 to 2019 Q1, under the old accounting standard, whose
      trading assets Sina's line carries and Eastmoney files apart (Midea, Zijin, 东方财富, 招商银行, 中信证券); 15 are 太保 since
      2023, whose trading assets Eastmoney counts as cash and this doesn't, as for the other insurer and the banks
      (financial firms' cash is unused). The latest fiscal year and quarter match for every company but 太保.
    - Not carried: banks' bad loans, provision cover, capital ratios and NIM, and insurers' solvency (blank in the
      history table).
    - Old periods only: construction in progress at Shenhua and Zijin in 2015 to 2018 Q1 (24); 非经营资产 in 3 (Sina's
      own repeats); the sign of interest income in 8 (taken as positive, as interest expense is).
    - Audit opinion in Sina's words ("标准无保留审计意见", "无法（拒绝）表示意见"): the rating's test ("标准无保留") reads both.
    - Four other kinds from 2023 on: 688795 (listed 2025, a loss), 688082 (科创板), 301236 (创业板) and 600599 (a disclaimer
      of opinion): every line within 1%, but 301236's preferred stock in two quarters.
  - **With Eastmoney's statements refused**, live against Sina and THS, the fact sheet and rating of 600519, 601899,
    601088, 600036, 601318 and 600030 built: the same ratings and targets as from Eastmoney, except Zijin's target 21.47
    against 21.43 (old years' cash). Tests: tests/test_research_cn_backup.py on a small sample of both sources.
  - Not covered: the fact sheet's other Eastmoney tables (valuation, segments, flows, consensus). They answered while the
    statements' indicators were refused; if Eastmoney is down altogether, an A-share without a cache still fails.
    Not fixed here (older): cn.secucode reads 北交所 920xxx codes as Shanghai's; their research stops earlier for lack of
    daily bars.
  - **Stage 42b's CN fresh check, run once** (BACKTEST.md section 42): the 20 A-shares built (from Eastmoney) and valued
    by the three codes. Typical gap to the price 0.21 in logs (stage 36's code 0.51, stage 42's 0.21), values above the
    prices (median +0.16), 76% of the one-year prices inside the range; 19 持有, 1 卖出. The reports' reliability line now
    gives A-shares 76%-79%.

- **Report words, second pass, 2026-12-05 (outside the stages; your OK: "Yes, fix them here").** Stage 33 retested
  main at 4f12a58 with DeepSeek (NVDA, 00700, 688795) and found the words still contradicting the figures:
  - **What the price asks** is given to the words as one code-written judgement (words.asks: the share of comparable
    companies that reached the revenue the price needs, else the share that grew as fast as it implies; half or more 不高,
    under a fifth 很高: code's reading), and a shared rule says growth expectations may be called high or low only by it.
    NVDA's text had called them too high, twice, where 93% of comparable companies got there.
  - **Gaps carry their direction in words** (高 22.2%, 低 31.3%: words.gap for the target against the price and against
    the street), and a direction word before a figure that carries its own sign is rejected for the repair round
    (words.check: 跌-45.4%, 低-31.3%; 涨跌 stays a change).
  - **A 持有 lists a downside risk** (the risks' instruction); 688795's three risks had all been upside ones.
  - **Repeats** are checked again after the repair round, at a lower bar (0.45 of the character pairs shared: 688795's
    two near-identical points shared 0.52, the most alike distinct items 0.32, code's reading of three reports).
  - **A report without a target** gives the words its reason too (compare.rating_why), which NVDA's had lacked.
  - Checked with DeepSeek twice on stage 33's inputs (NVDA, 00700, 688795): no "too high" against a 不高, no double
    direction, no repeats, the conclusion on code's reason, every WeChat text complete with its disclaimer (2.2-2.5 KB).
    The checks drop more items, so a section can come out short: NVDA kept one risk in the second run (the others had
    no source, a quote not in the sources, a repeat). Tests: tests/test_research_words.py; 585 pass.

- **Report fixes from the live test, 2026-12-04 (outside the stages; your OK: "Yes, fix them", and "also fix the four
  report-text faults").** One research report a market built on main (36d77f9) in a copy, nothing sent (贵州茅台, 腾讯,
  Apple), and stage 33's test (NVDA, 688795, 00700). What changed:
  - **A method's measured bias comes out of its value** (combine.rows: value x e^-q50 of its group's error, the method's
    own figure kept as `uncorrected`): 腾讯's own P/E showed 532 against its own range 329-511 (its group's median +22%)
    and the target carried that bias, which the range didn't. Bates and Granger combine unbiased estimates. Rule 12:
    no constant is new, the medians are stage 42b's. On the 129 development companies of the bench (same frozen inputs
    as stage 42b's after42b run; held-out not read): no rating changes; the 90 targets kept by both move by a median
    of -2.4% (10th-90th -9.5% to +8.9%); the typical gap to the price CN 0.35 -> 0.33, US 0.19 -> 0.17, HK 0.26 -> 0.28;
    10 lose their target and 2 gain one. 8 of the 10 are HK loss-makers on one measured group whose range was already
    0.684 of the value either side, against a limit of 0.75: unbiased, it is wider than the widest level, so 持有 with
    no target, as 42b rules. Apple's own P/E, its one measured method, corrected for its group's +14% sits under its
    range: 持有 with no target (one family, entry 41(c)).
  - **What the price needs is on the rating's basis**: the price times the market's ratio (rating.build; the street's
    target already was), so Apple at 0.47 no longer "needs" 5 times its revenue; the absolute view keeps its own line.
  - **Words**: EV/Sales left out at a high margin says so (WHY margin_high; it read "营业利润率太低"); the Morningstar
    level is said as the value range's width (价值区间宽, not 不确定性高 beside 置信度高); page 1 says why the rating is
    what it is (compare.rating_why); the football field's labels fit the frame (贵州茅台's DCF range was cut off).
  - **Stage 33's four**: a profit change on a loss is said in words (扭亏为盈, 亏损收窄 / 扩大, 由盈转亏: 688795 read
    -105.2%); the WeChat text has one code line for the reason and the target's make-up, the full basis in the PDF, and
    the disclaimer is never the line cut (00700's lost its risks and disclaimer); the conclusion takes the code's reason
    ({rating_why}); implied growth and implied margin are alternatives (a shared rule and the keys' labels), and an item
    repeating an earlier one in its section is dropped.
  - Tests: tests/test_research_combine.py (the bias, the reasons, page 1's line, the price's needs, the labels) and
    tests/test_research_words.py (a change on a loss, repeats, the conclusion's reason, the disclaimer); 565 pass. Not
    checked: DeepSeek's words with the new rules (no key in the copy), a live WeChat send.

- **Stage 42b: the own history and the profit's growth; financials' types (V7, V9), 2026-12-03.** Nothing changes on
  WeChat until stages 36-42b are merged (the merge question is this stage's last). The rules and reasons: "Rating
  (code)", "Since stage 42b"; the numbers: BACKTEST.md section 42; backtest/fresh.py.
  - **(a) The own P/E** is measured by the fifth of its profit now over the median profit of its own P/E's 60 months
    (rank with its error +0.55/+0.56/+0.66 on development), not by size: the fastest fifth (1.55-1.74 times the price)
    doesn't count anywhere, the slowest not in HK and the US. Chosen from Damodaran's slides (a PEG doesn't neutralize
    growth) and development rows only. NVIDIA, Amazon, Eli Lilly and TSMC lose their only counted method (the US's 50
    largest have no other); Novo Nordisk stays 买入 (its P/E fell with its price, not with growth).
  - **(b) One typing rule** (facts.kind_of for a sheet and its members): the market's own class for banks and insurers
    (SIC, HK's industry type, CN's template or 申万), else Damodaran's. 19 US, 10 HK and 3 CN members change form; of
    the bench's sheets State Street and Itaú (now banks). Ratios move 0.01 or less (US financials 0.87 to 0.91);
    the forms' constants re-measured (CN financials' discounted group now passes; US financials' narrower). Stage 42's
    code reproduces stage 40's and 41's constants exactly, so the changes are the rule's.
  - **(c)** The street's "needs" only where the discounted method counts in the target.
  - **Development bench** (132 companies): CN 买入 2 to 0, 卖出 5 to 4; US one new 买入 (Zoetis); 不评级 20 to 4 (the
    持有 rule below); typical gap 0.35/0.30/0.19 in logs (CN/HK/US; 0.40/0.30/0.18 before).
  - **(d) Fresh check, once** (40 new held-out companies, HK and US; **no A-share sheet could be built**: Eastmoney's
    statements answered 9701 "busy" at four tries, 08:50-13:51): typical gap 0.31 (HK) and 0.24 (US), stage 42's code
    0.22 and 0.28 (no gain in HK, a small one in the US), stage 36's 0.80 and 0.47; 69% and 72% of prices carried a year inside the range; no 买入, 4 卖出; the own P/E rule drops
    Workday's, Martin Marietta's and 中国旺旺's own P/E as designed. Values fall with size (US rank -0.70, -0.86 to
    -0.43; HK -0.44), as with stage 42's code; the members' check on today's snapshot puts the US's 51st-200th 0.12-0.24
    below every method's constant (stage 42 found it for the market family). No method fault new to this check: it is
    stage 42's known limit, now measured twice, and the reports' line on reliability says it.
  - **持有 where nothing is tested** (your decision, 2026-12-03): no measured method or a range too wide gives 持有, low
    confidence, no target, page 1 leading with what the price needs; 不评级 only for what can't be valued. NVIDIA, Amazon,
    Eli Lilly and TSMC are 持有 again, without a target.
  - **The report:** the stage 32 warnings (page 1, the screening cards) are gone; the back page has the measured line
    on reliability (compare.RELIABILITY: coverage by market, the typical gap, the size lean, returns not tested).
  - **Fixed on the way:** an own history on another share count (Credicorp's fiscal years: 15 million shares against
    79 million) made an interim 卖出: a sheet's own multiples now count only where its last month's P/B is within a factor
    of 2 of today's (rating.own_basis; found by the stage review); a first version read the past snapshots' 申万 codes as "other" (浦发银行 and 14 more general in
    the past frames), fixed before the constants; Cboe typed a broker through an inferred industry, found in the fresh
    check, fixed (a sheet passes Damodaran's own class only; among 303 frozen sheets only Cboe changes), not rerun.
  - **Not done / open:** CN's fresh check (rerun `fresh values` for the A-shares when Eastmoney answers; CN's held-out
    evidence is stage 42's); a research report for an A-share fails on such a day (no second source for A-share
    statements: live on main today, not this stage's; both done 2026-12-04, above); GLLD, a Bank of Montreal note, is valued on BMO's accounts
    (an exchange-traded note mapped to its issuer: research's listings); lenders Damodaran files as non-bank (AmEx,
    Synchrony, Ally) stay general; Novo Nordisk is 买入 at 107 against 41 on its own P/E, which fell with the price on
    lower expected growth (a past-growth measure can't see that; no rule from one company); one method alone with an
    "extreme" range still gives a target (中国建材 11.18 against 2.79, 持有), as entry 41(c) rules; a family whose own
    view is 持有 still confirms a 买入 or 卖出 by the side of its gap, as entry 41 wrote (the stage review's note).
  - **Reports read** (offline, BACKTEST section 42): NVO, STT (built live, now a bank: 157 against 166), NVDA (持有, no
    target), JPM, 招商银行, Schwab and six fresh companies; prices, dates and sources right in all.

- **Stage 42: the held-out check (V9), 2026-12-02.** Nothing changes on WeChat: not merged (a method fault went to
  stage 42b; 36-42b merge together). The result: BACKTEST.md section 41; backtest/heldout.py.
  - **Run once** on 62 held-out companies (CN 21, HK 21, US 20) and the held-out years, for stage 36's method (its
    commit on the same frozen inputs; its development run equals values_before.csv on all 160 rows) and stage 41's.
  - **Values:** on the same 49 rated companies the typical gap to the price is 0.46-0.54 in logs before, 0.24-0.25
    after; no 买入, 3 卖出, 10 不评级, 49 持有. The price carried a year falls in the combined range for 79% (CN, 63-95%),
    80% (HK, 60-93%) and 47% (US, 27-67%) of them, against 53/73/71% in-sample: the US's ranges hold fewer than their
    development coverage said, CN's more. The US size tilt is neither confirmed nor ruled out (rank -0.16, -0.56 to +0.28).
  - **Each method against its constants** (the held-out third of each market's members): 42-62% inside the constants'
    middle halves (half expected), but for CN's discounted method (25%, 12 companies). Misses: the discounted method's
    50 largest in CN and HK, the market family's 51st-200th in CN and the US, CN financials' regression, CN's small
    companies' own P/B at later Junes, and five smaller groups (section 41); the groups aren't changed on held-out results.
  - **Past:** no method's 12-month link with returns holds out (the US own P/E and P/B, +0.14 and +0.15 on development,
    are +0.05 and +0.07 with intervals across 0); the combined value can't be tested in the past. Stage 38's two growth
    biases don't hold out (CN below GDP 1.33, US $300m+ below GDP 0.72); its largest tenth is right (0.96-1.03).
  - **Method fault:** the own P/E's error grows with the profit's past growth (development rank +0.49 to +0.55, held
    out +0.40 to +0.62), and the fastest fifth's returns don't make up its gap (median excess -2% to -9%): a calibration
    miss of the stated ranges, stage 42b (a), with the evidence there. Novo Nordisk is a 买入 at
    2.7 times its price on it.
  - **Reading** (21 held-out reports by code and 9 spot checks, offline, no DeepSeek): the own P/E above; banks typed as
    operating companies in their reports (State Street, Itaú) and the members' "Non-bank & Insurance" typed insurers
    (coding faults whose fix needs the measurements again: 42b (b)); the street's "needs" on a DCF of no weight (42b
    (c)). Prices, dates and sources were right in all. 牧原股份 isn't frozen and wasn't built.
  - **Fixed, no method change:** bench.issuers reads the frozen listings, as entry 42 asks (the same 62 companies); the
    bench's held-out filter stopped before valuing anything (pandas); an unrated
    company just above a profit of 0 said no method was measured while its methods showed weights: the reason now
    gives its net margin and its share in the loss group (GFS 2.8%, 69%; NRG, and MT, GEL, 02689 on development).
  - The stage review (Sonnet, once) found the coverage and bias prose too kind (the US's 47% is below its in-sample
    71%; CN's bias interval takes in 0), the before/after gap on different companies, an incomplete list of missing
    groups, the live listings, and the unrated reason's wording for a company that isn't near 0: all fixed here and
    checked against the saved tables. It confirmed both typing faults by running the two functions.
  - Not done: 牧原股份's report; DeepSeek's words (no key here); a test of the unrated reason (it is a sentence, checked
    on GFS's page). The stage 32 warnings stay until 42b.

- **Stage 41: one range, rating and target; the report pages (V7, V8), 2026-12-02.** Nothing changes on WeChat: not
  merged (36-42 merge together after 42). The rules, reasons and sources: "Rating (code)" ("Since stage 41"); the
  measurements and the bench before and after: BACKTEST.md section 40; research/combine.py, backtest/combine.py.
  - **The range:** each method's 12-month value with the middle half of its measured error in its group (and, for the
    type's main discounted method, its scenarios), counted only where its group passes stage 40's limits. Methods are
    weighted by 1/sigma^2, a family (discounted, the market today, the own history) as its best member, and averaged in
    levels. The page shows every method's range and weight, the ones not counted with why.
  - **The rating:** Morningstar's table on the combined value, 买入/卖出 only with the price outside the combined range
    and two or more families on the same side; else 持有 with why and low confidence; 不评级 with no counting method or a
    half-range over 75% of the value. The checks that act stay. Confidence 高/中/低 is new.
  - **The target** is the combined 12-month value: each method's figures a year on (the own history's P/E now on the
    trailing profit and the median of the last 60 months with 36 or more, as measured), never today's price moved a third
    of the way. Removed: the cross-checks' votes, rating.converge, the old quartile bands of the own history and the
    peers, value.applies, judge.judge.
  - **No steps:** a DCF near 0 counts at its value; a P/E's weight tapers with the margin of the profit it reads and
    EV/Sales takes the rest; the loss group and the regression's loss flag move with the net margin; a turning cyclical's
    operating multiples take their weight with its cycle share (`backtest.combine steps`: no rating changes at a profit of 0, against 33 with a 0/1 switch; a median step of 0.1-0.2%).
  - **Measured (development):** the discounted method passes in few groups (in CN only the 50 largest non-financials:
    its weight there is 1% on average); 15 of 132 development companies and 6 spot checks are 不评级 for no measured
    method, 1 for a range too wide; 24 of 33 卖出 and 9 of 12 买入 became 持有, mostly a DCF alone far from the other
    families. The price carried a year falls in the range for 49%, 66% and 65% (CN, HK, US; in-sample). The margin tilt
    is gone in CN and HK; the US's size tilt grew in rank (-0.05 to -0.30).
  - **Faults fixed on the way:** the own P/E put a trailing multiple on next year's profit (NVIDIA 933 against 150) and
    took a 12-month or whole-history median (Palantir 33 months at 390); a first profit-0 taper on the net margin cost
    four companies their forward P/E; near a profit of 0 a method or family of 0.1% weight decided the rating (COVER);
    page 1 said a DCF "counts in the target" at 0 weight; the closest companies' note printed the method's range in
    prices as multiples; the regression's note said it takes no part in the target; the discounted family was called
    a DCF for banks; the 不评级 reasons were in English; an unrated page had no methods and crashed on the street's line;
    facts: a cache from before stage 39 lacked the investment-income line and stopped 601088's build; a bank's checklist
    showed "None 星". The stage review (Sonnet) found that a one-family target with the price outside its range was
    still shown (NVIDIA 554 against 157): now no target where one family alone would buy or sell, 持有, as 41(c) says. COVER and the per-P/E margin were written
    after the bench showed the faults named above; they are structural (where a method was measured, the profit a P/E
    reads), and nothing was set on returns.
  - **Not done:** NVIDIA, Amazon and Eli Lilly rest on their own P/E alone at 1.5-3.8 times their price (NVIDIA and Amazon
    now without a target, 持有; Eli Lilly's 2,093 stands, 持有 on the table); stage 42 checks the own history's error against the profit's growth. The US's 50 largest non-financials have
    neither the DCF nor the closest P/E counting (both biased there), so most of them can get no 买入 or 卖出 in research. The regression isn't
    weighted by sales (entry 40's note). Eastmoney's A-share statements were busy (code 9701) all afternoon, so no CN bank or
    CN cyclical report was built live; Hong Kong's 03968 and 00883 stand in.

- **Stage 40: market-based methods beside the DCF (V7), 2026-12-02.** Nothing changes on WeChat: not merged (36-41
  merge together after 42). The methods, their reasons, sources and groups: "Valuation and target price" ("Since stage 40");
  the measurements, the returns tests and the bench before and after: BACKTEST.md section 39; backtest/relative.py.
  - New: research/relative.py. **(a)** A regression on the accounts across the market, refitted each day without the company's own
    lines, shown with its measured range and why it isn't given otherwise. It has no part in the rating, the range,
    the target or the votes (a test). **(b)** The multiple of the 10 closest companies in business, growth, margin and
    size replaces the industry's, on one basis for both sides (forward, else trailing on both), worth today and rolled a year. value.peer_medians is gone.
    The page gives each figure's basis, the 10 names and their middle half; four new fact keys name theirs. The chart's label column is wider (EV/Sales was cut off).
  - **(a), measured:** the error of a typical non-financial company is 0.40-0.43 in logs today and 0.41-0.50 on past Junes; a financial's 0.14-0.29 and 0.28-0.32.
    It is used only for groups whose error was measured and passes three limits (10 development companies; a median value
    over price from 0.80 to 1.25; a middle half no wider than Morningstar's widest level), today and in the past, by size or loss and by growth. The
    ten largest pass nowhere (3-9 companies measured); the US's and Hong Kong's 11th to 50th, Hong Kong's beyond the 200th and US loss-makers fail; all
    15 growth fifths of non-financials pass. The review's prototype failed at the largest because of its size term. In CN the paper's
    own form is a little more accurate (its large errors are clearly smaller); it isn't used, because it makes the companies beyond the 200th look 0.38 too cheap in logs.
  - **(b), measured:** for P/E the ten closest companies' median is better than the industry's in all three markets (an error of 0.26, 0.30 and 0.31 in the
    US, CN and Hong Kong), and five can't be told apart from ten. EV/Sales of loss-makers is typically 1.6-2.2 times too high or low. Liu, Nissim and Thomas's harmonic mean and our median
    agree once each is read on its own measure.
  - **(c), returns (development companies and years):** the regression's gap to the price doesn't predict 12-month returns (rank correlation -0.01 in the US, +0.03 in CN and +0.05 in HK, every 90% range across 0), so neither method is called a forecast. The forward
    multiples can't be tested (dated forecasts start in 2026). In CN its cheapest third did 6.53% worse over 12 months (0.56% to 14.60%). **The published
    result is reproduced in part.** With Theil-Sen, the US's equal-weighted spread is +0.72% a month (+0.06% to +1.48%) for the paper's 0.68%. With least squares, the US spread by value is -0.87% a month (-1.38% to -0.26%; published +0.23% to +0.55%), and -0.14% (-0.70% to +0.80%) without the 50
    largest companies. CN's -0.46% (up to +0.60%) is below the emerging markets' +1.23%. It was -2.27% to 2020 and +1.05% after, as book over price's was. So the largest companies and the years cheap stocks lost are consistent with the gap, but the ranges are too wide to prove either, and
    what is left in CN isn't explained. Fewer accounts and no small companies can't be tested with our data.
  - The bench: `before40` equals `after39` on all 160 rows. `after40` changes only what follows from (b): types, rates, ratios and absolute
    values are equal. The value changes for 2 of 125 rated development companies: 688126 (its main method is EV/Sales) and 粤电力A, which becomes 不评级 (its DCF and
    EV/Sales are both 0 now). CN's median goes from 0.90 to 0.83 of the price and is 0.83 both times without it. 7 of 125 ratings change (粤电力A, 688126 to 卖出, whose value fell and whose uncertainty narrowed, and 5 cross-check votes). The P/E check falls by 16-23% (median), nearly all of it from one basis: the old one counted
    growth twice. Its control equals `before40` on all 83 checks. The slopes of the rating's value move by 0.02 at most, with and without near-zero values.
  - Spot checks (28): no fair value or rating changes. The check (12 months): NVIDIA 586.67 → 271.24, Novo Nordisk 137.94 → 52.74, 688795 115.77 → 91.34 (EV/Sales), Tencent 753.41 →
    371.77, Alibaba 180.34 → 50.86. Micron has none (a cyclical). The regression: 688795 213.15 (110.17 to 358.52), Novo Nordisk 98.07 (71.21 to 153.80); none for NVIDIA, Tencent, Micron or Alibaba (their groups).
  - Faults found and fixed on the way: total assets from book and the debt ratio (万科 half of them, and a near-zero equity), found by the
    largest gaps between the fact sheets and the daily tables; every measurement was run again, and no group passed or failed differently. The past US frames without a debt ratio.
    Alibaba had no check, because Damodaran classes none of the 11 China-based companies in the US list; a company's own Hong Kong line
    gives its industry now. Delisted A-shares were missing from past frames under the frozen root. Hong Kong's
    total assets are in CNY, not HKD (checked before use). A table heading's bars broke its columns.
  - Choices that came after seeing a result, said so: the three limits' form, after the first tables by group (their levels were already in the project). The comparison of whose
    industries to use, after Novo Nordisk's ten included three tobacco companies, which the US source calls health care: Damodaran's weren't
    clearly better, so nothing changed. Which growth fifths count was kept after it took out most financials.
  - Corrected on the way, told to you then: the source described as Bartram and Grinblatt's 2021 paper was Hou and others' (you were asked
    again), and that 2021 paper has no Hong Kong; "logs are more accurate in nearly every comparison" (not in CN); 30 spot checks (28); the share of prices inside
    the range, first measured across two views (50%, 71% and 48%, for 48%, 54% and 56%).
  - Sources: "Sources for the method". Geertsema and Lu (2023) couldn't be read (Wiley answered 403 and Vlerick's repository dropped the
    connection) and core.ac.uk answered 403; none is tried again. Not read: those listed there.
  - Live checks, 2026-12-02 (no refusal): whole reports without the words for 688795, 00268 and NVO. At one request
    Eastmoney's statements for 688795 were busy (code 9701) and the copy saved on 2026-11-22 was used. Fair value / closest check today / regression today:
    68.23 / 111.24 (EV/Sales 7.8, forward) / 231.84 (119.83 to 389.96), at 301.77; 2.81 / 3.42 (P/E 12.8; 3.52 and 13.2 before the review's fix, which changed three of its ten companies) / 2.34 (1.43 to 3.67), at 7.815; 111.78 / 49.72 (P/E
    14.4) / 92.89 (67.45 to 145.69), at 41.25. Their methods and charts were read as text (688795, NVO) and as images (688795 and NVO), and the facts and street lines
    with their keys filled in (all three).
  - Not checked: DeepSeek's words (no key here); the daily build with the new code; the other pages of the three PDFs; 00268's pages. The live builds came before the Hong Kong line's industry was read and before the review's fixes. The three were rebuilt offline from their saved fact sheets
    with the final code (no network, the same values but for 00268's check above), and their PDFs rendered again.
  - The fresh-context review (one, on Sonnet; not run again) recomputed about 60 figures. All matched but one count, and ERRORS and
    GROWTH are exactly what `groups` gives. It found no fault in the held-out rule, the basis of any figure or the regression's lack of
    effect. Each finding was checked here. **Real and fixed:** forward growth was defined differently for the company and its peers. It rebuilt only
    Novo Nordisk's ten, found no change, and expected little effect; checked on every development sheet, growth was 0.13 apart at the median in Hong Kong (up to 1.13), and the fix moved 31 of the bench's checks and
    a rating (688126). On the way: 11 US sheets had no gross margin that their rows have. "35 of 132" views
    was 32 (rows without views were counted as changed; with the fix it is 35). No test of rating.methods' new arithmetic, of the growth definition, of `fifth` or of `ahead`
    (now tested; the A-shares' total assets had one). An unused constant and import. Nothing stopped a failed regression or missing total assets from
    ending a report: the regression is display only, so it is left out and the page says so, and missing total assets leave only the regression out.
    **Wording it doubted, changed:** "no gap to the price predicts" was too broad (the US's own-history P/E and P/B are above 0 on 3 dates); the CN
    result over 12 months that goes the wrong way; "explain" for the published gap; the survivors in the US's past; the high reading by sales of CN's
    51st to 200th; the page now says that the data source's industries can be wrong. **Left as they are:** Morningstar's bands as limits
    (margins of safety, used here as the project's own measure of a gap large enough to act on); the third number in each ERRORS entry (the median
    bias), which a test holds to the limits; no regression for a company without a rating (entry 41); the page's separate table of its industry's medians, another measure (entry 41's pages).
    Tests: 503 → 534. 25 faults put back in a copy of the code each fail one, and the unchanged copy passes.
  - After the fixes the measurements, the returns tests and the bench were run again on the final code. The regression's
    tables (forms, groups, errors, published and the past test) are identical to the byte, so only (b)'s figures changed, and every quoted one was read
    again from the saved files.
- **Stage 39: discount rates and one set of cash-flow rules (V1, V2), 2026-12-01.** Nothing changes on WeChat: not merged
  (36-41 merge together after 42). The rules, their reasons and sources: "Rating" ("Since stage 39"); the measurements
  and the bench before and after: BACKTEST.md section 38; backtest/rules.py.
  - **The rate** is built from published figures and never solved from prices: the government yield less its default
    spread, Damodaran's current premium (a new reader of his home page, damodaran.premium, your yes of 2026-12-01: 4.62%
    on that day, his five measures 3.55-6.08%) and his country risk. An equity beta of 1 for every company; its debt
    weighs at most the share his most indebted operating industry has and costs at most its equity. Faults fixed: the US
    default spread was counted twice in the absolute view, an unreported interest gave a AAA rating, and a distressed company's
    default risk counted in its debt and again in its failure paths.
  - **One set of rules:** `rating.setup` and `rating.methods` value a researched company and every member of its market.
    market.py builds each member's fact sheet from the daily tables and takes no request; a market takes a minute
    or two, once a day. market.implied, the aggregate's own cash flows and the old absolute view (an industry beta) are
    gone. Financials' book growth follows their economy at any size. Growth for ever is at most the economy's growth
    ahead.
  - **A stock against its market:** its value is divided by its group's value over price (members valued in its form, in
    Hong Kong of its home). The rating reads that, and page 1, the text and the words give both views and say why.
  - New daily inputs: the US filers' statements (the weekly SEC step, the same files), revenue forecasts for the US and
    HK (the same Yahoo requests) and for CN (a new step: Eastmoney's F10 page, a seventh of 1,200 stocks a day, one
    second apart).
  - **Why the rules value the US at half its price (b):** no cash-flow rule takes the value out by itself (each moves
    the US's 100 largest non-financials by at most 11%). An index model gives 0.46 with our growth and returns that fall
    to their cost, as the DCFs do, and 1.12 with analysts' growth and returns that don't. Neither changed: the evidence
    read (Mauboussin and Callahan 2023) fades returns faster than our rule. That gap was explained by steps but for
    0.12. The total is 0.50; CN's non-financials are at 1.13 and HK's mainland ones at 1.97.
  - The bench: `before39` equals `after38` on all 160 rows. Median value over price on development companies (the value
    the rating reads, so "after" is against the market): CN 0.93 → 0.90, HK 1.18 → 0.97, US 0.91 → 1.22; absolute CN
    1.21, HK 1.84, US 0.74. 25 of 125 ratings change and 1 main method. The control of the switch-off runs equals `after39` on
    all 157 sheets. One point on every yield: absolute values -15% to -19%, each market's ratio -14% to -18%, the
    value the rating reads 2% at the median.
  - Spot checks, explained by rule in BACKTEST.md (none set a rule, weight or constant): NVIDIA 185.34 → 267.46 (持有;
    absolute 134.29), Novo Nordisk 85.22 → 110.30 (买入; 55.38), 688795 74.41 → 66.66 (卖出; 75.56), Micron 674.74 → 1,184.95
    (持有 → 买入; 594.94), Tencent 501.31 → 370.07 (买入 → 持有; 727.93).
  - Choices that came after seeing a value, said so: the limit on debt's weight was looked for after China State
    Construction's value (16 times its price; a cost of capital of 2.6%) and before any other use of it; the test that
    chose between two ways of treating debt (Damodaran's industries) was run first, on other data. The thin-group
    fallback changed after HSBC's kind of company was set against mainland banks, the members' sheets were improved
    until their totals came close to the full sheets' (a target that isn't the price), and the debt cost cap was chosen
    before its effect on loss-makers was known.
  - Corrected during the stage: the US moat rate was first thought too high because of survivors. It isn't: the largest
    filers, those since gone included, give the same 0.79-0.80. The first counts of companies with unreported interest (8 of 41)
    and of the debt cost cap (38 of 116) included unscored companies: 5 of 33 and 29 of 98 scored ones. A check of the
    bench read un-upgraded sheets through a relative path (NVIDIA 138.55 for 134.29), so the bench now stops
    unless its data root is the frozen folder spelled in full.
  - Known limits: CN's total is about 13% low (77-93% of the full sheets'), so its stocks look about 15% cheaper against it
    than full sheets would show; the US's and HK's about 4%. The largest US companies' growth (stage 38's) is their
    lowest, from few and partly oil companies: Amazon's revenue falls 2.1% a year for 5 years on its own sheet. With the
    total, the 50 largest US companies are at 0.41-0.45 of their price and the rest at 0.58-0.63, and HK's mainland 10
    largest at 1.55 against 2.64 for the 51st to 200th: one total can't take this out, so larger companies look dearer
    against it. R&D after year 10 is charged twice (1-3% of the US's value): no source for its lives was read. Entry 42
    has all three.
  - Not read, and no choice rests on them: McKinsey's two articles on returns on capital (the first connection dropped
    and the retry was denied by the session's permissions; the second was refused by the fetch tool's domain policy; no mirror was
    tried) and Welch (2022, "Simply Better Market Betas": downloaded with your yes, not needed). Read in full: Levi and
    Welch (2017; but for the end of its references) and Mauboussin and Callahan (2023; but for its last notes); Dessaint, Olivier, Otto and
    Thesmar (2018 working paper): its text, but not its tables or appendix (searched only). Damodaran's pages were read as web pages.
  - Live checks, 2026-12-01 (no refusal; one HKEX connection dropped and was retried): Damodaran's page (4.62%, 3.55-6.08%,
    the yield he set it against 4.96%); Eastmoney's revenue forecasts for 600519 (175.7, 184.5 and 194.1 billion yuan for 2026-28); Yahoo's for
    MSFT (396.0 and 478.5 billion dollars, from fiscal 2027); SEC's statements for KO (11 years). A fact sheet and a rating
    per market: 600519 持有 (fair value 1,653.78, absolute 1,836.93, price 1,481.06; its market 1.11 on 704 members), 00700 持有
    (373.33, 732.45, 349.60; 1.96 on 259), NVIDIA 持有, 暂定 (269.88, 132.91, 152.55; 0.49 on 681: it reported after the
    figures used). Their PDFs were
    built without the words. Read: NVIDIA's text, and its pages 1, 6 and 7 as images; the other two's first page, methods
    and rates; Tencent's message.
  - Not checked: DeepSeek's words (no key here); the daily build's new steps inside a whole run (each step has its own
    test: the premium, CN's forecasts, the saved members).
  - The fresh-context review (one, on Sonnet, stopped by a usage limit and continued) checked about 20 figures against the
    saved files, and they matched but for one: it counted 129 rated development companies where the text has 125, and a
    recount gives 125 (without the spot checks), 25 of them changed. Real and fixed: the street's needs on the absolute basis (above;
    "Rating"), with the page's and the words' labels for what stays absolute; saved members reused by newer rules on
    the same day; an F10 page without its forecast panel taken for a stock without forecasts; and no test of a whole
    build or of a member reporting in another currency. Tests: 499 → 503; six faults put back in a copy of the code
    each fail one. Not a fault: a new F10 row without forecasts replaces the old one (coverage has ended, as in Yahoo's
    table); the January premium has a test. Micron's 买入 with an absolute value below its price is how (d) is meant to work,
    and its page says so. CN's and HK's mainland financials at 2.32 and 3.03 times their price: each cash-flow rule moves
    them by at most 2%, so none explains it, and this stage can't tell our rate and returns on book from the market's
    doubts about them. The ratio takes it out of every financial alike; entry 42 now asks for it when a bank is read.
  - After the fixes the three live companies were built again offline (values, ranges and targets the same to 6 decimals),
    and their pages and the street's lines were read again. The bench was
    run again on the final code: it equals `after39` on all 160 rows and every column but the run time, so no quoted
    figure changed.
- **Stage 38: one growth model for every company (V3, V4), 2026-12-01.** Nothing changes on WeChat: not merged (36-41
  merge together after 42). The model, its reasons, sources and limits: "Forecast" ("Since stage 38"); the measurements
  and the bench before and after: BACKTEST.md section 37; backtest/growth.py.
  - New: research/growth.py (the history, the weights, the limits), fetch/gdp.py (the World Bank's GDP, monthly; the
    IMF's growth ahead in config.toml, updated by hand each April and October). comparables.py values every type with
    a DCF over the paths and gives the median and the part of the mean from the top 10%. The three operating names
    (ordinary, fast grower, loss-making) only describe the company. The page says how many companies, how few for the
    largest, the limits, the median and what the history lacks. PEG is gone (the same consensus as the forward P/E, and
    it made the cross-checks change at 20%).
  - The bench: `before38` equals `after37` on all 160 rows. Median value over price on development companies: CN 1.08 →
    0.93, HK 1.07 → 1.18, US 1.11 → 0.91 (its growth ahead is 4.1% a year, not the last five years' 7.6%). 31 of 125
    ratings change, 5 of them with a value move under 10% (the one rule for the range), and 9 main methods. The
    control run equals `after38` on all 157 valued rows; stage 37's growth rules in the new code give `before38` within
    0.5% for 129 of 152 values.
  - No step: from 19% to 21% past growth, none of the bench's 132 companies' values moves at all (before, by a median of
    0.05-0.18). Moving the growth where the paths start, which sets them now, changes values by 0.9% (median) from 17%
    to 19%, 0.8% from 19% to 21% and 0.7% from 21% to 23%. The limits do step with size, by at most 0.5% of the value
    for a one-point change in revenue at the largest. A cyclical's cross-checks step at 25% (entry 41).
  - Spot checks: NVIDIA 432.05 → 185.34 (买入 → 持有): mostly the companies it is compared with (3.92 times revenue
    over the last 9 years with the bands, 1.95 by distance), then the growth ahead, the size limit and the limits. Novo
    Nordisk 144.60 → 85.22: its forecast, not its past three years, sets its growth. 688795 73.86 → 74.41. Micron
    752.78 → 674.74. Each is explained by rule in BACKTEST.md.
  - Found on the way: financials, HK's RMB counters and second share classes, and a filer 1,000 times too large in the
    old history (all fixed; "Forecast"). The IMF's full dataset answered 401 and its DataMapper 403 (after earlier
    calls had worked), so neither is called.
  - Corrected before the review: the first measurements, on the history before its faults were fixed, had the weights better than the
    bands in the US and the mean within 6% of what happened in CN. On the fixed history the weights predict no
    better than the bands overall, and CN's mean is 0.84 (0.70-1.00). The case for the weights is that nothing steps. Three
    choices came after seeing a value and are said so in "Forecast" and BACKTEST.md: the 20-25% range (Micron), the
    bear and bull's inputs (Tencent), and a rule for near-zero DCFs that was tried and taken out.
  - The fresh-context review (one, on Sonnet) found, all checked here and fixed: steps that the first report, with only
    a median and a 90th percentile, hid (8 dividend payers changed their main method at 20% growth, PG&E -83%; a past
    loss year counted from 20% to 25% growth, up to 208% of a value between 19% and 21%); only 9 of the 10 nearest
    companies counted; a company's growth was set against the average GDP growth ahead instead of its year's (the US: 4.1% against
    6.0% in 2026); a revenue that can't be converted raised an error; no GDP table on the first report after the merge
    stopped it (it is fetched then); a misleading message when the World Bank's figures and the Outlook don't meet;
    docstrings on the old rule. The past-loss rule was removed on a new test (backtest/growth.py `losses`), not
    softened. One found here on the way: the measurements read the live listings (a live build refreshes them), so the US
    sample changed from 736 to 753 companies; they read the frozen ones now. Left as they are and written as limits: the
    limits' steps with size, HK's survivors (entry 42), the GDP of the table's currency, filers whose number changed
    (a map of SEC's former numbers would mend it), and the cyclical's range without evidence. The review also says
    UNITS rests on two filers: a filer without a profit or equity figure isn't tested.
  - Known limits: the mean is 17% too high for US companies of $300m or more growing below GDP (not fitted); the size
    limit doesn't predict better; the share of world output is Walmart's 0.67%, stricter than the record if General
    Motors' 1965 share (about 1.04%, second-hand, not used) is right (it matters to Amazon by at most 3%); a forecast is compared with a
    realized growth rate.
  - Notes for later stages: entry 39 (the aggregate's growth rule and the growth ahead beside the yield), 40 (PEG is
    out; the cross-checks step at a profit of 0), 41 (near-zero DCFs now stay the main method, with the companies) and
    42 (the choices, the two biases to check, the Outlook).
  - Not read: Damodaran's chapter 33 and Pástor and Veronesi (2003): neither opens without a download, and the choice of the
    mean rests on arithmetic and the measurement. Opening the first in the browser brought up a save dialog, and nothing was
    saved. Seen second-hand only, and no choice rests on them: Mauboussin's largest companies, Lovallo's abstract, and
    General Motors' share. Theising, Wied and Ziggel (2022) were read in HTML (sections 1-6, not the tables).
  - Checked live in the worktree on 2026-12-01: facts.build for 600519, 00700 and NVIDIA, before the review's fixes; no
    403 or 501. With them, rating.build on those fact sheets without network: 1,979.16, 500.97 and 185.33 (at 151.05),
    within 0.1% of the frozen ones. The page's HTML was rendered for the three (read before the fixes).
  - Not checked: DeepSeek's words (no key here); a full PDF; gdp.update inside a full report build (its World Bank
    request was run on its own); the World Bank after its next update.
- **Stage 37: forecast inputs: fresh forecasts and margins (V5, V6; PHM), 2026-11-30.** Nothing changes on WeChat: not
  merged (36-41 merge together after 42). The rules, reasons and sources: "Forecast" (single-stock research); the
  measurements and the bench before and after: BACKTEST.md section 36; backtest/inputs.py.
  - New: research/forecasts.py (the consensus functions moved out of value.py; freshness, the rest-of-year check, the
    windows), research/peers.py, fetch/rd.py (R&D shares, weekly in each market's build), fade.margin_fade and kept
    (stage 14's and 26's margin rates are gone), facts.progress, results_day and with_profit. The report says how many
    brokers are fresh, that a source has no dates, that a forecast may be old or on another basis, how a year was
    split, the closest companies' number and quartiles, and how big and how old a margin gap is; its forecast table
    shows the revenue the value reads (Eastmoney's, where it showed Yahoo's).
  - The bench: `inputs37` added the dated brokers, the reported part of the year and the R&D tables once beside the
    frozen sheets, and PHM's sheet was built again. `before37` equals stage 36's `before` on all 160 rows. Median value
    over price on development companies: CN 1.04 → 1.08, HK 1.14 → 1.07, US 1.11 → 1.08. Each change was switched off
    alone to find its effect (the control equals `after37` exactly): (c) moves the most, the young only (loss-makers'
    medians: CN 0.48 → 0.20, HK 0.61 → 0.45, US 1.48 → 0.69), (d) takes ordinary companies down 1-7% on average, (a)
    moves a few a lot, (b) 1-2%. 15 of 128 ratings change. Not aimed at the price: more companies are under a
    third of it (CN 0.15 → 0.26, HK 0.10 → 0.15, US 0.09 → 0.13).
  - Found and fixed on the way, before the review: a range over a mean near zero (688795: -16 to 7 times); the
    rest-of-year check run on one measure when its bounds need both (Novo Nordisk marked wrongly); profit with one
    pattern this year and revenue's later (中国神华 to 卖出, Iron Mountain's growth 17% for 11%); companies Damodaran
    doesn't classify sent to the whole market's 10.7% margin (Canadian National, Honda). The loss-makers' lower values
    were tested, not changed: on past loss-makers that recovered (CN, 1,388 cases, five years on), today's gross margin
    errs by 5.9 points on average against 6.8 for the industry's median, which is 3.3 too high; HK doesn't settle it,
    the US can't be tested.
  - The fresh-context review (one, on Sonnet) found, all checked here and fixed: an unknown R&D counted as 0 (Lilly,
    Pfizer, Adobe and others read under other SEC tags, Tencent without the line; the peer test was run again on 450
    companies, 5.9 points against 9.0, the same choice); the 21 sampled 20-F filers' SEC data fetched again on every
    build; a year ending in a month's first week (Trimble's current-year forecast dropped out; Jacobs' and Micron's a
    month off); the margin-gap history in net margins, looked up with operating ones (now after tax); the forecast
    table showing a rejected revenue; the implied return's move not reported (US +0.11 to +0.12 points, CN's
    financials -0.04); and "development companies only", which isn't true of the margin-gap rates (entry 42 has a
    note). Checking them showed that BACKTEST.md's peer table was empty (a failed command whose error was hidden):
    regenerated, every table checked for rows. Left as they are: margin_fade without any history (the tables always
    have some), and the peer pool cached by day (research runs are short).
  - Spot checks valued on the frozen inputs: 688795 68.34 → 73.86, NVIDIA 562.10 → 432.05, Novo Nordisk 148.59 →
    144.60, PHM no value → 158.73 (持有), each explained by rule in BACKTEST.md. One rating changes: 君实生物 A (held),
    持有 → 卖出, by (c)'s narrower margin range. 688795's fresh EPS stands beside an older revenue average (no free
    source has revenue by broker), so its second year's margin is overstated. PHM counts as young (4 years of operating
    margins) and 7 of its 10 closest companies aren't homebuilders.
  - Notes for later stages: entry 41 (万科 H's value flips between about 0 and 12 as its DCF crosses 0) and entry 42
    (above, and PHM's first sheet for the "before").
  - Not read: O'Brien (1988), seen second-hand only, and FactSet's rule, not found; no choice rests on either. I/B/E/S's
    rule was read (its experts' answers on WRDS). Fama and French (2000) wasn't read again.
  - Checked live in the worktree on 2026-11-30 (facts.build and rating.build, not the report): 688795, 比亚迪 H (its A
    line's brokers: 16 of 23 fresh), 腾讯 (Yahoo, undated), TSMC (20-F) and NVIDIA; their values are within 0.1% of the
    frozen ones, and TSMC's second build fetched nothing (1 s against 74 s). No 403 or 501; some connections dropped and were retried
    (比亚迪 H took 570 s, mostly retries).
  - Not checked: DeepSeek's words (no key here); a full PDF (the page's HTML was rendered for 688795, NVIDIA and PHM
    and read); the weekly R&D step inside a full daily build (each market's table was fetched by its own function, and
    a failed step doesn't stop the build).

- **Stage 36: a test bench for valuations (V9), 2026-11-30.** No valuation method changed; WeChat is unchanged (stages
  36-41 merge with 42).
  - backtest/bench.py (BACKTEST.md section 35): 60 scored companies a market (12 loss-makers, 12 fast growers, 36
    others, at equal steps through sector and size, with sampling weights), 10 unscored and the 28 in data/research as
    spot checks; held out by a hash of the code (a third), and every outcome after 2023-06-30. 231 of 234 fact sheets
    built once (3 failed, kept in the count with reasons), with the A+H issuers' 32 other lines, and frozen with the
    shared inputs in data/backtest/bench/frozen/ (~65 MB);
    `values` reads them through `STOCKREPORT_DATA` (stockreport/config.py, the only app change) with the network
    blocked, in about 2 minutes, so stages 37-41 measure on the same inputs.
  - The past: dated forecasts don't exist before 2026, Damodaran's tables are only the latest and the past snapshots
    have no dividends, so only the own-history and peer multiples (and E/P, B/P, S/P) are tested, at yearly June dates.
    Development years: most show no link with later sector-relative returns; P/E and P/B against own history in the US
    (rank correlation +0.14 and +0.15) and E/P in CN (+0.06) have intervals above zero, on 3 and 4 dates: suggestive,
    not established.
  - Before (development companies): a 1-point higher yield moves the rating's value by −1% to −2% (median: the
    implied rate re-solves); crossing 20% growth flips 53-79% of types and moves the value by −34% to +179% (US,
    10th-90th); the margin's quartiles move it ±19-42%, the analysts' EPS range 1-4%; methods disagree by 1.73-2.16
    times at the median.
  - Found: PHM's research report fails (no operating income; added to entry 37 as (e)). Entry 42 names the
    `--heldout` commands. Held-out results were not computed.
  - The split is by listed line, so an A+H issuer can have a line on each side; stage 42 leaves out of the held-out set
    any company with a line in development (`bench.held_company`).
  - Tests: tests/test_bench.py (the split, the company rule, the dates, the interval).
  - The stage review (Sonnet, once) found: other A+H lines valued from the company's own sheet, the split by line,
    spot checks in the tables, failed fact sheets out of the count, an overstated past result, and fragile hooks; all
    fixed here, the values rerun.

- **Stage 35: a shorter plan (D9), 2026-11-30.** Text moved, nothing judged; no code behaviour changed.
  - Moved word for word: the Status entries before stage 32 (2,278 lines) to docs/archive/STATUS-2026-11.md, and the
    entries of stages 1-30 with the introductions and tables of stages 23-28 and 29-30 (385 lines) to
    docs/archive/STAGES-1-30.md, each under a short header. Here: a short Status (what is live, where the earlier entries
    are) and one line per stage 1-30 in "Stages". The method, data-source and storage sections are unchanged. PLAN.md
    went from 5,571 lines (632 KB) to 2,962 (341 KB).
  - Pointers: the ten "see Status" references in the method sections, and the references to old stages or Status in
    backtest/dead.py, backtest/published.py, track.py, tests/test_issuance.py, config.toml, the launchd plist's comment
    and BACKTEST.md now name the archive file; AGENTS.md, README.md and the stage reviewer say where the archive is.
    The dated reviews in docs/reviews/ are left as written: their "PLAN.md Status" and "Stages" now reach the archive
    through this Status and the one-line list.
  - Checked: a one-off script (not committed) showed both removed blocks are in the archive files verbatim and in
    order, and the only lines changed in place are the ten pointers; pytest passes. No stage review (entry 35).

## Why this plan
- **What went wrong.** Thirteen phases and two stages built engines that no successful stock-ranking product builds (a
  fair value per stock, an earnings forecast, an implied return), and judged them on ship bars I proposed that no
  realistic edge could pass: a 10-name list beating 90% of random lists over about 8 years needs an edge of 4-5% a year
  over random picks (a track record's t-statistic is about its information ratio × √years). Signals were also chosen on
  our own 8 years: CN's score took the price trend, which 20 years of A-share research says doesn't pay, and it reversed
  in 2024-26. So nothing shipped.
- **What others do.** Stockopedia's StockRanks, Seeking Alpha's quant grades, Alpha Architect's and Greenblatt's
  published rules and AAII's real-money portfolios rank stocks on a few published factor families and hold a diversified
  list. None forecasts a value for each stock. Their evidence is decades of research in many countries (most published
  factors replicate across 93 countries: Jensen-Kelly-Pedersen 2023) plus a live record, not one backtest.
- **This plan borrows a complete method.** Stockopedia's ranking (quality, value and momentum, equal weights) and its
  NAPS holding rule (hold a year, then repeat), with each market's ingredients taken from published research on that
  market. Stage 3's redo added the ingredients of the other recipes named at the start (Seeking Alpha's growth grade,
  Alpha Architect's Quantitative Value, Greenblatt's Magic Formula, the dividend-low-volatility indexes) and replaced
  NAPS's 2 names per sector with places by each sector's share of the market ("Lists").

## Goal
- On the WeChat keyword (股票报告 / 股票简报 / stock report / stock brief), within 30 s, two messages (a text summary and
  a PDF), in Chinese. Per market (CN → US → HK), three ratings, each a list of the top candidates, rated as a
  sell-side analyst rates stocks, without anyone's portfolio (stage 5, your words of 2026-11-02):
  - **买入 (Buy, expected to go up, beating the market):** 10 names (stage 51; 20 at equal amounts with sector places
    before it), each rated 买入 by its research report with an investment case, 护城河，价格合理 (a durable business at
    a fair price) or 低估修复 (a mispriced company with a credible recovery), in the ranking's order; no amounts
    ("Lists", Buys);
  - **持有 (Hold, expected to be stable):** 10 names;
  - **卖出 (Sell, expected to go down, lagging the market):** 10 names (since stage 51 the
    bottom of the one ranking, expected to lag as a broker's Underweight is; the 预期 line says whether our history has
    shown it);
  - **预期 (what to expect):** how each rating did in our history and what published research says.
- **Moderate.** The aim is to beat the market's index fund over the year you hold the names, at about the market's level
  of risk. Not a defensive tilt (low volatility, dividends) and not an aggressive one (small caps, a few concentrated
  bets, chasing the hottest stocks). Stage 3's redo uses dividend yield and low volatility as two of the score's 21
  ingredients (each about a twenty-fourth of the score), not as the strategy. Since stage 51 the Buy list is ten names
  without sector places, so its risk is checked on the history against the fund's (volatility and the worst year,
  with and without a limit per sector), and a limit is set only where the list strays well past the market's risk.
- **Honest expectations.** Published factor portfolios have beaten their index by a few percent a year on average, have
  lost to it in roughly 4 years out of 10 (AAII's real-money portfolio: beat the index in 55% of rolling years), and
  their edge shrank after publication (McLean-Pontiff: about −58%). No list is a guarantee; the report says so.
- **Single-stock research** (adopted 2026-11-08; "Single-stock research"): on any other message, a router reads
  it, and for a company in CN, the US or HK a sell-side research report comes back: an acknowledgement, the text, the
  PDF, with a rating against the same index fund over the same 12 months, so it can be set beside the screening's.

## The method

### Universe
- Scored: the 800 largest after the filters (liquidity floors as built; HK has fewer that pass them). Buys: the whole
  scored universe (stage 3's redo; "Lists"), not an index's members, without small caps: the CN and US 800 are large
  and mid caps (about the CSI 300 + 500 and the S&P 500 + 400: down to CNY 20bn and $12bn on 2026-11-01), while HK's
  ~390 reach down to HK$3bn, so HK's buys leave out Hang Seng's SmallCap band ("Lists"). Hold and Sell: the largest 400.
- Out only on facts: figures that fail the cross-checks, ST / *ST, suspended, under 12 months of prices, and (from stage
  2) a hard red flag. Everything else is left to the score, so a troubled company ranks low rather than vanishing.

### The score: three families, equal weights
Each component is a percentile among the stock's peers on the date, point-in-time; a family is the percentile rank among
the peers of the mean of its components' percentiles (a missing component counts at the middle, 0.5: stage 16, below);
the score is the mean of the three families. Ranking each family before combining is Stockopedia's way and makes the
weights equal in effect: a plain mean of percentiles spreads much less than one percentile, which let one-component
momentum drive the score (fixed in stage 1 after the stage review).
- **Peers (stage 3):** the stock's sector, financials apart from the rest (their components differ: no S/P, cash
  backing or debt, which made a bank's one or two components outrank everyone's three-component means in stage 1). Why
  within sectors: Seeking Alpha grades every factor against the stock's sector, MSCI's Diversified Multiple-Factor
  indexes score value and quality relative to the sector, and Asness, Porter and Stevens (2000) find industry-relative
  value and momentum predict returns better than the raw figures. A sector with fewer than 10 scored stocks is too
  small for fifths: its stocks are ranked against the whole market of their kind (financials or the rest). Sectors: CN
  申万 level 1, US Damodaran's sector (stage 50: his classification, an ADR by its home line's name, else the majority
  of the classified names sharing its SEC SIC code; universe.us_sector), HK Eastmoney's first-level industry type. Stage
  50's peer test (Bhojraj, Lee and Oler 2003: the share of the cross-section the groups explain) chose Damodaran's over
  Nasdaq's sectors, which filed Altria, BAT and Philip Morris under Health Care and Ciena and Cheniere under Utilities,
  and over SIC's (Fama and French's twelve); 申万 and HK's sectors passed it (BACKTEST.md section 50).
- **A cyclical's normal year (stage 50, finding S3):** for a company typed cyclical (cycle.flags, one test in the
  daily build and the history, on the annual history known that day: research's test, value.kind_of, a commodity
  sector or an economy-driven cyclical industry whose margin over its last 10 years, at least 5, fell below half its
  median; profit to shareholders over revenue, as CN's and HK's history keeps no yearly operating profit; research's
  downturn test, trough branch and the other types' precedence left out, so a research report's type can differ: on
  2026-12-08 79 US, 158 CN and 33 HK listings typed, of which 69, 114 and 27 research types cyclical too), the
  trailing E/P, forward E/P and EBIT/EV percentiles are its normal year's E/P's (ep8), so a peak year isn't read as
  cheap three times nor a trough as dear (signals.normal_year). The value family keeps every company's weights (four of
  seven measures read profit); EBIT/EV reads ep8 because the history has no normal EBIT in CN and HK. The card then
  words the normal year only. Where ep8 is missing (under 5 years), the trailing profit stands.

| Family | CN | HK | US |
|---|---|---|---|
| 价值 Value | E/P on 扣非 TTM, forward E/P, B/P, S/P, EBIT/EV, dividend yield, E/P on the normal 扣非 profit (5-8-year average ROA × today's assets) | E/P, forward E/P, B/P, S/P, EBIT/EV, dividend yield, E/P on the normal profit (5-8-year average ROA × today's assets) | the same as HK |
| 质量 Quality | ROE, cash backing, 8-year ROA, low volatility, net share issuance (stage 30) | the same as CN | gross profit ÷ assets, cash backing, 8-year ROA, low volatility, net share issuance (stage 30) |
| 动量 Momentum | earnings momentum (SUE), profit growth, revenue growth, revisions | 12-1-month price return, profit growth, revenue growth, revisions | the same as HK |

- **Why three families (stage 16, 2026-11-13).** Stage 3's redo added a fourth, growth (revenue growth, profit growth,
  5-year profit growth over assets), as Seeking Alpha's fifth grade, beside Stockopedia's three. The method review of
  2026-11-13 (docs/reviews/REVIEW-2026-11-13.md, finding S1) found the Buy list was in practice an earnings-rebound list: the
  buys' median year-on-year profit growth was CN +63% (the scored market's +9%), US +94% (+18%); growth was the buys'
  highest family and value their lowest. One earnings spike lifted three families: E/P, forward E/P and EBIT/EV in
  value; profit growth; and SUE, the revisions and the price in momentum. Growth and momentum moved together (family
  rank correlation on 2026-11-13: CN 0.54, US 0.24, HK 0.26; in CN the SUE and profit growth are nearly one number) and
  value against growth (US −0.23, HK −0.21), so with equal weights the same news held about half the vote. Each growth
  measure now goes where the published recipe that measures it puts it, and the weights stay equal (a third each):
  - **Profit growth into momentum.** A one-year change against the same period a year earlier is earnings momentum:
    the SUE's numerator, which Chan, Jegadeesh and Lakonishok (1996) rank beside price momentum and revisions, as
    Stockopedia's MomentumRank mixes price and earnings momentum.
  - **Revenue growth into momentum**, judged on its evidence. Its support is for the one-year change as news:
    Jegadeesh and Livnat (FAJ 2006) find the drift after an earnings surprise stronger when revenue moves the same way,
    revenue-backed earnings changes being the persistent kind, and Ertimur, Livnat and Martikainen (RAST 2003) find
    prices react more to revenue surprises than to expense surprises. Growth over several years predicts lower returns
    (Lakonishok, Shleifer and Vishny 1994), so it stays one year. Beside profit growth it weighs a rebound's kind: a
    profit rebound on flat revenue (a cost cut, a trough year left behind) lifts one of the two. The published form is
    the standardized quarterly surprise; ours is the year-to-date (CN, HK) or trailing-12-month (US) change, ranked
    within the sector: close to it, not the same.
  - **5-year profit growth over assets into quality**: quality-minus-junk's growth leg (Asness, Frazzini and Pedersen:
    quality is profitability, growth, safety and payout; growth the 5-year change in profitability), which is what the
    measure was built as. Stage 30 took it out of quality (below, "Quality").
  - Before and after on the 2026-11-13 snapshots (docs/archive/STATUS-2026-11.md, stage 16): the three families' rank correlations are at most
    0.34 in size (CN value-quality; value-momentum CN −0.08, US −0.25, HK −0.24); the buys' median profit growth CN +50%
    (the market +9%), US +79% (+18%), HK +13% (+9%): still above the market, as momentum is a third of the score and
    rewards it, no longer twice.
- **Value:** a composite of six ratios, so no single ratio decides: Stockopedia's ValueRank is an equal blend of P/B,
  P/E, P/S, P/FCF, EBIT/EV and dividend yield (free cash flow isn't in the free CN and HK tables). E/P is CN's strongest
  value measure (Liu-Stambaugh-Yuan 2019). B/P only where book > 0 (negative book from buybacks is undefined, not cheap
  or dear). S/P not for banks, insurers and brokers.
  - **EBIT/EV** (stage 3's redo): trailing operating profit before interest and tax over market value + debt +
    minorities + preferred stock − cash (stage 24: the claims ahead of common holders, at carrying value: Yahoo's
    PreferredStockEquity, and in China and Hong Kong its OtherEquityInterest, the 其他权益工具 that holds the preferred
    shares and the perpetual bonds and capital securities booked as equity, so the larger of the two lines; book value
    and earnings per share already took them out; see docs/archive/STATUS-2026-11.md, stage 24). Greenblatt's Magic Formula and Gray and Carlisle's Quantitative Value rank on it (they found it
    the best single value measure in US data 1964-2011, as did Loughran and Wellman 2011), and it is in ValueRank
    because it counts the debt E/P ignores (an operating company's: on 2026-11-01 GM's P/E was ~7 and its EV/EBIT ~33
    with GM Financial's $129bn of debt, a lender's debt whose income EBIT already holds, an open fault since stage
    50). From Yahoo's fundamentals timeseries in all three markets (trailing EBIT, the latest total debt,
    cash with short-term investments, minorities, in the reporting currency, turned into the quote currency). Yahoo
    lists no debt or minorities line where there is none, so a missing one counts as 0 (stage 6 checked: on 2026-11-07
    the scored names without a debt line were Arista, Franco-Nevada, Intuitive Surgical, Monster, Nextracker, United
    Therapeutics, 同花顺, 大全能源 and three more A-shares, all debt-free; Apple, Microsoft, Alphabet, NVIDIA and Meta have
    no minorities line); a missing cash line means the balance sheet wasn't read (every company holds cash; HK 02583's
    record had no cash, debt or liabilities) and, like a missing EBIT, leaves EBIT/EV out. Not in the financial sector
    (stage 50, finding S4; universe.fin_sector: the score's financials, and in the US SEC's SIC 6000-6499, the asset
    managers and insurance brokers too): their consolidated cash and debt are largely clients', policyholders' or their
    funds' (Ameriprise's EV was 8% of its market value, Apollo's and Equitable's negative, Franklin's and Invesco's twice
    it), and Greenblatt, Gray and Carlisle and Loughran and Wellman leave financial firms out. A captive finance arm's
    debt (GM, Ford, CNH) still counts: no free tagged figure separates it (Open, stage 50). Pre-tax, as the sources rank
    it: stage 50 found EBIT × (1 − the company's normal tax rate) ranked no better within sectors in the US history.
    Coverage: see docs/archive/STATUS-2026-11.md.
    - **US EBIT is the SEC's operating income (stage 17c; the lists check of 2026-11-15, F3).** Yahoo's EBIT is pretax
      profit plus interest, so every item below operating income sits in it: Lumentum's $7.8bn non-cash loss on
      retiring convertible notes made a GAAP operating margin of +17% read as EBIT 为负, and Carvana's EV/EBIT read
      409. The measure the sources rank on is operating earnings: Greenblatt's EBIT and Gray and Carlisle's are
      operating income, Novy-Marx (2013) moves up the income statement because the lines further down are polluted,
      and Rouen, So and Wang (JFE 2021) find non-core items transitory and mispriced. So US filers' EBIT is their
      trailing-12-month OperatingIncomeLoss from the same companyfacts files and periods as their other figures
      (fetch/sec.py, DURATION "op"; the TTM rule of "Data sources", US), Yahoo's only where the SEC tag is missing for
      the latest period (filers without an operating-income line, foreign filers, Yahoo's gap companies). The research
      module has read US EBIT this way since stage 10's Amazon check. Debt, cash and minorities stay Yahoo's.
    - **CN and HK EBIT from Eastmoney's statements (stage 28; the method review of 2026-11-23, F7).** For the same
      reason: Yahoo's CN and HK EBIT is pretax profit plus interest, so investment gains, fair-value changes and other
      items below operating profit were in EBIT/EV (中国中冶's FY2025 18.2bn gain on an asset sale read as EBIT 6.8bn
      where its operating profit without it was a 15.6bn loss). The trailing-12-month EBIT is now research/sheet.ebit's,
      the research report's operating profit: CN 营业利润 less 投资收益, 公允价值变动收益 and interest income (财务费用's,
      and a finance subsidiary's inside revenue) plus 财务费用's interest expense; HK pretax profit plus 融资成本 less
      利息收入 and the shares of associates' and joint ventures' profit (HK's statements give fair-value changes no line
      of their own). From market-wide Eastmoney tables, one row per company and report ("Data sources"), summed like
      revenue (universe.statement_ebit), used where its latest report is at most a half year (185 days) older than the
      report of the stock's other figures: Eastmoney fills its HK statements and main indicators on different days (on
      2026-11-28 中国石油's Q3 had indicators and no statement yet, 小米's the reverse). Yahoo's only where the statement
      lacks it. Coverage on 2026-11-28: CN 714 of 714 non-financial scored names, HK 347 of 349 (EBIT/EV itself still
      needs Yahoo's cash line: CN 713, HK 341).
  - **Dividend yield** (stage 3's redo): cash dividends with ex-dates in the last 365 days over the price (0 for a
    non-payer). In ValueRank, and the first sort of 中证红利低波 (50 high-yield, low-volatility A-shares, yield-weighted)
    and 恒生港股通红利低波 (HK, net-yield-weighted): a cash yield is hard to fake, which matters most in CN and HK.
  - **E/P on the average profit** (stage 16; ep8): the average yearly profit of the last 8 fiscal years public by the
    date, at least 5 (the 8-year ROA's years), over today's market value. Graham and Dodd's price over the average
    earnings of a period of years (Security Analysis: five to ten years, so one year's peak or trough isn't the
    yardstick), Gray and Carlisle's normalized earnings (Quantitative Value, 2012), and Anderson and Brooks (JBFA 2006:
    in UK stocks since 1975, earnings averaged over the previous 8 years nearly doubled the one-year P/E's value-glamour
    spread). In US data Gray and Vogel (JPM 2012) found 2-8-year averages added little to one-year ratios, so it is
    here for the review's reason (finding S1), not for a larger premium: a peak year alone no longer reads as cheap. On
    2026-11-13 Micron's trailing P/E was 10.6 and 64.5 on its average profit, 宁德时代's 14.1 and 43.9; a trough reads
    the other way (五粮液 23.9 and 13.2, Alibaba 20.8 and 14.6). One component of seven, as each is.
    - The profit is the 8-year ROA's: CN 扣非, US profit to common shareholders, HK profit to shareholders, each year
      in the quote currency at the date's rate (the live build at today's Yahoo rates, as the universe converts its
      trailing figures; the history run at the month's). Total amounts over today's market value, as the trailing E/P:
      a company whose share count grew or shrank much over the years compares older profit with today's shares (a
      per-share history needs split and bonus-share restatement in every market). Not adjusted for inflation
      (Graham's form, not Shiller's). Coverage on 2026-11-13: CN 100%, US 96%, HK 95%.
    - **Scaled to today's company (stage 28; F7).** The average of the amounts set a smaller company's profit against
      today's market value: a company that doubled its assets by issuing shares, at a steady return, read twice as
      dear as it is. The normal year's profit is now Damodaran's scaled average (Investment Valuation, ch. 22, the
      normalized earnings the research report's cyclicals already use): the 8-year average ROA (the quality family's
      8-year ROA, each year clipped to −50%..150%) × the latest fiscal year's total assets, in the quote currency at
      the date's rate (signals.long_run's norm8), over today's market value. The same years, minimum (5) and stale
      rule; the latest annual report's assets, not the latest quarter's, so the live build and the history run read
      the same table. Graham's normal year is kept, its size is today's. A loss-making average still reads
      多年平均亏损. Coverage on 2026-11-28: CN 794 of 795, US 752 of 789 (761 before: 8 names with under 5 years of
      assets, as their 8-year ROA, and SEI's latest year without assets), HK 371 of 392. Against the average of the
      amounts the normal profit is a median 1.40 times higher in CN, 1.21 in the US and 1.27 in HK (assets grew); the
      percentile's rank correlation with the old one 0.93-0.96.
- **Quality (stage 30, 2026-11-29: five ingredients with a published premium):** profitability (Novy-Marx 2013;
  Asness-Frazzini-Pedersen's quality-minus-junk, which holds in 23 of 24 countries), cash backing = −(net profit −
  operating cash flow) ÷ total assets in the US and ÷ revenue in CN and HK (Sloan 1996), the 8-year ROA, low volatility
  and net share issuance, in every market.
  - **Cash backing's scale (stage 44, 2026-12-05):** Sloan (1996) scales accruals by average total assets, Hribar and
    Collins (2002) their cash-flow form the same way, and AQR's QMJ by total assets; the revenue scale used until stage
    44 had no source. A fault in the build, fixed where the flows allow it (signals.CASH_SCALE): the US's are trailing
    12 months, so the US takes total assets. CN's and HK's are year to date, and peers often stand on different lengths
    (on 28 of 93 CN month ends under 90% of the names share one, as few as 52% in a reporting season; in HK half the
    month ends, typically 64%): revenue over the same months cancels the length, assets would rank a 9-month flow
    against a 12-month one, so they keep revenue (open: their trailing flows). The change was prompted by a result (the
    US rank correlation −0.03, t −3.1) and rests on the source's scale alone; over assets it is 0.00 (t −0.2), on both
    halves (BACKTEST.md section 44). The US card reads 差额占总资产.
  - **Why these five (stage 30; the evidence review of 2026-11-28, docs/reviews/REVIEW-2026-11-28-sell-quality.md part
    3).** Hsu, Kalesnik and Kose ("What is quality?", FAJ 2019) test seven kinds of quality measure across regions.
    Profitability, accounting quality, payout/dilution and investment carry a premium in returns. Capital structure,
    earnings stability and growth in profitability don't. Three of the family's seven ingredients were of those three
    kinds, and stage 30 took them out of the score:
    - debt ÷ assets (capital structure): also the low-leverage theme that fails replication in Jensen, Kelly and
      Pedersen (JF 2023), and Hou, Mo, Xue and Zhang's safety leg, t 0.96 ("Security analysis: an investment
      perspective", 2020);
    - margin stability (earnings stability), whose source was Gray and Carlisle's book;
    - the 5-year profit growth over assets (growth in profitability): Hou, Mo, Xue and Zhang's growth leg, t 1.12,
      which loads −1.12 on the investment factor, so it ends up measuring past investment.
  - **In: net share issuance** (`iss`, lower is better), the payout leg the family lacked: QMJ's in AQR's published
    factor, Hsu, Kalesnik and Kose's payout/dilution, and Hou, Mo, Xue and Zhang's strongest leg (0.47% a month, t 2.79).
    In China, Li, Liu, Liu and Wei (Management Science 2024) find composite equity issuance significant after 2007
    (−0.68% a month). It is the log change in split-adjusted shares outstanding over a year, log(shares ÷ (the count a
    year earlier × the splits between)): Pontiff and Woodgate's (2008) form, Fama and French's (2008) net share
    issues. A buyback reads below 0, a placement or a stock-paid acquisition above. It applies to every stock,
    financials too: a bank's placement dilutes as anyone's does. Each market's free, point-in-time count
    (signals.issuance; the live build and the history read the same tables):
    - CN: Eastmoney's total shares as of the day (RPT_VALUEANALYSIS_DET's TOTAL_SHARES): today's from the quotes, a year
      earlier's from the trading day on or before today less 365 days (eastmoney.update_cn_shares_ago, one request
      when that day moves). The bonus shares (送转) with ex-dates between come out exactly (cn_dividends' bonus per
      share; universe.cn_issuance). The history uses the month-end totals 12 month ends apart and the bonus table
      since 2017 (backtest/fetch.py bonus; backtest/qvm.py cn_issuance).
    - US: SEC's year-end shares outstanding (CommonStockSharesOutstanding, else the cover count a few weeks later)
      of the latest fiscal year public by the day against the year before: Fama and French's annual form, from the
      reports the 8-year ROA reads (history.us_counts). Where either year lacks that count (Meta and Accenture tag
      it by class only), both years' diluted weighted average. Two data checks (rule 5):
      - a year whose count is over 100 times off the same report's diluted average is a units slip and has none
        (Packaging Corp's 2025 count read 89bn shares for its 89.6m; Digital Realty's 2024 336,637 for 331m);
      - an earlier count from before the stock traded (its first monthly price) has none, such as a spin-off's
        parent-held shares (Ralliant's 100 shares under Fortive) or a new listing's pre-IPO count.
    - HK: the EPS denominator, profit to shareholders over basic EPS, of the latest report public by the day (90 days
      after its period) against the same period a year earlier (history.hk_counts). Eastmoney's main indicators
      carry today's issued shares back to every period, so their share column can't be used: Tencent's read 9.09bn in
      every quarter despite its buybacks. Their EPS figures are as first reported, and match Yahoo's basic average
      shares (Tencent 9.455, 9.269 and 9.085bn for 2023-25). Most EPS figures are given to 2 decimals, so a count
      whose EPS rounding can move it more than 1% is left out. That is half a unit of the last decimal the company's
      EPS figures show (at least 2), or a reporting currency's half cent where Eastmoney converted it (ABC's 0.37-0.40
      moved its count ±1.3%). The pair is the latest one that passes, so where the newest reports are too coarse it
      is an older year (on 2026-11-28 the earlier count of 47 of 653 HK pairs was from 2023), within the 2-year stale
      rule as the 8-year ROA's. An earlier count from before the listing is left out too. Banks' and insurers' EPS is
      after the coupons on their perpetual bonds, so their count also moves with the change in that share of profit
      (not measured; a known limit).
    - Splits: the US and HK report counts are sometimes restated by a later report for a split (NVIDIA's FY2024
      count is in post-June-2024 units, its FY2023 count isn't; BYD's 2024 interim EPS is restated for the 2025 3:1
      split, its 2023 one isn't). So the splits taken out are those among 1 and the products of consecutive splits
      after the earlier count that bring the change closest to 0 in logs, as history.us_books puts SEC's counts in
      today's units: a split never reads as issuance, and the issuance beside it is kept (a 120% placement beside a
      10:1 split reads +120%).
    - Coverage on 2026-11-29 (the scored names): CN 795 of 795 (every scored A-share has listed a year), US 761 of
      788, HK 251 of 393 (each rule alone: the rounding bound leaves out 123, the listing 23); in the history frames CN 100%, US 98%, HK 62%.
      A missing count is at the middle, as any missing component.
  - **Debt ÷ assets stays outside the score:** on the cards (the risk line's 负债率 70% or more, score.card_lines), in
    the failure logit (signals.distress, the buys' screen and the US and HK Sell's safety part), and in the research
    report. Sell's measure follows the family where it reads it (lists.junk: the US and HK; CN Sell reads no quality
    since stage 29).
  - **The US measurement against the published factors (stage 30 (a); BACKTEST.md section 33):**
    - Each US component's monthly top-minus-bottom spread, 2018-2026, beside AQR's US QMJ and French's RMW. Low
      volatility, the 8-year ROA and margin stability move with QMJ (correlation 0.5-0.76), and so does net issuance
      (0.37-0.51).
    - Cash backing, debt and the 5-year growth ran against QMJ's strong 2021-22 under both weightings. Debt and the
      growth leave here.
    - Cash backing was traced and has no fault (sign, timing and build checked). Its gap is in the definition:
      profit minus operating cash flow counts stock compensation and write-downs as negative accruals, which QMJ's
      balance-sheet accruals don't. On 2021-12, 32% of its top fifth were loss-makers against 10% of the market
      (Snowflake, software companies paying in stock). It is kept, as the item says.
    - The new family's monthly correlation with QMJ is 0.67 equal-weighted and 0.63 value-weighted (stage 29's 0.52
      and 0.31). Nothing was chosen on it.
  The ingredients before stage 30, kept for the record (stage 3's redo added the first two, stage 16 the third):
  - **8-year profitability** (Gray and Carlisle's franchise power: 8-year averages of ROA and return on capital): the
    average yearly ROA, the year's profit ÷ its total assets (CN 扣非 profit, US profit to common, HK profit to
    shareholders), of the last 8 fiscal years public by the date, at least 5, each year clipped to −50%..150%. A year
    of high profit doesn't make a franchise; eight do. Stage 6 (history.py, signals.long_run):
    - On assets in every market. Until stage 6 CN and HK took ROE, their tables being thought to have no yearly
      assets; they have them (主要财务指标's TOTAL_ASSETS_PK, the HK main indicators' TOTAL_ASSETS). A return on the
      book breaks where the book is small or negative: from buybacks and payouts (why the US took ROA), or from
      preferred shares booked as liabilities before a listing (common among recent HK listings: 古茗, 快手, 京东物流).
      Eastmoney's ROE divides by the book whatever its sign, so Wynn Macau's 2020-22 losses entered at +470% (clipped
      to 150%), +69% and +54%, and PCCW's 2025 loss at +140%. A first fix counted a year without positive equity as
      −50%; the fresh-context review found it fell mostly on profitable pre-listing years in HK (古茗, 布鲁可) while CN
      left such years out. ROA has a figure for every year with assets, whatever the book.
    - CN takes the 扣非 amount and the total assets each annual report states (主要财务指标, by its notice date; since
      2009), no longer profit × 扣非 EPS ÷ EPS, clipped and set to 1 where EPS wasn't positive: that rebuild was over
      10% off in 22% of the fiscal years and over 50% off in 8% (中国船舶 2022: a CNY 0.17bn loss for the 2.75bn the
      report states; 中际旭创 2023: 2.98bn for 2.12bn). A year without the stated amounts has no figure (rule 5).
    - HK's annual figures are in the company's reporting currency: Eastmoney gives every amount in CNY at its
      period's rate, so the 5-year profit growth below mixed the yuan's moves into a company's growth (an HKD or USD
      reporter's profit grew 7% from the end of 2020 to the end of 2025 on the rate alone: CNY 6.52 → 7.00 a dollar).
      Each year goes back at its period's rate (Yahoo's daily <CUR>CNY=X, kept from October 2014), the same conversion
      the universe's HK figures use; a company without a known reporting currency has none.
    - Stage 16: none when the latest of those years is more than 2 calendar years before the date's year (one annual
      report missing at most). The US history lacks some foreign filers' newer annual reports, and their figures aren't
      today's company: on 2026-11-13 Toyota's ended in fiscal 2020 (its "8 years" were 2015-2020), and Sony, Deutsche
      Bank, Diageo, Atlassian, Nebius, Celestica and YPF had none newer than 2023 (TSMC's ends in fiscal 2024: kept).
      It applies to the 8-year ROA, margin stability, the 5-year growth and the average profit alike, which then count
      at the middle.
  - **Margin stability** (out since stage 30) (franchise power's second half): the mean gross margin of those years over its standard
    deviation, at least 5 years; not for financials. Gray and Carlisle take the better of margin stability and margin
    growth; the 5-year profit growth below is the growth half here.
  - **Low volatility** (quality-minus-junk's safety: low beta and low volatility; the dividend-low-volatility indexes'
    second sort): the 1-year volatility of daily returns, lower is better. The low-volatility effect is strongest in CN
    (Blitz, Hanauer and van Vliet 2021: 2000-2018, also among the largest and most liquid A-shares).
  - **5-year profit growth over assets** (out since stage 30; in the growth family from stage 3's redo until stage 16): the latest fiscal
    year's profit minus that of 5 years before, over the total assets 5 years before (quality-minus-junk's growth in
    ROA, one of its growth measures; CN 扣非 profit, US profit to common, HK profit to shareholders), from the annual
    reports public by the date. Over the book until stage 6 (its growth in ROE): CN's past book was the book per share
    × profit ÷ EPS, an EPS 业绩报表 restates for later bonus shares while the book per share stays as reported (CATL
    2022: CNY 288bn for its ~164bn), and a book can be small or negative (above); assets have neither fault, and the
    8-year figure is on assets too.
- **Momentum:** the 12-1-month price return in the US and HK. In CN the price trend hasn't paid over 20 years (Jansen,
  Swinkels and Zhou 2021: past-return anomalies weak in A-shares), while earnings surprises are followed by drift
  (A-share studies, 2000-2020). So CN uses SUE: the latest quarter's 扣非 EPS minus the same quarter a year earlier,
  divided by the standard deviation of that change over the preceding 8 quarters, from the notice date. Stockopedia's own
  momentum rank mixes price and earnings momentum, so this stays within the method. HK's evidence on price momentum is
  mixed rather than negative, so it keeps the standard definition.
  - Profit growth and revenue growth (stage 16, from the growth family; why: "Why three families"): the latest report
    against a year earlier (CN and HK year to date, from 业绩报表 and the HK main indicators; US trailing 12 months).
  - Analysts' forecast growth is left out: stocks with the highest forecast growth have done worse (La Porta 1996), and
    forward E/P already uses next year's estimate.
- **A missing component counts at the middle** (stage 16; the method review's finding S5). Until stage 16 a family was
  the mean of the components a stock had, and a stock with fewer landed in the tails more often: on 2026-11-13 the US
  stocks with momentum on one component (no revisions) were in momentum's top tenth 28% of the time against the 10% a
  stock with both would be, US growth on two components 25%. Now a missing component counts as 0.5, the middle of the
  percentile scale, in its family's mean: the cross-sectional median imputation of Gu, Kelly and Xiu (RFS 2020: each
  characteristic's ranks mapped to [−1, 1] each month, a missing one set to the median), which Chen and McCoy
  ("Missing values handling for machine learning portfolios", arXiv 2207.13071, 2024) find does about as well as
  expectation-maximization imputation. A stock with less evidence leans to the middle: those US names reach the new
  momentum's top tenth 13% of the time; across the families on 2026-11-13 a stock short of components is in a top tenth
  6-12% of the time and a stock with all of them 11-18% (shrinking thin evidence leans this way). A component that
  doesn't apply to a kind of stock (financials' S/P, cash backing, EBIT/EV) is at the middle
  for all of them, who are ranked among themselves, so it changes nothing there; the fee businesses' debt (stage 17b)
  is at the middle among their sector's peers, as any missing figure is. The percentiles shown (p_) and the
  cards keep a missing figure missing: a card never words a figure it doesn't have.
- **Forward E/P (stage 3):** the consensus EPS for the next 12 months over the price, at least 3 analysts (CN
  Eastmoney's 研报一致预期, US Nasdaq's consensus, HK Yahoo's). The predicted E/P is the largest part of the earnings
  yield in MSCI's Barra equity models, whose value factor MSCI's multi-factor indexes use; it judges a fast-growing
  company on the profit analysts expect, not only the last 12 months (on 2026-10-26 NVIDIA's trailing P/E was 26, next
  year's 13). The next 12 months (stage 6; universe.forward), as I/B/E/S and FactSet build their 12-month forward
  EPS: this fiscal year's estimate and next year's, each weighted by the share of the next 12 months its fiscal year
  covers; once this year has ended (its report still to come), next year's alone, which ends within 12 months (HK's
  table has no third year). Until stage 6 it was next year's estimate alone, whose horizon ran from 13 months (a
  December year end in November) to 25: in November 2026 Micron's "next year" was its fiscal year to August 2028, and
  175 of the ~1,080 US names with estimates had one 14-25 months out. The card says 未来 12 个月 PE. The analyst count
  is as before: next year's estimates in the US and HK, which also covers this year (an analyst who estimates next
  year estimates this one: on 2026-11-07 every A-share with 3+ brokers on 2027 had at least as many on 2026); in CN
  the consensus table's count of rating institutions (RATING_ORG_NUM), not a count per year.
- **Revisions (stage 3):** next fiscal year's consensus EPS now minus 91 days ago, over the price: the price-scaled
  change in the consensus of Chan, Jegadeesh and Lakonishok (1996), who find revisions predict returns apart from price
  momentum, over the 3-month window of S&P DJI's Asian study (7 markets including China and Hong Kong, 2005-2016: in
  most of them prices moved with the revisions) and of Stockopedia's momentum rank. The price, not the old estimate,
  divides, so an estimate near zero doesn't explode. At least 3 estimates; missing: skipped, like any component.
  US and HK from Yahoo's earningsTrend (the +1y estimate now and its value 90 days ago, kept by Yahoo for the same
  fiscal year: MU's FY2028 162.9 → 206.9; weekly). CN from Eastmoney's research-report archive: each broker's latest
  estimate published in the 180 days to the date (A-share brokers report on a company at least at the annual and
  interim results), the median, now and 91 days earlier, at least 3 brokers at both dates; an estimate published
  before a bonus-share ex-date (送转, common in June) is divided by 1 + the bonus ratio, so a 10-for-10 doesn't read
  as a halving. Next year: the year after the first fiscal year without an annual report. The up-minus-down ratio
  (S&P DJI's second measure) needs each analyst's revisions over 3 months, which Yahoo gives only for 30 days; one
  definition in all three markets instead. Both dates are the same fiscal year in every market (Yahoo's trend keeps
  the +1y year; CN's brokers are filtered by the year), so a year's roll is never read as a revision; the card names
  the year revised (分析师 3 个月上调 2028 财年盈利预测: Micron's).
- No weights are fitted and nothing is chosen on our backtest.
- **How each ingredient is built** (stage 1; stockreport/signals.py):
  - Percentiles are taken over the whole scored universe (the 800 largest after the filters); the three lists then
    take their own size cuts.
  - CN 扣非 comes from 主要财务指标 (year-to-date 扣非 net profit as an amount, each quarter since 2015 and each fiscal
    year since 2009 for the long-run figures, by its first notice date), because 业绩报表 has 扣非 EPS only in half-year and annual reports. E/P = 扣非 TTM profit ÷ market value
    (reported profit for the ~1% without it). The SUE uses amounts, not per-share figures, so bonus shares (送转) don't
    read as a fall, and needs at least 6 of the last 8 year-on-year changes (the usual minimum in the SUE literature).
  - The score's financials are banks, insurers, brokers and other lenders, whose balance sheet is the product: CN 申万
    银行 and 非银金融 (多元金融 is leasing, trusts and financial holdings); HK the bank, insurer and broker sub-industries
    plus 消费信贷 and 特殊金融服务 (consumer lenders, lessors); US Nasdaq's bank, broker and insurer industries plus SEC SIC
    6000-6199 (credit institutions: AmEx, Synchrony, SoFi, NU sit in Nasdaq's "Finance: Consumer Services" with Moody's
    and Equifax) and 6300-6399 (insurance carriers, health insurers and Berkshire included). Exchanges, rating agencies,
    data firms and asset managers are fee businesses, scored like other companies, except in the US, where Nasdaq's
    broker industry also holds the exchanges (CME, ICE, Nasdaq, Cboe, Tradeweb) and BlackRock, so they count as
    financials there. SIC 6199 also holds Coinbase (a
    retail broker, like Robinhood, which Nasdaq lists among brokers), Circle and BitMine (balance sheets that are their
    product), so they count as financials. Known gaps, left without name rules: Equitable (a life insurer under SIC
    6411), Ares Capital (no SIC), Annaly (a mortgage REIT) and HK 中国信达 (filed with asset managers). Stage 17b: the
    two leverage measures (debt ÷ assets and the failure logit) are left out for the whole financial sector, these
    financials and the fee businesses beside them (universe.fin_sector: US SIC 6000-6499, HK Eastmoney's 金融, CN as
    here; "Lists", Sell), so Equitable and 中国信达 are no longer read as indebted; Annaly (SIC 6798) stays a gap.
  - "Debt ÷ assets" is total liabilities ÷ assets (资产负债率) in every market: the free tables have no interest-bearing
    debt line. It counts client funds and settlement obligations (ADP, Mastercard) and buyback-shrunk equity as
    leverage, so until stage 30 such companies graded low on quality; since then it is the card's 负债率 (the reported
    ratio) and the failure logit's, not a quality component. Stage 17b leaves it out
    in the financial sector (its fee businesses' consolidated insurers, funds and client money); ADP and Mastercard
    (SIC 7374, 7389) are outside it and keep the gap.
  - Cash backing is left out for banks, insurers and brokers (their operating cash flow moves with deposits and loans;
    Sloan's sample excludes financials). CN and HK use the latest report's year to date (CN: operating cash flow per
    share × shares; HK in the reporting currency), the US the trailing 12 months.
  - US financials have no gross profit: their profitability is ROE ranked among financials (Novy-Marx's gross
    profitability excludes them). US E/P and B/P are to common shareholders (preferred dividends and equity taken
    out, history.us_preferred). US gross profit comes from SEC, else Yahoo's standardized figure (a quarter of SEC
    filers tag neither gross profit nor a cost of revenue).
  - Figures are kept as reported (no winsorizing): the score uses percentiles, and the cards show the numbers. A
    missing revenue or profit growth figure doesn't drop a stock: it counts at the middle like any missing component
    (out only on facts).
  - An issuer listed in two markets can appear in both lists: each market's portfolio is measured on its own.

### Lists
- **The live rule since stage 51 (2026-12-13; entry 51 (h)-(k)): one ranking per market, three lists.** Each member's
  expected return over the year against its market (judge.estimate: "Rating (code)") ranks the market; the top 53% are
  买入, the bottom 12% 卖出, the rest 持有 (J.P. Morgan's published distribution). From it, always ten each:
  - **Buy:** the best-ranked 买入 that can be bought and have a case ("Buys" below);
  - **Hold:** of the 持有 in the field of large names (lists.biggest), the ten whose price and value agree most closely
    (the narrowest range that holds both the price and the value's bear and bull, each against the centre), then the
    lower 1-year volatility, at most 2 a sector;
  - **Sell:** of the 卖出 in the same field, the ten lowest estimates, then the smaller free float, at most 2 a sector,
    each with its reasons (lists.sell_reasons: its place, a value under its price, forecasts cut, and accruals, new
    shares or the failure logit in the market's worst tenth). A fall in price is no reason by itself.
  Only unusable data, a hard red flag (the review's, or a late periodic report), a broken thesis (a Buy's forecasts cut)
  or being too small to buy leaves a name out. The buffer, the calendar, the benches and the 2-a-sector cap below
  stand. What the rest of this section says of the score's sections, Hold's middle fifth, Sell's junk measure and its
  momentum exclusion, and the failure screen is the rule until stage 51, kept for its evidence.
- **Three ratings (stage 5, 2026-11-02).** Each market is split by the score into three sections and each section's
  top candidates are listed, as a sell-side analyst rates a stock Buy, Hold or Sell without knowing his clients'
  holdings: 10 Buy (stage 51; 20 before), 10 Hold, 10 Sell (your numbers). No portfolio enters the lists. Since stage
  51 the Buy list isn't a section of the score: it is research's 买入 with an investment case (Buys, below).
  - What "expected to go up / be stable / go down" can mean here. Brokers' ratings are relative: JPMorgan's Overweight /
    Neutral / Underweight expect a stock to beat, match or trail the average total return of the analyst's coverage over
    the next 6-12 months, Morgan Stanley's Overweight / Equal-weight / Underweight the same against the analyst's
    industry coverage over 12-18 months (their research disclosures). The score is built the same way: each family is
    ranked within the stock's sector, and the research behind it measures returns against the market, not their sign.
    So 买入 is expected to beat the market, 卖出 to trail it (in a rising market it may still rise), and the report says
    so in those words.
  - Sections: in the published sorts of composite factor scores the return spread is between the top and the bottom
    fifths; the middle has no expected edge either way. So the score's top fifth leans to Buy, its bottom fifth to
    Sell, the middle to Hold, and each list takes its section's best candidates by its own rule below.
  - Re-check date: 12 months from the report, for every rating: the rating's horizon (the brokers' 6-18 months; the
    history measures 12 months; NAPS holds a year), counted from the rating's review (stage 22: the month's first
    report; between reviews the names stand, below). The newest report has the current rating. (Before stage 5 a buy's re-check came sooner if its rank fell; with no holdings
    check there is nothing to re-check before the year ends.)
- **The buffer (stage 17).** A name rated in the market's newest earlier report keeps its rating until it falls well past
  the cut, as the index providers keep their constituents. The method review of 2026-11-13 (finding S2) counted, from
  2026-11-07 to 11-13, US Buy keeping 16 of 20, Hold 5 of 10, Sell 6 of 10, HK Buy 16, Hold 6: too fast for a 12-month
  rating, and much of it was noise (燕京啤酒's E/P percentile among 17 food-and-drink peers went 0.94 → 1.0 on a 0.2%
  move; Hold, the steadiest prices in the middle fifth of a score that moves daily, turns over most).
  - The rule (lists.buffered), borrowed from MSCI's Quality Indexes (methodology, May 2025, section 3.1.1: "buffer rules
    are applied at 20% of the fixed number of securities"; the World index's 300 names: ranks up to 240 enter first, the
    current names ranked 241-360 next, then the rest by rank) and CSI's indexes (the CSI 300: new names in the top 240
    first, current ones in the top 360). For a list of n places: the names within the first floor(0.8 n) come first,
    then the current names within ceil(1.2 n), then the rest in order; the first n are the list. Why this one: it is
    the rule both providers whose practice the lists already follow publish (MSCI for the sector-relative factor
    grades, CSI for the CN free float), it keeps a fixed count, and it needs no score units (a score band would need a
    width the research doesn't give). Some MSCI indexes use wider bands (the EM 50: new names in the top 35 of 50,
    current ones kept to 65th); 20% is the one MSCI uses for its quality indexes and CSI for its main ones.
  - Where it applies: Buy (stage 51) on its order of 10 after the sector limit, as Hold and Sell (the first 8, then
    current names within 12); the pool (research's 买入), the cases and the screen aren't buffered (tests, not ranks).
    Before stage 51, Buy within each sector's places (k places: a current buy stays while within the sector's best
    ceil(1.2 k); rounded up so a one-place sector keeps its name while it is first or second, the bench's place; with
    3 places only the sector's 2 best new names come before a current one). For the 1-4 places most sectors have,
    20% is less than one name, so the slack is one place (a 25-100% buffer): the least a buffer can be; from 5 places
    on it is the providers' 20%. Hold and Sell on their order of 10 after the
    sector cap (stage 17b: the first 8 of the order with at most 2 a sector, then the current names within its first
    12), and on their fields: a current Hold stays in a middle band widened by 20% of its width (0.04 a side: 36% to
    64% of the score from the top) and within the field's count × 1.2 (CN and the US the 480 largest; HK 255 by
    HK-listed value on 2026-11-15), a current Sell within the same. Not buffered: the screen, HK's small caps and
    partnerships, Sell's momentum top fifth (stage 17d) (protections, not ranks), each sector's number
    of places (it follows free float), your vetoes and the review's removals.
  - The previous ratings (lists.rated): data/picks.csv, which keeps every report's three ratings (each day's last
    build, after the review), the market's newest date before the build's day: point in time, and a buy the review
    removed isn't rated (its replacement is). No earlier report (a new market, a cleared file): nothing is kept. The
    history run applies the same rule month to month.
  - The week of snapshots (2026-11-07 … 11-13, re-scored with this code, each day's lists built from the day before's;
    exits over the six days, names kept day by day, and kept from the first day to the last):

    | | Buy before | Buy after | Hold before | Hold after | Sell, new rule, no buffer | Sell after |
    |---|---|---|---|---|---|---|
    | CN | 10 (20/20/17/16/19/18); 15 of 20 | 4 (20/20/20/18/19/19); 16 | 6 (7/10/9/9/10/9); 6 of 10 | 4 (8/10/10/10/10/8); 6 | 5 (10/10/10/9/8/8); 8 of 10 | 5; 8 |
    | US | 8 (18/18/18/19/19/20); 17 | 5 (19/17/20/19/20/20); 16 | 10 (5/8/10/9/9/9); 3 | 5 (6/9/10/10/10/10); 6 | 2 (10/10/9/9/10/10); 9 | 2; 9 |
    | HK | 10 (19/17/19/18/19/18); 17 | 3 (20/20/20/18/20/19); 18 | 15 (8/8/8/7/7/7); 6 | 8 (9/8/10/8/7/10); 5 | 4 (10/10/10/8/9/9); 8 | 3; 7 |

    (Sell under the old rule: CN 4 exits, US 7, HK 5.) The buffer halves the daily exits of Buy and Hold; what still
    leaves is a real move (a buy past its sector's buffer: 伯特利, 沪电股份, 燕京啤酒, Royalty Pharma, Smith & Nephew,
    Yum China, Five Below, 中国铁塔, 德翔海运) or a sector losing a place to free float (广发证券, 腾讯控股, both to
    the bench). Over a whole week the overlap moves less (CN Buy 15 → 16, HK 17 → 18, US Buy 17 → 16 and HK Hold 6 →
    5 by which names the buffer held): the buffer stops a name leaving on noise, not one that keeps falling.
  - **Counted after the sector cap (stage 17b; the lists check of 2026-11-15, docs/reviews/REVIEW-2026-11-15-lists.md, F2).**
    Until 17b, Hold and Sell applied the buffer to the raw order and the cap of 2 a sector after it. Where the cap
    binds, the list's last places lie past raw rank 12 (on 2026-11-15 the 10 Sells sat at raw ranks 1-15 in CN and 1-17
    in HK), so a current name near the cut was outside the buffer and a new one at raw 13-15 entered freely: the
    week's Sell exits were the same with and without the buffer (CN 5 and 5, US 2 and 2). Now the cap comes first (the
    whole order with at most 2 a sector), then the buffer on it: the first 8, the current names within the first 12,
    the rest. This is what the buffer's rule says ("the new top 8 first, the current names within 12") and what MSCI
    and CSI do: they buffer the ranks of names that can enter the index, not of names a constraint keeps out. The week
    of snapshots (2026-11-07 … 11-13, as the table above; exits over six days, names kept day by day; kept first to
    last), Hold and Sell, stage 17 → with 17b's HK field (F1) → and the buffer after the cap (F2) → all of 17b:

    | | Hold | Sell |
    |---|---|---|
    | CN | 4 (8/10/10/10/10/8); 6 → 4 → 3 (9/10/10/10/10/8); 7 → 3 | 5 (10/10/10/9/8/8); 8 → 5 → 3 (10/10/10/9/9/9); 9 → 3 |
    | US | 5 (6/9/10/10/10/10); 6 → 5 → 5 → 5 | 2 (10/10/9/10/10/9); 9 → 2 → 2 (10/10/9/9/10/10); 9 → 2 |
    | HK | 8 (9/8/10/8/7/10); 5 → 8 → 8 → 7 (9/8/10/8/8/10); 6 | 3 (10/10/10/8/9/10); 7 → 2 (10/10/10/9/10/9); 8 → 2 → 2 |

    Buy is unchanged (CN 4, US 5, HK 3). Before F2 four Sell exits were within the first 12 capped places (CN 云南锗业,
    US Carvana and Vistra, HK 威华达控股, each 11th). After it every Sell exit is a real move: a
    sector's third name (CN 南方航空 twice and 中国国航, both behind two airlines; HK 康方生物), more current names
    within 12 than places left (US Rocket Companies, HK 金山云, each 11th behind two current names), or past 12 (US
    Cardinal Health, 13th). What Hold still loses is mostly a score leaving the widened band (US Canadian National,
    Realty Income, TC Energy, Southern at 29-34%; 交通银行 and 中国石化 at 65%) or a name moving to the bench: the score
    itself moving, which a daily buffer can't hold (stage 22's review calendar, below, answers it). HK
    Hold's one exit fewer under F4 is 香港交易所, whose score no longer swings out of the band on its clearing
    members' margin read as debt.
- **The review calendar (stage 22; the lists check of 2026-11-15, F7).** The ratings change only at a review, the
  market's first report of the month; the reports between keep the review's names. Until stage 22 the buffer ran
  every day, so a 12-month rating still changed 3-8 times a week a market (the tables above), while MSCI and CSI,
  whose 20% buffer this is, apply it only at their reviews.
  - When the review falls: MSCI reviews its indexes each quarter, the large ones in May and November; CSI the CSI
    300, 500 and 1000 each June and December. Here monthly, at the month's first report, because that is the list the
    report's 预期 figures and the 实盘记录 measure: the history forms the lists each month with the month before's
    names buffered (backtest/qvm.month_lists, unchanged) and holds each 12 months, and track.py starts a cohort from
    each month's first report. A half-yearly review would leave the reader a list the figures don't describe, and
    the momentum family's revisions and earnings surprises six months old. A report counts once it is logged
    (data/picks.csv, when a report is sent or requested); a month with no report yet reviews again at the next build.
  - Between reviews (lists.standing, lists.kept): the newest earlier report's lists CSV stands, its cards, grades,
    lines and re-check date as the review rated them, with today's price and one-lot cost. MSCI's derived indexes
    add no name between reviews and remove none on account of their screen ("No new securities will be added …
    between Index Reviews"; "no deletions from the Index between Index Reviews on account of" the screen: MSCI Global
    Fossil Fuels Exclusion Indexes methodology, 2024, section on ongoing events); they reflect corporate events, so
    the EM 50's count "may differ from 50" between reviews (MSCI EM 50 methodology, 2017). So nothing is re-screened
    between reviews: a Sell or Hold that crosses momentum's top fifth or the buys' screen keeps its rating until the
    next review, which applies both as protections (not buffered).
  - What still changes between reviews: a Buy or Hold name no longer scored (a delisting, a suspension, missing data:
    AGENTS.md rule 5) or vetoed since, and the results review's removals (review.apply, as before), each replaced by
    the next of the bench fixed at the review, its sector first. This is CSI's practice for a fixed count: a
    constituent deleted between reviews is replaced at once (the 中证500's temporary change of 2026-10-09, 富乐德 for
    ST联光), from the reserve list (备选名单) its review publishes (the reserve rule's wording not re-read here). A Sell
    name that leaves the data isn't replaced (it has no bench; as MSCI's count, the list may show 9).
  - A name gone from the data for one day (a bad fetch as well as a delisting) is replaced and stays replaced until
    the next review: rule 5 drops a stock without data, and the carried rows no longer hold it. MSCI keeps a suspended
    constituent at its last price; here a card needs today's price, so the replacement is the rule, and the month's
    review re-ranks the name if it is back.
  - The first report under the calendar is a review (the lists before it carry no `rated` day), so is any build whose
    newest earlier report's lists CSV is gone. track.py's November cohort is still 2026-11-07's report.
  - The two weeks of snapshots (each re-scored with this code; day 1 a review from data/picks.csv's ratings, each day
    after built from the day before; exits over the week by day, and names kept from the first day to the last;
    "review": the exits if the last day were a review against the first day's ratings; no results review, so no
    removals by it). US and HK 2026-11-17 have no snapshot.

    | 11-07 … 11-13 | Buy, daily buffer → calendar | Hold | Sell | at a review on 11-13: Buy, Hold, Sell |
    |---|---|---|---|---|
    | CN | 7 (2/0/0/3/1/1); 15 of 20 → 1 (0/0/0/1/0/0); 19 | 4 (2/0/0/0/0/2); 6 of 10 → 0; 10 | 5 (1/0/0/1/1/2); 8 → 0; 10 | 4, 3, 1 |
    | US | 5 (1/3/0/1/0/0); 16 → 0; 20 | 4 (3/1/0/0/0/0); 7 → 0; 10 | 3 (0/1/2/0/0/0); 8 → 0; 10 | 3, 3, 2 |
    | HK | 4 (0/1/0/2/0/1); 17 → 0; 20 | 8 (1/2/1/2/2/0); 6 → 0; 10 | 2 (1/0/0/1/0/0); 8 → 0; 10 | 2, 3, 1 |

    | 11-16 … 11-22 | Buy | Hold | Sell | at a review on 11-22 |
    |---|---|---|---|---|
    | CN | 7 (3/1/0/1/2/0); 15 → 0; 20 | 0; 10 → 0; 10 | 3 (0/0/2/0/1/0); 7 → 0; 10 | 4, 0, 3 |
    | US | 8 (1/1/4/2); 17 → 1 (0/0/1/0); 19 | 2 (0/1/0/1); 8 → 0; 10 | 1 (0/0/1/0); 9 → 0; 10 | 2, 1, 1 |
    | HK | 3 (0/1/1/1); 19 → 0; 20 | 2 (0/0/2/0); 8 → 0; 10 | 3 (2/1/0/0); 8 → 0; 10 | 0, 2, 2 |

    The calendar's two exits are names that left the data (CN 伯特利 on 11-11, replaced by 宇通客车 from the bench;
    US Sandisk on 11-21, by TE Connectivity). A review a week on changes about as many names as the daily rule's net
    change over the week (CN Buy 4 against 5 net), in one batch the reader sees on a known day.
  - What a reader sees: page 1 says the ratings are reviewed at the month's first report and only prices and
    replacements change between; each market's heading gives the review day (评级日).
- **The buys' concentration (stage 22; the lists check, F8; the shared bets since stage 51).** Under the Buy heading
  one computed sentence (report.cluster): the sector with the most buys (before stage 51 also its share of the
  market's free float, which set its places), and the largest group of one industry when it has 3 or more names (a tie: the one with the higher-ranked name),
  which tend to move together. On 2026-11-22's buys: US 科技 8 of 20 (38% of free float), Micron, TSMC and Texas
  Instruments in Semiconductors (Western Digital and ASML sit in other Nasdaq industries, so it counts 3, not the
  check's 5 on one chip cycle); CN 电子 3 (17%; the check's 5 in AI hardware span four 申万 industries); HK 金融 6
  (31%), 纺织及服饰 3 (波司登, 安踏体育, 晶苑国际; tied with three brokers).
  No method change: stage 16 kept the sector-relative design that makes it.
- **Smaller (stage 22; the lists check, F9).** The changes line counted against two texts sent the same day (US
  2026-11-08: 21 names, 新进 7 只，移出 8 只): a later reply now replaces that day's record (track.log_sent). A Sell
  card's reasons left out momentum (Constellation's 近一年股价走弱) but not its risk line, which drew on all three
  families and the 6-month fall: Sell's risk line now comes from value and quality and the loss and debt facts
  (lists.sells), so no Sell card cites a fall in price. Left as notes: the first list's mix of two methods washed
  out weeks ago (no line needed now); Nasdaq's sector labels (Ciena among utilities) and safety's spread across
  sectors are older than these stages and the cap of 2 a sector limits them.
- **Buys (stage 51; BACKTEST.md section 51):** 10 names per market, each with an investment case, in the ranking's
  order, as a sell-side analyst's buy list: no sector places, no amounts (stockreport/buys.py).
  - **The pool:** the members rated 买入 on the day, read from the members' table (each member's research report's own
    appraisal and rule since stage 49d), then what can be bought (HK's small caps and partnerships, below) and isn't
    vetoed, nor late with a periodic report. A table saved before stage 51 has no ranking: that day isn't a review, and
    the newest earlier lists stand with their date (rule 4).
  - **护城河，价格合理 (moat):** research's graded moat (value.moat on the main method: the return on capital without
    acquired goodwill against the WACC; banks, insurers and brokers the ROE against the cost of equity) read over at
    least 8 of its last 10 years, beaten in more than half, its median above the stable cost. Morningstar's wide moat
    (excess returns near certain for 10 years, Wide Moat Focus methodology 2024); Mauboussin and Callahan (2016): the
    spread and how long it lasts. "A fair price": the value against its market at or above the price, or a moat is a
    reason to own a company and not to buy it today. No momentum test.
  - **低估修复 (recovery):** cheap on normal earnings (the 8-year scaled profit's E/P, signals.long_run, in its sector's
    cheaper half: every company's normal year, so neither research's cyclical type, value.kind_of, nor the score's
    cycle.flags decides it); the strength to wait (Campbell-Hilscher-Szilagyi distress in the safer half of the scored
    non-financials; a financial has no such score and passes); a turn (the consensus revised up over 90 days, or the
    latest fiscal year's margin or revenue above the year before's: the annual tables carry no cash flow outside the
    US). Forecasts revised down break the thesis whatever else (the value-trap test). Piotroski (2000) is on small
    firms; among large ones such signals mostly mark the losers, which is their use here.
  - **Strength** (it names the stronger case where a company has both; the order is the ranking's): each case's measures as percentiles among the pool (missing: the middle), equal weights, the mean's
    place among the pool, so the two cases share one scale. Moat: the track, the edge, gross profit over assets
    (Novy-Marx 2013), the margin held (the latest year's over its 10-year median) and 5-year revenue growth (room to
    reinvest; the consensus's forward growth has no history, so the same measure runs in the history and live).
    Recovery: the normal E/P, safety and the share of turn signals. A name takes its stronger case.
  - **Always ten.** Fewer than ten names with a case would mean the cases are wrong: they are fixed, not the count.
  - **The order:** the estimate, then the larger market value, then the code; the buffer (above); at most `buy_cap`
    a sector (US 2, CN and HK none: the risk check, BACKTEST.md section 51); the next 3 are the bench, which replaces a
    buy the review removes or one that leaves the data (in order, no sector places).
  - **One assessment:** each finalist in order gets its research report built the same day (rating.build); it stays
    only where the report rates it 买入 and, for a moat, its own sheet's moat passes the same test. A name left out is
    logged with the report's reason. The card's value, bear value, cash, what the price assumes and what would change
    the call are that report's; the report of a name on the newest Buy list shows the list's case line.
  - **The record:** each review's names with a case (data/buy_candidates.csv) are the Buy's broad group in the
    forward record (track.comparisons), as each sector's top fifth was before.
- **Buys until stage 51 (stage 3's redo):** 20 names from the whole scored market, equal amounts (what can't be
  bought still applies to the stage 51 list):
  - what can't be bought (it stays scored and can be rated Sell; the screen keeps it off Hold too):
    - Quantitative Value's screen (Gray and Carlisle, step 1: avoid a permanent loss): the 5% of each market's
      names outside the financial sector (stage 17b; before it, outside the score's financials) most likely to fail within 12 months by Campbell, Hilscher and Szilagyi's model (2008, Table 4,
      12-month horizon: profit and liabilities and cash over market value + liabilities, the past year's return,
      3-month volatility, size, market-to-book; each input winsorized at its 5th and 95th percentile among those names,
      as CHS winsorize theirs, and a book still negative after CHS's adjustment counted as the highest
      market-to-book; the constant and the market terms drop out of a ranking, the US-only $15 price term is left out;
      liabilities and cash from Yahoo where the market's own tables lack them), and the 5% with the largest accruals:
      Sloan's (1996) working-capital accruals, the latest fiscal year's working-capital increase less depreciation over
      total assets, from Yahoo's cash-flow statement. A stock without the figures isn't screened. The model was
      estimated on US firms; in CN and HK it ranks the same signs of distress (losses, leverage, falling price,
      volatility, little cash) without an estimate of its own there.
      - The accruals: Gray and Carlisle's STA is net income minus operating cash flow over assets (the cash-flow form
        of Hribar and Collins 2002), and the first version here used that form. It also counts mark-to-market gains on
        investments, which Richardson, Sloan, Soliman and Tuna (2005) class as financial-asset accruals, the reliable
        kind that doesn't predict low returns; Alphabet's trailing profit held $129bn of them in 2026, which screened it
        out. Found in the spot checks; the screen now uses Sloan's own operating accruals for every stock. The quality
        family's cash backing (a sixth of quality, on the cards as 利润缺少现金支撑) keeps profit minus operating cash
        flow: profit that cash doesn't back, investment gains included, is what that card line says, and CN and HK
        have no current working-capital figures (only Yahoo's annual ones).
      - Beneish's M-score, the screen's third measure, needs receivables, current assets, PP&E and SG&A, which the
        tables we keep don't carry in every market: left out;
    - HK small caps: the names making up the last 5% of the field's HK-listed value, Hang Seng's SmallCap band (the
      Composite's LargeCap, MidCap and SmallCap cover the top 80%, the next 15% and the last 5% of its value): about
      180 of HK's ~390, under ~HK$20bn. Moderate risk, as agreed: no small caps;
    - partnerships (US master limited partnerships, K-1 units): a non-US holder has 10% of a sale's gross proceeds
      withheld and tax withheld on distributions (US tax code §1446(a), (f)), and the S&P 500 doesn't admit them. They
      were kept in the universe in Phase 4 for scoring and stay there;
  - places: each sector gets 20 × its share of the scored market's free-float value, rounded by the largest remainders
    (a sector can't get more places than it has names). How the share is measured, from the index providers' practice
    (MSCI, FTSE, S&P and CSI all weight by free float: shares held by the state, a parent or founders don't trade):
    - CN: market value × the CSI 300's free-float factor (each member's index weight over its share of the members'
      market value, from CSI's month-end file; the median factor for the ~500 others). Total value would give banks
      22% and 石油石化 7% of the places on 2026-10-31; by free float they are 10% and 2% (the CSI 300: 12% and 2%),
      since the state holds most of their shares. The members' market value is taken at the file's date (today's ÷
      the price change since, chained so bonus shares don't count; 2026-11-02 fix): with today's against a month-end
      weight, a member's factor moved with its price since the month end (新易盛 fell 50% in October 2026 and its
      factor doubled, to 5.1× its market value), which gave 电子 and 通信 a place each too many on 2026-11-02. The
      factor is relative (each member's free-float ratio over the members' average), so most exceed 1; a constant
      scale cancels in the sector shares;
    - US: total market value: by sector it is within 2 points of the S&P 500's float-adjusted weights (technology 40%
      against 42%), and it includes the foreign companies listed in the US, which the S&P 500 leaves out;
    - HK: HK-listed value (Yahoo's listed-class shares × price): an A+H company's A shares can't be bought in Hong Kong,
      and total value would give financials 37% instead of 29%. HK has no free free-float source (the Hang Seng's own
      weights aren't published per stock; Yahoo's floatShares counts all classes and puts ICBC at 62%);
  - picks: each sector's places go to its best scores, a current buy kept within the buffer (above); the next one is
    the sector's bench, which replaces a buy the review removes;
  - exact ties (2026-11-02): a tie goes to the larger free-float value, then the lower code (score.ranked), for the
    buys, the bench and the market rank; the Sell list is that order reversed (the lowest first, so of tied names
    the smaller); Hold's ties in volatility go to the lower code. Scores are compared at 12 decimals: equal means can differ in a float's last bit (中航光电 and
    中国船舶 both score 25/29, from 26,28,20,26 and 29,16,28,27 of 29 peers, stored 0.8620689655172414 and …413).
    Why: the same data must give the same list. Each family is a percentile among a sector's few dozen peers, so
    exact ties are common (on 2026-11-01, 162 CN, 253 US and 131 HK names shared a score with another), and they went
    to whichever row came first or to a float's last bit: HK's 长飞光纤光缆 and 联想集团 both scored 0.744186 for one
    place, and two builds picked differently. The larger name first, as each sector's places follow free-float value;
    the code only orders names that tie on both. What it changed: CN's 国防军工 place goes to 中国船舶 (free float
    457bn against 中航光电's 110bn; 2026-11-01 and 11-02); on 11-02 HK's 日常消费品 place goes to 农夫山泉 over 万洲国际
    (0.646552 both); bench names (11-01 US HALO for EHC, HK 古茗 for 青岛啤酒; 11-02 US NUE for MLI, HK 香港中华煤气 for
    华润电力) and the order of tied avoid names;
  - money: equal amounts, 5% each (Stockopedia's NAPS and AAII's model portfolios hold their names equally).
  - Why this replaces stage 3's first version (commit 930a02b: only the CSI 300 / S&P 500 / HK's largest 200, the
    largest index weight × score, money by index weight × score within UCITS 5/10/40). You rejected it on 2026-10-31:
    picking only from the index misses the rest of the liquid market (foreign companies listed in the US, the A-shares
    and HK names outside the indexes), and sizing by index weight is another bias, towards the largest names (US: 40% in
    NVIDIA, Amazon, Meta and Micron). The sector places keep what that version fixed: two places a sector gave every
    sector a tenth of the list whatever its size (US technology is ~40% of the market), which drifted the list away from
    the market it is measured against (the US 20 names trailed SPY by 2.9 points a year in 2018-2026). How you split
    your money between the list, funds or bonds is your business, not the report's.
  - Spot checks on 2026-11-01 (examples, not targets): see docs/archive/STATUS-2026-11.md.
- **Hold (stage 5):** the 10 steadiest prices in Hold's and Sell's field (CN and the US the 400 largest names; HK, stage
  17b, Buy's band: the large and mid caps, the top 95% of HK-listed value; lists.biggest) in the middle fifth of the market's score
  (from the top, the 40th to the 60th percentile), at most 2 per sector, not in Quantitative Value's screen, not a buy
  or a buy's bench, not a Sell (stage 17: a name has one rating), not vetoed (lists.holds); a current Hold kept within
  the buffer (above). The next 5 in that order are Hold's bench, which replaces a Hold name the review removes.
  - Why the middle fifth, not the whole middle three fifths: its names lean neither to the top nor to the bottom (in the
    sorts the second and fourth fifths lean a little), the market-perform reading of a Hold.
  - Why the steadiest price (the lowest 1-year volatility of daily returns, the quality family's low-volatility measure
    and the dividend-low-volatility indexes' second sort): your word is "stable", and past volatility predicts future
    volatility well: it is persistent, which is why the low-volatility research sorts on it (Blitz and van Vliet 2007:
    portfolios sorted on past volatility keep their order out of sample; in China Blitz, Hanauer and van Vliet 2021).
    Among names with no expected edge these are the likeliest to stay near where they are. The same research found the
    least volatile stocks earned about the market's return with less risk ("lower risk without lower return"); they
    move less than the market both ways (low betas: Baker, Bradley and Wurgler 2011), so in a strongly rising year the
    list trails and in a falling one it falls less. What it doesn't promise, as the report says (the stage review's
    first finding): that a single Hold moves less than its index (a single stock rarely does: on 2026-11-02 every US
    and HK Hold and 8 of the 10 CN Holds had a higher 1-year volatility than their index), or that it holds its price
    over a year: daily volatility misses a steady slide (中国旺旺 −46% in a year at 29%), which the card's 风险 line names
    when the fall is 30%+ in 6 months. So the report words Hold as 评分居中、不偏涨也不偏跌、股价较稳, not "in line with
    the market", and says the 10 together moved less than the fund but lagged strong markets (stage 7: "fell less"
  went, as each held year's fall doesn't bear it out in the US and HK: US median −8.9% against SPY's −8.3%).
  - Why the 400 largest and 2 a sector, as Sell: names an investor is likely to know or hold, and the steadiest prices
    cluster in a few sectors (banks, utilities). HK (stage 17b; the lists check of 2026-11-15, F1): a count of 400
    cuts CN's and the US's ~800 scored names in half and HK's ~396 not at all, so HK's Sell drew micro caps (7 of 10 on
    2026-11-15 ranked 286th-398th by size; four worth HK$4-8bn, five listed in 2024-25), the bottom of value, quality
    and safety at once after stage 17. HK's field is now the band Buy already uses (Hang Seng's LargeCap and MidCap,
    the top 95% of HK-listed value; 212 names on 2026-11-15, from about HK$19bn): no new number, and the same reason,
    names an investor is likely to know. CN and the US keep the 400 largest (their 800-name fields are large and mid
    caps already); why not the screen: a name likely to fail, or with the largest
    accruals, isn't expected to be stable.
  - Why not the 10 closest to the median score: a score's distance from the median says nothing about how a price will
    move, and it changes with every small move of the score.
  - On 2026-11-02 (the evening build): CN 中国核电, 平安银行, 兴业银行, 中国交建, 青岛啤酒, 国货航, 中国中车, 光大证券,
    上汽集团, 招商公路 (1-year volatility 16-22%); US Royal Bank of Canada, Xcel, TC Energy, Bank of Nova Scotia,
    McDonald's, Procter & Gamble, Illinois Tool Works, Pfizer, Canadian National, Ventas (16-23%; in the US rebuild an
    hour later Costco, its score rank 321 after one more company's Yahoo figures arrived, took Procter & Gamble's
    place: the middle fifth starts at 318); HK 交通银行, 招商银行,
    中国电信, 光大环境, 信和置业, 中国中车, 中国神华, 中国飞鹤, 中国旺旺, 福耀玻璃 (19-29%). Score ranks 323-470 of 796 (CN),
    336-469 of 794 (US), 163-223 of 390 (HK).
- **Sell (stage 17; CN since stage 29, below):** the 10 most expensive, lowest-quality and most distressed in Hold's
  and Sell's field (CN and the US the 400 largest; HK the top 95% of HK-listed value, stage 17b), at most 2 per
  sector, not a buy or a buy's bench, not in momentum's top fifth (stage 17d, below) (lists.sells, lists.junk): in the
  US and HK the lowest mean of three percentiles, the value family,
  the quality family and safety (1 − the percentile of Campbell-Hilscher-Szilagyi's failure logit, signals.distress,
  among the market's names outside the financial sector; missing, as for that sector, at the middle, as a missing
  component is); ties to the smaller free float. A current Sell kept within the buffer, counted after the cap (above).
  The card's 为什么卖出 gives (beside the grades) the failure logit's place when in the riskiest tenth (stage 17b:
  综合风险（亏损、负债、股价波动和下跌）在全市场非金融股中排前 N%), the two weakest value and quality components and the
  risks; a hard red flag only adds to it.
  - **CN: the A-share model's short side (stage 29; the evidence review of 2026-11-28, part 1).** In CN, Sell's measure
    is the mean of two percentiles, the lower the more a Sell: E/P on the 扣非 TTM profit among the scored market
    (c_ep; reported profit where 扣非 is missing; among the peers until 2026-11-29, below; a loss on its normal year's
    profit since stage 43, lists.cn_ep, below),
    and 1 − the percentile of abnormal turnover among the scored market (universe.abnormal_turnover: the last 30 days' average daily share turnover over
    the last 365 days', on the days traded, at least 10 and 120 of them; a day's share turnover is the 通达信 volume
    over that day's tradable A shares, Eastmoney's FREE_SHARES_A; the history reads Baostock's turn, the same ratio);
    either missing sits at the middle. The
    quality family and the failure logit are out of CN's Sell. Kept as they are: the field (the 400 largest), 2 a
    sector, momentum's top fifth off Sell, the buffer, the review calendar, and the buys' failure screen.
    - Why. Liu, Stambaugh and Yuan ("Size and value in China", JFE 2019; NBER w24458; A-shares 2000-2016 without the
      smallest 30%, whose shell value distorts prices) find E/P China's value measure: it subsumes B/M and C/P, and their
      E/P factor VMG (1.14% a month) explains the ROE and volatility anomalies. What that model leaves is abnormal
      turnover, the last month's share turnover over the last year's (1.28% a month, t 2.86); their fourth factor PMO
      (long the low, short the high, 12% a year) explains all ten anomalies they test. Their reason: individuals held
      88% of free-float shares in 2015 and shorting is costly, so optimism shows as trading and overpricing persists.
      Li, Liu, Liu and Wei ("Replicating and digesting anomalies in the Chinese A-share market", Management Science
      2024; 469 anomalies, value weights, 2000-2019) find level profitability (quarterly ROE) and B/M insignificant and
      CH-3, CH-4 and the q-factor model the best fits; in the non-SOE sample after 2007, CH-4 and the q-factor model.
      Out with the quality family: in China ROE and volatility carry E/P's information (LSY). Out with the failure
      logit: the distress anomaly exists in developed markets, not in emerging ones (Eisdorfer, Goyal and Zhdanov,
      Financial Management 2018), and the logit's falling-price input marks the losers China's reversal favours (LSY:
      past returns reverse over every window).
    - Why both are ranked across the scored market (your OK of 2026-11-29). LSY split the whole universe, after the
      smallest 30%, into E/P groups (top 30%, middle 40%, bottom 30%) crossed with two size groups. The text
      describes no industry adjustment (a search of it finds industries only as test portfolios, PDF page 15). Loss-makers are kept as growth stocks (footnote 14; about 15% of their universe), and PMO
      is built in precisely the same manner with abnormal turnover in E/P's place (NBER w24458's text, the factor
      section, PDF page 14, and section 7, PDF page 22; E/P on 扣非 profit: their online appendix). Our percentiles
      are over the 800 largest scored, with no size split. Stage 29 took E/P from the score (p_ep, within the sector)
      because its item said so, not because the source does. That made the dearest banks Sells: on 2026-11-29 ICBC
      (PE 8.5) and CCB (9.1) against the banks' 6.6, both cheaper than 92% of the market and both Buys in HK. The cap
      of 2 a sector stays.
    - The limits. LSY's sample ends in 2016 and Li et al.'s in 2019; both test 1-month holding returns, while the
      rating is reviewed monthly and the 预期 line holds names 12 months. Li et al. find share turnover itself
      insignificant (RMB volume is), and note the contrast with PMO. The field (the 400 largest of ~5,000 A-shares) is
      far above LSY's shell-value bottom 30%.
    - The cards. 为什么卖出 names each of the measure's two parts that reads as a reason (below the middle): E/P
      with the scored market's median P/E (扣非市盈率在全市场偏高（PE 94.4，全市场一般 PE 26.4）, or 近 12 个月扣非亏损，全市场一般 PE 26.4) and the trading surge (近一个月换手率是过去一年平均的 1.7
      倍（全市场一般 0.8 倍）: the scored market's median beside it, as the whole market's turnover moves too); no
      failure-risk line. Page 1 says A 股是市盈率高、近一个月交易比平时活跃的, the CN Sell heading 市盈率高、近一个月交易
      比平时活跃的, the back page the rule with its sources and limits.
  - **Stage 43 (2026-12-04; BACKTEST.md section 43): the evidence, losses and each market's rule.**
    - The reproduction. LSY's VMG and PMO rebuilt as built (the paper read in full: section 5.1, 7.1, appendix A) on
      every A-share's month ends 2019-2026 match the authors' published CH-4 series (2000-01..2021-12) over the 35
      months both have: VMG correlation 0.994 on the latest quarter's 扣非 profit (0.972 on the year to date, 0.955 on
      the trailing 12 months), PMO 0.989, the market 0.996. Footnote 14 of the earlier reading is right: losses sit in
      the growth leg, all alike.
    - The table of steps (Sell side less its field, points a year, 1 month / 12 months): the paper E/P −4.2 / −2.0,
      turnover −3.9 / −1.2 → the 800 largest +0.2 / +2.0 and −0.1 / +0.2 → the 400 largest +1.3 / +2.4 and +0.6 / +1.1 →
      equal weights +1.6 / +2.1 and −0.7 / +1.1 → no size split +1.0 / +1.7 and −1.2 / +0.7 → our inputs (TTM, 30/365
      on tradable shares) +2.8 / +2.3 and −2.3 / +0.4 → the two ranks averaged, weakest 30% +0.9 / +1.2 → 10 names
      −4.0 / +1.8 → 2 a sector −7.4 / +2.7 → momentum out, the buffer (the live list) −7.0 / +4.7 → against CSI 300 +8.8
      (the 400 equal-weighted +4.1). The companies remove the paper's effect; the 12 months turn the list's lag into a
      lead; the rest is within the noise; the right tail carries the lead (without each year's top 5%: −1.6).
    - Every variant tried: E/P's profit three ways (above); the steps above for CN; the same steps from the group to the
      fund for the US and HK; the live list's typical name (+3.4), without the top 5% (−1.6), 200 random lists (3.5% as
      good); losses four ways (by size +4.7, tied +5.2, normal year +3.8, normal year for all +3.2); the same steps on
      the rule since stage 43 (its list +3.8 over 12 months, −9.6 over one); six broad loss and
      cyclical groups; six CN candidates and four each for the US and HK, each as its weakest tenth, without momentum's
      top fifth and as its 10 names, in two halves. All in BACKTEST.md section 43.
    - Losses (the fix). A loss can't be ordered by E/P: a deeper loss for the price is a cheaper stock on sales and book
      (S1), and a cyclical's trough year isn't its normal price. A loss-maker is ranked on its normal year's profit over
      its value (c_ep8, the score's ep8: the 5-8-year average ROA × today's assets; Damodaran, Investment Valuation
      ch. 22, normalizes when the current year isn't a normal one; Anderson and Brooks 2006 on the long-run P/E); a
      loss-making normal year, or none (under 5 fiscal years: the trailing year is still a loss), sits at the bottom,
      tied (LSY's sort). In the history the list's lead over the field goes from +4.7 to +3.8 (without each year's top
      5%: −1.6 to −2.6, t −2.1) and its loss-makers from 64% to 34%; loss-makers with a profitable normal year did
      as the field (+0.0), with a loss-making one −2.6, cyclical loss-makers +3.8, other loss-makers −2.8 (none
      significant). The card: 近 12 个月扣非亏损，按正常年份利润 PE 8.3 / 正常年份也亏损 / 没有足够年份的利润算正常年份.
      Kept: E/P on TTM and turnover over 30 and 365 days on tradable shares (step 5 moves within the noise; TTM is the
      year's profit the 12-month rating looks at, the tradable base is stage 29's reason), and the two ranks averaged
      (one list needs one order; equal weights as the score's).
    - The rule for each market, chosen as entry 43(d) says. Candidates named before they ran, with sources: CN the live
      measure, LSY's value leg alone (E/P on the latest quarter), its turnover leg alone (20/250), both on the paper's
      inputs, the live measure with the loss fix, and the whole score's weakest tenth (S&P DJI, "Harnessing
      Multi-Factor Strategies Close to the Core", 2021); the US and HK the live measure, the whole score, the value
      family and the quality family (safety alone can't be tested: the history has no failure logit). The rule set
      before they ran: a group shows its names lag when, in the earlier half of the cohorts, its mean and its typical
      name are both below the field's; the one that lagged most is checked once on the later half; the page calls the
      names expected to lag only if it lags there too. Result: CN and HK, no group lagged in the earlier half; the US,
      the quality family's tenth lagged most (−5.1, typical −4.9) and led in the later half (+5.7). The US's live 10
      names lagged in both halves (−1.4, −4.6), its group didn't: the draw's lag (momentum's exclusion), not the
      measure's. The halves point opposite ways in all three markets, and neither was unseen (the review ran it all).
    - The decision. Each market keeps its rule (CN with the loss fix): no candidate has better evidence, and the rule
      changes only for a fault or new evidence (rule 12). The page doesn't call the names expected to lag: 卖出 =
      规则排在大公司里最弱的 10 只，历史检验没有证明它们会跑输大盘 (page 1, the summary, each heading 规则排最弱（未证明会
      跑输）, the review's card), each market's note says why (report.SELL_NOTE), and the back page has the evidence. The
      rating stays 卖出 and the list is still shown (rule 4). Stage 45: report.SELL_NOTE is now
      expectations.SELL_NOTE, folded into Sell's 预期 paragraph, and the US sentence rests on stage 44's frame (on it the
      US's 10 names no longer lag in both halves: +13.5 then −1.0 against the field; no weakest tenth does).
  - **The financial sector's leverage (stage 17b; the lists check of 2026-11-15, F4).** Six US names outside the
    score's financials carry liabilities that are their product or their clients' money: Ares (71% of assets,
    consolidated funds), KKR (81%, Global Atlantic), Apollo (93%, Athene), Ameriprise (97%), Carlyle (77%), Equitable
    (100%, a life insurer). The failure logit put Ares, KKR and Apollo in the riskiest 12-14%, and Ares was Sell #4
    with a card saying 负债率 71% and a failure-risk place, neither about its own debt; BlackRock already counted as a
    financial through Nasdaq's broker industry, so the line was uneven. For the two measures that read leverage, the
    failure logit and debt ÷ assets (the quality component and the card's 负债率 risk), the whole financial sector is now
    "not applicable", at the middle (universe.fin_sector); the rest of its scoring stays.
    - The evidence. Fama and French (JF 1992, p. 429, section I.A) use "all nonfinancial firms" and exclude financial
      firms because the high leverage normal for them "probably does not have the same meaning" as for others, where
      it more likely indicates distress; they give no SIC codes (SIC 6000-6999 is the later convention, as in French's
      industry definitions). Ohlson (JAR 1980) fitted his failure score on US industrial firms only (105 failed, 2,058
      others, 1970-76, as Skogsvik and Skogsvik 2013 summarize it; his own exclusion wording not read). Campbell,
      Hilscher and Szilagyi (read in the NBER working paper w12362, July 2006, of the JF 2008 article: section 3, p. 17,
      and the appendix) state no exclusion: their sample is every CRSP firm with COMPUSTAT data, financials included.
      They report that Shumway's and Chava-Jarrow's model behaves differently in the finance, insurance and real estate
      sector, with a lower intercept (fewer failures at the same values) and a more negative coefficient on profit, and
      find "no strong evidence of sector effects" in their own model. So CHS don't require leaving financials out;
      the screen leaves them out because Quantitative Value, its source, has no financials, as Ohlson's sample and
      Fama and French's tests have none. A ranking has no sector intercept, so pooled in, every bank, insurer and fund
      consolidator would rank among the likeliest to fail on liabilities over market value alone, the overstatement
      CHS's lower FIRE intercept shows in the simpler model. 17b keeps CHS's model and Quantitative Value's exclusion
      and moves the line from an industry list to the sector.
    - Where the line is. CN 申万 银行 and 非银金融 (unchanged: the score's financials are that sector already); HK
      Eastmoney's 金融 sector (adds 香港交易所, whose liabilities are mostly clearing members' margin, and 中国信达); US
      SEC SIC 6000-6499, finance and insurance (adds 16 names: the asset managers Ares, KKR, Apollo, Blackstone,
      Carlyle, Ameriprise, T. Rowe Price, Franklin, Invesco; the insurance brokers Marsh, Aon, Gallagher, WTW, Brown &
      Brown, Erie; Equitable). Not the whole division to 6999: that also holds real estate (65xx), REITs (6798) and
      royalty holders (6792, 6795: Texas Pacific Land, Royal Gold), 36 more US names whose liabilities are borrowings
      against their own assets, the leverage the failure model is meant to read (a REIT's mortgages and bonds). CN's
      and HK's financial sectors leave real estate out too (申万 房地产, HK 房地产), as GICS has since 2016 and the
      US census's NAICS does (sector 52, Finance and Insurance, apart from 53, Real Estate). The reason is the kind of
      liability; the measurement only shows what the wider line would do: with 6999, Prologis (debt 42%, low among
      REITs) loses its debt component and leaves US Hold on 2026-11-15 (score rank 531); with 6499 no REIT moves. Left
      outside the line too: SIC 67's investment offices (6726 closed-end funds and business development companies,
      6799), none of them in the US universe on 2026-11-15 (Ares Capital has no SIC), and Annaly (6798).
    - What it changed on 2026-11-15: Ares leaves US Sell (its measure 0.097 → 0.218), Rocket Lab takes its place.
      Only the 18 names' own scores move (US Ameriprise's score rank 82 → 30, Apollo 738 → 663, Marsh 230 → 176; T.
      Rowe Price 34 → 71 and Erie 354 → 444, whose low debt no longer counts for them; HK 香港交易所 250 → 203);
      Equitable leaves the 5% failure screen and Flex takes its last place. No Buy changes.
  - **The card's risk line (stage 17b; F6).** Each Sell card opened with 财务困境概率在全市场非金融股中排前 N%, for the
    riskier half: Snowflake (前 9%) generates cash, Constellation earns $3.5bn, several HK names hold more cash than
    their liabilities, and a reader takes it as "may go bankrupt". Among the 800 largest the logit's spread comes
    mostly from leverage, volatility and price-to-book (the check's 5th-95th percentile ranges). It now says what it
    weighs, 综合风险（亏损、负债、股价波动和下跌）,
    and only in the riskiest tenth, Campbell, Hilscher and Szilagyi's short leg (their long-short holds the safest
    tenth against the riskiest, and their portfolios split that tenth into the 90-95th, 95-99th and 99-100th
    percentiles); page 1 says 又贵、质量又差，或财务风险高, and the Sell heading 又贵、质量差或财务风险高的. The
    back page keeps the measure's source line. On 2026-11-15 the line shows on 5 of CN's 10 Sell cards, 5 of the US's,
    2 of HK's (all 10 before).
  - **Momentum's top fifth isn't rated Sell (stage 17d; the lists check of 2026-11-15, F5).** Stage 17 left momentum
    out of Sell's measure, so a name in its sector's strongest momentum could be rated Sell on value, quality and the
    failure logit alone: on 2026-11-15 (stages 17b and 17c's code) 6 of the 10 US Sells had a momentum family of 0.63
    or more, three in its top fifth (Bloom Energy 0.93, Moderna 0.88, Lumentum 0.88), and CN's 昆仑万维 (0.82) and HK's
    威华达控股 (1.00) were there too. What each source says about expensive, low-quality stocks with strong momentum
    (each read in full: the FAJ article in AQR's copy, the others in their NBER working papers or the publisher's open
    copy):
    - Asness, "The interaction of value and momentum strategies" (FAJ 1997; US NYSE, Amex and Nasdaq stocks, 1963-94;
      value-weighted quintiles on NYSE breaks, sorted independently on the 12-month return without the last month and
      on industry-relative book-to-market or dividend yield; Table 4). Value's spread among the winners' quintile is
      0.13% a month (t 0.65), against 0.69-0.97% (t 3.4-4.9) in each of the other four. In the dearest fifth the
      winners earned 1.50% a month, the losers 0.03% and the cheapest fifth's winners 1.62%: the expensive winner sat
      with the best of the 25 cells, the expensive loser at the very bottom. By dividend yield the same (Table 5: 0.15%
      among the winners, t 0.74; it "does not work at all" there). His reading: winners, whatever their book-to-market,
      are "not generally distressed", so the distress value may stand for is absent among them, and no stigma attaches
      to recent winners. The study is price momentum and value; it has no quality or failure measure.
    - Daniel and Moskowitz, "Momentum crashes" (JFE 2016; read in NBER w20439; US 1927-2013, value-weighted deciles of
      the 12-month return skipping a month; Table 1, section 2.3). The winner decile earned 15.3% a year over bills
      against the market's 7.7%, a CAPM alpha of +7.5% (t 5.1); the loser decile −14.7% (t −6.7). The crashes come
      "mostly" from the short side: in July and August 1932 the losers rose 232% and the winners 32%, from March to May
      2009 163% and 8%; the losers' option-like beta appears only in bear markets. The winners carry the more negative
      skew (−0.82 a month) and trailed the market in the 2009-13 rebound. So weak momentum is a poor reason for a Sell
      (stage 17's reason), and strong momentum is the side that has beaten the market, the rebound after a crash apart.
    - Stambaugh, Yu and Yuan, "The short of it: investor sentiment and anomalies" (JFE 2012; NBER w16898; 11 anomalies,
      US 1965-2008, extreme value-weighted deciles; Table 3). The anomalies' profits come mostly from their short legs
      after high sentiment, the overpriced side. Momentum's long leg, the winners, earns a three-factor alpha of 0.66% a
      month after high sentiment and 0.60% after low (t 3.6 and 3.5), the largest and steadiest long-leg alpha of the
      eleven (the others' −0.03% to 0.49%): the winners are not among the overpriced the paper finds; the losers are.
    - Stambaugh, Yu and Yuan, "Arbitrage asymmetry and the idiosyncratic volatility puzzle" (JF 2015; NBER w18560;
      section 2.1). Their mispricing measure is a stock's average rank on the same 11 anomalies, momentum one of them
      (the 6-month return skipping a month, a high return ranked underpriced); the most overpriced, the short leg, have
      the highest average ranks, and averaging the ranks widens the extreme deciles' spread by 62 basis points a month
      over combining the eleven strategies' returns, 58 of them in the short leg. The published combined short leg weighs a strong past return against a stock; ours, without momentum,
      didn't.
    - Asness, Frazzini and Pedersen, "Quality minus junk" (RAST 2019; Table 4). Quality is profitability, growth,
      safety and payout, with no past returns. QMJ loads −0.09 on momentum in the US (t −4.3) and 0.00 globally, and its
      four-factor alpha, with momentum as a factor, is 0.60% a month (US) and 0.61% (global): junk lags apart from
      momentum, which earns its own premium beside it. Junk with strong momentum isn't tested.
    - Novy-Marx, "The other side of value" (JFE 2013; sections 3 and 4). Profitability and value combined are
      "essentially orthogonal to momentum", and his four-factor model keeps momentum a factor of its own beside
      industry-adjusted value and gross profitability (it prices Campbell-Hilscher-Szilagyi's failure strategy through
      profitability). In that model an expensive, unprofitable winner carries the momentum premium too.
    - The decision: a name in its sector's momentum top fifth (grade A: the family above 0.8) isn't rated Sell. The
      evidence cuts one way. Weak momentum is no reason for a Sell (Daniel and Moskowitz); strong momentum is a reason
      against one: among the top momentum quintile value doesn't separate returns (Asness), the winners have beaten
      the market over 87 years (Daniel and Moskowitz) and after high and low sentiment alike (Stambaugh, Yu and Yuan
      2012), and the published combined short leg counts momentum (2015) while quality minus junk and profitable value
      leave it a premium of its own. Why the top fifth: it is where Asness found value's edge gone, while in the fourth
      fifth it is intact (0.69%, t 3.4); a wider cut would keep off Sell names the evidence leaves on it. It is the
      score's grade A, the reader's own scale. Why a screen and not momentum inside junk(): a momentum term in the
      measure would also rank losers higher on Sell, which stage 17 left out for Daniel and Moskowitz's reason; the
      screen acts on the winners' side only. It mirrors the buys' screen (the 5% likeliest to fail can't be a Buy):
      one family's extreme keeps a name off one rating; and like that screen it is a protection, not a rank, so it
      isn't buffered (a current Sell that reaches momentum's top fifth leaves). Keeping stage 17's rule was the other
      option: it rated Sell the names the published research finds least likely to lag. Decided from the papers, not
      from the lists or the history; the cut is Asness's quintile, not any name's figure (Snowflake, 0.63, is grade B
      and stays).
    - Limits. Asness's interaction is US price momentum, 1963-94, and he tested value, not quality or the failure
      logit (his reason, that winners are rarely distressed, speaks to the failure logit's side). The score's momentum
      family is each market's momentum evidence (US and HK the 12-1-month return, profit and revenue growth and the
      revisions; CN the SUE, growth and revisions, as the price trend hasn't paid in A-shares: "The score"), and the
      rule follows the family as the score defines it, a third of every score on the same evidence; in CN it rests on
      earnings momentum (Chan, Jegadeesh and Lakonishok 1996) without a published interaction test there. A name near
      0.8 can cross it from day to day, as a name near the buys' screen can; since stage 22 it is applied only at the
      month's review (the review calendar, above).
    - What it changed on 2026-11-15 (the snapshot re-scored by the build's own path with 17b's and 17c's code, the
      previous ratings from data/picks.csv, before → after; value / quality / momentum families, the failure logit's
      place among the market's non-financials):
      - CN: 昆仑万维 out (momentum 0.82: profit +100% and revenue +54% year on year, its SUE −2.1); 光库科技 in (0.04 /
        0.20 / 0.76, failure top 25%; its price up 91% in a year, which CN's momentum family doesn't use).
      - US: Bloom Energy (0.93; up 131% over the 12-1 months), Moderna (0.88; up 807%) and Lumentum (0.88; up 295%)
        out. In: Cardinal Health (0.51 / 0.02 / 0.75; failure top 9%), MercadoLibre (0.11 / 0.46 / 0.39; top 6%) and
        Ares (0.08 / 0.08 / 0.08; a financial, so its failure logit sits at the middle since 17b, now a Sell on value
        and quality alone): Ares is 11th of the capped order and on 11-14's list, so the buffer keeps it ahead of
        Rocket Companies (10th). Snowflake (0.63), Constellation (0.65) and Carvana (0.71) stay: grade B. By junk()
        the three in are weaker Sells than the three out (0.208-0.218 against 0.063-0.120): the cost of the rule,
        whose reason is that junk() doesn't see momentum.
      - HK: 威华达控股 out (1.00; up 469% in a year); 地平线机器人 in (0.06 / 0.32 / 0.45; failure top 33%).
      - Buy and Hold are unchanged in every market; the five names out of Sell are rated nothing (score ranks 658-727
        of ~790, 威华达控股 317 of 396: far below Hold's band, 40-60% from the top).
  - Why (the method review of 2026-11-13, finding S3): until stage 17 Sell was the score's 10 lowest, and the score
    holds momentum, so its bottom is the year's losers. Losers rebound sharply when markets turn (Daniel and Moskowitz,
    "Momentum crashes", JFE 2016: the published reason; the history only showed the same, Sell beating the fund on
    average: before stage 16 CN +3.0%, US +1.5%; after it CN +3.4%, US −1.7%, HK +3.2%, BACKTEST.md sections 24, 26). A Sell should be a name expected
    to lag for a reason that persists, and the published short sides are the expensive and the poor-quality: the short
    leg of Novy-Marx's profitable value ("The other side of value", JFE 2013: the most expensive, least profitable
    stocks earn the least, and combining the two ranks sorts better than either), of Asness, Frazzini and Pedersen's
    quality minus junk ("Quality minus junk", RAST 2019: junk, the low-profitability, low-safety and low-growth side,
    trails, and their safety includes the Ohlson and Altman failure scores), and Campbell, Hilscher and Szilagyi
    ("In search of distress risk", JF 2008: the stocks likeliest to fail have earned abnormally low returns, the
    distress anomaly). The value and quality families are the score's own, so a Sell is judged within its sector as a
    Buy is; the failure logit is the one the buys' screen already uses (one estimate across markets, CHS's sign and
    weights; in CN and HK it ranks the same signs of distress without an estimate of its own there).
  - Why not the accruals (sta) as well: they enter quality already as its cash backing (profit not backed by operating
    cash), and Sloan's accrual effect has faded in large caps since its publication (Green, Hand and Soliman,
    "Going, going, gone?", Management Science 2011); the 400 largest are large caps.
  - Why equal thirds: the score weighs its families equally for the same reason (no published weights to prefer), and
    Novy-Marx combines his two ranks equally.
  - On 2026-11-13's snapshots (before, the score's bottom; after, the new rule without the week's buffer; #: the place
    among the 400 largest on the new measure, value / quality / momentum family percentiles, the failure logit's place
    among the market's non-financials; stage 17's own figures, before 17b):
    - CN in: 中国东航 (#1; 0.03 / 0.03 / 0.21; failure top 1%: a loss, debt 88%), 芯原股份 (#2; PB 22, down 56% in 6
      months; top 1%), 江淮汽车 (#7; momentum 0.82, so the old score put it 626th of 794; top 1%), 晶科能源 (#9),
      东阳光 (#13), 昆仑万维 (#16; momentum 0.80). Out: 南方航空 (#4, but 交通运输's two places went to 中国东航 and
      中国国航), 芯源微 (#10, 电子's two to 芯原股份 and 中科飞测), 通威股份 (#21), 迈为股份 (#31), 赛力斯 (#44: value 0.41),
      中控技术 (#73: failure top 48%): each at the old score's very bottom on momentum (0.02-0.17). Kept: 中国国航, 百利天恒,
      中科飞测, 上纬新材.
    - US in: Bloom Energy (#1; P/E 115, EV/EBIT 107; momentum 0.90), Rocket Lab (#2; P/S 53, a loss), Snowflake (#3;
      8-year return on assets −15%), Moderna (#4; a loss), Constellation Energy (#5), Carvana (#8; EV/EBIT 401),
      Lumentum (#10; a loss). Out: Vistra (#12), Rocket Companies (#15), Tesla (#26: quality 0.42), Enbridge (#27),
      Intel (#40), Spotify (#66: quality 0.39, failure top 57%), SLB (#93: failure top 81%). Kept: Ares, Roblox,
      Boeing. The new names are the expensive, loss-making or thinly profitable names the old score's momentum held
      up (0.58-0.90); the old ones had fallen (momentum 0.02-0.49) and are less likely to fail.
    - HK in: 博泰车联 (#1; failure top 2%), 黑芝麻智能 (#2), 蔚来 (#5), 英诺赛科 (#9), 映恩生物 (#15), 融创中国 (#16; debt
      95%, failure top 1%). Out: 小鹏集团 (#6, but 非日常生活消费品's two places went to 博泰车联 and 蔚来), 山东黄金 (#27),
      德康农牧 (#31), 中国光大控股 (#46), 晶泰控股 (#50), 理想汽车 (#51), all at momentum 0.02-0.10. Kept: 中国东方航空,
      亚盛医药, 极智嘉, 钧达股份.
  - What it can't promise: the history can't test it (BACKTEST.md section 27: without the failure logit there, and with
    only today's listings, the dead companies such a list exists to catch are missing). The report says so.
- **No holdings check (stage 5).** Until 2026-11-02 the lists included a check of your holdings by NAPS's 12-month rule
  (data/holdings.csv and `hold`), then a neutral hold rating of the names sent to you. You said it is not our concern
  ("this has nothing to do what i hold in my portfolio"): both are removed, with the holding rule. How you split your
  money between the list, funds and bonds stays yours.
### Cards
- The price; the rank; the three grades A-E (fifths of each family; four until stage 16); one line on why it's there (its two strongest
  components in words, with the figure); the key risk (a loss, heavy debt (70%+ of assets, the SASAC warning line; not
  the financial sector, stage 17b) or a 30%+ fall in 6 months, else its weakest component); the cost of one board lot (CN 100 shares, US 1
  share, HK the board lot from HKEX's List of Securities, verified 2026-10-24: Tencent 100, HSBC 400, China Mobile 500,
  AIA 200); the re-check date (12 months on, the rating's horizon: "Lists"); what the company does in one line (stage
  4, "Report"). A buy's share of the money (5%, the same for every buy) is in the list's heading. Stage 5: every
  rating's card has all of this; why it's there is 为什么买 (the two strongest components) on a Buy, 为什么持有 (its place
  in the market's score and its 1-year volatility) on a Hold, 为什么卖出 (the weakest components and the risks) on a
  Sell. A ratio is worded by its side of the peers' median (同行中市盈率低 / 高), cash backing, momentum, the SUE,
  the revisions and the growth figures by their sign (the revisions as the estimate's 3-month change).
- From stage 2: the review's line (审核：… for a hard red flag, 市场可能在担心 … with its quoted source, or
  审核进行中 / 审核暂不可用; a clean review says what it read, stage 7: 近期公告、新闻和定期报告未见重大风险, or 近期公告和新闻…
  for a name whose latest report wasn't cut: a Sell name, or one still waiting for its report to be read) and the AI note (one sentence, words only). Stage 4: a soft concern shows the
  first one found, with 等 N 条 when there are more (a card has room for one; the rule and the findings are unchanged).
- Replaced by "What to expect" below (stage 45); kept for the reasons. Before: each market section opened with its 预期
  line: from the history run, the 20-name portfolio's average 12-month return
  over the index fund, the share of 12-month windows it beat the fund, its worst 12 months and each held year's own
  largest fall from a peak at month-end marks (the median year's and the worst year's, against the fund's over the same
  months; stage 7: before, the overlapping portfolio's over the whole history, which no single buyer holds; now on the
  back pages), marked as simulated; the details and the published evidence are on the back pages (stage 4). Stage 17
  (the method review's finding S4): the line also splits the lead, in plain words, into what the neutral basket (the
  对照组合: the same sector places, every name that can be bought, equal amounts) earned over the fund, the effect of
  the places and the equal amounts, and what the 20 picks added over it, the picking (CN 2026-11-15: the basket +3.2%,
  the picks −1.5%, ahead 32% of the time); the summary's line gives both figures. Until then the line credited the
  whole lead to the picks and the split was only on the back pages. Stage 5:
  under the Hold heading the Hold 10's average over the fund, their volatility against the fund's and their held-year
  falls; under the Sell heading the share of windows the Sell 10 trailed the fund, their average over it, their own
  average return and that the history leaves out delisted companies, which flatters Sell most (BACKTEST.md section
  24). Stage 17: that this history can't test the Sell list (the dead companies are the kind it picks, so the survivors
  make it look better than it is; no failure logit there, so its Sell is chosen on value and quality only), and that
  the list rests on the published research with the dead companies (BACKTEST.md section 27); the summary's line says
  卖出：模拟只含存活的公司，检验不了 (the figures are in the PDF; with them the summary ran past its size and lost the
  Hold and Sell line).

### Report (stage 4)
- The reader isn't an investment expert, so the decision comes first and the method last.
- Page 1, 今天要做什么, per market (stage 5): what the review removed and the name that took its place, the 20 buys by
  name with the amount and the date they are held to, what changed since the market's last report sent to you before
  today (data/sent.csv; counts, and the names gone when 8 or fewer), the 10 Hold and the 10 Sell names, the 预期 line in
  one sentence for all three; then a five-line guide (the three ratings in plain words, relative to the market and
  without anyone's portfolio, and that a rated name changes only when it falls well past the cut (stage 17); the three
  lists, Sell as the expensive, poor-quality and distressed (stage 17); the grades in words; the review; no guarantee).
- Market pages: the 预期 verdict, table and note ("What to expect", stage 45); the money one board lot of every buy takes at equal amounts (stage 7:
  the dearest lot over its share of the money, 5%: on 2026-11-07 CN 89.6 万元 for 中际旭创's, US 2.85 万美元 for
  ASML's, HK 86.0 万港元 for 长飞光纤光缆's; arithmetic, worded as not advice); then each buy's card (rank, name, ticker,
  sector, price, one-lot cost, re-check date; the business line; the grades; 为什么买; 风险; the review's finding,
  "审核：近期公告、新闻和定期报告未见重大风险" on the risk line; the AI note), 新 on a name new since the last report; 审核剔除 and your vetoes; then Hold and Sell, each opening with
  its 预期 paragraph, as cards with the same fields (为什么持有, 为什么卖出; stage 5).
  US cards are named by Eastmoney's Chinese short name (美光科技), with the English name beside it.
- Back pages: how the score and the lists are built, the three ratings (stage 17: Sell's rule with its sources, why
  weak momentum doesn't count and (17d) why momentum's top fifth isn't rated Sell, and the buffer), the review rules, where the words come from, the 预期 details (the 10 and 5
  name ranges, the overlapping portfolio's largest fall, families running against the research) and the published
  evidence.
- The business line (verified 2026-11-01; all 200 names of the day found, CN 72, HK 62, US 66):
  - CN: Eastmoney's F10 company table RPT_F10_BASIC_ORGINFO, MAIN_BUSINESS (主营业务, often a short list of products:
    卫星化学 "(聚)丙烯、丙烯酸及酯、乙二醇…的生产和销售"); HK: RPT_HKF10_INFO_ORGPROFILE, MAIN_BUSINESS ("主要从事保险业务");
    the profile where either is blank. One call per market for the lists' names (codes `in (...)`, ~1 s). A first
    sentence up to 50 characters wide is shown as written (56 of 72 CN, 58 of 62 HK on 2026-11-02).
  - US: Eastmoney's US profiles (RPT_USF10_INFO_ORGPROFILE) often open with the state and year of incorporation
    (Allstate, Bristol-Myers Squibb, ASML) or are out of date (Sandisk's is about its spin-off), while Yahoo's
    quoteSummary assetProfile longBusinessSummary opens with what the company does ("Sandisk Corporation develops,
    manufactures, and sells data storage devices..."): its first sentences, up to 400 characters (one call a name, with
    the crumb). Eastmoney's US table gives the Chinese short names.
  - One Chinese line for a US text or a longer CN/HK one, by DeepSeek in the review's own call for the name (since
    2026-11-07; a separate call per company before): the text is given as 公司业务介绍 beside the card, ~25 characters
    asked from that text only, kept only when it is Chinese and has no figure (notes.line, notes.FIGURE), saved in the
    profiles table once written. A cached review is redone while the company still needs a line. Why not cut the long CN/HK text: the stage review found a cut at 50 characters misled on 10 of 25 lines
    (通威股份 read as a feed maker, its polysilicon and solar cells cut off; 中国国航 "主要由航空客运。"). Until the
    review has run, or without DeepSeek, a card shows the source's first sentence (cut with … past 50 characters; US in
    English, past 150).
  - Rule 2: the facts come from these sources. DeepSeek only translates and shortens a text code gives it, can't add a
    number (a line with one is dropped), and the source stays in the table beside its line. 2026-11-02: 66 of 66 US
    lines and 20 of 20 long CN/HK ones kept. data/fundamentals/<market>_profiles.csv.gz, fetched again after 180 days.
- The card's risk line says 风险 for a loss, debt of 70%+ or a 30%+ fall in 6 months, else 短板 (the weakest component,
  which isn't a risk by itself; the page 1 guide says so). A Sell card's reasons leave out a fact its weak line
  already shows (负债率高（88%） and 负债率 88%).
- "Changes" compare the buys with the last report sent to you (data/sent.csv). Stage 5 (small point (b) of the last
  review): the sender logs the buys report.build returned for the very text it sent, not reports/<day>/buys.csv, which
  a `run` finishing between the reply's build and its log could have rewritten (the file is gone). A reply that falls
  back to a report built earlier (the reviewed build failed) logs nothing: which list that file holds isn't certain.
- The WeChat summary (stage 5): the three ratings in one line, 审核剔除 with the replacement, then per market the data
  date, the 20 buys by name (US: the ticker and the Chinese short name, else the English name without Inc, Corp…; （新）
  on a new name), the change counts with the names gone, the 10 Hold and the 10 Sell names, the review's hard findings
  on Hold and Sell names, the 预期 line, and a last line pointing to the PDF. Over 3,600 bytes (90% of WeChat's 4,000),
  first the gone names become a count, then the 新 marks go, then US Hold and Sell keep only their tickers (a US name
  without a Chinese short name is long), then 预期 keeps only the buys' part, then US Hold and Sell become counts, then
  every market's; cutting whole lines from the end (fit_bytes) stays the last guard. The test data (CN and HK names
  five characters, three gone names a market): with US names in Chinese every name shows (3,542 bytes); with every US
  name in English, Hold and Sell go by count (3,176).
  2026-11-02 (11-01's lists, marked not updated): 3,244 bytes, the re-check names as counts; the test data (every US
  name long and in English) 3,617 bytes, and 3,620 with 12 sells in each market (tests/test_report.py).

### The history run (stage 1, once)
- On the existing month-end frames (CN 2019-01.., US 2018-01.., HK 2016-10..): each month's 20-name portfolio in equal
  amounts, held 12 months with a round trip of costs (0.2% US, 0.3% CN, 0.6% HK), against the index fund with dividends
  (SPY, 2800.HK, 510300.SS). Also its 10 and 5 best scores, to show how much fewer names widen the range.
- Each family's top fifth against its bottom fifth over the whole sample, per market.
- Stage 3's redo: the whole snapshot is the field; free float then is market value × today's float factor (CN: the
  CSI 300's; HK: HK-listed over all shares; US: market value). The snapshots have no consensus estimates and Yahoo keeps
  no history of EBIT, debt, cash and accruals, so the history's score has no forward E/P, revisions or EBIT/EV, and no
  screen; the long-run components come from the annual reports public by each month end. The report says so. Stage
  44: the US's EBIT/EV from SEC filings as first filed (backtest/fetch.py sec-balance), and the US snapshots' books
  without the P/B history's rules (panel.us_books; BACKTEST.md section 44).
- Stage 5: each month's Hold and Sell 10 by the live rules (lists.holds, without that month's buys; lists.sells), held
  12 months the same way, with their volatility and largest fall against the fund's (BACKTEST.md section 24). Without
  the screen's inputs in the history, Hold isn't screened there.
- Stage 7: the snapshots carry no dividends, so the history's dividend yield is missing, not 0 (a 0 for every stock
  made its percentile one value per sector); the family check cuts its fifths within each peer group and month,
  weighted by the groups' share of the month's stocks; each month's list's own largest fall over its 12 months
  (month-end marks) against the fund's over the same months; a neutral basket (the same sector places, every name in
  the sector that can be bought, equal amounts within it) to split the 20 names' lead into the picks and the equal
  amounts with the places (BACKTEST.md section 25). It decides nothing.
- Stage 17: each month's lists keep the month before's names within the buffer (lists.buffered), as the build keeps
  the newest earlier report's; Sell is the live rule (lists.junk), on value and quality only, as the history has no
  failure logit (its safety part sits at the middle); a name has one rating there too (Hold leaves out the Sell names).
  It fills the 预期 lines and decides nothing (BACKTEST.md section 27).
- Stage 17d: the same Sell rule keeps momentum's top fifth off the list (lists.sells), on the history's momentum family
  (no revisions there).
- The CN frames are point-in-time by report date, with restated 扣非 figures for the companies still listed (Eastmoney
  drops delisted ones; corrected in stage 1: this line said CN had delisted names). Stage 27 (backtest/dead.py) adds
  the A-shares delisted from 2018-12 from Baostock (prices and results as published) and the HK names that stopped
  trading that Eastmoney's HK tables keep (2023 on), priced from Tencent; US delisted names have no free price, so the
  US lists' bankruptcies are put back at Shumway's delisting returns from SEC's dead filers (expect.json `dead`). The
  report says per market what its history holds (expectations.HELD).

### What to expect (stage 45; baskets.py, expectations.py)
- **Each rating, the same comparisons** (baskets.py, used by the history run and by `track`):
  - **Basket (对照组合):** the list's own sector places, every name the list could be drawn from, equal amounts within a
    sector. Buy: every name that can be bought. Hold and Sell: the large companies (lists.biggest). A sector without such a
    name is left out and the rest rescaled.
  - **Broad group (大组):** the group the names come from by the live rules, without the buffer, at the same places. Buy:
    each sector's top fifth by score among the names that can be bought. Hold: the large names in the score's middle fifth,
    not screened and not a Buy or Sell. Sell: the weakest tenth, by the rule's own measure, of the large names outside
    momentum's top fifth and the buys (stage 43's "weakest tenth"). The buys' bench stays in (track records none).
  - **Fund**, dividends reinvested.
  - So basket → group is what the measure does, group → list what drawing the 10 or 20 names adds, basket → fund the
    way of buying (S5), and no figure mixes two benchmarks.
  - Since stage 51 the broad groups are the ranking's: Buy, the names rated 买入 with a case that can be bought; Hold and
    Sell, the large names rated 持有 and 卖出. In the history the score ranks alone (entry 51 (i)). The list is read against its basket first.
- **Figures:** each held year after one round trip of costs (the fund without); the mean difference over the monthly
  formation dates, the share of them the list leads, and the typical name (the median at the weights) beside the mean.
- **Interval:** 95%, circular block bootstrap (Politis and Romano 1992; 10,000 draws, fixed seed) in blocks of 24 months.
  Neighbouring 12-month windows share up to 11 months, so their autocorrelation is about 1 − k/12 at lag k: blocks of 12
  keep about two thirds of such a mean's variance and blocks of 24 about five sixths (the arithmetic of those weights).
  The block was fixed from that arithmetic before any interval was computed. With 81-108 windows there are only 3.4-4.5
  blocks, so the interval is still narrow (S3: about 8 independent years).
- **Words:** an interval that includes zero is 还没有证明; wholly above or below, 历史上跑赢 / 跑输. Sell's verdict is
  about lagging; Hold's about differing. A figure against the fund carries its own verdict (verdict sentence, WeChat
  text, Hold and Sell paragraphs). Where a market has a concluded figure, its note says one of the nine can be chance.
- **The pages:** the market page opens with one verdict sentence for the three ratings (against the baskets, then Buy
  against the fund with the basket's own share of it), a table (the verdict, the list against its basket and the fund,
  each with the interval and the share ahead, the typical name, the broad group, the basket against the fund), and a note
  with the years covered, what the history lacks, and the Buy list's worst year and falls. Hold and Sell keep one
  paragraph under their headings (volatility and falls; Sell: its own return and the typical name against the fund, since the
  average holds the few that double: stage 51). The US page also says the ranking has shown no skill in this history, while the score's rank
  correlation with the next 12 months isn't above zero (0.009, interval −0.035 to +0.052): the published US value, momentum,
  quality and low-volatility tilts earned about nothing or lost over 2018-2026 (stage 44). The result without the
  largest winners stays off the page.
- **`track`** prints each cohort's ratings against their baskets, groups and fund month by month, and the finished
  12-month cohorts beside the history's figures with the same function; an interval needs 48 finished cohorts (two
  blocks), until then nothing is proven. The page's 实盘记录 line reads each rating against its basket, then the fund.
  The cohorts recorded before stage 45 get Hold's and Sell's baskets, not the groups (the groups follow the rules of
  their day).

### Results review (stage 2; only when you ask for a report)
The project's one AI step (2026-11-07, your words: "i can close claude code completely and still run the project,
just putting the AI part rely on deepseek token and ensure the quality"). Everything before it is code and runs
unattended (launchd: the 06:30 `run`, the keyword listener); without DeepSeek the report still goes out, marked
审核暂不可用.
The numbers can't see a fraud investigation, a going-concern doubt, an agreed takeover, or a story the market is
worried about. DeepSeek reads the stock's non-routine filings of the last 90 days (CNINFO, HKEXnews, SEC), the
passages code cut from its latest periodic report, and free headlines, at temperature 0 with a fixed checklist and
JSON out, one call per name; every finding quotes its source and code checks the quote (quotes.py). It never reads,
writes or changes a number (rule 2). The same call writes the note and the company line ("Report"). It reviews what the cards show first, in their order (every
market's Buy names (10 since stage 51), then the 10 Hold, then the 10 Sell; stage 5, small point (a) of the last
review), then the benches (the Buy's 3, the next 5 Hold names), up to 10 calls at a time, within a 20-second
budget; each review is cached per stock and redone only
for a name new to a list, a new filing or headline, or a review over 7 days old. A name not reviewed in time shows
审核进行中 and is finished in the background; if DeepSeek is down, the report goes out marked 审核暂不可用. The 06:30
build makes no DeepSeek calls.
- **Hard red flags** remove a Buy or a Hold name (the next name of its bench takes its place, of its sector first,
  listed under 审核剔除 with the reason and source: such a name is neither expected to beat the market nor to be
  stable; stage 5), and are noted on a Sell name: a regulator's investigation, a fraud finding or a
  Wells notice; a non-standard audit opinion or the auditor resigning; a going-concern doubt or a debt default; delisting
  or ST risk, or a suspension; an agreed takeover, merger or privatisation not yet completed, for cash, the acquirer's
  shares or both (2026-11-01: the rule first said "at a fixed price", which missed Kenvue, a US buy whose sale to
  Kimberly-Clark for 0.14625 of its shares plus $3.50 a share is pending: once a sale is agreed, the price follows the
  deal's terms and the acquirer, not the company's own results, and it stops trading at the closing); sanctions or a ban
  naming the company.
- **Soft concerns only annotate** (an industry downturn, a lost customer, a guidance cut, management leaving,
  litigation, a one-off gain): the card says 市场可能在担心 …. Cheap stocks carry bad news by
  nature, and that is where value pays off on average.
- **Data check:** by code, not the review: every valuation input is compared with a second source (crosscheck.py), and
  a stock whose figures disagree is dropped (rule 5). The deep dives' AI-read profit check was removed on 2026-11-07:
  in 18 reports it compared 8, 7 agreed within 0.3% and the 8th was its own unit misread; nothing since.
- The review can't be backtested (an LLM reading old news knows what happened next), so its powers stay this narrow; the
  scoreboard follows each removed name against the name that replaced it.
- **How it is built** (stage 2; review.py, passages.py):
  - Sources, gathered by the build with no DeepSeek (~60 s a market; reports/<date>/<market>_sources.json): each name's
    filings of the last 90 days from a per-stock query (CNINFO, HKEXnews' title search, SEC's filing list), routine ones
    dropped by the filing rules (events.classify), the newest 20; and headlines of the last 30 days, the newest 15.
    Per-stock queries rather than the old market-wide event feed, which only held the days the build ran (10 back;
    removed 2026-10-26). The routine rules drop bond, guarantee and auditor titles; a default, an overdue debt or an
    auditor resigning is checked first and kept as a risk filing (events.ALARM; found by the stage review).
    A US 8-K's Item 3.01 covers both a delisting or listing-rule notice and a company's own move to another exchange;
    for one, the item's text is read (fetch/filings.listing_moved) and a move with no deficiency language is routine
    (2026-11-02: Skydance's move from Nasdaq to the NYSE had been read as a hard 退市 flag from the item's title). Any
    sign of a listing problem keeps it a notice (compliance, a hearing or panel, a bid-price or listing rule, a letter
    received, a merger or Form 25: the review found a move offered as a cure for a deficiency would otherwise pass),
    and a filing that can't be read stays as filed.
  - Headline sources, verified 2026-10-25: CN and HK Eastmoney's per-stock news list (np-listapi getListInfo, biz
    web_stock_news, market 1 / 0 / 116: the 资讯 tab of its quote pages; 0.1-0.5 s a call, at most ~2 a second); US
    Yahoo Finance's RSS feed per ticker (feeds.finance.yahoo.com/rss/2.0/headline; 429 to a full browser User-Agent,
    fine with "Mozilla/5.0"). Titles only. Eastmoney's list is ~40% daily data items (margin balances, fund and Stock
    Connect flows, block trades, market roundups); they say nothing about the
    company and are new every day, so they'd redo every cached review, and are left out (news.DATA_ITEMS; 206 of
    525 CN headlines and 19 of 372 HK on 2026-10-25).
  - One DeepSeek call per name (deepseek-flash, thinking off, temperature 0, JSON): the card's own lines and the numbered
    source lines in, findings (kind, source line, quote) and the note out. A finding counts only if its quote is in a
    source line (6+ characters, or a short title quoted whole: HKEX's 「盈利警告」). Then code checks each kind (KINDS):
    - a hard kind has to name its subject in the quote: an investigation names 立案, 调查 or the like; an audit flag a
      non-standard opinion or the auditor resigning (not any director); a takeover 要约, 私有化, a tender offer... Else it
      is a soft concern;
    - a going-concern quote about a subsidiary alone (子公司, 附属公司, subsidiary; not 公司及子公司 or "the Company and
      its subsidiaries") is a soft concern (其他负面事件), on the card but not removing the name (2026-11-08, stage 7's
      review: 科达制造 left CN Buy on "关于法院受理子公司破产清算的公告" while its 9-month profit rose 66%). A group's
      subsidiary going under isn't the group failing, as a subsidiary's executive leaving isn't a CEO change (the
      management rule below); the checklist's going_concern is the company's own doubt, default or bankruptcy;
    - an audit opinion on internal control (a SOX 404 adverse opinion: a material weakness; a 内部控制审计报告's 否定意见)
      rather than on the accounts is a soft concern, 内部控制有重大缺陷或被出具非标准意见 (since stage 53 also the company's
      own finding that its controls were not effective) (2026-11-08, stage 8's review: FMX left US
      Buy on "expressed an adverse opinion thereon", which its 20-F's auditor's report says of its report on internal
      control; its accounts' opinion was clean). The hard flag is for a qualified or adverse opinion on the accounts, a
      disclaimer, or the auditor resigning: the accounts can't be relied on. A material weakness says a control failed,
      and the US studies find a small price reaction to it, not a collapse (Beneish, Billings and Hodder 2008; Hammersley,
      Myers and Shakespeare 2008); in CN its consequence, the 其他风险警示 (ST) the exchanges impose for a 否定意见 on
      internal control, comes as its own announcement and is a hard flag (delisting). What the opinion is on: the
      subject named right after the opinion word (否定意见的内部控制审计报告; adverse opinion on internal control), else
      the nearest one before it in its sentence, read from the source line the quote was cut from; none named counts as
      the accounts (quotes.about, with the subsidiary test);
    - hard red flags come only from the company's own filings; from a headline the same finding is a soft concern
      (市场可能在担心). Issuers in all three markets must disclose these events themselves (立案告知书, 退市风险警示,
      要约收购报告书, 违约公告; HKEX inside information; 8-K items), while headlines are often about another company
      or the whole market, and no name match tells them apart reliably (Micron's headlines say "Micron"; 中国太平 sits
      inside 中国太平洋; tickers like ALL are words: a name check tried in the first fix failed both ways);
    - dropped, no finding at all: a denial (不存在…, "none of … was subject to any investigation"); a suspension or
      delisting of another security (preferred shares, bonds, convertibles); a report on an offer already done (a
      sponsor's 持续督导 report, 过户, 收购结果, 已完成; a live offer that mentions its expected completion stays hard);
      a management change that isn't the chair, CEO or CFO (or an executive under investigation): ordinary directors,
      board secretaries, 副总经理, a Vice Chair and a subsidiary's or branch's executives are routine. Bare SEC 25-NSE /
      15-12B forms, which don't say which security (Comcast's and ONEOK's were their notes), are left out of the sources.
  - The bench is the next name of each sector held (stage 3); a removed buy's place goes to its sector's bench name if
    not blocked, else to the best other one, and the money is split equally again. With none left the list is
    shorter.
    The scoreboard logs each removed name (bucket removed) and the name that took its place (bucket replacement), so
    `track` shows the two side by side.
  - Your confirm verdict (`verdict CODE confirm --until D --reason "..."`) overrides the review for that name until its
    date or the next report period: a Buy or Hold name stays, and the card says 你已确认 with your reason. A veto
    keeps a name off the Buy and Hold lists.
  - Cached per stock (data/review/<market>/<code>.json); the keyword reply waits `budget` (20 s), then sends what is
    done, and a background `review` finishes the rest. `review` runs it all without a limit.
    The AI note is dropped if it holds a figure (a digit, or one in characters like 三成), so every number on a card
    comes from code, and when code rejected, dropped or changed any finding the note was written with, so it never
    names a concern the card doesn't show. Stage 4: it gives no buy, sell or hold advice (a status is code's). (A note
    is no longer written without the periodic report: the passages are in its call since 2026-11-07, which ends stage
    4's CF case, a note denying the FTC investigation its 10-Q names.)
  - Periodic-report passages (2026-11-07; passages.py; the deep-dive lane of 2026-10-26..11-07 before them): filing
    titles rarely name an agreed sale of the company, a non-standard audit opinion, a going-concern doubt or an
    investigation stated in a report (Kenvue's pending sale to Kimberly-Clark, for 0.14625 of its shares plus $3.50, is
    only in its 10-Q; the deep dives found it on 2026-11-01). The build reads the latest periodic report (CN annual,
    half-year and quarterly reports; HK's in English; US 10-K, 10-Q, 20-F, 40-F) of the Buy and Hold names and their
    benches, at most 15 new filings per market a day, cached per filing (data/passages/), and code cuts the text around
    the hard-flag words (passages.KEYWORDS: 300 characters before and 700 after the first two hits of each, 6,000 at
    most; 1-3,000 characters a report on 2026-11-07, 2-9 s a report). They are numbered source lines in the review's
    call. A hard red flag quoted from a passage must say it plainly (passages.strict, the deep dives' rules): a
    non-standard opinion and not a standard one; a going-concern doubt, not a mention; an investigation opened (立案, a
    Wells notice, an SEC subpoena or the Division of Enforcement, 欺诈, 虚假记载, 造假), else a soft concern, and
    legal-proceedings boilerplate ("in the ordinary course") never hard; a sale of the company itself ("acquire ... the
    Company", "Company shareholders will receive", 被吸收合并, 协议安排, 私有化), not one it is buying, nor one completed
    or terminated. Other hard kinds from a passage are soft (their filings' titles carry them). Denials are dropped as
    for titles.
  - Why the deep dives' own DeepSeek pass went (2026-11-07): one AI step, and no quality lost. Its hard flags are kept
    (above), now for every Buy and Hold name and bench rather than 3 reports a market a day; in 36 reports read
    (2026-10-25..11-01) it found one hard flag (Kenvue, kept by the passages) and two soft concerns (CF's FTC inquiry,
    世纪华通's 2024 penalty), which the review reads in the same passages. Removed with it: the AI-read profit
    check (see Data check) and the non-recurring share of profit, a number read by the AI (rule 2); the review's
    one_off concern still comes from titles and headlines.

## Single-stock research (stages 9-12; adopted 2026-11-08)
Your words (2026-11-08): for each single stock sent over WeChat, "the project shall work the way a sell-side analyst
does, to provide a detailed sell side equity research report, with investment thesis and perspective on the outlook";
free data only; borrow mature methods and your skills rather than build from zero; a method per market, industry or
type of company where needed; cross-check the rating with the daily screening and explain a large difference; DeepSeek
reads each message to tell a screening request from a stock, and asks when the text is vague. The draft you approved
was docs/RESEARCH-PLAN.md (not committed), merged here.

### What it delivers
| You send | The bot does |
|---|---|
| 股票报告 / stock report (exactly, as today) | The daily screening report, unchanged: no AI call, within 30 s |
| 600519 · 0700 · $AAPL · 贵州茅台 (an exact code or full name; a bare AAPL goes to DeepSeek, stage 12) | Research report, no AI call needed to read the message |
| 茅台 · 腾讯 · nvidia · "how is tencent doing" · テンセント · 宁德 | DeepSeek reads it, code confirms the company against the official listings, research report |
| 平安 | Asks: "你指的是哪一家？1 中国平安 (601318 / 2318.HK) 2 平安银行 (000001)"; a reply of "1" or a name answers it |
| 比亚迪 | One report on the company, covering its A share (002594) and H share (1211.HK): one analysis, a price, target and rating per listing, the A/H premium |
| 茅台和五粮液 | The first company, and a line asking you to send the other on its own (below) |
| 沪深300怎么样 / 比特币 / 字节跳动 / a fund or ETF | Says what it can't do (index, crypto, unlisted company, fund) and what it can |
| 你好 / ? / something unclear | Says what it can do and asks what you'd like |

- A research reply is three messages: an acknowledgement within ~10 s (收到：贵州茅台 600519，报告约 3 分钟后发出), the
  text summary (at most 4,000 bytes), the PDF. One company per message: the bot fails on a burst of more than 3-4
  messages ("Decisions kept from the old plan"), and a second report would be two more. Target, measured in stage 11:
  2-4 minutes on a first request; seconds when the company was done today and nothing new has been filed.
- The PDF, in Chinese, plain words, the decision first (~10-14 pages):
  1. the decision: rating, target price, price, expected 12-month return against the market's, why the rating is what it is,
     3 investment points, 3 key risks, the comparison with the daily screening, a key-data box (value, 52-week range,
     P/E, P/B, dividend yield, the street's consensus rating and target);
  2. what the company does: business and segments, revenue by product and region (CN Eastmoney 主营构成; US and HK
     from filings), its place in its industry;
  3. industry and competitors: peers of the same market and industry side by side (growth, margins, returns,
     valuation); the industry's valuation against its own history;
  4. the thesis: bull case, bear case, our view; what today's price assumes (reverse DCF: "the price assumes revenue
     grows X% a year for 5 years") against the consensus and against how often companies of that size grew so fast;
  5. financial analysis: 8-10 years of revenue, margins, return on capital, cash conversion, debt; accounting quality
     (Beneish M-score, Piotroski F-score, Altman Z, accruals, receivables and inventory against revenue, goodwill);
     market flags: CN 存贷双高, pledges, 商誉, 解禁 and 减持; HK placements and dilution, auditor changes; US
     stock-based pay, the non-GAAP to GAAP gap, insider selling;
  6. forecast: 3 years of revenue, operating profit, net profit, EPS and free cash flow, ours against the consensus;
  7. valuation and target: each method's value and weight, the DCF's assumptions, a sensitivity grid (discount rate ×
     long-run growth), P/E or P/B bands against the stock's own history, bear / base / bull values;
  8. catalysts and calendar: next results date, lock-up expiries, dividends, management's outlook (quoted);
  9. risks, and what would change our view;
  10. management and governance: changes at the top, insider and holder trades, pledges, buybacks, dividend policy,
      red flags from the filings (the results review's rules);
  11. money flows and sentiment: trend against the index, volatility, beta; CN margin financing, 股东户数, 龙虎榜,
      机构调研; HK Southbound holdings, short selling; US short interest; analysts' rating changes;
  12. against the daily screening (below);
  13. back pages: method, sources and their dates, limits, what the rating means and how often such ratings are
      right, the disclaimer (generated research for your own use, not investment advice).
- Reports are in Chinese whatever language the message is in, like the daily report.

### The router (stage 12)
Layers, so the screening keyword keeps working when DeepSeek is slow or down (as on 2026-11-07's afternoon):
- **1, no AI:** the exact keywords (listener.is_keyword) send the screening report as today.
- **2, no AI:** an exact code or exact full name that matches one company goes to research.
- **3, DeepSeek** (the fast model, JSON out, temperature 0): the rest. It returns the intent (screening / research /
  reply to a pending question / help / unsupported / unclear), the company mentions with its guessed names and
  tickers, and a question when one is needed. Its guesses are hints: code confirms each company against the official
  listings (CNINFO's A-share list, HKEX's list of securities, SEC's ticker file) and Eastmoney's search box API
  (searchapi suggest/get, type 14; probed 2026-11-08: 茅台 → 600519, tencent → 00700, 比亚迪 → 002594, 01211 and
  比亚迪电子 00285, 平安 → 平安银行 and 中国平安; "nvidia" returned ETFs and a German line, not NVDA, which SEC's list and
  the hint catch). Only ordinary shares listed in CN, HK or the US are kept (no ETFs, warrants, futures, OTC or
  foreign lines), and one issuer's listings are grouped (Eastmoney's ORG_CODE, as the screening's issuer dedupe).
- **4, ask:** several companies fit, none does, or the text is vague: one short numbered question, open 30 minutes
  (data/state.json), answered by "1" or a name without AI.
- Research runs in the background (like the background `review`), so the listener keeps polling; requests queue; one
  company is never built twice at once; every message and decision is logged without secrets; only your recipient's
  messages are read (deliver.poll, as today). With DeepSeek down, layers 1, 2 and 4 still work, and a research report
  goes out with its numbers and its AI sections marked 暂不可用.

As built in stage 12 (2026-11-12; research/router.py the layers, jobs.py the queue, record.py the record, listener.py):
- Layer 2 reads 600519 / SH600519 / 600519.SH, 0700 / 00700 / 700.HK / HK700 (bare codes of 4-5 digits only, so "1"
  stays an answer), and US tickers only when marked ($aapl, aapl.US): bare capitals are also words and other
  companies' names (HELP, NOW, BYD is Boyd Gaming on NYSE and 比亚迪's English name), so DeepSeek reads them;
  names match exactly after NFKC, case, spaces and HK's share-class tails (阿里巴巴-W is 阿里巴巴; HKEX's English short
  name TENCENT counts). The companies are the listings with US lines kept only if the Nasdaq screener has them as
  ordinary shares (it lists stocks only: no ETFs, notes or SPAC units); one issuer is Eastmoney's ORG_CODE, else the
  SEC's CIK (BRK.B with BRK.A). The lead line: the code you sent, else A, then H, then US.
- Layer 3: deepseek-flash, temperature 0, JSON, 12 s a call, tried twice (config [router]); the prompt is in router.py.
  It returns the intent and, per company mentioned, the text as written and its candidates (name, English name,
  ticker). A mention the message doesn't contain is dropped (no invented company). Each candidate is confirmed by
  code: its ticker in the companies, its names (loosely: 腾讯 = 腾讯控股, Apple = Apple Inc.), and Eastmoney's search box's
  first hit for its name. A ticker no name or search hit confirms is asked about, not taken; a ticker and a name pointing at different
  companies give both as options (宁德时代 with a wrong ticker asks 迈为股份 or 宁德时代). Several candidates (平安, 中信)
  ask; none found falls back to the search box's suggestions as a question, else "没找到".
- Layer 4: the question lists up to 5 companies; "1", 第二个, ２, a name or a code alone answers it without AI, open 30
  minutes; DeepSeek reads other replies with the question in view (the insurance one). With DeepSeek down, the search
  box's suggestions become the question ("你是指 贵州茅台（600519）吗？是的话回复 1。"). Two companies: the first, and
  the acknowledgement asks for the other on its own.
- The acknowledgement says the company and its codes as confirmed (收到：比亚迪（002594 / 01211.HK）) and when: at once
  for a report built today (resent from its saved words, no DeepSeek call), about 1 minute with this week's data
  cached, about 2 cold, plus one per report queued ahead; a company already queued isn't queued again.
- The queue: data/research/queue.json under a lock; `research --queue`, started detached, takes the requests in order
  (one worker: data/research/worker.lock, released while the queue is locked, so a request queued as it exits starts
  a new one); a failed build tries the issuer's next line, then sends an apology; a worker that stopped mid-job is
  reported by the next one. It sends while the listener polls (the bridge's send only reads its context cache; first tried in the live round-trip).
- A+H as one company: report.build values the issuer's other A or H line from its own fact sheet (stage 10), so the
  summary and page 1 show a rating and target per listing and the A/H premium ("A股股价比港股高 42%（按汇率折算）");
  the words are the lead line's. A US line (an ADR, another share class) shows its price only: its ratio to the
  shares isn't in the data, so no premium is computed for it (stage 9 computed one as if 1:1).
- The record: data/research/log.csv, one row per listing a day (the day's last build), date, price, target, rating,
  expected return. `track` settles a row once, 366 days on, from Yahoo's closes (dividend-adjusted): the return to the
  last close on or before the anniversary, the fund's with dividends (510300, SPY, 2800.HK) over the same closes, and
  the target reached at that close and at any close before it (the move from the report day's close against the
  target over the logged price, so a split changes nothing); a name with no later close stays open. A report is
  logged once its PDF exists; an A+H report's two lines count as two observations.
- The daily card: a name on the day's lists whose latest research report of the last 30 days rates it differently
  gets 个股报告（11-05）：持有，与本榜不同，原因见该报告 (any difference: 部分一致 too).

Changed in stage 34 (review D5, D6): a message that is exactly a listed US ticker (ant, nvda) is offered beside
DeepSeek's reading and starts only when DeepSeek names that company, else the bot asks with both (an unlisted one
marked 未上市, not choosable); help and screening keep their meaning. `unsupported: "unlisted"` never starts a report.
Listings without a trading record (listings.traded: the day's A-share quotes, HK listing dates) are never confirmed,
and a code or name naming one is answered 还没有上市. A report not possible yet (research.NotYet: no full fiscal year,
no daily bars yet) says what is missing and when; 数据源出错 only for a request that failed. Details in Status.

### Data (stage 9; free only)
| Data | CN | HK | US |
|---|---|---|---|
| Statements, 10+ years | Eastmoney F10 (as the history tables); Sina and THS when it fails (2026-12-04, research/cn_backup) | Eastmoney HK, Yahoo timeseries | SEC companyfacts |
| Segments | Eastmoney 主营构成 (RPT_F10_FN_MAINOP; probed: 茅台酒 / 系列酒, 国内 / 国外) | the A line's 主营构成, else the issuer's own SEC filing, else the annual report's segment note (2026-11-13) | the 10-K's or 20-F's XBRL instance (2026-11-13) |
| Consensus forecasts, ratings, targets | Eastmoney 盈利预测 (RPT_WEB_RESPREDICT; probed: 茅台 42 institutions, EPS to 2028), broker reports (reportapi) | Yahoo earnings trend, targets, recommendations | Nasdaq analyst API, Yahoo |
| Filings and full reports | CNINFO | HKEXnews | EDGAR (10-K, 10-Q, 8-K, Form 4) |
| Price, index, FX, rates | Tencent, 通达信, ChinaBond | Yahoo, HKGB | Yahoo, FRED |
| News | Eastmoney | Eastmoney | Yahoo RSS |
| Flows and holders | 融资融券, 股东户数, 解禁, 质押, 增减持, 机构调研, 龙虎榜 (a-stock-data's endpoints) | Southbound holdings, HKEX short selling | Nasdaq short interest, Form 4 |
| Nominal GDP (stage 38) | the World Bank's past years (api.worldbank.org, NY.GDP.MKTP.CN and .CD: free, no key, monthly); the IMF's forecasts by hand in config.toml, dated | same | the mainland's |
| Valuation inputs | Damodaran's datasets, refreshed each January and July: country risk premiums and default spreads, industries' margins, sales-to-capital, betas and debt (US, China and global files), the rating and default-spread table; since stage 39 the month's implied premium on his home page | same | same |

As built in stage 9 (2026-11-08; stockreport/research): CN statements from Eastmoney's F10 tables for every report
since listing, in the general, bank, insurer or broker layout by ORG_TYPE (banks' bad loans, provisions, capital and
margin and insurers' solvency from the main indicators). Eastmoney overwrites each row with later reports' restated
comparatives (China Shenhua's 2025 year-end assets CNY 904bn after a same-control acquisition, against the annual
report's 628bn; its 2025 quarters restated by the 2026 ones, while the 2025 year stays as filed), and its TOTAL_SHARE
repeats today's count on every year: per-year shares come from 股本 with later bonus shares (送转) undone. HK statements from
Eastmoney's HK F10 tables (annual, interim and quarterly), whose amounts are CNY at each period end's rate for every
company (SHKP's FY2026 profit CNY 18.61bn = HKD 21.43bn x 0.8686): converted back at that rate. No Eastmoney statements
for HK REITs (Link): Yahoo's 5 annual years are the only source, said on the sheet. US from SEC companyfacts with the
concepts the accounting checks need, completed as the screening's annual history is (sec.complete, 2026-11-14): when
companyfacts lacks the newest 10-K/20-F/40-F, that filing's XBRL instance adds the year, so the report starts from the
same latest year (TSMC's FY2025). Its per-share units are not read, so that year's EPS row is blank; nothing uses it
(EPS is profit over shares). The second source of the reported figures is Yahoo's annual series in all three
markets; of the price and market value, Tencent's quote (qt.gtimg.cn answers for CN, HK and US). Not found free and
verified: HK Southbound holdings and HKEX short selling (Eastmoney's tables answered no data; HKEX's page is a form);
US and HK segments come from the filings' text in stage 11. Damodaran's company list (indname.xls) classifies 12,301 CN,
HK and US listings into his industries (a listing he doesn't carry takes its issuer's other line: an A+H issuer's,
and since stage 20 a US issuer's other share class under its SEC CIK, Berkshire's BRK.A; else, since stage 20, the
industry a majority of its market's classified members sharing its snapshot industry carry, at least 5 of them: HSBC
and Standard Chartered, 8 of HK's 8 综合性银行 he classifies, Bank (Money Center), where they had been typed loss-makers;
TSMC Semiconductor, 21 of 24; Novo Nordisk Drugs (Pharmaceutical), 10 of 19; Alibaba and ASML have no majority, the
total market's figures as before; since stage 49b a US listing he classifies only at home, the ADR of a foreign issuer,
takes his home row whose name matches its own once legal suffixes are dropped, unique and in its home country where
known: Novo Nordisk his Drugs (Pharmaceutical) row for Denmark, 115 US listings matched, 101 of them checked by hand,
none of those wrong, the other 14 resting on the name being unique; where the listing's home country isn't known the
match rests on uniqueness alone; damodaran.industry_abroad), so the industry's beta, margins and sales-to-capital need no hand-made map
(his China region holds the HK-listed Chinese companies; a regional average over fewer than 10 firms gives way to the
global one: China's REITs have none). The CSI 300 fund (510300) is CN's index for beta and relative returns (Yahoo's
index bars have no volume).

A stock outside the screening's universe (small, illiquid, newly listed, 北交所) is fetched on demand, and the report
says why the screening doesn't cover it. Per-stock data is cached (data/research/<market>/<code>/, small extracted
tables; raw files under the Storage rules), checked against a second source where the screening's cross-checks have
one (financial-data's rule). **Since stage 49d** every member of each market's snapshot has such a folder with what a
valuation reads (research/keep.py, a background process each morning's build starts after its report): a company never kept first, then one whose snapshot
shows a newer period than was asked for, then the oldest, each at least once a week; the statements and their second
source once a month unless a report was filed. A report reads the same folder and refreshes what is past its own ages.

### The method
#### Code computes every number, DeepSeek writes the words
DeepSeek gets a fact sheet: every figure computed by code under a key (`rev_cagr_5y`). Its prose writes the key where
a figure goes and code fills in the value. Code rejects any written figure that is neither a key nor present in the
source line it cites, so a product name (C919, 3nm) passes and an invented "增长 30%" doesn't. The company's own words,
numbers included, may appear as quotes with their source, checked verbatim; they never feed a calculation. The rating
and the target price are code's: DeepSeek is told them and can't change them.

#### Which playbook: the company's type (code, from data; Damodaran's playbook by life cycle and business)
| Type | Spotted by | Valuation | Stressed |
|---|---|---|---|
| Operating business: ordinary, fast grower (3-year revenue growth of 20% a year or more, and since stage 48 the consensus's next two years' too) or loss-making (a trailing operating loss, or one year's profit that isn't yet a business, value.one_off) | default; one playbook since stage 38, the three names only describe it on the page | the mean of the DCF over comparable companies' actual revenue paths (since stage 25 for the last two, stage 38 for all); cross-check: P/E against its own history and its peers with a trailing operating profit, EV/Sales against peers without | returns on capital, cash conversion; cash runway, path to profit; what the price needs and the base rate |
| Pre-revenue (biotech) | no revenue, or operating costs over twice the revenue, in a normal year when the trailing one is a one-off (stage 25; the "-B" / "-U" label alone no longer: stage 24) | 不评级: a pipeline can't be valued from free data | cash runway, dilution |
| Bank | industry | excess-return model on book equity; cross-check: P/B against its history | NIM, bad loans, provisions, capital |
| Insurer | industry; since stage 21 also an insurance carrier Damodaran files under Financials or not at all (below) | the same excess-return model (embedded value isn't reliably free; said so); cross-check: P/B against its history | solvency, combined ratio, investment yield |
| Broker / asset manager | industry | the excess-return model on the cycle's ROE (8-year average); cross-check: P/B against its history | dependence on market turnover |
| Cyclical (materials, energy, shipping, chemicals, memory chips) | industry and a volatile margin history, a mature business (since stage 19: not growing like a fast grower across the cycle, unless a commodity producer; since stage 38 in proportion from 20% to 25%) | DCF on a normal year (since stage 18: the cycle's average return on capital x today's capital, the consensus years above it as residual income); cross-checks: its own P/E on normalized earnings, the excess-return model on the 10-year average ROE | where in the cycle it stands |
| Utility / high-dividend mature | industry and payout history | two-stage dividend discount on the dividend free cash flow covers; cross-checks: DCF, yield against its own history (since stage 49c the DCF is main when 5 years' dividends were below 80% of FCFE or FCFE wasn't positive; above 110% the dividend model pays what FCFE covers, his FCFE model: "Rating") | payout cover, regulation |
| REIT | listing type | dividend discount; cross-check: yield against its own history (P/FFO history and NAV aren't free) | occupancy, leverage, rates |
| Holding company / conglomerate | industry | DCF; cross-check: P/B against its own history (no reliable free segment values for a sum of the parts; said so) | the discount's history |

The exact tests, fixed in stage 10 (research/value.kind_of), tried in this order: the listing type and industry (since
stage 42b one rule for a report and its market's members, facts.kind_of: the market's own class for banks and insurers,
"Rating", "Since stage 42b"; bank,
insurer, broker, REIT; since stage 21 Damodaran's Reinsurance is an insurer, and an insurance carrier, a company whose
balance sheet holds float, research/facts.carrier: SEC's SIC 6300-6399 for a US filer, the snapshot's 金融-保险
industries in HK (CN's insurers are typed by their statements' template, as before), is an insurer when Damodaran files it under Financials or doesn't classify it, or
when it reports no operating income: Damodaran values financial service firms on their equity, their debt and
investments being raw material ("Valuing Financial Service Firms", 2009), and a carrier files under Regulation S-X
Article 7, whose revenue captions include net investment income and realized gains, so without an operating income its
pretax profit carries its investment gains. Berkshire (SIC 6331, Diversified in Financials) is one; a carrier he files
under an operating sector stays in its type with its float's assets in the business, "Valuation and target price":
UnitedHealth, Elevance, Cigna, Humana and Centene, Health Care. Scanned on the 2026-11-14 US snapshot: 13 of its 33
carriers aren't Damodaran's insurers; Berkshire, Manulife, Sun Life, Prudential plc, RGA, Corebridge, Everest and
RenaissanceRe are now insurers, the five health insurers keep a DCF); pre-revenue: no revenue, or operating costs over twice the revenue (stage 24: HKEX's "-B" (chapter 18A biotech) and STAR's
"-U" labelled a company pre-revenue by name alone, so a labelled company with revenue and a profit was 不评级 though its
accounts value it, the 2026-11-22 snapshot's eight "-B" names with revenue; the label now types nothing, and page 1 of a labelled
company that is rated says its pipeline isn't valued; since stage 49b an operating profit with no revenue in the sources
is revenue unknown, not none: 不评级 for the missing revenue (facts.unavailable), not pre-revenue: Exxon, re-registered
as a holding company, had one 10-Q under its new SEC registration and a Yahoo trailing year without revenue); loss-making: an operating loss (operating profit as "Valuation
and target price" defines it per market) over the last twelve months, unless the cyclical test below holds and the 10-year average
margin is positive (stage 24: Micron's FY2023 loss followed $9.7bn of operating income, its normal year is the cycle's;
a cyclical at its trough was given the loss-maker's mature-peer margin by year 5 and its own sales to capital, which a
loss-maker's young-firm rules, not a mature cyclical's, call for; an average margin that is a loss stays a loss-maker); holding: Damodaran's "Diversified"; cyclical: Damodaran's Materials or Energy
sector, or his Semiconductor, Semiconductor Equip, Shipbuilding & Marine and Transportation industries (the plan's
materials, chemicals, energy, shipping, memory chips), with an operating margin whose worst of the last 10 years fell
below half its median in a downturn (since stage 20 for the economy-driven industries: a year whose revenue grew less
than the market's median company's over 5 years, the fast-grower test's norm; Damodaran's cyclical firms are those
whose revenues and earnings move with the economy, ch. 22, and Broadcom's -3% in FY2016 was its Avago-Broadcom merger
year, revenue +94%: retyped a fast grower; Materials and Energy as before, a producer's margin also halving when its
input's price rises; measured on the snapshots' history tables, data/stage20/downturn.py, with the test as coded: of the
members of those industries whose margin halved, US 1 (Broadcom), HK 8 and CN 28 halved only in years growing at the
market's median or faster; one year's growth against a 5-year median rate is code's reading of "a downturn", a
judgement written here; Broadcom's value was the trigger, the rule is the type table's own wording, for every company) (a downturn that halved margins; no published cut-off was found, so "half" is code's reading of
"volatile", a judgement written here: China Shenhua's low is 21% against a 27% median, not cyclical; Micron's -34%
against 28%, cyclical), unless (since stage 19) the company is in one of his economy-driven industries (not the
Materials or Energy sectors) and its last 5 years' average revenue is 20% a year or more above the 5 years' before
(value.cycle_growth): Damodaran normalizes "cyclical firms in mature businesses" ("Investment Valuation", ch. 22, read
at the source: normalizing assumes "the current year is not a normal year and that earnings will recover quickly to
normal levels. This approach, therefore, is most appropriate for cyclical firms in mature businesses"; a cycle is
"between 5 and 10 years", hence averages of 5 years, which a one-year price spike doesn't set: Micron's FY2026 revenue
4 times FY2025's gives 15% a year); Lynch's 20% marks a fast grower; a commodity producer's revenue is the commodity's
price ("Ups and Downs", 2009: commodity companies are normalized on the price first), so Materials and Energy stay
cyclical (measured without that exception on the 2026-11-14 snapshots, lithium's 2021-23 price made 赣锋锂业 and
天华新能 grow 41-61% a year across the cycle, Diamondback 37%, Agnico Eagle 24%). Such a growth firm is typed by its
growth (fast grower, else on), its own margin median carrying the cycle (Damodaran values NVIDIA as a growth story
with a target margin below its peak). Applied to the snapshots' members of these industries whose margin halved in
the history tables (data/stage19/cycle.py; a fact sheet's own operating margin can differ: AMD's never halves there,
so it was never cyclical): US 2 of 21 (NVIDIA 43% a year on those tables, AMD 30%), HK 3 of 15, CN 29 of 79 (chip makers and their equipment,
and China's solar makers, which Damodaran files under Semiconductor and whose revenue is also a price: a limit,
stated); with 6-9 years of revenue, the two halves of them, annualized between their centres (a young chip maker
isn't a mature business either: 寒武纪 55% a year, 海光 74%), and with fewer the company stays cyclical; fast grower: 3-year revenue growth of 20% a year or more (Lynch's fast growers
grow 20-25% a year, "One Up on Wall Street"); since stage 48 (finding R12) the fast-grower, cyclical-growth and
cyclical-loss tests read the lower of the past's growth and the consensus's next two years' revenue growth (signals.
MIN_ANALYSTS or more analysts; value.typing_growth, forecast_growth), the past alone without the consensus. A type names
a rate the company keeps up (Lynch: a fast grower that slows becomes another kind of company), and only the record and
the outlook together show one: a turned outlook (Novo Nordisk: 20% a year over 3 years, the consensus 1% a year) and a
past spike the analysts don't carry forward stop the name, while an upturn not yet in the record waits for it, as the
DCF reads the forecasts year by year whatever the type (stage 47) and the type only names the company and chooses a
cyclical's normalization. On the bench 10 of the 157 companies valued change type, 9 from fast grower to ordinary
(BACKTEST.md section 48); income: Damodaran's Utilities, or a 5-year payout of 60% or more (well
above the CSI 300's and S&P 500's ~35-40%: a company that pays out most of its profit) with 5-year revenue growth
below the market's median company's over the latest 5-year window of our history tables (CN 6.7% in 2020-2025); else
ordinary. The 60% is also a judgement of "most of its profit". Since stage 21 an A+H issuer's lines take one type
(rating.one_type): that of the line whose fact sheet has more years (its latest unbroken run of fiscal years with
revenue, rating.years: a gap or a year reading 0 ends it), typed as that line is (its figures and its market's norm);
one company with one set of accounts is one business, and Damodaran's playbook types the business, not the listing
(中国海油's A line, listed in 2022, has 8 years from 2018 and was ordinary; its H line's 10 carry 2016's loss year and
type it cyclical). At equal length the A line's: the tests read the operating margin, and Eastmoney's CN template gives
each line the operating profit leaves out its own row (investment income, fair-value changes) where the HK template
has none for fair-value changes ("Valuation and target price"); its consensus and dividends stand for both lines since
stage 19. A code's choice where the evidence is a template's detail, written as such (chosen after 中国神华 and 中国石油
showed the lines typed apart on 10 years each). A US line (an ADR, a share class) keeps its own, its statements being
its own filings. Since stage 15 each type has one main method, the first
listed (value.METHODS), which gives the fair value; the others are cross-checks ("Rating"). Until then the methods
were averaged with fixed weights (DCF 50%, multiples 50% for the ordinary; 60/40, 50/50, a third each, and so on).

#### Forecast (code)
- **Since stage 47** (docs/reviews/REVIEW-2026-12-06.md, R1 and R2; research/forecasts.py, value.py, dcf.py, fade.py,
  comparables.py; measured by backtest/forecast.py, BACKTEST.md section 47). Where an earlier rule in this section
  differs, this one applies. `research CODE --value` prints each part (rating.forecast_lines).
  - **Every forecast year** (forecasts.consensus_years, revenue_years, profit_years): by fiscal year from every year the
    consensus has: CN Eastmoney's three years of revenue and EPS; US and HK Yahoo's two, then Nasdaq's further EPS years
    with MIN_ANALYSTS (3) estimates or more. No free long-term growth estimate was found: Yahoo's earningsTrend has this
    and next quarter and this and next fiscal year only, Nasdaq's and Eastmoney's pages stop at their years. Fiscal
    years become 12-month windows by their months (forecasts.forward), from where the trailing figures end (stage 46's
    released quarter included), so a fiscal year that covers only part of a window counts (NVIDIA: windows from
    2026-11 over FY2027-FY2030). Stage 23's rules (operating income from the consensus profit, the trailing bridge) stay.
  - **A year only the EPS forecast reaches:** its revenue goes on the fade below, never faster than its profit grows; its
    EPS sets the margin. Measured on the analysts' own third revenue year (Eastmoney's, 134 CN and HK companies of the
    bench; backtest/forecast.py `split`), the median and 90th percentile of the error in that year's growth (logs):
    this rule 0.009 and 0.033; revenue growing as the profit does (net margin held, this stage's first version) 0.037
    and 0.159 (Amazon's FY2028 revenue +32% where its margin widens); the fade alone 0.009 and 0.045 (after an extreme
    year it overshoots: Cambricon's 107% for 64%); the year before's split of profit growth kept 0.012 and 0.062. Chosen
    after the first spot checks, among the five measured together. Before stage 47 these years were dropped.
  - **After the forecasts** (value.growth_path; since stage 51): the economy's growth, in equal steps to the stable rate
    by the tenth fiscal year from the trailing figures' end, plus what is left of the last forecast year's gap over it,
    read off in the same windows. What is left is measured (growth.persistence; `backtest.forecast persist`): the median
    large company's growth over GDP 1 to 8 years after a year 3 points or more from it, above and below apart, by how
    many years running (1 to 5, forecast years included) the gap had lasted, as the margin's fade is by duration. US,
    above, after 1 year: 0.47 of the gap, then 0.10; after 5 years: 0.62, 0.47, 0.47, 0.42, 0.26, 0.19, 0.19, 0.11; China
    0.34 then 0.13, and 0.64, 0.44, 0.34, 0.16, 0.08, 0. HK takes China's (its own history starts in 2015). Without a
    forecast of the year in progress, from the latest trend the same way (a normal year's: its economy's growth).
    Stages 47-50 took equal steps from the last forecast year's growth to the stable rate (Damodaran's three stages,
    Investment Valuation, ch. 12): it kept 88%, 75%, 62% of the gap, and revenue 8 years after a year 20 points over the
    economy came out 2.7 (US) and 3.7 (CN) times what such companies reached at the median, and revenue 8 years after a
    steep fall at a third. Stage 47 had measured the overshoot and left it to the limits below, which don't reach it
    (建滔积层板: flat for seven years, one boom year's forecast, 7.6 times its revenue in ten). With the measured shares,
    each half of the companies predicted from the other: 1.3 and 1.4 times at the median, 0.99 and 1.07 summed; HK
    predicted with China's shares 1.8 and 1.44, against 5.2 (BACKTEST.md section 51). Limit: a forecast isn't a realized
    year. It is less noisy, which would keep more of the gap, and known to be too high for the fastest growers, which
    would keep less; no dated forecasts before 2025 exist here to settle it.
  - **The comparable paths** (comparables.filled, growth.group) no longer set the path: each is re-centred on the
    company's own (its growth times 1 + the company's over 1 + their mean's), so their mean is the company's path and
    their spread sets the bear and bull paths, the failures and the distribution the page gives. Their **limits** cap
    every path (value.capped): the fastest growth of a company that large over those years, the largest share of world
    output on file. A path the analysts' own years took past a limit grows from there no faster than the limit's line,
    never cut back to it: Amazon, the record holder, forecast past its own record share, would have shrunk 30% in a
    year, NVIDIA 9.5%.
  - **Margins** (fade.kept): from the forecast margin, the gap to the own 8-year median shrinks by stage 37's shares
    (by its size and how long it has lasted) to year 5, and the share left at year 5 is held to year 10 (fade.HELD).
    Measured (backtest/forecast.py `margins`: gaps of 6 points or more, net of the market's drift), the median share
    kept above the median at 5 and 10 years: CN 0.48 and 0.48, US 0.45 and 0.38 (0.47 as reported), HK 0.60 at 5 (its
    windows end at 7); below it CN 0.45 and 0.47, US 0.10 and 0.09, HK 0.54 at 5. Stage 37's rate past year 5 would
    have kept about a quarter of the gap by year 10 in CN, which the outcomes don't show. A gap that rose while revenue
    grew faster than the median company's (M1, the entry's question) kept CN 0.41 against 0.48, the US 0.60 against
    0.45, HK 0.54 against 0.60 at 5 years: no consistent sign, so growth sets nothing here. The target stays the own
    8-year median, the young's mature peers' margin (stage 38's share) and a cyclical's normal year (since stage 51 one
    that averages a loss follows the others' rule, 51 (m)); an A+H line short
    of 5 years reads its issuer's other line (rating.long_line). Damodaran's target margin was read; Mauboussin's
    "Measuring the Moat" wasn't opened (no free copy found).
  - **Profit to cash** (dcf.fcff, value.released; since stage 53): each year's reinvestment is the mean of two
    forecasts. One is what the growth needs: next year's revenue change over sales to capital. The other is the
    company's own habit: its net investment over revenue (the change in invested capital: capital spending less
    depreciation, working capital, acquisitions as booked), the 5-year median, shrinking over the ten years as
    companies' own did after a 5-year record whose growth then slowed (value.RELEASED: 0.68 of it in year 1, 0.50 in
    year 4, 0.35 in year 10; 696 A-share companies, the US's four years and HK's agree). A record of shrinking capital
    adds nothing. The median miss of what companies went on to invest is smallest for the mean in CN and the US
    (in HK for the record alone; its mean miss in the US is 0.2 points above the record's), and an average of two
    forecasts needs no weight fitted to our sample (BACKTEST.md section 53; Bates and Granger 1969).
    It replaces stage 47's floor (the larger of the two, the record falling only as fast as its own largest one-year
    fall). That floor rested on US *capital spending*, which does hold its share of revenue for eight years after
    growth slows (our statements give the same), but it was put on *net* investment; depreciation catches up, and
    the net share falls to about half by year 4. 联影医疗, 张江高科 and 广州发展 were forecast to invest more than they
    earned for ever, and their values read near 0.
    Its limits: years 5-10 are measured on CN only; a company with under 5 years of accounts keeps the growth rule
    alone; a regulated utility's record isn't read, as its spending earns its cost. What else reaches the cash: R&D is
    expensed in operating profit, so counted once; in-process R&D bought in an asset purchase is expensed there too;
    stock pay is a cost there, the consensus's adjusted EPS is taken back to reported terms by stage 23's bridge, and
    dilution is in the share count. The page says how capacity and the pipeline enter (compare.cash_notes).
- **The profit and the rate since stage 53** (entry 53 (c)-(h) has each reason): operating profit is read before the
  amortization of intangibles that came with a purchased company, and before one-time items, in the margins, the
  returns and the consensus alike; a cyclical's profit reaches its normal year by year 5 in equal steps; the cost of
  capital weighs debt against the DCF's own equity value, not the price; investments that back insurance claims
  aren't spare cash.
- Years 1-2: the consensus (revenue and EPS), the best free forecast at that horizon and known to run optimistic, its
  long-term growth more so (La Porta 1996; Chan, Karceski and Lakonishok 2003). With no consensus (small caps), the
  company's own trend faded toward the market's base rate. Stage 37 (below) chooses the fresh brokers and replaces the
  even split of a fiscal year. Since stage 13: a consensus year is a 12-month window from
  the trailing figures' end that both the revenue consensus (Yahoo's, this and next fiscal year) and the EPS
  consensus cover, since a margin needs both; for a company whose trailing figures end mid-year that is one year.
  Until stage 23 its operating income was the trailing one grown as the consensus EPS grew from the trailing EPS on
  the consensus's own basis: the source's four reported quarters that end with the fact sheet (Nasdaq's, i.e.
  Zacks's, mostly the companies' adjusted figures; Yahoo's for HK), Eastmoney's reported 归母 profit per share for CN
  (value.trailing_eps). Since stage 19 an A+H issuer's H line takes its A line's Eastmoney consensus (one consensus for
  one company: 平安's lines had 6.52 / 7.53 against Yahoo's 7.02 / 8.88 for 2026-27, implied 14.8% against 22.2%),
  with Yahoo's targets and ratings, which are on the H price.
- Since stage 23 (docs/reviews/REVIEW-2026-11-23.md, F1 and F2), four changes to the inputs; the type tests, discount
  rates, growth and margin fades and the rating table are as before:
  - Operating income from the consensus profit (value.consensus_ebit). A window's net income is its consensus EPS x
    today's shares, less the basis gap (the trailing year's profit on the consensus's basis less the reported, held at
    its amount: an adjusted consensus's stock pay and amortization stay costs, as in every later year), taken back to
    operating income through the trailing year's own bridge: grossed up at its effective tax rate (the rate the DCF's
    first five years apply; a loss isn't grossed up), plus its EBIT less pretax profit (net interest less
    non-operating income: investment gains, fair-value changes, interest on cash) at its amount. Damodaran derives
    operating income from revenue and margin, not EPS ("valquestions/growth.htm"): EPS growth carries interest,
    investment gains and tax, and the old ratio applied all of it to operating income, and dropped the consensus
    altogether when the trailing EPS was 0 or below (the year kept today's loss margin): 摩尔线程's first window
    (trailing EPS -0.51, the window's 1.05) kept a -6.8% margin. The EPS-growth figure stays in the valuation as a
    check (`eps_check`, printed by `research CODE --value`). Limits: the free consensus gives EPS, not net income,
    outside CN, so a buyback's lift to EPS still lifts the window's profit (today's shares); the bridge holds the
    trailing year's non-operating income, so a company whose investment gains the consensus expects to vanish is
    overstated by them. The trailing quarters on the consensus's basis are now the four that end with the fact
    sheet's period, so a source run a quarter past the fact sheet doesn't set the basis from the wrong window; where the
    source keeps only its last four quarters (Nasdaq's: NVIDIA's on 2026-11-23, after its release of 2026-11-17) three
    match and the reported EPS stands with no basis gap, as before, so its adjusted consensus is read as reported
    profit (its stock pay counted as profit for the consensus window: a limit, and the rating is 暂定 then, below).
    Minorities: the parent's profit is grossed up for the part of the group the other owners hold (value.minorities,
    since stage 51 (n); until then their part was read as a tax, which faded away).
  - A second revenue consensus for CN (value.revenue_years, cn.revenue_consensus): Eastmoney's F10 profit forecast
    (emweb.securities.eastmoney.com/PC_HSF10/ProfitForecast/PageAjax, its 预测统计 table) carries the 研报一致预期
    panel's revenue (营业总收入, the statements' revenue) beside its EPS, the same brokers and years (verified
    2026-11-23 on 摩尔线程: 11 brokers' EPS -0.26 / 1.48 / 4.19 for 2026-28, as the datacenter's RPT_WEB_RESPREDICT,
    and revenue 3.83 / 6.79 / 10.13bn; the datacenter table itself has no revenue). A CN company's revenue consensus
    is now that panel's, the one whose profit the margin divides, else Yahoo's (thin in CN: 1-3 analysts, and for
    摩尔线程 3.60bn for 2026 and no 2028), so the consensus years cover the years the EPS consensus covers (two
    windows where it reaches far enough). An estimate below the revenue the company has already reported for that
    fiscal year (the fact sheet's year-to-date figures, CN and HK; a US fact sheet carries the trailing twelve months,
    so the test can't run there) is rejected and the other source's taken; `research CODE --value` prints a rejection.
  - Sales to capital from the margin's source (value.sales_to_capital): a company whose long-run margin is mature
    peers' (the young: a loss-maker, a fast grower with a loss year, under 5 years of history or a negative 8-year
    median) takes its industry's ratio (Damodaran's, the region's table), as its margin, Damodaran's default for a
    young firm (the Ginzu; "Valuing Young, Start-up and Growth Companies", 2009); the rest keep their own 5-year
    median. Own capital built while revenue was small beside peers' margin made growth destroy value: 摩尔线程's own
    0.32 x the peers' 18.1% x 75% = 4.3% on new capital against a 6.8% cost, so the reverse DCF found no growth,
    margin or rate that reached the price. The report gives the DCF's year-10 return on capital (year 10's NOPAT over
    today's invested capital plus the reinvestment of years 1-9) beside the cost of capital and the industry's
    (Damodaran's pre-tax operating margin x sales to capital, after the long-run tax): the Ginzu's consistency check
    (rating.year10_return).
  - Since stage 49b (BACKTEST.md section 49b; Damodaran, "Return on Capital (ROC), ROIC and ROE: Measurement and
    Implications", 2007, pp. 40-45 and 43, read at the source):
    - **Organic capital** (value.organic): the company's own sales to capital and the reinvestment floor's net
      investment read invested capital less acquired goodwill. Goodwill pays for an acquired firm's growth assets and
      the premium paid; "a company cannot be asked to generate a return on investments it has not thought about yet",
      and the explicit years' growth is the consensus's, the business it has, with no unannounced deal. Smucker's
      0.64 with Hostess's goodwill is 1.24 without, Global Payments' 0.22 is 0.78. Where capital without goodwill isn't
      positive in 3 of 5 years, the capital with it (stage 47's), then the industry's: a business run on its
      customers' money needs little capital (Live Nation's prepaid tickets: the industry's 1.39 at its 3% margin made
      growth destroy value). (Until stage 49d the members' table had no goodwill line for CN and HK.) Since stage 49c the moat's return series reads the same capital (value.organic_returns: each
      year's return times its capital over its capital less goodwill, with goodwill where that isn't positive), as
      practitioners net all of it or none: a moat is the business's own return, not the premium it paid for one;
      the issuer's other line (rating.long_line) too.
    - **A US utility's new capital earns its cost** (value.regulated): for Damodaran's two regulated industries in the
      US, Utility (General) and Utility (Water), the sales to capital at which margin x sales to capital x (1 - tax) = WACC, at the path's long-run margin.
      Rate-of-return regulation sets the allowed return at the cost of capital (Bluefield 1923, Hope Natural Gas
      1944), so growth neither adds value nor destroys it; Dominion's own 0.225 at a 23.5% margin gave new capital 4.2%
      against a 7.2% cost. US only: China's generators sell at benchmark tariffs, not an allowed return (Yangtze
      Power's own record, new capital at 8% against 5.2%, stands), and Hong Kong's Scheme of Control permits a return
      on fixed assets that isn't a cost of capital. His Power industry mixes rate-regulated utilities (Duke,
      Southern, Eversource) with merchant generators (Constellation, NRG, Vistra, Talen) whose prices are the market's
      (the stage review's finding: the sector-wide rule gave merchant generators a regulated return). Since stage 49c
      the test is the filer's own (us.rate_regulated, value.rate_regulated): in his Utilities sector (since stage 51 his gas pipelines, Oil/Gas Distribution, too), a US company whose
      latest 10-K tags a regulatory asset or liability (us-gaap's (Net|Other)Regulatory(Assets|Liabilities...)
      concepts) is rate-regulated. ASC 980 (Regulated Operations) applies only where a regulator sets rates to recover
      the cost of service plus a return, so the tag says what the industry can't: Southern, Duke, Edison, NextEra,
      PG&E, AES and the two industries' companies tag one; Constellation, Vistra, NRG and Talen don't. Without SEC data
      the two industries, as before (facts.json's `regulated`, stored per filing in regulated.json). Its DCF takes no reinvestment floor: the capital it spends enters
      the rate base and earns its cost, so the floor counted an outflow without its return (Unitil: 0.17bn a year
      against a 0.09bn NOPAT, its value 0, then 13.5 against 55.25). What stays in its DCF: at a cost of capital with an
      equity beta of 1 (above) a utility's existing assets earn less than they cost, and its debt is close to its
      operations' value, so the equity is a thin remainder (Dominion: operations about 51bn against 54bn of debt,
      minority and preferred, plus 9.7bn of stakes; its DCF 7.16 against 67.79). Since stage 49c that DCF is a
      cross-check: a rate-regulated company's FCFE is its operating cash flow less depreciation (judge.fcfe: the rate
      base's growth, with the debt and new shares that fund it, earns its cost), so its dividends sit within 80-110% of
      it and the dividend model is main (Dominion 74.24 against 67.79, Con Edison 78.21 against 119.95, Southern 77.88
      against 95.31 on 2026-12-09's live rebuilds: illustrations, not a measurement: the rule was written after those
      names' cash flows were read and the frozen sets lack depreciation). Below 80% it stays main too: what a
      rate-regulated company doesn't pay goes into its rate base at its cost, not into cash kept (NextEra, whose DCF read
      8.16 against 85.39: 60.98). Its blocks read the same cash (judge.checks: the quality screen's 5-year free cash
      flow, the checklist's three negative years and the uncovered dividend take operating cash flow less depreciation),
      so the page doesn't call growth capex cash lost while the value says it isn't. Limits: a company whose statements
      carry no depreciation (PSEG) takes the general FCFE and the blocks as before. (Until stage 49d the members'
      table had no ASC 980 answer; it reads each filer's now.)
    - **The reinvestment floor** (dcf.fcff) was held to the record's highest share, then (51 (m)) its median; stage 53
      replaced the floor ("Profit to cash" above).
    - **Write-downs don't recur** (forecasts.one_time, sec.occurred): a US filer's tagged impairments of the
      trailing twelve months are added back, after tax at the marginal rate as adjusted figures take them out,
      wherever a recurring rate is read from the trailing year: the effective tax rate, the interest cover and the
      consensus's basis gap; and each history year's operating profit is before that year's tagged write-downs
      (sheet.history: the margin and the return on capital). Damodaran (p. 43): operating income before goodwill
      write-offs. Smucker's Hostess write-downs (961.7m in its quarter to 2026-01-31, tagged once, no zero after) had
      made its tax 45%, held 1.0bn a year off every forecast year's profit and put three write-down years in its
      8-year median margin: its value went 9.58 to 43.9 (price 135.16), its margin target 12.3% to 14.0%. An item a
      filer tags only when it occurs is the sum of the year's tagged quarters, a fiscal year's last quarter being the
      year less its first nine months (their tagged figure, else their tagged quarters, else none: a write-down only the
      10-K tags) (it had read as none). This reading applies to every item stage 48 reads (us.UNUSUAL: gains, stakes'
      marks, restructuring, impairments), so a gain tagged only in its quarter now counts too; not measured apart on
      the bench (the bench's change is the stage's whole). Since stage 51 a period's write-down is the largest of
      its lines and foreign filers' IFRS lines count too (51 (n)). Limits: US listings only
      (CN's consensus is on the reported basis and 扣非 is its own measure of one-offs; HK has no tags); restructuring
      isn't added back (it recurs at many companies); a divestiture's loss stays (Smucker's 2023).
  - Results released after the fact sheet's figures (judge.release): a results filing (an 8-K item 2.02, 10-Q, 10-K,
    a periodic report, 业绩预告 or 快报, 業績公佈; a results meeting's notice, a board meeting's date or a dividend
    excluded, and HK's 年報 and 中期報告, documents that follow the period's results announcement) dated after the
    latest figures' own filing date, or Yahoo's next earnings date passed since; where the
    fact sheet has no filing date (HK), a release after the next quarter's end, the earliest a later period can be
    reported. Page 1's rating basis then says the figures predate it, the badge and the WeChat text mark the rating
    暂定, until a build reads the new periodic report. Releases aren't parsed (rule 2: numbers from tables).
- **Since stage 38** (V3 and V4; research/growth.py, comparables.py, fetch/gdp.py; measured by backtest/growth.py,
  BACKTEST.md section 37), one growth model for every type valued by a DCF. Where an earlier rule on growth after the
  consensus, size fifths, growth bands or base rates differs, this one applies (each market's members and financials' book growth follow since stage 39: "Rating"):
  - **The history:** every company-year with the year before it and the next 10 of its own year-by-year growth (HK,
    whose tables start in 2015: 7, the fewest that leaves 3 start years). Starts: CN and the US 2010-2015, HK
    2016-2018. Its limits: the US keeps dead filers, but a filer whose number changed (Google in 2015, Disney in 2019)
    reads as bought: 30 of the 100 largest of 2012 and 24 of 2015's are left out, as bought or with a gap in their
    figures; CN has the A-shares delisted from 2012; HK has survivors only; a company's windows overlap, so they aren't
    independent; some filers' revenue changed definition (Philip Morris International's fell from $78bn in 2017 to
    $30bn in 2018, when excise tax left it). Failures are kept, as in stage 25.
  - **Three faults in the old history, found by looking at who set the limits below:** financials were in it (Ping An
    and Prudential set limits; their revenue carries investment gains, no DCF values them, and Theising, Wied and Ziggel
    leave them out). They are out now, health insurers apart (a DCF values those); US SIC codes cover every
    company of $1bn or more in the history and 74% of all of them; Prudential is on neither of HK's two lists and stays. HK's RMB counters (80700 for
    Tencent) and share classes counted a company twice: a row equal to another's in every year counts once. Tigo
    Energy's $81m of sales is tagged as $81bn in every year, so no jump shows it: a filer whose profit and equity are
    both reported and under 0.1% of its revenue is dropped (two filers).
  - **Today's money:** revenue as a share of nominal GDP that year, times today's, and growth above that year's
    nominal GDP growth. The company's growth is set against its own year's GDP growth in the same way. The GDP is the one
    of the table's currency (the US's for foreign companies listed there, China's for HK's), not of where each company
    sells: a limit. Nominal GDP rather than prices: prices alone would carry China's fast real growth of the 2010s into
    a valuation at today's yields. A path then
    grows at its growth over GDP plus the growth forecast for the next years. Past GDP is the World Bank's (free, no
    key, monthly). The years ahead are the IMF's World Economic Outlook of October 2026 (real growth and consumer
    inflation compounded: no deflator in its open API; the US 4.1% a year over 2027-31, China 5.5%; the IMF's own
    nominal growth over 2026-31 is 4.4% and 5.4%, against 4.5% and 5.5% on this basis). They are in config.toml with
    their date, and a person updates them after each Outlook (April, October): the IMF's full dataset answered 401 and
    its DataMapper 403, so the app calls neither. If they run out, the report stops and says so. The last five years'
    growth instead (US 7.6%, covid's rebound and inflation in it) would be a past rate on future cash flows.
  - **Where the paths start** (value.handover): where the company's own forecast ends, at that year's revenue and
    growth, against the history's revenue and growth in a start year. Without a forecast, today at the latest trend:
    the latest period on the same months a year before, else the last fiscal year. A cyclical starts at its normal
    year and a one-off at the business's own year, both matched on size alone. Known weakness: a forecast is compared
    with a realized growth rate, which holds more noise, and no dated forecasts exist to test the difference.
  - **The weights** (growth.weigh): the distance is the gap in log revenue and 5 times the gap in log growth over GDP.
    A window's weight falls from 1 at no distance to 0 at the reach, which is the one that gives 100 effective
    companies (the squared sum of the weights over the sum of their squares: Kish's formula, the textbook one). A
    company counts once: its windows share its closest one's weight. The closest published work is Theising, Wied and
    Ziggel (2022, arXiv 2107.11133): classes of similar companies, by rank on one variable at a time, for sales growth
    after 1 to 10 years. They need at least 20 companies, and the class's size "does not influence the results
    substantially"; past changes in operating margin did best there, sales worse. Ours match on two variables at once,
    which they leave to later work. Measured on past company-years (its own rows left out, only companies not held out
    predicted, by the score of the whole spread of outcomes): size alone is worse (2.4, 4.2 and 2.0 standard errors at 5 years in CN,
    the US and HK), and so is growth alone (4.4, 2.2 and 3.4; worst for the largest of CN and HK, 3.8 and 6.2). 60
    companies are worse at the last horizon (2.9, 2.2 and 1.5), and 400 in the US (2.5 at 5 years) and for the largest
    of CN and the US at the last horizon (2.1 and 2.3); 200 is slightly better in CN (2.2 at 5 years). A weight of 2 or 10 on growth
    instead of 5 is within 1.8 for all companies.
    **The new weights don't predict better than stage 25's bands overall** (5 years: CN -0.0005 ± 0.0030, the US
    +0.0039 ± 0.0071, HK +0.0047 ± 0.0033 for the bands less the weights); they do better for HK's largest at 5 years
    (2.8), not at 7, and CN's at 10 (2.0). They are here because nothing steps. Three years' growth instead of the
    latest year's is slightly better over the last horizon in all three markets (1.7, 0.7 and 1.1 standard errors), not used: it can't be the forecast's, and
    entry 38 asks for forecasts or the latest trend.
  - **Companies larger than almost any:** nothing more than 3 times larger or smaller counts, so a thin group isn't
    filled with much smaller companies' growth. 3 is the range nine in ten mid-sized companies use without a limit (CN
    1.6, US 3.1, HK 3.4 times smaller). Where that gives under 100 effective companies, growth stops narrowing it:
    every company of that size counts, and the page says how many, what they amount to at equal weight and how many
    were as large. With fewer than 10 that close (Damodaran's floor), it goes to the 10 nearest, and all 10 count. This
    limit is entry 38(b)'s rule, not a better forecast: without it the US does slightly better (1.4 standard errors at 5
    years, 0.7 at 10); with it HK's largest do better at 5 years (2.3) and worse at 7 (1.5).
  - **Limits on a path** (growth.limits), from where it starts: the fastest growth over the same years of a company
    that large or larger (fewer than 10: the 10 largest), never less than over fewer years, on every company-year with
    that many years of figures, those later bought included. And the largest share of world output on file: Walmart's
    0.67% in fiscal 2009 (SEC's revenue over the World Bank's world GDP). General Motors' in 1965 was about 1.04% by a
    search result's reading of Fortune's archive, which couldn't be opened, so it isn't used: the limit is stricter
    than the true record. "Real" growth here is growth over nominal GDP, for the reason above. The limits step where a
    company passes a record holder's size (over 10 years, the US's fall from 9.6 times at $100bn to 4.8 at $200bn and
    3.1 from $300bn), which follows from entry 38(b)'s wording. It hardly shows in a value: a one-point change in the revenue
    where the paths start moves those of seven of the largest companies by at most 0.5%. Among the development companies
    valued by a DCF, 16 of 106 have more than 0.5% of their weight held, and none more than 3%. Amazon has 38%: its revenue is already 0.61% of world output and
    only 2 companies were as large. Without any limits its value is 3% higher, so that is the most the 1965 record
    could be worth to it.
  - **The value is the mean** over the paths, each with the floor of 0 and a failure's sale value. A share is worth its
    expected cash flows, and present values add up, so every outcome counts by its chance. The median drops what a few
    large winners add, and a trimmed mean drops outcomes that happen. On past company-years, the comparable
    companies' mean revenue multiple over what the companies then did, summed, is 0.84 in CN (90% range 0.70-1.00),
    1.02 in the US (0.73-1.45) and 1.06 in HK (0.92-1.24); trimming the top and bottom 10% gives 0.55, 0.36 and 0.59,
    and the median 0.46, 0.26 and 0.51. A few extreme growers swing CN's and the US's. **Biases not fixed:** the
    range leaves out 1 in CN for its small third and companies growing below GDP (both 0.71: too low) and, most
    clearly, in the US for those of $300m or more growing below GDP (1.17, 1.09-1.25: too high). With this many groups some would by chance; the last is the surest. Perhaps a
    slow grower's closest companies are skewed towards average growth (not tested); fitting one group would be tuning. The page gives the mean, the median and the part of the mean from the top 10% of paths. The sources
    looked for (Damodaran's chapter on probabilistic valuation, Pástor and Veronesi's on uncertainty about growth)
    couldn't be opened without a download, so the choice rests on the arithmetic and on this measurement.
  - **No step at a label** (V4). The three operating names (ordinary, fast grower, loss-making) set nothing. **Dividend
    payers** (utilities, and a payout of 60% or more with growth below the market's) are tested before growth: the stage review found 8 on the bench
    that changed their main method where their growth crossed 20%. **The long-run margin** a company moves towards, and
    the capital its revenue takes, no longer depend on its growth or name. The share from its closest profitable
    companies instead of its own 8-year median (value.young_share) is all of it with under 5 reported years or a median
    of 0 or less, and otherwise rises with a trailing loss, all of it at 3 points (fade.MIN_GAP). Measured on CN and HK
    (backtest/growth.py `losses`): after a loss of 3 points or more the peers' margin predicts the later one better (1.9
    and 1.5 standard errors at 3 and 5 years in CN, 2.6 and 2.8 in HK), and after a smaller loss its own does (2.5 in HK
    over 5 years, about 1 elsewhere). After a past loss year its own does at every growth rate in CN, 25% or more
    included (6.0 and 4.6 over all rates); HK shows no clear difference. So growth no longer counts: until now a loss year on record gave the
    margin to the peers from 20% growth, and this stage's first version, from 20% to 25%, still moved 12 values by 7-208%
    between 19% and 21%. The US can't be tested. With all of it, the bench's 19% to 21% test moves none of its 132
    companies at all. **A cyclical** in an economy-driven industry
    is all normal year up to 20% growth across the cycle, all growing business from 25%, and in proportion between: the
    two values' outcomes, each by its share. A commodity producer stays on its normal year. The first range tried ran from the market's
    norm to 20%, with no source; Micron (a spot check) showed the problem, as a peak year raises both the measure that
    sets the share and the figures it is valued on. A test on 70 other cyclicals (backtest/growth.py `cycle`, 8-28
    companies a group for 3 years on) found no sign that good years last longer in faster-growing ones, so the range became the one this plan
    already cites. Lynch's range describes fast growers, not cyclicals turning into them, so this is smoothing without
    evidence (Micron is held out by its code): not a better forecast, a step removed. At 25% its DCF doesn't step but
    its cross-checks do (entry 41).
  - **The range** (bear and bull) is one rule for every type too: the paths' quartiles (growth and the long-run margin
    together), the analysts' range and the moat off and on, combined as before (judge.scenarios). Growth types used
    the paths alone and the others their own inputs. The first version used the paths alone for every type; Tencent
    (a spot check) showed that this drops two of an ordinary company's inputs and so moves ratings for a reason that
    has nothing to do with growth, so they were kept. Five of the bench's 31 rating changes move the value by less than
    10%: they come from this rule.
- Since stage 37 (docs/reviews/REVIEW-2026-11-29.md, V5 and V6; research/forecasts.py and peers.py, fade.py;
  measured by backtest/inputs.py on the bench's development companies, BACKTEST.md section 36), one rule for every
  market. Where it replaces a rule below or in the stage 23 changes above, this one applies:
  - **Fresh forecasts** (forecasts.fresh). I/B/E/S leaves out an estimate not confirmed or updated for 180 days (stopped on
    day 210), identifies and excludes stale estimates after reporting and guidance events, and after US guidance waits three
    working days, then excludes brokers that haven't revised (its experts' answers on WRDS, 2026, read). Refinitiv's policy page (Stockopedia's copy, read): old estimates
    leave the consensus once analysts start revising after a significant event, and those over 100 days old are reviewed.
    Kaplan, Martin and Xie (2021; a blog summary read, not the paper) find that I/B/E/S in practice keeps about half of
    the estimates it calls stale. O'Brien (1988), that the latest single forecast is at least as accurate as the mean,
    was seen only second-hand, so no choice rests on it; FactSet's rule wasn't found. So the rule is the event: each
    broker's latest forecast on or after the day of the latest results (its own notice; a later release,
    judge.release, if there is one; HK the first results filing after the period), at most 180 days old. 3 or more
    (signals.MIN_ANALYSTS): their mean EPS. 1 or 2: their mean, with the range widened to every dated broker and the
    source's average, and the page gives the number. None: the source's average stays, marked 预测偏旧. Only
    Eastmoney dates its brokers (its F10 page's 预测明细 table, the same request as the revenue consensus: CN, and an
    A+H issuer's H line); its consensus is a plain average of six months, so it keeps forecasts from before the results.
    Nasdaq's and Yahoo's averages carry no dates, and the page says so. No free source gives revenue by broker: the
    panel's average stands beside the fresh EPS, said. A broker's EPS on a share count more than 20% off today's (a
    bonus issue since) is its profit over today's shares.
  - **An impossible rest of the year** (forecasts.remaining): a fiscal year's revenue forecast less what is reported,
    against the last quarter's pace and last year's rest grown as the year so far has. Outside what companies did, the
    forecast is marked, never replaced by a guess. The page says it may be old or on another basis than the reported
    figures (an adjusted forecast). Without last year's same months there is no test: the bounds are measured on both. The bounds are the 5th percentile of the rest over the
    lower of the two and the 95th over the higher, by market and months reported (nine months: CN 0.79 and 1.52, HK
    0.65 and 1.59; 37,974 and 3,038 company-years). 5% each side was picked before these outcomes were measured (a
    forecast varies less than an outcome, and a wrong mark costs little: the figure still counts). It wasn't picked
    blind: 688795's case (a rest 0.35 times the lower measure) was known from the review, and 1% was considered again
    after the measurement. The case is outside CN's 1% bound (0.50) too, so it doesn't decide between them. Too high is as old as too low. The US has no quarterly revenue history here and takes
    CN's: a limit.
  - **Twelve-month windows** (forecasts.split, forward). A fiscal year's months follow its reported part over its
    forecast, so a growing year isn't spread evenly; later years are assumed to split the same way (each quarter growing
    at the year's rate). With an old forecast, last year's same months over that year; with no interim figures, or when the
    latest report is the year's, an even spread. A 52-53-week year that ends in a month's first week is the month
    before's (forecasts.fiscal): Trimble's, ended 2026-01-02, is fiscal 2025, so its 2026 forecast no longer drops out. The page says which. The analysts' range is read from the first year in which every forecast is a profit: over a
    mean near zero it says nothing. Profit has its own pattern: its reported part over the year's forecast, in the
    later years too. Taken off this year alone, a weak last quarter read as growth between the two windows (on the
    bench, Iron Mountain's dividend growth 17% instead of 11%, 中国神华's 0.05% instead of 4.5%). A loss or a turn to profit has no
    share, so the reported part is taken off and the rest follows revenue. Either needs a reported part on the
    forecast's own basis (else profit takes revenue's split): the source's reported quarters
    (Nasdaq's, Yahoo's, all of this year's), or Eastmoney's reported profit once a broker has published since the
    results. An older forecast doesn't hold the results, so taking them off would leave a wrong rest. The reported part
    comes from the statements (CN, HK), SEC's year-to-date facts, and Yahoo's quarters for a 20-F filer; the fact sheet
    keeps it as `progress`.
  - **A young company's long-run margin** (peers.mature) is the median operating margin of the 10 closest profitable
    companies in business, with their quartiles and number on the page. It replaces the median of its market's
    industry. The pool is the day's three snapshots: non-financial companies with an operating profit in Damodaran's
    sector, the one classification the three markets share; an issuer's two lines count once. The distance is the gap
    in gross margin and in R&D over revenue, squared, each as a percentile (so a young company's R&D, large beside a small
    revenue, can't outweigh the rest), plus 0.2 squared outside its industry. Chosen on the development companies: how far
    the peers' median is from a profitable company's own margin, itself left out (450 companies whose R&D is known). The mean error was 9.0 points with the market industry's median and 5.9 with this rule, and 8.7 against 11.7
    where R&D is 10% of revenue or more. Without the industry term the sector did better than the one industry at 10 and 20 companies (6.1 against 6.9
    and 6.2 against 7.6); every company together did worse (6.3 at both). Starting with the home market was no
    better at any minimum tried (10, 20, 30, 60 companies: 6.2 to 6.0), so the three markets count together. Counting
    the industry at 0.1, 0.2 or 0.3 and taking 5, 10 or 20 companies differ by 0.5 points at most, most of it noise;
    0.2 with 10 has the lowest mean error, tied with 5. 10 is Damodaran's floor for an industry average, and its
    quartiles hold 45% of the companies against 34% for 5. A gross margin missing from the filer's data
    (a quarter of SEC filers tag none) is the daily build's, the members' own figure. Without one, his sector or ten
    members, Damodaran's industry average stands. That test is on companies already
    profitable, whose gross margin and R&D are part of the margin predicted, so the gross margin was also tested on
    those the rule is for: past loss-makers that settled into profit, read at the loss year from the companies
    profitable then (backtest/inputs.py `recovered`; net margins, gross margin alone, no R&D history; CN 2009 on, HK
    2015 on). Five years on, CN's 1,388 cases: mean error 5.9 points with today's gross margin, 6.8 with the
    industry's median, which is 3.3 points too high at the median (today's: 0.1 too low). With the company's 5-year
    median or best gross margin it is 6.2 and 7.1. Where today's gross margin is 3 points or more under its 5-year
    median, today's is still the closest (5.5 against 6.7), so a low gross margin isn't replaced by an older, higher
    one. HK's median error is lower too (4.3 against 5.3) but its mean isn't (8.9 against 8.4; 621 cases): not
    established there. A company Damodaran doesn't classify (some US-listed foreign companies) is compared within its
    own market's sector and industry. Limits: the US couldn't be tested this way; today's sectors, not dated ones; a young company's own gross margin and R&D may still move; R&D is known only where it is a line (CN's 研发费用) or a tag (the largest of three in the US: many drug and software
    companies leave acquired R&D out of theirs). Elsewhere it is unknown, not 0 (Tencent's is in its administrative
    costs): such a company isn't a peer of one whose R&D is known, and a young company without it is matched on gross
    margin and industry alone. R&D shares: fetch/rd.py. For
    an A+H issuer, its A line's, else the line's that has them (rating.shared_peers).
  - **How long a margin gap lasts** (fade.margin_fade, kept) replaces stage 14's and stage 26's two rates. The share kept is
    measured by the gap's size (3-6, 6-12 and 12 points or more, each twice the last) and how long it has lasted (1
    year, 2, 3 or more) together, per market and side, net of the market's drift. The anchor is the 8-year median the
    forecast uses (HK: the 5 years' median before, its history being short); the US reads SEC's frames (net margin, dead
    filers kept). A horizon counts only with 5 start years: 5 years in CN and the US, 1 in HK (stage 26's years 6
    and 7 had 4 and 3). Each group's share is pulled towards that of every gap by its sampling error, so a thin group takes
    the general share (an empirical-Bayes weight from DerSimonian and Laird's moments: the textbook formula, the 1986
    paper not read here). A group whose share falls and then rises by more than noise (1.645 standard errors) isn't a
    fade and takes the general one. After the measured years the general rate applies: CN 0.875 above and 0.867 below the median (stage 14's:
    0.909 and 0.854), US 0.872 / 0.678 (0.840 / 0.602), HK 0.884 / 0.850 (stage 14's 3-year share, unchanged). Between the size groups' median gaps
    the share is interpolated in logs, so no step opens at a size line. The history's margins are net (CN 扣非, US and
    HK net profit; operating margins exist only for today's US listings), so a company's operating-margin gap, and the
    3 points that count as lasting, are read after its marginal tax. Interest and other income stay a difference
    between the two. Reported years alone count for how long a gap has
    lasted (a forecast isn't evidence that it lasts); a gap only the forecast opens is new. Fama and French (2000), that
    profitability reverts faster when it is further from its mean, was not read again here: the rule rests on our
    measurement, not on the paper. The US's large gaps show why both matter: just opened, they keep 0.20 after five
    years, and lasting 3 years or more, 0.61. A lasting gap of 25 points keeps 0.31 in year 10, where stage 26's rate
    kept 0.76 (0.973 a year over 10 years). Financials' ROE fades at the general rate (fade.margin_keep), as the market's aggregate did until stage 39, so the implied return it was
    solved for moved with it too: on 2026-11-30 US 7.13% → 7.24%
    (financials 8.46% → 8.59%), CN's financials 12.57% → 12.53%, the other groups unchanged. Every company of the history
    tables is in these rates, held-out ones included, as in stages 14 and 26: they are market facts, but stage 42's
    held-out check isn't independent of them. The moat's years after year 10 are stage 39's.
  - **A missing operating income** (PulteGroup: facts.with_profit). Where SEC has neither an operating income nor a
    pretax profit for the trailing year, the second source's (Yahoo's) stands in (rule 5). The trailing year's must end
    within 20 days of the filer's, with revenue and net income within the cross-check's large gap (5%); each fiscal year
    passes the same test. Both lines of a margin then come from one source. With none, there is no value: 不评级, with the
    reason. A company without an operating profit used to be typed a loss-maker, which it may not be.
- Years 3-10 until stage 47 (the base rate plus a share of the last consensus year's excess, stages 13-14; the margin's
  partial adjustment as written before stage 37; the fast grower's margin before stage 38): docs/archive/METHOD-BEFORE-47.md,
  word for word. Still in force from it, as "Since stage 47" above says: the young's target margin from mature peers
  (stage 38's share), a cyclical's normal year (stage 18), an A+H line short of 5 years reading its issuer's other line.
- Base rates: how often companies of a similar size in the same market grew as fast as the forecast says, from our own
  8-17 years of annual history per market (Mauboussin and Callahan's base-rate idea; today's listings only, which the
  report says).

#### Valuation and target price (code)
- **Since stage 49: two numbers, each with what it means** (findings R7, R8 and S6; research/rating.py appraise and
  build, judge.base, compare.appraisal; BACKTEST.md section 49).
  - *内在价值 (intrinsic value):* what the company can pay its holders, discounted at the required return, read from no
    price: the type's main discounted method (judge.main_order, the first of value.METHODS' discounted ones found: the
    DCF on the forecasts for operating companies, the normal-year DCF for cyclicals, the excess-return model for banks and
    insurers, the book model for brokers, the dividend model for income stocks and REITs unless their dividends are far
    from their FCFE). A value of 0 stands (the debt above the operations' worth). Its range (bear and bull): its own
    scenarios, one input moved at a time and combined as independent effects (judge.scenarios: the analysts' low and high,
    the moat off and on, the comparable paths' quartiles or the margin's and growth's). Page 1 shows it with its range and,
    beside it, the same against its group's centre, which the rating reads ("Rating", Since stage 49).
  - *The multiples beside it, never averaged in:* the closest companies' P/E and EV/Sales (with their peers' middle half),
    the regression, the own P/E and P/B. Weights set by closeness to prices went with the combination (S6: a method that
    lands near the price earned weight for matching the market, not for knowing when it is wrong). A large disagreement
    (the multiples as one voice outside the value's range against its group) names the assumption in dispute.
  - *12 个月目标价 (12-month target):* a conditional base case, next year's driver at today's multiple plus the dividend,
    decomposed on the page: profitable operating companies, today's forward P/E held on the next 12 months' consensus
    EPS a year on (since stage 49c's second amendment: no trailing figure enters, so nothing on another basis and no
    depressed year; where the consensus doesn't reach a year past the next 12 months, Hong Kong's two Yahoo years, the
    next 12 months against the trailing EPS on the consensus's own basis at today's P/E on that basis, Amazon's 35x,
    not the 20x its stakes' gains make of the reported profit, or without one the consensus's own step from this
    fiscal year to the next; reported profit is never set against an adjusted forecast, and with neither there is no
    base case); banks and insurers, book a year on (the trailing ROE on the profit not paid out; stage 46's ROE
    less the payout ratio was a fault, fixed here: Ping An's book fell 40% a year) at today's P/B; loss-makers, the next 12 months' revenue at today's EV/sales (net debt as it is); an asset holder, none.
    The multiple stays at today's: on our panel prices closed no measurable share of the gap to a value that reads no
    price within a year (M1, backtest/converge.py: Frankel and Lee's V_h at the payout's two bounds, each market's
    12-month slope interval spanning 0: CN +0.014, US -0.003, HK +0.008 a year), so the rule written before the run gives
    a rate of 0 and the page says the value's gap is the longer-run case. The expected return is the target's growth plus
    the dividend yield.
  - *Each page says* what cash the holder can receive (the next dividend and the first year's free cash flow a share, the
    part kept in the company the holders' too), what the price assumes (the reverse solve on the price a buyer pays, in
    the main method's terms), and what would prove the case wrong (next year's driver beyond the consensus's other end,
    the assumption in dispute moving the multiples' way, the value's low end).
  - *Drug makers* (Damodaran's two drug industries, value.drug_maker): page 1 says what the general model can't see until
    stage 54 (a drug's volume and price, patents and exclusivity, the pipeline), so those risks aren't in the range.
- **Since stage 48: a trailing year above the year's forecast is investigated, never assumed a one-off** (finding R5;
  research/oneoff.py; BACKTEST.md section 48).
  - *The trigger:* the trailing revenue or profit above the consensus for the fiscal year under way by more than the
    forecasts' own spread: Yahoo's high EPS over its mean for that year (the only spread the free sources give; revenue
    takes the same share). Novo Nordisk: DKK 333.7bn trailing against 311bn, a spread of 4.9%.
  - *What code reads, in order:* a forecast in another currency than the report (compared at today's rate, and said);
    CN's 非经常性损益 (the trailing profit less the trailing 扣非 profit); the gains a US 10-Q or 10-K tags (sales of
    assets and businesses, listed stakes marked to market, unlisted ones written up: us.UNUSUAL), net, after the marginal
    tax rate (restructuring and
    impairments are named only: they lower the profit, so they can't explain one above the forecast); the quarters'
    pattern: a quarter of the last four above the median of the others by more than the spread, where the same quarter
    a year before is listed and wasn't (else it is the season, or can't be told from one: Yahoo's five quarters test
    only the latest; CN's statements give eight), is the item, at the trailing gross margin after tax (a rebate
    reversal or a licence fee has no cost, so this leaves part of such an item in the profit rather than take out more
    than the quarter shows).
  - *What follows:* where an item is found, the trailing revenue, operating and net profit are restated without it (the
    reported ones kept; the items are apart, so a gain and a quarter both come off the profit) and page 1 names it (一次性项目核查); where none is found, page 1 shows the gap, and the methods on
    trailing figures (the own P/E, the regression, a closest multiple on trailing figures; not the own P/B: the book
    moves little with one year) take it in their range:
    their low end falls by the gap. The forecasts and the DCF, which read the forecasts, are untouched.
  - *On the bench* (development and spot companies, frozen 2026-11-30): CN 1 restated (招商银行's 非经常性损益), 24 none,
    26 without a spread (Yahoo has no year for most CN names); Hong Kong 6 unexplained, 24 none, 17 without; the US 13
    unexplained, 1 currency, 34 none, 11 without. Revenue triggers are mostly revenue defined another way by the
    analysts (Blackstone, Dominion, S&P Global: 2-11% above, on spreads of 1-5%); profit triggers are mostly real one-offs
    the frozen sheets can't explain: Zoom's tax benefit (+144%; no tag read), Amazon's Anthropic stake (+60%; the frozen
    sheets predate the tags: run on SEC's data through us.latest, the $63.9bn of stakes marked up over the year to
    2026-09 restate its trailing profit from $134.8bn to $86.8bn), 三生制药's licence fee (+224%) and 长和's disposals (+52%) (Hong Kong has no tagged source). Novo Nordisk on
    its live sheet: its quarter to 2026-03-31 is DKK 18.0bn over the others' median (the rebate reversal), but Yahoo's
    five quarters don't list the quarter a year before, so it can't be told from a season and isn't restated (the stage
    review's finding: a first version restated it); its gap (revenue +7%, profit +11%, spread 4.9%, the forecast in
    USD) is shown and widens the trailing methods' range.
- **Since stage 47: one basis for the rate** (R3; research/rating.py, compare.py, words.py; BACKTEST.md section 47).
  The DCF's cash flows follow the analysts' forecasts ("Forecast", Since stage 47), as the implied premium assumes (it is
  solved on the index's cash flows from analysts' estimates), so the market ratio leaves the value, the ranges, the
  target and what the price needs; the reverse DCF solves on the price a buyer pays (rating.reverse). Stage 39 divided
  by it because a stock priced like its market then came out at its price; but the ratio holds both what the market
  pays and what our rules get wrong for every member, and dividing hid the second. Page 1 shows the market's value over
  price (its members' values over their market values, value-weighted) beside the company's own ("大盘对照"), never
  divided in (rating's `market_view`). The discounted method's group error (backtest/combine.py `discounted`) is now
  ln(value / price): measured again for stage 49 (stage47_errors, stage47_spreads), while combine.SPREADS keeps stage
  41-42b's errors, measured on divided values, until stage 49 replaces them; stages 47-49 are merged together.
  - **The members' gap, traced one change at a time** (backtest/forecast.py `members`; BACKTEST.md section 47; value
    over price, value-weighted, non-financials): the US 0.48 before this stage, 0.65 with the forecast years and the
    fade, 0.68 with the margins held, 0.55 with the reinvestment floor; CN 1.15, 1.13, 1.18, 0.89; HK 1.85, 1.91, 1.95,
    1.56 (China-based 2.06 to 1.73, the others 0.82 to 0.73). Damodaran's lowest and highest premium span US 0.66-0.44,
    CN 1.11-0.68, HK 1.96-1.20. In Hong Kong the currency moves most: CNY reporters at the HKD riskless rate take
    China-based non-financials to 1.11 and financials from 2.90 to 1.96; the rule stays the cash flows' currency's rate
    (Damodaran's), and which one a CNY reporter priced in Hong Kong takes is stage 49's choice. Financials, valued on
    book and ROE, didn't move (US 0.90, CN 2.35, HK 2.90). Not closed: the rate is never solved from prices and the cash
    flows aren't tuned. What may hold the rest, untested: the US's largest companies (stage 39: the 50 largest at
    0.41-0.45), and members' forecasts from the daily tables (no revenue consensus for CN and US members, no Nasdaq EPS
    years). Morningstar's published price over fair value, the outside check, couldn't be opened.
- DCF (FCFF, 10 years, the structure of Damodaran's "simple Ginzu"), discounted at a published rate ("Rating", "Since
  stage 39"): the reporting currency's riskless rate, Damodaran's current premium and the company's country risk for its
  equity, and its debt by its weight and cost. After the ten years, the return on new capital stays above its cost for
  the years a graded moat gives, then equals it (Morningstar's three stages; the moat measured from data, "As built",
  stable period). Stages 15-38 solved the premium from the market's price; before stage 15 it was Damodaran's country
  premium times a relevered industry beta.
- Operating profit (sheet.ebit; since stage 13 on one basis with the equity bridge, Damodaran's treatment of
  non-operating assets: their income out of EBIT, the assets at book in the bridge, cash apart). US filers: the
  operating income they report (SEC's OperatingIncomeLoss), with long-term investments at book (SEC's
  LongTermInvestments, else equity-method stakes, long-term marketable securities, private stakes and other long-term
  investments); cash with its short-term investments, and since stage 19 where a year carries none in SEC's standard
  tags and the second source's (Yahoo's) cash and short-term investments is more than 5% above it, the second
  source's (companyfacts leaves out a filer's own tags: NVIDIA's FY2026 10-K puts 52bn of securities under
  nvda:MarketableSecuritiesAndEquitySecuritiesFVNI, so its cash read 10.6bn; history years of Alibaba, Novo Nordisk and
  TSMC too); since stage 51 only where the balance sheet has current assets, and its long-term debt filled the same way
  (us.with_second, 51 (n)). CN general companies: 营业利润 less 投资收益, 公允价值变动收益 and interest income (财务费用's and a
  finance subsidiary's 利息收入), plus interest expense, with 长期股权投资, 其他权益工具投资, 其他非流动金融资产,
  债权投资 and 其他债权投资 (可供出售 and 持有至到期 before 2019) at book; 交易性金融资产 count as cash. HK: pretax
  profit plus finance costs less interest income and the share of associates' and joint ventures' profit, with those
  stakes at book; a fair-value change has no line of its own in Eastmoney's HK tables (Tencent's sits in 其他收益
  with its investments' disposal gains; BYD Electronic's 其他收益 is mostly operating), so financial assets at fair
  value stay out of the bridge while their gains stay in profit. Banks, insurers and brokers: their investments are
  their business, unchanged. Since stage 21 an insurance carrier in an operating sector ("Which playbook": UnitedHealth)
  keeps its cash and investments in the business: they back its claims and, under Regulation S-X Article 7, their
  income is a revenue line, so its operating income carries it; they are in its invested capital (its return on
  capital and sales to capital) and the bridge adds none (UnitedHealth's 28bn of cash and 54bn of investments). EV/EBIT's EV leaves the same assets out.
- Multiples: the stock's own 5-10-year multiple on its trailing profit or book (next year's consensus until stage 41), and the closest companies' (since stage 40).
- **Since stage 40: two market-based values beside the DCF** (V7; research/relative.py; measured by backtest/relative.py,
  BACKTEST.md section 39). Both say how the market prices companies like this one today. They are market prices already,
  so neither is divided by stage 39's ratio, and each figure says its basis on the page, in the facts and in the words.
  Neither has evidence that it predicts returns (below), so neither is called a forecast.
  - **The regression** (relative.implied): what the members of its group would be worth with its accounts. It reads no
    analyst, so it doesn't use the consensus a second time. It is refitted from each day's snapshot (the one the
    screening reads), on the members of its form (banks, insurers and brokers; the rest) in the market that prices it
    (stage 39's groups), with every line of the company itself left out. It is not a method of any type: it has no part
    in the main method, the range, the cross-checks' votes, the rating or the target (a test), until stage 41 combines
    the methods.
    - *Non-financials:* the log of market value over total assets, on the log of sales over assets, book, the gain and the
      loss over assets, whether there is a loss, the log of sales growth, a level for each sector with 10 members or more
      and, in Hong Kong, one for China-based companies. *Financials:* the log of price over book on the return on book and,
      in Hong Kong, the home. *REITs:* none (their profit carries revaluations; the papers leave SIC 60-69 out).
    - *What the sources say.* Bartram and Grinblatt (JFE 2018, the accepted version's text read in full, its tables seen as
      images for two of them) regress market value on 28 accounts each month, by least squares, each over total assets
      held to its 5th and 95th percentile. Gaps were followed by 4-10% a year of risk-adjusted return, fading in about 34
      months. They call the values crude and use only their ranks: the cheapest fifth was "underpriced" by 538%, and it was nine times
      smaller than the dearest. So the papers support the idea, not the accuracy of a value, and this stage measured that itself. Their
      2021 paper (36 countries, October 2019 version; its text read, not its tables) has China and **not Hong Kong**: equal-weighted spreads of
      0.26% a month in the US (not significant) and 1.23% in emerging markets. Hou, Mo, Xue and Zhang (NBER 26060, 2019; its
      introduction to section 3.2, section 3.6, its Table 9 and appendix A.4 read) repeat the US one to 2018: 0.92%, 0.50% and 0.46% a
      month for micro, small and big companies, mostly explained by investment and profitability. Geertsema and Lu
      (2023): not read. Wiley refused it (403) and Vlerick's repository dropped the connection, so no choice
      rests on it. core.ac.uk refused Bartram and Grinblatt's (403): not tried again.
    - *Four departures, each measured* (section 39): (1) **Logs.** In amounts, 8% of today's US non-financials (13% on past dates) come out at zero or
      below. Logs give none, and have smaller errors than the published least squares in the US and Hong Kong (0.40 against 0.55 and 0.47
      today; 0.44 against 0.53 and 0.50 against 0.68 on past dates). In CN they don't (0.43 against 0.42 today; their large errors are bigger: 1.14
      against 0.79 at the 90th percentile). (2) **No constant and no size.** Two equal companies merged are worth twice
      one (the papers' law of one price; their 2021 version without a constant also worked). Their constant is what makes
      the smaller companies look cheap: companies beyond the 200th come out 0.34 (US), 0.38 (CN) and 0.58 (Hong Kong) too high
      in logs in the published form today, and 0.06, 0.07 and 0.09 in this one. The review's prototype had a size term, which is why its largest companies were far too low:
      without it the ten largest's bias goes from -0.99 to -0.15 in the US, -1.15 to +0.20 in CN and -1.11 to -0.44 in Hong
      Kong (3-4 companies each). (3) **Damodaran's industries** (Liu, Nissim and Thomas: the same industry beats the whole market):
      until stage 48 the market's own sectors (an error of 0.40, 0.43 and 0.40 today in the US, CN and Hong Kong, against 0.44,
      0.50 and 0.45 without them); since stage 48 (finding R6) a level for his industry where it has 10 members or more, else
      for his sector, and one for the members he doesn't class (relative.level). The median error moved from 0.40, 0.45 and 0.39
      today (US, CN, HK non-financials) to 0.40, 0.43 and 0.44, and on past dates from 0.42, 0.41 and 0.53 to 0.41, 0.40 and
      0.54 (BACKTEST.md section 48): one classification for every market, close to the markets' own (stage 40 found the two
      about equal, stage40_classes.md), with Hong Kong a little worse today; its groups' limits are measured again for stage 49. (4) **The home in Hong
      Kong**, as stage 39's groups. Theil-Sen (the paper's second estimator) and the 1st and 99th percentiles (Hou and others') move the median error by 0.02 or
      less, so the paper's least squares and 5th and 95th stay. Gross profit helps the US on past dates and hurts CN today, and a fifth of past US
      companies don't report it; dividends aren't in CN's and Hong Kong's past frames (in the paper they made the signal worse).
    - *Outliers and missing figures.* Each account over assets is held to the members' 5th and 95th percentile, in the fit and for
      the company (the paper's rule); the loss flag isn't, as it is 0 or 1. A row without a figure is left out of the
      fit, and a company without one has no value. A fit needs 10 members for each coefficient (Damodaran's floor of 10, read per coefficient). Total
      assets are the reported ones (SEC; Eastmoney for Hong Kong, in CNY; Yahoo's for the A-shares, whose snapshot has
      none), and for the company, the last fiscal year's plus what its equity has gained since. Book over (1 less the debt
      ratio), the first version, leaves out the minorities (万科 12 times its market value, for 24) and fails near a zero
      equity: it was found in the sheets' check, and **every measurement was run again with the reported ones**. No group passed or failed differently.
    - *Where it is used: groups whose error was measured and allows it* (relative.ERRORS and GROWTH). A company has a group (a
      loss, or a profit and its place by market value among its form's members) and a fifth of sales growth. Each must pass on
      today's members **and** on the past Junes (2018-2023; CN's frames start in 2019): (i) at least 10 development companies (Damodaran's floor); (ii) its
      median value over price between 0.80 and 1.25, Morningstar's narrowest band, so that the bias can't set a rating by itself; (iii) half its middle
      half of prices at most 75% of the value, Morningstar's widest level. **Used:** CN non-financials outside the ten
      largest (loss-makers too); US non-financials from the 51st, not loss-makers (too wide); Hong Kong's non-financials from the 51st to the
      200th and its loss-makers; US banks, insurers and brokers with a profit, from the 11th, in the third and fourth growth fifths; CN's, 11th to 50th, in the fourth and
      fifth. **Not used:** the ten largest of every form (3 to 9 companies measured); the US's 11th to 50th (0.70 today, 0.86
      on past dates) and Hong Kong's (0.83 and 0.77); Hong Kong's beyond the 200th (1.09 and 1.27); Hong Kong's financials
      (its growth fifths have 4 to 7 companies); REITs. The three limits were set after the first tables by group
      had been seen. Their levels come from rules already in the project. The growth test was said before its table was run (the slowest and
      fastest fifths' bias had been seen for earlier forms), and was kept as said when it took out most financials, whose errors are the smallest. A wider test for
      them (by thirds, say) would have to be set before its results are seen.
    - *The size tilt (entry 42).* The groups by size are the test for it, the ones that fail aren't used, and each of the others
      has its own measured range. By market value a test of size is partly a test of the error itself: a company priced far
      above its accounts is likelier to be among the largest, so any imperfect method looks too low there. By sales, which the price
      can't move, the largest come out too **high**: the 11th to 50th by sales (non-financials) at 1.40 of their price today and 1.49 on past dates in CN, 1.27 and
      1.26 in Hong Kong and 1.45 and 1.47 in the US. CN's 51st to 200th do too (1.46 and 1.28), and by market value they
      pass; the US's lean the same way (1.18 and 1.15). Both are shown (section 39).
    - *Its range:* the middle half of the prices the group's companies have at that value (the measured error, today and the past
      Junes together). It and the value are also given a year on, rolled like the discounted methods (the cost of equity less the dividend).
  - **The closest companies' multiple** (relative.multiple) replaces the industry's (value.peer_medians is gone), as the
    same cross-check, or a stand-in main method when a DCF is worth 0. An operating business's multiple is P/E with a
    trailing operating profit and EV/Sales without, as before (entry 41 decides the step at a profit of 0).
    - *Which companies:* the 10 nearest of the market that prices it (and, in Hong Kong, of its home; the other home
      joins only when its own has fewer than 10) in Damodaran's industry where 10 of them have the multiple, else in his sector
      (since stage 48, finding R6: the market's own sectors filed Altria and Philip Morris under health care beside Novo
      Nordisk; relative.first_industry), by business (his industry; another counts as 20 percentile points), growth, margin and size, as percentile
      gaps squared (stage 37's distance). Growth is the consensus EPS's a year, over the forecast years the daily table has (3; Hong
      Kong's 2) on both sides (EV/Sales: the revenue's), else the last year's; a company in the daily table is measured by its own row there, as the
      others are (the first version took the company's growth from its fact sheet, another definition: the stage review); the margin the operating one (EV/Sales: the gross one); the
      size sales, because a market value would choose the peers by the price being tested. The company's own lines are left out, a
      measure it lacks isn't counted and a peer without one that is counted is left out. Fewer than 10: no multiple
      (two CN checks the old rule gave, on 6 and 2 usable companies, are gone). Its industry and sector are its own line's
      among the pricing market's members (a US line of a China-based issuer: its Hong Kong line's; he classes none of the 11
      such companies in the US list), else its fact sheet's, else, for a company he doesn't class (Novo Nordisk), the most
      common of his among the members of its own market's peer group (relative.place). On the development rows the
      closest P/E's median error moved from 0.26 to 0.22 in the US and stayed at 0.30 in CN and Hong Kong; EV/Sales' from
      0.38 to 0.39 (US), 0.38 to 0.39 (CN) and 0.59 to 0.68 (Hong Kong), today (BACKTEST.md section 48).
    - *Sources:* Liu, Nissim and Thomas (JAR 2002, its text and tables but for the end of appendix B read): forward earnings price companies best (half
      within 16% of the price), sales worst, EV worse than price for sales, and the same industry beats the whole market. Cooper and Lambertides (2023, read in full but for two of their regression tables' figures): 10 companies in the industry with the
      closest growth do as well as all of it, fewer have more very large errors, and five do as well when their growth is within a
      point of the company's (80% of cases). Both measure closeness to prices on US companies with analysts, and neither tests returns. Both are measured again
      here in three markets.
    - *One basis for both sides.* Forward earnings (or sales) are used when the company and 10 comparable ones have them, else
      trailing ones on both; a forecast loss gives no P/E. Until now the peers' **trailing** multiple was put on **next**
      year's profit, so growth counted twice. The result is worth today, and is rolled a year on like the
      discounted methods. The page says which, how many companies, their names and the middle half of their multiples.
    - *Ten, and their median.* On the development companies, five and ten can't be told apart for P/E in any market (mean difference in log error -0.007 to
      +0.010, every 90% range across 0), and twenty is worse in CN and Hong Kong. Growth, margin and size each are kept as the
      entry asks: without margin and size the error is larger in CN (+0.054), and not measurably in the US (+0.009) or Hong Kong (+0.015). Against
      the industry's median (forward) the ten are better in all three (US, CN, Hong Kong): -0.023, -0.100 and -0.052. *Harmonic mean or
      median:* Liu, Nissim and Thomas find the harmonic mean better. **On their measure (the error as a share of the price) this data agrees:** its mean error is
      -0.02 to 0.00 for P/E and the median's -0.09 to -0.11. In logs, where twice too high counts as half, the harmonic
      mean is too low (P/E -0.05 to -0.11, EV/Sales -0.25 to -0.81) and the median isn't for P/E (-0.03 to +0.02; for EV/Sales it is too low too, -0.10 to -0.40). The rating
      asks on which side of the companies' prices a price falls, so the median, with as many above as below, is used.
    - *Whose industries:* the market's own. Damodaran's are no better overall (his less theirs, mean log error: -0.016, 90% range -0.032 to 0.000 in the US,
      -0.005 in CN and +0.025 in Hong Kong, 0.000 to 0.054), and he doesn't class 129 of the US's 656, 48 of CN's 718 or 67 of Hong Kong's 351.
      This was measured **after a spot check**: Novo Nordisk, which he doesn't class, was set beside Altria, BAT and Philip Morris, which the
      US source calls health care. It isn't changed for one company.
    - *Error:* P/E 0.26, 0.30 and 0.31 (median log error in the US, CN and Hong Kong). It is measured on the daily table's next-year profit. A
      report's own, from fresh brokers and the reported part, is 0.54-1.10 of it in CN (the middle nine tenths of the companies), 0.85-1.01 in Hong Kong and 0.69-1.00 in the US, so a live value's error is larger. EV/Sales for companies with an operating loss is
      0.77, 0.49 and 0.57, typically 1.6 to 2.2 times too high or low, with 30 to 43 companies a market (0.42 for CN's forward one):
      it says little, and stage 41 decides whether it counts.
  - **The same consensus once.** PEG went in stage 38. The closest companies' P/E and the stock's own-history P/E read one EPS
    consensus. An operating business has both, and the vote is against the main method only when more than half of its checks are opposite: with
    two P/Es both must be, as one vote for the two would ask, so nothing had to change (entry 41 sets the combination). The
    regression reads no consensus.
  - **Against later returns:** section 39. The regression's gap to the price doesn't predict 12-month returns on
    development companies and years (rank correlations -0.01 in the US, +0.03 in CN and +0.05 in Hong Kong, every 90% range across 0), nor do E/P (but for CN's +0.06, with a range from 0.00 to
    0.11) and B/P. The forward multiples can't be tested: the dated forecasts here start in 2026. The published study's result is reproduced in part on our data. With the paper's Theil-Sen the US's equal-weighted spread is
    +0.72% a month (+0.06% to +1.48%), near its 0.68%. Built with its least squares, the US's value-weighted spread is -0.87% a month (90% range -1.38% to -0.26%), outside the published +0.23% to +0.55%. Without the 50
    largest companies it is -0.14% (-0.70% to +0.80%), which holds them. CN's equal-weighted one (-0.46%, up to +0.60%)
    is below the emerging markets' 1.23% (the paper gives none for China) and follows its years: -2.27% a month to 2020 and
    +1.05% after. Book over price over the same companies does the same (-3.49%, then +2.09%). So the largest companies and the years 2018-2020, when cheap stocks lost, are consistent with the gap, but the ranges are too wide to prove either
    cause, and what is left in CN isn't explained. The later years alone are no evidence, and our history can't go back further. The shipped regression
    went the wrong way in CN over 12 months: its cheapest third did 6.53% worse than its dearest (0.56% to 14.60%). Two
    differences aren't tested: our 6 accounts for their 28 (their footnote 40: three give about half the alpha), and our largest-company universe.
- The fair value: the type's main method a year from now (an absolute method's value rolled forward 12 months at the
  cost of equity less the dividend); the other methods (a multiple on the next 12 months' consensus) are its
  cross-checks; bear / base / bull values from the main method's inputs at their 25th and 75th percentile, combined
  (since stage 18, "Rating"); a sensitivity grid.
- The 12-month target (since 2026-11-12): the price a year on if it earns its cost of equity (less the dividend) and
  closes a third of its log gap to the fair value, as prices converge on fair value "generally within three years"
  (Morningstar's Equity Research Methodology, 2020) and value-to-price predicts abnormal returns for up to three years
  (Ali, Hwang and Trombley 2003; Frankel and Lee 1998). Before, the target assumed the whole gap closed within the
  year, which is what sell-side targets assume and why they are met only about 4 times in 10 (Bradshaw, Brown and
  Huang 2013): 比亚迪 +133%, 腾讯 +70%, Apple -26%, Snowflake -54% a year from a model's value, with no event to move
  the price that far (your words, 2026-11-12: "such dramatic price shifting drivers ... are usually caused by black
  swan or very obvious impactful events ... that hard to be missed by the street consensus but only captured by you").
- The street's target and rating are shown for comparison only and never feed ours; the report says where and why ours
  differs.
- Companies over comparable companies' paths (stage 25 for fast growers and loss-makers, every type with a DCF since
  stage 38, which replaces the comparable companies, today's terms, where the paths take over and the range below:
  "Forecast"; docs/reviews/REVIEW-2026-11-23.md, F3; research/comparables.py).
  Value is convex in growth, so a DCF on the median path sits below the average over the paths that can happen; for a
  mature company the paths are close, for a fast grower or a turnaround the gap is most of the answer. For the fast-grower
  and loss-maker types the fair value is the mean of the DCF over the revenue paths comparable companies actually took
  (Damodaran, "Valuing Young, Start-up and Growth Companies", 2009, and "Valuing Distressed and Declining Companies",
  2009: simulate growth and margin, weigh failure in; Mauboussin and Callahan, "The Base Rate Book", 2016; Rappaport and
  Mauboussin, "Expectations Investing"). No distribution is fitted. The choices:
  - The paths: every company-year with 3 years of revenue behind it and 10 ahead, in the same market. CN 2012-2015 starts
    (4 cohorts); the US from SEC's frames (4 cohorts, dead filers kept: the US history tables start in 2015 and hold only
    today's top names); HK's tables start in 2015, so one cohort (2018) with 7 years, then the company's own fade to year
    10, said on page 1.
  - Comparable: the same size fifth at the start and the same 3-year growth band (falling, 0-20%, 20-50%, 50%+: Lynch's
    20% and the review's 50%). At least 30 companies (a code's choice: Damodaran's floor of 10 is for an industry average,
    and a mean over a right-skewed distribution needs more), else the adjacent size fifths, else every size, else the one
    path as before, said. A company counts once however many start years it qualifies in (its windows share a weight).
    An A+H issuer is one business on one set of paths: the A market's (four 10-year cohorts against Hong Kong's one of
    7) and the A line's 3-year growth, else its own, else the other line's (rating.path_group).
  - Today's nominal terms: each year's growth is restated by today's base rate (the size fifth's median 5-year growth in
    the latest window, in the same table) over its cohort's median that year, the rule value.paths' base rate already
    follows: the 2010s' nominal growth doesn't enter a value discounted at today's yields.
  - The consensus years stay as forecast; each path takes over after them, from the same year of its own window (a
    window's first years, usually its fastest, are the ones the consensus replaces). Margins and capital are the company's own
    (stage 23's rules). The long-run margin is valued at its source's 25th, 50th and 75th percentile, a third each:
    Damodaran's simulation draws "revenue growth rate, margin and interest rate", and for a young company the margin it
    will settle on is as unknown as its revenue. Thirds are code's reading of three quartile points.
  - Failure: a company that stopped reporting after its revenue fell below half its peak in the window takes the distress
    sale value (Damodaran: going concern x (1 - P) + distress sale x P; proceeds as a percent of book assets, cash added,
    equity 0 when debt exceeds them): 25% of book operating assets, his worked assumption, plus cash and stakes, less the
    claims ahead of common holders, at least 0, not discounted for the year of failure (his formula's form). A company that stopped with its revenue intact was most likely bought: its
    outcome is unknown and it is left out. A window with a year of 20 times or a twentieth of the last is a unit error or
    a reverse merger and is dropped (rule 5), the 3 years before the start included, so a true 20-fold year is lost with them. Limits: CN and HK hold today's listings, so their failure share is near 0
    and the mean is overstated until stage 27; ST history isn't in the tables.
  - The bear and bull are the paths' 25th and 75th percentiles (Morningstar's reading of its scenarios), instead of the
    inputs combined as independent; a skewed group's mean can sit above the 75th percentile, and page 1 says so.
  - What the price needs, for every DCF type (comparables.needs): the revenue in year 10, as a multiple of today's, at
    the forecast's long-run margin, 1.5 times it and twice it, and the share of comparable companies that reached it.
    It solves whenever new capital earns more than it costs (stage 23's sales to capital). Page 1 leads with it, then the
    expected value and its range. The "absolute view" (Damodaran's published premium and an industry beta) left page 1
    and DeepSeek's fact keys: it decides nothing and a reader took it as a second fair value (招商银行 163 against a
    price of 44); it stays in valuation.json.
  - An A+H issuer's two lines take one mature-peer margin (until stage 37, "Forecast": the line whose peer group has the
    most profitable members, at equal count the A line's; now the A line's, else the line's that has it; rating.shared_peers), since one business doesn't settle on two margins (君实生物: Damodaran's
    global 7.5% on the A line, 24.3% from its HK peers).
  - One year that isn't the business (value.one_off): an operating profit after a loss in every fiscal year on record (3
    at least), revenue at 3 times or more the last 3 years' median, those years not growing, and no analyst forecasting a
    profit in the last year covered. The type tests then read its normal year, the 3 years' median revenue and margin
    (Damodaran normalizes a year that isn't normal, "Investment Valuation", ch. 22): operating costs over twice that
    revenue make it pre-revenue (不评级, the type table's own test), else it is a loss-maker whose forecast starts from
    that year. The 3 times is code's reading.

#### Rating (code)
**Since stage 51 (2026-12-13; entry 51 (h)-(j)): the company's place in one ranking of its market, with no pass-or-fail
line** (judge.estimate, band and verdict; market.rated; config [rating]; BACKTEST.md section 51).
- **The estimate:** the expected return over the year against the market = score_slope x (the daily score's percentile
  among the scored names - 0.5) + gap_slope x (the percentile, among the members, of the value against its centre over
  the price - 0.5). The slopes are what each part has earned in a year on our history beside the other (score: CN
  0.066, US 0.010 with an interval across 0, HK 0.099; the gap 0.017 in every market: 51 (i)). A company outside the
  scored snapshot has its score at the middle.
- **The rating:** 买入 in the top 53% of the members' estimates, 卖出 in the bottom 12%, 持有 between; a company outside the
  members is read against the same cut-offs. One function for the members' table and a report. Page 1 gives the place
  and each part with its weight.
- **Evidence, not rules:** the quality screen, the checklist veto, an uncovered dividend, the uncertainty level, the
  12-month base case and the street's target are shown with what they say. A late periodic report keeps a company off
  the lists and its confidence low; it doesn't move the rating.
- Gone with it: Morningstar's discount table as the rating (judge.stars), the blocks' demotion, the alarm and its
  demotion (judge.follow, extreme) and the year's check, with the figure it read (the industry's or group's median base
  case, value-weighted: where one company is half its industry, Lilly or NVIDIA, that is its own). Their bullets below ("The table", "Blocks stay", "The alarm",
  "The year's own figures") are the rule until stage 51, kept for their evidence; the value, its centre, its groups and
  its range are as written there.

**Since stage 49: the intrinsic value against its group's centre; one table; confidence from four items** (findings R7,
R8, R9 and S6 of docs/reviews/REVIEW-2026-12-06.md; research/rating.py, judge.py, combine.py, market.py; BACKTEST.md
section 49). Stages 39-48's rules it replaced, word for word: docs/archive/METHOD-BEFORE-49.md.
- **What the rating reads.** The intrinsic value (内在价值, "Valuation and target price", Since stage 49) set against its
  market: price / (value / centre), where the centre is the value-weighted median of the value over price of the members
  valued by the same rules (market.worth: half the group's market value sits in members valued below it), in the
  company's market, main method (the DCF, the normal-year DCF, the dividend model, the excess-return model, the book
  model: the method fixes the form) and home (Hong Kong: China-based or not); until stage 51 its error group too
  (51 (n): a company earning 1-3% of its sales was read against loss-makers worth a quarter of their price)
  (combine.group: the 50 largest of its form, the next 150, the rest; the loss group where combine.loss_share is 0.5 or
  more, so nothing steps at a profit of 0; never a REIT, whose profit carries property revaluations and whose dividend
  model rests on no margin to reach). A group with fewer than ten valued members takes its form's (then, as before, its home's and its market's). Why relative, by method and by
  group: the DCF's gap to the market is unexplained (stage 47: US non-financials at about half their price), each
  method has its own (US members: the DCF 0.38 of their price, the dividend model 0.72), and the error table (below)
  measured it biased for loss-makers and the smallest; read absolutely, against the form alone or across methods, the
  rating would call a whole market, group or method dear from a model gap (the first bench run did: 36 of 127 卖出,
  most of them loss-makers and the smallest; across methods, 33 of the US's 53 dividend-model members came out 买入
  against 42 of 593 on the DCF; BACKTEST.md 49).
  The Goal is the index fund, so a stock valued like its group comes out at its price. The page says the value and the
  centre, and that the rating never judges a market or a group.
- **The table:** Morningstar's (judge.LEVELS, as since stage 15): 买入 at a price of at most (1 - discount) of the value
  against its group, 卖出 at (1 + premium) or more, 持有 between (judge.stars). Why this number and not the target: the
  12-month target keeps today's multiple (M1 found no convergence within a year), so its bands would read next year's
  growth alone and leave nearly everything 持有; the year's own figures check the rating's direction instead (below).
  Stage 51's Buy list reads the same relative value and the same check, so a Buy name is 买入 here unless a block or a
  red flag differs (see below).
- **The level** comes from the value's own scenarios (judge.scenarios: the analysts' low and high, the moat off and
  on, the comparable paths' quartiles or the margin's and growth's), one level up for each earnings red flag (Beneish,
  the earnings signals: as before) and one up where the value's error group (its market, method and group) failed
  stage 40's limits against its centre (combine.IV_ERRORS: ten companies, a median value over price within 0.80-1.25,
  a middle half no wider than the widest level), capped at extreme. A failed group widens; nothing switches off (until
  stage 49 the methods of a failed size group were left out, and a large company with none left was 持有 with no
  target). On the bench's day (2026-11-30) these passed: the DCF's 50 largest in every market (and Hong Kong's next
  150), the excess-return model's largest in the US (and its next 150) and Hong Kong, CN brokers' largest (the book
  model) and the US dividend model's 201+; every other group, a thin one included, sits a level up (BACKTEST.md 49).
- **Blocks stay:** the quality screen and the checklist veto (and an uncovered dividend for the income types) turn a 买入
  into 持有; a periodic report announced late (judge.late, as stage 46) too, with confidence 低.
- **The alarm** (judge.extreme): the value against its group at twice the price or more or half or less, the value
  or a 12-month base case that doubles or halves it (the value itself isn't read: the US DCF sits near 0.4 of the
  price across the members, stage 38's known level, so it would mark most companies and pick out none; stage 49c
  added it from a misread brief and removed it). It sets confidence 低 and leads page 1 with the assumption in dispute, and stage
  46's demotion stays in these terms (judge.follow): under the alarm a 买入 or 卖出 stands only where the 12-month base
  case gives the same rating through the same table (price over the target plus the dividend, at the value's level);
  else 持有, and page 1 says why. Why: the rating's horizon is the holding year (entry 49 (c)), and a gap of twice or
  half the price is one a year's prices nearly never close (the 400 largest of each market's history: 2-5% each way,
  stage 46), so the model's assumption is likelier wrong than the market; without it, the second bench run rated 28
  companies 卖出 on a DCF of a fifth of the price or less (Smucker's at 1/85) and one 买入 whose own year falls 40%
  (BACKTEST.md 49). The base case doesn't set a rating; it only has to agree. The street's target is shown beside it
  and triggers nothing.
- **The year's own figures** (the fifth amendment, from the stage review; its bar since stage 49b): outside the alarm
  too, a 买入 stands only where the 12-month base case's expected return (with the dividend) is at least its
  industry's (the value-weighted median of the same figure over the market's members in its Damodaran industry:
  market.industry_year, since stage 49c), else its group's (the members of the group its value is read against:
  market.year), and a 卖出 only where it is at most that; else 持有 (state "year"), and page 1 says both figures and
  which companies (同行业公司 or 同组公司). Fewer than ten base cases: the next one; then the market's required return.
  Why the industry first (stage 49c): the base case is the consensus's growth at today's multiple, and what an
  industry shares, its outlook and its analysts' optimism, cancels within it; the DCF's group mixes utilities with
  the megacaps that grow fastest (PSEG +15% with a 3% dividend, 卖出 against a group year of high growers). Why: the rating's horizon is the year held (entry 49 (c)) and the Goal
  is the index fund, whose expected return is that required return; the value against its group is a long-run case
  that M1 found no closing of within a year, so a rating whose own year points the other way contradicts itself on the
  year the reader holds (the bench before it: Amazon 卖出 beside +39%, Palantir +64%, 东方甄选 +80%; KMB, SOBO and
  Tencent 买入 beside less than the market's return). The threshold is the required return already on the page, not a
  figure set on the bench. Under the alarm judge.follow is stricter and stays; no target (an asset holder): the rating
  stands. Why the group's (stage 49b (c)): the consensus's next-year growth is optimistic, most in CN, so against the
  required return the check held a 卖出 far more often than a 买入 (the bench's medians of the base case over price: CN
  1.31, HK 1.26, US 1.08). Measured: CN's FY2026 EPS forecasts of February-April 2026 (Eastmoney's report archive)
  against the consensus of 2026-12-07, after three quarters reported: median ln -0.087 (1,198 companies, 69% cut),
  -0.134 at five analysts or fewer, -0.059 at thirteen or more; the US: Easton and Sommers (2007, read at the source),
  I/B/E/S one-year-ahead consensus 1993-2003, a mean error of -2.0% of price and an implied return 2.84 points too
  high (1.60 value-weighted), less in larger firms; HK: no study found, nothing measurable on our data (the dated
  archive starts 2026-10). Against its group's base case the shared optimism cancels whatever its size, in the markets
  where it can't be measured too; a level correction by a measured average (the alternative, rejected before running)
  would leave its spread across companies and rest on 1993-2003 for the US. Limit: a company followed by fewer
  analysts than its group carries more optimism than the group's (CN's -0.134 against -0.059).
- **What the bench can't show** (the stage review's): the centre reads prices (its members' values over their own
  prices), so the rating is relative by design: it never calls a group dear, and a stock valued like its group comes
  out at its price. The amendments that set the centre and the year's check were each prompted by the development
  bench's ratings or spot pages, so those 132 companies don't validate them; the error table's median limit nearly
  holds by construction against a median centre (the middle half's width is the part that tests anything); and nothing
  here tests outcomes. The research record's dated forecasts will, as they mature (stage 46).
- **Confidence** (entry 49 (d)): four items, each said on page 1 with its figure: the analysts (at least
  signals.MIN_ANALYSTS, and next year's EPS forecasts within 20% either side: the low level's discount), the history
  (at least value.MOAT_YEARS fiscal years), the range (the scenarios' own level low, medium or high), and agreement (the
  multiples as one voice inside the value's range against its group). 高 when all four hold; 低 when two or more fail,
  or on the alarm or a late filing; 中 otherwise. Methods that read the same prices count once: the closest companies'
  P/E and EV/Sales (split by the operating margin, combine.share) averaged with the regression are one voice; the own
  history's multiples are context (stage 48: their 12-month link didn't hold out).
- **The assumption in dispute** (rating.disputed), where the voice lands outside the range: what the main method would
  need to reach the voice's value against the centre, from the reverse solve on that price: for a DCF the larger move in
  percentage points of the 5-year revenue growth and the long-run margin; for the excess-return models the long-run ROE;
  for the dividend model the dividend's growth; else the multiple investors pay. Page 1 names it and what proves it.
- **不评级** (since stage 53 (s) an investigation, a sanction or a delisting risk still shows the value) only for stage 42b's reasons: no trustworthy price, an audit opinion or a hard red flag (rating.flags), no
  revenue (pre_revenue), no discounted value, or no centre (no members' values for the day). Every other company with a
  price, revenue and a forecast is rated (the spot checks: NVDA, AMZN, LLY, TSMC; BACKTEST.md 49).
- **The members' table** (market.values, every member of the day's snapshot): type, main method, value over price, its
  range's ends over price, the 12-month base case over price, the dividend yield, the loss share and the error group,
  and **since stage 49d** the group it is rated in (`place`: an ADR priced in Hong Kong has its size group there, as in
  its report, and counts in the US centres by its size here: `group`), the checks that act (`widen`, `block`), the group's centre, the level, the
  rating and what moved it. One appraisal for both reports: a member's sheet is facts.build's own, composed from its
  kept inputs at the snapshot's price, with no request; rating.read values it and judge.verdict rates it, as they do a
  research report's (tests/test_stage49.py compares the two through every step). So the lists read `rating` here and
  need no report built. What can still differ: a report refreshes its own inputs (the table's are up to a week old,
  its price the morning's; a share count changed since; an A+H issuer's other line outside the snapshot at its last
  month-end close), and only a report reads a HK or CN company's filings list, for a report announced late.

**Kept from stage 42b: one rule types a listing**
- **One rule types a listing, for its report and for its market's members** (facts.kind_of, which market.form calls):
  a bank or an insurer is what the market's own class says where it has one (the US: SEC's SIC, 60 depository
  institutions and 63 insurance carriers; HK: the industry type's 金融-银行 and 金融-保险; CN: the statements' template,
  else the 申万 industry, whose codes SW48 and SW49 the past snapshots carry), else Damodaran's industry; a carrier he
  files under an operating sector with an operating income stays general (UnitedHealth, as before); a broker is his
  Brokerage & Investment Banking, or the market's broker class for a company he doesn't classify (SIC 6211 also holds
  asset managers he files apart, BlackRock); in CN the template or 申万 decides all three; SIC 6798 is a REIT. Why the
  market's class first for banks and insurers: Damodaran values financial firms on equity because their debt is raw
  material, and deposits and float are what a regulator classes, while his datasets put custody banks, card lenders
  and life insurers under catch-alls (State Street: Investments & Asset Management; Capital One, Corebridge: Financial
  Svcs. (Non-bank & Insurance)). Before, the members' rule read his "Financial Svcs. (Non-bank & Insurance)" as an
  insurer (19 members: AXP, CME, ICE, Nasdaq, Coinbase ...) and "投资银行业" as a bank (HK's securities firms), and a fact
  sheet read his industry only (State Street and the foreign banks' ADRs he doesn't list were operating companies in
  their reports). Now, on 2026-11-30's members: 19 US, 10 HK and 3 CN members change form; of the 263 bench fact sheets
  only State Street and Itaú change type (both banks). Known limits: a lender he files as non-bank stays general
  (Ally: its SIC is 61, not 60) unless its interest expense is above its revenue (since
  stage 49c, facts.lender: its revenue is then net of the cost of the money it lends, so it is valued as a bank:
  Farmer Mac, 0.41bn of revenue against 1.22bn of interest; SEC's group 61 also holds Coinbase and Chime, so it doesn't
  decide it) or, since stage 51, deposits above its equity and debt together (51 (n): American Express, Synchrony,
  SoFi, Nu), as do Nu Holdings (SIC 6199, his Bank) and a past
  member no longer listed (its SIC comes from today's snapshot: Jackson Financial at one June).
**Since stage 39** (docs/reviews/REVIEW-2026-11-29.md, V1 and V2; research/value.py, damodaran.py, market.py; measured by
backtest/rules.py, BACKTEST.md section 38): a value at a published rate, set against its market's own value over price,
with one main method per type, the skills' checks acting and discrete risks as a scenario (judge.py, rating.py). It
replaces stages 15-20's rate, the return at which the market's members were worth their price, solved on simpler cash
flows than the members' own. A solved rate makes up for what the cash flows leave out, and it makes up most for companies
whose cash flows are far away (V1).
- **The rate** (value.inputs), in the reporting currency. Cost of equity = the government's 10-year yield less that
  government's default spread (the riskless rate) + the premium of a market without default risk + Damodaran's country
  risk premium for the company's country. The premium is the month's implied one on his home page (damodaran.premium,
  read once a month, with its date; until one is read, his January table's 4.23%): the trailing cash flows with
  adjusted payout, the measure behind his tables. It is over the whole Treasury yield, so the yield isn't netted against it
  twice: in the US the spread comes off the yield and back in the country premium. His industry tables confirm it:
  every US industry's cost of equity is 3.95% + beta x 4.46%, and 3.95% is the Treasury yield behind them (4.18%)
  less the US spread. The old absolute view added 4.46% to the whole yield and so counted 0.23 points twice. For a company
  in the same country as its market, the market that prices it drops out (its premium + the company's country risk over
  that market's = the company's own): it decides only the group the stock is compared with.
- **The published range:** his five measures of the day (3.55% to 6.08% on 2026-12-01), shown as a range of the cost of
  equity. January's table gives one measure, so no range. The rate is never solved from a price (a test), and it isn't
  moved in the scenarios: the analysts' range, the moat and the paths are.
- **The company's own risk: an equity beta of 1 for every company.** *For beta:* shrunk estimates predict a stock's own
  beta usefully over a year (an R2 of about 50%: Levi and Welch 2017, "Best Practice for Cost-of-Capital Estimates",
  JFQA), and they suggest 0.75 x a Vasicek beta + 0.25 x a target for a year and about 40% in all for 10 years. *Against:*
  an industry's beta predicts a stock's with an R2 of 4% ("should never be used"), which is what the old absolute view
  used; China's betas need about two thirds over 5 years, at an R2 of 21%, and Hong Kong isn't measured; the paper
  ends by finding it good practice "to assume that factor exposures are reasonably indistinguishable" for a cost of
  equity, "given projects and leverage", since high-beta stocks haven't outperformed. Dessaint, Olivier, Otto and
  Thesmar (2018 working paper) find that bidders using the CAPM overpay for low-beta targets compared with the market.
  Their model fits with a risk line half as steep; that half is assumed, not estimated, so no rule uses it. *Debt:*
  whether more of it should raise the equity's beta was tested on Damodaran's operating industries in three tables
  (US, global, China). It doesn't: their levered betas fall as debt rises, and one equity beta for all is closer to each
  industry's than one business beta relevered for its debt (mean errors 0.20 against 0.26, 0.23 against 0.31 and 0.27
  against 0.45), most of all where debt is highest. Safer businesses borrow more. So the cost of equity doesn't rise with
  debt, and the cost of capital falls with it.
  *Utilities* (stage 49c, read at the source): Damodaran's January 2026 regression betas are 0.24 (Utility (General)),
  0.41 (Water) and 0.48 (Power), his costs of equity 5.0-6.1%; his own Con Edison illustration (Investment Valuation,
  2001, ch. 13) used a bottom-up 0.90 for the same business. The prices say less than either: his price-to-book tables
  (Utility (General) 1.81 at a 10.4% return on equity, Power 2.28 at 12.4%) at a stable growth of 4-5% imply a cost of
  equity of 7.6-8.0%, against beta 1's 9.47%. One equity beta stays: a measure that moved from 0.90 to 0.24 for the
  same businesses can't set a ten-year rate, Levi and Welch's flat return of beta holds for utilities as for the rest,
  and the 1.5-2 points between the price's rate and ours lift a dividend model by about half (k - g of 5.0 points
  against 3.3 at 4.5% growth): the gap between 0.7 of the price and the price, the alarm's range, not the near-zero
  values. Those came from the cash flows: a dividend cover before borrowing, a DCF standing in
  for the FCFE model at dividends above FCFE, missing capex read as none (BACKTEST.md section 49c).
- **The sourced range of that:** the test reaches a debt share of 53% (US) and 55% (elsewhere), the largest of his
  operating industries with 10 companies or more. Beyond it nothing shows that the equity stays as safe, so a company's
  debt weighs at most that much (damodaran.debt_limit). It reaches 15 of the 98 scored development companies. China State
  Construction's cost of capital goes from 2.6% to 4.0%. No development company's is below its riskless rate, with
  the limit or without.
- **No risk counted twice.** The cost of debt is the riskless rate + the company's country's default spread + its
  synthetic rating's spread (his structure: his most common industry cost of debt is the riskless rate + the US spread +
  BBB's), at most the cost of equity. A rating's spread is a promised yield with the expected losses in it, which the
  failed paths count already, and lenders can't expect more than holders who come after them. It reaches 29 of the 98, mostly
  loss-makers, whose debt had cost up to the riskless rate + 19 points. A company with debt and no interest figure (5
  of the 33 US ones; SEC filers leave the tag out) takes BBB, not AAA. The failure paths, the tail scenarios and the country
  premium each count one risk once.
- **Growth for ever** (value.stable_growth): the riskless rate (Damodaran's cap), at most the economy's growth ahead
  where the IMF's is on file (USD, CNY). A US company grew at 4.1% a year and then at the 4.9% yield, faster than its
  economy for ever. This settles the note of stage 38. The members' growth over GDP keeps the IMF's forecast, the best
  unbiased one of the next years' cash flows. A yield is a price, not a growth forecast: China's 1.6% beside 5.5%
  nominal growth. The rate starts from the yield. After year 10, where growth adds little (new capital earns its cost after the moat), the
  lower of the two is used, so nothing outgrows its economy.
- **What the cash-flow rules add** (BACKTEST.md section 38, each switched alone on each market's 100 largest
  non-financials that aren't held out, and its financials apart). US non-financials come out at 0.46 of their price.
  Excess returns on new capital that never end would add 10%, margins that never fade 11%, growth after year 10 at the
  yield 2%; the mean over the paths moves it by 1%, and stakes left out take 2% off. The R&D that growth needs after
  year 10, charged as a cost and again as reinvestment, is 1-3%. The model reinvests less than the companies report (9%
  of operating profit after tax in years 1-3 against 23%). In CN and HK the rules move the total by at most 4%, but for
  margins that never fade (+14% in CN). An index model of the US's members as one firm reproduces the DCFs' 0.46 with our growth (2.0% a
  year) and new capital earning its cost. Analysts' growth (15.5% for 5 years) and returns that don't fall to their cost
  give 1.12. So the gap is expected growth and returns on new investment, not a fault in a rule. **Evidence:** the rules'
  fades were kept, as the evidence read fades returns faster. Mauboussin and Callahan (2023) find the lead of the top
  fifth of companies by adjusted ROIC over the bottom one falling from 35 to 15 points in 5 years (43% kept). Built on
  our data with the same window, US returns on equity keep 0.55 among the largest filers. What is left (0.12) can't be
  reproduced: their return is adjusted for intangibles. Our 0.79 is of a lead that has lasted 5 years (0.80 on 8 start
  years and 440 of the largest filers, those since gone included, without financials). Analysts' growth is known to be optimistic
  (La Porta 1996; Chan, Karceski and Lakonishok 2003). **Left as they are:** the R&D charge (no source for the
  lives was read; it would add 1-3% to the US) and growth between the consensus and year 10 (stage 38's). **Reported:**
  the rest of the US's gap. The market may be expensive, or our growth low for the largest companies (entry 42).
- **One set of rules** (V2; research/market.py, rating.setup): every member of the market is valued by the functions that value
  a researched company, and the market's value over price is the sum of their values over the sum of their market
  values. Nothing is a simpler rule, and the aggregate's own cash flows (a return on book, the largest fifth's growth
  and a share of the members' excess) are gone. Until stage 49d a member's fact sheet came from the daily tables, with
  stand-ins for what they lack (now backtest/light.py, for the frozen test sets only); since then it is a report's own
  (above). Valuing a market takes no request, after each day's snapshot. The result is saved with its snapshot's and the premium's dates and reused only when both match and
  no file of the rules (research/*.py, config.toml) is newer (market.rules_changed), so a stock and its market are valued
  at one rate and by one set of rules, on the day the code changes too. A sample can't stand in for the members: from the bench's, the 90%
  range of the ratio is 0.69-0.97 (US), 0.96-2.75 (HK) and 0.88-5.33 (CN). **What was left until stage 49d between the aggregate and the
  members' full sheets** (development companies, value-weighted): non-financials 0.96 (0.91-1.02) of them in the US, 0.96
  (0.81-1.09) in HK and 0.87 (0.77-0.93) in CN; financials 1.00, 0.91 and 0.97 on 3-4 companies a market. CN's is mostly
  the long-term stakes the daily tables don't have. So a CN stock looked about 15% cheaper against its market than
  full sheets showed, and a US or HK one about 4%.
  - Financials' book growth (growth.books) is their economy's growth ahead at any size, then falls to stable growth. The
    size fifth's rate was revenue growth, and stage 38's history has no financials. Over nominal GDP, the US's largest
    third of financials grew -1.3% a year and the smallest 7.4%, and CN's 7.1% and 3.8%, so size gives no one rule. Half
    the gap between the quartiles of their growth over GDP is the scenarios' range. The moat's hurdle (fade.hurdle) is the
    rate that values a company.
- One rule for the forms (since stage 20, measured: docs/archive/STATUS-2026-11.md, "Stage 20"): the excess-return model that
  values banks, insurers and brokers. Its ROE after the consensus years moves toward its own 8-year median at the
  market's measured keep (a margin's in value.paths); the book grows with its economy to year 5, then to stable growth, the rest of the
  profit paid out, as capital follows revenue in the DCF; after year 10 the book in place keeps its year-10 ROE and new capital earns
  the graded moat's return, then the cost (dcf.terminal: Koller's value driver, the DCF's stable period too). It equals
  plain cash flows to equity on the same inputs (a test). Until stage 20 the ROE moved linearly to the moat's start (the cost when ROE was below it: a bank
  earning 9% against a 13% return was assumed to earn 13% by year 10) and every excess return ended on the whole book
  after the moat, the book growing by its dividends-only retention (JPMorgan 12.6% a year with a third of its profit in
  buybacks): CN and HK banks came out 15-30% above their prices at the rate of the time.
- The stock's implied return (rating.implied): the equity return at which the main method's value today equals the
  price, every rule that reads the cost (the moat's hurdle, the tested growth, the WACC) at that return; page 1 sets it against the required one (the absolute view in return terms). investment-research's central output, the return today's
  price gives, which the reverse DCF had only printed.
- The rating's gap = (fair value − price + next year's dividend) ÷ price − the market's required return, with the fair value over its group's ratio since stage 39: a stock priced like its group comes out at about 0 (its country risk over the group's home's is left). Since stage 18 the rating is Morningstar's two-sided table on price over fair value
  (Morningstar, "Uncertainty Rating Methodology Update", FAQ, 2022, read at the source): 5 stars at a 20 / 30 / 40 / 50
  / 75% discount and 1 star at a 25 / 35 / 55 / 75 / 300% premium at low / medium / high / very high / extreme
  uncertainty. Price over fair value is today's: the 12-month fair value and its dividend brought back a year at the
  group's return, (1 + m) / (1 + m + gap); 买入 at or below 1 − the discount, 卖出 at or above 1 + the premium, else
  持有 (in the gap's terms at m = 6.5%, medium: 买入 at +46% or more, 卖出 at −28% or worse). Until stage 18 the
  project applied 20-75% symmetrically to the gap with the brokers' 10% as a floor: its 买入 was looser than
  Morningstar's (+30% where Morningstar asks +43% before the market's return; +75% where it asks +300%) and its 卖出
  stricter in the middle; the low level's 20% discount replaces the 10% floor. The level: Morningstar's bear and bull
  are outcomes with "a 25% probability that the company will perform better than the bull case and a 25% probability
  that the company will perform worse than the bear case", and "the distance between the bull and bear cases in
  relation to the fair value estimate was used to assign an uncertainty rating" (until its 2022 update, which suggests
  the level from the stock's trailing 12-month volatility with an analyst's override; its cut-offs aren't published, so
  the scenarios are kept). Each input of the main method moves to its own 25th / 75th percentile (rating.build): the
  first forecast year's analysts' low and high (the range's ends, wider than its quartiles, as published); the
  long-run margin (financials: ROE) by half the interquartile range of its source, its own 10 years, or the mature
  peers' whose median a young company's target takes (a young firm's losses say how it got here, not where its margin
  settles; until stage 18 one standard deviation of its own history, which zeroed Snowflake's bear case); growth
  beyond the consensus at the size fifth's 25th and 75th percentile in the base rates' latest window (fade.base_rates)
  in place of its median; the moat off (excess returns end with the explicit years) and on (its odds come true: a
  track of 1); and a stand-in multiple's quartiles (its peers' or its own history's) in place of its median. Their
  effects are combined as independent, the root of the sum of squares (moving every input to its quartile at once is a
  far rarer case than 1 in 4: four inputs at their quartiles together are about a 1-in-10 case for their sum). The
  level is the lowest whose 5-star discount covers the bear-to-bull half-range (code's reading of "distance in
  relation to the fair value": a 5-star price is then at or below the bear case when the scenarios are symmetric).
- One main method per type ("Which playbook"), the others cross-checks, each one's gap computed the same way. The
  income type's main method is its dividend model unless its last 5 years' dividends were below 80% of its free cash
  flow to equity (operating cash flow less capex plus the debt raised; judge.main_order) or that FCFE wasn't positive:
  then the DCF, standing in for Damodaran's FCFE model (the same free cash flow, the cash kept at book in the bridge).
  Above 110% (stage 49c) the dividend model stays main: it pays the dividend FCFE covers (judge.cover, FCFE over
  dividends since stage 49c), which is his FCFE model, while the DCF stand-in valued the operations at their
  borrowing (PSEG: dividends 153% of FCFE, its DCF a quarter of the price at a debt close to its operations' value). His rule of
  thumb, read in his valuation lectures ("Given cash flows to equity, should I discount dividends or FCFE?", spring
  2023 session 11): "Use the Dividend Discount Model ... For firms which pay dividends (and repurchase stock) which are
  close to the Free Cash Flow to Equity (over a extended period)"; "As a rule of thumb, if dividends are less than 80%
  of FCFE or dividends are greater than 110% of FCFE over a 5-year period, use the FCFE model"; and of his S&P 500
  dividend model: "The dividend discount model understates the value because dividends are less than FCFE". The
  stage-15 check had named two remedies, the FCFE model or the dividend model plus the cash beyond operating needs; his
  rule names the first (the second measured, docs/archive/STATUS-2026-11.md, "Stage 19"). Page 1 says why the DCF is main. When most
  cross-checks (more than half, each rated on its own gap: nothing averaged) rate the opposite way (买入 against 卖出),
  the state is unresolved and the rating 持有; page 1
  says what the main method would need to reach the cross-check (rating.reverse at its value: 5-year growth with its
  base rate, the long-run margin, the ROE or the dividend growth). investment-research: when methods disagree, explain
  the economic reason, don't average or vote it away, keep it unresolved rather than force a rating. One step apart
  (买入 or 卖出 against 持有), the main method's rating stands, with the same line. A main method whose equity value is
  negative (a DCF counted as 0, limited liability) can't give a fair value: the next method stands in, said.
- The skills' checks act (judge.checks): a failed quality screen blocks 买入 (持有, said) for the types its indicators
  are written for (ordinary, fast grower, cyclical, income, holding: financials skip them, a REIT's profit carries
  revaluations and it grows on new equity, a loss-maker fails them by construction and quality-screen asks other
  measures of the immature); quality-screen's purpose is to drop the inferior before buying, and low-quality stocks earn
  less (Asness, Frazzini and Pedersen 2019, quality minus junk). investment-checklist's quick veto (3 straight years of
  negative free cash flow) and income-investment's blocking gate for the income type (dividends above free cash flow
  in 3 or more of the last 5 years: code's reading of "recurring"; a REIT's free cash flow isn't measured) block 买入
  the same way. An earnings red flag moves the uncertainty level one up (Morningstar's analysts adjust the level for
  risks the scenarios miss): Beneish's M-score above -1.78, or two or more of earnings-review's anomaly signals
  (receivables or inventory faster than revenue, cash flow below profit and widening, measured only in years with a
  profit since stage 18: a loss-maker's positive cash flow had read as cash below profit, Snowflake's); a flag says
  the reported earnings are less sure, not that they are wrong (fast growth alone raises M).
- The dividend model tests cash coverage (income-investment): its dividend is at most what free cash flow to equity
  covered over the last 5 years (5-year free cash flow plus the debt raised over the same years, over dividends paid,
  none when that is negative); a REIT's isn't measured (property purchases aren't capex, FFO isn't free). Since stage
  49c with the debt raised (Damodaran, Investment Valuation ch. 14: FCFE = net income - net capex - working capital
  + new debt - repayments; his Con Edison illustration, ch. 13, reads dividends as a share of FCFE): before it, a
  utility that funds its rate base with debt at its regulated structure had free cash flow below zero and a dividend
  model of 0 (Southern: -45% of its dividends; 105% of its FCFE). A rate-regulated company's FCFE is its operating cash
  flow less depreciation, no debt added (judge.fcfe, stage 49c): its growth beyond depreciation, funded at its
  regulated structure by debt, new shares and asset sales, earns its cost (Dominion's FCFE with its debt -12.0bn over
  2021-25; less depreciation 12.8bn against 11.0bn of dividends). A year without capex is missing, not none (checks.fcf):
  a filer that reported capex before changed its tag (Con Edison from 2023; Dominion's is net of sales, NextEra's in its
  own taxonomy), and counting none read the operating cash flow as cash kept.
- The tail (investment-research's terminal-value tool: delisting or a void VIE is a yearly hazard, roughly even or front
  loaded, which a higher discount rate would put in the wrong years): a China-based issuer listed in the US or HK whose
  annual report describes a VIE structure (texts.vie: 10 or more mentions of variable interest entities, contractual
  arrangements or structure contracts; Tencent's report 36, Alibaba's 20-F 184, BYD's, Ping An's, Link's and 1167's at
  most 1; mainland issuers also write "contractual arrangements" of ordinary contracts, hence a count, not a mention; US
  banks' VIEs are securitization vehicles, so only China-based issuers are read), and a China-based issuer listed in the
  US (the HFCAA). Its value if it happens: 0 for a void VIE (the accounts don't separate what isn't run through it; a
  bound), and none lost for a delisted ADR with an HK line (it converts). Page 1 gives the yearly chance at which the
  rating would fall a step; no probability is assumed.
- The absolute view (since stage 39): the main method's value as it is, at the published rate, its gap and what that
  gap would say by the same table. Page 1 shows it, and it sets no rating where the group's ratio is known.
- 不评级 / 评级暂停, as sell-side desks do: a pending takeover suspends the rating (the price follows the deal; its terms
  shown); a non-standard audit opinion, a fraud investigation or a going-concern doubt gives no target (the accounts
  can't carry a valuation). The results review's hard red flags and quote checks are reused as they are.

As built in stage 10 (2026-11-09; research/dcf.py the math, value.py the type, rates, forecast and inputs, rating.py the
methods, target, rating, reverse DCF, base rates and grid; `research CODE --value` writes valuation.json). The choices
the plan left open, each a published default:
- Currency: the cash flows' (reporting) currency's 10-year government yield, so r and g are in one currency
  (investment-research's rule): Tencent and Ping An H are valued in CNY at the ChinaBond yield and converted at
  today's rate. Other reporting currencies: since stage 24 their own government's 10-year yield where a free source
  carries one (FRED's OECD monthly series IRLTLT01, stored in rates.csv under the lowercase currency code: AUD, CAD, CHF,
  CLP, DKK, EUR (Germany's), GBP, JPY, KRW, MXN, SEK, ZAR), else the US yield, said on the sheet (page 2's risk-free
  line). Damodaran publishes no rate-by-currency file now (his January 2026 country workbook has none; the 2020 slides
  have one), so the rate is the bond's.
- The company's country, for its risk premium: Damodaran's company list; without a match a 20-F or 40-F filer's home in
  Yahoo's profile when his country table knows it (since stage 19: his list carries a foreign issuer's home listing, not
  its ADR, so TSMC and Novo Nordisk were "United States"); else a CNY reporter is China-based; else the listing's. Debt
  cost ("Rating", "Since stage 39") starts from the synthetic rating of its interest cover (his large-firm table above USD
  5bn, else the smaller-firm one; the bands' gaps go to the band below). A REIT's profit carries revaluations: no rating or
  WACC from it (its methods don't use them). The industry's beta (the absolute view until stage 39) sets nothing.
- Stable period: the same cost of capital as in the first ten years (a beta of 1 in every year, since stage 15). Since stage 14, Morningstar's last two stages (Equity Research Methodology: a stage II that
  lasts from about a year with no moat to 10-15 years with a wide one, while the return on new capital fades to the
  cost of capital; stage III with the return on new capital equal to it):
  - The graded moat (value.moat) replaces the all-or-nothing clause (half the median edge for ever, only for a return
    above its cost in every one of 8+ years: one weak year took it away). How long: the share of the company's last
    10 years (at least 5, the plan's minimum for its own history) in which its return on capital beat its cost of
    capital (the frequency of excess years stands for the odds they go on: of CN companies above today's stable cost of
    equity in all 5 of the last years, 59% still are 5 years on, of 4 in 5 46%, of 0-2 33%; US 87%, 75%, 48%; HK 49%,
    30%, 21%). How far: its median over the stable cost of capital. The expected excess today is track x edge, and it
    fades by the market's measured share kept a year (fade.excess_keep: of companies above that cost in all 5 years by
    2 points or more, the median share of the excess return on equity kept 5 years on, net of the market's drift, as
    an annual rate: CN 0.911, US 0.954, HK 0.878; 63%, 79% and 52% by year 5; Koller: high returns on capital persist
    far better than high growth; HOLT fades returns the same way). So the return on new capital in year 10 + j is
    stable + track x edge x keep^(10 + j) for j = 1-15, Morningstar's longest stage II, then the cost of capital: in
    year 11 a sustained excess keeps 36% in CN, 60% in the US, 24% in HK. Return on equity stands for the return on
    capital in the history tables (they carry no invested capital), against today's stable cost of equity in each
    year, and survivors only.
  - Growth at the riskless rate (Damodaran's cap), at most the economy's growth ahead (since stage 39, "Rating"; the currency's yield until then), lower still where the terminal value fails a stated sensitivity test (dcf.tested_growth): stable growth +0.5 point may raise the terminal value by at most 1/9. That is
    the investment-research skill's tools/terminal_value.py check (it prints what +0.5 point does to the exit P/E)
    behind its 5-point r - g floor, which it now calls a historical constraint: for a perpetuity of a fixed payout,
    0.005 / (r - g - 0.005) <= 1/9 is r - g >= 5 points, so the dividend model keeps it. The DCF pays for its growth by
    reinvesting at the return on new capital, and at the cost of capital growth adds no value, so its terminal value
    barely moves with g and the riskless rate stands (CN 1.6% where the floor gave 0.82%); the excess-return model and
    justified P/B run the same test on their own formulas.
  - Financial firms: ROE moves from the consensus to stable + track x edge x keep^10 by year 10 (the stable cost when
    there is no moat; Damodaran's stable-growth rule for financial firms), then the same fade on equity, then no excess
    (P/B 1 on the stable period's book; Morningstar rates banks' moats too). Banks were first exempted from the clause after 招商银行
  came out at 3.4 times book; the cause was the cost of equity, which the floor below handles, so the exemption went
  in your review of the street gaps (2026-11-09; the stage reviewer had also called it outcome-driven).
- CN and HK banks and insurers: from 2026-11-09 (your decision, after the stage review) to stage 15 their cost of
  equity was at least their industry's implied one (Gebhardt, Lee and Swaminathan 2001: the median member's COE at
  which the justified P/B equals its P/B; banks 14.8%, CN insurers 12.5%, HK insurers 15.3%), because on Damodaran's
  inputs their CNY cost of equity was 5-6%. Stage 15 replaced it with the one rule for every stock ("Rating"): a bank
  is set against its market's implied return like any stock, so a discount the market prices for every member is in
  the rate, and one priced for banks alone shows as the bank's gap (招商银行's price implies 15.4% against the CN
  market's 8.48%: 买入 with and without the floor). Since stage 39 the rate is published, and what the market thinks of all its banks is in financials' own ratio.
- Forecast: the consensus windows start where the trailing figures end (a true 12 months' growth; SNOW's first year was
  +41% from today against +28% from its last quarter); two windows (years 1-2: Nasdaq's third year has 2-3 analysts);
  revenue from Yahoo's revenue consensus when its year mapping is unambiguous (Yahoo repeats 0y's end date for +1y on
  AAPL), else growing with the consensus profit; operating income moves with the consensus profit; then growth falls
  in equal steps to the stable rate by year 10 and the margin moves to its target by year 5 (the Ginzu's default; since
  stage 14 growth to year 5 and an own-median margin follow "Forecast"). The
  margin target: a cyclical's 10-year average (normalized after the years the consensus sees); for the young (the
  plan's "young or loss-making": a loss-maker, a fast grower, under 5 years of history, or a negative 8-year median,
  which is no mature record) the margin of the mature firms in its business, Damodaran's advice for a target margin:
  the median operating margin of its peer group's profitable members in the day's snapshot (at least 10), else his
  industry margin, an aggregate that loss-makers drag down (US internet software 3.7% against 24% for SNOW's 32
  profitable software peers); else the company's 8-year median, not a mix of its segments' margins (2026-11-13,
  docs/archive/STATUS-2026-11.md: the evidence for segment data is about next year's earnings, and the free segment history is 2-3 years).
  Sales to capital: its 5-year median when its
  invested capital is positive in at least 3 of them, else the industry's. Invested capital, here and in the return on
  capital (sheet.history, the moat's), is equity (the subsidiaries' other owners' included since stage 51 (n), as their
  profit is in EBIT) + debt - cash - the stakes the equity bridge values apart (since stage
  19, as the normal year's: EBIT and revenue leave the stakes' income out, so their capital is out too). No consensus: the
  3-year revenue trend, faded.
- Multiples: the own history's median (P/E distributions are skewed: trough-year P/Es put Micron's mean at 38x
  against an 11x median) over its latest 5 years, the brokers' convention and the low end of the plan's "5-10-year
  range" (10 years built a full return to an older regime into a 12-month target: Tencent 27x against 17x over 5
  years and ~13x now), a cyclical's over 10 (a full cycle); until stage 41 times the next 12 months' consensus (a normal
  trailing multiple a year from now), since then times the trailing profit (or today's book) and rolled a year, as
  its error is measured ("Rating", "Since stage 41"). The peers' was the industry's (or sector's) median trailing one on that same consensus until stage 40; it is
  now the closest companies' ("Valuation and target price", "Since stage 40"). Absolute methods' values roll forward 12 months at the cost of equity less the dividend.
- Dividends: the dividend model values the next 12 months' consensus EPS x the 5-year payout (at most 100%), the
  expected dividends of Damodaran's DDM. The dividend a holder can expect over those 12 months (the card's cash line, the
  12-month return) is another figure since stage 53: the last one moved toward that by the share of the gap companies
  close in a year, 64% in CN, 7% in the US, 41% in HK (value.PAID, medians of 4,887 company-years, BACKTEST.md section 53;
  companies smooth their dividends, Lintner 1956). In the model a first build grew the trailing dividend instead, a departure from his model
  that 五粮液 exposed (its 2025 dividend was 166% of a collapsed profit). A REIT's is what it pays now: the lower of its
  last two payments x the payments a year, the indicated dividend, with what it pays extra every year in one season
  (facts.indicated, since stage 53: the 12 months' sum
  counted a one-time payment as every year's), which is also a US company's last one above; in CN and HK the last fiscal
  year's and the last 12 months' sum. Since stage 51
  each consensus year pays the same share of its own forecast profit, and the years after grow as the book model's do
  (51 (n)): the consensus's growth rate used to run to year 5. Since stage
  15 the dividend model's dividend is at most what free cash flow covered over the last 5 years ("Rating"); since
  stage 49c the DCF is the income type's main method when the dividends were below 80% of FCFE or FCFE wasn't positive ("Rating"). REIT: the dividend yield against its own 5-year average stands in for P/FFO
  history (FFO history isn't free); the bond leg of "yield against history and bonds" waits for a longer yield history.
- Cyclical: the DCF on a normal year (the main method since stage 15), the own median P/E on normalized EPS (the
  normal year's revenue x the 10-year average net margin) and the excess-return model on the 10-year average ROE (the
  cross-checks; a third each until stage 15); all three add the consensus years' earnings above (a trough: below)
  normal, residual income that accrues to holders (first built without it, the two checks valued Micron as if its next
  two years earned its 10-year average). The normal year (since stage 18, value.normal), Damodaran's normalization by
  scaled averages ("Investment Valuation", 3rd ed., ch. 22, read at the source: "Average the firm's return on
  investment or profit margins over prior periods ... a firm with an average return on capital of 12 percent over prior
  periods and a current capital invested of $1,000 million would have normalized operating income of $120 million";
  for commodity firms, whose revenue moves with the price, he normalizes the price first and then the return on current
  capital, his Aracruz example): the 10-year average pre-tax return on operating capital (since stage 51 the years'
  profit over the years' capital, not the mean of yearly ratios: 51 (n)) (equity + debt − cash − the
  stakes the bridge values apart, as sheet.history counts capital) x that capital today, on one balance sheet (since
  stage 19: a US filer's equity is its latest 10-Q's while its cash, debt and stakes are its 10-K's, so the 10-K's
  equity is taken; the cash earned since had counted as operating capital). Its revenue is that profit
  at the 10-year average margin, and new capital earns the same return (sales to capital = normal revenue / capital:
  "we also have to normalize return on capital, reinvestment", Damodaran, "Ups and Downs: Valuing Cyclical and
  Commodity Companies", 2009, read in a copy of the paper). The consensus years are earned as forecast (dcf.fcff's `earned`: their operating income,
  the reinvestment of the normal path), then the normal year grows at the base rate to year 5 and to stable growth by
  year 10: no consensus excess is carried on ("double counting growth, once by normalizing earnings and again by using
  a higher growth rate", "Ups and Downs"; the measured growth shares are every company's, and a cyclical's consensus
  year is its cycle). Without 5 years of returns or with no capital today, the margin variant on the trailing revenue.
  Until stage 18 the DCF held the 10-year average margin on the consensus revenue and carried its excess growth on
  through the measured shares: Micron's 276bn FY2027 revenue (7 times FY2025's, a memory price peak) grew to 553bn by
  year 10 at 24.7%, a fair value of 1,640 against two normalized checks near its price. Now Micron's normal operating
  profit is 29.4% x 68.8bn = 20.2bn (its trailing 99bn is a return of 144% on that capital) and NVIDIA's 108% x
  205bn = 222bn at stage 18 (its trailing 198bn is 97%; its value fell with the growth no longer carried); with its
  securities in cash and its capital on one balance sheet (stage 19) 115% x 81bn = 93bn, half its trailing profit: a
  capital base that lags a growth firm's revenue is no normal year, and since stage 19 NVIDIA is typed by its growth
  (the type tests). Broker: the excess-return model on the
  8-year average ROE (main) and P/B against history (cross-check). The excess-return model on an average ROE (since
  stage 15): the average kept for the 10 years (since stage 20, as a normal year's return; it moved to the graded
  moat's year-10 return until then), then the stable period of the forms' one rule ("Rating"); until stage 15 a
  justified P/B, (ROE - g) / (COE - g), capitalized the average for ever.
- Bear / bull (since stage 18, "Rating"): the main method's inputs each at its 25th and 75th percentile, combined as
  independent: the first forecast year's analysts' low and high (Yahoo's range around its own mean; CN: the brokers'
  six months of reports, at least 3), the long-run margin (financials: ROE) by half the interquartile range of its own
  10 years or of the mature peers whose median it takes, at most the margin's own size, growth beyond the consensus at
  the size fifth's quartiles, the moat off and on, a stand-in multiple's quartiles. Until stage 18 the analysts' range
  and one standard deviation of the margin together, moved at once. A negative equity value from the DCF
  counts as 0 (limited liability: SNOW's DCF at its industry's 3.7% margin), the reverse then gives the margin the
  price assumes, and since stage 15 the next method gives the fair value (君实: EV/Sales).
- Benchmark (since stage 39): the group's required return, the riskless rate in the currency the target grows in + the
  premium + its home's country risk ("Rating"): one rate with the stock's, so a stock earns it when priced like its group.
- Not in the equity bridge: cross-holdings (their profit is in pretax profit, so in EBIT), employee options, a debt
  concept stage 9 doesn't read (SNOW's convertible notes).
- Reverse: the years 1-5 revenue growth that makes the DCF equal the price (fading as in the base case), and the cost
  of capital that does; a loss-maker's long-run margin; a financial's implied ROE at our cost of equity and implied cost of equity at next year's ROE; a
  dividend payer's 5-year dividend growth; since stage 15 the return the price implies under the main method ("Rating"). Base rates: of the companies in the same fifth by revenue in each start year
  of our annual tables (CN 2009-2025, US 2015-2026 in USD, HK 2015-2026), the share whose 5-year revenue growth reached
  the forecast's and the implied rate.
- Takeover, investigation and going-concern flags come from the results review's cache for names it has read (stage
  11 adds the research report's own review); a non-standard CN audit opinion from Eastmoney's opinion field.

- **The guards of stage 46 that stay** (code: judge.release, judge.late, facts.latest_results, events.is_late; its
  alarm and demotion are "Since stage 49" above, in stage 49's terms):
  - *暂定 on every path.* judge.release runs at the top of rating.build, so a no-target 持有, a one-family 持有 and a
    不评级 carry it.
  - *Late periodic reports.* An NT 10-Q or NT 10-K (US; NT 20-F too), an HK announcement that results will be published
    late, a CN notice that a periodic report can't be disclosed on time: read from the filing's type or title only
    (events.LATE), never its text. Until a periodic report is filed on or after the notice (events.FILED; a results press
    release isn't one), or the statements themselves are filed after it: no 买入, confidence 低, page 1 says why. Evidence
    (read at the source): Bartov and Konchitchki (2017, Accounting Horizons 31(4), 2,115 first-time late filers; abstract
    and introduction read) find -2.93% around NT 10-Q notices and -1.96% around NT 10-K notices, a larger fall for firms
    that miss the grace period, weak operating performance, and returns that keep drifting down after the filing; 86% of
    notices say the report will come inside the grace period (5 days for a 10-Q, 15 for a 10-K), which is why the rule
    is not more than no 买入 and low confidence. Alford, Jones and Zmijewski (1994, JAE 17: 229-254, the same notices,
    1978-85) is cited, not relied on: its abstract couldn't be read (the page was blocked). The HK and CN patterns have no
    study read here and are saved-title patterns, not verified against a live late notice (CN's 000858 of 2026-04-29 is
    the one real case in the cache).
  - *The latest results* (US 10-Q / 10-K filers). When a release exists after the filed statements (judge.release) and
    Yahoo's trailing series (sources.trailing) has a later period whose own four quarters to the filed period add up to
    the filed trailing revenue within the cross-check's large gap, the trailing revenue, operating profit and net profit
    (the EPS follows) take Yahoo's figures; the balance sheet and the cash flows (operating cash flow, capex,
    depreciation) stay the filed period's (the year-ago revenue and profit are left empty, so the latest growth reads the
    last fiscal year's, not a 15-month span; the consensus windows still start at the filed period's end, so the first
    window overlaps the released quarter: a known gap, stage 47 builds the windows again), and page 1 says so and that the free cash flow and the reinvestment ratio are in
    doubt. The check case: NVIDIA's quarter to 2026-10, revenue $115.8bn (Yahoo's trailing twelve months 361.8bn less the
    filed 302.97bn, plus the quarter that dropped out, 57.0bn). 暂定 stays until the filing. Not done, and why: CN's 业绩快报
    isn't read by the build today (Eastmoney's datacenter has it, but it is a new endpoint, so not "a source already
    read"; stage 46 stops there, rule 11); HK has no trailing-figures overlay (its trailing year is built from the
    statements table, and Yahoo's HK trailing series was not checked). Both keep their filed statements and 暂定.

#### The analysis in words (DeepSeek, quote-checked)
- Sources code gives it: the latest annual report's business, MD&A/outlook and risk sections, cut by their standard
  headings (CN CSRC format: 管理层讨论与分析, 核心竞争力, 未来发展展望, 可能面对的风险; US 10-K Items 1, 1A, 7; HK annual
  reports' Chairman's Statement, MD&A and Prospects); the latest results release (US 8-K Ex-99.1); 12 months of
  non-routine filing titles; 90 days of headlines; 6 months of broker report titles (they carry the brokers' theses:
  "业绩超预期，海外加速"); 互动易 / e互动 Q&A (CN); the fact sheet.
- Calls, in the shape of TradingAgents and FinRobot: (1) business, industry and moat, every claim citing a source
  line; (2) the bull case and (3) the bear case, written separately from the same facts, so the report isn't
  one-sided (LLMs, like sell-side analysts, lean positive); (4) thesis, outlook, catalysts, risks, "what would change
  our view" and the explanation against the screening, given code's rating and list of drivers. (1)-(3) in parallel.
- Model: the fast one (deepseek-flash) for the writing and the router, your choice (2026-11-09) after stage 11
  compared it with the stronger deepseek-v4-pro (docs/archive/STATUS-2026-11.md).
- Filings and headlines are outside text: DeepSeek has no tools, answers in JSON, its quotes are checked, and its words
  can't move a number or the rating, so injected text can't change a result.

As built in stage 11 (2026-11-09; research/texts.py the sources, words.py the calls and checks, compare.py the
comparisons and the forecast table, charts.py the SVG charts, report.py the report; `research CODE`):
- Sources: the latest annual report (CNINFO 年度报告, the 10-K or 20-F, HKEXnews' "[Annual Report]" in English) cut by
  its headings: CN the 管理层讨论与分析 section (the line that is just the heading: the contents' lines carry dots or
  page numbers) and in it every heading of a topic (主要业务 / 所处行业, 核心竞争力, 经营情况, 未来发展, 可能面对的风险) to the
  next heading of its level; US each Item's longest span (the contents list it empty), Item 1A's one-sentence risk
  headings; HK the Chairman's Statement and the MD&A from the line that equals the heading to the next section's, a
  heading repeated as a page header kept, then the outlook and principal risks sub-headings. Page furniture (lines
  repeated 4 times, page numbers, the 适用 boxes, table rows) is dropped; each section keeps 4,500 (CN) or 6,000
  characters; source lines of at most 260 / 520. A CN PDF whose fonts have no Unicode map (招商银行's) gives way to the
  issuer's HK annual report. Plus the latest US 8-K results release (Ex-99.1), 25 non-routine filing titles of 12
  months, 30 headlines of 90 days, 20 broker report titles of 6 months (CN) or 15 rating changes with targets (US, HK).
  Not built: the CN and HK results announcements (their annual report and broker titles carry the year), and 互动易 / e
  互动 Q&A (e互动, where all five CN test companies list, needs a paged company search; a later addition if the words
  prove thin). US and HK segments: built 2026-11-13 (docs/archive/STATUS-2026-11.md), first left to the business text the words quote.
- The report's own results review: the review's checklist, rules and cache (data/review) on 90 days of filings, 30 of
  headlines and the latest periodic report's passages (passages.latest), before the valuation, so a hard red flag
  stops the rating (rating.flags) as for a listed name.
- Keys: ~90 facts under a key with a Chinese label and the value as shown (units included; a count is bare and its
  label names the unit). A written figure passes only as a key or when it is in a source line the item cites (a
  rounded figure doesn't); a year or date passes when the material has it, a horizon (近 5 年) when a key's label has
  it; a quote of 6+ characters must be verbatim in some source line (code adds that line to the item's sources); a
  rating word other than code's rating, an unknown key, an item with neither a source nor a key, and a comparison
  between two keys their values contradict (高于 / 低于) or between two different measures (P/B against P/E) are
  dropped. Each call's dropped items go back once with their reasons (one repair round), and the rewrites are checked
  again. Code also drops a unit written after a key. Since stage 51 a written figure passes with its unit only (RMB144.5
  billion is 1445 亿元: words.sourced), a key that is an amount of money only in a clause that says which amount
  (words.AMOUNTS), a gap that says 高 or 低 itself only after its own comparison (words.SIDES: 招金矿业's 现价高出低 72.5%),
  and a key that is a whole sentence only on its own; a percentage or multiple used as a noun takes its name
  (若自由现金流收益率（-5.9%）由负转正).
- Calls: business / industry / moat / management (with quality-screen's exemption C as a model word), bull and bear
  in parallel, then the thesis with the checked items (raw, with keys), code's drivers and the 90-day moves as keys;
  points and risks must not copy the bull and bear (a Sell's risks are mostly upside ones). Temperature 0.2, JSON out.
- Against the street (compare.street): what the street's target needs in our DCF (rating.reverse at the street's
  target discounted 12 months and, since stage 39, times the group's ratio, the basis of the value it is compared with,
  which a line says: the long-run margin, 5-year growth with its base rate, the cost of capital) and, for a
  financial, the long-run ROE; the floor; the adjusted (non-GAAP) basis for US non-REITs; the targets' 4-in-10 hit
  rate. valuation.json keeps them under street.implied. Against the screening (compare.screening): the agreement and
  the drivers named in the plan, each only when it applies.
- The PDF (render/research.html.j2, ~9-11 pages): page 1 the decision, its reason (code's line; DeepSeek's one-line
  conclusion repeated it and went in stage 51), points, risks, the screening box and key data, then the rating's basis; the company with its revenue mix (segments, products, regions; operating profit by segment where filed) and the peers table; bull and bear and what the price assumes; ten years of
  accounts with the accounting checks and the market's own flags; the 3-year forecast (12-month windows from where the
  trailing figures end) beside the consensus by fiscal year; the methods table, a football field, the rates and
  long-run inputs, the sensitivity grid and the P/E (financials P/B) band; why we differ from the street; catalysts,
  risks, what would change our view, management and the review's findings; flows and the screening; the back page
  (rating meaning, method, limits, input dates, the cited source lines). Without DeepSeek the numbers go out with the
  word sections marked 暂不可用. reports/<date>/research_<code>.pdf; report.json beside facts.json keeps the words,
  timings and usage, so report.render() redraws it from saved data.

#### Against the daily screening
- The screening's view of the stock: its rating if it is on the day's lists; else its place in the market's score
  (top fifth 偏多, bottom fifth 偏空, else 中性) with its family grades (the snapshot's f_* and g_*; three from stage
  16, when growth's parts moved to quality and momentum: research/compare.py still names a growth grade); or "not in the
  screening's universe" with the reason.
- Agreement, by code: 一致, 部分一致 (one step apart: a short line), 相反 (Buy against Sell or 偏空, or the reverse: a
  paragraph, on page 1).
- Code names the drivers, from how the two are built: momentum and revisions weigh in the screening and not in a
  valuation; the screening ranks within the sector and research against the whole market (a cheap name in an
  expensive sector); trailing and next-year figures against 10 years of cash flows (fast growers look expensive on a
  screen); normalized against current earnings (cyclicals at a peak or trough); news or filings the numbers can't see
  (the review's flags). DeepSeek writes the paragraph from that list, figures filled by code. The report says what each
  is for: the screening is a basket that works on average across 20 names; research is one name's view, with more
  information and more single-name error. How to combine them is yours (rule 4).
- The other way: a name on the day's lists with a research report in the last 30 days that disagrees gets one line on
  its card (个股报告（11-05）：持有，与本榜不同，原因见该报告).

#### Track record
- Each research report is logged (data/research/log.csv: date, price, target, rating, expected return, its place in
  the market's ranking, whether a late filing or 暂定 applied, and the consensus year's EPS and revenue); `track` settles each row at 3, 6 and 12
  months: each rating's return against the index fund (510300 / SPY / 2800.HK with dividends), whether the target's own
  path (the expected return, in proportion to the months) was closer than an unchanged price, and at 12 months how often
  the target was reached; and the consensus year's revenue and EPS against the reported ones once Yahoo's annual
  statements have the year (the consensus' EPS is its own basis, often adjusted; the reported one is diluted EPS). The
  LLM part can't be backtested (it would know what happened next), so this forward record is the evidence, as for the
  screening. 17 reports were logged before stage 46 and none had matured at 12 months; nothing is proven until enough
  have, and `track` and the back page say how many have.
- The back page sets expectations: analysts' 12-month targets are met at the 12-month mark only about 4 times in 10
  (Bradshaw, Brown and Huang 2013); a rating is a structured view, not a promise.

#### Your skills, ported into the program (your words, 2026-11-08: "program them into the project, so they're not skills anymore")
Each skill's data and calculation steps become Python; its questions and judgments become DeepSeek prompts stored in
the project, checked like the review's (quotes verified, figures as keys); a step that asks the AI for a number (an
intrinsic value, a score, a growth estimate) becomes code (rule 2). What doesn't move is Claude's open-ended research
(choosing what to search next, browsing, reading dozens of documents): code gathers a fixed, wide bundle instead. A
later option, if the bundle proves too narrow: DeepSeek calling the project's own fetchers (function calling, capped).

| Skill | Becomes code | Becomes a DeepSeek prompt | Report section |
|---|---|---|---|
| a-stock-data | its endpoints as fetch code (research/cn.py): 融资融券, 股东户数, 解禁, 质押, 增减持, 回购, 龙虎榜, 机构调研, 分红, broker reports, under its Eastmoney rate rules; its valuation formulas (PEG, years to digest a P/E to 30x) | — | 3, 5, 10, 11 |
| financial-data | its two-source rule on every key figure (within 1% agree, 1-5% differ, above 5% the filing decides; research/sheet.crosscheck), forward-adjusted price history | — | all figures |
| quality-screen | its 7 elimination indicators and exemptions A and B (research/checks.py); exemption C needs a judgment of the business model (membership, platform, high turnover): a stage 11 prompt; since stage 15 a failure blocks 买入 for established businesses ("Rating") | — | 1, 5 |
| investment-checklist | gate 2's five numbers (5-year ROE, gross margin, free cash flow against profit, capex against operating cash flow, debt against profit) with its stars, the quick veto (3 years of negative free cash flow), gate 5's multiples against their own history; since stage 15 the quick veto blocks 买入 | judgment items (understandable business, honest management, durable advantage) | 4, 5, 10 |
| investment-research (Buffett / Munger / 段永平 / 李录) | stage 9: market value checked as price x shares against a second source, the multiples, net cash, returns on capital; stage 10: the reverse DCF, three scenarios and its terminal P/E = (1 - g/ROIC)/(r - g) with r and g in one currency (stage 14: its sensitivity test in place of the 5-point rule); stage 15: the return today's price implies, one main method with the disagreement explained and left unresolved rather than averaged, discrete risks (VIE, delisting) as a tail scenario, never in r (it has no owner-earnings formula; read 2026-11-08) | each master's questions on business quality, moat, management and price | 2, 4 |
| investment-team | — | its four parallel roles, as the parallel calls (business, bull, bear, thesis) | 4 |
| earnings-review | the latest period against a year earlier, and its anomaly signals: receivables or inventory growing faster than revenue, cash flow below profit and widening, capex intensity, non-recurring profit (CN); the consensus surprise from Yahoo's earnings history (US, HK); since stage 15 two signals (or Beneish's flag) widen the band | reading the results release and MD&A | 6, 8 |
| management-deep-dive | holder and insider trades (CN 增减持; US Nasdaq's Form 4 summary; Yahoo's insider activity), pledges, buybacks, dividends, director and auditor changes counted from 12 months of filing titles | track record and capital allocation, from filings | 10 |
| industry-research | peers table from the day's snapshot (same industry, nearest in value, the group's medians), the industry's valuation history (CN, from the half-year valuation table; US and HK in stage 10 if the method needs it) | industry chain and competition, from report sections and broker titles | 3 |
| news-pulse | its trigger lines (a day of 5%, or 10% in a week, in the last 90 days) with the index's move the same days; the filings and headlines around them in stage 11 | why it moved, with quotes | 8, 11 |
| income-investment | dividends per share by year (CN undone for bonus shares), raises / holds / cuts, 5-year growth, profit and free-cash-flow payout, years uncovered, the yield against its own 5-year average; its sector measures (REIT FFO, bank capital) where free data has them; since stage 15 the dividend model's dividend is what free cash flow covers (since stage 49c free cash flow to equity: with the debt raised), and a recurring uncovered dividend blocks 买入 | dividend policy, quoted | 5, 7 |
| era-alpha | growth over the last quarters (CN, HK quarterly reporters) and years, growth with cash, the gross margin's direction, forward items (contract liabilities, inventory, construction in progress), P/E against its own mean + 3 standard deviations | its qualitative verification questions | 4 |
| thesis-tracker, thesis-drift | a later stage: re-check a report's "what would change our view" when new results come out | a real change of facts against a change of wording | follow-up |
| deep-company-series, wechat-article, dyp-ask, portfolio-review, private-company-research, bottleneck-hunter | not used: long articles, a persona Q&A, portfolio management (rule 4), unlisted companies, supply-chain bets | | |

The skills are synced from claude.ai, not files in this project: the table maps them from their descriptions, and each
is read in full in the stage that ports it (stage 9 the code parts, stage 11 the prompts), the table corrected if a
skill turns out different. The quality to expect is DeepSeek's on a fixed bundle, not Claude's on open research; stage
11's reports are where that is judged.

#### Limits the report states
- Years 1-2 lean on the street's consensus (no free source forecasts better); what the report adds is discipline:
  growth faded to base rates, a main method per type with cross-checks, an uncertainty-scaled rating against its market's own value, the bear case, accounting checks,
  the reverse DCF.
- Free data can't value insurers' embedded value, conglomerates' parts, drug pipelines or property NAV; the report
  says so rather than fake them, and pre-revenue biotech is 不评级.
- Follow-up questions about a delivered report ("为什么是卖出？", "和五粮液比呢") are a later stage, with
  thesis-tracker's re-checks (your decision, 2026-11-08); until then the router treats them as unclear and asks.

## Checks, and what each one decides
- **pytest** on the score math (peer percentiles, families, SUE, revisions, the long-run components, the distress
  logit, the list's places, picks, screen and equal amounts, the Hold and Sell lists) and the parsers, on small saved samples:
  catches calculation and parsing bugs.
- **The data cross-checks** (built): a stock whose figures disagree with the second source is dropped (rule 5).
- **The history run's family check** (fifths within sectors, stage 7): a family running strongly against its published direction over the whole sample
  in a market sends me looking for a data or definition bug. If none is found, the family stays (the published evidence
  is far longer than ours), and the report says so.
- **The history run's portfolio numbers:** they fill the report's 预期 table (stage 45). They don't decide whether the report ships.
  Where they and the published study a rule follows disagree (a Sell list that leads the fund, a family against its
  published direction), the gap is explained before the rule is kept or changed: the study reproduced as it was built,
  then one thing changed at a time (rule 12). Unexplained, it is said and the rule isn't called proven.
- **The fresh-eyes review** at the end of each stage (.claude/agents/stage-reviewer.md): catches what I missed, and
  spot-checks a few Buy, Hold and Sell names against their filings and news for common sense.
- **The live scorecard** (`track`, stage 8): the first report of each month starts a cohort per market (its Buy names,
  20 to stage 51 and 10 after, its 10 Hold and 10 Sell, equal amounts within each as the way a list is measured), held 12 months against each rating's basket and broad group ("What to
  expect") and the index fund with dividends; month-end values kept as observed (data/cohort_marks.csv).
  One line on each market page (实盘记录, figures that change once a month); `track` prints every cohort. It catches
  live data faults and builds the method's own record, where the history can't (forward E/P, revisions, EBIT/EV and the
  screen; today's listings only). It decides nothing on its own and never holds anything up.

## How decisions are made
- Investment-method choices are mine to make from published evidence, each with its reason written here. You are asked
  only for approvals: starting a stage, any WeChat send, a new dependency, GitHub, launchd, or a paid service (rule 9).
- The method changes to fix a fault or to follow published evidence. When our results and published research disagree,
  neither side is picked: the study is reproduced as it was built, on our data where we can, then one thing is changed
  at a time (the companies, years, weights, holding period, list size, benchmark) until the gap is explained; any fault
  found is fixed, and the method used fits how we use it. A gap that can't be explained is said, and the rule isn't
  called proven. Nothing is tuned to one backtest number, one sub-period or one company, and no rule is written for a
  named stock (AGENTS.md rule 12, from stage 32).
- No pass/fail gates on shipping, and no test whose result would change nothing.
- The reviewers propose; nothing changes the method automatically.

## Stages (one per session)
Stages 1-30 are done. Their entries are in docs/archive/STAGES-1-30.md and their Status entries in
docs/archive/STATUS-2026-11.md, both word for word (stage 35). One line each:
1. The ranking and the new report (built 2026-10-24).
2. The results review, AI notes and deep dives, on request (done 2026-10-26).
3. The whole liquid market, the best scores, equal amounts (redone 2026-11-01).
4. A report that is easy to read, the company line, a summary that fits, switching it on (built 2026-11-02).
5. Three ratings per market, Buy 20 / Hold 10 / Sell 10, and no portfolio check (done 2026-11-02).
6. Correct the score's inputs (done 2026-11-07).
7. What the report says to expect (done 2026-11-08).
8. A forward scorecard that answers the goal (done 2026-11-08).
9. Research: data and facts (done 2026-11-08).
10. Research: valuation and rating (done 2026-11-09).
11. Research: writing, cross-check and report (done 2026-11-09).
12. Research: the WeChat router and the record (done 2026-11-12).
13. Research inputs on one basis (R5; done 2026-11-14).
14. Research long-run assumptions (R2, R4; done 2026-11-14).
15. Research rating (R1, R3; done 2026-11-15).
16. Screening score (S1, S5; done 2026-11-13).
17. Screening lists and words (S2, S3, S4; done 2026-11-15); 17b screening lists, four fixes; 17c US EBIT from the SEC;
    17d momentum in Sell (each done 2026-11-22).
18. Research: the check of stage 15's 25 valuations, faults 0-3 (done 2026-11-15).
19. Research: the stage-15 check's faults 4-7 and three items stage 18 found (done 2026-11-15).
20. Research: the measurement of each market's largest 30 and its faults (done 2026-11-16; Status entry only).
21. Research: an insurance carrier's float and an A+H issuer's two types (done 2026-11-21).
22. Screening review calendar (F7-F9; done 2026-11-22).
23. Research forecast inputs (F1, F2; done 2026-11-23).
24. Typing and accounting (F5; done 2026-11-23).
25. Growth companies valued over their base-rate paths (F3; built 2026-11-23).
26. The margin anchor (F4; done 2026-11-23).
27. A survivor-free history (F6; done 2026-11-28).
28. Screening value measures and the tracker (F7; done 2026-11-28).
29. CN Sell on the A-share model's short side (done 2026-11-29).
30. Quality ingredients with a published premium (done 2026-11-29).

**Stages 32-45** (the method review of 2026-11-29, docs/reviews/REVIEW-2026-11-29.md, findings D1-D9, V1-V9 and S1-S5;
adopted 2026-11-29, your words: "write your entire end to end fix plan up in stages ... each new stage is a card at the
end of the previous stage with your suggested model and effort"). There is no stage 31: the CN Sell E/P change of
2026-11-29 ran outside the stages and is sometimes called that.

How they run:
- **One at a time, one session each.** A card can't choose the branch its worktree is cut from (`source_branch` is
  dropped), so it is cut from main. The first step of every stage is therefore to bring its branch up to date:
  `git merge --ff-only main` for stage 32, and `git merge --ff-only refs/heads/<the previous stage's branch>` for the
  others, as its brief names it (nothing to do if main already has it, so a stage doesn't wait for a merge). It then
  checks that this part and the previous stage's Status entry are there, and stops and asks if they aren't. If main has
  moved in the meantime, the stage merges main in and says so.
- **What to read:** AGENTS.md, this part, the stage's own entry, the review findings it names, and the PLAN.md sections
  it changes (find them by heading). Until stage 35 don't read this file from end to end: it is over 570 KB.
- **Data:** a worktree has no `data/` or `reports/`. Copy them from the main checkout (`cp -Rc`, which takes almost no
  space) and work on the copy. The main checkout runs the daily build and the WeChat listener: don't switch its branch
  or write into its `data/`, `reports/` or `logs/`. Don't copy `.env` unless a step needs DeepSeek (rule 10). Every
  network request is paced and stops at the first 403.
- **Method changes** follow the new rule 12 (stage 32). When a result and a published study disagree, explain the gap
  first. Each method choice is written with its reason and source. 688795, NVIDIA, Novo Nordisk and the other companies
  in the review are spot checks: no rule, weight or constant is set on them. A study read only as an abstract or a
  search result is marked so, and one that matters to a choice is read first.
- **The end of a stage:** pytest passes; the stage review has run once on Sonnet (rule 8; not for stage 35), and the
  session checks its own fixes instead of running a second one; Status has an entry; the work is committed. Then the
  stage reports in 10 lines or fewer: what changed, what WeChat shows now and what it will show later, and anything not
  done.
- **The next stage's card comes last, after the commit:** `start_session` with initiation `own_initiative`, the title
  "Stage N: <name> (<model>, <effort>)" (under 60 characters), `model` and `effort` from the table, `use_worktree`
  true, and a complete brief that names this stage's branch to fast-forward to, the next stage's entry and findings,
  what done looks like, and this "How they run" part, so each stage leaves the next one's card. You start it, and can change the model or the
  effort on the card. The stage never starts the next one itself. If a stage can't be done as written, it stops and
  asks (rule 11) and leaves no card. If it learns something a later stage needs, it edits that entry and says so.
- **Going live:** WeChat runs main. A stage at a merge point asks, in its closing question, to merge its branch into
  main. Merging, pushing, sending to WeChat, a new dependency and a paid service each need your yes (rule 9).
  - Stages 32, 33 and 34 each fix what reports say or whether they go out, and stage 35 shortens the plan that every
    other session reads, so each of the four is a merge point.
  - Stages 36-42b rebuild the valuation and are merged together after 42b (stage 42 found a method fault), so a half-rebuilt valuation never reaches
    you. Until then the warnings from stage 32 stay.
  - Stages 43-45 change the screening's names, text and 预期 lines, and are merged together after 45. Before that merge
    the session says what changes at once and what changes at the month's first report, and asks whether to re-rate
    that day.
- **Models:** Sonnet 5.5 (`claude-sonnet-5-5`) for specified fixes, data plumbing and documents. Opus 5.5
  (`claude-opus-5-5`) at high for method and valuation work. xhigh only for stages 38 and 39, where a wrong design
  choice would carry into every later valuation. Searches on Haiku, reviews on Sonnet (rule 8).

| Stage | Findings | Model, effort | Why | Merge |
|---|---|---|---|---|
| 32 Right price, dates and labels; rule 12 | D1, D3, D4, D8 | Sonnet 5.5, high | specified fixes; the numbers sent today depend on them | yes |
| 33 Backup sources for both reports; month-end data | D2, D7 | Sonnet 5.5, high | data plumbing in three markets; units and adjustments need care | yes |
| 34 The router and newly listed companies | D5, D6 | Sonnet 5.5, medium | a small change with exact test messages | yes |
| 35 A shorter plan | D9 | Sonnet 5.5, medium | moves text and judges nothing; every later stage reads less | yes |
| 36 A test bench for valuations | V9 | Opus 5.5, high | decides how every later valuation change is judged | no |
| 37 Forecast inputs: fresh forecasts and margins | V5, V6 | Opus 5.5, high | valuation numbers; the measurements are specified | no |
| 38 One growth model for every company | V3, V4 | Opus 5.5, xhigh | replaces the growth method of every DCF type | no |
| 39 Discount rates and one set of cash-flow rules | V1, V2 | Opus 5.5, xhigh | the central flaw; every value moves with it | no |
| 40 Market-based methods beside the DCF | V7 | Opus 5.5, high | new methods, tested on the bench | no |
| 41 One range, rating and target; the report pages | V7, V8 | Opus 5.5, high | turns the methods into what the report says | no |
| 42 The held-out check | V9 | Opus 5.5, high | an independent last check before the new valuations go live | no: a method fault went to 42b |
| 42b The own history and the profit's growth; financials' types | V7, V9 | Opus 5.5, high | fixes what the held-out check found, then checks once more on fresh companies | yes, with 36-42 (done 2026-12-03) |
| 43 Sell: explain the gap, then rebuild the rule | S1, S2, S3 | Opus 5.5, high | reproduces a study, then changes one thing at a time | no (done 2026-12-04) |
| 44 The US score | S4 | Opus 5.5, high | looks for a fault before any method change | no (done 2026-12-05) |
| 45 What to expect, on fair comparisons; the closing check | S3, S5 | Sonnet 5.5, high | specified figures, text and documents | yes, with 43-44 (done 2026-12-06) |

32. **Right price, dates and labels; rule 12** (D1, D3, D4, D8).
    (a) **Rule 12** in AGENTS.md becomes: "12. Usefulness first: a change is worth doing only if it changes what is
    bought, held or avoided, what a research report rates or says, or what the report says to expect, or fixes a fault.
    When our results and published research disagree, don't pick a side. Reproduce the study as it was built, on our
    data where we can, then change one thing at a time (the companies, years, weights, holding period, list size,
    benchmark) until the gap is explained. Fix any fault found, and use a method that fits how we use it. If the gap
    can't be explained, say so and don't call the rule proven. Never tune to one backtest number, one sub-period or one
    company. No pass/fail gates on shipping and no test whose result would change nothing. Don't do work whose only
    effect is that results look more plausible or better explained (normalizing medians, outlier labels, plausibility
    targets)." "How decisions are made" (its second point) and "Checks" here say the same. The stage reviewer's question
    2 becomes: was anything tuned to a backtest number, a sub-period or a company, and where a result and its cited
    source disagree, was the gap explained, with the source's setup compared with ours?
    (b) **Price** (facts.build, D1): keep each price with its source and own trading date (Yahoo's last bar, Tencent's
    quote, CN's valuation table; check the date format per market). Use the latest date's. Page 1, the text and
    everything computed from the price use that price and its date. Figures from the daily bars (returns, the 52-week
    range, unusual moves) show the bars' date where it is older. Two sources for the same trading date that
    `sheet.compare` calls a large gap, or a price older than the market's last trading day (from the index's own quote)
    for a stock that isn't suspended, give no target and no rating, with the reason (rule 5). A suspended stock says
    停牌 and its last trading date. A split between two sources' dates must not read as a conflict or a fall.
    (c) **Results** (D3): check the filing list on every build. Results newer than the statements' period (judge.release's
    test) refetch the statements, the consensus and the street figures, whatever their age. If the new figures aren't
    in the source yet, the rating stays 暂定 as now.
    (d) **Labels** (D4): the long-run margin shown is the one the value uses (year 10, kept afterwards), with the margin
    it moves towards named separately, in the words, the street comparison and the pages. 市场一致目标价 needs at least 3
    analysts (signals.MIN_ANALYSTS); with fewer it is named as one or two analysts' target, with its date where the
    source gives one, and isn't compared as a consensus. Fix the repeated 现价相当于合理价值 phrase at its source. Until
    stage 41, the 12-month target says what it is: today's price moved a third of the way (in logs) to fair value.
    (e) **Warnings until the rebuild.** For fast growers and loss-makers, page 1, the text summary and the screening
    card's research line say in one plain sentence that the fair value, target and rating aren't reliable while the
    method is rebuilt, and page 1 leads with what the price needs. The other DCF types say that the discount rate is
    being rebuilt. The log still records them. The CN Sell section says that its rule doesn't follow its source study
    and is being re-checked, and that its names led the fund in our history. Nothing is hidden. Stages 42 and 45 remove
    these lines.
    Not changed: any valuation method, the lists.
    Done when: tests cover the price choice (NVIDIA's and 688795's cases of 11-29 as saved inputs, a same-day
    conflict, an old price, a suspended stock, a split), the refetch, the margin shown, a one-analyst target and the
    warnings; NVDA and 688795 rebuilt in the worktree show the latest price with its own date, or say why there is no
    rating, and their pages are read; the closing steps above; merge question; stage 33's card.

33. **Backup sources for both reports; month-end data** (D2, D7).
    (a) **List first.** A table in "Data sources" names each Yahoo input of the daily build and of research: what uses
    it, whether it changes a list or a rating, and its backup. Verify each backup on a few names per market against
    Yahoo (units, splits, dividends, adjusted returns, dates) and write what doesn't match. Candidates: Tencent's
    quotes and daily bars (CN, HK and US; raw and adjusted), Eastmoney's tables, SEC filings and Nasdaq. For FX, an
    official or another free source, else the last saved rate with its date. Look for a second source of US revenue
    forecasts and of HK consensus (check where `data/history/hk_consensus.csv.gz` comes from).
    (b) **The daily build:** the US and HK builds continue on the backups when Yahoo blocks the prices, FX, share
    counts or the estimate trend. Where no backup is good enough, use the last saved figure only if it is safe for that
    input, with its date. The price and what is computed from it must share one source and one adjustment, so a switch
    doesn't look like a price move. The backup bars also carry splits, so a US or HK split after Yahoo's last bar is
    known (stage 32's `price_choice` takes them in its `splits`), and a research build during the CN and HK pre-open
    is checked on a trading day (does the index's quote carry the day's date before the stock trades, giving a wrong
    停牌 or an old price?). The estimate trend (revisions) may be missing for a day: it counts at the middle,
    as any missing component, and that is said. The drift alarms still run.
    (c) **Research:** Yahoo's summary is optional. An input that feeds the value (such as the revenue forecasts) that
    is missing or too old gives no rating, with the reason; one that doesn't is left out and said. A wrong or stale
    number never goes out.
    (d) **Load:** a blocked call switches to the backup at once, without waiting a minute each time, and Yahoo is tried
    again later rather than on every request. The weekly per-company refreshes are spread over the week (the oldest
    first), with no stock waiting longer than now. The blocks' cause stays unproven, so say whether they stop.
    (e) **Month-end snapshots:** cleanup keeps each market's last snapshot of every month for good (about 16 MB a year;
    the Storage section and config say so).
    Not changed: the score, the lists, any valuation method.
    Done when: tests on saved samples for each backup's parser and adjustment, the switch and the spread; with every
    Yahoo request returning 403, the worktree builds all three markets' lists from that day's other sources, or names
    what can't be built and why; a comparison of that build with a normal one, each difference explained; with Yahoo
    down, one uncached company per market gives a report, or says which input it lacks, with the time taken; the
    closing steps; merge question; stage 34's card.

34. **The router and newly listed companies** (D5, D6).
    (a) A whole message that is exactly a listed US ticker, in any letter case, adds that company to the choices. If
    DeepSeek names that company, the report starts. If it names another, or says unlisted, unsupported or unclear, the
    bot asks and lists both (an unlisted one is marked 未上市 and can't be chosen). Common words keep their meaning: help
    and the screening intents stay as DeepSeek reads them; a word that is also a ticker is asked about only when the
    message reads as a company. With DeepSeek down, the ticker is offered as a question.
    (b) `unsupported: "unlisted"` beside the research intent is respected: a company that isn't listed is never started.
    (c) A code that has never traded can't be confirmed: listings.build drops CNINFO rows with no trading record (check
    that suspended, newly listed and 北交所 stocks stay, and do the same for HK). 688688 is answered 还没有上市.
    (d) A company without an annual report is told what is missing and when a report may be possible. 数据源出错 is only
    for a source that really failed.
    Done when: tests for ant, ANT and $ANT, nvda, 688688, 蚂蚁集团, Anthropic, help, now, 平安, 茅台, DeepSeek down, and a
    newly listed company, each with its exact outcome ($ANT names the ticker and starts; ant and ANT ask unless DeepSeek
    names Anthropic); each tried on the real router in the worktree with nothing sent; the closing steps; merge question;
    stage 35's card.

35. **A shorter plan** (D9). Move, word for word, the Status entries before stage 32 to
    docs/archive/STATUS-2026-11.md and the entries of stages 1-30 to docs/archive/STAGES-1-30.md. Leave a short Status
    here (what is live, the open points, stages 32-45) and one line per earlier stage. The method, data-source and
    storage sections stay as they are. Point references in code, README.md, AGENTS.md and the stage reviewer to the
    archive where they need it. This removes roughly half the file (an estimate, not a target).
    Done when: a one-off script shows that every removed line is in an archive file, in order; no reference points to a
    missing section; pytest passes; Status; committed; merge question. No stage review, because nothing in it judges a
    figure or a method. Then stage 36's card.

36. **A test bench for valuations** (V9). It measures the valuation the same way before and after every later change.
    One small script, backtest/bench.py (tables in data/backtest/bench/), and no framework. It decides nothing by itself:
    it finds faults, shows bias, and sets how much each method counts (stage 41) and what the report says about its
    reliability.
    (a) **Companies:** about 60 per market, drawn by code with a fixed seed from the scored companies, across size,
    growth, profit (including losses) and sector, with financials, REITs and cyclicals; and about 10 per market that
    the screening doesn't score but research does (newly listed or small). Two thirds are for development and one
    third held out, split by code before any value is seen. Every company already in data/research goes in a third
    group, spot checks only. Save each company's fact sheet and inputs once, at a slow pace over several runs if
    needed, so before and after use the same inputs. A company whose facts can't be built stays in the count, with its
    reason.
    (b) **Today's values** (development companies): the median and the spread of value over price by market, type,
    size, growth and margin, and its slope on each; the share valued under a third or over three times the price; the
    value-weighted total against the price, with the sampling weights; the change when the rate moves by 1 point,
    forecasts and margins move by their own error, and a company crosses a type line (19% to 21% growth); and how far
    the methods disagree. Closeness to the price is reported, not aimed at.
    (c) **The past:** first a table, per market and method, of which inputs exist as they were known then (filing dates,
    restatements, dead companies, forecasts; check the saved CN broker reports for dated forecasts). Only those methods
    are tested, at yearly dates, without information from after each date: base rates, fades and comparable paths are
    measured only on years that had passed, or replaced by a published constant, or the part is marked as not testable.
    The outcomes are the total returns 12 and 36 months later against the same sector's equal-weight average: the rank
    correlation, the cheapest third minus the dearest, the typical and mean returns, and the share of later prices
    inside each method's range. Intervals resample whole blocks of years. The same dates and names are used for simple
    measures (E/P, B/P, sector multiples), so the DCF is compared with them. The last years are held out too.
    (d) Run today's code as the "before" and record what it can't answer. Don't look at the held-out results: stage 42
    reads them once.
    Not changed: any valuation method.
    Done when: BACKTEST.md has the sample, the split, what is and isn't testable, and the before tables (development
    only); tests for the split (stable, with no overlap), the dates (nothing from later) and the interval; the commands
    are in AGENTS.md; the closing steps; stage 37's card.

37. **Forecast inputs: fresh forecasts and margins** (V5, V6).
    (a) **Forecasts after the results.** Check the published practice first (how I/B/E/S and FactSet treat stale
    estimates, and work on forecast age), then set one rule for every market. Brokers who have published since the
    latest results count first; with few of them, the range widens and the page says how many there are; with none,
    the older ones are marked. Estimates that give only an average and no dates say so. The full-year forecast less what
    is reported is compared with the last quarter and the company's own seasonal pattern, so an impossible remaining
    quarter (688795's −65%) marks the forecast as old. It isn't replaced by a guess.
    (b) **Twelve-month windows** use the reported quarters where the sources have them, and state the assumption where
    they don't, instead of spreading a growing year evenly.
    (c) **Young companies' long-run margin:** the profitable companies closest in business (industry, gross margin and
    R&D share of revenue, all from code), across markets when the home group is too small, with their quartiles and
    the number of companies. The minimum number and the measures used are chosen on the bench, with the reason.
    (d) **How long a margin gap lasts:** measured on the gap's size and how long it has lasted together, with thin
    groups pulled towards the general rate. A fit that isn't a fade (a share kept that falls and then rises) isn't
    used, and nothing is extrapolated past the years measured with enough start years: after them the general rate
    applies. Stage 26's two rates are replaced by this. The moat's years after year 10 are stage 39's.
    (e) **A missing operating income** (found by stage 36's bench): PulteGroup's (PHM) SEC figures have no operating
    income for the trailing year, and `value.paths` divides it by revenue, so its research report fails (TypeError).
    Fix the input (rule 5: another source's figure, or the stock gives no value with the reason), not the division.
    Done when: each change is in this plan with its reason and source; the bench (development companies) before and
    after, each group's move explained; tests for each rule; the spot checks rebuilt and explained; the closing steps;
    stage 38's card.

38. **One growth model for every company** (V3, V4).
    (a) **Similar companies by distance, not by bands.** Each company-year in the history is weighted by how close it is
    in log revenue (in today's money, by inflation or nominal GDP; the reason written) and in expected growth, with
    failures kept. Expected growth is the fresh forecasts' where there are any (stage 37), else the latest trend, not
    the past three years alone. A fixed effective number of companies sets how far the weights reach. The history's own
    years and their limits (US dead filers kept, CN in part, HK survivors only, overlapping windows) are stated.
    (b) **Companies larger than almost any in the history** use the largest ones, and the page says how few there are.
    No path may go beyond the fastest real growth seen from that size or larger over those years, nor a share of world
    output larger than any company's on record (a sourced figure). Don't copy growth from much smaller companies to
    fill a thin group.
    (c) **No step at a label.** Every DCF type uses this model, so a company crossing 20% growth doesn't jump. Types
    stay only where the economics differ (banks, insurers, brokers, REITs, dividend payers, holding companies,
    cyclicals on a normal year, pre-revenue). A cyclical's change from normal to growing is gradual too, or the reason
    it can't be is written.
    (d) **The value taken from the spread of paths:** choose between the mean, a trimmed mean and the median from
    valuation theory, the sources and the development bench. Report the mean, the median and the share of the mean from
    the top 10% of paths. Don't choose it because of what it does to one company.
    Done when: this plan has the model, its sources, the choices and their limits; tests for the weights, the largest
    companies, the failures, the limits and no jump at any old boundary (19% to 21% growth, and the size and growth
    bands); the bench before and after; the spot checks rebuilt, with NVIDIA's and Novo's moves explained by rule; the
    closing steps; stage 39's card.

39. **Discount rates and one set of cash-flow rules** (V1, V2).
    (a) **The rate:** the currency's government yield, a sourced market premium for the market that prices the stock
    (Damodaran's, the latest he publishes in a form code can read; ask before adding a reader), his country premium,
    and the company's own risk. Read the evidence for and against before choosing how to measure it: the flat return of
    beta, which is why stage 15 used 1, against work on betas pulled towards 1 for a cost of capital (read Levi and
    Welch 2017 first). Keep it within a sourced range and don't count the same risk again in the scenarios. The rate
    is never solved from the model's own price, so market.implied no longer sets it.
    (b) **Why the rules value the market too low.** With one standard rate, take the large US non-financial members
    (then CN and HK, financials apart) and measure what each cash-flow rule adds or removes: the returns on new capital
    after year 10 and how long they last, the fade of returns, payouts and buybacks, growth after year 10, R&D charged
    as a cost, and what the statements leave out. Compare each with published evidence on how long returns last. Change
    a rule only for a fault or such evidence. Don't aim for the price: the market can be expensive, and what is left is
    reported.
    (c) **One set of rules.** The same rules value the market's aggregate and its members, including stages 37 and 38.
    Where the aggregate can't use a company-level rule, it is built from the members (or a sample that reproduces
    them), never from a simpler rule. From stage 38: the members' growth is growth.group's, but the aggregate still
    grows at the largest size fifth's base rate plus the measured shares of its excess growth (fade.growth_shares), and
    financials' book growth still steps at a size fifth. Members' growth over GDP is added to the IMF's forecast (the US
    4.1% a year, China 5.5%) while the rate and the growth after year 10 start from the yield (4.9% and 1.6%): settle
    the two together. It moves the US most (BACKTEST.md section 37).
    (d) **A stock against its market:** show the market's own value over price, and compare the stock with it in the
    value, not by changing the rate. State the choice for financials and HK's mainland companies. The absolute and the
    relative view both stay visible, and the page says which one the rating uses and why.
    Done when: this plan has the evidence, the choices and the reasons; each rule's effect per market; one set of rules
    shown by a test (the aggregate against the sum of its members, with the remaining gap explained); the bench before
    and after, its slopes on growth, size and margin included; a 1-point rate test; the spot checks; the closing steps;
    stage 40's card.

40. **Market-based methods beside the DCF** (V7).
    (a) **A market regression:** each company's value explained by its accounts across its market, refitted from each
    day's snapshot, financials on book value and returns. Read the sources before choosing the form (Bartram and
    Grinblatt 2018 in full; Geertsema and Lu 2023 on machine-learned relative valuation if reachable; simple first, and
    no new dependency without your yes). The review's prototype is a starting point, not the method: it valued Apple at
    0.26 times its price. Test for bias at the largest companies as well as by growth, and use the method only where
    its measured error allows. The limit is a measured group, not a name. From stage 39: every member of each market already has a fact sheet from the daily tables (market.member) and a group (its form, and in Hong Kong its home), which the regression can use; a multiple is a market price already, so it isn't divided by the group's ratio (rating.against).
    (b) **Forward multiples against the closest companies** in business, growth, margin and size, not the whole
    industry's median, with the number used. The same consensus used twice (PEG beside forward P/E) counts once.
    Stage 38 took PEG out, so no cross-check changes at 20% growth: an operating business's is now P/E with a trailing
    operating profit and EV/Sales without, which still steps at a profit of 0.
    (c) **Testing:** the regression runs on every past snapshot of the history frames using only figures known then, so
    its gap to the price can be tested against later returns, beside E/P and B/P. The forward multiples are tested only
    where dated forecasts exist. Without evidence on returns, a method describes how the market prices such a company
    and isn't called a forecast.
    Done when: this plan has both methods, their sources and the groups each is used for; out-of-sample errors by size,
    growth and profit; the past tests with intervals (development years only); tests for the fit, the outliers and the
    missing inputs; the spot checks; the closing steps; stage 41's card.

41. **One range, rating and target; the report pages** (V7, V8).
    (a) **The range:** each method gives a range from its measured error and its own scenarios (the DCF's paths; a
    method with no error measured for that group doesn't count). They are combined with weights from the development
    bench, by kind and size of company. Methods that use the same input don't count as two. The page shows every
    method's range, not only the combined one.
    (b) **The rating:** 买入 or 卖出 only when the price lies outside the combined range and independent methods agree on
    the side, measured against the market as stage 39 sets. When they disagree it is 持有, with why they disagree and low
    confidence. 不评级 when no method is usable or the range is too wide to say anything, with the reason. The checks that act today (quality, cash flow, audit, red flags) stay. Stage 39 set it: the rating reads the value over its group's value over price, and the absolute value stands beside it. The two can be far apart (NVIDIA 267.46 and 134.29 with the US at 0.50), so the range, the chart and the target have to say which one each figure is, and the group's ratio has an error of its own (CN's is about 13% low). A DCF at 0 gives way to the
    next method whole (rating.main_of): 万科 H (price 1.81), whose debt is 17 times its market value, is worth about 0
    when its DCF is just above 0 and about 12 (EV/Sales) when it reaches 0, and switching off one of stage 37's changes
    (the windows) moves it from one to the other, so the combination must not jump there (stage 40: 万科 H's EV/Sales is now 0 too, 12.24 before). Stage 38 made this more common: now
    that every type's DCF is a mean of outcomes floored at 0, a few good ones keep a near-zero DCF as the main method
    where a DCF of exactly 0 used to give way. On the bench: AGM (252 → 0.03; it is a lender typed an ordinary
    company), GPN, CNH, GEL, 中远海发 601866, 中芯国际 H 00981 and Dominion (D), whose capital earns less than it costs
    under heavy debt. A rule that gave way when the expected cash flows leave holders nothing was tried: it moved eight
    growth and loss-making companies to a multiple instead (Honda 11.9 → 355 on EV/Sales, 147.11 since stage 40) and gave two no rating, so
    the choice of when a DCF stops counting is left to this stage. **From stage 40** (BACKTEST.md section 39): the regression on accounts (`out["regression"]`: value, low and high today and a year on, or a
    reason) has no part in the rating yet. Its measured quartiles are relative.ERRORS, for the groups that pass the limits only (PLAN.md
    "Since stage 40"), so a company without a group has none: the ten largest of every form, most financials, US loss-makers, some sizes.
    Its gap to the price predicts no returns on our data. The closest companies' check has a median log error of 0.26, 0.30 and 0.31 for P/E (US, CN, Hong Kong; on the daily table's profit, so larger live) and 0.77, 0.49 and 0.57 for EV/Sales of loss-makers (`backtest.relative multiples`), and the closest companies' quartiles are
    beside each (`low`, `high`). Which checks read the same input: the closest P/E, the own-history P/E and the DCF's first two years read one EPS
    consensus; a forward EV/Sales reads the revenue consensus; the regression reads none. By sales (which the price can't move) the regression reads high for companies with large sales in every market, CN's
    51st to 200th too, though they pass by market value (section 39): its weights should know it. **The own-history P/E (pe_own) still puts a trailing
    multiple on next year's profit,** the double count of growth that stage 40 took out of the peers' check. 粤电力A (000539) is one more whose DCF is 0 and whose stand-in is now 0 too: it became
    不评级. Cross-checks also still step: a cyclical's at 25% growth across the cycle (pe_normal and pb_roe become P/E or EV/Sales), and an operating business's at a profit of 0. How wide is too wide is set on the bench, before the spot
    checks are looked at, and published rating scales are read for it.
    (c) **The 12-month target** comes from the next 12 months' figures and what they support a year from now, never
    from today's price moved part of the way. It has a range too, and says what it assumes. When no target can be
    supported, none is given.
    (d) **The pages:** page 1 has the rating and confidence, the price with its date, the range as a chart, what the
    price needs, the three reasons that matter and the main risk, in plain words. Old numbers that contradict the new
    ones go. The text summary, the words' prompts, the fact keys, the checks and the comparison with the screening
    follow. The DeepSeek rule (rule 2) doesn't change.
    (e) Code, settings and tests that no longer do anything are removed (price convergence, the old bands; the solved rate went in stage 39, and fade.growth_shares with what feeds it is left for backtest/persistence.py alone). The stage 32 warnings stay until stage 42.
    Done when: this plan has the rules and their reasons; tests for agreement, disagreement, shared inputs, a missing
    method, a range too wide and a target from forward figures; the bench before and after; the research PDFs of NVDA,
    688795 and one bank, one cyclical, one HK company and one company without a rating rendered and read page by page;
    the closing steps; stage 42's card.

42. **The held-out check** (V9). A separate session that checks and doesn't change the method.
    (a) Run the bench once on the held-out companies and years, for the method before stage 36 and the new one, beside
    the simple measures (`backtest.bench values --heldout` and `past --heldout`; the "before" values from stage 36's
    commit on the same frozen inputs, BACKTEST.md section 35). Report the bias, the spread, the error, the ranges' coverage and the link with later returns,
    with intervals, per market. Where the past can't test something, say so. Nothing is re-run after a change made
    because of these results. Two notes from stage 37: its margin-gap rates are measured on every
    company of the history tables (held-out ones too), so say that the check isn't independent of them; and PHM's sheet was
    built again, so the "before" reads its first one (facts_before37.json). From stage 38: its choices (100 companies, the growth weight, the size limit, the mean)
    were measured by predicting only companies that aren't held out, but the held-out ones' own past years are among the comparable companies, as market
    facts. Check its two known biases on the held-out companies: CN companies growing below GDP (too low), and US
    companies of $300m or more growing below it (17% too high). HK's history is survivors only, and nothing here can
    measure that bias: say that HK's 买入 ratings are the most exposed to it. bench.issuers reads the live listings, which a build refreshes
    (stage 38's US figures moved with them): use the frozen ones for the held-out set. Update the IMF's growth in config.toml if a new Outlook is out, and say if it moves any value. From stage 39 (BACKTEST.md
    section 38): each market's ratio, which every rating is divided by, values all its members from the daily tables, held-out
    ones too, so say that the check isn't independent of it. Check three things it found on the held-out companies. First, the
    tilt by size: the 50 largest US non-financials are at 0.41-0.45 of their price and the rest at 0.58-0.63, and HK's
    mainland ones at 1.55 for the 10 largest and 2.64 for the 51st to 200th, so against their total large companies look
    dear and smaller ones cheap. Second, the largest companies' growth (stage 38's thin groups, where growth no longer
    narrows the comparison): Amazon's revenue, up 15%, falls 2.1% a year for 5 years on its member sheet. If it is a method
    fault, (c) says what follows. Third, how near the ratio is to the full sheets' (CN's was 0.87 of them, mostly for its
    stakes). When a bank is read in (b), say what the ratio of its group hides: CN's financials are at 2.32 times their
    price and HK's mainland ones at 3.03, which no cash-flow rule explains. R&D after year 10 is charged twice, 1-3% of the US's value, and stays until a source for its lives is read. From stage 40 (section 39):
    `values --heldout` also writes the regression and the closest companies' check, and `past --heldout` the regression's gap to later
    returns. relative.ERRORS was measured on development companies, but held-out ones are in every fit and among the peers as market facts, so
    say that the check isn't independent of them. On held-out companies check the regression's bias by size (by market value and by sales), by growth
    and with losses, against the limits that chose its groups, how often today's price falls in today's range (about half
    would; on the development companies the ranges were measured on, 48% in CN, 54% in HK and 56% in the US), the closest companies' bias, and, when a report is read, whether the
    ten named are in its business (Novo Nordisk's included three tobacco companies, which the US source calls health care). Don't change the groups on
    held-out results. From stage 41 (section 40): every method's range is its group's measured error (combine.SPREADS and
    relative.ERRORS), measured on the development companies on the same day (the own history at 2020-22's Junes), so the
    development coverage is in-sample by construction. Report on the held-out companies, per market and family: how often
    today's price carried a year at the cost of equity falls in the combined range (development, in-sample: 53% in CN, 73% in Hong Kong, 71% in the US, stage 41's final run; 49/66/65% before its last fixes), each family's
    bias and spread against its constants, how often the families disagree (持有 "unresolved") and how many come out
    不评级 (no measured method) or with one family only, and the link of the combined value over price with later returns.
    Say that the own history was measured only at the Junes of 2020-22 (2022 in CN: the snapshots start late),
    and that a company whose profit grew several times over those 5 years (NVIDIA, Amazon, Eli Lilly) gets a value far
    above its price from it, the method's known weakness on companies whose past multiple priced growth now in the profit:
    check on development first whether the own history's error grows with the 5-year growth of the profit, and if it does,
    (c) writes the fault with its evidence. The regression by sales (stage 40's note) is still not in the weights. **At the merge,** before the first report, copy from the bench copy's frozen folder (stage 39's, or a later stage's)
    fundamentals/us_statements.csv.gz, fundamentals/cn_revenue.csv.gz and research/damodaran/premium.csv into the main checkout's
    data/, where each is missing (ask first: it is the live data). Without them the daily build fills the first two over
    a week, and each market's ratio moves as they fill (with none of them, about 0.74 of the full sheets' in the US and
    0.76 in CN). Yahoo's revenue forecasts fill over that week too, which the bench doesn't have for the US and HK.
    (b) Read about 20 held-out reports chosen by code and the spot checks (688795, NVIDIA, Novo Nordisk, Palantir,
    Snowflake, 君实生物, 牧原股份 and a bank) as a sceptical investor would: do the inputs, the forecasts, the range, the
    rating and the words make sense together? Check each report's price, dates and sources.
    (c) **What follows.** The report's line about how reliable valuations are is set from (a), and it says so if the
    result is weak. A coding fault that doesn't change the method may be fixed, with its effect stated. A method fault
    goes to a new stage before 43, written here with its evidence, its own model and effort, and a fresh held-out set;
    this stage then doesn't ask to merge. When nothing serious remains, the stage 32 warnings on research reports go.
    Done when: BACKTEST.md has the full held-out result, good or bad; every reading's findings have an outcome; the
    closing steps; the question to merge stages 36-42 (or the new stage's card); stage 43's card.

42b. **The own history and the profit's growth; financials' types** (V7, V9; found by stage 42, BACKTEST.md section 41).
    (a) **The own multiples and growth.** The own P/E's error (ln of its value over the price) grows with the profit's
    growth over the years before, on development (rank +0.49 to +0.55) and held-out rows (+0.40 to +0.62): the fastest
    fifth comes out 1.14-1.66 times its price and the slowest 0.70-0.88, and the fastest fifth's later returns don't make
    up the gap (median excess -2% to -9%; within it no conditional link either way); the own P/B
    less (+0.09 to +0.21 on development, +0.25 to +0.34 held out). The past multiple priced growth that is now in the
    profit (Novo Nordisk 买入 at 2.7 times its price on it; NVIDIA, Amazon, Eli Lilly, Microsoft, Salesforce). Read how
    the published own-history multiples handle this (a growth-adjusted multiple, a forward profit at a forward multiple's
    history, or measuring the error by growth) and choose from that and the development rows only, as stage 40 did for
    the regression's growth fifths (relative.GROWTH: a fifth that fails the limits doesn't count). backtest/heldout.py
    `own_growth` has the measurement.
    (b) **Financials' types: one rule.** A research fact sheet reads only Damodaran's industry (facts.kind_of), the
    members the market's own rule (market.form): State Street and the foreign banks' ADRs he doesn't classify (Itaú,
    Santander, HDFC, UBS, ICICI, ING, Barclays, Bradesco) are banks in their market's ratio and operating companies in
    their reports (STT: target 335 against 165). market.form reads his "Financial Svcs. (Non-bank & Insurance)" as an
    insurer (13 US members: AXP, CME, ICE, Nasdaq, Capital One, Coinbase, SoFi, Synchrony, Affirm, Tradeweb, Rocket, Chime,
    Corebridge; 4 in HK, 2 in CN). Make both read one rule, then measure again what the forms feed: the regression's
    groups (relative.ERRORS), combine.SPREADS, each market's ratio, on development companies.
    (c) **The pages:** "what the street's target needs" reads the DCF on the market-relative basis also where the DCF
    has no weight (000960: a target 18% under the street's "needs" 30% growth a year); say it or leave it out there.
    (d) **A fresh held-out check, once:** stage 42's 62 companies and the held-out third of each market's members have
    been seen. Draw new companies by code from the held-out listings outside the bench, build and freeze their fact
    sheets on the stage's day, and run them once with stage 42's commands, before and after; the members' check is
    repeated on that day's snapshot, which says only how the constants travel in time. Then the report's line on
    reliability is set from it, and the stage 32 warnings go if nothing serious remains.
    Done when: this plan has the rules and their reasons; development measurements before the change; tests for the
    growth rule and the types; the bench before and after; the fresh check; the reports of NVO, STT, NVDA and a bank
    read; the closing steps; the question to merge stages 36-42b, and stage 43's card.

43. **Sell: explain the gap, then rebuild the rule** (S1, S2, S3).
    (a) **Reproduce the study first** (CN): Liu, Stambaugh and Yuan's VMG and PMO as built (without the smallest 30%, the
    2×3 sort with size, value weights by all A-shares, monthly, abnormal turnover over 20 and 250 trading days on total
    shares, losses as the paper treats them), and their returns by year with intervals. Read the paper for every step.
    The data we have: month-end values for every A-share from 2021-10 (check data/backtest/cn_val_daily for earlier
    months) and daily turnover for 1,822 names. Find more for free where possible, else say exactly what isn't
    reproduced. If the authors or others publish the factor series, compare the overlapping months (ask before a manual
    download).
    (b) **Then one step at a time,** from the study to our list, with each step's effect on one measure: the companies
    (all, then 800, then 400), value then equal weights, separate factors then an average, 30% legs then 10 names, the
    2-a-sector cap, momentum's exclusion and the buffer, 1 month then 12, then the benchmark (the same companies,
    equal-weighted, beside the fund). Include random lists with the same persistence (the review's sell4.py), the
    typical name as well as the mean, and results without the largest winners. Report every variant tried. If some of
    the gap stays unexplained, say how much.
    (c) **Losses:** a loss can't be ordered by E/P. Use a sourced measure that works for companies with a loss (such as
    normal-year profit, which the score already computes), so a trough year isn't read as an expensive stock. Check
    cyclicals as a group.
    (d) **Choose the rule for how we use it:** large, liquid names expected to lag over 12 months, for CN, HK and the US
    (HK's Sell led its fund and the US's lagged in the history of stage 30: explain both by the same steps). Candidates
    are named with their sources before their results are run, among them the weakest tenth by the whole score (S&P's
    QVM Top 90% paper: the worst decile lagged). Judge broad groups first, then how the 10 names are drawn from one,
    which must stay close to the group. Choose on the earlier years, check once on the later ones, with the intervals;
    neither set was unseen in the review, so say so. The US and HK may keep their rule if the evidence supports it.
    If no rule in a market shows that its names lag, the 10 are still shown (rule 4) and the page says the evidence is
    missing. It doesn't call them expected to lag.
    Done when: this plan has the reproduction, the table of steps, every variant, and each market's decision with its
    reason; BACKTEST.md has the numbers; the new rule's snapshot before and after with each change explained; cards and
    page text say what the rule measures; tests for losses, cyclicals and the list; the history rerun; the closing
    steps; stage 44's card.
    Done 2026-12-04: the Status entry "Stage 43" and "Lists", Sell, "Stage 43" (the reproduction, the steps, every
    variant, the decision); BACKTEST.md section 43.

44. **The US score** (S4). Find out why it has no skill in our history before changing anything.
    (a) **Where it is:** for each component, family and the score, the rank correlation, the mean and the typical
    spread by year, sector and size, with equal and value weights, and the result without the largest winners. Reuse
    stage 30's quality comparison. Compare value and momentum with published series for the same months (ask before a
    manual download), allowing for the differences in companies and weights.
    (b) **Faults:** the dates figures became public, stale annual figures, foreign filers and ADRs, currencies, share
    counts, sectors, financials, missing components, delisted companies, and whether the live and the history scores
    match on today's data. Fix a fault wherever it is, even if the result gets worse.
    (c) **The three live components the history lacks:** rebuild EBIT/EV from SEC filings as known then, if the debt and
    cash data allow. Look for a free dated source of forecasts first, for forward E/P and revisions. Don't wait months
    for our own snapshots: say what can't be tested, and the month-end snapshots will test it later.
    (d) **Decide:** change the method only for a fault or for evidence that fits large US stocks held 12 months, under
    the new rule 12, with candidates named before their results and a later period kept for one check. If the gap can't
    be explained, the US page says that its ranking has shown no skill in our history. A tilt towards the index isn't
    the answer (your 2026-10-31 decision).
    (e) The same faults checked on CN and HK where they share the code; their score changes only for a shared fault.
    Done when: this plan has what was found, each cause with its evidence, and the decision; the numbers in BACKTEST.md;
    tests for each fault fixed; a snapshot before and after with the names that change and why; the history rerun; the
    closing steps; stage 45's card.
    Done 2026-12-05: the Status entry "Stage 44" (what was found, each cause with its evidence, the decision);
    BACKTEST.md section 44; "The score", Quality, cash backing's scale.

45. **What to expect, on fair comparisons; the closing check** (S3, S5).
    (a) **The 预期 lines,** for every market and rating: the list against the same companies equal-weighted (with the
    same sector places) first, then against the fund; the mean and the typical name; the broad group the names come
    from beside the list; the share of windows ahead; and an interval from resampled blocks, with the years covered.
    Words follow the evidence: an interval that includes zero is 还没有证明. The text says what the history lacks. No
    figure mixes two benchmarks. The US (stage 44): the score's ranking showed no skill in the history (rank correlation
    with the next 12 months about 0) because the published US value, momentum, quality and low-volatility tilts
    themselves earned nothing or lost over 2018-2026, which our measures track. The US page says the ranking has shown
    no skill here (the 20 names −2.9% a year over SPY, 29% of windows ahead); the result without the largest winners is
    a diagnostic and stays off the page (the stage review). The US history holds EBIT/EV since stage 44 (report.expect
    says so already).
    (b) **`track`** reports the same comparisons, so the live record can be read against the 预期 lines.
    (c) **The documents:** README.md and README.zh-CN.md, their sample pages, AGENTS.md, this plan and the reports' back
    pages match what the code does. The stage 32 line on the CN Sell list went in stage 43, replaced by each market's
    note on its Sell evidence (report.SELL_NOTE): fold it into the Sell 预期 line here.
    (d) **The closing check:** a full daily build with Yahoo working and one with every Yahoo request blocked; a
    research report for a company of each type and market; the router messages of stage 34; the storage total; pytest.
    Nothing is sent without your yes. A short closing note lists every finding (D1-D9, V1-V9, S1-S5) as fixed, changed,
    explained without a fix, or still open, with where.
    Done when: tests for the 预期 figures and `track`; both PDFs read page by page; the closing note is in Status; the
    closing steps; the question to merge stages 43-45 and whether to re-rate that day. It is the last stage, so there
    is no next card.
    Done 2026-12-06: the Status entry "Stage 45" with the closing note; "What to expect"; BACKTEST.md section 45.

**Stages 46-54** (the method review of 2026-12-06, docs/reviews/REVIEW-2026-12-06.md, findings R1-R12 and S1-S6;
adopted 2026-12-06, your words: "write your entire end to end fix plan up in stages in plan.md, and add what model and
effort you would use for each stage ... each new stage is a card at the end of the previous stage with your suggested
model and effort shown in the option"). Your count, the same day: 10 Buy, 10 Hold and 10 Sell in each market.
Revised the same day after a second review of this plan that you shared (GPT Astra 6.2), each point checked against
the code and data before it was taken:
- Intrinsic value is the present value of the cash the business can pay out (stage 49). Multiples sit beside it,
  because they read prices. Stage 51 was to rank on it; since 2026-12-13 it is one part of the ranking (51 (i)).
- The 12-month target is a conditional base case. It moves toward intrinsic value only at a rate the evidence supports
  (49).
- The DCF reconciles profit to cash: today a slowdown releases capital whenever revenue slows (47).
- The market gap is traced, never forced closed (47).
- The alarm challenges the forecast and doesn't manufacture a Hold. The street's figure is shown, not a trigger (46).
- The latest released results are used before the filing (46).
- A one-off is investigated, not assumed (48).
- Buy ranks the strength of each case, with tests that fit the business type. A risk check from the Goal replaces the
  3-per-sector cap. Both reports carry one assessment (49, 51).
- Hold and Sell are given their meaning before any backtest (52).
- The pharma data check moves ahead of the stage 49 merge (48).
- An untouched sample is drawn before any result runs (47, 49).

How they run (as stages 32-45's "How they run" above, with these differences):
- **Branches.** Each card's worktree is cut from main. Stage 46's first step is `git merge --ff-only main` (main has
  this plan; nothing to do if the worktree already has it); every later stage's is `git merge --ff-only
  refs/heads/<the previous stage's branch>`, as its brief names it. It then checks that this part and the previous
  stage's Status entry are there, and stops and asks if they aren't. If main has moved, it merges main in and says so.
- **What to read:** AGENTS.md, this part, the stage's own entry, the findings it names in the review, and the PLAN.md
  sections it changes (find them by heading).
- **Data:** copy `data/` and `reports/` from the main checkout (`cp -Rc`) and work on the copy. The main checkout runs
  the daily build and the WeChat listener: never switch its branch or write into its `data/`, `reports/` or `logs/`.
  `.env` only where a step needs DeepSeek (rule 10). Requests are paced and stop at the first 403.
- **Method changes** follow rule 12. Each choice is written with its reason and source; a study that matters to a
  choice is read at the source first, and one read only as an abstract or a search result is marked so. Candidates are
  named before their results run. Novo Nordisk, Eli Lilly, NVIDIA, Zoetis and the names in S2-S4 are spot checks: no
  rule, weight or constant is set on them.
- **Remove what a change leaves unused:** code, constants, page text, and plan text that describes the old behaviour
  (moved word for word to docs/archive/ where it is history).
- **The end of a stage:** pytest passes; the stage review has run once on Sonnet (rule 8) and the session checks its
  own fixes instead of a second review; Status has an entry; the work is committed (rule 13's trailer); then a report
  of 10 lines or fewer: what changed, what WeChat shows now and what it will show later, and anything not done.
- **The next stage's card comes last, after the commit:** `start_session` with initiation `own_initiative`, the title
  "Stage N: <name> (<model>, <effort>)" (under 60 characters), `model` and `effort` from the table, `use_worktree` true,
  and a complete brief: this stage's branch to fast-forward to, the next stage's entry and findings, what done looks
  like, and this part, so each stage leaves the next one's card. You start it and can change the model or the effort.
  A stage never starts the next one itself. If a stage can't be done as written, it stops and asks (rule 11) and leaves
  no card. If it learns something a later stage needs, it edits that entry and says so.
- **Going live:** WeChat runs main. A merge point asks in its closing question; merging, pushing, sending to WeChat, a
  new dependency and a paid service each need your yes (rule 9).
  - Stage 46 changes what research reports say now: a merge point.
  - Stages 47-49b rebuild the research valuation and are merged together after 49b, so a half-rebuilt valuation never
    reaches you. Until then stage 46's alarm stands guard.
  - Stages 50-53 change the screening's names, cards and 预期 lines and are merged together after 53, which says what
    changes at once and what at the month's first report, and asks whether to re-rate that day.
  - Stage 54 is its own merge point.
- **Models:** Sonnet 5.5 (`claude-sonnet-5-5`) for specified fixes and plumbing. Opus 5.5 (`claude-opus-5-5`) at high
  for method work whose measurements are specified; at xhigh where a design choice carries into everything after it
  (47, 49, 51); at medium for the closing check, which reads results rather than designs them. Searches on Haiku,
  reviews on Sonnet (rule 8).

| Stage | Findings | Model, effort | Why | Merge |
|---|---|---|---|---|
| 46 Alarms, 暂定 on every path, the latest results, the research record | R8, R10, R11 | Sonnet 5.5, high | specified fixes; they change what goes out now | yes |
| 47 The DCF on the forecasts, profit to cash, one basis for the rate | R1, R2, R3 | Opus 5.5, xhigh | the root fault; every value and every later stage rests on it | no |
| 48 Multiples that know the outlook; the pharma data check | R4, R5, R6, R12 | Opus 5.5, high | method changes with their measurements specified | no |
| 49 Intrinsic value and the 12-month target; every large company rated | R7, R8, R9, S6 | Opus 5.5, xhigh | decides what a rating and a target mean; the appraisal both reports share; the untouched check | no (moved to 49b) |
| 49b The valuation's open faults; the clean out-of-sample test | R1, R3, R8 (stage 49's open) | Opus 5.5, high | measured fixes to the DCF's inputs and the base case; the final rule's untouched test | yes, with 47-49 |
| 49c Utilities' cash flows; the year against its industry; the moat without goodwill; lenders | stage 49b's open | Opus 5.5, high | measured fixes to the dividend model's cover, the main method, the year's check and types | yes |
| 49d One appraisal: the members' table reads every company by the report's rules and inputs | stage 51's check | Opus 5.5, xhigh | the lists and the reports stop disagreeing on the same company; stage 51 waits for it | yes |
| 50 The score's measures: sectors, balance sheets, cyclicals | R6, S3, S4 | Opus 5.5, high | measured fixes, one at a time, on the history | no |
| 51 Buy: 10 per market, two ways in; one ranking for the rating and the three lists (with 52) | S1, S2, S3, S5, S6 | Opus 5.5, xhigh | a new selection method; what you buy rests on it | no |
| 52 Hold and Sell: 10 each, each with its case | S5 | folded into 51 | 51's one ranking decides them | no |
| 53 Two faults in the values, the documents and the closing check (done 2026-12-14) | all | Opus 5.5, high | two valuation fixes measured on every member, then the results read for sense against filings and news | yes, with 50-52 |
| 54 Pharma: drug franchises and the pipeline | R12 | Opus 5.5, high | an industry model on the sources stage 48 found | yes |

46. **Alarms, 暂定 on every path, the latest results, the research record** (R8, R10, R11).
    (a) **The alarm** (your words: a target that doubles or halves the price in a year should trigger the alarm). It
    fires when a research report's 12-month target is at least twice or at most half the price. It challenges the
    forecast; it doesn't manufacture a Hold. It applies to every rating, Holds included.
    - **The decomposition,** on page 1, in the text and in the log: how much of the move comes from the business and how
      much from the multiple, by type.
      - Profitable operating companies: next year's consensus EPS against the trailing EPS, the dividend, and the P/E
        on next year's consensus now and at the target (Novo: 12× now, 29× at the target).
      - Banks and insurers: book value's growth (the trailing ROE less the payout) and the P/B now and at the target.
      - Loss-makers: consensus revenue growth and EV/sales now and at the target.
      - In every case, which methods carry the gap.
    - **The base case:** today's multiple of the trailing driver applied to the driver a year on, plus the dividend. The
      driver is the trailing P/E applied to the next 12 months' consensus EPS (since stage 49c's second amendment:
      today's forward P/E on the next 12 months a year on; "12-month target" above); P/B applied to book value a year on;
      EV/sales applied to the next 12 months' revenue. The rating and its target follow the base case, with confidence
      低. The full target becomes the bull case (the bear case if it is down), with its decomposition.
    - **What survives:** a 买入 or 卖出 that the forecast itself carries stays; one that rests only on a change in the
      multiple doesn't, for 12 months. If the base case is itself twice or half the price, it stands with the alarm
      named: then the forecast is extreme, not the multiple. A company with no such driver (an asset holder valued on
      its assets) is held at 持有 with the reason, and its target goes to the bull or bear case.
    - **The street's consensus** (signals.MIN_ANALYSTS or more analysts) is shown beside ours on every report, with the
      decomposition, and triggers nothing. The street can be slow to see an impairment (the second review), and a
      threshold on it would be my rule, not yours.
    - **Written beside the rule:** the thresholds, and how often the 400 largest moved that much in 12 months in each
      market's history frames (US 2.2% up and 1.8% down, CN 4.6% and 2.9%, HK 4.6% and 4.7%).
    - Stage 49 decides whether the base case stays as the target's rule.
    (b) **暂定 on every path:** judge.release runs before the rating branches (today rating.py:539 and :556 return
    before :593), so a no-target 持有 and a one-family 持有 carry it too.
    (c) **The latest results** (the second review's).
    - **When:** a company has released results after its last filed statements (8-K item 2.02, 業績公佈, 业绩快报), and a
      source the build already reads has the released quarter. Yahoo's quarterly series (sources.trailing) and
      Eastmoney's 快报 for CN are those sources. The check case is NVIDIA's quarter to 2026-10, revenue $115.8bn in its
      release.
    - **What it changes:** the trailing revenue, operating profit, net profit and EPS take the released figures, with
      their date. The balance sheet and cash flows keep the filed period and its date. Page 1 names which figures come
      from the release, and which cash flows the missing filing leaves in doubt. 暂定 stays until the filing.
    - **No such source:** if no source already read has the released quarter, write that and stop there. No parsing of
      press releases' HTML (rule 11).
    (d) **Late filings:** an NT 10-Q or NT 10-K (US), HK's announcement that results will be delayed, and CN's notice
    that a periodic report can't be disclosed on time, from the filing's type or title (events.py), not its text. Until
    the report is filed: no 买入, confidence 低, and page 1 says why. Read the evidence on late filers at the source
    first (e.g. Alford, Jones and Zmijewski 1994) and write it beside the rule.
    (e) **The research record** (track.py, data/research/log.csv): each logged report is scored at 3, 6 and 12 months:
    the price against the target and against an unchanged price (the simple benchmark), each against the market's
    fund; and the consensus year's revenue and EPS against the reported figures once they are filed. `track` prints it;
    the report's back page says how many have matured and that nothing is proven until enough have.
    Not changed: any valuation method, the lists.
    Done when:
    - Tests on saved cases:
      - NVO trips the alarm, with its decomposition, its base case and its rating from the base case.
      - A 卖出 that falling forecasts carry stays 卖出.
      - NVIDIA's report of 2026-12-06 is 暂定, with the late filing named and its released quarter used where a source
        has it.
      - A one-family case is 暂定.
      - The record's scoring works on a saved log.
    - NVO, LLY and NVDA rebuilt in the worktree, with page 1 read.
    - The closing steps; the merge question; stage 47's card.
    Done 2026-12-06: the Status entry "Stage 46". (a) judge.alarm, judge.follow, rating.build; (b) judge.release at the
    top of rating.build; (c) facts.latest_results (US only; CN's 业绩快报 isn't read by the build and HK has no overlay:
    stopped there as written); (d) events.is_late, events.is_report, judge.late; (e) record.py (3, 6 and 12 months, the
    forecast year, back_page). Tests: tests/test_stage46.py and the one-family case of test_research_rates.py. Rebuilt
    here: NVO (持有 from the base case 36.42, was 买入 at 99.45), NVDA (暂定, the late filing and the released quarter
    named on page 1), LLY (no change: no target, no release).

47. **The DCF on the forecasts, profit to cash, one basis for the rate** (R1, R2, R3).
    First, before any of this stage's results run: **the untouched sample** (the second review's).
    - The held-out and fresh companies of stages 42 and 42b have since informed these designs. Rerunning them checks
      that the known faults are fixed; it isn't independent evidence.
    - So draw a new sample of companies no stage has looked at, by the rules of `backtest.fresh draw` with a new seed.
      Write the seed and the members in BACKTEST.md, and don't open their results until stage 49's check.
    (a) **Every forecast year:** build the forecast by fiscal year from every year the consensus has (CN Eastmoney's
    three; US and HK Yahoo's two, and Nasdaq's where it reaches further; look for a free long-term growth estimate and
    verify it before using it), then turn fiscal years into the 12-month windows by their months, so a second fiscal
    year is never dropped because it covers only part of a window. Stage 23's rules (the margin from the EPS and revenue
    forecasts, the trailing bridge) stay.
    (b) **After the forecasts:** growth fades from the last forecast year's growth to the stable rate by year 10
    (Damodaran's three stages; read the fade's shape at the source). Stage 38's comparable paths stop setting the path.
    Their limits (the fastest growth any company that large achieved, the largest share of world output) still cap it,
    and their spread sets the bear and bull paths. Measure on stage 38's data how the fade compares with what companies
    did after the years a forecast could have covered, and write it.
    (c) **Margins:** from the forecast margin towards a target the history supports. Measure first, on the history
    tables (stages 14, 26 and 37's data): for companies whose margin rose well above their 8-year median while revenue
    grew, where was it 3, 5 and 10 years later? Choose the target and the speed from that, with Damodaran's and
    Mauboussin's ("Measuring the Moat") rules read at the source: the own 8-year median only where the history says
    margins went back to it.
    (d) **From profit to cash** (the second review's).
    - **The fault:** today's reinvestment is next year's revenue change over the sales-to-capital ratio (dcf.py
      `fcff`). So a slowdown releases capital at once, even while plants are being built or a pipeline is being
      bought. Extending the forecasts makes that worse.
    - **The reconciliation:** for every company where investment moves the value, reconcile forecast operating profit
      to the cash a shareholder can receive per share. It covers:
      - capital spending against depreciation;
      - working capital;
      - acquisitions and purchased research where they recur;
      - share-based pay and dilution;
      - R&D already expensed, which isn't counted twice.
    - **The check case:** Lilly, with $8.44bn of property and equipment and $7.55bn of acquired in-process R&D in nine
      months (the second review's figures from its 10-Q to 2026-09-30: read the filing). The page must say how
      capacity and the pipeline enter the forecast.
    - **The rule for slowdowns:** a slowdown releases capital only as far as the company's own history shows it did.
    - Read Damodaran's and Koller's reinvestment rules at the source. The bench shows whose value moves, and why.
    (e) **One basis for the rate:** the cash flows now follow the analysts' forecasts, as the implied premium assumes.
    - **The check:** each market's members, value-weighted, absolute value against price (market.py).
    - **The gap is a fault to trace, not a ratio to divide by.** Trace it one change at a time: forecast years, fade,
      margins, reinvestment, the rate, and for HK the rate of China-based companies and the currency.
    - **Never force it closed:** the rate is never solved from prices, and the cash flows are never tuned to close the
      gap. An implied premium reconciles one index with one set of cash-flow assumptions; a different set of companies
      valued on their own can sum to a different price (the second review).
    - **The market ratio leaves** the value, the ranges, the target and what the price needs (which then solves on the
      price a buyer pays). It leaves whether or not the gap is explained.
    - **Any gap left** is written in BACKTEST.md. Page 1 shows it as the market's own value over price beside the
      company's. The outside check is Morningstar's published price over fair value for its coverage (read it at the
      source).
    (f) **The bench:**
    - values before and after for the development companies, by market, type, size and growth;
    - the discounted method's group errors measured again (backtest/combine.py `spreads`) for stage 49;
    - spot checks (NVO, LLY, NVDA, ZTS, AMZN, TSMC), with their paths, margins and reinvestment shown.
    Not changed: the multiples, the combination and the rating table (stages 48-49), the lists.
    Done when:
    - The untouched sample is drawn and written, unopened.
    - `research CODE --value` prints every forecast year used, the fade, and the profit-to-cash reconciliation.
    - Tests for the window split, the fade, the margin rule, the reinvestment rule and the reverse DCF on the real
      price.
    - This plan's "Forecast" and "Valuation and target price" are rewritten for what changed, with the measurements.
    - BACKTEST.md has the numbers.
    - The closing steps; stage 48's card.
    Done 2026-12-07: the Status entry "Stage 47". (a) forecasts.consensus_years, profit_years (a year only the EPS
    forecast reaches: revenue on the fade, no faster than the profit; measured by `backtest.forecast split`), facts'
    estimate counts; (b) value.growth_path, value.capped, comparables.filled (the paths centred on the company's);
    (c) fade.HELD; (d) value.released, dcf.fcff's floor, rating.forecast_lines, compare.cash_notes; (e) the ratio out
    of rating.build (market_view on every path), compare.views, words; (f) backtest/forecast.py, combine.py
    (stage47_errors, stage47_spreads), bench.py (estimates on frozen sheets; the main method's value as absolute).
    Tests: test_research_valuation (window split, fade, EPS-only years, limits), test_research_margin (the plateau),
    test_research_paths (centring), test_research_rates (the market view, what the price needs on the price),
    test_research_growth. BACKTEST.md section 47 has the numbers, the seed and the untouched sample's members.

48. **Multiples that know the outlook; the pharma data check** (R4, R5, R6, R12).
    (a) **The own P/E and P/B** priced the growth the company had then. Measure, where dated forecasts exist (CN
    brokers' archive; the US and HK only from the 2026 snapshots: say what can't be tested), whether their error is
    explained by the gap between the forecast's growth and the growth over their window, beside stage 42b's fifths.
    Decide from it: count them only where the forecast resembles the window, or show them as context and count them
    nowhere (my recommendation if the measurement finds no link: their 12-month link didn't hold out anywhere,
    BACKTEST.md section 41).
    (b) **One-offs, investigated, not assumed** (the second review's).
    - **The trigger:** the trailing revenue or profit runs above the full-year forecast by more than the forecasts' own
      spread (Novo: DKK 333.7bn trailing, 311bn forecast). This starts an investigation; it doesn't substitute a
      figure.
    - **Why the gap alone isn't enough:** it can't tell a one-off (Novo's DKK 26.8bn rebate reversal) from
      deterioration, seasonality or currency.
    - **What code reads:** what the filings tag.
      - Unusual items in the filed statements: restructuring, impairments, provisions released, gains on sale.
      - CN's 非经常性损益, reported by rule.
      - The currency of the forecast against the report.
      - The quarters' pattern.
    - **What happens:** where an item is found, the trailing figure is restated without it, and page 1 names it. Where
      none is found, the gap is shown and the trailing multiples carry it in their uncertainty.
    - Check how often each case fires on the bench, and what it catches.
    (c) **Type from forecast and past growth:** the fast-grower, ordinary and cyclical tests read the consensus's next
    two years' revenue growth (at least MIN_ANALYSTS) beside the past three years, so a company whose growth has turned
    isn't typed by its past. The rule is written with its reason; the bench shows who changes type.
    (d) **Peers by industry:** the closest companies and the regression take Damodaran's industry first, then his
    sector (already read for every company), not Nasdaq's labels: tobacco is never a drug maker's peer. The groups'
    errors are measured again (relative.ERRORS, combine.SPREADS) for stage 49.
    (e) **The pharma data check** (moved here from stage 54, so stage 49 knows what Novo's and Lilly's values can rest
    on; the second review's).
    - **What to check, in each market:**
      - product sales by drug: US filers' XBRL product members; 20-F and annual reports for foreign filers; CN 主营构成;
        HK;
      - realized price and volume, where disclosed;
      - exclusivity and patent expiry: FDA's Orange Book and Purple Book, free;
      - the pipeline by phase and its milestones: ClinicalTrials.gov's API;
      - success rates by phase and area: published, Wong, Siah and Lo 2019 and BIO's reports.
    - **What to write:** what is free and reliable in each market. No model is built here. The findings decide what
      stage 54 builds, and what stage 49 says about drug makers.
    - If nothing usable is free, write that; stage 54 then asks before building.
    Done when:
    - The measurements and decisions are in this plan, with their reasons.
    - BACKTEST.md; tests for each rule.
    - The bench before and after, with the companies that change and why.
    - The data check's findings are written.
    - The closing steps; stage 49's card.
    Done 2026-12-07: the Status entry "Stage 48". (a) the own P/E counts in CN by its outlook's gap (combine.GAP_CUTS,
    outlook, gap_fifth; rating.own_outlook), the US's and HK's and every own P/B are context (combine.CONTEXT); (b)
    research/oneoff.py, us.UNUSUAL, compare.one_off_line; (c) value.forecast_growth, typing_growth in kind_of and
    cycle_share; (d) relative.level, place, first_industry, the closest by his industry; (e) "Data sources", "Drug
    makers", and Lilly's capex tag (fetch/sec.py). Measurements: backtest/outlook.py; BACKTEST.md section 48; tests:
    tests/test_stage48.py, test_research_combine.py, test_research_relative.py.

49. **Intrinsic value and the 12-month target; every large company rated** (R7, R8, R9, S6).
    - **First (stage 47's note):** combine.SPREADS still holds stages 41-42b's errors for the discounted method,
      measured on values divided by the market ratio, which stage 47 removed. Stage 47 measured them again without it
      (data/backtest/bench/stage47_errors.csv.gz and stage47_spreads.md; BACKTEST.md section 47): whatever of the
      combination stays takes those. Also stage 47's: which riskless rate a CNY reporter priced in Hong Kong takes
      (its cash flows' currency's, as now, or the HKD rate its buyers hold: China-based non-financials 1.73 of their
      price against 1.11; BACKTEST.md section 47 (e)), measured against outcomes before it is chosen.
    - **Stage 48's note:** the errors measured again with Damodaran's industries, not installed (rule: stage 49 sets
      the combination's errors): the regression's (data/backtest/bench/stage48_groups.md, stage48_regression_errors.csv.gz)
      and the closest companies' and discounted method's (stage48_errors.csv.gz, stage48_spreads.md; that file's pe_own
      rows are stage 42b's window fifths measured again, superseded: the own P/E's CN constants by its outlook's gap are
      installed). Now that the own P/B counts nowhere, banks', insurers', brokers' and holdings' targets rest on the
      excess-return model alone (C and JPM moved from 卖出 to 持有 on the bench). Novo Nordisk on its live sheet: a full
      target of 83 against 41.23 (2.0x: the alarm makes it 持有 on the base case, 36.4), 60% on its closest drug
      makers' forward P/E (Amgen, Vertex, Regeneron, AbbVie ...), whose consensus grows while Novo's falls (-6% a
      year): what (a) below decides
      (multiples beside the appraisal, not averaged in); a spot check, not a rule. What drug makers' pages can say from
      free data: "Data sources", "Drug makers" (a franchise's share of sales; US expiry years). One-offs Hong Kong's
      sheets can't explain (no tagged source) and untagged tax benefits (Zoom) stay in the trailing methods' range.
    (a) **Intrinsic value, independent of prices** (the second review's).
    - **What it is:** the present value of the cash the business can pay out per share, by its type's method:
      - operating companies: stage 47's DCF;
      - banks and insurers: book equity plus the value of returns above the cost of equity, the sustainable ones only;
      - asset holders: their assets;
      - the rest by the type rules in "Valuation and target price".
    - **The multiples** (the own P/E and P/B, the peers', the regression) read prices. They are shown beside the
      appraisal and are not averaged into it.
    - **A large disagreement** between the two names the assumption in dispute on page 1: how long growth lasts, the
      normal margin, reinvestment, credit losses, or the multiple investors pay.
    - **What goes:** weights set by how close a method lands to prices. They reward matching the market, not knowing
      when it is wrong.
    - **The model** is Morningstar's fair value (a DCF; read its method at the source).
    (b) **The 12-month target, a conditional base case** (the second review's).
    - **What it is:** next year's driver (stage 46's by type: EPS, book value, revenue) at the multiple a buyer would
      pay at that date, plus the dividend. The page decomposes it into the business's change and the multiple's.
    - **The multiple moves** from today's toward the one the intrinsic value implies only at a rate the evidence
      supports. Read at the source: Frankel and Lee 1998; Lee, Myers and Swaminathan 1999; Morningstar's studies of its
      fair values; Bradshaw, Brown and Huang 2013, on how often 12-month targets are met. Reproduce that rate on our
      panel where its inputs can be rebuilt.
    - **If the evidence is inconclusive,** the multiple stays at today's, and the page says so. The intrinsic value's
      gap is then shown as the long-run case, with what could bring it about: the filings' events, as words. No
      universal fraction without evidence: the old one-third was such a fraction.
    - Whether stage 46's base case stays as this rule is decided here.
    - **Stage 41's point** (REVIEW-2026-11-29, D4 and V8: two numbers read as two valuations) is answered on the page:
      they are named 内在价值 and 12 个月目标价, each with one line on what it means.
    (c) **The rating:** decide which number it reads, and write why, under two constraints:
    - the horizon is the year the names are held (AGENTS.md Goal);
    - stage 51's Buy cases read the same appraisal, so a name on the Buy list is rated 买入 when opened as a research
      report.
    - Morningstar's table belongs to a long-run fair value. Where the rating reads the 12-month target, its bands come
      from the target's own uncertainty.
    - The blocks stay as now: quality screen, checklist veto, uncovered dividend, stage 46's late filing.
    - Stage 46's alarm, now on the new target: decide what of it stays, and say why.
    (d) **Confidence** from what makes a forecast visible, each item named on page 1:
    - the number of analysts and how far their forecasts spread;
    - the years of history;
    - the range's width;
    - whether the appraisal and the multiples agree.
    Methods that read the same prices don't count twice as agreement.
    (e) **Every company with a trustworthy price, revenue and a forecast is rated.** LLY, NVDA, AMZN and TSMC are the
    spot checks.
    - A method whose group error failed its limits widens the uncertainty level instead of switching off.
    - 不评级 stays only for the reasons stage 42b kept: no trustworthy price, a non-standard audit opinion or a hard red
      flag, no revenue, no method computed, missing data.
    - Remove the code the size-group switch leaves unused.
    (f) **The appraisal the daily build keeps** (the second review's).
    - **Today:** market.py values every member with the research code but keeps only one discounted method's value over
      price.
    - **The change:** it keeps what stage 51 needs: the intrinsic value, its range and bear value, the base-case target
      and the type. That covers every member, or the shortlist the build values in full, whichever fits the 06:30
      run's time (measure it).
    - **The test:** the same code, the same inputs and the same day give the same numbers in a list card and in a
      research report.
    (g) **Measured again,** in this order:
    - the remaining constants (the uncertainty ranges, the families' roles) on the development bench, with stages
      47-48's methods;
    - the check, run once on stage 47's untouched sample, with stage 42b (d)'s tables;
    - the earlier held-out and fresh companies rerun, labelled as a check that the known faults are fixed.
    A fault the check finds is fixed here, and the check isn't rerun to look better (rule 12). Stage 46's research
    record tracks the dated forecasts as they mature.
    (h) **The screening comparison:** the report explains a gap of a rating or more from the screening's view of the
    company (compare.py), with what each side reads.
    (i) **Drug makers:** stage 48's data check says what Novo's and Lilly's values can rest on. Until stage 54, page 1
    says what the general model can't see: volume against price, exclusivity, the pipeline.
    Done when:
    - This plan's "Valuation and target price" and "Rating" are rewritten for what changed.
    - BACKTEST.md.
    - Tests for the intrinsic value by type, the target, the rating, the confidence, a large company's rating, and a
      list card matching its research report.
    - NVO, LLY, NVDA, ZTS and one company per type and market rebuilt, with page 1 read. Each says what cash the holder
      can receive, what the current price assumes, and what would prove the case wrong (the second review's test).
    - The closing steps; the question to merge stages 47-49 into main; stage 50's card.
    Done 2026-12-07: the Status entry "Stage 49"; "Valuation and target price" and "Rating" rewritten (the text they
    replaced: docs/archive/METHOD-BEFORE-49.md). (a) rating.appraise, disputed, compare.appraisal; (b) judge.base and
    base_line, backtest/converge.py (M1); (c) rating.build on market.worth's centre, judge.follow, the year's check
    (state "year", compare.rating_why, words.py's state words); (d) rating.build's
    four items, compare.confidence_line; (e) combine.group, failed, IV_ERRORS, loss_share (the combination, its
    constants and judge.view, gap and alarm removed); (f) market.values; (g) backtest/combine.py `relative`,
    backtest/fresh.py `--seed 47`, backtest/heldout.py; (h) compare.screening's drivers; (i) value.drug_maker,
    compare.drug_line; page 1: compare.cash_line, assumes_line, wrong_line. BACKTEST.md section 49; tests:
    tests/test_stage49.py (tests/test_research_combine.py removed with the combination).

49b. **The valuation's open faults; the clean out-of-sample test** (inserted 2026-12-08 between 49 and 50; stage 49's
    "Open", BACKTEST.md section 49). Stages 47-49b are merged together after this stage: its merge point. Rule 12
    throughout: the source read first, candidates named before results run, one change at a time, no company tuned.
    (a) **Near-zero DCFs at indebted acquirers and utilities** (Smucker 0.24 against 126.86, Global Payments, Zimmer
    Biomet, CNH, Dominion, 600029): their own 5-year sales to capital carries acquired goodwill (Smucker 0.64 after
    Hostess; Global Payments 0.22), so modelled organic growth earns less than its cost. Separate organic reinvestment
    from acquisitions, as Damodaran measures the return on new investment without acquisition goodwill where growth is
    organic (his rule read at the source); give utilities' regulated returns the treatment their type rule needs. The
    bench shows whose value moves, and why.
    (b) **ADRs Damodaran lists only at home** (Novo Nordisk) take the total market's industry inputs: an ADR-to-home
    ticker map from a free source already read (or one verified) gives them their own industry.
    (c) **The consensus's optimism in the 12-month base case** (bench medians of base case over price: CN 1.31, HK
    1.26, US 1.08; the year's check holds 卖出 far more often than 买入). Measure each market's consensus EPS growth
    bias where dated forecasts and later actuals exist (CN's broker archive; stage 46's record where matured; published
    studies for the US and HK, read at the source, e.g. Easton and Sommers 2007). Then choose, with the reason, between
    correcting the base case's growth by the measured bias and reading the year against its group's base case.
    (d) **The dispersion measured again** after (a)-(c) (stage 49: half the companies at twice or half their group's
    level, in and out of sample), and whether the appraisal is precise enough for stage 51 to rank Buys on: its spread
    against how far such companies' prices move in a year. If not, entry 51 says so and what stage 51 must do.
    (e) **The clean out-of-sample test,** run once at the end on the final code: the US half of stage 47's untouched
    sample (seed 47), never valued (SEC_USER_AGENT read from the environment only, rule 10), reported in BACKTEST.md
    beside the bench on the same code. A fault it shows is fixed and labelled; the test isn't rerun to look better.
    Done when: each fix in this plan and BACKTEST.md with its measurement and reason; tests for each rule; pytest
    passes; NVO, LLY, NVDA, ZTS, Smucker, Dominion and one CN and one HK company rebuilt, page 1 read, no 内在价值 near
    zero without a stated, real cause; the closing steps; the question to merge stages 47-49b into main; stage 50's
    card.
    Done 2026-12-08 (Status "Stage 49b"; BACKTEST.md section 49b).

49c. **Utilities' cash flows; the year against its industry; the moat without goodwill; lenders** (inserted
    2026-12-09 between 49b and 50; stage 49b's "Open"). Rule 12 throughout: the source read first, candidates named
    before results run, one change at a time, no company tuned. Stage 50 runs at the same time and owns signals.py,
    score.py and the score's backtests: this stage stays out of them.
    (a) **US regulated utilities valued near zero** (fresh 42b: Southern 0.00 against 95.89, Edison 0.00 against
    63.53, PSEG 19.94 against 76.56, Con Edison 37.49 against 119.38; bench Dominion 10.59 against 67.94; CN 600642
    and 600098 low): find whether new capital funded by debt and new shares at the regulated structure is counted as
    cash lost; read Damodaran on regulated utilities and the evidence on utility betas against Levi-Welch 2017 and
    stage 39's beta of 1; fix by type rule, and say which US, CN and HK utilities move and why.
    (b) **PSEG and Con Edison rated 卖出 beside base cases of +15% and +9% and a 3% dividend:** decide, with the
    reason and before running, which group the year's check reads, and whether a 卖出 may stand where the value
    itself is under half the price (the alarm read the value against its group).
    (c) **The moat's return series without acquired goodwill** (49b's DCF rule); whose moat reading changes.
    (d) **Farmer Mac typed as an operating company** (a 313% margin): the type rule for lenders. CLP's risk paragraph
    repeating a fact phrase inside DeepSeek's sentence (words.py).
    Measured on the bench, the held-out and the fresh 42b sets before and after (the untouched sample is spent); page
    1 read for SO, ED, PEG, D, DUK, 600642, 00002, AGM and NVO, LLY, NVDA. Done when: this entry, BACKTEST.md section
    49c, the tests pass, the stage review run and its findings checked; the question to merge into main.
    Done 2026-12-09 (Status "Stage 49c"; BACKTEST.md section 49c). Amended the same day, after the merge: (b)'s
    alarm on the value itself at 2x or 1/2 of the price is removed. The brief read the "2x or 1/2 is an alarm" rule
    as covering the long-term value; it was said of the 12-month estimate (Novo's doubled target), which stage 46's
    base-case alarm covers. Widened, it fired on 101 of the bench's 160 (from 72) and 40 of the fresh set's 60 (from
    29), and no longer picked out an estimate that looks wrong. Back: McDonald's, Danaher, GE Vernova and the fresh
    set's Con Edison 卖出, New China Life (01336) 买入, each with its year's check agreeing (BACKTEST.md 49c,
    "Amendment").
    Second amendment (2026-12-10): the members' 12-month base cases, which set the industry and group years, mixed
    bases. A member's consensus (the snapshot's) has no reported quarters, so judge.base took its reported profit
    per share against an adjusted forecast: Danaher's GAAP 6.16 against its consensus's 8.59 for this year read +50%
    where the consensus says +8%, Waters +1,536%, Yum -48%; its industry's year +44.9%. Every US and HK member with an
    earnings base case took that fallback (699 and 289), and 11 US and 62 HK research sheets of the bench's; CN's are
    on reported profit, Eastmoney's own basis. Two changes, each measured alone: (B) reported profit is never set
    against a forecast on another basis; without a trailing figure on the consensus's, the consensus's own step from
    this fiscal year to the next, else no base case (the US members' year +20.8% -> +15.3%, Danaher's industry +44.9%
    -> +10.4%); (F) what remained above +100% (13 US, 10 HK, 116 CN) grew from a depressed year at today's P/E on it
    (Merck's FY2026 consensus with its acquired-research charge: +220%; CN's trailing year with last year's
    fourth-quarter write-downs the forecasts leave out), so the base case holds today's forward P/E on the next 12
    months a year on: US above +100% 13 -> 2, CN 116 -> 6, CN's median +37.4% -> +19.8% (value-weighted +17.7% ->
    +14.6%: the consensus's own optimism and small companies' growth, not a fault); Hong Kong's Yahoo consensus has two
    years, so its 10 stay, each under the base-case alarm. BACKTEST.md 49c, "Second amendment".

49d. **One appraisal: the members' table reads every company by the report's rules and inputs** (inserted 2026-12-12
    between 49c and 50; written before any run. Stage 51 waits for it). Rule 12 throughout: the cause before a change, one
    change at a time, candidates named before runs. Opus 5.5 xhigh.
    **The fault** (stage 51's check, its branch claude/musing-carson-2f8c4f). Every Buy finalist whose research report
    was built is 买入 in the members' table and 持有 in its report: HK 0 of 6 and CN 0 of 7 agree, so today's Buy lists
    would be empty. 6 of the 13 are typed differently (中国飞鹤 "ordinary" at price over value 0.59 in the table, "income"
    at 2.25 in its report), 6 sit one uncertainty level lower in the table, and 中银香港's base case is +16.9% against
    +9.1%. 49 (f) and 51 (d) ask for one appraisal both reports share, so this is a fault, not a choice. Every stock's
    value is also read against the centre of these members' values: where the members' light sheets read higher than full
    ones, each report comes out expensive against its own market.
    **Where the two can differ, read in the code** (market.member and value_member against facts.build and rating.build),
    to be confirmed by putting the report's input into the member's sheet one at a time:
    1. Accounts: a CN or HK member (and a US one without SEC statements) has margins taken back from net profit, capital
       as one share of total assets on Yahoo's one balance sheet, no goodwill, no stakes valued apart, and no free cash
       flow, dividends or share counts by year, so the income type, the normal year, the moat and the sales to capital
       read other figures.
    2. The consensus: no analysts' range (one scenario less, a narrower range), no dated brokers (CN), no reported
       quarters (the basis of the EPS and what is left of the fiscal year).
    3. The level: the report widens it for an M-score and earnings signals the table can't compute.
    4. One-off years (oneoff.restate) are restated in the report only.
    5. The base case: the member's valuation has no dividend yield, so a bank's payout reads 0 and its book grows at its
       whole return on equity (the likely cause of 中银香港's +16.9%, not its consensus); no enterprise value, so no
       loss-maker has a base case.
    6. An A+H issuer's other line (its type, its longer record, its A line's consensus and dividends) is report-only.
    7. US: rate regulation (ASC 980), write-downs and gains in the trailing year, a released quarter, 20-F filers'
       trailing figures.
    8. The second source: a figure over 5% off Yahoo's is left out of the report's sheet and stays in the table's.
    9. Damodaran's industry through the issuer's other line or similar companies, report-only.
    10. The error group (size rank and loss share) is counted in two places.
    **Confirmed** (one input group at a time, stage 51's 13 finalists, its saved sheets, no request): with all the report's
    inputs in the member's sheet, its type, method, value, range, level and base case equal the report's on 13 of 13, so
    the cause is the inputs alone: the years' accounts (飞鹤's, 丽珠's and 南山铝业's type; 春风动力's and 传音's value),
    the consensus (比亚迪, 中国重汽 and 纽威 read as fast growers without the analysts' count; the missing range scenario),
    the dividend yield (中银香港 16.7% -> 9.8%, 兴业 14.3% -> 11.6%), the M-score and earnings signals (the level).
    **Candidates and their cost** (counted on the sample's report builds):
    - A: the report's whole download for every member every day: 20-35 requests and 30-75 seconds a company, over 20
      hours a day. Out.
    - C: the full appraisal on a shortlist. Out: the centres would still come from light sheets, so a full value would
      be read against light ones, and the light sheet errs both ways (飞鹤 0.54 against 2.20), so no pre-screen is safe.
    - B, chosen: one composer on kept inputs. Only what the valuation reads is kept (8-11 requests a company), refreshed
      per filing or weekly: about 20 minutes a day for the three markets. (Measured: 40-45 minutes, below.)
    **The design:**
    1. facts.inputs downloads what the valuation reads (statements, second source, dividends and splits, the US filing
       facts, the consensus, Yahoo's estimates) into the company's research folder; facts.gather adds what only the
       report's pages read (bars, flows, segments, filings). The report's downloads and rules don't change.
    2. facts.build with a snapshot row composes a member's sheet from that folder, with no request, at the day's
       screening price. The light sheet (market.member and the tables behind it) is deleted.
    3. One function (judge.verdict) turns a value, its range, its base case and its checks into the rating; rating.build
       and the members' table both call it. The table gains the checks and the rating; no column is renamed.
    4. The refresh runs in the daily build after the report is written, so the morning report isn't later: members
       without inputs first, then those with a newer report than their folder, then the oldest (statements and the second
       source monthly unless a report was filed; the rest weekly).
       **Changed 2026-12-13, before the merge:** the daily build starts it as a process of its own (keep.start, as the
       listener starts the review), one at a time, and it stops at midnight. Inside the build, a Mac asleep during the
       first 8 hours would have kept the morning's launchd job open into the next day, and launchd starts no second one:
       that day's report would have been missed. Hong Kong goes before the US, whose table reads Hong Kong's for the
       ADRs priced there, and each market is valued again after its refresh, so a report filed the day before is in the
       table the same day, not the next.
    **What it touches, settled before the code:**
    - The first run has about 2,000 companies to fetch (about 3.5 hours by the estimate, 8 measured one market after another: once, after that morning's report). Until nine
      in ten members have inputs, the last saved table stands.
    - A refused source: the kept inputs stand whatever their age; the refresh stops asking that source (yahoo.check).
      Yahoo gets about 520 more requests a day on about 3,200 (measured: 2.0-2.8 a company, about 690).
    - An A+H issuer's other line outside the members is kept too.
    - The frozen test sets hold members' light data only, so the light sheet moves to backtest/ for them. Their companies'
      own sheets are full, so no absolute value moves; what moves is the centre. It is measured by moving each frozen
      centre by today's change in its group, and on the live sample's reports before and after.
    - WeChat waits for none of it (checked in code and timed, 2026-12-12): the refresh starts at the end of `run`, after the
      report is written, and its lock is its own (as the listener's, the review's and the research queue's are). The
      keyword reply's text was ready in 1.0 s and its PDF in 2.0 s, with three refreshes running (no DeepSeek key here:
      its review adds at most `review.budget`, 20 s). Each table is written under the process's own temporary name and
      renamed into place, the members' table too: 13,138 writes by two processes, 70 of them killed, and 52,383 reads
      beside them, all whole. A research report asked for while the refresh was on the same company came out; with the
      refresh then killed, every kept table read whole and the last members' table stood. Faults fixed on the way: the
      members' table was written in place, two processes shared one temporary name (fetch.write), and the reply's
      disk-size count failed if a temporary file went while it counted (cleanup.size_of).
    - A US line's share count (2026-12-13, found by building the sample's reports from their own downloads). Two faults:
      the refresh asked for the statements without the line's quote, which tells a multi-class company's share class
      (us.with_classes), so Visa, Berkshire and eight others had no count; and for a line that isn't one ordinary share
      (an ADR, a class) the report took the count from Tencent's market value and the table from the screening's. The
      screening's, checked against SEC's counts (crosscheck.us_shares), is closer to the true depositary ratios on 35
      ADRs: a median 0.1% off against 0.7%, with Toyota, Eni and Diageo about 10% off in Tencent's. Both read it now.
    - Hong Kong's statements, downloaded twice, differed by a line or two (2026-12-13): the pages were sorted by date alone,
      so a page's edge repeated some of a date's lines and lost as many (1-2% of a balance sheet's, in every HK report
      until now). Sorted by date and item, none is lost (four companies, twice each).
    - An ADR of a Chinese company is priced in Hong Kong: its report reads its size group there, the table had its US one
      (NetEase: 51-200 against 1-50; ten companies). The table's `place` column is the report's (market.place).
    - A company whose download fails is asked again the next day, after the others; five failures in a row stop the day's
      refresh (the source refuses us, not the company), and those that failed last time come last so they can't cause it.
      (The review found the five that stop a refresh weren't recorded as failed, so they would have come first, and
      stopped it, every day. They are recorded now.)
    - A forecast in a currency without an exchange rate (YPF's revenue in pesos) became "not a number" and so did its
      value: 卖出 in its report, no rating in the table (2026-12-13, found by running the report's rating code on every
      member). Such a forecast isn't read now (forecasts.revenue_years), and a method that gives no number is no method.
    - Still report-only: a report announced late and results out since the last refresh (the filings list is read per
      report). Named where it happens.
    - Stage 51's branch adds its moat columns in market.value_member and market.values: both keep their names and shape.
    **Measured.** The sample, fixed now: stage 51's 13 finalists, its US candidates, and 30 members per market drawn at
    random from the latest snapshot (seed 49). Agreement on type, main method, level, value over price, base case and
    rating, before and after; the members' 买入 counts before and after; if research ratings change (the centres will
    move), the bench, the held-out set and the fresh 42b set again, every moved rating listed with its reason.
    **Kept:** the table's columns (stage 51 added its moat columns on its branch), only added to.
    Done when: agreement is measured and no difference is left unexplained except the quality screen; this entry, its
    status line and BACKTEST.md section 49d; the tests pass; the stage review run and its findings checked; committed
    (`Release: minor`); the question to merge into main.
    **Done 2026-12-13.** The table and the report give the same rating, type and level on all 121 companies of the sample
    (the finalists were 13 of 31 on the rating, the random names 76 of 90), each report built from its own download; and
    the report's rating code run on every one of the 1,971 members gives the table's rating on all. On the final code, a
    fresh draw of 30 other members a market (seed 50) agrees on all 90 ratings (one value differs:
    中国信达's, from the lost line below). 买入 among the members: CN 21 -> 19, HK 19 -> 10, US 38 -> 35. BACKTEST.md section 49d. Open: Yahoo has
    sent no revenue line since 2026-12-08 for any company, so revenue has no second source and most of the 39 US companies
    without a rating (Exxon, Novartis, HSBC: about 5% of that market's value) are without one for that; OperatingRevenue
    stands in on a copy (BACKTEST.md section 49d), a task of its own. HK's ten 买入 names leave stage 51 none to spare. For stage
    52: Hong Kong has seven mainland brokers, under the ten a centre needs, so they are read against all its mainland
    financials, mostly banks (中信证券's H line 卖出 at 1.90 against 3.39, its A line 持有), in both reports, as since stage
    49.

50. **The score's measures: sectors, balance sheets, cyclicals** (R6, S3, S4). Each change alone, on the history and
    on today's snapshot, in this order, with the names that move and why (rule 12):
    (a) **US sectors:** Nasdaq's labels put Altria, BAT and Philip Morris under Health Care and Ciena among utilities.
    Take the peer sector from SEC's SIC or Damodaran's industries (free, already read), whichever the check shows
    places companies with their real peers. CN (申万) and HK stay unless the same check finds a fault.
    (b) **EV/EBIT where the cash isn't the company's to spend:** consolidated banks, insurers and client money
    (Ameriprise's 0.8; check Franklin's consolidated funds and whatever else the same test finds) are treated as
    financials for EV, by a balance-sheet test or their SIC, with the rule written.
    (c) **Tax regimes:** EV over after-tax operating profit (EBIT × (1 − the company's normal tax rate)) where peers pay
    very different taxes (Equinor's 78%), if the history shows it ranks better than pre-tax EBIT within sectors. Read
    first why Greenblatt and Gray and Carlisle chose pre-tax.
    (d) **Cyclicals at a peak:** for companies research types cyclical (facts.kind_of, which types the members too), the
    value family reads the normal year (the scaled 8-year profit the score already has, and EV over normal EBIT) in
    place of the trailing and forward profit, so a peak isn't read as cheap. Measure the effect on cyclicals' later
    returns in the history first.
    Not changed: the lists' rules (stages 51-52).
    Done when: each change's measurement and decision in this plan; BACKTEST.md; tests; the snapshot before and after;
    the history rerun; the closing steps; stage 51's card.
    Done 2026-12-09 (Status "Stage 50"; BACKTEST.md section 50). Decisions:
    (a) **Damodaran's sectors for the US** (universe.us_sector, damodaran.sectors): on Bhojraj, Lee and Oler's test
    they explain more of the next month's returns between groups than Nasdaq's in 72% of months, and of margins and
    debt in 99-100%; SIC's twelve lose on returns. 申万 and HK's sectors pass the same test (申万 beats his in every month;
    HK's equals his): they stay. The build reads his tables in the US fetch (damodaran.update).
    (b) **EBIT/EV outside the financial sector** (signals.ev_read: universe.fin_sector, SEC SIC 6000-6499 in the US): 17
    US asset managers, insurance brokers and Equitable; no balance-sheet test was found that marks client money without
    marking real debt, and the payment networks' cash is their own. Captive finance stays in EV: not separable from free
    tagged data (Open).
    (c) **Pre-tax kept:** after-tax EBIT/EV ranked no better within peers on the US history (rank correlation 0.020
    against 0.025; 0.000 and -0.004 where rates differ most); CN and HK keep no yearly tax to test.
    (d) **A cyclical's normal year** (signals.normal_year): measured first, among cyclicals the value family's rank
    correlation with the next year rose in CN (0.112 to 0.119), fell a little in the US (0.078 to 0.061) and turned in HK
    (0.025 to -0.063); US and CN peaks lagged their peers, HK's led, and the HK gap is the state resource companies of
    2020-25, whose A shares led too. Adopted in every market on the published evidence: CN's history supports it, the
    US's is mixed (peaks lag, the rank correlation falls), HK's contradicts it (t -3.2), explained only as about eight
    companies in one stretch; dropping it in HK for them would tune to those companies and years (rule 12), so it stays
    there, not proven and watched. The type is cycle.flags, the same code in the build and the history (the stage review
    found the build reading the previous day's members' table, typed by research's fuller rule: fixed).
    Stage 51's 低估修复 reads the normal year this way (its "not a peak year").

51. **Buy: 10 per market, two ways in** (S1, S2, S3, S5, S6).
    (a) **Ten per market, your count, ranked by the strength of each investment case** (the second review's).
    - **Not pass/fail:** names are excluded only for unusable data, a hard red flag, or a broken thesis (the distress
      screen beyond the case's own test). So there are always ten while the market has ten usable names.
    - **Two ways in,** each tested by measures that fit the business type:
      - **护城河，价格合理 (a durable business at a fair price).** Durability by the type's own measures:
        - operating companies: returns on capital above their cost in most of the last 8-10 years, gross
          profitability, a margin that held, room to reinvest at those returns;
        - banks: return on tangible equity above the cost of equity through a cycle, funding cost, credit losses,
          capital strength;
        - insurers: the underwriting result and ROE.
        The price is at or below stage 49's intrinsic value, by its uncertainty (stage 49b (d), BACKTEST.md section
        49b: the DCF's spread around its group is two to four times a year's price moves and the gap closes no
        measurable share within a year, so the value is a test here, never the ranking: the ten are ranked by the
        case's own measures, not by value over price; the dividend and excess-return models' spreads are about a
        year's moves). No momentum test: a great business
        often becomes cheap while its price is falling.
      - **低估修复 (a mispriced company with a credible recovery):**
        - cheap against the intrinsic value, on normal earnings or on assets it can realize (not a peak year: stage 50);
        - the financial strength to wait;
        - evidence of why the price might recover: forecasts revised up, or orders, margins, cash generation or
          refinancing terms stabilizing. A price that stopped falling isn't evidence by itself. This is the value-trap
          test Novo would have failed.
    - **Sources,** read at the source, each test with its reason:
      - Morningstar's Wide Moat Focus index: moat, and price over fair value;
      - Mauboussin's "Measuring the Moat";
      - Novy-Marx (2013);
      - Asness, Frazzini and Pedersen, "Quality Minus Junk": the price of quality;
      - Frazzini, Kabiller and Pedersen, "Buffett's Alpha";
      - Asness, Moskowitz and Pedersen (2013);
      - Piotroski (2000): mostly small companies, so say how far it carries to large ones;
      - for banks, the published measures of a durable deposit franchise. Search for them; name what was read.
    (b) **Ranking:** the strength of the case.
    - It rests on the margin of safety against stage 49's appraisal and its uncertainty, together with the case's own
      evidence.
    - It reads the appraisal the daily build keeps (stage 49 (f)).
    - *Learned in stage 49:* the members' table (market.values) keeps each member's value over price, its range's ends
      and the 12-month base case over price, the dividend yield, its main method and its error group; the price over
      value the rating reads is price / (value / its group's centre: market.worth with the method and the group). The
      level's widening by a failed
      group can be read from the table (combine.failed); by an earnings red flag it needs a company's own checks, which
      a member's sheet lacks, so (d) rates each finalist with rating.build. The year's check (a 买入 needs its base
      case's return, with the dividend, at least the market's required return: the table's `required`) reads the
      table too. On the bench's day the rule with the alarm and the year's check, before blocks and red flags (which
      only remove), rates 买入 56 of 794 CN members, 23 of 380 HK and 42 of 780 US (20, 11 and 8 of each market's 200
      largest), each against the members its own method values (US: 23 of 593 on the DCF, 9 of 53 on the dividend
      model): drawing the Buy names from the 买入-rated keeps 49 (c)'s constraint (a Buy name is 买入 in research) with
      room for ten. The centre needs the member's main method (market.worth's `main`).
    - The keyword reply stays within 30 s: the lists are built by the 06:30 run and the monthly review, never on
      request. Check the run's time.
    (c) **No sector places and no equal-amount portfolio.**
    - **Shared bets:** a line names them (one economic driver behind several names: Micron, TSMC and ASML on chip
      spending), as report.cluster does now.
    - **The risk check replaces a fixed per-sector cap:** the Goal is about the market's level of risk.
      - The history compares the 10-name list's volatility and worst year with the fund's, with no limit and with limits
        on names sharing one exposure.
      - The loosest limit that keeps the list near the market's risk is used, with the reason.
    - The buffer (MSCI's 20%) and the monthly review calendar stay, sized for 10.
    (d) **One assessment in both reports** (S6; the second review's): each finalist's research report, built the same
    day, rates it 买入 with the same intrinsic value and case. A difference is a fault to fix before the list stands.
    (e) **History:**
    - **What is measured:** the parts that can be rebuilt. CN's broker archive allows the margin of safety. For the US
      and HK, only the parts that need no dated forecasts: say which.
    - **How:** candidates written before results; the earlier years to choose and the later ones checked once; no
      tuning.
    - **Tracked forward:** the complete rule, from its first list. Stage 46's record, extended to the lists, scores each
      list at 3, 6 and 12 months against its basket and the fund.
    - **A worse result:** if the new rule does worse than the old in a market, explain the gap before deciding (rule
      12).
    - The 预期 lines say which parts are proven in the history and which are only tracked.
    (f) **Cards:**
    - the case and its evidence: years above the cost of capital, or why it is cheap and what is turning;
    - the cash the holder can receive;
    - what the price assumes (the reverse DCF on the real price);
    - what the holder loses if it is wrong (the bear value);
    - the result that would change the call.
    (g) AGENTS.md's Goal and rule 4 and this plan's "Goal" and "Lists" say 10 / 10 / 10 and the two cases.
    Done when:
    - The cases, the ranking, the risk check and the history results are in this plan.
    - BACKTEST.md; tests.
    - Today's 10 per market, each card read for sense and checked against its research report.
    - The history rerun into expect.json in the worktree.
    - The closing steps; stage 52's card.
    **Built 2026-12-10, not done:** (d) fails (Status "Stage 51"; BACKTEST.md section 51). Decisions so far:
    (a) **The cases** ("Lists", Buys (stage 51)): the moat is research's graded moat over at least 8 of its last 10
    years (beaten in most, its median above the stable cost); banks, insurers and brokers read through it too (ROE
    against the cost of equity: the published deposit-franchise measures (Drechsler, Savov and Schnabl's deposit beta),
    funding cost, credit losses and capital aren't in the tables the build keeps, so a bank's durability is its return
    through the cycle, said on its card; adding them is a data step of its own, Open). The recovery is cheap on the
    8-year scaled profit in its sector's cheaper half, safe on distress, and turning (revisions up, or the latest year's
    margin or revenue up); revisions down break it. **The cyclical flag the 低估修复 case reads:** neither. Its normal
    earnings are the 8-year scaled profit for every company, so research's type (value.kind_of) and the score's
    (cycle.flags) don't decide it; the value test is research's own, which reads value.kind_of. **Fewer than ten
    with a case:** the user's decision (the user's count; entry 51 (a)), reported with the counts and the names next
    in line when it arises.
    (b) **Ranking:** the strength of the case (each case's measures as percentiles among the pool, equal weights);
    the margin of safety against stage 49's appraisal and its uncertainty is the pool's test, not a ranking measure,
    as (a) says (stage 49b (d): the DCF's spread is two to four times a year's moves and closes no measurable share in
    a year). Changed from the candidates note before any result: the margin of safety left the ranking (as above); the
    forward EPS growth gave way to 5-year revenue growth (the same measure in the history and live); the turn reads
    revenue, not operating cash flow (only the US annual tables carry cash flow). The members' table carries each
    member's graded moat (market.value_member), so the pool and the cases cost nothing beyond it; the finalists'
    research reports are the run's added time (Status).
    (c) **The risk check:** CN and HK are near the market's risk with no limit; the US's ten run 1.3-1.5 times the
    fund's volatility at every limit, so the fallback, 2 a sector (`buy_cap`); it doesn't bring the US list to the
    market's risk, and the page says so. The buffer: the first 8, then current Buys within 12. The bench: 3, in order.
    (d) **One assessment:** each finalist's research report is built in the review (rating.build); a name stays only
    where it rates 买入 with the same case, and the card's value, bear value, cash, what the price assumes and what would
    change the call are that report's. The first build after the merge is a review (lists.standing: lists without a
    case predate the rule), so the page never shows December's 20 under the new words.
    (e) **History:** what needs dated forecasts (research's 买入, the year's check, revisions, forward growth) and the
    distress screen can't be rebuilt; the value family's top share stands in for the pool, ROE for the moat (US and HK
    from 5 years). The cases filter is small and never clearly negative; ordering by the case's strength against the
    score is inconsistent (US +5.0 / -5.5, CN +3.7 / -4.0, HK -4.0 / -0.4 a year): not proven. **HK does worse than the
    old rule** (-3.0 and -11.4 points a year against its ten best scores): the stand-in for the pool explains it (-12.7
    and -12.0 at that step), and the stand-in isn't the live pool, so that part is tracked, not judged. Adopted in
    every market on the entry's method, none called proven. The 预期 lines say what is rebuilt and that research's
    rating is only tracked (expectations.REBUILT, buy_note); the forward record's Buy group is each review's names with
    a case (data/buy_candidates.csv).
    (f) **Cards:** the case and its evidence; the value against the market and the buy level; the bear value; the cash
    (compare.cash_line); what the price assumes (the reverse DCF on the real price); what would change the call
    (compare.wrong_line). A Buy's research report shows the list's case line.
    (g) AGENTS.md and "Goal" / "Lists" say 10 / 10 / 10 and the two cases.

    **Amended 2026-12-13, the user's yes ("Yes, send it"): one ranking per market decides research's rating and the three
    lists; stage 52 and Yahoo's revenue line are folded in.** Written before the code. Why: on 2026-12-13's members'
    tables research rated 89% of the members 持有 (买入: HK 9 of 393, CN 20 of 795, US 31 of 735) and HK's Buy list
    could have 3 names. The cause is the rating's pass-or-fail lines: at very high and extreme uncertainty (HK 54%, CN
    63%, US 28% of the rated) Morningstar's 5-star bar needs a value at twice the price or more, which trips the alarm,
    and under the alarm judge.follow asks the base case for the same, so 买入 is impossible there (LLY, NVO and NVDA all
    持有 "alarm", their values 0.21, 1.26 and 1.74 of their prices). The user: no gates and no patches; a 78%, 99% or
    200% gap should make us doubt the value model, not trip a line.
    (h) **No pass-or-fail line in the rating.** Gone as rating rules: the stars' bands (judge.stars, LEVELS' discounts),
    the alarm's demotion (judge.follow), the blocks (the quality screen, the 3-year negative free cash flow veto, the
    uncovered dividend), the year's check, and the Buy pool's "research 买入 only". Each stays as a line of evidence
    on the report (the checks, the level, the alarm, the base case against its bar) or enters the estimate below.
    (i) **One estimate per company: its expected return over the year held, against its market,** the sum of its parts
    in return units (Grinold and Kahn's alpha = IC x volatility x score), each part weighted by the share of its signal
    prices realized within a year on our history (backtest/rank.py, BACKTEST.md section 51), never by a backtest's
    result; a part whose share isn't above 0 gets none, and its weight rises with its record:
    - **the score** (the market's three equal-weighted families, unchanged): its percentile among the scored
      snapshot, centred, times the slope of the 12-month log return on it, month-end by month-end (alone CN +0.075, HK
      +0.107, US +0.017 with an interval across 0: **the US score has no measured skill**, said on the page), less the
      part that is the gap's (they correlate about 0.5): CN 0.066, HK 0.099, US 0.010;
    - **the value model's gap** (its value against its group's centre, over the price): its percentile among the
      members, centred, times what that percentile has earned in a year beside the score's, on converge.py's Frankel
      and Lee value (the one value that reads no price our panel can rebuild; no dated DCF exists before 2026):
      **+0.017 in every market**, the mean over all 15 yearly dates (9 above 0). One weight, since 4-6 dates a market
      can't tell the markets apart, and no proof: the years range from -0.35 to +0.34, so the sign rests on Frankel
      and Lee's study and the size on ours. (First built as each market's own regression on its own dates, CN 0.016,
      US 0.023, HK 0.020: it gave the gap its largest weight in the US, where alone it earned least, because the US
      score had lost 5% a year on those five dates. Corrected before the lists were read; the frames are stage 50's
      final ones.) By its place, not its size: a value at 2 or 5 times the price counts as the top of the ranking and no
      more (a log gap made a value of 0 minus infinity), so a gap the size of the user's alarm moves an estimate by
      at most about 1%, smoothly, with no line;
    - **the 12-month base case** (the consensus's growth at today's multiple, with the dividend) and **the case's
      strength** get no weight yet: there is no dated consensus before 2026 to measure the base case on (the research
      record measures it as its forecasts mature; the published studies, Da and Schaumburg 2011 and Lee, So and Wang
      2021, couldn't be read here), and stage 51's history found no consistent gain from the strength. Both stay on
      the card and the report. A company outside the scored snapshot (too small) has its score at the middle.
    (j) **Ratings are ranks within each market,** as J.P. Morgan defines its own (read 2026-12-13 at its disclosures,
    jpmm.com/research/disclosures: Overweight, Neutral and Underweight against "the average total return of the
    stocks in the Research Analyst's ... coverage universe" over the price target's horizon), with its published
    distribution as the bands (as of 2026-10-03: Overweight 53%, Neutral 35%, Underweight 12% of its global
    coverage): 买入 the members whose estimate is in the top 53%, 卖出 the bottom 12%, 持有 between (Morgan Stanley's
    page refused the read). A research report shows the company's place in its market's ranking, each part of its
    estimate with its weight, and its value model's gap with the weight that gap gets, in place of the alarm text. A
    company outside the members is rated against its market's cut-offs. One function rates the members' table and a
    report (49d). A periodic report announced late and not filed leaves a company off the lists, with low confidence on
    its report; it doesn't move the rating.
    (k) **The lists, from the same ranking, always 10 / 10 / 10:**
    - **Buy:** the best estimates rated 买入 that can be bought, with a moat or recovery case (51 (a)), forecasts not
      cut over 90 days (a broken thesis), no hard red flag, not vetoed, in order of the estimate (the strength picks
      the stronger case only), the buffer and the US limit of 2 a sector as built. The moat case is "a moat at a fair
      price": its value against its market at or above the price (Morningstar's wide moat bought at fair value or
      less); without it a moat is a reason to own a company, not to buy it today. Quantitative Value's screen (the
      worst 5% by distress or accruals) no longer excludes a Buy: it is a line, and a Sell's reason. Fewer than ten
      would mean the cases are wrong, fixed there, not in the count.
    - **Sell:** the lowest estimates in Hold's and Sell's field, at most 2 a sector, each with its reason (stage 52's
      meaning: forecasts falling, a price well above what the evidence supports, accruals, dilution or distress).
    - **Hold:** the 持有 band's names in that field whose price and value agree most closely: the narrowest range that
      holds both the price and the value's range (an ordinary return held with confidence), at most 2 a sector, then
      the lower 1-year volatility. First built as the value range's own width over the value, which put 澜起科技 and
      宏和科技 first: a range of a few percent around a quarter and a tenth of the price, confident that the price is
      far too high, which is no case for holding. The history has no value range: its stand-in is the band's lowest
      volatility. The dividend model's range moved only with the
      analysts' spread, empty without one (Vici, Public Storage at zero width, first in Hold): its growth case now
      moves the dividend's growth by the half-range the book models use (growth.books), as every other method's
      growth case moves its growth.
    - Left out only for unusable data, a hard red flag (the review's, or a late periodic report), a broken thesis (a
      Buy's forecasts cut), or too small to buy. Every list name's research report, built the same day, gives the
      same rating (51 (d)).
    (l) **Yahoo's revenue line** (empty since 2026-12-08): its OperatingRevenue stands in where TotalRevenue is empty
    (fetch/yahoo.STANDIN); where it isn't the filer's revenue (Novo's gross sales) the cross-checks set it aside. First
    built, the research cross-check read a gap over 5% to it as a fault in the company's own figure and left that out:
    理想汽车's services aren't in it (5.3% below), so its 2025 revenue was dropped and its value went from 0.4 to 1.5
    times its price. A gap between two different lines is a definition, as a bank's revenue has been (sheet.crosscheck).
    (m) **Values near zero, traced to their source** (found reading today's Sell cards, written before the fix). 40 of
    735 US members, 100 of 795 in CN and 24 of 393 in HK had a value under a tenth of their price, Synopsys, ONEOK and
    Uber at 0.00. Two faults, each a rule the method already has, not applied:
    - **The reinvestment floor repeated a one-off deal for ten years.** Stage 47's entry counts acquisitions "where
      they recur"; the floor's start was the last 3 years' net investment together, so one purchase set it (Synopsys
      with Ansys: -5%, 13%, 7%, 4% and 148% of revenue, a floor of 60% of revenue a year; without the floor 0.37 of
      the price). Stage 49b already says the forecast years grow on the business the company has, not on deals it
      hasn't announced. The start is now its 5 years' median, the statistic and the window the sales to capital beside
      it uses: what it invests in a typical year. Lilly 19%, Meta 15%, Amazon 9%: a builder keeps its rate.
      Its ceiling was still the record's highest year, so a deal came back through it after one fast forecast year:
      招金矿业's consensus has revenue up 26% next year on a higher gold price, and the floor then held its share of the year it
      bought a mine in (51%) to year 10, with growth at 1%: 20bn a year of new capital on a 9bn profit, for a company that
      spends 3bn. The typical year is now the ceiling too (found reading its report, 2026-12-14). On every member: values
      only rise, by over 5% of the price at 67 US, 222 CN and 129 HK companies; under a tenth of the price 31 to 26, 103
      to 87 and 24 to 22; the spread of the log narrows in all three (0.77 to 0.76, 1.48 to 1.32, 1.21 to 1.10).
    - **A cyclical whose ten years average a loss kept that loss for ever** (Uber at -21% of revenue, Expand Energy at
      -9% for one year's write-down). It has no normal year of its own, so its margin now follows the rule every other
      company's does: its 8-year median, or its profitable peers' where that is a loss too (young_share, stage 38's
      measure; Damodaran, "Ups and Downs": the sector's margin where the company's own average can't be used).
    Checked on every member, before and after (BACKTEST.md section 51); no line is added and nothing is tuned.
    (n) **Values far above the price, traced the same way** (found reading the Buy cards and each market's highest
    values). Each is a figure read wrongly, or a rule applied where its reason doesn't hold:
    - **The centre's group.** A company earning 1-3% of its sales (SAIC, 建发, CVS, the contractors) counted as "near a
      loss" and was read against loss-makers worth a quarter of their price, so the thinnest margins led every market
      (SAIC 29 times its price against its group). The centre is now by form, home and method alone, as the gap's
      weight was measured (backtest/rank.py); the size and loss groups only widen the range (combine.failed).
    - **A cyclical's average return** was the mean of yearly ratios, so one year on little capital set it (兖矿能源's 2019:
      114% on 14bn). It is now the years' profit over the years' capital, what an average return times today's capital
      means.
    - **The dividend model** grew the dividend to year 5 at the consensus's growth rate, so a rebound year ran for five
      (Weyerhaeuser +182% a year, 35 times its price; 洋河 8.5 times). Each consensus year now pays the same share of
      its own forecast profit; a dividend above the profit stays flat until it is covered; the years after grow at the
      economy's rate to year 5, then in equal steps to the stable rate, the book model's path (value.book_growth).
    - **The forecast's currency.** Yahoo states a revenue forecast's own currency: Infosys's is in rupees beside dollar
      accounts (39.6 times its price). It is now read (11 US and HK members).
    - **Lines the source leaves out.** US debt under a filer's own tags was missing in SEC's standard ones, and missing
      read as none (Vale 21bn, Teva 13bn, Ford 106bn, Alibaba 232bn yuan): Yahoo's long-term debt stands in, as its
      cash has since stage 19. HK's bonds sit under 应付债券, 长期应付款 and 可转换票据及债券 (国航 47bn, 兖矿 46bn,
      深圳国际 13bn). An insurer's bond portfolio isn't spare cash (KKR 133bn, beside 17bn of its own): Yahoo's cash
      counts only on a balance sheet with current assets. A fund house keeps its own debt line: Yahoo's holds the
      loans of the funds it consolidates (Franklin 17bn beside 2.6bn).
    - **Deposits.** A company he files under financials whose deposits are above its equity and debt together is valued
      as a bank (American Express, Synchrony, SoFi, Ameriprise, Nu), as one whose interest is above its revenue has
      been since 49c.
    - **The subsidiaries' other owners.** The cause behind most of the values left above three times the price. The DCF
      values the whole group; the other owners' part came off at their book equity, whatever the group was worth, and
      the profit that belongs to them was read as a tax that faded away over ten years, so it came back to the parent
      (天齐锂业 H 14 times its price, its partners owning 58% of the profit; 联想控股 17, 中航科工 11, 复星 13, KKR 3.6).
      Damodaran values their stake as the subsidiary itself, or their book at its sector's price to book (his
      valuation lecture notes on cross holdings, pages.stern.nyu.edu/~adamodar, read 2026-12-13). The subsidiaries' own accounts aren't in free data, so each side's part of the group is
      its book equity plus its 5 years' average profit capitalised at the cost of equity (value.minorities), and that
      part comes off the value, the trailing tax rate and the consensus's operating profit. Invested capital now
      counts their equity, as the operating profit it is divided into is the whole group's ("inclusive of minority
      interests", "Return on Capital (ROC), ROIC and ROE", 2007, p. 46), and the debt's weight reads the whole group's
      equity.
    - **A tax of the company's own business.** Every company's tax faded to its country's statutory rate, so Equinor's
      78% (Norway's petroleum tax) became 22% and it led the US Buy list at 2.9 times its price. The rate it now fades
      to is the higher of the statutory one and the company's own record: its taxes over its pretax profit, ten years
      together (sheet.tax_record). It catches the taxes a country puts on one business: petroleum, mining royalties on
      profit (BHP 38%, Southern Copper 40%), China's land appreciation tax (华润置地 42%, 中国海外 33%).
    - **How long fast growth lasts.** The growth left after the last forecast year shrank in equal steps over the years
      to ten, so one boom year ran on: 建滔积层板, flat for seven years, came out at 7.6 times its revenue in ten. Large
      companies keep about a third to three fifths of such a gap the next year and little after the fourth, more when it
      has lasted longer. The share kept is now the one measured, by side and by how long it has lasted ("Since stage 47",
      "After the forecasts"; `backtest.forecast persist`), as the margin's has been since stage 37. 建滔积层板 3.5 to 2.2
      times its price, 剑桥科技 7.8 to 5.3, CRDO 2.0 to 1.2, Ciena 1.0 to 0.5; NVIDIA stays at 1.9 (the limits on size
      held its path already).
    - **A dividend of none is a figure.** The test of whether the dividends are what the holders could take (80% of
      FCFE) needs five years, and a year that reports no dividend read as not reported: Constellation, spun off in
      2022, paying 13% of its profit, stayed on the dividend model at 3 times its earnings and led to a Sell.
    - **Revenue forecasts on another line than the accounts'.** Analysts forecast Diageo's and Altria's sales without
      excise (19.6bn for the accounts' 27.8bn), InterContinental's own fees without its hotels' costs (half its
      revenue), Nasdaq's, Cboe's and ICE's without what they pass on, Roblox's bookings. Read as the accounts' revenue
      that was a fall of 12-50% in one year. Yahoo also gives last year's revenue as the analysts count it, so the
      forecast is now read on whichever of the two it follows on from more closely (forecasts.on_our_basis). It moves
      about 45 US and 18 HK members, most of them financials whose value doesn't use revenue: Diageo 0.41 to 0.59 of its
      price, Nasdaq 0.27 to 0.38, ICE 0.40 to 0.50, Roblox 0.51 to 0.35, Global Payments 0.25 to 0.16.
    - **A partnership's equity.** Yahoo's line holds shareholders' equity and reads 0 for a partnership. That 0 counted
      as a figure, so the cross-check took Enterprise Products' and MPLX's own equity out. It is now no figure, and a
      company whose equity is in no source isn't rated (不评级, 股东权益), as one without an operating profit isn't:
      Brookfield Infrastructure, whose four years on file show 128bn of assets, 93bn of liabilities and nothing on
      whose the rest is; its value had read 0 and put it on the Sell list.
    - **Write-downs, wherever they are tagged.** Stage 49b's rule (a write-down doesn't recur, so margins and returns
      are read before it) knew four US tags, took the first in a period even when it was 0, and no foreign filer's. A
      period's write-down is now the largest of six US lines (parts and totals; a line that mixes restructuring in stays
      out), or an IFRS filer's, net of reversals (us.written). About 130 US-listed companies change some year: Shell,
      BHP, Equinor and Teck among the foreign, Schlumberger, Halliburton and Williams among the US ones (873m in 2016,
      whose 9% margin had made a pipeline a cyclical). 40 values move by more than 3% of the price: Shell 0.60 to 0.83,
      Halliburton 0.29 to 0.56, MKS 0.36 to 0.98, Agnico 0.52 to 0.79, Franco-Nevada 0.13 to 0.27; down: Dow 0.86 to
      0.62.
    - **Pipelines FERC sets the rates of.** Stage 49c's rule for rate-regulated companies (new capital earns its cost; the
      dividend model stays main) held only in Damodaran's Utilities sector. Interstate gas pipelines' rates are cost of
      service too (Hope Natural Gas, the case it rests on, was one's), and their 10-Ks tag the same regulatory balances
      (ASC 980): Williams, Kinder Morgan and DT Midstream do; Cheniere, Targa and ONEOK don't and keep the general rules.
      Williams' DCF read 0.01 of its price, first on the US Sell list, beside Kinder Morgan's dividend model at 0.89; it
      now reads 0.87. DT Midstream 0.28 to 0.32. A limit: the whole company takes the rule, its gathering and
      processing (market prices) included.
    **The same rules on the same day.** A research report read the fact sheet saved earlier the same day even after the
    code had changed, so on the day of a change it and the members' table could disagree (Equinor, 2.9 and 1.2 times its
    price). A sheet now counts as today's only when it was composed by today's rules, the table's own check
    (rating.fact_sheet_of). And the return the price implies reads 高于 40% past the search's top, which had read 低于 1%,
    its opposite (中国化学, most of whose price is its net cash).
    **Open, for stage 53: the amortization of what was bought with a company.** The operating profit is after it, though it
    isn't cash and nothing replaces it (a drug's or a customer list's cost, written off over its life), so a company
    grown by purchases reads as earning less than it does. 54 US companies valued by a DCF have depreciation and
    amortization above their capital spending by over a quarter of their operating profit; their median value is 0.43 of
    the price against the market's 0.65: Palo Alto 0.04 (free cash flow 4.3bn on a 0.5bn operating profit, part of it
    stock pay, which stays a cost), Hewlett Packard Enterprise 0.13, Becton Dickinson and Global Payments 0.15; Takeda
    (0.11) and Alcon (0.16) likewise. The fix: the operating profit before it, as McKinsey's Valuation defines the profit
    it values (EBITA, the tax saving kept), in the margins, the returns and the consensus's profit alike; SEC's and IFRS's
    tags carry it. It changes returns and so the moat's case, so it needs its own before and after on every member. It
    was found on the last day of this stage, reading the Sell cards; until then such a company can be rated too low.
    **Open, for stage 53: a cyclical's step to its normal year.** After the forecasts its revenue and margin jump in one
    year to the level its average return on today's capital implies: 兖矿能源's A share 182bn to 355bn, Baker Hughes 35bn
    to 23bn. The normal profit is the method's (Damodaran: the average return times today's capital); the revenue that
    carries it isn't a forecast, yet the page's growth figure and its base rate read it as one (兖矿's +11.9% a year,
    "19% of companies did it"). The fix: the profit moves to the normal year over the years to 5, as every other
    company's margin does, and the page's growth comes from the forecasts. 兖矿能源 H, first on HK's Buy list at 6.8 times
    its price (4.1 against its market), also rests on a 4% cost of capital under heavy debt: read it in the closing check.
    *Both fixed in stage 53, and the names below read again there (entry 53).*
    Left as they are, with the reason each looks odd: CoreWeave (19 times its price: a fast builder whose financing is
    still ahead), PG&E (0.3: it pays a fifth of its profit and puts the rest into its rate base, which the dividend
    model reads at the pace of the economy), Rocket (0.05: a lender's borrowing read as a manufacturer's), Ford (its
    finance arm's debt beside receivables not counted), CVS and GE (investments that back insurance claims counted as
    spare), Broadcom for a few days (Yahoo calls next year's forecasts this year's until it files its results), ExxonMobil
    (four years of accounts: a new holding company, its history under the old one's number), 中粮资本, 复星国际 and 中国信达 (groups with an insurer or a bad-debt lender
    inside). By its place, each counts as the top of the gap's ranking and no more: 0.85% of a year's return.
    **The research reports, read** (30 of them: LLY, NVO, NVDA and three names from each list; each fault fixed in the code):
    - **A figure with another's meaning.** 5 of 30 had one: DeepSeek may not write a figure of its own, so it put a fact
      sheet's key where a source's figure belonged (Baker Hughes' order guidance "raised to" our target price, Wharf's
      flat sold at its 52-week high a square foot), or copied a figure without its unit (理想汽车's revenue 144.5亿 for
      RMB144.5 billion). Both are now checked ("The analysis in words"); on the saved reports the checks catch each of
      them and nothing that was right.
    - **Two reports failed** where the value is 0 (南方航空, 张江高科): a division by it, gone.
    - **A rating beside a target that points the other way** (Steel Dynamics 买入, its target 24% below the price; 招金矿业
      卖出, 68% above). The target is the base case: the consensus's profit a year on at today's multiple. It has no weight
      in the rating, since no dated consensus before 2026 can say what it earned ((i)), and the page called its return
      the 预期回报 beside a ranking of 预期一年回报. It is now named for what it is, and where the two disagree one line
      says why (compare.target_line).
    - **A return compared with itself.** The words also set the target's return against the industry's median, weighted by
      value: where one company is half its industry that is its own (Lilly +17.6% "in line with its peers' +17.6%").
      The figure was the year's check's, which the ranking replaced: both are gone (market.year, industry_year).
    - **Dividend cuts that were exchange rates** (招金矿业's 0.04 a share, held for years, read as five cuts): a move within
      1% is now a dividend held (checks.income), and the count says how many years it covers.
    - Page 1 was half empty, its longest box pushed to page 2 in one piece: the points and risks now come first. The
      one-line conclusion repeated the rating's reason word for word and is gone. The margin's gap says what is above
      what (一致预期的利润率比它高 29.7 个百分点).
    **What it changes:** judge.verdict, market.rated, rating.build, buys.py, lists.holds and lists.sells, the report's
    method page and cards, the research report's rating section, backtest/qvm.py's Hold and Sell rules (the history
    has no value range: Hold's stand-in stays the lowest volatility in the band); stage 43's per-market Sell measure
    (junk) leaves the lists. **What it breaks:** every rating's meaning (Release: major); the 预期 lines are rerun;
    research's past ratings in the record (record.py) keep the rule they were made under.

52. **Hold and Sell: 10 each, each with its case** (S5). **Folded into 51 on 2026-12-13** (51 (k)); kept as written for
    its meanings, which 51 adopts.
    (a) **What each means, decided before any backtest** (the second review's). Both lists answer one question: what
    is already in the price?
    - **Hold:** a company whose central expected return at today's price is ordinary for its risk. The ranking is by
      confidence in that: a narrow range, an appraisal and multiples that agree, visible forecasts. A wide range that
      merely contains the price is low conviction, not a case for Hold.
    - **Sell:** the price doesn't compensate for overvaluation, or for an impairment it hasn't taken in:
      - a price above the intrinsic value beyond its band; or
      - forecasts falling faster than the price; or
      - accruals, dilution or distress the price doesn't reflect.
      Weakness that a low enough price already reflects isn't a Sell. Such a company may be a recovery candidate
      (stage 51), if its finances can last.
    (b) **The history** compares each rule with the current one, to show what it gains or gives up, not to choose its
    meaning:
    - Hold against the middle fifth with the lowest volatility;
    - Sell against each market's stage-43 rule.
    The page says what isn't proven, as now. A Sell card never cites a fall in price (stage 22).
    (c) **Ten each, ranked:** always ten while the market has them. HK showed 9 Sells on 2026-12-06; a short list says
    why it is short.
    (d) **Cards:** what the price assumes, and what would change the rating.
    (e) The 预期 lines for both.
    - *Learned in stage 49:* a research 卖出 reads the value against its group, and holds only where the year's base
      case (with the dividend) is at or below the market's required return (Amazon on the bench's day: 卖出 by the value
      at 1.48x, held at 持有 by its year's +39%). The consensus's optimism makes such a Sell rare (CN members 20 to 7, HK
      28 to 7, US 27 to 1): the Sell card says which number it reads, and (b)'s history is where a Sell on the value
      earns its place or doesn't.
    Done when:
    - The meanings, the rules and the history results are in this plan.
    - BACKTEST.md; tests.
    - Today's lists, with their cards read.
    - The closing steps; stage 53's card.

53. **Two faults in the values, the documents and the closing check** (all).
    **First, the two faults stage 51 found and left** (entry 51, "Open, for stage 53"; added 2026-12-14), each on every
    member before and after, written down before the run:
    - the operating profit before the amortization of what was bought with a company (EBITA, its tax saving kept) in
      the margins, the returns and the consensus's profit: 54 US companies on the DCF, median value 0.43 of the price;
    - a cyclical's profit moves to its normal year over the years to 5, and the page's growth comes from the forecasts.
    Then the odd values that entry names, each read once more on the fixed code. No gate, no cap, nothing tuned.
    (a) **Documents:** AGENTS.md, README.md and README.zh-CN.md with new sample pages, this plan's Status "Live", and
    the reports' back pages match what the code does.
    (b) **The closing check:** a full daily build with Yahoo working and one with every Yahoo request blocked; the
    keyword reply within 30 s; research reports for NVO, LLY, NVDA, ZTS and a company of each type and market, read page
    by page (the user's three examples against what the news says of them); each market's 10 Buys, Holds and Sells read against their latest filings and news for sense (a card whose
    case doesn't hold up is a fault to trace, not a name to swap by hand); the second review's test on the same date:
    each Buy's list card and research report both say what cash the holder can receive, what the price assumes and
    what would prove the case wrong, and agree; storage; pytest. Nothing is sent without your yes.
    (c) **The closing note** in Status: every finding (R1-R12, S1-S6) as fixed, changed, explained without a fix, or
    open, with where.
    Done when: the above; the question to merge stages 50-53 and whether to re-rate that day (what changes at once and
    what at the month's first report); stage 54's card.
    **Done 2026-12-14. What was found and fixed** (every member before and after at each step: BACKTEST.md section 53).
    The values are still bounded by nothing: each fix is a line read wrongly, or a path history contradicts.
    (c) **A cyclical's step.** Its operating profit moves to the normal year in equal steps by year 5 (dcf.MOVED), as
    every other company's margin does, and the page's growth and its base rate come from the forecasts.
    (d) **What was bought with a company.** The profit that margins, returns, growth, the tax rate and the consensus are
    read on is now before the amortization of acquired intangibles (McKinsey's EBITA). Two kinds aren't alike: patents
    and licences a company buys one by one are its running cost of business and stay in (Royalty Pharma, Gilead's
    in-licensing); what came with whole companies goes out, in the share the filer's own purchases show
    (sheet.bought_share). *Changed from this entry's plan:* it said "the tax saving kept". Most such deals buy shares,
    whose amortization the tax office doesn't accept; the tax line's benefit is a deferred tax unwinding, not cash. So
    none is kept, and the value is the lower for it. Limits: CN and HK statements don't split the amortization out
    (small there: goodwill is tested, not written off); some foreign filers give no purchases line (Novartis, Sanofi,
    SAP, Thomson Reuters), and Cisco tags only a part.
    (e) **The cost of capital** weighed debt against the market's price even where the value found was many times that
    price: debt looked like most of the company, so its cost fell to 4% and raised the value further (兖矿能源 H,
    海螺水泥, CoreWeave). The weight now reads the DCF's own equity value, solved together (rating.weighed); Damodaran's
    circularity, and the same rule lowers the rate's error for the too-low ones.
    (f) **One-time items, the rest of them.** Write-down tags missed, a restructuring charge far above the company's
    usual one, gains on debt retired, and a business sold (its gain had lifted the next years' forecasts through the
    consensus's basis). An ordinary yearly restructuring stays a cost.
    (g) **A cyclical's normal year** reads the return on capital without goodwill, as every other company's does (Dow,
    Baker Hughes, Intel).
    (h) **Investments that back claims.** An insurer's, or a group's with an insurer inside, aren't spare cash (CVS, GE,
    Apollo, KKR, Equitable). Pipelines and gatherers aren't priced by a commodity (Targa 0.19 to 0.41, Kinder Morgan's
    revenue no longer read through a normal margin).
    (i) **What a company goes on investing after its growth slows:** "Profit to cash" in the method. Found by reading the
    Sells. A third of CN's values at under a tenth of the price were this.
    (j) **An old price, after the market had traded again.** A price fetched before the open was kept for the day, so a
    listed name asked about later read 不评级 (价格过期), and a build run in the evening dropped 13 CN and 13 HK Buy
    finalists, 德业股份, 万华化学 and 建滔集团 among them. The quote is now asked for at every report (the saved one where
    Tencent doesn't answer), the bars and CN's valuation table fetched again when it is of a newer day, and a saved fact
    sheet is reused only within a report's own minutes (rating.SHEET_MINUTES): an evening report had read midday's price.
    (k) **The dividend over the next 12 months** was the forecast profit x the 5-year payout, as if a company closed the
    gap to its usual payout at once: CVS, paying 2.66, read 4.92. It is now the last dividend moved toward that by what
    companies on its market move in a year ("Dividends" in the method). The dividend *model* keeps the usual payout: what is
    kept beyond a slow dividend is still the holder's (measured both ways).
    (l) **A health insurer's claims** weren't a cost, so UnitedHealth's, CVS's, Cigna's and Elevance's gross profits were 2 to 6
    times the real ones (sec.DURATION "claims").
    (m) **A special dividend** counted as every year's: a REIT is valued on its dividends, so Host Hotels' one-time 0.72 made
    it worth 1.20 times its price and a Buy; on what it pays a year, 0.90, it is 0.65 (found on the closing check's cards).
    (n) **A company's own finding that its controls failed** wasn't read: the passages were cut around audit opinions and
    investigations only, so NVIDIA's two material weaknesses (10-Q of 2026-12-09) never reached its card. "Not effective" is now
    one of the words (passages.KEYWORDS); a soft concern, as an adverse opinion on controls is. And the research report's
    words see what its review read in the periodic report, so an investigation is in the summary's risks, not on page 9.
    (o) **The comparison with the screening** still said the research "reads only the value, not momentum", and took the
    score's fifth for a name off the lists: Novo, Microsoft and Moutai (买入) "partly agreed" with a 中性 that isn't a
    rating. One ranking rates both since stage 51, so the screening's view is the list's rating, else the ranking's; what
    can differ is the date (the list stands for the month), and the report says so.
    (p) **Two figures on the research report's pages**, found reading them: a CN bank's margin, bad loans, cover and capital
    were shown a hundred times too large (中国银行's capital ratio 1497%), and the gap between two consensus sources compared
    dollars with kroner (Novo 86%). Neither enters a value.
    (q) **A bank that files a month after its year.** Royal Bank, TD, Bank of Montreal, Scotiabank and CIBC read 不评级:
    their year to October was filed on 2-3 December and the consensus had moved on to 2027, but companyfacts lacked the
    filing and the program looked for it itself only 485 days after the last year's end (a 20-F's delay). It now looks from
    380 days (sec.NEXT_REPORT). The five now read 0.91 to 1.13 of their price: four 买入, Bank of Montreal 持有.
    (r) **A red flag that depended on the reading.** DeepSeek picks some of a long report's facts each time, and a reading
    replaced the one before: NVIDIA's 10-Q of 2026-12-09 says a U.S. Attorney served it a grand jury subpoena over a
    customer (Megaspeed), one reading found it and the next didn't, so its report read 不评级 while the list had it first
    on Buy. A finding whose quote code has checked now stands while its source is among the sources (review.review_one): for a periodic report until the next one.
    By the rule as written (a subpoena in the company's own report is an opened investigation) NVIDIA and Altria (SEC and
    two attorneys general over JUUL) leave Buy; the rule is not changed for a company.
    (s) **A red flag also wiped the value (2026-12-19).** NVIDIA's report of 2026-12-14 said 没有内在价值, although its data
    were usable and your ask of 2026-12-06 was that a scandal should not stop the value being worked out. An
    investigation, a sanction or a delisting risk (rating.HELD) now withholds the rating and the 12-month target only:
    page 1 and the text show the value, its range, the value against the market and the other evidence, the flag as the
    reason, and that the value doesn't include the case's outcome. No value where the figures can't be relied on (an
    audit opinion that isn't clean, a doubt about going on, a finding of false accounts), where the price is an
    offer's (a takeover), or where data is missing: unchanged. The name stays off Buy.
    (t) **Nasdaq unreachable (2026-12-19).** The day's build lost six US Buy finalists (Verizon, Dell and four more) for one
    row of the page, Nasdaq's short interest, and a research report on a US company never asked about before would have
    failed the same way. The row is now left out when its source doesn't answer (facts.gather). The daily builds of 18 and
    19 December took two hours instead of 35 minutes, waiting on 156 companies' forecasts at four tries of 30 seconds
    each: a host that gave no answer in all its tries now gets one 10-second try a request until it answers (fetch.Http).
    The saved forecasts stand meanwhile, as before.
    (u) **A CN report on newly fetched statements failed (2026-12-19).** Stage 51's customer deposits (from the balance
    sheet) had the name of a bank ratio, so the table had two such columns: the first report after a fetch stopped with an
    error, and the ratio's blank replaced the company's own figure. One line now. One member's value changes: CNPC Capital
    (000617: 833bn of deposits, 180bn of equity and debt), a loss-maker at 3.07 times its price, is a bank at 1.11, 持有.
    (v) **Main's US list had shrunk to 595 companies.** Since 2026-12-08 Yahoo sends no TotalRevenue (stage 51's STANDIN
    reads its other line); main's code before this merge saved the blanks, and its screening lost some 200 US companies,
    most of them foreign. The rows saved without revenue were fetched again before the names were re-rated.
    **The odd values left, each with its reason.** A value is one part of a place, at most 0.85% of a year's return, so
    none of these decides a rating alone:
    - *A lender inside a company that isn't one* (Ford 0.64, GM, Caterpillar, Paccar, CNH, HPE; ORIX 0.12; Rocket 0.05):
      the arm's interest sits in operating costs, untagged; stage 50's open point has the fix (the finance segment's own
      XBRL facts), which belongs with stage 54's parser.
    - *An insurer's revenue growth* (Sun Life's card: 营收同比 -71%): its reported revenue carries its investments' gains and
      losses for the quarter; free data has no line without them, and it is one of the momentum family's parts.
    - *A group with an insurer or a bad-debt lender inside* (复星国际 6.5, 中粮资本 5.9, 中国信达 6.4, 中信金融资产 10.4): one
      margin for businesses that have none in common; free data has no segment balance sheets.
    - *Financing still ahead* (CoreWeave 17, a fast builder): its plants are in the forecast, the debt to pay for them isn't
      yet on its balance sheet.
    - *Debt larger than the equity* (Charter 3.3-4.2, FIS 3.2; 南方航空 and 中国国航 near 0): a small change in the company moves
      the equity a lot, both ways. Correct arithmetic, low confidence, and the page says the range is wide.
    - *A long average in an industry that shrank* (海螺水泥 H 6.8): its ten years include the building boom. The rule is
      Damodaran's; nothing in the accounts says the old return is gone.
    - *Priced for what the accounts don't show yet* (Tesla, Palo Alto, Rocket Lab, Cloudflare; China's chip-tool makers): the
      page says what growth the price assumes.
    - *Gold royalties* (Franco-Nevada 0.3-0.5) trade above their cash flows everywhere, for the metal's own sake.
    - *PG&E 0.3*: it pays a fifth of its profit; the dividend model grows the rest at the economy's pace.
    - *ExxonMobil* (a new holding company with four years of accounts) and *Broadcom* (Yahoo's year labels until its filing
      is in): both right themselves as filings arrive.
    - *An adjusted consensus no tag explains* (Intel, Apollo, Novartis, Takeda, Dow, General Mills): the gap stays a cost.
    **建滔集团 and 建滔积层板** (a parent and its subsidiary): no rule. A rating list judges each company by itself, the
    report gives no amounts and says so, and each has its own case. Two lists of one kind (an A share and its H share)
    are already one company; a parent isn't.

54. **Pharma: drug franchises and the pipeline** (R12).
    (a) **On stage 48's data check:** what it found free and reliable decides this stage's scope. Where product data
    aren't, the method is limited to what is, and the page says so. If nothing usable is free, stop and ask.
    Stage 48's findings ("Data sources", "Drug makers"): yearly sales by drug for US 10-K and 20-F filers in XBRL (the
    segment parser must keep two dimensions: Lilly's product x geography, Novo's product x segment x geography); US
    exclusivity and patents (Orange Book zip, Purple Book CSV); the pipeline by phase (ClinicalTrials.gov's API, lead
    sponsor only, trials grouped by molecule); the published success rates (Wong, Siah and Lo 2019; BIO 2021). Not free
    or not reliable: realized price and volume (text only), non-US expiry dates, CN's trial registry, quarterly sales by
    drug for 20-F filers; CN's 主营构成 by drug only where the company gives it (BeiGene yes, Hengrui no).
    (b) **The model,** for drug makers with marketed products:
    - each franchise's sales path, from its own history and the consensus, read as volume and realized price where
      disclosed;
    - the loss of exclusivity at expiry, with published erosion rates;
    - the pipeline at risk-adjusted value, net of its costs;
    - new drugs taking old ones' sales.
    No hand-typed per-company assumption (rule 3).
    (c) **Reconciled to the company total** (the second review's): the franchises and the pipeline add up to the
    company's forecast, so launches the consensus already counts aren't valued twice.
    (d) **What the price needs in business terms:** the sales, or the share of the class's combined forecast sales, that
    the price requires. Novo and Lilly are read on one market, with the same assumptions about it.
    (e) It is part of the drug makers' intrinsic value (stage 49), measured on the bench's drug makers like any other
    method.
    Done when:
    - The method and its measurements are in this plan.
    - BACKTEST.md; tests.
    - NVO, LLY, and two drug makers each from CN and HK, rebuilt with page 1 read.
    - The closing steps; the merge question.
    It is the last stage, so there is no next card.

## Kept from the old build
- The fetchers and cross-checks; the history tables; the SEC frames with dead companies; the point-in-time CN panel.
- The backtest snapshots and the stage-1 harness (index funds, costs, month-end frames).
- The event feed's filing rules (events.py), which classify the review's filings. Removed on 2026-10-26, unused since
  stage 2: the feed's market-wide fetch (every build read the latest days' filings of all three markets into
  data/events/, and nothing read the rows), its abnormal-move labels and the old per-stock title fetchers in cninfo.py,
  hkex.py and sec.py. The deep-dive lane's hard-flag rules (now passages.strict) and its quote check; the verdicts
  (veto or confirm with an expiry).
- The DeepSeek notes (folded into the results review); WeChat and PDF delivery; the scoreboard.

## Sources for the method
Stage 40's market-based methods: Bartram and Grinblatt, "Agnostic fundamental analysis works" (JFE 2018; the accepted
version's text in full, its Table 1 and its list of accounts as images, not its other tables) and "Global market inefficiencies" (the October
2019 version of JFE 2021; its text in full, not its tables; China is in it, Hong Kong isn't); Hou, Mo, Xue and Zhang, "Security Analysis: An
Investment Perspective" (NBER 26060, 2019; its introduction to section 3.2, section 3.6, its Table 9 and appendix A.4); Liu, Nissim
and Thomas, "Equity Valuation Using Multiples" (JAR 2002; in full but for the end of appendix B); Cooper and Lambertides, "Optimal equity valuation using multiples: The number of comparable
firms" (European Financial Management 2023; in full but for two of its regression tables). Downloaded with your yes of 2026-12-01 and 12-02 into that session's temporary folder. w26060 was first described to you as the
2021 paper, which was wrong and corrected before you were asked again. Not read, and no choice rests on it: Geertsema and Lu, "Relative Valuation with Machine
Learning" (JAR 2023; Wiley answered 403 and Vlerick's repository dropped the connection). core.ac.uk answered 403 too.
Bhojraj and Lee (2002), Knudsen, Kold and Plenborg (2017) and Rhodes-Kropf, Robinson and Viswanathan (2005) were seen only in others' words, and no choice rests on them.

Stage 39's rates and fades: Levi and Welch, "Best Practice for Cost-of-Capital Estimates" (JFQA 2017; read in full but
for the end of its references); Dessaint, Olivier, Otto and Thesmar, "CAPM-Based Company (Mis)valuations" (the March 2018
working paper, read but for its tables and appendix; published in RFS 2021, not read); Mauboussin and Callahan, "ROIC and
the Investment Process" (Morgan Stanley 2023, read in full but for its last notes); Damodaran's home page (2026-12-01), his
country risk page (January 2026), his March 2026 post on the premium and his January 2026 industry, country and rating
tables (read as data). Not read, and no choice rests on them: McKinsey's "A long-term look at ROIC" and "Balancing ROIC and
growth to build value" (not reachable), Welch, "Simply Better Market Betas" (CFR 2022; downloaded, not needed), the
spreadsheet behind Damodaran's premium, and the papers the studies above cite for the flat return of beta (Frazzini and
Pedersen 2014 among them).

Stage 38's growth model: Theising, Wied and Ziggel, "Reference class selection in similarity-based forecasting of
corporate sales growth" (2022, arXiv 2107.11133; its sections 1-6 were read in the HTML copy, not its tables); the
World Bank's GDP series and the IMF's World Economic Outlook, October 2026 (read as data). Not read, and no choice
rests on them: Damodaran's chapter 33 (probabilistic approaches) and Pástor and Veronesi (2003), neither of which could
be opened without a download; Lovallo, Clarke and Camerer (2012; the abstract), Mauboussin and Callahan's growth tables
for the largest companies (2016; second-hand), and General Motors' 1965 share of world output (a search result).

Stockopedia StockRanks and NAPS (stockopedia.com/academy, "What are the StockRanks", "Strategies for systematic
investors"); AAII Shadow Stock Portfolio (aaii.com/model-portfolios/shadowstockinvesting); Jensen, Kelly and Pedersen,
"Is there a replication crisis in finance?" (JF 2023); McLean and Pontiff (JF 2016); Liu, Stambaugh and Yuan, "Size and
value in China" (JFE 2019); Jansen, Swinkels and Zhou, "Anomalies in the China A-share market" (PBFJ 2021); Asness,
Frazzini and Pedersen, "Quality minus junk" (RAST 2019); Novy-Marx (JFE 2013); Sloan (TAR 1996); S&P DJI, "How smart
beta strategies work in the Hong Kong market". Stage 3: Chan, Jegadeesh and Lakonishok, "Momentum strategies" (JF 1996);
S&P DJI, "Do earnings revisions matter in Asia?" (2017); Asness, Porter and Stevens, "Predicting stock returns using
industry-relative firm characteristics" (2000); S&P DJI's S&P Quality, Value & Momentum Multi-Factor Indices (top 20%
by score, weighted by market value × score; Indexology, 2026-05-28) and "Harnessing multi-factor strategies close to the
core" (2021: the QVM Top 90% indices keep the benchmark's sector weights); Innes, Jain and Ponnala, "Exploring
techniques in multi-factor index construction" (S&P DJI 2021: sector-neutral selection and score-based weighting are
more efficient); MSCI Diversified Multiple-Factor Indexes Methodology (May 2022: value and quality sector-relative,
sectors within ±5% of the parent, each stock within ±2% of its parent weight). Stage 3's redo: Seeking Alpha, "Quant
Ratings & Factor Grades FAQ" (five sector-relative factor grades) and Cumming et al. (University of Kentucky, 2024) on
its record; Gray and Carlisle, "Quantitative Value" (Wiley 2012: the forensic and distress screens, EBIT/TEV, franchise
power); Campbell, Hilscher and Szilagyi, "In Search of Distress Risk" (JF 2008; NBER w12362, Table 4); Greenblatt, "The
Little Book That Beats the Market" (2006: EBIT/EV and return on capital); Loughran and Wellman, "New evidence on the
relation between the enterprise multiple and average stock returns" (JFQA 2011); Stockopedia, "The ValueRank" (P/B, P/E,
P/S, P/FCF, EBIT/EV, dividend yield); 中证红利低波动指数 (H30269) and 恒生港股通红利低波动指数 methodologies; Blitz, Hanauer
and van Vliet, "The volatility effect in China" (JAR 2021); Jegadeesh and Livnat, "Revenue surprises and stock returns"
(JAE 2006); Lakonishok, Shleifer and Vishny, "Contrarian investment, extrapolation and risk" (JF 1994); La Porta,
"Expectations and the cross-section of stock returns" (JF 1996). Stage 5: JPMorgan's and Morgan Stanley's rating
definitions in their research disclosures (Overweight / Neutral / Underweight against the average total return of the
analyst's coverage over 6-12 months; Overweight / Equal-weight / Underweight against the industry coverage over 12-18
months); Blitz and van Vliet, "The volatility effect: lower risk without lower return" (JPM 2007); Baker, Bradley and
Wurgler, "Benchmarks as limits to arbitrage: understanding the low-volatility anomaly" (FAJ 2011).
Single-stock research (2026-11-08): Damodaran, "Investment Valuation" (3rd ed., Wiley 2012), his "simple Ginzu" FCFF
spreadsheet and datasets (pages.stern.nyu.edu/~adamodar: country risk premiums, industry betas, margins,
sales-to-capital, the rating and spread table); Mauboussin and Callahan, "The Base Rate Book" (Credit Suisse 2016) and
Mauboussin and Rappaport, "Expectations Investing" (reverse DCF); Morningstar's equity research methodology (fair value
uncertainty and star bands; the quantitative moat); the Securities Association of China's rating standard in brokers'
disclosures (against the 沪深300 over 6-12 months); the CFA Institute Research Challenge report format; FinRobot (Zhou
et al., arXiv 2411.08804); FinRpt (arXiv 2511.07322); TradingAgents (Xiao et al., arXiv 2412.20138) and
TradingAgents-CN (github.com/hsliuping/TradingAgents-CN); Beneish, "The detection of earnings manipulation" (FAJ 1999);
Piotroski, "Value investing" (JAR 2000); Altman (JF 1968) and his emerging-market score; Bradshaw, Brown and Huang, "Do
sell-side analysts exhibit differential target price forecasting ability?" (RAST 2013); La Porta (JF 1996); Chan,
Karceski and Lakonishok, "The level and persistence of growth rates" (JF 2003).
Stage 16: Graham and Dodd, "Security Analysis" (1934; price over the average earnings of five to ten years); Anderson and
Brooks, "The long-term price-earnings ratio" (JBFA 2006); Gray and Vogel, "Analyzing valuation measures: a performance
horse race over the past 40 years" (JPM 2012); Jegadeesh and Livnat, "Post-earnings-announcement drift: the role of
revenue surprises" (FAJ 2006); Ertimur, Livnat and Martikainen, "Differential market reactions to revenue and expense
surprises" (RAST 2003); Gu, Kelly and Xiu, "Empirical asset pricing via machine learning" (RFS 2020); Chen and McCoy,
"Missing values handling for machine learning portfolios" (arXiv 2207.13071, 2024).
Stage 17: MSCI Quality Indexes Methodology (May 2025, section 3.1.1, buffer rules at 20% of the fixed number of
securities) and MSCI EM 50 Index Methodology (August 2019, section 3.1.1); CSI's index methodologies (the CSI 300's
240/360 buffer); Novy-Marx, "The other side of value: the gross profitability premium" (JFE 2013); Asness, Frazzini and
Pedersen, "Quality minus junk" (RAST 2019); Campbell, Hilscher and Szilagyi (JF 2008, above); Daniel and Moskowitz,
"Momentum crashes" (JFE 2016); Green, Hand and Soliman, "Going, going, gone? The apparent demise of the accruals
anomaly" (Management Science 2011); Shumway, "The delisting bias in CRSP data" (JF 1997).
Stage 17b: Fama and French, "The cross-section of expected stock returns" (JF 1992, p. 429, section I.A); Ohlson,
"Financial ratios and the probabilistic prediction of bankruptcy" (JAR 1980), as summarized by Skogsvik and Skogsvik
(Investment Management and Financial Innovations 2013); Campbell, Hilscher and Szilagyi, "In search of distress risk"
(NBER working paper w12362, July 2006: section 3, p. 17, and the appendix; the JF 2008 article above); Hang Seng
Composite Index methodology (LargeCap, MidCap and SmallCap bands); NAICS (sector 52, Finance and Insurance, apart from
53, Real Estate) and GICS (Real Estate out of Financials, 2016).
Stage 17c: Rouen, So and Wang, "Core earnings: new data and evidence" (JFE 2021); Novy-Marx (JFE 2013, above);
Greenblatt (2006) and Gray and Carlisle (2012, above) for EBIT as operating earnings.
Stage 17d: Asness, "The interaction of value and momentum strategies" (FAJ 1997, Tables 4 and 5); Daniel and
Moskowitz, "Momentum crashes" (JFE 2016; NBER w20439, 2014); Stambaugh, Yu and Yuan, "The short of it: investor
sentiment and anomalies" (JFE 2012; NBER w16898) and "Arbitrage asymmetry and the idiosyncratic volatility puzzle" (JF
2015; NBER w18560); Asness, Frazzini and Pedersen, "Quality minus junk" (RAST 2019, Table 4); Novy-Marx (JFE 2013,
above).

## Decisions kept from the old plan
- Python 3.12 + uv. The old Swift project is archived read-only at ~/Developer/EquitySignalsClawbot-legacy.
- Delivery is 2 messages per keyword: a text summary (at most 4,000 bytes) + a PDF.
- A research request is 3 messages (an acknowledgement, the text, the PDF), one company per message (2026-11-08).
- WeChat bot limits seen in practice:
  - It can only reply after I've messaged it recently; sends failed 9–12 h after my last message.
  - A burst of more than about 3–4 messages fails.
  - So never send more than 3 messages per keyword.
- Order: CN → US → HK.
- AI notes come from the DeepSeek API (OpenAI-compatible) in v1.
- Universe: top 800 per market by market value, after filters.
- Report language: Chinese, with tickers as-is.
- Each market is valued in its own quote currency. There is no cross-market ranking.

## Storage and cleanup (disk must not grow without limit)
- Fetch only what changed:
  - Prices and quotes: daily.
  - Fundamentals: weekly (Sundays), or when a company has newly reported. They change quarterly, not daily.
- Raw responses: data/raw/<date>/. Extract the needed fields right away and keep only the extracted table.
  - Large per-company files (e.g. SEC companyfacts JSON, several MB each) are deleted at the end of the run that fetched them.
  - Everything else under data/raw/ is deleted after 7 days.
- Price history: one compressed file per market (data/prices/<market>.csv.gz), updated incrementally with the latest day. No daily full re-download, and raw kline responses aren't kept. CN also keeps each day's tradable A shares for the same days (data/prices/cn_free.csv.gz, stage 29: date, code, shares; ~1.4 million rows, one request a day, the days before the prices' first dropped).
- Daily snapshot: data/snapshots/<date>/<market>.csv.gz with the computed metrics and scores per stock (~1.4 MB a day
  for the three). Kept 30 days (400 until stage 8): code reads only the newest earlier one (drift alarms, verdicts) and a
  cohort's day, the day after it (the scorecard's 对照组合); the backtest's one (2026-10-18, US and HK) is copied to
  data/backtest/today_snap_<market>.csv.gz. Stage 33 (D7): each market's last snapshot of every finished month is kept
  for good (cleanup.month_ends; ~1.35 MB a month for the three, ~16 MB a year): the only record of the live score's
  inputs as they stood (forward E/P, revisions, EBIT/EV), which the history lacks (S4). The first kept is 2026-10-31.
- Reports: reports/<date>/ (PDF, summary, lists CSVs, review sources; ~3 MB a day) kept 30 days (90 until stage 8): code
  reads each market's newest lists. data/picks.csv (every report's three ratings) is tiny and kept forever.
- The scorecard (stage 8): data/cohorts.csv.gz (each month's cohort: the three ratings, the fund, the 对照组合's names and
  weights; ~9 KB a month) and data/cohort_marks.csv (each group's month-end values, a few KB a year), kept forever,
  outside cleanup's folders.
- Logs: kept 30 days.
- All retention periods are config values.
- `cleanup` runs automatically at the end of every `run`. `cleanup --dry-run` lists what would be deleted and the space it would free.
- After each run, log the total size of data/ + reports/. If it exceeds 2 GB, add a warning line to the report footer.
- Cleanup only ever deletes inside this project's data/, reports/ and logs/ folders.
- Phase 6 estimate (2026-10-17): price files ~33 MB (rolling 385 days), snapshots ~1 MB a day × 400 = ~400 MB, reports ~1.7 MB a day × 90 = ~150 MB, raw ~3 MB a day × 7 = ~20 MB; steady state ~0.6 GB of the 2 GB limit.
- Measured 2026-11-08 (stage 8): data/ + reports/ 1.0 GB, of which data/backtest 869 MB (cleanup doesn't touch it),
  history 21, prices 33, snapshots 18 (16 days), reports 36 (16 days). Snapshots and reports had grown to ~1.4 and ~3
  MB a day, so the old periods would have settled near 1.8 GB; at 30 days ~1.1 GB. The old engines' outputs in
  data/backtest that nothing reads (s1_*, s3_*: 262 MB) and data/events and data/deepdive were deleted at your OK the
  same day: 791 MB after (data/backtest 620), ~0.85 GB at steady state.
- Stage 9 (research): data/research/<market>/<code>/ keeps one stock's extracted tables and its fact sheet (~140-320
  KB; statements, consensus and filing titles reused 7 days, prices, quotes and flows 1 day); a folder not touched for
  400 days is deleted by `cleanup`. data/research/damodaran (~140 KB, refreshed after each January and July update) and
  listings.csv.gz (~330 KB, weekly), and gdp.csv (2 KB, monthly; stage 38). Stage 39: damodaran/premium.csv (a row a month) and the date it was last tried, members_<market>.csv.gz (each market's members and their values, ~12 KB for HK, replaced at each snapshot). Stage 49d: a folder for every member (about 2,000, 20-60 KB each: some 100 MB in all) and kept_<market>.csv (when each was refreshed, for which period); fundamentals/us_statements.csv.gz and cn_revenue.csv.gz are no longer fetched (a copy left there is unread). SEC companyfacts and Damodaran's 22 MB company list are parsed in memory, never
  stored.
- Phase 11, since 2026-11-07: data/passages/<market>/ keeps the passages cut from each periodic report read (a few KB each, at most 45 a day, deleted after 400 days; data/deepdive/ before); filing documents are read in memory and never stored; data/verdicts.csv is tiny.
- History tables (Phase 7, data/history/, kept; cleanup doesn't touch them), for valuations v2/v3 and the backtest:
  - Phase 13: us_frames (SEC frames, every filer's revenue, net income and equity per calendar year 2009-2025, 2.1 MB; new years once, the last two again every 30 days), us_sic (SEC SIC code per filer with $100m+ revenue and per candidate, from the submissions files, once each), cn_sw (申万 classification change history, weekly), cn_annual back to 2009 (was 2015). Backtest only: data/backtest/us_quarterly.csv.gz (every US 10-Q/10-K period by filing date, 878 companies, 1.3 MB; companyfacts read once each and not stored); us_annual also carries R&D from that read (not refreshed).
  - us_annual: one row per company and fiscal year since 2015: revenue, gross and operating profit, net income (also to common and from continuing operations), operating cash flow, capex, dividends paid, diluted shares, equity, preferred, assets, liabilities, shares, in the reporting currency, with the first filing date. From the companyfacts files the weekly SEC fetch reads anyway, plus the newest annual report's XBRL instance (1-40 MB, in memory, never stored) when companyfacts lacks it; Yahoo for the companies SEC has none for (Sundays, every 90 days).
  - cn_annual: 业绩报表 for every fiscal year since 2015 with 扣非 EPS and weighted ROE (each year once; the latest weekly while its reports come in). cn_valuation: close, market value, shares, PE-TTM, PB-MRQ, PS-TTM on the last trading day of every half-year since 2018-12 (one fetch per half-year).
  - hk_results: Eastmoney main indicators since 2015 (amounts in CNY, as in the weekly table), fetched once and topped up from the weekly table.
  - us_monthly / hk_monthly and us_splits / hk_splits: ~11 years of month-end closes as traded and monthly total returns for the candidates, the index and the FX rates own-history P/B needs (HKDCNY=X; the US reporting currencies as <CUR>=X); new months on Sundays.
  - cn_forecasts: the market-wide 业绩预告 table, daily from a week before the newest notice (started with the last 400 days).
  - cn/us/hk_consensus: the consensus table appended once a week with its snapshot date (no longer needed for the
    revisions: stage 3 reads the past estimates from Yahoo and the report archive).
  - Stage 3: cn_reports (every company research report's EPS estimates, one row per report and fiscal year, the last 300
    days, ~0.14 MB, daily top-up); fundamentals/us_trend (next year's US consensus now and 90 days ago, weekly), fundamentals/<market>_rd (stage 37: each
    company's latest fiscal year R&D over revenue, weekly, ~130 KB for the three),
    cn_index (the CSI 300's weights, CN's free-float factors, daily; us_index, SPY's, removed in the redo),
    quotes/hk_yahoo_shares (HK-listed shares, daily); stage 3's redo: fundamentals/cn_yahoo and hk_yahoo (Yahoo's
    trailing EBIT, debt, cash, minorities and liabilities, weekly, ~0.2 MB each);
    a few tens of KB each.
  - data/sent.csv (2026-11-02): date, market, ticker, name and the lists' date of each report's buys sent to you (for
    the "changes" line), a few KB a year, kept. data/picks.csv's rows of the old v3 method (2026-10-17..21, Buy 5 /
    Hold 5 / Sell 5 a market) were bucketed v3 buy / v3 hold / v3 sell in stage 5, so `track` keeps them apart from the
    new Hold and Sell, and the avoid rows (the Sell rule since 2026-10-24) became sell.
  - Stage 4: fundamentals/<market>_profiles (each listed name's Chinese short name and business line; US also Yahoo's
    English sentence and its Chinese line), fetched again after 180 days, a few tens of KB each.
  - Backtest tables (Phase 9, data/backtest, ~0.73 GB, not touched by cleanup and rebuildable with the commands in docs/BACKTEST.md): CN daily returns, closes and turnover 2018-01..2026-10 (one compressed matrix), Eastmoney valuation rows, 业绩报表 since 2009, balance sheets, 业绩预告 since 2017-10, 申万 history, report-archive EPS since 2025-06, the per-market month-end snapshots and v2 inputs, results; Baostock's daily turnover for the CN frames' names (cn_turn.csv.gz, stage 29, 39 MB). The ~2.8 GB of 通达信 packages were parsed in memory and never stored.
  - Measured 2026-10-18: 13.8 MB in all (hk_results 4.8, cn_annual 3.4, cn_valuation 2.6, us_monthly 1.2, hk_monthly 0.9, us_annual 0.6, cn_forecasts 0.4, consensus snapshots 0.06), plus 0.3 MB for 扣非 EPS and ROE in the weekly results tables; growth ~6 MB a year, mostly consensus snapshots and monthly prices. The first build with Phase 7 backfills them once (CN ~10 min; US ~13 min, SEC companyfacts read again for every company plus 1,100 monthly series; HK ~11 min). After that a weekday build adds under 1 s (业绩预告) and a Sunday ~15 s (new months, and re-asking Yahoo for the ~40 HK symbols it has no data for).

## Data sources (free; verify each endpoint while building)

### Drug makers: what is free and reliable (stage 48's check, 2026-12-07; for stages 49 and 54)
Probed with one paced request per source; no model was built. What each market gives:
- **Sales by drug.** US filers: the 10-K's XBRL tags revenue by drug on srt:ProductOrServiceAxis crossed with geography
  (Eli Lilly's 2025 10-K: 84 facts, Mounjaro US $13.65bn, 3 years each); our segment parser (research/segments.py)
  keeps one dimension only, so it reads Lilly's product line as two items (product and collaboration revenue). Foreign
  filers: Novo Nordisk's 20-F tags revenue by drug x segment x geography in ifrs-full (504 facts: Ozempic US DKK
  88.5bn, all DKK 127.1bn in 2025); its quarterly 6-Ks carry no XBRL (text and PDF). Reliable (audited, tagged), free,
  yearly; quarterly only for 10-Q filers. CN: 主营构成 by product is the company's own choice: BeiGene (688235/06160)
  by drug (百悦泽 72.6% in H1 2026), Hengrui (600276) only goods against licence income (许可收入 9.2%, itself a
  one-off source); per-drug sales otherwise only in annual-report text. HK: no XBRL; tables in the annual report PDF
  for some (BeiGene's), none parsed for 三生制药 (01530).
- **Realized price and volume.** Not tagged anywhere: Lilly's 10-K gives the revenue change split into price, volume
  and currency in its MD&A table, Novo its sales growth by product at constant currency in text. Free, but in text:
  reading it needs a parser for each company's table.
- **Exclusivity and patents.** FDA's Orange Book: a monthly zip of products, patents and exclusivity (EOBZIP, 1.1 MB,
  free, no key) for NDA drugs (small molecules and the peptides filed as NDAs: semaglutide, tirzepatide). The Purple
  Book: a monthly CSV of licensed biologics with their exclusivity dates (purplebooksearch.fda.gov's downloads page);
  its patent lists are partial (only those the 2021 law requires). US only: EU and China expiry dates aren't in one free
  table (the companies' annual reports list their key patents' years in text).
- **The pipeline.** ClinicalTrials.gov's API v2: free, JSON, no key, paced. Eli Lilly: 381 active or recruiting studies
  naming it, 238 as lead sponsor (the rest investigators'), 106 phase 3, 103 phase 2, 84 phase 1; interventions by
  generic name or code (tirzepatide 29, orforglipron 17). A molecule's highest phase needs its trials grouped by name,
  and codes change at naming. China's registry (CDE, chinadrugtrials.org.cn) answers with a bot challenge: not usable
  (and getting past it isn't allowed); CN-only trials are partly on ClinicalTrials.gov.
- **Success rates.** Wong, Siah and Lo (Biostatistics 2019; 2000-2015, 41,040 industry development paths): 13.8% of
  programs from phase 1 reach approval (phase 1 to 2 66.4%, 2 to 3 58.3%, 3 to approval 59.0%); by area oncology 3.4%,
  CNS 15.0%, metabolic and endocrine 19.6%, cardiovascular 25.5%, infectious disease 25.2%, vaccines 33.4%. BIO,
  Informa and QLS (2021; 2011-2020, 12,728 phase transitions): 7.9% from phase 1 (phase I 52.0%, II 28.9%, III 57.8%,
  filing 90.6%), hematology 23.9% to urology 3.6%, oncology 5.3%, rare diseases 17.0%. Published tables, typed once as
  constants with their source (not per company).
- **What it means.** Stage 54 can rest on: US and 20-F filers' yearly sales by drug (once the segment parser keeps two
  dimensions), US exclusivity and patent dates, the pipeline by phase from ClinicalTrials.gov, and the published success
  rates. Not free or not reliable: quarterly sales by drug for 20-F filers, realized prices (text), non-US expiry dates,
  CN's trials, and HK's sales by drug except where a report table is parsed. Stage 49 can say of drug makers only what
  these support: a franchise's share of sales and its US expiry year.
- **Eli Lilly's investment record (stage 47's open point).** Its capital spending is tagged
  PaymentsToAcquireOtherPropertyPlantAndEquipment, which sec.TAXONOMIES didn't read, so the annual table had none:
  $1.85bn, $3.45bn, $5.06bn and $7.84bn in 2022-2025, $8.44bn in the nine months to 2026-09 (the 10-Q's figure,
  confirmed). Read since stage 48, after the oil-and-gas tag (EOG: $6.1bn of $6.6bn; its other $0.5bn is the same
  "other" tag, left out rather than counted as the whole). 14 of the bench's 98 US sheets had no capex in their last 3
  years: banks and IFRS filers have none to read; Consolidated Edison, NextEra and Dominion tag theirs under their own
  names (not read: open). The frozen bench reads the old tables; a sheet built since stage 48 reads the new one.

- **Yahoo's inputs and their backups (stage 33, D2).** Yahoo's 403s stopped the US and HK lists on 5 of 13 days
  (2026-11-16..28), each blocked call taking ~60 s. A 403 is now remembered (data/yahoo_blocked.json): every later
  Yahoo call, in the run and in the listener, fails at once until `fetch.yahoo_retry_hours` (3) have passed, when one
  call tries again; each block's start and end go to data/yahoo_blocks.csv, so whether they stop is on record (their
  cause is unproven: the blocks of 11-24..26 came on days with few refreshes). The weekly per-company refreshes (SEC,
  Nasdaq's consensus, Yahoo's fundamentals, HK consensus, the US estimate trend) take the oldest seventh each day
  besides those due (fetch.stale), so a table fetched in one morning spreads over the week; none waits longer.

  | Input (Yahoo) | Used for | Changes a list or a rating? | When Yahoo is blocked |
  |---|---|---|---|
  | US and HK daily bars and dividends (chart) | the price, market value, momentum, volatility, turnover, dividend yield; the trading calendar | yes | Tencent's bars (below), into the same table |
  | US share counts and names (v7 quote) | crosscheck.us_shares' judges, the cards' names | rarely | the last saved (its date in the failed steps): counts and names change slowly, and the screener's and SEC's counts judge beside them |
  | HK-listed shares (v7 quote) | the H-share float behind the sectors' places | rarely | the last saved |
  | FX, `<CUR>=X` (US and HK) | gap companies' figures, estimate and reporting currencies to the quote's | slightly | the ECB's reference rates (api.frankfurter.dev: within 0.3% of Yahoo's for CNY, HKD, EUR, GBP, JPY, AUD, CAD, CHF, SGD on 2026-11-27), else the last saved rate with its date (no TWD, CLP, COP, PEN, KZT, VND) |
  | daily `<CUR>CNY=X` history (HK) | each past report period's rate | no (past days) | its saved days |
  | US estimate trend; HK consensus and reporting currency (quoteSummary, weekly) | revisions; HK forward E/P and the reporting currency; the revenue forecasts beside them are kept but, since stage 49d, unread (a member's own summary has them) | yes | no second free source: Nasdaq's forecasts are EPS only and have no history, Eastmoney's 研报一致预期 has no HK rows (data/history/hk_consensus.csv.gz is our own weekly snapshot of Yahoo's table, fetch.snapshot). The weekly rows stay; a row older than `fetch.trend_max_days` (14) gives no revision (the middle, as any missing component), and the run says how many |
  | fundamentals timeseries (weekly) | US gap companies' figures, EBIT/EV, debt, cash, accruals in every market; US cross-checks | yes | the weekly rows, under the 200-day freshness rule as before |
  | annual results, monthly closes and splits (Sundays) | long-run components, own-history P/B, issuance | slowly | the saved tables (a skipped week) |
  | research: quoteSummary | the street's targets and ratings (shown); US revenue forecasts and an HK line's EPS consensus (the value); HK reporting currency; the profile | value inputs: yes | its cache up to `research.statements` days; older or missing: the profile stays, the rest is left out and said on page 1, and a value input Yahoo alone gives (US revenue forecasts, an HK line's consensus that isn't its A line's, CN revenue forecasts where Eastmoney has none) gives 不评级 with the reason (facts.unavailable). An HK reporting currency comes from the daily build's saved consensus table, else the report stops and says so. A second source of US revenue forecasts needs a free key (your account): Equibles' analyst-estimates API (100 calls a day; its AAPL page showed FY2027 revenue 528.24B from 34 analysts on 2026-11-29, TSMC's in TWD) or Alpha Vantage's EARNINGS_ESTIMATES (25 a day; its demo call gave IBM's 2026-27 revenue, 24 analysts). A research report needs one call. Equibles is wired (research/us.equibles, used only while Yahoo's summary is missing); your key is in the main checkout's .env since 2026-11-30, and a call that day read NVDA's FY2027 and FY2028 revenue (423.8bn, 726.2bn USD) |
  | research: annual and trailing timeseries | the statements' second source (an HK REIT's only one); a 20-F filer's TTM | the REIT's, the TTM | left out of the cross-check and said; a REIT gets no statements (says so); the TTM falls back to the last fiscal year, as before |
  | research: daily, monthly, dividends, splits | the price and its date, returns, 52-week range, beta, own-history multiples, dividend history, every year's shares on today's basis | yes | Tencent's bars (fetch/tencent.research): 2 years daily, ~11 years of raw monthly closes; dividends and splits from the daily bars only (monthly bars can't be read for them: an additive series with years of dividends taken off makes ordinary months look like splits, the stage review's 00388); older splits from the daily build's saved split table where the company is in it, older dividends left out and said on page 1 |

  Tencent's bars (web.ifzq.gtimg.cn, fetch/tencent.py): `fqkline` raw bars as traded by date range, `usfqkline` /
  `hkfqkline` / `fqkline` forward-adjusted ones (the last `count`, dates ignored); at most ~1,000 bars a call ("limit
  error" above); a US symbol needs its exchange suffix (NVDA.OQ, BRK.B.N: the quote's field 2). The adjusted series
  divides by a factor for most US names and subtracts each dividend for HK, CN and some US names (TSM): parse_bars picks
  the model per series, reads an event day where it breaks, and otherwise takes the raw closes' return. A raw bar
  names its corporate action as text (每股分配0.27美元, 每1股拆分成2股, 末期息2.93港元), so a stock's adjusted bars are asked
  for only when one is in its window. Tencent throttles the bars: on 2026-11-29 the raw-bars endpoint answered 501 (a
  challenge page) after ~600 calls in 110 s, lifted after ~9 minutes, and closed again after ~300 calls at 0.6 s and
  stayed closed for over 25 minutes; the adjusted bars and the batch quotes (qt.gtimg.cn) kept answering. So the daily
  backup (tencent.update_prices) takes the latest day from the batch quotes (60 stocks a call, ~20 calls a market:
  price, previous close, volume) for every stock whose stored bars end the trading day before and whose quote's
  previous close is its stored close (no gap, no corporate action, quoted_day); the index's day comes from its bars,
  else its quote the same way. Only the others take bars, one call at a time at 1.5 s, and the first 501 stops the bars.
  A stock still without the day is left out of the ranking (rule 5) and named in the report's line while they are at
  most 5% of the market; more, and the market isn't built (its lists stand), as before. A multi-day gap needs bars for
  every stock: a market behind by more than a day can take several runs (each keeps what it got). The days a backup
  wrote are listed in data/prices/<market>_backup_days.txt, and when Yahoo answers again its bars replace them for every
  stock (dividends too). A quote's previous close moves on an ex-date in HK: all four HK ex-dates of 2026-11-27
  (06181, 09979, 03319, 01830) showed the adjusted previous close, equal to Yahoo's (06181: 266.80 to 245.75, a 21.05
  dividend), so those stocks went to their bars. The US had no ex-date that day: unseen there (if a US quote's
  previous close doesn't move, that day reads as an ordinary one until Yahoo's bars replace it).
  Verified 2026-11-29 against Yahoo's stored rows (2025-11..2026-11-27):
  - US (NVDA, AAPL, C, APH, CTVA, MSGK, BRK.B, TSM, GOOGL, JPM, KO, MNST): closes identical; volumes in shares,
    within Yahoo's rounding; 12-month total returns within 0.04 points on 11; CTVA 0.19 points lower (Tencent lacks its
    2026-03-02 dividend). Splits identical (APH and MNST 2.0, CTVA's spin-off 6.665, MSGK's 1.328). Dividends are as
    then traded (APH's before its split are twice Yahoo's split-adjusted ones; research puts them on today's basis) and
    read from a 2-decimal factor, so a US amount is within ~2 cents (AAPL 0.274 vs 0.27); TSM's ADR dividends are 2-4%
    below Yahoo's (0.80 vs 0.835).
  - HK (00700, 00005, 00016, 03636, 02299, 00941, 01398, 09988, 00388, 02318): last closes identical; dividends equal
    to Yahoo's to 0.1%; 12-month returns identical on 7. On half-day and holiday-eve sessions (12-24, 12-29, 12-31,
    01-02, 02-16, 02-20) Tencent's close is one tick from Yahoo's, which the next day undoes. 00005 +0.6 points: Yahoo
    lacks HSBC's dividend of 2025-11-06 (Tencent's is right; Yahoo's HSBC dividends were already known wrong). 09988
    +0.4 points (06-10's dividend 1.027 vs 1.030 with that day's close). 03636 -1.1 points: its 5-for-2 split of
    2026-10-15 came with a dividend that day, which Tencent's adjusted series doesn't carry. 02299's 1-for-2
    consolidation and 03636's split read as Yahoo's (0.5, 2.5).
  - Indexes: us.INX and hkHSI equal ^GSPC's and ^HSI's closes (61 days). CN (688795, 600519): identical to Yahoo's
    research bars, 600519's three dividends found.
- CN (changed in Phase 2, see below):
  - Universe and quotes: Eastmoney datacenter daily valuation table RPT_VALUEANALYSIS_DET (close, total market value, total shares, PE-TTM, PB-MRQ, industry BOARD_NAME = the same industry field as clist f100).
  - Quarterly results for all A-shares: Eastmoney datacenter 业绩报表 RPT_LICO_FN_CPD; debt/assets from RPT_DMSK_FN_BALANCE; cash dividends from RPT_SHAREBONUS_DET.
  - The score's EBIT (stage 28): RPT_F10_FINANCE_GINCOME (the general income statement) filtered by REPORT_DATE and the A-share type, market-wide (~5,800 rows, ~12 pages, ~17 s a period): 营业利润, 投资收益, 公允价值变动收益, 财务费用's interest expense and income, a finance subsidiary's 利息收入, 利润总额; the last 5 report periods fetched (older files kept, ~0.9 MB a year, as cn_results), as cn_ebit_<period>.csv.gz (~0.2 MB each), refreshed with the results (daily while a period is open, else weekly).
  - Analyst consensus EPS for the next three fiscal years: Eastmoney datacenter 研报一致预期 RPT_WEB_RESPREDICT (one market-wide table, refreshed weekly).
  - History (verified in Phase 7, 2026-10-18): RPT_LICO_FN_CPD has DEDUCT_BASIC_EPS (扣非 EPS) and WEIGHTAVG_ROE for every report period back to 2015 (4,329 rows for 2015-12-31, ~5,580 recently); both are also in the weekly quarterly tables, which give the TTM 扣非 EPS (eps_deduct_ttm in the snapshot; there is no 扣非 profit amount). RPT_VALUEANALYSIS_DET filtered by TRADE_DATE has the whole market from 2018-12-28 (3,354 rows) and nothing for 2016-06-30; non-trading days return no rows. 业绩预告 RPT_PUBLIC_OP_NEWPREDICT filtered by NOTICE_DATE or REPORT_DATE: one row per stock, period and indicator (PREDICT_FINANCE_CODE 004 net profit, 005 扣非 net profit, ...), with the amount and year-on-year ranges, PREDICT_TYPE (预增, 扭亏, 略减, ...) and last year's figure; ~14,300 rows in 13 months.
  - Price history and turnover: 通达信 official daily packages, www.tdx.com.cn/products/data/data/g4day/<YYYYMMDD>.zip (whole market in one ~2.7 MB file per day). Returns are chained as close ÷ exchange prev-close, which is ex-rights adjusted (checked on ex-dividend days).
  - Tradable shares by day (stage 29, the base of Sell's share turnover): Eastmoney's RPT_VALUEANALYSIS_DET, FREE_SHARES_A, the whole market in one request a day (pageSize 5000), every trading day kept back to 2018. Equal to Baostock's turnover base (volume ÷ turn) within 0.04% on 1,773 names on 2026-11-27; the share turnover is the 通达信 package's volume over it. Volume alone, with one share count over the year, isn't enough: on the history's 93 month ends it ranks the 400 largest at a correlation of 0.90 with the share turnover's ratio and changes 1.4 of the 10 Sells a month (BACKTEST.md section 32), lock-up expiries and placements being common among A-shares listed a few years.
  - Total shares a year ago (stage 30, net share issuance): the same table's TOTAL_SHARES on the trading day on or before today less 365 days, the whole market in one request when that day moves (data/fundamentals/cn_shares_ago.csv.gz, 44 KB). Today's count is the quotes'. The bonus shares between come from cn_dividends (RPT_SHAREBONUS_DET's BONUS_IT_RATIO, ex-dates in the last ~13 months). For the history the month-end totals from the same table and RPT_SHAREBONUS_DET since 2017 (data/backtest/cn_bonus.csv.gz, 4,635 issues, 24 KB).
  - US and HK share counts for net issuance (stage 30) come from tables already kept: SEC's annual history (data/history/us_annual.csv.gz: year-end shares, diluted averages) with Yahoo's splits, and Eastmoney's HK main indicators (data/history/hk_results.csv.gz: profit and basic EPS per report) with Yahoo's splits. The backtest's published factors for stage 30's measurement check, downloaded by hand once (data/backtest/published/, 3 MB): AQR's Quality-Minus-Junk-Factors-Monthly.xlsx (read with openpyxl, the backtest group only) and Kenneth French's F-F_Research_Data_5_Factors_2x3_CSV.zip.
  - A/H pairs: the Eastmoney AH list.
  - 10-year yield: the ChinaBond 10-year yield as republished in Eastmoney datacenter RPTA_WEB_TREASURYYIELD (EMM00166466).
  - Not used (2026-10-17): the push2 list API (clist) and push2delay dropped every connection after ~25 requests; Eastmoney kline is the same push2 family; Tencent's adjusted kline adds dividends instead of compounding them (understates momentum); yield.chinabond.com.cn timed out.
  - 扣非 net profit per quarter (stage 1, verified 2026-10-24): Eastmoney datacenter 主要财务指标
    RPT_F10_FINANCE_MAINFINADATA (pages of 50: 100 or more is refused as 9701 since 2026-12-02) filtered by
    REPORT_DATE and the A-share types: KCFJCXSYJLR (year-to-date 扣非 net
    profit, CNY) with the first NOTICE_DATE, ~6,500 rows a quarter back to 2015 (99.4% filled for 2026-06-30), ~22 s a
    quarter. data/history/cn_deduct.csv.gz (2.9 MB, 2015-03.., and each December 31 from 2009: stage 6, the
    long-run figures' annual 扣非, ~3,000-5,400 rows a year), each period once, the open one daily.
  - Announcements: CNINFO. Phase 11: the same query without a stock gives the whole market per day (Method 14); periodic reports by category (category_ndbg_szsh, _bndbg_, _yjdbg_, _sjdbg_); PDFs at static.cninfo.com.cn, text by pypdf (most read; some A+H issuers' PDFs have fonts without a Unicode map).
  - Second source for the quotes (Phase 12, verified 2026-10-19): Tencent qt.gtimg.cn, 60 codes per call, GBK, fields split by ~: 3 price, 4 previous close, 30 time (YYYYMMDDhhmmss), 39 PE-TTM, 45 total market value (100m CNY; 44 is the float value), 46 P/B, 73 total shares. Daily for the 1,200 largest A-shares (20 calls, ~1 s); 1,197 answered. Price, market value and shares matched Eastmoney's quote table exactly for all 800 of the universe.
  - 申万 industries for daily use (Phase 13, verified 2026-10-19): swsresearch.com's change-history file (codes only; the 31 level-1 names of the 2021 scheme are fixed), weekly with curl (its certificate chain isn't in Python's trust store); every one of the 791 CN stocks matched, and Eastmoney's BOARD_NAME (the 申万 level 2 name) maps to one level 1 for all but 5 names.
  - Research reports for the revisions (stage 3, verified 2026-10-26): reportapi.eastmoney.com/report/list, qType 0,
    100 a page at most one call per 2 s (Referer data.eastmoney.com): stock code, broker, publish date and
    predictThisYearEps / NextYear / NextTwoYear, labelled by the year the page is read in (a 2025-06 report read in 2026
    shows its 2026 and 2027 estimates; earlier years are blank), so the year is fixed when read. ~90 reports a day;
    the first read of 300 days took 88 pages. Its broker counts are a third to a half of 研报一致预期's analyst counts
    (which count analysts over a longer window), so 3+ brokers at both dates covers ~30% of the 800 (44% of the
    largest 300). Bonus shares: RPT_SHAREBONUS_DET's BONUS_IT_RATIO (送转 per 10 shares), with the dividends.
  - CSI 300 weights (stage 3, verified 2026-10-26; since the redo only CN's free-float factors, "Lists"): CSI's month-end file
    oss-ch.csindex.com.cn/static/html/csindex/public/uploads/file/autofile/closeweight/000300closeweight.xls (300 rows,
    weights in %, the date first), read with xlrd. Banks are 12% of the CSI 300 against 24% of the largest 300's total
    market value (state holdings aren't free float), 石油石化 1.7% against 7.4%.
  - Backup: the Tushare token in .env.
  - The a-stock-data skill documents many CN endpoints.
  - Backtest (verified in Phase 9, 2026-10-18): 通达信 packages exist from 2021-08-13; RPT_VALUEANALYSIS_DET has every trading day from 2018-01-02 (pageSize 5000: one request a day; CHANGE_RATE = close ÷ ex-rights prev-close, identical to the packages), but only for companies still listed (delisted ones are dropped from it and from 业绩报表); 业绩报表 back to 2009; the 申万 change history (swsresearch.com xls; Python's TLS client is refused, curl works); the research-report archive (reportapi report/list) pages to the end, but its predict*Eps fields are relative to today (2019-2023 reports have none, 2024 reports only FY2026); RPT_RES_PROFITPREDICT and RPT_WEB_RESPREDICT hold the current years only; CNINFO's market-wide query stops after ~80 pages a day; the Tushare token has no API access.
- US (verified in Phase 4, 2026-10-17):
  - Universe: the Nasdaq screener, api.nasdaq.com/api/screener/stocks?tableonly=true&download=true (every NASDAQ/NYSE/AMEX listing in one call: price, market value, sector, industry). Its market value is company-wide on every share class and ADR, so shares = market value / price; its price can lag Yahoo by a day, so market value is rescaled to Yahoo's close and a stock whose screener price matches none of Yahoo's last 3 closes within 1% is dropped. Share counts (2026-10-25, crosscheck.us_shares): the screener's count is wrong at times (Monster's 2:1 split of 2026-08-11 counted 3:1, Cboe 7% high) and adds Up-C units and voting-only classes that the parent's profit and book leave out (Carvana, TKO, Symbotic, Blue Owl: 30-370%; Ferrari's special voting shares, On's class B). So before the universe is cut, three counts in the listed security's units (an ADR's depositary shares) are judged by the filings: the screener's and Yahoo's two quote counts (v7 quote, 11 calls a day: impliedSharesOutstanding, every class, as Alphabet's three and Berkshire's in B shares; sharesOutstanding, the listed class, as an Up-C's class A). The judges, in the filer's units, × Yahoo's splits since: SEC's basic weighted-average shares of the latest quarter (the EPS denominator) and the latest 10-Q/10-K cover count; for filers with neither (20-F filers), the last annual EPS denominator, only where Yahoo's two counts agree (Itau's 20-F tags one class's count: half the company). The screener's count stands when a judge is within 5% of it (often it is the cover's, newer than the quarter: Gartner's buyback, the shares Martin Marietta and Public Storage issued in acquisitions since); else the first Yahoo count a judge is within 5% of is used; else, more than 20% off every other count, the stock is dropped (rule 5). Yahoo's statement count (OrdinarySharesNumber) is no judge: it leaves out AB InBev's restricted shares, sums Blue Owl's Up-C classes, puts Berkshire in A shares and CME in thousands, and a version that used it set Martin Marietta and Public Storage back to July. Why the parent's count: the published value research's market equity is CRSP's shares of the listed classes (summed across classes, as for Alphabet and Berkshire) against Compustat's parent earnings and common equity, with S/P on consolidated revenue over that market value; an Up-C's unlisted units aren't in it. Not settled, the screener's count stands: an Up-C without an SEC count (Ares: its filings tag the counts per class only, which companyfacts leaves out, and its two Yahoo counts look like Berkshire's; the per-class counts are only in the 10-Q's XBRL instance) and a dual-listed company (Rio Tinto: the screener's is the plc's, the profit the group's). The Eastmoney list (push2 clist) is blocked, as for CN. The 1,100 largest ordinary shares are kept up to date (config `us_candidates`).
  - Company names (2026-11-02): Yahoo's v7 quote longName, read in the daily share-count call (no extra request;
    1,090 of the 1,100 candidates), else the screener's (nasdaq.named). About 20 of the 794 screener names carried
    share-class, registry or domicile words or errors ("Bank Nova Scotia Halifax Pfd 3", "Kimco Realty Corporation
    (HC)", "Mizuho Financial Group Inc. Sponosred ADR (Japan)", "Marsh", "DBA Sempra", "Generac Holdlings Inc"), which
    the cards showed and the review's prompt read as facts: the DeepSeek note on BNS, a Hold, called its common share
    a preferred one. Yahoo's shortName repeats the screener's, so longName. Verified 2026-11-02 on BNS ("The Bank of
    Nova Scotia"), BRK-B, GOOGL, RY, TD and the 20; the four partnerships still end in LP / L.P., so they still can't
    be bought. A cached review is now redone when the name it was written for changes (review.valid).
  - Trailing-12-month fundamentals: SEC companyfacts (data.sec.gov/api/xbrl/companyfacts), 4 at a time, at most ~8 requests/s, User-Agent = SEC_USER_AGENT from .env; refreshed weekly per company (~5 min for 1,100). Files are 1-8 MB: they are parsed in memory and never written to disk. TTM = year-to-date + last fiscal year - same YTD a year earlier (the CN formula), or, after an annual report for less than a year (a fiscal-year change's transition period, a merger's successor stub), the fewest reported periods added and subtracted end to end that span the 12 months (not otherwise: L3Harris tags its fiscal-year revenue with Q4's dates); growth = TTM vs the TTM a year earlier. Concepts are merged per period in a preference order because companies switch tags between filings, with three rules from the Phase 12 cross-checks (2026-10-19), also in the annual history: revenue is chosen per period, because companies also tag parts of it with its concepts (ASC 606 fee revenue at M&T, AmEx and SoFi, Blue Owl's "Revenues", Zions' non-interest revenue subtotal) and totals before intersegment eliminations (Williams' ASC 606 total, Hasbro's "Revenues"): the concept within 5% of what the income statement implies (gross profit + cost of revenue, else operating income + total costs and expenses), else the largest concept (REITs' rent: OperatingLeaseLeaseIncome), and for banks net interest + noninterest income when larger; a 12-month figure comes only from a 10-K (Comfort Systems' Q1 2026 10-Q tagged Q1 2025 revenue as the 2025 year); equity and net income are the parent's: the total including minorities less MinorityInterest when only the total is tagged (AT&T, Carlyle, TPG, Royalty Pharma), ProfitLoss less the minorities' share when NetIncomeLoss is missing (Invesco). Stage 17c: also trailing operating income (OperatingIncomeLoss, op_ttm), the score's US EBIT ("The score", EBIT/EV); the table is read again for every company once when it has no op_ttm column.
  - Gaps (changed in the Phase 4 review; freshness: 200 days, 300 for half-year reporters): Yahoo fundamentals-timeseries (ws/fundamentals-timeseries/v1/finance/timeseries), one call per company, weekly, for companies SEC can't cover: no recent us-gaap 10-Q/10-K (foreign filers), no CIK, or a missing field (e.g. MLPs report partners' capital). It gives TTM revenue / profit / gross profit / operating cash flow and the balance sheet in the reporting currency; growth is TTM vs the TTM a year earlier, else the fiscal year a year earlier, else the same quarter a year earlier, else the last two fiscal years (semiannual reporters). 259 of 262 gap companies covered on 2026-10-17 (~80 s); 796 of the top 800 have complete data. Changed in Phase 12: fetched weekly for all 1,100 candidates (gap companies first), as the second source of the cross-checks, with NetIncome (before preferred dividends) and OrdinarySharesNumber added; ~5 min the first time. Stage 3's redo (verified 2026-11-01): also EBIT (trailing), TotalDebt, CashCashEquivalentsAndShortTermInvestments and MinorityInterest (latest quarter, else year), for EBIT/EV and the distress probability (GM: EBIT 5.2bn, debt 128.7bn with GM Financial's, cash 27.8bn); the same call for CN (600519.SS / 000001.SZ, the 1,200 largest A-shares) and HK (the 1,200 candidates) into cn_yahoo / hk_yahoo, weekly, ~12 min each the first time. Yahoo's A-share series were current on 2026-11-01 (600519 to 2026-06-30, 300750 to 2026-09-30); a series older than the freshness rule leaves EBIT/EV out for that stock.
  - Not used: FMP's free key. It served 7 of 184 gap companies (402 "premium" for ASML, NVO, SAP, AZN, SHEL, HSBC, TM, RY...) and stops at ~250 calls a day, which dropped 168 of the top 800.
  - Annual history (Phase 7): the same companyfacts files, forms 10-K, 20-F and 40-F, in us-gaap or ifrs-full: 20-F filers such as TSM and NVO report in ifrs-full (NVO has no ProfitLossAttributableToOwnersOfParent: ProfitLoss and Equity instead), ASML and BABA in us-gaap. One currency per company: the taxonomy and currency of the latest annual profit, then the one with the most years (TSM: TWD; its USD convenience figures cover the same years but appear only once each), so a filer that changed basis is read on its current one: Toyota and Sony moved to IFRS in fiscal 2021, Atlassian and Celestica to us-gaap 10-Ks, Diageo, Genmab and Rentokil from GBP/DKK to USD, YPF from ARS and Nebius from RUB (Yandex) to USD. The years before the current basis's first come from the other taxonomy in the same currency (Toyota's us-gaap years to 2020); years in another currency are left out. A year's filing date is its first report on any basis. Each fetch replaces the company's rows, so a dropped basis leaves none behind. companyfacts lacks some annual reports whose XBRL is filed (found 2026-11-14: 52 of the 792 names, mostly 20-F filers, TSMC's and Itau's 2025 among them, and Clorox's 10-K for fiscal 2026): when a company's latest annual year in it ended more than 380 days ago (sec.NEXT_REPORT; 485, a year and a 20-F's 4 months, until stage 53), the submissions list names the newest 10-K/20-F/40-F and its XBRL instance (`*_htm.xml`, read in memory, facts without dimensions) adds that year and its comparatives (sec.complete). Not read: Deutsche Bank tags its 2024-2025 group figures only under a legal-entity dimension (dei:LegalEntityAxis, besides the parent bank alone), which companyfacts leaves out too; its history ends in 2023. Companies SEC has no annual history for: Yahoo fundamentals-timeseries annual types (4-5 years).
  - Monthly prices (Phase 7): the Yahoo chart API with interval=1mo and events=div,split over 11 years, for the candidates, ^GSPC and FX (<CUR>=X). Yahoo's closes are split-adjusted (NVDA Nov 2015: 0.79); they are stored as traded (× later split ratios: 31.72) to match the book value per share reported then, and monthly returns come from adjclose. Bars start at local midnight, and the current month appears twice (month start and last trade): only complete months are kept.
  - Analyst consensus EPS (added in Phase 4, for the forward lens and check 2): Nasdaq api/analyst/<symbol>/earnings-forecast, the first three fiscal years not yet reported; analysts = estimates behind next year's EPS. 2-4 s per call, so 4 at a time, weekly (~13 min for 1,100).
  - Revisions (stage 3, verified 2026-10-26): Yahoo quoteSummary modules=earningsTrend for the 1,100 candidates, weekly
    (~7 min): the +1y period's avg, numberOfAnalysts, earningsCurrency and epsTrend's 90daysAgo (the same fiscal year:
    MU's +1y is FY2028, 162.9 then and 206.9 now, while its 0y FY2027 was 153.9 then). epsRevisions counts up and down
    revisions for 7 and 30 days only (90 days is blank).
  - S&P 500 weights: SPY's holdings file was read in stage 3's first version; removed in the redo (US free float ≈ total value by sector).
  - Price history and dividends: the Yahoo chart API (v8/finance/chart), one call per stock, incremental. It answers 429 to a full browser User-Agent but works with "Mozilla/5.0". Returns come from the adjusted close inside each response (splits and dividends included), stored as close + implied prev_close like the CN table. Index: ^GSPC (stored as SPX). The fetch updates every stock behind the newer of the index's and the largest candidate's latest day; the trading days (the screen's last day, momentum and volatility) are the days with prices for at least half as many stocks as the busiest day, in every market (2026-10-21 fix: Yahoo's ^HSI skipped 2026-10-20).
  - 10-year yield: FRED DGS10 (FRED_API_KEY).
  - FX for gap companies reporting in another currency: Yahoo "<CUR>=X" (21 currencies on 2026-10-17; ECB rates via frankfurter have no TWD, CLP, COP, PEN or KZT).
  - Headlines: the SEC filing list (data.sec.gov/submissions), see Method 8.
  - Base-rate panel (Phase 13, verified 2026-10-19): SEC frames data.sec.gov/api/xbrl/frames/us-gaap/<concept>/USD/CY<year>[Q4I].json, one concept's figure for one calendar year from every filer, dead companies included (CY2016 net income: 6,779 filers); ~1 MB each, 9 concepts a year (revenue concepts, NetIncomeLoss / ProfitLoss, StockholdersEquity at the year end, which 10-Q balance sheets fill for other fiscal years). SIC codes from data.sec.gov/submissions (0.1-1 MB each, read once per filer). Foreign filers report in IFRS and aren't in the us-gaap frames; their SIC code still comes from submissions.
  - Market-wide filings (Phase 11; unused since the market-wide feed was removed on 2026-10-26): SEC full-text search efts.sec.gov/LATEST/search-index?forms=...&startdt=&enddt=&from= (100 a page, `items` per 8-K, the document path in `_id`); filing documents at www.sec.gov/Archives/edgar/data/<cik>/<accession>/<document>.
  - Segments (research, verified 2026-11-13): the latest 10-K / 20-F / 40-F's extracted XBRL instance
    (www.sec.gov/Archives/edgar/data/<cik>/<accession>/index.json lists it as <name>_htm.xml, 1-11 MB) and the filing's
    MetaLinks.json (labels, 1-2 MB, the same layout whether a filer's labels sit in a linkbase or in its schema:
    Microsoft's); both read in memory, never stored; ~4 s a company. companyfacts and the frames carry no dimensions.
- HK (verified in Phase 5, 2026-10-17):
  - Company list: Eastmoney datacenter RPT_HKF10_INFO_ORGPROFILE (every HK profile: name, ORG_CODE, industry, GICS-style industry type, organisation type, listing date; ~7,000 rows incl. delisted names, weekly). The Eastmoney list (push2 clist, fs = m:128+t:3,m:128+t:4,m:128+t:1) is blocked, as for CN and US.
  - Results: Eastmoney datacenter RPT_HKF10_FN_MAININDICATOR, one market-wide table filtered by report date (periods ending in the last ~2.2 years, ~12,500 rows; weekly, daily in March, April and August): year-to-date revenue and profit, growth (in the reporting currency, like Eastmoney's CN 业绩报表), BPS, gross margin, operating cash flow, debt/assets, issued shares, and Eastmoney's market value, PE-TTM and PB for the candidate list and the consistency checks. The 1,200 largest ordinary shares by that market value are kept up to date (config `hk_candidates`). TTM = year-to-date + last fiscal year - same period a year earlier, on each company's own fiscal year (the row's start date: March, June... year ends).
  - R&D shares (stage 37, verified 2026-11-30; fetch/rd.py, weekly): CN datacenter RPT_F10_FINANCE_GINCOME filtered by REPORT_DATE
    and SECURITY_TYPE_CODE "058001001" without a SECUCODE (RESEARCH_EXPENSE, TOTAL_OPERATE_INCOME: 6,735 rows for 2025, 6,277 with R&D; none is 0); HK RPT_HKF10_FN_INCOME_PC's items 研发费用 / 研究及开发费用 beside 营业额 / 营运收入 / 经营收入总额
    (799 of 2,939 companies have an R&D line; the others are unknown); US SEC frames, the largest of
    ResearchAndDevelopmentExpense, …ExcludingAcquiredInProcessCost and …SoftwareExcludingAcquiredInProcessCost for
    CY2025, over us_frames' revenue (2,018 of 4,700 tickers). Stage 39: the same page's `yctj_list` gives the panel's revenue forecasts (a stock no analyst covers still has the list, with its past years: 601698 on 2026-12-01, so a page without it keeps the saved row) for valuing CN's members (eastmoney.update_revenue, a seventh of the 1,200 largest stocks a day, until stage 49d, whose refresh reads each member's own panel; 674 of 714 had forecasts on 2026-12-01, no refusal at 1.2 seconds apart). Damodaran's home page (pages.stern.nyu.edu/~adamodar/New_Home_Page/home.htm) gives the month's implied premium in a sentence, with the Treasury yield it is over and his other measures; when it can't be read, the last saved one stands, with its date. Until stage 49d the weekly SEC step also kept each filer's statements from the companyfacts it reads (no statements for Exxon and Canadian National). Dated broker forecasts (stage 37): the F10 ProfitForecast page's
    `ycmx` rows (PUBLISH_DATE, ORG_CODE, EPS and PARENT_NETPROFIT by estimated year, no revenue; up to 30 rows seen); its
    `jgyc` row 近六月平均 repeats RPT_WEB_RESPREDICT's consensus, so that is a plain six-month average.
  - The score's EBIT (stage 28): RPT_HKF10_FN_INCOME_PC (one row per item) filtered by REPORT_DATE and STD_ITEM_NAME (除税前溢利, 融资成本, 利息收入, 应占联营公司溢利, 应占合营公司溢利), market-wide: one row per company and report in hk_ebit.csv.gz (~0.24 MB, 800 days kept). The periods of the last 400 days are refetched (~70 pages, ~90 s; 800 days the first time) when the main indicators are: weekly, daily in March, April and August. Amounts in CNY at each period end's rate, like the main indicators: back to the reporting currency, then HKD at today's rate (universe.hk_fundamentals).
  - History (Phase 7): the same table since 2015-01-01, ~70,000 rows (140 pages), also ROE_AVG and BASIC_EPS (added to the weekly fetch too). Its TOTAL_MARKET_CAP, PE_TTM and PB_TTM are today's values on every row, not history, so the history table leaves them out. Monthly prices as for US (0700.HK, ^HSI), plus HKDCNY=X, since book values are in CNY.
  - Its amounts are all in CNY, converted at each period-end rate (HSBC and AIA at 7.0288 CNY per USD for FY2025), and no field names the reporting currency. About 30% of HK companies report in HKD or USD; with the 2026 RMB move, reading their amounts as CNY at today's rate would overstate profit and book by 2-6%. So each row goes back to the reporting currency (Yahoo's, below) at that period end's rate (Yahoo '<CUR>CNY=X' close, ~0.5% from Eastmoney's rates), the TTM is summed there, and converted to HKD at today's rate.
  - Not Yahoo fundamentals-timeseries: its HK trailing series stops at December 2025 for 563 of 1,154 candidates (half-year interims are missing), so the TTM would be six months stale.
  - HK-listed shares (stage 3, verified 2026-10-26): Yahoo's v7 quote sharesOutstanding is the listed class (ABC's 30.7bn
    H shares of 350bn, ICBC's 86.8bn of 356bn; Tencent's one class), daily, 12 calls; the parent's weights are these
    shares × price.
  - Consensus EPS and the reporting currency: Yahoo quoteSummary earningsTrend + earnings (this and next fiscal year, last year's actual, analyst count, estimate currency; financialCurrency), one call per stock, weekly (~8 min for 1,200); it needs Yahoo's A3 cookie (from fc.yahoo.com) and the crumb for it. Eastmoney's RPT_WEB_RESPREDICT has no HK rows. 384 of the 1,200 candidates have 3+ analysts (2026-10-17). Phase 12: the same call also asks for defaultKeyStatistics and summaryDetail (book value and trailing EPS per share in HKD, impliedSharesOutstanding, mostRecentQuarter) for the cross-checks; a table without them is fetched again for every stock once (~8 min). Stage 3: also the +1y
    estimate 90 days ago (epsTrend), for the revisions; fetched again for every stock once on 2026-10-26 (~16 min).
  - Price history and dividends: the Yahoo chart API (symbol 0700.HK), as for US, with the same trading-day rule; index ^HSI (stored as HSI). ~9 min for the first 385 days of 1,200 stocks.
  - 10-year yield: hkgb.gov.hk daily closing reference pricings workbook (HKD_DailyClosingReferencePricings_IBPandGSBP.xls, benchmark 10-year), read with xlrd. The HKMA API (api.hkma.gov.hk, IBP/GSBP) stops at June 2026 (monthly bulletin) and answered 405 after ~7 quick calls.
  - Issuer ids for the dedupe: ORG_CODE from the HK profiles above, the CN quotes (RPT_VALUEANALYSIS_DET) and Eastmoney RPT_USF10_INFO_ORGPROFILE (every US ticker, weekly).
  - Board lots (stage 1, verified 2026-10-24): HKEX's List of Securities,
    www.hkex.com.hk/eng/services/trading/securities/securitieslists/ListOfSecurities.xlsx (one sheet, inline strings,
    read with zipfile and ElementTree; no Excel package): stock code, category, board lot (it also lists short-sell eligibility,
    unused: the old stage 3's 可做空 label was dropped). 2,817 equities; weekly into data/fundamentals/hk_lots.csv.gz.
  - Headlines: HKEXnews titleSearchServlet.do with the stockId from activestock_sehk_c.json. Phase 11: stockId -1 with a one-day range returns all of a day's filings in one call (rowRange 5000); t1code 40000 (lang en) lists a stock's annual and interim reports, each with its tier-two categories in LONG_TEXT's bracket (tiertwo_e.json: 40100 Annual Report, 40200 Interim/Half-Year Report, 40300 Quarterly Report, 40400 ESG Information/Report; a filing can carry two).
  - FX: Yahoo "<CUR>=X" for HKD and the reporting and estimate currencies (CNY, USD, SGD, JPY, EUR...), and 12 years of daily "<CUR>CNY=X" closes for the period-end rates (900 days until stage 6; the HK annual history
    goes back to 2015; data/fx_cny.csv.gz, ~280 KB, rewritten with each HK fetch).
  - Segments (research, verified 2026-11-13): no Eastmoney HK table (its HK F10 has none; 同花顺's HK F10 gives
    revenue shares only, no amounts or profit), so: an A+H issuer's A line's 主营构成, an issuer with its own SEC
    filing (Alibaba, JD, Baidu) by its US line's XBRL, else the HKEXnews annual report's segment note, the PDF read in
    memory (4-36 MB) with pypdf's layout text (extraction_mode="layout") for the pages that name the note.
- Delisted names (stage 27, verified 2026-11-23/28; backtest/dead.py, the history only, never the daily build):
  - CN: Baostock (the `baostock` package, a backtest-only uv group, `uv run --group backtest`; your OK 2026-11-23). Its
    stock list keeps every delisted A-share (status 0, outDate: 342 since 1995, 244 that left from 2018-12); daily K
    data as traded (close, the exchange's price move, turnover, P/E, P/B, ST flag) to the last trading day, identical
    to the 通达信 packages where both exist (10,919 overlapping days: moves within 0.00002%); quarterly profit, balance
    and cash-flow tables with the publication date (pubDate) and YTD figures (MBRevenue, netProfit, gpMargin,
    totalShare, liabilityToAsset, CFOToNP). Limits: whether its figures are as first published or restated isn't
    documented (not checked); its net profit includes minority interests (Eastmoney's survivors' is the parent's); no 扣非 profit (net profit stands in on fade's margin table; the
    screening's 扣非 E/P is missing for them, at the middle), no dividends (as the packages), P/E and P/B are its own
    (not compared with Eastmoney's), revenue is 主营业务收入. It blocks an IP that calls too fast: on 2026-11-23 six
    sessions at full speed were blocked ("黑名单用户") for days; two sessions with a 0.3 s pause each since. ~1 s a call.
    Eastmoney drops delisted names from every table (checked on 乐视网, 长生生物, 辅仁药业, 康得新, 凯迪生态, 暴风集团);
    the 通达信 packages keep them, from 2021-08 only.
    Stage 29: its daily `turn` (the day's volume over that day's tradable shares, %) and volume for every name the CN
    frames score, listed and delisted, 2017-12 to 2026-11-27 (backtest/turn.py; 1,822 names, ~30 min at the pace above).
  - HK: Tencent's monthly kline, web.ifzq.gtimg.cn/appstock/app/kline/kline?param=hk<code>,month,,,800 (as traded) and
    .../hkfqkline/get?param=hk<code>,month,,,800,hfq (back-adjusted: each dividend, times the share scale so far, is
    added to the later closes, and a split multiplies them; so a month's total return is the adjusted move over the
    scale times the month before's close, the scale read from the recent months' adjusted over raw moves, on each
    name's whole series), delisted names included (中国恒大 to 2024-01). Checked against Yahoo on 0700, 0941 and 1398
    (12-month returns within 0.1-1 point a year on average;
    HSBC differs because Yahoo's HSBC dividends are wrong). The names come from Eastmoney's HK list and results, which
    keep the delisted ones only for some years: the 192 HK names with results but no Yahoo prices that stopped trading
    all stopped in 2023-2026 (52 from 2026-03, suspensions among them), so earlier delistings are missing. Eastmoney's push2his kline has the same data but drops
    every call after a burst (2026-11-23), as the "Not used" line above found for push2.
  - US: no free price source keeps delisted names (Yahoo answers "symbol may be delisted" for SIVB, BBBY, TWTR, WE,
    LEH; Alpha Vantage's delisted list needs a key and has no prices). SEC's frames keep the dead filers' figures; their
    EDGAR filing lists (data.sec.gov/submissions) give how each ended: an 8-K Item 1.03 in the year before its last
    periodic report or after it is a bankruptcy, a tender offer, merger proxy or merger registration a takeover. Of
    the 1,039 filers with $1bn+ revenue in some year that stopped filing and aren't listed today: 99 bankrupt (Sears,
    Rite Aid, Bed Bath & Beyond, WeWork...), 703 taken over, 237 other. Limit: no prices, so the history can't rank
    them; their bankruptcies are put back at Shumway's delisting returns (BACKTEST.md section 30).
- FX, only needed when a company reports in a different currency from the one it trades in: ECB rates via api.frankfurter.dev.
- Legacy references (read only), all under ~/Developer/EquitySignalsClawbot-legacy/:
  - Sources/EquitySignalsClawbotCore/PublicUniverse.swift (around line 1310, the Eastmoney list call)
  - Sources/EquitySignalsClawbotCore/MacroPanel.swift (rate sources)
  - Sources/EquitySignalsClawbotCore/EastmoneyHKFinancialStatements.swift
  - script/a_stock_snapshot_sidecar.py (Tencent/Sina A-share calls)
