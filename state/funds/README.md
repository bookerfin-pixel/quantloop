# The funds lane

Read on 2026-12-26T08:48Z, on daily bars to 2026-12-25. Research only: no account trades on this, no rule leans on it and nothing is promoted from here (bot/funds.py says how each figure is made). Prices are adjusted for splits and dividends, a decision taken on a close is filled at the next open, every fill pays 5 bps of what is traded, and idle cash earns the return of BIL, a Treasury bill fund. The prices themselves are not kept here: the source's terms forbid passing them on.

## On paper since first seen

Out of sample: the idea had not seen these days when it was written down. The basket is the idea's own funds at its own weights, bought once and never set back. Skill is what the idea made less its usual share of the basket.

| idea | what it is | first seen | days | net | basket | skill | daily skill t | fills | worst fall | holds now |
|---|---|---|---|---|---|---|---|---|---|---|
| F1 | slow trend on each of the sixteen funds | 2026-12-23 | 2 | +0.2% | +0.5% | -0.2% | -1.00 | 0 | +0.0% | DBC 7%, EEM 7%, EFA 6%, HYG 5%, IWM 6%, QQQ 7%, SPY 6%, USO 6%, UUP 7%, VNQ 6% |
| F2 | constant mix: a third each in stocks, bonds and gold | 2026-12-23 | 2 | +0.4% | +0.5% | -0.1% | -1.00 | 0 | +0.0% | GLD 27%, IEF 37%, SPY 37% |
| F3 | the same mix, each third held only while its trend is up | 2026-12-23 | 2 | +0.3% | +0.6% | -0.1% | -1.00 | 0 | +0.0% | SPY 33% |
| F4 | yardstick: the S&P 500 fund, bought once and held | 2026-12-23 | 2 | +0.8% | +0.8% | +0.0% | +1.00 | 0 | +0.0% | SPY 100% |
| F5 | yardstick: 60% stocks and 40% Treasuries, set back by the band | 2026-12-23 | 2 | +0.5% | +0.7% | -0.2% | -1.00 | 0 | +0.0% | IEF 39%, SPY 61% |

## On history before that

In sample: an idea was written with this history in view, so it can show that an idea has nothing and never that it has something. Sharpe is the yearly return over cash for each unit of risk.

| idea | from | years | net a year | Sharpe | worst fall | in the market | fills a year | costs a year | basket a year | basket Sharpe | basket worst fall | net a year at double costs |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F1 | 2008-06-02 | 18.5 | +5.4% | 0.57 | -12.6% | 72% | 92.2 | 0.28% | +6.7% | 0.50 | -31.4% | +5.1% |
| F2 | 2007-06-04 | 19.5 | +8.2% | 0.74 | -19.6% | 99% | 1.9 | 0.01% | +8.1% | 0.67 | -20.3% | +8.2% |
| F3 | 2008-06-02 | 18.5 | +6.3% | 0.70 | -11.2% | 72% | 14.8 | 0.22% | +8.2% | 0.69 | -19.3% | +6.1% |
| F4 | 2008-06-02 | 18.5 | +11.4% | 0.58 | -50.7% | 100% | 0.1 | 0.00% | +11.4% | 0.58 | -50.7% | +11.4% |
| F5 | 2008-06-02 | 18.5 | +8.5% | 0.65 | -30.2% | 100% | 2.2 | 0.01% | +9.2% | 0.68 | -25.9% | +8.5% |

F1 by year, the idea then its basket: 2008 -7% -21%; 2009 +3% +16%; 2010 +16% +18%; 2011 -2% +4%; 2012 +7% +9%; 2013 +8% -0%; 2014 +3% +6%; 2015 -1% -2%; 2016 -0% +8%; 2017 +10% +13%; 2018 -5% -4%; 2019 +12% +21%; 2020 +8% +18%; 2021 +10% +13%; 2022 -1% -19%; 2023 +4% +20%; 2024 +9% +14%; 2025 +17% +23%; 2026 +12% +2%.

F1 at lookbacks either side of its own (net a year, Sharpe, worst fall): 126 days +5.8% 0.64 -10%; 189 days +5.0% 0.53 -12%; 378 days +6.1% 0.64 -12%.

