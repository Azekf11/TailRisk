"""Every analysis choice, fixed in advance. See docs/METHOD.md."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
CACHE_DIR = DATA_DIR / "cache"
PRICES_FILE = CACHE_DIR / "prices.csv"
MANIFEST_FILE = DATA_DIR / "manifest.json"
RESULTS_DIR = ROOT / "results"
DEMO_RESULTS_DIR = ROOT / "results-demo"
WEB_DATA_FILE = ROOT / "web" / "data" / "results.json"

SOURCE = "Yahoo Finance via yfinance (auto_adjust=True: split- and distribution-adjusted close)"
TICKERS: tuple[str, ...] = ("SPY", "EFA", "IEF", "GLD")
TICKER_NAMES: dict[str, str] = {
    "SPY": "US large-cap equities",
    "EFA": "Developed-market equities outside North America",
    "IEF": "US Treasuries, 7 to 10 years",
    "GLD": "Gold",
}
START_DATE = "2004-12-31"  # first price; the first return is 2005-01-03
END_DATE = "2026-11-30"  # last price, inclusive
MAX_DROPPED_DATES = 5

# Fixed portfolio weights (constant mix, rebalanced at every close).
WEIGHTS: dict[str, float] = {"SPY": 0.40, "EFA": 0.20, "IEF": 0.30, "GLD": 0.10}

LEVELS: tuple[float, ...] = (0.95, 0.99)
WINDOW = 500  # main analysis: about two years of daily returns
SENSITIVITY_WINDOW = 250  # secondary analysis: about one year

MC_SIMULATIONS = 50_000
MC_DOF = 5.0  # Student t degrees of freedom, fixed, not fitted
SEED = 20261216

SIGNIFICANCE = 0.05
METHODS: tuple[str, ...] = ("historical", "normal", "mc_t")
METHOD_LABELS: dict[str, str] = {
    "historical": "Historical",
    "normal": "Parametric (normal)",
    "mc_t": "Monte Carlo (Student t, 5 df)",
    "ewma": "EWMA normal (RiskMetrics)",
    "fhs": "Filtered historical (FHS)",
}

# Extensions, declared in docs/METHOD.md section 9 after the main results, before running.
EXT_METHODS: tuple[str, ...] = ("ewma", "fhs")
ALL_METHODS: tuple[str, ...] = METHODS + EXT_METHODS
EWMA_LAMBDA = 0.94  # RiskMetrics daily value, fixed
EWMA_INIT = 500  # sigma^2(0) = sample variance of the first 500 portfolio returns
ES_TEST_LAGS = 5  # conditional Du-Escanciano test
TRAFFIC_WINDOW = 250  # Basel traffic light: exceptions in the last 250 forecasts (99 % VaR)

# Small-sample p-values and power, declared in docs/METHOD.md section 10 before running.
SMALL_SAMPLE_DRAWS = 9_999
SEED_PERMUTATION = 20261217
SEED_CC = 20261218
SEED_ES = 20261219
SEED_ES_DISCRETE = 20261220  # mid-rank null for the historical and FHS PIT
POWER_RATES: tuple[float, ...] = tuple(round(0.010 + 0.001 * k, 3) for k in range(16))
POWER_SAMPLE_SIZES: tuple[int, ...] = (250, 5012)
