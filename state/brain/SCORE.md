# The brain's score

Read on 2026-12-22T14:12Z. The agent's calls in brain/calls.csv, each graded on its day by the bot's own closes or the markers row (bot/brain.py says how). 14 on file: 0 graded, 14 waiting for their day, 0 that could not be graded (a marker not measured on its day).

No call has reached its day yet.

## How BTC moved after each kind of event

From brain/events.csv. The day: the close before the event to its own close; the week: the close before to the close six days after. Size: the move's size against the median size of the same move in the 90 days before (1.0 is a usual day or week). Few events per kind say little.

| kind | events | the day, average | the week, average | size, day | size, week | up on the day |
|---|---|---|---|---|---|---|
| etf_flows | 2 | -1.8% | n/a | 1.7 |  | 0 of 2 |
| hack | 7 | -0.0% | -1.5% | 2.2 | 0.4 | 3 of 7 |
| macro | 4 | +0.9% | -1.5% | 2.4 | 0.4 | 3 of 4 |
| other | 3 | +1.4% | n/a | 1.7 |  | 2 of 3 |
| regulation | 7 | -1.3% | -2.5% | 2.3 | 0.7 | 2 of 7 |
