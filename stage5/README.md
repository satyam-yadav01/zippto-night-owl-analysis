# Zippto Night Owl | M5

The downloadable HTML runs offline. The Streamlit version embeds the same interactive charts using a self-contained HTML component and aggregate metrics. No remote chart libraries, customer IDs, API keys or raw files are needed to run the app.

## Run the Streamlit app

Extract the archive. From the directory containing stage5, run with Python 3.12.

```bash
python -m pip install -r stage5/requirements.txt
python -m streamlit run stage5/app.py
```

For deployment, the app entry point is stage5/app.py. Keep dashboard.html, package_app.py, metrics.json and requirements.txt beside it. No public deployment is included in Stage 5.

## Explore

Start with night orders since launch. Compare Day or All hours, switch the trend to CM per order, then select Bengaluru and SBEN01 in the tables. The week selector supports a single week, both eight-week windows and the full study. A single week shows hour bands. The experiment panel always compares both assignments for night orders within the selected city and weeks. All assigned customers are included. In an individual store view this panel still covers the city.

Gross and net GMV are separate. L denotes lakh and Cr denotes crore. The CSV export includes the current selection as TOTAL followed by details. Exclude TOTAL before summing detail rows. Never sum repeat rates or distinct buyers across intervals. Unavailable averages display a dash.

## Reproducibility

With Stage 1, 3 and 4 folders and upload/cost_sheet.json available, use pandas 2.2.3 and NumPy 2.3.5 to run python stage5/build.py. This recreates metrics.json, validates 8,154 populated combinations for v1.1, and checks prior stages. Run python stage5/package_app.py to generate the standalone HTML in the parent directory. The HTML template alone needs this data injection.

The builder checks the calendar before allocating costs. Any future empty store-night requires a separate unallocated cost line. All 896 observed store-nights have deliveries in v1.1. Filtered margins preserve the full store-night denominator.

For UI checks install Playwright and Chromium. With the app running on local port 8501 and standalone HTML generated, run python stage5/test_ui.py with an optional Chromium executable path. Browser tests cover both versions, narrow viewport overflow, downloads, empty states, filters, and city/store navigation.
