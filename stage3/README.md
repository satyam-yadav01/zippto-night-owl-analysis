# Stage 3 | Unit economics

Extract the three stage archives in the same project root. Place the seven original files in upload/. From that root run the following with Python 3.12 and assertions enabled.

```bash
python -m pip install pandas==2.2.3 duckdb==1.4.3
python stage3/economics.py
```

The script produces Zippto_M2.md and seven CSVs. Amounts are INR. Gross is GMV, goods is 22% of GMV less discounts applied to the base, revenue includes delivery fees, and cm is contribution after all supplied costs. Refund_effect is the amount deducted under the alternative treatment. Per-order columns are blank when volume is zero.

Each CSV is a separate aggregation. Do not append them or add their totals together. Store files cover night only. Pooled is an alternative scenario in break_even.csv. Do not sum it with city rows. Use weighted ratios from totals for dashboard filters.
