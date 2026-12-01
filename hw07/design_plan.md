# HW7 Design Plan — Where Did 2024 Growth Come From?

## 1. Audience and question
- **Audience:** Wildcat Capital's managing director, who reads the page between meetings and needs the answer before the details.
- **Question:** Where did 2024 AUM growth come from (markets or net new money), and which client tiers and regions drove it?
- **10-second takeaway:** AUM grew $2.08B (+19.6%) in 2024 and about 96% of it came from markets, not new money; UHNW accounts for most of the dollars, and Retail is the only tier where new money was about half of its growth.

## 2. Wireframes
![Page 1](design/wireframe_page1.png)
![Page 2](design/wireframe_page2.png)

**Page 1: Growth Drivers**
| # | Visual | Fields / measures | Question it answers |
|---|---|---|---|
| 1 | Page title + subtitle | text; [Card Subtitle] | What am I looking at, for what period? |
| 2 | Year slicer (dropdown, single select) | dim_date[year] | Which year? (saved on 2024) |
| 3 | Region slicer (dropdown, multi-select) | dim_advisor[region] | Which region(s)? |
| 4 | KPI cards | [Ending AUM] (ref. label [AUM YoY %]), [Net Flows], [Market Change], [Organic Growth Rate] | How big is the book, and how much grew from money in vs. markets? |
| 5 | Waterfall | Category: 'Growth Driver'[Driver]; Y: [Driver Value]; title fx [Growth Title] | How much of the AUM change was net flows vs. market change? |
| 6 | Market Change caveat (text box) | static text | What does "market change" include? |
| 7 | Stacked bar by tier | Y: dim_client[client_tier]; X: [Net Flows], [Market Change]; tooltips: [AUM YoY %], [Organic Growth Rate] | Which tiers drove growth, and from which source? |
| 8 | Stacked bar by region | Y: dim_advisor[region]; X: [Net Flows], [Market Change]; same tooltips | Which regions drove growth, and from which source? |

**Page 2: Segment Detail (drill-through on client tier)**
| # | Visual | Fields / measures | Question it answers |
|---|---|---|---|
| 1 | Title + dynamic subtitle | [Segment Subtitle] | Which segment and year am I in? |
| 2 | KPI cards | [Ending AUM], [Ending Clients], [Avg AUM per Client], [Fee Yield (bps)], [AUM-Weighted Alpha] (ref. label [Alpha Signal]) | How big, how profitable, and how well-performing is this segment? |
| 3 | Line chart | X: dim_date[date]; Y: [Ending AUM]; title fx [Trend Title] | How did the segment's AUM move during the year? |
| 4 | Table, Top N = 10 | dim_client[client_id], first_name, last_name, [Ending AUM] (data bars), [AUM-Weighted Alpha] | Who are the biggest relationships in this segment? |
| 5 | Back button | auto-added by drill-through | Return to Page 1 |

## 3. Visual choices (Week 11 reasoning)
| Visual | Data types | # measures | Analysis type | Why this visual |
|---|---|---|---|---|
| KPI cards | single quantitative values | 4 (+1 comparison) | status / magnitude | One number each, with the YoY comparison and the period in the subtitle; no gauge, since Wildcat has no AUM target |
| Waterfall | 1 categorical (driver) × 1 quantitative | 1 ([Driver Value]) | composition of a change | Shows two parts adding up to a total change, and stays correct when market change is negative (e.g., 2022) |
| Stacked bar by tier | categorical (3 tiers) × 2 quantitative | 2 | comparison + composition | Horizontal bars from zero, sorted by market change; the total length is each tier's growth and the segments show its source |
| Stacked bar by region | categorical (5 regions) × 2 quantitative | 2 | comparison + composition | Same design as the tier chart so the reader learns it once; horizontal so region names read easily |
| Line chart (Page 2) | date × 1 quantitative | 1 | trend | Time on the x-axis; Ending AUM is a balance, so the semi-additive measure shows each month's month-end value |
| Top-10 table (Page 2) | client identifiers × quantitative | 2 | ranking / lookup | Exact values for named clients; data bars add a length cue |
| Slicers | categorical dimension columns | 0 | filtering | Visible filters on dimension columns, never fact columns |

