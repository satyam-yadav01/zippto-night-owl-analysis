# Do night buyers also order more during the day?

There was almost no difference. Night buyers placed 30,842 daytime orders across 8,968 customers over eight weeks. The other 33,032 customers placed 113,541. Together they account for all 144,383 post-launch daytime deliveries.

| Day orders per customer | Night buyers | No night purchases | Difference | 95% CI | p |
|---|---:|---:|---:|---:|---:|
| 3 Aug–27 Sep | 3.454 | 3.399 | +0.055 | −0.016 to +0.126 | 0.130 |
| 28 Sep–22 Nov | 3.439 | 3.437 | +0.002 | −0.069 to +0.073 | 0.960 |
| Change | −0.015 | +0.038 | −0.053 | −0.114 to +0.008 | 0.089 |

Night buyers already ordered slightly more often during the day before launch. That small gap narrowed. The evidence supports neither a daytime boost nor a clear shift away from daytime purchases. The CFO should leave extra daytime revenue out of the base case.

## How the comparison works

A night buyer placed at least one delivered order between midnight and 04:00 IST, excluding 04:00, in weeks 9–16. Day starts at 04:00. Group membership stays fixed across both windows. All 42,000 assignments count, including zero purchases. Restricting the comparison to customers who bought during the day yields 3.985 versus 3.968 orders (p = 0.662), with the same conclusion.

Two-sided Welch tests compare customer means. For the change comparison, subtract each customer's earlier count from their later count before comparing groups. Intervals are pointwise. The four exploratory city change intervals also include zero.

Customers chose whether to buy at night. This comparison cannot establish the effect of offering night service. The randomized fee test asks a narrower question. It found 0.033 more daytime orders per assigned free-delivery user than control (95% CI −0.026 to +0.091, p = 0.275). Neither result establishes a lasting habit.

## Reproduce

Run python stage7a/daytime.py from the project root after Stage 1. The script compares pandas and SQLite totals, writes groups.csv and comparisons.csv and checks the earlier totals. In comparisons.csv, group 1 denotes night buyers except in the final randomized comparison, where it denotes free delivery. City rows compare changes.
