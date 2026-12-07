"""KPI functions for the Wildcat Capital Insights app.

Each function takes an already-filtered monthly table (from wildcat.data.build_monthly)
and returns a number, mirroring the Assignment 6 DAX measures behind the Assignment 7 report.

Business rules (same as ICE 13 and Assignment 6):
- AUM is a BALANCE: take the last month in the selection, never add across months.
- Fees and net flows are FLOWS: add them up.
- Rates are recomputed from sums, never averaged.
- Net flows = Deposits - Withdrawals only.
- A slice with no prior year (2020) returns NaN ("no prior year"), never 0.

No Streamlit code in this file, so pytest can test it without running the app.
"""

import math

import pandas as pd

NAN = float("nan")

# Alpha Signal thresholds (same as the Assignment 6 DAX measure): +/- 2 percentage points
ALPHA_OUTPERFORM = 0.02
ALPHA_LAG = -0.02

# Advisor scorecard: flag an advisor whose fee rate is more than 2 bps away from the firm (ICE 12 rule)
GAP_FLAG_BPS = 2.0


def _last_month_rows(df):
    """Rows of the last month that has AUM in the selection (empty if there is none)."""
    with_aum = df[df["ending_aum"] > 0]
    if with_aum.empty:
        return with_aum
    return with_aum[with_aum["month"] == with_aum["month"].max()]


def ending_aum(df):
    """Ending AUM = sum of AUM in the last month that has AUM (a balance: never added across months); NaN if none."""
    last = _last_month_rows(df)
    return last["ending_aum"].sum() if not last.empty else NAN


def ending_clients(df):
    """Ending Clients = number of clients with a snapshot in the last month that has AUM; NaN if none."""
    last = _last_month_rows(df)
    return int(last["clients"].sum()) if not last.empty else NAN


def clients_at_last_month(client_rows):
    """Client rows on the last snapshot month of the selection (a balance: clients who left earlier are not counted)."""
    if len(client_rows) == 0:
        return client_rows
    return client_rows[client_rows["month"] == client_rows["month"].max()]


def avg_aum_per_client(df):
    """Avg AUM per Client = Ending AUM / Ending Clients (both at the last month); NaN if none."""
    clients = ending_clients(df)
    if _is_missing(clients) or clients == 0:
        return NAN
    return ending_aum(df) / clients


def total_fees(df):
    """Total Fees = sum of fee dollars (a flow)."""
    return df["fees"].sum()


def net_flows(df):
    """Net Flows = Deposits - Withdrawals, summed (a flow)."""
    return df["net_flows"].sum()


def effective_fee_rate_bps(df):
    """Effective Fee Rate (bps) = total fees x 12 x 10,000 / sum of billed AUM basis; NaN if no basis."""
    basis = df["fee_basis"].sum()
    if basis == 0:
        return NAN
    return df["fees"].sum() * 12 * 10_000 / basis


def fee_yield_bps(df):
    """Fee Yield (bps) = total fees x 12 x 10,000 / sum of monthly snapshot AUM; NaN if no AUM."""
    aum_months = df["ending_aum"].sum()
    if aum_months == 0:
        return NAN
    return df["fees"].sum() * 12 * 10_000 / aum_months


def growth_split(df, year):
    """Growth split for `year`: Ending AUM, Ending AUM LY, AUM YoY %, Net Flows, Market Change = (AUM - AUM LY) - Net Flows, Organic Growth = Net Flows / AUM LY."""
    cur = df[df["year"] == year]
    prev = df[df["year"] == year - 1]

    aum = ending_aum(cur)
    aum_ly = ending_aum(prev)  # NaN when there is no prior year (2020)
    flows = net_flows(cur)

    has_ly = not math.isnan(aum_ly) and aum_ly != 0
    return {
        "ending_aum": aum,
        "ending_aum_ly": aum_ly,
        "aum_change": aum - aum_ly if has_ly else NAN,
        "aum_yoy_pct": (aum - aum_ly) / aum_ly if has_ly else NAN,
        "net_flows": flows,
        "market_change": (aum - aum_ly) - flows if has_ly else NAN,
        "organic_growth_rate": flows / aum_ly if has_ly else NAN,
    }


def weighted_alpha(df):
    """AUM-Weighted Alpha = sum(aum x active_alpha_ytd) / sum(aum) at the last month, suspect returns excluded; NaN if none."""
    last = _last_month_rows(df)
    den = last["alpha_den"].sum() if not last.empty else 0
    if den == 0:
        return NAN
    return last["alpha_num"].sum() / den


def alpha_signal(alpha):
    """Alpha Signal: 'Outperforming' if alpha >= +2%, 'Lagging' if <= -2%, else 'In line'; 'n/a' if missing."""
    if alpha is None or (isinstance(alpha, float) and math.isnan(alpha)):
        return "n/a"
    if alpha >= ALPHA_OUTPERFORM:
        return "Outperforming"
    if alpha <= ALPHA_LAG:
        return "Lagging"
    return "In line"


def advisor_scorecard(df):
    """One row per advisor: Ending AUM, clients, fee rate (bps), gap vs. firm (bps) and a flag, using the functions above."""
    firm_rate = effective_fee_rate_bps(df)
    rows = []
    for (advisor_id, advisor, region), g in df.groupby(["advisor_id", "advisor", "region"]):
        rate = effective_fee_rate_bps(g)
        gap = rate - firm_rate
        if math.isnan(gap):
            flag = "n/a"
        elif gap > GAP_FLAG_BPS:
            flag = "Above firm"
        elif gap < -GAP_FLAG_BPS:
            flag = "Below firm"
        else:
            flag = "In line"
        rows.append({
            "advisor_id": advisor_id,
            "advisor": advisor,
            "region": region,
            "ending_aum": ending_aum(g),
            "ending_clients": ending_clients(g),
            "total_fees": total_fees(g),
            "fee_rate_bps": rate,
            "gap_vs_firm_bps": gap,
            "flag": flag,
        })
    out = pd.DataFrame(rows)
    if out.empty:
        return out
    return out.sort_values("ending_aum", ascending=False).reset_index(drop=True)


def _is_missing(x):
    """True for None or NaN."""
    return x is None or (isinstance(x, float) and math.isnan(x))


def money(x):
    """Format dollars as $12.73B, $77.5M or $512K; negatives as -$1.2M; missing as n/a."""
    if _is_missing(x):
        return "n/a"
    sign = "-" if x < 0 else ""
    x = abs(x)
    if round(x / 1e9, 2) >= 1:
        return f"{sign}${x / 1e9:.2f}B"
    if round(x / 1e6, 1) >= 1:
        return f"{sign}${x / 1e6:.1f}M"
    return f"{sign}${x / 1e3:.0f}K"


def pct(x, decimals=2):
    """Format a ratio as a percent, e.g. 0.1958 -> 19.58%; missing as n/a."""
    if _is_missing(x):
        return "n/a"
    return f"{x * 100:.{decimals}f}%"


def bps(x):
    """Format basis points, e.g. 45.53 bps; missing as n/a."""
    if _is_missing(x):
        return "n/a"
    return f"{x:.2f} bps"