**Color:** one accent. Market change = blue #118DFF (the story), net flows = grey #C8C8C8; waterfall increase = blue, decrease = orange #E66C37, total = dark grey. The blue/orange pair is color-blind safe, and every bar also has a data label so color is never the only cue.

## 4. Interaction plan
- **Slicers:** dim_date[year] (dropdown, single select, saved on 2024) and dim_advisor[region] (dropdown, multi-select, saved with nothing selected = all). Both filter every visual on Page 1.
- **Edited interactions:**
  - Tier bar → region bar: **Filter** (instead of the default highlight, so the region split recomputes for the clicked tier); → waterfall: Filter; → KPI cards: **None**
  - Region bar → tier bar: **Filter**; → waterfall: Filter; → KPI cards: **None**
  - Waterfall → all visuals: **None** (its categories come from a disconnected helper table)
  - Why cards = None: the cards always show the firm total for the slicer selection, and their subtitle says so.
- **Drill-through:** right-click a tier in the tier bar → Drill through → Segment Detail (dim_client[client_tier], Keep all filters **on**, so year and region carry over). Back button at top left.
- **Tooltip:** [AUM YoY %] and [Organic Growth Rate] added to the Tooltips well of both bar charts.

## 5. Prototypes with Claude
Extract: `scripts/00_make_extract.py` → `data/growth_extract.csv` (75 rows) · column types in `data/README.md`. Claude Desktop rendered four options from the extract:

| Option | Power BI visual | Strengths (Week 11) | Weaknesses |
|---|---|---|---|
| 1 Waterfall | Waterfall (helper table for the two steps) | One categorical × one measure; reads as "part + part = change"; handles a negative market year (2022) | Firm level only; no segments |
| 2 Stacked bar by tier ($) | Stacked bar, two measures in X | Categorical × 2 measures; shows both who drove the dollars and the source; bars from zero | UHNW's size makes Retail's split hard to see (label it) |
| 3 Stacked bar by region (% of opening AUM) | Stacked bar, two ratio measures | Normalizes for region size, so regions compare fairly | Loses the dollar answer the MD asked for; "% of opening AUM" needs explaining |
| 4 Scatter of 15 tier × region segments | Scatter (size = Ending AUM) | Two measures × two dimensions at once; Retail clearly separates | Takes ~20 seconds, not 10; overlapping labels; bubble size is hard to read precisely |

![Option 1](design/prototypes/opt1_waterfall.png)
![Option 2](design/prototypes/opt2_stacked_tier.png)
![Option 3](design/prototypes/opt3_stacked_region_pct.png)
![Option 4](design/prototypes/opt4_scatter_segments.png)

**Choice:** Option 1 (waterfall) for the firm-level split, plus Option 2's design for **both** tier and region, in dollars. The waterfall answers "markets or new money?" in one glance. Stacked bars in dollars answer "who drove it" with the same encoding on both charts, so the reader learns it once. Growth *rates* (Option 3's idea) go in the bar tooltips ([AUM YoY %], [Organic Growth Rate]) instead of a separate chart. I didn't build the scatter: it's the best exploratory view, but too slow for a 10-second read.

**What Claude got wrong:**
- It concluded "region doesn't explain anything; the client mix does." But every tier also grew about the same amount (Retail 19.1%, HNW 19.6%, UHNW 19.6% YoY). Client mix explains the *source* of growth (Retail 9.87% organic vs. UHNW 0.10%), not its size.
- It named a measure "Market Return %" even though it said itself that market change is a plug that includes fees and other cash effects, so it isn't a return. On my page it's labeled "Market Change" with the caveat.
- Smaller issues: HNW was labeled "18–19% market" (Mid-Atlantic is 17.5%); Retail "9–11%
## 6. Claude-assisted formatting measure: Growth Title (waterfall title, fx)

