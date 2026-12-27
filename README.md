# Zippto Night Owl

Satyam Yadav · India AI Open 2026 · Round 2 · Data Analyst

[Live dashboard and Ollie](https://zippto-night-owl-satyam.streamlit.app/) · [Report and one-page CFO memo](reports/Zippto_Report.pdf) · [12 answers with SQL](stage2/answers.csv)

## Should Zippto expand overnight delivery?

Keep the ₹25 fee and test a smaller footprint. In weeks 9–16, 29,343 night deliveries earned ₹48.71 each before store costs. Keeping stores open cost ₹70.23 per delivery, leaving a loss of ₹21.52 each. Bengaluru was closest to break-even at −₹1.77 per order.

Free delivery increased night orders per assigned user by 14.855% while reducing contribution before store costs by ₹12.48 per assigned user. The experiment included all 42,000 assignments. An 85.72% repeat rate among night buyers alone cannot establish lasting habit formation.

## Review the analysis

- [Cleaning and reconciliation](stage1/Zippto_M1.md) and [DuckDB queries](stage2/answers.sql)
- [City and hour economics](stage3/Zippto_M2.md) and [randomised experiment](stage4/Zippto_M4.md)
- [Dashboard guide](stage5/README.md) and [project logs](logs/)
- [Daytime behaviour](stage7a/Zippto_7A.md), [four-week demand forecast](stage7b/Zippto_7B.md) and [Ask Ollie](stage5/OLLIE.md)

## Run from the repository root

Use Python 3.12 in a virtual environment. The dashboard includes aggregate data. Gemini is optional. See [configuration](stage5/GEMINI.md). Keep credentials outside Git.

```bash
python -m pip install -r requirements.txt
python -m streamlit run stage5/app.py
```

To reproduce the analysis, place the seven original v1.1 input files in upload/. Raw inputs and customer-level exports are excluded from Git. Run in a separate terminal with the same environment.

```bash
python stage1/clean_zippto.py upload stage1/data
python stage2/run.py
python stage3/economics.py
python stage4/experiment.py
python stage7a/daytime.py
python stage7b/forecast.py
```
