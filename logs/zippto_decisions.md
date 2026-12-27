# Zippto Night Owl v1.1 | Decision log

## Stage 0 · 24 December 2026

“Verified” records an approach tested in inspection. “Required” follows the brief. “Proposed” awaits review. “Open” means the primary treatment remains unsettled.

| ID | Alternatives | Choice and reason | Evidence or next check |
|---|---|---|---|
| D01 · Proposed | Exact row matching or full event ID | Deduplicate on the complete order_id before status and test filters. This catches formatting variants and preserves refund events. | 1,133 exact extra copies versus 3,702 repeated IDs. Filtering to non-test deliveries first gives 3,461. |
| D02 · Verified | Literal ID join or suffix-aware lookup | Preserve the refund ID and strip only the terminal -R for linking. | Zero literal matches versus 10,128 linked raw rows. |
| D03 · Proposed | Refund processing time or purchase time | Use purchase time to assign refunds to the order cohort that generated them. | Since-launch night refunds total ₹378,998.28 by purchase time versus ₹517,112.52 by processing time, a ₹138,114.24 difference using distinct refund IDs. |
| D04 · Open | Apply 22% to GMV less discounts, or first subtract refunds too | Prefer the explicit cost-sheet formula plus delivery fee as the baseline. Show the refund-adjusted alternative because the sheet is silent on refunds. | Quantify Q6–7 differences and any ranking change during economics. |
| D05 · Proposed | Two reporting bands or four rider-cost bands | Use night [00:00, 04:00) IST and day for answers. Add detail at 00:00, 04:00, 06:00 and 22:00 for cost analysis. | Reconcile both breakdowns to the same totals. |
| D06 · Required | Observed order dates or complete operating calendar | Include all enabled stores from 28 September through 22 November. Refund processing does not extend service. | 16 stores × 56 nights = 896 store-nights, zero empty, ₹2,060,800 total. |
| D07 · Required | Buyers only or all assigned customers | Start with assignments and left join outcomes to preserve randomisation. | Retain 21,098 free-delivery and 20,902 control customers. See P09. |

## Change history

Append a dated entry when a choice changes. Record the prior choice, new evidence, reason, affected answers and any reruns. Preserve earlier recommendations separately from user approvals.

## Stage 1 · 24 December 2026

- D01 implemented — Full event IDs removed 3,702 extra rows. Prefer second-level UTC source records over arbitrary first copies when available. Every duplicate agreed to the IST minute, so no hour band changes.
- D02 and D03 implemented — Attach positive refund amounts by purchase ID. Preserve both timestamps to allow an alternative analysis. 4,303 distinct refunds cross bands and 33 cross launch.
- D04 remains open. No margin estimate was made during cleaning.
- D05–D07 — Exported day/night flags, individual IST hours, the full store calendar and every assignment. Cost-band aggregation belongs in M2.
- D08 implemented — Use validated store city instead of a manual alias list. All rider and available customer cities agree, including rows with hidden whitespace.
- D09 implemented — Use integer paise for financial checks and decimal INR for CSV interchange to avoid floating-point reconciliation errors. Independent Decimal verification passed.

## Stage 2 · 24 December 2026

- D04 implemented for M3 — Use the explicit cost-sheet formula. The refund-adjusted alternative changes night contribution from −₹21.52 to −₹24.36 and day from ₹97.17 to ₹94.88. Hyderabad remains lowest at −₹52.14 versus −₹54.67. Retain both until the absent documentation can be checked.
- D10 — Use total contribution divided by total orders because averaging city ratios gives low-volume cities disproportionate weight. Calendar cost enters once per city for night.
- D11 — Keep full precision through Q12. The lift is 14.854997818945147% in DuckDB. Round only the displayed output.

## Stage 3 · 24 December 2026

- D12 — Use the four hourly rider tariff bands and keep the two reporting periods. The 04–06 band has no observations. Leave averages undefined to avoid implying zero unit cost.
- D13 — Divide fixed cost by contribution per order before store cost. Hold basket, fees, discounts, capacity and rates constant. Pooled break-even is 42,308 orders. Requiring every city to cover its own costs gives 42,344. These are scenarios, not forecasts.
- D14 — Keep the cost-sheet baseline and show the refund sensitivity. The adjusted pooled target is 44,929 orders. Only SBEN01 changes from positive to negative over the full period. No city changes sign.
- D15 — Report losses per order and in total separately. Hyderabad ranks worst per order, Gurugram in total. Confirm cost avoidability before using these figures to estimate closure savings.

## Stage 4 · 24 December 2026

- D16 — Compare randomized assignments including zero buyers. Use customer-level ratio inference for AOV to avoid treating multiple orders as independent or assigning zero basket values to nonbuyers.
- D17 — Pricing comparison uses contribution before shared store costs at unchanged capacity (−₹12.48/user). Report allocated CM separately (−₹19.17/user). The latter includes reallocation of fixed costs between groups.
- D18 — Retain original estimates and test baseline sensitivity with fully interacted linear regression and HC3 uncertainty. Adjusted variable CM difference was −₹12.49/user.
- D19 — Compare each customer's final four weeks with their first four. Apply Holm correction to eight weekly frequency tests and separately to four main outcomes. The last four weeks still showed 7.46% lift. Long-term habit cannot be inferred without follow-up.

## Stage 5 · 24 December 2026

- D20 — Use a Streamlit HTML component and an identical standalone copy with SVG charts. This supports offline review without requiring a chart service or raw data at runtime.
- D21 — Precompute aggregate selections without customer identifiers. Repeat rate is recalculated for each scope. Allocate fixed costs before group filtering to preserve Stage 3 and 4 totals.
- D22 — Default to night since launch. Show gross GMV prominently with net GMV alongside. Keep the experiment comparison on both arms for city and period, regardless of store, hour or group filters, to preserve meaningful denominators.
- D23 — Use single weeks and full study phases. For single-week selections change the trend to hour bands. Keep the empty 04–06 band with zero counts and undefined averages.

## Stage 6 · 27 December 2026

- D24 — Put the one-page CFO memo first and embed the exact queries alongside all 12 results. Share the full report as the submission link.
- D25 — Use the deployed screenshots for evidence. Distinguish automated verification from user review and distinguish the pricing experiment from the untested impact of closing night delivery.

## Stage 7A · 27 December 2026

Compare fixed groups over equal eight-week windows using individual changes. Separate voluntary night adoption from randomized fee assignment. No daytime revenue uplift assumed.

## Stage 7B · 27 December 2026

Chose last-week demand over two rolling averages and a trend by minimum rolling MAE. Kept fee mix constant and recalculated the four-week threshold from unrounded unit contribution.

## Stage 7C · 27 December 2026

Chose a local rules-based chat interface with aggregate lookups for supported filters, scoped follow-ups, audited study summaries and transparent volume scenarios. No API key or external data transfer. The study summaries need updating if the data changes.

## Submission review · 27 December 2026

Chose a repository PDF over a separate document so reviewers can follow relative links from the README. Kept the deployed application unchanged to preserve the working chat.
