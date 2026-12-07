"""Growth Overview: rebuilds Assignment 7 Page 1 ("Where did AUM growth come from?")."""

import math

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from app_pages.common import (ACCENT, GREY, MARKET_CHANGE_CAVEAT, NEGATIVE, TOTAL,
                              filtered_monthly, filters, page_header, stop_if_empty)
from wildcat import metrics as m

page_header("Wildcat Capital — Where Did AUM Growth Come From?")

year, tiers, regions, _ = filters()
df = filtered_monthly()
cur = df[df["year"] == year]
stop_if_empty(cur)

g = m.growth_split(df, year)
has_ly = not math.isnan(g["ending_aum_ly"])


def growth_title(g, year):
    """Insight title for the waterfall (Python port of my Assignment 7 'Growth Title' DAX measure)."""
    chg, flows, mkt = g["aum_change"], g["net_flows"], g["market_change"]
    if math.isnan(chg):
        return f"AUM ended {year} at {m.money(g['ending_aum'])}; no {year - 1} balance to measure growth against"
    if chg > 0 and flows > 0 and mkt > 0:
        mkt_pct = round(mkt / chg * 100)
        flow_pct = 100 - mkt_pct
        mkt_txt = ">99%" if mkt_pct >= 100 else f"{mkt_pct}%"
        flow_txt = "<1%" if flow_pct <= 0 else f"{flow_pct}%"
        return f"Markets drove {mkt_txt} of {year} AUM growth; net new money {flow_txt}"
    if chg == 0:
        return f"AUM was flat in {year}: market change {m.money(mkt)}, net flows {m.money(flows)}"
    verb = "rose" if chg > 0 else "fell"
    return f"AUM {verb} {m.money(abs(chg))} in {year}: market change {m.money(mkt)}, net flows {m.money(flows)}"


# ---------------------------------------------------------------------------
# KPI cards
# ---------------------------------------------------------------------------
c1, c2, c3, c4 = st.columns(4, border=True)
c1.metric("Ending AUM", m.money(g["ending_aum"]),
          f"{m.pct(g['aum_yoy_pct'])} vs {year - 1}" if has_ly else None)
c2.metric("Net Flows", m.money(g["net_flows"]))
c3.metric("Market Change", m.money(g["market_change"]))
c4.metric("Organic Growth Rate", m.pct(g["organic_growth_rate"]))

if not has_ly:
    st.info(f"{year} is the first year in the data, so there is no prior-year balance: "
            "AUM change, Market Change and Organic Growth are n/a, not zero.")

# ---------------------------------------------------------------------------
# Waterfall (firm split) | tier and region splits
# ---------------------------------------------------------------------------
left, right = st.columns([1, 1.15])

with left:
    title = growth_title(g, year)
    if has_ly:
        fig = go.Figure(go.Waterfall(
            x=["Net flows", "Market change", "AUM change"],
            measure=["relative", "relative", "total"],
            y=[g["net_flows"] / 1e9, g["market_change"] / 1e9, 0],
            text=[m.money(g["net_flows"]), m.money(g["market_change"]), m.money(g["aum_change"])],
            textposition="outside",
            increasing={"marker": {"color": ACCENT}},
            decreasing={"marker": {"color": NEGATIVE}},
            totals={"marker": {"color": TOTAL}},
            connector={"line": {"color": GREY}},
            hovertemplate="%{x}: %{text}<extra></extra>",
        ))
        fig.update_layout(
            title={"text": title, "subtitle": {"text": "Net flows + market change = AUM change ($B)"}},
            showlegend=False, height=460, margin={"t": 80},
        )
        fig.update_yaxes(tickformat="$,.1f", ticksuffix="B", rangemode="tozero", title=None,
                         gridcolor="#EEEEEE")
        st.plotly_chart(fig, width="stretch")
    else:
        st.subheader(title)
    st.markdown(MARKET_CHANGE_CAVEAT)


def split_by(dim):
    """Growth split for each value of `dim` (client_tier or region), from the same growth_split() as the cards."""
    rows = []
    for value, part in df.groupby(dim):
        s = m.growth_split(part, year)
        if math.isnan(s["ending_aum"]):
            continue
        rows.append({dim: value, **s})
    return pd.DataFrame(rows)


