# quantloop

A paper trading bot that is allowed to improve itself, inside rules it cannot
change. Crypto spot, ten liquid USD pairs, hourly decisions, real market data
and live spreads, modelled Binance fees. No exchange keys, no live orders, by
construction.

## The loop

1. **Every hour** (`bot.yml`): pull Kraken candles and live quotes, run the
   champion config, every challenger slot config and (after a
   promotion) the shadow against their own paper accounts, log every
   decision with its reason and the observed spread, commit the state to
   this repo. Fills pay the larger of a 5 bps floor and the real half
   spread plus 2 bps impact, on top of a 10 bps Binance taker fee.
2. **Every day at 08:00 Brisbane** (`agent.yml`): Claude Code reads the
   state, the ledger, the findings and the backlog, and either proposes one
   hypothesis into a free slot (a change to `configs/challenger<k>.yaml` and
   maybe `bot/strategy.py`, with a ledger entry) or, if every slot is busy,
   reviews the logs and writes a note. Its commit becomes a pull request.
3. **The gate** (`gate.yml`, run from `main` so the PR cannot alter it):
   no protected file touched, no order placement or credential code added,
   a complete ledger entry, tests green, and a backtest of the changed slot
   over the last year with the live cost model that clears regime
   independent sanity bounds (no fees treadmill, enough trades to judge,
   drawdown no worse than the larger of 30% and three quarters of the
   market's own). In sample profit is reported, never required; alpha is
   judged prospectively. Pass: merged automatically. Fail: closed
   automatically with the reason, which the agent reads next time.
4. **The test**: the next hourly run sees the new slot config and starts a
   prospective test, champion and challenger on the same live data. From
   ruleset 8 (Fin, 2026-10-08) the old champion H0 is retired and the
   champion's title is cash: a test that begins while no config holds it is
   judged against cash, which makes nothing, and an idle slot holds cash.
   The tests that began against H0 are judged by the rules they began
   under, with what cash would make of them measured beside.
   `bot/promote.py` rules by fixed rules in `configs/risk.yaml`, set out in
   `PROMOTION.md`. A test ends one of three ways. Killed: it finished no
   trade of its own (buying and holding shows nothing), or it did not pass
   the rule and its trades are not of value (in the main, its finished
   trades lost money). Unproven: it was kept and is short of proof; the
   slot is freed all the same. Promoted: the slot's config becomes the
   champion. Day 60 is a first look: a test that passes the rule, or whose
   trades are of value, gets 60 more days, and one that passes with a daily
   skill t of 2.0 is promoted there. Day 120 is the verdict on the whole
   test. A challenger that has lost more than 15% since it began, and more
   than the market has, is killed early.
   Verdict appended to `LEDGER.md` with the realised gross bps per round
   trip next to the number the hypothesis predicted, what the market did
   over the window and a confidence figure, slot reset to cash and free.
   After a promotion the deposed config (or cash, for a test judged against
   cash) keeps running as a shadow for 60 days; if it beats the new
   champion the promotion is reverted. Four tests run at once, about 18
   verdicts a year.
   The agent also runs small experiments
   (`hypotheses/experiments.csv`): its guess is merged before the
   result can be, and each family of ideas gets five looks before it
   needs Fin to reopen it.
5. **The synthesis**: `FINDINGS.md` is the distilled version of the ledger,
   kept by the agent: what is confirmed, what one verdict suggests, what was
   killed and why, how well the cost arithmetic predicted reality, what
   history says of each idea, and what is still open. That file is the
   product; the champion is a by product. It is kept short enough to read
   whole every day (under 30,000 characters). How the rules, the engine and
   the bench were measured is in `MACHINERY.md`, which only Fin's patches
   change.

The agent chooses what to try. The rules, costs, limits and the exam are
in files the agent cannot touch (`PROTECTED.txt`). Fin edits those by hand.

## Why it is shaped like this

Fin's first bot (2025, real money) died of two things: a short horizon
strategy whose gross edge was smaller than Binance's fees, and machinery
built before there was any evidence to calibrate it. So here the cost model
is the first class citizen (one function serves the paper account and the
backtest), every hypothesis must state its expected gross bps per round trip
against the ~30 bps cost, nothing is promoted without a minimum number of
fills, and the champion's equity curve is never reset. Backtests are treated
as plausibility checks; only the prospective window counts.

## Layout

    bot/            data, strategy (agent editable), paper account, risk, run, backtest, promote, shadow, report,
                    wide (the research data collector), binance (the history of every coin Binance has
                    quoted in USDT, the dead with the living), bench (what a config shows on history,
                    set against its own twins), widebench (the same for a book that chooses among many
                    coins, on the Binance history) and nursery (every idea on paper from the day it was
                    first seen), all five apart from the hourly loop
    configs/        risk.yaml (protected), champion.yaml (protected), challenger1..4.yaml (agent edits, one per PR),
                    nursery/ (ideas on paper without a slot; the agent adds them, one per PR)
    gate/           the three checks the PR must pass
    tests/          gate/ is protected; the rest the agent may extend
    state/          accounts, decisions, trades, equity curves, live candle cache, five year history, summary.md
                    state/wide/ is research data on the coins beyond the ten the bot trades: daily candles,
                    bid and ask, funding. Collected once a day by its own job (bot/wide.py), read by no account.
                    state/wide/binance/ is the daily candles of every pair Binance has quoted in USDT since
                    2018, delisted ones included, a month at a time (bot/binance.py), read by no account
                    state/bench/ is the bench's reading of every config in use, and its league table
                    (README.md there). Taken by its own job (bot/bench.py) when a proposal merges and
                    once a day besides. In sample, all of it
    LEDGER.md       every hypothesis and its verdict, never edited backwards
    PROMOTION.md    how a strategy becomes champion, and what real money would take (protected)
    FINDINGS.md     the distilled state of knowledge, kept current by the agent (under 30,000 characters)
    MACHINERY.md    what was measured about the rules, the engine and the bench (protected)
    hypotheses/     the backlog the agent draws from
    notes/          daily observations when the slot is busy
    CLAUDE.md       the agent's operating manual
    PROTECTED.txt   what the agent may not change

## Running it yourself

With Python 3.12 or newer (the version every workflow runs; requirements.txt pins versions that need it):

    pip install -r requirements.txt
    python -m pytest tests -q
    QUANTLOOP_FAKE_DATA=1 python -m bot.run          # synthetic data, no network
    python -m bot.backtest --config configs/challenger1.yaml
    python -m bot.slot
    python -m bot.report && cat state/summary.md
    python -m bot.wide                               # what the wide data collector last did (it only reads)
    python -m bot.binance                            # what the Binance history job last did (it only reads)
    python -m bot.widebench --spec strongest,5,30,7,0,50    # a book choosing among many coins, with and without the dead
    python -m bot.nursery                            # every idea on paper from the day it was first seen (five minutes or more)
    python -m bot.funds                              # the funds lane's page: ideas on daily bars of funds (it only reads)
    python -m bot.bench --all --quick                # the champion and every slot on five years of history (a quarter of an hour or more)
    python -m bot.bench --config configs/challenger1.yaml   # one config's whole reading (a dozen replays: half an hour or more)

## Setup (once)

- Repo secret `CLAUDE_CODE_OAUTH_TOKEN` (from `claude setup-token`, Pro/Max)
  or `ANTHROPIC_API_KEY`. Without one the agent job fails at its first step.
- Optional repo variables: `AGENT_MODEL` (model alias for the agent),
  `AGENT_MAX_BUDGET_USD` (per run cap; only meaningful with an API key).
- For the funds lane (`bot/funds.py`), repo secret `TIINGO_API_KEY`: a free
  key from tiingo.com, made by you and pasted into Settings, Secrets and
  variables, Actions, New repository secret. It is never written in this
  repo; the funds job reads it from its environment and keeps no price,
  because the free plan's terms forbid passing the data on. Without it the
  job says so and does nothing.
- Actions must be enabled. `bot.yml` and `agent.yml` can also be run by hand
  from the Actions tab.

## Changing the rules

Edit the protected file on `main` directly (or in a PR you merge yourself;
the gate runs read only on human PRs and will report the protected paths, that
is expected). To pause the whole thing, disable the workflows in the
Actions tab. To pause only the agent, disable `agent.yml`; the paper accounts
keep running. `wide.yml` and `binance.yml` only gather research data and
`bench.yml` only takes readings on history; disabling any of them stops
nothing else.

## Going live

There is deliberately no path from this repo to a live order. The agent is
forbidden from writing one and the gate greps for it. `PROMOTION.md` lists
what a champion must show before real money is worth discussing (rule 2).
Meeting it starts a conversation with Fin, nothing more: the live version is
his decision and a separate piece of code, written and reviewed by a person,
with its own risk limits.

## Costs

Public repo: Actions minutes are free. The hourly bot job takes about a
minute; the agent job a few minutes plus the model's usage against Fin's
subscription (or the API key). The wide data job takes a few minutes once
a day and adds about 13 MB to the repo in its first days (five years of
daily candles for about a hundred coins), then about 20 kB a day. The
Binance history job asks nothing on most days; its first run fetches some
30,000 small files from Binance's archive in a quarter of an hour or so and
adds about 30 MB to the repo (eight years of daily candles of some 700
pairs, the dead with the living), and after that each month adds about half
a megabyte, fetched between the 3rd and the 8th of the month after. The bench
job stops in under a minute when every reading is current. A new proposal
costs it from a quarter of an hour to three quarters. Once a week, and
after any change to the code a replay runs (the strategy a config uses,
or the engine), it takes those readings again: all five configs is from
one hour to four, by how heavy the strategies are. It stops itself after
four hours, keeps what it has read and takes the rest the next time.
