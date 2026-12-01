Ok twin, this is a solid build (ﾉ◕ヮ◕)ﾉ*:・ﾟ✧ The page title, filter-state subtitle, dynamic waterfall title, market-change footnote and back button are all things the checklist asks for. I checked the numbers against your extract and they reconcile: tiers sum to $2,084.7M, regions to $2,084.6M, HNW ending AUM is $2.55B, and the 0.73% organic rate is right.

The biggest problem is one you'd never see in this screenshot: two titles that turn false as soon as someone changes a slicer (⊙_⊙;)

## Critique against the Week 11 checklist

**1. Titles and labels**
- ✅ The waterfall title comes from a measure and updates with the slicer.
- ❌ **The tier and region chart titles are static text on a page with slicers.** Switch the year slicer to 2022 and they say "Markets drove UHNW and HNW growth" and "Northeast added the most ($735M)". In 2022 there was no growth: market change was −$548M for UHNW and −$156M for HNW, and Northeast's AUM *fell*. If you pick Region = Midwest, "Every region grew…" sits above a single bar. This is the ICE 12 Task 5 question ("does any combination make the page say something untrue?"), and right now the answer is yes.
- ❌ **"Northeast added the most" ranks regions by how big their book is, not by performance.** Every region grew 19–21% (Midwest was actually highest at 20.5%). Northeast "wins" only because it has the most AUM.
- ❌ **Units don't match.** Cards show `$12.73bn`, waterfall labels show `2007.1M` with no `$`, the bar-chart subtitles say "$M" while their axes read `$0.5bn`, and the page 2 table shows `$8,312,869.10`, cents included, on a managing director's dashboard (╥﹏╥)
- Page 2's line chart has a descriptive title ("HNW AUM by month, 2024") where it should have an insight. Its subtitle also contradicts itself: "Month-end balance (1st-of-month snapshot)" can't be both.

**2. Chart choice**
- ✅ Page 1 works: a waterfall for the split, then stacked bars by tier and by region.
- ❌ **Page 2 doesn't answer the question you drilled in with.** The drill is on "where did HNW's growth come from?", but the page has no net flows or market change at all. It shows fee yield, alpha and the top 10 clients. Those are good facts, but they answer a different question.
- The region chart shows dollars, so it can only ever say "the big regions are big". A **% of opening AUM** version (Option 3 from earlier) actually shows region doesn't matter, and that's the real finding.

**3. Preattentive focus (one accent color)**
- ✅ Page 1's bar charts get it right: market change is blue, net flows are gray.
- ❌ **The waterfall breaks that mapping.** Net flows is blue (it's an "Increase" bar) and the *Total* is gray. Across the page, gray means net flows on the right but total on the left. The built-in waterfall colors only by sentiment (Increase/Decrease/Total), so you can't recolor net flows by itself. Make the Total bar clearly darker or a different neutral, and label it "Total growth".
- ❌ **Page 2 is blue everywhere:** the header icon, the line, and full-saturation data bars. The heaviest element on the page is the top-10 client table, which is the least important thing for this question, so that's where the eye goes first.

**4. Clutter**
- Each bar on page 1 carries three labels: inside the segment, inside the tiny gray segment (unlabeled), and a total. Drop the inside market labels and keep just the total plus a flows label.
- The KPI cards are about 40% empty space at the bottom on both pages. Shrink them and give the room to the charts.
- On page 2 the data bars are all nearly the same length ($7.8M–$8.3M, a 6% spread), so they add color without adding information. Remove them, or set the minimum to 0 with a light tint.
- Drop Client ID. Display currency as $8.31M.

**5. Axes**
- ✅ All bars start at zero, and the waterfall bridges correctly.
- ⚠️ The two stacked bar charts sit side by side but use **different scales** ($1.5B vs $0.8B). Northeast's $735M bar looks as long as UHNW's $1.58B bar. Use a shared max, or say the scales differ in the subtitles.
- ⚠️ Page 2's line starts at $2,100M. That's allowed for a line chart, but a +19.6% year looks like a 5× rocket. Label the start and end values so the slope reads honestly. Also **turn off the smoothed line**: these are 12 monthly snapshots, and a spline invents values between them.

**6. Sorting**
- ✅ Tiers, regions and the client table are all sorted descending, and the waterfall steps are in logical order. Nothing to fix here (≧◡≦)

**7. Color and accessibility**
- The blue/gray pair is colorblind-safe ✅
- ❌ The small white labels on blue (`$1,572.5M`) are about 3:1 contrast and look below the 9pt minimum from the Week 12 slides. The same goes for page 2's line-chart axis labels.
- ❌ **Page 1 never shows the Retail claim visually.** The title says "about half of Retail's was new money", but Retail's $44M flows segment is an unlabeled gray sliver. Right now the reader just has to trust the title.
- Check that alt text is set on every visual. I can't see it from a screenshot, and static alt text goes stale with the slicer the same way the static titles do.

**8. Layout**
- ✅ Page 1 follows a Z-pattern: cards, then the headline waterfall on the left, then the breakdowns on the right. Slicers are top-right and the filter state is stated.
- ⚠️ The waterfall takes half the canvas for three bars, while the tier chart, which holds the most interesting exception (Retail), gets squeezed.
- ⚠️ The cards repeat the waterfall's numbers ($77.51M and $2.01B appear twice) without adding context. Only Ending AUM has a comparison. Pairing **Organic Growth 0.73% with a Market Return of 18.9%** card would answer the question on its own.
- On page 2, Fee Yield 61.39 bps means little without **vs firm 45.53 bps**, and "Alpha Signal: In line" doesn't say in line with what. The back button is just an icon; give it a label like "← Back to Growth Drivers".

## Top 3 changes, in priority order

1. **Make every title stay true under any slicer.** Turn the tier and region titles into measures built the same way as `Growth Title` (with year, positive-only shares, and a fallback sentence). Then rewrite the region insight around rates: "All regions grew 19–21%; region didn't drive the difference, client tier did." A false headline in front of an MD is the one mistake that costs you their trust in every other number. Test it by clicking through 2020, 2022, and one region.
2. **Rebuild page 2 around the drill question.** Swap the top-10 table and the alpha card for an HNW net flows vs market change bridge and a region split as % of opening AUM. Keep the line chart, but unsmooth it, give it an insight title, and fix the subtitle. Add "vs firm" context to the fee yield card. Move the top-10 clients to a tooltip or a third page if you want to keep them.
3. **Make page 1's evidence match its claims, with one consistent encoding.** Use one unit system ($M, or $B with 2 decimals, everywhere, with `$`). Label the net flows segments so Retail's 52% from new money is visible. Use the same scale on both bar charts. Make sure gray means one thing on the whole page, then cut the duplicate labels and shrink the empty card space.

Fix #1 and this goes from a solid homework submission to something you could put in front of a real MD, twin, you're almost there (ง •̀_•́)ง