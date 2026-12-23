# Method (fixed before the first backtest)

This file records every analysis choice. It was written before the first backtest was run, and
the results are reported against it. Any later change is listed under "Changes after results" at
the end, with its reason.

## 1. Question

For a fixed multi-asset ETF portfolio, how do three standard ways of measuring one-day Value at
Risk (VaR) and Expected Shortfall (ES) compare, and do the realised losses exceed the VaR forecasts
as often as the confidence level says they should?

## 2. Data

| Item | Choice |
|---|---|
| Source | Yahoo Finance through the `yfinance` package, no account or key |
| Prices | Daily close adjusted for splits and distributions (`auto_adjust=True`) |
| Tickers | SPY (US large-cap equities), EFA (developed markets outside North America), IEF (US Treasuries, 7 to 10 years), GLD (gold) |
| Currency | USD (all four funds are US-listed) |
| Period | Prices from 2004-12-31 to 2026-11-30 inclusive (`yfinance` call with `end="2026-12-01"`, which is exclusive), so the first return is 2005-01-03 |
| Library | `yfinance` 1.8.0, pinned in `requirements.txt` |
| Frequency | Daily, trading days only |

Why these four: one fund each for US equities, international equities, government bonds and gold,
all large and liquid, all listed long enough to cover 2008. GLD (launched November 2004) sets the
start date. The weights below do not use any return data. The fund list itself was picked in 2026,
knowing that these funds still exist and cover 2008: that is a mild hindsight and survivorship
choice, accepted here because the project measures risk, it does not select assets.

Redistribution: Yahoo's terms do not allow republishing its prices, so the prices are not in the
repository. `python -m tailrisk.data download` must be run once, explicitly; it writes a local,
git-ignored cache and the repository keeps a manifest (dates, row counts, SHA-256 of the cache).
Analysis commands never download anything, and they stop if the cache does not match the manifest.
This proves which file the committed results came from; it does not make a later download
identical: Yahoo rescales the whole adjusted history after each new distribution, so a fresh
download fails the checksum and can move the returns slightly. A run on changed data must be
asked for explicitly (`--allow-changed-data`).

Cleaning rules:

1. Keep only dates where all four funds have a price (inner join). Missing prices are never filled.
2. Report how many dates were dropped by rule 1. If more than 5 are dropped, stop with an error.
3. Reject non-positive prices and duplicated dates.
4. Compute returns only after rule 1, so a dropped date gives a two-day return to every fund at
   once, never a mismatched one.
5. List, without removing them, daily fund returns larger than 15 % in absolute value and runs of
   three or more identical prices (possible stale data). They are reported in
   `results/data_checks.md`.

## 3. Returns, portfolio, losses

Simple daily returns per fund: r(i,t) = P(i,t) / P(i,t-1) - 1.

Portfolio weights, fixed for the whole period:

| SPY | EFA | IEF | GLD |
|---|---|---|---|
| 40 % | 20 % | 30 % | 10 % |

This is a stylised balanced portfolio (60 % equities, 30 % bonds, 10 % gold). The weights were
chosen as round, common allocation numbers, not from any data.

Rebalancing: the portfolio is rebalanced to the target weights at every close (a constant-mix
portfolio, no costs). Then the portfolio return is exactly R(t) = sum over i of w(i) * r(i,t).
This is the usual risk-measurement view: the risk of today's holdings over the next day.

Sign convention: the loss is L(t) = -R(t), as a fraction of portfolio value. VaR and ES are
reported as positive losses; a VaR of 0.02 means a 2 % loss of portfolio value.

## 4. Risk measures

Confidence levels alpha = 95 % and 99 %. Horizon: one trading day. Each measure is estimated from
the last W daily returns, with W = 500 (about two years) in the main analysis.

Definitions, for a loss distribution F: VaR(alpha) = smallest l with F(l) >= alpha, and
ES(alpha) = average loss in the worst (1 - alpha) share of outcomes.

**Historical.** Sort the n window losses, L(1) <= ... <= L(n), and let k = ceil(n * alpha).
VaR = L(k). ES uses the discrete definition of Acerbi and Tasche (2002):

ES = [ sum of L(j) for j > k + (k - n * alpha) * L(k) ] / (n * (1 - alpha)).

When n * alpha is an integer (n = 500 here), this is the plain average of the n * (1 - alpha)
largest losses: the 25 worst of 500 at 95 %, the 5 worst of 500 at 99 %.

