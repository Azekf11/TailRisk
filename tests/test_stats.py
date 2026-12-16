from __future__ import annotations

import math

import numpy as np
import pytest
from scipy import stats

from tailrisk.stats import (
    christoffersen_independence,
    conditional_coverage_lr,
    coverage,
    kupiec,
    transition_counts,
)


def _ll(fail: int, ok: int, p: float) -> float:
    """Log-likelihood written out by hand, with 0 * log 0 = 0."""
    a = ok * math.log(1 - p) if ok else 0.0
    b = fail * math.log(p) if fail else 0.0
    return a + b


def test_kupiec_by_hand() -> None:
    lr, pval = kupiec(5, 100, 0.99)
    expected = -2 * (95 * math.log(0.99) + 5 * math.log(0.01)) + 2 * (
        95 * math.log(0.95) + 5 * math.log(0.05)
    )
    assert lr == pytest.approx(expected)
    assert pval == pytest.approx(stats.chi2.sf(expected, 1))


def test_kupiec_zero_when_rate_is_exact() -> None:
    lr, pval = kupiec(10, 1000, 0.99)
    assert lr == pytest.approx(0.0, abs=1e-12)
    assert pval == pytest.approx(1.0)


def test_kupiec_no_exception_and_all_exceptions() -> None:
    lr0, _ = kupiec(0, 250, 0.99)
    assert lr0 == pytest.approx(-2 * 250 * math.log(0.99))
    lr_all, p_all = kupiec(250, 250, 0.99)
    assert lr_all == pytest.approx(-2 * 250 * math.log(0.01))
    assert p_all < 1e-10


@pytest.mark.parametrize(("x", "n"), [(-1, 10), (11, 10), (0, 0)])
def test_kupiec_invalid(x: int, n: int) -> None:
    with pytest.raises(ValueError):
        kupiec(x, n, 0.99)


def test_kupiec_size_under_the_null() -> None:
    """With exceptions drawn at the right rate, about 5 % of tests reject at 5 %."""
    rng = np.random.default_rng(2026)
    x = rng.binomial(1000, 0.05, size=4000)
    rejections = np.mean([kupiec(int(k), 1000, 0.95)[1] < 0.05 for k in x])
    assert 0.03 < rejections < 0.08


def test_transition_counts_by_hand() -> None:
    # pairs: (0,1) (1,1) (1,0) (0,0) (0,1)
    assert transition_counts([0, 1, 1, 0, 0, 1]) == (1, 2, 1, 1)
    assert transition_counts([True, False]) == (0, 0, 1, 0)


def test_transition_counts_rejects_non_binary() -> None:
    with pytest.raises(ValueError):
        transition_counts([0, 2, 1])


def test_christoffersen_by_hand() -> None:
    hits = [0, 0, 1, 1, 0, 0, 0, 1, 0, 0, 1, 1, 1, 0, 0]
    n00, n01, n10, n11 = transition_counts(hits)
    assert (n00, n01, n10, n11) == (5, 3, 3, 3)
    pi1 = 6 / 14
    restricted = _ll(6, 8, pi1)
    unrestricted = _ll(3, 5, 3 / 8) + _ll(3, 3, 3 / 6)
    expected = -2 * (restricted - unrestricted)
    lr, pval, _ = christoffersen_independence(hits)
    assert lr == pytest.approx(expected)
    assert pval == pytest.approx(stats.chi2.sf(expected, 1))


def test_christoffersen_no_exception_and_all_exceptions() -> None:
    assert christoffersen_independence([0] * 50)[0] == 0.0
    assert christoffersen_independence([1] * 50)[0] == 0.0


def test_christoffersen_last_day_only_exception() -> None:
    """No transition leaves state 1: the state-1 terms drop out without error."""
    lr, pval, counts = christoffersen_independence([0, 0, 0, 0, 1])
    assert counts == (3, 1, 0, 0)
    assert lr == pytest.approx(0.0, abs=1e-12)
    assert pval == pytest.approx(1.0)


def test_christoffersen_detects_clustering() -> None:
    spread = [1 if i % 20 == 0 else 0 for i in range(400)]
    clustered = [1 if i < 20 else 0 for i in range(400)]
    assert christoffersen_independence(clustered)[0] > 50
    assert christoffersen_independence(spread)[0] < 3


def test_conditional_coverage_by_hand() -> None:
    counts = (5, 3, 3, 3)
    p = 0.05
    null = _ll(6, 8, p)
    alt = _ll(3, 5, 3 / 8) + _ll(3, 3, 3 / 6)
    assert conditional_coverage_lr(counts, 0.95) == pytest.approx(-2 * (null - alt))


def test_conditional_coverage_is_sum_on_transitions() -> None:
    """LR_cc = Kupiec on the T - 1 conditioned days + LR_ind (exact decomposition)."""
    hits = [0, 0, 1, 1, 0, 0, 0, 1, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 0, 1]
    counts = transition_counts(hits)
    _, n01, _, n11 = counts
    lr_uc_t1, _ = kupiec(n01 + n11, sum(counts), 0.95)
    lr_ind, _, _ = christoffersen_independence(hits)
    assert conditional_coverage_lr(counts, 0.95) == pytest.approx(lr_uc_t1 + lr_ind)


def test_coverage_summary() -> None:
    hits = np.zeros(1000, dtype=bool)
    hits[[10, 200, 201, 500, 900]] = True
    cov = coverage(hits, 0.99)
    assert cov.n == 1000
    assert cov.exceptions == 5
    assert cov.expected == pytest.approx(10.0)
    assert cov.rate == pytest.approx(0.005)
    assert (cov.n00, cov.n01, cov.n10, cov.n11) == (990, 4, 4, 1)
    assert cov.p_cc == pytest.approx(stats.chi2.sf(cov.lr_cc, 2))
    assert 0.0 <= cov.p_uc <= 1.0 and 0.0 <= cov.p_ind <= 1.0


def test_coverage_needs_two_forecasts() -> None:
    with pytest.raises(ValueError):
        coverage([1], 0.99)
