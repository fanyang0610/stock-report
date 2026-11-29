# Plan

## Status
- Adopted 2026-10-24. It replaces the 2026-10-22 plan (stages 1 and 3 failed; docs/archive/PLAN-2026-10-22.md) and
  v1-v3 (Phases 1-13; docs/archive/PLAN-v1-v3.md). Both are reference only, not paths to follow. The fetchers, the
  cross-checks, the event feed, the deep-dive lane, the backtest data and the delivery stay as built.
- Stage 1 (the ranking and the new report): built 2026-10-24. signals.py, score.py, lists.py (`hold`), the new cards
  and report; v1, v3, signal.py and the stage-3 scripts removed; the history run is docs/BACKTEST.md section 21 (20
  names over the index fund a year: CN +2.9%, US −2.9%, HK +6.3%). Three fresh-context stage reviews; their fixes are
  in. A US index core (half in an S&P 500 fund) was added 2026-10-25 and removed in stage 3. US share counts fixed
  2026-10-25 (outside the stage; Data sources, US): Nasdaq's count
  stands when an SEC filing confirms it, else Yahoo's quote count a filing confirms is used, else a count 20% off every
  other is dropped; 14 of the top 800 set to Yahoo's count (Monster's P/E 42.5, was ~64; Carvana, TKO, Ferrari...), 4
  dropped (On, Aegon, JBS, Santander Brasil). The first version judged with Yahoo's statement count and set Martin
  Marietta, Public Storage and Somnigroup back to their July counts, before the shares they issued since. Not settled,
  Nasdaq's stands: Ares (an Up-C without an SEC count; avoid list, P/E 63 against ~43 on its class A) and Rio Tinto.
  Your OK came 2026-11-01 (stage 4 switches it on).
- Stage 2 (the results review, AI notes and deep dives, on request): done 2026-10-26. review.py, fetch/news.py, the
  per-stock filing lists (fetch/filings.recent), notes.py and deepdive.py rewritten for it, the `review` command, the
  keyword reply and `send` reviewing first ("Results review", "How it is built"). Measured on 2026-10-26's full build
  (100 names; logs/2026-10-26.log): cold cache 100 reviews in 9 s, the reviewed report built in 9.6 s; warm 0.8 s;
  WeChat's two sends took 3 s in past replies, so ~13 s cold and ~4 s warm against the 30 s target (the review's budget
  caps a slow day at ~24 s). The day's review: no hard red flag, 42 soft concerns, no quote rejected, 96 of 100 AI notes
  shown. The deep dives' data check (18 reports read on 2026-10-25/26) compared 8: 7 agree within 0.3% (601225, 601600,
  601857, 00293, 00857, 00883, 01113) and 01919's row was read without its thousands unit (exactly 1,000× off: not
  counted, and such a unit line is now rejected when the report is read); 10 weren't compared: no verified profit row
  (7), US 10-Qs (2), a PDF without readable text (00966 中国太平, so the HK #1, an insurer with H1 profit +90%, has no
  deep dive yet). The keyword reply is still off (rule 9); nothing was sent.
  Two fresh-context stage reviews. The first found that one misread could remove a good buy with no override
  (confirm verdicts weren't read; loose subject checks; headlines about other companies; a 10-Q's legal wording read
  as an investigation; the data check didn't check its row), that bond defaults, overdue debts and auditor
  resignations were dropped as routine, that ~40% of CN headlines were daily data items, and that removed names weren't
  paired with replacements. The second found its fixes overreached: a fraud finding, an SEC subpoena and a live offer
  mentioning completion had become soft; the company-name check failed both ways (Micron's headlines say "Micron";
  中国太平 sits inside 中国太平洋); a denial in English made a false concern on 00857; notes named concerns code had
  dropped. All are fixed as "How it is built" describes: hard red flags now come only from filings, so no name check is
  needed. Left as follow-ups: 00966's unreadable report; the bench can't refill a removed buy's sector (closed in stage
  3: the bench is now per sector). The event
  feed's unused fetch and labels and the old title fetchers were removed on 2026-10-26 ("Kept from the old build").
