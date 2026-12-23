"""The five figures. Every figure is drawn from computed data, never typed in."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from scipy import stats

from tailrisk.backtest import exceptions, level_tag
from tailrisk.config import METHOD_LABELS, METHODS

INK = "#191919"
INK_2 = "#666666"
GRID = "#e6e6e6"
LOSS_GREY = "#b3b3b3"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600"]  # validated categorical slots 1-4
METHOD_COLORS = dict(zip(METHODS, SERIES, strict=False))
METHOD_COLORS.update({"ewma": "#6a4ce2", "fhs": "#008a17"})  # validated slots 7 and 6

plt.rcParams.update(
    {
        "figure.dpi": 110,
        "savefig.dpi": 150,
        "font.size": 10,
        "axes.edgecolor": INK_2,
        "axes.labelcolor": INK,
        "axes.titlesize": 11,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "xtick.color": INK_2,
        "ytick.color": INK_2,
        "legend.frameon": False,
    }
)


def _save(fig: Figure, path: Path, note: str) -> None:
    fig.text(0.01, -0.01, note, fontsize=7.5, color=INK_2, ha="left", va="top")
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def _year_ticks(ax: Axes, index: pd.Index) -> None:
    """Year ticks every four years, none after the last date."""
    dates = pd.DatetimeIndex(index)
    years = range(dates[0].year + 1, dates[-1].year + 1, 4)
    ticks = [pd.Timestamp(year=y, month=1, day=1) for y in years]
    ax.set_xticks(np.array(ticks, dtype="datetime64[D]"), [str(t.year) for t in ticks])


def growth(prices: pd.DataFrame, weights: pd.Series, path: Path, note: str) -> None:
    """Growth of 1 USD in each fund and in the constant-mix portfolio (log scale)."""
    returns = prices.pct_change().iloc[1:]
    port = (1 + returns @ weights.reindex(prices.columns)).cumprod()
    funds = prices / prices.iloc[0]
    fig, ax = plt.subplots(figsize=(9, 4.8))
    for color, ticker in zip(SERIES, funds.columns, strict=False):
        ax.plot(funds.index, funds[ticker], color=color, lw=1.4)
        ax.annotate(
            f"{ticker} {funds[ticker].iloc[-1]:.1f}",
            (funds.index[-1], funds[ticker].iloc[-1]),
            xytext=(4, 0),
            textcoords="offset points",
            color=INK,
            fontsize=8.5,
            va="center",
        )
    ax.plot(port.index, port, color=INK, lw=2.2)
    ax.annotate(
        f"Portfolio {port.iloc[-1]:.1f}",
        (port.index[-1], port.iloc[-1]),
        xytext=(4, -10),
        textcoords="offset points",
        color=INK,
        fontsize=8.5,
        fontweight="bold",
        va="center",
    )
    ax.set_yscale("log")
    ticks = [0.5, 1, 2, 5, 10]
    ax.set_yticks(ticks, [f"{t:g}" for t in ticks])
    ax.minorticks_off()
    _year_ticks(ax, funds.index)
    ax.set_ylabel("Value of 1 USD invested (log scale)")
    ax.set_title("Funds and portfolio, adjusted prices, start value 1")
    ax.margins(x=0.08)
    _save(fig, path, note)


def loss_distribution(losses: pd.Series, path: Path, note: str) -> None:
    """Full-sample daily losses against a full-sample normal fit (descriptive only)."""
    x = losses.to_numpy() * 100
    m, s = x.mean(), x.std(ddof=1)
    fig, ax = plt.subplots(figsize=(9, 4.6))
    bins = np.linspace(x.min(), x.max(), 120).tolist()
    ax.hist(x, bins=bins, density=True, color=SERIES[0], alpha=0.85, label="Observed daily losses")
    grid = np.linspace(x.min(), x.max(), 600)
    ax.plot(grid, stats.norm.pdf(grid, m, s), color=SERIES[1], lw=2, label="Normal fit")
    ax.set_yscale("log")
    ax.set_ylim(1e-4, 30)
    ax.set_xlabel("Daily portfolio loss, % of value (positive = loss)")
    ax.set_ylabel("Density (log scale)")
    ax.set_title("Daily losses have fatter tails than the normal fit")
    kurt = stats.kurtosis(x)
    ax.text(
        0.99,
        0.95,
        f"n = {x.size:,} days, excess kurtosis {kurt:.1f}\n"
        "full sample, in-sample fit: descriptive, not a forecast",
        transform=ax.transAxes,
        ha="right",
        va="top",
        fontsize=8.5,
        color=INK,
    )
    ax.legend(loc="upper left")
    _save(fig, path, note)


def var_backtest(
    forecasts: pd.DataFrame,
    alpha: float,
    path: Path,
    note: str,
    methods: tuple[str, ...] = METHODS,
    title: str | None = None,
) -> None:
    """One panel per method: realised losses, VaR forecast and exceptions."""
    tag = level_tag(alpha)
    fig, axes = plt.subplots(
        len(methods), 1, figsize=(9, 2.55 * len(methods)), sharex=True, sharey=True
    )
    loss = forecasts["loss"] * 100
    for ax, method in zip(np.atleast_1d(axes), methods, strict=True):
        var = forecasts[f"{method}_var_{tag}"] * 100
        hits = exceptions(forecasts, method, alpha)
        ax.plot(loss.index, loss, color=LOSS_GREY, lw=0.6, label="Realised loss")
        ax.plot(var.index, var, color=METHOD_COLORS[method], lw=1.6, label=f"VaR {tag} %")
        ax.scatter(
            loss.index[hits],
            loss[hits],
            s=14,
            color=INK,
            zorder=3,
            label=f"Exception ({int(hits.sum())} of {len(hits):,})",
        )
        ax.set_title(METHOD_LABELS[method], fontsize=10)
        ax.set_ylabel("Loss, %")
        ax.legend(loc="upper right", fontsize=8, ncols=3)
    top = max(float(loss.max()), *(float(forecasts[f"{m}_var_{tag}"].max()) * 100 for m in methods))
    np.atleast_1d(axes)[0].set_ylim(0, top * 1.08)  # shared y: one limit for every panel
    fig.suptitle(
        title or f"Out-of-sample one-day VaR {tag} % and realised losses (gains not shown)",
        x=0.01,
        ha="left",
        fontweight="bold",
    )
    fig.tight_layout()
    _save(fig, path, note)


def cumulative_exceptions(
    forecasts: pd.DataFrame, levels: tuple[float, ...], path: Path, note: str
) -> None:
    """Cumulative exceptions of each method against the expected count."""
    fig, axes = plt.subplots(1, len(levels), figsize=(10, 4.4))
    for ax, alpha in zip(np.atleast_1d(axes), levels, strict=True):
        tag = level_tag(alpha)
        expected = np.arange(1, len(forecasts) + 1) * (1 - alpha)
        ax.plot(forecasts.index, expected, color=INK, lw=1.4, ls="--")
        ax.annotate(
            "Expected",
            (forecasts.index[-1], expected[-1]),
            xytext=(4, 0),
            textcoords="offset points",
            fontsize=8.5,
            color=INK,
            va="center",
        )
        for method in METHODS:
            cum = exceptions(forecasts, method, alpha).cumsum()
            ax.plot(
                cum.index, cum, color=METHOD_COLORS[method], lw=1.6, label=METHOD_LABELS[method]
            )
        ax.set_title(f"VaR {tag} %", fontsize=10)
        _year_ticks(ax, forecasts.index)
        ax.set_ylabel("Cumulative exceptions")
        ax.margins(x=0.12)
    np.atleast_1d(axes)[0].legend(loc="upper left", fontsize=8)
    fig.suptitle("Exceptions arrive in bursts during crises", x=0.01, ha="left", fontweight="bold")
    fig.tight_layout()
    _save(fig, path, note)


def exception_rates(table: pd.DataFrame, path: Path, note: str) -> None:
    """Observed exception rate by method and level, with the expected rate and Kupiec p."""
    levels = sorted(table["level"].unique())
    fig, axes = plt.subplots(1, len(levels), figsize=(10, 4.2))
    for ax, alpha in zip(np.atleast_1d(axes), levels, strict=True):
        sub = table[table["level"] == alpha].set_index("method").reindex(list(METHODS))
        xs = np.arange(len(METHODS))
        rates = sub["rate"].to_numpy() * 100
        ax.bar(xs, rates, width=0.6, color=[METHOD_COLORS[m] for m in METHODS])
        ax.axhline((1 - alpha) * 100, color=INK, lw=1.4, ls="--")
        ax.annotate(
            f"Expected\n{(1 - alpha) * 100:.0f} %",
            (xs[-1] + 0.34, (1 - alpha) * 100),
            xytext=(3, 3),
            textcoords="offset points",
            fontsize=8.5,
            color=INK,
            ha="left",
            va="bottom",
        )
        ax.set_xlim(-0.5, xs[-1] + 0.95)
        for x, r, p in zip(xs, rates, sub["p_uc"].to_numpy(), strict=True):
            ax.annotate(
                f"{r:.2f} %\nKupiec " + ("p < 0.001" if p < 0.001 else f"p = {p:.3f}"),
                (x, r),
                xytext=(0, 4),
                textcoords="offset points",
                ha="center",
                fontsize=8,
                color=INK,
            )
        ax.set_xticks(xs, [METHOD_LABELS[m].replace(" (", "\n(") for m in METHODS], fontsize=8.5)
        ax.set_ylabel("Exception rate, %")
        ax.set_ylim(0, max(rates.max(), (1 - alpha) * 100) * 1.35)
        ax.set_title(f"VaR {level_tag(alpha)} %", fontsize=10)
        ax.grid(axis="x", visible=False)
    fig.suptitle("Observed against expected exception rates", x=0.01, ha="left", fontweight="bold")
    fig.tight_layout()
    _save(fig, path, note)


def exceptions_heatmap(
    years: pd.DataFrame, methods: tuple[str, ...], path: Path, note: str
) -> None:
    """99 % VaR exceptions per calendar year and method, with the expected count per year."""
    counts = years[list(methods)].T
    days = years["forecast_days"]
    fig, ax = plt.subplots(figsize=(11, 0.55 * len(methods) + 1.6))
    vmax = max(int(counts.to_numpy().max()), 1)
    ax.imshow(counts.to_numpy(), cmap="Blues", vmin=0, vmax=vmax, aspect="auto")
    for (r, c), v in np.ndenumerate(counts.to_numpy()):
        ax.text(
            c,
            r,
            str(v),
            ha="center",
            va="center",
            fontsize=8.5,
            color="white" if v > 0.6 * vmax else INK,
        )
    ax.set_yticks(range(len(methods)), [METHOD_LABELS[m] for m in methods], fontsize=8.5)
    labels = [
        f"{y}\n({d})" if d < 240 else str(y) for y, d in zip(counts.columns, days, strict=True)
    ]
    ax.set_xticks(range(counts.shape[1]), labels, fontsize=8)
    ax.grid(False)
    ax.set_xticks(np.arange(-0.5, counts.shape[1]), minor=True)
    ax.set_yticks(np.arange(-0.5, len(methods)), minor=True)
    ax.grid(which="minor", color="white", linewidth=2)
    ax.tick_params(which="minor", length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_title("VaR 99 % exceptions per year (about 2.5 expected in a full year)", fontsize=11)
    fig.tight_layout()
    _save(fig, path, note + " Partial years show their number of forecast days.")


def kupiec_power(power: pd.DataFrame, path: Path, note: str) -> None:
    """Probability that Kupiec rejects a 99 % VaR at 5 %, by true exception rate and sample size."""
    fig, ax = plt.subplots(figsize=(9, 4.6))
    x = power["true_rate"] * 100
    cols = [c for c in power.columns if c.startswith("power_T")]  # asymptotic rule
    for color, col in zip((SERIES[1], SERIES[0]), cols, strict=False):
        t = int(col.removeprefix("power_T"))
        label = f"T = {t:,} days" + (" (one year)" if t == 250 else " (this backtest)")
        ax.plot(x, power[col] * 100, color=color, lw=2, marker="o", ms=4)
        ax.annotate(
            label,
            (x.iloc[-1], power[col].iloc[-1] * 100),
            xytext=(6, 0),
            textcoords="offset points",
            fontsize=8.5,
            color=INK,
            va="center",
        )
    ax.axhline(5, color=INK_2, lw=1, ls="--")
    ax.annotate(
        "5 %: nominal error rate on a correct model",
        (x.iloc[-1], 5),
        xytext=(0, 4),
        textcoords="offset points",
        fontsize=8,
        color=INK_2,
        ha="right",
    )
    ax.set_xlabel("True exception rate of the VaR model, % (the model promises 1 %)")
    ax.set_ylabel("Probability that Kupiec rejects, %")
    ax.set_ylim(0, 102)
    ax.margins(x=0.02)
    ax.set_xlim(x.iloc[0] - 0.03, x.iloc[-1] + 0.42)
    ax.set_xticks([1.0, 1.25, 1.5, 1.75, 2.0, 2.25, 2.5])
    ax.set_title("How often the Kupiec test catches a wrong 99 % VaR")
    _save(fig, path, note)
