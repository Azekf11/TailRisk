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
      "mean_loss_to_es": 1.0656810821100027,
      "rate_ci": [
        0.051745497552325194,
        0.06489642494615347
      ],
      "es_u": 2.4873047886509374,
      "es_p_u": 0.012871507201082391,
      "es_c": 447.2789355036918,
      "es_p_c": 1.8976203742148053e-94,
      "reject_es_u": true,
      "reject_es_c": true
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
      "mean_loss_to_es": 1.2909399494420866,
      "rate_ci": [
        0.04797061695258602,
        0.060695512168834655
      ],
      "es_u": 6.051489698324244,
      "es_p_u": 1.435124639296967e-09,
      "es_c": 446.4522579199799,
      "es_p_c": 2.8610163503847353e-94,
      "reject_es_u": true,
      "reject_es_c": true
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
      "mean_loss_to_es": 1.144979862355358,
      "rate_ci": [
        0.05306878751164234,
        0.06636467265642157
      ],
      "es_u": 5.238163375028486,
      "es_p_u": 1.621824647010804e-07,
      "es_c": 474.98003007886166,
      "es_p_c": 2.0043285945765982e-100,
      "reject_es_u": true,
      "reject_es_c": true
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
      "mean_loss_to_es": 1.0938473866113292,
      "rate_ci": [
        0.011787911360820715,
        0.018721948748066434
      ],
      "es_u": 2.603295739683669,
      "es_p_u": 0.009233226849525948,
      "es_c": 469.49375541013694,
      "es_p_c": 3.060286028059514e-99,
      "reject_es_u": true,
      "reject_es_c": true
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
      "mean_loss_to_es": 1.3387207086999662,
      "rate_ci": [
        0.019707508133449424,
        0.028345448067816782
      ],
      "es_u": 15.948454433418627,
      "es_p_u": 2.920351510364777e-57,
      "es_c": 443.60725627152175,
      "es_p_c": 1.1753269608318547e-93,
      "reject_es_u": true,
      "reject_es_c": true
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
      "mean_loss_to_es": 1.1346646721205067,
      "rate_ci": [
        0.014642964546680601,
        0.0222458296985228
      ],
      "es_u": 7.210306140006669,
      "es_p_u": 5.582622279468512e-13,
      "es_c": 581.9801587138089,
      "es_p_c": 1.5813649153951147e-123,
      "reject_es_u": true,
      "reject_es_c": true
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
  ],
  "extension": [
    {
      "Method": "Historical",
      "Level": "95 %",
      "Exceptions (expected)": "291 (250.6)",
      "Rate [95 % CI]": "5.81 % [5.17 %, 6.49 %]",
      "Kupiec": "p = 0.011",
      "Independence": "p < 0.001",
      "ES test U": "2.49 (p = 0.013)",
      "ES test C (5 lags)": "447.28 (p < 0.001)"
    },
    {
      "Method": "Parametric (normal)",
      "Level": "95 %",
      "Exceptions (expected)": "271 (250.6)",
      "Rate [95 % CI]": "5.41 % [4.80 %, 6.07 %]",
      "Kupiec": "p = 0.192",
      "Independence": "p < 0.001",
      "ES test U": "6.05 (p < 0.001)",
      "ES test C (5 lags)": "446.45 (p < 0.001)"
    },
    {
      "Method": "Monte Carlo (Student t, 5 df)",
      "Level": "95 %",
      "Exceptions (expected)": "298 (250.6)",
      "Rate [95 % CI]": "5.95 % [5.31 %, 6.64 %]",
      "Kupiec": "p = 0.003",
      "Independence": "p < 0.001",
      "ES test U": "5.24 (p < 0.001)",
      "ES test C (5 lags)": "474.98 (p < 0.001)"
    },
    {
      "Method": "EWMA normal (RiskMetrics)",
      "Level": "95 %",
      "Exceptions (expected)": "280 (250.6)",
      "Rate [95 % CI]": "5.59 % [4.97 %, 6.26 %]",
      "Kupiec": "p = 0.061",
      "Independence": "p = 0.383",
      "ES test U": "5.15 (p < 0.001)",
      "ES test C (5 lags)": "46.05 (p < 0.001)"
    },
    {
      "Method": "Filtered historical (FHS)",
      "Level": "95 %",
      "Exceptions (expected)": "263 (250.6)",
      "Rate [95 % CI]": "5.25 % [4.65 %, 5.90 %]",
      "Kupiec": "p = 0.425",
      "Independence": "p = 0.160",
      "ES test U": "0.15 (p = 0.877)",
      "ES test C (5 lags)": "36.20 (p < 0.001)"
    },
    {
      "Method": "Historical",
      "Level": "99 %",
      "Exceptions (expected)": "75 (50.1)",
      "Rate [95 % CI]": "1.50 % [1.18 %, 1.87 %]",
      "Kupiec": "p = 0.001",
      "Independence": "p < 0.001",
      "ES test U": "2.60 (p = 0.009)",
      "ES test C (5 lags)": "469.49 (p < 0.001)"
    },
    {
      "Method": "Parametric (normal)",
      "Level": "99 %",
      "Exceptions (expected)": "119 (50.1)",
      "Rate [95 % CI]": "2.37 % [1.97 %, 2.83 %]",
      "Kupiec": "p < 0.001",
      "Independence": "p < 0.001",
      "ES test U": "15.95 (p < 0.001)",
      "ES test C (5 lags)": "443.61 (p < 0.001)"
    },
    {
      "Method": "Monte Carlo (Student t, 5 df)",
      "Level": "99 %",
      "Exceptions (expected)": "91 (50.1)",
      "Rate [95 % CI]": "1.82 % [1.46 %, 2.22 %]",
      "Kupiec": "p < 0.001",
      "Independence": "p < 0.001",
      "ES test U": "7.21 (p < 0.001)",
      "ES test C (5 lags)": "581.98 (p < 0.001)"
    },
    {
      "Method": "EWMA normal (RiskMetrics)",
      "Level": "99 %",
      "Exceptions (expected)": "111 (50.1)",
      "Rate [95 % CI]": "2.21 % [1.83 %, 2.66 %]",
      "Kupiec": "p < 0.001",
      "Independence": "p = 0.049",
      "ES test U": "12.50 (p < 0.001)",
      "ES test C (5 lags)": "51.72 (p < 0.001)"
    },
    {
      "Method": "Filtered historical (FHS)",
      "Level": "99 %",
      "Exceptions (expected)": "68 (50.1)",
      "Rate [95 % CI]": "1.36 % [1.06 %, 1.72 %]",
      "Kupiec": "p = 0.016",
      "Independence": "p < 0.001",
      "ES test U": "-0.10 (p = 0.921)",
      "ES test C (5 lags)": "34.14 (p < 0.001)"
    }
  ],
  "extension_raw": [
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
      "mean_loss_to_es": 1.0656810821100027,
      "rate_ci": [
        0.051745497552325194,
        0.06489642494615347
      ],
      "es_u": 2.4873047886509374,
      "es_p_u": 0.012871507201082391,
      "es_c": 447.2789355036918,
      "es_p_c": 1.8976203742148053e-94,
      "reject_es_u": true,
      "reject_es_c": true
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
      "mean_loss_to_es": 1.2909399494420866,
      "rate_ci": [
        0.04797061695258602,
        0.060695512168834655
      ],
      "es_u": 6.051489698324244,
      "es_p_u": 1.435124639296967e-09,
      "es_c": 446.4522579199799,
      "es_p_c": 2.8610163503847353e-94,
      "reject_es_u": true,
      "reject_es_c": true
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
      "mean_loss_to_es": 1.144979862355358,
      "rate_ci": [
        0.05306878751164234,
        0.06636467265642157
      ],
      "es_u": 5.238163375028486,
      "es_p_u": 1.621824647010804e-07,
      "es_c": 474.98003007886166,
      "es_p_c": 2.0043285945765982e-100,
      "reject_es_u": true,
      "reject_es_c": true
    },
    {
      "method": "ewma",
      "label": "EWMA normal (RiskMetrics)",
      "level": 0.95,
      "forecasts": 5012,
      "exceptions": 280,
      "expected": 250.60000000000022,
      "rate": 0.055865921787709494,
      "p_uc": 0.06123618613889724,
      "p_ind": 0.38311257564046197,
      "p_cc": 0.11785070388331664,
      "reject_uc": false,
      "reject_ind": false,
      "reject_cc": false,
      "mean_loss_to_es": 1.172032718295922,
      "rate_ci": [
        0.049668190122585734,
        0.06258704051159018
      ],
      "es_u": 5.150439945114668,
      "es_p_u": 2.5987613717546863e-07,
      "es_c": 46.048686433794806,
      "es_p_c": 8.877165046197854e-09,
      "reject_es_u": true,
      "reject_es_c": true
    },
    {
      "method": "fhs",
      "label": "Filtered historical (FHS)",
      "level": 0.95,
      "forecasts": 5012,
      "exceptions": 263,
      "expected": 250.60000000000022,
      "rate": 0.052474062250598565,
      "p_uc": 0.4251587252085134,
      "p_ind": 0.16013584562462407,
      "p_cc": 0.27060625600911625,
      "reject_uc": false,
      "reject_ind": false,
      "reject_cc": false,
      "mean_loss_to_es": 1.0077094579973,
      "rate_ci": [
        0.0464632812757895,
        0.059012543610489014
      ],
      "es_u": 0.1544200517185138,
      "es_p_u": 0.8772785442972963,
      "es_c": 36.197151737066434,
      "es_p_c": 8.673467137912255e-07,
      "reject_es_u": false,
      "reject_es_c": true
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
      "mean_loss_to_es": 1.0938473866113292,
      "rate_ci": [
        0.011787911360820715,
        0.018721948748066434
      ],
      "es_u": 2.603295739683669,
      "es_p_u": 0.009233226849525948,
      "es_c": 469.49375541013694,
      "es_p_c": 3.060286028059514e-99,
      "reject_es_u": true,
      "reject_es_c": true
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
      "mean_loss_to_es": 1.3387207086999662,
      "rate_ci": [
        0.019707508133449424,
        0.028345448067816782
      ],
      "es_u": 15.948454433418627,
      "es_p_u": 2.920351510364777e-57,
      "es_c": 443.60725627152175,
      "es_p_c": 1.1753269608318547e-93,
      "reject_es_u": true,
      "reject_es_c": true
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
      "mean_loss_to_es": 1.1346646721205067,
      "rate_ci": [
        0.014642964546680601,
        0.0222458296985228
      ],
      "es_u": 7.210306140006669,
      "es_p_u": 5.582622279468512e-13,
      "es_c": 581.9801587138089,
      "es_p_c": 1.5813649153951147e-123,
      "reject_es_u": true,
      "reject_es_c": true
    },
    {
      "method": "ewma",
      "label": "EWMA normal (RiskMetrics)",
      "level": 0.99,
      "forecasts": 5012,
      "exceptions": 111,
      "expected": 50.12000000000005,
      "rate": 0.022146847565841978,
      "p_uc": 9.324628744985754e-14,
      "p_ind": 0.049482819128098404,
      "p_cc": 1.2707023453339993e-13,
      "reject_uc": true,
      "reject_ind": true,
      "reject_cc": true,
      "mean_loss_to_es": 1.1950616733255113,
      "rate_ci": [
        0.018253141634367837,
        0.026609956948337232
      ],
      "es_u": 12.501151240255872,
      "es_p_u": 7.357796795010383e-36,
      "es_c": 51.72168961503807,
      "es_p_c": 6.15239387398847e-10,
      "reject_es_u": true,
      "reject_es_c": true
    },
    {
      "method": "fhs",
      "label": "Filtered historical (FHS)",
      "level": 0.99,
      "forecasts": 5012,
      "exceptions": 68,
      "expected": 50.12000000000005,
      "rate": 0.013567438148443736,
      "p_uc": 0.01605885909307393,
      "p_ind": 0.00029447423198865634,
      "p_cc": 7.834175490045032e-05,
      "reject_uc": true,
      "reject_ind": true,
      "reject_cc": true,
      "mean_loss_to_es": 0.9926481931910622,
      "rate_ci": [
        0.010550633251737508,
        0.017168656359930874
      ],
      "es_u": -0.09953515439831043,
      "es_p_u": 0.9207133773017397,
      "es_c": 34.13677058728687,
      "es_p_c": 2.2362863158402674e-06,
      "reject_es_u": false,
      "reject_es_c": true
    }
  ],
  "traffic_light": [
    {
      "Method": "Historical",
      "Green (0-4)": "68.2 %",
      "Yellow (5-9)": "22.9 %",
      "Red (10+)": "8.9 %",
      "Most exceptions in 250 days": 18
    },
    {
      "Method": "Parametric (normal)",
      "Green (0-4)": "52.3 %",
      "Yellow (5-9)": "22.8 %",
      "Red (10+)": "24.9 %",
      "Most exceptions in 250 days": 26
    },
    {
      "Method": "Monte Carlo (Student t, 5 df)",
      "Green (0-4)": "57.5 %",
      "Yellow (5-9)": "30.3 %",
      "Red (10+)": "12.2 %",
      "Most exceptions in 250 days": 23
    },
    {
      "Method": "EWMA normal (RiskMetrics)",
      "Green (0-4)": "29.0 %",
      "Yellow (5-9)": "65.3 %",
      "Red (10+)": "5.7 %",
      "Most exceptions in 250 days": 14
    },
    {
      "Method": "Filtered historical (FHS)",
      "Green (0-4)": "71.6 %",
      "Yellow (5-9)": "28.4 %",
      "Red (10+)": "0.0 %",
      "Most exceptions in 250 days": 8
    }
  ],
  "traffic_light_raw": [
    {
      "method": "historical",
      "days": 4763,
      "green": 0.6823430610959479,
      "yellow": 0.22905731681713207,
      "red": 0.08859962208692,
      "max_exceptions": 18
    },
    {
      "method": "normal",
      "days": 4763,
      "green": 0.5227797606550494,
      "yellow": 0.22842746168381273,
      "red": 0.24879277766113794,
      "max_exceptions": 26
    },
    {
      "method": "mc_t",
      "days": 4763,
      "green": 0.5750577367205543,
      "yellow": 0.3029603191266009,
      "red": 0.12198194415284484,
      "max_exceptions": 23
    },
    {
      "method": "ewma",
      "days": 4763,
      "green": 0.2901532647491077,
      "yellow": 0.6527398698299391,
      "red": 0.05710686542095318,
      "max_exceptions": 14
    },
    {
      "method": "fhs",
      "days": 4763,
      "green": 0.7159353348729792,
      "yellow": 0.2840646651270208,
      "red": 0.0,
      "max_exceptions": 8
    }
  ],
  "current_ext_raw": [
    {
      "method": "ewma",
      "label": "EWMA normal (RiskMetrics)",
      "level": 0.95,
      "var": 0.017192765189875083,
      "es": 0.02156042116607708
    },
    {
      "method": "fhs",
      "label": "Filtered historical (FHS)",
      "level": 0.95,
      "var": 0.01761556325097499,
      "es": 0.027705064101391973
    },
    {
      "method": "ewma",
      "label": "EWMA normal (RiskMetrics)",
      "level": 0.99,
      "var": 0.024316055904912003,
      "es": 0.027858042515337633
    },
    {
      "method": "fhs",
      "label": "Filtered historical (FHS)",
      "level": 0.99,
      "var": 0.03309865355709064,
      "es": 0.044743048002932786
    }
  ]
};
