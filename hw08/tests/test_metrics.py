"""Tests for wildcat/metrics.py against the Assignment 6 verified values.

Expected values come from hw06/reports/measure_reconciliation.csv (Power BI = pandas, 83/83)
and hw07/reports/kpi_reconciliation.csv (48/48). Run from the hw08/ folder:  pytest -q
"""

import math

import pytest

from wildcat import data, metrics

CENT = 0.01       # currency tolerance (same as Assignment 6)
RATIO = 1e-4      # ratio tolerance
BPS = 1e-3        # basis-point tolerance


@pytest.fixture(scope="module")
def monthly():
    """The monthly table, built once for all tests."""
    return data.build_monthly(data.load_tables())


@pytest.fixture(scope="module")
def y2024(monthly):
    """All 2024 rows (firm level: all tiers, all regions)."""
    return monthly[monthly["year"] == 2024]


def test_monthly_table_shape(monthly):
    """The monthly table is 60 months x 3 tiers x 25 advisors = 4,500 unique rows, no blanks."""
    assert len(monthly) == 4_500
    assert not monthly.duplicated(subset=["month", "client_tier", "advisor_id"]).any()
    assert monthly.isna().sum().sum() == 0


def test_firm_2024_kpis(y2024):
    """2024 firm-level KPIs (ICE 13 Checkpoint 2b values; Ending AUM, Fee Yield and clients from the A6 reconciliation).

    Total Fees has no row of its own in my A6 export, so it is tied two ways: Fee Yield (A6-verified
    43.154344 bps) x 2024 snapshot AUM / 120,000 = $48,714,005.93, and the ICE 12 checkpoint
    (HNW 2024 Total Fees $13.88M, firm rate 45.53 bps).
    """
    assert metrics.ending_aum(y2024) == pytest.approx(12_729_572_078.86, abs=CENT)
    assert metrics.total_fees(y2024) == pytest.approx(48_714_005.93, abs=CENT)
    assert metrics.net_flows(y2024) == pytest.approx(77_513_055.26, abs=CENT)
    assert metrics.effective_fee_rate_bps(y2024) == pytest.approx(45.5323, abs=BPS)
    assert metrics.fee_yield_bps(y2024) == pytest.approx(43.154344109041, abs=BPS)
    assert metrics.ending_clients(y2024) == 2_325
    hnw_fees = metrics.total_fees(y2024[y2024["client_tier"] == "HNW"])
    assert hnw_fees == pytest.approx(13.88e6, abs=0.005e6)  # ICE 12 checkpoint, shown as $13.88M


def test_growth_split_2024(monthly):
    """Assignment 7 Page 1 cards: AUM LY, YoY, Market Change and Organic Growth for 2024."""
    g = metrics.growth_split(monthly, 2024)
    assert g["ending_aum_ly"] == pytest.approx(10_644_971_737.00, abs=CENT)
    assert g["aum_yoy_pct"] == pytest.approx(0.195829579764, abs=RATIO)
    assert g["market_change"] == pytest.approx(2_007_087_286.60, abs=CENT)
    assert g["organic_growth_rate"] == pytest.approx(0.007281659095, abs=RATIO)
    # the split adds back up: net flows + market change = AUM change
    assert g["net_flows"] + g["market_change"] == pytest.approx(g["aum_change"], abs=CENT)


def test_negative_market_year_2022(monthly):
    """2022 AUM fell 7.01%, so Market Change is negative (and money() shows the sign first)."""
    g = metrics.growth_split(monthly, 2022)
    assert g["aum_yoy_pct"] == pytest.approx(-0.07014200632, abs=RATIO)
    assert g["market_change"] < 0
    assert metrics.money(g["market_change"]) == "-$777.7M"


def test_segment_hnw_2024(monthly):
    """Assignment 7 Page 2 (HNW, 2024): AUM, clients, fee yield, alpha and signal."""
    hnw = monthly[monthly["client_tier"] == "HNW"]
    cur = hnw[hnw["year"] == 2024]
    assert metrics.ending_aum(cur) == pytest.approx(2_548_521_154.33, abs=CENT)
    assert metrics.ending_clients(cur) == 687
    assert metrics.fee_yield_bps(cur) == pytest.approx(61.385719579402, abs=BPS)
    assert metrics.weighted_alpha(cur) == pytest.approx(0.013988042827, abs=RATIO)
    assert metrics.alpha_signal(metrics.weighted_alpha(cur)) == "In line"
    g = metrics.growth_split(hnw, 2024)
    assert g["market_change"] == pytest.approx(393_139_597.65, abs=CENT)
    assert g["net_flows"] == pytest.approx(25_227_406.26, abs=CENT)


