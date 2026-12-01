"""
HW7 Part D - reconcile the dashboard's KPI measures (exported from Power BI with a DAX query) to an
independent pandas calculation. Extends the Assignment 6 reconciliation (same columns, same tolerances).

Coverage (48 rows). This tests measure values from the DAX export, not what each visual displays;
visual filters, interactions and drill-through are covered by the filter audit in README.md.
  * Page 1 cards, firm level, 2024: Ending AUM, Ending AUM LY, AUM YoY %, Net Flows, Market Change,
    Organic Growth Rate
  * Flows/market split, 2024, for each tier (3) and each region (5):
        Ending AUM, Ending AUM LY, Net Flows, Market Change
  * Page 2 cards for one tier (PAGE2_TIER), 2024:
        Ending AUM, Ending Clients, Avg AUM per Client, Fee Yield (bps), AUM-Weighted Alpha, Alpha Signal
  * Alpha edge cases (from the Claude Code review): slices with suspect-return rows on the last snapshot
        2024|Retail (alpha 2.40% excl. suspects vs 7.62% incl.; "Outperforming")
        2023 firm   (1.77% "In line" excl. suspects vs 2.13% "Outperforming" incl.)
  * Part D.3 extract check: 2024 rows of data/growth_extract.csv summed to tier and to region
        vs the Power BI tier/region rows -> reports/extract_check.csv

Run from the hw07 folder:
    python scripts/01_reconcile_kpis.py --print-dax   # prints the DAX query to export Power BI values
    python scripts/01_reconcile_kpis.py --selftest    # made-up data for the alpha rules the real data never hits
    python scripts/01_reconcile_kpis.py               # writes reports/kpi_reconciliation.csv + extract_check.csv
Exit code 0 = everything matched; 1 = any mismatch or failed check.
"""
from datetime import datetime
from pathlib import Path
import sys
import numpy as np
import pandas as pd

HW = Path(__file__).resolve().parents[1]
SRC = HW / "source"
REPORTS = HW / "reports"
PBI_FILE = REPORTS / "powerbi_values.csv"
OUT_FILE = REPORTS / "kpi_reconciliation.csv"
EXTRACT = HW / "data" / "growth_extract.csv"
EXTRACT_OUT = REPORTS / "extract_check.csv"

YEAR = 2024
PAGE2_TIER = "HNW"          # the tier you drill into for the Page 2 check
TIERS = ["Retail", "HNW", "UHNW"]

# Assignment 6 tolerances (+ a tiny epsilon so floating-point noise can't fail a diff exactly at the limit)
TOL_CURRENCY, TOL_RATIO, TOL_BPS, EPS = 0.01, 0.0001, 0.001, 1e-9
CURRENCY = {"Ending AUM", "Ending AUM LY", "Net Flows", "Market Change", "Avg AUM per Client"}
BPS = {"Fee Yield (bps)"}
COUNT = {"Ending Clients"}
TEXT = {"Alpha Signal"}
RUN_AT = datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def fail(msg):
    sys.exit(f"FAILED: {msg}")          # non-zero exit code


# ---------------------------------------------------------------- pandas side
def load():
    client = pd.read_csv(SRC / "dim_client.csv")[["client_id", "client_tier"]]
    advisor = pd.read_csv(SRC / "dim_advisor.csv")[["advisor_id", "region"]]
    snap = pd.read_csv(SRC / "fact_portfolio_snapshot.csv", parse_dates=["snapshot_date"])
    txn = pd.read_csv(SRC / "fact_transactions.csv", parse_dates=["txn_date"])
    fees = pd.read_csv(SRC / "fact_fees.csv", parse_dates=["fee_date"])
    snap["yr"] = snap["snapshot_date"].dt.year
    txn["yr"] = txn["txn_date"].dt.year
    fees["yr"] = fees["fee_date"].dt.year
    # same relationships as the model: tier via client_id, region via the fact row's advisor_id
    out = []
    for name, df in [("snapshot", snap), ("transactions", txn), ("fees", fees)]:
        df = (df.merge(client, on="client_id", how="left", validate="many_to_one")
                .merge(advisor, on="advisor_id", how="left", validate="many_to_one"))
        if df[["client_tier", "region"]].isna().any().any():
            fail(f"{name}: rows with no tier/region match")
        out.append(df)
    return tuple(out)


