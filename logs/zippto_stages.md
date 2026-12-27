# Zippto Night Owl v1.1 | Stage tracker

## 24 December 2026

Stage 0 completed for all seven supplied data files. Paused for review before cleaning. No source files changed.

| Stage | Status | Evidence or completion check |
|---|---|---|
| 0 · Inspection | Complete | inspect_zippto.py profiled 340,249 rows, verified schemas, costs and raw traps. See P01–P09. |
| 1 · Cleaning (M1) | Complete | 316,981 deliveries verified. M1 report and Stage 1 archive saved. |
| 2 · Answers (M3) | Complete | Produce 12 answers with executable queries. Flag Q6–7 for cost reconciliation. |
| 3 · Economics (M2) | Complete | Reconcile city and hour costs with Q6–7 and test refund sensitivity. |
| 4 · Experiment (M4) | Complete | Verify randomisation, pre-launch balance, user-level effects, confidence intervals and weekly patterns. |
| 5 · Dashboard (M5) | Deployed by Satyam | Test filters and drill-down. Reconcile all metrics to the answer table. |
| 6 · Report, memo and AI review (M6–M7) | Complete | Verify figures, one-page CFO memo, and documented AI corrections. |
| 7 · Bonus | Deferred | Start only after mandatory work is verified. |
| 8 · Submission | Pending | Check public repository, report and live dashboard links. |

## Review history

- 24 December 2026 — User requested ongoing stage, issue and decision logs. Created all three. No analytical choices approved in this update.

At each checkpoint, record the date, outputs, checks, open issues and user feedback. Retain prior review entries.

## Stage 1 · 24 December 2026

Cleaning and independent CSV verification passed. Zippto_Stage1.zip contains two scripts, five CSVs and Zippto_M1.md. P06 and P09 checked. P10 and P11 added. Review pending before Stage 2. D04 remains open.

## Stage 2 · 24 December 2026

All 12 DuckDB answers independently matched raw-file pandas calculations. Saved Zippto_M3.md and Zippto_Stage2.zip. Reconciliation targets for later stages are 173,726 post-launch deliveries, 29,343 night deliveries and ₹95,121,024.41 net GMV. Stage 3 awaits review.

## Stage 3 · 24 December 2026

Zippto_M2.md and Zippto_Stage3.zip completed. Verified 896 store-nights, 16 city and hour combinations, eight city and period reconciliations with Stage 2, and minimum whole-order break-even volumes. Night CM −₹631,513.43 and day CM ₹14,030,313.76. Stage 4 paused for review.

## Stage 4 · 24 December 2026

Saved Zippto_M4.md and Zippto_Stage4.zip. All 42,000 assignments retained. Raw DuckDB aggregates matched Python. Day and night contributions matched Stage 3. Weekly counts reconciled per customer. The waiver increased orders per assignment by 14.855% and reduced night contribution before store costs by ₹12.48 per assignment. Stage 5 paused for review.

## Stage 5 · 24 December 2026

Saved Zippto_Dashboard.html and Zippto_Stage5.zip. Six metrics, four filters, city-to-store-to-week drill-down, trend and CSV download passed browser checks in standalone and Streamlit versions. Reconciled 8,154 populated filter combinations and checked Stage 2–4 totals. Public Streamlit URL remains pending in Stage 8. Stop for review before Stage 6.

## Stage 6 · 27 December 2026

Compiled Zippto_Report.pdf with the one-page CFO memo, M1–M7, 12 SQL answers, two deployed dashboard views and AI disclosure. Saved the memo separately. Satyam provided the public GitHub URL and incognito dashboard screenshots. Public PDF upload, final link checks and submission remain pending. Stop before Stage 7.

## Stage 7A · 27 December 2026

Daytime comparison completed. SQL and pandas agreed across all 42,000 customers. Stage 7B forecast awaits review.

## Stage 7B · 27 December 2026

Forecast completed at 14,152 delivered night orders for weeks 17–20. Matched all 56 daily counts. Stage 7C awaits review.

## Stage 7C · 27 December 2026

Built Ollie for the existing Stage 5 component. Tested locally. Public deployment, bonus report integration and final submission checks remain pending.

## Submission review · 27 December 2026

Public snapshot 2ec38d7 contains stages 7A–7C. Satyam confirmed hosted Gemini responses. Updated PDF and README prepared. Public PDF check and submission pending.
