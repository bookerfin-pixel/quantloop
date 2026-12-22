# The brain's score

Read on 2026-12-22T00:43Z. The agent's calls in brain/calls.csv, each graded on its day by the bot's own closes or the markers row (bot/brain.py says how). 12 on file: 0 graded, 12 waiting for their day, 0 that could not be graded (a marker not measured on its day).

No call has reached its day yet.

## How BTC moved after each kind of event

From brain/events.csv. The day: the close before the event to its own close; the week: the close before to the close six days after. Size: the move's size against the median size of the same move in the 90 days before (1.0 is a usual day or week). Few events per kind say little.

| kind | events | the day, average | the week, average | size, day | size, week | up on the day |
|---|---|---|---|---|---|---|
| etf_flows | 1 | -0.6% | n/a | 0.6 |  | 0 of 1 |
| hack | 6 | +0.5% | -1.5% | 2.1 | 0.4 | 3 of 6 |
| macro | 4 | +0.9% | -1.5% | 2.4 | 0.4 | 3 of 4 |
| other | 3 | +1.4% | n/a | 1.7 |  | 2 of 3 |
| regulation | 6 | -1.0% | -2.5% | 2.2 | 0.7 | 2 of 6 |
