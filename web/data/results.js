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
    "seed": 20261216,
    "significance": 0.05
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
  "backtest_raw": [
    {
      "method": "historical",
      "label": "Historical",
      "level": 0.95,
      "forecasts": 5012,
      "exceptions": 291,
      "expected": 250.60000000000022,
      "rate": 0.058060654429369515,
      "p_uc": 0.010591953272537317,
      "p_ind": 2.280393755318614e-09,
      "p_cc": 6.632807160366475e-10,
      "reject_uc": true,
      "reject_ind": true,
      "reject_cc": true,
      "mean_loss_to_es": 1.0656810821100027
    },
    {
      "method": "normal",
      "label": "Parametric (normal)",
      "level": 0.95,
      "forecasts": 5012,
      "exceptions": 271,
      "expected": 250.60000000000022,
      "rate": 0.05407023144453312,
      "p_uc": 0.19165233515824634,
      "p_ind": 3.3607503510744937e-09,
      "p_cc": 1.0860810738636001e-08,
      "reject_uc": false,
      "reject_ind": true,
      "reject_cc": true,
      "mean_loss_to_es": 1.2909399494420866
    },
    {
      "method": "mc_t",
      "label": "Monte Carlo (Student t, 5 df)",
      "level": 0.95,
      "forecasts": 5012,
      "exceptions": 298,
      "expected": 250.60000000000022,
      "rate": 0.05945730247406225,
      "p_uc": 0.0028179159672727726,
      "p_ind": 1.0671443836064492e-08,
      "p_cc": 9.00239957047286e-10,
      "reject_uc": true,
      "reject_ind": true,
      "reject_cc": true,
      "mean_loss_to_es": 1.144979862355358
    },
    {
      "method": "historical",
      "label": "Historical",
      "level": 0.99,
      "forecasts": 5012,
      "exceptions": 75,
      "expected": 50.12000000000005,
      "rate": 0.014964086193136472,
      "p_uc": 0.001001300101818659,
      "p_ind": 1.2685280593493651e-06,
      "p_cc": 3.5533464773205106e-08,
      "reject_uc": true,
      "reject_ind": true,
      "reject_cc": true,
      "mean_loss_to_es": 1.0938473866113292
    },
    {
      "method": "normal",
      "label": "Parametric (normal)",
      "level": 0.99,
      "forecasts": 5012,
      "exceptions": 119,
      "expected": 50.12000000000005,
      "rate": 0.023743016759776536,
      "p_uc": 9.84616080774747e-17,
      "p_ind": 1.6823680563371767e-09,
      "p_cc": 1.336564175016662e-23,
      "reject_uc": true,
      "reject_ind": true,
      "reject_cc": true,
      "mean_loss_to_es": 1.3387207086999662
    },
    {
      "method": "mc_t",
      "label": "Monte Carlo (Student t, 5 df)",
      "level": 0.99,
      "forecasts": 5012,
      "exceptions": 91,
      "expected": 50.12000000000005,
      "rate": 0.018156424581005588,
      "p_uc": 1.9025268798935434e-07,
      "p_ind": 5.589204785991977e-09,
      "p_cc": 5.348089357895157e-14,
      "reject_uc": true,
      "reject_ind": true,
      "reject_cc": true,
      "mean_loss_to_es": 1.1346646721205067
    }
  ],
  "current_raw": [
    {
      "method": "historical",
      "label": "Historical",
      "level": 0.95,
      "var": 0.010446329414331235,
      "es": 0.0157645372720331
    },
    {
      "method": "normal",
      "label": "Parametric (normal)",
      "level": 0.95,
      "var": 0.011206287077097418,
      "es": 0.014162564563805196
    },
    {
      "method": "mc_t",
      "label": "Monte Carlo (Student t, 5 df)",
      "level": 0.95,
      "var": 0.010765945298434505,
      "es": 0.015797224437816292
    },
    {
      "method": "historical",
      "label": "Historical",
      "level": 0.99,
      "var": 0.020837464206601798,
      "es": 0.024606457543862117
    },
    {
      "method": "normal",
      "label": "Parametric (normal)",
      "level": 0.99,
      "var": 0.01602773457362165,
      "es": 0.018425152165958466
    },
    {
      "method": "mc_t",
      "label": "Monte Carlo (Student t, 5 df)",
      "level": 0.99,
      "var": 0.018213262795471793,
      "es": 0.02502460163554103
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
