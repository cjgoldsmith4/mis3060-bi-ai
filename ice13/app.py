# Review note (Task 8): Claude Code flagged that the headline "Markets drove X% of growth" read
# as nonsense in a down year (2022 showed 111%); it now switches to "AUM fell $X" when AUM falls.
"""ICE 13: Wildcat Capital KPI Overview (one-page Streamlit app).

Run from the ice13 folder:  streamlit run app.py
Every number comes from wildcat_data.py; this file only filters and displays.
"""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import wildcat_data as wd

ACCENT = "#118DFF"
GREY = "#C8C8C8"

st.set_page_config(page_title="Wildcat Capital KPI Overview", layout="wide")


@st.cache_data
def get_monthly():
    """Read the CSVs once and build the monthly table; reused on every rerun."""
    return wd.build_monthly(wd.load_tables())


monthly = get_monthly()

# ---------------------------------------------------------------- sidebar filters
st.sidebar.header("Filters")
years = sorted(monthly["year"].unique())
year = st.sidebar.selectbox("Year", years, index=len(years) - 1)
all_tiers = ["Retail", "HNW", "UHNW"]
tiers = st.sidebar.multiselect("Client tier", all_tiers, default=all_tiers)
all_regions = sorted(monthly["region"].unique())
regions = st.sidebar.multiselect("Region", all_regions, default=all_regions)

# Filters applied in ONE place; every card and chart reuses `segment`.
segment = monthly[monthly["client_tier"].isin(tiers) & monthly["region"].isin(regions)]
cur = segment[segment["year"] == year]
prev = segment[segment["year"] == year - 1]

st.title("Wildcat Capital — KPI Overview")
st.caption(
    f"Filters: Year {year} · Tiers: {', '.join(tiers) or 'none'} · "
    f"Regions: {', '.join(regions) if len(regions) < len(all_regions) else 'all'}"
)

if cur.empty:
    st.warning("No data for this selection. Pick at least one client tier and one region.")
    st.stop()


def pct_change(now, before):
    """% change vs prior year as text, or None for the first year."""
    if prev.empty or before == 0:
        return None
    return f"{(now - before) / abs(before):+.1%} vs {year - 1}"


def money_or_na(x):
    return "n/a" if x != x else wd.money(x)  # x != x is True only for NaN


# ---------------------------------------------------------------- headline (Power BI page 1)
aum_now, aum_ly = wd.ending_aum(cur), wd.ending_aum(prev)
flows = wd.net_flows(cur)
mkt = wd.market_change(cur, prev)
organic = wd.organic_growth_rate(cur, prev)

change = aum_now - aum_ly
if mkt == mkt and change > 0 and mkt > 0 and flows > 0:
    share = mkt / change
    st.subheader(f"Markets drove {share:.0%} of {year} AUM growth; net new money added {1 - share:.0%}")
elif mkt == mkt:
    st.subheader(f"AUM {'grew' if change > 0 else 'fell'} {wd.money(abs(change))} in {year}: "
                 f"net flows {wd.money(flows)}, market change {wd.money(mkt)}")
else:
    st.subheader(f"Wildcat Capital in {year}")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Ending AUM", wd.money(aum_now), pct_change(aum_now, aum_ly))
c2.metric("Net flows", wd.money(flows), pct_change(flows, wd.net_flows(prev)),
          help="Deposits minus withdrawals")
c3.metric("Market change", money_or_na(mkt),
          help="(Ending AUM − Ending AUM a year earlier) − Net flows")
c4.metric("Organic growth rate", "n/a" if organic != organic else f"{organic:.2%}",
          help="Net flows ÷ Ending AUM a year earlier")

f1, f2, _, _ = st.columns(4)
fees = wd.total_fees(cur)
f1.metric("Total fees", wd.money(fees), pct_change(fees, wd.total_fees(prev)))
f2.metric("Effective fee rate", f"{wd.effective_fee_rate_bps(cur):.1f} bps")

# ---------------------------------------------------------------- growth split (Power BI visuals)
left, right = st.columns([1, 2])
with left:
    if mkt == mkt:
        wf = go.Figure(go.Waterfall(
            x=["Net flows", "Market change", "Total"],
            measure=["relative", "relative", "total"],
            y=[flows, mkt, 0],
            text=[wd.money(flows), wd.money(mkt), wd.money(aum_now - aum_ly)],
            increasing={"marker": {"color": ACCENT}},
            decreasing={"marker": {"color": "#E66C37"}},
            totals={"marker": {"color": "#555555"}},
            connector={"line": {"color": GREY}},
        ))
        wf.update_layout(
            title=dict(text=f"AUM changed {wd.money(aum_now - aum_ly)}:<br>{wd.money(flows)} from net flows,"
                       f"<br>{wd.money(mkt)} from markets", font=dict(size=15)),
            yaxis_tickprefix="$", height=420, showlegend=False,
        )
        st.plotly_chart(wf, width="stretch")
    else:
        st.info("No prior year in the data, so there is no growth split for the first year.")


