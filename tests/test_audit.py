"""Checks added during the audit: ties, full covariance, outputs and documents agree."""

from __future__ import annotations

import functools
import hashlib
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from tailrisk import config
from tailrisk import run as run_module
from tailrisk.backtest import Settings
from tailrisk.risk import historical_var_es, simulate_portfolio_losses
from tailrisk.synthetic import synthetic_prices

ROOT = config.ROOT


def _es_by_quantile_integral(losses: np.ndarray, alpha: float) -> float:
    """ES = 1/(1-alpha) * integral from alpha to 1 of the empirical quantile function."""
    x = np.sort(losses)
    n = x.size
    total = 0.0
    for j in range(n):  # the quantile function equals x[j] on ((j)/n, (j+1)/n]
        lo, hi = max(j / n, alpha), (j + 1) / n
        if hi > lo:
            total += (hi - lo) * x[j]
    return total / (1 - alpha)


@pytest.mark.parametrize("alpha", [0.9, 0.95, 0.975, 0.99])
def test_historical_es_matches_quantile_integral_with_ties(alpha: float) -> None:
    rng = np.random.default_rng(42)
    for n in (37, 250, 500):
        losses = np.round(rng.standard_t(4, size=n), 1)  # rounding creates many ties
        _, es = historical_var_es(losses, alpha)
        assert es == pytest.approx(_es_by_quantile_integral(losses, alpha), rel=1e-12)


def test_historical_var_with_ties_is_an_order_statistic() -> None:
    losses = np.array([1.0, 2.0, 2.0, 2.0, 2.0, 3.0, 3.0, 3.0, 3.0, 5.0])
    var, es = historical_var_es(losses, 0.8)  # k = 8 -> 3.0
    assert var == 3.0
    assert es == pytest.approx((3.0 + 5.0) / 2)


def test_mc_t_reproduces_full_covariance() -> None:
    """Portfolio variances for several weight vectors pin down the whole covariance matrix."""
    rng = np.random.default_rng(3)
    cov = np.array([[1.0, 0.6, -0.3], [0.6, 2.0, 0.2], [-0.3, 0.2, 0.5]]) * 1e-4
    x = rng.multivariate_normal([0.0, 0.0, 0.0], cov, size=800)
    sample = np.cov(x, rowvar=False, ddof=1)
    for w in ([1, 0, 0], [0, 1, 0], [0, 0, 1], [0.5, 0.5, 0], [0.5, 0, 0.5], [0, 0.5, 0.5]):
        sims = simulate_portfolio_losses(x, w, 400_000, np.random.default_rng(9), 5.0)
        wv = np.array(w, dtype=float)
        assert sims.var() == pytest.approx(wv @ sample @ wv, rel=0.03)


def _blocks(text: str) -> dict[str, str]:
    pattern = re.compile(r"<!-- (\w+):start -->\n(.*?)\n<!-- \1:end -->", re.DOTALL)
    return {m.group(1): m.group(2) for m in pattern.finditer(text)}


@pytest.mark.parametrize("doc", ["README.md", "docs/RAPPORT.md"])
def test_document_tables_match_generated_summary(doc: str) -> None:
    summary = (ROOT / "results" / "summary.md").read_text(encoding="utf-8")
    blocks = _blocks((ROOT / doc).read_text(encoding="utf-8"))
    assert set(blocks) == {
        "current",
        "backtest",
        "sensitivity",
        "mccheck",
        "extension",
        "traffic",
        "currentext",
        "smallsample",
        "power",
    }
    for key, block in blocks.items():
        assert block.strip(), f"{doc}: block {key} is empty"
        assert block in summary, f"{doc}: block {key} differs from results/summary.md"


