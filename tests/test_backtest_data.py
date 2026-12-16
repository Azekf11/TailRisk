from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from tailrisk import data
from tailrisk.backtest import (
    Settings,
    current_forecast,
    evaluate,
    exceptions,
    portfolio_losses,
    rolling_forecasts,
)
from tailrisk.synthetic import SYNTHETIC_TICKERS, synthetic_prices

SMALL = Settings(window=60, levels=(0.95, 0.99), n_sims=2000, dof=5.0, seed=1, ewma_init=60)
WEIGHTS = pd.Series([0.4, 0.2, 0.3, 0.1], index=list(SYNTHETIC_TICKERS))


@pytest.fixture(scope="module")
def returns() -> pd.DataFrame:
    return data.simple_returns(synthetic_prices(n_days=160))


# --- backtest ---------------------------------------------------------------------------------


def test_portfolio_losses_by_hand() -> None:
    r = pd.DataFrame({"A": [0.01, -0.02], "B": [0.03, 0.0]})
    losses = portfolio_losses(r, pd.Series({"A": 0.25, "B": 0.75}))
    np.testing.assert_allclose(losses.to_numpy(), [-0.025, 0.005])


def test_portfolio_losses_rejects_missing_and_bad_weights() -> None:
    r = pd.DataFrame({"A": [0.01, np.nan], "B": [0.03, 0.0]})
    with pytest.raises(ValueError):
        portfolio_losses(r, pd.Series({"A": 0.5, "B": 0.5}))
    ok = r.fillna(0.0)
    with pytest.raises(ValueError):
        portfolio_losses(ok, pd.Series({"A": 0.5, "C": 0.5}))  # missing weight for B


def test_forecast_timing(returns: pd.DataFrame) -> None:
    fc = rolling_forecasts(returns, WEIGHTS, SMALL)
    assert len(fc) == len(returns) - SMALL.window
    assert fc.index[0] == returns.index[SMALL.window]
    assert (fc["origin_date"] < fc.index).all()
    pos = returns.index.get_indexer(fc["origin_date"])
    np.testing.assert_array_equal(pos + 1, returns.index.get_indexer(fc.index))


def test_no_future_data(returns: pd.DataFrame) -> None:
    """Changing day j can only change forecasts whose window contains day j."""
    base = rolling_forecasts(returns, WEIGHTS, SMALL)
    j = 120
    shocked = returns.copy()
    shocked.iloc[j:] = shocked.iloc[j:] * 5.0 - 0.03
    after = rolling_forecasts(shocked, WEIGHTS, SMALL)
    forecast_cols = [c for c in base.columns if "_var_" in c or "_es_" in c]
    target_j = returns.index[j]
    pd.testing.assert_frame_equal(
        base.loc[:target_j, forecast_cols], after.loc[:target_j, forecast_cols]
    )
    assert base.loc[target_j, "loss"] != after.loc[target_j, "loss"]
    next_day = returns.index[j + 1]
    # the next forecast's window now contains day j, so it must react
    assert base.loc[next_day, "normal_var_99"] != after.loc[next_day, "normal_var_99"]


def test_window_slice_and_seed_rule(returns: pd.DataFrame) -> None:
    """Forecast i uses exactly returns i-W..i-1 and the generator default_rng([seed, i])."""
    from tailrisk.risk import historical_var_es, monte_carlo_var_es

    fc = rolling_forecasts(returns, WEIGHTS, SMALL)
    w = WEIGHTS.reindex(returns.columns).to_numpy()
    for i in (SMALL.window, SMALL.window + 17, len(returns) - 1):
        window = returns.iloc[i - SMALL.window : i]
        row = fc.loc[returns.index[i]]
        expected = historical_var_es(portfolio_losses(window, WEIGHTS), 0.99)[0]
        assert row["historical_var_99"] == expected
        rng = np.random.default_rng([SMALL.seed, i])
        mc = monte_carlo_var_es(window.to_numpy(), w, SMALL.levels, SMALL.n_sims, rng, 5.0)
        assert row["mc_t_var_99"] == mc[0.99][0]


def test_duplicate_level_labels_rejected() -> None:
    with pytest.raises(ValueError):
        Settings(levels=(0.975, 0.98))


def test_common_first_target(returns: pd.DataFrame) -> None:
    short = Settings(window=30, levels=SMALL.levels, n_sims=500, dof=5.0, seed=1, ewma_init=60)
    a = rolling_forecasts(returns, WEIGHTS, SMALL, first_target=SMALL.window)
    b = rolling_forecasts(returns, WEIGHTS, short, first_target=SMALL.window)
    assert a.index.equals(b.index)
    with pytest.raises(ValueError):
        rolling_forecasts(returns, WEIGHTS, SMALL, first_target=10)


def test_short_series_rejected(returns: pd.DataFrame) -> None:
    with pytest.raises(ValueError):
        rolling_forecasts(returns.iloc[: SMALL.window], WEIGHTS, SMALL)


def test_mc_matches_closed_form_roughly(returns: pd.DataFrame) -> None:
    fc = rolling_forecasts(returns, WEIGHTS, Settings(60, (0.99,), 20_000, 5.0, 1, ewma_init=60))
    rel = (fc["mc_t_var_99"] / fc["t_exact_var_99"] - 1).abs()
    # 20,000 draws: the relative standard error of a 99 % t(5) quantile is about 1.9 %
    assert rel.mean() < 0.03
    assert rel.max() < 0.08


