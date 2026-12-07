# HW8 AI Use Log

Charlie Goldsmith | MIS3060 | Claude (claude.ai with my MIS3060 folder connected) used for drafting code and text, and for a code review. Every number Claude produced was checked against `tests/test_metrics.py` and the Assignment 6 / 7 reconciliations before it went into the app.

## Prompts

### 1. Data layer and metrics module (Part B)

**Prompt (five-part recipe):**
> *Who I am:* business student, new to Python. *Goal:* split my ICE 13 `wildcat_data.py` into `wildcat/data.py` (load + aggregate) and `wildcat/metrics.py` (KPI functions, no Streamlit). *Data:* the six Wildcat Capital Clean CSVs in `hw08/data/wildcat`, path built from the folder above `data.py`. Add `dim_benchmark`, the alpha parts (`alpha_num`, `alpha_den`, non-suspect rows only) and `client_snapshots()`. *Business rules:* AUM is a balance (last month, never summed across months); flows and fees are summed; rates recomputed from sums; net flows = Deposits − Withdrawals; 2020 has no prior year (NaN, not 0); Alpha Signal thresholds ±2.00% as in my DAX. *How to work with me:* one-line docstring per function, then stop so I can test.

**Used:** both files as written. **Checked:** every function against the HW6 and HW7 reconciliation values before writing any page code (2024 Ending AUM $12,729,572,078.86, Market Change $2,007,087,286.60, UHNW fee yield 36.1422 bps, firm alpha 1.4480%). All matched on the first run, so nothing changed here.

### 2. Tests (Part D)

**Prompt:**
> Write `tests/test_metrics.py` with pytest. Call only the metrics module. Assert the 2024 firm KPIs, the 2024 growth split, one tier and one region, the UHNW Segment Detail cards and weighted alpha, a trap test (Ending AUM is not the sum of monthly AUM) and a first-year test. Use the exact values from `hw06/reports/measure_reconciliation.csv` and `hw07/reports/kpi_reconciliation.csv`, with $0.01 tolerance for currency.

**Used:** 10 tests, all passing. **Changed:** I added the `money()` test for negatives and NaN. The ICE 13 version printed NaN (2020 Market Change) as `$nanK`; the HW8 version prints `n/a`.

### 3. Pages from my Power BI screenshots (Part C, screenshot-to-page)

**Prompt (with `design/powerbi_page1_growth_drivers.png` and `powerbi_page2_segment_detail.png` attached):**
> List every element on these two Power BI pages, then build a Streamlit multi-page app: `streamlit_app.py` with `st.navigation`, shared Year / Client tier / Region filters stored with `key=`, and pages Growth Overview (rebuild page 1), Advisor Explorer and Client Explorer (extend page 2), About. Use only `wildcat/metrics.py`. Week 11 rules: insight titles computed from the data, sorted bars from zero, one accent color (#118DFF), $B/$M, bps and % formats. `width="stretch"`, `st.column_config` for tables, `st.warning` + `st.stop()` for empty selections.

**Used:** the four pages and the entry point. **Changed:** see the error below; I also moved the advisor's top-10 table below the trend chart because it was cut off in a half-width column.

**Error Claude made, caught by my screenshot check:** the advisor scorecard's Ending AUM column used `format="$%.3e"`, so the app showed `$9.035e+8` instead of `$903.5M`. The tests passed (the metric was right), but the on-screen check against the Power BI card did not. Fix: a display column in $M with `format="$%.1fM"`. Claude also used `format="percent"`, which printed `22%` next to `19.15%` in the same column; I switched to fixed two-decimal formats.

### 4. Audited summary for the About page (Part F.3)

**Prompt:**
> Here are my verified 2024 numbers: Ending AUM $12.73B (+19.58% from $10.64B), change $2.08B, Market Change $2.01B, Net Flows $77.5M, Organic Growth 0.73%, Total Fees $48.7M, Effective Fee Rate 45.5 bps, Fee Yield 43.15 bps, weighted alpha 1.45% (In line); Retail net flows 52% of its AUM change and alpha 2.40% (Outperforming); UHNW $9.65B, fee yield 36.14 bps. Write a 120–150 word summary for the managing director. Use only these numbers.

**Used:** the summary as drafted. **Checked:** each number against the metric functions (9.65 ÷ 12.73 = 75.8% for "76% of the firm"; Retail 44.18M ÷ 85.66M = 51.6% for "52%"). No number needed a correction. Each one is mapped to its function and test in the About page audit table, and the page labels the text as AI-assisted and audited.

### 5. Code review of the whole `hw08/` folder (Part F.2)

**Prompt:**
> Review the whole hw08 folder. Check balances vs. flows on every page, caching, empty states for every page and for 2020, filter persistence across pages, and deployment readiness (requirements, relative paths, config at the repo root). List problems with file and line; do not rewrite files.

Findings and decisions are in `README.md` under *Claude Code review*.
