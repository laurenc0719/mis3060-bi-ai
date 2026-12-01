# HW7 — Where Did 2024 Growth Come From? A Two-Page Wildcat Dashboard
MIS3060 Business Intelligence with AI · Villanova University

A two-page Power BI report that answers the managing director's question: **"Where did 2024 growth come from — markets or new money — and which client segments and regions drove it?"** Every KPI on both pages is reconciled to an independent pandas calculation: **48/48 match**, and the extract check is **32/32**.

## Structure
```
hw07/
├── README.md
├── design_plan.md                     # Part A: audience, wireframes, visual choices, interactions, prototypes, formatting measure
├── executive_summary.md               # Part F: summary + audit table
├── design/
│   ├── wireframe_page1.png
│   ├── wireframe_page2.png
│   └── prototypes/                    # 4 Claude Desktop prototypes of the flows-vs-market split
├── data/
│   ├── growth_extract.csv             # 75 rows: year × client tier × region
│   └── README.md                      # column definitions (balance vs. flow)
├── scripts/
│   ├── 00_make_extract.py             # builds data/growth_extract.csv with pandas
│   ├── 01_reconcile_kpis.py           # reconciles Power BI to pandas + extract check
│   └── export_powerbi_values.dax      # DAX query used to export the Power BI values
├── reports/
│   ├── powerbi_values.csv             # Power BI values (measure, slice, value), 48 rows
│   ├── kpi_reconciliation.csv         # Power BI vs. pandas, 48 rows
│   └── extract_check.csv              # extract vs. Power BI and pandas, 32 rows
├── dashboard/
│   ├── hw07.pbix
│   ├── page1.png
│   └── page2.png
├── claude/
│   ├── claude_code_review_00.md       # Claude Code review of 00_make_extract.py
│   ├── claude_code_review_01.md       # Claude Code review of 01_reconcile_kpis.py
│   ├── design_critique.md             # Part E
│   ├── before.png
│   └── after.png
└── source/                            # the 8 Wildcat Capital Clean CSVs (NOT committed, see .gitignore)
```

