# The plan

Approved by the user on 2026-12-23; its valuation and lists replaced by the plan the user approved on 2026-12-26, its profit forecast by the one accepted on 2026-12-31. The one document on what the project does, how, and why. The code's comments cite its sections by name.
Everything written before it (nine archived plans, six reviews, the old method's backtest results) is kept by git, last in commit `8a60b7d` under `docs/`.

## Status

**Live since 2026-12-31: v11.0.0, a more careful profit forecast.** The user took the values ("Yes, take them") and then the release ("Yes, all of it"). Way back: v10.0.1, commit `08ee372`. The value now counts on half of the growth analysts forecast instead of all of it, on a little less after a boom, and in China and Hong Kong on what brokers said in the last 90 days ("The method", 2). It came in three steps:

| Step | State |
|---|---|
| 1. Analysts' numbers with a date and a name | done. The dated forecasts are in; **brokers' price targets are left out, by the user's decision** ("Leave them out"): they turned out to be today's price under another name |
| 2. One rule for companies after a boom or a crash, and every company's value | done: the user took the values. It does not mend 中际旭创 or Micron ("Open findings") |
| 3. Into the app, and live | **live since 2026-12-31**: the app gives every company the accepted value and rating; the reports, cards and the past record follow it |

**Before it, from 2026-12-28: v10.0.1.** The user accepted it the same night on two real WeChat replies, the nine lists (4 seconds) and Nvidia's report (27 seconds, under 1 US cent). The plan of 2026-12-26 replaced the valuation and the lists of v9.0.0, whose upsides of 15% to 58% the user couldn't believe:

| Step | State |
|---|---|
| 1. The new valuation and the nine lists | **live, by the user's decision of 2026-12-27**: ideas and a second opinion on a company, not a way to beat an index fund, which no list of stocks can promise ("What to expect"). Its known weakness, in the user's words: today's price is up to 97% of a company's value, which "almost tells me that valuation is useless" |
| 1b. A stand-in for Nasdaq, silent since 2026-12-18 ("Checks") | **live since 2026-12-26** (v9.1.1) |
| 1c. A valuation method for each kind of business, with no share of the company's own price | **stopped by the user on 2026-12-27** ("that step 1c did nothing"); nothing of it is merged. Not to be reopened unless the user asks |
| 2. The company report for the new method, and both reports in a sell-side analyst's register | **live; the writing accepted by the user on 2026-12-27** |
| 3. Go live | **done and accepted on 2026-12-28** |

**The first live build** (2026-12-28, 24 minutes without Nasdaq) chose all nine lists anew: 87 of the 90 names were those tested on 2026-12-26, no name's rating disagreed with its target, and six company reports gave their list row's value (two Hong Kong ones within 0.2%). The review removed no name. The names stand until January's first report.

**What the go-live itself found and fixed**, for every company: checks on DeepSeek's words that took 不确定性 for 确定性 and 反垄断 for 垄断; a finding that outlived the report it came from; and a card that named an investigation but not the controls the company itself calls ineffective (Nvidia's 10-Q of 2026-12-09), which its own report did name.

**The way back** from the new forecast: commit `08ee372` (v10.0.1); from v10: commit `f0bb661` (v9.1.1). Each step ran in its own session. The plan of 2026-12-23 before this one, with its method, is in git (commit `ca512cb`, this file).

## What the user wants

- A WeChat keyword returns, for the US, Hong Kong and mainland China, 10 Buy, 10 Hold and 10 Sell. A company name returns a sell-side style report with one intrinsic value,
  one 12-month target and one rating. Reports are in Chinese; talk to the user in plain English. They are not an investment expert.
- Common sense first: an ordinary investor must not laugh at the numbers, and must be able to believe the returns. Value, target and rating must not contradict each other.
- Momentum, good or bad, is captured, but the value does not simply float with today's price: it counts for about a third (the user's yes, 2026-12-24).
- Cash-flow valuation stays. If it gives silly results, ours is built or fed wrongly.
- Always ten of each. Each market uses what is proven for it.
- What the lists are for: ideas, and a second opinion on a company; not a way to beat an index fund (the user's yes, 2026-12-26). Say a weak point together with what it means for them and what is done about it: a bare list of weak points scared them.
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
and starts the background refresh of the members' own tables (`research/keep.py`): weekly, at once when a report was filed, and for the forecasts also the day after a results day and again on the fourth, when the analysts have answered (Lennar's stood five days as before its results). China's sources give no results day, so there it is the filing and the week. The same refresh asks for each broker's dated forecasts (`research/opinions.py`), one page a company: some 190 a night at two seconds each, none of it from Yahoo. No AI. A failed source keeps its last table; a failed market shows its last lists with their date.

