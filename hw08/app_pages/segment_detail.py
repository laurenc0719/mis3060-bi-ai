"""Segment Detail: rebuilds Assignment 7 Page 2 (the client-tier drill-through) as its own page."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from app_pages.common import ACCENT, filtered_clients, filtered_monthly, filters, page_header, stop_if_empty
from wildcat import metrics as m

page_header("Segment Detail")

year, tiers, regions, _ = filters()
stop_if_empty(tiers, "this selection: no client tier is selected")

# Page-specific filter: which tier to drill into (only tiers picked in the sidebar are offered)
if st.session_state.get("segment_tier") not in tiers:
    st.session_state["segment_tier"] = "HNW" if "HNW" in tiers else tiers[0]
tier = st.segmented_control("Segment (client tier)", tiers, key="segment_tier")
if tier is None:  # the user clicked the selected option off
    st.info("Pick a segment above.")
    st.stop()

df = filtered_monthly()
seg = df[(df["client_tier"] == tier) & (df["year"] == year)]
stop_if_empty(seg, f"{tier} in {year}")

alpha = m.weighted_alpha(seg)

# ---------------------------------------------------------------------------
# KPI cards (Assignment 7 Page 2)
# ---------------------------------------------------------------------------
c = st.columns(5, border=True)
c[0].metric("Ending AUM", m.money(m.ending_aum(seg)))
c[1].metric("Ending Clients", f"{m.ending_clients(seg):,}")
c[2].metric("Avg AUM per Client", m.money(m.avg_aum_per_client(seg)))
c[3].metric("Fee Yield (bps)", f"{m.fee_yield_bps(seg):.2f}")
c[4].metric("Weighted Alpha", m.pct(alpha), help="AUM-weighted active alpha YTD on the last snapshot, suspect returns excluded")
c[4].caption(f"Alpha signal: **{m.alpha_signal(alpha)}** (±2% thresholds)")

left, right = st.columns([1, 1.1])

# ---------------------------------------------------------------------------
# Trend: the segment's AUM by month in the selected year
# ---------------------------------------------------------------------------
with left:
    trend = seg.groupby("month", as_index=False)["ending_aum"].sum()  # within a month only
    first, last = trend["ending_aum"].iloc[0], trend["ending_aum"].iloc[-1]
    fig = go.Figure(go.Scatter(x=trend["month"], y=trend["ending_aum"] / 1e6, mode="lines+markers",
                               line={"color": ACCENT},
                               hovertemplate="%{x|%b %Y}: $%{y:,.1f}M<extra></extra>"))
    fig.update_layout(
        title={"text": f"{tier} AUM went from {m.money(first)} to {m.money(last)} during {year}",
               "subtitle": {"text": "Balance on each monthly snapshot (dated the 1st), $M · axis does not start at zero"}},
        height=430, margin={"t": 80})
    fig.update_yaxes(tickprefix="$", ticksuffix="M", tickformat=",.0f", title=None, gridcolor="#EEEEEE")
    fig.update_xaxes(title=None)
    st.plotly_chart(fig, width="stretch")

# ---------------------------------------------------------------------------
# Top 10 clients by Ending AUM (each client's last snapshot in the year)
# ---------------------------------------------------------------------------
with right:
    cl = filtered_clients()
    cl = cl[(cl["client_tier"] == tier) & (cl["year"] == year)]
    last = m.clients_at_last_month(cl)  # a balance: clients on the segment's last snapshot (same as the cards)
    # Alpha per client follows the same rule as the KPI: suspect returns are excluded (shown blank)
    last = last.assign(alpha=last["active_alpha_ytd"].where(last["is_return_suspect"] == 0))
    top10 = last.nlargest(10, "aum")

    st.markdown("**Top 10 clients by Ending AUM**")
    st.dataframe(
        top10[["client_id", "client", "aum", "alpha"]].assign(alpha=lambda d: d["alpha"] * 100),
        hide_index=True,
        width="stretch",
        column_config={
            "client_id": st.column_config.NumberColumn("Client ID", format="%d"),
            "client": st.column_config.TextColumn("Client"),
            "aum": st.column_config.ProgressColumn("Ending AUM", format="dollar", min_value=0,
                                                   max_value=float(top10["aum"].max())),
            "alpha": st.column_config.NumberColumn("Alpha YTD", format="%.2f%%"),
        },
    )
    top_alpha = (top10["aum"] * top10["alpha"]).sum() / top10.loc[top10["alpha"].notna(), "aum"].sum()
    st.caption(f"Top 10 total: {m.money(top10['aum'].sum())} "
               f"({top10['aum'].sum() / last['aum'].sum():.1%} of the segment's client balances) · "
               f"AUM-weighted alpha of the top 10: {m.pct(top_alpha)} · "
               "Bars start at zero, so the spread between clients isn't exaggerated.")
