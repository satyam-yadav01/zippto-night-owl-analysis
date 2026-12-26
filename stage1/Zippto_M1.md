# Zippto Night Owl v1.1 | M1 data quality

**316,981 unique non-test deliveries** remain from 340,249 event rows. No original file was changed. All dates use IST. The delivery window runs from 3 August through 22 November 2026. Week 9 begins on 28 September.

## Reconciliation in execution order

| Operation | Before | Removed or separated | After |
|---|---:|---:|---:|
| Profile raw timestamps, IDs and statuses | 340,249 | 0 | 340,249 |
| Parse IST and standardize city | 340,249 | 0 | 340,249 |
| Keep one record per full event ID | 340,249 | 3,702 | 336,547 |
| Exclude tests | 336,547 | 900 | 335,647 |
| Separate refunds into a linked ledger | 335,647 | 10,005 | 325,642 |
| Exclude cancellations | 325,642 | 8,661 | 316,981 |
| Attach refund amounts, assignment and time fields | 316,981 | 0 | 316,981 |

## Checks and resolutions

Counts below overlap. Only the reconciliation above is additive.

| Issue | Before | Action and result |
|---|---|---|
| Mixed clock formats | 102,224 legacy_pos UTC rows and 238,025 app local rows | Parse ISO Z timestamps in UTC and convert to Asia/Kolkata. Parse app as DD-MM-YYYY HH:MM in IST. Zero parse failures. |
| Inconsistent cities | 13 labels, 102,359 noncanonical rows including 20,665 with trailing spaces | Use store city after checking rider and known customer city. Four canonical labels remain. See city_mapping.csv for every spelling. |
| Repeated events | 1,133 exact extra copies plus 2,569 other extra copies | All repeated IDs agreed on normalized city, IST minute and business fields. Prefer legacy_pos for seconds, break ties by file order. Removed 3,477 delivery, 102 cancellation and 123 refund copies. Zero duplicate delivery IDs remain. |
| Test accounts | 917 raw rows lacked customer and experiment references. All were tests. | Deduplication absorbed 17. Exclude 870 delivered and 30 cancelled test events. Zero unmatched deliveries remain. |
| Discounts exceeding GMV | 171 raw test rows, 163 delivered and 8 cancelled | Excluded through test controls. Zero excess discounts remain on deliveries. |
| Missing delivery duration | 18,921 raw blanks across 8,793 cancellations and 10,128 refunds | Keep these events out of service metrics. Zero blanks among deliveries. |
| Missing promo codes | 280,899 raw blanks | None carried a positive discount. Preserve 259,991 blanks in deliveries. No imputation. |
| Refund keys and signs | 10,128 negative rows with -R suffix. No literal match. | Deduplicate full IDs first. Strip the suffix only for lookup. All 10,005 unique refunds matched the same customer, rider, store and city. None preceded purchase or exceeded GMV. |
| Timing | 4,303 unique refunds change day/night band and 33 cross launch when processed | Attribute to purchase IST. Retain processing IST for sensitivity checks. All 36 events after week 16 were refunds. |
| Store coverage | 16 night-enabled stores, 56 nights | Build a complete calendar including zero-volume combinations. 896 rows, zero empty, ₹2,060,800 fixed cost. No night deliveries before launch or at disabled stores. |
| User coverage | 4,420 assigned users with zero post-launch deliveries, 33,032 with zero night deliveries | Keep all 42,000 assignments in a separate table. No unmatched assignment or purchase before signup. |

## Financial controls across all 16 weeks

Gross GMV ₹179,631,206.20 less refunds ₹3,374,553.45 equals **net GMV ₹176,256,652.75**. Calculated in integer paise and checked independently with Decimal against the exported records. Discounts have not been deducted from net GMV. The margin treatment of refunds remains open.

## Reproduce

Use Python 3.10+ and pandas 2.2.3. Place the seven unmodified CSV/JSON inputs in a separate raw directory. Run from the extracted stage1 folder with assertions enabled.

```bash
python clean_zippto.py /path/to/raw data
python verify_exports.py /path/to/raw data
```

The independent verifier reads raw and exported CSVs and checks delivery IDs, financial amounts, user assignments, night flags and calendar totals. Both scripts passed on v1.1.

## Using the outputs

- orders_clean.csv has one row per delivery. Monetary fields use INR. refund_amount is positive and already deducted in net_gmv. Use gross gmv for AOV. Dates and timestamps are local IST. Night covers [00:00, 04:00).
- refunds.csv retains refund and purchase timestamps. Do not subtract this ledger again.
- assigned_users.csv includes nonbuyers. Join user aggregates to this table for experiment denominators.
- store_nights.csv has one fixed cost per store and date. Sum separately or allocate once across that store-night's orders. Avoid repeating the entire cost on every delivery.
- city_mapping.csv preserves original whitespace and raw counts.
