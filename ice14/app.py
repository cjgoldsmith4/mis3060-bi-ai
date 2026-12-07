"""ICE 14: Final Trades Scorecard (2025). Run from the ice14 folder:  streamlit run app.py
All returns come from market.py; this file only filters and displays.
"""
from datetime import date

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import market

BLUE, ORANGE, GREY = "#118DFF", "#E66C37", "#9AA0A6"
st.set_page_config(page_title="Final Trades Scorecard 2025", layout="wide")


@st.cache_data(ttl=6 * 60 * 60, show_spinner="Loading prices...")   # remember prices for 6 hours
def load(live: bool):
    trades = market.load_trades()
    tickers = sorted(set(trades["ticker"]) | {market.BENCH})
    prices, source = market.get_prices(tickers, market.PRICE_START, date.today().isoformat(), live=live)
    return trades, prices, source


@st.cache_data(show_spinner="Scoring the picks...")
def scored(trades, prices, horizon):
    r = market.mention_returns(trades, prices, horizon)
    return r, dict(r.attrs["skipped"])


@st.cache_data(show_spinner=False)
def curves(trades, prices):
    return market.holding_curve(trades, prices), market.portfolio_curve(trades, prices)


def usd(x):
    """$1,041 or -$1,041 (sign before the dollar sign)."""
    return f"{'-' if x < 0 else ''}${abs(x):,.0f}"


# Sidebar
st.sidebar.header("Settings")
live = st.sidebar.toggle("Try live prices (Yahoo Finance)", value=False,
                         help="About 300 tickers: a slow download. Falls back to the snapshot if it fails.")
labels = list(market.HORIZONS)
horizon_label = st.sidebar.radio("Holding period", labels, index=labels.index("12 months (252 trading days)"))
horizon = market.HORIZONS[horizon_label]

trades_all, prices, source = load(live)
analysts = sorted(trades_all["guest"].unique())
picked = st.sidebar.multiselect("Analysts", analysts, default=analysts)

st.title("CNBC Halftime Report Final Trades, 2025: did following the picks beat SPY?")
trades = trades_all[trades_all["guest"].isin(picked)]
if trades.empty:
    st.warning("No analysts selected. Pick at least one analyst in the sidebar.")
    st.stop()

r, skipped = scored(trades, prices, horizon)
s = market.summary(r)
st.caption(f"Prices: {source}, last close {prices['date'].max():%Y-%m-%d} · {s['mentions']} of {len(trades)} "
           f"mentions included ({skipped['too_recent']} not held {horizon_label.split(' (')[0]} yet, "
           f"{skipped['missing_price']} with no price on the entry or exit day) · $1,000 per mention")
if r.empty:
    st.warning("No mentions have reached this holding period for the selected analysts.")
    st.stop()

k1, k2, k3, k4 = st.columns(4)
k1.metric("Mentions included", f"{s['mentions']:,}", border=True)
k2.metric("Average return", f"{s['avg_return']:+.2%}", f"{s['avg_excess']:+.2%} vs SPY", border=True)
k3.metric("Beat SPY", f"{s['hit_rate']:.1%}", border=True)
k4.metric("Total P&L on $1,000 each", usd(s["pnl"]), border=True)

t1, t2, t3, t4 = st.tabs(["Holding period", "Follow the picks", "Analysts", "Mentions"])

with t1:
    hc, pc = curves(trades, prices)
    if hc["mentions"].iloc[0] == 0:
        st.info("None of the selected mentions has been held 12 months yet.")
    else:
        last = hc.iloc[-1]
        fig = go.Figure()
        fig.add_scatter(x=hc["months"], y=hc["avg_return"], name="Picks", mode="lines+markers", line_color=BLUE)
        fig.add_scatter(x=hc["months"], y=hc["avg_spy_return"], name="SPY", mode="lines+markers", line_color=GREY)
        fig.update_layout(title=f"After 12 months the picks averaged {last['avg_return']:+.1%} vs SPY's "
                                f"{last['avg_spy_return']:+.1%}: holding longer {'widened' if abs(last['avg_excess']) > abs(hc['avg_excess'].iloc[0]) else 'narrowed'} the gap",
                          xaxis=dict(title="Months held", tickvals=hc["months"]),
                          yaxis=dict(title=None, tickformat=".0%", rangemode="tozero"))
        st.plotly_chart(fig, width="stretch")
        st.dataframe(hc, hide_index=True, width="stretch", column_config={
            "avg_return": st.column_config.NumberColumn("Avg return", format="percent"),
            "avg_spy_return": st.column_config.NumberColumn("Avg SPY return", format="percent"),
            "avg_excess": st.column_config.NumberColumn("Avg excess", format="percent"),
            "hit_rate": st.column_config.NumberColumn("Beat SPY", format="percent"),
            "pnl": st.column_config.NumberColumn("P&L", format="dollar")})
        st.caption(f"Uses the same {int(hc['mentions'].iloc[0])} mentions at every point: those already held 12 months.")

