# AI Use Log — HW8

**Tools:** Claude (Claude Code agent with access to my `C:\MIS3060` folders) built the app, tests and docs from the assignment file. A separate Claude Code agent reviewed the whole `hw08/` folder (Part F.2). I ran the app and the tests myself in VS Code before submitting (see `README.md`).

**How I checked Claude's work:** `pytest` against my Assignment 6 / Assignment 7 verified values, screenshots of every page at the 2024 defaults *and* in edge years (2020 = no prior year, 2022 = negative market), Streamlit `AppTest` runs of every page under 8 filter combinations (40 page runs, including empty selections), and a run on the **minimum** package versions in `requirements.txt`.

---

## Prompt 1 — Build the app from the assignment (Claude Code)
**Prompt (to Claude, with `HW08_Streamlit_Multipage_App.md` in the folder):**
> follow the instructions make no mistakes

**Context Claude used:** my ICE 13 code (`wildcat_data.py`, `app.py`, `check_data.py`), my Assignment 6 reconciliation (`hw06/reports/measure_reconciliation.csv`, `powerbi/measures.md`) and my Assignment 7 report (`hw07/dashboard/page1.png`, `page2.png`, `reports/kpi_reconciliation.csv`, `design_plan.md`).

**What I used:** the split of `wildcat_data.py` into `wildcat/data.py` + `wildcat/metrics.py`, the extended `build_monthly()` (alpha parts) and `client_snapshots()`, the new metric functions, the 12 pytest tests, and the five pages.

**What changed after checking:** see the errors below; every fix was re-tested (`pytest -q` → 13 passed; AppTest → 40/40 page runs without an exception).

**Error Claude made, caught by a check:** Claude first set `streamlit>=1.50` in `requirements.txt` (the version the assignment lists). Running the app on exactly **Streamlit 1.50.0** showed a yellow *"The keyword arguments have been deprecated…"* warning box above **every** Plotly chart, because 1.50 wrongly flags `st.plotly_chart(fig, width="stretch")`. 1.51 and 1.52 don't. **Fix:** `streamlit>=1.51` (still satisfies the assignment's minimum), with a comment saying why.

## Prompt 2 — Screenshot-to-page: rebuild my Assignment 7 pages (Claude Code, same request)
**Input:** the two Assignment 7 screenshots (`design/a7_page1_growth_drivers.png`, `design/a7_page2_segment_detail.png`) plus `hw07/design_plan.md` (colors, insight titles, the `Growth Title` DAX).

**What I used:** Growth Overview (cards, waterfall with a Python port of my `Growth Title` measure, tier and region stacked bars, caveat) and Segment Detail (5 cards, trend, top-10 table with zero-based bars). The Segment Detail top 10 matches Power BI exactly: Jacob Lee $8.31M first, top-10 total $80.0M, top-10 alpha 2.89%.

**Errors Claude made, caught by looking at the screenshots:**
- The tier chart's insight title ran off the right edge, and after it was split into two lines the legend sat on top of the subtitle. **Fix:** two-line title, legend moved below the chart.
- In **2022** (a negative market year) the axis read `$-0.2B` instead of `-$0.2B`, the end-of-bar labels were cut off, and the subtitle still said "market change (blue)" while the negative bars were orange. **Fix:** d3 currency format (`$,.1f`), labels placed at the outer end of each bar (left for a loss), padded axis range, subtitle "blue; orange if negative".
- The Advisor scorecard was too wide: the **Gap vs. firm** and **Flag** columns — the point of the table — were cut off. **Fix:** shorter column labels with units in the format (`%.2f bps`) and a wider table column.

## Prompt 3 — Audited summary for the managing director (Part F.3)
**Input:** Claude wrote it only from my already-verified 2024 numbers, not from new calculations (Ending AUM $12,729,572,078.86, AUM LY $10,644,971,737.00, Net Flows $77,513,055.26, Market Change $2,007,087,286.60, Organic Growth 0.73%, tier and region rows from `hw07/reports/kpi_reconciliation.csv`, fees $48,714,005.93 (= A6 Fee Yield × 2024 snapshot AUM; HNW $13.88M = ICE 12 checkpoint), Effective Fee Rate 45.53 bps, alpha 1.45%), with the instruction to write 120–150 words for the managing director.

**What I used:** Claude's 142-word draft as the starting point. I then gave Claude three of my own essays as writing samples and asked: *"can you write me a summary in my voice"*. I rewrote that version myself (196 words), and Claude flagged two problems: it was over the 150-word limit, and my sentence "meaning portfolios outperformed their benchmarks" contradicted the app's own **Alpha Signal: In line** (1.45% is under the +2% Outperforming threshold). The final 148-word version keeps my wording, is trimmed to fit, and says "in line with benchmarks". It is static text (no API call), under an "AI-assisted and audited" label with an audit table mapping every number → metric function → test or reconciliation row.

**Checks:** every number in the text is traced in the audit table; the region claim ("every region grew 19%–20%") was checked against the region YoY values (19.31% Southeast to 20.47% Midwest, which rounds to 20%).

**My edits:** Edited the AI generated summary to sound more like my own voice

## Prompt 4 — Claude Code review of the whole `hw08/` folder (Part F.2)
**Prompt (to a separate Claude Code agent that had not written the code; condensed):**
> Review the whole hw08/ folder: correctness of balances vs. flows everywhere (metrics and page code that aggregates directly), caching, empty states, deployment readiness (relative paths, imports when run from the repo root as `streamlit run hw08/streamlit_app.py`, requirements, deprecated APIs), and anything that would produce a wrong number. Run the tests and AppTest; don't edit files; report findings with severity, evidence and a fix.

**What I used:** 9 findings; I fixed 8 and kept 1 (`@st.cache_data`, because the assignment specifies it). Decisions are in `README.md` → *Claude Code review*.

**Error Claude made, caught by the review:** the client tables took *each client's own last snapshot in the year*. In **2023**, 162 clients left before December, so $358.7M of old balances were added to current ones (2,487 clients / $11.00B shown vs. Ending AUM 2,325 / $10.64B): exactly the "never sum a balance across months" rule. My tests missed it because they only covered `metrics.py`, and my screenshots missed it because 2024 has no mid-year departures. **Fix:** `metrics.clients_at_last_month()` + a test that ties client balances to Ending AUM for every year.

---

## Other things Claude got wrong that checks caught
- **A leftover expression in a test:** Claude's first draft of `test_firm_2024_kpis` contained `43.341961897722 if False else 43.154344109041`. 43.34 bps is the *all-years* Fee Yield, not 2024's; the dead branch never ran, but it was confusing and wrong-looking. Caught on re-read and removed.
- **Client Explorer remembered stale filters:** the AUM slider and risk-profile choices are stored with `key=`, so after switching the sidebar to Retail + Midwest (max balance $1M) and back to all tiers, the slider would have stayed capped at $1M and silently hidden most clients. Caught while writing the edge-case AppTest checks. **Fix:** the page keeps the remembered values valid and, if the handle was at the top, keeps it at the (new) top. Tested: all tiers → Retail/Midwest → all tiers returns to 2,177 clients.
