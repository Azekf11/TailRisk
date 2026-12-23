"""Rolling-window VaR/ES forecasts and their exceptions, with no future data.

Timing: the forecast with number i uses returns i - W, ..., i - 1 (the window ends at the close of
day i - 1, the origin) and predicts the loss of day i (the target). Row i of the returns is never
read before forecast i is made.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import stats as sps

from tailrisk import config
from tailrisk.risk import (
    check_weights,
    ewma_variance,
    fhs_var_es,
    historical_var_es,
    monte_carlo_var_es,
    normal_var_es,
    normal_var_es_from_params,
    student_t_var_es_from_params,
)
from tailrisk.stats import (
    Coverage,
    cc_null,
    clopper_pearson,
    coverage,
    du_escanciano,
    es_null,
    independence_permutation_p,
    kupiec_exact_p,
    kupiec_power,
    kupiec_power_upper_share,
    mc_count,
    mc_p_value,
    traffic_light_counts,
    traffic_light_shares,
)
from tailrisk.stats import clopper_pearson as _cp


@dataclass(frozen=True)
class Settings:
    window: int = config.WINDOW
    levels: tuple[float, ...] = config.LEVELS
    n_sims: int = config.MC_SIMULATIONS
    dof: float = config.MC_DOF
    seed: int = config.SEED
    ewma_lambda: float = config.EWMA_LAMBDA
    ewma_init: int = config.EWMA_INIT

    def __post_init__(self) -> None:
        tags = [level_tag(a) for a in self.levels]
        if len(set(tags)) != len(tags):
            raise ValueError(f"confidence levels give duplicate labels: {tags}")


def portfolio_losses(asset_returns: pd.DataFrame, weights: pd.Series) -> pd.Series:
    """Daily loss of the constant-mix portfolio: L(t) = -sum_i w_i r_i(t)."""
    w = check_weights(weights.reindex(asset_returns.columns).to_numpy(), asset_returns.shape[1])
    if asset_returns.isna().any().any():
        raise ValueError("returns contain missing values")
    return pd.Series(-(asset_returns.to_numpy() @ w), index=asset_returns.index, name="loss")


def forecast_one(
    window_returns: pd.DataFrame, weights: pd.Series, settings: Settings, forecast_number: int
) -> dict[str, float]:
    """VaR and ES of every method and level from one window of fund returns."""
    w = weights.reindex(window_returns.columns).to_numpy()
    losses = -(window_returns.to_numpy() @ w)
    rng = np.random.default_rng([settings.seed, forecast_number])
    mc = monte_carlo_var_es(
        window_returns.to_numpy(), w, settings.levels, settings.n_sims, rng, settings.dof
    )
    out: dict[str, float] = {}
    for alpha in settings.levels:
        tag = level_tag(alpha)
        out[f"historical_var_{tag}"], out[f"historical_es_{tag}"] = historical_var_es(losses, alpha)
        out[f"normal_var_{tag}"], out[f"normal_es_{tag}"] = normal_var_es(-losses, alpha)
        out[f"mc_t_var_{tag}"], out[f"mc_t_es_{tag}"] = mc[alpha]
        m, s = float(-losses.mean()), float(losses.std(ddof=1))
        scale = s * float(np.sqrt((settings.dof - 2.0) / settings.dof))
        out[f"t_exact_var_{tag}"], out[f"t_exact_es_{tag}"] = student_t_var_es_from_params(
            m, scale, settings.dof, alpha
        )
    return out


def portfolio_sigmas(port_returns: np.ndarray, settings: Settings) -> np.ndarray:
    """EWMA volatility; element i is the forecast for day i (known at the close of i - 1)."""
    if port_returns.size < settings.ewma_init or settings.ewma_init < 2:
        raise ValueError(f"need at least {settings.ewma_init} returns to start the EWMA")
    init = float(np.var(port_returns[: settings.ewma_init], ddof=1))
    sig: np.ndarray = np.sqrt(ewma_variance(port_returns, settings.ewma_lambda, init))
    return sig


def forecast_scaled(
    window_port: np.ndarray, window_sig: np.ndarray, sigma_next: float, settings: Settings
) -> dict[str, float]:
    """Extension methods (METHOD.md section 9.1): EWMA normal and filtered historical."""
    out: dict[str, float] = {}
    for alpha in settings.levels:
        tag = level_tag(alpha)
        out[f"ewma_var_{tag}"], out[f"ewma_es_{tag}"] = normal_var_es_from_params(
            0.0, sigma_next, alpha
        )
        out[f"fhs_var_{tag}"], out[f"fhs_es_{tag}"] = fhs_var_es(
            window_port, window_sig, sigma_next, alpha
        )
    return out


def pit_values(
    window_port: np.ndarray,
    window_sig: np.ndarray,
    sigma_next: float,
    realised: float,
    dof: float,
) -> dict[str, float]:
    """Forecast probability of a return at or below the realised one (METHOD.md 9.2)."""
    m, s = float(window_port.mean()), float(window_port.std(ddof=1))
    scale = s * float(np.sqrt((dof - 2.0) / dof))
    rescaled = sigma_next * window_port / window_sig
    w = window_port.size
    return {
        # mid-rank u = (k + 0.5) / (W + 1): removes most of the upward bias of k / W on H
        "historical_pit": (float(np.sum(window_port <= realised)) + 0.5) / (w + 1),
        "normal_pit": float(sps.norm.cdf((realised - m) / s)),
        "mc_t_pit": float(sps.t.cdf((realised - m) / scale, dof)),
        "ewma_pit": float(sps.norm.cdf(realised / sigma_next)),
        "fhs_pit": (float(np.sum(rescaled <= realised)) + 0.5) / (w + 1),
    }


def level_tag(alpha: float) -> str:
    """0.99 -> '99', 0.95 -> '95'."""
    return f"{round(alpha * 100):d}"


def rolling_forecasts(
    asset_returns: pd.DataFrame,
    weights: pd.Series,
    settings: Settings,
    first_target: int | None = None,
) -> pd.DataFrame:
    """One row per target day: origin date, realised loss, and every VaR/ES forecast.

    `first_target` is the position of the first forecast day in `asset_returns` (default: the
    window length). Passing the same value for two window lengths evaluates them on the same days.
    """
    n = len(asset_returns)
    if settings.window < 2:
        raise ValueError("window must be at least 2")
    start = settings.window if first_target is None else first_target
    if start < settings.window:
        raise ValueError("the first forecast needs a full window before it")
    if n <= start:
        raise ValueError(f"need more than {start} returns, got {n}")
    if start < settings.ewma_init:
        raise ValueError("the EWMA start window must end before the first forecast")
    losses = portfolio_losses(asset_returns, weights)
    port = -losses.to_numpy()
    sig = portfolio_sigmas(port, settings)
    rows = []
    for i in range(start, n):
        window = asset_returns.iloc[i - settings.window : i]
        wp, ws = port[i - settings.window : i], sig[i - settings.window : i]
        row: dict[str, object] = {
            "target_date": asset_returns.index[i],
            "origin_date": asset_returns.index[i - 1],
            "loss": float(losses.iloc[i]),
            "ewma_sigma": float(sig[i]),
        }
        row.update(forecast_one(window, weights, settings, i))
        row.update(forecast_scaled(wp, ws, float(sig[i]), settings))
        row.update(pit_values(wp, ws, float(sig[i]), float(port[i]), settings.dof))
        rows.append(row)
    return pd.DataFrame(rows).set_index("target_date")


def current_forecast(
    asset_returns: pd.DataFrame, weights: pd.Series, settings: Settings
) -> dict[str, float]:
    """Forecast for the day after the last date, from the last W returns."""
    n = len(asset_returns)
    if n < settings.window:
        raise ValueError(f"need at least {settings.window} returns, got {n}")
    window = asset_returns.iloc[n - settings.window :]
    out = forecast_one(window, weights, settings, n)
    port = -portfolio_losses(asset_returns, weights).to_numpy()
    sig = portfolio_sigmas(port, settings)
    out.update(
        forecast_scaled(port[n - settings.window :], sig[n - settings.window : n], sig[n], settings)
    )
    return out


def exceptions(forecasts: pd.DataFrame, method: str, alpha: float) -> pd.Series:
    """True when the realised loss is strictly greater than the VaR forecast."""
    tag = level_tag(alpha)
    return forecasts["loss"] > forecasts[f"{method}_var_{tag}"]


def evaluate(
    forecasts: pd.DataFrame, methods: Sequence[str], levels: Sequence[float]
) -> pd.DataFrame:
    """Coverage tests for each method and level, plus the descriptive ES comparison."""
    rows = []
    for alpha in levels:
        tag = level_tag(alpha)
        for method in methods:
            hits = exceptions(forecasts, method, alpha)
            cov: Coverage = coverage(hits.to_numpy(), alpha)
            on_hits = forecasts.loc[hits]
            ci_low, ci_high = clopper_pearson(cov.exceptions, cov.n)
            es_cols: dict[str, float] = {}
            if f"{method}_pit" in forecasts.columns:
                es = du_escanciano(
                    forecasts[f"{method}_pit"].to_numpy(), alpha, config.ES_TEST_LAGS
                )
                es_cols = {
                    "es_mean_h": es.mean_h,
                    "es_expected_h": es.expected_h,
                    "es_u": es.u_stat,
                    "es_p_u": es.p_u,
                    "es_c": es.c_stat,
                    "es_p_c": es.p_c,
                }
            rows.append(
                {
                    **es_cols,
                    "method": method,
                    "level": alpha,
                    "forecasts": cov.n,
                    "exceptions": cov.exceptions,
                    "expected": cov.expected,
                    "rate": cov.rate,
                    "rate_ci_low": ci_low,
                    "rate_ci_high": ci_high,
                    "lr_uc": cov.lr_uc,
                    "p_uc": cov.p_uc,
                    "lr_ind": cov.lr_ind,
                    "p_ind": cov.p_ind,
                    "lr_cc": cov.lr_cc,
                    "p_cc": cov.p_cc,
                    "n11": cov.n11,
                    "mean_loss_on_exceptions": float(on_hits["loss"].mean())
                    if len(on_hits)
                    else float("nan"),
                    "mean_es_on_exceptions": float(on_hits[f"{method}_es_{tag}"].mean())
                    if len(on_hits)
                    else float("nan"),
                    "mean_loss_to_es": float(
                        (on_hits["loss"] / on_hits[f"{method}_es_{tag}"]).mean()
                    )
                    if len(on_hits)
                    else float("nan"),
                }
            )
    return pd.DataFrame(rows)


def traffic_light(
    forecasts: pd.DataFrame, methods: Sequence[str], window: int = config.TRAFFIC_WINDOW
) -> pd.DataFrame:
    """Basel zones of the 99 % VaR over rolling 250-forecast windows (METHOD.md 9.3)."""
    rows = []
    for method in methods:
        counts = traffic_light_counts(exceptions(forecasts, method, 0.99).to_numpy(), window)
        shares = traffic_light_shares(counts)
        rows.append(
            {
                "method": method,
                "days": int(counts.size),
                "green": shares["green"],
                "yellow": shares["yellow"],
                "red": shares["red"],
                "max_exceptions": int(counts.max()),
            }
        )
    return pd.DataFrame(rows)


def exceptions_by_year(
    forecasts: pd.DataFrame, methods: Sequence[str], alpha: float
) -> pd.DataFrame:
    """Exception counts per calendar year (rows) and method (columns), plus forecast days."""
    years = pd.DatetimeIndex(forecasts.index).year
    table = pd.DataFrame({m: exceptions(forecasts, m, alpha).groupby(years).sum() for m in methods})
    table["forecast_days"] = pd.Series(1, index=forecasts.index).groupby(years).sum()
    table.index.name = "year"
    return table.astype(int)


def small_sample_table(
    forecasts: pd.DataFrame,
    evaluated: pd.DataFrame,
    methods: Sequence[str],
    levels: Sequence[float],
    draws: int = config.SMALL_SAMPLE_DRAWS,
) -> pd.DataFrame:
    """Asymptotic p-values next to exact / permutation / Monte Carlo ones (METHOD.md 10.1).

    The same simulated null series are used for every method at a given level."""
    n = len(forecasts)
    rows = []
    for alpha in levels:
        cc0 = cc_null(n, alpha, draws, config.SEED_CC)
        es_continuous = es_null(n, alpha, draws, config.SEED_ES, config.ES_TEST_LAGS)
        es_discrete = es_null(
            n,
            alpha,
            draws,
            config.SEED_ES_DISCRETE,
            config.ES_TEST_LAGS,
            discrete_window=config.WINDOW,
        )
        for method in methods:
            ev = evaluated[(evaluated["method"] == method) & (evaluated["level"] == alpha)].iloc[0]
            hits = exceptions(forecasts, method, alpha).to_numpy()
            u0, c0 = es_discrete if method in ("historical", "fhs") else es_continuous
            p_perm = independence_permutation_p(hits, draws, config.SEED_PERMUTATION)
            k_ind = round(p_perm * (draws + 1)) - 1
            k_cc = mc_count(cc0, float(ev["lr_cc"]))
            k_u = mc_count(np.abs(u0), abs(float(ev["es_u"])))
            k_c = mc_count(c0, float(ev["es_c"]))
            rows.append(
                {
                    "method": method,
                    "level": alpha,
                    "exceptions": int(ev["exceptions"]),
                    "p_uc_asymptotic": float(ev["p_uc"]),
                    "p_uc_exact": kupiec_exact_p(int(ev["exceptions"]), n, alpha),
                    "p_ind_asymptotic": float(ev["p_ind"]),
                    "p_ind_permutation": p_perm,
                    "p_cc_asymptotic": float(ev["p_cc"]),
                    "p_cc_monte_carlo": mc_p_value(cc0, float(ev["lr_cc"])),
                    "p_es_u_asymptotic": float(ev["es_p_u"]),
                    "p_es_u_monte_carlo": mc_p_value(np.abs(u0), abs(float(ev["es_u"]))),
                    "p_es_c_asymptotic": float(ev["es_p_c"]),
                    "p_es_c_monte_carlo": mc_p_value(c0, float(ev["es_c"])),
                    "count_ind": k_ind,
                    "count_cc": k_cc,
                    "count_es_u": k_u,
                    "count_es_c": k_c,
                    "ci_ind": _cp(k_ind, draws),
                    "ci_cc": _cp(k_cc, draws),
                    "ci_es_u": _cp(k_u, draws),
                    "ci_es_c": _cp(k_c, draws),
                }
            )
    return pd.DataFrame(rows)


def power_table(
    rates: Sequence[float] = config.POWER_RATES,
    sizes: Sequence[int] = config.POWER_SAMPLE_SIZES,
    alpha: float = 0.99,
) -> pd.DataFrame:
    """Probability that Kupiec (asymptotic rule, 5 %) rejects a 99 % VaR (METHOD.md 10.2)."""
    table: dict[str, list[float]] = {"true_rate": list(rates)}
    for t in sizes:
        table[f"power_T{t}"] = [kupiec_power(q, t, alpha) for q in rates]
        table[f"power_exact_T{t}"] = [kupiec_power(q, t, alpha, rule="exact") for q in rates]
        table[f"upper_share_T{t}"] = [kupiec_power_upper_share(q, t, alpha) for q in rates]
    return pd.DataFrame(table)
