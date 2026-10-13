import numpy as np
import pandas as pd
import pytest
from portfolio_tracker.portfolio_files.performance_if_etf import all_transactions_to_num_etf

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