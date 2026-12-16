"""Coverage tests for VaR exceptions: Kupiec (1995) and Christoffersen (1998)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import ArrayLike
from scipy import stats
from scipy.special import xlogy

from tailrisk.risk import check_level


@dataclass(frozen=True)
class Coverage:
    """Exception counts and the three likelihood-ratio tests."""

    n: int
    exceptions: int
    expected: float
    rate: float
    lr_uc: float
    p_uc: float
    n00: int
    n01: int
    n10: int
    n11: int
    lr_ind: float
    p_ind: float
    lr_cc: float
    p_cc: float


def _loglik(failures: int, successes: int, prob: float) -> float:
    """log[(1 - prob)^successes * prob^failures], with 0 * log 0 = 0."""
    return float(xlogy(successes, 1.0 - prob) + xlogy(failures, prob))


def kupiec(exceptions: int, n: int, alpha: float) -> tuple[float, float]:
    """Unconditional coverage LR statistic and p-value (chi-squared, 1 df)."""
    check_level(alpha)
    if n < 1:
        raise ValueError("need at least one forecast")
    if not 0 <= exceptions <= n:
        raise ValueError("exceptions must be between 0 and n")
    p = 1.0 - alpha
    pi_hat = exceptions / n
    lr = -2.0 * (
        _loglik(exceptions, n - exceptions, p) - _loglik(exceptions, n - exceptions, pi_hat)
    )
    lr = max(lr, 0.0)  # remove -1e-16 rounding noise
    return lr, float(stats.chi2.sf(lr, df=1))


def transition_counts(hits: ArrayLike) -> tuple[int, int, int, int]:
    """Counts n00, n01, n10, n11 of consecutive (yesterday, today) exception states."""
    h = np.asarray(hits)
    if h.ndim != 1:
        raise ValueError("hits must be one-dimensional")
    if not np.isin(h, (0, 1)).all():
        raise ValueError("hits must contain only 0/1 or booleans")
    h = h.astype(np.int64)
    prev, curr = h[:-1], h[1:]
    n00 = int(np.sum((prev == 0) & (curr == 0)))
    n01 = int(np.sum((prev == 0) & (curr == 1)))
    n10 = int(np.sum((prev == 1) & (curr == 0)))
    n11 = int(np.sum((prev == 1) & (curr == 1)))
    return n00, n01, n10, n11


def christoffersen_independence(hits: ArrayLike) -> tuple[float, float, tuple[int, int, int, int]]:
    """Independence LR statistic, p-value (chi-squared, 1 df) and transition counts.

    Under the alternative, today's exception probability depends on yesterday's state
    (pi_01 after a quiet day, pi_11 after an exception). Terms with a zero count drop out,
    which covers samples with no exception, with only exceptions, or with no transition
    leaving one of the states.
    """
    n00, n01, n10, n11 = transition_counts(hits)
    total = n00 + n01 + n10 + n11
    if total < 1:
        raise ValueError("need at least two observations")
    pi_1 = (n01 + n11) / total
    pi_01 = n01 / (n00 + n01) if n00 + n01 > 0 else 0.0
    pi_11 = n11 / (n10 + n11) if n10 + n11 > 0 else 0.0
    restricted = _loglik(n01 + n11, n00 + n10, pi_1)
    unrestricted = _loglik(n01, n00, pi_01) + _loglik(n11, n10, pi_11)
    lr = max(-2.0 * (restricted - unrestricted), 0.0)
    return lr, float(stats.chi2.sf(lr, df=1)), (n00, n01, n10, n11)


def conditional_coverage_lr(counts: tuple[int, int, int, int], alpha: float) -> float:
    """Exact conditional-coverage LR on the T - 1 transitions (chi-squared, 2 df).

    Null: every day has exception probability 1 - alpha whatever the day before.
    Alternative: pi_01 after a quiet day, pi_11 after an exception.
    """
    check_level(alpha)
    n00, n01, n10, n11 = counts
    p = 1.0 - alpha
    pi_01 = n01 / (n00 + n01) if n00 + n01 > 0 else 0.0
    pi_11 = n11 / (n10 + n11) if n10 + n11 > 0 else 0.0
    null = _loglik(n01 + n11, n00 + n10, p)
    alternative = _loglik(n01, n00, pi_01) + _loglik(n11, n10, pi_11)
    return max(-2.0 * (null - alternative), 0.0)


def coverage(hits: ArrayLike, alpha: float) -> Coverage:
    """Kupiec, Christoffersen independence and conditional coverage for one exception series."""
    h = np.asarray(hits)
    if h.ndim != 1 or h.size < 2:
        raise ValueError("need a one-dimensional series of at least two forecasts")
    n = int(h.size)
    x = int(np.sum(h.astype(np.int64)))
    lr_uc, p_uc = kupiec(x, n, alpha)
    lr_ind, p_ind, (n00, n01, n10, n11) = christoffersen_independence(h)
    lr_cc = conditional_coverage_lr((n00, n01, n10, n11), alpha)
    return Coverage(
        n=n,
        exceptions=x,
        expected=n * (1.0 - alpha),
        rate=x / n,
        lr_uc=lr_uc,
        p_uc=p_uc,
        n00=n00,
        n01=n01,
        n10=n10,
        n11=n11,
        lr_ind=lr_ind,
        p_ind=p_ind,
        lr_cc=lr_cc,
        p_cc=float(stats.chi2.sf(lr_cc, df=2)),
    )


# --- Extensions (docs/METHOD.md section 9) ------------------------------------------------------


def clopper_pearson(exceptions: int, n: int, confidence: float = 0.95) -> tuple[float, float]:
    """Exact (Clopper-Pearson) confidence interval for a binomial rate."""
    if n < 1 or not 0 <= exceptions <= n:
        raise ValueError("need 0 <= exceptions <= n and n >= 1")
    a = 1.0 - confidence
    low = 0.0 if exceptions == 0 else float(stats.beta.ppf(a / 2, exceptions, n - exceptions + 1))
    high = (
        1.0 if exceptions == n else float(stats.beta.ppf(1 - a / 2, exceptions + 1, n - exceptions))
    )
    return low, high


@dataclass(frozen=True)
class EsTest:
    """Du and Escanciano (2017) backtests of the tail beyond the VaR."""

    mean_h: float
    expected_h: float
    u_stat: float
    p_u: float
    c_stat: float
    p_c: float
    lags: int


def cumulative_violations(pit: ArrayLike, alpha: float) -> np.ndarray:
    """H(t) = (p - u(t)) / p if u(t) <= p else 0, with p = 1 - alpha."""
    check_level(alpha)
    u = np.asarray(pit, dtype=np.float64)
    if u.ndim != 1 or not np.all((u >= 0) & (u <= 1)):
        raise ValueError("PIT values must be a one-dimensional series in [0, 1]")
    p = 1.0 - alpha
    return np.where(u <= p, (p - u) / p, 0.0)


def du_escanciano(pit: ArrayLike, alpha: float, lags: int = 5) -> EsTest:
    """Unconditional (normal) and conditional (chi-squared, `lags` df) ES backtests."""
    h = cumulative_violations(pit, alpha)
    t = h.size
    if t <= lags + 1:
        raise ValueError("series too short for the requested lags")
    p = 1.0 - alpha
    mean_h = float(h.mean())
    u_stat = float(np.sqrt(t) * (mean_h - p / 2) / np.sqrt(p * (1 / 3 - p / 4)))
    e = h - p / 2
    gamma0 = float(np.mean(e * e))
    c_stat = 0.0
    if gamma0 > 0:
        for j in range(1, lags + 1):
            gamma_j = float(np.sum(e[j:] * e[:-j]) / (t - j))
            c_stat += (gamma_j / gamma0) ** 2
        c_stat *= t
    return EsTest(
        mean_h=mean_h,
        expected_h=p / 2,
        u_stat=u_stat,
        p_u=float(2 * stats.norm.sf(abs(u_stat))),
        c_stat=c_stat,
        p_c=float(stats.chi2.sf(c_stat, df=lags)),
        lags=lags,
    )


def traffic_light_counts(hits: ArrayLike, window: int = 250) -> np.ndarray:
    """Exceptions in the last `window` forecasts, for each day from the window-th one on."""
    h = np.asarray(hits).astype(np.int64)
    if h.ndim != 1 or h.size < window:
        raise ValueError(f"need at least {window} forecasts")
    c = np.concatenate([[0], np.cumsum(h)])
    out: np.ndarray = c[window:] - c[:-window]
    return out


def traffic_light_shares(counts: ArrayLike) -> dict[str, float]:
    """Share of days in the Basel zones: green 0-4, yellow 5-9, red 10 or more exceptions."""
    c = np.asarray(counts)
    return {
        "green": float(np.mean(c <= 4)),
        "yellow": float(np.mean((c >= 5) & (c <= 9))),
        "red": float(np.mean(c >= 10)),
    }
