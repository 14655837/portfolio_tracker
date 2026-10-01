import numpy as np
import pandas as pd
import pytest
from portfolio_tracker.portfolio_files.performance import keep_track_of_num_stocks

def test_keep_track_two():
    transactions = pd.DataFrame({
        "Product": ["BFIT.AS", "BFIT.AS"],
        "Datum": pd.to_datetime(["02-01-2024", "04-01-2024"], format="%d-%m-%Y"),
        "Aantal": [10, 3]
    })

    dates = ["01-01-2024", "02-01-2024", "03-01-2024", "04-01-2024", "05-01-2024"]

    result = keep_track_of_num_stocks(
        transactions, "BFIT.AS", 5, dates
    )

    expected = np.array([0, 10, 10, 13, 13])

    np.testing.assert_array_equal(result, expected)

def test_keep_track_dif_prod():
    transactions = pd.DataFrame({
        "Product": ["BFIT.AS", "AMZN", "HEIA.AS", "VISA", "VISA", "BFIT.AS"],
        "Datum": pd.to_datetime(["02-01-2024", "02-01-2024", "02-01-2024",  "03-01-2024"
                                ,"03-01-2024", "05-01-2024"], format="%d-%m-%Y"),
        "Aantal": [10, 3, 50, 12, 12, -3]
    })

    dates = ["01-01-2024", "02-01-2024", "03-01-2024", "04-01-2024", "05-01-2024", "06-01-2024", "07-01-2024"]

    result = keep_track_of_num_stocks(
        transactions, "BFIT.AS", 7, dates
    )

    expected = np.array([0, 10, 10, 10, 7, 7, 7])

    np.testing.assert_array_equal(result, expected)

def test_keep_track_two_one_neg():
    transactions = pd.DataFrame({
        "Product": ["AMZN", "AMZN"],
        "Datum": pd.to_datetime(["02-01-2024", "04-01-2024"], format="%d-%m-%Y"),
        "Aantal": [10, -3]
    })

    dates = ["01-01-2024", "02-01-2024", "03-01-2024", "04-01-2024", "05-01-2024"]

    result = keep_track_of_num_stocks(
        transactions, "AMZN", 5, dates
    )

    expected = np.array([0, 10, 10, 7, 7])

    np.testing.assert_array_equal(result, expected)

def test_keep_track_one():
    transactions = pd.DataFrame({
        "Product": ["AAPL"],
        "Datum": pd.to_datetime(["02-01-2024"], format="%d-%m-%Y"),
        "Aantal": [10]
    })

    dates = ["01-01-2024", "02-01-2024", "03-01-2024"]

    result = keep_track_of_num_stocks(
        transactions, "AAPL", 3, dates
    )

    expected = np.array([0, 10, 10])

    np.testing.assert_array_equal(result, expected)

def test_keep_track_none():
    transactions = pd.DataFrame({
            "Product": [],
            "Datum": [],
            "Aantal": []
        })
    
    dates = ["01-01-2024", "02-01-2024", "03-01-2024"]
    
    result = keep_track_of_num_stocks(
        transactions, "AAPL", 3, dates
    )

    expected = np.array([0, 0, 0])

    np.testing.assert_array_equal(result, expected)

def test_missing_required_column():
    df = pd.DataFrame({
        "Product": ["AAPL"],
        "Datum": pd.to_datetime(["2024-01-01"]),
    })

    with pytest.raises(ValueError, match="Aantal"):
        keep_track_of_num_stocks(df, "AAPL", 1, ["01-01-2024"])
