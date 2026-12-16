from __future__ import annotations

import math

import numpy as np
import pytest
from scipy import integrate, stats

from tailrisk.risk import (
    check_weights,
    historical_var_es,
    monte_carlo_var_es,
    normal_var_es,
    normal_var_es_from_params,
    simulate_portfolio_losses,
    student_t_var_es_from_params,
    tail_index,
)

# --- historical -------------------------------------------------------------------------------


def test_historical_integer_tail_by_hand() -> None:
    losses = np.arange(1.0, 101.0)  # 1, ..., 100
    var, es = historical_var_es(losses, 0.95)
    assert var == 95.0  # k = ceil(100 * 0.95) = 95
    assert es == pytest.approx(np.mean([96, 97, 98, 99, 100]))  # the 5 worst


def test_historical_fractional_tail_by_hand() -> None:
    losses = np.arange(1.0, 11.0)  # n = 10, alpha = 0.85, n * alpha = 8.5, k = 9
    var, es = historical_var_es(losses, 0.85)
    assert var == 9.0
    assert es == pytest.approx((10.0 + 0.5 * 9.0) / 1.5)


def test_historical_ignores_order_and_es_above_var() -> None:
    rng = np.random.default_rng(0)
    x = rng.standard_t(4, size=999)
    for alpha in (0.9, 0.95, 0.99):
        var, es = historical_var_es(x, alpha)
        assert (var, es) == historical_var_es(rng.permutation(x), alpha)
        assert es >= var


def test_tail_index_is_robust_to_float_noise() -> None:
    assert tail_index(500, 0.99) == 495
    assert tail_index(500, 0.95) == 475
    assert tail_index(250, 0.99) == 248  # 247.5 rounded up


def test_historical_converges_to_normal_formula() -> None:
    rng = np.random.default_rng(1)
    r = rng.normal(0.001, 0.01, size=1_000_000)
    for alpha in (0.95, 0.99):
        var, es = historical_var_es(-r, alpha)
        var0, es0 = normal_var_es_from_params(0.001, 0.01, alpha)
        assert var == pytest.approx(var0, rel=0.01)
        assert es == pytest.approx(es0, rel=0.01)


@pytest.mark.parametrize("bad", [[], [1.0, np.nan], [1.0, np.inf]])
def test_historical_rejects_empty_or_missing(bad: list[float]) -> None:
    with pytest.raises(ValueError):
        historical_var_es(bad, 0.95)


@pytest.mark.parametrize("alpha", [0.0, 1.0, -0.5, 1.5])
def test_invalid_level(alpha: float) -> None:
    with pytest.raises(ValueError):
        historical_var_es([1.0, 2.0], alpha)


# --- normal -----------------------------------------------------------------------------------


def test_normal_standard_values() -> None:
    var, es = normal_var_es_from_params(0.0, 1.0, 0.99)
    assert var == pytest.approx(2.326348, abs=1e-6)
    assert es == pytest.approx(2.665214, abs=1e-6)
    var, es = normal_var_es_from_params(0.0, 1.0, 0.95)
    assert var == pytest.approx(1.644854, abs=1e-6)
    assert es == pytest.approx(2.062713, abs=1e-6)


def test_normal_mean_shifts_loss() -> None:
    var, es = normal_var_es_from_params(0.002, 0.01, 0.99)
    assert var == pytest.approx(-0.002 + 0.01 * 2.326348, abs=1e-8)
    assert es == pytest.approx(-0.002 + 0.01 * 2.665214, abs=1e-8)


def test_normal_es_matches_numerical_integral() -> None:
    alpha, mu, sigma = 0.99, 0.0005, 0.012
    var, es = normal_var_es_from_params(mu, sigma, alpha)
    dist = stats.norm(-mu, sigma)  # loss distribution
    tail, _ = integrate.quad(lambda x: x * dist.pdf(x), var, np.inf)
    assert es == pytest.approx(tail / (1 - alpha), rel=1e-7)


def test_normal_from_sample_uses_n_minus_1() -> None:
    r = np.array([0.01, -0.02, 0.005, 0.0, -0.01])
    var, _ = normal_var_es(r, 0.95)
    assert var == pytest.approx(-r.mean() + r.std(ddof=1) * stats.norm.ppf(0.95))


def test_normal_needs_two_points() -> None:
    with pytest.raises(ValueError):
        normal_var_es([0.01], 0.95)


# --- Student t closed form --------------------------------------------------------------------


def test_student_t_es_matches_numerical_integral() -> None:
    alpha, mu, scale, dof = 0.99, 0.0003, 0.008, 5.0
    var, es = student_t_var_es_from_params(mu, scale, dof, alpha)
    dist = stats.t(dof, loc=-mu, scale=scale)
    assert var == pytest.approx(dist.ppf(alpha))
    tail, _ = integrate.quad(lambda x: x * dist.pdf(x), var, np.inf)
    assert es == pytest.approx(tail / (1 - alpha), rel=1e-6)


