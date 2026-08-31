# Atlantic × France Top 50 — Streamlit Dashboard

## Files
- `Atlantic_France_Dashboard_app.py` — the Streamlit dashboard
- `Atlantic_France.csv` — the data file (must sit in the SAME FOLDER as the app)
- `requirements.txt` — Python packages needed

## Run locally
1. Install Python 3.9+
2. In this folder, run:
   ```
   pip install -r requirements.txt
   streamlit run Atlantic_France_Dashboard_app.py
   ```
3. Your browser will open at http://localhost:8501

## Deploy on Streamlit Community Cloud
1. Push this folder to a GitHub repo (keep the CSV alongside the app).
2. On share.streamlit.io, create a new app pointing at `Atlantic_France_Dashboard_app.py`.
3. Add `requirements.txt` at the repo root — Streamlit Cloud installs it automatically.

## Dashboard features
- KPI row: Explicit Content Share, Clean Content Dominance Ratio, Single:Album Ratio,
  Average Song Duration, Album Size Impact Index, Content Acceptance Score
- Tabs: Explicit vs Clean, Format Distribution, Duration Histograms, Rank-Tier Comparison,
  Content Compliance Summary
- Sidebar filters: date range, rank tier (Top 10/25/50), explicit toggle, album type filter