**Parametric (normal).** Portfolio returns are assumed normal, R ~ N(m, s^2), with the window's
sample mean m and sample standard deviation s (divisor n - 1), so losses are N(-m, s^2). With
z = Phi^-1(alpha) and phi the standard normal density:

VaR = -m + s * z, ES = -m + s * phi(z) / (1 - alpha).

**Monte Carlo (Student t).** Fund returns are simulated from a multivariate Student t
distribution with nu = 5 degrees of freedom (fixed in advance, not fitted), location equal to the
window's mean vector and covariance equal to the window's sample covariance matrix Sigma (divisor
n - 1; scale matrix Psi = Sigma * (nu - 2) / nu). Sampler: C = Cholesky(Psi), Z ~ N(0, I),
V ~ chi-squared(nu) independent, X = mu + C Z * sqrt(nu / V). Each simulated fund return vector is
turned into a portfolio loss with the fixed weights. VaR and ES are then computed from the
simulated losses with the historical formulas above.

- Simulations: N = 50,000 per forecast date.
- Seed: 20261216. The generator of the forecast for the return in position i of the full return
  series is `numpy.random.default_rng([20261216, i])`, the same for every window length, so every
  forecast is reproducible on its own (numpy version pinned).
- The 95 % and 99 % figures of a date come from the same 50,000 draws.

A closed form exists here and serves as a check, not a replacement: with fixed weights, the
portfolio return under this model is a univariate t with 5 degrees of freedom, location w'mu and
scale s * sqrt((nu - 2) / nu). So, with q = t_nu^-1(alpha) and g the t density,

VaR_t = -m + s * sqrt((nu - 2) / nu) * q,
ES_t = -m + s * sqrt((nu - 2) / nu) * g(q) * (nu + q^2) / ((nu - 1) * (1 - alpha)).

The simulation is kept because it is the general tool (it would still work with options or other
non-linear positions, where no closed form exists) and because the brief of the project is to
compare simulation with the other two approaches. The results report, over all forecast dates,
the largest relative gap between the simulated and the closed-form figures, which measures the
Monte Carlo error.

Why t with nu = 5: it gives fatter tails than the normal with the same mean and covariance, so the
comparison shows what fat tails alone change. nu = 5 is a common illustrative value for daily
returns; it is an assumption, not an estimate, and the report says so. Expected consequence,
stated in advance: with the same mean and standard deviation, the t VaR is below the normal VaR
at 95 % (1.561 s against 1.645 s) and above it at 99 % (2.606 s against 2.326 s). Fat tails do
not make every figure more conservative.

## 5. Backtest

Rolling window, no future data:

- At the close of day t, the window is the W returns ending on day t (t included).
- The forecast is the VaR and ES for the loss of day t + 1 (close of t to close of t + 1).
- An exception occurs when L(t + 1) > VaR(t) (strictly greater).
- The first forecast date is the first day for which W = 500 returns exist. The secondary
  analysis (W = 250) starts on the same date, so both are evaluated on the same days.

For each method and level, report the number of forecasts T, the number of exceptions x, the
exception rate x / T and the expected number T * (1 - alpha).

**Kupiec (unconditional coverage).** With p = 1 - alpha and observed rate pi = x / T:

LR_uc = -2 ln[ (1 - p)^(T - x) * p^x ] + 2 ln[ (1 - pi)^(T - x) * pi^x ],

compared with a chi-squared distribution with 1 degree of freedom.

**Christoffersen (independence and conditional coverage).** Count the transitions n_ij between
consecutive days (i, j in {0 = no exception, 1 = exception}); pi_01 = n_01 / (n_00 + n_01),
pi_11 = n_11 / (n_10 + n_11), pi_1 = (n_01 + n_11) / (n_00 + n_01 + n_10 + n_11):

LR_ind = -2 ln[ (1 - pi_1)^(n_00 + n_10) * pi_1^(n_01 + n_11) ]
         + 2 ln[ (1 - pi_01)^n_00 * pi_01^n_01 * (1 - pi_11)^n_10 * pi_11^n_11 ],

chi-squared with 1 degree of freedom. The conditional coverage statistic is computed on the same
T - 1 transitions, so that it is exactly a likelihood ratio:

LR_cc = -2 ln[ (1 - p)^(n_00 + n_10) * p^(n_01 + n_11) ]
        + 2 ln[ (1 - pi_01)^n_00 * pi_01^n_01 * (1 - pi_11)^n_10 * pi_11^n_11 ],

