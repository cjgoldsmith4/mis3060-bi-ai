"""KPI functions for the HW8 app: plain pandas, no Streamlit.

Each function takes an already-filtered monthly table (from data.build_monthly) and returns
one number, mirroring the Assignment 6 DAX measures behind the Assignment 7 report.
Business rules: AUM is a balance (last month in the selection, never summed across months);
flows and fees are summed; rates are recomputed from sums; net flows = Deposits - Withdrawals.
"""
import math

NAN = float("nan")

# Alpha Signal thresholds, the same as the Assignment 6 DAX measure.
ALPHA_OUTPERFORM = 0.02   # +2.00% or more -> "Outperforming"
ALPHA_LAG = -0.02         # -2.00% or less -> "Lagging"


def _last_month(df):
    """Latest month in df that has AUM above 0, or None."""
    with_aum = df[df["ending_aum"] > 0]
    return None if with_aum.empty else with_aum["month"].max()


def ending_aum(df):
    """Sum of AUM in the last month of df that has AUM (a balance, never summed across months); 0 if none."""
    last = _last_month(df)
    return 0.0 if last is None else float(df.loc[df["month"] == last, "ending_aum"].sum())


def ending_clients(df):
    """Number of clients with a snapshot in the last month of df that has AUM."""
    last = _last_month(df)
    return 0 if last is None else int(df.loc[df["month"] == last, "clients"].sum())


def total_fees(df):
    """Sum of fee amounts."""
    return float(df["fees"].sum())


def net_flows(df):
    """Deposits minus withdrawals, summed."""
    return float(df["net_flows"].sum())


def effective_fee_rate_bps(df):
    """Fees x 12 x 10,000 / sum of fee basis (aum_basis), from sums; NaN if the basis is 0."""
    basis = df["fee_basis"].sum()
    return NAN if basis == 0 else float(df["fees"].sum() * 12 * 10_000 / basis)


def fee_yield_bps(df):
    """Fees x 12 x 10,000 / sum of monthly AUM (Assignment 6 Fee Yield); NaN if there is no AUM."""
    aum = df["ending_aum"].sum()
    return NAN if aum == 0 else float(df["fees"].sum() * 12 * 10_000 / aum)


def growth_split(df, year):
    """Ending AUM, Ending AUM LY, AUM YoY %, Net Flows, Market Change and Organic Growth for `year`; LY items NaN in the first year."""
    cur, prev = df[df["year"] == year], df[df["year"] == year - 1]
    aum, flows = ending_aum(cur), net_flows(cur)
    aum_ly = ending_aum(prev) if not prev.empty else 0.0
    if aum_ly == 0:
        aum_ly = yoy = market = organic = NAN
    else:
        yoy = aum / aum_ly - 1
        market = (aum - aum_ly) - flows
        organic = flows / aum_ly
    return {"ending_aum": aum, "ending_aum_ly": aum_ly, "aum_yoy": yoy,
            "net_flows": flows, "market_change": market, "organic_growth": organic}


def weighted_alpha(df):
    """AUM-weighted YTD alpha at the last month = alpha_num / alpha_den, suspect returns excluded; NaN if none."""
    last = _last_month(df)
    if last is None:
        return NAN
    rows = df[df["month"] == last]
    den = rows["alpha_den"].sum()
    return NAN if den == 0 else float(rows["alpha_num"].sum() / den)


def alpha_signal(alpha):
    """'Outperforming' at >= +2%, 'Lagging' at <= -2%, otherwise 'In line'; '' when alpha is NaN."""
    if alpha is None or (isinstance(alpha, float) and math.isnan(alpha)):
        return ""
    if alpha >= ALPHA_OUTPERFORM:
        return "Outperforming"
    if alpha <= ALPHA_LAG:
        return "Lagging"
    return "In line"


def money(x):
    """Format dollars as $12.73B, $48.7M or $512K; negatives as -$1.2M; NaN or None as n/a."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "n/a"
    sign = "-" if x < 0 else ""
    x = abs(x)
    if x >= 1e9:
        return f"{sign}${x / 1e9:.2f}B"
    if x >= 1e6:
        return f"{sign}${x / 1e6:.1f}M"
    return f"{sign}${x / 1e3:.0f}K"


def pct(x, digits=2):
    """Format a ratio as a percent (0.0073 -> 0.73%); NaN as n/a."""
    if x is None or (isinstance(x, float) and math.isnan(x)):
        return "n/a"
    return f"{x:.{digits}%}"
