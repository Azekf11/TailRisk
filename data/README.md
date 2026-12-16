# Data

| Item | Value |
|---|---|
| Source | Yahoo Finance, through `yfinance` 1.8.0 (no account, no key) |
| Series | Daily close adjusted for splits and distributions (`auto_adjust=True`) |
| Tickers | SPY, EFA, IEF, GLD (USD) |
| Period | 2004-12-31 to 2026-11-30 inclusive |
| Download | 2026-12-16, see `manifest.json` for the exact time, row count and SHA-256 |

The prices themselves are **not** in this repository: Yahoo's terms do not allow republishing
them. To rebuild the local cache:

```bash
python -m tailrisk.data download   # writes data/cache/prices.csv (git-ignored) and manifest.json
python -m tailrisk.data check      # validates dates, columns and missing values
```

`python -m tailrisk.run` never downloads. It stops if `data/cache/prices.csv` is missing or does
not match the SHA-256 in `manifest.json`. A new download will usually not match: Yahoo rescales
the whole adjusted history after every new distribution, which can move past returns slightly.
To analyse a new download anyway, pass `--allow-changed-data`; the numbers will then differ a
little from the committed results.

Tests and `python -m tailrisk.run --demo` use small **synthetic** prices generated in code
(`src/tailrisk/synthetic.py`), never mixed with the market data.
