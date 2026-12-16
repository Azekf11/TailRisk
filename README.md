# TailRisk

One-day Value at Risk (VaR) and Expected Shortfall (ES) of a fixed four-ETF portfolio, measured
three ways: historical, parametric (normal) and Monte Carlo (Student t).
Each method is backtested out of sample over about twenty years of daily data (2006-12-27 to
2026-11-30), with the Kupiec and
Christoffersen tests, to check whether losses exceed the VaR as often as they should.

**Live demo:** <https://azekf11.github.io/TailRisk/>

![Out-of-sample 99 % VaR and realised losses for the three methods](results/figures/3_var99_backtest.png)

## Main results

- At 99 %, all three methods have too many exceptions, and the Kupiec test rejects each of them
  at 5 %. The normal model does worst; the historical method comes closest.
- At 95 %, all three exception rates are a little above 5 %; Kupiec rejects the historical and
  Monte Carlo methods but not the normal one (p = 0.19); the conditional coverage test rejects all
  six cases. With the same variance, a Student t with 5 degrees of
  freedom has a lower 95 % quantile than the normal (stated before the run), hence more
  exceptions at that level.
- Exceptions cluster in crises, mainly 2008 and March 2020, also 2011, 2022 and 2025. The
  independence test rejects for every method and level, which was expected in advance: none of the three methods models changing volatility.
- On exception days, losses are on average larger than the ES forecast (average ratio 1.07 to
  1.34 across methods and levels). This is a description, not an ES backtest.

### Current one-day risk

<!-- current:start -->
One-day VaR and ES for the day after 2026-11-30, from the last 500 daily returns, as a share of portfolio value.

| Method | Level | VaR | ES |
|---|---|---|---|
| Historical | 95 % | 1.04 % | 1.58 % |
| Parametric (normal) | 95 % | 1.12 % | 1.42 % |
| Monte Carlo (Student t, 5 df) | 95 % | 1.08 % | 1.58 % |
| Historical | 99 % | 2.08 % | 2.46 % |
| Parametric (normal) | 99 % | 1.60 % | 1.84 % |
| Monte Carlo (Student t, 5 df) | 99 % | 1.82 % | 2.50 % |
<!-- current:end -->

### Backtest

<!-- backtest:start -->
Window W = 500; 5,012 one-day forecasts from 2006-12-27 to 2026-11-30.

| Method | Level | Forecasts | Exceptions | Expected | Rate | Kupiec LR | Independence LR | Cond. coverage LR | Loss / ES on exceptions |
|---|---|---|---|---|---|---|---|---|---|
| Historical | 95 % | 5,012 | 291 | 250.6 | 5.81 % | 6.53 (p = 0.011) | 35.72 (p < 0.001) | 42.27 (p < 0.001) | 1.07 |
| Parametric (normal) | 95 % | 5,012 | 271 | 250.6 | 5.41 % | 1.70 (p = 0.192) | 34.96 (p < 0.001) | 36.68 (p < 0.001) | 1.29 |
| Monte Carlo (Student t, 5 df) | 95 % | 5,012 | 298 | 250.6 | 5.95 % | 8.92 (p = 0.003) | 32.71 (p < 0.001) | 41.66 (p < 0.001) | 1.14 |
| Historical | 99 % | 5,012 | 75 | 50.1 | 1.50 % | 10.83 (p = 0.001) | 23.47 (p < 0.001) | 34.31 (p < 0.001) | 1.09 |
| Parametric (normal) | 99 % | 5,012 | 119 | 50.1 | 2.37 % | 69.00 (p < 0.001) | 36.31 (p < 0.001) | 105.34 (p < 0.001) | 1.34 |
| Monte Carlo (Student t, 5 df) | 99 % | 5,012 | 91 | 50.1 | 1.82 % | 27.13 (p < 0.001) | 33.97 (p < 0.001) | 61.12 (p < 0.001) | 1.13 |
<!-- backtest:end -->

"Loss / ES on exceptions" is the average of realised loss divided by the ES forecast on exception
days. It is descriptive only and not comparable across methods, since each method has its own
exception days.

<details>
<summary>Sensitivity: 250-day window on the same forecast days</summary>

<!-- sensitivity:start -->
Window W = 250, same 5,012 forecast days.

| Method | Level | Forecasts | Exceptions | Expected | Rate | Kupiec LR | Independence LR | Cond. coverage LR |
|---|---|---|---|---|---|---|---|---|
| Historical | 95 % | 5,012 | 287 | 250.6 | 5.73 % | 5.33 (p = 0.021) | 20.30 (p < 0.001) | 25.65 (p < 0.001) |
| Parametric (normal) | 95 % | 5,012 | 279 | 250.6 | 5.57 % | 3.27 (p = 0.070) | 15.48 (p < 0.001) | 18.77 (p < 0.001) |
| Monte Carlo (Student t, 5 df) | 95 % | 5,012 | 307 | 250.6 | 6.13 % | 12.51 (p < 0.001) | 16.11 (p < 0.001) | 28.64 (p < 0.001) |
| Historical | 99 % | 5,012 | 71 | 50.1 | 1.42 % | 7.78 (p = 0.005) | 20.64 (p < 0.001) | 28.43 (p < 0.001) |
| Parametric (normal) | 99 % | 5,012 | 127 | 50.1 | 2.53 % | 83.60 (p < 0.001) | 21.56 (p < 0.001) | 105.19 (p < 0.001) |
| Monte Carlo (Student t, 5 df) | 99 % | 5,012 | 86 | 50.1 | 1.72 % | 21.37 (p < 0.001) | 18.89 (p < 0.001) | 40.27 (p < 0.001) |
<!-- sensitivity:end -->

