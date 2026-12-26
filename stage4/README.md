# Stage 4 | Night fee experiment

Extract Stages 1, 3 and 4 into one project root. Place original files in upload/. Run from the root with Python 3.12 and assertions enabled.

```bash
python -m pip install pandas==2.2.3 numpy==2.3.5 scipy==1.17.0 duckdb==1.4.3
python stage4/experiment.py
```

The script runs check.sql and regenerates the M4 report and aggregate CSVs. No individual customer records are exported.

- arms and city_balance contain assignment checks. balance covers pre-launch activity.
- effects contains unadjusted estimates. main_holm corrects the main four tests. covariate_adjusted checks baseline sensitivity.
- weekly contains all measured weekly outcomes. Lift columns apply to orders/user only. weekly_frequency includes Holm correction. novelty compares four-week periods and per-customer slopes.
- Differences use free minus control. SMD denotes standardized mean difference, undefined here for ratio metrics. Conversion and repeat differences use percentage points. Amounts use INR. A p-value stored as zero indicates floating-point underflow. Use the report for display.
