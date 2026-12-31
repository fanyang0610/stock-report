# stock-report

**English** · [简体中文](README.zh-CN.md)

Rule-based **Buy / Hold / Sell ratings for China A-shares, US and Hong Kong stocks**, plus **sell-side style research
reports on any single listed company**, built every day from free data and delivered as a PDF over WeChat.

Every number comes from code and public data. An AI model (DeepSeek) is used only to read filings and news and to
write words, and code checks every quote and figure it writes. The whole thing runs unattended on one Mac.

> **Not investment advice.** This is a personal research project. The lists are the output of a rule-based
> method, not a recommendation to you, and no list is a guarantee.

| Daily screening report (page 1) | A rating card | Single-stock research report (page 1) |
|---|---|---|
| ![Screening report summary](docs/images/screening-summary.jpg) | ![Rating cards](docs/images/screening-cards.jpg) | ![Research report](docs/images/research-page1.jpg) |

<sub>Sample pages, shown as produced (the reports are in Chinese): both reports of 2026-12-28.</sub>

## Contents

- [What it is trying to achieve](#what-it-is-trying-to-achieve)
- [What it can do](#what-it-can-do)
- [How it works](#how-it-works)
- [Methodology](#methodology)
- [Tech stack](#tech-stack)
- [Data sources](#data-sources)
- [Use it yourself](#use-it-yourself)
- [Commands](#commands)
- [Project layout](#project-layout)
- [Documentation](#documentation)
- [Versions and releases](#versions-and-releases)
- [Limitations](#limitations)
- [License](#license)

## What it is trying to achieve

A private investor who isn't a professional usually has two questions: *"Which stocks are worth owning right now?"* and
*"What should I think of this one company?"*. Professionals answer them with a screening model and an analyst's
research note. This project builds both, for three markets, without paid data, and puts the answer on a phone.

**What it is for:** ideas, and a second opinion on a company, at about the market's level of risk. It is not a way to
beat an index fund: no list of stocks can promise that, and in the US history its Buys earned less than the fund.

**Honest expectations.** Published factor portfolios of this kind have beaten their index by a few percent a year on
average and lost to it in roughly 4 years out of 10, and their edge shrank after publication (McLean and Pontiff,
2016: about −58%). The report says this on page 1, and its own history simulation mostly can't prove a difference
yet (see "What to expect" below).

Three principles shape every design choice:

1. **Borrow proven methods, don't invent engines.** The screening adapts published recipes (Stockopedia's StockRanks,
   Alpha Architect's Quantitative Value, Greenblatt's Magic Formula, Seeking Alpha's grades, MSCI's factor indexes)
   with each market's ingredients taken from research on that market. It is never tuned to our own backtest.
2. **Numbers from code, words from AI.** The AI never writes a price, forecast, target, rating or score. Its prose can
   only refer to figures by key, which code fills in; any other figure is rejected unless it appears in the source it
   cites.
3. **Keep it small and free.** Free public data only, a few small dependencies, no frameworks, under 2 GB on disk.

## What it can do

### 1. Daily screening report: text **股票报告** or **stock report**

Within about 30 seconds the bot replies with a short text summary and a PDF. For each market (CN, US, HK):

| Rating | How many | Meaning |
|---|---|---|
| 买入 Buy | 10 | The return to our 12-month target, with dividends, is 12.5% or more: 5 points above a normal year's 7.5%. The ten largest companies so rated. |
| 持有 Hold | 10 | Between the two: the ten largest. |
| 卖出 Sell | 10 | The return is 2.5% or less and the target is no higher than the price: the ten largest. It says the price is well ahead of our value, not that the shares will fall: in our history they rose too, by less than the average in China and Hong Kong. |

Page 1 has the nine lists, what changed, what to watch and how the same rules did in the past. Each stock then gets a card: price,
**value, 12-month target, dividend and expected return**, how sure the value is, grades beside its peers (valuation, quality, momentum, A–E), **why it is rated so**
(the price beside its usual multiple, beside similar companies' cash, and how strong the business is), **its main risk** (for a Sell: what would prove the rating wrong), the
least you can buy, what the AI review found in its recent filings and news with a short note (an event at the company itself, such as a fire or an inquiry,
stands before the main risk, and a Buy's goes to page 1), and a re-check date. Code writes the reason and
the risk from the figures the valuation read. After each market's cards a table gives its ten largest companies' value, target and rating, and why each is or isn't on a list.
The back pages hold **what to expect** from each rating, from a history simulation and published research:
the list against the market's average stock and the index fund, with an interval; then the method and the terms.
Ratings change at the month's first report; on other days only the prices update, and a pick with a newly found hard
red flag is swapped for the next one in line.

### 2. Single-stock research report: text a code or a name

Send `600519`, `0700`, `AAPL`, `贵州茅台`, `茅台`, `腾讯` or `nvidia`. You get an acknowledgement within seconds, then
about 1–2 minutes later a text summary and a 6 to 8-page sell-side style report in Chinese, the decision on page 1:

- a **rating** (买入 / 持有 / 卖出, or 不评级 when a company can't be valued from free data), the company's **intrinsic value**
  and a **12-month target price**, and how the three follow from each other;
- the **gap from the brokers' average target**, split into three amounts that add up, and what at the company speaks for and against theirs;
- the investment thesis, bull and bear cases, a 3-year forecast and the valuation behind the value;
- business segments, catalysts, risks and an accounting-quality check (Beneish M-score, accrual and cash-flow signals);
- how the value arises: three estimates and how much each counts, a chart comparing them with the brokers and the price, the
  value in a bear and a bull case, a confidence level, a sensitivity grid of the cash-flow value, and what today's price assumes.

A company listed in both Shanghai/Shenzhen and Hong Kong (比亚迪, 中国平安) gets one report with a rating per listing.
An ambiguous name (平安) gets a numbered question back. Indexes, funds, crypto and unlisted companies are out of scope.

### 3. A track record

`track` scores every past list month by month the way the report's expectations do (against the same companies
bought without picking, the broad group the names come from, and the index fund), and every research rating against
what happened, so the method is judged on its live record, not only on a backtest.

## How it works

```mermaid
flowchart LR
    subgraph daily["06:30 daily build (launchd)"]
        F[fetch/<br>free data per market] --> U[universe<br>800 largest liquid stocks]
        U --> S[signals<br>value · quality · momentum]
        S --> SC[score<br>one score per market]
        SC --> V[valuation<br>value · target · rating]
        V --> L[lists<br>Buy 10 · Hold 10 · Sell 10]
        L --> SRC[review sources<br>filings · report passages · news]
    end
    subgraph reply["On a WeChat message (listener)"]
        K{keyword?} -- yes --> R[review<br>DeepSeek, quote-checked] --> P[PDF + text] --> W[WeChat]
        K -- no --> RT[router<br>code first, DeepSeek for hints]
        RT --> RS[research/<br>facts → valuation → rating → words] --> W
    end
    SRC --> R
```

- **Daily build.** At 06:30 a launchd job fetches each market's data, scores and values every stock, builds the lists, gathers
  the sources the review will read, and renders an unreviewed PDF. A few minutes on weekdays, ~30 minutes on Sundays
  when fundamentals refresh. After the report is written it starts a background process that refreshes what a research
  report's valuation reads, for every company (each weekly, sooner when it reports: 40-45 minutes a day, about 8 hours
  the first time). The lists and the reports use one valuation, so they agree. No reply waits for it.
- **Keyword reply.** The listener polls the WeChat bot. On the keyword it runs the results review (cached, about 10
  seconds), re-renders the PDF and sends it.
- **Any other message** goes to the router: exact codes and full names are matched without AI; otherwise DeepSeek
  suggests which company is meant, and code confirms the guess against the official listings (CNINFO, HKEX, SEC) before
  anything runs. A background worker builds the research report so the listener keeps answering.
- **Graceful failure.** A market whose build fails shows its last good lists with their date. Without DeepSeek the
  screening report still goes out marked 审核暂不可用, and a research report goes out with its numbers and its word
  sections marked 暂不可用. The report as a whole never fails.

## Methodology

The full method, with the research behind every choice, is in [docs/PLAN.md](docs/PLAN.md). In short:

### Screening: one rule-based score per market

- **Universe.** The 800 largest stocks per market after liquidity floors, new listings included. Stocks
  are removed only on facts: data that fails cross-checks with a second source, ST / *ST, suspensions, or a hard red
  flag in a filing. Everything else is left to the score.
- **Score.** Three families with equal weights. Each ingredient is a percentile among the stock's sector peers
  (financials ranked apart); each family is the rank of its ingredients' mean; the score is the mean of the families.

  | Family | Ingredients (vary by market, from each market's research) |
  |---|---|
  | 估值 Value | E/P (CN: on 扣非 recurring profit), forward E/P, B/P, S/P, EBIT/EV, dividend yield, E/P on the 5–8-year average profit |
  | 质量 Quality | ROE (US: operating profit ÷ assets), cash backing of profit, 8-year ROA, low volatility, net share issuance over the year (less is better) |
  | 动量 Momentum | 12-1-month price return (CN: earnings surprise instead, as A-share research finds price momentum doesn't pay), profit growth, revenue growth, analyst revisions |

- **A careful forecast.** The value doesn't take analysts at their word. It starts from the last twelve months' profit (the months not yet
  reported at the analysts' forecast) and adds half of the growth they forecast, because in Hong Kong, the one market whose old forecasts are free, less than half of it came; a fall counts in full. After two years of a boom it takes off a little more.
  In China and Hong Kong the forecasts are each broker's latest of the last 90 days. Brokers' price targets are never an input.
- **One valuation decides every rating.** Each company gets three estimates of its value: what the market has usually paid for
  its sales, book value and profit over the last six months, averaged into one and less what its whole industry did; the cash it
  can pay its holders over ten years and after, discounted at the return similar companies' prices ask today; and today's price. Quality and momentum move
  the first two by up to 15%. The value is their weighted average, about a third each at the middle company; today's price counts more
  where the other two disagree. The 12-month target is today's price plus a normal year (7.5% with dividends) plus a third of the
  gap between value and price, less the dividend: a price takes about three years to meet its value. A return 5 points or more above a normal year's is 买入,
  5 points or more below it with a target no higher than the price 卖出, the rest 持有.
- **Lists.** The ten largest companies of each rating, shown by return, one rule for the three markets. Not the ten highest returns,
  because the highest estimates are most often the biggest errors. A listed name keeps its place for the month while its rating stands.
- **Results review.** The screening's one AI step. DeepSeek reads each listed name's recent non-routine filings, the
  relevant passages of its latest periodic report and recent headlines, and flags findings that must each quote a
  source. Code checks every quote verbatim. A hard red flag from a filing (fraud, insolvency, an agreed sale of the
  company…) swaps the pick for the next one, an investigation beside sound accounts stays on the card; soft concerns are shown on the card.
- **What to expect.** The same rules run on every month end from about 2017-2019 to 2025 (with past results for the forecasts,
  which aren't free), never used to tune the method. A year, the Buys / Holds / Sells / average stock: China +10.3 / +9.6 / +5.5 /
  +8.9%, US +10.5 / +22.1 / +12.6 / +15.7%, Hong Kong +9.5 / +7.6 / +4.6 / +7.4%. The Buys were shown at 14% to 15%, so they came in 4 to 5 points lower. Only
  the US Sells' lag is proven, and in the US the order is wrong. The US history has today's listings only.

### Research reports

- **Fact sheet.** Code assembles every figure for one company: years of statements from the regulator or exchange data
  (SEC XBRL, Eastmoney's statement tables), a second source for each figure (Yahoo), consensus forecasts, prices, peers
  and Damodaran's published industry data.
- **Value, target and rating.** The same valuation as the lists', at the day's price, for every type of company. A big gap
  from the brokers' average target is a reason to check our method, never an input. Accounting and risk checks are shown
  beside the rating, and a price that can't be verified, or a red flag that puts the accounts or the listing in doubt, leaves the company unrated. An open
  investigation or a sanction doesn't: it is the first thing the report says.
- **Words.** DeepSeek writes the business description, thesis, bull and bear cases, risks and what speaks for and against the brokers' target, from the
  fact sheet and sources code gives it. Any figure it writes must be a fact-sheet key or appear in the cited source;
  quotes are checked verbatim.

## Tech stack

| Layer | What is used |
|---|---|
| Language and packaging | Python 3.12, [uv](https://docs.astral.sh/uv/) (`uv.lock` pins every version) |
| Data and math | pandas, httpx (HTTP), xlrd (Excel files from Damodaran and HKEX), pypdf (filing PDFs) |
| Reports | Jinja2 HTML templates rendered to PDF by headless Google Chrome |
| AI | DeepSeek API (`deepseek-flash`), three narrow uses: reading the message, the results review, the research report's words |
| Delivery | Node.js helper (`bridge/wechat.mjs`) over the `cli-wechat-bridge` npm package |
| Scheduling | macOS launchd: the 06:30 daily build and the always-on listener |
| Tests | pytest on saved data samples: scoring and valuation math, parsers, one end-to-end dry run |
| Releases | GitHub Actions: semantic version tags and release notes on every push to `main` |

About 14,400 lines of app Python in `stockreport/`, plus the history simulation in `backtest/`.

## Data sources

All free and public. Each module in `stockreport/fetch/` handles one source; raw downloads are temporary and only
small extracted tables are kept.

| Market | Prices and quotes | Fundamentals and forecasts | Filings and news | Other |
|---|---|---|---|---|
| China A-shares | 通达信 TDX daily packages, Tencent quotes (cross-check) | Eastmoney datacenter (statements, valuation, consensus), 10jqka (each broker's forecasts); Sina and THS statements when Eastmoney fails (research) | CNINFO announcements, Eastmoney news | 申万 industries |
| US | Yahoo chart API, Nasdaq screener (Yahoo's when it doesn't answer) | SEC EDGAR companyfacts (XBRL), Nasdaq consensus (its last figures moved by Yahoo's changes when it doesn't answer), Yahoo (cross-check) | SEC filing index, Yahoo news | SEC SIC codes |
| Hong Kong | Yahoo chart API, Tencent | Eastmoney HK tables (statements, main indicators, each broker's forecasts), Yahoo consensus | HKEXnews, Eastmoney news | HKEX board lots |
| Research | | Damodaran's datasets and monthly equity risk premium (country risk premiums, industry margins and debt, ratings table) | | |

`crosscheck.py` compares each market's key figures with a second source every day and raises drift alarms.

## Use it yourself

You can use the repo at three levels: read the method, run the reports on your own machine, or adapt them.

### Requirements

- macOS (launchd and the Chrome path; see "Running elsewhere" below), Google Chrome, [uv](https://docs.astral.sh/uv/)
- Node 18+ and a WeChat bot via `cli-wechat-bridge`, **only** if you want WeChat delivery
- A DeepSeek API key, **only** for the AI review and the research reports' words

### Quick start: a screening PDF without WeChat or AI

```bash
git clone https://github.com/fanyang0610/stock-report.git
cd stock-report
uv sync
uv run python -m stockreport run --market cn     # first run backfills ~13 months of prices (~40 min)
open reports/$(date +%F)/report.pdf
```

The China market needs no keys. For the US add `SEC_USER_AGENT` to `.env`; Hong Kong needs none.
A single company: `uv run python -m stockreport research 600519` writes `reports/<date>/research_600519.pdf`
(without a DeepSeek key its word sections are marked 暂不可用, the numbers are all there).

### Configuration: `.env` (never committed)

| Variable | Needed for |
|---|---|
| `SEC_USER_AGENT` | US data: your name and contact email, which the SEC requires |
| `DEEPSEEK_API_KEY` | the results review, reading messages, the research report's words |
| `EQUITYSIGNALS_WECHAT_RECIPIENT_ID` | who receives the WeChat report |

List sizes, thresholds, retention periods and the DeepSeek model are in [config.toml](config.toml), each commented
with the section of the plan that explains it.

### Full setup: WeChat delivery on a schedule

1. Install the `cli-wechat-bridge` npm package globally. `bridge/wechat.mjs` looks for it under
   `~/.npm-global/lib/node_modules/` (or set `CLI_WECHAT_BRIDGE_TRANSPORT` to its `wechat-transport.js`). Log in to the bot with `wechat-setup`, and check it with `node bridge/wechat.mjs status`.
2. Load every market once: `uv run python -m stockreport fetch --market cn` (and `us`, `hk`).
3. Install the two launchd jobs:

   ```bash
   cp launchd/com.stockreport.daily.plist launchd/com.stockreport.listen.plist ~/Library/LaunchAgents/
   launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.stockreport.daily.plist
   launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.stockreport.listen.plist
   ```

   The plists contain absolute paths to this checkout: edit them if yours differs. Remove a job with
   `launchctl bootout gui/$(id -u)/com.stockreport.daily` (or `.listen`). The listener polls for ~55 s and launchd
   restarts it 10 s later; only one process may poll the bot. A WeChat bot can only reply for a while after you last
   messaged it, so if `status` says it isn't ready, text it first. Logs are in `logs/`.

### Running elsewhere, and adapting it

- **Linux or Windows:** set `CHROME` in [stockreport/render/\_\_init\_\_.py](stockreport/render/__init__.py) to your
  Chrome or Chromium binary and schedule `run` with cron or Task Scheduler instead of launchd.
- **Without WeChat:** `run` and `research` write the PDF and the text summary to `reports/<date>/`; send them any way
  you like. Delivery lives in `deliver.py` and `bridge/` only.
- **Another market or method:** each market's ingredients and rules are written down with their sources in
  [docs/PLAN.md](docs/PLAN.md); the per-market code paths are in `universe.py`, `signals.py` and `research/{cn,us,hk}.py`.
- **With a coding agent:** [AGENTS.md](AGENTS.md) holds the rules the project was built under (free data only,
  numbers from code, one step at a time) and works as instructions for Claude Code or similar tools.

## Commands

```bash
uv run python -m stockreport run [--market cn|us|hk]   # fetch, score, lists, review sources, PDF (no AI) -> reports/<date>/
uv run python -m stockreport review                    # results review (DeepSeek), then the reviewed PDF and summary
uv run python -m stockreport send [--test]             # review, then send to WeChat; --test sends sample data
uv run python -m stockreport listen                    # the listener: keyword reply and the router
uv run python -m stockreport research CODE             # a research report -> reports/<date>/research_CODE.pdf
uv run python -m stockreport research CODE --facts     # its fact sheet only -> data/research/<market>/<code>/facts.json
uv run python -m stockreport research CODE --value     # its valuation, target and rating only -> valuation.json
uv run python -m stockreport track                     # scorecard: past lists vs their baskets and index funds, and the research record
uv run python -m stockreport verdict [CODE veto|confirm --until DATE --reason "..."]   # your overrides (no args: list)
uv run python -m stockreport cleanup [--dry-run]       # apply storage retention, show disk use
uv run pytest                                          # tests
```

A **verdict** lets you keep a name off Buy and Hold (`veto`) or overrule a soft concern (`confirm`) until a date. It
never changes a number.

Refreshing the "what to expect" figures after a method change: `uv run python -m backtest.run build cn|us|hk`, then
`uv run python -m backtest.qvm cn|us|hk` and `uv run python -m backtest.lists`.

## Project layout

```
stockreport/            the app
  fetch/                one module per data source
  universe.py           which stocks are scored
  signals.py            value, quality and momentum ingredients
  score.py              families, score, grades
  valuation/            the three estimates, their weighted average, target and rating (lists and reports alike)
  lists.py              Buy, Hold, Sell and the ten largest; reasons.py writes each card's reason and risk
  review.py             the results review (with passages.py, events.py, quotes.py, notes.py, verdicts.py)
  report.py, render/    HTML -> PDF and the text summary; guide.py the method's words, expectations.py the "what to expect" words
  baskets.py            each rating's basket, broad group and interval (shared by the history run and track)
  deliver.py            WeChat sending; listener.py answers messages
  research/             single-stock research: data and fact sheet, every company's valuation inputs (keep.py),
                        words (texts.py, prompts.py, words.py, proofread.py), report, router, background queue
  track.py, history.py  scorecard and multi-year tables; crosscheck.py second-source checks; cleanup.py retention
bridge/wechat.mjs       Node helper for the WeChat bot
backtest/               the history simulation and its data builders (not part of the app)
launchd/                the two launchd jobs
tests/                  pytest, with small saved data samples in tests/data/
docs/                   the plan, and the sample pages above
data/ reports/ logs/    caches and outputs (git-ignored, kept under 2 GB)
```

## Documentation

| File | What it holds |
|---|---|
| [docs/PLAN.md](docs/PLAN.md) | The method and the evidence for it, how each part works, what is still open, and the status. The documents of earlier methods are in the git history. |
| [AGENTS.md](AGENTS.md) | Rules for coding agents working on the project (`CLAUDE.md` links to it). |

## Versions and releases

Versions follow `MAJOR.MINOR.PATCH`, live as git tags, and have notes on the
[Releases page](https://github.com/fanyang0610/stock-report/releases). The size of a bump follows how much the change
matters to what you get:

| Level | When | Example |
|---|---|---|
| **major** | The method or the meaning of the ratings changes | a new ranking method; lists rebuilt on a different rule |
| **minor** | A new capability, or a change to what is bought, held, sold or what the report says to expect | a stage completed; a new score ingredient |
| **patch** | A fix that keeps the method | a data parsing fix; a review rule corrected |
| **none** | Nothing the app does changes | docs, tests, backtest scripts |

A GitHub Action ([.github/workflows/release.yml](.github/workflows/release.yml), logic in
[.github/release.sh](.github/release.sh)) runs on every push to `main`. Each commit states its level with a trailer line
`Release: major|minor|patch|none`; without one, the Action infers it: a commit starting "Stage *n*" that changes app
files is minor, any other change to app files (`stockreport/`, `bridge/`, `launchd/`, `config.toml`, `pyproject.toml`,
`uv.lock`) is patch, everything else is none. The largest level in a push wins, and the release is titled after the
change that set it. Preview with `bash .github/release.sh --dry-run`. Nothing is tagged by hand, and `pyproject.toml`'s
version is not used: the latest tag is the version.

### Version history

| Versions | Dates | What changed |
|---|---|---|
| v0.1 – v0.5 (pre-releases) | 2026-10-17 → 10-22 | Earlier engines: peer valuation, per-stock fair values, an earnings-forecast engine. They didn't pass their own tests and were replaced. Kept as history. |
| v1.0 – v1.4 | 2026-11-02 → 11-08 | The current screening method goes live: the factor score, Buy / Hold / Sell per market, the AI results review, the forward scorecard. |
| v2.0 – v2.2 | 2026-11-12 → 11-13 | Single-stock research reports: fact sheet, valuation and rating by company type, AI-written words with checks, the WeChat router, business segments. |
| v3.0 | 2026-11-21 → 11-22 | Screening rework after an independent review: three families instead of four, the average-profit P/E, the 20% buffer, Sell redefined as expensive junk. |
| v4.0 – v4.2 | 2026-11-22 | Research valuation rebuilt on measured assumptions and the market's implied return; Sell skips the momentum leaders; ratings change once a month. |
| v5.0 – v5.2 | 2026-11-28 → 11-29 | The fixes of a second method review; ratings measured against the same companies bought without picking; the A-share Sell rebuilt. |
| v6.0 – v7.0 | 2026-12-06 → 12-08 | One valuation method per type of company, checked on companies it had never seen; every large company valued the way a research report values it. |
| v8.0 | 2026-12-19 | One ranking per market rates every company and fills 10 Buy, 10 Hold and 10 Sell. |
| v9.0 | 2026-12-24 | The valuation rebuilt: one value per company from five estimates weighted by how accurate each has been, one 12-month target and one rating, the same in the lists and the company report. Both reports rewritten. |
| v9.1 | 2026-12-26 | A stand-in for the day Nasdaq doesn't answer. |
| v10.0 | 2026-12-28 | A new valuation: each value is the average of three estimates, and a price is expected to close a third of its gap to the value in a year, so the returns shown are ones an investor can believe. The lists are the ten largest companies of each rating. The company report follows it, in a broker's tone. |
| v11.0 | 2026-12-31 | A more careful profit forecast: the value counts on half of the growth analysts forecast, on a little less after a boom, and in China and Hong Kong on what brokers said in the last 90 days. The company report shows both forecasts side by side. |

## Limitations

- **Free data has gaps.** A stock whose figures are missing or disagree between sources is dropped, not guessed.
- **Survivorship.** The history simulation has A-shares delisted since 2019 and some of HK's, but only today's US
  listings; the report states this, and the figures are on the optimistic side.
- **Single machine.** The scheduled setup is built for one Mac with one WeChat bot; it is not a hosted service.
- **Not advice.** The ratings come from a published-factor method applied mechanically. They don't know your
  situation, and the report never advises how to split your money between stocks, funds and bonds.

## License

No license has been chosen yet, so default copyright applies: you may read and fork the code on GitHub, but reuse
needs the author's permission. Please open an issue to ask.
