"""Advisor Explorer: a scorecard for every advisor, then a drill into one (extends Assignment 7)."""

import math

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from app_pages.common import (ACCENT, GREY, NEGATIVE, filtered_clients, filtered_monthly, filters,
                              page_header, stop_if_empty)
from wildcat import metrics as m

page_header("Advisor Explorer")

year, tiers, regions, _ = filters()
df = filtered_monthly()
cur = df[df["year"] == year]
stop_if_empty(cur)

firm_rate = m.effective_fee_rate_bps(cur)
card = m.advisor_scorecard(cur)
above = (card["flag"] == "Above firm").sum()
below = (card["flag"] == "Below firm").sum()

st.subheader(f"{above} advisors charge more than {m.GAP_FLAG_BPS:.0f} bps above the firm's "
             f"{firm_rate:.2f} bps fee rate in {year}; {below} charge more than {m.GAP_FLAG_BPS:.0f} bps below")
st.caption("Fee rate = fees × 12 × 10,000 ÷ billed AUM, recomputed from each advisor's sums (never averaged). "
           f"Gap vs. firm = advisor rate − firm rate for the same filters. Flag at ±{m.GAP_FLAG_BPS:.0f} bps.")

# ---------------------------------------------------------------------------
# Scorecard table + gap chart
# ---------------------------------------------------------------------------
# Table full width (so every column fits on a laptop screen), gap chart underneath
st.dataframe(
    card.drop(columns=["advisor_id"]).assign(ending_aum=lambda d: d["ending_aum"] / 1e6,
                                             total_fees=lambda d: d["total_fees"] / 1e6),
    hide_index=True,
    width="stretch",
    height=520,
    column_config={
        "advisor": st.column_config.TextColumn("Advisor"),
        "region": st.column_config.TextColumn("Region"),
        "ending_aum": st.column_config.NumberColumn("Ending AUM", format="$%.1fM"),
        "ending_clients": st.column_config.NumberColumn("Clients", format="%d"),
        "total_fees": st.column_config.NumberColumn("Fees", format="$%.2fM"),
        "fee_rate_bps": st.column_config.NumberColumn("Fee rate", format="%.2f bps"),
        "gap_vs_firm_bps": st.column_config.NumberColumn("Gap vs. firm", format="%+.2f bps"),
        "flag": st.column_config.TextColumn("Flag"),
    },
)
st.download_button("Download scorecard as CSV",
                   data=card.round(2).to_csv(index=False).encode("utf-8"),
                   file_name=f"advisor_scorecard_{year}.csv", mime="text/csv")

gap = card.sort_values("gap_vs_firm_bps")
colors = [NEGATIVE if v > m.GAP_FLAG_BPS else ACCENT if v < -m.GAP_FLAG_BPS else GREY
          for v in gap["gap_vs_firm_bps"]]
fig = go.Figure(go.Bar(x=gap["gap_vs_firm_bps"], y=gap["advisor"], orientation="h", marker_color=colors,
                       text=gap["gap_vs_firm_bps"].map(lambda v: f"{v:+.1f}"), textposition="outside",
                       hovertemplate="%{y}: %{x:+.2f} bps vs. firm<extra></extra>"))
fig.update_layout(title={"text": "Fee rate gap vs. firm (bps)",
                         "subtitle": {"text": "Orange = more than 2 bps above · blue = more than 2 bps below"}},
                  height=620, margin={"t": 80, "r": 30})
lo, hi = min(0, gap["gap_vs_firm_bps"].min()), max(0, gap["gap_vs_firm_bps"].max())
pad = (hi - lo) * 0.15
fig.update_xaxes(range=[lo - pad, hi + pad], zeroline=True, zerolinecolor="#555555", title=None,
                 gridcolor="#EEEEEE", ticksuffix=" bps")
fig.update_yaxes(title=None)
st.plotly_chart(fig, width="stretch")