class Calc:
    """One method per measure. `f` is a dict of filters, e.g. {"client_tier": "HNW"}."""

    def __init__(self, snap, txn, fees):
        self.snap, self.txn, self.fees = snap, txn, fees

    @staticmethod
    def _cut(df, year, f):
        out = df[df["yr"] == year]
        for col, val in f.items():
            out = out[out[col] == val]
        return out

    def _last(self, year, f):
        """Rows on the LAST snapshot date inside the slice (= LASTNONBLANK in DAX)."""
        s = self._cut(self.snap, year, f)
        return s[s["snapshot_date"] == s["snapshot_date"].max()] if len(s) else s

    def ending_aum(self, year, f):
        s = self._last(year, f)
        return s["aum"].sum() if len(s) else np.nan

    def ending_aum_ly(self, year, f):
        return self.ending_aum(year - 1, f)

    def aum_yoy(self, year, f):
        ly = self.ending_aum_ly(year, f)
        return np.nan if not ly or np.isnan(ly) else (self.ending_aum(year, f) - ly) / ly

    def net_flows(self, year, f):
        t = self._cut(self.txn, year, f)
        t = t[t["txn_type"].isin(["Deposit", "Withdrawal"])]
        if t.empty:
            return np.nan                              # DAX: BLANK - BLANK = BLANK
        return (t.loc[t["txn_type"] == "Deposit", "amount"].sum()
                - t.loc[t["txn_type"] == "Withdrawal", "amount"].sum())

    def market_change(self, year, f):
        ly, end = self.ending_aum_ly(year, f), self.ending_aum(year, f)
        if np.isnan(ly) or np.isnan(end):
            return np.nan
        flows = self.net_flows(year, f)
        return end - ly - (0 if np.isnan(flows) else flows)

    def organic(self, year, f):
        ly = self.ending_aum_ly(year, f)
        return np.nan if not ly or np.isnan(ly) else self.net_flows(year, f) / ly

    def ending_clients(self, year, f):
        n = self._last(year, f)["client_id"].nunique()
        return np.nan if n == 0 else n

    def avg_per_client(self, year, f):
        n = self.ending_clients(year, f)
        return np.nan if np.isnan(n) else self.ending_aum(year, f) / n

    def fee_yield(self, year, f):
        fees = self._cut(self.fees, year, f)["amount"]
        aum = self._cut(self.snap, year, f)["aum"].sum()          # all months, like SUM(aum) in DAX
        return np.nan if fees.empty or aum == 0 else fees.sum() * 12 * 10000 / aum

    def w_alpha(self, year, f):
        # same order as the DAX measure: take the last snapshot date FIRST, then drop suspect rows
        return weighted_alpha(self._last(year, f))

    def alpha_signal(self, year, f):
        return alpha_label(self.w_alpha(year, f))


def weighted_alpha(rows):
    s = rows[(rows["is_return_suspect"] == 0) & rows["active_alpha_ytd"].notna()]
    return np.nan if s["aum"].sum() == 0 else (s["aum"] * s["active_alpha_ytd"]).sum() / s["aum"].sum()


def alpha_label(a):
    """Same thresholds as the DAX Alpha Signal: >= +2% Outperforming, <= -2% Lagging, else In line."""
    if a is None or np.isnan(a):
        return ""
    return "Outperforming" if a >= 0.02 else "Lagging" if a <= -0.02 else "In line"


MEASURES = {   # Power BI measure name -> Calc method
    "Ending AUM": "ending_aum", "Ending AUM LY": "ending_aum_ly", "AUM YoY %": "aum_yoy",
    "Net Flows": "net_flows", "Market Change": "market_change", "Organic Growth Rate": "organic",
    "Ending Clients": "ending_clients", "Avg AUM per Client": "avg_per_client",
    "Fee Yield (bps)": "fee_yield", "AUM-Weighted Alpha": "w_alpha", "Alpha Signal": "alpha_signal",
}
FIRM = ["Ending AUM", "Ending AUM LY", "AUM YoY %", "Net Flows", "Market Change", "Organic Growth Rate"]
SPLIT = ["Ending AUM", "Ending AUM LY", "Net Flows", "Market Change"]
PAGE2 = ["Ending AUM", "Ending Clients", "Avg AUM per Client", "Fee Yield (bps)",
         "AUM-Weighted Alpha", "Alpha Signal"]
ALPHA = ["AUM-Weighted Alpha", "Alpha Signal"]


def regions():
    return sorted(pd.read_csv(SRC / "dim_advisor.csv")["region"].unique())


