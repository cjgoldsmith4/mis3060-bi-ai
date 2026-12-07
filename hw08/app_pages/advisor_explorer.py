"""Advisor Explorer: extends the Assignment 7 report with an advisor scorecard and drill-down.

Question: which advisors manage the most, and whose pricing sits far from the firm's rate?
"""
import pandas as pd
import plotly.express as px
import streamlit as st

from app_pages.common import ACCENT, GREY, apply_filters, caption, filters, stop_if_empty
from wildcat import metrics as M

GAP_FLAG_BPS = 3.0  # flag an advisor whose fee rate sits 3+ bps away from the firm's

year, _, _ = filters()
seg = apply_filters(st.session_state["monthly"])
cur = seg[seg["year"] == year]

st.title("Advisor Explorer")
caption()
stop_if_empty(cur)

firm_rate = M.effective_fee_rate_bps(cur)
rows = []
for (adv_id, adv, region), grp in seg.groupby(["advisor_id", "advisor", "region"]):
    g_cur = grp[grp["year"] == year]
    if g_cur.empty:
        continue
    split = M.growth_split(grp, year)
    rate = M.effective_fee_rate_bps(g_cur)
    gap = rate - firm_rate
    flag = ("Above firm rate" if gap >= GAP_FLAG_BPS else "Below firm rate" if gap <= -GAP_FLAG_BPS
            else "Near firm rate")
    rows.append({"advisor_id": adv_id, "Advisor": adv, "Region": region,
                 "Ending AUM": split["ending_aum"], "AUM YoY": split["aum_yoy"],
                 "Clients": M.ending_clients(g_cur), "Fees": M.total_fees(g_cur),
                 "Fee rate (bps)": rate, "Gap vs firm (bps)": gap, "Flag": flag,
                 "Alpha": M.weighted_alpha(g_cur)})
card = pd.DataFrame(rows).sort_values("Ending AUM", ascending=False).reset_index(drop=True)
card["AUM ($M)"] = card["Ending AUM"] / 1e6   # display columns; the raw ones keep full precision
card["AUM YoY %"] = card["AUM YoY"] * 100
card["Alpha %"] = card["Alpha"] * 100

top = card.iloc[0]
n_flag = (card["Flag"] != "Near firm rate").sum()
st.subheader(f"{top['Advisor']} manages the most AUM ({M.money(top['Ending AUM'])}); "
             f"{n_flag} of {len(card)} advisors price {GAP_FLAG_BPS:.0f}+ bps away from the firm's {firm_rate:.1f} bps")

st.dataframe(
    card[["Advisor", "Region", "AUM ($M)", "AUM YoY %", "Clients", "Fees", "Fee rate (bps)",
          "Gap vs firm (bps)", "Flag", "Alpha %"]],
    hide_index=True, width="stretch", height=420,
    column_config={
        "AUM ($M)": st.column_config.ProgressColumn(
            "Ending AUM", format="$%.1fM", min_value=0.0, max_value=float(card["AUM ($M)"].max())),
        "AUM YoY %": st.column_config.NumberColumn("AUM YoY", format="%+.1f%%"),
        "Clients": st.column_config.NumberColumn("Clients", format="%d"),
        "Fees": st.column_config.NumberColumn("Fees", format="$%,.0f"),
        "Fee rate (bps)": st.column_config.NumberColumn("Fee rate (bps)", format="%.1f"),
        "Gap vs firm (bps)": st.column_config.NumberColumn("Gap vs firm (bps)", format="%+.1f",
                                                           help="Advisor fee rate − firm fee rate"),
        "Alpha %": st.column_config.NumberColumn("AUM-weighted alpha", format="%+.2f%%",
                                               help="YTD alpha at the last snapshot, suspect returns excluded"),
    },
)
st.caption(f"Fee rate = fees × 12 × 10,000 ÷ fee basis, recomputed from sums. Flag at ±{GAP_FLAG_BPS:.0f} bps "
           "from the firm rate under the same filters.")

st.divider()
st.subheader("Drill into one advisor")
choice = st.selectbox("Advisor", card["Advisor"], key="advisor_pick")
row = card[card["Advisor"] == choice].iloc[0]
adv_all = seg[seg["advisor_id"] == row["advisor_id"]]
adv_cur = adv_all[adv_all["year"] == year]

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Ending AUM", M.money(row["Ending AUM"]),
          None if row["AUM YoY"] != row["AUM YoY"] else f"{row['AUM YoY']:+.1%} YoY", border=True)
k2.metric("Clients", f"{row['Clients']:,}", border=True)
k3.metric("Fees", M.money(row["Fees"]), border=True)
k4.metric("Fee rate", f"{row['Fee rate (bps)']:.1f} bps", f"{row['Gap vs firm (bps)']:+.1f} bps vs firm",
          delta_color="off", border=True)
k5.metric("AUM-weighted alpha", M.pct(row["Alpha"]), M.alpha_signal(row["Alpha"]) or None,
          delta_color="off", border=True)

tr = adv_all.groupby("month", as_index=False)["ending_aum"].sum()
fig = px.line(tr, x="month", y="ending_aum", markers=True)
fig.update_traces(line_color=ACCENT, marker_color=ACCENT)
fig.update_layout(title=f"{choice}'s AUM: {M.money(tr['ending_aum'].iloc[0])} to "
                        f"{M.money(tr['ending_aum'].iloc[-1])} since 2020",
                  yaxis=dict(title=None, tickprefix="$", rangemode="tozero"), xaxis_title=None, height=400)
st.plotly_chart(fig, width="stretch")

cl = st.session_state["clients"]
_, tiers, _ = filters()
cl = cl[(cl["advisor_id"] == row["advisor_id"]) & (cl["year"] == year) & cl["client_tier"].isin(tiers)]
last = cl["month"].max()
top10 = cl[cl["month"] == last].nlargest(10, "aum")
share = top10["aum"].sum() / row["Ending AUM"] if row["Ending AUM"] else float("nan")
st.markdown(f"**Top 10 clients hold {M.pct(share, 1)} of {choice}'s AUM**")
top10 = top10.assign(return_ytd=top10["return_ytd"] * 100, active_alpha_ytd=top10["active_alpha_ytd"] * 100)
st.dataframe(
    top10[["client_id", "client_name", "client_tier", "risk_profile", "aum", "return_ytd",
           "active_alpha_ytd", "is_return_suspect"]],
    hide_index=True, width="stretch",
    column_config={
        "client_id": st.column_config.NumberColumn("ID", format="%d"),
        "client_name": "Client", "client_tier": "Tier", "risk_profile": "Risk profile",
        "aum": st.column_config.NumberColumn("AUM", format="$%,.0f"),
        "return_ytd": st.column_config.NumberColumn("Return YTD", format="%.2f%%"),
        "active_alpha_ytd": st.column_config.NumberColumn("Alpha YTD", format="%+.2f%%"),
        "is_return_suspect": st.column_config.CheckboxColumn("Suspect return"),
    },
)
