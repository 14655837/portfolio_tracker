import numpy as np
import pandas as pd
import pytest
from portfolio_tracker.portfolio_files.taken_profits import calc_profit_pos, calc_profit_total, calc_tranasaction_costs

def test_calc_profit_pos_2row():
    df = pd.DataFrame({
                    "Product": ["BFIT.AS", "BFIT.AS"],
                    "Datum": pd.to_datetime(["02-01-2024", "04-01-2024"], format="%d-%m-%Y"),
                    "Aantal": [10, -3],
                    "Waarde": [-225, 82.5],
                    "Transactiekosten en/of kosten van derden EUR": [-1.00, -1.23],
                    "AutoFX Kosten": [0.0, 0.0]
            })

    result = calc_profit_pos(df, "BFIT.AS")
    expected = (82.5 / 3 - 225 / 10) * 3

    assert result == expected

def test_calc_profit_pos_double_sell():
    df = pd.DataFrame({
                    "Product": ["BFIT.AS", "ADBE", "BFIT.AS", "HEIA.AS", "BFIT.AS", "HEIA.AS"],
                    "Datum": pd.to_datetime(["02-01-2024", "04-01-2024", "06-01-2024", 
                                "06-01-2024", "04-01-2025", "04-05-2026"], format="%d-%m-%Y"),
                    "Aantal": [10, 3, -3, 4, -3, -4],
                    "Waarde": [-250, -82.5, 82.5, -82.5, 85.5, 82.5],
                    "Transactiekosten en/of kosten van derden EUR": [-1.00, -1.23, -2.12, -1.00, -1.00, -1.00],
                    "AutoFX Kosten": [0.0, 0.0, -0.15, 0.0, -0.22, -0.42]
            })

    result = calc_profit_pos(df, "BFIT.AS")
    expected = (82.5 / 3 - 250 / 10) * 3 + (85.5 / 3 - 175 / 7) * 3

    assert result == expected

def test_calc_profit_pos_double_buy_double_sell():
    df = pd.DataFrame({
                    "Product": ["BFIT.AS", "BFIT.AS", "BFIT.AS", "HEIA.AS", "BFIT.AS", "HEIA.AS"],
                    "Datum": pd.to_datetime(["02-01-2024", "04-01-2024", "06-01-2024", 
                                "06-01-2024", "04-01-2025", "04-05-2026"], format="%d-%m-%Y"),
                    "Aantal": [6, 4, -3, 4, -3, -4],
                    "Waarde": [-250, -200, 82.5, -82.5, 85.5, 82.5],
                    "Transactiekosten en/of kosten van derden EUR": [-1.00, -1.23, -2.12, -1.00, -1.00, -1.00],
                    "AutoFX Kosten": [0.0, 0.0, -0.15, 0.0, -0.22, -0.42]
            })

    result = calc_profit_pos(df, "BFIT.AS")
    expected = (82.5 / 3 - 450 / 10) * 3 + (85.5 / 3 - 315 / 7) * 3

    assert result == expected

def test_calc_profit_pos_no_sell():
    df = pd.DataFrame({
                    "Product": ["BFIT.AS", "BFIT.AS", "BFIT.AS", "HEIA.AS", "BFIT.AS", "HEIA.AS"],
                    "Datum": pd.to_datetime(["02-01-2024", "04-01-2024", "06-01-2024", 
                                "06-01-2024", "04-01-2025", "04-05-2026"], format="%d-%m-%Y"),
                    "Aantal": [6, 4, -3, 4, -3, -4],
                    "Waarde": [-250, -200, 82.5, -82.5, 85.5, 82.5],
                    "Transactiekosten en/of kosten van derden EUR": [-1.00, -1.23, -2.12, -1.00, -1.00, -1.00],
                    "AutoFX Kosten": [0.0, 0.0, -0.15, 0.0, -0.22, -0.42]
            })

    result = calc_profit_pos(df, "HEIA.AS")
    expected = 0

    assert result == expected

def test_calc_profit_total_6row_2sell(): 
    df = pd.DataFrame({
        "Product": ["BFIT.AS", "ADBE", "VISA", "HEIA.AS", "BFIT.AS", "HEIA.AS"],
        "Datum": pd.to_datetime(["02-01-2024", "04-01-2024", "06-01-2024", 
                    "06-01-2024", "04-01-2025", "04-05-2026"], format="%d-%m-%Y"),
        "Aantal": [6, 4, 3, 4, -3, -4],
        "Waarde": [-250, -200, -82.5, -85.5, 85.5, 82.5],
        "Transactiekosten en/of kosten van derden EUR": [-1.00, -1.23, -2.12, -1.00, -1.00, -1.00],
        "AutoFX Kosten": [0.0, 0.0, -0.15, 0.0, -0.22, -0.42]
    })

    all_positions = ["HEIA.AS", "ADBE", "BFIT.AS", "VISA"]
    result = calc_profit_total(df, all_positions)
    expected = (85.5 / 3 - 250 / 6) * 3 + (82.5 / 4 - 85.5 / 4) * 4

    assert round(result, 2) == round(expected, 2)

def test_calc_profit_total_no_sell():
    df = pd.DataFrame({
            "Product": ["BFIT.AS", "BFIT.AS"],
            "Datum": pd.to_datetime(["02-01-2024", "04-01-2024"], format="%d-%m-%Y"),
            "Aantal": [10, 3],
            "Waarde": [-225, -82.5],
            "Transactiekosten en/of kosten van derden EUR": [-1.00, -1.23],
            "AutoFX Kosten": [0.0, 0.0]
    })

    all_positions = ["BFIT.AS"]
    result = calc_profit_total(df, all_positions)
    expected = 0.0

    assert result == expected

def test_calc_tranasaction_costs_2row():
    df = pd.DataFrame({
                "Product": ["BFIT.AS", "BFIT.AS"],
                "Datum": pd.to_datetime(["02-01-2024", "04-01-2024"], format="%d-%m-%Y"),
                "Aantal": [10, 3],
                "Waarde": [-225, -82.5],
                "Transactiekosten en/of kosten van derden EUR": [-1.00, -1.23],
                "AutoFX Kosten": [0.0, 0.0]
        })

    result = calc_tranasaction_costs(df)
    expected = -2.23

    assert result == expected

def test_calc_tranasaction_costs_6row():
    df = pd.DataFrame({
                "Product": ["BFIT.AS", "BFIT.AS", "ADBE", "VISA", "HEIA.AS", "HEIA.AS"],
                "Datum": pd.to_datetime(["02-01-2024", "04-01-2024", "06-01-2024", 
                            "06-01-2024", "04-01-2025", "04-05-2026"], format="%d-%m-%Y"),
                "Aantal": [10, 3, 8, 4, 2, -4],
                "Waarde": [-225, -82.5, -82.5, -82.5, -82.5, 82.5],
                "Transactiekosten en/of kosten van derden EUR": [-1.00, -1.23, -2.12, -1.00, -1.00, -1.00],
                "AutoFX Kosten": [0.0, 0.0, -0.15, 0.0, -0.22, -0.42]
        })

    result = calc_tranasaction_costs(df)
    expected = -8.14

    assert result == expected