import numpy as np
import pandas as pd
import pytest
from portfolio_tracker.portfolio_files.performance_if_etf import all_transactions_to_num_etf, insert_all_dates_etf, all_input_to_etf_nochange

def test_all_transactions_to_num_etf_two_buys():
    df = pd.DataFrame({
            "Product": ["BFIT.AS", "BFIT.AS"],
            "Datum": pd.to_datetime(["01-01-2024", "04-01-2024"], format="%d-%m-%Y"),
            "Waarde": [-200.0, -60.8],
            "Aantal": [10, 3]
        })
    data_etf = {"01-01-2024": 100.00, "02-01-2024": 101.00, "03-01-2024": 100.80, 
                "04-01-2024": 104.10, "05-01-2024": 108.45}
    all_dates = ["01-01-2024","02-01-2024", "03-01-2024", "04-01-2024", 
                "05-01-2024"]
    
    result = np.array(all_transactions_to_num_etf(df, data_etf, all_dates))
    expected = np.array([2, 2, 2, 2 + 60.8 / 104.10, 2 + 60.8 / 104.10])

    assert(len(result) == len(expected))
    np.testing.assert_allclose(result, expected, rtol=1e-5)

def test_all_transactions_to_num_etf_two_buys_one_sell():
    df = pd.DataFrame({
            "Product": ["BFIT.AS", "HEIA.AS", "BFIT.AS"],
            "Datum": pd.to_datetime(["01-01-2024",  "03-01-2024", "04-01-2024"], 
                                    format="%d-%m-%Y"),
            "Waarde": [-200.0, -80.8, 150],
            "Aantal": [10, 1, 7]
        })
    data_etf = {"01-01-2024": 100.00, "02-01-2024": 101.00, "03-01-2024": 100.80, 
                "04-01-2024": 104.10, "05-01-2024": 108.45}
    all_dates = ["01-01-2024","02-01-2024", "03-01-2024", "04-01-2024", 
                "05-01-2024"]
    
    result = np.array(all_transactions_to_num_etf(df, data_etf, all_dates))
    expected = np.array([2, 2, 2 + 80.8 / 100.8, 2 + 80.8 / 100.8 - 150 / 104.10, 
                         2 + 80.8 / 100.8 - 150 / 104.10])

    assert(len(result) == len(expected))
    np.testing.assert_allclose(result, expected, rtol=1e-5)

def test_insert_all_dates_etf_8days():
    data_etf = {"01-01-2024": 100.00, "02-01-2024": 101.00, "03-01-2024": 100.80, 
                    "04-01-2024": 104.10, "05-01-2024": 108.45, "08-01-2024": 109.11}
    all_days = ["01-01-2024","02-01-2024", "03-01-2024", "04-01-2024", 
                "05-01-2024", "06-01-2024", "07-01-2024", "08-01-2024"]

    result = insert_all_dates_etf(data_etf, all_days)
    expected = {"01-01-2024": 100.00, "02-01-2024": 101.00, 
                "03-01-2024": 100.80, "04-01-2024": 104.10, "05-01-2024": 108.45, 
                "06-01-2024": 108.45, "07-01-2024": 108.45, "08-01-2024": 109.11}

    assert result == expected

def test_insert_all_dates_etf_empty():
    data_etf = dict()
    all_days = []

    result = insert_all_dates_etf(data_etf, all_days)
    expected = dict()

    assert result == expected

def test_all_input_to_etf_nochange_short():
    df = pd.DataFrame({
            "Product": ["BFIT.AS", "BFIT.AS"],
            "Datum": pd.to_datetime(["01-01-2024", "04-01-2024"], format="%d-%m-%Y"),
            "Waarde": [-200.0, -60.8],
            "Aantal": [10, 3]
        })
    all_dates = ["01-01-2024","02-01-2024", "03-01-2024", "04-01-2024", 
                "05-01-2024"]

    result = all_input_to_etf_nochange(df, all_dates)
    expected = np.array([200, 200, 200, 260.8, 260.8])

    assert all(result == expected)

def test_all_input_to_etf_nochange_medium_with_neg():
    df = pd.DataFrame({
            "Product": ["BFIT.AS", "BFIT.AS", "BFIT.AS"],
            "Datum": pd.to_datetime(["01-01-2024", "04-01-2024", "08-01-2024"], format="%d-%m-%Y"),
            "Waarde": [-200.0, -60.8, 80.4],
            "Aantal": [10, 3, -4]
        })
    all_dates = ["01-01-2024","02-01-2024", "03-01-2024", "04-01-2024", 
                "05-01-2024", "06-01-2024", "07-01-2024", "08-01-2024",
                "09-01-2024", "10-01-2024"]

    result = all_input_to_etf_nochange(df, all_dates)
    expected = np.array([200, 200, 200, 260.8, 260.8, 260.8, 260.8, 180.4, 180.4, 180.4])

    assert all(result == expected)

def test_all_input_to_etf_nochange_long():
    df = pd.DataFrame({
            "Product": ["BFIT.AS", "BFIT.AS", "BFIT.AS", "HEIA.AS"],
            "Datum": pd.to_datetime(["08-01-2024", "15-01-2024", "02-02-2024", "04-02-2024"], 
                                    format="%d-%m-%Y"),
            "Waarde": [-200.0, -100.89, 80.4, -300.99],
            "Aantal": [10, 5, -4, 14]
        })
    all_dates = ["08-01-2024","09-01-2024", "10-01-2024", "11-01-2024", 
                "12-01-2024", "13-01-2024", "14-01-2024", "15-01-2024",
                "16-01-2024", "17-01-2024", "18-01-2024", "19-01-2024", 
                "20-01-2024", "21-01-2024", "22-01-2024", "23-01-2024", 
                "24-01-2024", "25-01-2024", "26-01-2024", "27-01-2024", 
                "28-01-2024", "29-01-2024", "30-01-2024", "31-01-2024", 
                "01-02-2024", "02-02-2024", "03-02-2024", "04-02-2024",
                "05-02-2024"]

    result = all_input_to_etf_nochange(df, all_dates)
    expected = np.array([200, 200, 200, 200, 200, 200, 200, 300.89, 300.89, 300.89, 
                300.89, 300.89, 300.89, 300.89, 300.89, 300.89, 300.89, 300.89, 
                300.89, 300.89, 300.89, 300.89, 300.89, 300.89, 300.89, 220.49, 
                220.49, 220.49 + 300.99, 220.49 + 300.99])

    np.testing.assert_allclose(result, expected, rtol=1e-9)

def test_all_input_to_etf_nochange_empty():
    df = pd.DataFrame()
    all_dates = []

    result = all_input_to_etf_nochange(df, all_dates)
    expected = np.array([])

    assert all(result == expected)

def test_all_input_to_etf_nochange_empty2():
    df = pd.DataFrame({
                "Product": [],
                "Datum": pd.to_datetime([], 
                                        format="%d-%m-%Y"),
                "Waarde": [],
                "Aantal": []
            })
    all_dates = []

    result = all_input_to_etf_nochange(df, all_dates)
    expected = np.array([])

    assert all(result == expected)