def test_web_data_matches_csv_and_is_market_data() -> None:
    web = json.loads((ROOT / "web" / "data" / "results.json").read_text(encoding="utf-8"))
    js = (ROOT / "web" / "data" / "results.js").read_text(encoding="utf-8")
    assert js.startswith("window.TAILRISK_RESULTS = ")
    assert json.loads(js.removeprefix("window.TAILRISK_RESULTS = ").rstrip().rstrip(";")) == web
    assert web["synthetic"] is False
    assert web["data"]["data_changed_from_manifest"] is False
    csv = pd.read_csv(ROOT / "results" / "backtest_w500.csv")
    assert len(web["backtest_raw"]) == len(csv)
    for row, ref in zip(web["backtest_raw"], csv.to_dict("records"), strict=True):
        assert row["method"] == ref["method"]
        assert row["level"] == ref["level"]
        assert row["exceptions"] == ref["exceptions"]
        assert row["p_uc"] == pytest.approx(ref["p_uc"], rel=1e-5, abs=1e-12)
        assert row["reject_uc"] == (ref["p_uc"] < config.SIGNIFICANCE)


def test_local_links_and_figures_exist() -> None:
    targets: list[tuple[str, Path]] = []
    for doc in ("README.md", "docs/RAPPORT.md", "data/README.md"):
        path = ROOT / doc
        for link in re.findall(r"\]\(([^)#]+)\)", path.read_text(encoding="utf-8")):
            if not link.startswith("http"):
                targets.append((doc, (path.parent / link).resolve()))
    html = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
    for src in re.findall(r'src="([^"]+)"', html):
        targets.append(("web/index.html", (ROOT / "web" / src).resolve()))
    missing = [f"{doc} -> {t}" for doc, t in targets if not t.exists()]
    assert not missing, missing
    assert len(list((ROOT / "results" / "figures").glob("*.png"))) == 8


def test_demo_run_never_touches_market_outputs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """--demo writes only to its own folder: no web data, README or report change."""
    watched = [
        ROOT / "README.md",
        ROOT / "docs" / "RAPPORT.md",
        ROOT / "web" / "data" / "results.json",
    ]
    before = [hashlib.sha256(p.read_bytes()).hexdigest() for p in watched]
    monkeypatch.setattr(config, "DEMO_RESULTS_DIR", tmp_path / "demo")
    monkeypatch.setattr(config, "WEB_DATA_FILE", tmp_path / "web" / "results.json")
    monkeypatch.setattr(run_module, "Settings", functools.partial(Settings, n_sims=300))
    # 780 prices give 279 forecasts, enough for the 250-forecast traffic light
    monkeypatch.setattr(run_module, "synthetic_prices", lambda n_days: synthetic_prices(780))
    payload = run_module.run(demo=True)
    assert payload["synthetic"] is True
    assert not (tmp_path / "web").exists()
    summary = (tmp_path / "demo" / "summary.md").read_text(encoding="utf-8")
    assert summary.startswith("# Results on SYNTHETIC data")
    assert [hashlib.sha256(p.read_bytes()).hexdigest() for p in watched] == before


def test_third_step_prose_matches_the_csv_files() -> None:
    """The numbers written in the README for section 10 come from the generated CSV files."""
    small = pd.read_csv(ROOT / "results" / "small_sample_pvalues.csv")
    power = pd.read_csv(ROOT / "results" / "kupiec_power_99.csv").set_index("true_rate")
    pairs = [
        ("p_uc_asymptotic", "p_uc_exact"),
        ("p_ind_asymptotic", "p_ind_permutation"),
        ("p_cc_asymptotic", "p_cc_monte_carlo"),
        ("p_es_u_asymptotic", "p_es_u_monte_carlo"),
        ("p_es_c_asymptotic", "p_es_c_monte_carlo"),
    ]
    flips = sum(int(((small[a] < 0.05) != (small[b] < 0.05)).sum()) for a, b in pairs)
    assert flips == 1
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "Out of 50 decisions at 5 %, one is not robust" in readme
    assert f"{power.loc[0.02, 'power_T250'] * 100:.0f} % of cases" in readme
    assert f"{power.loc[0.01, 'power_T250'] * 100:.1f} % of the time" in readme
    assert f"{power.loc[0.02, 'power_T5012'] * 100:.2f} %" in readme
    ratio = small["p_uc_exact"] / small["p_uc_asymptotic"]
    assert ratio.min() > 0.5 and ratio.max() < 2.0
