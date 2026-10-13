import numpy as np
import pandas as pd
import yfinance as yf
import pytest
from portfolio_tracker.portfolio_files.positions import find_num_stock_pos, adjust_usd_to_euro, calc_cur_pos_sizes, remove_empty_pos_dict, sort_positions_dict, find_all_positions

def test_find_num_stock_pos_2_pos():
    df = pd.DataFrame({
                    "Product": ["BFIT.AS", "BFIT.AS"],
                    "Datum": pd.to_datetime(["02-01-2024", "04-01-2024"], format="%d-%m-%Y"),
                    "Aantal": [10, 3],
                    "Waarde": [-225, -82.5],
                    "Transactiekosten en/of kosten van derden EUR": [-1.00, -1.23],
                    "AutoFX Kosten": [0.0, 0.0]
            })

    result = find_num_stock_pos(df, "BFIT.AS")
    expected = 13

    assert result == expected

def test_find_num_stock_pos_1_neg():
    df = pd.DataFrame({
                    "Product": ["BFIT.AS", "BFIT.AS"],
                    "Datum": pd.to_datetime(["02-01-2024", "04-01-2024"], format="%d-%m-%Y"),
                    "Aantal": [10, -3],
                    "Waarde": [-225, 82.5],
                    "Transactiekosten en/of kosten van derden EUR": [-1.00, -1.23],
                    "AutoFX Kosten": [0.0, 0.0]
            })

    result = find_num_stock_pos(df, "BFIT.AS")
    expected = 7

    assert result == expected

def test_find_num_stock_pos_10_trans():
    df = pd.DataFrame({
                    "Product": ["BFIT.AS", "BFIT.AS", "HEIA.AS", "VISA", "BFIT.AS", 
                                "ADBE", "ASML.AS", "BFIT.AS", "BFIT.AS", "BFIT.AS"],
                    "Aantal": [10, -3, 5, 3, 3, 8, 2, 3, 3, -2],
                    "Waarde": [-225, 82.5, -33, -200, -50, -60, -80, -100, -80, 40],

            })

    result = find_num_stock_pos(df, "BFIT.AS")
    expected = 14

    assert result == expected

def test_find_num_stock_pos_empty():
    df = pd.DataFrame()
    result = find_num_stock_pos(df, "BFIT.AS")
    expected = 0

    assert result == expected

def test_find_num_stock_pos_not_relavent_pos():
    df = pd.DataFrame({
                    "Product": ["BFIT.AS", "BFIT.AS", "HEIA.AS", "VISA", "BFIT.AS", 
                                "ADBE", "ASML.AS", "BFIT.AS", "BFIT.AS", "BFIT.AS"],
                    "Aantal": [10, -3, 5, 3, 3, 8, 2, 3, 3, -2],
                    "Waarde": [-225, 82.5, -33, -200, -50, -60, -80, -100, -80, 40],

            })
    result = find_num_stock_pos(df, "AD.AS")
    expected = 0

    assert result == expected

def test_adjust_usd_to_euro_3dates():
    df = pd.DataFrame({
            "Product": ["BFIT.AS", "BFIT.AS", "HEIA.AS", "VISA", "BFIT.AS", 
                        "ADBE", "ASML.AS", "BFIT.AS", "BFIT.AS", "BFIT.AS"],
            "Aantal": [10, -3, 5, 3, 3, 8, 2, 3, 3, -2],
            "Waarde": [-225, 82.5, -33, -200, -50, -60, -80, -100, -80, 40],
            "Currency": ["EUR", "EUR", "EUR", "USD", "EUR", "USD", "EUR", "EUR", "EUR", "EUR"]
    })
    pos_dict = {"BFIT.AS": 400, "HEIA.AS": 200, "VISA": 100, "ADBE": 230, "ASML.AS": 200}
    usd_to_eur = 0.88

    result = adjust_usd_to_euro(pos_dict, df, usd_to_eur)
    expected = {"BFIT.AS": 400, "HEIA.AS": 200, "VISA": 100 * 0.88, "ADBE": 230 * 0.88, "ASML.AS": 200}

    assert result == pytest.approx(expected, rel=1e-6)