**Prompt to Claude Desktop:**
> Write a DAX measure "Growth Title" for a Power BI waterfall's title (fx). Model: measures [Ending AUM], [Ending AUM LY], [AUM Change] = Ending AUM − Ending AUM LY (blank if no LY), [Net Flows], [Market Change]; year slicer on dim_date[year]. Return "Markets drove X% of <year> AUM growth; net new money Y%" when the change, net flows and market change are all positive. Otherwise return a sentence that stays true: AUM rose/fell $X.XXB in <year>, with market change and net flows in $. Handle: no year or several years selected, a year with no prior year (2020), and a negative market year (2022).

**Claude's draft:**
```DAX
Growth Title =
VAR _yr      = SELECTEDVALUE ( dim_date[year] )
VAR _end     = [Ending AUM]
VAR _chg     = [AUM Change]
VAR _flows   = [Net Flows]
VAR _mkt     = [Market Change]

-- $ formatter pieces: billions at or above $1B, millions below (keeps $78M from showing as $0.08B)
VAR _mktTxt =
    IF ( ABS ( _mkt ) >= 1e9,
        FORMAT ( _mkt / 1e9, "+$#,0.00;-$#,0.00" ) & "B",
        FORMAT ( _mkt / 1e6, "+$#,0;-$#,0" ) & "M" )
VAR _flowTxt =
    IF ( ABS ( _flows ) >= 1e9,
        FORMAT ( _flows / 1e9, "+$#,0.00;-$#,0.00" ) & "B",
        FORMAT ( _flows / 1e6, "+$#,0;-$#,0" ) & "M" )
VAR _chgTxt  = FORMAT ( ABS ( _chg ) / 1e9, "$#,0.00" ) & "B"

-- shares: round market, derive flows as the remainder so the two always add to 100%
VAR _mktPct  = ROUND ( DIVIDE ( _mkt, _chg ) * 100, 0 )
VAR _flowPct = 100 - _mktPct
VAR _mktPctTxt  = IF ( _mktPct >= 100, ">99%", _mktPct & "%" )
VAR _flowPctTxt = IF ( _flowPct <= 0, "<1%", _flowPct & "%" )

RETURN
SWITCH (
    TRUE (),
    -- no year or several years selected
    NOT HASONEVALUE ( dim_date[year] ),
        "Select a single year to see where AUM growth came from",
    -- year in dim_date with no AUM data (e.g. 2025)
    ISBLANK ( _end ),
        "No AUM data for " & _yr,
    -- first year: no prior-year balance, so no change to split (2020)
    ISBLANK ( _chg ),
        "AUM ended " & _yr & " at " & FORMAT ( _end / 1e9, "$#,0.00" ) & "B; no " & ( _yr - 1 )
            & " balance to measure growth against",
    -- clean case: everything positive, so the shares are meaningful
    _chg > 0 && _flows > 0 && _mkt > 0,
        "Markets drove " & _mktPctTxt & " of " & _yr & " AUM growth; net new money "
            & _flowPctTxt,
    -- flat year
    _chg = 0,
        "AUM was flat in " & _yr & ": market change " & _mktTxt & ", net flows " & _flowTxt,
    -- everything else (2022, negative flows, etc.): state dollars, not shares
    "AUM " & IF ( _chg > 0, "rose ", "fell " ) & _chgTxt & " in " & _yr
        & ": market change " & _mktTxt & ", net flows " & _flowTxt
)
```