## How to run
Requires Python 3 with pandas and numpy. Copy the 8 Wildcat Capital Clean CSVs into `hw07/source/` (they're course data, excluded by `.gitignore`), then from the `hw07` folder:
```
python scripts/00_make_extract.py                     # -> data/growth_extract.csv (75 rows)
python scripts/01_reconcile_kpis.py --selftest        # 8 made-up cases for the alpha rules
python scripts/01_reconcile_kpis.py                   # -> reports/kpi_reconciliation.csv + extract_check.csv
python scripts/01_reconcile_kpis.py --print-dax       # regenerates the Power BI export query
```
To refresh the Power BI side: open `dashboard/hw07.pbix` → DAX query view → run `scripts/export_powerbi_values.dax` → copy the result grid into `reports/powerbi_values.csv`. The query wraps every numeric measure in `FORMAT(..., "0.000000000000")` so display formatting can't round the values. `01_reconcile_kpis.py` exits with code 1 if anything doesn't match.

## Measures added to ICE12.pbix
- **KPI measures:** Ending AUM LY, AUM YoY %, Ending Clients, Avg AUM per Client, Fee Yield (bps), Organic Growth Rate, Alpha Signal, Top 10 Client Share, Market Change, AUM Change
- **Replaced:** `AUM-Weighted Alpha` in ICE12.pbix averaged every snapshot row, including suspect returns. I replaced it with my Assignment 6 version: last snapshot only, `is_return_suspect = 0`.
- **Report measures:** Driver Value (with the disconnected `Growth Driver` table for the waterfall), Growth Title (Claude-assisted, see `design_plan.md` §6), Card Subtitle, Segment Subtitle, Trend Title, and dynamic alt text: Alt KPI Cards, Alt Waterfall, Alt Tier Split, Alt Region Split

**Market Change:** I added a blank guard, `IF ( NOT ISBLANK ( [Ending AUM LY] ), ( [Ending AUM] - [Ending AUM LY] ) - [Net Flows] )`. Without it, 2020 shows **$8.08B** of "market change," because DAX treats the blank prior year as 0 and counts the whole 2020 book as market change. With the guard, 2020 is blank, the same as in the extract.

## Claude Code review: 00_make_extract.py
Full review: `claude/claude_code_review_00.md`. Verdict: no Critical or High issues. Claude Code recalculated all 75 rows independently (C# via PowerShell, since it found no Python interpreter) and they matched within a cent. The findings were missing safeguards, so I patched the script. The output is identical (max difference $0.00 on every column) and the reconciliation didn't change.

| Severity | Finding | What I did |
|---|---|---|
| Medium | `fillna(0.0)` also turned a missing December **balance** into 0 | **Fixed:** only `net_flows` is filled with 0 (no transactions really is zero flow). A missing `ending_aum` now stops the script and names the year/tier/region. Tested by deleting the Dec-2023 Retail/Midwest rows → error |
| Medium | `reindex` could silently drop data: hard-coded tiers, years and regions taken only from snapshots | **Fixed:** years and regions come from both tables, an unexpected tier stops the script, and output totals are checked against source totals. Tested with a tier spelled `hnw` → error |
| Medium | Assumes one December snapshot date per year | **Fixed:** checks for exactly one December date per year and no duplicate client/date rows. Tested by adding a 2024-12-31 row → error |
| Medium | Joins don't require unique dimension keys | **Fixed:** `validate="many_to_one"` on all four merges. Tested with a duplicated advisor → `MergeError` |
| Medium | Dec 1 balance vs. flows through Dec 31 may not line up | **Kept, documented:** this is the same definition the Power BI `Ending AUM` measure uses (LASTNONBLANK snapshot = Dec 1), so changing it would break the reconciliation. The timing gap is part of what Market Change absorbs; noted in the script docstring and the Page 1 caveat |
| Low | `shift(1)` means the previous row, not necessarily the previous year | **Fixed:** the script stops if the years aren't consecutive |
| Low | `txn_type` must match exactly; blank amounts or aum drop out | **Fixed:** a differently spelled Deposit/Withdrawal or a blank amount/aum stops the script. Tested with `deposit` → error |
| Low | `assert` is skipped under `python -O`; first-year `market_change` blank not checked; no source-total check | **Fixed:** all checks raise `ValueError`, and the first-year blank and source-total checks were added. All tests above were run with `python -O` |
| Low | Rounding after computing `market_change` | **Fixed:** balances and flows are rounded first, so `market_change` recomputed from the CSV matches to the cent |
| Low | `DataFrame.map` needs pandas ≥ 2.1 | **Fixed:** replaced with `apply` + `Series.map`, which works on older pandas |
| Note | `is_post_departure_txn` isn't filtered | **Kept:** the `Net Flows` measure (`[Deposit] - [Withdraws]`) doesn't filter it either, so the extract matches the model |
| Note | Couldn't confirm Net Flows matches the Power BI measure | **Confirmed:** `Net Flows = [Deposit] - [Withdraws]` (txn_type "Deposit" / "Withdrawal"), and the extract check ties the 2024 extract to the Power BI tier and region rows (32/32) |

## Claude Code review: 01_reconcile_kpis.py
Full review: `claude/claude_code_review_01.md`. Verdict: no Critical issues and nothing that made the first run (44/44, 32/32) wrong, but two High findings about what the tests could miss. I patched the script, re-exported the Power BI values with 4 added rows, and re-ran: **48/48** KPIs, **32/32** extract rows, **8/8** self-tests.

| Severity | Finding | What I did |
|---|---|---|
| High | **H1** The extract check could pass with a whole tier or region missing: it only checked keys present in the extract, and nothing required 32 rows | **Fixed:** requires exactly 15 tier × region rows for 2024 with all 3 tiers and 5 regions, no blanks, and exactly 32 results. Tested by deleting UHNW from the extract → fails (before the fix it would pass 28/28) |
| High | **H2** The 2024 HNW slice has no suspect-return rows, so the suspect filter and the Outperforming/Lagging labels were never tested | **Fixed:** added 4 reconciliation rows on real slices with suspect rows on the last snapshot: **2024 Retail** (2.40% excluding suspects vs. 7.62% including; "Outperforming") and **2023 firm** (1.77% "In line" excluding vs. 2.13% "Outperforming" including, so the label flips if the filter is missing). All 4 match Power BI. Added `--selftest` with made-up rows for cases the data never hits: Lagging, exactly ±2%, blank alpha, all rows suspect (8/8 pass). Before re-exporting, the script correctly failed those 4 rows as missing from the Power BI file |
| High | H2: does DAX pick the last date before or after removing suspect rows? | **Confirmed:** my `AUM-Weighted Alpha` takes `LASTNONBLANK` first, then filters `is_return_suspect = 0` inside `CALCULATETABLE`, the same order as pandas. Alpha Signal uses `>=` / `<=` at ±2%, matching the script |
| Medium | **M1** `pandas_value` was copied into the extract check but never compared | **Fixed:** each extract total must match both Power BI and pandas (two diff columns). Shared source files and definitions are a known limit, noted here |
| Medium | **M2** Blank extract values could sum to 0 | **Fixed:** blanks in the 2024 extract rows stop the run; sums use `min_count=1` |
| Medium | **M3** Mismatches still exited successfully | **Fixed:** exit code 1 on any mismatch or failed check. Tested |
| Medium | **M4** Old passing reports could stay on disk after a failed run | **Fixed:** both reports are written together only after every check runs, and every row has a `run_at` timestamp |
| Medium | **M5** Empty slices returned 0 where DAX returns blank | **Fixed:** Net Flows, Ending Clients and Fee Yield return blank for empty slices, like DAX. No planned slice is empty |
| Medium | **M6** `inf` / `NaN` text counted as blank | **Fixed:** non-numeric or infinite values now fail the row |
| Medium | **M7** The docstring claimed "every 2024 KPI on the dashboard" | **Fixed:** the docstring now says it tests the DAX-exported measure values. Visual filters, interactions and drill-through are covered by the filter audit below |
| Low | Extra Power BI rows silently ignored | **Fixed:** prints a warning listing them |
| Low | Merges don't check unique keys | **Fixed:** `validate="many_to_one"` on all merges |
| Low | Empty file gave an `IndexError` | **Fixed:** clear "file is empty" message. This actually happened to me once, when I hadn't saved the paste |
| Low | Floating-point error at exactly the tolerance | **Fixed:** a 1e-9 epsilon on every comparison |
| Low | Locale/comma decimals, `(1)`, `5%` values | **Kept:** the DAX query uses `FORMAT(..., "0.000000000000")` on a US-locale machine, so values are plain numbers. Anything else now fails the row instead of crashing |
| Low | Extract rounding before summing | **No change needed:** `aum` and amounts have no fractions of a cent, and the extract matches to $0.00 |

## Reconciliation (Part D.2)
`reports/kpi_reconciliation.csv`: **48 rows, 48 match, 0 mismatch.** Columns and tolerances are the same as Assignment 6: 0.01 currency, 0.0001 ratios, 0.001 bps, exact for counts and text. A row missing from the Power BI export always fails.

| Slice | Measures | Rows |
|---|---|---:|
| Firm, 2024 (Page 1 cards) | Ending AUM, Ending AUM LY, AUM YoY %, Net Flows, Market Change, Organic Growth Rate | 6 |
| Each tier, 2024 (Retail, HNW, UHNW) | Ending AUM, Ending AUM LY, Net Flows, Market Change | 12 |
| Each region, 2024 (5 regions) | Ending AUM, Ending AUM LY, Net Flows, Market Change | 20 |
| HNW, 2024 (Page 2 cards) | Ending AUM, Ending Clients, Avg AUM per Client, Fee Yield (bps), AUM-Weighted Alpha, Alpha Signal | 6 |
| Alpha checks: Retail 2024, firm 2023 | AUM-Weighted Alpha, Alpha Signal | 4 |
| **Total** | | **48** |

Key 2024 values: Ending AUM **$12,729,572,078.86** (+19.58%), Net Flows **$77,513,055.26**, Market Change **$2,007,087,286.60**, Organic Growth Rate **0.73%**. HNW: **687** clients, **$3,709,637.78** per client, **61.39 bps**, alpha **1.40% (In line)**.

## Extract check (Part D.3)
The 2024 rows of `data/growth_extract.csv`, summed to tier and to region, match the tier and region rows of the reconciliation: **32 of 32 match** (Ending AUM, Ending AUM LY, Net Flows, Market Change × 3 tiers + 5 regions), compared against both the Power BI value and the pandas value → `reports/extract_check.csv`. The extract is built by a separate script with its own aggregation (December rows rather than the latest date), so this is a real test of the extract against the model export, but both scripts share the same source files and business definitions.

## Filter audit (Part D.4)
Checked by selecting every visual and reading the Filters pane, then clicking each visual to test interactions.

**Page 1: Growth Drivers**
| Level | Filter / interaction | Changes a number silently? |
|---|---|---|
| Report (all pages) | none | — |
| Page | none | — |
| Visual: year slicer | `dim_date[year]` is not (Blank). Removes the blank year that `dim_client[client_since]` creates | No: only hides an empty choice; no measure uses it |
| Visual: all other visuals | none (fields in wells show "is (All)") | — |
| Slicer | `dim_date[year]` = 2024 (single select) | No: shown in the card subtitle, the waterfall title and every alt text |
| Slicer | `dim_advisor[region]` = all | No: shown in the card subtitle ("Region: All") |
| Interaction | Tier bar → region bar: Filter; → waterfall: Filter; → cards: **None** | No: the cards always show the slicer selection and their subtitle says so; the waterfall title updates to the clicked tier's split |
| Interaction | Region bar → tier bar: Filter; → waterfall: Filter; → cards: **None** | Same |
| Interaction | Waterfall → all visuals: **None** | No: its categories come from the disconnected `Growth Driver` table |
| Disconnected table | `Growth Driver` (Driver, Order) has no relationships | No: only used by `[Driver Value]` for the waterfall categories |

**Page 2: Segment Detail**
| Level | Filter / interaction | Changes a number silently? |
|---|---|---|
| Drill-through | `dim_client[client_tier]` = the clicked tier; **Keep all filters ON**, so it also carries `dim_date[year]` = 2024 and any region selection | No: all three are shown in the dynamic subtitle (`Segment: HNW · Year: 2024 · Region: All`) |
| Report / page | none | — |
| Visual: Top 10 table | Top N = 10 of `dim_client[client_id]` by `[Ending AUM]` | No: the title says "Top 10 clients by Ending AUM"; cards and the trend are unaffected |
| Formatting: Top 10 table | Data bars on Ending AUM with minimum = 0 | Not a filter. With the default (lowest value), a 6% spread between the top 10 clients looked like a 100% spread |
| Interaction | Line chart → cards, subtitle, table: **None** | No: clicking a month leaves the cards at the segment's year-end values |
| Interaction | Table → cards, subtitle, line: **None** | No: clicking a client leaves the cards at segment level |

## AI use
- **Claude** drafted both Python scripts and the DAX measures. **Claude Desktop** made the four visual prototypes, the `Growth Title` formatting measure, the design critique and the executive summary draft.
- **Claude Code** reviewed both scripts (findings and fixes above).
- **I** ran every script, built both report pages in Power BI Desktop, checked every number against Power BI and pandas, tested the formatting measure on every year, and edited the executive summary in my own voice.