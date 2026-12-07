"""HW8: Wildcat Capital Insights, a multi-page Streamlit app.

Entry point: page config, data loaded once (cached), shared sidebar filters, navigation.
Run from the hw08 folder:  streamlit run streamlit_app.py
"""
import streamlit as st

from wildcat import data

st.set_page_config(page_title="Wildcat Capital Insights", page_icon="📈", layout="wide")


@st.cache_data(show_spinner="Loading Wildcat Capital data...")
def load_data():
    """Read the six CSVs once; return the monthly table and the client-month table."""
    tables = data.load_tables()
    return data.build_monthly(tables), data.client_snapshots(tables)


monthly, clients = load_data()
st.session_state["monthly"] = monthly
st.session_state["clients"] = clients

# Shared sidebar filters. key= stores each choice in st.session_state, so it
# stays the same when the reader moves between pages.
st.sidebar.title("Wildcat Capital")
st.sidebar.caption("Filters apply to every page")
years = sorted(int(y) for y in monthly["year"].unique())
st.sidebar.selectbox("Year", years, index=len(years) - 1, key="year")
st.sidebar.multiselect("Client tier", ["Retail", "HNW", "UHNW"], default=["Retail", "HNW", "UHNW"], key="tiers")
st.sidebar.multiselect("Region", sorted(monthly["region"].unique()),
                       default=sorted(monthly["region"].unique()), key="regions")

pages = st.navigation([
    st.Page("app_pages/growth_overview.py", title="Growth Overview", icon="📊", default=True),
    st.Page("app_pages/advisor_explorer.py", title="Advisor Explorer", icon="🧑‍💼"),
    st.Page("app_pages/client_explorer.py", title="Client Explorer", icon="🔎"),
    st.Page("app_pages/about.py", title="About", icon="ℹ️"),
])
pages.run()
