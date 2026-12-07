"""Data layer for the HW8 Wildcat Capital Insights app.

Extends ICE 13's wildcat_data.py: reads dim_benchmark too, adds the alpha parts to the
monthly table, and builds client-month rows for the Client Explorer. No Streamlit code
here; streamlit_app.py wraps these functions in @st.cache_data.
"""
from pathlib import Path

import pandas as pd

# data.py sits in hw08/wildcat/, so the data folder is one level up: hw08/data/wildcat.
DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "wildcat"

TABLE_DATE_COLUMNS = {
    "dim_client": [],
    "dim_advisor": [],
    "dim_benchmark": [],
    "fact_portfolio_snapshot": ["snapshot_date"],
    "fact_fees": ["fee_date"],
    "fact_transactions": ["txn_date"],
}

KEYS = ["month", "client_tier", "advisor_id"]


def load_tables(data_dir=DATA_DIR):
    """Read the six CSVs into a dict keyed by file name; dates parsed, advisor full name added."""
    tables = {
        name: pd.read_csv(Path(data_dir) / f"{name}.csv", parse_dates=cols)
        for name, cols in TABLE_DATE_COLUMNS.items()
    }
    adv = tables["dim_advisor"]
    adv["advisor"] = adv["first_name"] + " " + adv["last_name"]
    return tables


def build_monthly(tables):
    """One row per month x client_tier x advisor_id (4,500 rows) with AUM, clients, fees, flows and alpha parts."""
    client_tier = tables["dim_client"][["client_id", "client_tier"]]

    # a. Snapshots: AUM is a balance, summed across clients within one month only.
    snap = tables["fact_portfolio_snapshot"].merge(client_tier, on="client_id", how="left")
    snap["month"] = snap["snapshot_date"]
    clean = snap["is_return_suspect"] == 0
    snap["alpha_num"] = (snap["aum"] * snap["active_alpha_ytd"]).where(clean, 0.0)
    snap["alpha_den"] = snap["aum"].where(clean, 0.0)
    snap_m = snap.groupby(KEYS, as_index=False).agg(
        ending_aum=("aum", "sum"),
        clients=("client_id", "nunique"),
        alpha_num=("alpha_num", "sum"),
        alpha_den=("alpha_den", "sum"),
    )

    # b. Fees: flows, summed.
    fees = tables["fact_fees"].merge(client_tier, on="client_id", how="left")
    fees["month"] = fees["fee_date"]
    fee_m = fees.groupby(KEYS, as_index=False).agg(fees=("amount", "sum"), fee_basis=("aum_basis", "sum"))

    # c. Net flows: Deposits - Withdrawals only, rolled to the first day of the month.
    txn = tables["fact_transactions"]
    txn = txn[txn["txn_type"].isin(["Deposit", "Withdrawal"])].merge(client_tier, on="client_id", how="left")
    txn["month"] = txn["txn_date"].dt.to_period("M").dt.to_timestamp()
    txn["signed"] = txn["amount"].where(txn["txn_type"] == "Deposit", -txn["amount"])
    flow_m = txn.groupby(KEYS, as_index=False).agg(net_flows=("signed", "sum"))

    # d. Combine, fill gaps with 0, add advisor name, region and year.
    m = snap_m.merge(fee_m, on=KEYS, how="outer").merge(flow_m, on=KEYS, how="outer")
    nums = ["ending_aum", "clients", "fees", "fee_basis", "net_flows", "alpha_num", "alpha_den"]
    m[nums] = m[nums].fillna(0)
    m["clients"] = m["clients"].astype(int)
    m = m.merge(tables["dim_advisor"][["advisor_id", "advisor", "region"]], on="advisor_id", how="left")
    m["year"] = m["month"].dt.year
    cols = ["month", "year", "client_tier", "advisor_id", "advisor", "region",
            "ending_aum", "clients", "fees", "fee_basis", "net_flows", "alpha_num", "alpha_den"]
    return m[cols].sort_values(KEYS).reset_index(drop=True)


def client_snapshots(tables):
    """Client-month rows with name, tier, risk profile, advisor, region, benchmark, AUM, returns and alpha."""
    c = tables["dim_client"][["client_id", "first_name", "last_name", "client_tier", "risk_profile"]].copy()
    c["client_name"] = c["first_name"] + " " + c["last_name"]
    s = tables["fact_portfolio_snapshot"][[
        "snapshot_date", "client_id", "advisor_id", "benchmark_id", "aum", "return_ytd",
        "benchmark_return_ytd", "active_alpha_ytd", "is_return_suspect",
    ]].rename(columns={"snapshot_date": "month"})
    s = s.merge(c[["client_id", "client_name", "client_tier", "risk_profile"]], on="client_id", how="left")
    s = s.merge(tables["dim_advisor"][["advisor_id", "advisor", "region"]], on="advisor_id", how="left")
    s = s.merge(tables["dim_benchmark"][["benchmark_id", "name"]].rename(columns={"name": "benchmark"}),
                on="benchmark_id", how="left")
    s["year"] = s["month"].dt.year
    return s.sort_values(["client_id", "month"]).reset_index(drop=True)
