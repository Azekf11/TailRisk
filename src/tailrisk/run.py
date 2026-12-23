"""Single entry point: `python -m tailrisk.run` regenerates every table and figure.

It reads the local price cache checked against data/manifest.json and never downloads.
`--demo` runs the same pipeline on small SYNTHETIC prices into results-demo/ (git-ignored).
"""

from __future__ import annotations

import argparse
import json
import re
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats

from tailrisk import config, data, plots
from tailrisk.backtest import (
    Settings,
    current_forecast,
    evaluate,
    exceptions_by_year,
    level_tag,
    portfolio_losses,
    power_table,
    rolling_forecasts,
    small_sample_table,
    traffic_light,
)
from tailrisk.synthetic import synthetic_prices


def pct(x: float, digits: int = 2) -> str:
    return f"{x * 100:.{digits}f} %"


def pval(p: float) -> str:
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}"


def md_table(frame: pd.DataFrame) -> str:
    """A plain Markdown table (no extra dependency)."""
    cols = [str(c) for c in frame.columns]
    lines = ["| " + " | ".join(cols) + " |", "|" + "|".join("---" for _ in cols) + "|"]
    for row in frame.itertuples(index=False):
        lines.append("| " + " | ".join(str(v) for v in row) + " |")
    return "\n".join(lines)


def current_table(
    cur: dict[str, float], levels: tuple[float, ...], methods: tuple[str, ...] = config.METHODS
) -> pd.DataFrame:
    rows = []
    for alpha in levels:
        tag = level_tag(alpha)
        for method in methods:
            rows.append(
                {
                    "Method": config.METHOD_LABELS[method],
                    "Level": f"{tag} %",
                    "VaR": pct(cur[f"{method}_var_{tag}"]),
                    "ES": pct(cur[f"{method}_es_{tag}"]),
                }
            )
    return pd.DataFrame(rows)


def backtest_table(table: pd.DataFrame) -> pd.DataFrame:
    def lr(stat: float, p: float) -> str:
        return f"{stat:.2f} ({pval(p)})"

    out = pd.DataFrame(
        {
            "Method": table["method"].map(config.METHOD_LABELS),
            "Level": table["level"].map(lambda a: f"{level_tag(a)} %"),
            "Forecasts": table["forecasts"].map(lambda n: f"{n:,}"),
            "Exceptions": table["exceptions"],
            "Expected": table["expected"].map(lambda e: f"{e:.1f}"),
            "Rate": table["rate"].map(lambda r: pct(r)),
            "Kupiec LR": [lr(s, p) for s, p in zip(table["lr_uc"], table["p_uc"], strict=True)],
            "Independence LR": [
                lr(s, p) for s, p in zip(table["lr_ind"], table["p_ind"], strict=True)
            ],
            "Cond. coverage LR": [
                lr(s, p) for s, p in zip(table["lr_cc"], table["p_cc"], strict=True)
            ],
            "Loss / ES on exceptions": table["mean_loss_to_es"].map(
                lambda v: "n/a" if np.isnan(v) else f"{v:.2f}"
            ),
        }
    )
    return out


def extension_table(table: pd.DataFrame) -> pd.DataFrame:
    """Coverage with exact intervals and the Du-Escanciano ES tests (METHOD.md section 9)."""

    def stat(v: float, p: float) -> str:
        return f"{v:.2f} ({pval(p)})"

    return pd.DataFrame(
        {
            "Method": table["method"].map(config.METHOD_LABELS),
            "Level": table["level"].map(lambda a: f"{level_tag(a)} %"),
            "Exceptions (expected)": [
                f"{x} ({e:.1f})"
                for x, e in zip(table["exceptions"], table["expected"], strict=True)
            ],
            "Rate [95 % CI]": [
                f"{pct(r)} [{pct(lo)}, {pct(hi)}]"
                for r, lo, hi in zip(
                    table["rate"], table["rate_ci_low"], table["rate_ci_high"], strict=True
                )
            ],
            "Kupiec": table["p_uc"].map(pval),
            "Independence": table["p_ind"].map(pval),
            "ES test U": [stat(u, p) for u, p in zip(table["es_u"], table["es_p_u"], strict=True)],
            "ES test C (5 lags)": [
                stat(c, p) for c, p in zip(table["es_c"], table["es_p_c"], strict=True)
            ],
        }
    )


