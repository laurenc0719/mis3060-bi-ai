"""Wildcat Capital Insights: entry point.

Runs on every click, before the selected page:
1. page config
2. load the data ONCE (cached) and share it with the pages through st.session_state
3. shared sidebar filters (Year, Client tier, Region), stored with key= so they persist across pages
4. st.navigation: run the selected page

Run locally from the hw08/ folder:  streamlit run streamlit_app.py
"""

import streamlit as st

from wildcat import data

st.set_page_config(
    page_title="Wildcat Capital Insights",
    page_icon=":material/insights:",
    layout="wide",
)


# ---------------------------------------------------------------------------
# 1. Data: read the CSVs and aggregate ONCE; every click after that reuses the cache
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner="Loading Wildcat Capital data...")
def get_data():
    """Load the six CSVs and build the two tables the pages use."""
    tables = data.load_tables()
    return {
        "monthly": data.build_monthly(tables),            # month x tier x advisor (4,500 rows)
        "clients": data.client_snapshots(tables),         # client x month (Client Explorer)
    }


app_data = get_data()
monthly = app_data["monthly"]

# ---------------------------------------------------------------------------
# 2. Shared sidebar filters (the Power BI slicers). key= keeps each choice in
#    st.session_state, so it survives switching pages.
# ---------------------------------------------------------------------------
YEARS = sorted(int(y) for y in monthly["year"].unique())
TIERS = ["Retail", "HNW", "UHNW"]
REGIONS = sorted(monthly["region"].unique())

# Defaults on the first run only (2024, everything selected)
st.session_state.setdefault("year", YEARS[-1])
st.session_state.setdefault("tiers", TIERS)
st.session_state.setdefault("regions", REGIONS)

with st.sidebar:
    st.header("Filters")
    st.selectbox("Year", YEARS, key="year")
    st.multiselect("Client tier", TIERS, key="tiers")
    st.multiselect("Region", REGIONS, key="regions")
    st.caption("These filters apply to every page.")


def describe(selected, everything):
    """'All' when everything is selected, 'None' when nothing is, otherwise the picked values."""
    if not selected:
        return "None"
    return "All" if set(selected) == set(everything) else ", ".join(selected)


st.session_state["filter_caption"] = (
    f"Year: {st.session_state.year} · Client tier: {describe(st.session_state.tiers, TIERS)} · "
    f"Region: {describe(st.session_state.regions, REGIONS)}"
)
# Pages read the data from here instead of re-reading the raw facts
st.session_state["app_data"] = app_data

# ---------------------------------------------------------------------------
# 3. Navigation: one file per page in app_pages/
# ---------------------------------------------------------------------------
pages = [
    st.Page("app_pages/growth_overview.py", title="Growth Overview", icon=":material/trending_up:", default=True),
    st.Page("app_pages/segment_detail.py", title="Segment Detail", icon=":material/pie_chart:"),
    st.Page("app_pages/advisor_explorer.py", title="Advisor Explorer", icon=":material/badge:"),
    st.Page("app_pages/client_explorer.py", title="Client Explorer", icon=":material/person_search:"),
    st.Page("app_pages/about.py", title="About", icon=":material/info:"),
]
st.navigation(pages).run()