chi-squared with 2 degrees of freedom.

Conventions for every statistic: 0 * ln 0 = 0, so terms with a zero count drop out (no exception,
only exceptions, or no exception on two consecutive days); a pi whose denominator is zero only
multiplies zero counts; tiny negative values from rounding are set to 0. With no exception at all,
LR_ind = 0.

Significance level: 5 %, fixed in advance. The six main tests of each kind (3 methods x 2 levels)
use the same losses and are correlated; they are reported without a multiple-testing correction
and are not a family-wise test.

**ES.** No formal ES backtest is run. As a description only, the report gives, for each method and
level, the average realised loss on exception days, the average ES forecast on those same days and
the average ratio loss / ES on those days. A ratio near 1 is consistent with the ES forecast; it
is not a test, and the ratios are not comparable across methods because each method has its own
exception days.

## 6. Secondary analysis (fixed in advance)

The same backtest with W = 250 (about one year, the minimum observation period of the Basel 2.5
market-risk rules), on the same forecast dates as the main analysis, table only, no figures.

## 7. Outputs

- The current risk: VaR and ES for the day after the last date, from the last W returns, for each
  method and level.
- The backtest table: T, x, rate, expected count, LR_uc, p, LR_ind, p, LR_cc, p, and the ES
  description (the loss / ES ratio in the Markdown tables; mean loss and mean ES are in the CSV).
- Data checks: dropped dates, large moves, possible stale prices.
- The Monte Carlo check against the closed form.
- Five figures: fund and portfolio growth; full-sample loss distribution against a full-sample
  normal fit (descriptive, in-sample, not a forecast); losses and
  99 % VaR forecasts over time with exceptions; cumulative exceptions against the expected count;
  exception rates by method and level.

## 8. What the project does not claim

- No forecast of returns, no trading strategy, no investment advice.
- A test that does not reject does not prove a model right; with about 5,000 forecasts at 99 %,
  roughly 50 exceptions are expected and the tests have limited power against small errors.
- No model of time-varying volatility (GARCH), no extreme value theory: these are left out on
  purpose to keep the comparison readable. Expected consequence, stated in advance: because all
  three methods react slowly to a change in volatility, exceptions should cluster in crises
  (2008, March 2020) and the independence test is likely to reject for all three.

## Review before results

Before any backtest was run, an independent review of this file led to: the same forecast dates
for both windows, an exact conditional-coverage statistic, the closed-form check of the
simulation, explicit 0 * ln 0 conventions, data checks, and the hindsight note on the fund list.

## Changes after results

No estimator, data rule, window, level, seed or test was changed after the first backtest. Two
edits to this file were made after the first results, on 2026-12-16, both wording only:

- The title said "fixed before any result was computed"; it now says "fixed before the first
  backtest", because the data were downloaded and checked before this file was final.
- Section 7 now says where the ES description appears (the loss / ES ratio in the Markdown
  tables, mean loss and mean ES in the CSV files); the numbers computed did not change.

An audit on 2026-12-16 added tests (ES with ties, full covariance of the simulation, agreement
between generated results and documents) and changed no result.

## 9. Extensions (declared on 2026-12-16, after the main results, before being computed)

The main analysis above is unchanged and stays the headline. The main results showed two gaps:
ES was only described, and every method had clustered exceptions. The extensions below test
those two points. They were written down and committed before any of them was run; they are
reported apart from the main analysis, as a second step, not as if they had been planned from
the start. Same data, same 5,012 forecast days, same levels (95 % and 99 %), 5 % significance.

Scope: EWMA and FHS go through every test of section 5 (Kupiec, Christoffersen) and the ES
description, with W = 500 only (the W = 250 sensitivity stays limited to the three main methods).
The ES test, the exact intervals, the traffic light and the per-year figure cover all five
methods. As in section 5, there is no multiple-testing correction; with 5 methods, 2 levels and
5 statistics, some p-values below 0.05 are expected by chance alone.

### 9.1 Two volatility-scaled methods

Both use an exponentially weighted (EWMA) variance of the portfolio return, with the fixed
RiskMetrics daily value lambda = 0.94 (not fitted):

sigma^2(i + 1) = lambda * sigma^2(i) + (1 - lambda) * R(i)^2,

where sigma^2(i) is the forecast for return day i, known at the close of day i - 1. The
recursion starts on the first return day of the data, with sigma^2 = sample variance (n - 1) of
the first 500 portfolio returns, then runs over every later day. That start value uses returns
up to the origin of the first forecast and no later, so no forecast sees its own target; its
weight in the first forecast is 0.94^500, about 4e-14.

