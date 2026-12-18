from sec_ratios import compute_ratios


def test_compute_ratios_standard():
    res = compute_ratios({
        "revenue": 1000,
        "net_income": 200,
        "shareholders_equity": 500,
        "total_debt": 250,
        "current_assets": 400,
        "current_liabilities": 200,
    })
    assert res["net_margin"] == 0.2
    assert res["roe"] == 0.4
    assert res["debt_to_equity"] == 0.5
    assert res["current_ratio"] == 2.0


def test_compute_ratios_zero_denominator():
    res = compute_ratios({"revenue": 0, "net_income": 100})
    assert res["net_margin"] is None
