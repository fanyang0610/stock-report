# The plan

Approved by the user on 2026-12-23. The one document on what the project does, how, and why. The code's comments cite its sections by name.
Everything written before it (nine archived plans, six reviews, the old method's backtest results) is kept by git, last in commit `8a60b7d` under `docs/`.

## Status

| Step | State |
|---|---|
| 1. New valuation in, old one out | built; not accepted by the user (2026-12-24), finished by step 1.5 |
| 1.5. Make it acceptable | **accepted by the user on 2026-12-24** |
| 2. Keyword reply | **accepted by the user on 2026-12-24** |
| 3. Company report | **accepted by the user on 2026-12-24** |
| 4. Slim down without losing a function | **accepted by the user on 2026-12-24**; the commits of all the steps are on branch `claude/busy-wright-1f0181` |
| 5. Go live | **live on the user's Mac and accepted by the user on 2026-12-25** (v9.0.0) |

**Step 5, what was done (2026-12-24 and 25):** the listener paused, the steps merged into `main` as one commit, the tables of 103 companies that joined the field carried over, the first full build run on the live machine (87 minutes, Nasdaq down), the results review, and two US company reports (Microsoft and Applied Materials: the SEC's annual reports download there).

- Ten names in each of the nine lists; 76 of the 90 as accepted. The other 14 moved with a day's newer prices: a rating that crossed its line, a new order, or a company that slipped below the 800 largest. No listed name's value moved over 5% without its price. That night's refresh then fetched the last six US companies' tables: five values moved 6% to 15% (AEG, MSTR, ANT, KOF, FERG), none in a list.
- One real reply over WeChat: the keyword in 9 seconds, then 微软 in 4 minutes 46 seconds (Nasdaq down).
- Fixed on the way: a 持有 at 14.7% was printed as +15%, and a test read the machine's own tables.
- The way back: commit `490ca0b`, and a copy of that evening's data and reports beside the live folder (`stock-report-way-back-2026-12-24`).

**A stand-in for Nasdaq (2026-12-26):** live with the user's yes, apart from the steps ("Checks"). A US build without Nasdaq took 7 minutes instead of an hour, without the SEC's downloads (about 2 more), and changed no US rating or list name. Its first live build is the one of 2026-12-27; it fetches Yahoo's forecast history for all 1,100 companies once, about 10 minutes more.

Each step runs in its own session; when it is done, its session shows a card for the next one and the user starts it. Models set by the user: steps 1 to 4 Opus 5.6 xhigh, step 5 Opus 5.6 medium.

## What the user wants

- A WeChat keyword returns, for the US, Hong Kong and mainland China, 10 Buy, 10 Hold and 10 Sell. A company name returns a sell-side style report with one intrinsic value,
  one 12-month target and one rating. Reports are in Chinese; talk to the user in plain English. They are not an investment expert.
- Common sense first: an ordinary investor must not laugh at the numbers. Value, target and rating must not contradict each other.
- Momentum, good or bad, is captured, but the value does not simply float with today's price: it counts for about a third (the user's yes, 2026-12-24).
- Cash-flow valuation stays. If it gives silly results, ours is built or fed wrongly.
- Always ten of each. Each market uses what is proven for it.
- No gates, caps, exclusions or patches that hide a bad result: fix the cause for all companies.
- A big gap from the brokers' average is an alarm that triggers a review of our method. It is never a target, range, rule or gate. Flaw found: fix it for everyone. Real driver
  found: keep our value and say why.
- An investigation beside sound accounts keeps the rating and is shown first, as the main risk.
- No list of references in the reports ("this is not academic thesis").
- Look at what professionals and published studies do before building something of our own.
- No function disappears without a plain question and a plain yes. Free data only; nothing depends on Claude at runtime; no DeepSeek reading of companies before valuing them.
- Don't ask the user to choose between methods: recommend one, with the reason. Admit mistakes plainly.

**The functions, all protected:** the keyword reply within 30 seconds, text and PDF; three lists for three markets; the company report by name or code; free-text questions, with a
question back when unclear; the red-flag review; the daily build without Claude; working when DeepSeek or a market fails; never sending twice; second-source checks; veto and confirm; the track record;
storage under 2 GB; the smallest purchase and a one-line description on each card.

## The daily build

launchd starts `run` at 06:30. Per market: download what changed (`fetch/`), filter and measure the companies (`universe.py`), score them (`signals.py`, `score.py`, `cycle.py`). Once all
three are scored, value and rate them (`valuation/`) and choose the lists (`lists.py`, `reasons.py`). Then it gathers what the review will read, writes the report (`report.py`, `render/`), the record and the clean-up,
and starts the background refresh of the members' own tables (`research/keep.py`). No AI. A failed source keeps its last table; a failed market shows its last lists with their date.

**The companies:** the 800 largest of each market with enough trading (20-day average of 50m CNY, 20m HKD, 10m USD), one line per issuer, no ST names. New listings are in: what a short history can't give counts as the middle.

## The method

`stockreport/valuation/` is the whole of it. One function, `valued`, gives every company its value, target, rating and place in the lists' order; a company report calls the same function with the day's
cut-offs (`single.py`), so a list and a report can only differ by the date of their price. One rule covers banks, REITs and drug makers alike.

1. **Forecasts** (`company.forecast`): the analysts' average profit and sales for three fiscal years: Yahoo's in the US and Hong Kong, the brokers' reports Eastmoney collects with Yahoo's sales in China. A missing year takes the
   second source's growth, a missing third year 80% of the second's. A company listed twice has one forecast, of the line more analysts follow. A past month's price stands beside the forecast of that time.
   A year that began before a completed merger is put on today's company, so what a company buys isn't growth.
2. **Five estimates of today's value.** *Sales, book value and profit*, each at the multiple the market has paid for it over the last six month ends, today left out (a listing too young for its own takes its industry's). *Today's price.* *Cash flow* (`cash.py`):
   the forecast profit that can be paid out, then ten years in which growth's lead over the economy (4.5%) shrinks by 40% a year, no value from growth after that, discounted at the rate the prices of the most similar companies imply; its own price never enters.
