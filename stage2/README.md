# Zippto Stage 2

Extract the Stage 1 and Stage 2 archives in the same project root. Keep all seven original data files in upload/ and the Stage 1 CSV exports in stage1/data/. Run from that root with Python 3.12.

```bash
python -m pip install duckdb==1.4.3 pandas==2.2.3
python stage2/run.py
```

The runner executes answers.sql, checks against check.py using the raw files, then rebuilds answers.csv and Zippto_M3.md. Run the shared SQL views before individual queries. Inputs are excluded from this archive.