**The companies:** the 800 largest of each market with enough trading (20-day average of 50m CNY, 20m HKD, 10m USD) and a trade on the last day (a volume, or a close that moved: Yahoo gave 腾讯 a volume of 0 on the half day of 2026-12-24, and the largest company of the market was missing for two days), one line per issuer, no ST names. New listings are in: what a short history can't give counts as the middle.

## The method

`stockreport/valuation/` is the whole of it. One function, `valued`, gives every company its value, target and rating; a company report calls the same function with the day's
cut-offs (`single.py`), so a list and a report can only differ by the date of their price. One rule covers banks, REITs and drug makers alike.

1. **What analysts forecast**: profit and sales for three fiscal years. In China and Hong Kong (`dated.py`) the middle one of the brokers' forecasts, each broker's latest of the last 90 days, or of 180 where there is none; none older, and one broker is enough. Named and dated ones come from
   10jqka's page (China; Eastmoney's reports where it names nobody) and Eastmoney's table (Hong Kong). In the US (`company.forecast`) it is Yahoo's average: no free source names the brokers. Yahoo's average also stands in for a Hong Kong company no broker wrote on in 180 days. One listed in China alone then has no forecast: the average there is the same reports with the old ones in it. A page that can't be read is an error, never "no brokers": the kept table stands, the report's data note says so once the middle company's is over 10 days old, and after 30 days the average stands in.
   A missing third year takes 80% of the second's growth. A company listed twice has one forecast, of the line more brokers write on. A past month's price stands beside the profit forecast of that time; older sales forecasts aren't free, so its sales forecast is today's.
   A year that began before a completed merger is put on today's company, so what a company buys isn't growth.
2. **What the value counts on** (`valuation.ours`, one rule for every company): the last twelve months' profit up to today, the months not yet reported at the analysts' forecast (at the end of December a Chinese company's whole last quarter: 中际旭创's 34.2bn yuan, of which 25.9bn was earned in the twelve months to September), plus **half of the growth analysts forecast**; a fall they forecast counts in full. After a boom, less a part: an eighth of the profit one year on and a quarter two years on at a full boom (profit three times and sales twice as large as two years before),
   in proportion below, nothing up to the large company's ordinary two years (1.4 and 1.2 times). Sales the same, without the boom. The last twelve months are read on the forecasters' own basis where they give their last four quarters, so a one-off loss is no start. The same rule is applied at each of the last six month ends, with what was known then.
3. **The usual multiple.** Sales, book value and profit, each at the average multiple the market paid for it over the last six month ends (a listing too young for its own takes its industry's; a company expected to lose money in those months has none of its profit), averaged into **one** estimate, less what the multiples of its industry
   have done since: when a whole industry falls, its companies aren't cheap for it. The industry's middle move counts n/(n+5), the whole market's the rest.
4. **Cash flow** (`cash.py`): two years of that forecast, then growth's lead over the economy (4.5%) shrinks by 40% a year to year ten. A company far more, or less, profitable than usual (its own five years and its industry's middle) comes a fifth of the way back each year, and half of that reaches the profit.
   Each year keeps the profit its growth needs, and what is kept makes the next year larger. Growth after year ten adds nothing. The discount rate is the one today's prices of the most similar companies imply; its own price never enters.
