"""Small deterministic SYNTHETIC prices, for the tests and the --demo run only.

These are not market data. Every output made from them is labelled as synthetic.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

SYNTHETIC_TICKERS: tuple[str, ...] = ("SYN_EQ1", "SYN_EQ2", "SYN_BOND", "SYN_GOLD")


def synthetic_prices(n_days: int = 900, seed: int = 7) -> pd.DataFrame:
    """Prices from multivariate Student t returns (5 df) with a fixed covariance."""
    rng = np.random.default_rng(seed)
    vols = np.array([0.012, 0.013, 0.004, 0.009])
    corr = np.array(
        [
            [1.0, 0.8, -0.3, 0.1],
            [0.8, 1.0, -0.2, 0.1],
            [-0.3, -0.2, 1.0, 0.2],
            [0.1, 0.1, 0.2, 1.0],
        ]
    )
    cov = np.outer(vols, vols) * corr
    dof = 5.0
    z = rng.standard_normal((n_days, 4)) @ np.linalg.cholesky(cov).T
    z *= np.sqrt((dof - 2.0) / dof) / np.sqrt(rng.chisquare(dof, size=n_days) / dof)[:, None]
    returns = z + np.array([0.0003, 0.0002, 0.0001, 0.0002])
    prices = 100.0 * np.cumprod(1.0 + returns, axis=0)
    index = pd.bdate_range("2020-01-01", periods=n_days, name="date")
    return pd.DataFrame(prices, index=index, columns=list(SYNTHETIC_TICKERS))
