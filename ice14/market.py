"""Final Trades data layer (MIS3060 Week 14).

2025 CNBC Halftime Report "Final Trades" picks + daily prices -> long-term returns on $1,000 per
mention vs SPY, a holding-period curve, and a "follow the picks" portfolio over time.
"""
from pathlib import Path
import os
import numpy as np
import pandas as pd

DATA_DIR = Path(os.environ.get("FT_DATA_DIR", Path(__file__).parent / "data"))
TRADES_FILE = "final_trades_2025.csv"     # instructor-provided: episode_date, guest, ticker, company
SNAPSHOT_FILE = "prices_snapshot.csv"     # built by build_market_snapshot.py: date, ticker, close
BENCH = "SPY"
STAKE = 1_000.0
PRICE_START = "2024-12-31"                # prices are needed from just before the first 2025 episode

# Holding periods in trading days (about 21 trading days per month)
HORIZONS = {
    "3 months (63 trading days)": 63,
    "6 months (126 trading days)": 126,
    "12 months (252 trading days)": 252,
    "To latest close": None,
}
CURVE_DAYS = (63, 126, 189, 252)          # 3, 6, 9 and 12 months


def load_trades(data_dir: Path = DATA_DIR) -> pd.DataFrame:
    t = pd.read_csv(Path(data_dir) / TRADES_FILE, parse_dates=["episode_date"])
    t["ticker"] = t["ticker"].str.strip().str.upper()
    t["mention_id"] = range(1, len(t) + 1)
    return t


def load_snapshot(data_dir: Path = DATA_DIR) -> pd.DataFrame:
    p = pd.read_csv(Path(data_dir) / SNAPSHOT_FILE, parse_dates=["date"])
    return p[["date", "ticker", "close"]]


def download_prices(tickers, start, end) -> pd.DataFrame:
    """Live adjusted closes from Yahoo Finance via yfinance, in long format. Raises on failure."""
    import logging
    import yfinance as yf
    logging.getLogger("yfinance").setLevel(logging.CRITICAL)      # silence per-ticker error spam
    tickers = sorted(set(tickers))
    raw = yf.download(tickers, start=start, end=end, auto_adjust=True, progress=False)
    close = raw["Close"] if isinstance(raw.columns, pd.MultiIndex) else raw[["Close"]].rename(columns={"Close": tickers[0]})
    long = close.reset_index().melt(id_vars="Date", var_name="ticker", value_name="close").dropna()
    long = long.rename(columns={"Date": "date"})
    if long.empty:
        raise RuntimeError("yfinance returned no data")
    return long


def get_prices(tickers, start, end, live: bool = False, data_dir: Path = DATA_DIR):
    """Try live data if asked; fall back to the committed snapshot. Returns (prices, source).
    Live is used only if every ticker that is in the snapshot also came back live."""
    snap = load_snapshot(data_dir)
    snap = snap[snap["ticker"].isin(set(tickers))]
    if live:
        try:
            live_prices = download_prices(tickers, start, end)
            if set(snap["ticker"]) <= set(live_prices["ticker"]):
                return live_prices, "live (Yahoo Finance)"
        except Exception:
            pass
    return snap, "snapshot CSV"


def price_table(prices: pd.DataFrame) -> pd.DataFrame:
    """Prices pivoted wide: one row per trading day, one column per ticker."""
    return prices.pivot_table(index="date", columns="ticker", values="close").sort_index()


def _entry_exit(trades: pd.DataFrame, wide: pd.DataFrame, horizon_days):
    """Row positions of the entry and exit trading days for every mention (exit may be past the data)."""
    dates = wide.index.values
    entry_pos = dates.searchsorted(trades["episode_date"].values, side="left")   # episode day or next trading day
    if horizon_days is None:
        exit_pos = np.full(len(trades), len(dates) - 1)                       # latest close in the data
    else:
        exit_pos = entry_pos + int(horizon_days)
    return entry_pos, exit_pos