F2 by year, the idea then its basket: 2007 +10% +10%; 2008 -4% -3%; 2009 +15% +12%; 2010 +18% +20%; 2011 +10% +10%; 2012 +9% +7%; 2013 -2% -9%; 2014 +7% +6%; 2015 -2% -3%; 2016 +7% +7%; 2017 +13% +13%; 2018 -2% -2%; 2019 +19% +20%; 2020 +18% +18%; 2021 +7% +9%; 2022 -11% -12%; 2023 +14% +17%; 2024 +18% +20%; 2025 +28% +32%; 2026 -2% -3%.

F3 by year, the idea then its basket: 2008 -1% -6%; 2009 +2% +12%; 2010 +16% +19%; 2011 +6% +10%; 2012 +6% +8%; 2013 +9% -6%; 2014 +5% +7%; 2015 -2% -2%; 2016 -3% +7%; 2017 +10% +13%; 2018 -2% -2%; 2019 +15% +21%; 2020 +13% +18%; 2021 +5% +12%; 2022 -8% -13%; 2023 +9% +18%; 2024 +16% +21%; 2025 +25% +29%; 2026 +1% -1%.

F3 at lookbacks either side of its own (net a year, Sharpe, worst fall): 126 days +6.4% 0.76 -9%; 189 days +5.8% 0.66 -12%; 378 days +7.3% 0.82 -12%.

F4 by year, the idea then its basket: 2008 -34% -34%; 2009 +26% +26%; 2010 +15% +15%; 2011 +2% +2%; 2012 +16% +16%; 2013 +32% +32%; 2014 +13% +13%; 2015 +1% +1%; 2016 +12% +12%; 2017 +22% +22%; 2018 -5% -5%; 2019 +31% +31%; 2020 +18% +18%; 2021 +29% +29%; 2022 -18% -18%; 2023 +26% +26%; 2024 +25% +25%; 2025 +18% +18%; 2026 +9% +9%.

F5 by year, the idea then its basket: 2008 -16% -14%; 2009 +14% +9%; 2010 +13% +12%; 2011 +8% +8%; 2012 +11% +10%; 2013 +16% +15%; 2014 +12% +12%; 2015 +1% +1%; 2016 +8% +8%; 2017 +14% +15%; 2018 -2% -3%; 2019 +22% +24%; 2020 +18% +16%; 2021 +16% +20%; 2022 -17% -18%; 2023 +17% +21%; 2024 +15% +20%; 2025 +14% +16%; 2026 +5% +7%.

## What was read

| fund | what it holds | first bar | last bar | days | days with no bar |
|---|---|---|---|---|---|
| SPY | US large companies (S&P 500) | 2007-06-01 | 2026-12-25 | 4925 | 0 |
| QQQ | US technology heavy (Nasdaq 100) | 2007-06-01 | 2026-12-25 | 4925 | 0 |
| IWM | US small companies (Russell 2000) | 2007-06-01 | 2026-12-25 | 4925 | 0 |
| EFA | Developed markets outside North America | 2007-06-01 | 2026-12-25 | 4925 | 0 |
| EEM | Emerging markets | 2007-06-01 | 2026-12-25 | 4925 | 0 |
| VNQ | US listed property | 2007-06-01 | 2026-12-25 | 4925 | 0 |
| TLT | US Treasuries, 20 years and longer | 2007-06-01 | 2026-12-25 | 4925 | 0 |
| IEF | US Treasuries, 7 to 10 years | 2007-06-01 | 2026-12-25 | 4925 | 0 |
| LQD | US company bonds, investment grade | 2007-06-01 | 2026-12-25 | 4925 | 0 |
| HYG | US company bonds, high yield | 2007-06-01 | 2026-12-25 | 4925 | 0 |
| TIP | US Treasuries linked to inflation | 2007-06-01 | 2026-12-25 | 4925 | 0 |
| GLD | Gold | 2007-06-01 | 2026-12-25 | 4925 | 0 |
| SLV | Silver | 2007-06-01 | 2026-12-25 | 4925 | 0 |
| DBC | A basket of commodities | 2007-06-01 | 2026-12-25 | 4925 | 0 |
| USO | Crude oil | 2007-06-01 | 2026-12-25 | 4925 | 0 |
| UUP | The US dollar against other currencies | 2007-06-01 | 2026-12-25 | 4925 | 0 |
| BIL | cash: Treasury bills | 2007-06-01 | 2026-12-25 | 4925 | 0 |
