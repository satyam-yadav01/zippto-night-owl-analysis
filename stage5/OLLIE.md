# Stage 7C · Ollie

Run python -m streamlit run stage5/app.py from the project root. Keep the existing deployment entry point. The offline equivalent can be regenerated with python stage5/package_app.py.

Open Ask Ollie in the header. It starts with the current filters. Ask “Which city loses the most?”, then “What about Mumbai?” and “Why?”. Select View filters on dashboard to inspect the resulting slice. Use New conversation for the default all-city night window. Use dashboard filters imports the current dashboard state. History stays in memory until reset or reload. Save conversation downloads plain text.

## How it works

package_app.py embeds owl.html and owl.js in the same component as the dashboard. Pattern matching identifies a supported metric and dimensions. The most recent scope supplies missing filters. Answers use metrics.json and the existing dashboard calculation functions. Repeat rates use precomputed distinct buyers in each slice. Rankings distinguish total and per-order contribution. Bars encode absolute magnitudes with signs on the labels.

The eight-week scenario tool holds fees, baskets and capacity fixed. It applies a requested percentage change to volume and deducts the original fixed store cost. Break-even targets round up. City-level experiments use all assigned customers. No store-level assignment exists.

The assistant is a local rules-based interface, not a generative model. It does not execute arbitrary SQL or contact an AI provider. Study summaries for data cleaning, the CFO recommendation, statistical intervals, daytime behaviour and forecasting are fixed to v1.1. Refresh those passages in owl.js alongside the source reports if data changes. Subgroup estimates are descriptive. Check the displayed scope before using an answer. Unsupported wording can be misinterpreted. Use one metric per question.

## Demo prompts

- Compare night vs day AOV
- Compare Bengaluru and Mumbai by repeat rate
- Which city has the worst margin per order?
- Night margin after refunds
- Did free delivery work?
- Week 16 lift
- What if orders grow by 20%?
- Forecast the next 4 weeks
- Do night buyers order more during the day?

Run stage5/test_ollie.py and stage5/test_ui.py using Playwright with Chromium, a regenerated offline HTML and local Streamlit on port 8501. An optional first argument supplies a Chromium executable.