def traffic_table(table: pd.DataFrame) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Method": table["method"].map(config.METHOD_LABELS),
            "Green (0-4)": table["green"].map(lambda v: pct(v, 1)),
            "Yellow (5-9)": table["yellow"].map(lambda v: pct(v, 1)),
            "Red (10+)": table["red"].map(lambda v: pct(v, 1)),
            "Most exceptions in 250 days": table["max_exceptions"],
        }
    )


def small_sample_md(table: pd.DataFrame) -> pd.DataFrame:
    def short(p: float) -> str:
        return f"{p:.1e}" if p < 0.001 else f"{p:.3f}"

    def two(a: float, b: float) -> str:
        return f"{short(a)} / {short(b)}"

    return pd.DataFrame(
        {
            "Method": table["method"].map(config.METHOD_LABELS),
            "Level": table["level"].map(lambda a: f"{level_tag(a)} %"),
            "Kupiec": [
                two(a, b)
                for a, b in zip(table["p_uc_asymptotic"], table["p_uc_exact"], strict=True)
            ],
            "Independence": [
                two(a, b)
                for a, b in zip(table["p_ind_asymptotic"], table["p_ind_permutation"], strict=True)
            ],
            "Cond. coverage": [
                two(a, b)
                for a, b in zip(table["p_cc_asymptotic"], table["p_cc_monte_carlo"], strict=True)
            ],
            "ES test U": [
                two(a, b)
                for a, b in zip(
                    table["p_es_u_asymptotic"], table["p_es_u_monte_carlo"], strict=True
                )
            ],
            "ES test C": [
                two(a, b)
                for a, b in zip(
                    table["p_es_c_asymptotic"], table["p_es_c_monte_carlo"], strict=True
                )
            ],
        }
    )


