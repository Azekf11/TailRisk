# TailRisk

One-day Value at Risk (VaR) and Expected Shortfall (ES) of a fixed four-ETF portfolio, measured
three ways: historical, parametric (normal) and Monte Carlo (Student t).
Each method is backtested out of sample over about twenty years of daily data (2006-12-27 to
2026-11-30), with the Kupiec and Christoffersen tests, to check whether losses exceed the VaR as
often as they should. A second step adds two volatility-scaled methods (EWMA and filtered
historical simulation) and a formal Expected Shortfall backtest.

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

## Second step: volatility scaling and a formal ES test

The main results left two open points: ES was only described, and every method missed in
clusters. Two standard volatility-scaled methods (EWMA normal, the RiskMetrics model with
λ = 0.94, and filtered historical simulation, FHS) and a formal ES backtest (Du and Escanciano,
2017) were therefore added. They were written down and committed in
[docs/METHOD.md](docs/METHOD.md) section 9 after the main results but before being run, with
predictions, and are reported apart from the main analysis.

![VaR 99 % of the two volatility-scaled methods](results/figures/7_var99_scaled.png)

- FHS comes closest to the promised coverage: 68 exceptions at 99 % for about 50 expected
  (1.36 %, Kupiec still rejects, p = 0.016) and 263 for about 251 at 95 % (not rejected). The
  unconditional ES test does not reject it (U = −0.10 at 99 %, 0.15 at 95 %); the conditional ES
  test, which looks at clustering of tail days, still rejects it at both levels (p < 0.001), as it
  rejects all five methods.
- EWMA normal reacts to volatility but keeps normal tails: 111 exceptions at 99 %, against 68 for
  FHS with the same volatility estimate, and the unconditional ES test rejects it with U > 0. Tail
  shape, not only slow volatility, accounts for part of the normal model's misses.
- The ES test rejects all three static methods at 99 % with U > 0, as predicted; this follows
  mostly from their exception rates.
- Volatility scaling removes most of the clustering, not all of it. At 95 % the independence
  test no longer rejects EWMA or FHS. At 99 % it still does (EWMA p = 0.049, FHS p < 0.001): six
  times a miss follows a miss (11 exceptions, on the same days for both methods), on the first
  days of sudden shocks (June 2013, August 2015, February 2018, February 2020, April 2025),
  before the volatility estimate has risen. The prediction that independence would not be
  rejected at 99 % was wrong.
- Basel traffic light at 99 %: over all windows of 250 forecasts, FHS is never in the red zone
  (at most 8 exceptions); the static methods are red 8.9 % to 24.9 % of the time.

![VaR 99 % exceptions per year](results/figures/6_exceptions_by_year.png)

<!-- extension:start -->
Extensions declared in docs/METHOD.md section 9 after the main results, before being run. Same 5,012 forecast days, W = 500. Rate interval: exact Clopper-Pearson, assumes independent exceptions. ES test: Du and Escanciano (2017); U > 0 means tail risk understated.

| Method | Level | Exceptions (expected) | Rate [95 % CI] | Kupiec | Independence | ES test U | ES test C (5 lags) |
|---|---|---|---|---|---|---|---|
| Historical | 95 % | 291 (250.6) | 5.81 % [5.17 %, 6.49 %] | p = 0.011 | p < 0.001 | 2.49 (p = 0.013) | 447.28 (p < 0.001) |
| Parametric (normal) | 95 % | 271 (250.6) | 5.41 % [4.80 %, 6.07 %] | p = 0.192 | p < 0.001 | 6.05 (p < 0.001) | 446.45 (p < 0.001) |
| Monte Carlo (Student t, 5 df) | 95 % | 298 (250.6) | 5.95 % [5.31 %, 6.64 %] | p = 0.003 | p < 0.001 | 5.24 (p < 0.001) | 474.98 (p < 0.001) |
| EWMA normal (RiskMetrics) | 95 % | 280 (250.6) | 5.59 % [4.97 %, 6.26 %] | p = 0.061 | p = 0.383 | 5.15 (p < 0.001) | 46.05 (p < 0.001) |
| Filtered historical (FHS) | 95 % | 263 (250.6) | 5.25 % [4.65 %, 5.90 %] | p = 0.425 | p = 0.160 | 0.15 (p = 0.877) | 36.20 (p < 0.001) |
| Historical | 99 % | 75 (50.1) | 1.50 % [1.18 %, 1.87 %] | p = 0.001 | p < 0.001 | 2.60 (p = 0.009) | 469.49 (p < 0.001) |
| Parametric (normal) | 99 % | 119 (50.1) | 2.37 % [1.97 %, 2.83 %] | p < 0.001 | p < 0.001 | 15.95 (p < 0.001) | 443.61 (p < 0.001) |
| Monte Carlo (Student t, 5 df) | 99 % | 91 (50.1) | 1.82 % [1.46 %, 2.22 %] | p < 0.001 | p < 0.001 | 7.21 (p < 0.001) | 581.98 (p < 0.001) |
| EWMA normal (RiskMetrics) | 99 % | 111 (50.1) | 2.21 % [1.83 %, 2.66 %] | p < 0.001 | p = 0.049 | 12.50 (p < 0.001) | 51.72 (p < 0.001) |
| Filtered historical (FHS) | 99 % | 68 (50.1) | 1.36 % [1.06 %, 1.72 %] | p = 0.016 | p < 0.001 | -0.10 (p = 0.921) | 34.14 (p < 0.001) |
<!-- extension:end -->

