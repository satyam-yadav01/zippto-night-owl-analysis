# Ollie with Gemini

Use the existing stage5/app.py entry point. No additional dependencies. Put GEMINI_API_KEY in Streamlit Secrets. For local use, create .streamlit/secrets.toml in the project root, outside stage5. Ignore that file in Git. Never put the key in JavaScript, the repository or chat.

    GEMINI_API_KEY = "replace locally"
    GEMINI_MODEL = "gemini-3.5-flash"

The model setting is optional. Choose a generateContent-compatible model available to your project. Restart Streamlit after changing local secrets. With no key the app keeps the offline version. With a key, select Ask Ollie. Gemini mode sends your question, up to three recent exchanges and selected aggregate results to Google. The mode switch clears chat history. For sensitive questions choose local mode first.

Gemini translates the question into the supported dashboard vocabulary. Local JavaScript reads metrics.json embedded in the interface or a fixed v1.1 study summary. A second call interprets the evidence. The answer shows the interpreted question and calculations. Model prose is screened for digits and currency symbols but can still misinterpret context. Check the scope and the chart. Unsupported requests can return help. A failed call falls back to the local engine or local explanation.

The server uses an in-memory per-process guard of 10 API calls/minute and 100/hour. Each supported turn normally uses two calls. These limits reset on restart and are not a billing cap. The public app can consume your quota. Use a dedicated restricted key and check provider limits before deployment. Never use a personal unrestricted key in a shared project. HTTP 403 suggests an access issue, 404 can mean unavailable model, 429 indicates a rate or quota issue.

The prebuilt bridge/index.html is required for Gemini mode. After editing the dashboard, owl files or metrics, run python stage5/build_bridge.py. Run python stage5/package_app.py for the offline HTML. The standalone file and offline mode never call Gemini.

Test sequence: Why is Hyderabad doing poorly? What if orders grow by 30%? Would that be enough? Check that the interpreted question stays on Hyderabad. The scenario should give 6,579 orders against a target of 10,376. Switch to local and check that the dashboard filters still work.
