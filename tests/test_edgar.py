from pathlib import Path

import httpx
import pytest

from sec_ratios import CacheStore, EdgarClient, compute_ratios

MOCK_TICKERS = {"0": {"cik_str": 320193, "ticker": "AAPL", "title": "Apple Inc."}}
MOCK_FACTS = {
    "facts": {
        "us-gaap": {
            "Revenues": {
                "units": {"USD": [{"form": "10-K", "end": "2024-09-28", "val": 1000}]}
            },
            "NetIncomeLoss": {
                "units": {"USD": [{"form": "10-K", "end": "2024-09-28", "val": 250}]}
            },
            "StockholdersEquity": {
                "units": {"USD": [{"form": "10-K", "end": "2024-09-28", "val": 500}]}
            },
            "LongTermDebt": {
                "units": {"USD": [{"form": "10-K", "end": "2024-09-28", "val": 100}]}
            },
            "AssetsCurrent": {
                "units": {"USD": [{"form": "10-K", "end": "2024-09-28", "val": 400}]}
            },
            "LiabilitiesCurrent": {
                "units": {"USD": [{"form": "10-K", "end": "2024-09-28", "val": 200}]}
            },
        }
    }
}


def test_edgar_fetch_and_cache(tmp_path: Path) -> None:
    calls = {"count": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        calls["count"] += 1
        if "company_tickers.json" in str(request.url):
            return httpx.Response(200, json=MOCK_TICKERS)
        return httpx.Response(200, json=MOCK_FACTS)

    http_client = httpx.Client(transport=httpx.MockTransport(handler))
    cache = CacheStore(db_path=tmp_path / "sec.db")
    edgar = EdgarClient("TestUser test@example.com", cache=cache, client=http_client)

    financials = edgar.fetch_financials("AAPL")
    ratios = compute_ratios(financials)

    assert ratios["net_margin"] == 0.25
    assert ratios["roe"] == 0.5
    assert ratios["debt_to_equity"] == 0.2
    assert ratios["current_ratio"] == 2.0
    assert calls["count"] == 2

    # Second call should hit SQLite cache with zero extra HTTP requests
    edgar.fetch_financials("AAPL")
    assert calls["count"] == 2


def test_edgar_requires_valid_user_agent() -> None:
    with pytest.raises(ValueError, match="User-Agent"):
        EdgarClient("invalid-agent")
