# Executive Summary — Where Did 2024 Growth Come From?
*For Wildcat Capital's managing director · all figures 2024, from the verified values in `reports/kpi_reconciliation.csv`*

## Summary
Wildcat Capital's AUM grew $2.08B (+19.6%) in 2024, from $10.64B to $12.73B – and the markets did most of the work. Market change accounted for $2.01B (96%), while net new money contributed only $77.5M (4%), an organic growth rate of 0.73%.

The story truly changes by client tier. UHNW provided $1.58B (76%) of the growth, nearly all from market change; its net flows were just $8.1M on an $8.07B opening book. HNW added $418M (20%), including $25M of net flows. Retail added only $86M, but it is the only tier where net flows ($44M) exceeded market change ($41M), bringing in 57% of the firm's net new money.

Region tells a flatter story. Northeast ($735M), Mid-Atlantic ($621M) and Southeast ($496M) added the most dollars simply because they started largest – each one's share of growth roughly matches its share of opening AUM. Every region grew 19.3% to 20.5%, with net flows under 1% of opening AUM.

Two limitations apply. Market Change is AUM change minus net flows, so it includes fees, dividends and other cash effects. Also, balances are December 1 snapshots while flows run through December 31, so a one-month timing gap falls into Market Change.

## Audit table
Reconciliation rows are `measure · slice` in `reports/kpi_reconciliation.csv` (all 48 match Power BI to pandas). Derived figures were recalculated from those rows.

| # | Number / claim in the summary | Measure | Reconciliation row(s) | Status |
|---|---|---|---|---|
| 1 | AUM grew $2.08B (+19.6%) | AUM Change; AUM YoY % | Ending AUM · 2024 − Ending AUM LY · 2024 = $2,084,600,341.86; AUM YoY % · 2024 = 19.58% | correct |
| 2 | From $10.64B to $12.73B | Ending AUM LY; Ending AUM | Ending AUM LY · 2024 ($10,644,971,737.00); Ending AUM · 2024 ($12,729,572,078.86) | correct |
| 3 | Market change $2.01B (96%) – "the markets did most of the work" | Market Change | Market Change · 2024 ($2,007,087,286.60) ÷ $2,084,600,341.86 = 96.3% | correct |
| 4 | Net new money only $77.5M (4%) | Net Flows | Net Flows · 2024 ($77,513,055.26) ÷ $2,084,600,341.86 = 3.7% | correct |
| 5 | Organic growth rate 0.73% | Organic Growth Rate | Organic Growth Rate · 2024 (0.7282%) | correct |
| 6 | UHNW provided $1.58B (76%) of the growth | AUM Change | Ending AUM − Ending AUM LY · 2024\|UHNW = $1,580,576,488.73; ÷ firm change = 75.8% | correct |
| 7 | UHNW: nearly all from market change | Market Change | Market Change · 2024\|UHNW ($1,572,474,887.34) ÷ UHNW change = 99.5% | correct |
| 8 | UHNW net flows just $8.1M on an $8.07B opening book | Net Flows; Ending AUM LY | Net Flows · 2024\|UHNW ($8,101,601.39); Ending AUM LY · 2024\|UHNW ($8,067,021,937.91) | correct |
| 9 | HNW added $418M (20%), including $25M of net flows | AUM Change; Net Flows | Ending AUM − Ending AUM LY · 2024\|HNW = $418,367,003.91 (20.1%); Net Flows · 2024\|HNW ($25,227,406.26) | correct |
| 10 | Retail added only $86M; net flows ($44M) exceeded market change ($41M) | AUM Change; Net Flows; Market Change | 2024\|Retail: change $85,656,849.22; Net Flows $44,184,047.61; Market Change $41,472,801.61 | correct |
| 11 | Retail is the only tier where net flows exceeded market change | Net Flows; Market Change | UHNW $8.1M < $1,572.5M; HNW $25.2M < $393.1M; Retail $44.2M > $41.5M | correct |
| 12 | Retail brought in 57% of the firm's net new money | Net Flows | Net Flows · 2024\|Retail ÷ Net Flows · 2024 = 57.0% | correct |
| 13 | Northeast $735M, Mid-Atlantic $621M, Southeast $496M added the most dollars | AUM Change | Ending AUM − Ending AUM LY for 2024\|Northeast ($735.3M), 2024\|Mid-Atlantic ($621.0M), 2024\|Southeast ($496.0M); West $171.8M, Midwest $60.5M | correct |
| 14 | …because they started largest; each one's share of growth roughly matches its share of opening AUM | Ending AUM LY | Share of opening AUM (Ending AUM LY · 2024\|region ÷ firm) 35.7% / 29.5% / 24.1% (the three largest; West + Midwest = 10.7%) vs. share of firm growth 35.3% / 29.8% / 23.8% | correct |
| 15 | Every region grew 19.3% to 20.5% | AUM YoY % (from reconciled rows) | (Ending AUM ÷ Ending AUM LY − 1) per region: Southeast 19.31% (low) … Midwest 20.47% (high) | correct |
| 16 | Net flows under 1% of opening AUM in each region | Organic Growth Rate (from reconciled rows) | Net Flows ÷ Ending AUM LY per region: West 0.54% … Northeast 0.85% | correct |
| 17 | The story changes by tier; region tells a flatter story (interpretation) | Organic Growth Rate | Tier rows: 0.10% (UHNW) to 9.87% (Retail); region rows: 0.54% to 0.85% | correct (interpretation, supported by these rows) |
| 18 | **Limitation:** Market Change includes fees, dividends and other cash effects | Market Change (definition) | n/a: measure definition; the same caveat is on Page 1 | correct |
| 19 | **Limitation:** Dec 1 snapshots vs. flows through Dec 31 | Ending AUM; Net Flows | n/a: source data (`snapshot_date` is the 1st of each month); documented in README (Claude Code review of script 00) | correct |

## How this was written
1. **Draft:** Claude Desktop, given only the verified 2024 values above as text (no screenshot), asked for 150–200 words that answer the question and state a limitation. Claude's original draft is kept below.
2. **Audit:** I checked every number against `kpi_reconciliation.csv` and recalculated the percentages from the full-precision values (table above). All were correct, so nothing needed correcting.
3. **Edit:** I opened each paragraph with its takeaway (markets did the work, tier matters, region doesn't), swapped "in proportion to their starting AUM" for a plainer explanation, and added contrast words ("only," "just") so the UHNW-vs-Retail split stands out. No numbers changed; the audit table was updated to match the new wording (193 words).

<details>
<summary>Claude Desktop's original draft (192 words)</summary>

Wildcat Capital's AUM rose $2.08B (+19.6%) in 2024, from $10.64B to $12.73B. Market change accounted for $2.01B, or 96% of the increase. Net new money contributed $77.5M, or 4%, an organic growth rate of 0.73%.

By client tier, UHNW provided $1.58B (76%) of the growth, nearly all from market change; its net flows were $8.1M on an $8.07B opening book. HNW added $418M (20%), including $25M of net flows. Retail added $86M and is the only tier where net flows ($44M) exceeded market change ($41M); it brought in 57% of the firm's net new money.

By region, Northeast ($735M), Mid-Atlantic ($621M) and Southeast ($496M) contributed the most dollars, in proportion to their starting AUM. Every region grew between 19.3% and 20.5%, and net flows were under 1% of opening AUM in each. The mix of markets and new money differs by client tier, not by region.

Two limitations apply. Market Change is AUM change minus net flows, so it includes fees, dividends and other cash effects, not only investment performance. Balances are December 1 snapshots while flows run January 1 to December 31, so a one-month timing difference falls into Market Change.
</details>
