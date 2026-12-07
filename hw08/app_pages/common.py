"""Helpers shared by every page (not a page itself: streamlit_app.py doesn't list it).

Applies the shared sidebar filters in ONE place so every page filters the same way.
"""

import streamlit as st

# Week 11 / Assignment 7 colors: one accent, everything else grey
ACCENT = "#118DFF"      # market change, the story
GREY = "#C8C8C8"        # net flows / context
NEGATIVE = "#E66C37"    # decreases (color-blind safe with the blue)
TOTAL = "#252423"       # waterfall total
BENCH = "#7F7F7F"       # benchmark line

MARKET_CHANGE_CAVEAT = (
    "**Market Change** = AUM change − Net Flows. It is everything net new money doesn't explain: "
    "investment performance plus fees, dividends and other cash effects, and the timing gap between the "
    "Dec 1 balance and flows through Dec 31. It is not pure investment return."
)


def filters():
    """Return (year, tiers, regions, caption) from the shared sidebar."""
    ss = st.session_state
    return ss["year"], ss["tiers"], ss["regions"], ss["filter_caption"]


def filtered_monthly():
    """Monthly table filtered by the sidebar tiers and regions (ALL years, so pages can compare to last year)."""
    _, tiers, regions, _ = filters()
    monthly = st.session_state["app_data"]["monthly"]
    return monthly[monthly["client_tier"].isin(tiers) & monthly["region"].isin(regions)]


def filtered_clients():
    """Client-month table filtered by the sidebar tiers and regions (all years)."""
    _, tiers, regions, _ = filters()
    clients = st.session_state["app_data"]["clients"]
    return clients[clients["client_tier"].isin(tiers) & clients["region"].isin(regions)]


def page_header(title):
    """Page title plus the caption stating the active filters (so every screenshot shows them)."""
    st.title(title)
    st.caption(f"Filters: {filters()[3]}")


def stop_if_empty(df, what="this selection"):
    """Friendly warning + stop instead of a traceback or an empty chart."""
    if df is None or len(df) == 0:
        st.warning(f"No data for {what}. Pick at least one client tier and one region in the sidebar, "
                   "or loosen the page filters.")
        st.stop()
