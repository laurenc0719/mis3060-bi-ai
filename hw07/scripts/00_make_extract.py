"""
HW7 Part A.5 - build data/growth_extract.csv with pandas (NOT from Power BI).

Grain: one row per year x client tier x region (5 x 3 x 5 = 75 rows).
  - region = dim_advisor[region], joined on the fact table's advisor_id
    (same relationship as the Power BI model: fact -> dim_advisor).
  - ending_aum    = BALANCE: sum of aum on the December snapshot of that year
  - ending_aum_ly = BALANCE: the same thing one year earlier (blank for the first year)
  - net_flows     = FLOW: Deposits - Withdrawals summed over the calendar year
                    (same definition as the Net Flows measure)
  - market_change = ending_aum - ending_aum_ly - net_flows (blank for the first year)

Notes (from the Claude Code review):
  - Snapshots are dated the 1st of the month, so the "December" balance is dated Dec 1 while
    flows run to Dec 31. This is the same definition the Power BI Ending AUM measure uses
    (LASTNONBLANK snapshot), so the extract reconciles to the dashboard; the timing gap is part
    of what Market Change absorbs (stated in the caveat).
  - is_post_departure_txn rows are kept, because the Net Flows measure does not filter them either.

Run from the hw07 folder:   python scripts/00_make_extract.py
"""
from pathlib import Path
import pandas as pd

HW = Path(__file__).resolve().parents[1]      # the hw07 folder
SRC = HW / "source"                           # the 8 Wildcat Capital Clean CSVs
OUT = HW / "data" / "growth_extract.csv"

TIERS = ["Retail", "HNW", "UHNW"]
FLOW_TYPES = {"Deposit": 1, "Withdrawal": -1}


def check(ok, msg):
    """Real error instead of assert (asserts are skipped under python -O)."""
    if not ok:
        raise ValueError(msg)


def load():
    snap = pd.read_csv(SRC / "fact_portfolio_snapshot.csv", parse_dates=["snapshot_date"])
    txn = pd.read_csv(SRC / "fact_transactions.csv", parse_dates=["txn_date"])
    client = pd.read_csv(SRC / "dim_client.csv")[["client_id", "client_tier"]]
    advisor = pd.read_csv(SRC / "dim_advisor.csv")[["advisor_id", "region"]]

    # validate="many_to_one" stops a duplicate key in a dimension from duplicating fact rows
    snap = (snap.merge(client, on="client_id", how="left", validate="many_to_one")
                .merge(advisor, on="advisor_id", how="left", validate="many_to_one"))
    txn = (txn.merge(client, on="client_id", how="left", validate="many_to_one")
              .merge(advisor, on="advisor_id", how="left", validate="many_to_one"))

    for name, df in [("snapshot", snap), ("transactions", txn)]:
        missing = df[["client_tier", "region"]].isna().sum()
        check(missing.sum() == 0, f"{name}: rows with no tier/region match\n{missing}")
        extra = set(df["client_tier"]) - set(TIERS)
        check(not extra, f"{name}: unexpected client_tier values {extra}")
    check(snap["aum"].notna().all(), "snapshot: blank aum values")
    check(not snap.duplicated(["client_id", "snapshot_date"]).any(), "snapshot: duplicate client/date rows")
    flows = txn[txn["txn_type"].str.strip().str.lower().isin(["deposit", "withdrawal"])]
    check(flows["txn_type"].isin(FLOW_TYPES).all(), "transactions: deposit/withdrawal spelled differently")
    check(flows["amount"].notna().all(), "transactions: blank deposit/withdrawal amounts")
    return snap, txn


def build(snap, txn):
    keys = ["year", "client_tier", "region"]

    # BALANCE: the December snapshot only (never sum aum across months)
    snap["year"] = snap["snapshot_date"].dt.year
    dec = snap[snap["snapshot_date"].dt.month == 12]
    dec_dates = dec.groupby("year")["snapshot_date"].nunique()
    check((dec_dates == 1).all(), f"more than one December snapshot date in a year:\n{dec_dates}")
    ending = dec.groupby(keys)["aum"].sum().rename("ending_aum")

    # FLOW: deposits minus withdrawals over the calendar year
    txn["year"] = txn["txn_date"].dt.year
    signed = txn["amount"] * txn["txn_type"].map(FLOW_TYPES).fillna(0)
    flows = signed.groupby([txn[k] for k in keys]).sum().rename("net_flows")

    # the grid comes from BOTH tables, and the years must be consecutive
    years = sorted(set(snap["year"]) | set(txn["year"]))
    check(years == list(range(years[0], years[-1] + 1)), f"years are not consecutive: {years}")
    regions = sorted(set(snap["region"]) | set(txn["region"]))
    grid = pd.MultiIndex.from_product([years, TIERS, regions], names=keys)

    out = pd.concat([ending, flows], axis=1).reindex(grid)
    missing_bal = out[out["ending_aum"].isna()]
    check(missing_bal.empty, f"no December balance for:\n{missing_bal.index.tolist()}")
    out["net_flows"] = out["net_flows"].fillna(0.0)          # no transactions really is zero flow
    out = out.reset_index()

    # round first, so market_change recomputed from the CSV columns matches to the cent
    out[["ending_aum", "net_flows"]] = out[["ending_aum", "net_flows"]].round(2)
    out = out.sort_values(keys)
    out["ending_aum_ly"] = out.groupby(["client_tier", "region"])["ending_aum"].shift(1)
    out["market_change"] = (out["ending_aum"] - out["ending_aum_ly"] - out["net_flows"]).round(2)

    return out[["year", "client_tier", "region", "ending_aum", "ending_aum_ly", "net_flows", "market_change"]]


def main():
    snap, txn = load()
    out = build(snap, txn)

    first = out["year"] == out["year"].min()
    check(len(out) == 75, f"expected 75 rows, got {len(out)}")
    check(not out.duplicated(["year", "client_tier", "region"]).any(), "duplicate grid rows")
    check(out.loc[first, ["ending_aum_ly", "market_change"]].isna().all().all(),
          "first year must have blank ending_aum_ly and market_change")

    # output totals must equal source totals (nothing dropped by the grid)
    src_flows = (txn["amount"] * txn["txn_type"].map(FLOW_TYPES).fillna(0)).sum()
    src_dec = snap.loc[snap["snapshot_date"].dt.month == 12, "aum"].sum()
    check(abs(out["net_flows"].sum() - src_flows) < 1, "net_flows total differs from source")
    check(abs(out["ending_aum"].sum() - src_dec) < 1, "December balance total differs from source")

    OUT.parent.mkdir(exist_ok=True)
    out.to_csv(OUT, index=False)

    print(f"{len(out)} rows -> {OUT}")
    firm = out.groupby("year")[["ending_aum", "ending_aum_ly", "net_flows", "market_change"]].sum(min_count=1)
    print("\nFirm totals by year (sanity check):")
    print(firm.apply(lambda col: col.map(lambda v: "" if pd.isna(v) else f"{v:,.2f}")).to_string())


if __name__ == "__main__":
    main()