# ICE 14: The Final Trades Scorecard (2025)
MIS3060 Business Intelligence with AI | Charlie Goldsmith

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

## Part B (Wednesday, in class)

Pre-flight check, deployment, the Task 8 table (app URL, build problems, phone layout note) and exit ticket B1 are still to do.