<!-- traffic:start -->
Basel zones of the 99 % VaR over every window of 250 consecutive forecasts (4,763 overlapping windows, descriptive only).

| Method | Green (0-4) | Yellow (5-9) | Red (10+) | Most exceptions in 250 days |
|---|---|---|---|---|
| Historical | 68.2 % | 22.9 % | 8.9 % | 18 |
| Parametric (normal) | 52.3 % | 22.8 % | 24.9 % | 26 |
| Monte Carlo (Student t, 5 df) | 57.5 % | 30.3 % | 12.2 % | 23 |
| EWMA normal (RiskMetrics) | 29.0 % | 65.3 % | 5.7 % | 14 |
| Filtered historical (FHS) | 71.6 % | 28.4 % | 0.0 % | 8 |
<!-- traffic:end -->

## How reliable are the p-values?

The p-values above come from large-sample approximations. A third step, declared in
[docs/METHOD.md](docs/METHOD.md) section 10 before being run, recomputes them without those
approximations: exact binomial for Kupiec, 9,999 shuffles of the exception days for
independence, 9,999 simulated series for the other tests. It also computes the power of Kupiec.

- Out of 50 decisions at 5 %, one is not robust: the EWMA independence test at 99 % has p = 0.049
  with the chi-squared approximation but p = 0.114 by permutation. It stays rejected under the
  rule fixed in advance, which uses the asymptotic p-values. The rejections of the three static
  methods all hold.
- The chi-squared approximation of the conditional ES test is anti-conservative: its p-values
  are about 3,200 times (FHS, 99 %) to 2.9 million times (EWMA, 99 %) too small, although the
  simulated p-values remain below 0.05.
- The predictions written before the run were wrong in two places: the asymptotic p-value fell
  outside the simulated interval in 7 of 40 comparisons, and the original 17 December prediction
  of agreement within a factor of two failed for the conditional ES test.
- Power: with one year of data (250 days), Kupiec catches a 99 % VaR that is really breached 2 %
  of the time in only 24 % of cases; over the 5,012 days of this backtest it does so 99.99 % of
  the time. Over
  250 days the usual chi-squared rule also rejects a correct model 9.5 % of the time instead of
  5 %, mostly because a year without any exception already counts as a rejection.

![Power of the Kupiec test](results/figures/8_kupiec_power.png)

<details>
<summary>All p-values: asymptotic / small-sample</summary>

<!-- smallsample:start -->
Section 10 of docs/METHOD.md, declared before being run. Each cell: asymptotic / small-sample p-value (Kupiec exact binomial; independence 9,999 shuffles; others 9,999 Monte Carlo series; smallest reportable 0.0001). Decisions stay on the asymptotic values.