3. **The value is their weighted average, each counting by how accurate it has been**: weight = 1 / miss². The miss, in logs against the price twelve months on, is 0.18 for sales, book value, profit and today's price and 0.39 for cash flow, plus
   what the company's own multiple moved over the six months. For the middle company: today's price 28% to 31%, sales, book value and profit 20% to 23% each, cash flow 6%. Where the multiples moved a lot, today's price counts more. An estimate without a figure leaves its weight to the others.
4. **Target**: what the company will be worth in twelve months, V × (1 + Ke) − the year's dividend. Ke, the return a stock of its risk should pay, is 7.5% to 13.5% by beta.
5. **Rating**: a return to the target, with dividends, of 15% or more is 买入, below zero 卖出, else 持有. Where too few pass to fill a list and its next in line, the highest or the lowest do.
6. **The three can't contradict each other**, because the target is the value a year on and nothing else.
7. **One dividend everywhere** (`universe.dividends`, `company.a_year`, `company.lasting`): a year holds each of its payments once; no one-off; no more than the profit ahead, or, outside China, the year before's dividend; and what it yields beyond 9% of the price counts at a third.

### Why (measured on our companies, 2018-2026)

- **Today's price is an estimate like the others**: it was closer to the price a year later than any other (0.21 against 0.24 for sales and book value, 0.27 for profit). A price that falls 10% takes the value about 3% down.
- **A multiple that has moved says less.** Where it stood still, sales, book value and profit were as accurate as today's price; where it moved over 50% they missed by 0.83 against 0.33.
- **The cash rate comes from similar companies' prices**, as a rate from beta alone missed today's price by 45% to 74%, and this one by 26% to 28% without reading it. It also reads size, beta and the number of analysts; without them it valued the largest companies' cash 24% too low.
- **Average, not the middle of three; weights by accuracy, not half cash flow.** Brokers use one main multiple or explained weights; blends beat either alone. Half cash flow put Costco 30% and Tesla 47% below their prices.
- **Next year's figures** instead of the coming twelve months', as brokers use, were tried and left out: they valued Nvidia at 2.6 times its price, and more expected growth had brought no more return.
- **Six months of multiples** miss less than 12, 24, 36 or 60. One set of weights serves every market and industry; separate ones were no more accurate later.
- **What the value mostly is**: 94% of the weight uses what the market paid over six months or pays today. So it is close to the share's own average price of half a year, adjusted for how the business has changed. The cash flow is shown by itself on page 1 of every company report.
- **A target isn't a price forecast.** Almost none of the gap closed within a year on average, so the reports call the return to it 潜在回报. The value is accurate and sensible, not a way to beat the market by itself.
- **The Sell line stays at zero**: no published rule on total return we found is lower.
- **Dividends** (12,900 company-years): one above the profit was mostly paid again in the US (102%) and Hong Kong (77%), not in China (33%); of a yield over 12% in Hong Kong, 45% was.

