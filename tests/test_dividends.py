import pytest
from portfolio_tracker.portfolio_files.dividend import calc_div_per_year

def test_calc_div_per_year_multiple_stocks():
    dividends = {
        "2022": [("O", 2.2), ("VUSA.AS", 22.1)],
        "2023": [("O", 2.3), ("VWRL.AS", 3.5)],
    }

    result = calc_div_per_year(dividends)

    assert result == {
        "2022": 24.3,
        "2023": 5.8,
    }


def test_calc_div_per_year_single_stock():
    dividends = {
        "2024": [("MSFT", 1.5)],
    }

    result = calc_div_per_year(dividends)

    assert result == {
        "2024": 1.5,
    }


def test_calc_div_per_year_same_stock_multiple_dividends():
    dividends = {
        "2022": [
            ("O", 2.2),
            ("O", 3.1),
            ("VUSA.AS", 22.1),
        ],
        "2023": [
            ("O", 2.3),
        ],
    }

    result = calc_div_per_year(dividends)

    assert result == {
        "2022": 27.4,
        "2023": 2.3,
    }


def test_calc_div_per_year_empty_years():
    dividends = {
        "2022": [],
        "2023": [("O", 2.0)],
        "2024": [],
    }

    result = calc_div_per_year(dividends)

    assert result == {
        "2022": 0.0,
        "2023": 2.0,
        "2024": 0.0,
    }