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

from tailrisk import config
from tailrisk.risk import (
    check_weights,
    historical_var_es,
    monte_carlo_var_es,
    normal_var_es,
    student_t_var_es_from_params,
)
from tailrisk.stats import Coverage, coverage


@dataclass(frozen=True)
class Settings:
    window: int = config.WINDOW
    levels: tuple[float, ...] = config.LEVELS
    n_sims: int = config.MC_SIMULATIONS
    dof: float = config.MC_DOF
    seed: int = config.SEED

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
    losses = portfolio_losses(asset_returns, weights)
    rows = []
    for i in range(start, n):
        window = asset_returns.iloc[i - settings.window : i]
        row: dict[str, object] = {
            "target_date": asset_returns.index[i],
            "origin_date": asset_returns.index[i - 1],
            "loss": float(losses.iloc[i]),
        }
        row.update(forecast_one(window, weights, settings, i))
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
    return forecast_one(window, weights, settings, n)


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
            rows.append(
                {
                    "method": method,
                    "level": alpha,
                    "forecasts": cov.n,
                    "exceptions": cov.exceptions,
                    "expected": cov.expected,
                    "rate": cov.rate,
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