</details>

<details>
<summary>Monte Carlo check against the closed form</summary>

<!-- mccheck:start -->
Relative gap |Monte Carlo / closed-form Student t - 1|, over every forecast date (50,000 draws each).

| Level | Measure | Mean relative gap | Largest relative gap |
|---|---|---|---|
| 95 % | VaR | 0.62 % | 3.11 % |
| 95 % | ES | 0.76 % | 3.58 % |
| 99 % | VaR | 0.99 % | 5.01 % |
| 99 % | ES | 1.40 % | 7.52 % |
<!-- mccheck:end -->

</details>

All tables above are written by `python -m tailrisk.run`; full results in
[results/summary.md](results/summary.md) and the CSV files in [results/](results/).

## Method and assumptions

Every choice was written down and reviewed in [docs/METHOD.md](docs/METHOD.md) before the first
backtest was run; later changes are listed at its end.

- **Portfolio**: SPY 40 %, EFA 20 %, IEF 30 %, GLD 10 %, rebalanced to these weights at every
  close (constant mix). The weights are round allocation numbers, not fitted.
- **Losses**: L = −R, as a share of portfolio value. VaR and ES are positive losses.
- **Historical**: VaR is the empirical quantile L(k), k = ⌈nα⌉, of the last n = 500 daily losses;
  ES is the Acerbi–Tasche average of the worst (1 − α) share.
- **Parametric**: R ~ N(m, s²) with the window's mean and standard deviation:
  VaR = −m + s·z_α, ES = −m + s·φ(z_α)/(1 − α).
- **Monte Carlo**: fund returns from a multivariate Student t with 5 degrees of freedom (fixed,
  not fitted), the window's mean vector and covariance, 50,000 draws per date, seed 20261216.
  A closed form exists for this model; it is used as a check of the simulation.
- **Backtest**: at the close of day t, the window is the 500 returns up to t; the forecast is for
  the loss of day t + 1. An exception is a loss strictly above the VaR.
- **Tests**: Kupiec unconditional coverage (χ², 1 df), Christoffersen independence (χ², 1 df)
  and conditional coverage (χ², 2 df), 5 % significance.

## Limits

- No GARCH or other volatility model, so the VaR adapts slowly when a crisis starts; this is the
  likely main reason for the clustered exceptions. Left out on purpose to keep the comparison readable.
- ES is only described on exception days, not formally backtested. The historical ES at 99 % is
  the average of only 5 losses.
- One portfolio, one data source and fixed weights. The fund list was chosen in 2026, knowing these
  funds exist and cover 2008 (mild hindsight; no weight uses return data).
- The six tests of each kind use the same losses and are not a family-wise test. A test that
  does not reject does not prove a model right.
- The Student t with 5 degrees of freedom is an assumption, not an estimate.
- Not investment advice, no trading strategy, no return forecast.

## Reproduce

Python 3.14 (CI) and the pinned versions in `requirements*.txt`. Install from the requirements
files: the Monte Carlo draws depend on the numpy version.

```bash
python -m venv .venv
source .venv/bin/activate              # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
pip install -e . --no-deps

python -m tailrisk.data download       # once, explicit: Yahoo prices into data/cache/ (git-ignored)
python -m tailrisk.data check          # dates, columns, missing values
python -m tailrisk.run                 # every table and figure, 2 to 5 minutes, no download

python -m tailrisk.run --demo          # same pipeline on SYNTHETIC prices, into results-demo/
ruff check . && ruff format --check . && mypy && pytest
```

`python -m tailrisk.run` stops if the local cache does not match
[data/manifest.json](data/manifest.json). A later download usually will not match, because Yahoo
rescales adjusted prices after each distribution; see [data/README.md](data/README.md).

## Data

Yahoo Finance daily closes adjusted for splits and distributions, via `yfinance`, for SPY, EFA,
IEF and GLD in USD, from 2004-12-31 to 2026-11-30 (downloaded on 2026-12-16). The prices are not
redistributed here; [data/README.md](data/README.md) explains how to rebuild them, and
[results/data_checks.md](results/data_checks.md) lists the validation results.

## Web demo

Live at <https://azekf11.github.io/TailRisk/>. A static page in [web/](web/) shows the figures and tables, read from `web/data/results.js` (a
copy of `results.json`);
nothing is recomputed in the browser. To view it locally, open `web/index.html`. To publish it
with GitHub Pages: Settings → Pages → Source: GitHub Actions; the workflow
`.github/workflows/pages.yml` then deploys it on every push to `main` that touches `web/` or the
figures.

## Layout

```
src/tailrisk/   data.py (download, checks), risk.py (VaR/ES), backtest.py, stats.py (tests),
                plots.py, run.py (entry point), synthetic.py (test data)
tests/          unit tests: analytic VaR/ES, hand-computed cases, no look-ahead, edge cases
data/           manifest.json and data notes (prices cached locally, not committed)
results/        generated tables and figures
docs/           METHOD.md (method fixed before the backtest), RAPPORT.md (short report, French)
web/            static demo
```

## License

MIT.
