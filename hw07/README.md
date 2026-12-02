# HW7: Where Did 2024 Growth Come From? A Two-Page Wildcat Dashboard
MIS3060 Business Intelligence with AI | Charlie Goldsmith

Wildcat Capital's AUM grew $2.08B in 2024, to $12,729,572,078.86, and market change made up 96% of that increase. Net new money added $77.5M, an organic growth rate of 0.73%. Retail is the one tier where net flows were a large share of growth (52%). The two-page Power BI report in `dashboard/hw07.pbix` answers the question, and a pandas script rebuilds every number on it from the clean CSVs: 44 of 44 values match, and the 2024 extract sums match all 32 tier and region rows.

This work was co-authored with Claude (Claude Desktop for drafts, prototypes and the critique; Claude Code for script review), as the assignment asks. The sections below record what Claude produced, what it flagged, and what changed.

## Structure

```
hw07/
├── README.md                      this file: how to run, Claude Code findings, extract check, filter audit
├── design_plan.md                 Part A, including section 6 (Claude-assisted formatting measure)
├── executive_summary.md           Part F: summary, audit table, limitations
├── design/
│   ├── wireframe_page1.png        Page 1 wireframe, every visual labeled with fields and question
│   ├── wireframe_page2.png        Page 2 wireframe
│   └── prototypes/                Claude's four options for the flows-vs-market split (A to D)
├── data/
│   ├── README.md                  column dictionary: balance vs flow
│   ├── growth_extract.csv         75 rows, year x client tier x region
│   └── clean/                     the 8 course CSVs (not committed; copy from "Wildcat Capital Clean/")
├── scripts/
│   ├── 00_make_extract.py         Part A5: builds data/growth_extract.csv
│   └── 01_reconcile_kpis.py       Part D: reconciles 2024 KPIs and runs the extract check
├── powerbi/
│   ├── hw07_measures.tmdl         every measure added to the ICE 12 model, plus the Growth Component table
│   └── export_values.dax          one DAX query that returns all 44 (measure, slice, value) rows
├── reports/
│   ├── powerbi_values.csv         Power BI values from export_values.dax
│   ├── kpi_reconciliation.csv     44 rows: powerbi_value, pandas_value, abs_diff, match
│   └── extract_check.csv          32 rows: extract sums vs the reconciliation (Part D3)
├── dashboard/
│   ├── hw07.pbix                  the report (21.95 MB, under GitHub's 100 MB limit)
│   ├── page1.png                  Growth Drivers, year slicer on 2024, filter pane open
│   └── page2.png                  Segment Detail after a drill-through on UHNW, drill-through well visible
└── claude/
    ├── design_critique.md         Part E log: 9 suggestions, decisions, one wrong claim
    ├── before.png                 Page 1 before the accepted changes
    └── after.png                  Page 1 after
```

## How to run

Requires Python 3.10+ and pandas 2.x (tested on pandas 3.0.5).

1. Copy the eight files from `Wildcat Capital Clean/` into `hw07/data/clean/`.
2. From the `hw07` folder:

```
python scripts/00_make_extract.py      # -> data/growth_extract.csv (75 rows)
python scripts/01_reconcile_kpis.py    # -> reports/kpi_reconciliation.csv and reports/extract_check.csv
```

A clean run of `01_reconcile_kpis.py` prints:

```
Rows reconciled: 44
Rows matching:   44 of 44
Extract check:   32 of 32 tier/region sums match
All rows match.
```

It exits with code 1 and prints the failing rows if any value or extract sum does not match.

3. To rebuild the measures in a fresh copy of `ICE12.pbix`: open **TMDL view**, paste `powerbi/hw07_measures.tmdl`, select **Apply**, then **Refresh now** on the banner so the `Growth Component` table calculates. The script uses `ref table _Measures`, so it adds or replaces only the measures it names. It replaces ICE 12's versions of `Total Fees`, `Net Flows`, `Ending AUM`, `Ending Clients`, `Avg AUM per Client`, `Ending AUM LY`, `AUM YoY %`, `Fee Yield (bps)`, `Organic Growth Rate`, `AUM-Weighted Alpha`, `Alpha Signal` and `Top 10 Client Share` with the HW6 versions that reconciled 95 of 95, and leaves ICE 12's other measures alone.
4. To refresh `reports/powerbi_values.csv`: in **DAX query view**, paste `powerbi/export_values.dax`, select **Run**, then **Copy > Entire table** and paste the grid into the CSV. The script reads the tab-separated Copy output or a comma CSV.

