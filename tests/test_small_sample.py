"""Tests for the small-sample p-values and the power of section 10 of docs/METHOD.md."""

from __future__ import annotations

import numpy as np
import pytest
from scipy import stats

from tailrisk.stats import (
    _counts_2d,
    _lr_from_counts,
    cc_null,
    christoffersen_independence,
    conditional_coverage_lr,
    es_null,
    independence_permutation_p,
    kupiec,
    kupiec_exact_p,
    kupiec_power,
    lr_uc_vector,
    mc_p_value,
    transition_counts,
)


def test_lr_uc_vector_matches_kupiec() -> None:
    for x in (0, 3, 50, 75, 119, 5012):
        assert lr_uc_vector(np.array([x]), 5012, 0.99)[0] == pytest.approx(kupiec(x, 5012, 0.99)[0])


def test_kupiec_exact_by_brute_force() -> None:
    n, alpha, x = 200, 0.95, 16
    lr = [kupiec(k, n, alpha)[0] for k in range(n + 1)]
    pmf = stats.binom.pmf(np.arange(n + 1), n, 0.05)
    expected = sum(pmf[k] for k in range(n + 1) if lr[k] >= lr[x] - 1e-12)
    assert kupiec_exact_p(x, n, alpha) == pytest.approx(expected)
    assert kupiec_exact_p(10, 200, 0.95) == pytest.approx(1.0)  # x equals n p: LR = 0


def test_kupiec_exact_close_to_asymptotic_in_large_samples() -> None:
    exact = kupiec_exact_p(65, 5012, 0.99)
    asym = kupiec(65, 5012, 0.99)[1]
    assert exact == pytest.approx(asym, rel=0.25)


def test_kupiec_power_behaves() -> None:
    size = kupiec_power(0.01, 5012, 0.99)
    assert 0.02 < size < 0.09  # discrete test: close to, not exactly, 5 %
    grid = [kupiec_power(q, 5012, 0.99) for q in (0.012, 0.015, 0.02)]
    assert grid == sorted(grid)
    assert kupiec_power(0.02, 250, 0.99) < kupiec_power(0.02, 5012, 0.99)


def test_vectorised_lr_matches_scalar_versions() -> None:
    rng = np.random.default_rng(0)
    h = rng.random((20, 300)) < 0.05
    h[3, 100:110] = True  # one clustered series
    c = _counts_2d(h)
    ind = _lr_from_counts(*c, None)
    cc = _lr_from_counts(*c, 0.05)
    for i in range(h.shape[0]):
        assert transition_counts(h[i]) == tuple(int(v[i]) for v in c)
        assert ind[i] == pytest.approx(christoffersen_independence(h[i])[0], abs=1e-9)
        assert cc[i] == pytest.approx(conditional_coverage_lr(transition_counts(h[i]), 0.95))


def test_mc_p_value_by_hand() -> None:
    null = np.array([0.5, 1.0, 2.0, 3.0])
    assert mc_p_value(null, 2.0) == pytest.approx((1 + 2) / 5)
    assert mc_p_value(null, 10.0) == pytest.approx(1 / 5)


def test_permutation_test_detects_clustering_and_is_reproducible() -> None:
    clustered = np.zeros(2000, dtype=bool)
    clustered[500:520] = True
    assert independence_permutation_p(clustered, 999, seed=1) == pytest.approx(1 / 1000)
    spread = np.zeros(2000, dtype=bool)
    spread[::100] = True
    p1 = independence_permutation_p(spread, 999, seed=1)
    assert p1 > 0.05
    assert p1 == independence_permutation_p(spread, 999, seed=1)


def test_permutation_size_under_the_null() -> None:
    rng = np.random.default_rng(5)
    pvals = [independence_permutation_p(rng.random(1000) < 0.02, 199, seed=i) for i in range(150)]
    assert 0.01 < np.mean(np.array(pvals) < 0.05) < 0.12


def test_cc_and_es_nulls_have_the_right_shape() -> None:
    lr = cc_null(2000, 0.95, 2000, seed=3)
    assert 0.02 < np.mean(lr > stats.chi2.ppf(0.95, 2)) < 0.09
    u, c = es_null(2000, 0.95, 2000, seed=4, lags=5)
    assert abs(u.mean()) < 0.1
    assert u.std() == pytest.approx(1.0, abs=0.08)
    assert c.mean() == pytest.approx(5.0, rel=0.1)
    u2, _ = es_null(2000, 0.95, 2000, seed=4, lags=5)
    np.testing.assert_array_equal(u, u2)


def test_discrete_es_null_is_centred() -> None:
    """Mid-rank null for W = 500: mean of U close to 0 (no mid-rank bias)."""
    u, _ = es_null(5012, 0.99, 1000, seed=6, discrete_window=500)
    assert abs(u.mean()) < 0.1
    assert u.std() == pytest.approx(1.0, abs=0.1)


def test_rejection_regions_and_exact_power() -> None:
    from tailrisk.stats import kupiec_power_upper_share, kupiec_rejection_region

    asym = kupiec_rejection_region(250, 0.99)
    assert 0 in asym  # no exception in 250 days rejects a 99 % VaR (LR = 5.03)
    assert 1 not in asym and 2 not in asym and 3 not in asym
    exact = kupiec_rejection_region(250, 0.99, rule="exact")
    for x in exact:
        assert kupiec_exact_p(int(x), 250, 0.99) <= 0.05
    assert kupiec_power(0.01, 250, 0.99, rule="exact") <= 0.05 + 1e-12  # exact size never above 5 %
    assert kupiec_power_upper_share(0.02, 5012, 0.99) == pytest.approx(1.0, abs=1e-6)
    with pytest.raises(ValueError):
        kupiec_rejection_region(250, 0.99, rule="other")


def test_small_sample_table_wiring() -> None:
    import pandas as pd

    from tailrisk import data
    from tailrisk.backtest import (
        Settings,
        evaluate,
        power_table,
        rolling_forecasts,
        small_sample_table,
    )
    from tailrisk.synthetic import SYNTHETIC_TICKERS, synthetic_prices

    returns = data.simple_returns(synthetic_prices(n_days=400))
    weights = pd.Series([0.4, 0.2, 0.3, 0.1], index=list(SYNTHETIC_TICKERS))
    fc = rolling_forecasts(returns, weights, Settings(window=60, n_sims=500, ewma_init=60))
    methods = ("historical", "normal", "ewma")
    ev = evaluate(fc, methods, (0.95,))
    table = small_sample_table(fc, ev, methods, (0.95,), draws=199)
    assert len(table) == 3
    row = table.set_index("method").loc["normal"]
    assert row["p_uc_asymptotic"] == ev.set_index("method").loc["normal", "p_uc"]
    for col in (
        "p_ind_permutation",
        "p_cc_monte_carlo",
        "p_es_u_monte_carlo",
        "p_es_c_monte_carlo",
    ):
        assert (table[col] >= 1 / 200).all() and (table[col] <= 1).all()
    assert (table["count_ind"] == (table["p_ind_permutation"] * 200).round() - 1).all()
    power = power_table(rates=(0.01, 0.02), sizes=(250,))
    assert power["power_T250"].tolist() == pytest.approx([0.0948, 0.2427], abs=5e-4)
