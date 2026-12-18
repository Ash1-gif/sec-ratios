# sec-ratios

Fetch SEC EDGAR filings and compute financial ratios with local SQLite caching.

## Installation

    pip install -e .

For development dependencies (pytest and ruff):

    pip install -e ".[dev]"

## Python API Usage

    from sec_ratios import compute_ratios

    ratios = compute_ratios({
        "revenue": 1000,
        "net_income": 200,
        "shareholders_equity": 500,
        "total_debt": 250,
        "current_assets": 400,
        "current_liabilities": 200,
    })
    print(ratios)

## CLI Usage

    sec-ratios --revenue 1000 --net-income 200 --equity 500 --debt 250

## Development

Run linting and unit tests:

    ruff check src tests
    pytest

## License

MIT
