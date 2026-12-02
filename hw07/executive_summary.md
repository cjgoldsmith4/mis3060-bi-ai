# Executive Summary: Where Did 2024 Growth Come From?
MIS3060 Business Intelligence with AI | Charlie Goldsmith

Market change drove Wildcat Capital's 2024 growth. Ending AUM reached $12.73B, up 19.58% from $10.64B a year earlier. This is because $2.01B of the $2.08B increase (96%) came from market change, while net flows (deposits minus withdrawals) added $77.5M (4%), an organic growth rate of 0.73%. UHNW clients drove the dollars: their AUM rose $1.58B, 76% of the firm's increase, and 99% of that rise came from market change. Retail is the only tier where new money carried its weight, with net flows of $44.2M making up 52% of its $85.7M increase. Northeast added the most AUM of the five regions ($735M), and market change made up 96% to 97% of the increase in each region. Because new money adds less than 1% of starting AUM a year, a flat or down market would leave the firm with almost no growth. One limit applies to these numbers: Market Change is the part of the AUM change that net flows do not explain, so it holds fees and other cash effects along with investment returns.

*Word count: 174.*

## Audit table

Every number and claim in the summary, the measure behind it, and the reconciliation row that supports it. "Reconciliation row" refers to `reports/kpi_reconciliation.csv` (Power BI value vs pandas value, 44 of 44 matching). Derived numbers show the arithmetic on reconciled rows.

| # | Number or claim in the summary | Measure | Reconciliation row(s) | Check | Status |
|---|---|---|---|---|---|
| 1 | Ending AUM reached $12.73B | `Ending AUM` | Ending AUM, `year=2024`: 12,729,572,078.86 | Rounds to $12.73B | Correct |
| 2 | up 19.58% | `AUM YoY %` | AUM YoY %, `year=2024`: 0.1958295798 | 19.58% | Correct |
| 3 | from $10.64B a year earlier | `Ending AUM LY` | Ending AUM LY, `year=2024`: 10,644,971,737.00 | Rounds to $10.64B | Correct |
| 4 | $2.08B increase | `AUM Change` = `Ending AUM` - `Ending AUM LY` | rows 1 and 3 | 12,729,572,078.86 - 10,644,971,737.00 = 2,084,600,341.86 | Correct |
| 5 | $2.01B from market change | `Market Change` | Market Change, `year=2024`: 2,007,087,286.60 | Rounds to $2.01B | Correct |
| 6 | 96% from market change | `Market Change` / `AUM Change` | rows 4 and 5 | 2,007,087,286.60 / 2,084,600,341.86 = 96.3% | Correct |
| 7 | net flows added $77.5M | `Net Flows` | Net Flows, `year=2024`: 77,513,055.26 | Rounds to $77.5M | Correct |
| 8 | (4%) | `Net Flows` / `AUM Change` | rows 4 and 7 | 77,513,055.26 / 2,084,600,341.86 = 3.7% | Correct (3.7% rounds to 4%; with 96% the two shares add to 100%) |
| 9 | organic growth rate of 0.73% | `Organic Growth Rate` | Organic Growth Rate, `year=2024`: 0.0072816591 | 0.73% | Correct |
| 10 | UHNW AUM rose $1.58B | `AUM Change` for UHNW | Ending AUM and Ending AUM LY, `client_tier=UHNW`: 9,647,598,426.64 and 8,067,021,937.91 | Difference = 1,580,576,488.73 | Correct |
| 11 | 76% of the firm's increase | UHNW `AUM Change` / firm `AUM Change` | rows 4 and 10 | 1,580,576,488.73 / 2,084,600,341.86 = 75.8% | Correct |
| 12 | 99% of UHNW's rise came from market change | `Market Change` / `AUM Change`, UHNW | Market Change, `client_tier=UHNW`: 1,572,474,887.34; row 10 | 1,572,474,887.34 / 1,580,576,488.73 = 99.5% | Correct (99.5% rounds down to 99% so the claim does not overstate; UHNW still had $8.1M of net flows) |
| 13 | Retail net flows of $44.2M | `Net Flows`, Retail | Net Flows, `client_tier=Retail`: 44,184,047.61 | Rounds to $44.2M | Correct |
| 14 | 52% of its $85.7M increase | `Net Flows Share of Change`, Retail | Ending AUM and Ending AUM LY, `client_tier=Retail`: 533,452,497.89 and 447,795,648.67 | Change = 85,656,849.22; 44,184,047.61 / 85,656,849.22 = 51.6% | Correct |
| 15 | Retail is the only tier where new money carried its weight | `Net Flows Share of Change` by tier | HNW: 25,227,406.26 / 418,367,003.91 = 6.0%; UHNW: 8,101,601.39 / 1,580,576,488.73 = 0.5% | Only Retail is near or above 50% | Correct |
| 16 | Northeast added the most AUM of the five regions ($735M) | `AUM Change` by region | Ending AUM and Ending AUM LY, `region=Northeast`: 4,530,738,631.38 and 3,795,456,741.84 | Change = 735,281,889.54; next largest is Mid-Atlantic at 620,983,194.54 | Correct |
| 17 | market change made up 96% to 97% of the increase in each region | `Market Change` / `AUM Change` by region | Market Change and Ending AUM / LY rows for each `region=` slice | Northeast 95.6%, Southeast 96.6%, Mid-Atlantic 96.4%, Midwest 97.0%, West 97.3% | Correct (Northeast's 95.6% rounds to 96%) |
| 18 | new money adds less than 1% of starting AUM a year | `Organic Growth Rate` | row 9 | 0.73% < 1% | Correct |
| 19 | Market Change holds fees and other cash effects along with investment returns (**limitation**) | `Market Change` definition | n/a (definition) | Market Change = (Ending AUM - Ending AUM LY) - Net Flows. Any balance change that is not a deposit or withdrawal lands in it, including $62.2M of 2024 "Advisory Fee" transactions in `fact_transactions` | Correct (limitation stated) |

## Other limitations of the data

- **Region follows the advisor.** `dim_advisor[region]` reaches each fact row through the row's own `advisor_id`. A client whose advisor changes would move between regions in the middle of a year. No client changed advisor in the clean data (every fact row's `advisor_id` matches `dim_client[advisor_id]`), but the measure would not catch it in new data.
- **Ending AUM is a monthly snapshot dated the first of the month.** "December 2024" means the December 1, 2024 snapshot, so the last month of market movement in 2024 is not in Ending AUM.
- **No client left between December 2023 and December 2024** (2,325 clients on both dates), so client departures do not distort the 2024 split. In a year with departures, a departing client's balance drops out of Ending AUM without a matching withdrawal, and Market Change would absorb it.