| Method | Level | Kupiec | Independence | Cond. coverage | ES test U | ES test C |
|---|---|---|---|---|---|---|
| Historical | 95 % | 0.011 / 0.011 | 2.3e-09 / 1.0e-04 | 6.6e-10 / 1.0e-04 | 0.013 / 0.014 | 1.9e-94 / 1.0e-04 |
| Parametric (normal) | 95 % | 0.192 / 0.195 | 3.4e-09 / 1.0e-04 | 1.1e-08 / 1.0e-04 | 1.4e-09 / 1.0e-04 | 2.9e-94 / 1.0e-04 |
| Monte Carlo (Student t, 5 df) | 95 % | 0.003 / 0.003 | 1.1e-08 / 1.0e-04 | 9.0e-10 / 1.0e-04 | 1.6e-07 / 1.0e-04 | 2.0e-100 / 1.0e-04 |
| EWMA normal (RiskMetrics) | 95 % | 0.061 / 0.065 | 0.383 / 0.412 | 0.118 / 0.121 | 2.6e-07 / 1.0e-04 | 8.9e-09 / 1.0e-04 |
| Filtered historical (FHS) | 95 % | 0.425 / 0.437 | 0.160 / 0.203 | 0.271 / 0.285 | 0.877 / 0.878 | 8.7e-07 / 2.0e-04 |
| Historical | 99 % | 0.001 / 0.001 | 1.3e-06 / 1.0e-04 | 3.6e-08 / 1.0e-04 | 0.009 / 0.010 | 3.1e-99 / 1.0e-04 |
| Parametric (normal) | 99 % | 9.8e-17 / 1.0e-16 | 1.7e-09 / 1.0e-04 | 1.3e-23 / 1.0e-04 | 2.9e-57 / 1.0e-04 | 1.2e-93 / 1.0e-04 |
| Monte Carlo (Student t, 5 df) | 99 % | 1.9e-07 / 2.6e-07 | 5.6e-09 / 1.0e-04 | 5.3e-14 / 1.0e-04 | 5.6e-13 / 1.0e-04 | 1.6e-123 / 1.0e-04 |
| EWMA normal (RiskMetrics) | 99 % | 9.3e-14 / 8.6e-14 | 0.049 / 0.114 | 1.3e-13 / 1.0e-04 | 7.4e-36 / 1.0e-04 | 6.2e-10 / 0.002 |
| Filtered historical (FHS) | 99 % | 0.016 / 0.019 | 2.9e-04 / 1.0e-04 | 7.8e-05 / 2.0e-04 | 0.921 / 0.919 | 2.2e-06 / 0.007 |
<!-- smallsample:end -->

</details>

<!-- power:start -->
Probability that Kupiec (asymptotic rule, 5 %) rejects a 99 % VaR whose true exception rate is the one shown; exact binomial calculation.

| True rate | Power, T = 250 | Exact rule, T = 250 | Power, T = 5,012 | Exact rule, T = 5,012 |
|---|---|---|---|---|
| 1.0 % | 9.5 % | 1.4 % | 4.6 % | 4.6 % |
| 1.2 % | 8.1 % | 3.3 % | 28.2 % | 28.2 % |
| 1.5 % | 10.8 % | 8.5 % | 89.5 % | 89.5 % |
| 2.0 % | 24.3 % | 23.6 % | 100.0 % | 100.0 % |
| 2.5 % | 43.6 % | 43.4 % | 100.0 % | 100.0 % |
<!-- power:end -->

<details>
<summary>Current risk of the volatility-scaled methods</summary>

<!-- currentext:start -->
Volatility-scaled methods, day after 2026-11-30.

| Method | Level | VaR | ES |
|---|---|---|---|
| EWMA normal (RiskMetrics) | 95 % | 1.72 % | 2.16 % |
| Filtered historical (FHS) | 95 % | 1.76 % | 2.77 % |
| EWMA normal (RiskMetrics) | 99 % | 2.43 % | 2.79 % |
| Filtered historical (FHS) | 99 % | 3.31 % | 4.47 % |
<!-- currentext:end -->

</details>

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
- **Second step** (method section 9): EWMA variance σ²(t+1) = 0.94 σ²(t) + 0.06 R(t)², used with
  a normal (EWMA) or to rescale the window's returns (FHS); Du and Escanciano ES test on the
  cumulative violations H = (p − u)/p 1{u ≤ p}, where u is the forecast probability of the
  realised return; exact Clopper-Pearson intervals; Basel zones over 250-forecast windows.

## Limits

- The three main methods have no volatility model, so they adapt slowly when a crisis starts;
  the second step is consistent with this being a main reason for their clustered exceptions. EWMA uses a fixed
  λ = 0.94; no GARCH model is fitted.
- ES is tested with the unconditional and conditional Du and Escanciano tests, whose critical
  values ignore the estimation error of the forecasts; the historical ES at 99 % is the average of
  only 5 losses.
- The historical and FHS VaR is the 6th worst of 500 losses. Even for a perfectly specified
  model, a new loss beats it with probability 6/501, so about 1.2 % exceptions are expected at
  99 % (5.2 % at 95 %), not 1 %. Kupiec tests the nominal 1 %, as fixed in advance; under this
  finite-sample view, about 60 exceptions would be expected for these two methods instead of 50.
- The extensions (section 9 of the method) were chosen after seeing the main results. They were
  fixed in writing before being run, but they remain a second look at the same data.
- With few exceptions at 99 % (68 to 119), the chi-squared approximation of the independence
  test is rough; a handful of back-to-back days moves its p-value a lot.
- One portfolio, one data source and fixed weights. The fund list was chosen in 2026, knowing these
  funds exist and cover 2008 (mild hindsight; no weight uses return data).
- The tests use the same losses and are not a family-wise test (no multiple-testing
  correction). A test that does not reject does not prove a model right.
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
ruff check . && ruff format --check . && mypy && pytest --cov=tailrisk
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
CHANGELOG.md    what each step added, with the commits that declared it before it was run
web/            static demo
```

## License

MIT.
