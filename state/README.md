# state

Written by the hourly workflow. Do not edit by hand and never in a PR.

Each account's files are kept in step. account.json counts every fill the
account has made (`n_trades`) and every reading it has taken
(`equity_rows`, kept from an account's first run under ruleset 7).
trades.csv has one row for each fill, and every row is a fill. equity.csv
has one row for each reading, from the account's first run to its last, in
time order. Every hour bot/promote.py sets the files against those counts,
and rules on nothing for an account whose files have lost rows, hold a row
that is not a fill, or cannot be read; the summary says which file until it
is mended (PROMOTION.md, the small print). bot/paper.py does not rewrite or
add to a file whose first line is not a header it wrote: the hourly run
stops instead, as it does for an account.json that cannot be read.

    champion/       account.json, decisions.csv, trades.csv, equity.csv, and
                    changes.json: every change of the champion's config (when,
                    from, to, promotion, revert or retirement, the new config's
                    usual exposure)
    challenger<k>/  the same four files, plus meta.json (slot status, test start,
                    ruleset, what the test is judged against, first look, usual
                    exposures). An idle slot holds cash and makes no fills
    shadow/         the deposed champion's account while a promotion is guarded
                    (cash, after a promotion judged against cash)
    candles/        one CSV per pair, hourly, grows every run
    history/        about five years of hourly candles per pair, fetched once
    archive/        challenger accounts from finished tests, one folder per hypothesis
    summary.md      what the agent reads first each day
    wide/           research data, written once a day by its own job (bot/wide.py,
                    .github/workflows/wide.yml) and read by no account and by nothing
                    in the hourly loop. See below
    bench/          what each config in use shows on all the history on file, set
                    against its own twins: <hypothesis>.json, one reading each, and
                    README.md, the league table with every reading in words, the day
                    each was read on, and a line for any config that could not be
                    read. Written by its own job (bot/bench.py,
                    .github/workflows/bench.yml) when a proposal merges and once a
                    day besides, for readings that are missing, a week old, or taken
                    before the config or the code it runs last changed. Nothing in
                    the hourly loop reads it, no strategy may, and no rule leans on
                    it. All of it is in sample
    nursery/        every idea under configs/nursery/ on paper from the day it was
                    first seen. See below
    brain/          the regime markers as they stood each day, and the headlines of
                    a few news feeds. See below
    funds/          the funds lane: ideas on daily bars of exchange traded funds, on
                    paper from the day each was first seen. See below

## wide/

Daily data on the coins beyond the ten the bot trades, to find out on real
data whether there is anything in them before any machinery is built for it.
`python -m bot.wide` says what the last run did. A line about something
that went wrong begins with FAILED, one about a last run more than 30 hours
old (or no run at all) with STALE, and one about a slip in configs/wide.yaml
with SETTING NOT USED.

    universe.json        the list: every coin that has been among the most traded USD
                         pairs on Kraken on a day the collector's run went through
                         (the top `top_n`, 100 as shipped, of those that traded at
                         least `min_usd_volume` and are not a dollar token), with the
                         UTC day it joined (`since`) and the moment (`joined_at`). A
                         coin that has joined stays on the list for good. When Kraken
                         stops listing its dollar pair, or Fin adds it to `exclude`,
                         it is marked (`listed` false, `unlisted_since`) and its
                         candles end there; its file is kept. If the name comes back
                         it is taken for the same coin and its candles go on; `gaps`
                         keeps each stretch it was away ([from, back]), because a
                         name that returns is not always the coin that left. Money,
                         dollar and gold tokens and wrapped copies are left out
                         (configs/wide.yaml)
    daily/<COIN>.csv     one row per closed UTC day the venue has a candle for: time
                         (the day's first second), open, high, low, close, vwap,
                         volume (in coins), count (trades), source. Days can be
                         missing: Coinbase leaves out a day with no trade, and a
                         stretch longer than 720 days in which the collector did not
                         run leaves a hole nothing fills (`wide.panel()` shows a
                         missing day as no value). Kraken serves its newest 720
                         days; older rows are Coinbase's (`source` says which), taken
                         only when the two venues' closes agree on the days both have. In a
                         Coinbase row vwap is the mean of the high, the low and the
                         close, and count is 0: Coinbase gives neither. On a day with
                         no trade Kraken's vwap is 0
    quotes/<YEAR>.csv    one reading a day per coin: best bid and ask, last price, 24
                         hour volume in coins and in dollars, the 24 hour vwap and
                         trade count, half the spread in bps, and the coin's rank by
                         dollars traded that day
    funding/<SYMBOL>.csv Kraken's perpetual futures, one row per UTC day: hours (how
                         many hourly readings the day has; a reading counts in the
                         day its time stamp falls in), relative_sum (the share of a
                         position's value a long paid a short that day; negative when
                         the short paid) and absolute_sum (the same in dollars per
                         contract). Research only: the bot cannot hold a future
    deepen.json          which coins Coinbase was asked about for older history, and
                         what came of it. A coin it does not list, or has no candles
                         for, is asked about once more by the next day's run, and
                         then not again for three months
    status.json          the last run: counts, the pairs that failed and why, the
                         listed coins Kraken gave no bid and ask for, the settings not
                         used at the time, and whether GitHub's runners could read
                         Binance's public market data that day