5. **Today's price** is the third estimate.
6. **The strength of the business** moves the first two by up to 15% either way: the company's place in its market by quality and momentum together. That is where good or bad momentum enters the value.
7. **The value is their weighted average.** At the middle company the three count about a third each (the usual multiple 31% to 35%, cash flow 31% to 35%, today's price 31% in the US, 38% in China, 42% in Hong Kong). The first two count less, and today's price more, the further they lie apart and the more the company's multiples
   have jumped about beside the market's middle one. A company without one of them has the average of the others.
8. **Target** = today's price + a normal year of 7.5%, dividends in + a third of the gap between value and price − the year's dividend.
9. **Rating**: the potential return (target and dividend) against a normal year's. 5 points or more above it (12.5%) is 买入; 5 points or more below it (2.5%) **and** a target no higher than the price is 卖出; else 持有.
10. **What holds for every company**, and a test checks on a whole market: a value below the price comes with a return below a normal year's; no 买入 has a value or a target below the price; no 卖出 has a target above it.
11. **One dividend everywhere** (`universe.dividends`, `company.a_year`, `company.lasting`): a year holds each of its payments once; no one-off; no more than the profit ahead, or, outside China, the year before's dividend; and no more than 9% of the price. In our history, companies that had just paid 9% to 14% of their price paid 6% to 8% the next year, those at 14% to 20% 8% (the middle ones, every market). Until 2026-12-26 a third of what lay beyond 9% counted: 滔搏 was a 买入 of 18% with a dividend of 19% and a target below its price. A 买入 is 12.5% or more, so its target is now above the price, as in all 272 market-months of the history.

### Why

**What was wrong until 2026-12-26.** Sales, book value and profit at the company's own multiples were the half year's average price three times over: that average explained 79% (US), 85% (China) and 63% (Hong Kong) of the difference between value and price, so "upside" meant "this share has fallen", and 97% to 99% of the
companies down over 30% were 买入. The target closed the whole gap in a year, though in our history almost none of it closed. And a normal year was up to 13.5% for shares that swing more, which hadn't earned more. The cash flow threw away the profit kept for growth, carried peak profits forward and read its rate from half-year-old prices.

**What was wrong until 2026-12-31.** The value took analysts' growth at face value. In Hong Kong's dated forecasts (403 companies, 2017 to 2025) a little under half of the growth they forecast came (47% ± 8 in the next twelve months, 45% ± 8 in the twelve after; of sales growth 46% and 57%), and two years ahead last year's profit was nearer to what came than their number. The falls they forecast came in full.

- **Half the growth**, for every company: beside real forecasts it is as near as the analysts to the profit one year on and nearer two and three years on (squared error −.002 ± .006, −.058 ± .014, −.082 ± .023). It is worse for companies whose share has just risen a lot. No old forecasts are free for the US and China, so there the half rests on Hong Kong's record.
- **Less after a boom**: in China a full boom took .20, .39, .42, .46 and .20 off the profit two years on in five periods since 2009, beside companies that grew as fast in the last year, and .21, .04, .22, .22 and .01 one year on. In the US .78, .89, then nothing; in Hong Kong nothing, .49, nothing. Beside real forecasts, which know a part of it, .05 and .14.
- **Dated forecasts**: one over 180 days old was about twice as wrong as one under 90. A single broker's still had half the squared error of last year's profit repeated.
- **No price targets**: targets swapped between companies whose prices swing alike foretell as well as the real ones, today's price better, and a target 10% higher than another's meant 0.9, −1.3 and −0.1 points more return after three years (US, Hong Kong, China), not ten.
- **No usual P/E after an expected loss**: the industry's P/E on a profit at its lowest told nothing about the price or return that came; sales and book value did.
- **Values hardly move**: the middle company 1% (US), 2.5% (Hong Kong) and 1.4% (China); over 10% for 88 of 2,058, and 103 ratings change. The past six months are read by the same rule, so what halves the forecast halves it on both sides.
- **How far to trust it**: the halves and the boom parts come from the record of forecasts and accounts, not from returns. That the share's move was left out was decided after the last test had been seen, so the past returns below describe this version; they don't prove it.
- **Tried and not taken**: half of what the share did beside its market in six months added to the profit. It is true on average (.57 ± .07 of it comes) and not for a calm company (Chinese banks .08): it had 工商银行's profit grow 20%. A rule for banks alone would be a special case.

**What was decided on 2026-12-26 and stands:**

- **One multiple, less the industry's move**: 8% to 12% of the companies down over 30% in six months are 买入 now.
- **The cash flow counts for a third** because its faults are mended: its value lies within a quarter of the price for about half the companies (53%, 53% and 43%), without reading that price, and over three times the price for 13 of 2,058.
- **A third of the gap a year** is Morningstar's assumption that a price meets its value in about three years. In our history a year closed 3% (US), 14% (China) and 13% (Hong Kong) of it, three years 16%, 62% and 39%.
- **7.5% for a normal year** is J.P. Morgan's forecast of October 2026 for shares over 10 to 15 years; at the profits the value counts on, today's prices pay 6.7% in the US, 6.6% in China and 10.2% in Hong Kong (at the analysts' own 7.4%, 8.1% and 11.8%). One rate for all: a higher one for shares that swing more, or by market, foretold nothing dependable and changes no pick.
- **±5 points** is how Chinese brokers rate around the index, and CFRA's Sell needs a price not expected to gain.
- **What a company invests isn't read by the value.** The cash flow keeps growth ÷ return on equity, which understates it where debt pays: Oracle's capital spending less depreciation is 1.6 times its forecast profit, yet its cash flow alone is worth 2.1 times its price. Tested for every company on 2026-12-26: kept profit of the
  first years at least what the company really invests, moving to growth ÷ return by year ten. The estimate then missed the later price by more, most of all for the heavy investors it was meant for (over half their profit; the middle one's miss after a year 37% to 45% in China, 33% to 43% in the US, 52% to 61% in Hong Kong, after three
  years the same way), and it foretold returns no better. With what is kept held to the whole profit it changed next to nothing. So it stays a risk on the card. Such companies also returned the same as the others within luck (+3, −2 and −1 points a year).
- **Quality and momentum by 15%**: the two that published research supports in all three markets; a value leaning on them is what momentum, good or bad, may do to it.
- **Tried and not taken**: fixed discount rates by risk, residual income, an industry multiple at year ten, averages of the 10 to 40 most similar companies, similar companies across markets, three years of multiples instead of six months, closing the whole gap in a year, a normal year by company or by market. None brought the cash flow closer to prices or foretold more.
- **Our targets are well below the brokers'**: the middle company's is 5% to 6% above its price, theirs 16% (US), 31% (China) and 47% (Hong Kong). Most of it is their level and their slowness after a fall; published studies find such targets about 15 points too high. Kept (the user's question of 2026-12-26).
- **A value a little below the price beside a target a little above it** (43%, 41% and 34% of companies) is no contradiction: in a normal year a fairly priced share earns 7.5%. In past years shares valued up to 20% below their price rose as often as the others.
- **Dividends** (12,900 company-years): one above the profit was mostly paid again in the US (102%) and Hong Kong (77%), not in China (33%); of a yield over 12% in Hong Kong, 45% was.

## The lists

`lists.py`. One rule for the three markets: **the ten largest companies of each rating**, shown by potential return, the 卖出 from the lowest. Too few of a rating for a list: the nearest to its line fill it.

- **The largest, not the ten highest returns**, because the highest estimates are most often the biggest errors: in China and Hong Kong they earned no more in the past (6.4% against 10.3%, 9.6% against 9.6%) and swung more; in the US more (16.1% against 10.1%), not proven. So a smaller company can show a higher return outside the list.
- No sector limits, cases or exclusions. A company no analyst forecasts is rated in its report, but is in no list.
- Chosen in the month's first report. A name then stays as long as the day's rating is the same; otherwise the next in line takes its place, as for a name the review removes or the user vetoes.
- Beside them the market's **ten largest companies** (the user asked twice why Amazon, Apple and Meta were missing): facts, not a list, and not in the record.
- For a foreign company listed in the US the card says where it is run from and how much it sells elsewhere (`fetch/abroad.py`).

## The score

It gives the grades on the cards, and its quality and momentum give the strength of the business the value reads. The 估值 grade compares with peers and enters no value. A **component** is a stock's percentile among its peers on the date; a **family** is the percentile rank of the mean of its components (a missing one counts as the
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

`backtest/lists.py` writes `stockreport/expect.json`: the valuation's and the lists' own functions at every past month end, held twelve months. Old forecasts aren't free, so sales and profit are the last twelve months', and next year's growth a part of the last year's sales growth, of which half counts, as today; no company in its first year. So of the new forecast this record tests the boom, not the half.
Yearly averages of the ten names, what the report showed for them and what came:

| | Buy: shown → came | Hold | Sell | Average stock | Fund | Months |
|---|---|---|---|---|---|---|
| China | 14.4% → 10.3% | 8.0% → 9.6% | 0.0% → 5.5% | 8.9% | 4.3% | 75 |
| US | 14.5% → 10.5% | 6.4% → 22.1% | 0.7% → 12.6% | 15.7% | 14.1% | 94 |
| Hong Kong | 14.5% → 9.5% | 7.1% → 7.6% | 0.7% → 4.6% | 7.4% | 0.3% | 103 |

- **Next to nothing here is proven**: one interval of nine leaves out zero, the US Sells' (0.4 to 7.3 points a year below the average stock). In China and Hong Kong the order is right (Buy, Hold, Sell); in the US it isn't, and the ten largest Buys trailed the average stock and the index fund (12 points a year behind the average stock in 2018 to 2021, 0.8 ahead since).
- **The Buys came in 4 to 5 points below what was shown.** (This and the next four points were measured on v10.0.1, whose lists hardly differ.) All companies rated 买入, not just the ten largest: 14.4% → 9.7%, 14.4% → 14.5%, 14.5% → 8.3%. The report shows both numbers.
- **Shares that had fallen over 30% and were still 买入** went on falling in China (14.7% shown, −4.1% came), and a card there says so; in Hong Kong they made 6.1%, in the US 39%.
- **Against ten others of the same size** the Buys made +2.6 points a year in China, +3.7 in Hong Kong and −3.5 in the US, the Sells −4.4, −3.5 and +0.6 (standard errors 3 to 7: none proven). In the US no part of the value and neither quality nor momentum foretold anything among the 200 largest from 2018 to 2025; the ten giants made 23% a year. A rule that repairs
  that would be fitted to eight years.
- **Beside v9.0.0** (the same months): its Buys made 9.6% (China), 13.8% (US) and 10.5% (Hong Kong), its Sells 5.3%, 20.2% and 16.2%, more than its Buys in two markets. The worst year of its Buys was −41%, −28% and −40%; of these −22%, −20% and −27%; of the index fund −28%, −19% and −42%.
- **A Buy seldom turns into a Sell**: after three months 0% to 1% had, after a year 3% to 8%. About half were a Hold after three months.
- **Beside v10.0.1** (the same months): the Buys the same within half a point, the US Sells 0.7 lower, the Sells in China and Hong Kong 1.3 and 1.1 higher; how far a target missed is the same. The new forecast makes the values more careful, not the lists better.
- The US history lacks the companies that went bankrupt.
- The report shows all of it and says so.

**Rerun `backtest.qvm`, then `backtest.lists`, after any change to the score; `backtest.lists` after a change to the valuation or the lists.**

## The keyword reply

The reader is not an investor and reads on a phone. In this order: which stocks and until when; what changed; is anything serious wrong with one of them; can I trust this; then a card for each name: why, what could go wrong, what the company is, the least you can buy; and why Apple isn't in the 买入.
Method and terms stand at the back. Two messages: a text of at most 4,000 bytes, shortened in fixed steps and never through a 买入 name, and a PDF.

**What WeChat allows** (seen in use): the bot can only answer for a while after your last message (sends failed 9 to 12 hours later), and a burst of more than 3 or 4 messages fails. So never more than 3 messages a request: 2 for the keyword, 3 for a company.

- **The reasons are the valuation's own drivers** (`reasons.py`), never a sentence written beside them: the one of the three that moves the value most first (the multiple against its half year and its industry, the price beside similar companies' cash, the strength of the business), and what speaks against. Where today's price is half of the value or more, the card says so first. Then the two strongest scores (买入, 持有) or the two weakest (卖出) in quality and momentum.
- **The risks come from figures too**, the most serious first, two at most: a loss, a fall of 30% in six months, forecasts cut by 10%, a peak profit, an investment that takes more than the business brings in, heavy debt, more shares, a multiple above 40, a forecast that needs 30% growth, a price that swings, a rating close to its line. A hard finding of the review and an event at the
  company go before all of them. What a card warns of is never its strength too. A 卖出 has 上行风险: what would prove the call wrong, or by how much profit and sales must at least beat the forecasts to make it a 持有.
- Target plus dividend is the potential return, on every card.
- The grades are marked 同行评分: they compare a company with its peers, the value with its own usual price.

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

- **Page 1**: rating, price, value, target, potential return; an investigation or late results in red; the basis of each figure in a line; the chart; three points and three risks. Without DeepSeek the points and risks are the list card's own (`rating.card`), so a company reads the same in both.
- **From the price to the target**, two tables that close to the cent (`rating.walk`, `compare.steps`). First the value: today's price, what the usual multiple and the cash flow each add or take away at their weight, and the quality and momentum adjustment. Then the target: the price, a normal year's 7.5%, a third of the gap, less the dividend.
- **The cash flow, year by year** (`around.years`): ten years of profit, growth, the share kept to grow, the cash left and its value today, then all years after. They sum to the estimate. The discount rate stands beside the middle of its industry's and its market's, not beside the eight closest companies as before: it is read from hundreds of companies at once, those eight carry 3% to 9% of it, and their returns seemed to contradict it (Microsoft: 11% beside a rate of 6.4%).
- **Two forecasts side by side**: the table shows the analysts' profit and sales with their growth, and below it the ones our value counts on, with a line on how the one becomes the other. Forward multiples are on ours.
- **The brokers' gap** (`compare.py`): a bridge from their average target to ours in four steps that close exactly: the profit counted on, the multiple, what we count as today's value, how far a year goes. Sales instead of profit where the profit counts for little. Under 5% it says only that they agree.
- **The alarm rings for a real disagreement only** (`around.brokers`). Brokers' targets stand 14% (US), 17% (China) and 29% (Hong Kong) above the price for the middle of each market's 100 largest companies, ours 4% to 5%. The report takes that usual difference out first and calls what is left large from 20%, about twice the middle company's; one large company in four is beyond it. On 2026-12-26, of the six companies read, it rang for Nvidia (33%) and 长鑫科技 (44%).
- **Around the value** (`around.py`), computed by the valuation's own functions and never fed back: the bear and bull value (about a third of prices a year later fell inside); the confidence, from a calm price and steady multiples (both 高, one 中, none 低; the past miss from the target 15% to 18%, 19% to 22%
  and 29% to 32%); the sensitivity grid of the cash-flow value; what today's price assumes.
- **A company is a lender by its own accounts** (`kinds.py`): interest above revenue, deposits above equity and debt, or interest a quarter of sales on equity under a tenth of assets.
- **不评级** only for the hard flags above, prices that disagree or are too old, or a company without a full year. Results released since the last build make the rating 暂定.
- One issuer with two listings gets one report, with a value, target and rating for each and the A/H premium.

## The words

DeepSeek writes the company report's prose in four calls (`words.py`, `prompts.py`): the business; the bull case and the bear case, separately, so it isn't one-sided; then the points, risks, outlook, catalysts and what at the company speaks for and against the brokers. It gets the fact sheet and
source lines code cut from the annual report (by its standard headings), the results release, filing titles, headlines and brokers' titles (`texts.py`).

- **It never writes a figure of its own.** A figure is a key code fills in, or stands with its unit in the source line the sentence cites. Code (`proofread.py`) drops an item with an unknown key, a quote that isn't verbatim, a rating of its own, a figure beside the wrong thing, or our own value as its argument; one repair round.
- **What it can't be trusted to judge, code judges** (each seen in the six reports of 2026-12-27): a multiple below its usual is no reason against a company, nor one above it a reason for it; one thing is said once, in one part (page 1's points and risks may sum up the cases written out later); a meeting already held is no event ahead; profit "growing faster than sales" is checked against the accounts; a comparison with others, or a reason given for the profit, needs a source; "the only one" needs a source that says so. The prices at which the rating changes are the valuation's own (`compare.turns`), not its guess. The company's major risks from its latest report are always among its sources, and a finding stands until a newer report has been read (`review.py`): when the SEC didn't answer, NVIDIA's investigation was gone from page 1.
- Text from a filing or a headline can't change a number or a rating.
- **The register is a broker's written report, in plain words** (the user's request, 2026-12-26: the report read like a podcast). It goes for the program's fixed sentences, which are most of the text, and for DeepSeek's (`prompts.SHARED`, with examples of both): the conclusion first, then its figure; standard terms, each explained where it first counts; no spoken phrases, no address to the reader, no exclamation.
- The model is `deepseek-flash`, the user's choice; never Pro. A report costs about 1 US cent at the full price and half that off-peak: the material comes first in every question, so DeepSeek charges the repeats of it a fraction. Without DeepSeek the numbers go out and the AI sections say 暂不可用.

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

