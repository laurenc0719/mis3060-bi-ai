"""Client Explorer: filter the client book, download it, and check one client's return vs. its benchmark."""

import math

import plotly.graph_objects as go
import streamlit as st

from app_pages.common import ACCENT, BENCH, filtered_clients, filters, page_header, stop_if_empty
from wildcat import metrics as m

page_header("Client Explorer")

year, tiers, regions, _ = filters()
cl_all = filtered_clients()
cl_year = cl_all[cl_all["year"] == year]
stop_if_empty(cl_year)

# Clients on the LAST snapshot month of the year: AUM is a balance, so clients who left earlier in the
# year are not added at an old balance (their totals tie to Ending AUM)
last = m.clients_at_last_month(cl_year).copy()
n_left = cl_year["client_id"].nunique() - last["client_id"].nunique()

# ---------------------------------------------------------------------------
# Page-specific filters
# ---------------------------------------------------------------------------
f1, f2, f3 = st.columns([1.3, 1.3, 1])
risk_all = sorted(last["risk_profile"].dropna().unique())
max_m = math.ceil(last["aum"].max() / 1e6)
# The sidebar can change which options exist: keep the remembered choices valid before drawing the widgets
ss = st.session_state
ss["client_risk"] = [r for r in ss.get("client_risk", risk_all) if r in risk_all]
lo, hi = ss.get("client_aum", (0, max_m))
if hi >= ss.get("client_aum_max", max_m):  # the handle was at the top: keep it at the (new) top
    hi = max_m
ss["client_aum"] = (min(lo, max_m), min(hi, max_m))
ss["client_aum_max"] = max_m
risk = f1.multiselect("Risk profile", risk_all, key="client_risk")
aum_lo, aum_hi = f2.slider("Ending AUM ($M)", 0, max_m, key="client_aum")
exclude_suspect = f3.checkbox("Exclude suspect returns", value=True, key="client_exclude_suspect",
                              help="Rows flagged is_return_suspect = 1 have impossible returns "
                                   "(e.g. +231% alpha). The KPI alpha always excludes them.")

shown = last[last["risk_profile"].isin(risk)
             & last["aum"].between(aum_lo * 1e6, aum_hi * 1e6)]
if exclude_suspect:
    shown = shown[shown["is_return_suspect"] == 0]
stop_if_empty(shown, "these client filters")
shown = shown.sort_values("aum", ascending=False)

n_suspect = int((last["is_return_suspect"] == 1).sum())
beat = (shown["active_alpha_ytd"] > 0).mean()
st.subheader(f"{len(shown):,} clients · {m.money(shown['aum'].sum())} in balances · "
             f"{beat:.0%} beat their benchmark YTD in {year}")
end_month = last["month"].max()
st.caption(
    f"Clients on the {end_month:%b %Y} snapshot, the last month of {year} in this selection"
    f"{f' ({n_left} clients who left earlier in the year are not listed)' if n_left else ''}. "
    f"{n_suspect} clients have a suspect return on that snapshot"
    f"{': they are left out of the count, balances and table above' if exclude_suspect else ' (shown, flagged)'}."
)

# ---------------------------------------------------------------------------
# Client list + download
# ---------------------------------------------------------------------------
cols = ["client_id", "client", "client_tier", "risk_profile", "advisor", "region", "benchmark", "aum",
        "return_ytd", "benchmark_return_ytd", "active_alpha_ytd", "is_return_suspect"]
table = shown[cols].copy()
pct_cols = ["return_ytd", "benchmark_return_ytd", "active_alpha_ytd"]
st.dataframe(
    table.assign(**{c: table[c] * 100 for c in pct_cols}, is_return_suspect=table["is_return_suspect"] == 1),
    hide_index=True,
    width="stretch",
    height=380,
    column_config={
        "client_id": st.column_config.NumberColumn("Client ID", format="%d"),
        "client": st.column_config.TextColumn("Client"),
        "client_tier": st.column_config.TextColumn("Tier"),
        "risk_profile": st.column_config.TextColumn("Risk profile"),
        "advisor": st.column_config.TextColumn("Advisor"),
        "region": st.column_config.TextColumn("Region"),
        "benchmark": st.column_config.TextColumn("Benchmark"),
        "aum": st.column_config.NumberColumn("Ending AUM", format="dollar"),
        "return_ytd": st.column_config.NumberColumn("Return YTD", format="%.2f%%"),
        "benchmark_return_ytd": st.column_config.NumberColumn("Benchmark YTD", format="%.2f%%"),
        "active_alpha_ytd": st.column_config.NumberColumn("Alpha YTD", format="%+.2f%%"),
        "is_return_suspect": st.column_config.CheckboxColumn("Suspect return"),
    },
)
st.download_button(
    "Download client list as CSV",
    data=table.round({"aum": 2, "return_ytd": 6, "benchmark_return_ytd": 6, "active_alpha_ytd": 6})
    .to_csv(index=False).encode("utf-8"),
    file_name=f"wildcat_clients_{year}.csv",
    mime="text/csv",
)

