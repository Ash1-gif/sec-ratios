from __future__ import annotations

import argparse
import json
from pathlib import Path

from .edgar import EdgarClient
from .ratios import compute_ratios
from .storage import CacheStore


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Fetch SEC EDGAR filings and compute financial ratios."
    )
    parser.add_argument("ticker", help="Stock ticker symbol (e.g., AAPL, MSFT)")
    parser.add_argument(
        "--user-agent",
        required=True,
        help="SEC EDGAR User-Agent with contact email (e.g., 'Name you@example.com')",
    )
    parser.add_argument(
        "--cache-db",
        default=".sec_ratios_cache.db",
        help="Path to local SQLite cache file",
    )
    args = parser.parse_args(argv)

    cache = CacheStore(db_path=Path(args.cache_db))
    client = EdgarClient(user_agent=args.user_agent, cache=cache)
    financials = client.fetch_financials(args.ticker)
    ratios = compute_ratios(financials)

    output = {
        "ticker": args.ticker.upper(),
        "financials": financials,
        "ratios": ratios,
    }
    print(json.dumps(output, indent=2))