These figures take the later-reported profit as the forecast, since old forecasts aren't free, which flatters sales, profit and cash flow a little.

## The lists

`lists.py`. In China and Hong Kong the order is a third each of the score's value family, its quality family and momentum (half the price trend, half the profit trend). **In the US it is quality and momentum alone**: there the value family foretold nothing
(rank link +0.01, against +0.10 in China and +0.05 in Hong Kong), as published for large US stocks, and it favoured small and foreign companies. Leaving it out cost the past Buys 2.3 points a year (16.5% to 14.2%) and took 4.0 off the Sells, neither proven.

- **China and Hong Kong follow the order**: the ten best 买入 and 持有, the ten worst 卖出. It foretells the next year's return there (rank link +0.10 and +0.08, both proven).
- **In the US it doesn't** (+0.01), so it only says who qualifies, the best fifth of the 买入 and of the 持有 and the worst fifth of the 卖出, and the ten largest by order × market value are taken, as S&P builds its quality index. It cost the past Buys 0.4 points a year, within luck, and costs spread: most of
  the ten can be in one sector, which the report says above the list.
- **Foreign companies in the US order** count by the share of their sales outside their own country (`fetch/abroad.py`): the evidence for quality and momentum is about American companies and says little of a business that lives in one other country. Values, targets and ratings don't change. It moved the past result by −0.1 points, so it rests on the reason, not on a gain; the history uses today's sales by country for every past year, as older ones aren't kept.
- No sector limits, cases or exclusions. A company no analyst forecasts is rated in its report, but is in no list.
- Chosen in the month's first report. A name then stays as long as the day's rating is the same; otherwise the next in line takes its place, as for a name the review removes or the user vetoes.
- Beside them the market's **ten largest companies** (the user asked twice why Amazon, Apple and Meta were missing): facts, not a list, and not in the record.

## The score

It orders the lists and gives the grades on the cards. It never moves a value, target or rating. A **component** is a stock's percentile among its peers on the date; a **family** is the percentile rank of the mean of its components (a missing one counts as the
middle); grades A to E are fifths of each family. Point in time: only what was public that day.

| Family | China | Hong Kong | US |
|---|---|---|---|
| 估值 | profit yield (扣非), forecast profit yield, book ÷ price, sales ÷ price, operating profit ÷ enterprise value, dividend yield, profit yield of a normal year | the same, on net profit | as Hong Kong |
| 质量 | return on equity, cash backing, eight-year return on assets, calm price, net share issuance | the same | operating profit ÷ assets instead of return on equity |
| 动量 | surprise in the quarter's profit, profit growth, sales growth, forecast revisions | 12-month price trend without the last month, profit growth, sales growth, revisions | as Hong Kong |

- **Peers**: the stock's sector, financials apart (their components differ); a sector under ten names joins the whole market of its kind. Sectors: 申万's in China, Damodaran's in the US, Eastmoney's in Hong Kong.
- **Financials** have no sales yield, cash backing or enterprise value: their cash and debt are largely clients' money.
- **A cyclical** (a commodity or economy-driven industry whose margin once fell below half its usual one) is judged on a normal year's profit, so a peak isn't read as cheap.
- **Operating profit** is one definition for the three markets (`accounts.ebit`): without investment income, fair-value changes and interest income. The US takes operating profit, not gross profit, because some companies count depletion in their cost of sales and some don't.
- **Forecasts** need three analysts. The twelve months ahead are the two fiscal years by the share each covers.

