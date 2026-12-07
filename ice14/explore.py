"""ICE 14 Task 2: a first look at the Final Trades data.  Run:  python explore.py"""
from market import load_trades, load_snapshot

t = load_trades()
p = load_snapshot()
print(f"Mentions:          {len(t)}")
print(f"Different tickers: {t['ticker'].nunique()}")
print(f"Analysts (guests): {t['guest'].nunique()}")
print(f"Episode dates:     {t['episode_date'].min():%Y-%m-%d} to {t['episode_date'].max():%Y-%m-%d}")
print(f"Price dates:       {p['date'].min():%Y-%m-%d} to {p['date'].max():%Y-%m-%d}")
print("\nTop 5 tickers by mentions:")
print(t["ticker"].value_counts().head(5).to_string())
print("\nTop 5 analysts by mentions:")
print(t["guest"].value_counts().head(5).to_string())
