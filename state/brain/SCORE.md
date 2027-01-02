# The brain's score

Read on 2027-01-02T06:34Z. The agent's calls in brain/calls.csv, each graded on its day by the bot's own closes or the markers row (bot/brain.py says how). 32 on file: 6 graded, 26 waiting for their day, 0 that could not be graded (a marker not measured on its day).

Brier score, lower is better: the calls 0.300; a coin (50% on everything) 0.250; "nothing changes" (what was true when the call was made stays true, at 75%) 0.229.

6 graded calls are too few to say much; the score means something from about 20.

| stated chance | calls | average stated | came true |
|---|---|---|---|
| 20% to 40% | 2 | 25% | 50% |
| 40% to 60% | 3 | 45% | 67% |
| 60% to 80% | 1 | 60% | 0% |

## How BTC moved after each kind of event

From brain/events.csv. The day: the close before the event to its own close; the week: the close before to the close six days after. Size: the move's size against the median size of the same move in the 90 days before (1.0 is a usual day or week). Few events per kind say little.

| kind | events | the day, average | the week, average | size, day | size, week | up on the day |
|---|---|---|---|---|---|---|
| ai | 1 | +6.6% | +8.8% | 6.2 | 2.7 | 1 of 1 |
| etf_flows | 7 | -0.6% | +4.9% | 1.8 | 1.4 | 2 of 7 |
| fed | 2 | +4.0% | n/a | 3.1 |  | 2 of 2 |
| hack | 15 | +0.5% | +5.1% | 2.4 | 1.8 | 7 of 15 |
| inflation | 1 | -2.0% | +0.1% | 1.9 | 0.0 | 0 of 1 |
| macro | 7 | +0.9% | +6.1% | 2.2 | 1.9 | 4 of 7 |
| other | 7 | +0.0% | +3.9% | 1.2 | 1.7 | 2 of 7 |
| regulation | 12 | -0.0% | +4.2% | 2.6 | 1.5 | 5 of 12 |