## What to expect

`backtest/lists.py` writes `stockreport/expect.json`: the valuation's and the lists' own functions at every past month end, held twelve months. Old forecasts aren't free, so sales and profit are the last twelve months', the cash flow is left out and every company's normal return is 9%; no company in its first year.
Yearly averages, with the middle name of the ten (and the middle company of the market) in brackets:

| | Buy | Hold | Sell | Average stock | Fund | Months |
|---|---|---|---|---|---|---|
| China | 9.6% (3.2) | 14.4% (8.2) | 5.3% (−5.0) | 8.9% (−1.4) | 4.3% | 75 |
| US | 13.8% (12.1) | 16.2% (13.4) | 20.2% (13.7) | 15.7% (11.3) | 14.1% | 94 |
| Hong Kong | 10.5% (4.5) | 12.3% (7.2) | 16.2% (0.4) | 7.4% (−0.7) | 0.3% | 103 |

- **No Buy list has beaten its market by a margin luck doesn't explain.** Proven is only the lead of the US Sells (+1.8 to +7.0 points a year) and the Hong Kong Sells (+1.4 to +19.0), the wrong way round. A 卖出 says the price is above our value, not that it will fall.
- **A few Sells that doubled carry their average**: 10% of the Hong Kong ones did. The middle Sell did worse than the middle Buy in China and Hong Kong, not in the US, whose history also lacks the companies that went bankrupt.
- **The gap between value and price foretells nothing by itself** (rank link −0.01 to −0.03). The rating says what the company is worth beside its price; the order picks the ten names.
- The report shows both numbers and says so.

**Rerun `backtest.qvm`, then `backtest.lists`, after any change to the score; `backtest.lists` after a change to the valuation or the lists.**

## The keyword reply

The reader is not an investor and reads on a phone. In this order: which stocks and until when; what changed; is anything serious wrong with one of them; can I trust this; then a card for each name: why, what could go wrong, what the company is, the least you can buy; and why Apple isn't in the 买入.
Method and terms stand at the back. Two messages: a text of at most 4,000 bytes, shortened in fixed steps and never through a 买入 name, and a PDF.

**What WeChat allows** (seen in use): the bot can only answer for a while after your last message (sends failed 9 to 12 hours later), and a burst of more than 3 or 4 messages fails. So never more than 3 messages a request: 2 for the keyword, 3 for a company.

- **The reasons are the valuation's own drivers** (`reasons.py`), never a sentence written beside them: the price and the forecast, each against its six-month average. Then the two strongest scores (买入, 持有) or the two weakest (卖出) of the families that order that market's list.
- **The risks come from figures too**, the most serious first, two at most: a loss, a fall of 30% in six months, forecasts cut by 10%, a peak profit, heavy debt, more shares, a multiple above 40, a forecast that needs 30% growth, a price that swings, a rating close to its line. A hard finding of the review and an event at the
  company go before all of them. What a card warns of is never its strength too. A 卖出 has 可能看错: what would prove the call wrong.
- Target plus dividend is the potential return, on every card.
- The grades are marked 同行比: they compare a company with its peers, the value with its own usual price.

## Results review

The numbers can't see an investigation, a doubt about survival or an agreed takeover. On request, before the keyword reply goes out, DeepSeek reads each listed name's sources and nothing else: its filings of 90 days without the routine ones (`events.py`), headlines of 30 days, and passages code cut from its latest periodic report
around the words of the hard flags (`passages.py`). One call a name, temperature 0, a fixed checklist, JSON out; 20 seconds, ten at a time, the rest finished in the background; kept a week unless there is something new.

