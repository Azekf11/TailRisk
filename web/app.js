// Fills the page from data/results.js (written by `python -m tailrisk.run`).
// Nothing is recomputed: the page only formats and lays out the generated numbers.
(function () {
  "use strict";
  const R = window.TAILRISK_RESULTS;
  const $ = (id) => document.getElementById(id);
  const esc = (v) =>
    String(v).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
  const pct = (x, d = 2) => `${(x * 100).toFixed(d)} %`;
  const pval = (p) => (p < 0.001 ? "p < 0.001" : `p = ${p.toFixed(3)}`);
  const lvl = (a) => `${Math.round(a * 100)} %`;
  const int = (n) => n.toLocaleString("en-US");

  if (!R) {
    $("headline").textContent = "Results file not found";
    $("headline-sub").textContent = "Run python -m tailrisk.run to generate web/data/results.js.";
    return;
  }
  if (R.synthetic || (R.data && R.data.data_changed_from_manifest)) {
    const banner = $("synthetic-banner");
    if (!R.synthetic) banner.textContent = "Warning: these results come from a price cache that differs from the committed manifest.";
    banner.hidden = false;
  }

  const d = R.data;
  const s = R.settings;
  const p = R.backtest_period;
  const rows = R.backtest_raw;
  const levels = [...new Set(rows.map((r) => r.level))].sort();

  // Hero chips
  const weights = Object.entries(d.weights).map(([t, w]) => `${t} ${Math.round(w * 100)} %`).join(" · ");
  const chips = [
    weights,
    `${d.first_price.slice(0, 4)}–${d.last_price.slice(0, 4)} daily data`,
    `${int(rows[0].forecasts)} out-of-sample days`,
    `${s.window}-day rolling window`,
  ];
  $("chips").innerHTML = chips.map((c) => `<li>${esc(c)}</li>`).join("");

  // Headline, from the test decisions written by the Python run
  const top = Math.max(...levels);
  const words = ["no", "one", "two", "three", "four", "five", "six"];
  const word = (n) => words[n] || String(n);
  const atTop = rows.filter((r) => r.level === top);
  const tooMany = atTop.filter((r) => r.exceptions > r.expected && r.reject_uc);
  if (tooMany.length === atTop.length) {
    $("headline").textContent = `At ${lvl(top)}, all ${word(atTop.length)} methods are breached too often`;
  } else {
    $("headline").textContent = `At ${lvl(top)}: ${word(tooMany.length)} of ${word(atTop.length)} methods are breached too often`;
  }
  $("headline-sub").textContent =
    `About ${atTop[0].expected.toFixed(0)} exceptions were expected over ${int(atTop[0].forecasts)} days ` +
    `(${p.first} to ${p.last}). Exceptions also cluster in crises: the independence test rejects ` +
    `${rows.filter((r) => r.reject_ind).length} of ${rows.length} cases.`;

  // Level cards with bars drawn from the generated counts
  $("levels").innerHTML = levels
    .map((a) => {
      const sub = rows.filter((r) => r.level === a);
      const scale = Math.max(...sub.map((r) => Math.max(r.exceptions, r.expected))) * 1.08;
      const bars = sub
        .map((r) => {
          const w = (r.exceptions / scale) * 100;
          const e = (r.expected / scale) * 100;
          const verdict = r.reject_uc ? "Rate rejected" : "Rate not rejected";
          return `
          <div class="bar-row">
            <div class="bar-label"><span class="dot m-${esc(r.method)}"></span>${esc(r.label)}</div>
            <div class="bar-track" role="img" aria-label="${esc(r.label)}: ${r.exceptions} exceptions, ${r.expected.toFixed(1)} expected">
              <div class="bar m-${esc(r.method)}" style="width:${w.toFixed(2)}%"></div>
              <div class="expected-tick" style="left:${e.toFixed(2)}%"></div>
            </div>
            <div class="bar-value"><strong>${r.exceptions}</strong><span>${pct(r.rate)}</span></div>
            <div class="bar-test ${r.reject_uc ? "rej" : "ok"}">${verdict} · ${pval(r.p_uc)}</div>
          </div>`;
        })
        .join("");
      return `
        <article class="level-card">
          <header>
            <h3>VaR ${lvl(a)}</h3>
            <p>Expected about ${sub[0].expected.toFixed(1)} exceptions (${pct(1 - a, 0)} of days)</p>
          </header>
          ${bars}
        </article>`;
    })
    .join("");

  // Second step: five methods, three tests each (written by the Python run)
  if (R.extension_raw) {
    const ext = R.extension_raw;
    const badge = (ok, label, p) =>
      `<span class="bar-test ${ok ? "ok" : "rej"}">${label} ${ok ? "not rejected" : "rejected"} · ${pval(p)}</span>`;
    $("ext-levels").innerHTML = [...new Set(ext.map((r) => r.level))]
      .sort()
      .map((a) => {
        const sub = ext.filter((r) => r.level === a);
        const scale = Math.max(...sub.map((r) => Math.max(r.exceptions, r.expected, r.rate_ci[1] * r.forecasts))) * 1.08;
        const rowsHtml = sub
          .map((r) => {
            const w = (r.exceptions / scale) * 100;
            const e = (r.expected / scale) * 100;
            return `
            <div class="bar-row">
              <div class="bar-label"><span class="dot m-${esc(r.method)}"></span>${esc(r.label)}</div>
              <div class="bar-track" role="img" aria-label="${esc(r.label)}: ${r.exceptions} exceptions, ${r.expected.toFixed(1)} expected">
                <div class="bar m-${esc(r.method)}" style="width:${w.toFixed(2)}%"></div>
                <div class="expected-tick" style="left:${e.toFixed(2)}%"></div>
              </div>
              <div class="bar-value"><strong>${r.exceptions}</strong><span>${pct(r.rate)} [${pct(r.rate_ci[0])}, ${pct(r.rate_ci[1])}]</span></div>
              <div class="badges">
                ${badge(!r.reject_uc, "Rate", r.p_uc)}
                ${badge(!r.reject_ind, "Independence", r.p_ind)}
                ${badge(!r.reject_es_u, "ES (U)", r.es_p_u)}
              </div>
            </div>`;
          })
          .join("");
        return `<article class="level-card"><header><h3>VaR ${lvl(a)}</h3>
          <p>Expected about ${sub[0].expected.toFixed(1)} exceptions; 95 % interval of the observed rate in brackets</p></header>${rowsHtml}</article>`;
      })
      .join("");
    const tl = R.traffic_light_raw;
    $("traffic-intro").textContent =
      `Exceptions of the 99 % VaR in each of the ${int(tl[0].days)} overlapping windows of 250 forecasts: ` +
      "green 0–4, yellow 5–9, red 10 or more. The windows overlap, so this is descriptive only; " +
      "it borrows the Basel zones, it is not a regulatory calculation.";
  }

  // Tables
  function table(el, data, columns) {
    const cols = columns || Object.keys(data[0]);
    el.innerHTML =
      "<thead><tr>" + cols.map((c) => `<th scope="col">${esc(c)}</th>`).join("") + "</tr></thead><tbody>" +
      data.map((r) => "<tr>" + cols.map((c) => `<td>${esc(r[c])}</td>`).join("") + "</tr>").join("") +
      "</tbody>";
  }
  $("backtest-intro").textContent =
    `${int(rows[0].forecasts)} one-day forecasts from ${p.first} to ${p.last}. LR is the likelihood-ratio ` +
    "statistic. Loss / ES on exceptions is descriptive only: it is not an ES test.";
  table($("backtest-table"), R.backtest);
  table($("sensitivity"), R.sensitivity, Object.keys(R.sensitivity[0]).filter((c) => c !== "Loss / ES on exceptions"));
  $("mc-intro").textContent =
    `Relative gap between the simulated figures (${int(s.mc_simulations)} draws per date) and the ` +
    "exact Student t formula over every forecast date: the size of the simulation noise.";
  table($("mccheck"), R.mc_check);
  if (R.traffic_light) table($("traffic"), R.traffic_light);
  if (R.extension) table($("extension-table"), R.extension);
  if (R.power) table($("power"), R.power);
  if (R.small_sample) table($("small-sample"), R.small_sample);

  // Current risk
  $("current-intro").textContent =
    `Loss not exceeded with probability α (VaR) and average loss beyond it (ES), for the day after ` +
    `${d.last_price}, from the last ${s.window} returns, as a share of portfolio value.`;
  $("risk-grid").innerHTML = R.current_raw
    .map(
      (r) => `
      <div class="risk-cell">
        <div class="risk-head"><span class="dot m-${esc(r.method)}"></span>${esc(r.label)} · ${lvl(r.level)}</div>
        <div class="risk-nums">
          <div><span>VaR</span><strong>${pct(r.var)}</strong></div>
          <div><span>ES</span><strong>${pct(r.es)}</strong></div>
        </div>
      </div>`
    )
    .join("");

  $("portfolio").textContent =
    `Fixed weights, rebalanced to target at every close: ${weights.replaceAll(" · ", ", ")}. ` +
    `One fund each for US equities, international equities, US Treasuries and gold, in USD. ` +
    `${int(d.returns)} daily returns from ${d.first_price} to ${d.last_price}.`;
  $("method-window").textContent =
    `The forecast for a day uses only the ${s.window} returns up to the evening before. ` +
    "An exception is a loss strictly above the VaR.";
  $("source").textContent = `Source: ${d.source}.`;
})();
