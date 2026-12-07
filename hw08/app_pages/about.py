"""About: KPI definitions, data limitations, and the audited AI-assisted summary (Part F.3)."""

import pandas as pd
import streamlit as st

from app_pages.common import MARKET_CHANGE_CAVEAT, page_header

page_header("About this app")

st.markdown(
    "**Wildcat Capital Insights** rebuilds my Assignment 7 Power BI report (*Where did 2024 growth come "
    "from?*) as a Streamlit app and extends it with advisor and client drill-downs. Every number comes from "
    "`wildcat/metrics.py`, which is tested against my Assignment 6 verified values (`tests/test_metrics.py`)."
)

# ---------------------------------------------------------------------------
# Audited AI-assisted summary (static text: no live API calls)
# ---------------------------------------------------------------------------
st.header("2024 summary for the managing director")
st.caption(":material/smart_toy: AI-assisted and audited: drafted by Claude from my verified 2024 numbers, "
           "edited by me, and every number checked in the audit table below. Static text, not generated live. "
           "Figures are for 2024, all tiers and regions, so they don't change with the sidebar filters.")

SUMMARY = """
On paper, 2024 was a great year for Wildcat, with AUM growing **19.58%** from $10.64B to
**$12.73B**. But look at where that **$2.08B** increase came from, and the story changes. Markets
drove **$2.01B (96%)**, while net new money brought in **$77.5M (4%)**, an organic growth rate of
**0.73%**. In other words, the market did the heavy lifting, not Wildcat. UHNW clients added the
most dollars (**$1.58B**) but only **$8.1M** in net flows (0.10% organic). Retail is the only tier
where new money mattered: **$44.2M**, about half of its $85.7M increase (**9.87%** organic). Every
region grew **19%–20%**, with the Northeast leading in dollars (**$735.3M**). Fees were **$48.7M**
(an effective **45.53 bps**), and AUM-weighted alpha was **1.45%**, in line with benchmarks. But
market-driven growth is never guaranteed: in 2022, AUM fell 7.0%. Wildcat can't control the market,
so client acquisition is the one lever it truly cannot afford to ignore.
"""
with st.container(border=True):
    st.markdown(SUMMARY)

st.subheader("Audit table")
audit = pd.DataFrame([
    ["Ending AUM $12.73B", "ending_aum()", "test_firm_2024_kpis · A6 row Ending AUM, 2024 = 12,729,572,078.86"],
    ["Up 19.58% from $10.64B", "growth_split()['aum_yoy_pct'], ['ending_aum_ly']", "test_growth_split_2024 · A7 rows AUM YoY %, Ending AUM LY (2024)"],
    ["$2.08B increase", "growth_split()['aum_change']", "test_growth_split_2024 (net flows + market change = AUM change)"],
    ["Market change $2.01B (96%)", "growth_split()['market_change']", "test_growth_split_2024 · A7 row Market Change, 2024 = 2,007,087,286.60"],
    ["Net flows $77.5M (4%)", "net_flows()", "test_firm_2024_kpis · A7 row Net Flows, 2024 = 77,513,055.26"],
    ["Organic growth 0.73%", "growth_split()['organic_growth_rate']", "test_growth_split_2024 · A6 row Organic Growth Rate, 2024"],
    ["UHNW +$1.58B, $8.1M net flows, 0.10% organic", "growth_split() on UHNW", "A7 rows UHNW 2024 · A6 row Organic Growth Rate, 2024|UHNW"],
    ["Retail $44.2M net flows of $85.7M, 9.87% organic", "growth_split() on Retail", "A7 rows Retail 2024 · A6 row Organic Growth Rate, 2024|Retail"],
    ["Every region grew 19%–20%", "growth_split()['aum_yoy_pct'] by region", "Growth Overview region chart (hover) · A7 region rows (AUM, AUM LY)"],
    ["Northeast $735.3M", "growth_split()['aum_change'] on Northeast", "test_segment_region_northeast_2024"],
    ["Fees $48.7M at 45.53 bps", "total_fees(), effective_fee_rate_bps()", "test_firm_2024_kpis · ties to A6 Fee Yield 2024 × snapshot AUM; ICE 12 firm rate 45.53 bps"],
    ["Alpha 1.45%, in line", "weighted_alpha(), alpha_signal()", "test_alpha_excludes_suspect_returns · A6 row AUM-Weighted Alpha, 2024 = 0.014480"],
    ["2022 AUM fell 7.0%", "growth_split(df, 2022)", "test_negative_market_year_2022 · A6 row AUM YoY %, 2022 = −7.01%"],
], columns=["Number in the summary", "Metric function", "Test or reconciliation row"])
st.dataframe(audit, hide_index=True, width="stretch", height=35 * (len(audit) + 1) + 3)

