# HW8 App Spec: Wildcat Capital Insights

Charlie Goldsmith | MIS3060 Business Intelligence with AI

The managing director asked for "one app where we can see how the firm, each advisor and each client is doing, and trust the numbers." This spec turns my Assignment 7 Power BI report into a multi-page Streamlit app and plans the additions.

## 1. Users and questions

| Page | Who opens it | The one question it answers |
|---|---|---|
| Growth Overview | Managing director, leadership | Where did this year's AUM growth come from: net new money or markets? |
| Advisor Explorer | Head of advice, regional leads | Which advisors manage the most, and whose pricing sits far from the firm's rate? |
| Client Explorer | Advisors, client service | Which clients match a profile, and did a given client beat their benchmark? |
| About | Anyone checking the numbers | How is each KPI defined, what are the data limits, and what is the headline story? |

## 2. Design from Power BI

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

## 3. Data plan

| Page | Table | Grain |
|---|---|---|
| Growth Overview | `monthly` (from `build_monthly`) | month × client tier × advisor (4,500 rows) |
| Advisor Explorer | `monthly` for the scorecard and drill KPIs; `clients` for the top 10 | advisor rows grouped from `monthly`; client-month for top 10 |
| Client Explorer | `clients` (from `client_snapshots`) | client × month (129,547 rows) |
| About | static text + metric results | n/a |

**Balances** (last month in the selection, never summed across months): Ending AUM, Ending AUM LY, Ending clients, AUM-weighted alpha (weighted at the last month), a client's AUM and YTD return.

**Flows** (summed over the months selected): Total fees, Net flows (Deposits − Withdrawals only), fee basis, alpha numerator/denominator parts within a month.

**Rates** (recomputed from sums): Effective fee rate, Fee yield, AUM YoY %, Organic growth rate, Gap vs firm.

## 4. Shared state

| Filter | Where | Stored as |
|---|---|---|
| Year | Sidebar, every page | `st.session_state["year"]` |
| Client tier | Sidebar, every page | `st.session_state["tiers"]` |
| Region | Sidebar, every page | `st.session_state["regions"]` |
| Advisor drill | Advisor Explorer | `st.session_state["advisor_pick"]` |
| Risk profile, AUM range, hide suspect returns, client pick | Client Explorer | `ce_risk`, `ce_aum`, `ce_suspect`, `ce_client` |

The sidebar widgets live in `streamlit_app.py`, which runs before every page, so a choice made on one page stays when the reader moves to another. Every page prints a caption with the active filters.