- **EWMA normal (RiskMetrics).** Mean zero: VaR = sigma(t + 1) * z, ES = sigma(t + 1) * phi(z) /
  (1 - alpha).
- **Filtered historical simulation (FHS).** The last W = 500 returns of the window are divided by
  their own sigma (z(j) = R(j) / sigma(j)), multiplied by today's sigma(t + 1), and VaR and ES are
  read from these 500 rescaled returns with the historical formulas of section 4. No random draw.

### 9.2 A formal ES backtest (Du and Escanciano, 2017)

For each forecast, u(t) is the forecast probability of a return at or below the realised one
(the probability integral transform):

- historical and FHS: mid-rank u = (k + 0.5) / (W + 1), where k is the number of the W = 500
  window returns (rescaled for FHS) at or below the realised return. The plain share k / W would
  bias H upwards (under a correct model, E[H] = 3/501 instead of 0.005 at 99 %, about +1.2
  standard errors on U over 5,012 days); the mid-rank removes most of that bias;
- normal: Phi((R - m) / s); EWMA: Phi(R / sigma);
- Monte Carlo Student t: the exact t distribution the simulation draws from (section 4), since the
  simulated draws are not stored: u = t_5((R - m) / (s * sqrt(3/5))), with m and s the window's
  portfolio mean and standard deviation. The VaR exceptions of this method still use the
  simulated VaR, so the two are consistent only up to Monte Carlo error.

With p = 1 - alpha, the cumulative violation is H(t) = (p - u(t)) / p when u(t) <= p, else 0. If
the tail beyond the VaR is forecast correctly, H has mean p / 2 and variance p (1/3 - p/4), and:

- unconditional test: U = sqrt(T) (mean(H) - p/2) / sqrt(p (1/3 - p/4)), standard normal,
  two-sided p-value;
- conditional test: C = T * sum over j = 1..5 of rho_j^2, chi-squared with 5 degrees of freedom,
  where rho_j = gamma_j / gamma_0, gamma_j = (1 / (T - j)) * sum over t > j of
  (H(t) - p/2)(H(t - j) - p/2) and gamma_0 = (1 / T) * sum of (H(t) - p/2)^2.

Reading: U > 0 means the forecasts put too little probability or too little size in the tail
(risk understated); U < 0 means risk overstated.

Limits stated in advance: the asymptotic critical values ignore estimation error in the forecasts
(Du and Escanciano propose a correction that is not used here), and for the historical method u
is discrete. The test checks the whole tail beyond the VaR, which is what ES depends on; it is
not a test of the ES number alone.

### 9.3 Uncertainty and regulatory reading of the exception counts

- Exact 95 % Clopper-Pearson interval for every exception rate:
  [Beta^-1(0.025; x, T - x + 1), Beta^-1(0.975; x + 1, T - x)], with 0 or 1 at the edges. It
  assumes independent exceptions, which section 5 already rejects, so it is too narrow under
  the observed clustering.
- Basel traffic light, 99 % VaR only: on each day from the 250th forecast on, count the
  exceptions of the last 250 forecasts; green 0 to 4, yellow 5 to 9, red 10 or more. Report the
  share of days in each zone, for all five methods. The 250-day windows overlap, so these shares
  are strongly autocorrelated and descriptive only. This only borrows the zones; it is not a
  regulatory calculation (no 10-day horizon, no capital multiplier).
- Exceptions per calendar year at 99 %, one figure.

### 9.4 Expected results, stated before running

- EWMA and FHS react to a volatility jump within weeks: at 99 %, their independence test should
  not reject (p > 0.05), unlike the three static methods.
- EWMA normal keeps normal tails: it may still have too many 99 % exceptions. FHS keeps the
  empirical tail shape: at 99 % it should have the smallest gap |x / T - p| of the five methods.
- The unconditional ES test should reject the three static methods at 99 % with U > 0. This
  follows mostly from their exception rates (1.5 % to 2.4 % against 1 %), already known, so such
  a rejection says little new about the size of the losses beyond the VaR.

### 9.5 Review before running the extensions

An independent review of this section, before anything in it was computed, led to: an explicit
start of the EWMA recursion, the mid-rank PIT for the historical and FHS methods, the stated
divisors of the autocorrelations, the explicit Student t PIT, the sign reading of U, the
Clopper-Pearson formula and caveat, the scope paragraph and measurable predictions.