def test_segment_region_northeast_2024(monthly):
    """Assignment 7 region bar: Northeast 2024 growth split."""
    ne = monthly[monthly["region"] == "Northeast"]
    g = metrics.growth_split(ne, 2024)
    assert g["ending_aum"] == pytest.approx(4_530_738_631.38, abs=CENT)
    assert g["net_flows"] == pytest.approx(32_200_393.44, abs=CENT)
    assert g["market_change"] == pytest.approx(703_081_496.10, abs=CENT)


def test_trap_ending_aum_is_not_sum_of_months(monthly, y2024):
    """Trap: AUM is a balance. Summing monthly AUM gives the naive (wrong) totals, not Ending AUM."""
    naive_all = monthly["ending_aum"].sum()
    assert naive_all == pytest.approx(566_681_084_542.48, abs=CENT)  # Assignment 6 "AUM (naive SUM)"
    assert metrics.ending_aum(monthly) == pytest.approx(12_729_572_078.86, abs=CENT)
    assert metrics.ending_aum(y2024) != pytest.approx(y2024["ending_aum"].sum(), rel=0.01)
    assert y2024["ending_aum"].sum() / metrics.ending_aum(y2024) > 10  # ~12 months stacked up


def test_first_year_has_no_prior_year(monthly):
    """2020 is the first year: LY, YoY, Market Change and Organic Growth are NaN (no prior year), not 0."""
    g = metrics.growth_split(monthly, 2020)
    assert g["ending_aum"] == pytest.approx(8_130_190_789.37, abs=CENT)
    for key in ["ending_aum_ly", "aum_yoy_pct", "market_change", "organic_growth_rate"]:
        assert math.isnan(g[key]), key
    assert metrics.money(g["market_change"]) == "n/a"


def test_alpha_excludes_suspect_returns(monthly):
    """Retail 2024 alpha is 2.40% with suspect returns excluded (7.62% if they were included)."""
    retail = monthly[(monthly["client_tier"] == "Retail") & (monthly["year"] == 2024)]
    alpha = metrics.weighted_alpha(retail)
    assert alpha == pytest.approx(0.024041008924, abs=RATIO)
    assert metrics.alpha_signal(alpha) == "Outperforming"
    # 2023 firm: "In line" excluding suspects (it would flip to "Outperforming" if they were included)
    a2023 = metrics.weighted_alpha(monthly[monthly["year"] == 2023])
    assert a2023 == pytest.approx(0.017689047136, abs=RATIO)
    assert metrics.alpha_signal(a2023) == "In line"


def test_alpha_signal_thresholds():
    """Alpha Signal boundaries: exactly +/-2% count as Outperforming / Lagging; missing is n/a."""
    assert metrics.alpha_signal(0.02) == "Outperforming"
    assert metrics.alpha_signal(-0.02) == "Lagging"
    assert metrics.alpha_signal(0.0199) == "In line"
    assert metrics.alpha_signal(float("nan")) == "n/a"


def test_money_format():
    """money(): sign first for negatives, n/a for missing, B/M/K units."""
    assert metrics.money(12_729_572_078.86) == "$12.73B"
    assert metrics.money(77_513_055.26) == "$77.5M"
    assert metrics.money(-1_234_567) == "-$1.2M"
    assert metrics.money(512_000) == "$512K"
    assert metrics.money(float("nan")) == "n/a"
    assert metrics.money(None) == "n/a"


def test_empty_selection_returns_nan(monthly):
    """An empty filter selection returns NaN for balances and rates (the app shows a warning)."""
    empty = monthly[monthly["region"] == "Nowhere"]
    assert math.isnan(metrics.ending_aum(empty))
    assert math.isnan(metrics.effective_fee_rate_bps(empty))
    assert math.isnan(metrics.weighted_alpha(empty))


def test_client_balances_tie_to_ending_aum(monthly):
    """Client-level tables use clients on the last snapshot month, so their balances add up to Ending AUM every year.

    2023 is the trap: 162 clients left before Dec 2023; taking each client's own last snapshot
    would add $358.7M of old balances (found in the Claude Code review).
    """
    clients = data.client_snapshots(data.load_tables())
    for year in range(2020, 2025):
        rows = clients[clients["year"] == year]
        on_last = metrics.clients_at_last_month(rows)
        expected = metrics.ending_aum(monthly[monthly["year"] == year])
        assert on_last["aum"].sum() == pytest.approx(expected, abs=CENT), year
        assert len(on_last) == metrics.ending_clients(monthly[monthly["year"] == year]), year
    per_client_last = clients[clients["year"] == 2023].sort_values("month").groupby("client_id").tail(1)
    assert per_client_last["aum"].sum() - 10_644_971_737.00 == pytest.approx(358.7e6, abs=0.1e6)
