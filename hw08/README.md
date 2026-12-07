# HW8 — Wildcat Capital Insights: my Assignment 7 report as a multi-page Streamlit app
MIS3060 Business Intelligence with AI · Villanova University

**Live app:** https://wildcat-insights-lc.streamlit.app/

A multi-page Streamlit app that answers the managing director's request, *"Give us one app where we can see how the firm, each advisor and each client is doing — and trust the numbers."* It rebuilds my Assignment 7 Power BI report (*Where did 2024 growth come from?*) and extends it with advisor and client drill-downs. All KPI logic is in `wildcat/metrics.py` (no Streamlit code) and is tested against my Assignment 6 verified values: **13 pytest tests pass**.

## Pages
| Page | Question it answers | Assignment 7 page it replaces / extends |
|---|---|---|
| **Growth Overview** | Where did AUM growth come from (markets or net new money), and which tiers and regions drove it? | **Replaces Page 1 (Growth Drivers):** 4 KPI cards, waterfall with the `Growth Title` logic, tier and region splits, Market Change caveat; **adds** an all-years AUM trend |
| **Segment Detail** | How big, profitable and well-performing is one client tier, and who are its biggest clients? | **Replaces Page 2 (Segment Detail drill-through):** 5 KPI cards, monthly trend, top 10 clients with zero-based bars |
| **Advisor Explorer** | Which advisors price above or below the firm, and how is one advisor's book doing? | **Extends:** scorecard for all 25 advisors (Ending AUM, clients, fees, fee rate, gap vs. firm, flag), gap chart, CSV download, drill into one advisor (KPIs, trend, top 10 clients) |
| **Client Explorer** | Which clients match my filters, and is this client beating their benchmark? | **Extends:** risk profile / AUM range / exclude-suspect filters, client list with CSV download, one-client return vs. benchmark |
| **About** | How is each KPI defined, what are the data's limits, and can I trust the summary? | **Extends:** KPI definitions, data limitations, AI-assisted summary with an audit table |

**Shared sidebar filters** (Year, Client tier, Region) are stored with `key=` in `st.session_state`, apply to every page and persist when you switch pages. Every page shows a caption with the active filters, and a selection with no data shows a warning instead of an error.

## Structure
```
hw08/
├── streamlit_app.py        # entry point: page config, cached data load, shared sidebar, st.navigation
├── app_pages/              # one file per page + common.py (shared filtering, colors, empty-state helper)
├── wildcat/
│   ├── data.py             # load_tables(), build_monthly() (4,500 rows), client_snapshots()
│   └── metrics.py          # KPI functions + money()/pct()/bps(); no Streamlit code
├── tests/test_metrics.py   # 13 pytest tests
├── conftest.py             # empty: lets pytest import wildcat/
├── data/wildcat/*.csv      # the six Wildcat Capital Clean tables the app uses
├── design/                 # A7 page screenshots, Power BI → Streamlit map, side-by-side image
├── screenshots/            # one screenshot per app page, 2024 defaults
├── .streamlit/config.toml  # theme (also copied to the repo root for Community Cloud)
├── requirements.txt · .gitignore · spec.md
└── claude/ai_use_log.md
```