def plan():
    """(measure, slice label, year, pandas filter dict, DAX filter text) for every required row."""
    def tier(y, t):
        return {"client_tier": t}, f'dim_date[year] = {y}, dim_client[client_tier] = "{t}"'

    rows = [(m, f"{YEAR}", YEAR, {}, f"dim_date[year] = {YEAR}") for m in FIRM]
    for t in TIERS:
        rows += [(m, f"{YEAR}|{t}", YEAR, *tier(YEAR, t)) for m in SPLIT]
    for r in regions():
        rows += [(m, f"{YEAR}|{r}", YEAR, {"region": r},
                  f'dim_date[year] = {YEAR}, dim_advisor[region] = "{r}"') for m in SPLIT]
    rows += [(m, f"{YEAR}|{PAGE2_TIER}|Page 2", YEAR, *tier(YEAR, PAGE2_TIER)) for m in PAGE2]
    # alpha edge cases: suspect-return rows on the last snapshot
    rows += [(m, f"{YEAR}|Retail|alpha check", YEAR, *tier(YEAR, "Retail")) for m in ALPHA]
    rows += [(m, "2023|alpha check", 2023, {}, "dim_date[year] = 2023") for m in ALPHA]
    return rows


def dax_query():
    """One DAX query that returns every required value as measure / slice / value (unrounded text)."""
    parts = []
    for m, label, _, _, filt in plan():
        expr = f"[{m}]" if m in TEXT else f'FORMAT ( [{m}], "0.000000000000" )'
        parts.append(f'    ROW ( "measure", "{m}", "slice", "{label}", '
                     f'"value", CALCULATE ( {expr}, {filt} ) )')
    return "EVALUATE\nUNION (\n" + ",\n".join(parts) + "\n)\n"


# ---------------------------------------------------------------- compare
def read_powerbi():
    if not PBI_FILE.exists():
        fail(f"Missing {PBI_FILE}. Export it from Power BI first (--print-dax).")
    raw = PBI_FILE.read_text(encoding="utf-8-sig").strip()
    if not raw:
        fail(f"{PBI_FILE} is empty - paste the DAX query results into it and save.")
    sep = "\t" if "\t" in raw.splitlines()[0] else ","
    first = raw.splitlines()[0].split(sep)[0].strip().strip("[]").lower()
    has_header = first == "measure"            # a DAX grid copied without its header row is handled too
    pbi = pd.read_csv(PBI_FILE, sep=sep, dtype=str, keep_default_na=False, encoding="utf-8-sig",
                      header=0 if has_header else None,
                      names=None if has_header else ["measure", "slice", "value"])
    pbi.columns = [str(c).strip().strip("[]").lower() for c in pbi.columns]   # DAX headers look like [measure]
    if not {"measure", "slice", "value"} <= set(pbi.columns):
        fail(f"{PBI_FILE} needs columns measure, slice, value (found {list(pbi.columns)})")
    for c in pbi.columns:
        pbi[c] = pbi[c].str.strip()
    dupes = pbi[pbi.duplicated(["measure", "slice"], keep=False)]
    if len(dupes):
        fail(f"Duplicate rows in {PBI_FILE}:\n{dupes.to_string(index=False)}")
    return pbi.set_index(["measure", "slice"])["value"]


def to_num(x):
    """Blank -> NaN. Anything that isn't a plain number (inf, (1), 5%) is an error, not a blank."""
    if x is None or (isinstance(x, float) and np.isnan(x)) or str(x).strip() == "":
        return np.nan
    try:
        v = float(str(x).replace(",", "").replace("$", ""))
    except ValueError:
        raise ValueError(f"not a number: {x!r}")
    if np.isnan(v) or np.isinf(v):
        raise ValueError(f"not a finite number: {x!r}")
    return v


def tolerance(measure):
    return (TOL_CURRENCY if measure in CURRENCY else TOL_BPS if measure in BPS
            else 0 if measure in COUNT else TOL_RATIO)


def compare(measure, raw_pbi, pd_val, present):
    if measure in TEXT:
        ok = present and str(raw_pbi).strip() == str(pd_val).strip()
        return raw_pbi, pd_val, np.nan, ok
    try:
        pv, pdv = to_num(raw_pbi), to_num(pd_val)
    except ValueError:
        return raw_pbi, pd_val, np.nan, False
    if np.isnan(pv) and np.isnan(pdv):           # blank = blank counts, but only if the row exists
        return pv, pdv, np.nan, present
    if np.isnan(pv) or np.isnan(pdv):
        return pv, pdv, np.nan, False
    diff = abs(pv - pdv)
    return pv, pdv, diff, bool(present and diff <= tolerance(measure) + EPS)


