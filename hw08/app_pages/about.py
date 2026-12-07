"""About: KPI definitions, data limitations and the audited AI-assisted summary (Part F.3)."""
import pandas as pd
import streamlit as st

from app_pages.common import caption

st.title("About this app")
caption("definitions and summary refer to 2024, all tiers and regions")

st.markdown("""
**Wildcat Capital Insights** rebuilds my Assignment 7 Power BI report (*"Where did 2024 growth come from?"*)
as a web app on the Wildcat Capital Clean data, and extends it with advisor and client drill-downs.
Every number comes from `wildcat/metrics.py`, and `tests/test_metrics.py` checks those functions against
the values I verified in Assignment 6 and Assignment 7.
""")

st.subheader("KPI definitions")
defs = pd.DataFrame([
    ["Ending AUM", "Balance", "Sum of AUM on the last snapshot month in the selection that has AUM", "ending_aum"],
    ["Ending AUM LY", "Balance", "Ending AUM of the year before", "growth_split"],
    ["AUM YoY %", "Rate", "Ending AUM ÷ Ending AUM LY − 1", "growth_split"],
    ["Net flows", "Flow", "Deposits − Withdrawals (Buy, Sell, Dividend and Advisory Fee rows ignored)", "net_flows"],
    ["Market change", "Derived", "(Ending AUM − Ending AUM LY) − Net flows", "growth_split"],
    ["Organic growth rate", "Rate", "Net flows ÷ Ending AUM LY", "growth_split"],
    ["Total fees", "Flow", "Sum of fee amounts", "total_fees"],
    ["Effective fee rate (bps)", "Rate", "Fees × 12 × 10,000 ÷ fee basis (aum_basis), from sums", "effective_fee_rate_bps"],
    ["Fee yield (bps)", "Rate", "Fees × 12 × 10,000 ÷ sum of monthly AUM", "fee_yield_bps"],
    ["Ending clients", "Balance", "Clients with a snapshot in the last month", "ending_clients"],
    ["AUM-weighted alpha", "Rate", "Σ(AUM × YTD alpha) ÷ Σ AUM at the last month, suspect returns excluded",
     "weighted_alpha"],
    ["Alpha signal", "Label", "Outperforming ≥ +2.00%, Lagging ≤ −2.00%, otherwise In line", "alpha_signal"],
], columns=["KPI", "Type", "Definition", "Function in metrics.py"])
st.dataframe(defs, hide_index=True, width="stretch", height=36 * (len(defs) + 1) + 3)
st.caption("Balances are never added across months; flows are summed; rates are recomputed from sums, never "
           "averaged. The first year (2020) has no prior year, so its YoY, Market change and Organic growth show n/a.")

st.subheader("Data limitations")
st.markdown("""
- **Synthetic data.** Wildcat Capital is a course data set; names, cities and amounts are generated.
- **Market change is a residual.** It is the AUM change that net new money does not explain: investment
  performance plus fees and other cash effects. Read it as "not new money", not as pure market return.
- **Suspect returns.** 3,875 of 129,547 client-month snapshots carry `is_return_suspect = 1`
  (some YTD returns above 9,000%). Weighted alpha excludes them; the Client Explorer hides them by default.
- **Region** is the advisor's region on each fact row, the same relationship the Power BI model uses.
- **Monthly grain.** Balances are month-start snapshots (Dec 1 is the year-end balance); transactions are
  daily and are rolled to the first of their month.
""")

st.subheader("Summary for the managing director")
st.info("**AI-assisted and audited.** Claude drafted this summary from my verified 2024 numbers. "
        "I edited it and checked every number against the metric functions and tests below. "
        "It is static text; the app makes no live AI calls.", icon=":material/fact_check:")
st.markdown("""
> Wildcat Capital ended 2024 with **$12.73B** in assets under management, up **19.6%** from $10.64B.
> Of the $2.08B increase, **$2.01B (96%)** came from market change and **$77.5M** from net new money,
> an organic growth rate of **0.73%**. Growth rode the market; client wins added little. Retail is the
> exception: net flows supplied **52%** of its AUM change, and its AUM-weighted alpha of **2.40%** is the
> only tier reading "Outperforming." UHNW holds **$9.65B**, 76% of the firm, at a fee yield of
> **36.1 bps** against 43.2 bps firm-wide, so the largest clients pay the lowest rate. The firm collected
> **$48.7M** in fees, an effective rate of **45.5 bps**, and firm alpha of **1.45%** reads "In line"
> with benchmarks. For 2025, the levers are net new money outside Retail and UHNW pricing.
""")

st.markdown("**Audit table**")
audit = pd.DataFrame([
    ["$12.73B Ending AUM 2024", "ending_aum", "test_2024_firm_kpis; HW7 reconciliation row 1"],
    ["+19.6% from $10.64B", "growth_split → aum_yoy, ending_aum_ly", "test_2024_growth_split"],
    ["$2.01B market change (96% of $2.08B)", "growth_split → market_change", "test_2024_growth_split"],
    ["$77.5M net flows", "net_flows", "test_2024_firm_kpis"],
    ["0.73% organic growth", "growth_split → organic_growth", "test_2024_growth_split"],
    ["Retail: flows 52% of AUM change", "growth_split on the Retail tier", "HW7 reconciliation (Retail rows)"],
    ["Retail alpha 2.40%, Outperforming", "weighted_alpha, alpha_signal", "test_weighted_alpha_excludes_suspect_returns"],
    ["UHNW $9.65B, fee yield 36.1 bps", "ending_aum, fee_yield_bps", "test_uhnw_page2_cards; HW7 page 2 rows"],
    ["Firm fee yield 43.2 bps", "fee_yield_bps", "HW6 Results table (2024: 43.15)"],
    ["$48.7M fees, 45.5 bps", "total_fees, effective_fee_rate_bps", "test_2024_firm_kpis"],
    ["Firm alpha 1.45%, In line", "weighted_alpha, alpha_signal", "test_weighted_alpha_excludes_suspect_returns"],
], columns=["Number in the summary", "Metric function", "Test or reconciliation row"])
st.dataframe(audit, hide_index=True, width="stretch", height=36 * (len(audit) + 1) + 3)
st.caption("Built by Charlie Goldsmith for MIS3060 Business Intelligence with AI, Villanova University, Fall 2026.")
