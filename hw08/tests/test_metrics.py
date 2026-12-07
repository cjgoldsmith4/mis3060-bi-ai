"""Tests for wildcat/metrics.py against the Assignment 6 / Assignment 7 verified values.

Run from the hw08 folder:  pytest -q
Expected values come from hw06/reports/measure_reconciliation.csv and
hw07/reports/kpi_reconciliation.csv (Power BI and pandas agreed on every one).
"""
import math

import pytest

from wildcat import data
from wildcat import metrics as M


@pytest.fixture(scope="module")
def monthly():
    return data.build_monthly(data.load_tables())


def year(df, y):
    return df[df["year"] == y]


def test_monthly_table_shape(monthly):
    assert monthly.shape == (4500, 13)
    assert not monthly.duplicated(["month", "client_tier", "advisor_id"]).any()


def test_2024_firm_kpis(monthly):
    """ICE 13 Checkpoint 2b and Assignment 6: Ending AUM, Total Fees, Net Flows, fee rate."""
    y = year(monthly, 2024)
    assert M.ending_aum(y) == pytest.approx(12_729_572_078.86, abs=0.01)
    assert M.total_fees(y) == pytest.approx(48_714_005.93, abs=0.01)
    assert M.net_flows(y) == pytest.approx(77_513_055.26, abs=0.01)
    assert round(M.effective_fee_rate_bps(y), 1) == 45.5
    assert M.money(M.ending_aum(y)) == "$12.73B"


def test_2024_growth_split(monthly):
    """Assignment 7 Page 1 cards: Market Change and Organic Growth."""
    g = M.growth_split(monthly, 2024)
    assert g["ending_aum_ly"] == pytest.approx(10_644_971_737.00, abs=0.01)
    assert g["aum_yoy"] == pytest.approx(0.1958295798, abs=1e-9)
    assert g["market_change"] == pytest.approx(2_007_087_286.60, abs=0.01)
    assert g["organic_growth"] == pytest.approx(0.0072816591, abs=1e-9)


def test_2024_hnw_segment(monthly):
    """One tier: HNW 2024 from the Assignment 7 reconciliation."""
    hnw = monthly[monthly["client_tier"] == "HNW"]
    g = M.growth_split(hnw, 2024)
    assert g["ending_aum"] == pytest.approx(2_548_521_154.33, abs=0.01)
    assert g["net_flows"] == pytest.approx(25_227_406.26, abs=0.01)
    assert g["market_change"] == pytest.approx(393_139_597.65, abs=0.01)


def test_2024_northeast_region(monthly):
    """One region: Northeast 2024 from the Assignment 7 reconciliation."""
    ne = monthly[monthly["region"] == "Northeast"]
    g = M.growth_split(ne, 2024)
    assert g["ending_aum"] == pytest.approx(4_530_738_631.38, abs=0.01)
    assert g["market_change"] == pytest.approx(703_081_496.10, abs=0.01)


def test_uhnw_page2_cards(monthly):
    """Assignment 7 Page 2 (Segment Detail, UHNW 2024): clients, fee yield, alpha, signal."""
    u = year(monthly[monthly["client_tier"] == "UHNW"], 2024)
    assert M.ending_clients(u) == 244
    assert M.fee_yield_bps(u) == pytest.approx(36.1422128493, abs=1e-6)
    assert M.weighted_alpha(u) == pytest.approx(0.0140966253, abs=1e-9)
    assert M.alpha_signal(M.weighted_alpha(u)) == "In line"


def test_weighted_alpha_excludes_suspect_returns(monthly):
    """2024 firm alpha is 1.45% with suspect rows removed; Retail 2024 reads Outperforming."""
    assert M.weighted_alpha(year(monthly, 2024)) == pytest.approx(0.0144799468, abs=1e-9)
    retail = year(monthly[monthly["client_tier"] == "Retail"], 2024)
    assert M.alpha_signal(M.weighted_alpha(retail)) == "Outperforming"


def test_trap_ending_aum_is_not_sum_of_months(monthly):
    """Trap: adding 12 monthly balances gives ~$135.5B, not the $12.73B balance."""
    y = year(monthly, 2024)
    naive = y["ending_aum"].sum()
    assert naive > 130e9
    assert M.ending_aum(y) != pytest.approx(naive)
    assert M.ending_aum(y) == pytest.approx(y.loc[y["month"] == y["month"].max(), "ending_aum"].sum())


def test_first_year_has_no_prior_year(monthly):
    """2020 is the first year: LY, YoY, Market Change and Organic Growth are NaN, not zero."""
    g = M.growth_split(monthly, 2020)
    assert g["ending_aum"] == pytest.approx(8_130_190_789.37, abs=0.01)
    for key in ("ending_aum_ly", "aum_yoy", "market_change", "organic_growth"):
        assert math.isnan(g[key])


def test_money_format():
    """Negatives show the sign first; NaN shows n/a."""
    assert M.money(48_714_005.93) == "$48.7M"
    assert M.money(-777_700_000) == "-$777.7M"
    assert M.money(512_000) == "$512K"
    assert M.money(float("nan")) == "n/a"
