import argparse
import json

from .ratios import compute_ratios


def main() -> None:
    parser = argparse.ArgumentParser(description="Compute financial ratios.")
    parser.add_argument("--revenue", type=float, required=True)
    parser.add_argument("--net-income", type=float, required=True)
    parser.add_argument("--equity", type=float, required=True)
    parser.add_argument("--debt", type=float, default=0.0)
    args = parser.parse_args()

    result = compute_ratios({
        "revenue": args.revenue,
        "net_income": args.net_income,
        "shareholders_equity": args.equity,
        "total_debt": args.debt,
    })
    print(json.dumps(result, indent=2))
