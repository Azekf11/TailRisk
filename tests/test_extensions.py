"""Tests for the extensions of docs/METHOD.md section 9."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest
from scipy import stats

from tailrisk import data
from tailrisk.backtest import (
    Settings,
    evaluate,
    exceptions,
    exceptions_by_year,
    pit_values,
    rolling_forecasts,
    traffic_light,
)
from tailrisk.risk import ewma_variance, fhs_var_es, historical_var_es
from tailrisk.stats import (
    clopper_pearson,
    cumulative_violations,
    du_escanciano,
    traffic_light_counts,
    traffic_light_shares,
)
from tailrisk.synthetic import SYNTHETIC_TICKERS, synthetic_prices

SMALL = Settings(window=60, levels=(0.95, 0.99), n_sims=1000, dof=5.0, seed=1, ewma_init=60)
WEIGHTS = pd.Series([0.4, 0.2, 0.3, 0.1], index=list(SYNTHETIC_TICKERS))

# --- EWMA and FHS -----------------------------------------------------------------------------


def test_ewma_variance_by_hand() -> None:
    s2 = ewma_variance([0.01, -0.02], 0.94, 1e-4)
    np.testing.assert_allclose(s2, [1e-4, 1e-4, 0.94e-4 + 0.06 * 4e-4])


@pytest.mark.parametrize(("lam", "init"), [(0.0, 1e-4), (1.0, 1e-4), (0.94, 0.0)])
def test_ewma_rejects_bad_parameters(lam: float, init: float) -> None:
    with pytest.raises(ValueError):
        ewma_variance([0.01, 0.02], lam, init)


def test_fhs_equals_historical_when_volatility_is_flat() -> None:
    r = np.random.default_rng(0).standard_t(4, 500) * 0.01
    flat = np.full(500, 0.02)
    for alpha in (0.95, 0.99):
        assert fhs_var_es(r, flat, 0.02, alpha) == pytest.approx(historical_var_es(-r, alpha))


def test_fhs_scales_with_current_volatility() -> None:
    r = np.random.default_rng(1).normal(0, 0.01, 500)
    sig = np.full(500, 0.01)
    v1, e1 = fhs_var_es(r, sig, 0.01, 0.99)
    v2, e2 = fhs_var_es(r, sig, 0.03, 0.99)
    assert (v2, e2) == pytest.approx((3 * v1, 3 * e1))


def test_fhs_rejects_bad_sigmas() -> None:
    with pytest.raises(ValueError):
        fhs_var_es([0.01, 0.02], [0.01, 0.0], 0.01, 0.99)


# --- PIT and the Du-Escanciano test -------------------------------------------------------------


def test_cumulative_violations_by_hand() -> None:
    h = cumulative_violations([0.0, 0.005, 0.01, 0.5], 0.99)
    np.testing.assert_allclose(h, [1.0, 0.5, 0.0, 0.0], atol=1e-12)  # 1 - 0.99 is not exact
    with pytest.raises(ValueError):
        cumulative_violations([1.2], 0.99)


def test_es_test_size_under_the_null() -> None:
    """Uniform PITs (a correct model): about 5 % of tests reject at 5 %."""
    rng = np.random.default_rng(2026)
    rej_u, rej_c = [], []
    for _ in range(400):
        res = du_escanciano(rng.uniform(size=5000), 0.95, lags=5)
        rej_u.append(res.p_u < 0.05)
        rej_c.append(res.p_c < 0.05)
    assert 0.02 < np.mean(rej_u) < 0.09
    assert 0.02 < np.mean(rej_c) < 0.09


def test_es_test_sign_when_risk_is_understated() -> None:
    """Fat-tailed returns judged with a normal of the same variance: U > 0, rejected."""
    rng = np.random.default_rng(3)
    r = rng.standard_t(3, 5000) / np.sqrt(3.0)  # variance 1
    res = du_escanciano(stats.norm.cdf(r), 0.99)
    assert res.u_stat > 0
    assert res.p_u < 0.05


def test_es_conditional_test_detects_clustering() -> None:
    u = np.full(2000, 0.5)
    u[100:140] = 0.001  # a burst of deep tail days
    assert du_escanciano(u, 0.99).p_c < 1e-6


def test_mid_rank_pit_is_unbiased_by_exact_enumeration() -> None:
    """Exchangeable window and target: k (window returns <= target) is uniform on 0..W.
    Mid-rank u = (k + 0.5) / (W + 1) gives E[H] = p/2 up to 1e-6; the plain k / W does not."""
    w = 500
    for alpha in (0.95, 0.99):
        p = 1 - alpha
        ks = np.arange(w + 1)
        mid = cumulative_violations((ks + 0.5) / (w + 1), alpha).mean()
        plain = cumulative_violations(ks / w, alpha).mean()
        assert mid == pytest.approx(p / 2, abs=1e-6)
        assert abs(plain - p / 2) > 10 * abs(mid - p / 2)


def test_pit_values_by_hand() -> None:
    window = np.array([-0.02, -0.01, 0.0, 0.01, 0.02])
    sig = np.array([0.01, 0.01, 0.02, 0.02, 0.01])
    u = pit_values(window, sig, 0.02, -0.015, 5.0)
    assert u["historical_pit"] == pytest.approx((1 + 0.5) / 6)  # one window return <= -0.015
    rescaled = 0.02 * window / sig  # [-0.04, -0.02, 0, 0.01, 0.04]
    assert u["fhs_pit"] == pytest.approx((np.sum(rescaled <= -0.015) + 0.5) / 6)
    assert u["ewma_pit"] == pytest.approx(stats.norm.cdf(-0.015 / 0.02))
    m, s = window.mean(), window.std(ddof=1)
    assert u["normal_pit"] == pytest.approx(stats.norm.cdf((-0.015 - m) / s))
    assert u["mc_t_pit"] == pytest.approx(stats.t.cdf((-0.015 - m) / (s * np.sqrt(3 / 5)), 5))


def test_historical_var_exceedance_is_6_in_501_for_exchangeable_losses() -> None:
    """VaR = 6th worst of 500: a new loss beats it for 6 of its 501 equally likely ranks."""
    window = np.arange(1.0, 501.0)  # distinct losses 1..500
    var, _ = historical_var_es(window, 0.99)
    assert var == 495.0
    new_losses = np.arange(0.5, 501.0, 1.0)  # one value in each of the 501 rank gaps
    assert np.sum(new_losses > var) == 6


# --- intervals and traffic light ----------------------------------------------------------------


def test_clopper_pearson_matches_scipy() -> None:
    low, high = clopper_pearson(5, 100)
    ref = stats.binomtest(5, 100).proportion_ci(confidence_level=0.95, method="exact")
    assert (low, high) == pytest.approx((ref.low, ref.high))
    assert clopper_pearson(0, 50)[0] == 0.0
    assert clopper_pearson(50, 50)[1] == 1.0
    with pytest.raises(ValueError):
        clopper_pearson(6, 5)


def test_traffic_light_by_hand() -> None:
    hits = np.zeros(260, dtype=bool)
    hits[[0, 10, 20, 30, 40, 255, 256, 257, 258, 259]] = True
    counts = traffic_light_counts(hits, 250)
    assert counts.size == 11
    assert counts[0] == 5  # days 0..249 hold 5 exceptions: yellow
    assert counts[-1] == 9  # days 10..259: 4 early exceptions + 5 late ones: yellow
    shares = traffic_light_shares([0, 4, 5, 9, 10, 12])
    assert shares == pytest.approx({"green": 2 / 6, "yellow": 2 / 6, "red": 2 / 6})
    with pytest.raises(ValueError):
        traffic_light_counts(hits[:10], 250)


# --- wiring in the backtest ---------------------------------------------------------------------


@pytest.fixture(scope="module")
def forecasts() -> pd.DataFrame:
    returns = data.simple_returns(synthetic_prices(n_days=500))
    return rolling_forecasts(returns, WEIGHTS, SMALL)


def test_extension_columns_and_ewma_timing(forecasts: pd.DataFrame) -> None:
    returns = data.simple_returns(synthetic_prices(n_days=500))
    port = returns.to_numpy() @ WEIGHTS.to_numpy()  # portfolio returns (not losses)
    s2 = ewma_variance(port, 0.94, float(np.var(port[:60], ddof=1)))
    i = 200
    assert forecasts.loc[returns.index[i], "ewma_sigma"] == pytest.approx(np.sqrt(s2[i]))
    z99 = stats.norm.ppf(0.99)
    assert forecasts.loc[returns.index[i], "ewma_var_99"] == pytest.approx(np.sqrt(s2[i]) * z99)
    for m in ("historical", "normal", "mc_t", "ewma", "fhs"):
        assert forecasts[f"{m}_pit"].between(0, 1).all()


def test_rolling_fhs_and_pit_use_the_right_slices(forecasts: pd.DataFrame) -> None:
    returns = data.simple_returns(synthetic_prices(n_days=500))
    port = returns.to_numpy() @ WEIGHTS.to_numpy()  # portfolio returns (not losses)
    sig = np.sqrt(ewma_variance(port, 0.94, float(np.var(port[:60], ddof=1))))
    for i in (60, 61, 250, len(returns) - 1):
        row = forecasts.loc[returns.index[i]]
        w_r, w_s = port[i - 60 : i], sig[i - 60 : i]
        assert row["fhs_var_99"] == pytest.approx(fhs_var_es(w_r, w_s, sig[i], 0.99)[0])
        expected = pit_values(w_r, w_s, float(sig[i]), float(port[i]), 5.0)
        for key, value in expected.items():
            assert row[key] == pytest.approx(value)


def test_ewma_needs_its_start_window_before_the_first_forecast() -> None:
    returns = data.simple_returns(synthetic_prices(n_days=200))
    with pytest.raises(ValueError):
        rolling_forecasts(returns, WEIGHTS, Settings(window=60, n_sims=100, ewma_init=100))


def test_evaluate_adds_intervals_and_es_tests(forecasts: pd.DataFrame) -> None:
    table = evaluate(forecasts, ["historical", "ewma", "fhs"], [0.95, 0.99])
    for col in ("rate_ci_low", "rate_ci_high", "es_u", "es_p_u", "es_c", "es_p_c"):
        assert table[col].notna().all()
    assert (table["rate_ci_low"] <= table["rate"]).all()
    assert (table["rate"] <= table["rate_ci_high"]).all()


def test_traffic_light_and_years(forecasts: pd.DataFrame) -> None:
    tl = traffic_light(forecasts, ["historical", "fhs"], window=250)
    assert np.allclose(tl[["green", "yellow", "red"]].sum(axis=1), 1.0)
    years = exceptions_by_year(forecasts, ["historical", "fhs"], 0.99)
    assert years["historical"].sum() == exceptions(forecasts, "historical", 0.99).sum()
    assert years["forecast_days"].sum() == len(forecasts)
