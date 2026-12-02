# The brain's calls and events

The daily agent's half of the brain (CLAUDE.md, the daily procedure; bot/brain.py is the other half).

`calls.csv`: a call is what will be true on a given day, and the chance the agent gives it. One line each:
`id,made,subject,test,level,by,p,why`. id is the next C number; made is the UTC day it was written; subject is
BTC or ETH (test `above` or `below` a price `level`, judged by Kraken's close on the day `by`) or one of the
regime markers m1 to m8 (test `lower`, `turn` or `neither`, no level, judged by state/brain/markers.csv on `by`);
p is the chance it comes true, 0.01 to 0.99; why is the reason in one line, under 300 characters.

`events.csv`: an event the day's headlines reported: `day,kind,note,source`, kind one of fed, inflation, jobs,
etf_flows, hack, listing, regulation, ai, macro, other; the note in the agent's own words.

Both files are only ever added to: the gate's fifth check (gate/check_calls.py) refuses a change to a line already
there, so every call on file was written before its outcome. The brain's job grades the calls and measures BTC
around each kind of event, in state/brain/SCORE.md.
