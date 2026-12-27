# Night Owl | Four-week demand forecast

At the 22 November 2026 data cutoff, the best-performing baseline projects **14,152 delivered night orders** across the four cities. That leaves a gap of **7,002 orders** against four-week break-even. No later actuals were supplied.

![Observed deliveries and four-week projection](demand.svg)

| Week | Monday to Sunday, IST | Expected deliveries |
|---|---|---:|
| 17 | 23–29 Nov | 3,538 |
| 18 | 30 Nov–6 Dec | 3,538 |
| 19 | 7–13 Dec | 3,538 |
| 20 | 14–20 Dec | 3,538 |

## Why the forecast is flat

The first week had 3,946 deliveries. The last four ranged from 3,538 to 3,637. A straight line fitted to the early fall kept predicting declines after demand had settled. Repeating the last week gave the smallest errors.

| Model | Rolling MAE | One-week MAE | W13–16 holdout MAE | Projected total |
|---|---:|---:|---:|---:|
| Last observed week | 45.40 | 55.00 | 32.00 | 14,152 |
| Last two weeks averaged | 67.30 | 77.50 | 105.50 | 14,210 |
| Last four weeks averaged | 122.78 | 89.13 | 195.75 | 14,280 |
| Linear trend | 217.92 | 118.14 | 257.45 | 13,433 |

MAE is the average absolute miss in weekly orders. Training ended at weeks 12, 13, 14 and 15 in turn. Each model predicted every remaining observed week through week 16 using only data available at its cutoff. The rolling comparison pools ten overlapping predictions, giving short horizons more weight. The last column of errors uses only the forecast issued after week 12. There is only one complete four-week backtest and no independent test after selection.

## What this means for operations

At ₹48.71 per order before store costs (unrounded in calculations), the forecast implies **−₹3,41,061.37** in contribution after ₹10,30,400 in fixed costs. Break-even requires 21,154 deliveries across 16 stores and 28 nights. Even repeating the busiest of the last four weeks would give 14,548 deliveries. None of the four models supports expansion at current economics.

This scenario assumes the observed fee mix, operating hours, store coverage and unit economics continue. A change to the waiver policy would require a fresh forecast. Delivered orders measure fulfilled demand. The data cannot show unmet requests. The forecasts span 13,433–14,280 across models. This is a sensitivity range, not a statistical prediction interval.

## Reproduce

Run python stage7b/forecast.py from the project root after Stages 1 and 3. The script uses pandas and NumPy, verifies the 56 daily totals against clean orders, and writes history.csv, backtest.csv, scores.csv, forecast.csv and demand.svg.
