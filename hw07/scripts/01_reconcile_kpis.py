"""HW7 Part D: reconcile the 2024 dashboard KPIs to an independent pandas calculation.

Extends hw06/scripts/01_reconcile_measures.py. Reads the eight clean Wildcat Capital
CSVs from data/clean/, recomputes every value the dashboard shows for 2024, reads the
Power BI numbers from reports/powerbi_values.csv (columns: measure, slice, value) and
writes reports/kpi_reconciliation.csv with the Assignment 6 columns and tolerance.

What it reconciles (all for 2024):
    Page 1 cards, firm level   Ending AUM, Ending AUM LY, AUM YoY %, Net Flows,
                               Market Change, Organic Growth Rate
    Page 1 split by tier       Ending AUM, Ending AUM LY, Net Flows, Market Change
    Page 1 split by region     the same four measures by dim_advisor[region]
    Page 2 cards, one tier     UHNW: Ending AUM, Ending Clients, Avg AUM per Client,
                               Fee Yield (bps), AUM-Weighted Alpha, Alpha Signal

It also runs the Part D3 extract check: the 2024 rows of data/growth_extract.csv,
summed to tier and to region, against the pandas values in this reconciliation
-> reports/extract_check.csv.

The pandas side never reads Power BI. Each filter context is a date window plus an
optional client_tier (fact -> dim_client on client_id) and an optional region
(fact -> dim_advisor on the fact row's own advisor_id, the model's active path).

Run from the hw07 folder:  python scripts/01_reconcile_kpis.py
Exit code 1 if any row fails to match or the extract check fails.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

HW = Path(__file__).resolve().parents[1]
DATA = HW / "data" / "clean"
REPORTS = HW / "reports"
PBI_FILE = REPORTS / "powerbi_values.csv"
OUT_FILE = REPORTS / "kpi_reconciliation.csv"
EXTRACT_FILE = HW / "data" / "growth_extract.csv"
EXTRACT_CHECK = REPORTS / "extract_check.csv"

DATE_MIN = pd.Timestamp("2020-01-01")
DATE_MAX = pd.Timestamp("2024-12-31")
YEAR = 2024
PAGE2_TIER = "UHNW"

# Same tolerance as Assignment 6: 0.01 for currency and counts, 0.0001 for ratios and bps.
TOLERANCE = {"currency": 0.01, "count": 0.01, "ratio": 0.0001, "bps": 0.0001}
KIND = {
    "Ending AUM": "currency",
    "Ending AUM LY": "currency",
    "AUM YoY %": "ratio",
    "Net Flows": "currency",
    "Market Change": "currency",
    "Organic Growth Rate": "ratio",
    "Ending Clients": "count",
    "Avg AUM per Client": "currency",
    "Fee Yield (bps)": "bps",
    "AUM-Weighted Alpha": "ratio",
    "Alpha Signal": "text",
}


# --------------------------------------------------------------------------- data
def load() -> dict[str, pd.DataFrame]:
    client = pd.read_csv(DATA / "dim_client.csv", usecols=["client_id", "client_tier"])
    advisor = pd.read_csv(DATA / "dim_advisor.csv", usecols=["advisor_id", "region"])
    snap = pd.read_csv(DATA / "fact_portfolio_snapshot.csv", parse_dates=["snapshot_date"])
    fees = pd.read_csv(DATA / "fact_fees.csv", parse_dates=["fee_date"])
    txns = pd.read_csv(
        DATA / "fact_transactions.csv",
        usecols=["client_id", "advisor_id", "txn_date", "txn_type", "amount"],
        parse_dates=["txn_date"],
    )
    out = {}
    for key, df, date_col in (("snap", snap, "snapshot_date"),
                              ("fees", fees, "fee_date"),
                              ("txns", txns, "txn_date")):
        # Tier and region arrive the way the model's relationships deliver them.
        df = df.merge(client, on="client_id", how="left", validate="many_to_one")
        df = df.merge(advisor, on="advisor_id", how="left", validate="many_to_one")
        assert df["client_tier"].notna().all(), f"{key}: client_id missing from dim_client"
        assert df["region"].notna().all(), f"{key}: advisor_id missing from dim_advisor"
        out[key] = df.rename(columns={date_col: "date"})
    return out


# ------------------------------------------------------------------ filter context
@dataclass(frozen=True)
class Context:
    """A DAX filter context: a dim_date window plus optional tier and region filters."""

    start: pd.Timestamp
    end: pd.Timestamp
    tier: str | None = None
    region: str | None = None

    def ly(self) -> "Context":  # SAMEPERIODLASTYEAR, clipped to the dim_date range
        off = pd.DateOffset(years=-1)
        return Context(max(self.start + off, DATE_MIN), min(self.end + off, DATE_MAX),
                       self.tier, self.region)


def rows(df: pd.DataFrame, ctx: Context) -> pd.DataFrame:
    if ctx.start > ctx.end:
        return df.iloc[0:0]
    mask = df["date"].between(ctx.start, ctx.end)
    if ctx.tier is not None:
        mask &= df["client_tier"].eq(ctx.tier)
    if ctx.region is not None:
        mask &= df["region"].eq(ctx.region)
    return df[mask]


def divide(num: float, den: float) -> float:
    if pd.isna(num) or pd.isna(den) or den == 0:
        return np.nan
    return num / den


# --------------------------------------------------------------------- measures
class Measures:
    def __init__(self, d: dict[str, pd.DataFrame]):
        self.snap, self.fees, self.txns = d["snap"], d["fees"], d["txns"]

    def last_snapshot(self, ctx):
        """LASTNONBLANK: rows at the latest snapshot date inside the context."""
        s = rows(self.snap, ctx)
        return s[s["date"].eq(s["date"].max())] if len(s) else s

    def ending_aum(self, ctx):
        s = self.last_snapshot(ctx)
        return s["aum"].sum() if len(s) else np.nan

    def ending_aum_ly(self, ctx):
        return self.ending_aum(ctx.ly())

    def aum_yoy(self, ctx):
        ly = self.ending_aum_ly(ctx)
        return divide(self.ending_aum(ctx) - ly, ly)

    def net_flows(self, ctx):
        t = rows(self.txns, ctx)
        if t.empty:
            return np.nan
        dep = t.loc[t["txn_type"].eq("Deposit"), "amount"].sum()
        wdr = t.loc[t["txn_type"].eq("Withdrawal"), "amount"].sum()
        return dep - wdr

    def market_change(self, ctx):
        # Market Change = ( [Ending AUM] - [Ending AUM LY] ) - [Net Flows]
        cur, ly, flows = self.ending_aum(ctx), self.ending_aum_ly(ctx), self.net_flows(ctx)
        if pd.isna(cur) or pd.isna(ly):
            # DAX: BLANK - number = -number, so a blank LY would not return BLANK.
            # 2024 never hits this branch; fail loudly rather than guess.
            raise ValueError(f"blank Ending AUM or LY in {ctx}")
        return (cur - ly) - (0.0 if pd.isna(flows) else flows)

    def organic_growth(self, ctx):
        return divide(self.net_flows(ctx), self.ending_aum_ly(ctx))

    def ending_clients(self, ctx):
        s = self.last_snapshot(ctx)
        return float(s["client_id"].nunique()) if len(s) else np.nan

    def avg_aum_per_client(self, ctx):
        return divide(self.ending_aum(ctx), self.ending_clients(ctx))

    def fee_yield(self, ctx):
        f, s = rows(self.fees, ctx), rows(self.snap, ctx)
        return divide(f["amount"].sum() * 12 * 10_000, s["aum"].sum())

    def weighted_alpha(self, ctx):
        s = self.last_snapshot(ctx)
        s = s[s["is_return_suspect"].eq(0)]
        return divide((s["aum"] * s["active_alpha_ytd"]).sum(), s["aum"].sum()) if len(s) else np.nan

    def alpha_signal(self, ctx):
        a = self.weighted_alpha(ctx)
        if pd.isna(a):
            return ""
        return "Outperforming" if a >= 0.02 else "Lagging" if a <= -0.02 else "In line"


MEASURE_FUNCS = {
    "Ending AUM": Measures.ending_aum,
    "Ending AUM LY": Measures.ending_aum_ly,
    "AUM YoY %": Measures.aum_yoy,
    "Net Flows": Measures.net_flows,
    "Market Change": Measures.market_change,
    "Organic Growth Rate": Measures.organic_growth,
    "Ending Clients": Measures.ending_clients,
    "Avg AUM per Client": Measures.avg_aum_per_client,
    "Fee Yield (bps)": Measures.fee_yield,
    "AUM-Weighted Alpha": Measures.weighted_alpha,
    "Alpha Signal": Measures.alpha_signal,
}

PAGE1_CARDS = ["Ending AUM", "Ending AUM LY", "AUM YoY %", "Net Flows", "Market Change",
               "Organic Growth Rate"]
SPLIT = ["Ending AUM", "Ending AUM LY", "Net Flows", "Market Change"]
PAGE2_CARDS = ["Ending AUM", "Ending Clients", "Avg AUM per Client", "Fee Yield (bps)",
               "AUM-Weighted Alpha", "Alpha Signal"]


# ------------------------------------------------------------------------ slices
def required_slices(tiers: list[str], regions: list[str]) -> list[tuple[str, str, Context]]:
    start, end = pd.Timestamp(YEAR, 1, 1), pd.Timestamp(YEAR, 12, 31)
    out = [(m, f"year={YEAR}", Context(start, end)) for m in PAGE1_CARDS]
    for tier in tiers:
        out += [(m, f"client_tier={tier} | year={YEAR}", Context(start, end, tier=tier)) for m in SPLIT]
    for region in regions:
        out += [(m, f"region={region} | year={YEAR}", Context(start, end, region=region)) for m in SPLIT]
    ctx = Context(start, end, tier=PAGE2_TIER)
    label = f"page2 | client_tier={PAGE2_TIER} | year={YEAR}"
    out += [(m, label, ctx) for m in PAGE2_CARDS]
    return out


# ------------------------------------------------------------------ reconcile
def read_powerbi() -> pd.DataFrame:
    # DAX query view "Copy" pastes tab-separated text with headers such as "[measure]";
    # Export data writes a comma CSV. Accept both, and drop a UTF-8 byte-order mark.
    header = PBI_FILE.read_text(encoding="utf-8-sig").splitlines()[0]
    sep = "\t" if "\t" in header else ","
    pbi = pd.read_csv(PBI_FILE, dtype=str, keep_default_na=False, sep=sep, encoding="utf-8-sig")
    pbi.columns = [c.strip().strip("[]").lower() for c in pbi.columns]
    assert list(pbi.columns) == ["measure", "slice", "value"], f"bad columns: {list(pbi.columns)}"
    for col in pbi.columns:
        pbi[col] = pbi[col].str.strip()
    dupes = pbi.duplicated(["measure", "slice"])
    assert not dupes.any(), f"duplicate Power BI rows:\n{pbi[dupes]}"
    return pbi


def fmt(value, kind: str) -> str:
    if kind == "text":
        return value
    if pd.isna(value):
        return ""
    return f"{value:.2f}" if kind in ("currency", "count") else f"{value:.10f}"


def compare(measure: str, pbi_text: str | None, pandas_value):
    kind = KIND[measure]
    if pbi_text is None:
        return "", fmt(pandas_value, kind), np.nan, False
    if kind == "text":
        return pbi_text, pandas_value, np.nan, pbi_text == pandas_value
    pbi_value = to_number(pbi_text)
    if pd.isna(pbi_value) and pd.isna(pandas_value):
        return "", "", np.nan, True
    if pd.isna(pbi_value) or pd.isna(pandas_value):
        return pbi_text, fmt(pandas_value, kind), np.nan, False
    diff = abs(pbi_value - pandas_value)
    return pbi_text, fmt(pandas_value, kind), diff, diff <= TOLERANCE[kind]


def extract_check(recon: pd.DataFrame, tiers: list[str], regions: list[str]) -> pd.DataFrame:
    """Part D3: 2024 extract rows summed to tier and region vs the reconciliation rows.

    Each sum is checked against both columns of kpi_reconciliation.csv: the Power BI
    value and the pandas value. A match needs both within the currency tolerance.
    """
    ext = pd.read_csv(EXTRACT_FILE)
    ext = ext[ext["year"] == YEAR]
    assert len(ext) == len(tiers) * len(regions), f"expected {len(tiers) * len(regions)} rows for {YEAR}"
    col = {"Ending AUM": "ending_aum", "Ending AUM LY": "ending_aum_ly",
           "Net Flows": "net_flows", "Market Change": "market_change"}
    lookup = {(r.measure, r.slice): r for r in recon.itertuples() if r.measure in col}
    records = []
    for dim, members in (("client_tier", tiers), ("region", regions)):
        sums = ext.groupby(dim)[list(col.values())].sum()
        for member in members:
            for measure, c in col.items():
                row = lookup[(measure, f"{dim}={member} | year={YEAR}")]
                extract_value = float(sums.loc[member, c])
                pbi_value = to_number(row.powerbi_value)
                pandas_value = to_number(row.pandas_value)
                diff_pbi = abs(extract_value - pbi_value)
                diff_pandas = abs(extract_value - pandas_value)
                records.append({
                    "measure": measure, "slice": f"{dim}={member} | year={YEAR}",
                    "extract_sum": f"{extract_value:.2f}",
                    "powerbi_value": row.powerbi_value,
                    "pandas_value": row.pandas_value,
                    "abs_diff_vs_powerbi": f"{diff_pbi:.10f}",
                    "match": diff_pbi <= TOLERANCE["currency"] and diff_pandas <= TOLERANCE["currency"],
                })
    return pd.DataFrame(records)


def to_number(text) -> float:
    text = "" if pd.isna(text) else str(text)
    return np.nan if text == "" else float(text.replace(",", ""))


def main() -> int:
    data = load()
    measures = Measures(data)
    tiers = sorted(data["snap"]["client_tier"].unique())
    regions = sorted(data["snap"]["region"].unique())
    pbi = read_powerbi()
    lookup = {(m, s): v for m, s, v in pbi.itertuples(index=False)}

    records, missing = [], []
    for measure, label, ctx in required_slices(tiers, regions):
        pandas_value = MEASURE_FUNCS[measure](measures, ctx)
        if (measure, label) not in lookup:
            missing.append((measure, label))
        pbi_text, pandas_text, diff, match = compare(measure, lookup.get((measure, label)), pandas_value)
        records.append({
            "measure": measure, "slice": label,
            "powerbi_value": pbi_text, "pandas_value": pandas_text,
            "abs_diff": "" if pd.isna(diff) else f"{diff:.10f}", "match": match,
        })

    out = pd.DataFrame(records)
    REPORTS.mkdir(exist_ok=True)
    out.to_csv(OUT_FILE, index=False)

    check = extract_check(out, tiers, regions)
    check.to_csv(EXTRACT_CHECK, index=False)

    extra = set(lookup) - {(r["measure"], r["slice"]) for r in records}
    print(f"Rows reconciled: {len(out)}")
    print(f"Rows matching:   {int(out['match'].sum())} of {len(out)}")
    if missing:
        print(f"Missing from powerbi_values.csv: {len(missing)}")
    if extra:
        print(f"Power BI rows not required (ignored): {len(extra)}")
    print(f"Extract check:   {int(check['match'].sum())} of {len(check)} tier/region sums match")

    status = 0
    bad = out[~out["match"]]
    if not bad.empty:
        print("\nMISMATCHES:")
        print(bad.to_string(index=False))
        status = 1
    if not check["match"].all():
        print("\nEXTRACT CHECK FAILURES:")
        print(check[~check["match"]].to_string(index=False))
        status = 1
    if status == 0:
        print("All rows match.")
    return status


if __name__ == "__main__":
    sys.exit(main())