with t2:
    hc, pc = curves(trades, prices)
    end = pc.iloc[-1]
    c1, c2, c3 = st.columns(3)
    c1.metric("Invested", usd(end["invested"]), border=True)
    c2.metric("Picks portfolio", usd(end["picks_value"]), f"{end['picks_value'] / end['invested'] - 1:+.1%}", border=True)
    c3.metric("Same dollars in SPY", usd(end["spy_value"]), f"{end['spy_value'] / end['invested'] - 1:+.1%}", border=True)
    long = pc.melt(id_vars="date", value_vars=["picks_value", "spy_value", "invested"], var_name="series", value_name="value")
    long["series"] = long["series"].map({"picks_value": "Picks", "spy_value": "SPY", "invested": "Dollars invested"})
    fig = px.line(long, x="date", y="value", color="series",
                  color_discrete_map={"Picks": BLUE, "SPY": GREY, "Dollars invested": "#333333"})
    gap = end["picks_value"] - end["spy_value"]
    fig.update_layout(title=f"Following every pick ends {usd(abs(gap))} {'ahead of' if gap > 0 else 'behind'} buying SPY",
                      yaxis=dict(title=None, tickprefix="$", rangemode="tozero"), xaxis_title=None, legend_title=None)
    st.plotly_chart(fig, width="stretch")

with t3:
    min_n = st.slider("Minimum mentions per analyst", 1, 30, 5)
    by = (r.groupby("guest").agg(mentions=("mention_id", "count"), avg_excess=("excess", "mean"),
                                  hit_rate=("beat_spy", "mean"), pnl=("pnl", "sum"))
          .query("mentions >= @min_n").sort_values("avg_excess").reset_index())
    if by.empty:
        st.info("No analyst has that many mentions in this selection.")
    else:
        best = by.iloc[-1]
        fig = px.bar(by, x="avg_excess", y="guest", orientation="h")
        fig.update_traces(marker_color=[BLUE if v > 0 else ORANGE for v in by["avg_excess"]])
        fig.update_layout(title=f"{best['guest']} has the best average excess vs SPY ({best['avg_excess']:+.1%}); "
                                f"{(by['avg_excess'] > 0).sum()} of {len(by)} analysts beat SPY on average",
                          xaxis=dict(title="Average excess return vs SPY", tickformat=".0%"), yaxis_title=None,
                          height=max(350, 28 * len(by)))
        st.plotly_chart(fig, width="stretch")
        st.dataframe(by.sort_values("avg_excess", ascending=False), hide_index=True, width="stretch",
                     column_config={"guest": "Analyst",
                                    "avg_excess": st.column_config.NumberColumn("Avg excess", format="percent"),
                                    "hit_rate": st.column_config.NumberColumn("Beat SPY", format="percent"),
                                    "pnl": st.column_config.NumberColumn("P&L", format="dollar")})

with t4:
    share_neg = (r["excess"] < 0).mean()
    fig = px.histogram(r, x="excess", nbins=40, color_discrete_sequence=[BLUE])
    fig.add_vline(x=0, line_color="#333333", line_dash="dash")
    fig.update_layout(title=f"{share_neg:.0%} of mentions trailed SPY over this holding period",
                      xaxis=dict(title="Excess return vs SPY", tickformat=".0%"), yaxis_title="Mentions")
    st.plotly_chart(fig, width="stretch")
    cols = ["episode_date", "guest", "ticker", "company", "return", "spy_return", "excess", "pnl"]
    fmt = {"episode_date": st.column_config.DateColumn("Episode"),
           "return": st.column_config.NumberColumn("Return", format="percent"),
           "spy_return": st.column_config.NumberColumn("SPY", format="percent"),
           "excess": st.column_config.NumberColumn("Excess", format="percent"),
           "pnl": st.column_config.NumberColumn("P&L", format="dollar")}
    b, w = st.columns(2)
    b.markdown("**Best 10 mentions**")
    b.dataframe(r.nlargest(10, "excess")[cols], hide_index=True, width="stretch", column_config=fmt)
    w.markdown("**Worst 10 mentions**")
    w.dataframe(r.nsmallest(10, "excess")[cols], hide_index=True, width="stretch", column_config=fmt)
    with st.expander("All mentions"):
        st.dataframe(r[cols + ["entry_date", "exit_date"]], hide_index=True, width="stretch", column_config=fmt)
        st.download_button("Download all mentions (CSV)", r.to_csv(index=False),
                           file_name="final_trades_scored.csv", mime="text/csv")

st.info("Educational analysis, not investment advice.")
