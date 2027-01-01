# quantloop summary — generated 2027-01-01 15:10Z

Cost model: fee 10 bps + slippage 5 bps per side (~30 bps per round trip). Pairs: BTC, ETH, SOL, ADA, AVAX, LINK, XRP, DOGE, DOT, LTC. Paper only.

## Runs

- hours on record: 24 of the last 24, 168 of the last 168
- no hour in the last 7 days is without a decision
- this is the loop's own record. Missing candles are a different thing and are listed under Data; a clean Data section says nothing about whether the bot ran

## Fill cap

- since 2026-12-25 (today and the 7 UTC days before it): no buy stopped by the cap and no pair that filled 4 times or more in one UTC day, in any account read (the cap is 4 fills in one pair in one UTC day)

## Challenger slots

- challenger1: idle, holds cash (free for a hypothesis)
- challenger2: idle, holds cash (free for a hypothesis)
- challenger3: idle, holds cash (free for a hypothesis)
- challenger4: testing H6, judged against cash since 2026-10-15 23:10Z, day 77.7 of 120, 42.3 days until the verdict, first look passed (two look rule)
  so far: cash +0.00% (holds nothing) vs challenger4 -23.54% (max drawdown -28.22%, 77 fills)
  skill (net return minus the basket held at the strategy's usual exposure): cash +0.00% (holds nothing) vs challenger4 -1.28% (usual 0.53, this window 0.51); the rule compares on skill, daily edge t +0.08 over 78 days
  judged against cash: its drawdown guard is set against the equal weight basket's worst fall in the window, -50.04% so far
  trades: its 28 finished trades made -23.14% of its starting equity after costs (6 won, 22 lost, 19 of them closed by the daily loss halt or a strategy error), and a test that does not pass the rule is kept only when they have made money
  confidence: 8% that this is a real edge (every idea starts at 10%; the daily skill t is +0.08 over 78 days)
  market over the window: BTC -40.60%, equal weight basket of 10 pairs -42.17%, basket max drawdown -50%, basket realised vol 66% annualised
- free slots: challenger1, challenger2, challenger3
- shadow: none (no promotion within the last window)
- interim readings are not verdicts. A test is ruled on at its looks, day 60 and day 120, and before them only by an early kill
- a finished trade is a position the account left (sold down to a twentieth or less); one of its own is one the strategy chose to leave, not one the daily loss halt sold. A test that has finished none of its own is killed at its look; one that does not pass the rule is kept when its finished trades made money after costs (PROMOTION.md)
- confidence is the chance the strategy has a real edge, from the t of its daily skill over the whole test so far. It moves slowly on purpose: 60 days of data cannot say much (PROMOTION.md)

## champion: cash (cash)

the champion's config is cash: no config holds the title now, so a new test is judged against cash and this account holds nothing (what it held when its config became cash is sold at the hourly run after that)

params: {}

- equity 6,362.31 (started 10,000 at 2026-09-16 03:55Z), net -36.38% since start
- 24h +0.00%, 7d +0.00%, 30d -5.43%, max drawdown -49.13%
- fills 602 total, 0 in the last 7d
- costs 1,223.03 (fees 809.78 + slippage 413.25); gross pnl -2,414.66; cost coverage -1.97
- cash 6,362.31; positions: none
- last run 2027-01-01 15:10Z; halted today: False

last decisions (newest last):

- 2027-01-01 14:10Z SOL hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z ADA hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z AVAX hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z LINK hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z XRP hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z DOGE hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z DOT hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z LTC hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z BTC hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z ETH hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z SOL hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z ADA hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z AVAX hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z LINK hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z XRP hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z DOGE hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z DOT hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z LTC hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing

by pair (gross pnl at last mark, bps per round trip = gross / half of traded notional):

- ADA: 54 fills (24 buy / 30 sell), traded 64,884, gross pnl -275.20, -85 bps per round trip, avg half spread 2.1 bps
- AVAX: 65 fills (31 buy / 34 sell), traded 103,503, gross pnl -212.48, -41 bps per round trip, avg half spread 1.7 bps
- BTC: 49 fills (27 buy / 22 sell), traded 65,136, gross pnl -241.89, -74 bps per round trip, avg half spread 0.1 bps
- DOGE: 64 fills (33 buy / 31 sell), traded 77,059, gross pnl -499.07, -130 bps per round trip, avg half spread 0.9 bps
- DOT: 63 fills (30 buy / 33 sell), traded 85,221, gross pnl -424.68, -100 bps per round trip, avg half spread 2.4 bps
- ETH: 52 fills (25 buy / 27 sell), traded 65,390, gross pnl -257.04, -79 bps per round trip, avg half spread 0.2 bps
- LINK: 71 fills (35 buy / 36 sell), traded 109,568, gross pnl -577.63, -105 bps per round trip, avg half spread 2.0 bps
- LTC: 60 fills (29 buy / 31 sell), traded 77,250, gross pnl +399.37, +103 bps per round trip, avg half spread 1.7 bps
- SOL: 60 fills (30 buy / 30 sell), traded 81,585, gross pnl -222.53, -55 bps per round trip, avg half spread 0.6 bps
- XRP: 64 fills (31 buy / 33 sell), traded 80,182, gross pnl -103.50, -26 bps per round trip, avg half spread 0.5 bps

last fills:

- 2026-12-03 00:10Z buy DOGE 708 @ 0.0576782 fee 0.71 slip 0.35 (half spread 0.1 bps)
- 2026-12-03 00:10Z buy DOT 685 @ 0.657731 fee 0.69 slip 0.35 (half spread 3.0 bps)
- 2026-12-03 05:10Z sell ETH 1,652 @ 1643.74 fee 1.65 slip 0.83 (half spread 0.0 bps)
- 2026-12-03 06:10Z sell AVAX 1,588 @ 6.10378 fee 1.59 slip 0.97 (half spread 4.1 bps)
- 2026-12-03 06:10Z sell DOGE 1,596 @ 0.0555759 fee 1.60 slip 0.80 (half spread 2.5 bps)
- 2026-12-03 06:10Z sell DOT 1,588 @ 0.632673 fee 1.59 slip 0.95 (half spread 3.9 bps)
- 2026-12-03 16:10Z buy DOT 1,604 @ 0.656178 fee 1.60 slip 0.80 (half spread 0.8 bps)
- 2026-12-04 00:11Z sell DOT 1,553 @ 0.634982 fee 1.55 slip 0.78 (half spread 1.6 bps)

## challenger1: cash (cash)

params: {}

- equity 10,000.00 (started 10,000 at 2026-11-14 05:10Z), net +0.00% since start
- 24h +0.00%, 7d +0.00%, 30d +0.00%, max drawdown 0.00%
- fills 0 total, 0 in the last 7d
- costs 0.00 (fees 0.00 + slippage 0.00); gross pnl 0.00; cost coverage n/a
- cash 10,000.00; positions: none
- last run 2027-01-01 15:10Z; halted today: False

last decisions (newest last):

- 2027-01-01 14:10Z SOL hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z ADA hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z AVAX hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z LINK hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z XRP hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z DOGE hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z DOT hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z LTC hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z BTC hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z ETH hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z SOL hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z ADA hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z AVAX hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z LINK hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z XRP hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z DOGE hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z DOT hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z LTC hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing

## challenger2: cash (cash)

params: {}

- equity 10,000.00 (started 10,000 at 2026-11-05 15:25Z), net +0.00% since start
- 24h +0.00%, 7d +0.00%, 30d +0.00%, max drawdown 0.00%
- fills 0 total, 0 in the last 7d
- costs 0.00 (fees 0.00 + slippage 0.00); gross pnl 0.00; cost coverage n/a
- cash 10,000.00; positions: none
- last run 2027-01-01 15:10Z; halted today: False

last decisions (newest last):

- 2027-01-01 14:10Z SOL hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z ADA hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z AVAX hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z LINK hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z XRP hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z DOGE hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z DOT hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z LTC hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z BTC hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z ETH hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z SOL hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z ADA hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z AVAX hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z LINK hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z XRP hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z DOGE hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z DOT hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z LTC hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing

## challenger3: cash (cash)

params: {}

- equity 10,000.00 (started 10,000 at 2026-12-05 00:10Z), net +0.00% since start
- 24h +0.00%, 7d +0.00%, 30d +0.00%, max drawdown 0.00%
- fills 0 total, 0 in the last 7d
- costs 0.00 (fees 0.00 + slippage 0.00); gross pnl 0.00; cost coverage n/a
- cash 10,000.00; positions: none
- last run 2027-01-01 15:10Z; halted today: False

last decisions (newest last):

- 2027-01-01 14:10Z SOL hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z ADA hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z AVAX hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z LINK hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z XRP hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z DOGE hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z DOT hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 14:10Z LTC hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z BTC hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z ETH hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z SOL hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z ADA hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z AVAX hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z LINK hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z XRP hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z DOGE hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z DOT hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing
- 2027-01-01 15:10Z LTC hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | cash: holds nothing

## challenger4: relative_reversion (H6)

params: {"entry_z": 2.0, "exit_z": 0.25, "max_weight": 0.25, "ratio_hours": 720, "target_vol_annual": 0.3, "vol_lookback_hours": 168}

- equity 7,643.10 (started 10,000 at 2026-10-13 17:26Z), net -23.57% since start
- 24h +0.15%, 7d -0.57%, 30d -2.16%, max drawdown -28.22%
- fills 77 total, 2 in the last 7d
- costs 180.65 (fees 117.56 + slippage 63.08); gross pnl -2,176.26; cost coverage -12.05
- cash 3,848.02; positions: DOGE 41259.9, XRP 2529.22
- last run 2027-01-01 15:10Z; halted today: False

last decisions (newest last):

- 2027-01-01 14:10Z SOL hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | flat: ratio to BTC z -0.46 not below -2.0
- 2027-01-01 14:10Z ADA hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | flat: ratio to BTC z -0.34 not below -2.0
- 2027-01-01 14:10Z AVAX hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | flat: ratio to BTC z -1.09 not below -2.0
- 2027-01-01 14:10Z LINK hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | flat: ratio to BTC z -0.86 not below -2.0
- 2027-01-01 14:10Z XRP hold target 0.25 (held 0.25) — hold: weight change +0.003 below threshold 0.05 | stay long: ratio to BTC z -2.44 vs 720h mean (entry -2.0, exit -0.25); vol 41% -> weigh...
- 2027-01-01 14:10Z DOGE hold target 0.25 (held 0.25) — hold: weight change -0.001 below threshold 0.05 | stay long: ratio to BTC z -1.97 vs 720h mean (entry -2.0, exit -0.25); vol 48% -> weigh...
- 2027-01-01 14:10Z DOT hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | flat: ratio to BTC z -0.85 not below -2.0
- 2027-01-01 14:10Z LTC hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | flat: ratio to BTC z -0.25 not below -2.0
- 2027-01-01 15:10Z BTC hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | flat: BTC is the yardstick and is not held
- 2027-01-01 15:10Z ETH hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | flat: ratio to BTC z +1.22 not below -2.0
- 2027-01-01 15:10Z SOL hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | flat: ratio to BTC z -0.37 not below -2.0
- 2027-01-01 15:10Z ADA hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | flat: ratio to BTC z -0.32 not below -2.0
- 2027-01-01 15:10Z AVAX hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | flat: ratio to BTC z -1.03 not below -2.0
- 2027-01-01 15:10Z LINK hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | flat: ratio to BTC z -0.90 not below -2.0
- 2027-01-01 15:10Z XRP hold target 0.25 (held 0.25) — hold: weight change +0.003 below threshold 0.05 | stay long: ratio to BTC z -2.35 vs 720h mean (entry -2.0, exit -0.25); vol 41% -> weigh...
- 2027-01-01 15:10Z DOGE hold target 0.25 (held 0.25) — hold: weight change +0.000 below threshold 0.05 | stay long: ratio to BTC z -1.92 vs 720h mean (entry -2.0, exit -0.25); vol 49% -> weigh...
- 2027-01-01 15:10Z DOT hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | flat: ratio to BTC z -0.78 not below -2.0
- 2027-01-01 15:10Z LTC hold target 0.00 (held 0.00) — hold: weight change +0.000 below threshold 0.05 | flat: ratio to BTC z -0.25 not below -2.0

by pair (gross pnl at last mark, bps per round trip = gross / half of traded notional):

- ADA: 5 fills (3 buy / 2 sell), traded 7,243, gross pnl -292.12, -807 bps per round trip, avg half spread 3.8 bps
- AVAX: 5 fills (3 buy / 2 sell), traded 7,243, gross pnl -155.50, -429 bps per round trip, avg half spread 3.3 bps
- DOGE: 10 fills (5 buy / 5 sell), traded 15,578, gross pnl -509.26, -654 bps per round trip, avg half spread 1.4 bps, open 41259.9
- DOT: 10 fills (5 buy / 5 sell), traded 15,281, gross pnl +31.39, +41 bps per round trip, avg half spread 3.5 bps
- ETH: 12 fills (6 buy / 6 sell), traded 16,476, gross pnl -613.52, -745 bps per round trip, avg half spread 0.7 bps
- LINK: 5 fills (3 buy / 2 sell), traded 8,173, gross pnl +207.92, +509 bps per round trip, avg half spread 2.0 bps
- LTC: 7 fills (3 buy / 4 sell), traded 12,296, gross pnl +84.38, +137 bps per round trip, avg half spread 1.6 bps
- SOL: 12 fills (5 buy / 7 sell), traded 18,884, gross pnl -572.56, -606 bps per round trip, avg half spread 0.9 bps
- XRP: 11 fills (5 buy / 6 sell), traded 16,391, gross pnl -356.98, -436 bps per round trip, avg half spread 0.9 bps, open 2529.22

last fills:

- 2026-11-21 22:10Z buy DOT 1,918 @ 0.645473 fee 1.92 slip 0.96 (half spread 2.3 bps)
- 2026-11-24 06:10Z sell LTC 2,039 @ 41.8191 fee 2.04 slip 1.02 (half spread 2.4 bps)
- 2026-12-02 15:10Z sell DOT 1,980 @ 0.666367 fee 1.98 slip 0.99 (half spread 1.5 bps)
- 2026-12-03 10:10Z sell ETH 1,794 @ 1538.03 fee 1.79 slip 0.90 (half spread 0.6 bps)
- 2026-12-09 18:10Z buy DOT 1,598 @ 0.536407 fee 1.60 slip 0.92 (half spread 3.7 bps)
- 2026-12-10 05:10Z sell DOT 1,624 @ 0.545177 fee 1.62 slip 0.81 (half spread 0.9 bps)
- 2026-12-28 17:10Z buy XRP 1,922 @ 0.759815 fee 1.92 slip 0.96 (half spread 0.3 bps)
- 2026-12-30 16:10Z buy DOGE 1,913 @ 0.0463734 fee 1.91 slip 0.96 (half spread 1.3 bps)

## Data

live candles (Kraken, grows hourly) and history (Coinbase backfill, for backtests):

- BTC: live 3300 candles, 2026-08-17 03:00Z to 2027-01-01 14:00Z, missing hours in last 7d: 0; history 42610 candles from 2021-10-06; avg half spread last 7d 0.0 bps
- ETH: live 3300 candles, 2026-08-17 03:00Z to 2027-01-01 14:00Z, missing hours in last 7d: 0; history 42610 candles from 2021-10-06; avg half spread last 7d 0.2 bps
- SOL: live 3300 candles, 2026-08-17 03:00Z to 2027-01-01 14:00Z, missing hours in last 7d: 0; history 42608 candles from 2021-10-06; avg half spread last 7d 0.9 bps
- ADA: live 3300 candles, 2026-08-17 03:00Z to 2027-01-01 14:00Z, missing hours in last 7d: 0; history 42608 candles from 2021-10-06; avg half spread last 7d 2.6 bps
- AVAX: live 3300 candles, 2026-08-17 03:00Z to 2027-01-01 14:00Z, missing hours in last 7d: 0; history 42609 candles from 2021-10-06; avg half spread last 7d 1.9 bps
- LINK: live 3300 candles, 2026-08-17 03:00Z to 2027-01-01 14:00Z, missing hours in last 7d: 0; history 42608 candles from 2021-10-06; avg half spread last 7d 1.7 bps
- XRP: live 3272 candles, 2026-08-18 07:00Z to 2027-01-01 14:00Z, missing hours in last 7d: 0; history 27145 candles from 2023-07-13; avg half spread last 7d 0.4 bps
- DOGE: live 3272 candles, 2026-08-18 07:00Z to 2027-01-01 14:00Z, missing hours in last 7d: 0; history 42636 candles from 2021-10-06; avg half spread last 7d 0.6 bps
- DOT: live 3272 candles, 2026-08-18 07:00Z to 2027-01-01 14:00Z, missing hours in last 7d: 0; history 42636 candles from 2021-10-06; avg half spread last 7d 1.8 bps
- LTC: live 3272 candles, 2026-08-18 07:00Z to 2027-01-01 14:00Z, missing hours in last 7d: 0; history 42636 candles from 2021-10-06; avg half spread last 7d 1.7 bps
