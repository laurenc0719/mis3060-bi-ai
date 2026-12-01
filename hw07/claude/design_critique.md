# Claude Design Critique — HW7

**Prompt (Claude Desktop, with screenshots of both pages):**
> These are two pages of a Power BI report for Wildcat Capital's managing director. Question: "Where did 2024 AUM growth come from — markets or new money — and which client segments and regions drove it?" Page 2 is a drill-through on client tier (shown for HNW, 2024). Critique both pages against the Week 11 checklist: chart choice, preattentive focus (one accent color), clutter, axes (bars from zero), sorting, color and accessibility, layout, and titles/labels. Then give the top 3 changes in priority order.

Full response: `claude/claude_critique_response.md`. I checked its numbers against `data/growth_extract.csv` before deciding.

## Suggestions and decisions
| # | Claude's suggestion | Decision | Reason |
|---|---|---|---|
| 1 | The tier and region titles are static text on a page with slicers, so they become false in other years (top priority) | **Accept** | Verified: in 2022 UHNW's market change was −$548M, HNW's −$156M and Northeast's AUM fell $341M, but the titles still said markets "drove growth" and Northeast "added the most ($735M)". I replaced both with measures (`Tier Title`, `Region Title`) that handle no prior year, years where every tier fell, and a single selected region. Tested on 2020–2024. Before/after below |
| 2 | Rewrite the region insight around growth rates, because "Northeast added the most" only reflects book size | **Adapt** | I kept the bars in dollars, because the MD asked which regions drove the growth and that is a dollar question. The new `Region Title` adds the rate range ("…but every region grew 19%–20%"), so the reader sees that region size, not performance, explains the ranking |
| 3 | Make units consistent: `$` missing on waterfall labels, cents in the Page 2 table | **Accept** | `Driver Value` is now formatted as currency, so labels read $2,007.1M. The Top 10 table shows Ending AUM in $M with 2 decimals |
| 4 | Waterfall colors break the mapping: gray means net flows on the right but Total on the left | **Adapt** | The built-in waterfall colors only by Increase/Decrease/Total (Claude said so too), so net flows can't be grey there. I changed the Total bar to dark #252423 so light grey means net flows everywhere else, and the bar subtitles now name the colors |
| 5 | The two stacked bar charts use different scales, so Northeast's $735M bar looks as long as UHNW's $1.58B | **Adapt** | A shared maximum would shrink Midwest ($60M) to a sliver. I kept separate scales and said so in the region subtitle ("scale differs from the tier chart") |
| 6 | Page 2 line chart: turn off smoothing (it invents values between 12 snapshots) and fix the subtitle that said both "month-end" and "1st-of-month" | **Accept** | The line is now linear, and the subtitle says "Balance on each monthly snapshot (dated the 1st)" |
| 7 | Data bars add color without information; remove them or set the minimum to 0 with a light tint | **Adapt** | They were already at minimum 0 (see below). The assignment requires conditional formatting on the top 10 table, so I kept them and lightened the color to #9FD0FF so the table no longer outweighs the chart |
| 8 | Rebuild Page 2 around the drill question: swap the top-10 table and alpha card for a net flows vs. market change bridge | **Reject** | The assignment specifies Page 2's content: cards including AUM-Weighted Alpha with Alpha Signal, an AUM trend, and the top 10 clients with conditional formatting. Page 2 answers "what does this segment look like", and Page 1's tier bar already shows each tier's flows vs. market split |
| 9 | Add a "Market Return 18.9%" card next to Organic Growth | **Reject** | The math is right ($2,007.1M ÷ $10,645.0M = 18.85%), but it isn't a return: Market Change also includes fees and other cash effects, which is exactly the caveat on Page 1. Calling it a return would contradict the page |

## A claim Claude got wrong
> "On page 2 the data bars are all nearly the same length ($7.8M–$8.3M, a 6% spread), so they add color without adding information. Remove them, or set the minimum to 0 with a light tint."

The data bars already started at 0. That's *why* they look the same length: with a minimum of 0, a $7.80M–$8.31M range really is a 6% difference, and the bars show it honestly. With Power BI's default minimum (lowest value), the same 6% spread looked like 0% vs. 100%. So the suggested fix was already in place, and it is the cause of what Claude described.

Two other claims didn't hold up: the "Market Return" card (#9) mislabels a plug that includes fees as a return, and the Page 2 rebuild (#8) would remove content the assignment requires.

## Before / after (accepted suggestion #1, year = 2022)
**Before:** static titles claim growth in a year when every tier fell.

![before](before.png)

**After:** the titles are measures and stay true.

![after](after.png)