**Final DAX** (one line changed, marked):
```DAX
Growth Title =
VAR _yr      = SELECTEDVALUE ( dim_date[year] )
VAR _end     = [Ending AUM]
VAR _chg     = [AUM Change]
VAR _flows   = [Net Flows]
VAR _mkt     = [Market Change]
VAR _mktTxt =
    IF ( ABS ( _mkt ) >= 1e9,
        FORMAT ( _mkt / 1e9, "+$#,0.00;-$#,0.00" ) & "B",
        FORMAT ( _mkt / 1e6, "+$#,0;-$#,0" ) & "M" )
VAR _flowTxt =
    IF ( ABS ( _flows ) >= 1e9,
        FORMAT ( _flows / 1e9, "+$#,0.00;-$#,0.00" ) & "B",
        FORMAT ( _flows / 1e6, "+$#,0;-$#,0" ) & "M" )
VAR _chgTxt  = FORMAT ( ABS ( _chg ) / 1e9, "$#,0.00" ) & "B"
VAR _mktPct  = ROUND ( DIVIDE ( _mkt, _chg ) * 100, 0 )
VAR _flowPct = 100 - _mktPct
VAR _mktPctTxt  = IF ( _mktPct >= 100, ">99%", _mktPct & "%" )
VAR _flowPctTxt = IF ( _flowPct <= 0, "<1%", _flowPct & "%" )
RETURN
SWITCH (
    TRUE (),
    ISBLANK ( _yr ),                                   -- CHANGED (was NOT HASONEVALUE ( dim_date[year] ))
        "Select a single year to see where AUM growth came from",
    ISBLANK ( _end ),
        "No AUM data for " & _yr,
    ISBLANK ( _chg ),
        "AUM ended " & _yr & " at " & FORMAT ( _end / 1e9, "$#,0.00" ) & "B; no " & ( _yr - 1 )
            & " balance to measure growth against",
    _chg > 0 && _flows > 0 && _mkt > 0,
        "Markets drove " & _mktPctTxt & " of " & _yr & " AUM growth; net new money "
            & _flowPctTxt,
    _chg = 0,
        "AUM was flat in " & _yr & ": market change " & _mktTxt & ", net flows " & _flowTxt,
    "AUM " & IF ( _chg > 0, "rose ", "fell " ) & _chgTxt & " in " & _yr
        & ": market change " & _mktTxt & ", net flows " & _flowTxt
)
```

**What I changed and why:**
- **Changed the first check from `NOT HASONEVALUE ( dim_date[year] )` to `ISBLANK ( _yr )`.** When I cleared the year slicer, the draft showed "No AUM data for " with no year after it. `dim_date[year]` has a (Blank) member, probably because `dim_client[client_since]` (inactive relationship) contains pre-2020 dates that aren't in `dim_date`. When that blank year was the only value in context, `HASONEVALUE` returned TRUE, so the measure fell through to the `ISBLANK ( _end )` branch and printed an empty year. `SELECTEDVALUE` returns blank both for several years and for the blank year, so `ISBLANK ( _yr )` catches both. I also removed (Blank) from the year slicer with a visual-level filter (listed in the filter audit).
- **Kept the rest of Claude's logic.** I compared it with a simpler version I'd planned to use, which formatted every amount in billions and rounded each share separately. I kept Claude's because:
  - It switches between $B and $M, so 2022 reads "−$778M" instead of "−$0.78B".
  - It calculates the flows share as 100 − the market share, so the two always add to 100%. Rounding each share separately could show 97% + 4%.
  - Its 2020 title gives the ending balance instead of only saying there's no prior year.
- **Moved the measure's home table** from `Growth Driver` (where Power BI created it, because that table was selected) to `_Measures`, so all measures live in one place.
- **Dependency I confirmed:** the draft relies on `[AUM Change]` returning BLANK when there's no prior year (Claude flagged this itself). My `AUM Change` uses `IF ( NOT ISBLANK ( [Ending AUM LY] ), … )`, so the 2020 branch works.

**Tested in Power BI (year slicer):**
| Selection | Title shown | Verified against |
|---|---|---|
| 2024 | Markets drove 96% of 2024 AUM growth; net new money 4% | Market Change $2,007.1M ÷ AUM change $2,084.6M = 96.3% |
| 2023 | Markets drove 94% of 2023 AUM growth; net new money 6% | Net flows $77.5M ÷ $1,336.8M = 5.8% |
| 2022 | AUM fell $0.70B in 2022: market change -$778M, net flows +$76M | Extract: −$777.7M market, $75.6M flows |
| 2021 | Markets drove 97% of 2021 AUM growth; net new money 3% | $50.4M ÷ $1,880.1M = 2.7% |
| 2020 | AUM ended 2020 at $8.13B; no 2019 balance to measure growth against | No prior year in the data |
| cleared | Select a single year to see where AUM growth came from | `ISBLANK ( _yr )` branch (the draft showed "No AUM data for " here) |

**Caveat kept in mind:** "Markets drove" includes fees and other cash effects, because Market Change is AUM change minus net flows. The Market Change caveat sits directly under the waterfall on Page 1.