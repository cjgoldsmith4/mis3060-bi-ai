# HW8: Wildcat Capital Insights, a Multi-Page Streamlit App

**App URL:** https://cjgoldsmith4-wildcat-insights.streamlit.app
**Folder:** https://github.com/cjgoldsmith4/mis3060-bi-ai/tree/main/hw08

MIS3060 Business Intelligence with AI | Charlie Goldsmith

The app rebuilds my Assignment 7 Power BI report (*"Where did 2024 growth come from?"*) in Streamlit and adds advisor and client drill-downs. Every KPI comes from `wildcat/metrics.py`, and 10 pytest tests check those functions against my Assignment 6 and 7 verified values.

## Pages

| Page | Question it answers | Assignment 7 page |
|---|---|---|
| Growth Overview | Where did this year's AUM growth come from: net new money or markets? KPI cards, waterfall, split by tier and region, AUM trend | Replaces page 1, Growth Drivers |
| Advisor Explorer | Which advisors manage the most, and whose pricing sits 3+ bps from the firm's rate? Scorecard for 25 advisors, then a drill into one: KPIs, trend, top 10 clients | Extends page 2, Segment Detail (advisor grain) |
| Client Explorer | Which clients match a profile, and did a client beat their benchmark? Risk, AUM-range and suspect-return filters, CSV download, client detail | Extends page 2, Segment Detail (client grain) |
| About | KPI definitions, data limitations, audited AI-assisted summary | New |

Year, Client tier and Region sit in the sidebar of `streamlit_app.py`, are stored with `key=` and apply to every page. Every page prints the active filters under its title, and an empty selection shows a warning instead of an error.

## Structure

```
hw08/
├── streamlit_app.py        entry point: page config, cached load, shared sidebar, st.navigation
├── app_pages/              growth_overview.py, advisor_explorer.py, client_explorer.py, about.py, common.py (helpers)
├── wildcat/data.py         load_tables(), build_monthly() (4,500 rows + alpha parts), client_snapshots()
├── wildcat/metrics.py      KPI functions, no Streamlit
├── tests/test_metrics.py   10 pytest tests
├── conftest.py             empty: lets pytest import wildcat
├── data/wildcat/           the six Wildcat Capital Clean CSVs the app reads
├── design/                 Assignment 7 page screenshots + side-by-side; powerbi_to_streamlit_map.md (also spec.md §2)
├── screenshots/            one screenshot per page, 2024 default filters
├── .streamlit/config.toml  theme (also copied to the repo root for Community Cloud)
├── requirements.txt        streamlit>=1.50, pandas>=2.0, plotly>=5.20
├── spec.md                 Part A
└── claude/ai_use_log.md    Part F
```

## Run and test locally

From the `hw08` folder (Windows PowerShell):

```
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pip install pytest
pytest -q
streamlit run streamlit_app.py
```

`pytest -q` output:

```
..........                                                               [100%]
10 passed in 1.19s
```

## Reconciliation: on-screen numbers vs Assignment 6 and Assignment 7

Filters: 2024, all tiers, all regions (the app's defaults; see `screenshots/growth_overview.png` and `design/side_by_side_growth_overview.png`).

| On-screen value (Growth Overview) | App | Assignment 6 (`hw06/reports/measure_reconciliation.csv`) | Assignment 7 Power BI card | Match |
|---|---:|---:|---:|---|
| Ending AUM | $12.73B | $12,729,572,078.86 | $12.73bn | ✔ |
| Market change | $2.01B | n/a in HW6; HW7 reconciliation $2,007,087,286.60 | $2.01bn | ✔ |
| Organic growth rate | 0.73% | 0.0072816591 (year=2024 row) | 0.73% | ✔ |

Also on screen and tested: Net flows $77.5M (HW7 $77.51M), AUM YoY +19.58%, firm alpha 1.45%, UHNW fee yield 36.14 bps.

## Claude Code review findings

| # | Finding | Decision |
|---|---|---|
| 1 | **Balance mixed across dates (Client Explorer).** The headline summed each client's last balance of the year. In 2023, 162 clients left before December, so their older balances were added to December balances. | **Fixed.** The headline now adds only clients present in the year's last month; leavers stay in the list with a *Last snapshot* column and a caption counting them. |
| 2 | **Insight title wrong in a down year (Growth Overview).** For 2022 the tier chart read "UHNW leans most on new money: net flows were −2% of its AUM change", a share of a negative change. | **Fixed.** When any tier or region lost AUM, the title names the largest drop instead. |
| 3 | **Unreadable scorecard number.** Ending AUM in the advisor table showed `$9.035e+8`; percent columns mixed `22%` and `19.15%`. | **Fixed.** $M display column with `$%.1fM`; fixed-decimal % formats. |
| 4 | Negative axis ticks read `$-200M` (Plotly puts the prefix before the minus sign). | **Won't fix.** Only the 2022 waterfall has negative ticks, and the bar labels show `-$777.7M` correctly; a custom tick formatter adds code for a cosmetic gain. |
| 5 | Caching: data loads once through `@st.cache_data` in `streamlit_app.py`; pages read the cached tables from `st.session_state` and never read a CSV. | No change needed. |
| 6 | Empty states: no tier, no region, 2020 (first year) and empty client filters all tested on every page: warnings, no tracebacks. | No change needed. |
| 7 | Deployment: paths built from `__file__`; app runs from the repo root (`streamlit run hw08/streamlit_app.py`, as Community Cloud does); requirements list every import; theme copied to `/.streamlit/config.toml`. | No change needed. |

## Deployment

Deployed on Streamlit Community Cloud from `cjgoldsmith4/mis3060-bi-ai`, branch `main`, main file `hw08/streamlit_app.py`; the Share panel shows **Make this app public** on, and the theme is read from `/.streamlit/config.toml` at the repo root. Check on the deployed app (2024 defaults): Growth Overview shows $12.73B, $77.5M, $2.01B and 0.73%, the same as the local run and the tests; Advisor Explorer, Client Explorer and About load with no errors or warnings. The first build succeeded with no fixes.

## Known limitations

- Synthetic course data; names and amounts are generated.
- Market Change is a residual (performance plus fees and other cash effects), not pure market return.
- Power BI's right-click drill-through has no Streamlit equivalent; the explorers use a `selectbox` drill.
- The Risk profile slicer from Power BI page 1 lives on the Client Explorer, because the monthly table has no risk-profile column.
- Community Cloud apps sleep after inactivity and take about a minute to wake.
