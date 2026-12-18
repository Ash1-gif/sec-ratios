from __future__ import annotations


def _safe_div(numerator: float, denominator: float) -> float | None:
    if denominator == 0:
        return None
    return round(numerator / denominator, 4)


def compute_ratios(financials: dict[str, float]) -> dict[str, float | None]:
    """Compute core financial ratios from a dictionary of raw metrics."""
    net_income = financials.get("net_income", 0.0)
    revenue = financials.get("revenue", 0.0)
    equity = financials.get("shareholders_equity", 0.0)
    total_debt = financials.get("total_debt", 0.0)
    current_assets = financials.get("current_assets", 0.0)
    current_liabilities = financials.get("current_liabilities", 0.0)

    return {
        "net_margin": _safe_div(net_income, revenue),
        "roe": _safe_div(net_income, equity),
        "debt_to_equity": _safe_div(total_debt, equity),
        "current_ratio": _safe_div(current_assets, current_liabilities),
    }