def extract_check(res):
    """Part D.3: sum the 2024 extract rows to tier and to region, compare with the Power BI rows.
    Requires all 15 tier x region cells and returns exactly 32 rows (8 slices x 4 measures)."""
    ex = pd.read_csv(EXTRACT)
    ex = ex[ex["year"] == YEAR]
    cells = ex[["client_tier", "region"]].drop_duplicates()
    if len(ex) != 15 or len(cells) != 15 or set(ex["client_tier"]) != set(TIERS) \
            or set(ex["region"]) != set(regions()):
        fail(f"extract: expected 15 {YEAR} rows (3 tiers x 5 regions), found {len(ex)} "
             f"with tiers {sorted(set(ex['client_tier']))} and regions {sorted(set(ex['region']))}")

    cols = {"ending_aum": "Ending AUM", "ending_aum_ly": "Ending AUM LY",
            "net_flows": "Net Flows", "market_change": "Market Change"}
    if ex[list(cols)].isna().any().any():
        fail(f"extract: blank values in the {YEAR} rows")
    rec = res.set_index(["measure", "slice"])
    rows = []
    for dim, keys in [("client_tier", TIERS), ("region", regions())]:
        for key in keys:
            g = ex[ex[dim] == key]
            for col, measure in cols.items():
                ev = g[col].sum(min_count=1)
                r = rec.loc[(measure, f"{YEAR}|{key}")]
                pv, pdv = to_num(r["powerbi_value"]), to_num(r["pandas_value"])
                d_pbi, d_pd = abs(ev - pv), abs(ev - pdv)
                rows.append({"level": dim, "slice": key, "measure": measure, "extract_value": round(ev, 2),
                             "powerbi_value": pv, "pandas_value": pdv,
                             "abs_diff_vs_powerbi": d_pbi, "abs_diff_vs_pandas": d_pd,
                             "match": bool(d_pbi <= TOL_CURRENCY + EPS and d_pd <= TOL_CURRENCY + EPS),
                             "run_at": RUN_AT})
    out = pd.DataFrame(rows)
    if len(out) != 32:
        fail(f"extract check produced {len(out)} rows, expected 32")
    return out


def selftest():
    """Made-up rows for alpha rules the real 2024 data never triggers."""
    def rows(aum, alpha, suspect):
        return pd.DataFrame({"aum": aum, "active_alpha_ytd": alpha, "is_return_suspect": suspect})
    cases = [
        ("suspect row excluded", weighted_alpha(rows([100, 100], [0.01, 0.50], [0, 1])), 0.01),
        ("blank alpha not in denominator", weighted_alpha(rows([100, 100], [0.01, np.nan], [0, 0])), 0.01),
        ("all suspect -> blank", weighted_alpha(rows([100], [0.01], [1])), np.nan),
        ("+2% exactly", alpha_label(0.02), "Outperforming"),
        ("-2% exactly", alpha_label(-0.02), "Lagging"),
        ("-5%", alpha_label(-0.05), "Lagging"),
        ("+1.99%", alpha_label(0.0199), "In line"),
        ("blank", alpha_label(np.nan), ""),
    ]
    bad = 0
    for name, got, want in cases:
        ok = (np.isnan(got) and np.isnan(want)) if isinstance(want, float) and np.isnan(want) else got == want
        bad += not ok
        print(f"{'ok  ' if ok else 'FAIL'} {name}: got {got!r}, expected {want!r}")
    print(f"{len(cases) - bad}/{len(cases)} self-tests passed")
    sys.exit(1 if bad else 0)


def main():
    if "--print-dax" in sys.argv:
        print(dax_query())
        return
    if "--selftest" in sys.argv:
        selftest()
    calc = Calc(*load())
    pbi = read_powerbi()

    out = []
    for m, label, year, f, _ in plan():
        pd_val = getattr(calc, MEASURES[m])(year, f)
        present = (m, label) in pbi.index
        raw = pbi.get((m, label), np.nan)
        pv, pdv, diff, ok = compare(m, raw, pd_val, present)
        out.append({"measure": m, "slice": label, "powerbi_value": pv, "pandas_value": pdv,
                    "abs_diff": diff, "match": ok, "run_at": RUN_AT})
    res = pd.DataFrame(out)

    planned = {(m, label) for m, label, *_ in plan()}
    extra = [k for k in pbi.index if k not in planned]
    if extra:
        print(f"WARNING: {len(extra)} row(s) in {PBI_FILE.name} are not in the plan and were ignored: {extra}")

    ex = extract_check(res)

    # write both reports together, only after every check has run (each row carries run_at)
    REPORTS.mkdir(exist_ok=True)
    res.to_csv(OUT_FILE, index=False)
    ex.to_csv(EXTRACT_OUT, index=False)

    print(f"{len(res)} rows, {res['match'].sum()} match, {(~res['match']).sum()} mismatch -> {OUT_FILE}")
    if (~res["match"]).any():
        print(res[~res["match"]].to_string(index=False))
    print(f"Extract check: {len(ex)} rows, {ex['match'].sum()} match, "
          f"{(~ex['match']).sum()} mismatch -> {EXTRACT_OUT}")
    if (~ex["match"]).any():
        print(ex[~ex["match"]].to_string(index=False))
    sys.exit(0 if res["match"].all() and ex["match"].all() else 1)


if __name__ == "__main__":
    main()
