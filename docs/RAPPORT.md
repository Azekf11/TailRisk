# TailRisk — rapport de fin de projet

## Objectif

Mesurer la Value at Risk (VaR) et l'Expected Shortfall (ES) à un jour d'un portefeuille fixe de
quatre ETF, avec trois méthodes (historique, paramétrique normale, Monte Carlo Student t), puis
vérifier hors échantillon si les pertes dépassent la VaR aussi souvent que le niveau de confiance
l'annonce. Toutes les règles d'analyse ont été écrites dans [METHOD.md](METHOD.md) avant le
premier backtest, puis relues.

## Données et portefeuille

- Cours de clôture ajustés (splits et distributions) de Yahoo Finance via `yfinance`, en USD,
  du 31/12/2004 au 30/11/2026, téléchargés le 16/12/2026.
- SPY (actions américaines) 40 %, EFA (actions des pays développés hors Amérique du Nord) 20 %,
  IEF (obligations du Trésor américain à 7-10 ans) 30 %, GLD (or) 10 %, rééquilibrés à chaque clôture.
- Aucune date retirée faute de prix ; les contrôles (variations de plus de 15 %, prix
  identiques trois jours de suite) sont listés dans
  [results/data_checks.md](../results/data_checks.md) et conservés.

## Méthode, en résumé

- Perte L = −R, en part de la valeur du portefeuille ; VaR et ES sont des pertes positives.
- Fenêtre glissante de 500 rendements journaliers ; la prévision faite à la clôture du jour t
  porte sur la perte du jour t + 1, sans aucune donnée postérieure à t.
- Historique : quantile empirique et ES d'Acerbi–Tasche. Normale : moyenne et écart-type de la
  fenêtre. Monte Carlo : Student t multivariée à 5 degrés de liberté (fixés, non estimés),
  50 000 tirages par date, graine 20261216, vérifiée par la formule exacte.
- Tests : Kupiec (taux d'exceptions), Christoffersen (indépendance et couverture
  conditionnelle), seuil de 5 % fixé à l'avance.

## Résultats

Tous les tableaux ci-dessous sont écrits par `python -m tailrisk.run` ; ils sont générés en
anglais.

### Risque à un jour au 30/11/2026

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

### Sensibilité (fenêtre de 250 jours, mêmes jours de prévision)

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

### Contrôle du Monte Carlo

<!-- mccheck:start -->
Relative gap |Monte Carlo / closed-form Student t - 1|, over every forecast date (50,000 draws each).

| Level | Measure | Mean relative gap | Largest relative gap |
|---|---|---|---|
| 95 % | VaR | 0.62 % | 3.11 % |
| 95 % | ES | 0.76 % | 3.58 % |
| 99 % | VaR | 0.99 % | 5.01 % |
| 99 % | ES | 1.40 % | 7.52 % |
<!-- mccheck:end -->

## Interprétation

1. **À 99 %, les trois méthodes sous-estiment le risque** : le nombre d'exceptions dépasse
   nettement le nombre attendu et le test de Kupiec rejette les trois. La loi normale fait le
   moins bien, la méthode historique s'approche le plus du taux attendu.
2. **À 95 %, l'écart est plus faible** : les trois taux sont légèrement au-dessus de 5 % ;
   Kupiec rejette l'historique et le Monte Carlo, pas la normale. Ce n'est pas un signe que la
   normale est « meilleure » : à variance égale, une Student t à 5 degrés de liberté place son
   quantile à 95 % plus bas que la normale, ce qui était écrit dans la méthode avant le calcul.
   Le test de couverture conditionnelle rejette les six cas.
3. **Les exceptions arrivent en grappes** (surtout 2008 et mars 2020, aussi 2011, 2022 et
   2025) : le test d'indépendance rejette
   pour toutes les méthodes, comme annoncé à l'avance. Aucune des trois méthodes ne suit la
   volatilité au jour le jour ; après une période calme, la VaR est trop basse quand la crise
   commence.
4. **Les jours d'exception, la perte dépasse en moyenne l'ES prévue** (ratio moyen
   de 1,07 à 1,34). C'est une description, pas un test de l'ES.
5. **Avec une fenêtre de 250 jours**, sur les mêmes jours de prévision, les conclusions sont
   inchangées.
6. **Le Monte Carlo** s'écarte de la formule exacte de 0,6 % à 1,4 % en moyenne (écart relatif),
   au plus 7,5 % pour l'ES à 99 % : c'est le bruit de simulation (environ 500 tirages dans la
   queue à 99 %).

## Deuxième étape : volatilité et test de l'ES

Les résultats principaux laissaient deux questions ouvertes : l'ES n'était que décrite, et les
exceptions arrivaient en grappes. Deux méthodes qui suivent la volatilité (EWMA normale, le
modèle RiskMetrics avec λ = 0,94, et la simulation historique filtrée, FHS) et un test formel de
l'ES (Du et Escanciano, 2017) ont donc été ajoutés. Ils ont été écrits et consignés dans le dépôt
Git (section 9 de [METHOD.md](METHOD.md)) après les résultats principaux mais avant d'être calculés,
avec des prévisions, et sont présentés à part. Les tableaux générés sont en anglais.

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

<!-- currentext:start -->
Volatility-scaled methods, day after 2026-11-30.

| Method | Level | VaR | ES |
|---|---|---|---|
| EWMA normal (RiskMetrics) | 95 % | 1.72 % | 2.16 % |
| Filtered historical (FHS) | 95 % | 1.76 % | 2.77 % |
| EWMA normal (RiskMetrics) | 99 % | 2.43 % | 2.79 % |
| Filtered historical (FHS) | 99 % | 3.31 % | 4.47 % |
<!-- currentext:end -->