def mention_returns(trades: pd.DataFrame, prices: pd.DataFrame, horizon_days) -> pd.DataFrame:
    """One row per mention with mention_id, episode_date, guest, ticker, company, entry_date, exit_date,
    trading_days, return, spy_return, excess, pnl ($1,000 stake) and beat_spy.
    Entry = close on the episode date or the next trading day; exit = horizon_days trading days later,
    or the latest close when horizon_days is None. SPY over the same two dates is the benchmark.
    Skipped mentions are counted in r.attrs["skipped"]: too_recent (exit date not reached yet) and
    missing_price (no close for the ticker or SPY on the entry or exit day, e.g. delisted or acquired)."""
    wide = price_table(prices)
    dates = wide.index
    n = len(dates)
    entry_pos, exit_pos = _entry_exit(trades, wide, horizon_days)

    rows, too_recent, missing = [], 0, 0
    for (_, t), e, x in zip(trades.iterrows(), entry_pos, exit_pos):
        if e >= n or x >= n:
            too_recent += 1
            continue
        if t["ticker"] not in wide.columns:
            missing += 1
            continue
        p0, p1 = wide.iat[e, wide.columns.get_loc(t["ticker"])], wide.iat[x, wide.columns.get_loc(t["ticker"])]
        s0, s1 = wide.iat[e, wide.columns.get_loc(BENCH)], wide.iat[x, wide.columns.get_loc(BENCH)]
        if pd.isna(p0) or pd.isna(p1) or pd.isna(s0) or pd.isna(s1):
            missing += 1
            continue
        ret, spy = p1 / p0 - 1, s1 / s0 - 1
        rows.append({
            "mention_id": t["mention_id"], "episode_date": t["episode_date"], "guest": t["guest"],
            "ticker": t["ticker"], "company": t["company"], "entry_date": dates[e], "exit_date": dates[x],
            "trading_days": int(x - e), "return": ret, "spy_return": spy, "excess": ret - spy,
            "pnl": STAKE * ret, "beat_spy": bool(ret > spy),
        })
    cols = ["mention_id", "episode_date", "guest", "ticker", "company", "entry_date", "exit_date",
            "trading_days", "return", "spy_return", "excess", "pnl", "beat_spy"]
    r = pd.DataFrame(rows, columns=cols)
    r.attrs["skipped"] = {"too_recent": too_recent, "missing_price": missing}
    return r


def summary(r: pd.DataFrame) -> dict:
    """Dictionary with mentions, avg_return, avg_spy_return, avg_excess,
    hit_rate (share that beat SPY) and pnl (sum). Handles an empty table."""
    if r.empty:
        return {"mentions": 0, "avg_return": np.nan, "avg_spy_return": np.nan, "avg_excess": np.nan,
                "hit_rate": np.nan, "pnl": 0.0}
    return {"mentions": int(len(r)), "avg_return": float(r["return"].mean()),
            "avg_spy_return": float(r["spy_return"].mean()), "avg_excess": float(r["excess"].mean()),
            "hit_rate": float(r["beat_spy"].mean()), "pnl": float(r["pnl"].sum())}


def holding_curve(trades: pd.DataFrame, prices: pd.DataFrame, days=CURVE_DAYS) -> pd.DataFrame:
    """Average return, SPY return, excess and hit rate after each holding period in
    `days` (3, 6, 9, 12 months), using the SAME mentions at every point: only those that have reached the
    longest period. One row per period with months, trading_days and the summary() values."""
    results = {d: mention_returns(trades, prices, d) for d in days}
    common = set.intersection(*(set(r["mention_id"]) for r in results.values()))
    rows = []
    for d in days:
        r = results[d][results[d]["mention_id"].isin(common)]
        rows.append({"months": round(d / 21), "trading_days": d, **summary(r)})
    return pd.DataFrame(rows)


def portfolio_curve(trades: pd.DataFrame, prices: pd.DataFrame) -> pd.DataFrame:
    """'Follow the picks'. $1,000 invested in every mention at its entry close and never
    sold, vs the same dollars put into SPY on the same dates. One row per trading day from the first
    entry: date, invested, picks_value, spy_value. An entry needs a real price that day; a ticker that
    stops trading later is carried at its last price."""
    wide = price_table(prices)
    dates = wide.index
    entry_pos, _ = _entry_exit(trades, wide, 0)
    held = wide.ffill()                                      # carry a delisted ticker at its last price
    units = pd.DataFrame(0.0, index=dates, columns=wide.columns)
    spy_units = pd.Series(0.0, index=dates)
    invested = pd.Series(0.0, index=dates)
    for tk, e in zip(trades["ticker"], entry_pos):
        if e >= len(dates) or tk not in wide.columns or pd.isna(wide.iat[e, wide.columns.get_loc(tk)]):
            continue                                         # no real price on the entry day: not bought
        d = dates[e]
        units.at[d, tk] += STAKE / wide.at[d, tk]
        spy_units.at[d] += STAKE / wide.at[d, BENCH]
        invested.at[d] += STAKE
    units, spy_units, invested = units.cumsum(), spy_units.cumsum(), invested.cumsum()
    picks_value = (units * held).fillna(0.0).sum(axis=1)
    spy_value = spy_units * held[BENCH]
    out = pd.DataFrame({"date": dates, "invested": invested.values,
                        "picks_value": picks_value.values, "spy_value": spy_value.values})
    return out[out["invested"] > 0].reset_index(drop=True)
