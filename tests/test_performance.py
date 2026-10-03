import numpy as np
import pandas as pd
import pytest
from portfolio_tracker.portfolio_files.performance import keep_track_of_num_stocks, keep_track_of_value_stocks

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

def test__track_missing_required_column():
    df = pd.DataFrame({
        "Product": ["AAPL"],
        "Datum": pd.to_datetime(["2024-01-01"]),
    })

    with pytest.raises(ValueError, match="Aantal"):
        keep_track_of_num_stocks(df, "AAPL", 1, ["01-01-2024"])

def test_value_one_eur():
    tran_act = pd.DataFrame({
        "Product": ["AD.AS"],
        "Datum": pd.to_datetime(["02-01-2024"], format="%d-%m-%Y"),
        "Aantal": [5],
        "Currency": ["EUR"],
    })

    all_dates = [
        "01-01-2024",
        "02-01-2024",
        "03-01-2024",
    ]

    data_cur_stock = pd.DataFrame(
        [
            [150.0, 151.0, 149.0, 149.0, 433008],
            [155.0, 154.0, 149.0, 150.0, 43599],
            [157.5, 154.4, 149.0, 155.0, 433008],
        ],
        index=pd.to_datetime(all_dates, format="%d-%m-%Y"),
        columns=pd.MultiIndex.from_tuples(
            [
                ("Close", "AD.AS"),
                ("High", "AD.AS"),
                ("Low", "AD.AS"),
                ("Open", "AD.AS"),
                ("Volume", "AD.AS"),
            ],
            names=["Price", "Ticker"],
        ),
    )

    data_cur_stock.index.name = "Date"

    data_exchange = [1.0, 1.0, 1.0]

    result = keep_track_of_value_stocks(
        tran_act,
        "AD.AS",
        3,
        all_dates,
        data_exchange,
        data_cur_stock,
    )

    expected = [0.0, 775.0, 787.5]
    np.testing.assert_array_equal(result, expected)

def test_value_two_eur():
    tran_act = pd.DataFrame({
        "Product": ["AD.AS", "VISA", "AD.AS"],
        "Datum": pd.to_datetime(["02-01-2024", "02-01-2024", "04-01-2024"], format="%d-%m-%Y"),
        "Aantal": [5, 3, -2],
        "Currency": ["EUR", "USD", "EUR"],
    })

    all_dates = [
        "01-01-2024",
        "02-01-2024",
        "03-01-2024",
        "04-01-2024",
        "05-01-2024"
    ]

    data_cur_stock = pd.DataFrame(
        [
            [12.0, 151.0, 149.0, 149.0, 433008],
            [13.0, 154.0, 149.0, 150.0, 43599],
            [13.5, 154.4, 149.0, 155.0, 433008],
            [12.0, 154.4, 149.0, 155.0, 433008],
            [12.5, 154.4, 149.0, 155.0, 433008]
        ],
        index=pd.to_datetime(all_dates, format="%d-%m-%Y"),
        columns=pd.MultiIndex.from_tuples(
            [
                ("Close", "AD.AS"),
                ("High", "AD.AS"),
                ("Low", "AD.AS"),
                ("Open", "AD.AS"),
                ("Volume", "AD.AS"),
            ],
            names=["Price", "Ticker"],
        ),
    )

    data_cur_stock.index.name = "Date"

    data_exchange = [1.0, 1.0, 1.0, 1.0, 1.0]

    result = keep_track_of_value_stocks(
        tran_act,
        "AD.AS",
        5,
        all_dates,
        data_exchange,
        data_cur_stock,
    )

    expected = [0.0, 65.0, 67.5, 36.0, 37.5]
    np.testing.assert_array_equal(result, expected)