### 9.6 Outcome against the predictions (written after running, 2026-12-16)

Nothing in sections 9.1 to 9.5 was changed after the extensions were run.

- Independence at 99 % for EWMA and FHS: **wrong**. The test still rejects (EWMA p = 0.049, FHS
  p < 0.001). Six times a miss follows a miss (11 exceptions, the same days for both methods), on
  the first days of sudden shocks, before the EWMA volatility has risen. Not predicted: at 95 %
  the test does not reject them (p = 0.38 and 0.16).
- Smallest gap to the nominal 99 % rate for FHS: **right** (1.36 %, against 1.50 % for the next
  best method), although Kupiec still rejects (p = 0.016).
- ES test rejects the three static methods at 99 % with U > 0: **right**, and, as stated, mostly a
  consequence of their known exception rates.
- Not predicted: the unconditional ES test (U) does not reject FHS at either level and rejects
  EWMA normal at both; the conditional ES test (C) rejects all five methods at both levels.
- Noted by the final review: the historical and FHS VaR is the 6th worst of 500 losses, so even a
  correct model would give about 6/501 = 1.2 % exceptions at 99 % (26/501 = 5.2 % at 95 %). Kupiec
  keeps the nominal rate, as fixed in section 5; this is reported as a caveat, not a change.

## 10. Small-sample p-values and power (declared on 2026-12-17, before being computed)

The chi-squared and normal p-values of sections 5 and 9 are large-sample approximations. With
68 to 119 exceptions at 99 %, and only six back-to-back pairs for EWMA and FHS, they can be
rough. This section adds p-values that do not rely on those approximations, and the power of the
Kupiec test. It changes no forecast and no decision rule: the decisions reported so far stay
based on the asymptotic p-values fixed in sections 5 and 9; the new p-values are a robustness
check, reported next to them, and any disagreement is discussed, not hidden.

### 10.1 Small-sample p-values

For every method and level of section 9 (five methods, two levels, W = 500 only; the W = 250
sensitivity is excluded). Random numbers come from numpy.random.default_rng(seed) (PCG64).

