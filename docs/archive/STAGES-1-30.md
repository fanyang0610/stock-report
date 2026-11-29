# Stages 1-30

Moved word for word from docs/PLAN.md's "Stages" by stage 35 (2026-11-30): the entries of stages 1-30 with the
introductions and tables of stages 23-28 and 29-30. "Status" in them is now docs/archive/STATUS-2026-11.md; other
quoted section names are PLAN.md's. Reference only: PLAN.md has the method as it stands.

1. **The ranking and the new report.**
   - signals.py (the families per market, point-in-time; stage 1's signal code reused where it matches these
     definitions; CN SUE from the quarterly 扣非 EPS), score.py, lists.py (buys, the holding rule with `hold`, avoid).
   - Cards with the grades, the key risk, the board-lot cost, the re-check date and the 预期 line; the text summary
     under 4,000 bytes.
   - The history run (backtest/), its numbers in docs/BACKTEST.md section 21.
   - Removed: v1 (value.py, pick.py), v3 (baserates.py, v3.py, shadow.py, trend.py, outliers.py), signal.py and their
     commands; the stage-3 engine scripts in backtest/.
   - The daily build makes the report, with no DeepSeek calls (cards carry the code's lines only until stage 2); the
     job file is rewritten for the new commands.
   - Done when: pytest passes; a full build renders all three markets; the history numbers are recorded; the
     fresh-eyes review is done; then, with your OK, the daily job is loaded again, a test send goes out, and the
     keyword reply comes back on.
2. **The results review, AI notes and deep dives, on request** (above): a free news source per market verified, the
   quote checks, 审核剔除 and the card's review line. Done when its tests pass on saved filings and headlines (a quote not
   in the source is rejected; a hard flag removes a buy; a soft concern only annotates) and the keyword reply takes
   under 30 s on a warm cache and on a cold one. Done 2026-10-26 (tests/test_review.py, tests/test_deepdive.py; the
   timings are in Status).
