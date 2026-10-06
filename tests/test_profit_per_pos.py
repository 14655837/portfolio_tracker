import numpy as np
import pandas as pd
import pytest
from portfolio_tracker.portfolio_files.profits_per_pos import average_order_price, index_of_pos_transaction, make_dict_index_tran_per_pos

def test_index_of_pos_transaction_one():
    transactions = pd.DataFrame({
            "Product": ["BFIT.AS", "BFIT.AS"],
            "Datum": pd.to_datetime(["02-01-2024", "04-01-2024"], format="%d-%m-%Y"),
            "Aantal": [10, 3],
            "Waarde": ["-225", "-82.5"]
    })

    result = index_of_pos_transaction(transactions, "BFIT.AS")
    expected = [0, 1]

    assert result == expected

def test_index_of_pos_transaction_five():
    transactions = pd.DataFrame({
            "Product": ["HEIA.AS", "BFIT.AS", "VISA", "MSFT", "ASML", "KLM", "APPL", "BFIT.AS"],
            "Aantal": [10, 3, 3, 8, 5, 10, 20, -50]
    })

    result = index_of_pos_transaction(transactions, "BFIT.AS")
    expected = [1, 7]

    assert result == expected

def test_index_of_pos_transaction_empty():
    df = pd.DataFrame()

    result = index_of_pos_transaction(df, "BFIT")
    expected = []

    assert result == expected

def test_make_dict_index_tran_per_pos_seven():
    transactions = pd.DataFrame({
                "Product": ["HEIA.AS", "BFIT.AS", "VISA", "MSFT", "ASML", "KLM", "APPL", "BFIT.AS", "ASML"],
                "Aantal": [10, 3, 3, 8, 5, 10, 20, -50, 4]
        })
    all_positions = ["KLM", "ASML", "HEIA.AS", "BFIT.AS", "VISA", "MSFT", "APPL"]

    result = make_dict_index_tran_per_pos(transactions, all_positions)
    expected = {"KLM": [5], "ASML": [4, 8], "HEIA.AS": [0], "BFIT.AS": [1, 7], "VISA": [2],
                "MSFT": [3], "APPL": [6]}

    assert result == expected

def test_make_dict_index_tran_per_pos_empty():
    df = pd.DataFrame()
    all_positions = ["BFIT.AS", "HEIA.AS", "VISA"]

    result = make_dict_index_tran_per_pos(df, all_positions)
    expected = {"BFIT.AS": [], "HEIA.AS": [], "VISA": []}

    assert result == expected

def test_make_dict_index_tran_per_pos_empty2():
    df = pd.DataFrame()
    all_positions = []

    result = make_dict_index_tran_per_pos(df, all_positions)
    expected = dict()

    assert result == expected

def test_make_dict_index_tran_per_pos_empty2():
    df = pd.DataFrame({
                    "Product": ["HEIA.AS", "BFIT.AS", "VISA", "MSFT", "ASML", "KLM", "APPL", "BFIT.AS", "ASML"],
                    "Aantal": [10, 3, 3, 8, 5, 10, 20, -50, 4]
            })
    all_positions = []

    result = make_dict_index_tran_per_pos(df, all_positions)
    expected = dict()

    assert result == expected

def test_avg_order_price_one():
    transactions = pd.DataFrame({
        "Product": ["BFIT.AS", "BFIT.AS"],
        "Datum": pd.to_datetime(["02-01-2024", "04-01-2024"], format="%d-%m-%Y"),
        "Aantal": [10, 3],
        "Waarde": ["-225", "-82.5"]
    })

    index_per_pos = {"BFIT.AS": [0, 1]}

    expected_total_price = {"BFIT.AS": 307.5}
    expected_avg_price = {"BFIT.AS": 307.5 / 13}
    result_avg, result_total = average_order_price(transactions, index_per_pos)

    assert result_avg == pytest.approx(expected_avg_price, rel=1e-3)
    assert expected_total_price == result_total

def test_avg_order_price_two():
    transactions = pd.DataFrame({
        "Product": ["BFIT.AS", "HEIA.AS", "HEIA.AS", "BFIT.AS"],
        "Datum": pd.to_datetime(["02-01-2024", "04-01-2024", "05-01-2024", "09-01-2024"], format="%d-%m-%Y"),
        "Aantal": [5, 5, 10, 10],
        "Waarde": ["-103", "-400", "-607.5", "-308"]
    })

    index_per_pos = {"BFIT.AS": [0, 3], "HEIA.AS": [1, 2]}

    expected_total_price = {"BFIT.AS": 411.0, "HEIA.AS": 1007.5}
    expected_avg_price = {"BFIT.AS": 411.0 / 15, "HEIA.AS": 1007.5 / 15}
    result_avg, result_total = average_order_price(transactions, index_per_pos)

    assert result_avg == pytest.approx(expected_avg_price, rel=1e-3)
    assert expected_total_price == pytest.approx(result_total, rel=1e-3)

def test_avg_order_price_two_neg():
    transactions = pd.DataFrame({
        "Product": ["BFIT.AS", "HEIA.AS", "HEIA.AS", "BFIT.AS"],
        "Datum": pd.to_datetime(["02-01-2024", "04-01-2024", "05-01-2024", "09-01-2024"], format="%d-%m-%Y"),
        "Aantal": [5, 5, -2, -2],
        "Waarde": ["-103", "-400", "288.53", "50"]
    })

    index_per_pos = {"BFIT.AS": [0, 3], "HEIA.AS": [1, 2]}

    expected_total_price = {"BFIT.AS": 103 /5 * 3, "HEIA.AS": 400 / 5 * 3}
    expected_avg_price = {"BFIT.AS": 103 / 5, "HEIA.AS": 400 / 5}
    result_avg, result_total = average_order_price(transactions, index_per_pos)

    assert expected_avg_price == pytest.approx(result_avg, rel=1e-3)
    assert result_total == pytest.approx(expected_total_price, rel=1e-3)

def test_avg_order_price_none():
    transactions = pd.DataFrame({
        "Product": [],
        "Datum": pd.to_datetime([], format="%d-%m-%Y"),
        "Aantal": [],
        "Waarde": []
    })

    index_per_pos = dict()

    expected_total_price = dict()
    expected_avg_price = dict()
    result_avg, result_total = average_order_price(transactions, index_per_pos)

    assert result_avg == pytest.approx(expected_avg_price, rel=1e-3)
    assert expected_total_price == result_total