# Power BI → Streamlit map

The full visual-by-visual mapping (with what I added or changed and why) is in [`../spec.md`](../spec.md), section 2. Summary:

| Assignment 7 Power BI page | Screenshot | Streamlit page | Side-by-side |
|---|---|---|---|
| Page 1: Growth Drivers | `a7_page1_growth_drivers.png` | `app_pages/growth_overview.py` (Growth Overview) | `side_by_side_growth.png` |
| Page 2: Segment Detail (drill-through on tier) | `a7_page2_segment_detail.png` | `app_pages/segment_detail.py` (Segment Detail) | — |
| — (new) | — | `app_pages/advisor_explorer.py` (Advisor Explorer) | — |
| — (new) | — | `app_pages/client_explorer.py` (Client Explorer) | — |
| — (new) | — | `app_pages/about.py` (About) | — |

| Power BI element | Streamlit element |
|---|---|
| Card | `st.metric` (in `st.columns(..., border=True)`) |
| Slicer | sidebar widget with `key=` (`st.selectbox`, `st.multiselect`) |
| Waterfall / stacked bar / line | Plotly (`go.Waterfall`, `go.Bar`, `go.Scatter`) |
| Table / matrix | `st.dataframe` + `st.column_config` (no pandas Styler) |
| Data bars (min = 0) | `st.column_config.ProgressColumn(min_value=0)` |
| Conditional title (fx measure) | f-string built from `wildcat/metrics.py` values |
| Drill-through page | separate app page with a page-specific picker; sidebar filters carry over |
| Report page | app page via `st.navigation` / `st.Page` |
| Theme JSON | `.streamlit/config.toml` (accent #118DFF, as in the report) |