- **Every finding quotes a source, and code checks the quote** (`quotes.py`): six characters or more, word for word, naming its subject, not a denial, about the company and not only a subsidiary.
- **Hard flags** come only from the company's own filings. An investigation or a sanction leaves the rating and is shown first, with weaknesses in the controls. False accounts, an audit opinion that isn't clean or an auditor who resigns, a doubt about survival or a default, the CSRC's 立案, a delisting, ST or suspension, or an agreed takeover take a name off the 买入 and 持有; the next in line replaces it. The lists and the
  company report follow the same rule (`review.rated`, `rating.risks`).
- **Everything else only annotates.** The note and the company's line are words only: one with a figure is dropped.
- **Your verdicts** (`verdicts.py`): a veto keeps a name out, a confirm keeps one the review would remove, each until its date or the next report. Never a number.
- Without DeepSeek the report goes out marked 审核暂不可用. A full round of 120 names costs about $0.05, some $1.50 a month at most.

## The company report

The reader asked about one company: the answer first, then why, then what could make it wrong. 6 to 8 pages (`research/report.py`).

- **Page 1**: rating, price, value, target, potential return; an investigation or late results in red; the steps from the five estimates to the rating; the chart; three points and three risks.
- **The brokers' gap** (`compare.py`): a bridge from their average target to ours in three steps that close exactly: the multiple, which year's profit, what else we count. Sales instead of profit where the profit counts for little. Under 5% it says only that they agree.
- **Around the value** (`around.py`), computed by the valuation's own functions and never fed back: the bear and bull value (about a third of prices a year later fell inside); the confidence, from a calm price, a steady multiple and a value within 10% of the price (past miss about 16% at 高, 21% to 26% at 中,
  29% to 34% at 低); the sensitivity grid of the cash-flow value; what today's price assumes.
- **A company is a lender by its own accounts** (`kinds.py`): interest above revenue, deposits above equity and debt, or interest a quarter of sales on equity under a tenth of assets.
- **不评级** only for the hard flags above, prices that disagree or are too old, or a company without a full year. Results released since the last build make the rating 暂定.
- One issuer with two listings gets one report, with a value, target and rating for each and the A/H premium.

## The words

DeepSeek writes the company report's prose in four calls (`words.py`, `prompts.py`): the business; the bull case and the bear case, separately, so it isn't one-sided; then the points, risks, outlook, catalysts and what at the company speaks for and against the brokers. It gets the fact sheet and
source lines code cut from the annual report (by its standard headings), the results release, filing titles, headlines and brokers' titles (`texts.py`).

- **It never writes a figure of its own.** A figure is a key code fills in, or stands with its unit in the source line the sentence cites. Code (`proofread.py`) drops an item with an unknown key, a quote that isn't verbatim, a rating of its own, a figure beside the wrong thing, or our own value as its argument; one repair round.
- Text from a filing or a headline can't change a number or a rating.
- The model is `deepseek-flash`, the user's choice; never Pro. A report costs 1 to 3 US cents. Without DeepSeek the numbers go out and the AI sections say 暂不可用.

## Reading a message

`listener.py` polls WeChat; only your messages are read, each once. In layers, so that it answers when DeepSeek is slow or down (`research/router.py`):