# ---------------------------------------------------------------------------
# One client: return vs. benchmark during the year
# ---------------------------------------------------------------------------
st.divider()
labels = (shown["client"] + " (#" + shown["client_id"].astype(str) + ")").tolist()
ids = dict(zip(labels, shown["client_id"]))
if st.session_state.get("client_pick") not in ids:
    st.session_state["client_pick"] = labels[0]
pick = st.selectbox("Client detail (sorted by Ending AUM)", labels, key="client_pick")
cid = ids[pick]
hist = cl_all[cl_all["client_id"] == cid].sort_values("month")
yr = hist[hist["year"] == year]
now = yr.iloc[-1]

alpha = now["active_alpha_ytd"]
if round(alpha, 4) == 0:
    st.subheader(f"{now['client']} matched the {now['benchmark']} YTD in {year}")
else:
    verdict = "beat" if alpha > 0 else "trailed"
    st.subheader(f"{now['client']} {verdict} the {now['benchmark']} by {abs(alpha):.2%} YTD in {year}")
c = st.columns(4, border=True)
c[0].metric("Ending AUM", m.money(now["aum"]))
c[1].metric("Return YTD", m.pct(now["return_ytd"]))
c[2].metric(f"Benchmark YTD ({now['benchmark']})", m.pct(now["benchmark_return_ytd"]))
c[3].metric("Active alpha YTD", m.pct(alpha))
c[3].caption(f"Alpha signal: **{m.alpha_signal(alpha)}** (±2% thresholds)")
st.caption(f"{now['client_tier']} · {now['risk_profile']} · Advisor: {now['advisor']} ({now['region']})")
if now["is_return_suspect"] == 1 or yr["is_return_suspect"].eq(1).any():
    st.warning("This client has a return flagged as suspect in this year, so the return figures below "
               "are unreliable and are excluded from every alpha KPI in the app.")

left, right = st.columns(2)
with left:
    fig = go.Figure()
    fig.add_scatter(x=yr["month"], y=yr["return_ytd"] * 100, name="Client return YTD", mode="lines+markers",
                    line={"color": ACCENT}, hovertemplate="%{x|%b %Y}: %{y:.2f}%<extra>Client</extra>")
    fig.add_scatter(x=yr["month"], y=yr["benchmark_return_ytd"] * 100, name=f"{now['benchmark']} YTD",
                    mode="lines", line={"color": BENCH, "dash": "dash"},
                    hovertemplate="%{x|%b %Y}: %{y:.2f}%<extra>Benchmark</extra>")
    fig.update_layout(title={"text": f"Return vs. benchmark, {year}",
                             "subtitle": {"text": "Year-to-date return on each monthly snapshot, %"}},
                      height=380, margin={"t": 80},
                      legend={"orientation": "h", "y": -0.15})
    fig.update_yaxes(ticksuffix="%", zeroline=True, zerolinecolor="#555555", title=None, gridcolor="#EEEEEE")
    fig.update_xaxes(title=None)
    st.plotly_chart(fig, width="stretch")
with right:
    fig = go.Figure(go.Scatter(x=hist["month"], y=hist["aum"] / 1e6, mode="lines", line={"color": ACCENT},
                               hovertemplate="%{x|%b %Y}: $%{y:,.2f}M<extra></extra>"))
    fig.update_layout(title={"text": "Balance history, all years",
                             "subtitle": {"text": "Ending AUM by month, $M"}},
                      height=380, margin={"t": 80})
    fig.update_yaxes(tickprefix="$", ticksuffix="M", tickformat=",.0f", rangemode="tozero", title=None, gridcolor="#EEEEEE")
    fig.update_xaxes(title=None)
    st.plotly_chart(fig, width="stretch")
