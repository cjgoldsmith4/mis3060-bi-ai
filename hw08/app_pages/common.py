"""Helpers shared by the pages: read the shared filters, apply them once, caption, empty state.

Not a page itself (streamlit_app.py lists the pages explicitly).
"""
import streamlit as st

ACCENT = "#118DFF"      # one accent color (Week 11)
GREY = "#C8C8C8"
NEGATIVE = "#E66C37"
ALL_TIERS = ["Retail", "HNW", "UHNW"]


def filters():
    """The shared sidebar choices stored in st.session_state by streamlit_app.py."""
    return st.session_state["year"], st.session_state["tiers"], st.session_state["regions"]


def apply_filters(df):
    """Keep the selected tiers and regions (all years, so prior-year comparisons still work)."""
    _, tiers, regions = filters()
    return df[df["client_tier"].isin(tiers) & df["region"].isin(regions)]


def caption(extra=""):
    """One line under the title stating the active filters, so a screenshot can't be misread."""
    year, tiers, regions = filters()
    all_regions = sorted(st.session_state["monthly"]["region"].unique())
    tier_txt = "all tiers" if set(tiers) == set(ALL_TIERS) else ", ".join(tiers) or "no tier"
    reg_txt = "all regions" if set(regions) == set(all_regions) else ", ".join(regions) or "no region"
    st.caption(f"Filters: {year} · {tier_txt} · {reg_txt}{' · ' + extra if extra else ''}")


def stop_if_empty(df, what="this selection"):
    """Friendly warning and stop instead of a traceback or an empty chart."""
    if df.empty:
        st.warning(f"No data for {what}. Select at least one client tier and one region in the sidebar, "
                   "or loosen the page filters.")
        st.stop()
