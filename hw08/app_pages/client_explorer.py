"""Client Explorer: extends the Assignment 7 Segment Detail page down to single clients.

Question: which clients match a profile, and did a given client beat their benchmark?
"""
import plotly.graph_objects as go
import streamlit as st

from app_pages.common import ACCENT, GREY, apply_filters, caption, filters, stop_if_empty
from wildcat import metrics as M

year, _, _ = filters()
cl = apply_filters(st.session_state["clients"])
cl_year = cl[cl["year"] == year]

st.title("Client Explorer")
caption()
stop_if_empty(cl_year)

# Each client's balance on their own last snapshot of the year (a balance, not a sum over months)
last = cl_year.loc[cl_year.groupby("client_id")["month"].idxmax()].copy()

# Page-specific filters (stored with key= so they survive a page switch)
f1, f2, f3 = st.columns([2, 2, 1])
risks = sorted(last["risk_profile"].unique())
pick_risk = f1.multiselect("Risk profile", risks, default=risks, key="ce_risk")
max_m = float(last["aum"].max() / 1e6)
lo, hi = f2.slider("AUM range ($M)", 0.0, round(max_m + 0.5, 1), (0.0, round(max_m + 0.5, 1)), step=0.5,
                   key="ce_aum")
excl = f3.checkbox("Hide suspect returns", value=True, key="ce_suspect",
                   help="Drop clients whose return on this snapshot is flagged is_return_suspect = 1")

view = last[last["risk_profile"].isin(pick_risk) & last["aum"].between(lo * 1e6, hi * 1e6)]
if excl:
    view = view[view["is_return_suspect"] == 0]
stop_if_empty(view, "these client filters")

# Review fix: a client who left during the year has an older last balance. AUM is a balance, so the
# headline adds only clients still present in the year's last month; leavers stay in the list, marked.
year_end = cl_year["month"].max()
present = view[view["month"] == year_end]
left_n = len(view) - len(present)
beat = (present["return_ytd"] > present["benchmark_return_ytd"]).mean() if len(present) else float("nan")
st.subheader(f"{len(present):,} clients hold {M.money(present['aum'].sum())} on {year_end:%b %d, %Y}; "
             f"{M.pct(beat, 0)} beat their benchmark year to date")
if left_n:
    st.caption(f"{left_n:,} clients in the list left before {year_end:%b %Y}; their row shows their last balance "
               "(see Last snapshot) and is not in the total above.")
st.caption(f"Balances on each client's last {year} snapshot · risk: "
           f"{'all' if len(pick_risk) == len(risks) else ', '.join(pick_risk)} · AUM ${lo:,.1f}M–${hi:,.1f}M · "
           f"suspect returns {'excluded' if excl else 'included'}")

table = view.sort_values("aum", ascending=False)[[
    "client_id", "client_name", "client_tier", "risk_profile", "advisor", "region", "benchmark",
    "month", "aum", "return_ytd", "benchmark_return_ytd", "active_alpha_ytd", "is_return_suspect"]]
shown = table.copy()
for col in ["return_ytd", "benchmark_return_ytd", "active_alpha_ytd"]:
    shown[col] = shown[col] * 100   # percent points for display; the CSV keeps the raw ratios
st.dataframe(
    shown, hide_index=True, width="stretch", height=380,
    column_config={
        "client_id": st.column_config.NumberColumn("ID", format="%d"),
        "client_name": "Client", "client_tier": "Tier", "risk_profile": "Risk profile",
        "advisor": "Advisor", "region": "Region", "benchmark": "Benchmark",
        "month": st.column_config.DateColumn("Last snapshot", format="MMM YYYY"),
        "aum": st.column_config.NumberColumn("AUM", format="$%,.0f"),
        "return_ytd": st.column_config.NumberColumn("Return YTD", format="%.2f%%"),
        "benchmark_return_ytd": st.column_config.NumberColumn("Benchmark YTD", format="%.2f%%"),
        "active_alpha_ytd": st.column_config.NumberColumn("Alpha YTD", format="%+.2f%%"),
        "is_return_suspect": st.column_config.CheckboxColumn("Suspect"),
    },
)
st.download_button("Download client list (CSV)", table.to_csv(index=False),
                   file_name=f"wildcat_clients_{year}.csv", mime="text/csv", icon=":material/download:")

st.divider()
st.subheader("Client detail")
labels = (table["client_name"] + " (#" + table["client_id"].astype(str) + ")").tolist()
pick = st.selectbox("Client (largest first)", labels, key="ce_client")
cid = int(pick.split("#")[1].rstrip(")"))
hist = cl[(cl["client_id"] == cid) & (cl["year"] == year)].sort_values("month")
info = hist.iloc[-1]

d1, d2, d3, d4 = st.columns(4)
d1.metric("AUM", M.money(info["aum"]), border=True)
d2.metric("Return YTD", M.pct(info["return_ytd"]), border=True)
d3.metric(f"Benchmark YTD ({info['benchmark']})", M.pct(info["benchmark_return_ytd"]), border=True)
d4.metric("Alpha YTD", M.pct(info["active_alpha_ytd"]), M.alpha_signal(info["active_alpha_ytd"]) or None,
          delta_color="off", border=True)
st.caption(f"{info['client_tier']} · {info['risk_profile']} · advisor {info['advisor']} ({info['region']})")
if hist["is_return_suspect"].any():
    st.warning("Some of this client's returns are flagged as suspect (is_return_suspect = 1). "
               "Treat the return line with caution; the firm-level alpha excludes these rows.")

ahead = info["return_ytd"] >= info["benchmark_return_ytd"]
fig = go.Figure()
fig.add_scatter(x=hist["month"], y=hist["return_ytd"], name="Client return YTD", mode="lines+markers",
                line=dict(color=ACCENT, width=3))
fig.add_scatter(x=hist["month"], y=hist["benchmark_return_ytd"], name=f"{info['benchmark']} YTD",
                mode="lines", line=dict(color=GREY, width=3, dash="dash"))
fig.update_layout(
    title=f"{info['client_name']} {'beat' if ahead else 'trailed'} the {info['benchmark']} benchmark in {year} "
          f"by {abs(info['return_ytd'] - info['benchmark_return_ytd']):.2%}",
    yaxis=dict(tickformat=".1%", title=None), xaxis_title=None, height=400,
    legend=dict(orientation="h", y=1.1, x=0),
)
st.plotly_chart(fig, width="stretch")
