from __future__ import annotations

from typing import Any

import httpx

from .storage import CacheStore

TICKERS_URL = "https://www.sec.gov/files/company_tickers.json"
FACTS_URL_TEMPLATE = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"

GAAP_TAGS: dict[str, list[str]] = {
    "revenue": [
        "RevenueFromContractWithCustomerExcludingAssessedTax",
        "Revenues",
        "SalesRevenueNet",
    ],
    "net_income": ["NetIncomeLoss"],
    "shareholders_equity": ["StockholdersEquity"],
    "total_debt": ["LongTermDebt", "LongTermDebtNoncurrent"],
    "current_assets": ["AssetsCurrent"],
    "current_liabilities": ["LiabilitiesCurrent"],
}


class EdgarClient:
    """Client for fetching and extracting financial metrics from SEC EDGAR."""

    def __init__(
        self,
        user_agent: str,
        cache: CacheStore | None = None,
        client: httpx.Client | None = None,
    ) -> None:
        if not user_agent or "@" not in user_agent:
            raise ValueError(
                "SEC EDGAR requires a descriptive User-Agent with contact email "
                "(e.g., 'YourName you@example.com')."
            )
        self.headers = {"User-Agent": user_agent}
        self.cache = cache
        self._client = client

    def _get_json(self, url: str, cache_key: str) -> dict[str, Any]:
        if self.cache is not None:
            cached = self.cache.get(cache_key)
            if cached is not None:
                return cached

        if self._client is not None:
            response = self._client.get(url, headers=self.headers)
        else:
            with httpx.Client(timeout=20.0) as client:
                response = client.get(url, headers=self.headers)

        response.raise_for_status()
        data: dict[str, Any] = response.json()

        if self.cache is not None:
            self.cache.set(cache_key, data)
        return data

    def get_cik(self, ticker: str) -> str:
        target = ticker.strip().upper()
        tickers_data = self._get_json(TICKERS_URL, "sec:company_tickers")
        for entry in tickers_data.values():
            if str(entry.get("ticker", "")).upper() == target:
                return str(entry["cik_str"]).zfill(10)
        raise KeyError(f"Ticker not found in SEC directory: {target}")

    def get_company_facts(self, cik: str) -> dict[str, Any]:
        padded_cik = cik.zfill(10)
        url = FACTS_URL_TEMPLATE.format(cik=padded_cik)
        return self._get_json(url, f"sec:facts:{padded_cik}")

    @staticmethod
    def extract_latest_financials(facts: dict[str, Any]) -> dict[str, float]:
        us_gaap = facts.get("facts", {}).get("us-gaap", {})
        extracted: dict[str, float] = {}

        for metric, tags in GAAP_TAGS.items():
            for tag in tags:
                units = us_gaap.get(tag, {}).get("units", {}).get("USD", [])
                annual = [
                    item
                    for item in units
                    if item.get("form") == "10-K" and "val" in item
                ]
                if annual:
                    latest = max(annual, key=lambda x: x.get("end", ""))
                    extracted[metric] = float(latest["val"])
                    break

        return extracted

    def fetch_financials(self, ticker: str) -> dict[str, float]:
        cik = self.get_cik(ticker)
        facts = self.get_company_facts(cik)
        return self.extract_latest_financials(facts)
