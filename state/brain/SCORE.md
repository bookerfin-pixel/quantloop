# The brain's score

Read on 2026-12-26T06:01Z. The agent's calls in brain/calls.csv, each graded on its day by the bot's own closes or the markers row (bot/brain.py says how). 21 on file: 2 graded, 19 waiting for their day, 0 that could not be graded (a marker not measured on its day).

Brier score, lower is better: the calls 0.331; a coin (50% on everything) 0.250; "nothing changes" (what was true when the call was made stays true, at 75%) 0.312.

2 graded calls are too few to say much; the score means something from about 20.

| stated chance | calls | average stated | came true |
|---|---|---|---|
| 40% to 60% | 1 | 45% | 100% |
| 60% to 80% | 1 | 60% | 0% |

## How BTC moved after each kind of event

From brain/events.csv. The day: the close before the event to its own close; the week: the close before to the close six days after. Size: the move's size against the median size of the same move in the 90 days before (1.0 is a usual day or week). Few events per kind say little.

| kind | events | the day, average | the week, average | size, day | size, week | up on the day |
|---|---|---|---|---|---|---|
| ai | 1 | +6.6% | n/a | 6.2 |  | 1 of 1 |
| etf_flows | 3 | -0.7% | +8.4% | 1.5 | 2.4 | 1 of 3 |
| hack | 10 | +1.2% | +7.0% | 2.7 | 2.1 | 6 of 10 |
| inflation | 1 | -2.0% | n/a | 1.9 |  | 0 of 1 |
| macro | 5 | +1.6% | +6.1% | 2.8 | 1.9 | 4 of 5 |
| other | 4 | +0.5% | +8.1% | 1.7 | 2.3 | 2 of 4 |
| regulation | 11 | +0.2% | +4.0% | 2.7 | 1.7 | 5 of 11 |
