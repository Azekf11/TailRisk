# Changelog

Each step was declared in [docs/METHOD.md](docs/METHOD.md) before being computed; the commit that
declares it is listed so the order can be checked.

## 2.1 — 2026-12-23: how reliable are the p-values?

- Exact binomial p-value for Kupiec, permutation test for independence, Monte Carlo p-values for
  conditional coverage and both ES tests; exact power of Kupiec over 250 and 5,012 days.
- Declared in METHOD.md section 10 (commit `86477a9`, before anything was computed). The version
  tightened after review was written before the run but committed in the same second as the code
  (`44f3cec`), so its timing cannot be checked in Git; section 10.5 also checks the original
  prediction, which was wrong. Outcome: one decision out of 50 is not robust; the chi-squared
  p-values of the conditional ES test are far too small.
- Test coverage reported in CI.

## 2.0 — 2026-12-16: volatility scaling and a formal ES test

- EWMA normal (RiskMetrics) and filtered historical simulation; Du and Escanciano ES tests; exact
  intervals; Basel traffic light; exceptions per year.
- Declared in METHOD.md section 9 (commit `edaf57e`), tightened after review before running
  (`34e98f2`). Outcome in section 9.6, including a wrong prediction.

## 1.1 — 2026-12-16: audit and new demo page

- Tests that tie the documents to the generated results; documentation fixes; new demo page.

## 1.0 — 2026-12-16: main analysis

- Historical, normal and Monte Carlo Student t VaR and ES on a fixed four-ETF portfolio;
  out-of-sample backtest with Kupiec and Christoffersen tests.
