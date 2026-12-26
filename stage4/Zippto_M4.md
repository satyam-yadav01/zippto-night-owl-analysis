# Zippto Night Owl | M4 experiment readout

**Keep the ₹25 night fee as the default.** The waiver increased orders, but lost contribution in every week. Test a narrower incentive against a paid control before expanding it. This experiment compared two prices for night access. It cannot tell us what would happen if night service closed.

From 28 September through 22 November 2026, the waiver lifted night orders per assigned user by **14.855%** (95% CI 10.09% to 19.83%). Night contribution before store costs fell **₹12.48 per assigned user**. No clear increase in conversion or basket size emerged.

## Assignment and delivery checks

| Assignment | Assigned | Night buyers | Zero night orders | Two or more | Night orders |
| --- | ---: | ---: | ---: | ---: | ---: |
| free_delivery | 21,098 | 4,542 | 16,556 | 4,002 | 15,754 |
| control | 20,902 | 4,426 | 16,476 | 3,685 | 13,589 |

All 42,000 assignments were unique and dated 28 September. The exact binomial test against a 50/50 split gave p = 0.341. City composition was similar (chi-square p = 0.492). Every recorded free-arm night delivery had a ₹0 fee, every control delivery ₹25. Day fees were ₹15 in both groups. These checks cannot verify the assignment algorithm.

### Pre-launch balance, 3 August through 27 September

| Metric | Free | Control | Difference | 95% CI | p |
| --- | ---: | ---: | ---: | ---: | ---: |
| Any purchase (%) | 86.82 | 85.77 | 1.05 | [0.39, 1.71] | 0.0017 |
| Orders/user | 3.4076 | 3.4141 | -0.0065 | [-0.0648, 0.0517] | 0.8257 |
| GMV/user | 1,961.78 | 1,972.91 | -11.13 | [-46.19, 23.93] | 0.5337 |
| AOV | 575.71 | 577.87 | -2.16 | [-5.00, 0.69] | 0.1379 |
| CM/user | 331.40 | 333.57 | -2.17 | [-8.26, 3.92] | 0.4845 |
| Days since signup | 253.62 | 256.57 | -2.95 | [-5.16, -0.74] | 0.0088 |

The free group had a higher pre-launch purchase rate and slightly shorter account tenure. The absolute standardized differences were small (0.031 and 0.026). Retain the original groups. No pre-launch night orders existed, so baseline activity uses daytime deliveries.

## Main effects over eight weeks

All differences are free minus control. Percentage differences are percentage points. Money is INR. Conversion means at least one delivered night order. Variable CM is contribution after rider and packaging costs, before shared store costs. AOV is total gross GMV divided by total deliveries.

| Metric | Free | Control | Difference | 95% CI | p | Holm p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Conversion (%) | 21.53 | 21.18 | 0.35 | [-0.43, 1.14] | 0.3773 | 0.7546 |
| Orders/user | 0.7467 | 0.6501 | 0.0966 | [0.0670, 0.1262] | <0.001 | <0.001 |
| AOV | 475.54 | 474.54 | 0.99 | [-4.21, 6.19] | 0.7081 | 0.7546 |
| Variable CM/user | 27.82 | 40.30 | -12.48 | [-14.16, -10.80] | <0.001 | <0.001 |

Lost delivery fees of ₹16.25 per assignment exceeded the ₹3.78 improvement in contribution excluding fees. Shared store costs do not change with a customer’s assignment at a fixed operating schedule. Variable CM is therefore the pricing decision metric.

### Additional outcomes and sensitivity checks

| Metric | Free | Control | Difference | 95% CI | p |
| --- | ---: | ---: | ---: | ---: | ---: |
| Allocated CM/user | -24.58 | -5.41 | -19.17 | [-20.50, -17.84] | <0.001 |
| Allocated CM/order | -32.91 | -8.31 | -24.60 | [-26.17, -23.03] | <0.001 |
| Adjusted variable CM/user | 25.71 | 38.44 | -12.73 | [-14.35, -11.12] | <0.001 |
| Adjusted allocated CM/user | -26.69 | -7.26 | -19.43 | [-20.81, -18.05] | <0.001 |
| At least two orders (%) | 18.97 | 17.63 | 1.34 | [0.60, 2.08] | <0.001 |
| Orders/buyer | 3.4685 | 3.0703 | 0.3982 | [0.3292, 0.4673] | <0.001 |
| GMV/user | 355.09 | 308.51 | 46.57 | [32.03, 61.11] | <0.001 |
| Fees/user | 0.00 | 16.25 | -16.25 | [-16.75, -15.76] | <0.001 |
| Variable CM excluding fees/user | 27.82 | 24.05 | 3.78 | [2.42, 5.14] | <0.001 |
| Day orders/user | 3.45 | 3.42 | 0.03 | [-0.03, 0.09] | 0.2752 |
| Day CM/user | 336.55 | 331.54 | 5.01 | [-1.07, 11.09] | 0.1062 |
| All-hours variable CM/user | 364.37 | 371.84 | -7.47 | [-13.77, -1.16] | 0.0204 |
| All-hours allocated CM/user | 311.97 | 326.13 | -14.16 | [-20.39, -7.93] | <0.001 |

