# growth_extract.csv

Built by `scripts/00_make_extract.py` with pandas from the Wildcat Capital Clean CSVs (not from Power BI).

**Grain:** one row per year × client tier × region (5 × 3 × 5 = 75 rows). Region is `dim_advisor[region]`, joined on the fact row's `advisor_id` (same relationship as the Power BI model).

| Column | Type | Definition |
|---|---|---|
| `year` | key | Calendar year (2020–2024) |
| `client_tier` | key | `dim_client[client_tier]`: Retail, HNW, UHNW |
| `region` | key | `dim_advisor[region]` of the advisor on the fact row |
| `ending_aum` | **balance** | Sum of `aum` on the December snapshot (2024-12-01 for 2024). A point-in-time snapshot: **do not add across years** |
| `ending_aum_ly` | **balance** | `ending_aum` for the same tier × region one year earlier. Blank for 2020 (no prior year). Do not add across years |
| `net_flows` | **flow** | Deposits − Withdrawals from `fact_transactions`, summed over the calendar year (same as the `Net Flows` measure). Can be added across years |
| `market_change` | **flow** (derived) | `ending_aum − ending_aum_ly − net_flows`: the part of the year's AUM change not explained by net new money (investment performance, plus fees and other cash effects). Blank for 2020 |

**Safe to add:** any column across tiers and regions *within one year* (that's how the extract check rebuilds the tier and region totals). `net_flows` and `market_change` can also be added across years. **Not safe:** adding `ending_aum` or `ending_aum_ly` across years.