def split_by(col):
    """Net flows and market change per tier or region for the selected year."""
    rows = []
    for key, g in cur.groupby(col):
        p = prev[prev[col] == key]
        rows.append({col: key, "Net flows": wd.net_flows(g), "Market change": wd.market_change(g, p)})
    return pd.DataFrame(rows)


with right:
    if mkt == mkt:
        for col, label in [("client_tier", "tier"), ("region", "region")]:
            d = split_by(col)
            d["total"] = d["Net flows"] + d["Market change"]
            d = d.sort_values("total")
            top = d.iloc[-1]
            long = d.melt(id_vars=[col], value_vars=["Net flows", "Market change"],
                          var_name="Component", value_name="Amount")
            fig = px.bar(long, x="Amount", y=col, color="Component", orientation="h",
                         color_discrete_map={"Net flows": ACCENT, "Market change": GREY},
                         category_orders={col: list(d[col])[::-1]})
            fig.update_layout(
                title=f"{top[col]} had the largest AUM change by {label} ({wd.money(top['total'])})",
                xaxis_tickprefix="$", xaxis_title=None, yaxis_title=None, legend_title=None, height=260,
                barmode="relative", margin=dict(t=50, b=10),
            )
            st.plotly_chart(fig, width="stretch")

# ---------------------------------------------------------------- tabs
tab_trend, tab_tier, tab_adv = st.tabs(["Trend", "Fees by tier", "Top advisors"])

with tab_trend:
    trend = segment.groupby("month", as_index=False)["ending_aum"].sum()  # within each month only
    fig = px.line(trend, x="month", y="ending_aum", markers=True)
    fig.update_traces(line_color=ACCENT)
    fig.update_layout(title="Ending AUM by month: the 2022 dip, then steady growth",
                      yaxis_title="Ending AUM", xaxis_title=None, yaxis_rangemode="tozero",
                      yaxis_tickprefix="$")
    st.plotly_chart(fig, width="stretch")

with tab_tier:
    by_tier = cur.groupby("client_tier", as_index=False)["fees"].sum().sort_values("fees")
    top_tier = by_tier.iloc[-1]["client_tier"]
    by_tier["color"] = [ACCENT if t == top_tier else GREY for t in by_tier["client_tier"]]
    fig = px.bar(by_tier, x="fees", y="client_tier", orientation="h")
    fig.update_traces(marker_color=by_tier["color"])
    fig.update_layout(title=f"{top_tier} generates the most fees in {year}", showlegend=False,
                      xaxis_title="Total fees", yaxis_title=None, xaxis_tickprefix="$")
    st.plotly_chart(fig, width="stretch")

with tab_adv:
    adv = cur.groupby(["advisor", "region"], as_index=False).agg(fees=("fees", "sum"),
                                                                  fee_basis=("fee_basis", "sum"))
    adv["fee_rate_bps"] = adv["fees"] * 12 * 10_000 / adv["fee_basis"]
    top10 = adv.sort_values("fees", ascending=False).head(10)
    fig = px.bar(top10.sort_values("fees"), x="fees", y="advisor", orientation="h")
    fig.update_traces(marker_color=ACCENT)
    fig.update_layout(title=f"{top10.iloc[0]['advisor']} earned the most fees in {year}",
                      xaxis_title="Total fees", yaxis_title=None, xaxis_tickprefix="$")
    st.plotly_chart(fig, width="stretch")
    st.dataframe(
        top10[["advisor", "region", "fees", "fee_rate_bps"]],
        hide_index=True, width="stretch",
        column_config={
            "advisor": "Advisor", "region": "Region",
            "fees": st.column_config.NumberColumn("Fees", format="$%,.0f"),
            "fee_rate_bps": st.column_config.NumberColumn("Fee rate (bps)", format="%.1f"),
        },
    )
    st.download_button("Download top advisors (CSV)",
                       top10[["advisor", "region", "fees", "fee_rate_bps"]].to_csv(index=False),
                       file_name=f"top_advisors_{year}.csv", mime="text/csv")