- **Kupiec, exact.** Under the null, the number of exceptions is Binomial(T, p). The exact
  p-value is the probability, under that distribution, of an LR_uc at least as large as the
  observed one: the sum of the binomial probabilities of every count x' with
  LR_uc(x') >= LR_uc(x) - 1e-9 * max(1, LR_uc(x)). This LR-ordered p-value is two-sided by
  construction (it is not a doubled one-sided p-value). No simulation.
- **Independence, permutation.** Under independence with a constant rate, every ordering of the
  observed exceptions is equally likely. The observed exception series is shuffled 9,999 times
  (seed 20261217); the p-value is (1 + number of shuffles with LR_ind >= observed) / 10,000.
  This conditions on the observed number of exceptions, so it tests timing only. Its null is
  exchangeability (independent days with a fixed number of exceptions), which is stricter than
  Christoffersen's first-order Markov null: a rate that drifts over time can also be rejected.
  Given x, LR_ind takes few distinct values, so ties are common; ties count as "at least as
  large" (with the same tolerance as above) in every test of this section, which makes these
  p-values slightly conservative.
- **Conditional coverage, Monte Carlo.** 9,999 series of T independent Bernoulli(p) days, an
  exception being 1{V < p} with V uniform (seed 20261218); p-value (1 + number with LR_cc >=
  observed) / 10,000.
- **ES tests U and C, Monte Carlo.** 9,999 series of T independent PIT values; U is compared
  two-sided (|U| >= |U observed|), C one-sided. For the normal, Student t and EWMA methods the
  null PIT is uniform on (0, 1) (seed 20261219). For the historical and FHS methods it is the
  discrete mid-rank u = (k + 0.5) / 501 with k uniform on {0, ..., 500} (seed 20261220), which is
  the exact distribution of their PIT for a correctly specified, exchangeable model.

What is reused: at a given level, the conditional-coverage null series and each of the two ES
null sets are shared by every method; the same seeds are used at both levels. The shuffles depend
on each observed series and are drawn per method and level from seed 20261217. With 9,999 draws,
the smallest p-value that can be reported is 1 / 10,000 = 0.0001; each Monte Carlo p-value is
reported in the CSV file with the 95 % Clopper-Pearson interval of its count. Like the asymptotic
ones, these p-values ignore the estimation error of the forecasts: they are not exact in that
sense.

### 10.2 Power of the Kupiec test

For a 99 % VaR, the probability that Kupiec rejects when the true exception rate is q:
power(q) = sum over the rejection region of Binomial(x; T, q), with the rule of section 5
(reject iff LR_uc(x) > 3.8415, the 95 % quantile of chi-squared with 1 df). The same quantity
with the exact rule (exact p-value <= 0.05) is reported next to it. q = k / 1000 for k = 10 to
25; at q = 1.0 % the number is the size of the test, not its power. The region also contains
low counts (for T = 250, x = 0 rejects); the share of the power that comes from counts above
T * 0.01 is reported. T = 5,012 (this backtest) and T = 250 (one year, the Basel window). One
figure.

### 10.3 Expected results, stated before running

- Kupiec: the exact p-value should be within a factor of two of the asymptotic one for all ten
  method-level pairs.
- Permutation and Monte Carlo p-values: the asymptotic p-value should lie inside the 95 %
  Clopper-Pearson interval of k / N (when k = 0, the asymptotic p-value should be below 3.7e-4).
- No decision should change: for none of the five tests (Kupiec, LR_ind, LR_cc, U, C) and none
  of the ten method-level pairs should the small-sample p-value fall on the other side of 0.05
  from the asymptotic one.
- No prediction: the EWMA independence result at 99 % (asymptotic p = 0.049) is the one closest
  to 0.05.
- With T = 250, Kupiec should have low power: below 50 % against a true rate of 2 %. With
  T = 5,012 it should be above 99 % against 2 %.

### 10.4 Review before running

An independent review of this section, before anything in it was computed, led to: the explicit
power rule (3.8415) with the exact rule next to it, testable predictions, the exact discrete null
for the historical and FHS PIT, the exchangeability note and tie rule for the permutation test,
the random-number and reuse details, the tolerance of the exact Kupiec p-value, and the
exclusion of W = 250.

### 10.5 Outcome against the predictions (written after running, 2026-12-23)

Nothing in sections 10.1 to 10.4 was changed after the run. One caveat on timing: section 10
was first committed on 2026-12-17 (commit 86477a9, before anything was computed); the tightened
version of 10.1 to 10.4 was written before the run on 2026-12-23 but committed in the same second
as the code (44f3cec, 7cc6fa6), so Git does not prove that it predates the run. The original
prediction of 86477a9 is therefore checked too:

- Original prediction (86477a9): small-sample and asymptotic p-values within a factor of about
  two wherever the asymptotic p-value is below 0.001: **wrong**. For the conditional ES test at
  99 %, the factor is about 3,200 for FHS and 2.9 million for EWMA.
- Kupiec exact within a factor of two of the asymptotic p-value: **right** for all ten pairs
  (ratio 0.93 to 1.38).
- Asymptotic p-value inside the 95 % interval of the simulated one: **wrong** in 7 of 40 cases.
  Independence (EWMA and FHS at 95 %, EWMA at 99 %) and conditional coverage (FHS at 95 %): the
  asymptotic p-value is somewhat smaller than the permutation or Monte Carlo one. The
  conditional ES test C (EWMA at 99 %, FHS at both levels): the chi-squared p-value is far too
  small, by about 3,200 times (FHS, 99 %) to 2.9 million times (EWMA, 99 %); for FHS at 95 %,
  with a single simulated exceedance, only "at least 3 times" is supported. H is mostly zeros
  and its sample autocorrelations have heavy tails.
- No decision changes: **wrong** in 1 of 50 cases. EWMA independence at 99 % has p = 0.049
  (asymptotic) but p = 0.114 by permutation. Under the rule declared in section 10 it stays
  rejected (decisions use the asymptotic p-values), but this rejection is not robust; the
  permutation null is also stricter (exchangeability). Every other decision, including every
  rejection of the three static methods, stays.
- Power: **right**. Against a true rate of 2 %, Kupiec rejects with probability 24.3 % over 250
  days and 99.99 % over 5,012 days. Not predicted: over 250 days the asymptotic rule rejects a
  correct 99 % VaR 9.5 % of the time (above the nominal 5 %), mostly because zero exceptions in
  250 days already rejects (85 % of that 9.5 % comes from x = 0); the exact rule keeps the size
  at 1.4 %. The exact rule rejects when the exact p-value is <= 0.05, as declared; the other
  decisions use p < 0.05. The difference matters only for a p-value of exactly 0.05.