## Part D: what the reconciliation covers (2024)

| Slice | Measures | Rows |
|---|---|---:|
| Firm (`year=2024`), Page 1 cards | Ending AUM, Ending AUM LY, AUM YoY %, Net Flows, Market Change, Organic Growth Rate | 6 |
| Each client tier (3) | Ending AUM, Ending AUM LY, Net Flows, Market Change | 12 |
| Each advisor region (5) | Ending AUM, Ending AUM LY, Net Flows, Market Change | 20 |
| Page 2 cards for UHNW | Ending AUM, Ending Clients, Avg AUM per Client, Fee Yield (bps), AUM-Weighted Alpha, Alpha Signal | 6 |
| **Total** | | **44** |

Same columns and tolerance as Assignment 6: 0.01 for currency and counts, 0.0001 for ratios and bps, and an exact text match for `Alpha Signal`. The pandas side reads only the clean CSVs. `client_tier` comes from a many-to-one join to `dim_client`, and `region` from a many-to-one join of each fact row's own `advisor_id` to `dim_advisor`, the same active relationships the model uses.

**Result.** All 44 rows matched on the first run against the Power BI export. The largest gap is $0.0000107 on firm-level Market Change, a floating-point difference far inside the $0.01 tolerance. To prove the comparison is not blind, I changed one Power BI value (firm Market Change to 2,007,087,000.00) and deleted one row (Mid-Atlantic Ending AUM LY). The script reported 42 of 44, listed both failures and the missing row, and exited with code 1. Restoring the file brought it back to 44 of 44.

**Power BI values.** `reports/powerbi_values.csv` holds the 44 rows that `powerbi/export_values.dax` returned in DAX query view in `hw07.pbix`, in the same `measure, slice, value` format as Assignment 6.

## Part D3: extract check

The 2024 rows of `data/growth_extract.csv`, summed to each tier and each region, match the tier and region rows of `kpi_reconciliation.csv`: **32 of 32** (8 slices × 4 columns). `01_reconcile_kpis.py` runs the check and writes `reports/extract_check.csv`. Each extract sum is compared with both the Power BI value and the pandas value in the reconciliation, and a row passes only if both are within $0.01. The largest gap is $0.0000002 (HNW Ending AUM LY). This shows the extract Claude used for the prototypes carries the same numbers as the report.

## Claude Code review findings

Claude drafted both scripts, and a Claude Code review pass read each one before the commit.

### `scripts/00_make_extract.py`

| Flagged | What changed |
|---|---|
| `ending_aum` used the firm-wide last December snapshot date for every segment. `[Ending AUM]` uses `LASTNONBLANK`, which finds the last date with data *inside each segment's filter*, so a segment with no December 1 rows would get the wrong balance or a blank. | The script now finds the last snapshot date per tier × region and asserts that it falls in December for every segment. The output CSV was byte-for-byte identical before and after the change, which confirms every segment has a December 1 snapshot. |
| `net_flows` was filled with `0` where a segment had no deposits or withdrawals. The DAX measure returns BLANK in that case, so the extract would show a number Power BI does not. | Replaced the fill with an assert that stops the run if any segment has no flows. No segment does. |
| The flow sign used `np.select` over every transaction type and gave Buy, Sell, Dividend and Advisory Fee a sign of 0. It worked, but it hid which rows count. | The script filters to Deposit and Withdrawal first, then signs them, the same two types the `Net Flows` measure uses. |

### `scripts/01_reconcile_kpis.py`

