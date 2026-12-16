"""One-day VaR and Expected Shortfall.

Convention: inputs are losses (L = -return) or returns as stated; VaR and ES are returned as
positive losses, as a fraction of portfolio value.
"""

from __future__ import annotations

import math
from collections.abc import Sequence

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy import stats

FloatArray = NDArray[np.float64]


def check_level(alpha: float) -> None:
    """Raise if the confidence level is not strictly between 0 and 1."""
    if not 0.0 < alpha < 1.0:
        raise ValueError(f"confidence level must be in (0, 1), got {alpha}")


def _clean_1d(values: ArrayLike, name: str, min_len: int) -> FloatArray:
    x = np.asarray(values, dtype=np.float64)
    if x.ndim != 1:
        raise ValueError(f"{name} must be one-dimensional")
    if x.size < min_len:
        raise ValueError(f"{name} needs at least {min_len} observations, got {x.size}")
    if not np.all(np.isfinite(x)):
        raise ValueError(f"{name} contains missing or infinite values")
    return x


def tail_index(n: int, alpha: float) -> int:
    """k = ceil(n * alpha), the rank of the VaR among the sorted losses (1-based).

    n * alpha is rounded to 9 decimals first so that, for example, 500 * 0.99 counts as 495
    and not as 495.00000000000006.
    """
    check_level(alpha)
    return math.ceil(round(n * alpha, 9))


def historical_var_es(losses: ArrayLike, alpha: float) -> tuple[float, float]:
    """Empirical VaR and ES of a sample of losses.

    VaR = L_(k) with k = ceil(n * alpha) (the smallest l with empirical CDF >= alpha).
    ES follows Acerbi and Tasche (2002): the average of the worst (1 - alpha) share of the
    sample, with a fractional weight on L_(k) when n * alpha is not an integer.
    """
    x = np.sort(_clean_1d(losses, "losses", 1))
    n = x.size
    k = tail_index(n, alpha)
    var = float(x[k - 1])
    na = round(n * alpha, 9)
    tail_sum = float(x[k:].sum()) + (k - na) * var
    es = tail_sum / (n * (1.0 - alpha))
    return var, es


def normal_var_es_from_params(mean_return: float, std: float, alpha: float) -> tuple[float, float]:
    """VaR and ES of the loss L = -R when R is normal with the given mean and std."""
    check_level(alpha)
    if not std >= 0.0:
        raise ValueError("standard deviation must be non-negative")
    z = float(stats.norm.ppf(alpha))
    var = -mean_return + std * z
    es = -mean_return + std * float(stats.norm.pdf(z)) / (1.0 - alpha)
    return var, es


def normal_var_es(returns: ArrayLike, alpha: float) -> tuple[float, float]:
    """Parametric VaR and ES under normal returns, with the sample mean and std (n - 1)."""
    r = _clean_1d(returns, "returns", 2)
    return normal_var_es_from_params(float(r.mean()), float(r.std(ddof=1)), alpha)


def student_t_var_es_from_params(
    mean_return: float, scale: float, dof: float, alpha: float
) -> tuple[float, float]:
    """VaR and ES of L = -R when R = mean + scale * T with T standard Student t (dof > 1)."""
    check_level(alpha)
    if dof <= 1.0:
        raise ValueError("ES needs more than 1 degree of freedom")
    q = float(stats.t.ppf(alpha, dof))
    var = -mean_return + scale * q
    es_std = float(stats.t.pdf(q, dof)) / (1.0 - alpha) * (dof + q * q) / (dof - 1.0)
    return var, -mean_return + scale * es_std


def check_weights(weights: ArrayLike, n_assets: int) -> FloatArray:
    """Weights must be finite, one per asset and sum to 1 (long-only is not required)."""
    w = np.asarray(weights, dtype=np.float64)
    if w.ndim != 1 or w.size != n_assets:
        raise ValueError(f"expected {n_assets} weights, got shape {w.shape}")
    if not np.all(np.isfinite(w)):
        raise ValueError("weights contain missing or infinite values")
    if not math.isclose(float(w.sum()), 1.0, abs_tol=1e-9):
        raise ValueError(f"weights must sum to 1, got {w.sum():.12f}")
    return w


