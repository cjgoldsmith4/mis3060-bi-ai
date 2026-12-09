# ICE 14: The Final Trades Scorecard (2025)
MIS3060 Business Intelligence with AI | Charlie Goldsmith

**Deployed app:** https://cjgoldsmith4-final-trades.streamlit.app

Scores every 2025 CNBC Halftime Report "Final Trade" over 3, 6 and 12 months against SPY, with a holding-period curve, a follow-the-picks portfolio and a Streamlit app (`app.py`). Prices come from the instructor snapshot (`data/prices_snapshot.csv`, last close 2026-11-24) unless the live toggle is on.

## Run

```
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python explore.py
python check_returns.py
streamlit run app.py
```

## Task 2: the data

| Mentions | Tickers | Analysts | Episode dates | Price dates |
|---:|---:|---:|---|---|
| 874 | 300 | 22 | 2025-01-02 to 2025-12-31 | 2024-12-31 to 2026-11-24 |

Two tickers (BLD, SNV) have no prices in the snapshot.

## Task 3: hand check (126 trading days)

Checked by filtering `prices_snapshot.csv` to the ticker, sorting by date, taking the first row on or after the episode date and counting 126 rows down; SPY on the same two dates.

| Ticker (episode date) | Hand calculation (return / excess) | check_returns.py (return / excess) | Match? |
|---|---|---|---|
| UBER (2025-01-03): $64.59 on 01-03 → $96.64 on 07-09; SPY $580.54 → $615.69 | +49.62% / +43.57% | +49.62% / +43.57% | ✔ |
| AMZN (2025-01-13): $218.46 on 01-13 → $223.19 on 07-16; SPY $570.19 → $615.85 | +2.17% / −5.84% | +2.17% / −5.84% | ✔ |

## Checkpoints

| | Result |
|---|---|
| 3: skips | 63 days: 5 skipped, 0 too recent · 252 days: 91 skipped (87 too recent, 4 missing price) |
| 4: holding curve | 4 rows, 783 mentions in every row = the 252-day summary |
| 4: portfolio | first row 2025-01-02: invested = picks = SPY = $4,000 · last row: invested $869,000 (869 of 874) |
| 5: app (snapshot, 12 months, all analysts) | 783 of 874 included (874 − 91); cards +16.59% avg, −4.12% vs SPY, 37.8% beat SPY, $129,906 P&L = 252-day summary; no-analyst selection shows a warning |

## Exit tickets A

**A1. Live toggle.** With the toggle off the caption says "snapshot CSV, last close 2026-11-24"; turned on, the app tries Yahoo Finance and, if every snapshot ticker comes back, the caption says "live" with today's last close, and the numbers move with the new prices. The app must show the source and as-of date because the same pick scores differently on different price data; without them a reader can't tell whether two screenshots disagree because of the analysis or because of the prices.

**A2. Fewer mentions at 12 months.** A pick made after about late November 2025 has not been held 252 trading days by the snapshot's last close, so it is skipped (87 of them), plus 4 with no price. The holding-period curve uses the same 783 mentions at 3, 6, 9 and 12 months; otherwise the 3-month point would include late-2025 picks the 12-month point lacks, and the curve would mix "holding longer" with "a different set of picks."

## Part B: publish the app

### Task 6: pre-flight check

| Check | Result |
|---|---|
| Every imported package is in `requirements.txt` | streamlit, pandas, plotly, yfinance listed; numpy comes with pandas |
| Paths relative to the code file | `market.py` builds `data/` from `Path(__file__).parent` |
| Data files on GitHub | `data/final_trades_2025.csv` and the 3.4 MB `data/prices_snapshot.csv` committed; no `.venv` |
| No passwords, API keys or personal files | none found |
| Python version | 3.14 locally (3.14.7); 3.14 chosen in Advanced settings |

### Task 7–8: deploy and verify

Deployed from `cjgoldsmith4/mis3060-bi-ai`, branch `main`, main file `ice14/app.py`, Python 3.14. The Share panel shows **Make this app public** on.

| App URL | Build problems you fixed | Phone layout note |
|---|---|---|
| https://cjgoldsmith4-final-trades.streamlit.app | None; the first build succeeded. Public view with live prices off: 783 of 874 mentions, +16.59% average, −4.12% vs SPY, 37.8% beat SPY, $129,906 P&L, the same as the local run. Follow the picks: $869,000 invested, $970,020 picks, $1,028,958 SPY. All four tabs load with no errors. | At 375 px wide the title wraps to five lines and the four KPI cards stack in one column, so the tabs start about two screens down; a shorter title or two cards per row would bring the charts up. |

Live prices online: with the toggle on, the deployed app kept the snapshot (caption still reads "snapshot CSV, last close 2026-11-24") and showed no error. Yahoo Finance blocks many cloud servers, and the fallback did its job.

## Exit ticket B

**B1. What would you change before deploying the same app with real client data?** This app is public, the repo is public, and the data sits in the repo as CSV files. With real client data I would:
- Make the repo and the app private, and share the app only with named viewers who sign in (Community Cloud viewer access or a company host behind single sign-on).
- Take the data out of GitHub: read it at run time from a secured database or storage, with credentials in Streamlit secrets (`.streamlit/secrets.toml`, never committed).
- Remove or mask personal information the page does not need (names, account numbers), and show aggregates where a detail view is not required.
- Add access logging and a data-retention rule, and check the firm's compliance and privacy policies before launch.
