# HW7 Design Plan: Where Did 2024 Growth Come From?
MIS3060 Business Intelligence with AI | Charlie Goldsmith

## 1. Audience and question

**Audience:** the Wildcat Capital managing director, who reads the report before a growth review and has about a minute for it.

**Question:** where did 2024 AUM growth come from, markets or new money, and which client tiers and advisor regions drove it?

**The 10-second conclusion:** markets drove 96% of the $2.08B AUM increase in 2024, and net new money added the other 4% ($77.5M). Retail is the exception, with net flows making up 52% of its AUM change.

## 2. Wireframes

The wireframes are in `design/wireframe_page1.png` and `design/wireframe_page2.png`. Each box names the visual, its fields and measures, and the question it answers.

![Page 1 wireframe](design/wireframe_page1.png)

![Page 2 wireframe](design/wireframe_page2.png)

| Page | Visual | Fields and measures | Question it answers |
|---|---|---|---|
| 1 | Insight title (card) | `Title Page 1` | What drove AUM growth this year, in one line? |
| 1 | Slicers | `dim_date[year]` (single select, saved on 2024), `dim_client[risk_profile]` | Which year and which risk profiles? |
| 1 | 4 KPI cards | `Ending AUM` (subtitle `AUM YoY %` vs `Ending AUM LY`), `Net Flows`, `Market Change`, `Organic Growth Rate` | How big is the firm, and how much of the change was new money? |
| 1 | Waterfall | `'Growth Component'[Component]`, `Growth Amount` | Did growth come from markets or new money? |
| 1 | Stacked bar by tier | `dim_client[client_tier]`, `Net Flows`, `Market Change` | Which tiers drove growth, and how? |
| 1 | Stacked bar by region | `dim_advisor[region]`, `Net Flows`, `Market Change` | Which regions drove growth? |
| 1 | Caveat (text box) | static | What does Market Change include? |
| 2 | Subtitle (card) | `Subtitle Segment` (SELECTEDVALUE on tier and year) | Which segment and year am I looking at? |
| 2 | 6 cards | `Ending AUM`, `Ending Clients`, `Avg AUM per Client`, `Fee Yield (bps)`, `AUM-Weighted Alpha`, `Alpha Signal` | How big and how profitable is the segment, and is it beating its benchmarks? |
| 2 | Line chart | `dim_date[date]`, `Ending AUM` | How did segment AUM move through the year? |
| 2 | Table | `client_id`, `last_name`, `risk_profile`, `Ending AUM`, `AUM YoY %`, `AUM-Weighted Alpha` (Top N = 10 by `Ending AUM`) | Who are the largest clients in the segment? |

## 3. Visual choices (Week 11 reasoning)

| Visual | Data types | Measures | Analysis type | Why this visual |
|---|---|---|---|---|
| KPI cards | none (single value) | 1 each | Single number | The reader needs four headline numbers before any chart. A card shows one number with no axis to decode. |
| Waterfall | 1 categorical (component) | 1 | Part-to-whole that adds to a change | The waterfall shows two parts building to the total change, which is the exact shape of "markets or new money." The $78M flows bar next to the $2.0B market bar makes the 4% vs 96% split visible without a label. |
| Stacked bar (tier) | 1 categorical, 3 members | 2 | Comparison across categories plus composition | Horizontal bars fit long labels, start at zero, and sort by total change. Stacking shows each tier's size and its flows vs market split in one bar. |
| Stacked bar (region) | 1 categorical, 5 members | 2 | Same as tier | Same reasoning; a separate chart keeps tier and region from mixing on one axis. |
| Line chart | 1 temporal (date) | 1 | Trend | Month-end balances over time are a trend, and a line is the standard encoding for a continuous time axis. |
| Table | 3 categorical, 3 numeric | 3 | Lookup and ranking | The reader wants names and exact values for 10 clients. A table gives lookup; Top N plus a sort gives the ranking. |

