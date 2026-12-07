# Power BI → Streamlit map (Assignment 7 → HW8)

Screenshots of both Assignment 7 pages are in `design/` (`powerbi_page1_growth_drivers.png`, `powerbi_page2_segment_detail.png`), and `design/side_by_side_growth_overview.png` puts the Power BI page next to the Streamlit page with the same filters.

### Page 1: Growth Drivers → Growth Overview

| Power BI visual | Streamlit element | Add / change |
|---|---|---|
| Title + insight text box ("Markets drove 96% …") | `st.title` + `st.subheader` computed from the data | Changed: the headline switches to "AUM fell $X" in a down year (2022) |
| Year slicer, Risk profile slicer | Sidebar `selectbox` (Year), `multiselect` (Client tier, Region) with `key=` | Changed: Risk profile moves to the Client Explorer, where client-level rows exist; Tier and Region become shared filters |
| 4 KPI cards: Ending AUM (YoY), Net flows, Market change, Organic growth | `st.metric` × 4 in `st.columns(4)`, YoY as the delta | Same |
| Waterfall: net flows → market change → total | Plotly `go.Waterfall` | Same |
| Stacked bars by client tier (net flows vs market change) | Plotly `px.bar`, relative barmode, accent = net flows | Same insight title rule |
| Stacked bars by region | Plotly `px.bar` | Same |
| Caveat text box | `st.caption` | Same |
| (none) | AUM trend line, 2020–2024, selected year highlighted | Added: the spec asks for an AUM trend |

### Page 2: Segment Detail (drill-through) → Advisor Explorer + Client Explorer

| Power BI visual | Streamlit element | Add / change |
|---|---|---|
| Drill-through from a tier bar | Sidebar tier filter + `selectbox` drill on each explorer page | Changed: Streamlit has no right-click drill-through |
| 6 cards: Ending AUM, Ending clients, Avg AUM per client, Fee yield, AUM-weighted alpha, Alpha signal | `st.metric` cards on the advisor drill (AUM, clients, fees, fee rate, alpha + signal) and client detail | Changed: cards describe one advisor or one client instead of one tier |
| Line: tier AUM by month | Plotly line: advisor AUM by month | Changed grain: advisor |
| Top 10 clients table | `st.dataframe` top 10 clients of the chosen advisor, `st.column_config` formatting | Same idea, per advisor |
| (none) | Advisor scorecard for all 25 advisors with gap vs firm and a flag | Added |
| (none) | Client list with risk-profile, AUM-range and suspect-return filters, CSV download | Added |
| (none) | Client return vs benchmark line | Added |
| (none) | `tests/test_metrics.py` | Added: the numbers are tested, not just displayed |
