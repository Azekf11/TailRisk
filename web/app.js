// Fills the page from data/results.js (written by `python -m tailrisk.run`). Nothing is recomputed.
(function () {
  "use strict";
  const R = window.TAILRISK_RESULTS;
  const $ = (id) => document.getElementById(id);

  if (!R) {
    $("meta").textContent = "Results file not found: run python -m tailrisk.run first.";
    return;
  }

  function table(el, rows, columns) {
    const cols = columns || Object.keys(rows[0]);
    const head = "<thead><tr>" + cols.map((c) => `<th scope="col">${c}</th>`).join("") + "</tr></thead>";
    const body = rows
      .map((r) => "<tr>" + cols.map((c) => `<td>${r[c]}</td>`).join("") + "</tr>")
      .join("");
    el.innerHTML = head + "<tbody>" + body + "</tbody>";
  }

  const d = R.data;
  const s = R.settings;
  const w = Object.entries(d.weights)
    .map(([t, v]) => `${t} ${Math.round(v * 100)} %`)
    .join(", ");
  $("meta").textContent =
    `Data: ${d.tickers.join(", ")} · ${d.first_price} to ${d.last_price} · ` +
    `${d.returns.toLocaleString("en-US")} daily returns · Yahoo Finance adjusted closes`;
  $("portfolio").textContent =
    `Fixed weights, rebalanced daily: ${w}. ` +
    "One fund each for US equities, international equities, US Treasuries and gold.";

  $("current-intro").textContent =
    `VaR and ES for the day after ${d.last_price}, from the last ${s.window} daily returns, ` +
    "as a share of portfolio value.";
  table($("current"), R.current);

  const p = R.backtest_period;
  const n = R.backtest[0].Forecasts;
  $("backtest-intro").textContent =
    `Rolling window of ${s.window} days, ${n} one-day forecasts from ${p.first} to ${p.last}. ` +
    "LR = likelihood-ratio statistic. Loss / ES on exceptions is descriptive, not a test.";
  table($("backtest"), R.backtest);
  table(
    $("sensitivity"),
    R.sensitivity,
    Object.keys(R.sensitivity[0]).filter((c) => c !== "Loss / ES on exceptions")
  );
  $("mc-intro").textContent =
    `Relative gap between the simulated figures (${s.mc_simulations.toLocaleString("en-US")} ` +
    "draws per date) and the exact Student t formulas, over every forecast date.";
  table($("mccheck"), R.mc_check);

  // Cards: one per level, exceptions against expected for each method.
  const cards = $("cards");
  const levels = [...new Set(R.backtest.map((r) => r.Level))];
  levels.forEach((lvl) => {
    const rows = R.backtest.filter((r) => r.Level === lvl);
    const items = rows
      .map(
        (r) =>
          `<li><span>${r.Method}</span><strong>${r.Exceptions}</strong>` +
          `<small>${r.Rate} · Kupiec ${r["Kupiec LR"].replace(/^.*\(/, "(")}</small></li>`
      )
      .join("");
    cards.insertAdjacentHTML(
      "beforeend",
      `<article class="card"><h3>VaR ${lvl}: exceptions</h3>` +
        `<p class="expected">Expected about ${rows[0].Expected} of ${rows[0].Forecasts}</p>` +
        `<ul>${items}</ul></article>`
    );
  });
})();
