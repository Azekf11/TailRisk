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

## Limites

- Pas de modèle de volatilité variable (GARCH) ni de théorie des valeurs extrêmes : exclus
  volontairement pour garder une comparaison lisible, mais leur absence est la cause probable
  des exceptions groupées.
- L'ES n'est pas validée par un test formel ; l'ES historique à 99 % repose sur 5 pertes
  seulement.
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
avec des pertes à queues épaisses et une volatilité qui change dans le temps ; la suite naturelle
serait une VaR qui suit la volatilité (EWMA ou GARCH) et un test formel de l'ES, évalués avec les
mêmes règles.