Principles applied: bars start at zero, bars sort by total AUM change, one accent color (dark blue `#1F5F99` for net flows, the money the firm controls) against gray for market change, insight titles instead of field-list titles, and a gray/blue pair that differs in lightness so it still reads in grayscale and for red-green color blindness.

## 4. Interaction plan

- **Slicers:** `dim_date[year]` (dropdown, single select, saved with 2024 selected) and `dim_client[risk_profile]` (dropdown, multi-select, saved on All). Both filter every visual on Page 1 and carry to Page 2 through the drill-through.
- **Edited interactions:** the tier chart and the region chart filter each other and filter the waterfall instead of highlighting them. Highlighting a stacked bar with a small flows segment leaves a sliver that is hard to read; filtering redraws the bars for the selected tier or region. The cards keep the default (filter).
- **Drill-through:** right-click a tier bar on Page 1, choose Drill through > Segment Detail. The drill-through field is `dim_client[client_tier]` with **Keep all filters** on, so the year and risk-profile slicers carry over. The back button returns to Page 1.
- **Tooltip:** the stacked bars add `AUM Change` and `Net Flows Share of Change` to the default tooltip, so hovering a bar gives the total and the flows share without another visual.

## 5. Prototype with Claude

### Extract

`scripts/00_make_extract.py` builds `data/growth_extract.csv` (75 rows: 5 years × 3 tiers × 5 regions) from the clean CSVs with pandas. `data/README.md` labels `ending_aum` and `ending_aum_ly` as balances and `net_flows` and `market_change` as flows. Claude Code's review of the script and the changes it led to are in `README.md`.

### Options Claude proposed

The CSV and its README went to Claude with a request for at least three visual options for the flows-vs-market split, each available in Power BI Desktop. Claude returned four. The images are in `design/prototypes/`.

| Option | Image | Power BI visual | Week 11 read | Verdict |
|---|---|---|---|---|
| A. Waterfall | `option_a_waterfall.png` | Waterfall chart | Part-to-whole for a change; one categorical field, one measure | **Build for the firm-level split.** |
| B. Stacked bars by tier and region | `option_b_stacked_bars.png` | Stacked bar chart | Comparison plus composition; one categorical field, two measures | **Build for the tier and region split.** |
| C. 100% stacked bars | `option_c_100pct_stacked.png` | 100% stacked bar chart | Composition only; hides size | Reject. It makes Retail's 52% flows share obvious, but it also makes a $86M tier look as large as a $1.58B tier. It also breaks in a year like 2022, when market change is negative and the shares fall outside 0 to 100%. |
| D. Clustered columns by year | `option_d_clustered_by_year.png` | Clustered column chart | Trend comparison across years | Reject for Page 1. The question is about 2024; this answers a different question (how the split changes over time) and fights the year slicer. |

I chose A plus B. This is because the question has two parts: the firm-level split (A answers it with one glance) and the tier and region split (B keeps both size and composition). The Retail story from option C survives in B through the tooltip (`Net Flows Share of Change`) and the tier chart's dynamic title.

### What Claude got wrong

- **It treated the blank 2020 market change as zero.** When Claude summarized the extract by year, its pandas `groupby("year").sum()` reported 2020 market change as $0. The 2020 rows are blank because there is no December 2019 balance, and `sum()` skips blanks, so "unknown" turned into "zero." Option D starts at 2021 for this reason, and `data/README.md` says a 2020 total is unknown.
- **It called market change "from markets" without the caveat.** The draft waterfall title said "$2.01B from markets." Market Change also absorbs fees and other cash effects; in 2024, $62.2M of advisory-fee transactions came out of client accounts and sit inside that number. I kept the short title but put the caveat in a text box on the same page.
- **Adding balances across years.** Claude's options did not make this mistake, but the extract invites it: summing all 75 `ending_aum` values gives $50.8B, five December snapshots of the same money. `data/README.md` marks `ending_aum` and `ending_aum_ly` as balances that only add within one year.