Interprétation :

1. **La FHS est la plus proche de la couverture promise** : 68 exceptions à 99 % pour environ
   50 attendues (Kupiec rejette encore, p = 0,016) et 263 pour environ 251 à 95 % (non rejeté).
   Le test inconditionnel de l'ES ne la rejette à aucun niveau ; le test conditionnel, qui
   regarde si les jours de queue se suivent, la rejette encore, comme les quatre autres méthodes.
2. **L'EWMA normale suit la volatilité mais garde des queues normales** : 111 exceptions à 99 %,
   contre 68 pour la FHS avec la même volatilité, et le test inconditionnel de l'ES la rejette. La
   forme des queues explique donc une partie des échecs de la loi normale, pas seulement la
   volatilité qui change.
3. **Les grappes diminuent sans disparaître.** À 95 %, le test d'indépendance ne rejette plus
   l'EWMA ni la FHS. À 99 %, il rejette encore (p = 0,049 et p < 0,001) : six fois, une
   exception suit une exception (11 exceptions, les mêmes jours pour les deux méthodes), au
   début de chocs brutaux (juin 2013, août 2015, février 2018, février 2020, avril 2025), avant
   que la volatilité estimée n'ait augmenté. La prévision écrite avant le calcul sur ce point
   était fausse.
4. **Feux tricolores de Bâle à 99 %** : sur toutes les fenêtres de 250 prévisions, la FHS n'est
   jamais en zone rouge (8 exceptions au plus), les méthodes statiques le sont 8,9 % à 24,9 % du
   temps.

## Troisième étape : fiabilité des p-values

Les p-values précédentes reposent sur des approximations valables pour de grands échantillons.
Une troisième étape, déclarée dans la section 10 de [METHOD.md](METHOD.md) avant d'être
calculée, les recalcule sans ces approximations (loi binomiale exacte pour Kupiec, 9 999
permutations des jours d'exception pour l'indépendance, 9 999 séries simulées pour les autres
tests) et calcule la puissance du test de Kupiec.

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

Interprétation :

1. **Une seule décision sur 50 n'est pas robuste** : l'indépendance de l'EWMA à 99 % a p = 0,049
   avec le χ² mais p = 0,114 par permutation. Elle reste rejetée selon la règle déclarée (qui
   utilise les p-values asymptotiques), mais ce rejet n'est pas robuste. Tous les rejets des trois
   méthodes statiques tiennent.
2. **L'approximation du χ² du test conditionnel de l'ES est anticonservatrice** : ses p-values
   sont environ 3 200 fois (FHS, 99 %) à 2,9 millions de fois (EWMA, 99 %) trop petites, même si
   les p-values simulées restent sous 0,05.
3. **Deux prévisions écrites avant le calcul étaient fausses** : la p-value asymptotique sort de
   l'intervalle simulé dans 7 comparaisons sur 40, et la prévision initiale du 17 décembre
   (accord à un facteur deux près) échoue pour le test conditionnel de l'ES.
4. **Puissance** : sur un an (250 jours), Kupiec ne détecte une VaR à 99 % réellement dépassée
   2 % du temps que dans 24 % des cas ; sur les 5 012 jours du backtest, dans 99,99 % des cas. Sur 250 jours,
   la règle du χ² rejette aussi un modèle correct 9,5 % du temps au lieu de 5 %, surtout parce
   qu'une année sans aucune exception compte déjà comme un rejet.

## Limites

- Pas de modèle de volatilité variable (GARCH) ni de théorie des valeurs extrêmes : exclus
  volontairement pour garder une comparaison lisible, mais leur absence est la cause probable
  des exceptions groupées.
- Les tests de l'ES (Du et Escanciano) ignorent l'erreur d'estimation des prévisions ; l'ES
  historique à 99 % repose sur 5 pertes seulement.
- La VaR historique et la VaR FHS sont la 6e pire perte sur 500 : même un modèle parfait aurait
  environ 6/501 = 1,2 % d'exceptions à 99 % (5,2 % à 95 %), pas 1 %. Kupiec garde le taux
  nominal fixé à l'avance ; il faudrait plutôt attendre environ 60 exceptions que 50 pour ces
  deux méthodes.
- La deuxième étape a été choisie après avoir vu les résultats principaux : elle a été écrite
  avant d'être calculée, mais reste un second regard sur les mêmes données.
- Un seul portefeuille, une seule source, des poids fixes ; la liste des fonds a été choisie en
  2026 en sachant qu'ils couvrent 2008 (léger biais rétrospectif, sans effet sur les poids).
- Les six tests de chaque type portent sur les mêmes pertes et ne forment pas un test global ;
  un test qui ne rejette pas ne prouve pas que le modèle est juste.
- Les degrés de liberté de la Student t sont une hypothèse.
- Les prix Yahoo ne sont pas redistribués ; un nouveau téléchargement peut légèrement différer.

## Conclusion

Sur ce portefeuille et cette période, aucune des trois méthodes, toutes sans modèle de
volatilité, ne donne une
couverture correcte à 99 %, et toutes produisent des exceptions groupées. La méthode historique
est la moins éloignée du taux attendu, la loi normale la plus éloignée. Le résultat est cohérent
avec des pertes à queues épaisses et une volatilité qui change dans le temps. La deuxième étape le
va dans ce sens : la simulation historique filtrée, qui combine la forme empirique des queues et
la volatilité du moment, est la seule méthode que le test inconditionnel de l'ES ne rejette pas et
qui ne passe jamais en zone rouge, mais elle rate encore les premiers jours des chocs brutaux. Une suite possible serait
un modèle GARCH estimé, évalué avec exactement les mêmes règles.
