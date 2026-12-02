# Part E: Design Critique with Claude
MIS3060 Business Intelligence with AI | Charlie Goldsmith

## Prompt

Claude received a screenshot of each page (Page 1 as it stood in `before.png`, and Page 2 after a drill-through on UHNW), plus this prompt:

> **Audience:** Wildcat Capital's managing director, about a minute to read the report.
> **Question:** Where did 2024 AUM growth come from, markets or new money, and which client tiers and advisor regions drove it?
> Critique both pages against the Week 11 checklist: one clear message per page, insight titles, the right chart for each question, sorting, bars from zero, one accent color, accessible color, clutter and labels, and whether every visual is fully readable. List every issue you see, then give me the top three changes in priority order.

## Claude's top three changes

1. **Fix the clipped KPI values.** All four Page 1 card values are cut off at the bottom ("$12.73bn" shows only its top half). The cards are the first thing the reader looks at.
2. **Show all five regions.** The region chart shows four bars and a scrollbar; Midwest is hidden. A reader who doesn't scroll misses a region, and a scrollbar on a one-page summary reads as unfinished.
3. **Make the accent color mean one thing.** Dark blue marks Net flows in both bar charts, but in the waterfall it marks the Total bar, and the waterfall's Net flows bar is gray. The reader has to relearn the color between charts.

## Suggestions and decisions

| # | Claude's suggestion | Decision | Reason |
|---|---|---|---|
| 1 | Fix the clipped values on the four KPI cards. | **Accept** | Card value font went from 24 to 20 pt and card height from 94 to 98 px. All four values now show in full (`after.png`). |
| 2 | Make the region chart tall enough for all five regions. | **Accept** | Region chart height went from 205 to 238 px and its legend came off; the tier chart's legend now serves both charts, since they sit one above the other and use the same two colors. Midwest shows without a scrollbar. |
| 3 | Use dark blue only for Net flows; recolor the waterfall so Net flows is blue. | **Adapt** | A Power BI waterfall colors bars by sentiment (increase, decrease, total), not by category, so the Net flows bar can't be blue without the Market change bar also turning blue. I moved the waterfall's Total from blue to dark gray, so blue on Page 1 now only means Net flows in the two bar charts. The waterfall stays all-neutral and its title names both amounts. |
| 4 | The bottom caveat text box cuts off its last line. | **Accept** | I cut the caveat to two lines and kept the definition, the "not pure market return" warning and the drill-through hint. |
| 5 | Re-sort the tier chart by net-flows share so Retail sits on top, since Retail is the story. | **Reject** | The question is which tiers drove growth, and dollars answer that: UHNW is $1.58B of the $2.08B change. Sorting by share would put the smallest tier first. The chart's dynamic title and the tooltip already carry the Retail story ("Retail leans most on new money: net flows were 52% of its AUM change"). |
| 6 | Add a 2021 to 2024 trend of flows vs market to Page 1 for context. | **Reject** | The page answers a 2024 question and the year slicer drives every visual. A multi-year trend would need an edited interaction that ignores the slicer, which makes the page harder to read. I compared this layout in the prototypes (option D) and chose against it. |
| 7 | The waterfall's "Market change" and "Total" data labels overlap at the top. | **Adapt** | The labels collide because the two bars are nearly the same height ($2,007M and $2,085M). I left the labels on and put both numbers in the waterfall's title, so the reader gets them even where the labels overlap. |
| 8 | Page 2: the Alpha signal card's "In line" sits lower than the other card values and is clipped. | **Accept** | I set that card's value to 16 pt; `dashboard/page2.png` shows it in full. |
| 9 | Page 2: the subtitle card sits under the auto-added back button. | **Accept** | I moved the subtitle card right (x = 120) so the back button has its own space. |

## One claim Claude got wrong

The wrong claim sits on Page 2 itself, in a title Claude wrote. `Title Segment Trend` was Claude's draft for the line chart title. With no drill-through and no year filter, it reads **"All tiers AUM grew 19.6% in all years, month-end balances."** That sentence is false. The 19.6% is `AUM YoY %` at the latest date in the data, December 2023 to December 2024 ($12,729,572,078.86 vs $10,644,971,737.00 in `reports/kpi_reconciliation.csv`). From December 2020 to December 2024, AUM grew 56.6% ($8,130,190,789.37 to $12,729,572,078.86). The measure pastes "in all years" in front of a one-year number.

After a drill-through the same title reads "UHNW AUM grew 19.6% in 2024, month-end balances," which is correct: $9,647,598,426.64 vs $8,067,021,937.91 is 19.59%, the `client_tier=UHNW` rows of the reconciliation. Page 2 is a drill-through page and the year slicer is single-select, so a reader who arrives the intended way always has one year and one tier set. I left the measure as is and noted the limit here.

## Before and after

The change shown is suggestions 1 to 4: card values, the region chart, the waterfall accent and the caveat.

**Before**

![Before](before.png)

**After**

![After](after.png)
