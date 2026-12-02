"""HW7 Part A5: build data/growth_extract.csv for the Claude prototypes.

Grain: one row per year x client tier x region (5 x 3 x 5 = 75 rows), built with
pandas from the clean Wildcat Capital CSVs in data/clean/ (the same files the
HW6 reconciliation script reads). Nothing comes from Power BI.

Columns
    year, client_tier, region   the grain
    ending_aum                  balance on the December snapshot of that year
    ending_aum_ly               the same balance one year earlier (blank in 2020)
    net_flows                   Deposits minus Withdrawals summed over the calendar year
    market_change               ending_aum - ending_aum_ly - net_flows (blank in 2020)

Paths match the Power BI model:
    client_tier  fact -> dim_client on client_id
    region       fact -> dim_advisor on the fact row's own advisor_id
                 (fact_portfolio_snapshot[advisor_id] and fact_transactions[advisor_id]
                 are the active relationships to dim_advisor; dim_client[advisor_id]
                 is not related to dim_advisor in the model)

Run from the hw07 folder:  python scripts/00_make_extract.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

HW = Path(__file__).resolve().parents[1]
DATA = HW / "data" / "clean"
OUT = HW / "data" / "growth_extract.csv"

YEARS = range(2020, 2025)  # dim_date covers 2020-01-01 to 2024-12-31


def load() -> tuple[pd.DataFrame, pd.DataFrame, list[str], list[str]]:
    client = pd.read_csv(DATA / "dim_client.csv", usecols=["client_id", "client_tier"])
    advisor = pd.read_csv(DATA / "dim_advisor.csv", usecols=["advisor_id", "region"])
    snap = pd.read_csv(
        DATA / "fact_portfolio_snapshot.csv",
        usecols=["client_id", "advisor_id", "snapshot_date", "aum"],
        parse_dates=["snapshot_date"],
    )
    txns = pd.read_csv(
        DATA / "fact_transactions.csv",
        usecols=["client_id", "advisor_id", "txn_date", "txn_type", "amount"],
        parse_dates=["txn_date"],
    )
    # Many-to-one joins, the direction the model's relationships filter.
    for name, df in (("snapshot", snap), ("transactions", txns)):
        df = df.merge(client, on="client_id", how="left", validate="many_to_one")
        df = df.merge(advisor, on="advisor_id", how="left", validate="many_to_one")
        assert df["client_tier"].notna().all(), f"{name}: client_id missing from dim_client"
        assert df["region"].notna().all(), f"{name}: advisor_id missing from dim_advisor"
        if name == "snapshot":
            snap = df
        else:
            txns = df
    tiers = sorted(client["client_tier"].unique())
    regions = sorted(advisor["region"].unique())
    return snap, txns, tiers, regions


def december_balance(snap: pd.DataFrame, year: int) -> pd.Series:
    """Sum of aum on each segment's last snapshot date in `year`, by tier and region.

    [Ending AUM] uses LASTNONBLANK, which picks the last date with data *inside the
    segment's filter*, so the date is found per tier x region, not firm-wide. The
    assert below confirms that date is the December snapshot for every segment.
    """
    y = snap[snap["snapshot_date"].dt.year == year]
    if y.empty:
        return pd.Series(dtype=float)
    last = y.groupby(["client_tier", "region"])["snapshot_date"].transform("max")
    assert (last.dt.month == 12).all(), f"{year}: a segment has no December snapshot"
    return y[y["snapshot_date"].eq(last)].groupby(["client_tier", "region"])["aum"].sum()


def yearly_net_flows(txns: pd.DataFrame, year: int) -> pd.Series:
    """Same definition as the Net Flows measure: Deposits minus Withdrawals."""
    t = txns[(txns["txn_date"].dt.year == year) & txns["txn_type"].isin(["Deposit", "Withdrawal"])]
    sign = np.where(t["txn_type"].eq("Deposit"), 1.0, -1.0)
    return (t["amount"] * sign).groupby([t["client_tier"], t["region"]]).sum()


def main() -> None:
    snap, txns, tiers, regions = load()
    grid = pd.MultiIndex.from_product([tiers, regions], names=["client_tier", "region"])

    frames = []
    for year in YEARS:
        cur = december_balance(snap, year).reindex(grid)
        prior = december_balance(snap, year - 1).reindex(grid)  # empty for 2020 -> NaN
        flows = yearly_net_flows(txns, year).reindex(grid)
        # A blank here would mean a segment with no deposits or withdrawals; the
        # DAX measure returns BLANK there, so stop rather than invent a 0.
        assert flows.notna().all(), f"{year}: a segment has no deposits or withdrawals"
        frame = pd.DataFrame({
            "ending_aum": cur,
            "ending_aum_ly": prior,
            "net_flows": flows,
        }).reset_index()
        frame.insert(0, "year", year)
        frames.append(frame)

    out = pd.concat(frames, ignore_index=True)
    # NaN - anything stays NaN, so 2020 keeps a blank market_change.
    out["market_change"] = out["ending_aum"] - out["ending_aum_ly"] - out["net_flows"]

    assert len(out) == len(YEARS) * len(tiers) * len(regions) == 75, len(out)
    assert not out.duplicated(["year", "client_tier", "region"]).any()
    assert out.loc[out["year"] > 2020, "ending_aum_ly"].notna().all()
    assert out["ending_aum"].notna().all()

    out = out.sort_values(["year", "client_tier", "region"])
    out.to_csv(OUT, index=False, float_format="%.2f")

    y24 = out[out["year"] == 2024]
    print(f"Wrote {OUT.relative_to(HW)}: {len(out)} rows")
    print(
        "2024 firm total: "
        f"ending_aum {y24['ending_aum'].sum():,.2f}  "
        f"ending_aum_ly {y24['ending_aum_ly'].sum():,.2f}  "
        f"net_flows {y24['net_flows'].sum():,.2f}  "
        f"market_change {y24['market_change'].sum():,.2f}"
    )


if __name__ == "__main__":
    main()