def test_current_forecast_uses_last_window(returns: pd.DataFrame) -> None:
    cur = current_forecast(returns, WEIGHTS, SMALL)
    tail = returns.iloc[-SMALL.window :]
    from tailrisk.risk import historical_var_es

    losses = portfolio_losses(tail, WEIGHTS)
    assert cur["historical_var_99"] == pytest.approx(historical_var_es(losses, 0.99)[0])


def test_exceptions_are_strict() -> None:
    fc = pd.DataFrame({"loss": [0.01, 0.02, 0.03], "normal_var_99": [0.02, 0.02, 0.02]})
    assert exceptions(fc, "normal", 0.99).tolist() == [False, False, True]


def test_evaluate_no_exception_and_all_exceptions() -> None:
    idx = pd.bdate_range("2024-01-01", periods=10)
    fc = pd.DataFrame(
        {
            "loss": np.full(10, 0.01),
            "historical_var_99": np.full(10, 0.05),  # never exceeded
            "historical_es_99": np.full(10, 0.06),
            "normal_var_99": np.full(10, 0.001),  # always exceeded
            "normal_es_99": np.full(10, 0.002),
        },
        index=idx,
    )
    table = evaluate(fc, ["historical", "normal"], [0.99]).set_index("method")
    assert table.loc["historical", "exceptions"] == 0
    assert np.isnan(table.loc["historical", "mean_loss_to_es"])
    assert table.loc["normal", "exceptions"] == 10
    assert table.loc["normal", "p_uc"] < 1e-10
    assert table.loc["normal", "mean_loss_to_es"] == pytest.approx(5.0)


# --- data -------------------------------------------------------------------------------------


def _prices() -> pd.DataFrame:
    idx = pd.to_datetime(["2024-01-02", "2024-01-03", "2024-01-04", "2024-01-05"])
    return pd.DataFrame({"A": [100.0, 101.0, np.nan, 99.0], "B": [50.0, 50.5, 51.0, 51.0]}, idx)


def test_clean_drops_incomplete_dates_without_filling() -> None:
    cleaned = data.clean_prices(_prices())
    assert cleaned.dropped_dates == ["2024-01-04"]
    assert len(cleaned.prices) == 3
    r = data.simple_returns(cleaned.prices)
    # the dropped date gives one two-day return to both funds
    assert r.loc["2024-01-05", "A"] == pytest.approx(99 / 101 - 1)
    assert r.loc["2024-01-05", "B"] == pytest.approx(51 / 50.5 - 1)


def test_clean_limits_and_rejections() -> None:
    with pytest.raises(data.DataError):
        data.clean_prices(_prices(), max_dropped=0)
    bad = _prices().fillna(1.0)
    bad.iloc[0, 0] = -1.0
    with pytest.raises(data.DataError):
        data.clean_prices(bad)
    dup = pd.concat([_prices().iloc[:2], _prices().iloc[:1]])
    with pytest.raises(data.DataError):
        data.clean_prices(dup)


def test_simple_returns_by_hand() -> None:
    p = pd.DataFrame({"A": [100.0, 110.0, 99.0]}, index=pd.bdate_range("2024-01-01", periods=3))
    np.testing.assert_allclose(data.simple_returns(p)["A"].to_numpy(), [0.10, -0.10])
    with pytest.raises(data.DataError):
        data.simple_returns(p.iloc[:1])


def test_checks_list_large_moves_and_stale_runs() -> None:
    p = pd.DataFrame(
        {"A": [100.0, 100.0, 100.0, 100.0, 120.0], "B": [10.0, 11.0, 12.0, 13.0, 14.0]},
        index=pd.bdate_range("2024-01-01", periods=5),
    )
    runs = data.stale_runs(p)
    assert runs.to_dict("records") == [
        {"ticker": "A", "first_date": "2024-01-01", "last_date": "2024-01-04", "length": 4}
    ]
    moves = data.large_moves(data.simple_returns(p))
    assert moves["ticker"].tolist() == ["A"]


def test_load_prices_refuses_missing_or_changed_cache(tmp_path: Path) -> None:
    prices_file = tmp_path / "prices.csv"
    manifest_file = tmp_path / "manifest.json"
    with pytest.raises(data.DataError, match="download"):
        data.load_prices(prices_file, manifest_file)
    frame = pd.DataFrame(
        {t: [1.0, 2.0] for t in ("SPY", "EFA", "IEF", "GLD")},
        index=pd.Index(pd.to_datetime(["2024-01-02", "2024-01-03"]), name="date"),
    )
    frame.to_csv(prices_file)
    with pytest.raises(data.DataError, match="manifest not found"):
        data.load_prices(prices_file, manifest_file)
    manifest_file.write_text(json.dumps({"sha256": "0" * 64}))
    with pytest.raises(data.DataError, match="differs"):
        data.load_prices(prices_file, manifest_file)
    loaded = data.load_prices(prices_file, manifest_file, allow_changed=True)
    assert list(loaded.columns) == ["SPY", "EFA", "IEF", "GLD"]
    manifest_file.write_text(json.dumps({"sha256": data.sha256_of(prices_file)}))
    assert len(data.load_prices(prices_file, manifest_file)) == 2


def test_synthetic_prices_are_deterministic() -> None:
    pd.testing.assert_frame_equal(synthetic_prices(100), synthetic_prices(100))
    assert list(synthetic_prices(10).columns) == list(SYNTHETIC_TICKERS)
