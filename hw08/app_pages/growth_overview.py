"""Growth Overview: rebuilds the Assignment 7 Growth Drivers page.

Question: where did this year's AUM growth come from, net new money or markets?
"""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from app_pages.common import ACCENT, GREY, NEGATIVE, apply_filters, caption, filters, stop_if_empty
from wildcat import metrics as M

year, _, _ = filters()
seg = apply_filters(st.session_state["monthly"])
cur = seg[seg["year"] == year]

st.title("Growth Overview")
caption()
stop_if_empty(cur)

g = M.growth_split(seg, year)
change = g["ending_aum"] - g["ending_aum_ly"]
has_ly = g["market_change"] == g["market_change"]  # False only for NaN (first year)

# Insight headline, computed from the data
if has_ly and change > 0 and g["market_change"] > 0 and g["net_flows"] > 0:
    share = g["market_change"] / change
    st.subheader(f"Markets drove {share:.0%} of {year} AUM growth; net new money added {1 - share:.0%}")
elif has_ly:
    st.subheader(f"AUM {'grew' if change > 0 else 'fell'} {M.money(abs(change))} in {year}: "
                 f"net flows {M.money(g['net_flows'])}, market change {M.money(g['market_change'])}")
else:
    st.subheader(f"{year} is the first year in the data, so there is no prior year to compare")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Ending AUM", M.money(g["ending_aum"]),
          None if not has_ly else f"{g['aum_yoy']:+.2%} YoY vs {M.money(g['ending_aum_ly'])}",
          help="Balance on the last snapshot of the year (Dec 1), summed across clients", border=True)
c2.metric("Net flows", M.money(g["net_flows"]), help="Deposits minus withdrawals", border=True)
c3.metric("Market change", M.money(g["market_change"]),
          help="(Ending AUM − Ending AUM a year earlier) − Net flows: the AUM change net new money "
               "does not explain (performance, fees and other cash effects)", border=True)
c4.metric("Organic growth rate", M.pct(g["organic_growth"]),
          help="Net flows ÷ Ending AUM a year earlier", border=True)

if not has_ly:
    st.info("The growth split needs a prior year. Pick 2021 or later to see it.")
else:
    left, right = st.columns([2, 3])
    with left:
        wf = go.Figure(go.Waterfall(
            x=["Net flows", "Market change", "Total change"], measure=["relative", "relative", "total"],
            y=[g["net_flows"], g["market_change"], 0],
            text=[M.money(g["net_flows"]), M.money(g["market_change"]), M.money(change)],
            textposition="outside",
            increasing={"marker": {"color": ACCENT}}, decreasing={"marker": {"color": NEGATIVE}},
            totals={"marker": {"color": "#555555"}}, connector={"line": {"color": GREY}},
        ))
        wf.update_layout(
            title=dict(text=f"AUM changed {M.money(change)}:<br>{M.money(g['net_flows'])} from net flows, "
                            f"{M.money(g['market_change'])} from markets", font=dict(size=15)),
            yaxis=dict(tickprefix="$", rangemode="tozero"), height=460, showlegend=False,
        )
        st.plotly_chart(wf, width="stretch")

    def split(col):
        rows = []
        for key, grp in seg.groupby(col):
            s = M.growth_split(grp, year)
            rows.append({col: key, "Net flows": s["net_flows"], "Market change": s["market_change"],
                         "Total": s["ending_aum"] - s["ending_aum_ly"]})
        return pd.DataFrame(rows).sort_values("Total")

    with right:
        for col, label in [("client_tier", "Client tier"), ("region", "Region")]:
            d = split(col)
            top, bottom = d.iloc[-1], d.iloc[0]
            if (d["Total"] <= 0).any():
                # Review fix: a share of a negative change reads as nonsense ("-2% of its AUM change")
                title = f"{bottom[col]} had the largest AUM drop ({M.money(bottom['Total'])})"
            elif col == "client_tier":
                d["flow_share"] = d["Net flows"] / d["Total"]
                lean = d.sort_values("flow_share").iloc[-1]
                title = (f"{lean[col]} leans most on new money: net flows were "
                         f"{lean['flow_share']:.0%} of its AUM change")
            else:
                title = f"{top[col]} added the most AUM ({M.money(top['Total'])})"
            long = d.melt(id_vars=[col], value_vars=["Net flows", "Market change"],
                          var_name="Component", value_name="Amount")
            fig = px.bar(long, x="Amount", y=col, color="Component", orientation="h", barmode="relative",
                         color_discrete_map={"Net flows": ACCENT, "Market change": GREY},
                         category_orders={col: list(d[col])[::-1]},
                         hover_data={"Amount": ":$,.0f"})
            fig.update_layout(title=dict(text=title, font=dict(size=15)), xaxis_tickprefix="$",
                              xaxis_title=None, yaxis_title=None, legend_title=None, height=260,
                              margin=dict(t=45, b=10), legend=dict(orientation="h", yanchor="top", y=-0.18, x=0))
            st.plotly_chart(fig, width="stretch")

# AUM trend: summed within each month only
trend = seg.groupby("month", as_index=False)["ending_aum"].sum()
trend["Year"] = trend["month"].dt.year
trend["color"] = trend["Year"].eq(year)
fig = px.line(trend, x="month", y="ending_aum", markers=True)
fig.update_traces(line_color=GREY, marker_color=[ACCENT if c else GREY for c in trend["color"]])
first, last = trend["ending_aum"].iloc[0], trend["ending_aum"].iloc[-1]
fig.update_layout(title=f"AUM grew from {M.money(first)} to {M.money(last)} over five years; {year} in blue",
                  yaxis=dict(title=None, tickprefix="$", rangemode="tozero"), xaxis_title=None, height=380)
st.plotly_chart(fig, width="stretch")

st.caption("Market Change caveat: it is the AUM change that net new money does not explain (investment "
           "performance plus fees and other cash effects), so read it as \"not new money\", not as pure market "
           "return. Region = the advisor's region.")
