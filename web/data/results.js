window.TAILRISK_RESULTS = {
  "synthetic": false,
  "generated_by": "python -m tailrisk.run",
  "data": {
    "source": "Yahoo Finance via yfinance (auto_adjust=True: split- and distribution-adjusted close)",
    "tickers": [
      "SPY",
      "EFA",
      "IEF",
      "GLD"
    ],
    "weights": {
      "SPY": 0.4,
      "EFA": 0.2,
      "IEF": 0.3,
      "GLD": 0.1
    },
    "first_price": "2004-12-31",
    "last_price": "2026-11-30",
    "returns": 5512,
    "data_changed_from_manifest": false
  },
  "settings": {
    "window": 500,
    "sensitivity_window": 250,
    "levels": [
      0.95,
      0.99
    ],
    "mc_simulations": 50000,
    "mc_dof": 5.0,
    "seed": 20261216
  },
  "backtest_period": {
    "first": "2006-12-27",
    "last": "2026-11-30"
  },
  "current": [
    {
      "Method": "Historical",
      "Level": "95 %",
      "VaR": "1.04 %",
      "ES": "1.58 %"
    },
    {
      "Method": "Parametric (normal)",
      "Level": "95 %",
      "VaR": "1.12 %",
      "ES": "1.42 %"
    },
    {
      "Method": "Monte Carlo (Student t, 5 df)",
      "Level": "95 %",
      "VaR": "1.08 %",
      "ES": "1.58 %"
    },
    {
      "Method": "Historical",
      "Level": "99 %",
      "VaR": "2.08 %",
      "ES": "2.46 %"
    },
    {
      "Method": "Parametric (normal)",
      "Level": "99 %",
      "VaR": "1.60 %",
      "ES": "1.84 %"
    },
    {
      "Method": "Monte Carlo (Student t, 5 df)",
      "Level": "99 %",
      "VaR": "1.82 %",
      "ES": "2.50 %"
    }
  ],
  "backtest": [
    {
      "Method": "Historical",
      "Level": "95 %",
      "Forecasts": "5,012",
      "Exceptions": 291,
      "Expected": "250.6",
      "Rate": "5.81 %",
      "Kupiec LR": "6.53 (p = 0.011)",
      "Independence LR": "35.72 (p < 0.001)",
      "Cond. coverage LR": "42.27 (p < 0.001)",
      "Loss / ES on exceptions": "1.07"
    },
    {
      "Method": "Parametric (normal)",
      "Level": "95 %",
      "Forecasts": "5,012",
      "Exceptions": 271,
      "Expected": "250.6",
      "Rate": "5.41 %",
      "Kupiec LR": "1.70 (p = 0.192)",
      "Independence LR": "34.96 (p < 0.001)",
      "Cond. coverage LR": "36.68 (p < 0.001)",
      "Loss / ES on exceptions": "1.29"
    },
    {
      "Method": "Monte Carlo (Student t, 5 df)",
      "Level": "95 %",
      "Forecasts": "5,012",
      "Exceptions": 298,
      "Expected": "250.6",
      "Rate": "5.95 %",
      "Kupiec LR": "8.92 (p = 0.003)",
      "Independence LR": "32.71 (p < 0.001)",
      "Cond. coverage LR": "41.66 (p < 0.001)",
      "Loss / ES on exceptions": "1.14"
    },
    {
      "Method": "Historical",
      "Level": "99 %",
      "Forecasts": "5,012",
      "Exceptions": 75,
      "Expected": "50.1",
      "Rate": "1.50 %",
      "Kupiec LR": "10.83 (p = 0.001)",
      "Independence LR": "23.47 (p < 0.001)",
      "Cond. coverage LR": "34.31 (p < 0.001)",
      "Loss / ES on exceptions": "1.09"
    },
    {
      "Method": "Parametric (normal)",
      "Level": "99 %",
      "Forecasts": "5,012",
      "Exceptions": 119,
      "Expected": "50.1",
      "Rate": "2.37 %",
      "Kupiec LR": "69.00 (p < 0.001)",
      "Independence LR": "36.31 (p < 0.001)",
      "Cond. coverage LR": "105.34 (p < 0.001)",
      "Loss / ES on exceptions": "1.34"
    },
    {
      "Method": "Monte Carlo (Student t, 5 df)",
      "Level": "99 %",
      "Forecasts": "5,012",
      "Exceptions": 91,
      "Expected": "50.1",
      "Rate": "1.82 %",
      "Kupiec LR": "27.13 (p < 0.001)",
      "Independence LR": "33.97 (p < 0.001)",
      "Cond. coverage LR": "61.12 (p < 0.001)",
      "Loss / ES on exceptions": "1.13"
    }
  ],
  "sensitivity": [
    {
      "Method": "Historical",
      "Level": "95 %",
      "Forecasts": "5,012",
      "Exceptions": 287,
      "Expected": "250.6",
      "Rate": "5.73 %",
      "Kupiec LR": "5.33 (p = 0.021)",
      "Independence LR": "20.30 (p < 0.001)",
      "Cond. coverage LR": "25.65 (p < 0.001)",
      "Loss / ES on exceptions": "1.08"
    },
    {
      "Method": "Parametric (normal)",
      "Level": "95 %",
      "Forecasts": "5,012",
      "Exceptions": 279,
      "Expected": "250.6",
      "Rate": "5.57 %",
      "Kupiec LR": "3.27 (p = 0.070)",
      "Independence LR": "15.48 (p < 0.001)",
      "Cond. coverage LR": "18.77 (p < 0.001)",
      "Loss / ES on exceptions": "1.27"
    },
    {
      "Method": "Monte Carlo (Student t, 5 df)",
      "Level": "95 %",
      "Forecasts": "5,012",
      "Exceptions": 307,
      "Expected": "250.6",
      "Rate": "6.13 %",
      "Kupiec LR": "12.51 (p < 0.001)",
      "Independence LR": "16.11 (p < 0.001)",
      "Cond. coverage LR": "28.64 (p < 0.001)",
      "Loss / ES on exceptions": "1.13"
    },
    {
      "Method": "Historical",
      "Level": "99 %",
      "Forecasts": "5,012",
      "Exceptions": 71,
      "Expected": "50.1",
      "Rate": "1.42 %",
      "Kupiec LR": "7.78 (p = 0.005)",
      "Independence LR": "20.64 (p < 0.001)",
      "Cond. coverage LR": "28.43 (p < 0.001)",
      "Loss / ES on exceptions": "1.17"
    },
    {
      "Method": "Parametric (normal)",
      "Level": "99 %",
      "Forecasts": "5,012",
      "Exceptions": 127,
      "Expected": "50.1",
      "Rate": "2.53 %",
      "Kupiec LR": "83.60 (p < 0.001)",
      "Independence LR": "21.56 (p < 0.001)",
      "Cond. coverage LR": "105.19 (p < 0.001)",
      "Loss / ES on exceptions": "1.28"
    },
    {
      "Method": "Monte Carlo (Student t, 5 df)",
      "Level": "99 %",
      "Forecasts": "5,012",
      "Exceptions": 86,
      "Expected": "50.1",
      "Rate": "1.72 %",
      "Kupiec LR": "21.37 (p < 0.001)",
      "Independence LR": "18.89 (p < 0.001)",
      "Cond. coverage LR": "40.27 (p < 0.001)",
      "Loss / ES on exceptions": "1.13"
    }
  ],
  "mc_check": [
    {
      "Level": "95 %",
      "Measure": "VaR",
      "Mean relative gap": "0.62 %",
      "Largest relative gap": "3.11 %"
    },
    {
      "Level": "95 %",
      "Measure": "ES",
      "Mean relative gap": "0.76 %",
      "Largest relative gap": "3.58 %"
    },
    {
      "Level": "99 %",
      "Measure": "VaR",
      "Mean relative gap": "0.99 %",
      "Largest relative gap": "5.01 %"
    },
    {
      "Level": "99 %",
      "Measure": "ES",
      "Mean relative gap": "1.40 %",
      "Largest relative gap": "7.52 %"
    }
  ]
};