def test_t_vs_normal_same_std_as_stated_in_method() -> None:
    """METHOD.md: with the same std, t(5) VaR is below normal at 95 % and above at 99 %."""
    scale = math.sqrt(3 / 5)
    t95, _ = student_t_var_es_from_params(0.0, scale, 5.0, 0.95)
    t99, _ = student_t_var_es_from_params(0.0, scale, 5.0, 0.99)
    assert t95 == pytest.approx(1.561, abs=1e-3)
    assert t99 == pytest.approx(2.606, abs=1e-3)


# --- weights and portfolio --------------------------------------------------------------------


@pytest.mark.parametrize(
    "weights",
    [[0.5, 0.4], [0.5, 0.5, 0.1], [np.nan, 1.0], [[0.5, 0.5]]],
)
def test_invalid_weights(weights: list[float]) -> None:
    with pytest.raises(ValueError):
        check_weights(weights, 2)


def test_hand_portfolio_historical_var() -> None:
    """Two funds, five days, 50/50: losses computed by hand."""
    r = np.array([[0.02, 0.00], [-0.04, 0.02], [0.00, -0.02], [-0.06, -0.02], [0.01, 0.01]])
    losses = -(r @ np.array([0.5, 0.5]))  # -0.01, 0.01, 0.01, 0.04, -0.01
    np.testing.assert_allclose(losses, [-0.01, 0.01, 0.01, 0.04, -0.01])
    var, es = historical_var_es(losses, 0.8)  # n * alpha = 4, k = 4 -> 2nd largest
    assert var == pytest.approx(0.01)
    assert es == pytest.approx(0.04)  # average of the single worst loss


# --- Monte Carlo ------------------------------------------------------------------------------


def _toy_returns(seed: int = 3, n: int = 600) -> np.ndarray:
    rng = np.random.default_rng(seed)
    cov = np.array([[1.0, 0.5, -0.2], [0.5, 1.5, 0.0], [-0.2, 0.0, 0.5]]) * 1e-4
    return rng.multivariate_normal([0.0005, 0.0002, 0.0001], cov, size=n)


def test_mc_is_reproducible_with_the_same_seed() -> None:
    x, w = _toy_returns(), np.array([0.5, 0.3, 0.2])
    a = monte_carlo_var_es(x, w, (0.95, 0.99), 5000, np.random.default_rng([1, 2]), 5.0)
    b = monte_carlo_var_es(x, w, (0.95, 0.99), 5000, np.random.default_rng([1, 2]), 5.0)
    c = monte_carlo_var_es(x, w, (0.95, 0.99), 5000, np.random.default_rng([1, 3]), 5.0)
    assert a == b
    assert a != c


def test_mc_normal_converges_to_normal_formula() -> None:
    x, w = _toy_returns(), np.array([0.5, 0.3, 0.2])
    port = x @ w
    out = monte_carlo_var_es(x, w, (0.95, 0.99), 400_000, np.random.default_rng(11), None)
    for alpha in (0.95, 0.99):
        exact = normal_var_es(port, alpha)
        assert out[alpha][0] == pytest.approx(exact[0], rel=0.01)
        assert out[alpha][1] == pytest.approx(exact[1], rel=0.01)


def test_mc_t_converges_to_closed_form() -> None:
    x, w = _toy_returns(), np.array([0.5, 0.3, 0.2])
    port = x @ w
    scale = port.std(ddof=1) * math.sqrt(3 / 5)
    out = monte_carlo_var_es(x, w, (0.95, 0.99), 400_000, np.random.default_rng(12), 5.0)
    for alpha in (0.95, 0.99):
        var, es = student_t_var_es_from_params(port.mean(), scale, 5.0, alpha)
        assert out[alpha][0] == pytest.approx(var, rel=0.01)
        assert out[alpha][1] == pytest.approx(es, rel=0.015)


def test_mc_t_simulated_variance_matches_sample() -> None:
    x, w = _toy_returns(), np.array([1.0, 0.0, 0.0])
    sims = simulate_portfolio_losses(x, w, 400_000, np.random.default_rng(5), 5.0)
    assert sims.std() == pytest.approx(x[:, 0].std(ddof=1), rel=0.02)


def test_mc_rejects_bad_inputs() -> None:
    rng = np.random.default_rng(0)
    x = _toy_returns()
    with pytest.raises(ValueError):
        simulate_portfolio_losses(x, [0.5, 0.5, 0.5], 10, rng, 5.0)
    with pytest.raises(ValueError):
        simulate_portfolio_losses(x, [0.5, 0.3, 0.2], 10, rng, 2.0)
    with pytest.raises(ValueError):
        simulate_portfolio_losses(x[:1], [0.5, 0.3, 0.2], 10, rng, 5.0)
    with pytest.raises(np.linalg.LinAlgError):
        flat = np.column_stack([x[:, 0], x[:, 0], x[:, 1]])  # singular covariance
        simulate_portfolio_losses(flat, [0.5, 0.3, 0.2], 10, rng, 5.0)
