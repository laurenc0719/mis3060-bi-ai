# HW8 App Spec — Wildcat Capital Insights

**Request from the managing director:** *"Give us one app where we can see how the firm, each advisor and each client is doing — and trust the numbers."*

**Design source:** my Assignment 7 Power BI report (`design/a7_page1_growth_drivers.png`, `design/a7_page2_segment_detail.png`). Its two pages become the first two app pages; the Advisor and Client Explorers extend it. All KPI logic lives in `wildcat/metrics.py` and is tested against my Assignment 6 verified values.

## 1. Users and questions

| Page | Who opens it | The one question it answers |
|---|---|---|
| **Growth Overview** | Managing director | Where did AUM growth come from (markets or net new money), and which tiers and regions drove it? |
| **Segment Detail** | Managing director, tier heads | How big, how profitable and how well-performing is one client tier, and who are its biggest clients? |
| **Advisor Explorer** | Managing director, advisors | Which advisors price above or below the firm, and how is one advisor's book doing? |
| **Client Explorer** | Advisors, client service | Which clients match my filters, and is this client beating their benchmark? |
| **About** | Anyone checking the numbers | How is each KPI defined, what are the data limits, and can I trust the summary? |

## 2. Design from Power BI

### Page 1: Growth Drivers → **Growth Overview**
| Power BI visual | Streamlit element | Add / change |
|---|---|---|
| Year slicer (single select) | `st.selectbox("Year", key="year")` in the sidebar | Shared by all pages |
| Region slicer (multi-select) | `st.multiselect("Region", key="regions")` in the sidebar | Shared by all pages |
| — | `st.multiselect("Client tier", key="tiers")` in the sidebar | **Add:** tier is a sidebar filter (Power BI filtered tier by clicking the bar) |
| Subtitle "Year: 2024 · Region: All · All tiers" | `st.caption` on every page | Same idea, every page |
| 4 KPI cards (Ending AUM + YoY, Net Flows, Market Change, Organic Growth) | `st.metric` ×4 in `st.columns(4, border=True)` | YoY shown as the metric delta |
| Waterfall with `Growth Title` (fx) | `go.Waterfall` + `growth_title()` (Python port of the DAX measure) | Same rules: 2020 / negative year / all-positive cases |
| Market Change caveat text box | `st.markdown` | Same text |
| Stacked bar by tier (net flows grey, market change blue) | Plotly horizontal stacked bar, `barmode="relative"` | **Change:** negative market change turns orange (Power BI kept blue) so 2022 reads correctly; YoY and organic growth in the hover (were tooltips) |
| Stacked bar by region | Same chart function | Same encoding as tier, as in A7 |
| — | AUM trend line, all years, selected year shaded | **Add:** the assignment requires an AUM trend on this page |
| Tier bar → drill-through to Segment Detail | Separate page with a tier picker | **Change:** Streamlit has no right-click drill-through, so the drill is a page with `st.segmented_control` |

### Page 2: Segment Detail → **Segment Detail**
| Power BI visual | Streamlit element | Add / change |
|---|---|---|
| Drill-through filter on client tier | `st.segmented_control` (page-specific, `key="segment_tier"`), options limited to the sidebar tiers | Keeps year and region from the sidebar, like "Keep all filters" |
| Dynamic subtitle (Segment · Year · Region) | `st.caption` with active filters | |
| 5 KPI cards (Ending AUM, Ending Clients, Avg AUM per Client, Fee Yield, AUM-Weighted Alpha + Alpha Signal) | `st.metric` ×5; signal as a caption under the alpha card | |
| Line chart, AUM by month | Plotly line | Insight title instead of a label title |
| Top 10 table with data bars (min = 0) | `st.dataframe` + `st.column_config.ProgressColumn(min_value=0)` | Same columns as Power BI (ID, client, Ending AUM, alpha) |
| Back button | Sidebar navigation | |

### New pages (extend the report)
| Page | Streamlit elements |
|---|---|
| Advisor Explorer | scorecard `st.dataframe` with `st.column_config` (AUM, clients, fees, fee rate, **gap vs. firm**, flag); diverging gap bar chart; CSV download; `st.selectbox` drill → 5 KPI cards, trend line, top 10 clients |
| Client Explorer | page filters (risk profile, AUM range slider, exclude suspect returns); client list with `st.column_config`; CSV `st.download_button`; `st.selectbox` client detail → 4 KPI cards, return vs. benchmark line chart, balance history |
| About | KPI definitions, data limitations, audited AI-assisted summary + audit table |

**Also added beyond Power BI:** tested metrics module (`pytest`), downloads, empty-state warnings, public deployment.

## 3. Data plan

| Page | Table | Grain |
|---|---|---|
| Growth Overview | `monthly` | month × client tier × advisor (4,500 rows) |
| Segment Detail | `monthly` (cards, trend); `clients` (top 10) | month × tier × advisor; client × month |
| Advisor Explorer | `monthly` (scorecard, drill cards, trend); `clients` (top 10) | as above |
| Client Explorer | `clients` | client × month (129,547 rows) |
| About | static text + definitions | — |

`monthly` = `build_monthly()`: Ending AUM, clients, fees, fee basis, net flows, and the alpha parts (`alpha_num` = Σ aum × active_alpha_ytd, `alpha_den` = Σ aum, both on non-suspect rows only). `clients` = `client_snapshots()`: one row per client per month with name, tier, risk profile, advisor, region and benchmark name.

| Balances (last month in the selection, never summed across months) | Flows (summed) | Rates (recomputed from sums) |
|---|---|---|
| Ending AUM, Ending AUM LY, Ending Clients, Avg AUM per Client, AUM-Weighted Alpha (last snapshot), a client's AUM and YTD returns | Net Flows, Total Fees, fee basis, snapshot AUM *as a denominator* for Fee Yield | AUM YoY %, Organic Growth, Effective Fee Rate, Fee Yield, Gap vs. firm |

Market Change = (Ending AUM − Ending AUM LY) − Net Flows is derived, and n/a when there is no prior year.

## 4. Shared state

| Filter | Where | Key | Applies to |
|---|---|---|---|
| Year | sidebar | `year` | every page (default: latest year, 2024) |
| Client tier | sidebar | `tiers` | every page (default: all) |
| Region | sidebar | `regions` | every page (default: all) |
| Segment | Segment Detail | `segment_tier` | that page (options = sidebar tiers) |
| Advisor | Advisor Explorer | `advisor_pick` | that page |
| Risk profile, AUM range, exclude suspect | Client Explorer | `client_risk`, `client_aum`, `client_exclude_suspect` | that page |
| Client | Client Explorer | `client_pick` | that page |

The sidebar is drawn in `streamlit_app.py` before `st.navigation(...).run()`, so the same widgets (same keys) are on screen for every page and their values survive page switches. The data is loaded once through `@st.cache_data` and shared through `st.session_state["app_data"]`; filtering happens in one place (`app_pages/common.py`).
