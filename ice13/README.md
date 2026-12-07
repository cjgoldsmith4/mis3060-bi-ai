# ICE 13: Wildcat Capital KPIs in Streamlit
MIS3060 Business Intelligence with AI | Charlie Goldsmith

A one-page Streamlit app with Wildcat Capital's KPIs, sidebar filters, tabs and a CSV download. The layout follows the Growth Drivers page of my Assignment 7 Power BI report, and every number comes from `wildcat_data.py`.

## Files

```
ice13/
├── app.py               the page: filters, KPI cards, growth split, tabs, download
├── wildcat_data.py      load_tables(), build_monthly(), KPI functions, money()
├── check_data.py        prints the monthly-table checks and the 2024 KPIs
├── requirements.txt     streamlit, pandas, plotly
├── .streamlit/config.toml   theme (accent #118DFF)
├── design/
│   ├── powerbi_page.png         Assignment 7 Growth Drivers page (2024, all)
│   ├── streamlit_page.png       the app with the same filters
│   ├── side_by_side.png         the two together (Task 7)
│   └── app_2024_HNW_only.png    the app filtered to 2024, HNW only (submission screenshot)
└── data/wildcat/        the eight Wildcat Capital Clean CSVs
```

## Run

```
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python check_data.py
streamlit run app.py
```

## Checkpoints

| Checkpoint | Expected | App / check_data.py | Pass |
|---|---|---|---|
| 2a monthly table | 4,500 rows, 11 columns, 2020-01-01 to 2024-12-01, 0 duplicates, 0 missing | same | ✔ |
| 2b 2024, all | $12.73B · $48.7M · $77.5M · 45.5 bps | same | ✔ |
| 3 KPI cards | AUM +19.6%, fees +15.0%, flows +0.0% vs 2023 | same | ✔ |
| 4 trend | last point $12.73B, axis from $0, 2022 dip visible | same | ✔ |
| 5 2024, HNW only | $2.55B · $13.9M · $25.2M · 65.0 bps | same | ✔ |
| 5 2024, Northeast only | $4.53B · $17.5M · $32.2M · 46.2 bps | same | ✔ |
| 5 2022, all | $9.31B (−7.0%) · $42.4M (+8.0%) · $75.6M · 45.7 bps | same | ✔ |
| 5 no tier selected | warning, no crash | warning | ✔ |
| 5 2020 | values, no % change | no deltas; growth split shows "no prior year" | ✔ |
| 6 top advisor | Jeffery Wagner, $3.18M, 42.1 bps | same | ✔ |
| 7 Power BI match | $12.73B, $77.5M, $2.01B, 0.73% | same as the Power BI cards | ✔ |

## Task 7: what Streamlit could not reproduce exactly

- Data labels inside the stacked tier and region bars: Plotly shows them on hover instead.
- Drill-through from a tier bar to the Segment Detail page: Streamlit has no right-click drill-through; HW08 adds an Advisor Explorer and a Client Explorer page instead.
- The Risk profile slicer: ICE 13's monthly table has no risk profile column, so the app keeps Year, Client tier and Region. HW08's Client Explorer adds a risk-profile filter.

## Task 8: Claude Code review

| Finding | Decision |
|---|---|
| The headline "Markets drove X% of growth" read as 111% / −11% in 2022, when AUM fell | Fixed: the headline switches to "AUM fell $X in 2022: net flows …, market change …" (comment at the top of `app.py`) |
| `ending_aum` is never summed across months; the trend sums AUM only within each month | No change needed |
| Loading is cached with `@st.cache_data`; paths are relative to `wildcat_data.py` | No change needed |
| Empty selections stop with `st.warning` + `st.stop()` | No change needed |

## Exit tickets

**A1. Why does `@st.cache_data` matter in an app that reruns on every click?** Streamlit runs the whole script again after every widget change. Without the cache, each click would re-read about 300,000 rows from three fact CSVs and rebuild the monthly table, a second or more of waiting per click. With the cache, the 4,500-row monthly table is built once and reused, so filtering feels instant.

**B1. How could the app and the Power BI report disagree on 2024 Ending AUM, and how would you find out which is right?** If one tool summed AUM across the 12 months of 2024 instead of taking December 1, it would show about $135.5B instead of $12.73B. I would rebuild the number a third way (pandas on the raw snapshot file, filtered to 2024-12-01, summing `aum`) and compare all three; the Assignment 6 reconciliation already confirms $12,729,572,078.86.