3. **Stage 3, redone (2026-10-31): the whole liquid market, the best scores, equal amounts, and the borrowed
   ingredients that were missing** (your words, 2026-10-31: "you are saying you only pick stocks from each market's
   index fund? then you are missing a lot ... your list is now index heavy, which is also another kind of bias"; and
   why Seeking Alpha's quant grades, Alpha Architect's Quantitative Value, Greenblatt's Magic Formula and the
   dividend-low-volatility indexes you named at the start weren't borrowed). The first version (commit 930a02b) picked
   only from the CSI 300 / S&P 500 / HK's largest 200, the largest index weight × score in each sector, sized by index
   weight × score within UCITS 5/10/40 (US: 40% in NVIDIA, Amazon, Meta, Micron).
   - Kept from 930a02b: analyst revisions in each momentum family, forward E/P in value, every family ranked within
     sector peers (signals.peers), the review's same-sector replacement, holdings judged within their sector, HK's
     listed-share cap, the card wording fixes, grades as exact fifths. The 可做空 label stays dropped.
   - Undone: buys only from the index (lists.parent), the largest index weight × score (lists.positions), money by index
     weight × score with UCITS caps (lists.weigh), the SPY weight file, the index weight on cards and in the report,
     `track`'s weighting. Never again: advice on how to split your money between the list and a fund.
   - Lists: the 20 buys come from the whole scored market (the 800 largest after the liquidity floors in CN and US, all
     that pass them in HK; no small caps), each sector given places by its share of the market's free-float value,
     filled by the sector's best scores, equal amounts; the bench is each sector's next name. How "share of the market"
     is measured, per market, from evidence ("Lists").
   - Score: four families, equal weights. Growth joins as Seeking Alpha's fifth grade does (revenue and profit growth,
     the 5-year change in ROE as in Asness-Frazzini-Pedersen's quality-minus-junk). Value adds EBIT/EV (Greenblatt's
     and Gray-Carlisle's value measure, in Stockopedia's ValueRank too) and dividend yield (ValueRank; 中证红利低波,
     恒生港股通红利低波); quality adds 8-year average profitability and gross-margin stability (Gray-Carlisle's
     franchise power) and low volatility (quality-minus-junk's safety; the dividend-low-volatility indexes). Buys skip
     the 5% most likely distressed (Campbell-Hilscher-Szilagyi probability) and the 5% with the largest accruals, as
     Quantitative Value's first step. Each with its evidence per market in "The score"; a field the free data lacks in
     a market is skipped there (rule 5).
   - AGENTS.md's Goal and rules 3 and 4 follow; the Goal's "not a defensive tilt" stays, with dividends and low
     volatility as two of the score's ~20 ingredients.
   - The history run again (docs/BACKTEST.md section 23) for the 预期 line; it fills the report and decides nothing.
   - Spot checks you gave (examples, not targets): Micron, AMD, Eli Lilly; Stellantis, GM.
   - Done when: pytest passes, with the new components, the new parsers on saved samples and the list construction; a
     full `run` renders all three markets; the history numbers are in BACKTEST.md section 23 and the 预期 lines; the
     fresh-context stage review has run and its findings are fixed or answered; this plan's status is updated and the
     work is committed on main.
4. **A report that is easy to read, a line on what each company does, a summary that fits, and switching it on**
   (your words, 2026-11-01: "Shorten the text summary so it fits, not simply shorten long US names, but overall should
   make sense; Turning the report on by loading the 06:30 daily build, sending one test report to WeChat and switching
   the keyword reply back on; also re-write the full pdf report to make it more easy reading, more user friendly, more
   concise and sharper ... somewhere too much information while somewhere is unclear about the key message; also maybe
   add a short intro of each company to tell what they do").
   - The PDF, for a reader who isn't an investment expert ("Report"): the first page says what to do and what changed
     (each market's buys, the holdings to sell or re-check, what the review removed, the names new to or gone from the
     list since the last report) and what to expect, in plain words; each card gives the company's business in one
     line, why it is there and its one key risk, with the price, the four grades, the one-lot cost, the review's
     finding, the AI note and the re-check date; holdings to sell or re-check get full rows, those kept one compact
     table; the method, the evidence and the review rules move to the back. Nothing the Goal requires leaves a card.
   - The company line ("Report"): from free sources, verified live; DeepSeek only translates a sentence code gives it,
     with no figures (rule 2).
   - The WeChat summary as a message: the actions first, then per market the buys by name, the avoid names and the
     预期 line, and a pointer to the PDF; all three markets fit under 4,000 bytes with room to spare.
   - Switching on, with your OK of 2026-11-01 (rule 9): the 06:30 `run` job loaded, one `send --test`, the keyword
     listener loaded.
   - Not changed: the score, the lists, the review rules.
   - Done when: pytest passes, with a test that a full three-market summary from the test data fits; a full `review`
     renders the new PDF and a summary that fits; I've read the PDF's pages and fixed what reads badly; both jobs run
     from this checkout and the one test send went out; the fresh-context stage review has run and its findings are
     fixed or answered; this plan's status is updated and the work is committed on main.
5. **Three ratings per market, Buy 20 / Hold 10 / Sell 10, and no portfolio check** (your words, 2026-11-02: "divide
   the market to three sections, stocks expect price to go up would be categorized as buy, while price to be stable
   would be categorized as hold, and price to go down would be categorized as sell. then pick the top candidates from
   each sections. this has nothing to do what i hold in my portfolio ... just like when a sell-side analyst issue a
   stock report, he would rate this stock with buy, hold or sell, without need to consider his clients holdings ... i
   am ok with you enlarge the buy list from top 5 to top 20, while i still want you to keep the hold and sell list to
   be 10 each per market").
   - Buy: the 20-name portfolio as built. Hold: 10 names, defined from published evidence ("Lists"). Sell: the avoid
     list (the 10 lowest scores among the 400 largest, at most 2 per sector), renamed and reworded.
   - Removed: the holdings check and the neutral hold rating (lists.held, check, recorded, cycle; the holding rule;
     data/holdings.csv and `hold`; the review's holding role; holdings among the deep dives; the 持仓检查 / 持有建议
     sections of the PDF and the summary).
   - The review in the order the cards show them (Buy, Hold, Sell, then the benches); a hard red flag or data_suspect
     takes a name off the Hold list as off the Buy list. data/sent.csv logs the buys report.build returned for the
     text that went out (not a file a later `run` may have rewritten).
   - Cards: everything AGENTS.md's Goal lists, on all three ratings, with the re-check date a rating's 12 months.
   - History: each month's Hold and Sell 10 against the fund (docs/BACKTEST.md section 24) in the 预期 line; it fills
     the report and decides nothing.
   - AGENTS.md's Goal and rule 4 follow, and this plan's Goal, Lists, Cards, Report and the review's roles.
   - Not changed: the score, the buy list, the review's red-flag rules.
   - Done when: pytest passes, with tests for the Hold selection, the Sell list and the removed holdings path; a full
     `run`, then `review`, renders the new PDF and a summary that fits, and I've read the PDF's pages and fixed what
     reads badly; the Hold and Sell history is in BACKTEST.md and the 预期 line; the fresh-context stage review has
     run and its findings are fixed or answered; this plan's status and AGENTS.md are updated and the work is
     committed on main.
6. **Correct the score's inputs** (your OK of 2026-11-07, "Start Stage A", after my reading of an outside review of
   the 2026-11-02 checkout: what it got right, what was already gone or handled, what breaks the rules; Status).
   - CN annual 扣非 from the amount each report states; the long-run figures on total assets in every market (8-year
     ROA, 5-year profit growth over assets); HK annual figures in the reporting currency; forward E/P on the next 12
     months, the card naming the fiscal year revised; EBIT/EV only with a cash line ("The score").
   - Not changed: the families, the weights, the lists' rules, the review.
   - Done when: pytest passes, with tests for each; the lists before and after on the same snapshots are compared and
     each changed buy is explained; a full `run`; the history run again (BACKTEST.md sections 23-24) and its 预期
     numbers; the fresh-context stage review has run and its findings are fixed or answered; this plan's status is
     updated and the work is committed on main.
7. **What the report says to expect** (done 2026-11-08; Status): the history's dividend yield as missing, not 0 (the
   snapshots carry none, so section 23's dividend spreads only sorted sectors by their size); the family check within
   sectors; each held year's own largest fall against the fund's over the same months (the 预期 line's fall is now the
   12 overlapping cohorts'); a neutral basket (the same sector places, every eligible name, equal amounts) to show how
   much of the lead over the fund is the picks and how much the equal amounts and places; the review line says what it
   read (公告、新闻、定期报告摘录); one line a market with the money one lot of each buy takes.
8. **A forward scorecard that answers the goal** (done 2026-11-08; Status): the first report of each month starts a
   cohort (20 Buy, 10 Hold, 10 Sell, and the 对照组合 of stage 7) held 12 months from the next close after the report,
   against the funds with dividends (SPY, 2800.HK, 510300); each cohort's month-end value kept as observed, so the price
   cleanup can't erase it; a suspended name stays unresolved rather than flat. Replaced: `track`'s picks with dividends
   against price indexes, stopped at 3 months, every day's list pooled. With it, at your word (2026-11-08), retention
   cut to what the build and the scorecard read ("Storage and cleanup"). Done when: pytest passes, with tests for the
   cohort's first close, the month-end values, an unresolved name and the basket's weights on small samples; a first
   cohort exists and `track` prints it; the fresh-context stage review has run and its findings are fixed or answered;
   this plan's status is updated and the work is committed on main.
9. **Research: data and facts** ("Single-stock research"; done 2026-11-08, Status). Per-stock data for each market, fetched on demand and
   cached, cross-checked as the screening's are; the fact sheet (history, ratios, accounting checks, flows, consensus,
   peers, the screening's view); Damodaran's datasets; the skills' code parts, each skill read in full first; name
   resolution's listings (CNINFO, HKEX, SEC, Eastmoney's search) as data, used by stage 12. `research CODE --facts`.
   Done when: pytest passes, with parser tests on small saved samples; a fixed test set of 12 companies builds clean
   fact sheets whose key figures agree with a second source (贵州茅台, 招商银行, 中国神华, 恒瑞医药, Apple, JPMorgan,
   Micron, Realty Income, a loss-making grower, 腾讯, 中国平安 A+H, 领展); the fresh-context stage review has run and its
   findings are fixed or answered; this plan's status is updated and the work is committed on main.
10. **Research: valuation and rating** (done 2026-11-09, Status). The type tests, DCF and reverse DCF, multiples, the bank and insurer models,
    the dividend discount, normalized earnings, scenarios, uncertainty, target and rating. Done when: pytest passes on
    the math (a DCF checked against Damodaran's own spreadsheet example, justified P/B, the M-score and F-score on a
    saved sample); the 12 companies have targets and ratings, each sanity-checked against common sense, the street
    and the news, gaps explained and never tuned; the stage review; status; committed.
11. **Research: writing, cross-check and report** (done 2026-11-09, Status). Section cutting per market, the four DeepSeek calls with key filling
    and quote checks (the skills' prompt parts), the comparison with the screening, the PDF template with SVG charts,
    the text summary; time and cost measured, the stronger and the fast model compared. `research CODE` writes the PDF.
    Done when: the 12 reports read well to me and to the stage reviewer and every number traces to code; a cold report
    takes under ~4 minutes; the end-to-end dry run covers one report from saved data; status; committed.
12. **Research: the WeChat router and the record** (done 2026-11-12, Status). The four layers, name resolution and issuer groups, the pending
    question, the background queue and the acknowledgement; the daily card's research line; the research log and
    `track`'s section; README. Done when: ~40 test messages route correctly with DeepSeek mocked and once live
    (Chinese, English, Japanese, codes, partial names, typos, A+H, vague, unsupported, two names); the stage review;
    then, with your OK (rule 9), the listener is restarted and one test round-trip goes out; status; committed.
13. **Research inputs on one basis** (docs/reviews/REVIEW-2026-11-13.md, finding R5; adopted 2026-11-13; done 2026-11-14,
    Status). The consensus years' margins on the earnings basis the consensus is forecast on; a 20-F filer's trailing
    twelve months from the second source's interim figures; operating profit without the income of non-operating
    assets, the assets at book in the equity bridge, in every market where the tables carry the lines. Done when: no
    consensus-year margin above the company's 10-year best without a stated reason; TSMC's research and screening P/E
    within 5%; the 25 cached companies rebuilt with a before/after table; a test per parser or formula change.
14. **Research long-run assumptions** (docs/reviews/REVIEW-2026-11-13.md, findings R2 and R4; adopted 2026-11-14; done
    2026-11-14, Status). A committed script measuring margin persistence (above and below the median apart, windows
    stated, survivors said), growth persistence year by year and the fade of excess returns in all three markets; the
    margin path, the growth past the consensus and a graded moat that sets how long excess returns last, from that
    and the published evidence; the 5-point r - g rule replaced by the skill's sensitivity test. Done when: each rule
    has its evidence in PLAN.md; the 25 cached companies rebuilt with a before/after table, each large move explained
    by rule; a test per formula change.
15. **Research rating** (docs/reviews/REVIEW-2026-11-13.md, findings R1 and R3 and the skills' section; adopted 2026-11-14; done
    2026-11-15, Status). The rating on the return the price implies against its market's, each market's implied return
    solved with the model's own cash-flow rules on its cap-weighted members, replacing the CN and HK bank floor with
    one rule; one main method per type with the others as cross-checks and a stated unresolved state when they rate
    opposite ways; the skills' checks acting (a failed quality screen, the checklist's veto or a recurring uncovered
    dividend blocks 买入, an earnings red flag widens the band; the dividend model on the dividend free cash flow
    covers); a tail scenario for a VIE and US delisting; the absolute view kept as one line. Done when: the
    cap-weighted market comes out at its price by construction; the 25 cached companies rebuilt with a before/after
    table and the share of Buy / Hold / Sell by currency; the report's page 1 and the street comparison follow; a test
    per formula change.
16. **Screening score** (the method review of 2026-11-13, docs/reviews/REVIEW-2026-11-13.md, findings S1 and S5; adopted
    2026-11-13; its stages 13-15 are the research report's, 17 the screening's lists and words). Three families instead
    of four: profit and revenue growth into momentum, the 5-year profit growth over assets into quality; the E/P on the
    5-8-year average profit in value; a missing component counted at the middle of its family; no long-run figures from
    a history more than 2 years old ("The score"). Not changed: equal weights, the lists' rules, the review. Done when:
    this plan has each change with its source; the lists before and after on the same snapshots, with the names that
    change and why; the family rank correlations and the buys' median profit growth against the market's, before and
    after; the history run again (BACKTEST.md section 26); pytest passes; a full `run`; the fresh-context stage review;
    status; committed.
17. **Screening lists and words** (the method review of 2026-11-13, findings S2, S3, S4; adopted 2026-11-13). A buffer:
    a rated name keeps its rating until it falls past 120% of its list's cut (MSCI's quality indexes, CSI's indexes),
    against the newest earlier report's ratings (data/picks.csv); Sell as the expensive, low-quality and distressed
    (the value and quality families and the failure logit: Novy-Marx 2013, quality minus junk, Campbell-Hilscher-
    Szilagyi 2008) instead of the score's bottom; the 预期 line splitting the lead into the places with equal amounts
    and the picks ("Lists", "Cards"). Not changed: the score, the screen, the sector places, equal amounts. Done when:
    this plan has each change with its source; a week of snapshots shows each list's day-to-day turnover before and
    after; Sell before and after on the newest snapshot with the names that change and why; Sell's history rerun
    (BACKTEST.md section 27) with its survivor caveat; tests for the buffer and the new Sell; pytest passes; a full
    `run`; the fresh-context stage review; status; committed.
17b. **Screening lists, four fixes** (the lists check of 2026-11-15, docs/reviews/REVIEW-2026-11-15-lists.md, F1, F2, F4, F6).
    HK's Hold and Sell from Buy's band (the top 95% of HK-listed value) instead of a count that cut nothing there; the
    Hold and Sell buffer counted after the sector cap; the failure logit and debt ÷ assets not read for the financial
    sector (Fama and French 1992, Ohlson 1980; Campbell, Hilscher and Szilagyi's treatment verified first); the Sell
    card's risk line in words that say what it weighs, in the riskiest tenth only. Not changed: the score's families,
    the sector places, the screen's share, Buy. Done when: this plan has each change with its reason and source; the
    2026-11-15 snapshot before and after with the names that change and why; the week's Hold and Sell exits before
    and after the buffer fix; a test for the capped buffer; pytest passes; the fresh-context stage review; status;
    committed.
17c. **US EBIT from the SEC** (the lists check of 2026-11-15, F3). US EV/EBIT on the trailing operating income filers
    tag (OperatingIncomeLoss), Yahoo's EBIT only where the tag is missing; financials as before. Not changed: CN and
    HK, E/P, the families, the lists' rules. Done when: this plan has the change with its reason and source; the
    coverage among the US scored names; Lumentum, Carvana and Boeing checked against their filings; the 2026-11-15
    snapshot before and after with the names that change and why; a parser test on a saved SEC sample; pytest
    passes; the fresh-context stage review; status; committed. A core-profit E/P for the US and HK is a follow-up.
17d. **Momentum in Sell** (the lists check of 2026-11-15, F5). Read the sources on expensive, low-quality stocks with
    strong momentum (Asness 1997; Daniel and Moskowitz 2016; Stambaugh, Yu and Yuan 2012 and 2015; quality minus junk;
    Novy-Marx 2013) and decide from them whether a name in momentum's top fifth can be rated Sell. Not changed: the
    score, junk()'s three parts, weak momentum's place (none), Buy and Hold's rules. Done when: this plan has what each
    source says, the decision and its reason; the 2026-11-15 Sell lists before and after with each change explained by
    the rule; tests; pytest passes; the fresh-context stage review; status; committed.
18. **Research stage 18** (the check of stage 15's 25 valuations, 2026-11-15, faults 0-3; adopted 2026-11-15; done
    2026-11-15, Status). First a patch: US caches written before stage 13 are refetched. Then a cyclical normalized on
    its capital (its revenue too, not only its margin, and no consensus excess carried on); each stock set against
    its group (financials or not; in Hong Kong China-based or not), page 1 stating the gap between the forms; Morningstar's
    two-sided table on price over fair value with the uncertainty level from 25th / 75th percentile scenarios. Done when:
    the 12 US caches refetched as a patch; the three fixes with focused tests; the 25 cached companies rebuilt with a
    before/after table by fix, each large move explained by rule; the stage review. Not adopted (follow-ups): the
    dividend model's excess cash, the ADR country fallback, one consensus for an A/H pair, the beta-1 citations.
19. **Research stage 19** (the stage-15 check's faults 4-7 and three items stage 18 found; adopted 2026-11-15; done
    2026-11-15, Status). The dividend model and excess cash (Damodaran's FCFE rule), the ADR country, one consensus
    for an A+H issuer, the beta-1 citations and page 1's sluggish-forecast line, NVIDIA's type (a growth firm in a
    cyclical industry), NVIDIA's securities in cash, the return on capital without the stakes, and the largest 30
    members of each market valued by the rating (measured). Done when: a focused test per fix, the evidence for the
    two method changes in PLAN.md; the 25 rebuilt with a before/after table by fix; the stage review.
21. **Research stage 21** (stage 20's "found, not fixed": an insurance carrier's float and an A+H issuer's two types;
    adopted and done 2026-11-21, Status). Done when: a focused test per fix; the 25 and each market's largest 30
    rebuilt before and after on one day; each large move explained by rule; the stage review.
22. **Screening review calendar** (the lists check of 2026-11-15, F7-F9; adopted and done 2026-11-22, Status). The
    ratings change only at the month's first report; between reviews the names stand and only prices and removals
    change, decided from MSCI's and CSI's published practice; one computed sentence on the buys' largest cluster; the
    changes count and the Sell card's price line. Not changed: the score, the lists' rules at a review, the buffer,
    the history. Done when: this plan has each decision with its source; a week of snapshots before and after; tests;
    pytest passes; the fresh-context stage review; status; committed.

**Stages 23-28** (the method review of 2026-11-23, docs/reviews/REVIEW-2026-11-23.md, findings F1-F7; adopted
2026-11-23). In order, one session each. Each is started from the card the previous stage leaves (the first from the
review's session). A card's worktree is cut from main, so each brief names the previous stage's branch and the stage
first fast-forwards its own branch to it (`git merge --ff-only <branch>`, unless main already has it), so each builds
on the last; merging into main and pushing stay the user's call (rule 9). The card names the model and effort below (my
judgement: Opus for a method's design and for valuation numbers, Sonnet for specified fixes, data plumbing and reruns;
every stage review on Sonnet, rule 8); the user may change them on the card. Each stage ends with its status here, a
commit, and the next stage's card carrying this table's model and effort. Each method change follows a bug or the
published source named, never one stock's result ("How decisions are made"); the stocks named are checks, not reasons.

| Stage | Findings | Model, effort | Why |
|---|---|---|---|
| 23 Research forecast inputs | F1, F2 | Opus 5.5, high | valuation numbers; consensus bases and units are subtle |
| 24 Typing and accounting | F5 | Sonnet 5.5, high | four specified fixes; the stage review checks the figures |
| 25 Growth companies valued over their base-rate paths | F3 | Opus 5.5, xhigh | designs a method and measures its evidence |
| 26 The margin anchor | F4 | Opus 5.5, high | one specified measurement; the rule follows it |
| 27 A survivor-free history | F6 | Sonnet 5.5, high | data sourcing and a rerun that decides no method |
| 28 Screening value measures and the tracker | F7 | Sonnet 5.5, high | specified changes and a rerun |

23. **Research forecast inputs** (F1, F2). (a) The consensus years' operating income from the consensus profit: its net
    income (EPS × shares) taken back to operating income through the trailing year's own bridge (its tax rate, net
    interest and non-operating income), so a turn to profit is kept (a trailing EPS at or below 0 no longer drops the
    consensus, value.paths) and buybacks or investment gains don't move operating income (Damodaran: operating growth
    from revenue and margin); the EPS-growth figure stays only as a cross-check. (b) A second revenue consensus for CN
    (Eastmoney's broker forecasts, if its tables carry revenue: verify; else said), so the consensus years cover the
    years the EPS consensus covers; a revenue estimate for a fiscal year below what the company has already reported
    for that year is rejected, said. (c) Sales to capital from the margin's source: a company whose long-run margin is
    mature peers' takes its industry's sales to capital (Damodaran's young-firm default); the report gives the year-10
    return on capital beside the cost of capital and the industry's. (d) An earnings release dated after the fact
    sheet's period (a results filing after it, or a next-earnings date passed): page 1 says the figures predate it and
    the rating is marked provisional (暂定) until the filing is read; parsing releases is not in scope. Not changed:
    the type tests, the discount rates, the growth and margin fades, the rating table. Done when: this plan has each
    change with its reason; a focused test per change; the cached companies (data/research) rebuilt before and after on
    one day, each large move explained by rule (688795, NVIDIA and Amazon in the table); pytest passes; the
    fresh-context stage review; status; committed; stage 24's card.
24. **Typing and accounting** (F5). (a) The cyclical test before the loss test: a company in a cyclical industry with
    the margin history and downturn the test reads (value.kind_of) is cyclical though its trailing year is a loss; its
    normal year needs a positive 10-year average margin (else a loss-maker, as now). (b) The HK "-B" / STAR "-U" label
    alone no longer makes a company pre-revenue: it is pre-revenue when the cost test also holds (operating costs over
    twice revenue) or it has no revenue, else typed by its figures, page 1 saying its pipeline isn't valued. (c) Each
    reporting currency's own risk-free rate (Damodaran's published rates by currency, or the currency's government
    10-year yield from a free source); the US yield only where neither exists, said as now. (d) Claims senior to common
    holders in both reports: preferred stock added to the screening's EV and subtracted in the research's equity bridge,
    at the balance sheet's carrying value; in CN also perpetual bonds booked as equity (其他权益工具's 永续债), which rank
    ahead of common shareholders (verify each market's line and whether book_common already takes them out). Not
    changed: the type table's methods, the rates' premium, the score's families. Done when: this plan has each change
    with its reason; a focused test per change; the cached companies rebuilt before and after; the screening snapshot's
    EV before and after, the names whose EBIT/EV percentile moves most explained; pytest passes; the fresh-context
    stage review; status; committed; stage 25's card.
25. **Growth companies valued over their base-rate paths** (F3). For the fast-grower and loss-maker types: (a) the fair
    value is the mean of the DCF over comparable companies' actual 10-year revenue paths (fade.revenue_table: the same
    market, size fifth and recent-growth band; the history's own windows, no fitted distribution), each path's margins
    and capital as stage 23 sets them, and the group's share that failed (delisted, ST or revenue gone) at a distress
    value where the data has it (survivors only until stage 27, said); the group's minimum size chosen and written.
    Sources: Damodaran, "Valuing Young, Start-up and Growth Companies" (2009: simulation, failure probability);
    Mauboussin and Callahan, "The Base Rate Book" (2016); Rappaport and Mauboussin, "Expectations Investing". (b) For
    every DCF type, the reverse DCF in business terms: the 10-year revenue and long-run margin today's price needs, and
    the share of comparable companies that reached that revenue; it solves whenever new capital earns above its cost
    (stage 23's sales to capital). (c) For these types the bear and bull from the paths' 25th and 75th percentiles
    (Morningstar's reading of its scenarios) instead of the inputs combined as independent. (d) Page 1 leads with what
    the price needs and its base rate, then the expected value and its range; the "absolute view" line is reviewed
    (the review's note: a CN bank at a 5.2% cost of equity). Measured, not changed: the same averaging applied to the
    cached ordinary companies, to confirm the effect on mature types is small (if not, written why). Not changed: the
    discount rates, the rating table, the other types. Done when: this plan has the method, its sources and its
    choices; tests on the path averaging and the reverse curve; the cached fast growers and loss-makers rebuilt before
    and after, each move explained; 688795's report rendered and read; pytest passes; the fresh-context stage review;
    status; committed; stage 26's card.
26. **The margin anchor** (F4). Measure in backtest/persistence.py, per market and side, whether a margin gap to the
    8-year median that has lasted 3 or more years keeps a larger share 3 years on than a gap that opened in the last
    year, by stage 14's method (fade.margin_keep, net of the market's drift; survivors only, said), as stage 14 asked
    of growth. Decide the anchor from the measurement and Fama and French (2000, reversion toward expected
    profitability): where lasting gaps persist more, a lasting gap's keep or anchor follows the measurement; where
    not, unchanged, written. Not changed: the young's and cyclicals' margins, growth, rates. Done when: this plan has
    the measurement table and the decision; a BACKTEST.md section; tests; the cached companies rebuilt before and after
    (Amazon, Apple, 贵州茅台 and NVIDIA in the table); pytest passes; the fresh-context stage review; status; committed;
    stage 27's card.
27. **A survivor-free history** (F6). CN: a free source of delisted A-shares' prices and the figures the history uses
    (Baostock or another: verify point-in-time dates and coverage of the past top 800's delisted names; ask the user
    before adding the dependency, backtest/ only, the storage rules). US: the SEC frames' dead filers, with a free
    price source for delisted names if one exists, else Shumway's (1997) and Shumway and Warther's (1999) delisting
    returns from the last known price. HK: whether any free source keeps delisted names (else said). Rerun the
    history; the 预期 lines and BACKTEST.md before and after; each market's 预期 gives the picks against the
    sector-matched basket beside the picks against the fund. Where the CN revenue of delisted names is available, stage
    25's failure share uses it. If Sell still beats the fund in CN or HK, or US quality still runs against its
    published direction, Status records it and the card proposes an evidence review of those markets' published work;
    no list rule changes here. Not changed: the score, the lists. Done when: this plan has the sources and their
    limits; the BACKTEST.md section; the 预期 lines updated and the report rendered; pytest passes; the fresh-context
    stage review; status; committed; stage 28's card.
28. **Screening value measures and the tracker** (F7). (a) CN and HK EBIT for EBIT/EV from Eastmoney's statements on
    research/sheet.ebit's definitions (operating profit without investment income, fair-value changes and interest
    income, plus interest expense), Yahoo's only where the statement lacks it (stage 17c's reason; the storage rules).
    (b) E/P on the average profit replaced by the 8-year average ROA × today's total assets over market value
    (Damodaran's scaled average; the same years, minimum and stale rule). (c) track.py: an unresolved name stays at its
    last price (MSCI's practice), a delisting is settled at what holders received where known, and the unresolved
    weight is shown. The history rerun on stage 27's frames for the 预期 lines. Not changed: the families' membership,
    the lists' rules. Done when: this plan has each change with its reason and coverage; a snapshot before and after
    with the names that change and why; tests; the history rerun; pytest passes; the fresh-context stage review;
    status; committed. The last stage: its card asks to merge the chain into main instead of a next stage.

**Stages 29-30** (the evidence review of 2026-11-28, docs/reviews/REVIEW-2026-11-28-sell-quality.md; proposed
2026-11-28; stage 29 adopted and done 2026-11-29, stage 30 not yet adopted). In order, one session each, as stages 23-28 run: each fast-forwards its branch to the
previous one's (the first to claude/relaxed-bassi-20b90f, which holds stages 23-28 and the review), merging into main
stays the user's call. Each follows the published sources named, never the history's numbers (rule 12): the history
reruns fill the 预期 lines and decide nothing.

| Stage | Review part | Model, effort | Why |
|---|---|---|---|
| 29 CN Sell on the A-share model's short side | 1 | Opus 5.5, high | a market's own rule and a new data series |
| 30 Quality ingredients with a published premium | 3 | Opus 5.5, high | a family changed in three markets, a new series and a measurement check |

29. **CN Sell on the A-share model's short side** (the review's part 1). In CN only, Sell's measure (lists.junk)
    becomes the mean of two percentiles, the lower the more a Sell: E/P on the 扣非 TTM profit (the value family's E/P,
    ranked as the score ranks it) and the inverse of abnormal turnover, the last month's share turnover over the last
    12 months' (high turnover reads Sell). Why: Liu, Stambaugh and Yuan (JFE 2019) find E/P China's value measure
    (it subsumes B/M and C/P, and their E/P factor explains the ROE and volatility anomalies), and abnormal turnover
    the one anomaly that factor leaves (1.28% a month, t 2.86; their CH-4 factor PMO, 12% a year: retail optimism under
    costly shorting). Li, Liu, Liu and Wei (Management Science 2024) find level profitability and B/M insignificant in
    value-weighted A-share sorts and CH-4 among the best models. Out of CN's Sell: the quality family (its ROE carries
    E/P's information there) and the failure logit (no distress anomaly in emerging markets, Eisdorfer, Goyal and
    Zhdanov 2018; its falling-price input marks the losers China's reversal favours, LSY). Kept: the field (the 400
    largest, above LSY's shell-value bottom 30%), 2 a sector, momentum's top fifth off Sell (CN's momentum is the SUE,
    robust in A-shares, Li et al.), the buffer, the review calendar, the buys' failure screen. (a) Turnover: verify a
    free daily series for the live build (Eastmoney's K-line 换手率, or volume over free-float shares) and for the
    history (Baostock's daily turn for listed and delisted names, the backtest group); the storage rules. (b) CN Sell
    cards and page 1 say what the measure weighs (E/P and the trading surge, in words); no failure-risk line on CN Sell
    cards. (c) The CN history rerun for the 预期 line. Not changed: US and HK Sell, the score, Buy, Hold. Done when:
    this plan has the rule with its sources and limits (LSY's sample ends 2016, Li et al.'s 2019; both test 1-month
    returns); a snapshot before and after with the names that change and why; tests (the measure; the turnover ratio
    on a saved sample); the CN history rerun; pytest passes; the fresh-context stage review; status; committed; stage
    30's card.
30. **Quality ingredients with a published premium** (the review's part 3; done 2026-11-29, Status). The quality family in every market:
    out, the three ingredients the replication work finds without a premium in returns: margin stability (earnings
    stability), debt ÷ assets (capital structure) and the 5-year profit growth over assets (growth in profitability)
    (Hsu, Kalesnik and Kose, FAJ 2019; for leverage also Jensen, Kelly and Pedersen, JF 2023, whose low-leverage theme
    fails replication; for growth also Hou, Mo, Xue and Zhang 2020, its leg insignificant and a proxy for past
    investment). In: net share issuance, the 1-year change in split-adjusted shares outstanding, less is better (QMJ's
    payout leg in AQR's published factor; Hsu, Kalesnik and Kose's payout/dilution; Hou, Mo, Xue and Zhang's strongest
    leg, 0.47% a month, t 2.79; in China composite equity issuance after 2007, Li et al. 2024): verify each market's
    free, point-in-time share-count history. Kept: profitability (US gross profit ÷ assets, CN and HK ROE, financials as
    now), cash backing, the 8-year ROA, low volatility (low risk replicates as a theme of its own, JKP; QMJ's safety).
    Debt ÷ assets stays on the cards (负债率) and in the failure logit; Sell's measure follows the family where it reads
    it (the US and HK). (a) First, the US history's measurement: each US quality component's top-minus-bottom spread
    by month and sub-period beside AQR's US QMJ and Kenneth French's RMW for the same months (2018-2026), equal- and
    value-weighted, with and without foreign filers. A component running opposite the published factor where it was
    strong (2021-22) is traced for a fault, fixed here if found. AQR's file is .xlsx: ask before adding a reader to the
    backtest group. (b) The change, and the history rerun in all three markets. Expect the US spread to stay negative
    in this history if the decade's drawdown is the cause; that is no reason for a further change. Not changed:
    value, momentum, the lists' rules. Done when: this plan has each change with its reason and coverage; the
    measurement table in a BACKTEST.md section; a snapshot before and after with the names that change and why; tests
    (the issuance measure on saved samples, the family's membership); the history rerun; pytest passes; the
    fresh-context stage review; status; committed. The last stage: its card asks to merge the chain into main.