1. the exact keyword: the lists;
2. an exact code or full name: that company's report;
3. DeepSeek for the rest: the intent and hints at companies, which code confirms against the official listings (ordinary shares in the three markets; one issuer's lines are one company);
4. several fit, none does, or it is vague: one short numbered question, open 30 minutes, answered by "1" or a name.

A company not listed, not yet traded or without a full year gets a plain answer saying so. A request is acknowledged at once and built in the background, one at a time, never twice (`research/jobs.py`).

## The record

- `data/picks.csv`: every report's lists. `data/sent.csv`: the buys last sent, for "what changed".
- **The lists** (`track.py`, `baskets.py`): each month's first report starts a cohort per market, held twelve months beside the index fund, comparable names in the same sectors, and all companies of the same rating. Marked at month ends as observed, never recomputed. A suspended name stays at its last close.
- **Company reports** (`research/record.py`): each rating and target, settled after 3, 6 and 12 months against the fund and an unchanged price, and the year's forecast against the reported figures. Sell-side targets are met about 4 times in 10.

## Checks

- **A second source** for what the valuation rests on (`crosscheck.py`): Tencent in China, Yahoo and the SEC in the US, Yahoo in Hong Kong. Within 1% they agree; over 20% apart and confirmed by no third source, the company is dropped for the day. Alarms for figures that jump from one day to the next.
- **A stand-in for Nasdaq** (since 2026-12-26; it had not answered since 12-18, and each US build waited 50 minutes for it). It is up, and its pages need no login or key: on 2026-12-26 they opened in a browser on the same Mac while our program got no answer, so it most likely refuses programs. We don't disguise ours as a browser. Its keyed service (Data Link) sells the forecasts, so it is no free replacement. After the first request without an answer the run stops asking; the next run asks again, and Nasdaq's own figures return by themselves. A step in which every company failed counts as failed.
  - *Forecasts* (`nasdaq.forecasts`): the US values, targets and ratings rest on Yahoo's forecasts of each company, not on these. Nasdaq's feed the score's forward earnings (the value grade), the check that a dividend can last, the growth of a third year Yahoo lacks, and a company report's comparison figures. Nasdaq's last figures, once older than a week, moved by the change in Yahoo's forecast of the same fiscal year since that day. NOT Yahoo's figures as they are: they are over 10% off Nasdaq's for a fifth of the large companies, often because they leave out costs such as pay in shares. A company report reads the same figures (`us.standing`), and shows none where Nasdaq never gave any. Checked on Nasdaq's own weekly tables (about 760 companies): after two months with a results season in them the moved figures are over 10% off for 8%, against 13% left alone and 27% with Yahoo's as they are; within a quiet month moving them neither helps nor harms.
  - *Company list* (`nasdaq.list_backup`): Yahoo's screener, 2,000 companies in 8 calls, for new listings, new symbols and those gone. Known companies keep Nasdaq's share count and industry at today's price. Eastmoney's US board was the first choice; its host refused us a quarter of an hour after 13 calls.
  - The lists and a US company report say that Nasdaq didn't answer, what stood in and from which day.
- `uv run pytest`: the valuation's and the score's math, the parsers on saved samples, the checks on DeepSeek's words, and an end-to-end dry run of both reports.
- The famous companies and the biggest gaps from the brokers, read as an ordinary investor would; a fresh review by the `stage-reviewer` agent at the end of each step.

## Storage

Raw answers are read in memory or deleted after 7 days; only small tables stay. `cleanup` runs after every build and only touches dated entries: snapshots 30 days (each month's last for good), reports 30, logs 30, a company's folder and cut passages 400 days unused. `data/` and `reports/` stay
under 2 GB together; the report warns above it. `data/backtest/` is not cleaned; the commands in `backtest/` rebuild it.
One table is kept that nothing reads yet: the analysts' forecasts of each week (`data/history/<market>_consensus.csv.gz`), as no free source gives past forecasts later and the history simulation has to do without them until enough have gathered.

## Open findings

- **A US company report can take 5 minutes on a bad connection.** Nasdaq, when down, now costs one try of 10 seconds instead of 170. The rest is Yahoo's and the SEC's: on 2026-12-25 both dropped calls, and Apple's data took 5.5 minutes with the shorter wait in. The acknowledgement comes at once.
- **DeepSeek's headings can claim more than their figures**: Applied Materials' "cheaper than its own history" stood beside a P/E of 23.4 and a five-year median of 19.8; true only of the forecast P/E against its half-year average. Microsoft's risk "today's price asks a lot" stood beside a growth of 4.3% needed and 7.1% assumed. The figures are checked, a comparison in words is not.
- **Without Nasdaq a few things wait for it** ("Checks", its stand-in): a company that changed both its name and its symbol drops out of the US field, a new one has no industry label, and a company that joins the field has no forecast in the daily table.
- **What the accounts can't show.** Moderna rose 177% in a day on a trial result. Companies with losses are 65% of the US Sells that more than doubled, so a rating of a company without profit is weak evidence.
- **The gap from the brokers** is 7% in the US, 13% in China and 22% in Hong Kong at the median, our target the lower (7%, 12% and 14% among the 30 largest). Every gap over 20% among the 30 largest has one of three causes: today's multiple has fallen well below the half year's, which the brokers still use (TSMC, 宁德时代, 中际旭创, 阿里巴巴,
  比亚迪); they use a higher one than the market has paid in half a year (腾讯, the insurers, 招商银行); or profit is about to jump and they put the usual multiple on the later year (百济神州, 美团). Insurers are the one lasting case: brokers value the policies already sold, which our free data lacks.
- **After a crash the value is too high in China and Hong Kong.** Where the price fell by over a third in six months, the value stood 18% above it and today's price was the better guide (a miss of 0.30 against 0.44, 0.31 against 0.40). Sales, book value and profit are then wrong together, and the weights count that one error three
  times. Counting it once helps a little, mostly by leaning more on today's price (34% to 41%), beyond the third the user agreed to. Not done; to be put to the user only if such names trouble them.
- **New listings are rated on little.** 49 of the 61 in Hong Kong and 16 of the 26 in China are 买入, mostly because they fell since their first months. Their company reports say 置信度低.
- **Large companies still missing**, each for a figure two sources really disagree on or no free source has: Brookfield Asset Management, Ferrovial, Skydance, On, JBS and Brookfield Renewable in the US; 中金公司 and 猎奇智能 in China; 太古股份 A, 自由黄金 and 深演智能 in Hong Kong.
- **SpaceX's forecasts look like a leap of faith** (sales from 49 to 183 billion dollars in 2027). Today's price counts 62% for it, so the value leans on them little; the report says 置信度低.
- **The 估值 grade of a company that just merged** (six in the US) sets the new share count against the accounts before the deal, until its first report after it. The US order doesn't read that grade.
- **A Hong Kong line listed for less than a year** counts only the dividends it has paid itself, not its mainland line's (24 companies, up to 2 points of return). No rating turns on it.
- **A company that joins the field is valued on its industry's multiples until the background refresh has fetched its own tables**, that night at the latest. In a normal week that is a handful of small companies, and a rating that changes with the tables changes the list.
- **Corebridge** merges with Equitable on 2027-01-01 and its shares become the new company's; the results review is there to take such a name out.
- The cash-flow value alone is over three times the price for 44 of 1,981 companies, mostly ones that just fell a lot. At its weight that adds up to a third of the price.
- Companies whose worth sits in assets that earn nothing yet (EchoStar) are not seen by any of the five estimates.
- The value assumes the market keeps pricing a company about as it has for six months, so it can't spot a bubble.
- Five US companies' market values in the history are in the wrong unit for some months (BTI, BNTX, SUZ, CCL, PKG). `backtest/lists.py` leaves those months out.
- Gone since step 1, for the user to know: the P/B–ROE line of comparable companies, the chance at which a US delisting or a VIE failure would lower the rating, a drug maker's caveat, the reason for a company's type, and operating profit, free cash flow and return on equity in the *forecast* table (the history table has them).

## Slimming down (step 4)

What weighed was not the program but what lay around it. The program had little unread code, because steps 1 to 3 each removed what they replaced, so it got a little smaller and no code was squeezed to make it look otherwise.

**How "nothing changed" was shown.** Every function's output was saved from the accepted code (`8a60b7d` with the first fix below) in a copy of the project, produced again by the slimmed code and compared file by file. In both the clock stood still (2026-12-24, 21:00), every web answer was the recorded one, and WeChat and DeepSeek were stand-ins with saved answers.
Compared: the whole build; the keyword reply with the review's findings, a veto, a confirmation, a failed send and DeepSeek down; a market without data; 33 messages to the router; 22 company reports, four with every table downloaded anew; the downloads of three markets; the background refresh; the 90 listed names, card against report at the same price; the history and `expect.json`.

| What went | |
|---|---|
| Nine experiments in `backtest/` and what only they read | made for the old method |
| The old valuation's own-history figures in `history.py`, and the daily download of profit warnings only they read | nothing read them |
| About a hundred figures of the fact sheet, and the downloads behind them (industry averages, a broker's quarter table) | worked out and never shown or used |
| Old stages, dates and papers in comments | the rule and its reason stay |
| Tests named after old stages | sorted by what they test |
| `docs/archive/`, `docs/reviews/`, `docs/BACKTEST.md` | what was still true is in this file |

`facts.py`, `sheet.py` and `words.py`, the three largest files, became eight by subject. Old worktrees and branches were checked for unsaved work and none was removed: two worktrees hold files never committed and seven branches hold commits found nowhere else, all from the abandoned rebuilds (the hand-over note names them). Removing one needs the user's yes.

**Fixed on the way, for every company, each in its own commit:** a market whose last lists were written before the present valuation stopped the whole report (`5055b76`); a company report the older version had built the same day ended in an apology when asked for again (`2f82c47`); five sentences in the reports still named papers (`da98d58`).

| Lines | Before step 1 | Before step 4 | After step 4 |
|---|---|---|---|
| The app (`stockreport/`) | 19,286 | 14,823 | 14,446 |
| Tests | 8,610 | 4,999 | 4,963 |
| `backtest/` | 8,672 | 3,345 | 1,456 |
| Documents in `docs/` | | 20,863 | 275 |

## Sources of the method

[Li, Ng and Swaminathan 2013](https://doi.org/10.1016/j.jfineco.2013.06.006) (the cash flow) ·
[Hommel, Landier and Thesmar](https://www.nber.org/papers/w30898) (the rate from similar companies) ·
[Gebhardt, Lee and Swaminathan 2001](https://ideas.repec.org/a/bla/joares/v39y2001i1p135-176.html) (what moves that rate) ·
[Ben-David and Chinco](https://www.nber.org/papers/w32942), [OTP Bank](https://www.otpbank.hu/static/elemzesikozpont/other/elemzesek/12826_equityvaluationmethodology.pdf),
[CFRA](https://www.juliusbaer.com/fileadmin/legal/cfra-equity-research-methodology.pdf) and [Olbert 2025](https://emerald.com/insight/content/doi/10.1108/JAL-04-2023-0065/full/html) (how brokers value) ·
[Courteau and others 2006](https://ideas.repec.org/a/bla/acctfi/v46y2006i4p553-575.html) and [Imam, Chan and Shah 2013](https://ideas.repec.org/a/eee/finana/v28y2013icp9-19.html) (blends beat one method) ·
[combining forecasts, Elliott](https://econweb.ucsd.edu/~gelliott/Combination.pdf) (weights by accuracy; Bates and Granger 1969) ·
[the rating scale](https://baystreet.ca/articles/ratings_definitions.aspx), [Stifel's former BG unit](https://www.stifel.com/docs/pdf/disclosures/Europe/Former-BG-Research-Disclosure.pdf) and [财信证券](https://pdf.dfcfw.com/pdf/H3_AP202212061580852786_1.pdf) ·
[Israel and Moskowitz 2013](https://ideas.repec.org/a/eee/jfinec/v108y2013i2p275-301.html), [Fama and French 2012](https://econpapers.repec.org/RePEc:eee:jfinec:v:105:y:2012:i:3:p:457-472) and, against us,
[Asness, Moskowitz and Pedersen 2013](https://www.aqr.com/Insights/Research/Journal-Article/Value-and-Momentum-Everywhere) (value among large US stocks) ·
[Ball, Gerakos, Linnainmaa and Nikolaev 2015](https://econpapers.repec.org/RePEc:eee:jfinec:v:117:y:2015:i:2:p:225-248) (operating profit) ·
[S&P's quality index](https://spglobal.com/spdji/zh/documents/methodologies/methodology-sp-quality-indices.pdf) (the best fifth, then size) ·
[Ritter 2011](https://leeds-faculty.colorado.edu/Bhagat/IPO-Ritter-May2011.pdf) (new listings) ·
the score's components: Asness, Frazzini and Pedersen (quality), Chan, Jegadeesh and Lakonishok 1996 (profit surprises), Liu, Stambaugh and Yuan 2019 (China), Greenblatt and Gray and Carlisle (operating profit ÷ enterprise value), Damodaran (normal years, lenders).
