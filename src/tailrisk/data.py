"""Price download (explicit only), local cache, manifest check, cleaning and returns.

Run `python -m tailrisk.data download` once. Nothing else in the project downloads data.
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from tailrisk import config


class DataError(RuntimeError):
    """Raised when the price data are missing, changed or fail validation."""


@dataclass(frozen=True)
class CleanPrices:
    prices: pd.DataFrame
    dropped_dates: list[str]


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clean_prices(raw: pd.DataFrame, max_dropped: int = config.MAX_DROPPED_DATES) -> CleanPrices:
    """Apply the cleaning rules of docs/METHOD.md section 2.

    1. Keep only dates where every column has a price (no filling).
    2. Stop if more than `max_dropped` dates had to be dropped.
    3. Reject duplicated dates and non-positive prices.
    """
    if raw.empty:
        raise DataError("no prices")
    if not isinstance(raw.index, pd.DatetimeIndex):
        raise DataError("the price index must be dates")
    if raw.index.has_duplicates:
        raise DataError("duplicated dates in the prices")
    prices = raw.sort_index().astype(np.float64)
    incomplete = prices.isna().any(axis=1)
    dropped = [d.strftime("%Y-%m-%d") for d in prices.index[incomplete]]
    if len(dropped) > max_dropped:
        raise DataError(f"{len(dropped)} dates with a missing price (limit {max_dropped})")
    prices = prices.loc[~incomplete]
    if not np.isfinite(prices.to_numpy()).all() or (prices <= 0).any().any():
        raise DataError("non-positive or infinite price found")
    return CleanPrices(prices=prices, dropped_dates=dropped)


def simple_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """r(t) = P(t) / P(t-1) - 1; the first date has no return and is removed."""
    if len(prices) < 2:
        raise DataError("need at least two dates to compute a return")
    if prices.isna().any().any():
        raise DataError("prices contain missing values; clean them first")
    return (prices / prices.shift(1) - 1.0).iloc[1:]


def large_moves(returns: pd.DataFrame, threshold: float = 0.15) -> pd.DataFrame:
    """Fund returns with |r| > threshold, listed for inspection, never removed."""
    dates = pd.DatetimeIndex(returns.index)
    rows = [
        {"date": date.strftime("%Y-%m-%d"), "ticker": str(ticker), "return": float(value)}
        for ticker in returns.columns
        for date, value in zip(dates, returns[ticker].to_numpy(), strict=True)
        if abs(value) > threshold
    ]
    return pd.DataFrame(rows, columns=["date", "ticker", "return"])


def stale_runs(prices: pd.DataFrame, min_length: int = 3) -> pd.DataFrame:
    """Runs of at least `min_length` identical consecutive prices (possible stale data)."""
    rows = []
    for ticker in prices.columns:
        col = prices[ticker].to_numpy()
        start = 0
        for i in range(1, len(col) + 1):
            if i == len(col) or col[i] != col[start]:
                if i - start >= min_length:
                    rows.append(
                        {
                            "ticker": ticker,
                            "first_date": prices.index[start].strftime("%Y-%m-%d"),
                            "last_date": prices.index[i - 1].strftime("%Y-%m-%d"),
                            "length": i - start,
                        }
                    )
                start = i
    return pd.DataFrame(rows, columns=["ticker", "first_date", "last_date", "length"])


def download(
    path: Path = config.PRICES_FILE, manifest_path: Path = config.MANIFEST_FILE
) -> dict[str, Any]:
    """Download adjusted closes from Yahoo Finance, write the cache and the manifest."""
    import yfinance as yf

    path.parent.mkdir(parents=True, exist_ok=True)
    yf.set_tz_cache_location(str(path.parent / "yfinance-tz"))
    end_exclusive = (pd.Timestamp(config.END_DATE) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    columns: dict[str, pd.Series] = {}
    for ticker in config.TICKERS:  # one at a time: yfinance threads lock its own cache
        frame = yf.download(
            ticker,
            start=config.START_DATE,
            end=end_exclusive,
            auto_adjust=True,
            actions=False,
            progress=False,
            threads=False,
        )
        if frame is None or frame.empty:
            raise DataError(f"no data returned for {ticker}")
        close = frame["Close"]
        if isinstance(close, pd.DataFrame):
            close = close.iloc[:, 0]
        columns[ticker] = close.astype(np.float64)
    raw = pd.DataFrame(columns)
    raw.index = pd.to_datetime(raw.index).tz_localize(None).normalize()
    raw.index.name = "date"
    raw.to_csv(path, float_format="%.10g", lineterminator="\n")
    missing = {t: int(raw[t].isna().sum()) for t in config.TICKERS}
    manifest: dict[str, Any] = {
        "source": config.SOURCE,
        "yfinance_version": yf.__version__,
        "downloaded_at_utc": dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "tickers": list(config.TICKERS),
        "currency": "USD",
        "requested_start": config.START_DATE,
        "requested_end_inclusive": config.END_DATE,
        "first_date": raw.index[0].strftime("%Y-%m-%d"),
        "last_date": raw.index[-1].strftime("%Y-%m-%d"),
        "rows": len(raw),
        "missing_prices_per_ticker": missing,
        "cache_file": path.relative_to(config.ROOT).as_posix(),
        "sha256": sha256_of(path),
    }
    if manifest_path.exists():
        old = json.loads(manifest_path.read_text(encoding="utf-8")).get("sha256")
        print(f"manifest replaced: old SHA-256 {old}, new {manifest['sha256']}")
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def load_prices(
    path: Path = config.PRICES_FILE,
    manifest_path: Path = config.MANIFEST_FILE,
    allow_changed: bool = False,
) -> pd.DataFrame:
    """Read the cached prices and check them against the committed manifest."""
    if not path.exists():
        raise DataError(
            f"price cache not found at {path}. Run `python -m tailrisk.data download` once "
            "(the analysis never downloads on its own)."
        )
    if not manifest_path.exists() and not allow_changed:
        raise DataError(f"manifest not found at {manifest_path}; cannot check the price cache")
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        digest = sha256_of(path)
        if digest != manifest["sha256"] and not allow_changed:
            raise DataError(
                "the price cache differs from data/manifest.json (Yahoo revises adjusted "
                "prices). Rerun with --allow-changed-data to analyse it anyway; results will "
                "then differ from the committed ones."
            )
    raw = pd.read_csv(path, index_col="date", parse_dates=["date"])
    missing = [t for t in config.TICKERS if t not in raw.columns]
    if missing:
        raise DataError(f"columns missing from the cache: {missing}")
    return raw.loc[:, list(config.TICKERS)]


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="python -m tailrisk.data")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("download", help="download prices from Yahoo Finance into data/cache/")
    sub.add_parser("check", help="check the cache against data/manifest.json")
    args = parser.parse_args(argv)
    if args.command == "download":
        manifest = download()
        print(json.dumps(manifest, indent=2))
    else:
        cleaned = clean_prices(load_prices())
        p = cleaned.prices
        print(f"OK: {len(p)} dates from {p.index[0].date()} to {p.index[-1].date()}")
        print(f"dates dropped for a missing price: {cleaned.dropped_dates or 'none'}")


if __name__ == "__main__":
    main()