def power_md(table: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame({"True rate": table["true_rate"].map(lambda q: pct(q, 1))})
    for col in table.columns:
        if col.startswith("power_T"):
            t = int(col.removeprefix("power_T"))
            out[f"Power, T = {t:,}"] = table[col].map(lambda v: pct(v, 1))
            out[f"Exact rule, T = {t:,}"] = table[f"power_exact_T{t}"].map(lambda v: pct(v, 1))
    return out


def raw_backtest(table: pd.DataFrame) -> list[dict[str, Any]]:
    """Unformatted backtest numbers for the web page, with the 5 % test decisions."""
    rows = []
    for r in table.to_dict("records"):
        rows.append(
            {
                "method": r["method"],
                "label": config.METHOD_LABELS[str(r["method"])],
                "level": float(r["level"]),
                "forecasts": int(r["forecasts"]),
                "exceptions": int(r["exceptions"]),
                "expected": float(r["expected"]),
                "rate": float(r["rate"]),
                "p_uc": float(r["p_uc"]),
                "p_ind": float(r["p_ind"]),
                "p_cc": float(r["p_cc"]),
                "reject_uc": bool(r["p_uc"] < config.SIGNIFICANCE),
                "reject_ind": bool(r["p_ind"] < config.SIGNIFICANCE),
                "reject_cc": bool(r["p_cc"] < config.SIGNIFICANCE),
                "mean_loss_to_es": None
                if np.isnan(r["mean_loss_to_es"])
                else float(r["mean_loss_to_es"]),
                "rate_ci": [float(r["rate_ci_low"]), float(r["rate_ci_high"])],
                "es_u": float(r["es_u"]),
                "es_p_u": float(r["es_p_u"]),
                "es_c": float(r["es_c"]),
                "es_p_c": float(r["es_p_c"]),
                "reject_es_u": bool(r["es_p_u"] < config.SIGNIFICANCE),
                "reject_es_c": bool(r["es_p_c"] < config.SIGNIFICANCE),
            }
        )
    return rows


def mc_check(forecasts: pd.DataFrame, levels: tuple[float, ...]) -> pd.DataFrame:
    rows = []
    for alpha in levels:
        tag = level_tag(alpha)
        for measure in ("var", "es"):
            gap = forecasts[f"mc_t_{measure}_{tag}"] / forecasts[f"t_exact_{measure}_{tag}"] - 1
            rows.append(
                {
                    "Level": f"{tag} %",
                    "Measure": "VaR" if measure == "var" else "ES",
                    "Mean relative gap": pct(float(gap.abs().mean())),
                    "Largest relative gap": pct(float(gap.abs().max())),
                }
            )
    return pd.DataFrame(rows)


def replace_block(path: Path, name: str, content: str) -> bool:
    """Replace the text between <!-- name:start --> and <!-- name:end --> in a file."""
    if not path.exists():
        return False
    text = path.read_text(encoding="utf-8")
    pattern = re.compile(rf"(<!-- {name}:start -->\r?\n).*?(<!-- {name}:end -->)", re.DOTALL)
    if not pattern.search(text):
        return False
    new = pattern.sub(lambda m: m.group(1) + content + "\n" + m.group(2), text)
    path.write_text(new, encoding="utf-8")
    return True


def run(demo: bool = False, allow_changed: bool = False) -> dict[str, Any]:
    t0 = time.perf_counter()
    if demo:
        raw = synthetic_prices(n_days=1500)
        weights = pd.Series(list(config.WEIGHTS.values()), index=raw.columns)
        out_dir = config.DEMO_RESULTS_DIR
        note = "SYNTHETIC DATA (demo run), not market prices. TailRisk."
        dropped: list[str] = []
        prices = raw
        changed = False
    else:
        cleaned = data.clean_prices(data.load_prices(allow_changed=allow_changed))
        manifest = json.loads(config.MANIFEST_FILE.read_text(encoding="utf-8"))
        changed = data.sha256_of(config.PRICES_FILE) != manifest.get("sha256")
        prices, dropped = cleaned.prices, cleaned.dropped_dates
        weights = pd.Series(config.WEIGHTS).reindex(prices.columns)
        out_dir = config.RESULTS_DIR
        note = (
            f"Source: Yahoo Finance adjusted closes, {config.START_DATE} to {config.END_DATE}. "
            "Fixed weights SPY 40 %, EFA 20 %, IEF 30 %, GLD 10 %. TailRisk."
        )
    fig_dir = out_dir / "figures"
    fig_dir.mkdir(parents=True, exist_ok=True)
    returns = data.simple_returns(prices)
    losses = portfolio_losses(returns, weights)

    main = Settings(window=config.WINDOW)
    sens = Settings(window=config.SENSITIVITY_WINDOW)
    print(f"Backtest W={main.window}: {len(returns) - main.window} forecasts ...", flush=True)
    fc_main = rolling_forecasts(returns, weights, main, first_target=main.window)
    print(f"Backtest W={sens.window} on the same days ...", flush=True)
    fc_sens = rolling_forecasts(returns, weights, sens, first_target=main.window)
    cur = current_forecast(returns, weights, main)

    eval_main = evaluate(fc_main, config.METHODS, config.LEVELS)
    eval_sens = evaluate(fc_sens, config.METHODS, config.LEVELS)
    eval_main.to_csv(out_dir / "backtest_w500.csv", index=False, float_format="%.6g")
    eval_sens.to_csv(out_dir / "backtest_w250.csv", index=False, float_format="%.6g")
    cur_tab = current_table(cur, config.LEVELS)
    cur_tab.to_csv(out_dir / "current_risk.csv", index=False)
    mc_tab = mc_check(fc_main, config.LEVELS)
    mc_tab.to_csv(out_dir / "mc_check.csv", index=False)
    # Extensions (docs/METHOD.md section 9): five methods, same forecast days, W = 500 only.
    eval_ext = evaluate(fc_main, config.ALL_METHODS, config.LEVELS)
    eval_ext.to_csv(out_dir / "extensions_w500.csv", index=False, float_format="%.6g")
    tl = traffic_light(fc_main, config.ALL_METHODS)
    tl.to_csv(out_dir / "traffic_light_99.csv", index=False, float_format="%.6g")
    years = exceptions_by_year(fc_main, config.ALL_METHODS, 0.99)
    years.to_csv(out_dir / "exceptions_by_year_99.csv")
    cur_ext = current_table(cur, config.LEVELS, config.EXT_METHODS)
    # Small-sample p-values and power (docs/METHOD.md section 10).
    print("Small-sample p-values ...", flush=True)
    small = small_sample_table(fc_main, eval_ext, config.ALL_METHODS, config.LEVELS)
    small.to_csv(out_dir / "small_sample_pvalues.csv", index=False, float_format="%.6g")
    power = power_table()
    power.to_csv(out_dir / "kupiec_power_99.csv", index=False, float_format="%.6g")
    if not demo:
        config.CACHE_DIR.mkdir(parents=True, exist_ok=True)
        fc_main.to_csv(config.CACHE_DIR / "forecasts_w500.csv", float_format="%.8g")

    first, last = fc_main.index[0], fc_main.index[-1]
    period = f"{first:%Y-%m-%d} to {last:%Y-%m-%d}"
    moves = data.large_moves(returns)
    stale = data.stale_runs(prices)
    checks = "\n\n".join(
        [
            f"Prices: {len(prices):,} dates, {prices.index[0]:%Y-%m-%d} to "
            f"{prices.index[-1]:%Y-%m-%d}; returns: {len(returns):,}.",
            "Daily portfolio losses, full sample: excess kurtosis "
            f"{float(stats.kurtosis(losses.to_numpy())):.1f} (figure 2).",
            f"Dates dropped for a missing price: {', '.join(dropped) if dropped else 'none'}.",
            "Fund returns larger than 15 % in absolute value (kept):\n\n"
            + (md_table(moves.round(4)) if len(moves) else "none"),
            "Runs of three or more identical prices (kept):\n\n"
            + (md_table(stale) if len(stale) else "none"),
        ]
    )
    (out_dir / "data_checks.md").write_text(
        "# Data checks\n\nGenerated by `python -m tailrisk.run`.\n\n" + checks + "\n",
        encoding="utf-8",
    )

    blocks = {
        "current": (
            f"One-day VaR and ES for the day after {returns.index[-1]:%Y-%m-%d}, from the last "
            f"{main.window} daily returns, as a share of portfolio value.\n\n" + md_table(cur_tab)
        ),
        "backtest": (
            f"Window W = {main.window}; {len(fc_main):,} one-day forecasts from {period}.\n\n"
            + md_table(backtest_table(eval_main))
        ),
        "sensitivity": (
            f"Window W = {sens.window}, same {len(fc_sens):,} forecast days.\n\n"
            + md_table(backtest_table(eval_sens).drop(columns=["Loss / ES on exceptions"]))
        ),
        "mccheck": (
            "Relative gap |Monte Carlo / closed-form Student t - 1|, over every forecast date "
            f"({config.MC_SIMULATIONS:,} draws each).\n\n" + md_table(mc_tab)
        ),
    }
    blocks["extension"] = (
        "Extensions declared in docs/METHOD.md section 9 after the main results, before being "
        f"run. Same {len(fc_main):,} forecast days, W = {main.window}. Rate interval: exact "
        "Clopper-Pearson, assumes independent exceptions. ES test: Du and Escanciano (2017); "
        "U > 0 means tail risk understated.\n\n" + md_table(extension_table(eval_ext))
    )
    blocks["traffic"] = (
        "Basel zones of the 99 % VaR over every window of 250 consecutive forecasts "
        f"({int(tl['days'].iloc[0]):,} overlapping windows, descriptive only).\n\n"
        + md_table(traffic_table(tl))
    )
    blocks["smallsample"] = (
        "Section 10 of docs/METHOD.md, declared before being run. Each cell: asymptotic / "
        f"small-sample p-value (Kupiec exact binomial; independence {config.SMALL_SAMPLE_DRAWS:,} "
        f"shuffles; others {config.SMALL_SAMPLE_DRAWS:,} Monte Carlo series; smallest reportable "
        "0.0001). Decisions stay on the asymptotic values.\n\n" + md_table(small_sample_md(small))
    )
    sel = power[power["true_rate"].isin([0.01, 0.012, 0.015, 0.02, 0.025])]
    blocks["power"] = (
        "Probability that Kupiec (asymptotic rule, 5 %) rejects a 99 % VaR whose true exception "
        "rate is the one shown; exact binomial calculation.\n\n" + md_table(power_md(sel))
    )
    blocks["currentext"] = (
        f"Volatility-scaled methods, day after {returns.index[-1]:%Y-%m-%d}.\n\n"
        + md_table(cur_ext)
    )
    summary = "# Results\n\nGenerated by `python -m tailrisk.run`. Do not edit by hand.\n\n"
    if changed:
        summary += (
            "**Warning: the price cache differs from data/manifest.json "
            "(run with --allow-changed-data).**\n\n"
        )
    titles = {
        "current": "Current risk",
        "backtest": "Backtest (main)",
        "sensitivity": "Backtest (sensitivity)",
        "mccheck": "Monte Carlo check",
        "extension": "Extensions: volatility-scaled methods and ES test",
        "traffic": "Extensions: Basel traffic light",
        "currentext": "Extensions: current risk",
        "smallsample": "Small-sample p-values",
        "power": "Power of the Kupiec test",
    }
    for key, text in blocks.items():
        summary += f"## {titles[key]}\n\n{text}\n\n"
    if demo:
        summary = summary.replace("# Results", "# Results on SYNTHETIC data (demo)", 1)
    (out_dir / "summary.md").write_text(summary, encoding="utf-8")

    plots.growth(prices, weights, fig_dir / "1_growth.png", note)
    plots.loss_distribution(losses, fig_dir / "2_loss_distribution.png", note)
    plots.var_backtest(fc_main, 0.99, fig_dir / "3_var99_backtest.png", note)
    plots.cumulative_exceptions(
        fc_main, config.LEVELS, fig_dir / "4_cumulative_exceptions.png", note
    )
    plots.exception_rates(eval_main, fig_dir / "5_exception_rates.png", note)
    plots.exceptions_heatmap(years, config.ALL_METHODS, fig_dir / "6_exceptions_by_year.png", note)
    plots.var_backtest(
        fc_main,
        0.99,
        fig_dir / "7_var99_scaled.png",
        note,
        methods=config.EXT_METHODS,
        title="Extension: volatility-scaled VaR 99 % and realised losses (gains not shown)",
    )
    plots.kupiec_power(
        power,
        fig_dir / "8_kupiec_power.png",
        "Exact binomial calculation, no market data. TailRisk.",
    )

    payload: dict[str, Any] = {
        "synthetic": demo,
        "generated_by": "python -m tailrisk.run",
        "data": {
            "source": config.SOURCE if not demo else "synthetic",
            "tickers": list(prices.columns),
            "weights": {k: float(v) for k, v in weights.items()},
            "first_price": f"{prices.index[0]:%Y-%m-%d}",
            "last_price": f"{prices.index[-1]:%Y-%m-%d}",
            "returns": len(returns),
            "data_changed_from_manifest": changed,
        },
        "settings": {
            "window": main.window,
            "sensitivity_window": sens.window,
            "levels": list(config.LEVELS),
            "mc_simulations": config.MC_SIMULATIONS,
            "mc_dof": config.MC_DOF,
            "seed": config.SEED,
            "significance": config.SIGNIFICANCE,
        },
        "backtest_period": {"first": f"{first:%Y-%m-%d}", "last": f"{last:%Y-%m-%d}"},
        "current": cur_tab.to_dict("records"),
        "backtest": backtest_table(eval_main).to_dict("records"),
        "backtest_raw": raw_backtest(eval_main),
        "current_raw": [
            {
                "method": m,
                "label": config.METHOD_LABELS[m],
                "level": a,
                "var": cur[f"{m}_var_{level_tag(a)}"],
                "es": cur[f"{m}_es_{level_tag(a)}"],
            }
            for a in config.LEVELS
            for m in config.METHODS
        ],
        "sensitivity": backtest_table(eval_sens).to_dict("records"),
        "mc_check": mc_tab.to_dict("records"),
        "extension": extension_table(eval_ext).to_dict("records"),
        "extension_raw": raw_backtest(eval_ext),
        "traffic_light": traffic_table(tl).to_dict("records"),
        "traffic_light_raw": tl.to_dict("records"),
        "small_sample": small_sample_md(small).to_dict("records"),
        "small_sample_raw": small.to_dict("records"),
        "power": power_md(power).to_dict("records"),
        "current_ext_raw": [
            {
                "method": m,
                "label": config.METHOD_LABELS[m],
                "level": a,
                "var": cur[f"{m}_var_{level_tag(a)}"],
                "es": cur[f"{m}_es_{level_tag(a)}"],
            }
            for a in config.LEVELS
            for m in config.EXT_METHODS
        ],
    }
    if changed:
        print("Data differ from the manifest: README, RAPPORT and the web data were not updated.")
    elif not demo:
        config.WEB_DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
        web_json = json.dumps(payload, indent=2)
        config.WEB_DATA_FILE.write_text(web_json + "\n", encoding="utf-8")
        # same data as a script, so the page also works when opened from disk (file://)
        config.WEB_DATA_FILE.with_suffix(".js").write_text(
            f"window.TAILRISK_RESULTS = {web_json};\n", encoding="utf-8"
        )
        for doc in (config.ROOT / "README.md", config.ROOT / "docs" / "RAPPORT.md"):
            for key, block in blocks.items():
                replace_block(doc, key, block)
    print(f"Done in {time.perf_counter() - t0:.0f} s. Outputs in {out_dir}")
    return payload


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m tailrisk.run")
    parser.add_argument("--demo", action="store_true", help="run on SYNTHETIC prices")
    parser.add_argument(
        "--allow-changed-data",
        action="store_true",
        help="analyse a cache that differs from data/manifest.json",
    )
    args = parser.parse_args(argv)
    run(demo=args.demo, allow_changed=args.allow_changed_data)


if __name__ == "__main__":
    main()