The allocated measures charge each order its share of ₹2,300 for that store-night. The denominator depends on demand in both groups. Treat these figures and their intervals as accounting comparisons conditional on observed allocations. Adjusted CM additionally deducts 22% of refunds. The all-hours measures combine daytime and night activity by assignment.

More assigned users placed two or more night orders. Orders per buyer describe selected customers, so they do not isolate a causal effect on existing buyers. No follow-up after the offer ended is available to establish a lasting habit.

## Did the effect fade?

| Week | Start | Free orders/user | Control orders/user | Lift | 95% CI for lift | Holm p | Variable CM difference/user |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 9 | 2026-09-28 | 0.1084 | 0.0794 | +36.57% | [26.97%, 46.91%] | <0.001 | -0.77 |
| 10 | 2026-10-05 | 0.1003 | 0.0789 | +27.19% | [18.22%, 36.84%] | <0.001 | -1.18 |
| 11 | 2026-10-12 | 0.0954 | 0.0851 | +12.05% | [4.14%, 20.55%] | 0.0093 | -1.76 |
| 12 | 2026-10-19 | 0.0904 | 0.0790 | +14.42% | [6.23%, 23.24%] | 0.0023 | -1.50 |
| 13 | 2026-10-26 | 0.0883 | 0.0801 | +10.19% | [2.23%, 18.77%] | 0.0337 | -1.65 |
| 14 | 2026-11-02 | 0.0917 | 0.0815 | +12.51% | [4.51%, 21.12%] | 0.0087 | -1.63 |
| 15 | 2026-11-09 | 0.0880 | 0.0819 | +7.47% | [-0.36%, 15.91%] | 0.1239 | -1.83 |
| 16 | 2026-11-16 | 0.0842 | 0.0843 | -0.03% | [-7.22%, 7.72%] | 0.9940 | -2.17 |

Lift fell from 22.37% in weeks 9–12 to 7.46% in weeks 13–16. The table below compares four-week counts per assigned user. For the change test, each customer contributes one late-minus-early difference. The slope uses all eight weekly counts per customer.

| Metric | Free | Control | Difference | 95% CI | p |
| --- | ---: | ---: | ---: | ---: | ---: |
| First four weeks | 0.3945 | 0.3224 | 0.0721 | [0.0549, 0.0893] | <0.001 |
| Last four weeks | 0.3522 | 0.3277 | 0.0244 | [0.0080, 0.0409] | 0.0036 |
| Late minus early | -0.0424 | 0.0053 | -0.0477 | [-0.0637, -0.0317] | <0.001 |
| Weekly slope | -0.0029 | 0.0005 | -0.0034 | [-0.0043, -0.0025] | <0.001 |

The reduction is statistically clear. The second half still shows a positive average effect. Week 16 alone is consistent with either a modest decrease or increase. The pattern fits an early novelty effect, though other time-varying influences could contribute.

## Baseline-adjusted sensitivity

| Metric | Free | Control | Difference | 95% CI | p |
| --- | ---: | ---: | ---: | ---: | ---: |
| Conversion (%) | 21.54 | 21.19 | 0.35 | [-0.43, 1.14] | 0.3807 |
| Orders/user | 0.7473 | 0.6504 | 0.0969 | [0.0672, 0.1265] | <0.001 |
| Variable CM/user | 27.83 | 40.32 | -12.49 | [-14.17, -10.81] | <0.001 |
| Allocated CM/user | -24.73 | -5.30 | -19.43 | [-20.73, -18.13] | <0.001 |
| All-hours variable CM/user | 364.60 | 371.73 | -7.13 | [-12.30, -1.95] | 0.0069 |
| Late minus early | -0.0424 | 0.0053 | -0.0477 | [-0.0638, -0.0317] | <0.001 |

Linear regression used centered baseline purchase status, order count, GMV, days since signup and city indicators, each interacted with assignment. HC3 robust intervals account for unequal variances. The main frequency and contribution conclusions hold.

## Statistical and reconciliation notes

- Intention-to-treat analysis uses one record per assigned customer. Nonbuyers have zero counts and total contribution. No zero-valued baskets were imputed.
- Two-sided Welch tests compare customer means, including binary indicators. For AOV, orders per buyer and CM per order, customer-level delta-method standard errors account for repeated purchases. Relative lift uses log-ratio intervals. Weekly p-values test absolute frequency differences.
- Reported 95% intervals are pointwise. Holm corrections cover four main outcomes and separately eight weekly frequency comparisons. Other analyses are exploratory. Inference assumes independent customers and no material spillovers through shared stores.
- Day and night totals match Stage 3, including the refund sensitivity. Independent DuckDB SQL rebuilt assignment counts, buyers, repeaters, gross GMV and margins from the original inputs. All 896 store-nights had deliveries, so order allocation reconciles to the full calendar.
- The test covers the fee waiver only. It provides no randomized comparison of night availability and no direct evidence of long-term retention.
