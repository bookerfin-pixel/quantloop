# The brain's score

Read on 2026-12-17T22:10Z. The agent's calls in brain/calls.csv, each graded on its day by the bot's own closes or the markers row (bot/brain.py says how). 5 on file: 0 graded, 5 waiting for their day, 0 that could not be graded (a marker not measured on its day).

No call has reached its day yet.

## How BTC moved after each kind of event

From brain/events.csv. The day: the close before the event to its own close; the week: the close before to the close six days after. Size: the move's size against the median size of the same move in the 90 days before (1.0 is a usual day or week). Few events per kind say little.

| kind | events | the day, average | the week, average | size, day | size, week | up on the day |
|---|---|---|---|---|---|---|
| etf_flows | 1 | -0.6% | n/a | 0.6 |  | 0 of 1 |
| hack | 2 | -1.9% | n/a | 1.9 |  | 0 of 2 |
| macro | 1 | -3.2% | n/a | 3.2 |  | 0 of 1 |
| other | 1 | -0.6% | n/a | 0.6 |  | 0 of 1 |
| regulation | 3 | -2.8% | n/a | 2.7 |  | 0 of 3 |