def test_adjust_usd_to_euro_empty_dict():
    df = pd.DataFrame({
            "Product": ["BFIT.AS", "BFIT.AS", "HEIA.AS", "VISA", "BFIT.AS", 
                        "ADBE", "ASML.AS", "BFIT.AS", "BFIT.AS", "BFIT.AS"],
            "Aantal": [10, -3, 5, 3, 3, 8, 2, 3, 3, -2],
            "Waarde": [-225, 82.5, -33, -200, -50, -60, -80, -100, -80, 40],
            "Currency": ["EUR", "EUR", "EUR", "USD", "EUR", "USD", "EUR", "EUR", "EUR", "EUR"]
    })
    pos_dict = dict()
    usd_to_eur = 0.88

    result = adjust_usd_to_euro(pos_dict, df, usd_to_eur)
    expected = dict()

    assert result == pytest.approx(expected, rel=1e-6)

def test_adjust_usd_to_euro_empty_df():
    df = pd.DataFrame()
    pos_dict = {"BFIT.AS": 400, "HEIA.AS": 200, "VISA": 100, "ADBE": 230, "ASML.AS": 200}
    usd_to_eur = 0.88

    result = adjust_usd_to_euro(pos_dict, df, usd_to_eur)
    expected = dict()

    assert result == pytest.approx(expected, rel=1e-6)

def test_calc_cur_pos_sizes_one_pos():
    #def calc_cur_pos_sizes(df_transactions: pd.core.frame.DataFrame, pos_names: list, start_date: str, end_date: str, usd_to_eur: float) -> dict:
    pass
    df = pd.DataFrame({
            "Product": ["BFIT.AS", "BFIT.AS"],
            "Datum": pd.to_datetime(["02-01-2024", "04-01-2024"], format="%d-%m-%Y"),
            "Aantal": [10, 3],
            "Waarde": [-225, -82.5],
            "Currency": ["EUR", "EUR"],
            "Transactiekosten en/of kosten van derden EUR": [-1.00, -1.23],
            "AutoFX Kosten": [0.0, 0.0]
    })
    pos_names = ["BFIT.AS"]
    start_date = "2024-01-02"
    end_date = "2024-01-05"
    usd_to_eur = 0.88

    result = calc_cur_pos_sizes(df, pos_names, start_date, end_date, usd_to_eur)

    end_value = yf.download("BFIT.AS", start = start_date, end = end_date, auto_adjust = True)['Close']["BFIT.AS"].iloc[-1]
    expected = {"BFIT.AS": end_value * 13}

    assert result == expected

def test_calc_cur_pos_sizes_two_pos_USD():
    #def calc_cur_pos_sizes(df_transactions: pd.core.frame.DataFrame, pos_names: list, start_date: str, end_date: str, usd_to_eur: float) -> dict:
    pass
    df = pd.DataFrame({
            "Product": ["AMZN", "MSFT"],
            "Datum": pd.to_datetime(["02-01-2024", "04-01-2024"], format="%d-%m-%Y"),
            "Aantal": [10, 3],
            "Waarde": [-225, -82.5],
            "Currency": ["USD", "USD"],
            "Transactiekosten en/of kosten van derden EUR": [-1.00, -1.23],
            "AutoFX Kosten": [0.0, 0.0]
    })
    pos_names = ["AMZN", "MSFT"]
    start_date = "2024-01-02"
    end_date = "2024-01-05"
    usd_to_eur = 0.88

    result = calc_cur_pos_sizes(df, pos_names, start_date, end_date, usd_to_eur)

    end_value_amzn = yf.download("AMZN", start = start_date, end = end_date, auto_adjust = True)['Close']["AMZN"].iloc[-1]
    end_value_msft = yf.download("MSFT", start = start_date, end = end_date, auto_adjust = True)['Close']["MSFT"].iloc[-1]
    expected = {"AMZN": end_value_amzn * 10 * 0.88, "MSFT": 3 * end_value_msft * 0.88}

    assert result == pytest.approx(expected, rel=1e-6)

