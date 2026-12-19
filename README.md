# MIS PBL #2 — Matchmaking CEO Decision-Support Agent

## Files
- `app.py`: Streamlit dashboard and question-driven data-analysis agent.
- `marriage_data.csv`: cleaned export of the original workbook's `Data` sheet (missing religion values labeled `Not recorded`).
- `marriage_matchmaking.db`: SQLite copy with `Couples` and `Jobs` tables.
- `PBL2_Report.pdf`: short report with measured results and limitations.

## Run locally (computer required)
1. Install Python 3.10+.
2. In this folder run: `pip install -r requirements.txt`
3. Run: `streamlit run app.py`
4. Add your API key as an environment variable `OPENAI_API_KEY` or as Streamlit Cloud secret. Never put it in source code or commit it.

## Deploy using Streamlit Community Cloud
1. Upload these files to a private or public GitHub repository (do not upload any API key).
2. In Streamlit Community Cloud, create an app from that repository and select `app.py`.
3. In app settings → Secrets, add: `OPENAI_API_KEY = "your-new-private-key"`.
4. Deploy and test the three example questions.

## Agent behavior
The prototype maps natural-language questions to controlled Python analyses of the actual CSV. It supports courtship length, female education/acquisition profile, and age-window questions. It sends only the small aggregated result to the OpenAI API for explanation. Unsupported questions trigger a clear warning rather than fabricated answers.

## Important limitations
The source workbook identifies the data as synthetic. It includes only couple records and has no applicant funnel, acquisition channel, marketing cost, revenue, or failed-introduction history. Therefore it cannot establish true customer-acquisition effectiveness or profitability. The `Jobs` table is a lookup table; `Couples` retains the original husband/wife job labels to preserve the source data exactly.