# ---------------------------------------------------------------------------
# KPI definitions
# ---------------------------------------------------------------------------
st.header("KPI definitions")
st.markdown("""
| KPI | Definition | Type |
|---|---|---|
| **Ending AUM** | Sum of client AUM on the **last monthly snapshot** in the selection | Balance: never added across months |
| **Ending AUM LY** | Ending AUM of the previous year (n/a for 2020, the first year) | Balance |
| **AUM YoY %** | (Ending AUM − Ending AUM LY) ÷ Ending AUM LY | Rate from sums |
| **Net Flows** | Deposits − Withdrawals (dividends, buys and sells are not flows) | Flow: summed |
| **Market Change** | (Ending AUM − Ending AUM LY) − Net Flows | Derived; n/a with no prior year |
| **Organic Growth Rate** | Net Flows ÷ Ending AUM LY | Rate from sums |
| **Total Fees** | Sum of fee dollars | Flow: summed |
| **Effective Fee Rate (bps)** | Fees × 12 × 10,000 ÷ sum of billed AUM basis | Rate from sums |
| **Fee Yield (bps)** | Fees × 12 × 10,000 ÷ sum of monthly snapshot AUM (includes unbilled AUM, so it is lower) | Rate from sums |
| **Ending Clients** | Clients with a snapshot in the last month | Balance (count) |
| **AUM-Weighted Alpha** | Σ(AUM × active alpha YTD) ÷ Σ AUM on the last snapshot, **suspect returns excluded** | Rate from sums |
| **Alpha Signal** | Outperforming if alpha ≥ +2%, Lagging if ≤ −2%, otherwise In line | Label |
| **Gap vs. firm (bps)** | Advisor's effective fee rate − the firm's, same filters; flagged beyond ±2 bps | Rate from sums |
""")

# ---------------------------------------------------------------------------
# Data limitations
# ---------------------------------------------------------------------------
st.header("Data limitations")
st.markdown(f"""
- **Synthetic data.** Wildcat Capital is a course dataset (2,500 clients, 25 advisors, Jan 2020 – Dec 2024),
  not a real firm. Use it to practice the method, not to draw real investment conclusions.
- {MARKET_CHANGE_CAVEAT}
- **Snapshot timing.** AUM is a snapshot dated the 1st of each month, so "Ending AUM 2024" is the
  **Dec 1, 2024** balance, while net flows run through Dec 31. Market Change absorbs that timing gap.
- **Suspect returns.** 3,875 snapshot rows are flagged `is_return_suspect = 1` (e.g. alpha of +231% on
  average at the last 2024 snapshot). Every alpha KPI excludes them; the Client Explorer hides them by default.
- **Unbilled AUM.** About 5% of 2024 snapshot AUM has no fee row, which is why Fee Yield (43.15 bps) is
  lower than the Effective Fee Rate (45.53 bps). The data can't say whether these are waivers or missing records.
- **No prior year for 2020.** AUM YoY, Market Change and Organic Growth show *n/a* for 2020, never 0.
- **Advisor assignment.** Each fact row carries its advisor; in this data every client stays with one advisor.
""")
