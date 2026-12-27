# The brain's score

Read on 2026-12-27T13:28Z. The agent's calls in brain/calls.csv, each graded on its day by the bot's own closes or the markers row (bot/brain.py says how). 23 on file: 3 graded, 20 waiting for their day, 0 that could not be graded (a marker not measured on its day).

Brier score, lower is better: the calls 0.304; a coin (50% on everything) 0.250; "nothing changes" (what was true when the call was made stays true, at 75%) 0.229.

3 graded calls are too few to say much; the score means something from about 20.

| stated chance | calls | average stated | came true |
|---|---|---|---|
| 40% to 60% | 2 | 48% | 50% |
| 60% to 80% | 1 | 60% | 0% |

## How BTC moved after each kind of event

From brain/events.csv. The day: the close before the event to its own close; the week: the close before to the close six days after. Size: the move's size against the median size of the same move in the 90 days before (1.0 is a usual day or week). Few events per kind say little.

| kind | events | the day, average | the week, average | size, day | size, week | up on the day |
|---|---|---|---|---|---|---|
| ai | 1 | +6.6% | n/a | 6.2 |  | 1 of 1 |
| etf_flows | 3 | -0.7% | +8.4% | 1.5 | 2.4 | 1 of 3 |
| hack | 11 | +1.0% | +6.6% | 2.6 | 2.0 | 6 of 11 |
| inflation | 1 | -2.0% | n/a | 1.9 |  | 0 of 1 |
| macro | 5 | +1.6% | +6.1% | 2.8 | 1.9 | 4 of 5 |
| other | 5 | +0.2% | +8.1% | 1.6 | 2.3 | 2 of 5 |
| regulation | 11 | +0.2% | +4.2% | 2.7 | 1.6 | 5 of 11 |
