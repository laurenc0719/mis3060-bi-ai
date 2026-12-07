"""Data layer for the Wildcat Capital Insights app.

load_tables()      -> reads the six Wildcat CSVs into pandas DataFrames
build_monthly()    -> one row per month x client_tier x advisor_id (4,500 rows)
client_snapshots() -> one row per client per month, with names and labels, for the Client Explorer

No Streamlit code here: streamlit_app.py wraps these in @st.cache_data.
"""

from pathlib import Path

import pandas as pd

# data.py lives in hw08/wildcat/, so go UP one folder to hw08/, then into data/wildcat.
# Built from this file's own location, so it works on any computer and on Streamlit Cloud.
DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "wildcat"

# File name (without .csv) -> columns to read as dates
TABLES = {
    "dim_client": [],
    "dim_advisor": [],
    "dim_benchmark": [],
    "fact_portfolio_snapshot": ["snapshot_date"],
    "fact_fees": ["fee_date"],
    "fact_transactions": ["txn_date"],
}

KEYS = ["month", "client_tier", "advisor_id"]


def load_tables(data_dir=DATA_DIR):
    """Read the six CSVs and return them in a dict keyed by file name."""
    tables = {}
    for name, date_cols in TABLES.items():
        tables[name] = pd.read_csv(Path(data_dir) / f"{name}.csv", parse_dates=date_cols)

    advisors = tables["dim_advisor"]
    advisors["advisor"] = advisors["first_name"] + " " + advisors["last_name"]
    return tables


def _add_tier(fact, clients):
    """Attach client_tier from dim_client to a fact table (join on client_id)."""
    return fact.merge(
        clients[["client_id", "client_tier"]],
        on="client_id",
        how="left",
        validate="many_to_one",  # each client appears once in dim_client
    )


def build_monthly(tables):
    """Return one row per month x client_tier x advisor_id, with balances, flows and alpha parts."""
    clients = tables["dim_client"]

    # a. Snapshots: AUM is a balance, so add it across clients within a month only.
    snap = _add_tier(tables["fact_portfolio_snapshot"], clients)
    snap["month"] = snap["snapshot_date"]
    # Alpha parts count only rows whose return is NOT flagged as suspect.
    clean = snap["is_return_suspect"] == 0
    snap["alpha_num"] = (snap["aum"] * snap["active_alpha_ytd"]).where(clean, 0.0)
    snap["alpha_den"] = snap["aum"].where(clean, 0.0)
    aum = snap.groupby(KEYS, as_index=False).agg(
        ending_aum=("aum", "sum"),
        clients=("client_id", "nunique"),
        alpha_num=("alpha_num", "sum"),
        alpha_den=("alpha_den", "sum"),
    )

    # b. Fees
    fees = _add_tier(tables["fact_fees"], clients)
    fees["month"] = fees["fee_date"]
    fee_totals = fees.groupby(KEYS, as_index=False).agg(
        fees=("amount", "sum"),
        fee_basis=("aum_basis", "sum"),
    )

    # c. Transactions: only Deposits (+) and Withdrawals (-) count as net flows
    txn = tables["fact_transactions"]
    txn = txn[txn["txn_type"].isin(["Deposit", "Withdrawal"])].copy()
    txn = _add_tier(txn, clients)
    # First day of the month, same datetime type as snapshot_date and fee_date
    txn["month"] = txn["txn_date"].dt.to_period("M").dt.to_timestamp()
    txn["signed_amount"] = txn["amount"].where(txn["txn_type"] == "Deposit", -txn["amount"])
    flows = txn.groupby(KEYS, as_index=False).agg(net_flows=("signed_amount", "sum"))

    # d. Combine (keep rows from any table), fill gaps with 0, add advisor info and year
    monthly = aum.merge(fee_totals, on=KEYS, how="outer").merge(flows, on=KEYS, how="outer")
    value_cols = ["ending_aum", "clients", "alpha_num", "alpha_den", "fees", "fee_basis", "net_flows"]
    monthly[value_cols] = monthly[value_cols].fillna(0)
    monthly["clients"] = monthly["clients"].astype(int)

    monthly = monthly.merge(
        tables["dim_advisor"][["advisor_id", "advisor", "region"]],
        on="advisor_id",
        how="left",
        validate="many_to_one",
    )
    monthly["year"] = monthly["month"].dt.year

    columns = ["month", "year", "client_tier", "advisor_id", "advisor", "region",
               "ending_aum", "clients", "fees", "fee_basis", "net_flows",
               "alpha_num", "alpha_den"]
    return monthly[columns].sort_values(KEYS).reset_index(drop=True)


def client_snapshots(tables):
    """Return one row per client per month: balance, returns, alpha and the labels the Client Explorer filters on."""
    snap = tables["fact_portfolio_snapshot"]
    clients = tables["dim_client"][
        ["client_id", "first_name", "last_name", "client_tier", "risk_profile"]
    ].copy()
    clients["client"] = clients["first_name"] + " " + clients["last_name"]

    out = (
        snap[["client_id", "advisor_id", "benchmark_id", "snapshot_date", "year", "aum",
              "return_ytd", "benchmark_return_ytd", "active_alpha_ytd", "is_return_suspect"]]
        .merge(clients[["client_id", "client", "client_tier", "risk_profile"]],
               on="client_id", how="left", validate="many_to_one")
        .merge(tables["dim_advisor"][["advisor_id", "advisor", "region"]],
               on="advisor_id", how="left", validate="many_to_one")
        .merge(tables["dim_benchmark"][["benchmark_id", "name"]].rename(columns={"name": "benchmark"}),
               on="benchmark_id", how="left", validate="many_to_one")
        .rename(columns={"snapshot_date": "month"})
    )
    columns = ["month", "year", "client_id", "client", "client_tier", "risk_profile",
               "advisor_id", "advisor", "region", "benchmark", "aum", "return_ytd",
               "benchmark_return_ytd", "active_alpha_ytd", "is_return_suspect"]
    return out[columns].sort_values(["client_id", "month"]).reset_index(drop=True)