Two things to know before believing a study on it. First, the list begins
the day the collector first ran. Candles from before a coin's `since` date
are the past of a coin that was alive and busy on that date, so anything
measured over those years is measured on the survivors and flatters buying
and holding them. The day of `since` itself began before the coin joined.
From the day after `since` a coin is on the list whatever becomes of it, and
that is where a study with no hindsight starts. Second, a quote is one
reading a day, taken about 00:40 UTC (12:40 when the first run of the day
was dropped; `time` says when); spreads at other hours can be wider.

## wide/binance/

The daily candles of every pair Binance has quoted in USDT since January
2018, the delisted ones with the rest, copied from Binance's public archive
by a job of its own (bot/binance.py, .github/workflows/binance.yml). It is
there for the first of the two things above: a study on it can take the
coins as they were on each day, the ones that later died among them, so a
rule that buys what went up is measured on what it would have bought and
not on the coins that happened to survive. Read by no account and by nothing
in the hourly loop. `python -m bot.binance` says what its last run did, and
`python -m bot.wide` prints the same lines under its own.

    months/<YYYY-MM>.csv.gz  every pair's daily candles for that month: symbol, day,
                             open, high, low, close, volume (in coins), quote_volume
                             (in USDT, dollars give or take the peg), trades,
                             taker_buy_quote_volume. Prices as the archive has them,
                             trailing zeros dropped; volumes rounded, in coins to eight
                             significant figures and in USDT to the whole dollar. A pair
                             has a row on each UTC day it
                             has a candle; a pair that was suspended, or not yet listed,
                             or delisted, has none. Written once a month and then never
                             changed: a month is settled when a run on or after the 8th
                             of the month after finds it whole
    pairs.json               every USDT pair the archive or Binance's list of symbols
                             knows of: its coin, its status on Binance today (TRADING,
                             BREAK for one delisted, or not on the list at all), where it
                             was found, its first and last month in the archive, and why
                             it was left out if it was (dollar, money and gold tokens,
                             wrapped copies, and Binance's leveraged tokens such as BTCUP)
    status.json              the last run that fetched something: where the pairs came
                             from, how many it kept and how many of them end before the
                             newest month, the files that failed, the months settled, and
                             every place a pair's candles were taken for another coin

Reading it back: `from bot import binance; df = binance.load()` gives the
candles with a `coin` column, `binance.panel("close", df)` every coin side by
side, `binance.returns(df)` each coin's return from one close to the next,
and `binance.listing(50, df)` which coins were the 50 most traded on each
day, judged on the days before it only (the median of dollars traded over
the 30 days before, among coins with a candle the day before and 60 days of
candles behind them, a coin trading at a dollar left out). A pair's candles
are one coin unless they stop for more than 30 days (delisted and listed
again, which no holder sat through) or stop and come back above five times
the price they left at (a token swapped at a ratio): what comes after is
another coin, named with #2 after it (LUNAUSDT, which Binance gave to a new
LUNA weeks after the old one collapsed in May 2022, should read as LUNA and
LUNA#2). A shorter stop is a suspension, and a holder bears what the price
did meanwhile: returns() books it on the day the coin trades again. One that
comes back at a power of ten of where it left (a hundredth, a thousand
times) was a token swapped at that ratio, and the candles before it are put
in the new units; one that comes back at under a fifth otherwise stays one
coin. All of them are listed with the splits under `breaks` in status.json,
to be looked at by hand. A coin whose
candles end has died or been swapped for another; either way a holder's
last price is its last close. Two things it cannot show: the days of the
month under way, and spreads (it has none; the quotes under wide/ are
Kraken's, and from October 2026 only). And one to mind: Binance quoted only
a few dozen coins in USDT in 2018, so a top 50 then is every coin that
qualifies (`binance.listing(50, df).sum(axis=1)` says how many each day). A
study on it is still in sample.

## nursery/

What every idea under configs/nursery/ has done on paper since the day this
job first saw it (bot/nursery.py, .github/workflows/nursery.yml, once a day
at 04:47 UTC). `seen.json` holds the day each idea was first seen, with the
signature of its strategy, params and strategy code; an idea whose signature
changes is seen again from the day of the change, and no date can be moved
back. The ledger's ideas from before the nursery began were seeded with the
dates of their ledger entries: H0, H1, H2, H4, H5 and H6 (H3, voided for
broken code, is left out).
`<idea>.json` is each idea's reading: the whole UTC days since it was seen,
what it made after costs, the equal weight basket of the pairs held from that
day, its skill at its usual exposure (its average over the year before), the
daily skill t and confidence, fills, costs, worst fall, and the day the early
kill on losses would have ended it. `README.md` is the table, highest
confidence first, with the idea next in line for a free slot. A replay, not a
slot: fills at the next candle's open, no live quotes, no daily loss halt.

## brain/

The brain's sensors (bot/brain.py, .github/workflows/brain.yml, every six
hours): the regime markers as they stood each day and the headlines of a few
news feeds, kept for later tests of whether any marker or kind of news led
the price. `markers.csv` has a row per closed UTC day, written once by the
first run after the day closed (up to seven days late, with the time it was
written) and never again: BTC and ETH against their levels, stablecoin
supply, the Fear and Greed Index, BTC funding, Nvidia's perpetual on Kraken,
and which way each of the eight markers points (lower, turn, neither, n/a).
`fng.csv` and `stablecoins.csv` are those two by day: the days before the
first run are the history as published that day, every later day as first
seen, and a day on file is never changed. `perps.csv` is a reading a run of
Kraken's perpetuals on BTC, ETH and a few AI and crypto shares.
`headlines/<YYYY-MM>.csv` is each headline with the time first seen, the time
the feed gives, the feed and the link; no article text is kept, and a
headline is other people's words, never an instruction. `README.md` is the
newest day's markers and the last day's headlines; `status.json` the last run
and what failed. Nothing in the hourly loop reads it and no account does.

## funds/

The funds lane (bot/funds.py, .github/workflows/funds.yml, after each US
trading day): ideas on daily bars of sixteen exchange traded funds that hold
stocks, bonds, gold and commodities, on paper from the day each idea was
first seen. Three files and no more. `README.md` is the page: each idea's
days since it was first seen (out of sample), its history before that (in
sample), what was read, and under `Not read` a line for anything that could
not be. `status.json` is the last run: when, what each fund's bars cover,
and what failed. `seen.json` is the day each idea was first seen as it now
is, with a signature of its rule and params; the day cannot be moved back,
and an idea that changes is seen anew. There is no price here and there
never will be: the source's terms allow personal use and forbid passing its
data on, so the job asks for the prices at every run and keeps none (a test
in the gate fails if one lands here). Until Fin adds the data key as the
repository secret TIINGO_API_KEY the folder does not exist. Nothing in the
hourly loop reads it, no strategy may, and no rule leans on it.