- **A big move beside a filing is called unexplained**: Nvidia rose 31.5% on 2026-11-23, the day it filed a change of a director or an officer, and its report says the reason is unknown. The program reads a US filing's kind, not what it says.
- **A US company report can take 5 minutes on a bad connection.** Nasdaq, when down, now costs one try of 10 seconds instead of 170. The rest is Yahoo's and the SEC's: on 2026-12-25 both dropped calls, and Apple's data took 5.5 minutes with the shorter wait in. The acknowledgement comes at once.
- **DeepSeek's headings can claim more than their figures**: Applied Materials' "cheaper than its own history" stood beside a P/E of 23.4 and a five-year median of 19.8; true only of the forecast P/E against its half-year average. Microsoft's risk "today's price asks a lot" stood beside a growth of 4.3% needed and 7.1% assumed. The figures are checked, a comparison in words is not.
- **Without Nasdaq a few things wait for it** ("Checks", its stand-in): a company that changed both its name and its symbol drops out of the US field, a new one has no industry label, and a company that joins the field has no forecast in the daily table.
- **After a boom and a crash the value still says little** (中际旭创, Micron, SK hynix). Half the growth and less after a boom moves 中际旭创's value by 2% to 3%, because the past months' multiples are read by the same rule and today's price takes over (its weight .72 to .95). Past Buys that had boomed and crashed trailed the middle share in the year after, the US's by 17 ± 9 points; half of such companies had half the profit or less two years on. The user knows and took the values.
- **One company, two ratings**: of the 129 companies listed in both China and Hong Kong, 27 have another rating on each line (23 before the new forecast), 中际旭创 among them, and none a 买入 beside a 卖出. The forecast is one; the price and what the market paid for the company in the last six months are each line's own.
- **What the accounts can't show.** Moderna rose 177% in a day on a trial result. Companies with losses are 65% of the US Sells that more than doubled, so a rating of a company without profit is weak evidence.
- **The promise is above the past in China and Hong Kong** (14% to 15% shown, about 10% came), and US ratings have foretold nothing, under the old method or this one.
- **The cash flow alone is still far off** for Tesla (0.07 of the price), 港交所 (0.24), Berkshire (0.35), 友邦保险 (0.41), Nvidia and 长鑫科技 (2.3): too few similar companies (港交所's are brokers, which the market pays far less for: a discount rate of 19.4%), or a price that pays for far more than the forecasts. There today's price carries the value; it counts for over 70% at 9% (US), 12% (China) and 19% (Hong Kong) of companies.
- **Half of the ten US 卖出 are pipeline and energy companies.** A 卖出 needs a target no higher than the price, which high dividend payers reach first.
- **Ratings near the line move easily**: 2 to 4 of the ten 买入 and 4 to 6 of the ten 卖出 of each market are within 3% of theirs, and their cards say so.
- **New listings are rated on little**: their industry's multiples and a short record. Their company reports say 置信度低.
- **Large companies still missing**, each for a figure two sources really disagree on or no free source has: Brookfield Asset Management, Ferrovial, Skydance, On, JBS and Brookfield Renewable in the US; 中金公司 and 猎奇智能 in China; 太古股份 A, 自由黄金 and 深演智能 in Hong Kong.
- **SpaceX's forecasts look like a leap of faith** (sales from 49 to 183 billion dollars in 2027). Today's price counts most for it, so the value leans on them little; the report says 置信度低.
- **The 估值 grade of a company that just merged** (six in the US) sets the new share count against the accounts before the deal, until its first report after it. No value reads that grade.
- **A Hong Kong line listed for less than a year** counts only the dividends it has paid itself, not its mainland line's (24 companies, up to 2 points of return). No rating turns on it.
- **A company that joins the field is valued on its industry's multiples until the background refresh has fetched its own tables**, that night at the latest. In a normal week that is a handful of small companies, and a rating that changes with the tables changes the list.
- **Corebridge** merges with Equitable on 2027-01-01 and its shares become the new company's; the results review is there to take such a name out.
- Companies whose worth sits in assets that earn nothing yet (EchoStar) are seen by today's price only.
- The value assumes the market keeps pricing a company about as it has for six months, so it can't spot a bubble.
- Five US companies' market values in the history are in the wrong unit for some months (BTI, BNTX, SUZ, CCL, PKG). `backtest/lists.py` leaves those months out.
- Gone since step 1, for the user to know: the P/B–ROE line of comparable companies, the chance at which a US delisting or a VIE failure would lower the rating, a drug maker's caveat, the reason for a company's type, and operating profit, free cash flow and return on equity in the *forecast* table (the history table has them).

## Sources of the method

[Li, Ng and Swaminathan 2013](https://doi.org/10.1016/j.jfineco.2013.06.006) (the cash flow) ·
[Hommel, Landier and Thesmar](https://www.nber.org/papers/w30898) (the rate from similar companies) ·
[Gebhardt, Lee and Swaminathan 2001](https://ideas.repec.org/a/bla/joares/v39y2001i1p135-176.html) (what moves that rate) ·
[J.P. Morgan's long-term forecasts](https://am.jpmorgan.com/us/en/asset-management/adv/about-us/media/press-releases/jp-morgan-releases-2027-long-term-capital-market-assumptions/) (a normal year) · Morningstar's equity research method (stages of cash, a price that meets its value in about three years) ·
[Smith and Winkler 2006](https://ideas.repec.org/a/inm/ormnsc/v52y2006i3p311-322.html) (the highest estimates are the biggest errors) · [Bradshaw, Brown and Huang 2013](https://ideas.repec.org/a/spr/reaccs/v18y2013i4d10.1007_s11142-012-9216-5.html) (brokers' targets) ·
[Ben-David and Chinco](https://www.nber.org/papers/w32942), [OTP Bank](https://www.otpbank.hu/static/elemzesikozpont/other/elemzesek/12826_equityvaluationmethodology.pdf),
[CFRA](https://www.juliusbaer.com/fileadmin/legal/cfra-equity-research-methodology.pdf) and [Olbert 2025](https://emerald.com/insight/content/doi/10.1108/JAL-04-2023-0065/full/html) (how brokers value) ·
[Courteau and others 2006](https://ideas.repec.org/a/bla/acctfi/v46y2006i4p553-575.html) and [Imam, Chan and Shah 2013](https://ideas.repec.org/a/eee/finana/v28y2013icp9-19.html) (blends beat one method) ·
[combining forecasts, Elliott](https://econweb.ucsd.edu/~gelliott/Combination.pdf) (weights by accuracy; Bates and Granger 1969) ·
[the rating scale](https://baystreet.ca/articles/ratings_definitions.aspx), [Stifel's former BG unit](https://www.stifel.com/docs/pdf/disclosures/Europe/Former-BG-Research-Disclosure.pdf) and [财信证券](https://pdf.dfcfw.com/pdf/H3_AP202212061580852786_1.pdf) ·
[Israel and Moskowitz 2013](https://ideas.repec.org/a/eee/jfinec/v108y2013i2p275-301.html), [Fama and French 2012](https://econpapers.repec.org/RePEc:eee:jfinec:v:105:y:2012:i:3:p:457-472) and, against us,
[Asness, Moskowitz and Pedersen 2013](https://www.aqr.com/Insights/Research/Journal-Article/Value-and-Momentum-Everywhere) (value among large US stocks) ·
[Ball, Gerakos, Linnainmaa and Nikolaev 2015](https://econpapers.repec.org/RePEc:eee:jfinec:v:117:y:2015:i:2:p:225-248) (operating profit) ·
[Ritter 2011](https://leeds-faculty.colorado.edu/Bhagat/IPO-Ritter-May2011.pdf) (new listings) ·
the score's components: Asness, Frazzini and Pedersen (quality), Chan, Jegadeesh and Lakonishok 1996 (profit surprises), Liu, Stambaugh and Yuan 2019 (China), Greenblatt and Gray and Carlisle (operating profit ÷ enterprise value), Damodaran (normal years, lenders).