| Flagged | What changed |
|---|---|
| The extract check compared the extract sums only to the **pandas** column of the reconciliation. If pandas and the extract shared a mistake (both read the same CSVs), the check would still pass. | The check now compares each extract sum with the Power BI value as well, and passes only when both match. |
| `Market Change` in pandas would return a number when `Ending AUM LY` is blank. In DAX, `BLANK() - x` returns `-x`, so the two tools could disagree in 2020. | No 2024 slice has a blank LY, so the script raises an error in that branch instead of guessing. The extract handles 2020 by leaving `market_change` blank. |

## Filter audit

No visual, page or report filter changes a number without the reader seeing it. Each filter is listed below, read from the saved report definition in `hw07.pbix`.

### Report level

| Filter | Effect |
|---|---|
| None | Filters on all pages is empty. |

### Page 1: Growth Drivers

| Item | Type | Setting | Changes a number silently? |
|---|---|---|---|
| Year slicer, `dim_date[year]` | Slicer | Single select, saved on 2024 | No. It is on the canvas and every title and subtitle names the year. |
| Risk profile slicer, `dim_client[risk_profile]` | Slicer | Saved on All | No. It is on the canvas next to the year slicer. |
| Page-level filters | Filter pane | None | n/a |
| Tier chart visual filters | Visual | Default entries Power BI adds for each field (`client_tier`, `Net Flows`, `Market Change`, `AUM Change`, `Net Flows Share of Change`), all set to "is (All)" | No. None is set. |
| Other Page 1 visuals | Visual | No visual-level filters | n/a |
| Tier chart → region chart | Edited interaction | Filter (default would highlight) | No. Clicking a tier redraws the region chart for that tier, and the region title updates (for Retail it reads "markets drove the change in 2 of 5 regions"). Clicking again clears it. |
| Region chart → tier chart | Edited interaction | Filter | No, same reason. |
| Tier chart → waterfall, region chart → waterfall | Edited interaction | Filter | No. The waterfall title restates the filtered amounts. |
| Cards and title | Interaction | Default (filter) | No. The page title and card subtitles change with the selection. |

### Page 2: Segment Detail

| Item | Type | Setting | Changes a number silently? |
|---|---|---|---|
| `dim_client[client_tier]` | Drill-through (page level) | Keep all filters **on**; cross-report off | No. The subtitle names the tier and year ("UHNW clients \| 2024"). The saved file keeps the last drill-through value (UHNW). |
| Year and risk profile | Carried from Page 1 by Keep all filters | 2024, All | No. They show in the drill-through well and the subtitle. |
| Top 10 table | Visual filter, Top N | `client_id` top 10 by `Ending AUM` | Yes for the table's **Total** row: it adds only the 10 clients ($784,005,019 for UHNW), not the whole tier. The table title says "Top 10 clients hold 8.1% of UHNW AUM," which tells the reader the total is a subset. `Title Top 10` and `Alt Top 10` remove the Top N filter (`REMOVEFILTERS ( dim_client[client_id] )`) so their share uses the whole tier. |
| Cards, line chart | Visual | No visual-level filters | n/a |

## Power BI notes

- `hw07.pbix` starts from `ICE12.pbix`. The measures came in through TMDL view (`powerbi/hw07_measures.tmdl`); the two report pages were laid out in Power BI Desktop on Apporto and saved as a Power BI project (PBIP) while I worked, then saved back to `.pbix`.
- Power BI on Apporto warns that ICE12 came from a newer Desktop version; the model opens and all tables load, the same as HW6.
- Alt text: every chart, card and the page title use dynamic alt text through **fx** (measures in display folder `6 HW7 Titles and alt text`, such as `Alt Waterfall` and `Alt Tier`). The slicers and text boxes have static alt text. The back button Power BI adds for drill-through has no alt text yet: select it, then **Format > General > Alt text**, and type "Back button: returns to Growth Drivers."
- Display folders in `_Measures`: `5 HW7 Growth drivers` (Market Change, AUM Change, Net Flows Share of Change, Growth Amount), `6 HW7 Titles and alt text`, `7 HW7 Formatting` (Alpha Color), alongside the ICE 12 and HW6 folders.