- Stage 3, redone 2026-11-01 (the first version, commit 930a02b, picked only from each index fund's index and sized by
  index weight; you rejected that on 2026-10-31: "Stages", item 3). Kept from it: revisions in every momentum family,
  forward E/P, all families ranked within sectors, the review's same-sector replacement, holdings judged within their
  sector. New: a growth family (four families, equal weights), EBIT/EV and dividend yield in value, 8-year
  profitability, margin stability and low volatility in quality (signals.py, score.py; history.YEARS for the annual
  reports, fetch/yahoo.py for EBIT, debt, cash, minorities and accruals in all three markets); the buys from the whole
  scored market, each sector's places by its free-float share (CN via the CSI 300's float factors, US total value, HK
  HK-listed value), its best scores, equal amounts, leaving out Quantitative Value's distress and accruals screen, HK's
  small caps and partnerships (lists.py). Removed: the index-only parent, index-weight sizing and UCITS caps, SPY's
  weight file, the index share on cards and in the text, `track`'s weighting. 102 tests pass. The 2026-11-01 build
  (reports/2026-11-01; 75 min with Sunday's weekly refreshes and the first Yahoo fetch of CN and HK; ~3 min from the
  day's data):
  - coverage of the scored stocks: EBIT/EV CN 90%, US 86%, HK 86%; 8-year profitability 96-100%; margin stability CN
    90%, US 57% (a quarter of US filers tag no gross profit; financials have none), HK 81%; 5-year profit growth
    87-98%; forward E/P and revisions as before (revisions CN 30%, US 93%, HK 70%);
  - the screen takes 68 of 778 CN stocks, 64 of 794 US and 29 of 388 HK, among them the US #10 and #13 scores,
    Exelixis and NVIDIA (its working capital grew by 6.3% of its assets, net of depreciation, in its last fiscal
    year), and HK's #14, 六福集团; HK's small-cap band leaves out another ~150 HK names, partnerships 4 US names;
  - places: CN 电子 4, 通信 and 银行 2 each, 12 sectors 1; US technology 8 (Micron, TSMC, Sandisk, Alphabet, Western
    Digital, ASML, Dell, Microsoft), consumer discretionary 3, industrials, finance and health care 2 each; HK 金融 6
    (中国太平, 新华保险, 建设银行, 工商银行, 广发证券, 中国太保), 非日常生活消费品 and 通讯服务 3 each. Of each
    market's 10 largest by free float the lists hold CN 2 (中际旭创, 药明康德), US 3 (Microsoft, Alphabet, TSMC), HK 4
    (建设银行, 中国海洋石油, 工商银行, 网易);
  - your spot checks (examples, not targets): Micron is the US #7 score and a buy (value A on next year's P/E of 4.3,
    growth and momentum A); AMD ranks 183rd (value E: EV/EBIT 106, P/S 20; growth and momentum A) and Eli Lilly 139th
    (value E, growth A; its accruals put it in the screen), neither bought nor avoided; GM ranks 556th (quality and
    growth E: EV/EBIT ~33 with GM Financial's debt against a P/E of ~7) and Stellantis 782nd of 794 (a loss, value C,
    momentum E; screened as likely distressed), neither bought; NVIDIA is the technology #2 score but screened;
  - history (docs/BACKTEST.md section 23, without analyst data, EBIT/EV or the screen): 20 names over the fund a year
    CN +3.8% (65% of windows), US +1.9% (53%), HK +5.5% (68%) (with 2026-11-02's fixes); largest falls CN −35%
    (fund −37%), US −23% (−24%), HK −41% (−47%); worst 12 months 6-8 points worse than the funds'. US quality ran against its published direction
    there (−9.8 points a year, low volatility −14.5): no bug found; survivors only, in a high-volatility decade
    (plausible, untested); the family stays and the 预期 line says so.
  The fresh-context stage review confirmed the list construction, no index-only selection or index-weight sizing left,
  the point-in-time long-run components, no name rule, no choice made on the history, and every status figure. Its
  findings and the answers: (1) the distress inputs weren't winsorized as CHS's are, so market-to-book exploded on
  negative books from buybacks (Booking, PCCW) and the most negative books left the screen: fixed (winsorized at the
  5th/95th percentile, a negative book counted as the highest market-to-book; 12 US names left the screen, mostly
  buyback companies with negative books such as Booking, Hilton, AutoZone and Lowe's; PCCW came back into HK's list); (2) the accruals change after Alphabet was screened out: the reviewer judged
  it a definition fix applied to every stock, but this plan wrongly said it was Quantitative Value's definition (QV
  uses the cash-flow form): corrected, with the reason ("Lists"); the cards' cash backing keeps the cash-flow form, as
  answered there; (3) US 8-year profitability mixed ROE into the ROA average where assets were missing: fixed (ROA
  only); (4) HK bought 俊知集团, HK$3.4bn and +573% in a year, against "no small caps": fixed (HK's small-cap band
  can't be bought); (5) the US #1 was Western Midstream, a partnership a non-US holder can't hold cleanly: fixed
  (partnerships can't be bought; ONEOK takes the place); stale plan lines, the 预期 line's "少 0.0%", the unused SPY
  sample: fixed. Answered, not changed: three memory makers (Micron, Sandisk, Western Digital) in the US list's
  technology places, as each sector's best scores (no industry cap is in the borrowed methods); Kenvue is a buy while
  Kimberly-Clark's part-stock purchase of it is pending, which the review's fixed-price takeover rule doesn't catch
  (a review rule, outside this stage); HK's #1, 中国太平, rests on a trailing P/E of 1.8 after its 2025 profit tripled
  on investment gains, from Eastmoney (its own P/E agrees); its report PDF is still unreadable to the deep dive
  (stage 2's follow-up); Yahoo puts Visa's accruals at 14% of assets while its profit equals its cash flow, a source
  quirk that changes no buy.
- Stage 4 (an easy report, the company line, a summary that fits, switching on): built 2026-11-02. The PDF leads with
  今天要做什么 on one page (holdings to sell or re-check, the review's removals, the 20 buys, the changes, avoid names,
  预期 in one sentence, a five-line guide); market pages have one card per buy with the business line, 为什么买 and
  风险 / 短板; holdings to keep are one table; the method, evidence and review rules are on the back pages (21 pages on
  2026-11-02, 24 before). Company lines for all 200 names (fetch/profiles.py; DeepSeek lines for 66 US and 20 long
  CN/HK texts, notes.lines). The summary is a message with the actions first: 3,244 bytes on 2026-11-02, every case
  of the test data under 3,700 (tests/test_report.py::test_summary_fits). The keyword path (report.fresh: review +
  build, nothing sent) took 11.4 s on 2026-11-01 with some reviews redone. 104 tests pass; app Python 5,654 lines.
  The fresh-context stage review confirmed the score, the lists and the review rules unchanged (two list changes
  that day came from data: 1,911 new broker estimates moved 招商证券 above 广发证券; HK's 长飞光纤光缆 and 联想集团 tie at
  0.744186 and row order picked one) and rule 2 kept. Its findings, fixed: past lists' names shown as your holdings
  without saying so; 风险 printed for a mere weakest component (now 短板); the 50-character cut misled on 10 of 25 long
  CN/HK business lines (now a DeepSeek line from the whole text); vague US lines from one sentence (now three);
  avoid cards repeating the debt figure; the AI note denying a deep dive's finding it hadn't seen (CF) or advising
  hold on a 复核 name (new reviews); 预期 implying the full method ran in the history (now 简化版); the summary could cut
  all of HK on a day of many sells (sells become counts last). Answered: review_kind read from the review line's
  prefix is kept (one place, review.line's own words); exact score ties and Skydance's 退市 flag (an 8-K title that
  may concern a retired share class) are outside this stage (follow-ups).
- Exact score ties (2026-11-02, a fault found in stage 4's review): they went to whichever row came first, or to a
  float's last bit, so two builds from the same data could buy different names (HK 长飞光纤光缆 and 联想集团 at 0.744186).
  Now the larger free-float value, then the lower code, scores compared at 12 decimals ("Lists"; score.ranked). It
  changes CN's 国防军工 buy to 中国船舶 (from 中航光电) and, on 11-02, HK's 日常消费品 buy to 农夫山泉 (from 万洲国际); the
  history run: CN +4.3% (63%), US +1.9% (53%), HK +5.5% (68%) (BACKTEST.md section 23). Its fresh-context review
  found the float's-last-bit ties the first version missed (fixed) and the docs' "no buy changes" (corrected). 105
  tests.
- Three fixes and a check, 2026-11-02 (your words: "I have no holdings. Every list should be treated as new."):
  - the holdings check counted the test builds' lists as recommendations (90 names: CN 31, US 32, HK 27). First
    removed when you said you hold nothing; then, on your correction ("neutral 'hold' advice ... doesn't mean you need
    to know the investor's actual portfolio"), restored as a neutral hold rating (持有建议) of the lists actually sent
    to you ("Holding rule"). Its fresh-context review found the first version's 12-month rule broken (dated from the
    first listing inside a moving 12-month window, a sell showed for one day at most and names dropped off unjudged),
    picks.csv losing the 11:33 list you were sent, and a table that would grow to 45-80 names: all fixed. Its
    re-check found a 继续持有 at 12 months promising a year it wouldn't follow, the table losing a 复核's news concern,
    replies from an older list dated today, a sent text not logged when the PDF failed, and stale wording: fixed.
    Answered, unchanged: rated names stay reviewed before avoid names (a hard flag turns a rating into 卖出; on an
    avoid name it only annotates); a `run` finishing in the second between a reply's build and its log. On
    2026-11-02 it is empty (nothing was sent before); the PDF is 15 pages;
  - CN free-float factors at the CSI file's date ("Lists"): with 9-30 weights against today's values, a stock's
    factor moved with its October price (新易盛 −50%, factor 5.1×; now 2.7× at most). CN's places: 电子 4 → 3 and
    通信 2 → 1 (生益科技 and 中天科技 out), 非银金融 1 → 2 and 家用电器 0 → 1 (广发证券 and 海信视像 in); history
    +4.3% (63%) → +3.8% (65%) a year over the fund (BACKTEST.md section 23);
  - an 8-K Item 3.01 that only moves the listing to another exchange is routine ("Results review"): Skydance's hard
    退市 flag on the US avoid list was its move from Nasdaq to the NYSE. The fresh-context review found the first
    deficiency check too narrow (a move offered as a cure would have passed) and a failed read dropping all of a
    stock's filings: both fixed, with its test cases; it confirmed the CN factor exactly (members at 100% float
    2.67-2.69×) and the place changes;
  - the first unattended day: the 06:30 build ran 21 min, exit 0, no errors; your keyword at 11:33 was answered in
    4 s, the text then the PDF (logs/2026-11-02.log); the listener had run 399 times without a failure.
- Stage 5 (three ratings, Buy 20 / Hold 10 / Sell 10, no portfolio check): done 2026-11-02. Your words: the project
  was meant to split each market into stocks expected to go up, be stable and go down, as a sell-side analyst rates
  them, with no regard to anyone's holdings. Hold is the 10 steadiest prices among the 400 largest names in the middle
  fifth of the score, at most 2 a sector ("Lists": the brokers' relative ratings, the persistence of volatility); Sell
  is the avoid list renamed (the same rule); Buy is unchanged. Removed: the holdings check, the neutral hold rating,
  the holding rule, data/holdings.csv and `hold`, the review's holding role, holdings among the deep dives. The review
  runs Buy, then Hold, then Sell, then the benches (small point (a)); a hard red flag takes a name off Hold as off Buy.
  data/sent.csv logs the buys report.build returned for the text sent (small point (b); buys.csv is gone). Every card
  has the Goal's fields, the re-check date 12 months on. The history (BACKTEST.md section 24): Hold over the fund CN
  −1.0% (ahead in 51% of windows), US −6.2% (37%), HK −2.2% (43%), with 0.7-0.8 times the fund's volatility and
  smaller falls (CN −17% against −37%); Sell trailed the fund in 57%, 57% and 63% of windows but on average only in HK
  (CN +1.4%, US +1.5%, HK −0.5%); the history leaves out delisted companies, which flatters Sell most; it decided
  nothing. The 2026-11-02 evening build (`run` 688 s, then `review`: 170 names, 126 reviewed in 13 s, no hard flag, 0
  quotes rejected): Hold CN 中国核电…招商公路, US Royal Bank of Canada…Ventas, HK 交通银行…福耀玻璃 ("Lists"); the PDF
  17 pages, the summary 3,484 bytes with every name. data/picks.csv's old v3 rows relabelled (Storage). 108 tests
  pass; app Python 5,693 lines (5,769 before).
  The fresh-context stage review confirmed the Buy, bench and Sell lists identical to the old code's on the same
  snapshots, the Hold rule as written, no holdings path left, the review order, the Hold removal, the sent log, rule 2,
  and that the Hold rule was fixed in code before the history ran. Its findings and the answers:
  - Hold was worded 预计和大盘差不多、股价较稳（涨跌通常都比大盘小）, which neither the definition nor the history bears
    out for single names: fixed. The report now says 评分居中、不偏涨也不偏跌、股价较稳, that the 10 together moved
    less and fell less than the fund but lagged strong markets, that a single name can still move a lot, and that
    daily volatility misses a steady slide ("Lists"). The definition stays: its parts rest on published evidence, and a
    rule to drop recent fallers would be fitted to two names (中国旺旺, 中国飞鹤);
  - Sell's average beat Hold's in all three markets, and page 1 showed Sell's 平均多赚 without the survivorship caveat:
    the caveat is now on page 1 and in the summary's last line; nothing is changed for the numbers (rules 3 and 12);
  - Sell cards hid a clean or pending review (8 of 30): fixed (it ends the 为什么卖出 line);
  - Hold didn't leave out the buys' bench, so a name could become both after a review removal: fixed (no list
    changed on 11-02; the history's HK Hold −2.3% → −2.2%);
  - wrong figures in the docs (the scored counts 796 and 390; section 23's HK 10 and 5 best, moved by the frames'
    rebuild with that day's float factors; section 24's "written before this run"): fixed;
  - answered, unchanged: HK's "400 largest" is its whole ~390-name field, so HK Sell can hold HK$2-4bn names (the avoid
    rule as it was; the stage changes Sell only for evidence); the scoreboard pools removed Buy and Hold names in one
    bucket (the comparison is removed against replacement either way); the old-CSV mapping it questioned was removed,
    as every market now has stage-5 lists; stage-reviewer.md's checklist now names the three ratings.
  - Follow-ups, not this stage: US names came from Nasdaq's screener, which calls Bank of Nova Scotia's common share
    "Bank Nova Scotia Halifax Pfd 3", and the AI note repeated that it is a preferred share (fixed the same day: "US
    company names" below); Moderna's 194% volatility rests on one +177% day in Yahoo's prices (2026-08-19), a real
    move (your confirmation, 2026-11-02): nothing to change.
- US company names (2026-11-02, a follow-up of stage 5's review): from Yahoo's quote longName instead of the
  Nasdaq screener's names (Data sources, US); BNS's card now reads The Bank of Nova Scotia, its new note no longer
  calls it a preferred share, and no card says Pfd. The names change no list (the same snapshot gives the same lists
  with either set of names; the four partnerships still read as such). All 170 cached reviews were redone once (their
  entries had no name), 18 s. `run --market us` then `review`: the PDF 17 pages, the summary 3,490 bytes. 109 tests.
- Switched on with your OK of 2026-11-01 (rule 9), on 2026-11-02 from this checkout: the 06:30 `run` job
  (com.stockreport.daily; ~/Library/LaunchAgents now holds the repo's plist, the old fetch-only one replaced); one
  `send --test` at 04:39 (the test text, 3,617 bytes, then the test PDF, 股票报告_测试_20261102.pdf, after your
  message to the bot opened its reply window); the keyword listener (com.stockreport.listen). `send` had never run
  in this build: the subcommand's parser shadowed the send function (fixed). The keyword reply is report.fresh
  (review within 20 s, build) then the text, then the PDF: two messages (listener.reply), 11.4 s before sending on
  2026-11-01; WeChat's two sends took ~3 s in past replies.
- One AI step, and nothing needs Claude Code (2026-11-07; your words: "make sure every step on this project can run
  without AI assistance except only one step that using deepseek to screen and comments on the final report", then
  "i can close claude code completely and still run the project, just putting the AI part rely on deepseek token and
  ensure the quality ... i dont want to reduce project quality"). Checked: launchd runs the 06:30 `run` and the
  listener with the project's own Python and no step calls Claude. DeepSeek was called in three places (the review,
  a company-line pass, the deep dives' questionnaire); now only in the review, one call per name that screens and
  comments ("Results review"). The deep dives' hard flags are kept as passages code cuts from the latest periodic
  report (passages.py), read in that call for every Buy and Hold name and bench (3 reports a market a day before);
  their AI-read profit check and non-recurring share went (rule 2: the AI reads no number; the check never found a
  fault); the company line comes back in the same call (notes.line). Filled on 2026-11-07: CN 51 reports (6 with a
  passage, once every CN report's board pledge 不存在任何虚假记载 was left out of the keywords), US 43 (29), HK 46 (25);
  median 0 / 2,026 / 1,054 characters. The review that afternoon met a DeepSeek outage (120 of 165 calls failed with
  HTTP 500s or timeouts, a two-word prompt too; no failure earlier this month): the report went out marked
  审核暂不可用 for those names, as built. The 45 done: no hard flag; soft concerns from passages (ARCC's derivative
  suits in its 10-Q; 华安证券's lawsuit it won, read as litigation: a soft note's noise); 7 new US lines, all kept.
  A name whose sources all failed has no review call, so no new line that day (its card shows the source text).
  README says what runs when and how to refresh the 预期 numbers by hand. App Python 5,459 lines (5,707); 107 tests.
  Not done, at your word ("deepseek is crashed ... wrap it up now"): the review's cold timing with passages on the
  keyword path (DeepSeek still down), and the fresh-context review (stopped before it reported).
- Stage 6 (correct the score's inputs): done 2026-11-07. You gave me an outside review (Codex's, of the 2026-11-02
  checkout) to judge; each claim was checked against the current code and data before anything changed.
  - Taken, as "The score" says: CN annual 扣非 from the stated amount (the rebuild was over 10% off in 22% of the
    years); the long-run figures on total assets in every market, the 8-year ROA and the 5-year profit growth over
    assets (a return on the book broke on small and negative books: HK losses over pre-listing negative books read as
    high returns, 京东物流's 8-year figure 47.9%, now −4.2%, 快手's 45.7%, now −23.4%, Wynn Macau's 66%, now −1.0%;
    US growth over a book shrunk by buybacks reached 296% for Seagate and 12,740% for Ubiquiti; CN's past books took
    EPS restated for later bonus shares); HK annual figures in the reporting currency (the yuan's 7% from 2020 to 2025
    was in every HKD and USD reporter's growth); forward E/P on the next 12 months (Micron's "next year" was the fiscal
    year to August 2028); the card names the fiscal year revised. Data fetched once: CN fiscal years 2009-2025 with
    total assets, the HK history with total assets (merged, so companies Eastmoney no longer lists keep their rows),
    the CNY rates for 12 years.
  - Checked and not taken: that HK past books used the wrong share count (Eastmoney's HK book per share is the year's
    equity over today's count, so the book was right; my own first fix took that year's count, caught when 邮储银行's
    8-year ROE went from 10% to 15%, and reverted); that a missing debt line is a missing value (every scored name
    without one is debt-free; only a missing cash line now leaves EBIT/EV out: HK 02583); that a fiscal year's roll
    reads as a revision (both dates are already the same year).
  - Already gone: the replacement and holding-policy faults (no holdings since stage 5), one-off profits through the
    deep dives (removed 11-07; per-company amounts would break rules 2 and 3). For stages 7 and 8 ("Stages"): the
    history's dividend yield, its risk figure, a neutral basket, the review line's wording, the money one lot of each
    buy takes; the forward scorecard. Not taken: earnings normalized over a cycle and places by industry (no recipe
    borrowed here does either; the US list's three memory and storage makers on 11-07, Micron, Sandisk and Western
    Digital, are each the sector's best scores, with the risk that brings), a parent-and-subsidiary screen (no free
    ownership data; HK holds both PCCW and its subsidiary HKT).
  - What it changes, the same 2026-11-07 snapshots scored by the code before and after: buys CN 6 (广发证券, 生益科技,
    新奥股份, 中远海控, 东鹏饮料, 艾力斯 → 燕京啤酒, 沪电股份, 上港集团, 川投能源, 华安证券, 药明康德; ROA doesn't reward
    leverage: 东鹏饮料's 8-year ROE 37% is an ROA of 14%), US 4 (Equinor, Expedia, NetApp, Seagate → HF Sinclair,
    Alphabet, UMC, Yum China; Expedia's and Seagate's growth had stood on small books), HK 4 (香港交易所, 永利澳门, 农业银行,
    先声药业 → 晶苑国际, 药明康德, 国泰海通, 华泰证券); Hold CN 3, US 3, HK 4; Sell CN 3, US 1, HK 0. No name lost the 8-year
    figure; the 5-year growth now covers CN 792 of 794 names (777), US 733 of 789 (701), HK 369 of 406 (353).
  - The history (BACKTEST.md sections 23-24): the 20 names over the fund CN +3.8% (65%) → +2.2% (53%), US +1.9% (53%) →
    +1.5% (54%), HK +5.5% (68%) → +6.6% (69%); the family check within 1.8 points (HK quality −2.9% → −1.1%). It
    decides nothing (rules 3 and 12): a first version (ROE with a −50% floor) gave CN +4.4% and was replaced for its
    fault. `run` (06:30's lists rebuilt; 384 s, no fetch failures): CN 794, US 789, HK 406 scored; the PDF and a
    3,366-byte summary; nothing sent. 112 tests; app Python 5,513 lines (5,460).
  - The fresh-context stage review confirmed the 扣非 join point-in-time (both notice dates agree in every fiscal year)
    and the quarterly TTM and SUE unchanged by the added years, the HK conversion and its book-per-share reading
    (Tencent 2017, HSBC 2020), the 12-month weights for December, August and March year ends and for a year ended but
    not reported, the US untouched by the floor, no rule for a named stock, and BACKTEST's figures. Its findings: (1)
    the −50% floor fell mostly on profitable HK pre-listing years (古茗, 布鲁可), while CN left such years out:
    replaced by ROA as above; (2) four figures in this entry didn't match the outputs (HK names losing the 8-year
    figure, the floor's year counts, a ratio range, 艾力斯's cause): rewritten with the ROA version; (3) CN's analyst
    count is the rating institutions, not a count per year: worded so ("Forward E/P"). Answered, unchanged: 中国太平's
    P/E of 1.9 on 2025's investment gains and Tesla's next-12-months P/E on Nasdaq's lower FY2027 estimate (the
    consensus as the sources give it); 五粮液 a Hold while its 2027 consensus fell 31% in 91 days (the revision is in
    its score, not on a Hold card; after the ROA change it is no longer a Hold).
  - Found on the way, not this stage's: the 06:30 build met Yahoo HTTP 403s, so its US closes stayed a day old while
    Nasdaq's listing price was fresh, and "listing price vs Yahoo closes differ >1%" dropped 469 of 800 names; the US
    lists of that morning's report came from the other 329 (rule 4 wants a market that can't be built to show its
    last good lists; nothing was sent: data/sent.csv is unchanged since 11-03). Fixed the same day
    (__main__.build_market): a market whose daily prices couldn't be updated isn't built, so its newest earlier lists
    stand, with their date (the report's 今日未能更新，沿用 … 的名单); tests/test_build.py.
- Stage 7 (what the report says to expect): done 2026-11-08. No list rule changed; the history (BACKTEST.md sections
  23-25) and the report's words did.
  - The history's dividend yield is missing, not 0 (backtest/panel.py; qvm.prepare for the cached snapshots): a 0 for
    every stock made each sector's yield percentile one value, so section 23's dividend spreads (CN −5.3%, HK +6.0%)
    only sorted sectors by size; deleted. It changed 5% of CN's month-lists, 9% of the US's and 2% of HK's, by one name
    (two in one US and one HK month); every mean moved 0.1 points or less (20 names over the fund CN +2.2% (54%), US
    +1.5% (54%), HK +6.6% (69%)), a few tail figures up to 1.1 (CN Hold's 10th percentile −25.3% → −26.4%).
  - The family check cuts its fifths within each peer group and month, the groups weighted by their share of the
    month's stocks: at most 0.7 points from the market-wide fifths (HK growth +6.6% → +5.9%, CN the score +1.6% →
    +2.0%); US quality −9.6%, the score −4.1%.
  - Each held year's own largest fall at month-end marks against the fund's over the same months, in the Buy, Hold and
    Sell 预期 lines: the 20 names' median year CN −12% (fund −10%), US −9% (−8%), HK −11% (−15%), the worst −30% (−28%),
    −26% (−19%), −33% (−23%). The overlapping portfolio's fall (−36%, −23%, −40%) moved to the back pages.
  - The neutral basket (the same places, every name of the sector that can be bought, equal amounts): over the fund CN
    +3.2%, US +3.0%, HK −0.1%; the 20 names over it CN −1.0% (ahead in 36% of windows), US −1.5% (43%), HK +6.8% (75%).
    In this history CN's and the US's lead came from the equal amounts and the places and picking cost a little; HK's
    is the picks. The basket's hundreds of mid-sized names are where "today's listings only" flatters most. It decides
    nothing (rules 3 and 12); the back pages say it per market.
  - A clean review's line says what it read: 近期公告、新闻和定期报告未见重大风险 (46 cards on 11-07), or 近期公告和新闻…
    where the latest report wasn't cut (27: the Sell names, and Buy or Hold names whose report waits for the day's
    quota, such as Alphabet's).
  - One line a market on the money one lot of every buy takes at equal amounts: CN 89.6 万元 (中际旭创), US 2.85 万美元
    (ASML, US$1,425 a share), HK 86.0 万港元 (长飞光纤光缆) on the lists the report shows (the stage's brief had
    HK$834k and US$12.6k).
  - Page 1's spacing tightened: on 11-07 its guide spilled two lines onto a second page (a removal and 7 gone names in
    two markets). Re-rendered after `review` (147 names in 17 s, 0 failed): 19 pages, the summary 3,454 bytes; nothing
    sent. 113 tests; app Python 5,542 lines (5,518).
  - The fresh-context stage review confirmed the basket's places and field the buys' own in every month (weights sum to
    1), each held year's fall on the list's own month-end path before costs with the returns unchanged, the split exact
    (the 20 names over the fund = the basket's lead + the picks', the same windows), the review line true to the sources
    on all 73 clean cards, the lot figures, and no rule chosen on a result or for a name. Its findings, fixed: page 1's
    guide still said the Hold 10 "跌得少", which the held-year falls don't bear out in the US and HK (gone; "Lists");
    "every figure 0.1 points, one name" (a few tail figures moved up to 1.1, two names in two months), BACKTEST's HK
    mean (+12.1%), the done date; a review state without its sources claimed all three (now 审核未见重大风险);
    review.py at 404 lines (400); the final PDF's pages read again. Answered, unchanged: 定期报告 is named where code cut
    no passage (29 of 46: the report was searched for the hard-flag topics and none was found) and where the US "report"
    was a 40-F cover document (RY, TRP: passages.py's limit, a follow-up); the family check's pooled small sectors and
    the groups without a fifth (0.5% of US stocks) are written in qvm.families and BACKTEST.
  - Found on the way and fixed after the stage, at your word ("fix here"): 科达制造 left CN Buy on a hard
    持续经营疑虑或债务违约 flag quoting "关于法院受理子公司破产清算的公告", a subsidiary's liquidation (its 9-month profit
    +66%); going_concern had no subsidiary test, as management has. Now such a quote is a soft concern ("Results
    review"; quotes.SUBSIDIARY since 2026-11-08, tests/test_review.py). Of the cached reviews only 科达制造's changed: reviewed again, it
    is back in CN Buy (浙江鼎力 back on the bench), its card showing the liquidation as 市场可能在担心; the report
    rebuilt (18 pages, the summary 3,366 bytes); nothing sent. review.py 400 lines.
- Stage 8 (a forward scorecard that answers the goal): done 2026-11-08. track.py rewritten; the price fetch keeps the
  funds and the cohorts' names; one line on each market page.
  - The record is data/picks.csv, not data/sent.csv: picks.csv holds every report's three ratings with their prices
    (each day's last build, so the review's removals when a review ran), sent.csv only the buys and only on the days
    you asked: with it a month you didn't ask would have no cohort, and Hold and Sell never one.
  - Cohorts: each market's first report of each month, recorded the day after (the day's last build may still change
    its lists) in data/cohorts.csv.gz: the Buy, Hold and Sell names, equal amounts within each; the fund; the 对照组合
    from the day's snapshot (lists.buyable and lists.slots, as backtest/qvm.neutral: each sector's places spread equally
    over all its names that can be bought). Held 12 months from the first close after the report's day (a Saturday
    report starts at Monday's close, a Monday report at Tuesday's: the cohort is the day's last build, which an evening
    review may change after that day's close).
  - The funds with dividends: SPY and 2800.HK from Yahoo's adjusted closes like every US and HK price; 510300 from the
    通达信 packages (kept beside the CSI 300), whose prev-close the exchange lowers by each distribution: on 2026-01-19,
    its ex-date, the prev-close was 4.736 against the 4.859 close before (a 0.123 distribution), so the day's return
    is +0.04% (close 4.738), as on Yahoo's adjusted close.
  - Month-end marks in data/cohort_marks.csv: each group's value at each month's last close after the start and at the
    12-month close, written once a later close is in, never recomputed, with the cohort's first close, so the price
    files' 385-day window can't move or erase them; both files are written whole and swapped in. A name with no price
    that day, or one with neither a trade nor a price change (a suspended name shows its last close with volume 0;
    volume alone won't do, as Yahoo gives every HK row volume 0 on half days such as 12-24 and 12-31) is left out of its
    group's value and counted as unresolved, with its growth to its last close kept beside the mark; it counts again
    once it trades, its return running from its last close. A mark with an unresolved name waits for 5 later closes, so
    a name a failed Yahoo fetch missed is filled in first (each fetch reaches 10 days back). A name that delists stays
    unresolved, so it is out of every later mark and the 12-month value, as the stage asked ("unresolved rather than
    flat"); the line says how many, and its last-close growth is kept should a later stage value it. Changed in stage
    28 (F7): dropping a name rescaled the rest, so a Sell name gone to zero vanished from its basket (one of ten at
    zero and nine flat read 0%, not −10%). An unresolved name now stays in its group at its last close, as MSCI keeps
    a suspended constituent at its last price; a delisting settles at the exchange's last close, which is what holders
    received in a cash takeover or a privatization and, in CN, the 退市整理期's last price (the 通达信 packages carry
    those days); no free source gives a bankrupt's proceeds, so its last close stands. Each mark records the
    unresolved names' share of their group (`held`), and the 实盘记录 line says it (停牌或退市的 n 只按最后收盘价计（占卖出
    10%）). Marks recorded before stage 28 keep their old values (never recomputed). tracked() keeps
    the funds and the last 13 months' cohort names priced.
  - The first cohort is 2026-11-07's lists, not 11-01's: the first report of November built with the score as it
    stands (stage 6's inputs, rebuilt that evening); 11-01 had no Hold list, and 11-01..11-05 came before stage 6's
    corrections. Recorded for all three markets: Buy 20, Hold 10, Sell 10; the 对照组合 CN 617 names, US 652, HK 199,
    its places the buys' in every sector. Its first close is Monday 11-09's; the first marks come with December's first
    close. (11-08's lists, from Sunday's weekly data at the same price date, differ in the US by 5 buys, 5 Hold and 3
    Sell names; by the rule November's cohort is 11-07's.) Its CN Buy holds 科达制造: 11-07's report was re-rendered on
    11-08 at 07:01 with the subsidiary going-concern fix, which rewrote picks.csv's 11-07 rows (the evening review had
    removed it on the false flag, 浙江鼎力 in its place). Kept, as the report of that day now reads; since then a report
    re-rendered for a past day no longer rewrites that day's rows (report.build logs picks only for today).
  - `track` prints each cohort's marks against the fund and the 对照组合 and its value at the newest close (shown, not
    kept); `run` records new cohorts and marks before the report. The report's market page carries one 实盘记录 line
    under the 预期 box, in every report: its figures change once a month, and one report a month would miss the days
    you ask. Before the first mark it says when the numbers come; after, Buy against the fund and the 对照组合, Hold and
    Sell against the fund (Sell trailing is the rating being right), the average over cohorts and how many led, and the
    distinct names left out; a figure missing that month is left out of the line. The WeChat summary is unchanged.
  - Storage, at your word ("have a mechanism to clean up unnecessary cache and data"): snapshots and reports are kept
    30 days, not 400 and 90 ("Storage and cleanup": ~1.8 GB at steady state before, ~1.1 GB now); the backtest's one
    snapshot copied out of cleanup's way (panel.today_snapshot read data/snapshots/2026-10-18, which retention would
    have deleted). Deleted at your OK ("Yes, delete them", 2026-11-08): the old engines' outputs in data/backtest that
    nothing current reads (s1_* from stage1.py, stage1_fix.py and stage1_hold.py; s3_* from the stage-3 scripts removed
    in stage 1; 15 files, 262 MB; `stage1 frame` rebuilds s1_*), and data/events and data/deepdive (0.5 MB, their
    features removed). data/ + reports/ 791 MB after.
  - Found on the way: re-rendering a report with report.build alone drops the day's review and rewrites picks.csv's
    rows for the day; 11-08's was restored with `review` (cached, 1 s; the summary byte-identical to the morning's).
  - Tests (tests/test_track.py): the first close, the marks due, the month-firsts, month-end values with a dividend, an
    unresolved name and its return, a half day's volume 0, the wait before a mark with an unresolved name, the
    对照组合's weights with a partnership, and marks kept when the price file rolls on; the report line without a missing
    figure; the 通达信 sample keeps 510300; the dry run no longer reads the real scorecard files. 119 tests; app Python
    5,755 lines (5,542).
  - The fresh-context stage review confirmed the record and the month-first rule, START chosen before any result, the
    first close for morning and evening builds and across holidays, the marks once a later close is in and never
    redone, dividends in all three funds (SPY's past year +10.9% against the S&P 500's +9.8%, 2800 −4.5% against the
    Hang Seng's −7.6%), suspended names chained from their last close, the 对照组合 rebuilt from the snapshot to the same
    weights (summing to 1, its places the buys' in every sector, every buy inside it), and nothing reading snapshots or
    reports older than 30 days. Its findings, fixed: (1) HK half days give volume 0 to every row, so 12-31's HK mark
    would have left out Buy, Hold, Sell and the fund for good and broken the line through January (a name now counts
    as traded with a trade or a price change); (2) the line left "分别、。" for a missing figure, counted cohorts without
    one and the same name in two cohorts (now left out, counted over the cohorts with both, distinct names); (4) a mark
    could be taken from a partial Yahoo fetch (the 5-close wait); (5) re-rendering a past day rewrote its record (the
    guard above; 11-07's case kept and written); (6) an evening review after the report day's close could change a
    cohort that started at that close (the first close is now the day after); (7) the two kept files written in place
    (swapped in whole); (8) the 510300 figure (+2.6% was the distribution), the report folders (16 days), the market
    order in `track`, a "done when" for this stage. Answered: (3) delisted names stay unresolved, as the stage asked,
    with their last-close growth kept (above). Outside this stage, as follow-ups: FMX left US Buy on 11-08 on a hard
    flag quoting an adverse opinion that is on its internal control, not on its accounts (the same overreach as
    科达制造's); GE Aerospace's Sell rank rests on the conglomerate's 8-year ROA and 5-year growth from before the
    spin-off.
- After stage 8, at your word ("Do this task here"): FMX's hard flag. It left US Buy on 11-08 (MNST in its place) on
  "expressed an adverse opinion thereon" from its 20-F, the auditor's reference to its report on internal control; the
  opinion on its accounts was clean. An opinion on internal control is now a soft concern ("Results review";
  quotes.about, which also holds the subsidiary test, so review.py stays at 399 lines). Of the cached reviews only
  FMX's had a hard audit or going-concern flag; only it was reviewed again (one DeepSeek call): back in US Buy, its card
  showing 市场可能在担心：内部控制被出具非标准意见, MNST back on the bench; 11-08's report re-rendered with `review`;
  nothing sent. No fresh-context review for a rule this size, at your word on tokens; the tests cover FMX's own
  passage, an HK qualified opinion and CN opinions on the accounts and on internal control. 120 tests; app Python 5,788
  lines.
- Checked 2026-11-08, at your word, not taken: a spin-off parent scored on its pre-spin-off history (stage 8's review:
  GE Aerospace, US Sell 9th, its 8-year ROA 1.3% and 5-year growth from GE's conglomerate years: 2018's $22bn charge,
  a 2020 base of $256bn in assets against $130bn now). Not a fault: the figures are the filer's own as reported, and
  the published recipes (Gray and Carlisle's 8-year returns, quality-minus-junk's 5-year growth) take each firm's
  reported history the same way. Nor what rates it: on the same snapshot, with no long-run figure at all, GE ranks 740
  of 789 instead of 758, on today's figures (liabilities 86% of assets with GE's insurance run-off, gross profit 12% of
  assets, the bottom tenth of its peers, little cash backing, a high price, weak momentum: the card's 同行中毛利/总资产低
  and 负债率高); only its 9th place would pass to Intel. A rule dropping the years before a fall in assets or revenue
  would also drop the record of companies that simply shrank, the ones Sell is for; disposals reported as
  discontinued are already out (core is continuing operations: 97 US names had some). No change.
- Single-stock research adopted 2026-11-08 ("Single-stock research"; stages 9-12). Your request: a sell-side research
  report for any stock sent over WeChat, in all three markets, with a method per type of company, cross-checked with
  the screening, and DeepSeek reading each message. Your decisions on the draft (docs/RESEARCH-PLAN.md, merged here, not
  committed): "I can give you the okay for everything you suggested": AGENTS.md's Goal and rules 2, 3 and 6 changed
  (DeepSeek in three places: the router, the results review, the research report's words; ~9,500 lines of app
  Python); the exact keywords stay as a no-AI shortcut; follow-up questions about a report come later. Your one
  correction: the skills are ported into the program (code and stored DeepSeek prompts), not left as Claude-only
  tools. Changed from the draft at adoption: one company per message, not three, as the bot fails on a burst of more
  than 3-4 messages. Stage 9 next.
- Stage 9 (research: data and facts): done 2026-11-08. stockreport/research/ (1,802 lines in 10 files; the app 7,608 of
  ~9,500): per-market fetchers (cn.py, us.py, hk.py), Yahoo and Tencent for every market (sources.py), Damodaran's
  datasets and company list (damodaran.py), the listings for stage 12 (listings.py: CNINFO, HKEX, SEC with Eastmoney's
  ORG_CODE; 524 issuers with more than one line), the accounting checks and the skills' numeric tests (checks.py), the
  sheet's arithmetic (sheet.py), and `research CODE --facts` (facts.py), all as "Data (stage 9)" and the skills table
  describe. The 12 companies (茅台, 招商银行, 中国神华, 恒瑞医药, AAPL, JPM, MU, Realty Income, SNOW as the loss-making grower,
  腾讯, 中国平安 601318 and 02318, 领展) build; on the latest fiscal year both sources report, revenue, profit, equity,
  operating cash flow and total assets agree with Yahoo within 1%, and today's price and market value with Tencent's
  quote, except: 招商银行's revenue 1.6% (within 5%); Ping An's revenue 12% (A) and 19% (H), an insurer's revenue each
  source defines its own way (kept, labelled "definition", as crosscheck.py already treats financials' revenue); China
  Shenhua's 2025 equity and assets 20% and 30% (Eastmoney's restated comparatives): financial-data's rule now acts,
  that year's balance sheet is left out of every ratio and check, and the sheet says the trailing figures may mix
  restated quarters with the year as filed; Link has Yahoo as its only source for statements (Eastmoney has none for
  HK REITs; its price and value agree with Tencent's). P/E and P/B match Tencent's own (茅台 22.1 / 6.70, 神华 19.3, 恒瑞
  37.7, 招商银行 7.1 / 0.91); Ping An's A P/E 10.0 is its H's 8.3 times the 20.6% A premium, after its Q3 2026 profit fell
  to CNY 4.1bn. 茅台's beta of 0.10 to the CSI 300 is real: over the last year its daily correlation with the index in
  通达信's packages is -0.02. A first request takes 25-40 s of data (五粮液 40 s, NVIDIA 25 s), seconds when cached; the
  first of each half-year adds Damodaran's download (~1 min). Tests: tests/test_research_checks.py (Beneish M, Piotroski
  F, Altman Z and Z'', TTM, quarters, share bases, dividends, the cross-check, filing titles) and
  tests/test_research_parsers.py (CN, HK, US, Yahoo, Nasdaq, Damodaran and listings on samples saved 2026-11-08).
  The fresh-context stage review (one; the fixes checked by rebuilding the 12 and the tests, not by a second review)
  found, all fixed: Shenhua's mixed vintages (every year scaled to its 2026 share count, payout 82.5% for 75.6%; a
  "restated" label that rested on an update date Eastmoney stamps on every year-end, Moutai's too: removed, the rule
  above instead); US trailing pretax profit, interest, capex and depreciation taken from the last 10-K (now the same
  trailing months as revenue) and shares from it (now the latest filing's cover: market values agree with Tencent's);
  JPM's preferred shares missed (more concepts); ROE on equity with preferred and perpetuals (招商银行 2025 12.0%; on
  common equity now, 14.0%); per-share history on mixed share bases (EPS now profit over today's-basis shares); HK share counts
  (Eastmoney's ISSUED_COMMON_SHARES repeats today's count: now profit over basic EPS, Tencent 9.53bn in 2021 to 9.08bn)
  and HK dividends in HKD by calendar year (now in the reporting currency at each ex-date's rate; an A+H issuer's from
  its A line's 分红: Ping An H 10 raises, no cut); 茅台's 拆出资金 (CNY 99bn of its finance arm's interbank lending) left
  out of cash (in now: EV/EBIT 14.2, was 15.5); banks', insurers' and REITs' meaningless ratios left in the history;
  consensus sources side by side without their basis (now labelled, with the gap: SNOW Nasdaq -1.42 against Yahoo's
  adjusted +2.22); a failed refresh silently using an old cache (now logged, and every input's date is on the sheet).
  Answered, not changed: Eastmoney's search box is a per-message query, not a list to store, so stage 12 calls it; the
  "definition" label covers only banks' and insurers' revenue; the regional-sample fallback (fewer than 10 firms) is
  general, not for a name. Not built (said under "Data (stage 9)"): HK Southbound holdings and short selling, US and HK
  segments (stage 11, from filings), US and HK industry valuation history. Line estimates (mine, not limits; your words
  2026-11-09: "the priority is always quality and if the code does the job, not how short it is"): stage 10 ~750,
  stage 11 ~800, stage 12 ~340.
- Stage 10 (research: valuation and rating): done 2026-11-09. research/dcf.py (the math), value.py (type, rates,
  forecast), rating.py (methods, target, bear / bull, band, rating, reverse DCF, base rates, sensitivity grid);
  `research CODE --value` writes valuation.json; ~780 lines (the app ~8,390); the choices with their reasons are "As
  built in stage 10" under "The method". The DCF reproduces Damodaran's simple Ginzu example to the cent (Almarai:
  operating assets 37,517.53, 7.1878 a share) and his cost of capital worksheet (7.0550%); tests also cover the
  excess-return model against the justified P/B, the DDM, the rating band, the forecast paths and the moat (the
  M-score and F-score tests are stage 9's). The 12 after your review of the street gaps (below): rating, target
  against price; the street's mean target; ours against it; what the price implies:
  - 贵州茅台 买入 1,823 (+25%; street +16%; +8%): DCF 2,023 at a 5.3% CNY cost of equity on a 5.8% free-cash-flow yield
    (the price implies 7.2%), own 5-year P/E 26.9x, 食品饮料's 19.4x. News: baijiu "bottoming", reversal not yet.
  - 招商银行 持有 47.8 (+12%; +25%; -11%), 中国平安 A 持有 62.0 (+14%; +38%; -18%), H 买入 68.3 HKD (+28%; +48%; -13%):
    at the industry's implied cost of equity (the floor below) the excess-return model and the own 5-year P/B agree
    within 3-9%. Ping An's Q3 profit fell 93.7% (2026-11-05); the A line's brokers' forecasts spread after it.
  - 中国神华 持有 42.8 (-12%; +7%; -18%): dividend discount at its payout of consensus earnings and a coal beta of 1.26
    (cost of equity 8.1%); its yield against 2021-2025's ~8% average; CPIC just bought 5% of its H shares for the yield.
  - 恒瑞医药 持有 55.5 (+10%; +42%; -23%): DCF 44; the brokers see licensing-led growth the trailing margins don't show.
  - Apple 卖出 254 (-26%; -1%; -25%): own 5-year P/E and the technology sector's (31x) give 305; the DCF 203 at a 10.7%
    cost of capital (Damodaran's hardware beta 1.34; beta 1.0 gives 218); the price implies 8.4%, or revenue growth of
    21% a year for 5 years, reached by 3% of companies its size.
  - JPMorgan 持有 302 (-10%; +12%; -19%): ROE keeps half its edge over the cost of equity (the moat clause), own 5-year
    P/B 1.77 against 2.52 now; the price assumes 14.6% ROE for ever. Headlines call it "pricey".
  - Micron 持有 787 (+14%; +135%; -51%; the screening's 买入): cyclical; the DCF counts the consensus boom (1,083), the
    normalized multiples add its two years above normal (605, 673). The street's target needs a ~45% operating margin
    for good (our DCF at 45%: 1,757); its 10-year average is 25%, its best year before this boom 48%. Bear 291 / bull
    1,348.
  - Realty Income 持有 57.7 (-2%; +6%); 领展 持有 42.2 (+3%; +11%): dividend models and yields agree within ~10%.
  - Snowflake 卖出 128 (-54%; +59%; -71%): DCF 90 at its 32 profitable software peers' 24% median margin, EV/Sales
    166; the price implies a 67% long-run margin; even 45% (Microsoft-like) gives 177. The street values it on
    non-GAAP figures that leave out stock-based pay (34% of revenue); the DCF counts it as a cost (Damodaran).
  - 腾讯 买入 713 HKD (+70%; +54%; +11%): DCF 730 in CNY at 7.7% (the price implies 10.5%: the market's HKD discount
    rates on CNY cash flows), own 5-year P/E 16.8x, HK software's 22.8x; the price assumes revenue shrinking 3% a year.
  Extra runs: Palantir 卖出 (fast grower), NVIDIA 买入 (cyclical, -3% against the street), 五粮液 买入 (+43% against a
  street at -2%: its DCF assumes margins return to their 8-year median after 2025's collapse), BeiGene 卖出, 君实生物 卖出
  (loss-making), 加科思-B 不评级 (pre-revenue).
  Your review of the street gaps (2026-11-09: "your valuation deviants that much from street is definitely not
  something should easily let it pass"): each name's target was recomputed with one assumption changed at a time
  (beta, stable growth, the multiples' window, the peer group, the margin target, the cyclical's boom years). Beta
  and stable growth moved little (Apple 215 -> 218-228); five method faults did, each fixed for every name on its
  published basis (in "As built"): the own history over 10 years instead of the brokers' 5; a peer median over 4
  companies (Damodaran's floor for an industry average is 10); a young company's target margin from an industry
  aggregate loss-makers drag down instead of mature firms' margins; normalized multiples that ignored a cyclical's
  consensus years; banks exempted from the moat clause because of one name. Ours against the street, before -> after:
  茅台 +15% -> +8%, 招商银行 +5% -> -11%, 腾讯 +24% -> +11%, Apple -37% -> -25%, JPM -40% -> -19%, Micron -64% -> -51%,
  Snowflake -80% -> -71%; ratings changed: 招商银行 买入 -> 持有, JPM and Micron 卖出 -> 持有. The two large gaps left
  are views with their condition stated: Micron (the street capitalizes a margin twice its 10-year average) and
  Snowflake (no margin a software company has reached supports the price on a GAAP DCF). Our targets sit below the
  street's on average, as the literature expects (sell-side targets run high: met at the 12-month mark about 4 times
  in 10, Bradshaw, Brown and Huang 2013).
  Faults the first sanity checks found and fixed: the moat clause extended to banks (招商银行 3.4 times book), the own
  history's mean (trough P/Es: Micron 38x against an 11x median), a trailing dividend grown in the DDM (五粮液 +138%), a
  negative own median as a margin target (Palantir's, BeiGene's DCF 0), consensus growth measured from today (SNOW +41%
  for +28%), a third consensus year (2-3 analysts), Link's WACC from revaluation-hit profit, the rating table's gaps,
  and a stage 9 crash on a missing profit (checks.earnings_signals).
  The fresh-context stage review (one; fixes checked by tests and rebuilding the 12): math confirmed; fixed: the HK
  benchmark compared a CNY return with HKD rates (now the listing market's premium over the reporting currency's
  yield: Ping An H's excess +2 points), test-only Ginzu paths in the app (moved to the test; a test of the production
  paths added), a possible crash with no bear or bull value, the pre-revenue label applied to US names, and PLAN.md
  reasons that led with the name instead of the rule (the cyclical "half" and the income "60%" now marked judgements).
  CN financials' targets rested on the 1.6% CNY yield: your decision (2026-11-09, "Yes, add the floor") added the
  industry's implied cost of equity as a floor (above). Answered, not changed: a DCF below zero counts as 0 (the
  published loss-maker convention, shown with the implied margin); Tencent's cross-holdings are in its EBIT already.
- Stage 11 (research: writing, cross-check and report): done 2026-11-09. research/texts.py, words.py, compare.py,
  charts.py, report.py and render/research.html.j2 (~1,130 lines of Python and a 320-line template); `research CODE` writes reports/<date>/research_<code>.pdf and prints the text summary; the
  choices are "As built in stage 11" under "The analysis in words". Stage 10's valuation.json gains what the street's
  target needs (street.implied) and our 5-year growth (forecast_growth_5y).
  - The 12 test companies (13 reports: Ping An A and H) build with every word section filled, ~9-11 pages each. Warm
    (data cached) 13-32 s; cold, nothing cached (比亚迪 002594): 57 s (data 35, sources 6, review 2, words 13); 招商银行's
    first build 149 s, HKEXnews' 30 MB H-share annual report needing retries. The 4-minute target holds.
  - DeepSeek, measured on the same three reports (茅台, Apple, 腾讯) and code: deepseek-v4-pro wrote in ~20-27 s for
    USD 0.04-0.10 a report at the peak price; deepseek-flash in ~11-13 s for 0.011-0.015. v4-pro drew more on the
    sources (Apple's results-release quotes), flash more on the fact sheet, with fewer items dropped; both made the
    errors the checks now catch. Your choice (2026-11-09): flash. The final 13 on flash with the repair round: 5-8
    calls, USD 0.005-0.010 each (0.089 in all, cache hits make repeats cheap), 0-7 items dropped per report after
    the repair round (13% before it).
  - Faults found by reading the reports and fixed: points and risks copying the bull and bear; a comparison whose
    direction contradicted code's figures (腾讯 "34.0% 高于 38.4%", 招商银行 "14.2% 高于 14.8%", the second missed until
    comparisons were read by sentence, not clause); P/B compared with the market's P/E (Ping An H); units doubled after
    a key ("42 位位"); the non-GAAP driver on a REIT (its consensus is FFO); the conclusion dropped for naming code's
    own rating; short 「」 terms (strategy names) failed as quotes; a quote not counted as the item's source; Link's
    bear case and risks lost to missing sources (the repair round); HK MD&A headings dropped as page furniture; an
    HK stop heading matching a body line ("Five Year Plan..."); the football chart's labels overlapping.
  - Tests: tests/test_research_words.py (the figure, quote, rating-word and comparison checks; the agreement; section
    cutting on small CN, US and HK samples; the end-to-end dry run of 茅台's report from saved data with DeepSeek
    mocked: words checked and filled, the PDF rendered, the summary under 4,000 bytes). 194 tests pass.
  - The fresh-context stage review (one; the fixes checked by tests and by rebuilding the 13, not by a second review)
    confirmed the agreement logic, the dry run and that no report's words contradict code's rating or target. Fixed:
    Chinese numerals without a unit word passed the figure check (十五%, 三分之一, 一半, 翻番; now any numeral run before a
    unit or fraction word, any run of two with 十 / 百 / 千 / 万 / 亿, and 翻番 / 一半 / 过半 are figures); the gap to the
    street wasn't always stated (now a code-written first driver with both targets and the gap, which the words start
    from); the review's findings and a research rating above the screening's weak quality or growth weren't drivers
    against the screening (both added); a string field passed unchecked (only the business-model word now, which
    shows quality-screen's exemption C when code's ROE and cash tests also hold). Answered, not changed: a quote is
    checked against every source line and code then cites the line it is in (the attribution is the real one); a
    year or date passes when the material has it (a date isn't a financial figure); the "about 4 in 10" hit rate is
    Bradshaw, Brown and Huang's published figure; JPM and China Shenhua at 持有 with a negative expected return sit
    inside stage 10's 25% uncertainty band (the method, not this stage); the daily card's research line is stage 12.
    The app is now ~9583 lines (an estimate, not a limit; words.py 410).
- Stage 12 (research: the WeChat router and the record): done 2026-11-12. research/router.py, jobs.py, record.py and the
  listener's routing (~590 lines; the app ~10,175, my estimate was ~340: the confirmation rules, the queue's locking
  and the record's settlement took more); the choices are "As built in stage 12" under "The router".
  - Tests: tests/test_router.py, 55 cases with DeepSeek and the search box mocked on a sample of the listings: codes in
    every form, exact names, Chinese, English, Japanese, typos, partial names, A+H, two names, the vague, the
    unsupported (index, crypto, unlisted, fund, an ETF hint), a wrong ticker, an invented company, the answers to a
    question, DeepSeek down; the queue (one acknowledgement per company, in order, the next line after a failure);
    the listener's loop; the record's 12-month return, dividend and target math. 249 tests pass.
  - Live, 2026-11-12 (DeepSeek and the search box, nothing sent): 49 messages, each as intended; DeepSeek 0.5-1.4 s a
    message. 平安 asks 中国平安 or 平安银行, 中信 asks 中信证券, 中信银行 or 中信股份; "最近有什么好股票" and "send me the
    stock report" get the screening; Samsung "没找到" (not listed in the three markets); brk → Berkshire.
  - 比亚迪 live (A line warm, H line cold): 87 s (the H line's fact sheet ~35 s), DeepSeek USD 0.013; page 1 and the
    summary show 港股 01211 买入 124.17 港元 (+79%) and the A shares' 42% premium. Its A target, 191 (+133%) against
    the street's 103 (+26%), is stage 10's fast-grower DCF (7.3% cost of capital on the brokers' ~27% a year EPS
    growth; the street's target implies 12.7%): a gap for a valuation check like 2026-11-09's, not this stage.
  - The fresh-context stage review (one; fixes checked by the tests, 253 pass, not by a second review) confirmed the
    layers, the no-AI paths, the queue's locking and that DeepSeek moves no number. Fixed: bare capital tickers taken
    without AI (HELP, NOW, ALL, BYD as Boyd Gaming: now read by DeepSeek, a question when it's down); a DeepSeek ticker
    no name confirmed was taken (now asked); the target test broke on a split (now on the price's move); a report
    logged before its PDF existed; a question left open after a screening request. Answered, not changed: a bare
    4-digit number is an HK code (2025 is 02025, as the plan's 0700); a second keyword in one poll gets one report, as
    before. Not yet seen live: the record's settlement (first due 2027-11-12).
  - With your OK (2026-11-12): the listener restarted (launchctl kickstart) and the round trip went out: you sent
    "test" (the help text), "平安" (the question: 中国平安 or 平安银行), "1" (no AI): the acknowledgement, the summary and
    the PDF of 中国平安 A+H, 62 s after the answer, the worker sending while the listener polled, no send failed. That
    report still had the valuation's old 12-month targets (below); it was rebuilt after.
- Valuation gap check (2026-11-12, your words: "the gap of BYD is too large to believe our approach is correct ... i
  actually have similar concerns with your valuation of tencent, moutai apple and snowflake"). Each of the 20 valued
  companies recomputed on its own fact sheet, one change at a time. Two structural faults and two data faults, fixed
  for every company on published evidence ("Forecast", "Valuation and target price", "Rating"):
  - The 12-month target assumed the whole gap to fair value closes within the year. Prices converge on fair value
    "generally within three years" (Morningstar) and value-to-price predicts returns for up to three years (Ali, Hwang
    and Trombley 2003): the target now closes a third of the log gap, on top of the cost of equity. The rating is still
    the discount to fair value against the margin of safety, so it doesn't move with this.
  - Growth beyond the consensus faded slowly from the last consensus year's (比亚迪 ~20% for years): now the size
    class's median growth to year 5 (Chan, Karceski and Lakonishok 2003), then the stable rate by year 10.
  - A year without a revenue consensus grew revenue with the consensus profit (比亚迪 year 2: 23%, a margin recovery):
    now at the base rate, operating income still following profit. 百济神州's Yahoo revenue consensus is in USD (its
    reporting currency there) and was set against CNY statements (year 1: -83%): now converted (consensus
    revenue_currency).
  - Before -> after, 12-month target against the price (fair value; the street's target): 比亚迪 +133% -> +21% (+57%;
    +26%), 比亚迪股份 +79% -> +14% (+32%; +54%), 腾讯 +70% -> +23% (+62%; +54%), 茅台 +25% -> +10% (+27%; +16%), 五粮液
    +40% -> +11% (+33%; -2%), Apple -26% -> -5% (-29%; -1%), Snowflake -54% -> -21% (-61%; +59%), Palantir -62% -> -29%
    (-71%; +43%), 百济神州 -67% -> -16% (-48%; +40%), 君实 -68% -> -28%, Micron +14% -> +11%, NVIDIA +68% -> +7% (-1%;
    +73%); the banks, insurers and REITs had smaller gaps to begin with (招商银行 +12% -> +10%, 中国平安 A +16% -> +10%,
    JPMorgan -10% -> +1%: a 持有 whose fair value is below the price but whose year's carry is above it). Every
    12-month target is now between -29% and +23%. One rating changed, by the growth fix: NVIDIA 买入 -> 持有 (its fair
    value rested on +50% consensus growth fading over eight years; with the base rate after year 2 it is the price).
    The others stand, as the rating rule is unchanged: it rests on the fair value against the margin of safety, so
    比亚迪 (fair value +57%), 腾讯 (+62%) and 茅台 (+27%) stay 买入, Apple (-29%) and Snowflake (-61%) 卖出, with 12-month
    excess returns of +16%, +18%, +6%, -14% and -31%; page 1 now labels which figure the rating uses. The fair values
    against the street's targets (both a value a year on): 腾讯 +6%, 茅台 +9%, 比亚迪 +25%, Apple -29%, Snowflake -76%;
    the three far ones are the margin (比亚迪: profitable peers' 8.5% against the 6.3% the street's target implies), the
    cost of capital (Apple: Damodaran's hardware beta 1.34, 10.7%, against the 8.3% the street's target implies) and
    stock-based pay as a cost (Snowflake): stage 10's inputs, kept, each said in the report.
  - What the street shows: for the names that fell this autumn its targets sit far above the price too (腾讯 420
    against a 657 high and a 645 target; Micron 690, 1,214, 1,622; NVIDIA 187, 239, 323; Snowflake 276, 369, 438),
    targets that haven't followed the price down. The large gaps left against the street are views with their stated
    condition: the growth names (Snowflake, Palantir, 百济神州) on GAAP margins and base-rate growth, where the street
    capitalizes its own growth forecasts (Chan, Karceski and Lakonishok: those don't persist).
  - The three far gaps checked (your OK, 2026-11-12, "Yes, check them here"), each against its evidence:
    - 比亚迪's margin: a fault (above): now its own 5.5% (8-year median); fair value +57% -> +25%, 12-month +21% ->
      +12%, 买入 -> 持有 (the fair value's excess +19.4% against a 20% band), the H line 买入 -> 持有 (+20%, +11%); the
      street +26%; it now agrees with the screening's 中性.
    - The growth rule, re-read: the paper's finding is about profits; sales growth persists in part. Now measured and
      kept (above); NVIDIA's fair value -1% -> +6%, Micron, Palantir, Snowflake within a point or two.
    - Apple's cost of capital: Damodaran's method as he applies it (his US Computers/Peripherals, 36 firms, levered
      beta 1.35, his own industry cost of capital 9.7%; ours 10.7% at today's 4.88% yield). Its regression beta is
      1.05, but regression betas would give 茅台 0.10 (a 3% cost of equity), the error bottom-up betas avoid. Kept: the
      fair value -29% (the DCF; the P/E methods -11%), 12-month -5%, 卖出; Damodaran's own Apple valuations sit below
      its price too.
    - Snowflake's stock-based pay (34% of revenue) as a cost: Damodaran's and Morningstar's position; the street's
      non-GAAP figures leave it out without counting the dilution. Kept: fair value -61%, 12-month -21%, 卖出, the
      condition stated in the report.
  - Tests: the growth path beyond the consensus, the 12-month convergence and the latest window's base rate
    (tests/test_research_valuation.py), then the sales-growth persistence and the established margin. 258 pass. The fresh review (one, on Sonnet; fixes checked by the tests)
    confirmed the formula, the fields, the currency direction and that no number comes from DeepSeek; fixed: the
    window's reason (first written as two names' consensus, now the consistency above) and its figures (CN is
    2019-2024 at 4.9%), page 1 not saying the rating uses the fair value's excess, three comparison lines calling the
    12-month excess "price against value". The PDF's page 1 shows the 12-month target, the fair value, its excess against the band and the 12-month
    bear and bull; the summary adds the fair value line; the words get {fair_value}; the gap to the street is now fair
    value against the street's target (both are "value in a year"), with a driver on the time it takes.
- Research requests that failed (2026-11-12, your words: "i sent amazon and nvo via wechat but received message telling
  me report cannot be generated and error with data source"). The Mac sends everything through a system proxy (port
  7897; launchd's jobs follow macOS's proxy settings through httpx). Through it, Nasdaq's API answered 403 (06:30, the
  stock list; 16:57, Amazon's analyst forecast) and Yahoo's cookie page dropped the TLS handshake (16:58, NVO). Five
  faults, each fixed for every company:
  - The US universe: a failed list fetch keeps the cached list, whose prices the data check compared with the latest
    three closes, so 456 names that had moved over 1% since 11-10 were dropped and today's US lists came from 339 of
    ~800 (Amazon and Apple out). The check now compares with the closes up to the list's own day (a fresh list: as
    before). Today's US build was run again (792 scored; Nasdaq answered) and the report reviewed again; nothing sent.
  - A research report stopped when its consensus source failed: Eastmoney's (CN) and Nasdaq's (US) consensus are now
    optional (facts.optional), Yahoo's taking their place as for HK.
  - Yahoo's cookie request (yahoo.crumb_http) was the one call without the client's retries: now retried.
  - A 20-F filer (Novo Nordisk, no 10-Q): no trailing twelve months, so the valuation stopped; its last fiscal year
    now stands for them (us.from_annual).
  - The fast grower's established margin, first written as 8 profitable years: Novo has 7 in SEC's data and took
    peers' 10.7% for its 34-44%; now 5 years without a loss ("Forecast").
  Results through the same proxy: Novo Nordisk 持有, fair value +4%, 12-month +5% (the street +5%); Amazon 卖出, fair
  value -22%, 12-month -3% (the street +22%, 41 buy ratings). Open, Amazon's: its operating profit is pretax profit
  plus interest (stage 10's convention), which counts its gains on its Anthropic stake (TTM 179bn against ~85bn of
  operating income), and its long-run margin is its own 8-year median (6.9%, with 2022's Rivian loss) against ~11%
  today. The fix is operating income for the DCF with investment stakes valued apart (Damodaran's treatment of
  non-operating assets); it would cut 腾讯's value too unless its stakes are added, and no free source lists them, so it
  is a change of its own, not made here. 259 tests pass (a 20-F parser test added).
- Amazon's valuation (your OK, 2026-11-12, "Yes, fix it here"). Checked one assumption at a time, as before:
  - Operating profit: a fault in the US. Pretax profit plus interest counted equity stakes' fair-value changes (US
    GAAP since 2018, ASU 2016-01: Amazon's Anthropic gains, TTM 179bn against 104bn of operating income) and interest
    earned on cash the DCF then adds as cash. US filers' operating income is now the DCF's EBIT, its history's margins
    and returns, EV/EBIT and the interest cover (sheet.ebit; SEC's OperatingIncomeLoss, the twelve months from the
    10-Qs); CN and HK keep pretax plus interest (CN's 营业利润 already counts investment income; HK associates' share
    stands for stakes no free source values apart, Tencent's). The consensus years' margin compares the consensus
    profit with trailing profit on the same operating basis, so Amazon's one-off gains don't read as a profit fall.
  - The margin target: kept at the company's own 8-year median. Measured first as a single persistence share (CN
    0.75, HK 0.96, US 0.39 of a margin's distance from its median left 3 years on), then split: margins above their
    median keep little (US 0.28, CN 0.04-0.30, HK 0), those below keep nearly all, in a sample of survivors over years
    of falling Chinese margins, against Fama and French's (2000) finding that profitability below its mean reverts
    faster. Above the median, Amazon's case, both say back towards the median: the stage 10 rule. No change.
  - Even at today's 13.1% margin for good, the DCF gives 153 (-43%); the price implies a 24% long-run operating
    margin, a mix (AWS, advertising) the free data's lack of US segments can't show. The methods disagree: DCF 76,
    P/E on its own history 412, on its peers' 229.
  - The rating band: a fault. Capped at 25%, it cut Morningstar's scale (a 20 to 75% margin of safety as uncertainty
    rises) at its medium step: a valuation whose own methods spanned 76-412 gave 卖出 on a -33% gap. Now at most 75%
    ("Rating"). Four ratings change, all where the methods disagree most: Amazon 卖出 -> 持有 (band 75%), 五粮液 买入 ->
    持有 (fair value +33%, band 30%; the street -2%), 君实生物 and 百济神州 卖出 -> 持有 (bands 75% and 70%).
  - Amazon now: 持有, fair value -24%, 12-month -4% (the street +22%); Novo Nordisk 持有, +4%, +5%. The other 18
    within a point or two except where today's data moved (Micron's and NVIDIA's US fact sheets were rebuilt today).
- US lines that trade in other units (2026-11-12, your OK "Yes, fix it here"). The fact sheet multiplied a US line's
  price by the filing's ordinary-share count, so an ADR of several shares came out several times too large: TSMC at
  $10,719bn and a P/E of 305 (its ADR is 5 shares), Alibaba's US line, PDD, JD, Baidu, NetEase, Toyota, AstraZeneca
  and BHP alike; the sheet's own check flagged an 80% gap and the report went on. Now, when the filing's count times
  the price is more than 20% off the line's market value (Tencent's quote, else Nasdaq's screener), the share count is
  that value over the price, the screening's own count (crosscheck.us_shares), and every year's per-share figure
  follows, matching the consensus and dividends, which are per ADR (facts.units; crosscheck.shares_per_unit). TSMC
  $2,144bn, P/E 41.6; Alibaba's US line $253bn, P/E 15.9; Apple unchanged. Also: SEC's data had no FY2025 for TSMC in
  November 2026 (its 20-F years arrive late); a 20-F filer's fiscal years newer than SEC's now come from Yahoo's annual
  series, the second source, as a single source (crosscheck.years_from_second). TSMC: 持有, fair value +47% (band
  55%), 12-month +21% (the street +36%); Alibaba's US line 买入, +58% (band 50%), +21%. Not changed: an ADR whose
  company isn't in Damodaran's list (TSMC, Alibaba's US line) takes the listing market's country and his total-market
  beta, and a TWD or CNY valuation the US yield where no yield of its own is kept (stage 10's stated limits). 261 tests.
- Business segments for US and HK (2026-11-13; the follow-up to Amazon's valuation: its price implies a 24% long-run
  margin against a 5.6% 8-year median, a mix the report couldn't show; stage 11 had left US and HK segments to the
  annual report's text). research/segments.py; the fact sheet's `segments` now in all three markets, in 主营构成's
  layout plus each segment's operating profit, its share of the segments' profit and its margin.
  - US: the latest 10-K / 20-F's XBRL instance and labels ("Data sources"). A breakdown (operating segments; products
    and services; regions) is kept for a year only when its parts add up to the reported revenue within 0.5%: the
    most members that do, so subtotals drop out (Amazon tags product / service beside its seven sales groups), with
    the eliminations and corporate lines the sum needs (P&G, Coca-Cola, Caterpillar, JD, Baidu, Disney; ASU 2023-07's
    operating-segments tables read beside the plain ones, which differ at Caterpillar). A gross margin only when the
    segments' add up to the company's (Disney tags one segment's cost: dropped); operating profit only when every
    segment has it, the rest its own line (Apple: -54bn, R&D its regions don't carry); a Chinese 20-F's US-dollar year
    left out. Of 50 large US filers, the 49 with an annual report all give a breakdown, 38 by segment; none for one-
    segment companies (TSMC, Lilly, Visa, Salesforce) and banks; no segment profit where the measure isn't GAAP
    operating income (Alibaba's adjusted EBITA, Caterpillar's segment profit, Berkshire's pretax). ~4 s a company.
  - HK: no free table ("Data sources"). An A+H issuer's A line's 主营构成; an issuer with its own SEC filing by its US
    line (Alibaba, JD); else the annual report's segment note from the PDF's layout text: a revenue row whose columns
    add up to the last, whose total is the statements' revenue of a fiscal year within 2% at the units' scale, with
    names only when the header's cells form one group per column (MTR's column groups first put the right figures
    under the wrong names: now left out), per year the table with gross profit or segment results if one has them. Of
    16 HK-only companies whose annual report the filing search finds, 4 parse (Tencent, Techtronic, Anta, HKEX); the
    others are left out: segments as rows (SHKP), column groups (MTR), a total that isn't the statements' revenue
    (AIA's insurance revenue, WH Group), no statements to check against (Link, a REIT), a table the parser doesn't
    recognise (CK Hutchison, Galaxy, Sands China, CK Asset, Towngas, Sunny Optical, Lenovo). Not found by the filing
    search at all: 6 of the 22 tried (Meituan, Xiaomi, HSBC, Li Ning, CLP, Hang Seng Bank; fixed the same day, below).
    Tencent's fact sheet took 15 s cold with the note. Those five checked once found (2026-11-13): Meituan's note was
    passed over because the page filter knew fewer revenue labels than the row parser ("Total revenues"); the filter
    now uses the parser's own (segments.note_page), and Meituan parses (2024: core local commerce RMB 250.2bn at a
    20.9% operating margin, new initiatives -7.3bn, unallocated -8.3bn). Left out: Xiaomi (a subtotal column and
    column groups), CLP (names wrapped off their columns), Li Ning (one segment), HSBC (a bank: no revenue split in its
    20-F, and its annual report's text unreadable). A footnote mark on a column name is dropped. Of the 21 HK-only
    companies with an annual report found, 5 parse; the other 16 come out as before. 267 tests.
  - The report: page 2's table holds the breakdowns that carry a margin and the others go on one line each (按产品：…),
    with the segments' operating margins over the years (Amazon: AWS 27.1% → 35.4%, North America 4.2% → 6.9%) and the
    source; a company without a checked table gets a line saying so. CN shows its latest period with margins (茅台's
    annual 主营构成; its third quarter has none). The words' keys: the largest product (else segment) by revenue and
    the segment with the most operating profit, its share of the segments' profit, its revenue share and margin
    (Amazon: AWS, 57% of the profit on 18% of revenue at 35.4%), which Amazon's summary now names as the risk to watch.
  - The DCF's margin target stays the company's own 8-year median ("Forecast"), decided from the evidence, not from
    Amazon's gap. Segment data improve next year's earnings forecasts (Kinney 1971; Collins 1976; Baldwin 1984, on
    analysts after line-of-business reporting; Ettredge, Kwon, Smith and Zarowin 2005, on prices after SFAS 131), a
    horizon our DCF takes from the consensus, whose analysts read the same notes. No published test was found of a
    revenue-weighted mix of segment margins forecasting the 5-10-year margin better than the firm's own history, and
    Fairfield, Ramnath and Yohn (2009) find industry-level detail doesn't improve profitability forecasts over
    economy-wide models (it does for growth). The free history is 3 years in a 10-K and 2 in an HK annual report,
    below the 5 years the plan asks of a company's own record, and CN's 主营构成 has no operating profit. At today's
    weights the mix is today's margin (Amazon's segments: 11.2% in 2025); a shifting mix needs segment growth
    forecasts that no free source gives and that base rates fade (Chan, Karceski and Lakonishok 2003). So the report
    shows the mix beside the margin the price implies, and no valuation changes (Amazon 持有 at 201.88, Apple 卖出 at
    249.60, as before). A sum of the parts stays out too: segments carry no industry for peers' multiples.
  - 265 tests (the parsers on trimmed Amazon and JD instances and Tencent's and Anta's segment pages). The
    fresh-context stage review found no blocker. Fixed from it: a negative part counts only if it is an offsetting
    line (eliminations, corporate), so a subtotal can't be netted back out of a sum; an HK profit row must add up
    across its columns like the revenue row; a note under the table when the segments' profit leaves out an
    unallocated line (Apple's 43% regional margins are before R&D); the profit key's label no longer says 业务 (Apple's
    segments are regions). Answered: item names stay the filings' own English (no translation step added), and a
    year's breakdown is chosen per year, labelled by its period.
- HK annual reports the filing search missed (2026-11-13, the segments' follow-up). filings.periodic took a filing
  whose category or title said "Environmental" or "Sustainab" for an ESG report, but HKEXnews files many annual
  reports under two tier-two categories, "Annual Report / Environmental, Social and Governance Information/Report":
  93 of the 241 annual reports of 208 HK names (40 large, 168 at random) in the last 500 days, Meituan, Xiaomi, HSBC,
  Li Ning and CLP among them (CLP's title also names its linked sustainability report). Now a filing is a periodic
  report by its tier-two categories (filings.hk_report), and an annual-tagged one is the annual report when its title
  says so: BYD filed its separate 2025 Sustainability Report under the annual tag too. An interim or quarterly tag is
  taken whatever the title (Tencent Music's interim is its second-quarter results announcement), as before; a title
  test there would only risk misses (the stage review's point). In the sample the latest annual report is found for
  200 names (125 before; the other 8 have none in the window), the same report as before wherever one was found
  except 00131, whose 2026 report the old match skipped for its 2025 one; the latest periodic report (the review's
  passages) moves to a newer annual report for 16 names with non-December years, and none moves back or is lost.
  Tencent, Techtronic, Anta, HKEX and AIA read the same reports as before. Hang Seng Bank (00011) stays without one:
  it is in HKEXnews' inactive list and not in HKEX's List of Securities since HSBC took it private, so the router
  can't take it. No search page was full (5 rows at most of 20). A parser test on the saved search rows of Meituan,
  BYD, Tencent Music and Tencent; 266 tests. The stage review found no blocker.
- Stage 16 (screening score; the method review of 2026-11-13, findings S1 and S5): done 2026-11-13. Three families
  (signals.FAMILIES): profit and revenue growth in momentum, the 5-year profit growth over assets in quality, the E/P on
  the 5-8-year average profit in value (ep8: signals.long_run's core8, each year in the quote currency at the date's
  rate, history.quote_per); a missing component at the middle of its family (signals.MIDDLE); no long-run figures from
  a history whose latest year is more than 2 years old (signals.STALE_YEARS). The reasons and sources: "The score".
  - Before and after on the 2026-11-13 snapshots, scored by the build's own path (re-scored with the old code, the
    snapshot gave the published scores exactly and the same three lists in every market):
    - Family rank correlations (Spearman) before: growth with momentum CN 0.54, US 0.24, HK 0.26; value with growth
      CN 0.01, US −0.23, HK −0.21; value with quality CN 0.34, US −0.14, HK 0.27. After: value with quality CN 0.34, US
      −0.13, HK 0.28; value with momentum CN −0.08, US −0.25, HK −0.24; quality with momentum CN 0.04, US −0.08, HK 0.09.
    - The buys' median year-on-year profit growth (the scored market's): CN +63% → +50% (+9%), US +94% → +79% (+18%),
      HK +13.4% → +13.0% (+9.3%); revenue growth CN +30% → +27% (+11%), US +22% → +23% (+10%), HK +13% → +12% (+9%).
      Their median forward P/E: CN 11.5 → 10.4 (the market 16.2), US 18.7 → 16.0 (17.6), HK 9.1 → 7.8 (9.4). Their
      mean family ranks after: value / quality / momentum CN 0.81 / 0.85 / 0.83, US 0.71 / 0.75 / 0.84, HK 0.65 / 0.85
      / 0.77 (before, value 0.78, 0.69, 0.56 and growth 0.86, 0.86, 0.77). Momentum, now holding profit and revenue
      growth, is still the US buys' strongest family: an earnings rise counts once (a third of the score), no longer
      in two families.
    - Kept: Buy CN 11 of 20, US 16, HK 15; Hold 3 of 10 in each market; Sell CN 7, US 7, HK 8.
    - Buy, CN. Out on the average profit (trailing P/E against the average-profit one): 燕京啤酒 15.9 / 61.7, 德业股份
      20.2 / 73.3, 春风动力 26.6 / 66.3, 海信视像 15.3 / 31.9, 杭州银行 6.1 / 11.2; out as growth weighs less (growth
      A, 0.88-0.94 of its peers): 柏楚电子, 川投能源, 科达制造; 上港集团 rose (9th → 6th) but 交通运输's place went to
      东航物流 (25th → 3rd). In: 格力电器 (value and quality A, held back by growth at 0.14: 267th → 130th), 海康威视
      (94th → 33rd), 今世缘 (value 0.82 → 1.0 on its average profit), 宇通客车, 新奥股份 and 南京银行 (quality up with
      the 5-year growth), 浙江鼎力, 东航物流, and 天赐材料 (momentum 0.45 → 0.83: its profit +828% and revenue +117%
      now count there; its average-profit P/E 37 against 11 trailing, still the sector's 70th percentile).
    - Buy, US. Out: TKO (36th → 103rd: quality 0.95 → 0.80, its 5-year growth missing and now at the middle), RGA
      (Finance's place went to Allstate), Kinder Morgan (average-profit P/E 35 against 20: Utilities' place to ONEOK,
      31st → 10th), Encompass Health (Health Care's place to Royalty Pharma, 43rd → 29th). In: Target (88th → 38th:
      value A, held back by growth at 0.14), and the three named. The five names of one chip cycle the review counted
      stay (Micron, Sandisk, Western Digital, TSMC, ASML; technology has 8 of the 20 places): each component is ranked
      within the sector, and the sector's average-profit P/Es are high too, so Micron's 64.5 is at technology's 54th
      percentile, and Sandisk (a 2025 spin-off, under 5 years) has none. The measure holds back a company whose peak
      stands out from its peers', not a whole sector's cycle; that is the sector-relative design ("Peers").
    - Buy, HK. Out: 长飞光纤光缆 (P/E 10.4 trailing, 71.6 on the average profit: profit +1,205%), 药明康德 (19.4 / 68.5;
      医疗保健's place to 先声药业, 10th → 5th), 古茗 (15.5 / 39.1), 腾讯 (通讯服务's place to 中国移动, 56th → 25th),
      工商银行 (quality 0.70 → 0.51; 金融's place to 中国太保). In: 万洲国际 (109th → 45th), 中国移动, 联想集团 (57th →
      23rd), 先声药业, 中国太保.
    - Hold: the steadiest prices in the middle fifth of the score, a band the new score fills differently. CN in 双汇发展,
      华夏银行, 大秦铁路, 宁波港, 中国铁建, 上海医药, 中国交建 for 平安银行, 顺丰控股, 中国联通, 上汽集团, 中国中车,
      光大证券, 京沪高铁; US in Apple, BNY, Coca-Cola Europacific, Cintas, Illinois Tool Works, Prologis, WEC for Bank of
      Nova Scotia, Canadian Pacific, Duke, General Dynamics, PepsiCo, Public Storage, Southern; HK in 港铁, 华润啤酒,
      恒安国际, 国药控股, 福耀玻璃, 招商银行, 中国银行 for 信和置业, 中国旺旺, 香港交易所, 浙江沪杭甬, 中国电信, 交通银行,
      中国飞鹤.
    - Sell: CN in 中国国航, 赛力斯, 芯源微 for 中国东航, 广汽集团 (its average profit is positive: value 0.38 → 0.50),
      芯原股份; US in Boeing (an average loss: value 0.36 → 0.26), Rocket, Spotify for Banco Santander Brasil, Kroger,
      Skydance; HK in 晶泰控股, 极智嘉 for 中国南方航空, 万科企业.
    - The tails (S5): of the stocks short of some component, before, US momentum's were in its top tenth 28% of the
      time and US growth's 23%; after, the same US names reach momentum's top tenth 13% of the time, and across the
      families a stock short of components is in a top tenth 6-12% of the time, one with all of them 11-18%.
    - The stale-history rule removed the long-run figures of 8 US names (Toyota, Sony, Deutsche Bank, Diageo,
      Atlassian, Nebius, Celestica, YPF; none in a list before or after).
  - The history run again (BACKTEST.md section 26; it decides nothing, and fills the 预期 lines): 20 names over the
    fund CN +2.2% → +1.0% a year (ahead in 54% → 48% of windows), US +1.5% → +2.5% (54% → 59%), HK +6.5% → +3.6% (66%
    → 61%); the picks over the neutral basket CN −1.0 → −2.2, US −1.5 → −0.5, HK +6.5 → +3.6; Hold CN −0.7 → +0.5, US
    −6.5 → −6.5, HK −1.8 → +0.1; Sell CN +3.0 → +3.4, US +1.7 → −1.7, HK +0.6 → +3.2. The family check: CN value +0.7%,
    quality +0.8%, momentum +1.8%, the score +1.7%; US +0.7%, −9.9%, −0.1%, −6.0%; HK −0.8%, −2.1%, +9.5%, +3.1%.
  - The report: every card shows three grades (价值、质量、动量); page 1's grade line and the back pages' 怎么打分 say
    what each family holds, and that a missing figure counts at the middle; the US evidence line; the research
    report's screening line names three grades. README and AGENTS.md say three families.
  - The fresh-context stage review (one, on Sonnet) found the code as planned, the figures as the outputs (two US
    correlations had come from a run before the stale-history rule: fixed above) and no rule for a name. Its points,
    answered: the buys still lean to earnings momentum and the chip cycle stays, which this entry states (the method's
    result, not a fault to patch); the history moved both ways and decides nothing; the stale threshold of 2 years is
    a data rule (at most one annual report missing), and TSMC, one report short, passes it. The full `run` (the 11-13
    close, 16 hours after the comparison's snapshot) rendered all three markets; its CN lists differ from the
    comparison's by a few names from that day's prices alone (燕京啤酒's E/P percentile among 17 food-and-drink peers
    0.94 → 1.0 on a 0.2% price move: the list turnover of the review's finding S2, stage 17). 268 tests.
  - Left for later: stockreport/research/compare.py (stage 13's folder, not edited here) still names a growth grade
    (its 筛选成长评级 key shows "-") and says momentum is a quarter of the score; a follow-up once stage 13 lands (done
    2026-11-22 with the research merge: the three families, momentum a third, quality's 5-year growth). The US annual
    history misses some foreign filers' newer annual reports (Toyota's ends in fiscal 2020, TSMC's in 2024): a data
    follow-up for fetch/ (merged 2026-11-22: "US annual history brought up to date", below). Stage 17 (the lists and their words) follows the review.
- Stage 17 (screening lists and words; the method review of 2026-11-13, findings S2, S3, S4): done 2026-11-15. On
  stage 16's score (its branch merged first). lists.py: the buffer (lists.buffered, lists.rated: a name rated in the
  newest earlier report in data/picks.csv stays until it falls past 120% of its list's cut: MSCI's quality indexes,
  CSI's), Sell as the expensive, low-quality and distressed (lists.junk: the value and quality families and the
  failure logit, equal thirds; Novy-Marx 2013, quality minus junk, Campbell-Hilscher-Szilagyi 2008), a name with one
  rating (Sell leaves out the buys and their bench, Hold the Sell names too); report.py: the 预期 line's split into the
  places with equal amounts and the picks, the guide and back pages for both changes; backtest/qvm.py runs the same
  rules month to month. The reasons and sources: "Lists", "Cards", "Report".
  - Turnover on the week of snapshots (2026-11-07 … 11-13, exits over six days, before → after): Buy CN 10 → 4, US 8
    → 5, HK 10 → 3; Hold CN 6 → 4, US 10 → 5, HK 15 → 8; Sell (the new rule) CN 5 → 5, US 2 → 2, HK 4 → 3 (the old rule
    7 US, 5 HK, 4 CN). The table and what still leaves: "Lists", the buffer.
  - Sell on 2026-11-13, before → after: 4 of 10 kept in CN and HK, 3 in the US; the names and why: "Lists", Sell. The
    new names are the expensive, loss-making names with a high failure risk (US Bloom Energy, Rocket Lab, Snowflake,
    Moderna, Carvana; CN 中国东航, 芯原股份, 江淮汽车; HK 博泰车联, 融创中国), several held up by momentum in the old score;
    the ones out had fallen hardest (momentum 0.02-0.49), which is what made them the score's bottom.
  - The history again (BACKTEST.md section 27; it decides nothing, and fills the 预期 lines): 20 names over the fund
    CN +1.0% → +1.7%, US +2.5% → +2.4%, HK +3.6% → +3.3% (the buffer alone); the picks over the neutral basket CN −2.2
    → −1.5, US −0.5 → −0.6, HK +3.6 → +3.3; Hold within 0.2 points. Sell over the fund CN +3.4% → +4.0% (behind the
    fund in 57% of windows), US −1.7% → +5.1% (38%), HK +3.2% → +9.2% (59%): the expensive, low-quality names beat the
    fund in this history, by more than the score's bottom did, and the buffer isn't why (without it +4.9%, +3.1%,
    +10.7%). The history can't judge this list: it holds today's listings only, and the dead companies it lacks are
    the Sell list's kind (Shumway 1997: US delistings for performance lost ~30% in their last month); it has no
    failure logit; and US quality ran against its published direction over this decade (−9.9% a year). The rule
    follows the published evidence (CRSP with delisting returns over 40-50 years), and the Sell 预期 line now says
    all three things in plain words.
  - The fresh-context stage review (one, on Sonnet): 272 tests pass; the code as planned; no rule chosen on the
    history or for a name; the figures match the logs (12+ checked, the turnover table recomputed). Its points,
    answered: (1) the docs said Hold's widened band was 38%-62% while the code (20% of the band's width a side) gives
    36%-64%: the texts fixed (lists.py, this plan, the back page); (2) the Sell 预期 line said "最偏乐观", which can
    read the wrong way round, and the summary printed Sell beating the fund with no warning: both now say plainly that
    this history can't test the Sell list and why (the PDF keeps the figures); (3) for 1-4 places the buffer is one
    place, wider than 20%: written into "Lists", the least a buffer can be; (4) Sell names a sceptic will question:
    Snowflake up 98% in 6 months (momentum is left out by design, said on page 1), Boeing with a one-off trailing
    profit, Ares (an asset manager outside the financials definition, so the failure logit applies to its
    consolidated funds' debt). Not patched (no rule for a name); Ares' classification is a universe question for a
    later look, recorded here.
  - The full `run` (2026-11-15, the 11-13 closes; 39 minutes with the weekend's refreshes; no fetch failed) rendered
    all three markets (17 pages; summary 3,571 bytes after the review's rewording) and I read every page: page 1's 预期 lines give the split (CN:
    行业名额加等额买入多赚 3.2%，选股本身少赚 1.5%), each market's 买入组合的预期 says it in full, the Sell heading and
    its 预期 line read as above, each Sell card opens with its failure risk's place, and the back pages give Sell's
    rule with its sources and the buffer. A first render had the Sell cards without their reason (the run had imported
    report.py before the card change); re-rendered from the same lists, which today's snapshot re-scored with this
    code reproduces exactly. Kept from 11-14's published lists (main's four-family code, so these counts mix stage 16
    with the buffer): Buy CN 16, US 15, HK 17; Hold 3, 4, 6; Sell 6, 2, 5. 272 tests.
- US annual history brought up to date (2026-11-14, stage 16's follow-up; data only, the method unchanged). Of the 792
  US names, 33 had a latest public fiscal year before 2025 (Toyota 2020; Sony, YPF 2021; Atlassian 2022; Celestica,
  Deutsche Bank, Diageo, Nebius 2023; TSMC and 24 more 2024). Three causes in fetch/sec.py: the annual history kept one
  taxonomy and currency per company, the one with the most years, so filers that changed basis stopped at the switch
  (Toyota, Sony to IFRS; Atlassian, Celestica to us-gaap; Diageo, Nebius, YPF to USD); SEC's companyfacts lacks many
  recent annual reports whose XBRL is filed (the 2025 reports of TSMC and 23 other names, mostly 20-F filers, and Toyota's and Sony's fiscal 2026);
  and the history upsert never removed a company's old rows. Now the current basis is read, earlier years come from
  the other taxonomy in the same currency, a missing newest annual report is read from its own XBRL instance, and each
  fetch replaces the company's rows ("Data sources", US). After a full SEC refresh 2 are left: Deutsche Bank (2023:
  group figures only under a legal-entity dimension) and Paramount Skydance (2024: its 2025 10-K has the merger's two
  stub periods, no full year). 52 names have a newer latest year, none an older one, no company mixes currencies;
  Diageo (6 years), YPF (5), Genmab and Rentokil (3 each) lose the years kept in their former currency, so their
  long-run ratios rest on 3-6 years. Nine companies now join two accounting bases at one year (Toyota, Sony, Celestica,
  Atlassian, BNT, CRH, Flutter, Frontline, IREN; Toyota's 2019 us-gaap profit JPY 1.88tn beside 2020's IFRS 2.04tn),
  and Nebius's years to 2021 are Yandex's (already so before, then in RUB). TSMC's FY2025 (net profit TWD 1,697.6bn,
  filed 2026-04-16) is in the history. Not changed: the research report's statements (research/us.py reads companyfacts
  itself, so its TSMC history stopped at 2024 until the follow-up below; it now gets the current basis, Toyota's IFRS years); stage 16's
  STALE_YEARS still applies to the two left. Parser tests on a cut of TSMC's 2025 instance and the basis rules; 269
  tests. The fresh-context stage review found no blocker; its points are in this entry (research's TSMC gap is a
  follow-up: research/us.py would pass its companyfacts through sec.complete). Done 2026-11-14: research/us.py passes
  its companyfacts through sec.complete; `research TSM --facts` reads 11 years to 2025-12-31.

- Stage 17b (four fixes to the screening lists; the lists check of 2026-11-15, docs/reviews/REVIEW-2026-11-15-lists.md,
  findings F1, F2, F4, F6): done 2026-11-22, on stage 17 (ac6f677). lists.py: HK's Hold and Sell field is Buy's band
  (lists.biggest, lists.large: the top 95% of HK-listed value; CN and the US keep the 400 largest); Hold's and Sell's
  buffer counted after the sector cap; the Sell card's risk line in words that say what it weighs, in the riskiest
  tenth only (config `risky`). universe.fin_sector (the financial sector: US SIC 6000-6499, HK 金融, CN the score's
  financials), where signals.distress, the debt component and the card's 负债率 risk don't read leverage. report.py,
  the template and notes.py: page 1's and the headings' Sell words, HK's headings naming its field (lists.big_words),
  the back page's field and buffer. backtest/qvm.py sets fin_sector and passes the market to Hold and Sell. The
  reasons, the evidence (Campbell, Hilscher and Szilagyi's treatment of financials read in their working paper) and
  the sources: "Lists" (the buffer; Hold; Sell), "The score".
  - 2026-11-15's snapshot, re-scored by the build's own path (with stage 17's code it gives the saved lists exactly),
    each fix in turn:
    - F1: HK Sell 8 of 10. Out 黑芝麻智能, 博泰车联, 中国东方航空, 亚盛医药, 云知声, 钧达股份, 极智嘉, 映恩生物 (HK-listed
      value 276th-394th of 396; 中国东方航空's A shares trade in Shanghai, its H shares are small); in 蔚来, 英诺赛科,
      怡俊集团控股, 优必选, 中环新能源, 再鼎医药, 威华达控股, 国泰君安国际 (HK$21-55bn, losses or prices of 100+ times
      sales or book after a run-up: 威华达控股 P/S 356 and up 469% in a year, 怡俊集团控股 P/B 126 and up 890%); kept
      小鹏集团, 中国星集团. HK Hold 浙江沪杭甬 (HK-listed value 266th) → 中国中车.
    - F2: US Hold Illinois Tool Works → General Dynamics, HK Hold 海尔智家 → 中国神华: each a current Hold within the
      first 12 capped places that the old count, on the raw order, missed.
    - F4: US Sell Ares → Rocket Lab. No other list change; with the whole SIC division (6999) Prologis would also have
      left US Hold.
    - F6: no list change; the risk line opens 5 of CN's 10 Sell cards, 5 of the US's, 2 of HK's (all 10 before).
    - CN: no change in any list. Buy: no change in any market.
  - The week of snapshots (2026-11-07 … 11-13): Sell exits CN 5 → 3, US 2 → 2, HK 3 → 2; Hold CN 4 → 3, US 5 → 5, HK
    8 → 7; each fix's share and what still leaves: "Lists", the buffer.
  - The report rendered from the after-lists (a scratch copy; 16 pages, summary 3,566 bytes), read as text: page 1's
    又贵、质量又差，或财务风险高, the headings (HK 港股大中盘股里…), the Sell cards' 综合风险 line, the back pages' field,
    buffer and 负债率 lines. No full `run`: the fixes change how a day's data is listed, which the rebuild covers.
  - 275 tests pass; new: the buffer counted after the cap (Sell and Hold; both halves fail on stage 17's code), HK's
    field from Buy's band and CN's and the US's count, the financial sector's leverage; the CN universe sample gained
    the fin_sector column the build writes. App Python 10,826 → 10,884 lines; config +1 (`risky`).
  - The fresh-context stage review (one, on Sonnet): 275 tests pass; the code as planned, nothing in stockreport/research
    changed, no ticker in the code; it recomputed the week table (row for row) and the 2026-11-15 changes, and ran the
    new capped-buffer test on stage 17's code, where it fails. Its points, answered: (1) F2 is the change that moves the
    lists; what Hold still loses is the score leaving its band, the review's F7, not this stage: agreed, as "Lists"
    says. (2) The SIC boundary rests on a convention with gaps (Ares Capital, Annaly, SIC 6726 and 6799), and the
    Prologis measurement could read as the reason: the reason is the kind of liability (the text now says the figure
    only shows what the wider line would do), and the gaps are named; none of 6726 or 6799 is in the universe. (3) The
    `risky` tenth is a new display threshold: it is CHS's short leg, the riskiest decile; the names in its bullet are
    the evidence the old words misled, not its reason, and it changes no list. (4) HK's Sell now holds speculative,
    richly priced names that are large by HK-listed value (怡俊集团控股, 中国星集团, 威华达控股), and Constellation's
    quality E is the US Sell a sceptic will question first: both are the method's result in the field the brief set
    (Constellation's grade wasn't traced; the check's F5, momentum in Sell, is a later method question). (5) A frame
    without fin_sector raises a KeyError, not a wrong number: every live path builds it (universe, the backtest's
    frames); the snapshots saved before 17b don't have it, and no app path scores them again (`track` reads their saved
    distress column); the comparison re-derived it with universe.fin_sector.
- Stage 17c (US EBIT from the SEC; the lists check of 2026-11-15, F3): done 2026-11-22, on stage 17b (b9a2da5).
  fetch/sec.py reads trailing operating income (DURATION "op", OperatingIncomeLoss: op_ttm) with the other TTM
  figures, and reads every company again once while the table has no op_ttm; universe.yahoo_balance takes it as US
  EBIT, Yahoo's EBIT where the tag is missing for the latest period. Reason and sources: "The score", EBIT/EV.
  - Coverage on 2026-11-15 (790 US scored names, 684 outside the financials): 446 take the SEC's operating income;
    81 SEC filers tag none for the latest period (Eli Lilly, Johnson & Johnson, Chevron, Merck, GE Aerospace, IBM,
    KLA, Deere and others present no operating-income subtotal) and 157 are Yahoo's gap companies (foreign filers):
    those keep Yahoo's. EV/EBIT 676 → 677 names. The SEC figure is more than 25% from Yahoo's for 58 names, 8 with
    the other sign; the score's rank correlation before and after 0.999, 47 names move more than 20 places.
  - Checked against the filings (companyfacts as filed by 2026-11-15, form by form):
    - Lumentum: fiscal 2026 (10-K, filed 2026-08-17) $524.8m + Q1 fiscal 2027 (10-Q, 2026-11-03) $359.8m − Q1 fiscal
      2026 $6.7m = $877.9m, against Yahoo's −$6.79bn; fiscal 2026's margin 524.8 ÷ 3,014 = 17.4%, as F3 says. Net
      income −$6.94bn for fiscal 2026 (the notes' loss below operating income). EV/EBIT −7.9 → 61.0.
    - Carvana: 9 months 2026 $1,975m + 2025 $1,881m − 9 months 2025 $1,457m = $2,399m (Q3 2026 alone $714m), against
      Yahoo's $0.136bn, below even its $1.71bn of net income: a Yahoo fault, not a one-off. EV/EBIT 408.9 → 23.2.
    - Boeing: 9 months 2026 $958m + 2025 $4,281m − 9 months 2025 −$4,496m = $9,735m, against Yahoo's $10.3bn. 2025
      carries a $9,672m gain on dispositions (the Digital Aviation Solutions sale; $63m by September) that Boeing
      reports inside operating income, so this change doesn't remove it: underlying, the twelve months earn ~$0.1bn.
    - Also seen: General Mills (−$0.21bn: fiscal 2026's $1.5bn goodwill impairment is in operating income, and a high
      Q1 fiscal 2026, $1,726m, leaves the twelve months) and Air Products (−$0.59bn: $2.9bn of project-exit charges in its
      June quarter) turn negative where Yahoo's EBIT was positive; Amazon 178.7 → 104.4bn (its Anthropic gains out),
      EchoStar 13.7 → 0.27bn, Intel −9.25 → +1.76bn (their gaps not traced).
  - 2026-11-15's snapshot re-scored by the build's own path both times (universe.yahoo_balance on the snapshot's
    rows and Yahoo's table of that day; before: Yahoo's EBIT; after: the SEC's operating income from the facts filed
    by 2026-11-15, the same period as the snapshot's other SEC figures for all 527 SEC names): the same names in every
    list. The order moves within Buy (Alphabet and Royalty Pharma, Target and META, Western Digital and ASML swap
    places) and Sell (Constellation 8th → 4th, Carvana 7th → 10th); Hold is unchanged.
    Lumentum stays a Sell: EV/EBIT 61 is still among the dearest (its percentile 0.06 → 0.12), and its value family
    is set by P/S 14.5, a loss on E/P and an 8-year average loss, all on net income. Carvana stays a Sell (value
    family 0.08 → 0.12, still the bottom tenth). Amazon falls 168th → 225th, outside every list either way. The cards
    change: Lumentum's 为什么卖出 no longer says EBIT 为负 (it names the 8-year ROA, −6%), Carvana's no longer EV/EBIT
    408.9 and its risk line names its volatility; Lumentum's 多年平均亏损 and 近 12 个月亏损 stay (net income).
  - Follow-up, not built: a core-profit figure for the US and HK. US E/P, the 8-year average profit and the card's
    loss lines use net income, so Lumentum's note loss still reads as a loss there; HK has no free 扣非. And the
    operating income filers report keeps special items in it (Boeing's disposal gain, General Mills' impairment,
    Air Products' exit charges), which Compustat's operating income, the EBIT the published studies used, leaves
    out; SEC tags for impairments, restructuring and disposal gains could be added back. Both are data questions of
    their own.
  - 276 tests pass; new: the SEC's operating income parsed from Lumentum's saved facts and preferred over Yahoo's
    EBIT (tests/data/us_companyfacts_lite_op_sample.json, 4 KB). App Python 10,884 → 10,890 lines.
  - The fresh-context stage review (one, on Sonnet): 276 tests pass; the code as planned, with the live table's
    missing op_ttm falling back to Yahoo's EBIT until the next fetch's one full re-read (not run: it needs the
    network); nothing in stockreport/research changed, no ticker in the code; it re-ran both rebuilds (outputs
    identical to the saved ones) and reproduced every figure above, with 0 period mismatches in the join. Its
    points, answered: (1) "no change in any list" was membership only: Buy's and Sell's order and some cards' text
    change; the entry now says so. (2) US EBIT now has two definitions, the SEC's operating income for 446 names and
    Yahoo's for 238, and special items stay inside the SEC figure: both are said here and in "The score", and the
    second is the follow-up. (3) The effect shows only after the next weekly fetch reads every SEC company again: as
    intended (fetch/sec.py). Its caution that Carvana's "Yahoo fault" and Boeing's ~$0.1bn are inferences: both rest
    on the filed figures above (Carvana's net income above Yahoo's EBIT; Boeing's tagged $9,672m gain on
    dispositions), checked in the session.
- Stage 13 (research inputs on one basis; the review of 2026-11-13, R5): done 2026-11-14. Three faults, each found
  per source before the fix:
  - The consensus years' margins. Two causes. (1) The basis: Nasdaq's (Zacks's) consensus is mostly the companies'
    adjusted EPS and was grown from GAAP trailing profit; Zacks's own last four quarters differ from GAAP by -42%
    (Amazon, its Anthropic gains out) to +9% (Lilly) and -14% (NVIDIA, its stakes' gains out); Yahoo's (HK) likewise
    (Tencent's 29.34 against 25.90 reported); Eastmoney's 研报一致预期 is reported 归母 profit, the trailing basis
    already. Now the operating income grows as the consensus EPS grows from the trailing EPS on the source's own basis
    (value.trailing_eps: the source's four quarters ending with the trailing figures, Nasdaq's earnings-surprise
    table, else Yahoo's earnings history, else the reported profit, said); stock-based pay stays a cost, in the
    trailing operating income. It replaces the 2026-11-12 rescaling of trailing profit by operating over pretax
    profit, which would have turned wrong for CN once its operating profit leaves out investment income. (2) The
    window: Yahoo's revenue consensus covers this and next fiscal year, so a second 12-month window from a mid-year
    trailing end had the consensus profit on base-rate revenue (NVIDIA 79%, Lilly 60%). A consensus year now needs
    both forecasts for the same 12 months: one year for most (trailing figures ending at a third quarter), two where
    they end at a fiscal year (Apple, Micron). Growth past it is the base rate plus the kept share of the last
    consensus year's excess, to year 5, as "Forecast" says; the extra model year had taken that share twice.
  - A 20-F filer's trailing twelve months (us.from_annual took the last fiscal year): now Yahoo's trailing values to
    the latest quarter, else its four quarters (sources.parse_trailing; the 6-Ks' results), as the screening counts
    them, when they end after the last fiscal year in the statements' currency (facts.trailing_or_annual;
    crosscheck.ttm_from_second says so); else the fiscal year as before. TSMC's P/E 40.8 -> 27.4 (the screening's
    27.41), its consensus years start in October 2026; Alibaba's US line 14.8 -> 21.3 (twelve months to June 2026);
    Novo Nordisk 11.9 -> 10.7.
  - Operating profit and the equity bridge ("Valuation and target price"). Checked first what Eastmoney's tables
    carry. CN general layout, every company tried (茅台, 五粮液, 比亚迪, 神华, 恒瑞, 君实, 百济, 2017 and 2026): 投资收益,
    公允价值变动收益, 财务费用's 利息收入 and 利息费用, a finance subsidiary's 利息收入 (茅台), and the balance's 长期股权投资,
    其他权益工具投资, 其他非流动金融资产, 债权投资, 其他债权投资 (可供出售, 持有至到期 before 2019); all set apart. Banks',
    insurers' and brokers' layouts carry investment income as their business: not set apart (in HK too; their
    operating profit, which their book-equity valuation doesn't use, is now 营业利润 plus interest, 0.1-1.3% off). HK (腾讯, 比亚迪电子,
    中国平安, 港交所, 中电, 1167): 利息收入, 融资成本, 应占联营/合营公司溢利 and 联营/合营公司权益 are lines; a fair-value
    change isn't (腾讯's 其他收益 holds its investments' gains, 比亚迪电子's is mostly operating, 16.7bn of its 39.1bn
    operating profit), so HK takes out interest income and associates' share, adds the associates at book, and leaves
    financial assets at fair value out of the bridge while their gains stay in profit (stated: 腾讯's CNY 564bn
    portfolio at fair value is valued only through those gains). US: operating income was already the EBIT
    (2026-11-12), but nothing was in the bridge; now SEC's long-term investments (else equity-method stakes,
    long-term marketable securities, private stakes, other long-term investments) at book: Apple 80.2bn, Alibaba
    CNY 332bn. `dcf.equity_value`'s `nonop` is fed; EV/EBIT's EV leaves the same assets out.
  - Not changed, stated: the US bridge is the last annual report's (Amazon's private stakes 16.9bn at December 2025
    against 143.7bn in its September 10-Q; a 20-F filer's debt and cash too, against its trailing figures to the
    latest quarter: TSMC's December 2025 balance); a 20-F filer's year-on-year lines are empty where Yahoo keeps no
    trailing figures a year back (TSMC); a US filer without reported operating income falls back to pretax profit,
    which would carry the stakes' gains the bridge also adds (none of the 13); a CN company's wealth products in 其他流动资产 earn 投资收益 now set apart, but
    the asset isn't separable from the line; the multiples' P/E (own GAAP history) is still applied to the
    consensus's own-basis EPS, a mix for stage 15's "one main method per type".
  - Before / after on the 25 cached companies, the same prices and consensus (only the new fields fetched; Nasdaq's
    surprise tables, Yahoo's trailing figures, Eastmoney's new lines). One rating changes: TSMC 持有 -> 买入 (fair value
    637 -> 661, its excess +55% against a 50% band; the trailing year to September). The large moves: NVIDIA's DCF
    +48% (175 -> 258, fair value +16%, 持有): its second year was a model year at 79%, now growth 24% a year to
    year 5 from its one consensus year's 82%; Palantir +24% and Snowflake +34% (both 卖出) the same way; 腾讯 -12% (624
    -> 552, 买入): operating profit 303 -> 278bn without associates' share and interest income, associates at book
    +330bn, consensus growth from Yahoo's own trailing EPS (first-year margin 32% where it was 40%). The rest move
    6.4% or less (Alibaba's DCF +6.4%). Consensus-year margins above the company's 10-year best, each with its reason: at or below the trailing
    margin (NVIDIA 65/62, Palantir 43/32, TSMC 55/51, 百济 20/-16: its first profitable year), or both forecasts imply
    it (Apple 34/33 in its second year: EPS +10% on revenue +8%; Lilly 50/41: EPS +47% on revenue +19%; Micron 84 and 88/75: EPS +133% on revenue +107% in its
    upcycle; Amazon 16/11: EPS +38% on revenue +16%). 百济's P/E 101 -> 68 is its third-quarter report, fetched
    with the statements, not a rule.
  - Tests: the consensus basis and the window rule, the trailing EPS per source, the CN, HK and US operating profit,
    the CN and HK parsers' new lines (Moutai's and Tencent's), Apple's long-term securities, Nasdaq's surprise table
    and TSMC's Yahoo trailing figures on saved samples; the sales-growth test now takes the share once. 272 pass.
  - The fresh-context stage review (one, on Sonnet) found no number from DeepSeek and no rule for one name. Fixed
    from it: a CN or HK line a report leaves empty (五粮液's 公允价值变动收益 since 2024) took the last period that had
    one in the trailing twelve months; such a line is now zero that period (sheet.ttm's sparse lines). Corrected in
    this entry: financial firms' operating profit, Alibaba's move, Apple's reason, the 20-F balance date.
- Stage 14 (research long-run assumptions; the review of 2026-11-13, R2 and R4): done 2026-11-14. Each rule from
  published evidence, measured in our three markets by a committed script (backtest/persistence.py on
  stockreport/research/fade.py; its output is BACKTEST.md section 28); the rules are in "Forecast" and "As built"
  (stable period):
  - Margins: an own-median target is approached by the measured annual share kept, above and below apart, net of
    the market's drift (CN 0.92 / 0.85, US 0.85 / 0.59, HK 0.88 / 0.85); before, every margin reached its 8-year
    median by year 5. PLAN.md's "US 0.28 after 3 years" isn't reproduced and is replaced.
  - Growth past the consensus: the measured share of one year's excess kept in each of the next years
    (non-increasing: CN 0.25-0.05, US 0.30-0.13, HK 0.20-0.02); before, one 5-year share flat to year 5. The check
    the brief asked for: a one-year excess keeps about what a three-year one does the next year, and the drop after a
    high-growth year is what the history shows, so no even fade from the consensus year.
  - The moat graded (track x edge, faded by the measured excess-return share kept a year: CN 0.911, US 0.954, HK
    0.878, for at most Morningstar's 15-year stage II, then the return on new capital at its cost); before, half the
    edge for ever for a return above its cost in every one of 8+ years, else none.
  - Stable growth at the yield unless the terminal value fails the skill's own sensitivity test (+0.5 point at most
    +1/9); before, the yield but at least 5 points below the stable cost. Only 五粮液's dividend model (cost of equity
    5.34%) and the two REITs' dividend models (already capped by their own growth) sit below the yield; every DCF
    takes it (CN 1.61%, US 5.10%, HK 3.95%).
  - Before / after on the 25 cached companies, the same fact sheets (the CN and HK statements cached before stage 13
    lacked its new lines and were fetched again once, then both runs read the same files; before = the code at stage
    13's commit):
  | company | type | DCF before -> after | fair value before -> after | excess / band before -> after | rating |
  |---|---|---|---|---|---|
  | 五粮液 000858 | income | 130 -> 125 (-3%) | 98.9 -> 94.1 (-5%) | +28% / 25% -> +22% / 30% | 买入 -> 持有 |
  | 比亚迪 002594 | fast_grower | 90.1 -> 95.8 (+6%) | 104 -> 107 (+3%) | +21% / 20% -> +25% / 25% | 买入 |
  | 招商银行 600036 | bank | - | 48.1 -> 49.6 (+3%) | +10% / 10% -> +14% / 10% | 买入 |
  | 恒瑞医药 600276 | ordinary | 29.9 -> 31.0 (+4%) | 47.9 -> 48.4 (+1%) | -11% / 60% -> -10% / 55% | 持有 |
  | 贵州茅台 600519 | ordinary | 1937 -> 1968 (+2%) | 1799 -> 1816 (+1%) | +20% / 20% -> +21% / 20% | 买入 |
  | 中国神华 601088 | income | 72.7 -> 70.9 (-2%) | 44.9 -> 46.1 (+3%) | -9% / 55% -> -7% / 50% | 持有 |
  | 中国平安 601318 | insurer | - | 61.7 -> 63.7 (+3%) | +15% / 30% -> +18% / 25% | 持有 |
  | 君实生物 688180 | loss_making | 0 -> 0 | 9.3 -> 9.3 | -77% / 75% -> -77% / 75% | 卖出 |
  | 百济神州 688235 | ordinary | 134 -> 136 (+2%) | 143 -> 145 (+1%) | -55% / 70% -> -55% / 75% | 持有 |
  | 腾讯控股 00700 | ordinary | 550 -> 547 (-1%) | 648 -> 646 (-0%) | +49% / 20% -> +48% / 20% | 买入 |
  | 领展房产基金 00823 | reit | - | 41.3 -> 41.3 | -2% / 10% -> -2% / 10% | 持有 |
  | 比亚迪股份 01211 | fast_grower | 98.8 -> 115 (+16%) | 84.1 -> 94.2 (+12%) | +17% / 45% -> +31% / 50% | 持有 |
  | 中国平安 02318 | insurer | - | 67.8 -> 67.9 (+0%) | +31% / 20% -> +31% / 15% | 买入 |
  | Apple AAPL | ordinary | 162 -> 153 (-6%) | 248 -> 242 (-2%) | -40% / 30% -> -41% / 35% | 卖出 |
  | Amazon AMZN | ordinary | 59.3 -> 77.0 (+30%) | 191 -> 201 (+5%) | -38% / 75% -> -34% / 75% | 持有 |
  | Alibaba BABA | ordinary | 140 -> 146 (+4%) | 155 -> 158 (+2%) | +47% / 45% -> +51% / 50% | 买入 |
  | JPMorgan JPM | bank | - | 298 -> 277 (-7%) | -21% / 30% -> -27% / 20% | 持有 -> 卖出 |
  | Eli Lilly LLY | fast_grower | 332 -> 489 (+47%) | 569 -> 670 (+18%) | -68% / 75% -> -61% / 60% | 持有 -> 卖出 |
  | Micron MU | cyclical | 899 -> 938 (+4%) | 760 -> 783 (+3%) | -16% / 65% -> -13% / 65% | 持有 |
  | NVIDIA NVDA | cyclical | 251 -> 185 (-26%) | 224 -> 202 (-10%) | +26% / 50% -> +12% / 50% | 持有 |
  | Novo Nordisk NVO | fast_grower | 41.0 -> 52.2 (+27%) | 40.6 -> 47.7 (+18%) | -7% / 45% -> +10% / 40% | 持有 |
  | Realty Income O | reit | - | 56.9 -> 56.9 | -9% / 15% -> -9% / 15% | 持有 |
  | Palantir PLTR | fast_grower | 24.6 -> 22.5 (-9%) | 52.9 -> 51.4 (-3%) | -79% / 75% -> -80% / 75% | 卖出 |
  | Snowflake SNOW | loss_making | 53.3 -> 50.9 (-5%) | 116 -> 115 (-1%) | -71% / 50% -> -72% / 55% | 卖出 |
  | TSMC TSM | ordinary | 398 -> 366 (-8%) | 649 -> 632 (-3%) | +49% / 45% -> +45% / 50% | 买入 -> 持有 |
  - The large moves, each by the rule that caused it. A margin above its median now keeps part of its gap: DCF +47%
    (Lilly: the consensus year's 54% falls to 33% by year 10, not to its 25% median by year 5), +30% (Amazon: 6.5% in
    year 10 against a 5.6% median) and +16% (BYD Electronic, with a higher year-2 growth from HK's one-year share). The
    growth profile: -26% (NVIDIA: 82%, then 30%, then 16% a year to year 5, where the flat share gave 24%; plus its
    moat's fade), -9% Palantir. The graded moat: +27% (Novo Nordisk: 7 years of record, under the old 8, now 100% of
    them above its cost); the end of excess returns for ever: JPMorgan's excess-return value -12%, Apple -6% and
    TSMC -8% (with the growth profile). Four ratings change, each at a band's edge: 五粮液 买入 -> 持有 (the dividend
    model's growth now 5 points below its own 5.34% cost of equity, 0.84% -> 0.34%: value 86 -> 78, so its methods
    disagree more and the band widens to 30%; its +22% stays inside); JPMorgan 持有 -> 卖出 (excess returns now end;
    the band narrows with them, -27% against 20%); Lilly 持有 -> 卖出 (its DCF moves toward the peers' EV/Sales, the
    methods' half-range falls from 79% to 55%, a 60% band, and its -61% is just outside); TSMC 买入 -> 持有 (+45%
    against a band widened to 50% by the lower DCF). The CN financials gain 3% (one weak year no longer removes their
    moat; the floor's implied cost of equity is solved at the yield). The rest move 6% or less.
  - Not changed, stated: return on equity stands for return on capital in the history tables, and the CN and HK
    margins are net (扣非) margins, the tables having no operating profit; the hurdle is today's stable cost in every
    year; 3 (margins) and 5 (returns) years are measured and the rest extrapolated by a constant annual share (Fama and
    French's model); everything is survivors only. Stage 15 (the rating on the market's implied return) changes the
    cost of capital, which the moat's hurdle and track follow at run time.
  - Judgement calls, stated (the stage review asked for them plainly): netting the market's drift (a reasoned choice,
    not a published one: a decade's market-wide trend isn't a company forecast). As measured instead (kept a year
    above / below: CN 0.76 / 0.98, US 0.94 / 0.36, HK 0.71 / 0.97) the DCF would be Lilly 626 (not 489), TSMC 403
    (366; fair value 652, 买入), Amazon 90 (77), 五粮液 113 (125), BYD Electronic 107 (115), 茅台 1954 (1968); no
    other rating moves. The moat's minimum record of 5 years (was 8) is the plan's minimum for a company's own history
    (as for its margin); it is what gives Novo Nordisk, with 7 years, a moat. One horizon per measure (3 years for
    margins, 5 for returns), the longest every market measures with 3 or more start years. pb_roe (brokers, a third
    of a cyclical's value) still capitalizes its average ROE for ever, with only the tested growth: one main method
    per type is stage 15's.
  - Tests: dcf.terminal and excess_terminal, tested_growth (the 5-point case and the DCF case), the graded moat, the
    margin path above and below, the growth shares after a consensus year and after a 3-year trend, the shares from
    the history, the pool-adjacent-violators, the margin gap and the excess return kept net of the drift; the Ginzu,
    excess-return and base-rate tests updated to the new signatures. 276 pass.
  - The fresh-context stage review (one, on Sonnet) found no correctness bug and no rule for one name; every number
    in this entry, "Forecast" and the stable period reproduced from the script and the before/after files. Fixed from
    it: an unused import; the print-only measurement code (excess_odds, the deciles' slope) moved from fade.py to the
    script; a test for the excess return kept. Answered here: the judgement calls above with the as-measured effect;
    the thin US history (3 start years for margins, growth years 3-5 pooled by the monotone fit) makes the US rates the
    least sure, and they drive Lilly, Amazon and NVIDIA; a company's track lowers its starting excess while the fade
    is the one measured on 5-of-5 records.
- Stage 15 (research rating; the review of 2026-11-13, R1 and R3 and the skills' section): done 2026-11-15. The rules
  and their evidence are in "Rating" (and the type table, "Valuation and target price", "As built"):
  - Each market's implied return from its members in the 2026-11-14 snapshot under this model's cash-flow rules
    (research/market.py, dcf.fcfe): CN 8.48% (premium 6.87% over a 1.61% yield; Damodaran publishes 5.14%), US 6.69%
    (1.62% over 5.08%; 4.46%), HK 10.63% (8.45% over 2.18%; 5.01%); 794, 792 and 399 members, their ROE history covering
    91-93% of today's book. The market at that return is worth 1.0000 of its price in every valuation.json; a test also
    checks a market at book earning 10% comes out at exactly 10%. The stock's cost of equity is the yield + the premium
    of the market that prices it + Damodaran's country risk difference, at a beta of 1; the CN and HK bank floor is gone
    (value.implied_floor removed).
  - One main method per type (value.METHODS) gives the fair value; the band is its bear-to-bull half-range alone; most
    cross-checks rating the opposite way make the state unresolved (五粮液: its DCF and its yield history both say 买入
    against the dividend model's 卖出). pb_roe is now the excess-return model on the average ROE with the graded moat's
    fade (it capitalized the average for ever).
  - The skills' checks: BYD's two lines (002594, 01211) fail the quality screen (10-year net margin under 5%) and 百济
    too: a 买入 would be blocked (none is one); 君实's checklist veto likewise. Beneish's flag (Micron, NVIDIA) or two
    earnings-review signals (茅台, Lilly, NVIDIA, Snowflake) widen the band a step. No dividend model's dividend is cut by
    its cover today (五粮液's free cash flow covered its dividends 1.7 times over 5 years, 神华's 1.2; the two REITs'
    isn't measured).
  - The tail: Tencent's VIE (the yearly chance that would take its 持有 to 卖出: 16%) and Alibaba's (58%); its US
    delisting converts into 09988. Data fetched for it: Alibaba's 20-F sections (none cached) and four HK names' sections
    again (00700, 01211, 02318, 00823; cached before the VIE flag existed; 01167's cache was cleared and comes back with
    its next report).
  - Before / after on the 25, the same data: the rebuild ran past midnight and refetched the day's prices, so before is
    stage 14's code (a checkout of 4d0b9dc) on the same 2026-11-15 caches as after; on 2026-11-14's it had reproduced
    stage 14's after file to the cent, and the new day's prices move one before-rating (TSMC 持有 -> 买入, +51% against
    50%). Excess = the main method's gap against the market's return / the band (before: the weighted fair value's
    against Damodaran's premium, its band including the methods' half-range):
  | company | type | rating | fair value | excess / band before -> after | cross-checks | implied / required |
  |---|---|---|---|---|---|---|
  | 五粮液 000858 | income | 持有 | 93.6 -> 55.6 | +24% / 30% -> -29% / 15% | DCF +21%, yield +20%: unresolved | 6.6% / 8.5% |
  | 比亚迪 002594 | fast_grower | 买入 -> 持有 | 107 -> 83.1 | +29% / 25% -> -3% / 30% | EV/Sales +61%, PEG +12% | 8.3% / 8.5% |
  | 招商银行 600036 | bank | 买入 | 49.6 -> 73.7 | +14% / 10% -> +68% / 15% | P/B own +9% | 15.4% / 8.5% |
  | 恒瑞医药 600276 | ordinary | 持有 -> 卖出 | 48.4 -> 25.4 | -5% / 55% -> -55% / 20% | P/E own +71%, peers -20% | 3.8% / 8.5% |
  | 贵州茅台 600519 | ordinary | 买入 -> 持有 | 1815 -> 1365 | +23% / 20% -> -10% / 20% | P/E own +26%, peers -11% | 7.7% / 8.5% |
  | 中国神华 601088 | income | 持有 -> 卖出 | 46.2 -> 38.9 | -10% / 50% -> -26% / 10% | DCF +11%, yield -45% | 6.8% / 8.5% |
  | 中国平安 601318 | insurer | 持有 -> 买入 | 63.7 -> 87.2 | +17% / 25% -> +59% / 55% | P/B own +10% | 14.8% / 8.5% |
  | 君实生物 688180 | loss_making | 卖出 | 9.3 -> 18.6 | -76% / 75% -> -46% / 10% | DCF 0 (EV/Sales stands in) | - / 8.5% |
  | 百济神州 688235 | ordinary | 持有 | 145 -> 110 | -55% / 75% -> -69% / 75% | P/E peers -57% | 2.9% / 8.5% |
  | 腾讯控股 00700 | ordinary | 买入 -> 持有 | 646 -> 412 | +62% / 20% -> -2% / 20% | P/E own +44%, peers +102% | 10.0% / 10.2% |
  | 领展房产基金 00823 | reit | 持有 -> 卖出 | 39.7 -> 21.7 | -6% / 10% -> -53% / 10% | yield own 0% | 6.2% / 12.4% |
  | 比亚迪股份 01211 | fast_grower | 持有 | 91.5 -> 81.9 | +36% / 50% -> +18% / 35% | EV/Sales -60%, PEG -12% | 11.6% / 10.2% |
  | 中国平安 02318 | insurer | 买入 | 67.9 -> 87.5 | +33% / 15% -> +67% / 40% | P/B own +24% | 22.2% / 10.2% |
  | Apple AAPL | ordinary | 卖出 | 242 -> 285 | -41% / 35% -> -26% / 15% | P/E own -21%, peers -15% | 5.5% / 6.7% |
  | Amazon AMZN | ordinary | 持有 -> 卖出 | 201 -> 127 | -34% / 75% -> -59% / 50% | P/E own +48%, peers -22% | 3.8% / 6.7% |
  | Alibaba BABA | ordinary | 买入 -> 持有 | 158 -> 78.5 | +62% / 50% -> -26% / 75% | P/E own +42%, peers +84% | 8.2% / 10.2% |
  | JPMorgan JPM | bank | 卖出 -> 持有 | 277 -> 364 | -28% / 20% -> +0% / 40% | P/B own -27% | 6.7% / 6.7% |
  | Eli Lilly LLY | fast_grower | 卖出 | 670 -> 831 | -62% / 60% -> -48% / 40% | EV/Sales -69%, PEG -18% | 4.4% / 6.7% |
  | Micron MU | cyclical | 持有 -> 买入 | 782 -> 1640 | -9% / 65% -> +104% / 75% | normalized P/E -28%, ROE model +4% | 12.5% / 6.7% |
  | NVIDIA NVDA | cyclical | 持有 -> 买入 | 202 -> 370 | +15% / 50% -> +121% / 50% | normalized P/E +79%, ROE model +273% | 11.1% / 6.7% |
  | Novo Nordisk NVO | fast_grower | 持有 -> 买入 | 47.7 -> 92.8 | +9% / 40% -> +120% / 10% | EV/Sales +24%, PEG -57% | 11.5% / 6.7% |
  | Realty Income O | reit | 持有 | 56.8 -> 58.9 | -7% / 15% -> -1% / 10% | yield own +9% | 6.7% / 6.7% |
  | Palantir PLTR | fast_grower | 卖出 | 51.4 -> 36.8 | -79% / 75% -> -85% / 75% | EV/Sales -82%, PEG -22% | 1.5% / 6.7% |
  | Snowflake SNOW | loss_making | 卖出 -> 持有 | 115 -> 100 | -70% / 55% -> -72% / 75% | EV/Sales -48% | 2.7% / 6.7% |
  | TSMC TSM | ordinary | 买入 | 632 -> 616 | +51% / 50% -> +50% / 15% | P/E own +79%, peers +148% | 8.9% / 6.7% |
  - Buy / Hold / Sell by reporting currency, as the review asked: CNY 6 / 6 / 1 -> 3 / 7 / 3; USD 0 / 4 / 5 -> 2 / 3 / 4;
    DKK (Novo) 持有 -> 买入, HKD (Link) 持有 -> 卖出, TWD (TSMC) 买入 -> 买入. By listing: CN 3 / 5 / 1 -> 2 / 4 / 3, HK
    2 / 2 / 0 -> 1 / 2 / 1, US 2 / 5 / 5 -> 4 / 4 / 4. All 25: 7 / 12 / 6 -> 7 / 10 / 8. These counts are reported, not
    the test of the change (rule 12): the change follows from R1's mismatch, a rate measured on generous cash flows
    applied to conservative ones, and the market's own price now sets the rate the same rules value it at.
  - The large moves, each by rule. The rate: CN's premium 5.14% -> 6.87% (the stable cost 5.84% -> 8.48%) lowers every
    CN value (茅台 1815 -> 1365, its cost of equity 5.34% -> 8.48% at a beta of 1 where 0.73 was; 五粮液's dividend
    model 94 -> 56; 恒瑞, 神华, 比亚迪); HK's 5.01-5.14% -> 8.45% lowers Tencent (646 -> 412: its price implies 10.0% a
    year against the 10.2% its market asks), BYD's H line and Link (an HKD REIT priced at 6.2% a year where its market
    asks 12.4% in HKD terms: 卖出; its own yield history calls it fair); the US's 4.46% -> 1.62% (the stable cost 9.33%
    -> 6.72%) raises every US value (NVIDIA, Micron and Novo Nordisk, priced at 11-12.5% a year, 持有 -> 买入;
    JPMorgan 卖出 -> 持有; Apple, Lilly and Palantir stay 卖出 at 5.5%, 4.4% and 1.5%). The floor's end: 招商银行 and
    the two 平安 lines from a cost of equity of 12.7-15.6% to 8.5% and 10.2% (平安 A 持有 -> 买入). One main method:
    Amazon's DCF alone (its own P/E history, 5 times the DCF, carried a quarter of the weight; implied 3.8%) 持有 ->
    卖出; Palantir's and Lilly's multiples no longer averaged in; TSMC's band 50% -> 15% (the methods' disagreement had
    set it). The market that prices it: Alibaba's cost of equity 5.9% -> 10.2% (Hong Kong's premium, as its HK line
    09988's) 买入 -> 持有. 君实's DCF equity value is negative: EV/Sales gives its fair value (9.3 -> 18.6, 卖出).
    Snowflake: its bear case now values the equity at 0 (a 0 had fallen back to the base case), so its scenarios alone
    give the 75% band and its -72% sits inside: 卖出 -> 持有.
  - Judgement calls, with their effect measured (the rebuild without saving): CAPM betas at the implied premium in
    place of beta 1 change one rating (Snowflake 持有 -> 卖出, -78% against 75%); Alibaba at the US premium would be
    买入 +164% at a 3.9% CNY cost of equity. "Recurring" uncovered dividends as 3 of 5 years, two earnings signals for a
    red flag and the VIE count of 10 (36 and 184 against at most 1 on the six reports read) are code's readings; none
    changes a rating today.
  - Not changed, stated: fade.excess_keep still measures its kept share above Damodaran's stable cost (a sample
    threshold, not a price; changing it would make the market's implied return depend on itself); a US-listed non-USD
    reporter's base rate is the US table's (USD filers), Alibaba's CNY cash flows growing at the US largest fifth's
    6.8% to year 5; the band is symmetric in the gap, so at a 75% band and the US market's 6.7% a stock must trade at
    about 3.2 times its fair value to be 卖出 (Snowflake at 2.9 times and 百济 at 2.6 are 持有); Morningstar's
    overvaluation steps differ from its undervaluation ones, but they weren't verified here, so not borrowed; Link and
    other HK-domestic companies take the HK premium, which its mainland members set; the market's aggregate uses today's
    members (survivors), its ROE reverting to its own median where a company's margin reverts (one mechanism in equity
    terms, the other in operating terms), and no consensus excess growth; Nasdaq's adjusted basis for the US on both
    ends of its consensus growth.
  - Tests: dcf.fcfe (at the cost of equity: the book; a perpetuity), the market at its price and a market at book at
    exactly its ROE, the cost of equity and the market that prices it, the stock's implied return, the rates at another
    return, the excess-return model on an average ROE, the main method's choice, the band and its widening, the
    cross-checks' majority and the blocks, the checks by type, the dividend cover and its cut in the dividend model,
    the tail's break-even, the VIE marker count; the end-to-end sample's valuation.json rebuilt from its own fact sheet.
    288 pass.
  - The fresh-context stage review (one, on Sonnet) found no rule written for a name and every number checked in the
    table matching the files. Fixed from it: a bear value of exactly 0 fell back to the base case (Snowflake's band); the
    cross-checks' median over two checks was their average (Novo Nordisk was unresolved only through it): now a count;
    a levered company's DCF stepped from its WACC to an all-equity stable cost (Tencent 9.1% -> 10.2%): now the WACC in
    every year; a negative 5-year cover didn't cut the dividend; the uncovered-dividend gate read REITs, whose cover
    isn't measured; tests for the dividend cut, the VIE marker and a non-circular market case; this entry's "BYD
    Electronic" (01211 is BYD's H line) and "3.7 times". Answered: the 12-month fair value is the main method's value
    rolled forward a year, as before; the counts by currency are reported because the review asked for them, not as
    the measure (above).
- The US caches (2026-11-15, a fix found by the check of stage 15's 25 valuations): all 12 US `consensus.json` and
  `statements.csv.gz` files were written before stage 13. The consensus lacked Nasdaq's last four quarters, so
  `value.trailing_eps` fell back to GAAP profit for every US name and stage 13's basis rule was off; the statements
  lacked the non-operating assets, so none were in the equity bridge. A cache without the field is now refetched
  however fresh (facts.predates; a failed SEC refresh keeps the cache, as `cached` does). Rebuilt the same day on the
  same prices: every US `eps0_basis` is Nasdaq's last four quarters; Amazon's trailing EPS 12.46 -> 7.28 (its
  Anthropic gains out), its first-year margin 9.1% -> 15.5%, fair value 127 -> 173 (卖出, -42% against 40%); Alibaba
  78.5 -> 107 (CNY 332bn of stakes at book now in the bridge; +4%, 持有), Apple 285 -> 290 (80.2bn), Lilly 831 -> 794,
  NVIDIA 370 -> 376, TSMC 616 -> 605 (ratings unchanged). One rating moves, from the newer consensus rather than the
  basis: Realty Income 持有 -> 买入
  (Nasdaq's FFO forecasts revised to 4.44 / 4.58 from 4.52 / 4.67, so the dividend model's 5-year growth is 2.6% where
  it was 1.1%; fair value 58.9 -> 67.8, +14% against a 10% band).
- Stage 18 (research; the check of stage 15's 25 valuations, 2026-11-15, faults 1-3, after the US caches above): done
  2026-11-15. Three rules, each with its published evidence in the method sections:
  - A cyclical normalized on its capital ("As built", Cyclical; value.normal, dcf.fcff's `earned`): Damodaran's
    average return on capital x today's capital, read at the source, where the margin was normalized on the consensus
    revenue (Micron's price peak); the consensus years earned as forecast, then the normal year at the base rate, no
    consensus excess carried on ("Ups and Downs": that double counts growth). The own-P/E check takes the same normal
    revenue.
  - Each stock set against its group ("Rating", the stock's group; market.select, value.group_of): the members valued
    in its form (financials or not) and, in Hong Kong, of its home (China-based or not), each group at its own price
    (1.0000 in every valuation.json); page 1 states the gap between the forms. CN 12.83% / 6.31%, US 8.21% / 6.54%,
    HK China-based 15.00% / 9.05%, others 7.68% / 7.59%.
  - Morningstar's two-sided table on price over fair value, the level from 25th / 75th percentile scenarios combined
    as independent ("Rating"; judge.uncertainty, judge.scenarios): 5 stars at a 20-75% discount, 1 star at a
    25-300% premium, where the project had a symmetric 10-75% band on the gap.
  - Before / after on the 25, the same caches and prices (2026-11-15; the US after the patch above). Rating at stage
    15 / after the patch / fix 1 / fix 2 / fix 3, one entry when it never moved:
  | company | type | rating: 15 / 0 / 1 / 2 / 3 | fair value 15 -> 18 | 15: excess / band | 18: price / fair vs buy / sell (level) | group return |
  |---|---|---|---|---|---|---|
  | 五粮液 000858 | income | 持有 | 55.6 -> 76.5 | -29% / 15% | 0.99 vs 0.80 / 1.25 (low) | 6.3% |
  | 比亚迪 002594 | fast_grower | 持有 | 83.1 -> 113 | -3% / 30% | 0.75 vs 0.70 / 1.35 (med) | 6.3% |
  | 招商银行 600036 | bank | 买入 / 买入 / 买入 / 买入 / 持有 | 73.7 -> 55.3 | +68% / 15% | 0.84 vs 0.80 / 1.25 (low) | 12.8% |
  | 恒瑞医药 600276 | ordinary | 卖出 | 25.4 -> 31.9 | -55% / 20% | 1.59 vs 0.70 / 1.35 (med) | 6.3% |
  | 贵州茅台 600519 | ordinary | 持有 / 持有 / 持有 / 买入 / 持有 | 1,365 -> 1,823 | -10% / 20% | 0.82 vs 0.60 / 1.55 (high) | 6.3% |
  | 中国神华 601088 | income | 卖出 / 卖出 / 卖出 / 持有 / 持有 | 38.9 -> 53.1 | -26% / 10% | 0.96 vs 0.80 / 1.25 (low) | 6.3% |
  | 中国平安 601318 | insurer | 买入 / 买入 / 买入 / 持有 / 持有 | 87.2 -> 65.9 | +59% / 55% | 0.88 vs 0.70 / 1.35 (med) | 12.8% |
  | 君实生物 688180 | loss_making | 卖出 | 18.6 -> 18.6 | -46% / 10% | 1.70 vs 0.80 / 1.25 (low) | 6.3% |
  | 百济神州 688235 | ordinary | 持有 / 持有 / 持有 / 持有 / 卖出 | 110 -> 142 | -69% / 75% | 2.10 vs 0.60 / 1.55 (high) | 6.3% |
  | 腾讯控股 00700 | ordinary | 持有 | 412 -> 467 | -2% / 20% | 0.89 vs 0.80 / 1.25 (low) | 9.1% |
  | 领展房产基金 00823 | reit | 卖出 / 卖出 / 卖出 / 卖出 / 持有 | 21.7 -> 35.5 | -53% / 10% | 1.15 vs 0.80 / 1.25 (low) | 7.6% |
  | 比亚迪股份 01211 | fast_grower | 持有 | 81.9 -> 93.9 | +18% / 35% | 0.74 vs 0.70 / 1.35 (med) | 9.1% |
  | 中国平安 02318 | insurer | 买入 | 87.5 -> 71.7 | +67% / 40% | 0.78 vs 0.80 / 1.25 (low) | 15.0% |
  | Apple AAPL | ordinary | 卖出 / 卖出 / 卖出 / 卖出 / 持有 | 285 -> 299 | -26% / 15% | 1.27 vs 0.70 / 1.35 (med) | 6.5% |
  | Amazon AMZN | ordinary | 卖出 / 卖出 / 卖出 / 持有 / 卖出 | 127 -> 178 | -59% / 50% | 1.59 vs 0.70 / 1.35 (med) | 6.5% |
  | Alibaba BABA | ordinary | 持有 | 78.5 -> 120 | -26% / 75% | 0.85 vs 0.80 / 1.25 (low) | 9.1% |
  | JPMorgan JPM | bank | 持有 | 364 -> 309 | +0% / 40% | 1.19 vs 0.60 / 1.55 (high) | 8.2% |
  | Eli Lilly LLY | fast_grower | 卖出 | 831 -> 820 | -48% / 40% | 1.83 vs 0.60 / 1.55 (high) | 6.5% |
  | Micron MU | cyclical | 买入 / 买入 / 持有 / 持有 / 持有 | 1,640 -> 799 | +104% / 75% | 1.04 vs 0.70 / 1.35 (med) | 6.5% |
  | NVIDIA NVDA | cyclical | 买入 / 买入 / 持有 / 买入 / 持有 | 370 -> 257 | +121% / 50% | 0.67 vs 0.50 / 1.75 (v.high) | 6.5% |
  | Novo Nordisk NVO | fast_grower | 买入 | 92.8 -> 95.5 | +120% / 10% | 0.46 vs 0.70 / 1.35 (med) | 6.5% |
  | Realty Income O | reit | 持有 / 买入 / 买入 / 买入 / 持有 | 58.9 -> 68.1 | -1% / 10% | 0.88 vs 0.80 / 1.25 (low) | 6.5% |
  | Palantir PLTR | fast_grower | 卖出 | 36.8 -> 39.7 | -85% / 75% | 4.51 vs 0.60 / 1.55 (high) | 6.5% |
  | Snowflake SNOW | loss_making | 持有 / 持有 / 持有 / 持有 / 卖出 | 100 -> 108 | -72% / 75% | 2.88 vs 0.50 / 1.75 (v.high) | 6.5% |
  | TSMC TSM | ordinary | 买入 | 616 -> 624 | +50% / 15% | 0.67 vs 0.80 / 1.25 (low) | 6.5% |
  - All 25: 7 / 10 / 8 -> 3 / 15 / 7 (Buy / Hold / Sell); CN 2 / 4 / 3 -> 0 / 6 / 3, HK 1 / 2 / 1 -> 1 / 3 / 0, US 4 /
    4 / 4 -> 2 / 6 / 4. Reported, not the test of the change (rule 12).
  - The large moves, each by rule. Fix 1: Micron's fair value 1,673 -> 786 (买入 -> 持有), its normal operating profit
    20.2bn where the consensus years earn 231bn and 282bn, both checks now near its price (520, 857); NVIDIA 376 -> 249
    (买入 -> 持有 at +46% against a 50% band): its normal year is about its trailing year, and its value falls with the
    consensus year's excess no longer carried (year 2 at 6.8% where it was 29.5%, years 3-5 at 6.8% where 16.3%).
    Fix 2, the group's return: the CN non-financials' 6.31% for the CN market's 8.48% raises 五粮液 (DDM 55.6 -> 76.5),
    比亚迪, 恒瑞, 茅台 (1,365 -> 1,823: 持有 -> 买入 at +24% against 20%), 神华 (38.9 -> 53.1: 卖出 -> 持有) and 百济;
    the CN financials' 12.83% lowers 招商银行 (73.7 -> 55.3, still 买入 at +21% against 10%) and 平安 A (87.2 -> 65.9:
    买入 -> 持有); in Hong Kong Link's 7.59% (12.4% -> 7.2% in HKD) raises it 21.7 -> 35.5 (still 卖出 at -14% against
    10%), the China-based non-financials' 9.05% raises Tencent, BYD's H line and Alibaba (107 -> 120 after the patch's
    stakes), the China-based financials' 15.00% lowers 平安 H (87.5 -> 71.7, 买入); the US non-financials' 6.54%
    moves Amazon to the band's edge (-40% against 40%: 卖出 -> 持有) and NVIDIA over it (+51% against 50%: 持有 -> 买入),
    the US financials' 8.21% lowers JPMorgan 364 -> 309. Fix 3, Morningstar's table and the level: 招商银行 (0.84 of
    fair value at low uncertainty, 5 stars at 0.80) and Realty Income (0.88) 买入 -> 持有, the low level's 20%
    discount replacing the brokers' 10%; 茅台 买入 -> 持有 (0.82: medium from its scenarios, high with its earnings
    signals, inventory faster than revenue and cash below a widening profit); NVIDIA 买入 -> 持有 (0.67 at very high:
    the moat off -25%, its margin quartiles ±28%, plus its two red flags); Link 卖出 -> 持有 (1.15, 1 star at 1.25);
    Apple 卖出 -> 持有 (1.27, medium: its moat off -24%); Amazon 持有 -> 卖出 (1.59 against medium's 1.35); 百济 (2.10,
    high) and Snowflake (2.88, very high) 持有 -> 卖出: their margin scenarios now take the mature peers' quartiles,
    the margin they are valued at, not their own loss history's swings, which had zeroed the bear case and set
    "extreme" (1 star at 4 times fair value). Novo Nordisk stays 买入 at 0.46 of fair value with medium uncertainty
    (the moat off -26%, growth ±14%): its value at no moat, 71, is still above its price of 41.6.
  - A fault found and fixed in the stage: earnings-review's "cash flow below profit and widening" read a loss-maker's
    positive cash flow as below profit (a negative ratio); it is measured only in years with a profit now. It set
    Snowflake's level a step too high (very high -> extreme).
  - Judgement calls, with their effect measured (nothing saved): carrying a cyclical's consensus excess on its normal
    year at the measured shares (stage 14's rule) would make NVIDIA 442 and 买入 (0.39 of fair value at very high),
    Micron 819 (持有); not adopted, as "Ups and Downs" counts it twice, and NVIDIA's type is the type test's (Damodaran's
    semiconductor industry and a margin that halved in FY2023; he values NVIDIA itself as a growth story: a type
    question, a follow-up). The scenario inputs added together instead of combined as independent: 百济, Lilly and
    Snowflake 卖出 -> 持有 (extreme). Hong Kong's home by Damodaran's country alone (no CNY test: the red chips in the
    "others" group, whose non-financials then imply 10.06%): Link 持有 -> 卖出, Alibaba 持有 -> 买入. The level as
    the lowest whose 5-star discount covers the half-range: code's reading (Morningstar publishes no cut-offs).
  - Not changed, stated: the analysts' range is its ends, wider than its quartiles; the moat's two cases are its two
    outcomes; a bank's or insurer's scenarios are the analysts' range and its ROE's quartiles (and the moat where it
    has one): its book grows by retention, so growth beyond the consensus isn't an input, and 平安 H's 买入 sits at
    0.784 of fair value against low's 0.80 on that narrower set; HK's other financials are 12 members (above the 10-firm floor); China-based ADRs stay members of the US
    groups while priced in Hong Kong themselves; sheet.history's return on capital still keeps the stakes in its capital
    while its EBIT leaves their income out (stage 13; the cyclical's normal year takes them out on both sides, from the
    statements' per-year stakes now kept in the history); NVIDIA's cash in the bridge misses its marketable securities in
    the FY2026 10-K (10.6bn; the tag isn't one us.py reads); Amazon 卖出, Novo Nordisk 买入 and 恒瑞 卖出 are model
    views against the street (41 buys; 0 buys; +49% with 21 buys), from Amazon's 8-year median margin, Novo's moat and
    恒瑞's one consensus year without its pipeline; Micron's 799 rests on its two consensus years (231bn and 282bn of
    operating profit against a normal 20.2bn): if the peak isn't delivered its value falls with it.
  - Tests: the normal year (capital, the margin variant), the earned consensus years in the FCFF, the group selection
    and China-based members, each group at its own price and the small-group fallback, the group's home for the
    country premium, the levels and the two-sided view, the scenarios' combination, the moat off and on, the peers'
    quartiles, the signal with a loss; the end-to-end sample's valuation.json rebuilt from its own fact sheet. 295 pass.
    App Python 11,653 lines (11,485 before; the 9,500 is an estimate): value.py 441, words.py 427.
  - Sources, as read: Damodaran's "Investment Valuation" ch. 22 and Morningstar's Uncertainty Rating FAQ (2022) in
    full at their PDFs; "Ups and Downs" in a copy of the paper; Gebhardt, Lee and Swaminathan as their abstract; Morgan
    Stanley's definitions as its disclosure page's excerpt.
  - The fresh-context stage review (one, on Sonnet) found no correctness bug and no rule written for a name; every
    number checked in this entry matched the files (the ratings by fix, price over fair value, levels, thresholds,
    fair values, counts). Answered here from it: which sources were read where (above; it couldn't reach them); the
    scenario design's judgement calls, with their measured alternatives (above); the financials' narrower scenario set
    and 平安 H at the edge; 恒瑞's and Micron's dependence on one mechanism each; the line count. Fixed from it: none
    needed in code; page 1 names the group by its market ("A股中金融股") where it had put it after the index's name.

- Stage 19 (research; the stage-15 check's faults 4-7 and three items stage 18 found, 2026-11-15): done 2026-11-15.
  One commit per fix, in this order, each rule with its evidence in the method sections:
  - Fix 6, patch: NVIDIA's securities. Its FY2026 10-K tags its 51.95bn of marketable securities with its own
    nvda:MarketableSecuritiesAndEquitySecuritiesFVNI, which SEC's companyfacts (standard taxonomies only) leaves out:
    its cash read 10.6bn. A year with no short-term investments in the standard tags whose second source's cash and
    short-term investments is more than 5% above takes the second source's ("Valuation and target price"). The other
    11 US filers: no gap in their latest year; history years of Alibaba (FY2023-24: its short-term investments were
    untagged before FY2025), Novo Nordisk (2022-24) and TSMC (2022-24, IFRS current investments) take Yahoo's too.
    Its dependent change: the normal year's capital took the latest 10-Q's equity with the 10-K's cash, debt and stakes,
    counting the cash earned since as operating capital; it now takes one balance sheet ("As built", Cyclical).
  - Fix 2, patch: a 20-F filer's country is its home (Yahoo's profile) where Damodaran's company list, which carries
    the home listing and not the ADR, has no match: TSMC Taiwan, Novo Nordisk Denmark ("As built", Beta and ERP).
  - Fix 3, patch: an A+H issuer's H line takes its A line's Eastmoney consensus ("Forecast"; 平安 H and BYD's H line).
  - Fix 7, patch: the return on capital (sheet.history, the moat's) and sales to capital without the stakes the
    bridge values apart, one operating capital with the normal year's ("As built", Forecast).
  - Fix 1, method: the income type's main method is the DCF when 5 years' dividends were outside 80-110% of FCFE
    (Damodaran's rule of thumb, read in his lectures; "Rating"). The evidence names the FCFE model, not the dividend
    model plus excess cash: the DCF is this model's FCFE valuation (the cash kept at book in the bridge).
  - Fix 5, method: a growth firm in an economy-driven cyclical industry is typed by its growth (Damodaran: normalizing
    is "most appropriate for cyclical firms in mature businesses", ch. 22, read at the source; a cycle of 5-10 years;
    commodity producers stay cyclical, their revenue being the price; "Which playbook", the type tests).
  - Fix 4, docs and page 1: Lee, So and Wang cited as their abstract says (implied costs of capital best in the time
    series, characteristic proxies in the cross-section), and page 1 says when the price moved 20% or more in 3
    months while next year's consensus didn't follow (judge.lag; "Rating", the beta paragraph).
  - Before / after on the 25, the same caches and prices (2026-11-15: before is stage 18's code, a checkout of 0994028
    on the same data, which reproduces stage 18's table; each later column is the code after that commit; fix 6
    refetched the 12 US SEC statements with the new column, the rest from caches). Rating at stage 18 / after fix 6 /
    2 / 3 / 7 / 1 / 5 (fix 4 moves no value), one entry when it never moved:
  | company | type | rating: 18 / 6 / 2 / 3 / 7 / 1 / 5 | fair value 18 -> 19 | price / fair 18 -> 19 (level) | main |
  |---|---|---|---|---|---|
  | 五粮液 000858 | income | 持有 / 持有 / 持有 / 持有 / 持有 / 买入 / 买入 | 76.46 -> 116.5 | 0.99 (low) -> 0.65 (med) | ddm -> dcf |
  | 比亚迪 002594 | fast_grower | 持有 | 112.9 -> 115.8 | 0.75 (med) -> 0.73 (med) | dcf |
  | 招商银行 600036 | bank | 持有 | 55.3 -> 55.3 | 0.84 (low) -> 0.84 (low) | excess_return |
  | 恒瑞医药 600276 | ordinary | 卖出 | 31.87 -> 32.04 | 1.59 (med) -> 1.58 (med) | dcf |
  | 贵州茅台 600519 | ordinary | 持有 | 1,823 -> 1,826 | 0.82 (high) -> 0.82 (high) | dcf |
  | 中国神华 601088 | income | 持有 | 53.13 -> 53.13 | 0.96 (low) -> 0.96 (low) | ddm |
  | 中国平安 601318 | insurer | 持有 | 65.91 -> 65.91 | 0.88 (med) -> 0.88 (med) | excess_return |
  | 君实生物 688180 | loss_making | 卖出 | 18.6 -> 18.6 | 1.70 (low) -> 1.70 (low) | evs_peers |
  | 百济神州 688235 | ordinary | 卖出 | 141.9 -> 142.5 | 2.10 (high) -> 2.09 (high) | dcf |
  | 腾讯控股 00700 | ordinary | 持有 | 467.2 -> 489.7 | 0.89 (low) -> 0.85 (med) | dcf |
  | 领展房产基金 00823 | reit | 持有 | 35.48 -> 35.48 | 1.15 (low) -> 1.15 (low) | ddm |
  | 比亚迪股份 01211 | fast_grower | 持有 | 93.91 -> 97.22 | 0.74 (med) -> 0.72 (med) | dcf |
  | 中国平安 02318 | insurer | 买入 / 买入 / 买入 / 持有 / 持有 / 持有 / 持有 | 71.7 -> 67.53 | 0.78 (low) -> 0.84 (low) | excess_return |
  | Apple AAPL | ordinary | 持有 | 298.6 -> 317.5 | 1.27 (med) -> 1.19 (med) | dcf |
  | Amazon AMZN | ordinary | 卖出 | 178.2 -> 178.5 | 1.59 (med) -> 1.59 (med) | dcf |
  | Alibaba BABA | ordinary | 持有 / 持有 / 持有 / 持有 / 买入 / 买入 / 买入 | 119.6 -> 137.3 | 0.85 (low) -> 0.74 (low) | dcf |
  | JPMorgan JPM | bank | 持有 | 308.5 -> 308.5 | 1.19 (high) -> 1.19 (high) | excess_return |
  | Eli Lilly LLY | fast_grower | 卖出 | 820 -> 844 | 1.83 (high) -> 1.78 (high) | dcf |
  | Micron MU | cyclical | 持有 | 798.8 -> 800.8 | 1.04 (med) -> 1.03 (med) | dcf_normal |
  | NVIDIA NVDA | cyclical -> fast_grower | 持有 / 持有 / 持有 / 持有 / 持有 / 持有 / 买入 | 256.7 -> 454.1 | 0.67 (v.high) -> 0.38 (v.high) | dcf_normal -> dcf |
  | Novo Nordisk NVO | fast_grower | 买入 | 95.54 -> 100.5 | 0.46 (med) -> 0.43 (med) | dcf |
  | Realty Income O | reit | 持有 | 68.06 -> 68.06 | 0.88 (low) -> 0.88 (low) | ddm |
  | Palantir PLTR | fast_grower | 卖出 | 39.71 -> 39.71 | 4.51 (high) -> 4.51 (high) | dcf |
  | Snowflake SNOW | loss_making | 卖出 | 107.6 -> 106.7 | 2.88 (v.high) -> 2.91 (v.high) | dcf |
  | TSMC TSM | ordinary | 买入 | 624 -> 562.6 | 0.67 (low) -> 0.74 (low) | dcf |
  - All 25: 3 / 15 / 7 -> 5 / 13 / 7 (Buy / Hold / Sell); CN 0 / 6 / 3 -> 1 / 5 / 3, HK 1 / 3 / 0 -> 0 / 4 / 0, US 2 /
    6 / 4 -> 4 / 4 / 4. Reported, not the test of the change (rule 12).
  - The large moves, each by rule. Fix 6: NVIDIA 257 -> 118 (持有 at 1.46): with its 52bn of securities in cash and its
    capital on one date, its operating capital at its FY2026 year end is 81bn where it was 205bn, and its 10-year
    average return of 115% on it gives a normal operating profit of 93bn, half its trailing 198bn: the normalization's
    premise (capital a peak doesn't inflate) fails for a firm whose capital lags its revenue (fix 5). Fix 2: TSMC 626
    -> 563 (Taiwan's country premium 0.54 point over the US's; still 买入 at 0.74 against low's 0.80); Novo Nordisk
    95.6 -> 100.3 (Denmark's 0.23 point below). Fix 3: 平安 H's consensus becomes its A line's (7.28 / 8.13 for 2026-27
    where Yahoo's one year was 8.42): implied 22.2% -> 19.7% against the A line's 14.8% (the rest is the H price's
    discount to A and the HK China-based financials' 15.0% against CN's 12.8%), 71.7 -> 67.5, 买入 -> 持有 (0.84 against
    low's 0.80); BYD's H line 93.9 -> 97.2. Fix 7: the moat's edge rises where stakes are large (Apple 72% -> 572% on
    an operating capital of 7-55bn, Alibaba 8.5% -> 31%, Tencent 13% -> 29%, Lilly's track 0.9 -> 1.0) and sales to
    capital likewise (Apple 3.5 -> 34, Alibaba 1.6 -> 3.0, Tencent 0.66 -> 1.00, BYD 7.0 -> 11.0): Alibaba 127 -> 137,
    持有 -> 买入 (0.74 against low's 0.80; its capital swings with the cash fix 6 added for FY2023-24), Tencent 467 ->
    490 with its level low -> medium (the wider moat's scenarios), Apple 299 -> 318; no rating moves from the return
    alone. Fix 1: 五粮液 paid 60% of its 2021-25 FCFE (dividends 86.8bn against 145.5bn): its DCF (116.5: revenue
    regrowing 5% a year from 45.7bn, below 2024's 89bn by year 10, the margin recovering from 36% toward its 46%
    8-year median, ¥28.8 a share of net cash) is main, 持有 -> 买入 at 0.65 against medium's 0.70; its dividend model
    (76.5) and yield history (91.7) are cross-checks one step away (持有). 神华 paid 81% (its 2025 debt was left out by
    the cross-check, so no net borrowing is counted): the dividend model stays. Fix 5: NVIDIA's revenue grew 52% a year
    across its cycle (2022-26 average against 2017-21's): a fast grower, 118.6 -> 454 (买入 at 0.38 against very high's
    0.50), its margin fading from the consensus year's 65% to its own 8-year median 35% by its measured keep, its
    consensus year (+81%) followed by the measured growth shares (30%, 16%...): stage 18's measured "carried growth"
    was 442. Micron (15% a year: its FY2026 spike is one year of ten) stays cyclical. The cycle on a shorter history's
    halves (6-9 years) was added after fix 8's measurement showed young AI chip makers normalized on their small
    capital (寒武纪 0.11 and 海光 0.08 of their prices as cyclicals; 0.22 and 0.20 as fast growers, 卖出 either way);
    none of the 25 moves.
  - Fix 8, measured (decides nothing alone; data/stage19/top30.py, the 2026-11-15 caches): each market's largest 30
    members valued by rating.build at their group's return, cap-weighted value today over price (1 / price over fair
    value): CN 1.20 (financials 1.08, others 1.30; median 1.13; 22 of 30 above their price; 5 / 21 / 4), HK 1.14 of
    the 28 valued (financials 1.19, others 1.09; median 1.17; 17 of 28; 2 / 23 / 3), US 1.06 of the 26 valued
    (financials 1.25, others 1.06; median 0.84; 10 of 26; 4 / 13 / 9; 0.87 without NVIDIA, which alone adds 0.18).
    What it shows: each group is worth its price at its return by construction in equity terms, but its largest
    members valued by the company rules come out 14-20% above their prices in CN and HK, so a large CN or HK stock
    priced like its group tends to read about 0.85 of fair value, near low uncertainty's 买入 at 0.80: the check's (b)
    and (c) (members keep the consensus's measured excess growth the aggregate doesn't; their moat runs on the
    return on capital, the aggregate's on ROE). In the US the median large name is valued below its price and one
    name sets the mean. Which rule makes the lean is a follow-up measurement (each rule switched off on these 90: Status "Stage 20");
    only an inconsistency found would change the method, never a rescaling (rule 12). It also turned up: Visa, Meta,
    Mastercard and Berkshire fail (their SEC statements carry no single share count: several classes); HSBC and
    Standard Chartered have no Damodaran match on their HK lines and come out as loss-makers, not banks (不评级);
    extreme model views worth a check: 中芯国际 at 1% of its price (capital-intensive, its return on capital below its
    cost), Broadcom 0.23 (typed cyclical on an acquisition year's margin), AMD 0.11 (ordinary: fair value 60.7 against
    534, extreme uncertainty), Tesla 0.11, 中国石化 2.3 and 中国海洋石油 1.6.
  - Model views against the street, stated: 五粮液 买入 (the street's target 74.5 at the price, 14 of 15 buy or add;
    the consensus for 2027 was cut 29% in 90 days, the price fell 4%); NVIDIA 买入 at 454 (the street's 248; its price
    -28% in 3 months while next year's consensus rose 23%: page 1's sluggish-forecast line); Alibaba 买入 (its line
    too: -24% against +1%).
  - Judgement calls, with their effect measured (nothing saved; data/stage19/judgement.py): 五粮液 on its dividend
    model plus net cash (the check's other remedy) is 106.0, 买入 at 0.72 against low's 0.80, the same rating; 神华
    with it 51.7, 持有. NVIDIA kept cyclical after fixes 6 and 7: 118.6, 持有 at 1.46. The cycle test without the
    commodity exception would retype lithium, gold and oil producers in a price super-cycle (above); none of the 25 is
    one. The 20% divergence for page 1's line is code's reading (the low level's discount); it flags NVIDIA, Micron,
    Alibaba and BYD's H line today, and a cut forecast with a held price (五粮液) isn't the sluggish case.
  - Not changed, stated: a US filer's bridge takes its 10-K's cash and debt with its latest 10-Q's equity, so the cash
    earned since the 10-K is in neither the forecast nor the bridge (NVIDIA's largest, about 2 dollars a share); the
    20-F home comes from Yahoo's profile, as no free official field was reliable (SEC's submissions leave TSMC's state
    and address country blank); Damodaran's Semiconductor industry includes China's solar makers, whose revenue is a
    price too, so a solar maker growing 20% across a cycle is typed by its growth; 神华's FCFE omits the 2025 debt the
    cross-check left out; Guay, Kothari and Shu (2011) read as their abstract's record, the paper not reachable.
  - Tests: the US cash under a filer's own tag, the normal year's capital on one balance sheet, a 20-F filer's home,
    an H line with its A line's consensus, the return on capital and sales to capital without the stakes, the FCFE
    payout and the main method, the cycle growth and the type, the price run ahead of the forecasts and page 1's line.
    301 pass. App Python 11,780 lines (11,653 before): value.py 472, the 400 a guide.
  - The fresh-context stage review (one, on Sonnet): every number it checked in this entry matched the files (the
    table and its counts by fix, 五粮液's FCFE payout, NVIDIA's, Alibaba's and 平安 H's valuations, page 1's lines), the
    code follows the method sections, and no rule is written for a name; 301 pass. Answered here from it: three rules
    took their final shape after a measurement showed a result, said as such: fix 5 itself followed NVIDIA's value
    after fix 6, the commodity exception followed the snapshot measurement (lithium, gold and oil producers retyped,
    whose revenue is a price: "Ups and Downs"), and the shorter history's halves followed 寒武纪 and 海光; each is a
    fault the measurement found in a rule against its evidence (normalizing applies to mature businesses, a commodity
    company's revenue is its price), applied to every company, not a threshold moved to place a name: the 20% is the
    project's fast-grower line since stage 10, and NVIDIA (52%) and Micron (15%) sit far from it. NVIDIA's and
    Alibaba's 买入 are model views resting on one decision each (NVIDIA's type; Alibaba's capital without its stakes,
    0.74 against 0.80), and 五粮液's on the margin's recovery: stated above with the street's. Apple's operating capital
    of 7-55bn (a return of 572%, sales to capital 34) is its capital without the 80bn of securities whose income EBIT
    leaves out: consistent with the definition, its value moves 6%. Fix 2's test is in the cost-of-equity test (a
    20-F filer's home). Fixed from it: the AMD remark (above), AMD among the extreme views, the line count.
  - Sources, as read: Damodaran's valuation lectures (spring 2023 session 11 slides; his "Valuations" packet with the
    S&P 500 dividend model) and "Investment Valuation" ch. 22 (2nd ed. PDF) at their PDFs; Lee, So and Wang's abstract
    at Stanford GSB; Guay, Kothari and Shu as their abstract's record; NVIDIA's FY2026 10-K XBRL instance at SEC.
- Stage 20 (research; stage 19's measurement of each market's largest 30, its fix-8 faults, 2026-11-16): done 2026-11-16.
  One commit per fix, each rule with its evidence in the method sections:
  - Fix 1, patch: several share classes. Visa, Meta, Mastercard and Berkshire tag their counts per class, which SEC's
    companyfacts leaves out, so their fact sheets failed. A year without a count takes its basic weighted average
    (Meta, Mastercard); a filer with none (Visa, Berkshire) takes each class's EPS denominator from the latest filing's
    and the 10-Ks' XBRL instances, parsed in memory: net income over the class's basic EPS, the whole company in that
    class's units (two-class method: each class's EPS is its conversion rate times one income per as-converted share,
    Visa's B-1 1.55 and C 4.0 times its A, Berkshire's A 1,500 times its B), keeping the class nearest the line's
    market value over its price (facts.units' test) and, in an older 10-K, the class nearest the year it shares with
    the newer one (us.with_classes). Visa 2.45bn class A shares in FY2015 to 1.90bn in FY2026 (market value 811bn
    against the quote's 794bn), Berkshire 2.47bn to 2.14bn B shares (1,269bn against 1,260bn).
  - Fix 2, patch: a listing Damodaran doesn't classify (data section): HSBC and Standard Chartered Bank (Money Center)
    from HK's snapshot industry, 不评级 -> 持有; Berkshire Diversified from BRK.A (a holding; its DCF unchanged).
  - Fix 3, major: the lean, measured first on 2026-11-16's data (data/stage20/lean.py, each candidate switched off on
    the largest 30, cap-weighted value today over price; data/stage20/lean/*.json). The base after fixes 1-2: CN 1.20,
    HK 1.12, US 1.13. The aggregate's own model applied member by member gives CN 1.09, HK 1.03, US 1.05: about half of
    the CN and HK lean is that the largest members are cheap on the market's own terms (a selection; argued, not
    measured on every member). Against the base after fixes 1-2: the moat on the return on capital rather than ROE,
    0.01, 0.00, 0.03 (one model in operating and equity terms: no inconsistency); the members' moats switched off,
    the aggregate's kept, 0.03, 0.01, 0.24 (the aggregate has one too: not a like-for-like switch, so no conclusion);
    the forms: banks and insurers 15-30% above the aggregate's rule member by member (CN financials 1.08 against 1.02,
    HK 1.15 against 1.00). Against the base after the bank model's change (fix3a_*.json): the consensus excess growth
    the members carry and the aggregate didn't, CN 0.03, HK 0.01, US 0.17 (NVIDIA 0.11). Two inconsistencies fixed
    ("Rating", one rule for the forms and the aggregate): the excess-return model's long run and book growth, and the
    aggregate carrying its members' excess growth, for the book in members valued by a DCF (the stage review: the
    financial groups' members carry none, so their groups carry none; US non-financials' implied return 6.54% -> 6.97%,
    CN's 6.31% -> 6.39%, HK's within 0.1 point, the financial groups' unchanged). The aggregate's excess is on its
    members' trailing revenue growth, the basis the shares were measured on, where a member's DCF starts from the
    consensus's (the snapshot carries no consensus revenue): a stated difference. No rescaling (rule 12).
  - Fix 4, patch: the extreme views. 中芯国际 (1% of its price): Yahoo's statements and revenue estimates for its A
    line are its HK line's USD under a CNY label, so the cross-check left its 2025 out (every figure 86% off: its
    growth history went empty) and its first consensus year read revenue -82% at a 107% margin; when every compared
    figure is ours over the label's rate to the dollar within 15% (each year translated at its own rate), Yahoo's are
    dollars: not compared, its revenue estimates converted (facts.second_in_usd). Still 卖出 (below): the rest is
    the method's view, a return on capital below its cost in 7 of its 10 years and 0.37 of sales per unit of new
    capital, so growth destroys value, against a price at about 100 times earnings that rests on its strategic role.
    Broadcom (0.23): typed cyclical on a -3% margin in FY2016, its Avago-Broadcom merger year (revenue +94%), then
    normalized on a capital swollen by acquisition goodwill; the cyclical test now needs the halved margin in a
    downturn ("Which playbook"): a fast grower (below). AMD (price over fair value 7.4 -> 10.5 after fix 3) and Tesla
    (9.1): no fault found, model views. AMD's consensus (87% revenue growth in the first window, 31% in the
    second, an adjusted EPS of 13.8 and 22.8 against 5.6) costs 55bn of reinvestment in year one at its own sales to
    capital of 0.48, which carries Xilinx's goodwill, and its margin returns to its GAAP 8-year median of 8.4%, after
    Xilinx's amortization; Damodaran counts acquisitions as reinvestment, so goodwill in capital fits his growth
    identity, and no published rule to leave it out was found (searched). Tesla: the consensus (EPS 0.96 and 1.29),
    then the base rate and its own 8-year median margin of 6.8% give 41 against 346: its price rests on businesses
    without revenue yet (robotaxi, robots), which free data and the consensus don't value.
  - Before / after, every step rebuilt on 2026-11-21's data (prices of that day, the 2026-11-14 snapshot setting the
    groups' returns; before: stage 19's code, 3b8705d, from a frozen copy, reading the SEC statements it had for the 7
    US names fix 1 refetched; each later column the code after that commit, "review" the stage review's fix; every
    step rebuilt the fact sheets; data/stage20/run.py, redo.sh, table.py, table.txt). A first run on 2026-11-16's data
    (data/stage20/d1116) gave the same moves at that day's prices. The 25, rating at before / 1 / 2 / 3 / 4 / review,
    one entry when it never moved; price over fair value is the valuation's own price_to_fair throughout:
  | company | type | rating: before / 1 / 2 / 3 / 4 / review | fair value | price / fair (level) |
  |---|---|---|---|---|
  | 五粮液 000858 | income | 买入 | 116.4 -> 115.2 | 0.65 (med) -> 0.66 (med) |
  | 比亚迪 002594 | fast_grower | 持有 | 115.8 -> 114.3 | 0.72 (med) -> 0.73 (med) |
  | 招商银行 600036 | bank | 持有 / 持有 / 持有 / 买入 / 买入 / 买入 | 55.36 -> 61.24 | 0.86 (low) -> 0.78 (low) |
  | 恒瑞医药 600276 | ordinary | 卖出 | 32.02 -> 31.68 | 1.54 (med) -> 1.56 (med) |
  | 贵州茅台 600519 | ordinary | 持有 | 1,828 -> 1,803 | 0.84 (high) -> 0.86 (high) |
  | 中国神华 601088 | income | 持有 | 53.22 -> 53.11 | 0.99 (low) -> 1.00 (low) |
  | 中国平安 601318 | insurer | 持有 | 66.01 -> 66.71 | 0.91 (med) -> 0.90 (med) |
  | 君实生物 688180 | loss_making | 卖出 | 18.6 -> 18.6 | 1.44 (low) -> 1.44 (low) |
  | 百济神州 688235 | ordinary | 卖出 | 143 -> 141.3 | 1.95 (high) -> 1.98 (high) |
  | 腾讯控股 00700 | ordinary | 持有 | 516.4 -> 515.2 | 0.72 (med) -> 0.72 (med) |
  | 领展房产基金 00823 | reit | 持有 | 34.88 -> 34.72 | 1.16 (low) -> 1.17 (low) |
  | 比亚迪股份 01211 | fast_grower | 持有 | 97.69 -> 97.45 | 0.69 (med) -> 0.69 (med) |
  | 中国平安 02318 | insurer | 持有 | 67.37 -> 64.86 | 0.81 (low) -> 0.84 (med) |
  | Apple Inc. AAPL | ordinary | 持有 | 317.4 -> 292.5 | 1.15 (med) -> 1.25 (med) |
  | AMAZON COM INC AMZN | ordinary | 卖出 | 178.8 -> 165.3 | 1.47 (med) -> 1.60 (med) |
  | Alibaba Group Holding Ltd BABA | ordinary | 买入 | 136.1 -> 135.8 | 0.64 (low) -> 0.65 (low) |
  | JPMORGAN CHASE & CO JPM | bank | 持有 | 307.9 -> 414 | 1.07 (high) -> 0.80 (med) |
  | ELI LILLY & Co LLY | fast_grower | 卖出 | 844.9 -> 773.9 | 1.66 (high) -> 1.81 (high) |
  | MICRON TECHNOLOGY INC MU | cyclical | 持有 | 801 -> 767.7 | 0.79 (med) -> 0.83 (med) |
  | NVIDIA CORP NVDA | fast_grower | 买入 | 492.1 -> 450.9 | 0.27 (v.high) -> 0.30 (v.high) |
  | NOVO NORDISK A S NVO | fast_grower | 买入 | 101.1 -> 92.71 | 0.39 (med) -> 0.43 (med) |
  | REALTY INCOME CORP O | reit | 持有 | 68.01 -> 67.27 | 0.87 (low) -> 0.88 (low) |
  | Palantir Technologies Inc. PLTR | fast_grower | 卖出 | 39.79 -> 37.33 | 3.84 (high) -> 4.11 (high) |
  | Snowflake Inc. SNOW | loss_making | 卖出 | 107.1 -> 99.13 | 2.54 (v.high) -> 2.75 (v.high) |
  | TAIWAN SEMICONDUCTOR MANUFACTURING CO LTD TSM | ordinary | 买入 | 561.7 -> 518.7 | 0.60 (low) -> 0.65 (low) |
  - All 25: 5 / 13 / 7 -> 6 / 12 / 7 (招商银行 up at fix 3). The largest 30, cap-weighted value over price (financials,
    others; Buy / Hold / Sell): CN 1.17 (1.04, 1.30; 5/21/4) -> 1.15 (1.00, 1.28; 5/21/4); HK 1.19 of 28 valued (1.22,
    1.17; 2/25/1) -> 1.13 of 30 (1.09, 1.17; 1/28/1); US 1.26 of 26 (1.45, 1.26; 4/14/8) -> 1.25 of 30 (1.85, 1.20;
    5/16/9). The levels sit above 2026-11-16's (CN 1.20 -> 1.17, HK 1.14 -> 1.08, US 1.06 -> 1.06) because the prices
    are five days newer than the snapshot that sets the returns; the changes by fix are the same. The US financials'
    1.85 is Berkshire (2.08) and UnitedHealth (2.56), both DCFs (below), and the US others' 1.20 the newer prices.
  - The large moves, each by rule (price over fair value in brackets). Fix 1: Meta 买入 (1,286, 0.46), Berkshire 持有
    (1,370, 0.44; inside its high uncertainty's band), Visa 持有 (432, 0.98), Mastercard 持有 (635, 1.04); after fix 3
    Meta 1,181 (0.51), Berkshire 1,267 (0.48: typed a holding at fix 2, its DCF unchanged), Visa 396 (1.08),
    Mastercard 583 (1.14). Fix 2: HSBC 不评级 -> 持有 (124, 1.05), Standard Chartered 不评级 -> 持有 (213, 1.00). Fix 3,
    financials whose ROE is below their group's return fall (they no longer reach the cost by year 10): 工商银行 H 11.38
    -> 9.49, 中国银行 H 8.61 -> 6.86, 交通银行 H 12.96 -> 9.93, 中信银行 H 13.70 -> 11.02, 邮储银行 7.93 -> 7.51 (A) and 8.56
    -> 7.24 (H), 买入 -> 持有 on both; those above it rise (their book in place keeps its ROE): 招商银行 A 55.4 -> 61.3
    (持有 -> 买入 at 0.78: ROE 13-14% against CN financials' 12.8%), 中银香港 48.8 -> 69.4, HSBC 124 -> 149 (0.88),
    JPMorgan 308 -> 407 (its book now grows at the base rate where its dividends-only retention grew it 12.6% a year),
    中国人寿 A 32.8 -> 39.9, AIA 57.2 -> 79.5. The US non-financials' higher return: Johnson & Johnson 197 -> 180
    (持有 -> 卖出), AMD 60.8 -> 43.4, Apple 317 -> 292, Lilly 845 -> 774, TSMC 562 -> 519 (still 买入 at 0.65; at
    2026-11-16's prices it fell to 持有 at 0.81), Broadcom 73.1 -> 65.8 (持有 -> 卖出, as a cyclical). Fix 4: Broadcom a
    fast grower, 65.8 -> 273 (卖出 -> 持有, 1.15); 中芯国际 1.35 -> 0.73 (卖出; 99 -> 184): with its revenue consensus read
    in dollars it grows 19% a year, and growth at 0.37 of sales per unit of capital that earns below its cost takes value
    away. The review's fix moves no rating: the financial groups' returns as before fix 3.
  - Found, not fixed here (each a follow-up with its fix; the first three fixed in stage 21): Berkshire's DCF takes an EBIT of 101bn that carries its
    investment gains (no operating-income tag) and adds 373bn of cash that is mostly insurance float, with its debt
    read as 0 (the cross-check left it out): value it as the financial its snapshot marks it (on book), or take the
    operating businesses' income and keep the float's assets in the business; UnitedHealth adds 54bn of investments
    that back medical claims (fair 915 against 340, 买入); 中国海油's A line is typed ordinary (its A history is too short
    for the cycle test) and its H line cyclical, 79.9 CNY against HK$36.9 (about CNY 33): an A+H issuer's lines should
    take one type, from the longer history; Meta 买入 at 0.51 (1,181) rests on the consensus (EPS 32.7 and 38.1) and its moat.
  - Tests: a multi-class filer's count in its listed line's units (the class chain across 10-Ks), an unclassified
    listing's snapshot industry, the excess-return model equal to dcf.fcfe, the market carrying its members' excess
    growth (none for a bank's share of the book), Yahoo's dollars under a yuan label, the downturn in the cycle test
    (Broadcom's and NVIDIA's shapes). 306 pass. App Python 11,991 lines (11,780 before): value.py 486 and rating.py
    404, the 400 a guide.
  - The fresh-context stage review (one, on Sonnet): the headline figures, rating counts, lean values and tests matched
    the files; the excess-return model equals dcf.fcfe (122.5159 both on its inputs); us.with_classes fetches only
    when the latest year's or the latest filing's count is missing and chains the class soundly; second_in_usd can't
    fire on a CNY, HKD, TWD or DKK label (a EUR label's band, 0.75-0.99, could in theory; none here). Answered from it:
    (1) the downturn test was measured on "revenue fell" while the code compares the year's growth with the market's
    median: remeasured as coded (US 1, HK 8, CN 28), Broadcom said to be its trigger and the comparison of one year with
    a 5-year rate written as a judgement ("Which playbook"); of the 99 rebuilt only Broadcom changed type. (2) The
    aggregate carried excess growth for the financial groups whose bank, insurer and broker members carry none: fixed
    (c14f73f, patch: excess only for the book in members valued by a DCF; the financial groups' returns as before);
    the aggregate's trailing basis against the members' consensus one is stated as a difference (fix 3). (3) Figures
    on mixed baselines and two readings of price over fair value: the lean's baselines are stated per candidate, every
    figure is now the valuation's price_to_fair, and the before / after was rebuilt on one day for every step
    (2026-11-21, above) after the first run's caches went stale. Not changed: the moat's 0.24 of the US lean (the
    members' moats off with the aggregate's kept is no like-for-like test; the moat on ROE, the like-for-like one, moves
    0.03); the constants (5 classified peers, the 15% band, 3 compared figures) are code's readings, written at their
    rules.
- Stage 21 (research; stage 20's "found, not fixed" faults: float, and an A+H issuer's two types, 2026-11-21): done
  2026-11-21. One commit per fix, each rule with its evidence in the method sections:
  - Fix 1, minor: an insurance carrier's float ("Which playbook", "Valuation and target price"). Berkshire's DCF took an
    EBIT of 101bn that carried its investment gains (it tags no operating income), added 373bn of cash that is mostly
    float and read its debt as 0. A carrier by SEC's SIC (63) that Damodaran files under Financials or not at all, or
    that reports no operating income, is an insurer, valued on book; one in an operating sector keeps its DCF with its
    cash and investments in the business (Article 7: their income is in its operating income). Berkshire holding ->
    insurer, 1,267 (0.48) -> 665 (0.93), 持有 both: 1.9 times its book of 356 a B share, on a consensus ROE of 6.4%
    rising to its own 8-year median of 12.2% (GAAP, its equity gains in it), above its 8.2% cost for the moat's 15
    years; the street's target 565. UnitedHealth 915 (0.39) -> 678 (0.53), still 买入: its 82bn of cash and investments
    leave the bridge and enter its capital. What remains is the method's view: its margin, 4.2% in 2025 against an
    8-year median of 8.2%, returns to it by year 8 at the US's measured recovery below the median (0.59 kept a year),
    where today's price implies 6.3%; the street's target, 483, is above the price too (14 buys, 3 holds).
  - Fix 2, minor: one type per A+H issuer ("Which playbook"): the line with the longer unbroken history, at equal
    length the A line. 中国海油 A ordinary -> cyclical, 79.9 (0.40) -> 59.8 CNY (0.53), 持有 both; its H line 36.8 HKD
    (31.3 CNY): the gap was 2.55 times in one currency, now 1.91: the A line's 8-year cycle average (on the H line's
    10 years it would be 45.3, 1.45 times the H line's) and the two markets' returns, a cost of equity of 6.3% for the
    A line and 8.9% for the H, by design (each line at the return its market prices: the A shares trade 64% above the
    H). At equal length: 中国神华 H ordinary -> income, 63.0 (0.70) -> 38.5 HKD (1.11, the dividend model; its A line
    53.1 CNY, 1.00); 中国石油 H ordinary -> cyclical, 16.2 (0.65) -> 12.2 HKD (0.86; its A line's operating profit, which
    leaves its joint ventures' income out, halves in 2016; after the review its H line's 2017, revenue 0, makes the A
    line's 10 years the longer). 中国移动: its A line's history jumps from 2011 to 2018, so after the review its H line's
    10 years win and both lines are ordinary (at fix 2 both income); values unchanged, the DCF main either way (its
    dividends 74% of FCFE, Damodaran's rule). 百济神州 A ordinary -> fast grower from its H line's 10 years (its A line's
    2025 revenue reads 0; value unchanged). 宁德时代 H, 4 years, takes its A line's (ordinary, as before). No rating
    moved.
  - Before / after, every step rebuilt on 2026-11-21's data (prices of that day, the 2026-11-14 snapshot setting the
    groups' returns; before: stage 20's code, 6f4d99c, from a frozen copy, identical to stage 20's "review" column;
    fix 1, fix 2 and review the code after each commit; data/stage21/run.py, freeze.sh, step.sh, table.py, table.txt).
    The 25: ratings 6 / 12 / 7 at every step, every value unchanged, 百济神州's type above. Every change among the 99
    (the 25 and each market's largest 30), fair value in the quote currency (price over fair value):
  | company | type: before -> after | rating | fair value: before / fix 1 / fix 2 / review | step |
  |---|---|---|---|---|
  | Berkshire BRK.B | holding -> insurer | 持有 | 1,267 (0.48) / 665 (0.93) / 665 / 665 | fix 1 |
  | UnitedHealth UNH | ordinary | 买入 | 915 (0.39) / 678 (0.53) / 678 / 678 | fix 1 |
  | 中国海油 600938 | ordinary -> cyclical | 持有 | 79.9 (0.40) / 79.9 / 59.8 (0.53) / 59.8 | fix 2 |
  | 中国神华 01088 | ordinary -> income | 持有 | 63.0 (0.70) / 63.0 / 38.5 (1.11) / 38.5 | fix 2 |
  | 中国石油 00857 | ordinary -> cyclical | 持有 | 16.2 (0.65) / 16.2 / 12.2 (0.86) / 12.2 | fix 2 |
  | 中国移动 00941 | ordinary -> income -> ordinary | 持有 | 88.8 (0.93) throughout | fix 2, review |
  | 中国移动 600941 | income -> ordinary | 买入 | 141.6 (0.79) throughout | review |
  | 百济神州 688235 | ordinary -> fast grower | 卖出 | 141.3 (1.98) throughout | fix 2 |
  - The largest 30, cap-weighted value over price (financials, others; Buy / Hold / Sell), before -> after: CN 1.15
    (1.00, 1.28; 5/21/4) -> 1.12 (1.00, 1.23; 5/21/4), 中国海油; HK 1.13 (1.09, 1.17; 1/28/1) -> 1.10 (1.09, 1.10;
    1/28/1), 中国神华 and 中国石油; US 1.25 (1.85, 1.20; 5/16/9) -> 1.21 (1.25, 1.20; 5/16/9), Berkshire and
    UnitedHealth. Every move of 20% or more is one of the five value changes above, each by its rule.
  - Found, not fixed here (each a follow-up with its fix): the shorter line's cycle average and medians still come
    from its own years (中国海油 A 59.8 against 45.3 on the H line's 10): read the longer line's earlier years, one
    company's accounts, where the two lines report in one currency; data faults in the history tables, which the type
    now reads past but the rest of each line's valuation doesn't: 百济神州 A's 2025 revenue reads 0, 中国石油 H's 2017
    revenue 0, 中国移动 A's history jumps from 2011 to 2018: drop a year whose revenue is 0 beside non-zero neighbours
    and find why the A line's table holds 2010-11.
  - Tests: an insurance carrier by SIC and HK industry, and its kind by Damodaran's sector and its operating income; a
    float's cash and investments in its capital; an A+H line's type from the longer unbroken history (a gap and a year
    reading 0 end it), the A line's at equal length, none from another kind. 309 pass. App Python 12,081 lines
    (11,991 before): rating.py 455, facts.py 483 and value.py 492, the 400 a guide.
  - The fresh-context stage review (one, on Sonnet): every figure checked matched the files; no recursion in
    rating.one_type (facts.build never rates), rating.typed equivalent to the code it replaced. Answered: (1)
    UnitedHealth's fact sheet showed its gross debt as net debt (3.3 times EBITDA), its cash blanked to keep it in the
    capital: the cash and investments stay on the fact sheet and float_in_business keeps them in the capital and out
    of the bridge and the EV (value.capital; net debt 49.6bn, 2.1 times; its value unchanged). (2) "No operating
    income" read one filing's tag: now none in the trailing figures nor the last annual year; UnitedHealth, Elevance,
    Cigna, Humana and Centene all tag it to 2026-09-30 (checked in SEC's companyfacts). (3) A history counted in rows:
    now its latest unbroken run of years with revenue (中国移动 above). (4) The A line at equal length looked chosen
    with 中国神华 and 中国石油 in view: argued from the templates and written as a code's choice ("Which playbook");
    each other answer would leave one company with two types. Not changed: a line whose other line's fact sheet isn't
    today's builds it (a failure leaves its own type, logged); the SIC table is read per fact sheet (one small file).
- Stage 17d (momentum in Sell; the lists check of 2026-11-15, F5): done 2026-11-22, on stage 17c (3014920). A name in
  its sector's momentum top fifth (grade A) isn't rated Sell (lists.sells; not buffered, as the buys' screen isn't);
  weak momentum still doesn't count towards Sell. report.py: page 1's Sell line (跌得多不算卖出理由，动量 A 的不评卖出)
  and the back page's reasons with their sources; backtest/qvm.py runs it through lists.sells as before (the history's
  momentum family has no revisions). The evidence from the six papers, read in full, the decision and its limits:
  "Lists", Sell.
  - 2026-11-15's snapshot re-scored by the build's own path with 17b's and 17c's code (the US with the SEC operating
    income as filed by that day), before → after: CN 昆仑万维 → 光库科技; US Bloom Energy, Moderna, Lumentum →
    Cardinal Health, MercadoLibre, Ares (Ares by the buffer from 11-14's list; Rocket Companies next); HK 威华达控股 →
    地平线机器人. Buy and Hold unchanged. Each name and its figures: "Lists", Sell.
  - The report rendered from the after-lists (a scratch copy; 15 pages, summary 3,572 bytes), read as text: page 1
    still one page with the new Sell line, the back page's two momentum sentences with their sources.
  - The history's Sell figures (BACKTEST.md section 27, the 预期 line's Sell part) change on the next history run;
    not rerun here: it decides nothing, and the line says the history can't test Sell.
  - 276 tests pass; the Sell test now holds a grade-A name off the list, current or not (it fails on 17c's code),
    and grade B at its top (0.8) stays. App Python 10,890 → 10,894 lines.
  - The fresh-context stage review (one, on Sonnet): 276 tests pass; every figure and quote checked against the
    papers' text (Asness Tables 4 and 5, Daniel and Moskowitz Table 1 and section 2.3, Stambaugh, Yu and Yuan 2012
    Table 3 and 2015 section 2.1, quality minus junk Table 4, Novy-Marx's "orthogonal" sentences); the code as planned
    (the screen before the buffer, the history through lists.sells); the before/after lists re-run, identical to the
    paragraph above; nothing in stockreport/research changed, no ticker in the code. Its points, answered: (1) no
    cited paper tests expensive, low-quality winners, and the score's momentum family isn't pure price momentum (CN's
    is earnings only): agreed and stated in "Limits"; the rule stands on what the papers do test (value's spread gone
    among the top momentum quintile, the winners' positive alpha, momentum inside the published combined short leg)
    and on the score's own one-third weight for its family. (2) The three US names in score 0.208-0.218 on junk(),
    against 0.063-0.120 for the three out: the list is weaker by its own measure, now said in "Lists"; that measure
    has no momentum in it, which is the reason for the rule. (3) The back page said 涨势最强的一组历来跑赢大盘 and
    贵的和便宜的回报差不多 without their scope: now 美股…按市净率… and 长期平均跑赢大盘，只在大跌后的反弹里落后. Its
    observation that Cardinal Health (quality 0.02, failure top 9%) will surprise a reader is the method's result;
    威华达控股's data wasn't inspected (it leaves Sell either way).

- Stage 22 (screening; the lists check of 2026-11-15, F7-F9): done 2026-11-22, on stage 17d (8876fa0 on main). The
  ratings change at a review, the month's first report: between reviews the review's rows stand with today's prices
  (lists.standing, lists.kept), a Buy or Hold that leaves the data or is vetoed is replaced from the review's bench,
  nothing is re-screened; page 1 and the back page say so, each market's heading gives the 评级日. One computed
  sentence under each Buy heading on the largest sector and industry group (report.cluster). The changes line counts
  against the last text sent that day (track.log_sent); a Sell card's risk line no longer cites a fall in price.
  Decisions, sources and the two weeks' figures: "Lists", the review calendar, the buys' concentration, smaller.
  backtest/qvm.py unchanged: the history already forms lists month to month with the buffer.
  - The two weeks of snapshots, exits a week, daily buffer → calendar: Buy CN 7 → 1 and 7 → 0, US 5 → 0 and 8 → 1,
    HK 4 → 0 and 3 → 0; Hold and Sell all → 0. The two left are names that left the data, replaced from the bench.
  - Tests: the between-review build (names stand under a reversed score, a gone buy replaced in its sector, a gone
    Sell not, prices refreshed), the review day from data/picks.csv, the Sell risk line, the cluster sentence, the
    sent log's same-day reply. 324 pass.
  - The fresh-context stage review (one, on Sonnet): 324 pass; kept() read correct (replacement, a name on the bench
    and rated, a removed name can't return, empty cases), standing()'s month rule the same as track.first_reports',
    the wording as the code does, no ticker, research untouched. Its points, answered: (1) a one-day data gap
    replaces a name for the month: kept, as rule 5 says, now written in "Lists"; (2) cards between reviews show the
    review's grades and lines beside today's price: the heading now says 卡片上的评级、评分和理由按评级日，价格是最新的;
    (3) the first calendar build is a mid-month review and November's cohort stays 11-07: disclosed above; (4)
    report.py is 408 lines, over the estimate: left, the code reads plainly.
  - Not verified: CSI's reserve-list wording (its temporary change of 2026-10-09 checked, the rule's text not re-read);
    the report not rendered from a real between-review day (the first comes the day after the first report on this
    code).
- Method review (2026-11-23, Opus 5.5, read-only; docs/reviews/REVIEW-2026-11-23.md): stages 23-28 adopted ("Stages");
  stages 23, 24 and 25 done, 26-28 to come. The research forecast treats every company as the median company (688795 at 21 CNY against 270.5:
  two bugs and the median path; Amazon's margin anchor); the screening's history is survivors only, which fits its
  three adverse results.
- Stage 23 (research forecast inputs; the review's F1 and F2): done 2026-11-23 on branch
  claude/quizzical-dubinsky-12662a (from bd65198). The method is in "Forecast" (since stage 23): (a) a consensus
  window's operating income from its profit, through the trailing year's own bridge (value.consensus_ebit), so a turn
  to profit is kept and investment gains and interest don't move it; the EPS-growth figure kept as a check; the
  trailing quarters on the consensus's basis are the four that end with the fact sheet; (b) CN's revenue consensus
  from the EPS panel's own brokers (Eastmoney's F10 profit forecast carries it: verified; the datacenter table doesn't),
  Yahoo's where it lacks a year, an estimate below the year's revenue already reported rejected; (c) the young take
  their industry's sales to capital, as their margin, and the report shows the year-10 return on capital beside the
  cost of capital and the industry's; (d) results released after the figures make the rating 暂定 (page 1, the badge,
  the WeChat text). Type tests, rates, fades and the rating table unchanged.
  - The cached companies rebuilt on 2026-11-23, fact sheets and valuations before (bd65198's code) and after on the
    same day's data (fair value a year on, quote currency; the three HK lines new in the cache were built by the A+H
    type check):

    | Company | Type | Price | Fair before → after | Rating | Consensus years | Year-1 margin | Sales to capital |
    |---|---|---|---|---|---|---|---|
    | 688795 摩尔线程 | loss-maker | 270.50 | 21.39 → 60.73 | 卖出 → 卖出 | 1 → 2 | -6.8% → 7.6% | 0.32 → 1.11 (industry) |
    | 688180 君实生物 | loss-maker | 25.14 | 17.52 → 1.71 | 卖出 → 卖出 | 1 → 2 | -12.5% → 3.3% | 0.43 → 0.71 (industry) |
    | 01877 君实生物 | loss-maker | 13.20 | 3.24 → 7.91 | 卖出 → 持有 | 1 → 2 | -9.0% → 5.2% | 0.34 → 0.71 (industry) |
    | SNOW | loss-maker | 254.82 | 91.13 → 98.67 | 持有 → 卖出 | 1 → 1 | -22.8% → -9.0% | 1.35 (industry, as before) |
    | 688235 百济神州 | fast grower | 262.72 | 140.80 → 151.42 | 卖出 → 卖出 | 1 → 2 | 21.6% → 20.7% | 1.58 → 1.07 (industry) |
    | 06160 百济神州 | fast grower | 230.80 | 65.59 → 67.69 | 持有 → 持有 | 1 → 2 | 20.9% → 20.0% | 1.90 → 1.22 (industry) |
    | 01276 恒瑞医药 | ordinary | 42.92 | 25.69 → 26.62 | 卖出 → 卖出 | 1 → 2 | 32.0% → 31.7% | 1.29 → 1.07 (industry) |
    | 600276 恒瑞医药 | ordinary | 47.00 | 31.30 → 34.54 | 卖出 → 卖出 | 1 → 2 | 25.7% → 26.2% | 1.49 own |
    | 002594 比亚迪 | fast grower | 79.68 | 112.49 → 123.36 | 持有 → 持有 | 1 → 2 | 5.6% → 5.7% | 10.96 own |
    | 01211 比亚迪股份 | fast grower | 62.35 | 89.95 → 94.00 | 持有 → 持有 | 1 → 2 | 7.2% → 6.8% | 5.66 own |
    | 000858 五粮液 | income | 72.55 | 113.38 → 116.47 | 买入 → 买入 | 1 → 2 | 35.5% → 36.6% | own |
    | 600519 贵州茅台 | ordinary | 1485.75 | 1776.47 → 1767.33 | 持有 → 持有 | 1 → 2 | 63.5% → 64.5% | own |
    | NVDA | fast grower | 125.53 | 388.48 → 398.54, 暂定 | 买入 → 买入 | 1 → 1 | 55.2% → 58.6% | 2.56 own |
    | AMZN | ordinary | 246.82 | 152.08 → 151.43 | 卖出 → 卖出 | 1 → 1 | 15.5% → 15.4% | 3.17 own |
    | LLY, BABA, TSM, NVO, AAPL, PLTR, MU, 00700, 601088, 01088 | | | within ±2% | unchanged | | | |
    | banks, insurers, REITs, 01167 (不评级) | | | unchanged (no DCF) | unchanged; 00823 领展 暂定 | | | |

  - Each large move by rule. 摩尔线程 by change: (a) 21.4 → 25.9 (the first window's profit, an 8.6% margin, where the
    trailing loss margin stood); (b) → 18.3 (Eastmoney's 2027-28 revenue adds a second window, revenue +54%, which
    at its own 0.32 sales to capital takes more capital than it earns: F2 itself); (c) → 60.7 (the industry's 1.11).
    The reverse DCF now solves (growth 62% a year to year 5, or an 81% margin), the year-10 return on capital is
    12.5% against a 6.8% cost and the industry's 22.5%; still 卖出 (price 4.7 times fair value, above extreme
    uncertainty's 4.0). Stage 25's paths take it from here. 君实生物's A line: its DCF was negative before, so EV/Sales
    gave the fair value (the loss-maker's rule, "Which playbook"); with the consensus margin and the industry's ratio
    the DCF is just positive (1.61 today, 1.71 a year on: a 7.5% long-run margin, Damodaran's global biotech, its CN peers having fewer than
    10 profitable members) and becomes the main method. The H line takes its HK peers' 24.3%, so its DCF rose (b and
    c as for 摩尔线程). SNOW: the consensus's smaller loss is now kept (-9.0% for the window, -22.8% trailing); its fair
    value rose 8%, the bear-to-bull half-range fell from 52% of it to 48% (extreme to very high uncertainty, whose 卖出
    line is 1.75 times fair value rather than 4.0), and price over fair value is 2.77. 百济神州 and 恒瑞's H line are
    young by the margin test (a loss year; the H line's short history), so they take the industry's ratio. The CN
    names and their H lines gain a second consensus year from Eastmoney's revenue: 比亚迪 +9.7%, 恒瑞 A +10.3% and
    百济神州 A +7.5% are that year (its consensus growth carried a year longer before the base-rate fade), 百济's
    after a lower ratio. NVIDIA: +3.4 points of year-1
    margin from holding its non-operating income (interest on its cash) where EPS growth had scaled it; 暂定 for its
    results of 2026-11-17 after figures ending 2026-07-26. Amazon: unchanged (its consensus years and margin are the
    same; F4's margin anchor is stage 26's). No revenue estimate was rejected in the cache today (摩尔线程's Yahoo
    2026, 3.60bn, is above its nine months' 3.29bn; Eastmoney's 3.83bn is taken). 腾讯 isn't 暂定: today's build read
    its third quarter.
  - Tests: one per change (the turn to profit and the bridge; the trailing quarters that match; the revenue
    consensus parser, preference and rejection; the young's sales to capital and the year-10 return; the provisional
    rating and page 1's line); the consensus tests rewritten for the bridge. 329 pass.
  - Found, not fixed: the loss-maker's fair value jumps between a DCF just above 0 and EV/Sales (君实生物 A: 1.71
    against 17.79), and its A and H lines take different long-run margins (Damodaran's global 7.5% against HK peers'
    24.3%); both are the young types' valuation, stage 25's scope. An A+H issuer's lines share a type (stage 21) but
    the young test reads each line's own history, so 恒瑞's H line (listed 2025) takes peers' margin and the industry's
    sales to capital (1.07) where its A line keeps its own (1.49): for stage 24 (typing).
  - The fresh-context stage review (one, on Sonnet): the bridge consistent with the DCF's tax (years 1-5 at the
    effective rate), no sign or unit error (ADRs per ADS), the fiscal-year mapping right, no rule for a named stock,
    every table row recomputed and matching. Its points, answered: (1) the loss-makers' results are incoherent
    (君实生物's jump and its A/H gap; 摩尔线程 still needs 62% a year): written above as found, stage 25's scope; (2) an
    HK December company without a filing date would be 暂定 after its 年報 (April) until the next period: fixed, the
    report documents excluded, with a test; (3) the trailing-quarters selection doesn't change NVIDIA today (Nasdaq
    keeps four quarters): the text corrected above, no workaround; (4) minorities understated by the gross-up: no, the
    effective rate already carries their share; (5) the moves the text left unexplained (比亚迪, 恒瑞 A, 百济 A) and the
    1.61 / 1.71 mix-up: written. Year-10 returns of 95-320% (NVIDIA, Apple, 茅台, 五粮液) are the forecast's own: the
    row shows what the forecast implies against the industry, as the Ginzu does.
- Stage 24 (typing and accounting; the review's F5): done 2026-11-23 on branch claude/bold-lichterman-532562 (from
  stage 23's claude/quizzical-dubinsky-12662a, f5b27b4). The method is in "Which playbook", "As built in stage 10" and
  the screening's "EBIT/EV"; each change and its reason:
  - (a) A cyclical in a loss is cyclical (value.kind_of): the cyclical test (a cyclical industry, a margin whose worst
    year fell below half its median in a downturn, not a growth firm across the cycle unless a commodity producer) now
    runs before the loss test, and a trailing operating loss with a positive 10-year average margin is typed cyclical,
    its normal year that average (value.normal); an average that is a loss stays a loss-maker, as does a company without
    5 years of margins. Reason: Micron's FY2023 loss followed $9.7bn of operating income, and the loss-maker's rules
    (mature peers' margin by year 5, the industry's sales to capital: young-firm rules) are not a mature cyclical's.
    Checked end to end with Micron's cached fact sheet and a $5.7bn operating loss patched in: cyclical, fair value 577
    (the normal year's 24.7% margin, 1.19 sales to capital); the old rule typed it a loss-maker, fair value 1,292
    (the DCF at the mature-peer margin and EV/Sales). No cached company changes type for this (none is a cyclical in
    a loss today); China's solar, lithium and chemical makers are the live case the day one is cached.
  - (b) The "-B" / "-U" label types nothing (value.labelled, kind_of): pre-revenue is no revenue, or operating costs over
    twice the revenue (the cost test already stood for every name; the label's own effect was to make a labelled
    company with revenue and a profit 不评级, the review's eight "-B" names with revenue on 2026-11-22, not
    re-verified here: the cache holds one, 加科思-B; a labelled loss-maker with revenue under twice its costs is now typed
    a loss-maker too, where it was 不评级). A labelled company that is rated gets a page-1 line: its pipeline
    isn't valued. rating.flags no longer returns 不评级 for the name.
  - (c) Each reporting currency's own 10-year yield (value.yield_of; fetch/fred.py): Damodaran publishes no rate by
    currency now (his January 2026 country workbook has no such sheet; the 2020 slides have a table), so the
    government 10-year yield from FRED's OECD monthly series (IRLTLT01) for AUD, CAD, CHF, CLP, DKK, EUR (Germany), GBP,
    JPY, KRW, MXN, SEK and ZAR, stored in rates.csv under the lowercase currency code by the US step's `10y yield`
    (a series that fails keeps its last rows). A currency with no free series (TWD, BRL, INR, IDR, COP, VND, PEN, KZT,
    SGD, MYR: no free Taiwan source found, TPEx publishes workbooks behind a form) takes the US yield, said on page 2's
    risk-free line (before only in valuation.json). The market's implied return (market.aggregate) weights its members'
    own yields now, so each US name's premium over the dollar yield moved: the US group's weighted yield 5.013% → 4.951%
    (members in CAD, EUR, JPY, GBP), its implied return 7.41% → 7.40%, the premium 2.40% → 2.45%; the financial group's
    yield 5.039% → 4.745% and premium 3.65% → 3.93%. Not changed: the premium's definition, Damodaran's country risk.
  - (d) Claims ahead of common holders, at carrying value, in both reports. The research's lines were verified first:
    the statements' pref line is SEC's PreferredStockValue (US), Eastmoney's OTHER_EQUITY_TOOL (CN: 其他权益工具, the
    preferred shares and 永续债: 招商银行 199.989bn, 比亚迪 17.08bn) and HKEX's 优先股 / 永久资本证券 lines (HK), and
    book_common (equity − pref) already took them out; the bridge and the EV did not. Now facts' EV adds them
    (financials excepted, as before), dcf.equity_value subtracts them (value.dcf_value) and the EV/Sales target
    subtracts them (rating.methods), and today's invested capital counts them with the common book (value.capital_now:
    each history year's equity already included them; 比亚迪's year-10 return on capital 22.4% → 21.2%, its H line
    17.7% → 17.0%, display only). Screening (universe.yahoo_balance): EV adds Yahoo's PreferredStockEquity in every
    market and, for CN only, the larger of that and OtherEquityInterest (a negative line is no claim: 5 A-shares have
    one, the largest -264m). For the A-shares that line is Eastmoney's 其他权益工具: of the 10 cached CN companies 9
    agree to the yuan (招商银行 199.989bn, 比亚迪 17.08bn, the other seven none in both) and 君实生物 A doesn't (Yahoo
    203.8m, Eastmoney none); 101 of the 243 CN names carry it above 5% of equity, not checked one by one. In the US and HK
    that line is other reserves (携程's 159bn is its whole equity, 腾讯's is negative; a first version took it
    everywhere and made 携程 +129%): not used.
    The Yahoo balance tables gain `pref` and `other_equity` columns and are fetched again once for every company
    (the stage-3 migration pattern). Not changed: the WACC's debt weight and the beta's relevering leave preferred stock
    out, as before.
  - Research rebuild, before (stage 23's code, a frozen copy) and after on 2026-11-23, 32 cached companies, no errors:
    | Name | Type | Fair before → after | Rating | Why |
    |---|---|---|---|---|
    | 加科思-B (HK 01167) | pre-revenue → ordinary | - → 3.36 (price 4.02) | 不评级 → 持有 | (b): revenue 739m and operating profit 491m in the 12 months to June 2026 (a licence deal: 54m of revenue and losses every year before) |
    | Novo Nordisk | fast grower | 85.55 → 105.96 (+23.8%) | 买入 → 买入 | (c): the DKK yield 3.23% for the US 5.04%; the growth rate in stable growth and every discount rate fall by it |
    | 比亚迪 A / H | fast grower | 123.36 → 121.39 (-1.6%) / 94.15 → 91.79 (-2.5%) | 持有 → 持有 | (d): 17.08bn of 永续债 off the equity |
    | JPMorgan | bank | 383.53 → 367.15 (-4.3%) | 持有 → 持有 | (c): the financial group's premium over the dollar yield, 3.65% → 3.93% |
    | the other US names (Apple, Amazon, Lilly, NVIDIA, Palantir, Snowflake, TSMC, Micron, Realty Income) | | -0.1% to -0.9% | unchanged | (c): the US premium 2.40% → 2.45% (the members' own yields); TSMC stays on the US yield (no free TWD series), the move is the premium's alone |
    | 领展, 百济 H | | -0.4% | unchanged | (c): both are priced in HK's non-China group, whose premium went 2.94% → 2.97% (its yield 4.24% → 4.21%) |
    | CN names, the HK names with a CN line, the other banks and insurers | | 0.0% | unchanged | none of the changes reaches them |
    Ratings: none changed but 加科思-B's.
  - Screening, the 2026-11-23 snapshot (795 CN, 789 US, 391 HK rows), EV with and without the preferred claims on the
    same freshly fetched Yahoo tables: EV rises for 114 CN names (median +0.8%, 90th percentile +9.0%, max +57%), 53 US
    (median +0.9%, 90th percentile +6.4%, max +26%) and 3 HK (max +5.9%). EBIT/EV percentile within the peer group moves by 0.05 or
    more for 21 CN, 6 US and no HK names, by 0.2 or more for 2 CN. Largest: 中国中冶 (建筑装饰) EV 101.8bn → 159.9bn
    (永续债 58bn), EBIT/EV 6.6% → 4.2%, percentile 0.67 → 0.33; 中国能建 0.17 → 0.42 and 中国电建 0.08 → 0.25 (a
    percentile moves up when the names above them fall: the sector's contractors all carry 永续债); 中国铁建 0.33 →
    0.17; 华阳股份 (煤炭) 9.2% → 7.7%, 0.50 → 0.33; 华能国际 4.5% → 3.9%, 0.51 → 0.37; US: BCE 7.7% → 7.4%, 0.88 →
    0.69, Public Storage 0.39 → 0.29, Occidental 12.5% → 11.0% (the review's 12.46% → 11.01%, its $8.3bn confirmed).
    The lists weren't rebuilt (the score's value family has seven components; one percentile moving 0.2 moves the
    family by about 0.03).
  - Tests: one per change (the cyclical in a loss and its limits; the label and flags; each currency's yield and the
    US fallback; the bridge; the EV's preferred and CN perpetuals; Yahoo's two new fields parsed). 336 pass.
  - Found, not fixed: (1) an A+H issuer's young test reads each line's own history (恒瑞's H line, listed 2025, takes
    peers' margin and the industry's 1.07 sales to capital where its A line keeps its own 1.49): it belongs to the
    forecast's young test (value.paths: under 5 years of history), not to (a) or (b)'s typing; it is the margin anchor's
    (F4), stage 26's. (2) 加科思-B's DCF extrapolates a licence year: a mature margin of 39% fading to 23% on revenue
    falling 27% a year; its 持有 at 3.36 against 4.02 sits near the price and its cash (1.46bn of a 3.1bn market
    value), but a one-off year is read as a business: the young types' valuation, stage 25's scope (the base-rate
    paths). (3) HK's screening EV leaves out the mainland issuers' perpetual capital securities (Yahoo's HK reserves line
    can't be told from them; the H shares' A lines carry theirs in CN); only the 15 HK names with a Yahoo preferred
    line are in, and 3 EVs rise. (4) Currencies with no free yield keep the US one, and the OECD's are monthly averages
    up to two months old (Novo's DKK 3.23% is October's; no age limit is coded: a series that stops would be used
    until it is replaced). (5) The WACC's debt weight leaves preferred stock out.
  - The fresh-context stage review (one, on Sonnet): no scope, rule or sign/unit fault; the tables recomputed and
    matching except the screening's EV-rise counts (186/119/34 counted names with no EV at all: now 114/53/3) and the
    explanation of 领展 and 百济 H (HK's premium, not the US one: written). Its points, answered: (1) the CN line can
    lower an EV when negative: clipped at 0, with a test; its equality to Eastmoney's was shown on two names: now the
    10 cached CN companies (9 agree), the 101 large ones unchecked, said; (2) only arithmetic was tested and invested
    capital left the preferred stock out: capital_now includes it and a test follows the bridge through dcf_value and
    capital_now (the EV/Sales target's subtraction and facts' EV are one line each, covered by the rebuild: 比亚迪);
    (3) no age limit on the OECD yields: written as found; (4) the (b) wording widened (a labelled loss-maker too);
    (5) the Micron check not re-run by the reviewer: it patches a loss into the cached sheet (scratch script,
    valuation.json restored from the rebuild: 739.2 as in the after table).
- Stage 25 (growth companies over their base-rate paths; the review's F3): built 2026-11-23 on branch
  claude/hopeful-joliot-de3f35 (from stage 24's claude/bold-lichterman-532562, 007bb03). The method, its sources and
  choices are in "Valuation and target price" (research/comparables.py): (a) the fast-grower and loss-maker types' fair
  value is the mean of the DCF over comparable companies' actual revenue paths, failures at a distress value; (b) for
  every DCF type, what the price needs: year 10's revenue at three long-run margins and the share of comparable companies
  that reached it; (c) their bear and bull are the paths' quartiles; (d) page 1 leads with (b), then the expected value
  and its range, and the absolute view left it. Found by stages 23 and 24 and fixed here: one peer margin for an A+H
  issuer's two lines, the DCF-to-EV/Sales jump (a mean over paths is 0 only when every path is), one licence year read
  as a business. Discount rates, the rating table and the other types are unchanged.
  - The cached companies rebuilt on 2026-11-23, before (stage 24's code, a frozen copy) and after on the same day's data;
    32 companies, no errors, 19 unchanged (no fast grower or loss-maker among them). Fair value a year on, quote currency:

    | Company | Type | Price | Fair before → after | Rating | One path today → mean today | Comparable companies | The price needs (forecast margin; share who got there) |
    |---|---|---|---|---|---|---|---|
    | 688795 摩尔线程 | loss-maker | 270.50 | 60.73 → 80.26 | 卖出 | 57.04 → 75.38 | 124, 50%+ | 38.8x at 18%; 0.4% (12.7x at 36%; 4.8%) |
    | 688180 君实生物 | loss-maker | 25.14 | 1.71 → 12.00 | 卖出 | 10.41 → 11.27 | 602, 0-20% | 11.8x at 24%; 1.2% |
    | 01877 君实生物 | loss-maker | 13.20 | 7.92 → 8.45 | 持有 | 7.22 → 7.70 | 602, 0-20% | 13.5x at 24%; 1.0% |
    | SNOW | loss-maker | 254.82 | 99.30 → 92.77 | 持有 → 卖出 | 92.39 → 86.31 | 118, 20-50% | 12.7x at 24%; 1.5% |
    | 688235 百济神州 | fast grower | 262.72 | 151.42 → 173.74 | 卖出 | 142.22 → 163.18 | 129, 50%+ | 5.6x at 22%; 9.3% |
    | 06160 百济神州 | fast grower | 230.80 | 67.44 → 154.43 | 持有 → 卖出 | 125.82 → 142.98 | 129, 50%+ | 5.4x at 22%; 9.3% |
    | 002594 比亚迪 | fast grower | 79.68 | 121.39 → 139.33 | 持有 | 115.60 → 132.68 | 383, 20-50% | 1.1x at 6%; 65.8% |
    | 01211 比亚迪股份 | fast grower | 62.35 | 91.79 → 104.08 | 持有 | 85.41 → 96.84 | 383, 20-50% | 1.0x at 6%; 70.8% |
    | NVDA | fast grower | 125.53 | 397.13 → 405.45 | 买入 | 370.90 → 378.68 | 45, 50%+ | 1.6x at 40%; 65.2% |
    | LLY | fast grower | 1347.11 | 710.75 → 751.24 | 卖出 | 671.41 → 709.65 | 118, 20-50% | 5.9x at 31%; 6.5% |
    | NVO | fast grower | 37.82 | 105.96 → 146.28 | 买入 | 104.52 → 144.29 | 118, 20-50% | 0.4x at 43%; 94.5% |
    | PLTR | fast grower | 143.49 | 35.41 → 27.96 | 卖出 | 32.95 → 26.01 | 118, 20-50% | 37.3x at 24%; 0.0% |
    | 01167 加科思-B | ordinary → pre-revenue | 4.02 | 3.36 → none | 持有 → 不评级 | | | |

  - Each move by rule. The mean over the paths: 摩尔线程 +32%, 比亚迪 +15% and +13%, 百济 A +15%, 礼来 +6%, NVIDIA +2%;
    Novo +38%, of which restating the paths in today's nominal terms is +20 points (below). Palantir -21% and Snowflake
    -7%: their one path carries a consensus excess above what growers of their band went on to do. 君实生物's A line: its
    long-run margin goes from Damodaran's global 7.5% to the 24.3% of the HK peers its H line already took (one path 1.61
    → 10.41), then the mean; A 12.00 CNY against H 8.45 HKD is now the two markets' discount rates (WACC 8.35% and 11.17%).
    百济's H line: 10.7% → the 21.9% of its A line's larger peer group (one path 62.44 → 125.82), then the mean. 比亚迪's H
    line moved onto the A market's paths with its A line. 加科思-B: revenue 739m in the 12 months to June 2026 against
    54-156m in the three years before, losses every year on record, its two analysts back to a loss in 2027: its normal
    year has operating costs over twice its revenue, so it is pre-revenue again, now by its figures.
  - The three ratings that changed: 加科思-B as above; Snowflake (price 2.95 times fair value) and 百济 H (1.61 times) go
    to 卖出 because their uncertainty is now read from the paths' quartiles: extreme → high, whose 卖出 line is 1.55 times
    instead of 4.0. 摩尔线程 stays 卖出 at 3.59 times (very high: high from the paths, one level up for its M-score).
  - Measured, not changed: the same averaging on the 12 cached companies of the other DCF types moves their DCF value by a
    median of +8.6%, so the effect on mature types is not small: 茅台 +19%, 五粮液 +16%, 中国神华 +22% and +21%, 恒瑞 +10%
    and +6%, Apple +7%, 阿里 +6%, 腾讯 +2%, Amazon -0.1%, TSMC -17%, Micron +45%. Why: revenue paths of any band are wide
    and value is convex, and in CN the table has no failures. TSMC's forecast runs above its band's paths; Micron's 3-year
    growth is its memory-price spike, so its band is the growers'. The item keeps these types on one path, and that is an
    inconsistency, written as such: the two path types carry about 9 points the others and the market's implied return
    don't, so a company crossing the type line moves by about that much. The fix, once stage 27 puts failures in the CN
    history: measure this again and, if the lift stays, value the market's members over the paths too (market.py), so the
    rating sets like against like. Doing it now would build the survivors' lift into every rating.
  - Tests: tests/test_research_paths.py: the windows (failures, the acquired, faults, today's nominal terms, a short
    table), the group's widening and weights, the mean against the median path and the distress value, the margin spread,
    what the price needs, the one-off year, one margin and one set of paths for an A+H issuer, page 1's lines. 347 pass.
  - 688795's report rendered and read: page 1 opens with the price's needs and the expected value, page 3 has the table.
  - Found, not fixed: (1) the type-line inconsistency above; CN's and most of HK's history has no failures (0.009% and
    2.9% of windows), so their means are lifted until stage 27, which page 1 says for those markets. (2) Restating in
    today's nominal terms lifts the US means 12-20% (the last 5-year window's growth, 6.6% for the largest fifth, includes
    the covid rebound and inflation) and lowers CN's and HK's 6-15%: the rule the base rate already follows, with the same
    limit. (3) The largest size fifth is wide (at the latest year it starts at 3.8bn of revenue in the US and 7.0bn in
    CN). Measured on its 20-50% growers, raw 10-year multiples by start size: US 80-90th percentile median 1.66, mean 2.15;
    90-97th 1.69, 2.68; top 3% 1.23, 2.26 (33 windows, 25 companies): the median falls with size, the mean, which sets the
    value, doesn't, so no lean is shown for the US's largest. CN 3.08, 2.68 and 2.33 by mean (top 3%: 119 windows), so 比亚迪's
    mean leans high. A finer size cut is a choice for when the failures are in. (4) Margins are the company's own path at
    three percentiles, not each comparable's own margin path, which the free tables don't give for every market. (5) The
    young types' uncertainty levels fell (the paths' quartiles are narrower than the combined inputs were), which is what
    moved two ratings. (6) DeepSeek's conclusion on 688795 repeats a fact key's opening words ("现价相当于合理价值现价相当于合理价值的
    3.59 倍") and its risks list one point twice: the words' step, not this stage's.
  - The fresh-context stage review (one, on Sonnet): 347 pass; the windows' alignment, the weights, quartiles, bear and
    bull, the grid and the A+H sharing read correct, SNOW's group rebuilt independently from the frames (181 windows, 118
    companies), every table row re-derived. Its points, answered: (1) CN's and HK's means are survivors' and (2) the two
    types carry a lift the market return doesn't: both true and now written as one inconsistency with its fix, above; (3)
    rules from single names: one_off is general in form and fires on one cached company, its thresholds code's readings,
    said; the margin thirds' reason no longer cites a name; (4) a division by zero if every path is worth 0: not
    reachable, main_of skips a method whose target isn't positive, so EV/Sales or 不评级 stands in; (5) the size claim did
    not reproduce: recomputed with its definition and corrected above (the mean doesn't lean high in the US, it does in
    CN); (6) the window alignment and the fault filter's reach: written in the method; (7) page 1's two ranges: the line
    now says which is which; its "stale 1%" is a different measure (5-year growth among the same size fifth), kept.
- Stage 26 (the margin anchor; the review's F4): done 2026-11-23 on branch claude/priceless-jemison-987108 (from stage
  25's claude/hopeful-joliot-de3f35, 239c9c8). Measured in backtest/persistence.py (BACKTEST.md section 29), by stage
  14's method: the median share of a 3-point-or-larger margin gap kept 3 years on, net of the market's drift, a gap on
  its side in each of the last 3 years (lasting) against one that opened in the last year (new); 90% intervals resample
  companies. Survivors only in CN and HK; the US reads SEC's frames (net margin, dead filers kept, the 1,100 largest
  filers by revenue each year), because its operating-margin table has 3 start years, all 2020-22, and today's
  listings only.

  | Market, side | Lasting [gaps] | New [gaps] | Difference, 5 years' median before (90%) | Difference, 8-year median (90%) | Decision | Kept a year |
  |---|---|---|---|---|---|---|
  | CN above | 0.73 [1,270] | 0.79 [3,153] | -0.06 (-0.12, +0.03) | +0.03 (-0.06, +0.15) | unchanged | 0.916 |
  | CN below | 0.69 [2,636] | 0.53 [5,066] | +0.16 (+0.11, +0.22) | +0.23 (+0.16, +0.28) | lasting keeps more | 0.850 → 0.913 |
  | US above | 0.77 [207] | 0.42 [1,006] | +0.36 (+0.23, +0.51) | +0.47 (+0.24, +0.63) | lasting keeps more | 0.838 → 0.973 |
  | US below | 0.53 [167] | 0.21 [866] | +0.32 (+0.17, +0.47) | +0.36 (+0.20, +0.52) | lasting keeps more | 0.603 → 0.692 |
  | HK above | 0.89 [214] | 0.57 [804] | +0.32 (+0.18, +0.45) | -0.07 (-0.52, +0.25), 1 start year | unchanged | 0.884 |
  | HK below | 0.75 [751] | 0.48 [1,188] | +0.27 (+0.15, +0.39) | +0.34 (+0.16, +0.51), 1 start year | lasting keeps more | 0.850 → 0.886 |

  - Decision: the anchor stays the own 8-year median, and a lasting gap fades at its own rate on the four sides whose
    interval is above zero on both gap definitions. Reason: Fama and French (2000) find profitability reverting toward
    its expected level, and these gaps show part of a lasting move is a new level. The rate is the annual share that
    fits the median share kept at each horizon with 3 start years and 30 gaps (through the origin in logs, so the long
    horizons weigh most), on the 8-year median the forecast itself anchors on: horizons 1-7 in CN and the US. HK's
    tables give that median under 3 horizons, so HK below reads the 5 years' median before, horizons 1-3, extrapolated
    to the 10-year path. Every other gap keeps stage 14's rate. US operating margins agree in sign (above +0.42,
    interval +0.21 to +0.65; below +0.27, -0.15 to +0.55) on 3 start years.
  - A+H (left by stages 24 and 25): a line with under 5 years of margins reads its issuer's other line for the young
    test, the 8-year median, the sales to capital and the moat's return on capital (rating.long_line). 恒瑞's H line
    stops being young. Its type already came from the longer line (stage 21). Still on the line's own history: a
    cyclical's normal year and the financials' ROE methods, which this stage doesn't change.
  - The 32 cached companies rebuilt on 2026-11-23 on one day's data, before (stage 25's code, a frozen copy) and after;
    no errors, no rating changed, 30 unchanged. Fair value a year on, quote currency:

    | Company | Type | Price | Fair before → after | Rating | Last 3 years' gap to the median (points) | Why |
    |---|---|---|---|---|---|---|
    | NVIDIA NVDA | fast grower | 125.53 | 405.45 → 534.37 (+31.8%) | 买入 | +19.2, +27.5, +25.5 | lasting above: year-10 margin 53.5% on the 0.973 rate |
    | 恒瑞医药 01276 | ordinary | 42.92 | 26.65 → 30.73 (+15.3%) | 卖出 | its A line's history | no longer young: the A line's 23.6% median, 1.49 sales to capital and moat |
    | Amazon AMZN | ordinary | 246.82 | 148.64 → 148.64 | 卖出 | +0.8, +5.1, +5.5 | 2 years on its side: not lasting |
    | Apple AAPL | ordinary | 342.56 | 268.87 → 268.87 | 卖出 | +1.5, +1.9, +3.0 | not lasting |
    | 贵州茅台 600519 | ordinary | 1485.75 | 1767.33 → 1767.33 | 持有 | +1.2, +1.5, -0.1 | not lasting |

  - Measured, not changed: (1) one rate per market and side, though a gap's size matters: gaps of 10 points or more keep
    less in the US and CN and more in HK, and the US's larger groups hold 31-121 gaps. NVIDIA's gap is in the US's larger
    group, whose rate is 0.935: its fair value would be 482.61, still 买入, so its +31.8% leans high by about 10%. (2)
    Amazon's review question stays open by rule: its gap has lasted 2 reported years. The test is a step: read as lasting
    on today's inputs it would be worth 239.91 (持有) against 148.64 (卖出), so its next annual report can move it that far
    if its margin holds 3 points over the median. (3) 恒瑞's H line stays below its A line's value because the HK cost of
    capital is 9.65% against 6.47%: the markets' rates, unchanged here. (4) Stage 14's rate still pools lasting gaps with
    the rest, so the others' true share is slightly lower (US above 0.52 against 0.59 at 3 years); left as it is, as the
    stage changes only the lasting gaps.
  - Tests: the spells' split, the size filter, the fitted rate, its 8-year window and fallback, the sides left alone, the
    fade on a lasting gap (and not on 2 years or a broken run), the report's wording, a short line reading its issuer's
    longer one, moat included. 356 pass.
  - The fresh-context stage review (one, on Sonnet): 355 passed at the time, the table's rows recomputed independently
    and matched, no look-ahead, the size filter correct, no rule written for a name. Its three findings, all fixed: (1)
    HK above was adopted on one gap definition while the other spans zero: the rule is now both, and HK above keeps
    stage 14's rate; HK's fit horizons are now stated. (2) The rate was measured on the 5 years' median before but
    applied to the 8-year median: it is now fitted on the 8-year median where the history allows. (3) The moat still
    read the short line's 4 years: it reads the long line now. Its other points stand as written: net margin is a proxy
    for operating margin in the US, and the 3-year test is a step (Amazon, above).
- Stage 27 (a survivor-free history; the review's F6): done 2026-11-28 on branch claude/gallant-liskov-2fcccd (from stage
  26's cc7c7e8). Not merged into main. backtest/dead.py; the history (backtest/panel.py, qvm.py) reads its tables;
  research/fade.py reads CN's delisted names' annual table; report.py's 预期 lines say what each history holds.
  - Sources and their limits: "Data sources", "Delisted names". Baostock added as a backtest-only uv group at your OK
    (2026-11-23); it blocked the IP for days after six sessions at full speed, so it runs paced at two.
  - The history before (`SURVIVORS_ONLY=1`, same day's data) and after: BACKTEST.md section 30. CN 49 delisted names
    enter the 800 (1.3% of the rows), HK 31 (2.2%), the US none (bankruptcies put back analytically: 1.8% a year among
    loss-making or negative-equity $1bn+ filers, 0.07% among the rest). 20 names over the fund CN +1.7% → +1.4%, HK
    +2.6% → +3.3%, US +2.2% → +2.1% (Nasdaq return); the picks over the sector-matched basket CN −1.5% → −1.5%, HK
    +2.7% → +3.3%, US −0.8%; Sell over the fund CN +6.7% → +7.7%, HK +6.4% → +6.0%, US +0.8% → +0.3%. The live
    data/history/expect.json is the after; the 预期 lines give the picks against the basket beside the 20 names against
    the fund (as since stage 7) and now say what each market's history holds (report.HELD, report.sold); the report
    of 2026-11-28 rendered from it (the lists unchanged). The US Buy and Hold lines keep the survivors' figures (the
    correction moves them 0.1 point or less); the US Sell line gives the corrected one.
  - Found, not changed (rule: no list rule changes here): with the dead names in, Sell still beats the index fund in
    CN (+7.7%) and HK (+6.0%), and US quality still runs against its published direction (top fifth minus bottom −9.9
    points a year; the US history has no dead names, so this one is untested by the stage). Survivorship isn't what
    lifts CN and HK's Sell here: few delisted names looked expensive and weak when they were in the 800. Next: an
    evidence review of the published work on each market's Sell side (the expensive, low-quality and distressed in CN
    and HK) and on US quality over the last decade, before any change to the Sell rule or the quality family.
  - Stage 25's open point, measured: CN's comparable windows now hold failures (0.01% → 2.39% of windows, 122
    companies; the 50%+ band 5.6%), and the path mean's lift over one path on the other DCF types stays: median +10.6% →
    +9.8% on the same 11 cached companies, the CN ones down 1-2 points each (茅台 +19.6% → +18.7%). So the inconsistency
    stage 25 wrote stands: the market's members should be valued over the paths too (market.py), so the rating sets
    like against like; a research-method change for its own stage, not this one. The CN research values move slightly
    now (the failures enter every CN path type's mean; HK has no delisted revenue history).
  - Stage 26's lasting gaps, rerun with the delisted names in fade's CN tables (backtest/persistence.py): the sides
    hold (below lasting beats new, intervals +0.09 to +0.20 and +0.16 to +0.28; above spans zero) and the rates move
    under 0.01 (stage 14's above 0.916 → 0.909, below 0.850 → 0.854; lasting below 0.913 → 0.914; all read live from
    the tables). LASTING_SIDES unchanged.
  - Also: a US or HK stock with a gap in its monthly prices now stays flat over the gap in the 12-month forward return
    (panel.Monthly.forward), as CN's always did, instead of dropping out of the family spreads.
  - Tests: HK total return (a dividend, a split and its later dividends, a series cut after a split, a collapse), the
    US correction, the 预期 lines' wording per market. 362 pass.
  - The fresh-context stage review (one, on Sonnet): every figure in BACKTEST.md section 30 and here matches the expect
    files; CN's delisted results enter only after their publication date and the share count for their market value
    was public by each month end; the score and the lists unchanged; baostock only in the uv group. Its findings, all
    fixed: (1, medium) HK's total return started its share scale at 1 on a series cut at 2015-09, so names split
    earlier got a false dividend on every up month (33 stopped names, 89 history rows, among them the Sell list's
    00612): it now runs on each name's whole series with a return formula that holds through any share event; HK
    rerun (Sell +6.0% either way; the picks +3.3% (63%), families value −1.5, quality −1.6). (2) The US correction is
    called an estimate, not a bound (only the delisting return is bounded), and the flat-after-the-last-trade
    convention's gap for a suspended HK name later cancelled is written. (3) Counts in the docs (244 CN, 192 HK), the
    SURVIVORS_ONLY check made the same in fade.py and dead.py, and the US Buy and Hold lines' survivor figures written.
    Left as written: Baostock's figures may be restated and include minorities (not documented by it); report.py at
    425 lines (the 400 is an estimate).
- Stage 28 (screening value measures and the tracker; the review's F7): done 2026-11-28 on branch
  claude/lucid-shannon-5c6910 (from stage 27's bd5b176). Not merged into main. Chain: stages 23-28 on this branch.
  - (a) CN and HK EBIT from Eastmoney's statements on research/sheet.ebit's definitions ("The score", EBIT/EV;
    fetch/eastmoney.py CN_EBIT and update_hk_ebit; universe.statement_ebit). Coverage: CN 714 of 714 non-financial
    scored names, HK 347 of 349. EBIT now leaves associates' and joint ventures' income out while EV still holds those
    stakes at market value, as Gray and Carlisle's TEV and the US since stage 17c do: holding companies read dearer
    (长和 EBIT 69.9 → 43.0bn; 19 CN and 7 HK EBITs turn negative, most of them investment income, the point of F7).
  - (b) ep8 on the scaled average: the 8-year average ROA × the latest fiscal year's assets (signals.long_run norm8;
    "E/P on the average profit"). The plan item says today's assets; the latest annual report's are used so the live
    build and the history read one table.
  - (c) track.py keeps an unresolved name at its last close and records its share of its group (`held`), shown in
    `track` and the 实盘记录 line; marks recorded before stage 28 keep their values and the old wording (未计入).
  - Snapshot on 2026-11-28's data, built as a month's review (before = bd5b176's code, same data): CN buy 天赐材料 →
    璞泰来 (璞泰来's normal profit doubled with its assets: ep8 3.7% → 7.1%, percentile 0.80 → 0.85; 天赐材料's
    0.75 → 0.59; one 电力设备 place); US buy Allstate, Regeneron → Reinsurance Group, Encompass Health (RGA's ep8
    percentile 0.35 → 0.68; Allstate's 0.54 → 0.37; EHC, rated in the last report, now within the buffer at 0.755
    against Regeneron's 0.763), Hold Canadian Pacific → Procter & Gamble; HK buy 工商银行, 香港电讯 → 中国太保, 网易
    (香港电讯's EBIT/EV and ep8 percentiles fell, 0.26 → 0.21 and 0.75 → 0.60), Sell 再鼎医药 → 康方生物 (both
    loss-makers near the cut; the buffer). Between reviews the lists stand (stage 22), so these show at December's
    review. Scores' rank correlation with before 0.996-0.997.
  - The history rerun (BACKTEST.md section 31; ep8 only, the history has no EBIT/EV): 20 names over the fund CN +1.4%
    → +0.6% (48% → 37% of windows ahead), US +2.2% → +1.9%, HK +3.3% → +2.6%; the value family's spread CN +0.34 →
    +0.18 points, US +0.69 → +0.17, HK −1.49 → −1.92. Within the windows' noise; not kept or dropped on it (rule 12).
    The 预期 lines read it; the report of 2026-11-28 rendered from it (the lists unchanged).
  - Tests: CN EBIT TTM on 中国中冶's real rows (its asset-sale gain out), the half-year lag, a missing line; the HK
    income rows' table and a fiscal-year change; the scaled average against the amounts' average and a clipped year;
    a Sell name gone from the prices; the 实盘记录 line's share and old marks. 367 pass.
  - The fresh-context stage review (one, on Sonnet): the code implements the item; nothing chosen on a backtest
    result; no rule for a named stock; every figure here and in BACKTEST.md 31 matches the expect files and snapshots;
    the families' membership and the lists' rules unchanged. Its findings: (1, medium) a fiscal-year change gives two
    HK reports for one period end (00653, 02920 in the table) and the TTM failed on the pair, which would have stopped
    the HK build: fixed (the new year's report kept, tested); (4) old marks' wording and the scorecard's missing
    column: fixed; (5) docs: fixed; (3) the stakes in EV: written above.
  - Found, not fixed (the review's (2), a follow-up for the research module and the screen together, as both read
    sheet.ebit): a company consolidating a bank or a finance arm has its financial business's interest income taken
    out of EBIT but not its interest expense: 中信股份 (00267) reads EBIT −178bn (its bank's 利息收入 out, its interest
    expense not in 融资成本), 上汽集团 24.0 → 6.8bn (its finance company's 利息支出, CN's INTEREST_EXPENSE, not added
    back). Fix: in CN add INTEREST_EXPENSE back beside INTEREST_INCOME (net the finance arm's spread, cn.py and
    CN_EBIT); in HK leave EBIT/EV out (rule 5) where interest income is a large share of revenue and no matching
    expense line exists. Neither name is on a list.
- Evidence review of 2026-11-28 (stage 27's two open points; docs/reviews/REVIEW-2026-11-28-sell-quality.md;
  read-only, on branch claude/relaxed-bassi-20b90f from stage 28's 66fd58d).
  - CN Sell: change it to the A-share model's short side, E/P and abnormal turnover (Liu, Stambaugh and Yuan 2019; Li,
    Liu, Liu and Wei 2024), without the quality family and the failure logit (no distress anomaly in emerging markets:
    Eisdorfer, Goyal and Zhdanov 2018). Stage 29.
  - HK Sell: keep it. In Asness, Frazzini and Pedersen 2019 (Table 16), HK junk matched quality in raw returns over
    1996-2016 and trailed it once beta, size and value were held fixed; "expensive and junk together" selects that.
  - US quality: mostly the decade's documented quality drawdown, on a factor whose raw premium among large US stocks is
    small. But three of its seven ingredients carry no published premium (margin stability, debt ÷ assets, 5-year
    profit growth: Hsu, Kalesnik and Kose 2019; Jensen, Kelly and Pedersen 2023; Hou, Mo, Xue and Zhang 2020). Stage 30
    changes them in every market, adds net share issuance, and checks the US components against the published factors.
  - Neither history result is strong by itself: CN's Sell is ahead of the fund in 47% of windows and HK's in 36%, and
    their means are about 1 and 0.7 standard errors from zero.
- Stage 29 (CN Sell on the A-share model's short side; the evidence review's part 1): done 2026-11-29 on branch
  claude/wizardly-thompson-a5888d (from claude/relaxed-bassi-20b90f's 18c69bc: stages 23-28 and the review). Not merged.
  - (Replaced on 2026-11-29: E/P is now ranked across the market, the entry after stage 30; this one is the record.)
  - The rule then: the mean of E/P's percentile among the peers (p_ep, 扣非 TTM) and 1 − abnormal
    turnover's among the scored market (lists.junk); no quality family, no failure logit, no failure line on the cards.
    Field, cap, momentum's top fifth, buffer, calendar and the buys' screen unchanged; US and HK Sell, the score, Buy
    and Hold unchanged.
  - (a) Turnover. Live: each day's 通达信 volume over that day's tradable A shares, Eastmoney's FREE_SHARES_A
    (eastmoney.update_cn_free: one request a day, the year backfilled once, 256 days in ~13 minutes; data/prices/
    cn_free.csv.gz, 11 MB; universe.abnormal_turnover). History: Baostock's daily turn for the frames' 1,822 names
    (backtest/turn.py; data/backtest/cn_turn.csv.gz, 39 MB; ~30 minutes). The two bases agree within 0.04% on 1,773
    names on 2026-11-27, and the live ratio matches Baostock's on 790 of today's 795 names (rank correlation 0.9999; 7
    names over 1% apart where Eastmoney's share count differs for some months, 电投水电 439 against 781 million from
    2025-12-31 to 2026-04-16). Volume alone, one share count over the year, was the first try and isn't enough: on the
    history it changes 1.4 of the 10 Sells a month (BACKTEST.md section 32), and today it made 西安奕材 a 3.0× surge
    when its lock-up's end (2026-10-28: tradable shares 269 million → 3.1 billion) left its share turnover at 0.27×.
  - Snapshot on 2026-11-29's data (prices of 11-27), built as a month's review against the 11-28 report's ratings;
    before = 18c69bc's code, same data. Only CN Sell changes (#: the place among the 400 largest on the new measure).
    In: 华林证券 (#2; PE 94, turnover 1.7× its year against the market's median 0.8×), 建设银行 (#3; PE 9.1), 洋河股份 (#4;
    PE 299, 1.3×), 古井贡酒 (#7; PE 30, 1.5×), 工商银行 (#9; PE 8.5, 1.3×), 中国稀土 (#16; PE 107, 1.0×), 中控技术 (#22;
    PE 542, 1.0×). Out: 中国东航 (#39: a loss, but turnover 0.85×; it was #1 on the failure logit), 南方航空 (#30),
    昆仑万维 (#71), 百利天恒 (#82, 0.75×), 光库科技 (#119), 晶科能源 (#133, 0.62×), 东阳光 (#186: E/P in its peers' middle
    quarter; it was a Sell on debt 80%). Kept: 上纬新材 (#1; a loss, 2.2×), 盛科通信 (#5), 芯原股份 (#6). The two banks are
    Sells because E/P is ranked among the peers, as the item says: among the 31 scored banks theirs are near the dearest
    (PE 8.5-9.1 against the banks' median 6.6), and both traded 1.3× their year; LSY sort E/P across the market, where no bank would be a Sell.
    Buy, Hold, US and HK unchanged.
  - (b) Cards and text: 为什么卖出 names each part below the middle (同行中扣非市盈率高（PE 94.4）；近一个月换手率是过去一年
    平均的 1.7 倍（全市场一般 0.8 倍）); page 1, the CN Sell heading, the review's card (notes.py), the back page with the
    sources and limits, the 预期 line's wording for CN, and the README. Rendered in reports/2026-11-29 (the results
    review run; pages 1, 5-6 and 18 read).
  - (c) The CN history rerun (BACKTEST.md section 32): Sell over the fund +8.6% → +3.0% a year (ahead 47% → 49%),
    volatility 30.4% → 25.0%, largest fall −50% → −45%; Hold +1.35% → +1.30%; Buy unchanged. Within the noise; decides
    nothing (rule 12). The 预期 line reads it.
  - Tests: the CN measure (E/P and the surge, quality and the logit not counted, missing at the middle), the card's
    lines, abnormal turnover on made-up rows (a lock-up's end reads as no surge) and on a saved real sample (西安奕材,
    贵州茅台: 通达信 volume and Eastmoney's shares give Baostock's ratio within 0.1%), the dry run's CN Sell heading.
  - The fresh-context stage review (one, on Sonnet): the code implements the item; nothing chosen on the history's
    numbers (tradable shares over volume is a measurement fix, from the lock-up case and the history's base check);
    every figure here and in BACKTEST.md 32 matches the snapshots and expect files; the live and history measures are
    one definition; US, HK, Buy and Hold unchanged. Its findings, fixed: (1) a bank's card said 市盈率高 at PE 8.5:
    the E/P line now gives the peers' median beside it (同行中扣非市盈率高（PE 8.5，同行一般 PE 6.6）); (2) 交易突然放大
    overstated a 1.0× month (market median 0.8×): the heading, page 1 and the back page now say 交易比平时活跃, and the
    card shows the market's median; (4) update_cn_free skips a day with under 4,000 rows (Eastmoney still filling it:
    fetched again on the next run) and doesn't fail on an empty first run. Its (3), the history's Sell still ahead of
    the fund on average (+3.0%, within the noise), is the 预期 line's to state and decides nothing (rule 12). Left as
    written: E/P among the peers makes the dearest banks Sells, as the item says (the score's ranking); LSY rank
    across the market. Lists unchanged by the fixes; the report re-rendered.
- Stage 30 (quality ingredients with a published premium; the evidence review's part 3): done 2026-11-29 on branch
  claude/cranky-nobel-25b914, from stage 29's bef24b1 (stages 23-29 and the review). Not merged.
  - The change ("The score", Quality): in every market the quality family is profitability, cash backing, the 8-year
    ROA, low volatility and net share issuance (signals.FAMILIES). Out: margin stability, debt ÷ assets and the 5-year
    profit growth over assets, the three kinds of quality measure without a premium in the replication work (Hsu,
    Kalesnik and Kose 2019; JKP 2023; HMXZ 2020). Debt stays on the cards (负债率) and in the failure logit; US and HK
    Sell follow the family (lists.junk). The cards word issuance by its sign: 股本一年没有增加（−2.4%）, 股本一年增加（+7.7%）.
    Value, momentum and the lists' rules unchanged.
  - Net issuance's counts (each market's free, point-in-time source; coverage on 2026-11-29 CN 795 of 795, US 761 of
    788, HK 251 of 393):
    - CN: Eastmoney's daily totals a year apart, bonus shares out exactly (one new request a day:
      eastmoney.update_cn_shares_ago).
    - US: SEC's year-end counts, else the diluted averages, with two data checks (units slips 100× off the diluted
      average; counts from before the listing).
    - HK: the EPS denominator, as Eastmoney's share column is today's count copied back, and a 1% rounding bound.
      The first bound tried, 2%, let ABC's 2-decimal EPS move its count ±3% (−3.0% read for a bank that issued
      nothing). Each figure's own decimals count, at least 2: a trailing zero (0.40) read as one decimal, and the
      company's most decimals over its reports let China Eastern's −0.11 through (−18.6%).
  - (a) The US measurement check (BACKTEST.md section 33; backtest/published.py, AQR's QMJ and French's RMW with your
    OK of 2026-11-29, openpyxl added to the backtest group):
    - The components track QMJ month by month (low volatility 0.70-0.76, the 8-year ROA and margin stability 0.2-0.5).
    - QMJ itself earned +1.0% a year over 2018-2026, and +19.7% in 2021-22, its one strong stretch.
    - Cash backing, debt and the 5-year growth ran against it in 2021-22. Cash backing was traced and has no fault:
      the gap is its definition (profit minus operating cash flow counts stock pay and write-downs as accruals;
      32% of its top fifth were loss-makers on 2021-12). It is kept, as the item says.
    - The new family's correlation with QMJ is 0.67 / 0.63 equal / value-weighted (stage 29's 0.52 / 0.31).
  - Snapshot on 2026-11-29's data (prices of 11-27), as a month's review build against the 11-28 report's ratings.
    Before = bef24b1's code from a clean checkout, after = this stage's, same data. Quality's rank correlation with the
    old family 0.75 CN, 0.71 US, 0.83 HK; the score's 0.93, 0.85, 0.93.
    - CN Buy (5 out, 5 in). Out: 中际旭创 (+5.8% shares), 兆易创新 (+5.3%), 药明康德 (+1.7%), 广发证券 (+2.8%) and
      柏楚电子 (stable margins and no debt no longer count). In: 亨通光电 and 工业富联 (no new shares, and their debt
      and margins no longer count against them), 海康威视, 新产业, 华泰证券.
    - CN Hold: 6 out, 6 in, from the score's middle moving. CN Sell unchanged: it reads no quality.
    - US Buy (10 out, 10 in). Out: ONEOK (+7.7% shares: EnLink was bought in stock), Western Digital (+4.0%),
      and Alphabet, Accenture, Neurocrine, Everest, RGA, Ross and Sandisk, ranked higher by the three that left than
      by their issuance against their sector's buybacks. HF Sinclair (a sector place). In, mostly the large buybacks: Equinor (−16.4%), Cheniere (−6.2%),
      Ameriprise (−5.3%), TD SYNNEX (−4.7%), Tapestry (−3.8%), Sanofi (−3.5%), Gen Digital (−3.1%), Franklin, Target,
      Texas Instruments.
    - US Hold: out Bank of America, Procter & Gamble, Prologis, Public Storage; in Costco, Johnson & Johnson, Linde,
      PNC.
    - US Sell. In: Tesla (+15.4% shares), DoorDash (+2.2%), Cloudflare (+2.0%),
      Enbridge. Out: Cardinal Health (−2.6%, buybacks), Vistra, Snowflake and MercadoLibre (their debt and margins had
      pushed them down).
    - HK Buy (4 out, 4 in). Out: 国泰海通 (+22.6% shares: the Haitong merger), 中国有色矿业, 中国太保, 网易. In: AIA
      (−4.3%, buybacks), 工商银行, 香港电讯, 创新实业.
    - HK Hold: out 恒安国际 (to the Buy bench), 国药控股, 中国中车, 海尔智家; in 信和置业, 中国石化, 周大福创建, 太古地产.
    - HK Sell: 渣打集团 out (−6.2%, buybacks), 阅文集团 in.
  - (b) The history rerun in all three markets (BACKTEST.md section 33), on frames rebuilt with net issuance. 20 names
    over the fund: CN +0.6% → +3.5% (ahead 37% → 70%), US +1.9% → +3.8%, HK +2.6% → +3.6%. US Sell +0.8% → −5.2%.
    Quality's top-minus-bottom spread: CN +1.1 → +2.7, US −9.9 → −7.9, HK −1.6 →
    +0.3. Decides nothing (rule 12). The 预期 lines read it.
  - Tests: the family's members; issuance on made-up counts (CATL's bonus issue, NVIDIA-like restated and unrestated
    splits, a placement beside a split); the US counts on a saved SEC sample (Apple's buybacks, NVIDIA's split,
    Packaging Corp's units slip, Ralliant's pre-spin-off count, a missing year-end count); the HK counts on a saved
    Eastmoney sample (Tencent's buybacks, BYD's restated split, a 2-decimal EPS too coarse to use); CN's daily totals
    with a bonus issue; the cards' words.
  - Not run: the results review and the PDF (a DeepSeek call). The dry-run test renders the new text.
  - The fresh-context stage review (one, on Sonnet). Its verdict: the code implements item 30 and only it, and no
    correctness bug in the issuance code. Nothing was chosen on the history: the HK rounding bound, the US units-slip,
    listing and diluted-average rules are data fixes, none compared against returns. Every CN and US figure here and
    in BACKTEST.md 33 matches the snapshot comparison, the expect files and a rerun of backtest/published.py.
    - Fixed from its findings: the HK pair can be an older year's (47 of 653 pairs from 2023), now said here and in
      hk_counts; "0.2-0.5" for the 8-year ROA's and margin stability's correlation with QMJ (the value-weighted 8-year
      ROA's is 0.20); a verdict word on US Sell's history removed; STALE_YEARS imported, not redefined.
    - Left as found: a US fiscal-year label skipped by a changed year end loses that pair (to the middle; coverage
      98%).
    - The HK figures were regenerated after the review, for the per-figure precision fix that caught China Eastern.
      I checked them against the run and the comparison myself.
  - Merged into main and pushed on 2026-11-29 (v5.1.0). The names had been rated on 11-23, before stages 28-30, and
    would have stood until 12-01 beside the new text and 预期 lines. At your request all three markets were re-rated
    that day as a review (lists.build without the standing rows), with the results review run after it. The files
    before it are in data/backtest/before_rerate_2026-11-29. The 12-01 review runs as usual.
- CN Sell's E/P across the market (2026-11-29, outside the stages, your OK: "Yes, change it"): "Lists", Sell, CN, has
  the rule and its source, read in the paper's text. lists.junk ranks c_ep over the scored market instead of reading
  p_ep; the cards compare with the market's median P/E (lists.ep_words); the back page says both parts are ranked
  against the whole market. The field, cap, buffer, calendar, the score, Buy, and US and HK Sell are unchanged.
  - CN Sell on 2026-11-29's snapshot (prices of 11-27), against the same day's re-rating (#: the place among the
    large-company field). In: 奥比中光 (#3; PE 900, turnover 1.4× its year), 芒果超媒 (#6; PE 104, 2.8×), 光启技术 (#12; PE
    97, 1.5×), 温氏股份 (#14; a loss, 1.05×), 中国国航 (#18; a loss, 0.94×), 牧原股份 (#19; a loss, 0.96×). Out: 工商银行
    (#194) and 建设银行 (#168), 古井贡酒 (#38; PE 30 is about the market's 26), 中国稀土 (#36), 中控技术 (#22), and 芯原股份
    (#5: past the 2 places 电子 has, now 盛科通信 and 奥比中光). Kept: 上纬新材, 盛科通信, 洋河股份, 华林证券. 5 of the 10
    make a loss; 93 of the 795 scored do.
  - The CN history rerun (BACKTEST.md section 34) went the wrong way for a Sell: +3.0% → +6.4% a year over the fund
    (ahead in 49% → 63% of windows). The change follows the source, not this number (rule 12). The 预期 line states it.
  - Tests: the market-wide rank, a cheap sector's dearest stock not read as dear, the card's words.
  - The fresh-context review (one, on Sonnet): no code bug, one measure live and in the history, nothing else changed,
    the figures match, and the worse history is stated fairly. Fixed from it: pointers from stage 29's entry and
    BACKTEST.md section 32 to the new rule, and a loss worded as a loss (近 12 个月扣非亏损), not as a high P/E.

- **Stages 32-45 (the fix plan from the method review of 2026-11-29): adopted 2026-11-29; stages 32, 33 and 34 done (below). Next: stage 35.** The review is
  docs/reviews/REVIEW-2026-11-29.md; the stages, the model and effort for each, and how they run are at the end of
  "Stages". Until they are done:
  - Fair values, targets and ratings of fast growers and loss-makers aren't reliable (V1-V9), and NVIDIA's report of
    2026-11-29 used a price from 11-20 (D1).
  - Yahoo's blocks stopped the US and HK lists on 5 of the 13 days 11-16..11-28 (D2; stage 33 builds them from
    backups now, once merged).
  - CN's Sell rule doesn't follow the paper it cites (S1, S2), and the US score shows no skill in our history (S4).
  Next: stage 34.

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
    they refresh (its bars' figures still carry their date; a US line's share count follows Tencent's market value,
    facts.units); stage 33's backup bars close it. A sheet with a price problem is built again on the next request,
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
  - **买入 (Buy, expected to go up, beating the market):** 20 names from the whole liquid market, equal amounts, the
    sectors in proportion to the market's: the buy portfolio ("Lists");
  - **持有 (Hold, expected to be stable):** 10 names;
  - **卖出 (Sell, expected to go down, lagging the market):** 10 names;
  - **预期 (what to expect):** how each rating did in our history and what published research says.
- **Moderate.** The aim is to beat the market's index fund over the year you hold the names, at about the market's level
  of risk. Not a defensive tilt (low volatility, dividends) and not an aggressive one (small caps, a few concentrated
  bets, chasing the hottest stocks). Stage 3's redo uses dividend yield and low volatility as two of the score's 21
  ingredients (each about a twenty-fourth of the score), not as the strategy: the dividend-low-volatility indexes hold
  only those names, while the list still takes each sector's best overall scores, with the sectors in proportion to the
  market's, so it doesn't become a dividend fund.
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
  申万 level 1, US the Nasdaq sector, HK Eastmoney's first-level industry type.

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
  - Before and after on the 2026-11-13 snapshots (Status, stage 16): the three families' rank correlations are at most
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
    and earnings per share already took them out; see Status, stage 24). Greenblatt's Magic Formula and Gray and Carlisle's Quantitative Value rank on it (they found it
    the best single value measure in US data 1964-2011, as did Loughran and Wellman 2011), and it is in ValueRank
    because it counts the debt E/P ignores: on 2026-11-01 GM's P/E is ~7 but its EV/EBIT ~33 with GM Financial's
    $129bn of debt. From Yahoo's fundamentals timeseries in all three markets (trailing EBIT, the latest total debt,
    cash with short-term investments, minorities, in the reporting currency, turned into the quote currency). Yahoo
    lists no debt or minorities line where there is none, so a missing one counts as 0 (stage 6 checked: on 2026-11-07
    the scored names without a debt line were Arista, Franco-Nevada, Intuitive Surgical, Monster, Nextracker, United
    Therapeutics, 同花顺, 大全能源 and three more A-shares, all debt-free; Apple, Microsoft, Alphabet, NVIDIA and Meta have
    no minorities line); a missing cash line means the balance sheet wasn't read (every company holds cash; HK 02583's
    record had no cash, debt or liabilities) and, like a missing EBIT, leaves EBIT/EV out. Not for financials (their
    debt is their product). Coverage: see Status.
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
  operating cash flow) ÷ revenue (Sloan 1996), the 8-year ROA, low volatility and net share issuance, in every market.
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
- **Three ratings (stage 5, 2026-11-02).** Each market is split by the score into three sections and each section's
  top candidates are listed, as a sell-side analyst rates a stock Buy, Hold or Sell without knowing his clients'
  holdings: 20 Buy, 10 Hold, 10 Sell (your numbers). No portfolio enters the lists.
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
  - Where it applies: Buy within each sector's places (k places: a current buy stays while within the sector's best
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
- **The buys' concentration (stage 22; the lists check, F8).** Under the Buy heading one computed sentence
  (report.cluster): the sector with the most buys and its share of the market's free float, which sets its places,
  and the largest group of one industry when it has 3 or more names (a tie: the one with the higher-ranked name),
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
- **Buys (stage 3's redo):** 20 names from the whole scored market, equal amounts:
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
  - Spot checks on 2026-11-01 (examples, not targets): see Status.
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
    (c_ep; a loss ranks at the bottom; reported profit where 扣非 is missing; among the peers until 2026-11-29, below),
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
- Each market section opens with its 预期 line: from the history run, the 20-name portfolio's average 12-month return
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
- Market pages: the 预期 line in plain words; the money one board lot of every buy takes at equal amounts (stage 7:
  the dearest lot over its share of the money, 5%: on 2026-11-07 CN 89.6 万元 for 中际旭创's, US 2.85 万美元 for
  ASML's, HK 86.0 万港元 for 长飞光纤光缆's; arithmetic, worded as not advice); then each buy's card (rank, name, ticker,
  sector, price, one-lot cost, re-check date; the business line; the grades; 为什么买; 风险; the review's finding,
  "审核：近期公告、新闻和定期报告未见重大风险" on the risk line; the AI note), 新 on a name new since the last report; 审核剔除 and your vetoes; then Hold and Sell, each opening with
  its 预期 line, as cards with the same fields (为什么持有, 为什么卖出; stage 5).
  US cards are named by Eastmoney's Chinese short name (美光科技), with the English name beside it.
- Back pages: how the score and the lists are built, the three ratings (stage 17: Sell's rule with its sources, why
  weak momentum doesn't count and (17d) why momentum's top fifth isn't rated Sell, and the buffer), the review rules, where the words come from, the 预期 details (the 10 and 5
  name ranges, the overlapping portfolio's largest fall, the history's limits, families running against the research;
  the neutral basket's split, here from stage 7, moved into the 预期 line itself in stage 17) and the published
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
  screen; the long-run components come from the annual reports public by each month end. The report says so.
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
  report says per market what its history holds (report.HELD).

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
market's 20 Buy names, then the 10 Hold, then the 10 Sell; stage 5, small point (a) of the last review), then the
benches (the next name of each sector held, the next 5 Hold names), up to 10 calls at a time, within a 20-second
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
      rather than on the accounts is a soft concern, 内部控制被出具非标准意见 (2026-11-08, stage 8's review: FMX left US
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
  1. the decision: rating, target price, price, expected 12-month return against the market's, a one-line conclusion,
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
| Statements, 10+ years | Eastmoney F10 (as the history tables) | Eastmoney HK, Yahoo timeseries | SEC companyfacts |
| Segments | Eastmoney 主营构成 (RPT_F10_FN_MAINOP; probed: 茅台酒 / 系列酒, 国内 / 国外) | the A line's 主营构成, else the issuer's own SEC filing, else the annual report's segment note (2026-11-13) | the 10-K's or 20-F's XBRL instance (2026-11-13) |
| Consensus forecasts, ratings, targets | Eastmoney 盈利预测 (RPT_WEB_RESPREDICT; probed: 茅台 42 institutions, EPS to 2028), broker reports (reportapi) | Yahoo earnings trend, targets, recommendations | Nasdaq analyst API, Yahoo |
| Filings and full reports | CNINFO | HKEXnews | EDGAR (10-K, 10-Q, 8-K, Form 4) |
| Price, index, FX, rates | Tencent, 通达信, ChinaBond | Yahoo, HKGB | Yahoo, FRED |
| News | Eastmoney | Eastmoney | Yahoo RSS |
| Flows and holders | 融资融券, 股东户数, 解禁, 质押, 增减持, 机构调研, 龙虎榜 (a-stock-data's endpoints) | Southbound holdings, HKEX short selling | Nasdaq short interest, Form 4 |
| Valuation inputs | Damodaran's datasets, refreshed each January and July: equity risk premium by country, industry betas, margins, sales-to-capital and cost of capital (US, China and global files), the rating and default-spread table | same | same |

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
total market's figures as before), so the industry's beta, margins and sales-to-capital need no hand-made map
(his China region holds the HK-listed Chinese companies; a regional average over fewer than 10 firms gives way to the
global one: China's REITs have none). The CSI 300 fund (510300) is CN's index for beta and relative returns (Yahoo's
index bars have no volume).

A stock outside the screening's universe (small, illiquid, newly listed, 北交所) is fetched on demand, and the report
says why the screening doesn't cover it. Per-stock data is cached (data/research/<market>/<code>/, small extracted
tables; raw files under the Storage rules), checked against a second source where the screening's cross-checks have
one (financial-data's rule).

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
| Ordinary profitable business | default | DCF; cross-checks: P/E against its own history and its peers | returns on capital, cash conversion |
| Fast grower | revenue growth well above its market's norm, profitable or near | since stage 25 the mean of the DCF over comparable companies' actual revenue paths, margins converging; cross-checks: EV/Sales and PEG against peers | what the price needs and the base rate |
| Loss-making with revenue | operating loss, or (stage 25) one trailing year's profit that isn't yet a business (value.one_off) | since stage 25 the mean of the DCF over comparable companies' actual revenue paths, to an industry target margin; cross-check: EV/Sales against peers (the fair value when every path's equity value is 0) | cash runway, path to profit |
| Pre-revenue (biotech) | no revenue, or operating costs over twice the revenue, in a normal year when the trailing one is a one-off (stage 25; the "-B" / "-U" label alone no longer: stage 24) | 不评级: a pipeline can't be valued from free data | cash runway, dilution |
| Bank | industry | excess-return model on book equity; cross-check: P/B against its history | NIM, bad loans, provisions, capital |
| Insurer | industry; since stage 21 also an insurance carrier Damodaran files under Financials or not at all (below) | the same excess-return model (embedded value isn't reliably free; said so); cross-check: P/B against its history | solvency, combined ratio, investment yield |
| Broker / asset manager | industry | the excess-return model on the cycle's ROE (8-year average); cross-check: P/B against its history | dependence on market turnover |
| Cyclical (materials, energy, shipping, chemicals, memory chips) | industry and a volatile margin history, a mature business (since stage 19: not growing like a fast grower across the cycle, unless a commodity producer) | DCF on a normal year (since stage 18: the cycle's average return on capital x today's capital, the consensus years above it as residual income); cross-checks: its own P/E on normalized earnings, the excess-return model on the 10-year average ROE | where in the cycle it stands |
| Utility / high-dividend mature | industry and payout history | two-stage dividend discount on the dividend free cash flow covers; cross-checks: DCF, yield against its own history (since stage 19 the DCF is main when 5 years' dividends were outside 80-110% of FCFE: Damodaran's FCFE rule, "Rating") | payout cover, regulation |
| REIT | listing type | dividend discount; cross-check: yield against its own history (P/FFO history and NAV aren't free) | occupancy, leverage, rates |
| Holding company / conglomerate | industry | DCF; cross-check: P/B against its own history (no reliable free segment values for a sum of the parts; said so) | the discount's history |

The exact tests, fixed in stage 10 (research/value.kind_of), tried in this order: the listing type and industry (bank,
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
company that is rated says its pipeline isn't valued); loss-making: an operating loss (operating profit as "Valuation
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
grow 20-25% a year, "One Up on Wall Street"); income: Damodaran's Utilities, or a 5-year payout of 60% or more (well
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
- Years 1-2: the consensus (revenue and EPS), the best free forecast at that horizon and known to run optimistic, its
  long-term growth more so (La Porta 1996; Chan, Karceski and Lakonishok 2003). With no consensus (small caps), the
  company's own trend faded toward the market's base rate. Since stage 13: a consensus year is a 12-month window from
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
    Minorities: the effective tax rate is 1 - 归母 profit / pretax profit, so the gross-up restores the pretax profit
    the minorities share.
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
    (Damodaran's pre-tax operating margin x sales to capital, after the marginal tax): the Ginzu's consistency check
    (rating.year10_return).
  - Results released after the fact sheet's figures (judge.release): a results filing (an 8-K item 2.02, 10-Q, 10-K,
    a periodic report, 业绩预告 or 快报, 業績公佈; a results meeting's notice, a board meeting's date or a dividend
    excluded, and HK's 年報 and 中期報告, documents that follow the period's results announcement) dated after the
    latest figures' own filing date, or Yahoo's next earnings date passed since; where the
    fact sheet has no filing date (HK), a release after the next quarter's end, the earliest a later period can be
    reported. Page 1's rating basis then says the figures predate it, the badge and the WeChat text mark the rating
    暂定, until a build reads the new periodic report. Releases aren't parsed (rule 2: numbers from tables).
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
  recovery isn't revenue growth). The margin (since stage 14): from the last consensus year's, the gap to an own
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
  unchanged / 0.886), on the sides where the measurement found lasting gaps keep more (Status, stage 26, has the table).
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
- Base rates: how often companies of a similar size in the same market grew as fast as the forecast says, from our own
  8-17 years of annual history per market (Mauboussin and Callahan's base-rate idea; today's listings only, which the
  report says).

#### Valuation and target price (code)
- DCF (FCFF, 10 years, the structure of Damodaran's "simple Ginzu"): the reporting currency's risk-free rate (ChinaBond
  10y, US Treasury 10y, HK government bond) plus the premium its market's price implies under this model's own cash
  flows, at a beta of 1, plus Damodaran's country risk premium over that market's (since stage 15, "Rating"; before,
  Damodaran's country equity risk premium times a bottom-up industry beta relevered for the company's debt, now the
  absolute view); debt cost from the interest-cover rating table; after the ten years, the return on
  new capital stays above its cost for the years a graded moat gives, then equals it (Morningstar's three stages; the
  moat measured from data, "As built", stable period).
- Operating profit (sheet.ebit; since stage 13 on one basis with the equity bridge, Damodaran's treatment of
  non-operating assets: their income out of EBIT, the assets at book in the bridge, cash apart). US filers: the
  operating income they report (SEC's OperatingIncomeLoss), with long-term investments at book (SEC's
  LongTermInvestments, else equity-method stakes, long-term marketable securities, private stakes and other long-term
  investments); cash with its short-term investments, and since stage 19 where a year carries none in SEC's standard
  tags and the second source's (Yahoo's) cash and short-term investments is more than 5% above it, the second
  source's (companyfacts leaves out a filer's own tags: NVIDIA's FY2026 10-K puts 52bn of securities under
  nvda:MarketableSecuritiesAndEquitySecuritiesFVNI, so its cash read 10.6bn; history years of Alibaba, Novo Nordisk and
  TSMC too). CN general companies: 营业利润 less 投资收益, 公允价值变动收益 and interest income (财务费用's and a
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
- Multiples: P/E, EV/EBIT, P/B or P/S as the type uses, against the stock's own 5-10-year range and its peers' median,
  applied to next year's consensus.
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
- Growth companies over their base-rate paths (stage 25; docs/reviews/REVIEW-2026-11-23.md, F3; research/comparables.py).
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
  - An A+H issuer's two lines take one mature-peer margin: the line whose peer group has the most profitable members, at
    equal count the A line's (rating.shared_peers), since one business doesn't settle on two margins (君实生物: Damodaran's
    global 7.5% on the A line, 24.3% from its HK peers).
  - One year that isn't the business (value.one_off): an operating profit after a loss in every fiscal year on record (3
    at least), revenue at 3 times or more the last 3 years' median, those years not growing, and no analyst forecasting a
    profit in the last year covered. The type tests then read its normal year, the 3 years' median revenue and margin
    (Damodaran normalizes a year that isn't normal, "Investment Valuation", ch. 22): operating costs over twice that
    revenue make it pre-revenue (不评级, the type table's own test), else it is a loss-maker whose forecast starts from
    that year. The 3 times is code's reading.

#### Rating (code)
Since stage 15 (docs/reviews/REVIEW-2026-11-13.md, R1 and R3, and the skills' section): the return today's price implies
against the return the market's price implies (since stage 18 its group's: the members valued in its form, in Hong
Kong of its home), both under this model's own cash-flow rules, with one main method per
type, the skills' checks acting, and discrete risks as a scenario (research/market.py, judge.py, rating.py).
- The market's implied return (market.py). Damodaran's implied-premium method (his annual "Equity Risk Premiums": the
  rate at which the index's expected cash flows equal its level) on the market's members in the day's snapshot,
  weighted by value, with this model's cash flows in place of his (five years of analysts' growth, then today's payout
  for ever). In equity terms (dcf.fcfe), so banks and insurers count with the rest: book, trailing and next year's
  earnings per unit of the market's value (each member's earnings grown by its consensus growth on the consensus's own
  basis, the screening's fwd_growth); ROE from next year's toward the market's own 8-year median at the measured margin
  keep (value.paths' margin rule); the book growing at the largest fifth's base rate to year 5, then to stable growth by
  year 10 (the growth rule; since stage 20 plus the measured share of its members' excess revenue growth over the base
  kept each year, fade.growth_shares on their book-weighted trailing growth, as each member's DCF carries its own), the
  payout what growth leaves; then the DCF's stable period, the year-10 ROE on the book in
  place and new capital earning the graded moat's return (on the market's own ROE history, weighted by today's book),
  then its cost. The yield: the members' reporting currencies' yields weighted by value. By construction the market at
  that return is worth its price (tests/test_research_valuation.py; each valuation.json carries the market's value at
  it, 1.0000). The 2026-11-14 snapshot: CN 8.48% (yield 1.61%, premium 6.87%; Damodaran publishes 5.14%), US 6.69%
  (5.08%, 1.62%; 4.46%), HK 10.63% (2.18%, 8.45%; 5.01%). R1's mismatch is inside these: Damodaran's premium comes from
  cash flows that keep today's payout and growth for ever (new capital earning far above its cost), while this model
  values every company with new capital earning its cost after the moat's stage II; so the US market at 23 times
  earnings implies less than his rate, and CN and HK (15 and 10 times, banks at 0.5-1 times book) more. At his US rate
  the US market would be worth about 60% of its price under our rules.
- One rule for the forms and the aggregate (since stage 20, measured: Status "Stage 20"): the excess-return model that
  values banks, insurers and brokers takes the aggregate's rules, so a financial priced like its group comes out at
  its price. Its ROE after the consensus years moves toward its own 8-year median at the market's measured keep (the
  aggregate's ROE rule; a margin's in value.paths); the book grows on the aggregate's path (the base rate of companies of
  its size to year 5, then to stable growth), the rest of the profit paid out, as capital follows revenue in the DCF;
  after year 10 the book in place keeps its year-10 ROE and new capital earns the graded moat's return, then the cost
  (dcf.terminal: Koller's value driver, the DCF's and the aggregate's stable period). It equals dcf.fcfe on the same
  inputs (a test). Until stage 20 the ROE moved linearly to the moat's start (the cost when ROE was below it: a bank
  earning 9% against a 13% return was assumed to earn 13% by year 10) and every excess return ended on the whole book
  after the moat, the book growing by its dividends-only retention (JPMorgan 12.6% a year with a third of its profit in
  buybacks): CN and HK banks came out 15-30% above their prices where the aggregate's rule gave about their price.
- The stock's group (since stage 18; value.group_of, market.select): each stock is set against the implied return of
  the members of the market that prices it valued in its form, the screening's financials (banks, insurers, brokers:
  valued on book with an ROE path) against the rest (cash flows from margins and capital), and in Hong Kong those of
  its home, China-based (Damodaran's country is China, or the member reports in CNY: red chips such as CNOOC, CITIC
  and China Resources Land are incorporated in Hong Kong, where his company list puts them, but their business and
  cash flows are the mainland's) or not. Each group is solved the same way on its own members and is worth its price
  at its return; a group under Damodaran's 10-firm floor takes its form's across homes, then the market's. The
  2026-11-14 snapshot: CN financials 12.83% (79 members, P/B 0.80) and the rest 6.31% (715, P/E 21.8); US 8.21%
  (106) and 6.54% (686); HK China-based financials 15.00% (33), China-based others 9.05% (275), other financials
  7.68% (12: HSBC, AIA, HKEX...) and other non-financials 7.59% (79: Link, CLP, Power Assets...), against 10.63% for
  the whole of Hong Kong. Why: stage 15's premise is that a stock's rate is the market valued under the same rules
  (R1), and a bank's book-and-ROE valuation and an industrial's cash-flow one are different rules; a firm's implied
  cost of capital depends on its industry membership, with its book-to-market, forecast growth and the analysts'
  dispersion (Gebhardt, Lee and Swaminathan 2001, "Toward an Implied Cost of Capital", its abstract: the four explain
  about 60% of its cross-sectional variation); desks rate within a comparable universe (Morgan Stanley's rating
  definitions, its disclosure page: the country's MSCI index or "the analyst's industry (or industry team's) coverage
  universe"). One benchmark for all would be right only if
  banks' high implied returns were unbiased, and Japanese and European banks at half of book in 2010-2020 had high
  implied returns and poor realized ones as their ROE kept falling. In Hong Kong the mainland members' premium (CNY
  cash flows at a 1.6% yield) set Link's HKD required return at 12.4%; its own group's is 7.6%. The gap between the
  forms is the market's sector view: page 1 states it ("分组比较") and the rating only compares a stock within its
  group, so it doesn't say which group is cheaper. Damodaran's country premium is taken over the group's home (China for
  HK's China-based members, whose premium already carries it).
- The stock's cost of equity: the reporting currency's yield + the premium of its group in the market that prices it +
  Damodaran's country risk premium for the company's country over the group's home's, at a beta of 1 from year 1 (the stable cost too,
  its country risk kept, as the aggregate is valued); debt at its cost as before, so the DCF's cost of capital is the
  WACC at that equity return in every year (with a beta of 1 throughout there is nothing to step toward; stepping to an
  all-equity stable cost would discount a levered company's terminal value above its WACC, which the all-equity
  aggregate doesn't). The market that prices it: its listing market,
  but Hong Kong for a China-based issuer listed in the US (offshore Chinese equity is priced there: ADRs convert into
  their HK lines, and CNY reporters are 81% of the HK snapshot's value on 2026-11-14; Damodaran's China-over-US country premium, 0.7
  point, is far from the 6.8 points between the two markets' premiums: Alibaba's US line at the US premium got a 3.9%
  CNY cost of equity and +146%). Beta 1 because the rating sets the stock's implied return against its market's:
  beta doesn't sort returns (Fama and French 1992; Frazzini and Pedersen 2014, the flat security market line), and
  with a premium of 8.45% a beta of 1.37 (Tencent's industry) would add 3.1 points to a return its price already
  matches. Implied returns are the weaker proxy across stocks: "implied-costs-of-capital metrics perform best in time
  series" and "characteristic-based proxies perform best in the cross-section" (Lee, So and Wang 2021, "Evaluating
  Firm-Level Expected-Return Proxies", their abstract, read at the source; stage 15 had cited them as showing that
  firm-level implied returns predict returns, which the abstract doesn't say of the cross-section). The rating uses
  them across stocks at one date, the cross-sectional use; their known error is sluggish forecasts: analysts'
  forecasts lag the information in past returns, a predictable error in implied costs of capital (Guay, Kothari and
  Shu 2011, as their abstract's record states it; the paper wasn't reachable). So since stage 19 page 1 says when the
  price moved 20% or more in 3 months and next year's consensus (Yahoo's 90-day trend, every market) didn't follow,
  the two 20% or more apart the price's way (judge.lag; 20%: a divergence that alone could move a rating at the low
  level's 20% discount): the implied return may be too high after a fall (NVIDIA -28% while its consensus rose 23%,
  Micron, Alibaba, BYD's H line on 2026-11-15) or too low after a rise, until the forecasts are revised.
  Measured: CAPM betas at the implied premium instead change one rating of the 25 (Snowflake 持有 -> 卖出, at its band's
  edge). The benchmark: the same market's premium over the reporting currency's yield (interest parity, as before).
- The stock's implied return (rating.implied): the equity return at which the main method's value today equals the
  price, every rule that reads the cost (the moat's hurdle, the tested growth, the WACC) at that return, as the
  market's is solved; page 1 sets it against the required one. investment-research's central output, the return today's
  price gives, which the reverse DCF had only printed.
- The rating's gap = (fair value − price + next year's dividend) ÷ price − its group's expected return: a stock priced
  like its group comes out at 0. Since stage 18 the rating is Morningstar's two-sided table on price over fair value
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
  income type's main method is its dividend model unless its last 5 years' dividends were below 80% or above 110% of
  its free cash flow to equity (operating cash flow less capex plus the debt raised; judge.main_order): then the DCF,
  standing in for Damodaran's FCFE model (the same free cash flow, the cash kept at book in the bridge). His rule of
  thumb, read in his valuation lectures ("Given cash flows to equity, should I discount dividends or FCFE?", spring
  2023 session 11): "Use the Dividend Discount Model ... For firms which pay dividends (and repurchase stock) which are
  close to the Free Cash Flow to Equity (over a extended period)"; "As a rule of thumb, if dividends are less than 80%
  of FCFE or dividends are greater than 110% of FCFE over a 5-year period, use the FCFE model"; and of his S&P 500
  dividend model: "The dividend discount model understates the value because dividends are less than FCFE". The
  stage-15 check had named two remedies, the FCFE model or the dividend model plus the cash beyond operating needs; his
  rule names the first (the second measured, Status "Stage 19"). Page 1 says why the DCF is main. When most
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
- The dividend model tests cash coverage (income-investment): its dividend is at most what free cash flow covered over
  the last 5 years (5-year free cash flow over dividends paid, none when that is negative); a REIT's isn't measured (property purchases aren't
  capex, FFO isn't free).
- The tail (investment-research's terminal-value tool: delisting or a void VIE is a yearly hazard, roughly even or front
  loaded, which a higher discount rate would put in the wrong years): a China-based issuer listed in the US or HK whose
  annual report describes a VIE structure (texts.vie: 10 or more mentions of variable interest entities, contractual
  arrangements or structure contracts; Tencent's report 36, Alibaba's 20-F 184, BYD's, Ping An's, Link's and 1167's at
  most 1; mainland issuers also write "contractual arrangements" of ordinary contracts, hence a count, not a mention; US
  banks' VIEs are securitization vehicles, so only China-based issuers are read), and a China-based issuer listed in the
  US (the HFCAA). Its value if it happens: 0 for a void VIE (the accounts don't separate what isn't run through it; a
  bound), and none lost for a delisted ADR with an HK line (it converts). Page 1 gives the yearly chance at which the
  rating would fall a step; no probability is assumed.
- The absolute view, one line: the main method at Damodaran's published premium and the bottom-up beta (the rates
  before stage 15), its fair value and gap (R6 of the review: "a real view, to be labelled as one").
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
- Beta (the absolute view since stage 15): Damodaran's industry unlevered beta corrected for cash, from his US table for US companies and his global
  table for the rest (his own practice and the Ginzu's "Industry (Global)"; his China-region averages give the whole
  market a beta of 1.75), relevered at market debt to equity with the statutory tax rate (CN 25%, HK 16.5%, US 25%);
  banks, insurers and brokers use the industry's levered beta. ERP: since stage 15 the market's implied one ("Rating");
  his premium for the company's country (his company list; without a match a 20-F or 40-F filer's home in Yahoo's
  profile when his country table knows it, since stage 19: his list carries a foreign issuer's home listing, not its
  ADR, so TSMC and Novo Nordisk were "United States"; else a CNY reporter is China-based; else the listing's) for the
  absolute view, and its difference over the group's home for the stock's cost of equity ("Rating"). Debt cost: the yield + the default spread of the synthetic
  rating from interest cover (his large-firm table above USD 5bn, else the smaller-firm one; the bands' gaps go to the
  band below). A REIT's profit carries revaluations: no rating or WACC from it (its methods don't use them).
- Stable period: the cost of capital at a beta of 1, its country risk kept, since stage 15 (the market's aggregate is
  valued the same way, so the two match; before, a mature company's: yield + the mature-market premium, 4.23% in his
  2026 data, the simple Ginzu's default). Since stage 14, Morningstar's last two stages (Equity Research Methodology: a stage II that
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
  - Growth at the reporting currency's yield (Damodaran's cap), lower only where the terminal value fails a stated
    sensitivity test (dcf.tested_growth): stable growth +0.5 point may raise the terminal value by at most 1/9. That is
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
  market's 8.48%: 买入 with and without the floor).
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
  Status: the evidence for segment data is about next year's earnings, and the free segment history is 2-3 years).
  Sales to capital: its 5-year median when its
  invested capital is positive in at least 3 of them, else the industry's. Invested capital, here and in the return on
  capital (sheet.history, the moat's), is equity + debt - cash - the stakes the equity bridge values apart (since stage
  19, as the normal year's: EBIT and revenue leave the stakes' income out, so their capital is out too). No consensus: the
  3-year revenue trend, faded.
- Multiples: the own history's median (P/E distributions are skewed: trough-year P/Es put Micron's mean at 38x
  against an 11x median) over its latest 5 years, the brokers' convention and the low end of the plan's "5-10-year
  range" (10 years built a full return to an older regime into a 12-month target: Tencent 27x against 17x over 5
  years and ~13x now), a cyclical's over 10 (a full cycle); the peers' median in the day's snapshot, the company left
  out (P/E; EV/Sales; PEG as forward P/E over consensus growth), its industry when it has at least 10 members
  (Damodaran's floor for an industry average, damodaran.MIN_FIRMS) else its sector (Apple's industry was IBM, Dell, HP
  and Super Micro at 18x); each times the next 12 months' consensus from today: a normal trailing multiple a year
  from now, so its 12-month target directly. Absolute methods' values roll forward 12 months at the cost of equity less the dividend.
- Dividends: next year's dividend is the next 12 months' consensus EPS x the 5-year payout (at most 100%), the
  expected dividends of Damodaran's DDM; a first build grew the trailing dividend instead, a departure from his model
  that 五粮液 exposed (its 2025 dividend was 166% of a collapsed profit). A REIT's is the trailing year's. Since stage
  15 the dividend model's dividend is at most what free cash flow covered over the last 5 years ("Rating"); since
  stage 19 the DCF is the income type's main method when the dividends were outside 80-110% of FCFE ("Rating"). REIT: the dividend yield against its own 5-year average stands in for P/FFO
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
  capital, his Aracruz example): the 10-year average pre-tax return on operating capital (equity + debt − cash − the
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
- Benchmark: the premium of the stock's group in the market that prices it over the yield of the reporting currency,
  the currency the target grows in (by interest parity an HKD investor's return on a CNY reporter is its CNY return
  plus the yield gap): Tencent is compared at 1.61% + Hong Kong's China-based non-financials' 7.35% (Hong Kong's 8.45%
  until stage 18; Damodaran's published 5.01% until stage 15), Ping An H at 1.61% + 13.38%, not the HKD yield's.
- Not in the equity bridge: cross-holdings (their profit is in pretax profit, so in EBIT), employee options, a debt
  concept stage 9 doesn't read (SNOW's convertible notes).
- Reverse: the years 1-5 revenue growth that makes the DCF equal the price (fading as in the base case), and the cost
  of capital that does; a loss-maker's long-run margin; a financial's implied ROE at our cost of equity and implied cost of equity at next year's ROE; a
  dividend payer's 5-year dividend growth; since stage 15 the return the price implies under the main method ("Rating"). Base rates: of the companies in the same fifth by revenue in each start year
  of our annual tables (CN 2009-2025, US 2015-2026 in USD, HK 2015-2026), the share whose 5-year revenue growth reached
  the forecast's and the implied rate.
- Takeover, investigation and going-concern flags come from the results review's cache for names it has read (stage
  11 adds the research report's own review); a non-standard CN audit opinion from Eastmoney's opinion field.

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
  compared it with the stronger deepseek-v4-pro (Status).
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
  prove thin). US and HK segments: built 2026-11-13 (Status), first left to the business text the words quote.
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
  again. Code also drops a unit written after a key.
- Calls: business / industry / moat / management (with quality-screen's exemption C as a model word), bull and bear
  in parallel, then the thesis with the checked items (raw, with keys), code's drivers and the 90-day moves as keys;
  points and risks must not copy the bull and bear (a Sell's risks are mostly upside ones). Temperature 0.2, JSON out.
- Against the street (compare.street): what the street's target needs in our DCF (rating.reverse at the street's
  target discounted 12 months: the long-run margin, 5-year growth with its base rate, the cost of capital) and, for a
  financial, the long-run ROE; the floor; the adjusted (non-GAAP) basis for US non-REITs; the targets' 4-in-10 hit
  rate. valuation.json keeps them under street.implied. Against the screening (compare.screening): the agreement and
  the drivers named in the plan, each only when it applies.
- The PDF (render/research.html.j2, ~9-11 pages): page 1 the decision, conclusion, points, risks, the screening box and
  key data; the company with its revenue mix (segments, products, regions; operating profit by segment where filed) and the peers table; bull and bear and what the price assumes; ten years of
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
- Each research report is logged (date, price, target, rating, expected return); `track` adds a section: after 12
  months, each rating's return against the index fund, and how often the target was reached. The LLM part can't be
  backtested (it would know what happened next), so this forward record is the evidence, as for the screening.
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
| income-investment | dividends per share by year (CN undone for bonus shares), raises / holds / cuts, 5-year growth, profit and free-cash-flow payout, years uncovered, the yield against its own 5-year average; its sector measures (REIT FFO, bank capital) where free data has them; since stage 15 the dividend model's dividend is what free cash flow covers, and a recurring uncovered dividend blocks 买入 | dividend policy, quoted | 5, 7 |
| era-alpha | growth over the last quarters (CN, HK quarterly reporters) and years, growth with cash, the gross margin's direction, forward items (contract liabilities, inventory, construction in progress), P/E against its own mean + 3 standard deviations | its qualitative verification questions | 4 |
| thesis-tracker, thesis-drift | a later stage: re-check a report's "what would change our view" when new results come out | a real change of facts against a change of wording | follow-up |
| deep-company-series, wechat-article, dyp-ask, portfolio-review, private-company-research, bottleneck-hunter | not used: long articles, a persona Q&A, portfolio management (rule 4), unlisted companies, supply-chain bets | | |

The skills are synced from claude.ai, not files in this project: the table maps them from their descriptions, and each
is read in full in the stage that ports it (stage 9 the code parts, stage 11 the prompts), the table corrected if a
skill turns out different. The quality to expect is DeepSeek's on a fixed bundle, not Claude's on open research; stage
11's reports are where that is judged.

#### Limits the report states
- Years 1-2 lean on the street's consensus (no free source forecasts better); what the report adds is discipline:
  growth faded to base rates, a main method per type with cross-checks, an uncertainty-scaled rating against the
  market's implied return, the bear case, accounting checks,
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
- **The history run's portfolio numbers:** they fill the report's 预期 line. They don't decide whether the report ships.
  Where they and the published study a rule follows disagree (a Sell list that leads the fund, a family against its
  published direction), the gap is explained before the rule is kept or changed: the study reproduced as it was built,
  then one thing changed at a time (rule 12). Unexplained, it is said and the rule isn't called proven.
- **The fresh-eyes review** at the end of each stage (.claude/agents/stage-reviewer.md): catches what I missed, and
  spot-checks a few Buy, Hold and Sell names against their filings and news for common sense.
- **The live scorecard** (`track`, stage 8): the first report of each month starts a cohort per market (its 20 Buy, 10
  Hold and 10 Sell, equal amounts within each), held 12 months against the index fund with dividends and the 对照组合
  (the same sector places, every name that can be bought); month-end values kept as observed (data/cohort_marks.csv).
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
  - Stages 36-42 rebuild the valuation and are merged together after 42, so a half-rebuilt valuation never reaches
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
| 42 The held-out check | V9 | Opus 5.5, high | an independent last check before the new valuations go live | yes, with 36-41 |
| 43 Sell: explain the gap, then rebuild the rule | S1, S2, S3 | Opus 5.5, high | reproduces a study, then changes one thing at a time | no |
| 44 The US score | S4 | Opus 5.5, high | looks for a fault before any method change | no |
| 45 What to expect, on fair comparisons; the closing check | S3, S5 | Sonnet 5.5, high | specified figures, text and documents | yes, with 43-44 |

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
    them), never from a simpler rule.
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
    its measured error allows. The limit is a measured group, not a name.
    (b) **Forward multiples against the closest companies** in business, growth, margin and size, not the whole
    industry's median, with the number used. The same consensus used twice (PEG beside forward P/E) counts once.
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
    confidence. 不评级 when no method is usable or the range is too wide to say anything, with the reason. The checks
    that act today (quality, cash flow, audit, red flags) stay. How wide is too wide is set on the bench, before the spot
    checks are looked at, and published rating scales are read for it.
    (c) **The 12-month target** comes from the next 12 months' figures and what they support a year from now, never
    from today's price moved part of the way. It has a range too, and says what it assumes. When no target can be
    supported, none is given.
    (d) **The pages:** page 1 has the rating and confidence, the price with its date, the range as a chart, what the
    price needs, the three reasons that matter and the main risk, in plain words. Old numbers that contradict the new
    ones go. The text summary, the words' prompts, the fact keys, the checks and the comparison with the screening
    follow. The DeepSeek rule (rule 2) doesn't change.
    (e) Code, settings and tests that no longer do anything are removed (price convergence, the old bands, the solved
    rate). The stage 32 warnings stay until stage 42.
    Done when: this plan has the rules and their reasons; tests for agreement, disagreement, shared inputs, a missing
    method, a range too wide and a target from forward figures; the bench before and after; the research PDFs of NVDA,
    688795 and one bank, one cyclical, one HK company and one company without a rating rendered and read page by page;
    the closing steps; stage 42's card.

42. **The held-out check** (V9). A separate session that checks and doesn't change the method.
    (a) Run the bench once on the held-out companies and years, for the method before stage 36 and the new one, beside
    the simple measures. Report the bias, the spread, the error, the ranges' coverage and the link with later returns,
    with intervals, per market. Where the past can't test something, say so. Nothing is re-run after a change made
    because of these results.
    (b) Read about 20 held-out reports chosen by code and the spot checks (688795, NVIDIA, Novo Nordisk, Palantir,
    Snowflake, 君实生物, 牧原股份 and a bank) as a sceptical investor would: do the inputs, the forecasts, the range, the
    rating and the words make sense together? Check each report's price, dates and sources.
    (c) **What follows.** The report's line about how reliable valuations are is set from (a), and it says so if the
    result is weak. A coding fault that doesn't change the method may be fixed, with its effect stated. A method fault
    goes to a new stage before 43, written here with its evidence, its own model and effort, and a fresh held-out set;
    this stage then doesn't ask to merge. When nothing serious remains, the stage 32 warnings on research reports go.
    Done when: BACKTEST.md has the full held-out result, good or bad; every reading's findings have an outcome; the
    closing steps; the question to merge stages 36-42 (or the new stage's card); stage 43's card.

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

45. **What to expect, on fair comparisons; the closing check** (S3, S5).
    (a) **The 预期 lines,** for every market and rating: the list against the same companies equal-weighted (with the
    same sector places) first, then against the fund; the mean and the typical name; the broad group the names come
    from beside the list; the share of windows ahead; and an interval from resampled blocks, with the years covered.
    Words follow the evidence: an interval that includes zero is 还没有证明. The text says what the history lacks. No
    figure mixes two benchmarks.
    (b) **`track`** reports the same comparisons, so the live record can be read against the 预期 lines.
    (c) **The documents:** README.md and README.zh-CN.md, their sample pages, AGENTS.md, this plan and the reports' back
    pages match what the code does. The stage 32 line on the CN Sell list goes.
    (d) **The closing check:** a full daily build with Yahoo working and one with every Yahoo request blocked; a
    research report for a company of each type and market; the router messages of stage 34; the storage total; pytest.
    Nothing is sent without your yes. A short closing note lists every finding (D1-D9, V1-V9, S1-S5) as fixed, changed,
    explained without a fix, or still open, with where.
    Done when: tests for the 预期 figures and `track`; both PDFs read page by page; the closing note is in Status; the
    closing steps; the question to merge stages 43-45 and whether to re-rate that day. It is the last stage, so there
    is no next card.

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
  listings.csv.gz (~330 KB, weekly). SEC companyfacts and Damodaran's 22 MB company list are parsed in memory, never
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
    days, ~0.14 MB, daily top-up); fundamentals/us_trend (next year's US consensus now and 90 days ago, weekly),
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
  | US estimate trend; HK consensus and reporting currency (quoteSummary, weekly) | revisions; HK forward E/P and the reporting currency | yes | no second free source: Nasdaq's forecasts are EPS only and have no history, Eastmoney's 研报一致预期 has no HK rows (data/history/hk_consensus.csv.gz is our own weekly snapshot of Yahoo's table, fetch.snapshot). The weekly rows stay; a row older than `fetch.trend_max_days` (14) gives no revision (the middle, as any missing component), and the run says how many |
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
    RPT_F10_FINANCE_MAINFINADATA filtered by REPORT_DATE and the A-share types: KCFJCXSYJLR (year-to-date 扣非 net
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
  - Annual history (Phase 7): the same companyfacts files, forms 10-K, 20-F and 40-F, in us-gaap or ifrs-full: 20-F filers such as TSM and NVO report in ifrs-full (NVO has no ProfitLossAttributableToOwnersOfParent: ProfitLoss and Equity instead), ASML and BABA in us-gaap. One currency per company: the taxonomy and currency of the latest annual profit, then the one with the most years (TSM: TWD; its USD convenience figures cover the same years but appear only once each), so a filer that changed basis is read on its current one: Toyota and Sony moved to IFRS in fiscal 2021, Atlassian and Celestica to us-gaap 10-Ks, Diageo, Genmab and Rentokil from GBP/DKK to USD, YPF from ARS and Nebius from RUB (Yandex) to USD. The years before the current basis's first come from the other taxonomy in the same currency (Toyota's us-gaap years to 2020); years in another currency are left out. A year's filing date is its first report on any basis. Each fetch replaces the company's rows, so a dropped basis leaves none behind. companyfacts lacks some annual reports whose XBRL is filed (found 2026-11-14: 52 of the 792 names, mostly 20-F filers, TSMC's and Itau's 2025 among them, and Clorox's 10-K for fiscal 2026): when a company's latest annual year in it ended more than 485 days ago (a year and a 20-F's 4 months), the submissions list names the newest 10-K/20-F/40-F and its XBRL instance (`*_htm.xml`, read in memory, facts without dimensions) adds that year and its comparatives (sec.complete). Not read: Deutsche Bank tags its 2024-2025 group figures only under a legal-entity dimension (dei:LegalEntityAxis, besides the parent bank alone), which companyfacts leaves out too; its history ends in 2023. Companies SEC has no annual history for: Yahoo fundamentals-timeseries annual types (4-5 years).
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