def test_calc_cur_pos_sizes_two_pos_USD_one_Sell():
    df = pd.DataFrame({
            "Product": ["AMZN", "MSFT", "AMZN"],
            "Datum": pd.to_datetime(["02-01-2024", "04-01-2024", "05-01-2024"], format="%d-%m-%Y"),
            "Aantal": [10, 3, -3],
            "Waarde": [-225, -82.5, 44],
            "Currency": ["USD", "USD", "USD"],
            "Transactiekosten en/of kosten van derden EUR": [-1.00, -1.23, -1.11],
            "AutoFX Kosten": [0.0, 0.0, 0.0]
    })
    pos_names = ["AMZN", "MSFT"]
    start_date = "2024-01-02"
    end_date = "2024-01-06"
    usd_to_eur = 0.88

    result = calc_cur_pos_sizes(df, pos_names, start_date, end_date, usd_to_eur)

    end_value_amzn = yf.download("AMZN", start = start_date, end = end_date, auto_adjust = True)['Close']["AMZN"].iloc[-1]
    end_value_msft = yf.download("MSFT", start = start_date, end = end_date, auto_adjust = True)['Close']["MSFT"].iloc[-1]
    expected = {"AMZN": end_value_amzn * 7 * 0.88, "MSFT": 3 * end_value_msft * 0.88}

    assert result == pytest.approx(expected, rel=1e-6)

def test_remove_empty_pos_dict_five_pos_one_empty():
    pos_dict = {"AMZN": 200, "MSFT": 202, "BFIT.AS": 88, "ADBE": 0, "NFLX": 500}
    result = remove_empty_pos_dict(pos_dict)
    expected = {"AMZN": 200, "MSFT": 202, "BFIT.AS": 88, "NFLX": 500}

    assert len(result) == len(expected)
    assert result == expected

def test_remove_empty_pos_dict_five_pos_no_empty():
    pos_dict = {"AMZN": 200, "MSFT": 202, "BFIT.AS": 88, "ADBE": 20, "NFLX": 500}

    result = remove_empty_pos_dict(pos_dict)
    expected = {"AMZN": 200, "MSFT": 202, "BFIT.AS": 88, "ADBE": 20, "NFLX": 500}

    assert len(result) == len(expected)
    assert result == expected

def test_remove_empty_pos_dict_empty_dict():
    pos_dict = dict()

    result = remove_empty_pos_dict(pos_dict)
    expected = dict()

    assert len(result) == len(expected)
    assert result == expected

def test_sort_positions_dict_sorted():
    pos_dict = {"AMZN": 200, "MSFT": 202, "NFLX": 508.2}

    result = sort_positions_dict(pos_dict)
    expected = pos_dict

    assert result == expected

def test_sort_positions_dict_unsorted():
    pos_dict = {"NFLX": 508.2, "AMZN": 200, "MSFT": 202}

    result = sort_positions_dict(pos_dict)
    expected = {"AMZN": 200, "MSFT": 202, "NFLX": 508.2}

    assert result == expected

def test_sort_positions_dict_empty_dict():
    pos_dict = dict()

    result = sort_positions_dict(pos_dict)
    expected = dict()

    assert result == expected

def test_find_all_positions_3_transactions():
    df = pd.DataFrame({
            "Product": ["AMZN", "MSFT", "AMZN"],
            "Datum": pd.to_datetime(["02-01-2024", "04-01-2024", "05-01-2024"], format="%d-%m-%Y"),
            "Aantal": [10, 3, -3],
            "Waarde": [-225, -82.5, 44],
            "Currency": ["USD", "USD", "USD"],
            "Transactiekosten en/of kosten van derden EUR": [-1.00, -1.23, -1.11],
            "AutoFX Kosten": [0.0, 0.0, 0.0]
    })

    result = find_all_positions(df)
    expected = ["AMZN", "MSFT"]

    assert type(result) == type(expected)
    result_set = set(result)
    expected_set = set(expected)
    assert (result_set.union(expected_set) == result_set 
            and result_set.union(expected_set) == expected_set)


def test_find_all_positions_6_transactions():
    df = pd.DataFrame({
            "Product": ["AMZN", "MSFT", "AMZN", "BFIT.AS", "HEIA.AS", "MSFT"],
            "Aantal": [10, 3, -3, 8, 12, 55],
    })

    result = find_all_positions(df)
    expected = ["AMZN", "MSFT", "BFIT.AS", "HEIA.AS"]

    assert type(result) == type(expected)
    result_set = set(result)
    expected_set = set(expected)
    assert (result_set.union(expected_set) == result_set 
            and result_set.union(expected_set) == expected_set)

def test_find_all_positions_empty():
    df = pd.DataFrame({
            "Product": [],
            "Aantal": [],
    })

    result = find_all_positions(df)
    expected = []

    assert type(result) == type(expected)
    assert set(result) == set(expected)

def test_find_all_positions_empty_df():
    df = pd.DataFrame({})

    result = find_all_positions(df)
    expected = []

    assert type(result) == type(expected)
    assert set(result) == set(expected)