## Run locally and test
From the `hw08/` folder in the VS Code terminal (Windows):
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pip install pytest
pytest -q
streamlit run streamlit_app.py
```

**Test output** (my run: `pytest -q` from `hw08/` in the VS Code terminal):
```
.............                                                                                                       [100%]
13 passed in 7.82s
```

| Test | What it checks |
|---|---|
| `test_monthly_table_shape` | 4,500 unique month × tier × advisor rows, no blanks |
| `test_firm_2024_kpis` | 2024 Ending AUM, Total Fees, Net Flows, Effective Fee Rate, Fee Yield, Ending Clients (+ ICE 12 HNW fees) |
| `test_growth_split_2024` | AUM LY, YoY, Market Change, Organic Growth; net flows + market change = AUM change |
| `test_negative_market_year_2022` | 2022: YoY −7.01%, negative Market Change, `money()` shows `-$777.7M` |
| `test_segment_hnw_2024` | Segment: HNW AUM, clients, Fee Yield, alpha, signal, growth split |
| `test_segment_region_northeast_2024` | Segment: Northeast growth split |
| `test_trap_ending_aum_is_not_sum_of_months` | **Trap:** Ending AUM ≠ sum of monthly AUM (naive sum = $566.68B, A6 trap row) |
| `test_first_year_has_no_prior_year` | **First year:** 2020 LY / YoY / Market Change / Organic = NaN, not 0; shown as `n/a` |
| `test_alpha_excludes_suspect_returns` | Retail 2024 alpha 2.40% (suspects excluded); 2023 firm stays "In line" |
| `test_alpha_signal_thresholds` | exactly ±2% boundaries, missing → n/a |
| `test_money_format` | `$12.73B`, `$77.5M`, `-$1.2M`, `$512K`, `n/a` |
| `test_empty_selection_returns_nan` | an empty filter returns NaN, not 0 |
| `test_client_balances_tie_to_ending_aum` | client-level balances = Ending AUM and client count = Ending Clients, every year (2023 departures trap) |

## App check: on-screen numbers vs. Assignment 6 and the Assignment 7 Power BI report
Filters: **Year 2024 · Client tier All · Region All** (Segment Detail: HNW), the same as `design/a7_page1_growth_drivers.png` and `design/a7_page2_segment_detail.png`. Screenshots: `screenshots/`.

| Number | Streamlit (on screen) | Assignment 6 verified value | Assignment 7 Power BI |
|---|---|---|---|
| Ending AUM, 2024 | **$12.73B** (+19.58% vs 2023) | $12,729,572,078.86 · YoY 19.5830% | $12.73bn · AUM YoY 19.58% |
| Net Flows, 2024 | **$77.5M** | $77,513,055.26 (A7 reconciliation) | $77.51M |
| Market Change, 2024 | **$2.01B** | $2,007,087,286.60 (A7 reconciliation) | $2.01bn |
| Organic Growth Rate, 2024 | **0.73%** | 0.7282% | 0.73% |
| HNW Fee Yield, 2024 (Segment Detail) | **61.39 bps** | 61.3857 bps | 61.39 |
| HNW Ending Clients, 2024 | **687** | 687 | 687 |

Side-by-side Power BI vs. Streamlit: `design/side_by_side_growth.png`.

## Deployment (Streamlit Community Cloud)
- Main file: `hw08/streamlit_app.py`, branch `main`, repo `laurenc0719/mis3060-bi-ai`.
- Paths are built from each code file's location (`Path(__file__).resolve().parent.parent / "data" / "wildcat"`), so the app finds its CSVs no matter which folder it starts in.
- The theme is also at the **repo root** (`mis3060-bi-ai/.streamlit/config.toml`), because Community Cloud only reads it there.
- `requirements.txt`: `streamlit>=1.51`, `pandas>=2.0`, `plotly>=5.24` (every package the app imports; pytest is local-only). Tested on the minimum versions (Streamlit 1.51 / pandas 2.2.3 / Plotly 5.24) and on current ones (Streamlit 1.68 / pandas 3.0 / Plotly 7.2).

## Claude Code review
A separate Claude Code agent (one that hadn't written the code) reviewed the whole `hw08/` folder for balances vs. flows, caching, empty states and deployment readiness. It ran `pytest`, ran every page with Streamlit `AppTest` under 6 filter combinations **from the repo root** (the way Community Cloud starts the app), started a real `streamlit run hw08/streamlit_app.py` from the parent folder, and recomputed every number on the About page. Verdict: `metrics.py` follows every business rule, the About numbers all match the data, imports and data paths work from the repo root, and no deprecated APIs are used.

| # | Severity | Finding | Decision |
|---|---|---|---|
| 1 | **High** | The client tables (Client Explorer list, Segment Detail and Advisor top 10s and their "% of balances" captions) took **each client's own last snapshot in the year**. For **2023**, 162 clients left before December, so their old balances ($358.7M) were added to current ones: a balance summed across months. The Client Explorer showed 2,487 clients / $11.00B vs. Ending AUM 2,325 / $10.64B. 2024 wasn't affected, which is why the 2024 screenshots looked right. | **Fixed:** new `metrics.clients_at_last_month()` keeps only the selection's last snapshot month (the same rule as `ending_aum`). All three pages use it, and the Client Explorer caption says how many clients who left are not listed. New test `test_client_balances_tie_to_ending_aum` checks client balances = Ending AUM and client count = Ending Clients **for every year**, plus the $358.7M 2023 trap. 2023 now shows 2,325 clients / $10.64B (with suspect returns included). |
| 2 | Medium | No test covered the page-level client aggregation, so #1 slipped through `pytest`. | **Fixed:** moved the rule into `metrics.py` and added the test above (13 tests now). |
| 3 | Low/Med | `@st.cache_data` unpickles a copy of the data (~24 MB, ~65 ms) on every click; `@st.cache_resource` would avoid the copy because no page changes the frames in place. | **Won't fix:** the assignment specifies an `@st.cache_data` wrapper, and the copy protects the cached data if a later page edit ever changes a frame in place. ~65 ms per click is fine for this app. |
| 4 | Low | Advisor drill-down used the advisor's **name** as the key; two advisors with the same name would merge their books, and `.loc` would crash. | **Fixed:** the selectbox returns `advisor_id` and shows the name with `format_func`. |
| 5 | Low | With "Exclude suspect returns" on, suspect clients also drop out of the headline count and dollar figure, not just the alpha numbers. | **Fixed:** the caption now says they are left out of the count, balances and table (and how many). |
| 6 | Low | A client with alpha of exactly 0 would be described as "trailed … by 0.00%". | **Fixed:** "matched the benchmark" branch. |
| 7 | Note | Imports and paths work from the repo root, but `hw08/.streamlit/config.toml` isn't read there, so the root copy must be committed, and the two copies can drift apart. | **Fixed:** the root copy is in `mis3060-bi-ai/.streamlit/config.toml` (identical file). Both copies say so in a comment. |
| 8 | Note | `pandas>=2.0` was never tested. | **Fixed:** tested on Streamlit 1.51 / pandas 2.2.3 / Plotly 5.24 (13 tests pass, 40/40 `AppTest` page runs) and raised the floor to `pandas>=2.2`. (Earlier, running on Streamlit **1.50** showed a deprecation warning above every chart, so the floor is `streamlit>=1.51`.) |
| 9 | Note | Ending AUM is the Dec 1 snapshot while flows run through Dec 31, so the waterfall isn't an exact same-period split; only the About page said so. | **Fixed:** the Market Change caveat on Growth Overview now mentions the timing gap too. |

## Known limitations
- **Synthetic data** (2,500 clients, 25 advisors, Jan 2020 – Dec 2024).
- **Market Change is a plug**: AUM change − net flows, so it includes investment performance plus fees, dividends and other cash effects, and the timing gap between the Dec 1 snapshot and flows through Dec 31.
- **Suspect returns** (3,875 snapshot rows) are excluded from every alpha KPI; the Client Explorer hides them by default.
- **Unbilled AUM**: ~5% of 2024 snapshot AUM has no fee row, so Fee Yield (43.15 bps) < Effective Fee Rate (45.53 bps).
- **2020 has no prior year**: YoY, Market Change and Organic Growth show `n/a`.
- **Drill-through** is a page with a picker, not a right-click like Power BI.
- **The audited summary is static** (2024, all tiers and regions); it doesn't change with the sidebar filters, and it says so.
- **Community Cloud sleeps** after inactivity; the first visit after that wakes it up, which can take a little while.

## AI use
See `claude/ai_use_log.md` (prompts, what I used and changed, errors Claude made that my checks caught) and the review above.
