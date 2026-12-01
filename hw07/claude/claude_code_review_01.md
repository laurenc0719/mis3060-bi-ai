## Review of [01_reconcile_kpis.py](scripts/01_reconcile_kpis.py)

I found nothing that makes your current 44/44 or 32/32 wrong. The saved report CSVs show every row as a match. However, some logic isn't tested by this data, and the extract check can pass with data missing.

I compared the pandas methods with the definitions in your request. I didn't read the DAX inside `hw07.pbix`, so details your request doesn't cover are unconfirmed. I didn't rerun the full script or change any project files. The data checks only loaded the data and called some of the script's functions.

### Critical
None.

### High

**H1. The extract check can pass with a whole tier or region missing** ([lines 217–230](scripts/01_reconcile_kpis.py#L217-L230))
- The loop only checks keys that appear in the extract. If you removed all UHNW rows, you'd get no UHNW results and 28/28 matches among the other tiers and all regions. The region totals would normally then fail, but nothing requires the expected 8 slices × 4 measures = 32 rows.
- Nothing checks for the 15 tier × region cells for 2024. A missing region would show up through lower tier totals, but the row count itself would only shrink to 28.
- Rows with a blank tier or region are dropped by `groupby`.
- An unexpected key raises `KeyError` at line 221. If there are no 2024 rows, line 228 also fails with `KeyError`.

**H2. The 2024 data doesn't test the suspect-return rule** ([lines 115–118](scripts/01_reconcile_kpis.py#L115-L118))
- The 687 HNW rows on 2024-12-01 have **no suspect returns and no blank alpha values**. Removing the suspect filter gives the same alpha, 0.013988042827. The full data has 3,875 suspect rows, but none are in this slice.
- So the match doesn't show that Power BI excludes suspect rows, or how it treats blank alpha in the denominator.
- The code picks the last date first, then removes suspect rows. A DAX measure that picks the last date *with a non-suspect row* would differ if every row on the final date were suspect. Check which one your measure does.
- **Alpha Signal** ([line 124](scripts/01_reconcile_kpis.py#L124)) is only tested for "In line". "Outperforming", "Lagging", blank and exactly ±2% aren't tested. The code includes ±2% in the outer labels (`>=`, `<=`). "±2%" alone doesn't say whether that's right, so confirm it in the DAX.

### Medium

**M1. The extract check is only partly independent** ([lines 220–225](scripts/01_reconcile_kpis.py#L220-L225))
- **What is independent:** [00_make_extract.py](scripts/00_make_extract.py) has its own aggregation code and uses December rows rather than the latest date. The check compares its output with Power BI values, so it is a real test of the extract against the model export.
- **What is shared:** both scripts use the same source files, joins and business definitions, so a wrong shared assumption would pass both.
- **What isn't compared:** `pandas_value` is only copied into the output. It doesn't affect `match`, although the docstring says the extract is checked against the reconciliation rows.
- **What it can't catch:** it only tests 2024 tier and region totals. Offsetting errors between tier × region cells can leave every total unchanged. Other years aren't checked.

**M2. A blank in the extract can become zero or be skipped** ([line 220](scripts/01_reconcile_kpis.py#L220))
- `g[col].sum()` returns 0 if every value is blank. If only some are blank, it silently adds the rest. A partly blank total would normally mismatch if the missing amount exceeds 0.01. A blank replacing a true zero would pass.
- A blank Power BI value always fails here ([line 225](scripts/01_reconcile_kpis.py#L225)), even if the extract's values are all blank. This differs from `compare`.
- The extract builder also fills missing cells with 0 ([line 59](scripts/00_make_extract.py#L59)), which hides the difference between missing and zero. None of the 15 cells for 2024 has zero ending AUM.

**M3. A failed check still exits successfully** ([lines 230–231](scripts/01_reconcile_kpis.py#L230-L231), [253–256](scripts/01_reconcile_kpis.py#L253-L256))
Mismatches are printed, but they don't produce a nonzero exit code. An automated run would treat them as success.

**M4. Old passing reports can remain after a failed run** ([lines 181–183](scripts/01_reconcile_kpis.py#L181-L183), [211–227](scripts/01_reconcile_kpis.py#L211-L227), [252](scripts/01_reconcile_kpis.py#L252))
- Duplicate Power BI rows correctly stop the run, but earlier reports stay on disk and may still show 44/44 and 32/32.
- If the extract check crashes, you can get a new KPI report beside an old extract report.

**M5. Empty results may not match DAX blanks** ([lines 88–91](scripts/01_reconcile_kpis.py#L88-L91), [103–104](scripts/01_reconcile_kpis.py#L103-L104), [111–113](scripts/01_reconcile_kpis.py#L111-L113))
- Empty slices give 0 for Net Flows and Ending Clients. Fee Yield also gives 0 if there are snapshot rows but no fee rows.
- Plain DAX aggregations often return blank in these cases, which would cause a false mismatch. It could also make Organic Growth Rate 0 instead of blank.
- Market Change is correctly blank without last year's value. If last year exists but the current Ending AUM is blank, pandas returns blank, while unguarded DAX subtraction may return a number.
- Your 2024 rows don't test these cases.

**M6. Invalid values can count as blank** ([lines 188–200](scripts/01_reconcile_kpis.py#L188-L200))
`Infinity`, `inf` and `NaN` all become blank; I confirmed this. If pandas is also blank and the row exists, they pass. They should be distinct from an empty value.

**M7. The coverage claim is broader than the test** ([lines 2–10](scripts/01_reconcile_kpis.py#L2-L10), [157–164](scripts/01_reconcile_kpis.py#L157-L164))
The script tests values exported by a DAX query, not what the dashboard displays. It doesn't test visual filters, interactions, drill-through, the Top 10 table or the waterfall's `Driver Value`. Narrow "every 2024 KPI on the dashboard" to the measures and slices listed, or check the rest separately. Nothing in the script confirms that `powerbi_values.csv` came from the current model.

### Low
- **Extra Power BI rows** ([lines 243–246](scripts/01_reconcile_kpis.py#L243-L246)): rows outside the plan are silently ignored. Missing rows correctly fail, including when pandas is blank.
- **Join checks** ([lines 54–55](scripts/01_reconcile_kpis.py#L54-L55)): the merges don't check for unique dimension keys or unmatched rows. Your current data has no duplicate keys, unmatched tier or region values, or row-count changes.
- **Input parsing** ([lines 169–180](scripts/01_reconcile_kpis.py#L169-L180), [190](scripts/01_reconcile_kpis.py#L190)): an empty file raises `IndexError`, and a header not starting with `measure` is read as data. Values such as `(1)` or `5%` crash the run. `FORMAT` on line 161 sets no locale, and removing commas would misread comma decimals.
- **Exact tolerance boundary** ([lines 206](scripts/01_reconcile_kpis.py#L206), [225](scripts/01_reconcile_kpis.py#L225)): floating-point error could reject a difference of exactly the allowed amount.
- **Extract rounding** ([line 67 of the builder](scripts/00_make_extract.py#L67)): rounding before adding could matter at a 0.01 tolerance with fractions of a cent. Current `aum` and transaction amounts have none.

### What matches

| Item | Result |
|---|---|
| Ending AUM, Ending Clients | Use the latest snapshot date within the slice. Clients are counted as distinct. |
| Ending AUM LY | Matches `SAMEPERIODLASTYEAR` for these full-year slices. It doesn't support month or partial-period comparisons. |
| Net Flows | Deposit − Withdrawal, apart from the empty case in M5. |
| Market Change | Matches the formula and is blank without last year's value. |
| Organic Growth Rate | Net Flows / LY, blank if LY is blank or zero. |
| Avg AUM per Client | Correct, blank when there are no clients. |
| Fee Yield (bps) | `fees*12*10000 / SUM(aum)` over all snapshot rows. The factor of 12 assumes a full year of monthly data, which 2024 has overall. |
| AUM-Weighted Alpha, Alpha Signal | Consistent with your description, with the gaps in H2. |
| Tolerances | Correct: currency 0.01, ratio 0.0001, bps 0.001, exact counts and text. Text ignores leading and trailing spaces. |
| Duplicate Power BI rows | Rejected after trimming spaces, subject to M4. |

**Fix first:**
1. Require the expected extract keys and all 32 results (H1).
2. Test the suspect filter and signal labels on slices or small made-up data that trigger them (H2).
3. Return a failing exit code and prevent old reports from looking current (M3, M4).