## 6. Claude-assisted formatting measure

I built the formatting measures with Claude: dynamic insight titles for every chart (`Title Page 1`, `Title Waterfall`, `Title Tier`, `Title Region`, `Title Segment Trend`, `Title Top 10`) and a Field value color measure (`Alpha Color`) that colors the alpha column in the Page 2 table and the two alpha cards. Testing the drafts on the built pages turned up two real problems, both documented below.

### Claude's drafts

```DAX
Title Top 10 =
"Top 10 clients hold " & FORMAT ( [Top 10 Client Share], "0.0%" ) & " of "
    & SELECTEDVALUE ( dim_client[client_tier], "firm" ) & " AUM"

Title Region =
VAR Regions =
    ADDCOLUMNS ( VALUES ( dim_advisor[region] ), "@Change", [AUM Change] )
VAR TopRegion = TOPN ( 1, Regions, [@Change], DESC )
RETURN
    MAXX ( TopRegion, dim_advisor[region] ) & " added the most AUM ("
        & FORMAT ( MAXX ( TopRegion, [@Change] ), "$#,0,,M" ) & "); markets drove the change in every region"
```

### Final DAX

```DAX
Title Top 10 =
CALCULATE (
    "Top 10 clients hold " & FORMAT ( [Top 10 Client Share], "0.0%" ) & " of "
        & SELECTEDVALUE ( dim_client[client_tier], "firm" ) & " AUM",
    REMOVEFILTERS ( dim_client[client_id] )
)

Title Region =
VAR Regions =
    ADDCOLUMNS (
        VALUES ( dim_advisor[region] ),
        "@Change", [AUM Change],
        "@MktShare", DIVIDE ( [Market Change], [AUM Change] )
    )
VAR TopRegion = TOPN ( 1, Regions, [@Change], DESC )
VAR MarketLed = COUNTROWS ( FILTER ( Regions, [@MktShare] >= 0.5 ) )
RETURN
    MAXX ( TopRegion, dim_advisor[region] ) & " added the most AUM ("
        & FORMAT ( MAXX ( TopRegion, [@Change] ) / 1E6, "$#,0" ) & "M); markets drove the change in "
        & IF ( MarketLed = COUNTROWS ( Regions ), "every region", MarketLed & " of " & COUNTROWS ( Regions ) & " regions" )
```

### What I changed and why

| Change | Reason |
|---|---|
| Wrapped `Title Top 10` in `CALCULATE ( ..., REMOVEFILTERS ( dim_client[client_id] ) )` | On the built page the draft title read "Top 10 clients hold 100.0% of UHNW AUM" with no tier selected. A visual's title runs inside the visual's own filters, and the table's Top N filter on `client_id` left only the 10 largest clients (all UHNW). So the share was 10 of 10 and `SELECTEDVALUE` found one tier. Removing the `client_id` filter gives the real share (6.2% of the firm, 8.1% of UHNW after a drill-through). The same fix went into `Alt Top 10`. |
| Made "every region" conditional in `Title Region` | The draft hard-coded "markets drove the change in every region." That is true for 2024, but the title is dynamic and the year slicer can change it. The final measure counts the regions where market change is at least half of the AUM change and says "every region" only when the count matches. |
| Replaced `"$#,0,,M"` with `/ 1E6` and a literal `"M"` | In a FORMAT string, `M` is a date code (month), so the suffix was a risk. Dividing first and adding the letter is explicit. I made the same change in `Title Page 1`, `Title Waterfall` and the alt-text measures. |
| Kept `Alpha Color` as drafted | It returns `#1A7F37` (green) at or above +2.00%, `#C62828` (red) at or below -2.00% and `#595959` (gray) between, the same thresholds as `Alpha Signal`. The table and both cards apply it through Conditional formatting > Font color > Field value. |
