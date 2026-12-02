# data/

`growth_extract.csv` is the prototype extract built by `scripts/00_make_extract.py` from the eight clean Wildcat Capital CSVs. It does not come from Power BI.

- **Grain:** one row per `year` × `client_tier` × `region`. 5 years × 3 tiers × 5 regions = 75 rows.
- **Region** is the advisor's region (`dim_advisor[region]`), joined on the fact row's own `advisor_id`, the same active relationship the Power BI model uses.
- **2020 rows** have a blank `ending_aum_ly` and `market_change`. The data starts in January 2020, so there is no December 2019 balance to compare against.

| Column | Type | Meaning | Can you add it across years? |
|---|---|---|---|
| `year` | key | Calendar year from `dim_date[year]` | n/a |
| `client_tier` | key | `dim_client[client_tier]`: HNW, Retail, UHNW | n/a |
| `region` | key | `dim_advisor[region]`: Mid-Atlantic, Midwest, Northeast, Southeast, West | n/a |
| `ending_aum` | **balance** | AUM on the last snapshot of the year (December 1) | **No.** It is a point-in-time snapshot. Add it across tiers or regions for one year only. |
| `ending_aum_ly` | **balance** | The same balance one year earlier (December 1 of the prior year) | **No.** Same rule as `ending_aum`. |
| `net_flows` | **flow** | Deposits minus withdrawals, summed over the calendar year (same definition as the `Net Flows` measure) | Yes. A flow sums across years, tiers and regions. |
| `market_change` | **flow** | `ending_aum - ending_aum_ly - net_flows`: the part of the year's AUM change that net new money does not explain | Yes, for the same reason. The 2020 rows are blank, so a 2020 total is not zero; it is unknown. |

All three money columns are rounded to cents. The rows for one year add up to the firm: the 2024 rows sum to $12,729,572,078.86 of ending AUM, $77,513,055.26 of net flows and $2,007,087,286.60 of market change.
