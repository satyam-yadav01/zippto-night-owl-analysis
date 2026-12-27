# Zippto Night Owl v1.1 | Problems and resolutions

## Stage 0 · 24 December 2026

Evidence comes from inspect_zippto.py. Counts describe raw rows unless stated otherwise. Issues overlap. Inspection checks do not change the source files.

| ID | Problem and impact | Investigation and resolution | Status |
|---|---|---|---|
| P01 | README.md and questions.md unavailable | Checked attachments and saved files. Use the pasted brief for now. Recheck D03–D05 if documents arrive. | Open |
| P02 | Mixed timestamps can move orders across midnight | Parsed 102,224 UTC legacy_pos rows and 238,025 local app rows separately. Converted UTC to IST. Zero parse failures. | Verified |
| P03 | Exact matching misses repeated orders | Compared repeated IDs field by field. All agree on money and IST minute. See D01 and M7 below. | Verified in inspection |
| P04 | Literal refund ID join matched zero rows | Removed trailing -R only from the lookup key. All 10,128 rows linked to deliveries with matching customers and stores. 10,005 distinct refund IDs. | Verified in inspection |
| P05 | 102,359 city variants split city totals | Cross-checked 13 labels against store and rider cities. Map to Bengaluru, Gurugram, Hyderabad and Mumbai. | Mapping verified |
| P06 | 917 rows lack customer and assignment references | All are test rows. Exclude by test flag during cleaning and retest references. | Fix pending |
| P07 | Missing fields risk accidental exclusions | All 18,921 missing delivery times belong to cancellations or refunds. Preserve 280,899 blank promo codes without inferring discount status. | Profiled |
| P08 | 36 refunds on 23 November extend the apparent period | Checked delivery dates and the complete calendar. Ending on 22 November avoids ₹36,800 extra cost. See D06. | Verified in inspection |
| P09 | Buyer-only analysis drops assigned users | Counted 16,556 free-delivery and 16,476 control users without night deliveries since launch. Retain them with zero order counts. | Check again in M4 |

## M7 · AI mistakes and user corrections

- 24 December 2026 · P03 — AI initially labelled 2,569 non-identical extra rows as conflicting IDs. Field comparisons showed only city spelling, timestamp representation and source differed. The script label was corrected. These are extra rows, not evidence of conflicting financial records.
- No user corrections to analytical findings yet.

For each new issue, record the stage, affected records, attempted fix, validation result and remaining work. Append dated corrections to preserve the original diagnosis.

## Stage 1 · 24 December 2026

- P02–P08 resolved in the cleaning pipeline. The M1 reconciliation accounts for all 340,249 rows. All 10,005 distinct refunds linked and 316,981 unique deliveries passed independent financial checks.
- P09 — Exported all 42,000 assigned users including 33,032 without night orders. Recheck the denominator in M4.
- P10 — 171 raw discounts exceeded GMV. All belonged to tests. Excluding test accounts resolved all cases without clipping values.
- P11 · M7 correction — The initial city list omitted trailing spaces on the lowercase Bengaluru and Hyderabad values. Inspecting literal strings revealed 20,665 affected rows. Store-based normalization already handled both. The mapping export preserves the original values.
- P01 remains open. No user corrections to analytical findings received.

## Stage 2 · 24 December 2026

- P09 denominator verified. Free delivery 15,754 / 21,098 and control 13,589 / 20,902 reconcile to all 29,343 night orders and 42,000 assignments.
- P12 — DuckDB was initially unavailable. The first download timed out. Installing version 1.4.3 succeeded. Documented the tested versions in the archive.
- P13 — Repeating calendar cost on each order would overstate losses. Aggregated the calendar before joining by city and band. Independent reconstruction used enabled stores × 56 nights and matched Q6 and Q7.
- P01 still open. No new user corrections.

## Stage 3 · 24 December 2026

- P14 — No post-launch deliveries from 04:00 to 06:00 IST. Reindexed all city and hour combinations to retain four empty rows. Per-order amounts are undefined, totals are zero.
- P15 — City break-even targets sum to 42,344, while the pooled target is 42,308. Rechecked both by testing each threshold and one fewer order. The city mix and rounding differ. Both scenarios are labelled separately.
- P13 closed — All 896 calendar counts matched the order rows by date and store. All eight city and period results matched Stage 2 exactly. P01 remains open. No new user corrections.

## Stage 4 · 24 December 2026

- P16 — Pre-launch purchase incidence differed by 1.05 percentage points and tenure by −2.95 days. Adjusted for both plus city, pre-launch orders and GMV. Frequency and margin conclusions held.
- P17 — A buyer-only denominator would omit 33,032 assignments. Verified 16,556 free and 16,476 control nonbuyers independently in raw SQL. P09 closed.
- P18 — Shared store charges depend on demand in both arms. Separated the pricing effect from the accounting comparison. Allocated night totals matched Stage 3.
- P19 — Week 16 alone is imprecise. Within-user late-minus-early comparisons verified declining lift while preserving repeated observations.
- P01 remains open. No new user corrections.

## Stage 5 · 24 December 2026

- P20 · M7 correction — I used r.repeat in the Stage 4 comparison. pandas returned its repeat method and the verification stopped. Changed to explicit column indexing. Both groups then matched including repeat buyers.
- P21 — The Chromium launcher lacked its binary. Used a packaged Chromium executable and verified both the standalone file and the local Streamlit server with Playwright.
- P22 — Repeat buyers can appear in more than one store or week. Recomputed distinct buyer frequencies within every scope and verified 7,687 of 8,968 post-launch night buyers repeated.
- P23 — No store assignment exists. The experiment panel identifies its city-wide scope and retains zero-order users. Public hosting awaits Stage 8. No new user corrections.

## Stage 6 · 27 December 2026

- P24 — Public rules initially suggested 26 December. The candidate portal screenshots confirmed 27 December at 11:59 PM IST. Use the portal deadline.
- P25 — Independent retrieval of the hosted app failed. User-provided incognito screenshots showed matching headline figures. Local UI checks passed earlier. Final public interaction check remains pending.
- P26 — The initial PDF layout ran past the content area on page 4. Reduced table spacing, rendered all pages and checked the final text. P01 remains open.

## Stage 7A · 27 December 2026

Restricting the sample to buyers can distort daytime averages. Retained zero counts and checked the active-only alternative. Both estimates show little difference.

## Stage 7B · 27 December 2026

Eight observed weeks allow only one four-week holdout after four training weeks. Reported overlapping errors separately from the full holdout. No claim of independent future accuracy.

## Stage 7C · 27 December 2026

The first browser preview sorted loss amounts backwards. Corrected the comparator and tested Gurugram for total loss and Hyderabad for loss per order. A later date guard matched margin as March. Replaced prefix matching with whole month names.

## Submission review · 27 December 2026

The hosted Ollie initially showed local mode only. After guidance on Cloud secrets, Satyam confirmed it worked. The exact configuration change was not independently observed.