def split_chart(split, dim, title, subtitle):
    """Horizontal stacked bar: net flows (grey) + market change (blue), sorted so the largest change is on top."""
    split = split.sort_values("aum_change")  # plotly draws the first row at the bottom
    fig = go.Figure()
    fig.add_bar(y=split[dim], x=split["net_flows"] / 1e6, name="Net flows", orientation="h",
                marker_color=GREY, customdata=split["net_flows"].map(m.money),
                hovertemplate="%{y} net flows: %{customdata}<extra></extra>")
    fig.add_bar(y=split[dim], x=split["market_change"] / 1e6, name="Market change", orientation="h",
                marker_color=[ACCENT if v >= 0 else NEGATIVE for v in split["market_change"]],
                customdata=pd.DataFrame({
                    "mc": split["market_change"].map(m.money),
                    "yoy": split["aum_yoy_pct"].map(m.pct),
                    "org": split["organic_growth_rate"].map(m.pct),
                }),
                hovertemplate=("%{y} market change: %{customdata[0]}<br>AUM YoY: %{customdata[1]}"
                               " · Organic growth: %{customdata[2]}<extra></extra>"))
    # total change label at the outer end of each bar (right for growth, left for a loss)
    pos_end = split[["net_flows", "market_change"]].clip(lower=0).sum(axis=1) / 1e6
    neg_end = split[["net_flows", "market_change"]].clip(upper=0).sum(axis=1) / 1e6
    grew = split["aum_change"] >= 0
    fig.add_scatter(y=split[dim], x=pos_end.where(grew, neg_end), mode="text",
                    text=split["aum_change"].map(m.money),
                    textposition=["middle right" if gv else "middle left" for gv in grew],
                    showlegend=False, hoverinfo="skip")
    fig.update_layout(barmode="relative", height=330 if dim == "client_tier" else 390,
                      title={"text": title, "subtitle": {"text": subtitle}},
                      legend={"orientation": "h", "y": -0.18, "x": 0, "yanchor": "top"},
                      margin={"t": 100, "r": 20, "b": 70})
    right_end, left_end = max(0, pos_end.max()), min(0, neg_end.min())
    pad = (right_end - left_end) * 0.16  # room for the end labels
    fig.update_xaxes(tickformat="$,.0f", ticksuffix="M",
                     range=[left_end - (pad if left_end < 0 else 0), right_end + (pad if right_end > 0 else 0)],
                     title=None,
                     gridcolor="#EEEEEE", zeroline=True, zerolinecolor="#999999")
    fig.update_yaxes(title=None)
    return fig


def split_title(split, dim_label):
    """Insight title for a split chart: who added the most AUM, and who got the largest share from new money."""
    top = split.loc[split["aum_change"].idxmax()]
    if top["aum_change"] <= 0:
        low = split.loc[split["aum_change"].idxmin()]
        return f"{low.iloc[0]} lost the most AUM in {year} ({m.money(low['aum_change'])})"
    growing = split[split["aum_change"] > 0].copy()
    growing["flow_share"] = growing["net_flows"] / growing["aum_change"]
    best = growing.loc[growing["flow_share"].idxmax()]
    if dim_label == "tier" and best.iloc[0] != top.iloc[0]:
        return (f"{top.iloc[0]} added the most AUM in {year} ({m.money(top['aum_change'])});<br>"
                f"{best.iloc[0]} got the largest share from new money ({best['flow_share']:.0%})")
    yoy_lo, yoy_hi = split["aum_yoy_pct"].min(), split["aum_yoy_pct"].max()
    return (f"{top.iloc[0]} added the most AUM in {year} ({m.money(top['aum_change'])}); "
            f"{dim_label}s grew {yoy_lo:.0%} to {yoy_hi:.0%}")


with right:
    if has_ly:
        tier_split = split_by("client_tier")
        region_split = split_by("region")
        st.plotly_chart(split_chart(tier_split, "client_tier", split_title(tier_split, "tier"),
                                    "Net flows (grey) vs. market change (blue; orange if negative), $M · hover for YoY and organic growth"),
                        width="stretch")
        st.plotly_chart(split_chart(region_split, "region", split_title(region_split, "region"),
                                    "Same encoding as the tier chart; the scale differs"),
                        width="stretch")
    else:
        st.caption("The tier and region splits need a prior year, so they start in "
                   f"{int(df['year'].min()) + 1}.")

# ---------------------------------------------------------------------------
# AUM trend: every month in the data, selected year shaded
# ---------------------------------------------------------------------------
trend = df.groupby("month", as_index=False)["ending_aum"].sum()  # add across tiers/advisors WITHIN a month only
trend_title = (f"AUM {'grew' if g['aum_yoy_pct'] >= 0 else 'fell'} {abs(g['aum_yoy_pct']):.1%} in {year}"
               if has_ly else f"AUM ended {year} at {m.money(g['ending_aum'])}")
fig = go.Figure(go.Scatter(x=trend["month"], y=trend["ending_aum"] / 1e9, mode="lines+markers",
                           line={"color": ACCENT}, marker={"size": 4},
                           hovertemplate="%{x|%b %Y}: $%{y:.2f}B<extra></extra>"))
fig.add_vrect(x0=pd.Timestamp(year, 1, 1), x1=pd.Timestamp(year, 12, 1), fillcolor=GREY, opacity=0.25,
              line_width=0)
fig.update_layout(title={"text": trend_title,
                         "subtitle": {"text": "Ending AUM on each monthly snapshot (dated the 1st), "
                                              "$B · selected year shaded"}},
                  height=330, margin={"t": 80})
fig.update_yaxes(tickprefix="$", ticksuffix="B", rangemode="tozero", title=None, gridcolor="#EEEEEE")
fig.update_xaxes(title=None)
st.plotly_chart(fig, width="stretch")
