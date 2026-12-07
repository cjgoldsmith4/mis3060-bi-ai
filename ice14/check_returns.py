"""ICE 14 Tasks 3-4: check the return functions.  Run:  python check_returns.py"""
import pandas as pd

from market import HORIZONS, holding_curve, load_snapshot, load_trades, mention_returns, portfolio_curve, summary

pd.set_option("display.width", 160)
trades, prices = load_trades(), load_snapshot()

print("Summary by holding period (874 mentions):")
for label, days in HORIZONS.items():
    r = mention_returns(trades, prices, days)
    s, sk = summary(r), r.attrs["skipped"]
    print(f"  {label:30s} n={s['mentions']:3d}  avg {s['avg_return']:+.2%}  SPY {s['avg_spy_return']:+.2%}  "
          f"excess {s['avg_excess']:+.2%}  beat SPY {s['hit_rate']:.1%}  P&L ${s['pnl']:,.0f}  "
          f"skipped {874 - s['mentions']} (too recent {sk['too_recent']}, missing price {sk['missing_price']})")

print("\n126-day rows for the two hand-checked mentions:")
r126 = mention_returns(trades, prices, 126)
pick = r126[((r126["ticker"] == "UBER") & (r126["episode_date"] == "2025-01-03")) |
            ((r126["ticker"] == "AMZN") & (r126["episode_date"] == "2025-01-13"))]
print(pick[["ticker", "episode_date", "entry_date", "exit_date", "trading_days", "return", "spy_return", "excess"]]
      .to_string(index=False))

print("\nHolding-period curve (same mentions at every point):")
print(holding_curve(trades, prices).to_string(index=False))

pc = portfolio_curve(trades, prices)
print("\nFollow the picks, first and last rows:")
print(pd.concat([pc.head(1), pc.tail(1)]).to_string(index=False))
print(f"invested / 1,000 = {pc['invested'].iloc[-1] / 1000:.0f} of 874 mentions")