def simulate_portfolio_losses(
    asset_returns: ArrayLike,
    weights: ArrayLike,
    n_sims: int,
    rng: np.random.Generator,
    dof: float | None,
) -> FloatArray:
    """Simulate one-day portfolio losses from the window's mean vector and covariance.

    dof=None draws multivariate normal returns; otherwise multivariate Student t with `dof`
    degrees of freedom and scale matrix Sigma * (dof - 2) / dof, so that the covariance of the
    simulated returns equals the sample covariance Sigma.
    """
    x = np.asarray(asset_returns, dtype=np.float64)
    if x.ndim != 2 or x.shape[0] < 2:
        raise ValueError("asset_returns must be a (n >= 2, d) array")
    if not np.all(np.isfinite(x)):
        raise ValueError("asset_returns contains missing or infinite values")
    if n_sims < 1:
        raise ValueError("n_sims must be positive")
    w = check_weights(weights, x.shape[1])
    mu = x.mean(axis=0)
    cov = np.atleast_2d(np.cov(x, rowvar=False, ddof=1))
    chol = np.linalg.cholesky(cov)  # raises LinAlgError if cov is not positive definite
    z = rng.standard_normal((n_sims, x.shape[1])) @ chol.T
    if dof is not None:
        if dof <= 2.0:
            raise ValueError("the t covariance needs more than 2 degrees of freedom")
        mixing = np.sqrt(rng.chisquare(dof, size=n_sims) / dof)
        z = z * math.sqrt((dof - 2.0) / dof) / mixing[:, None]
    sims: FloatArray = -((mu + z) @ w)
    return sims


def monte_carlo_var_es(
    asset_returns: ArrayLike,
    weights: ArrayLike,
    levels: Sequence[float],
    n_sims: int,
    rng: np.random.Generator,
    dof: float | None,
) -> dict[float, tuple[float, float]]:
    """Monte Carlo VaR and ES for several levels from one set of simulated losses."""
    losses = simulate_portfolio_losses(asset_returns, weights, n_sims, rng, dof)
    return {alpha: historical_var_es(losses, alpha) for alpha in levels}


# --- Extensions (docs/METHOD.md section 9) ------------------------------------------------------


def ewma_variance(returns: ArrayLike, lam: float, init_var: float) -> FloatArray:
    """RiskMetrics recursion. Element i is the variance forecast for day i, known at the close
    of day i - 1: s2[0] = init_var, s2[i + 1] = lam * s2[i] + (1 - lam) * r[i]^2.
    The result has len(returns) + 1 elements; the last one is the forecast for the next day.
    """
    r = _clean_1d(returns, "returns", 1)
    if not 0.0 < lam < 1.0:
        raise ValueError("lambda must be in (0, 1)")
    if not init_var > 0.0:
        raise ValueError("the starting variance must be positive")
    s2 = np.empty(r.size + 1)
    s2[0] = init_var
    for i in range(r.size):
        s2[i + 1] = lam * s2[i] + (1.0 - lam) * r[i] * r[i]
    return s2


def fhs_var_es(
    window_returns: ArrayLike, window_sigmas: ArrayLike, sigma_next: float, alpha: float
) -> tuple[float, float]:
    """Filtered historical simulation: rescale each window return by sigma_next / its own
    sigma, then read VaR and ES from the rescaled losses with the historical formulas."""
    r = _clean_1d(window_returns, "window_returns", 1)
    sig = _clean_1d(window_sigmas, "window_sigmas", r.size)
    if sig.size != r.size or not np.all(sig > 0) or not sigma_next > 0:
        raise ValueError("sigmas must be positive and match the returns")
    return historical_var_es(-(sigma_next * r / sig), alpha)