# ---------------------------------------------------------------------------
# Drill into one advisor
# ---------------------------------------------------------------------------
st.divider()
ids = card["advisor_id"].tolist()  # already sorted by Ending AUM; the ID is the key, the name is the label
names = dict(zip(card["advisor_id"], card["advisor"]))
if st.session_state.get("advisor_pick") not in ids:
    st.session_state["advisor_pick"] = ids[0]
pick_id = st.selectbox("Drill into an advisor", ids, format_func=names.get, key="advisor_pick")
pick = names[pick_id]

adv_all = df[df["advisor_id"] == pick_id]        # all years, for LY and the trend
adv = adv_all[adv_all["year"] == year]
row = card.set_index("advisor_id").loc[pick_id]
g = m.growth_split(adv_all, year)
alpha = m.weighted_alpha(adv)

st.subheader(f"{pick} ({row['region']}): {m.money(g['ending_aum'])} AUM, "
             f"fee rate {row['gap_vs_firm_bps']:+.2f} bps vs. firm")
c = st.columns(5, border=True)
c[0].metric("Ending AUM", m.money(g["ending_aum"]),
            None if math.isnan(g["aum_yoy_pct"]) else f"{m.pct(g['aum_yoy_pct'])} vs {year - 1}")
c[1].metric("Ending Clients", f"{m.ending_clients(adv):,}")
c[2].metric("Net Flows", m.money(g["net_flows"]))
c[3].metric("Fee Rate (bps)", f"{row['fee_rate_bps']:.2f}", f"{row['gap_vs_firm_bps']:+.2f} bps vs. firm",
            delta_color="off")
c[4].metric("Weighted Alpha", m.pct(alpha), help="AUM-weighted active alpha YTD on the last snapshot, suspect returns excluded")
c[4].caption(f"Alpha signal: **{m.alpha_signal(alpha)}** (±2% thresholds)")

trend = adv_all.groupby("month", as_index=False)["ending_aum"].sum()
fig = go.Figure(go.Scatter(x=trend["month"], y=trend["ending_aum"] / 1e6, mode="lines",
                           line={"color": ACCENT}, hovertemplate="%{x|%b %Y}: $%{y:,.1f}M<extra></extra>"))
fig.add_vrect(x0=pd.Timestamp(year, 1, 1), x1=pd.Timestamp(year, 12, 1), fillcolor=GREY, opacity=0.25,
              line_width=0)
fig.update_layout(title={"text": f"{pick}'s book, all years",
                         "subtitle": {"text": "Ending AUM by month, $M · selected year shaded"}},
                  height=360, margin={"t": 80})
fig.update_yaxes(tickprefix="$", ticksuffix="M", tickformat=",.0f", rangemode="tozero", title=None, gridcolor="#EEEEEE")
fig.update_xaxes(title=None)
st.plotly_chart(fig, width="stretch")

cl = filtered_clients()
cl = cl[(cl["advisor_id"] == pick_id) & (cl["year"] == year)]
last = m.clients_at_last_month(cl)  # clients on the advisor's last snapshot (same as the cards)
top10 = last.nlargest(10, "aum")
st.markdown(f"**{pick}'s top 10 clients by Ending AUM, {year}**")
st.dataframe(
    top10[["client", "client_tier", "risk_profile", "aum"]],
    hide_index=True,
    width="stretch",
    column_config={
        "client": st.column_config.TextColumn("Client"),
        "client_tier": st.column_config.TextColumn("Tier"),
        "risk_profile": st.column_config.TextColumn("Risk profile"),
        "aum": st.column_config.ProgressColumn("Ending AUM", format="dollar", min_value=0,
                                               max_value=float(top10["aum"].max()) if len(top10) else 1.0),
    },
)
st.caption(f"Top 10 = {m.money(top10['aum'].sum())} of {m.money(last['aum'].sum())} "
           f"in {pick}'s client balances.")
