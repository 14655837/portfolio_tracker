import numpy as np
import pandas as pd
from datetime import datetime
import pytest
from portfolio_tracker.portfolio_files.time_functions import insert_all_dates_stock_df, find_start_date_port, find_num_dates

def test_insert_all_dates_stock_df_10():
    # 
    df_dates = [
        "02-01-2023", "03-01-2023", "04-01-2023", "05-01-2023", "06-01-2023", 
        "09-01-2023", "10-01-2023", "11-01-2023", "12-01-2023", "13-01-2023"
    ]

    data_cur_stock = pd.DataFrame(
        [
            [81.903768, 81.903768, 81.254176, 81.662491, 201270],
            [81.996564, 83.499898, 81.606813, 82.905983, 414342],
            [84.242272, 85.597126, 83.518447, 85.374413, 765973],
            [85.875531, 86.079688, 85.058908, 85.560013, 586993],
            [85.856969, 86.413764, 85.504338, 85.986893, 384049],
            [86.172496, 86.172496, 85.151716, 85.355873, 362283],
            [84.836187, 85.003224, 83.537010, 83.722610, 434879],
            [83.555585, 85.225950, 83.462789, 84.632042, 505179],
            [84.724835, 85.578577, 84.539234, 85.114586, 518858],
            [84.724831, 85.337296, 84.427876, 85.337296, 378350],
        ],
        index=pd.to_datetime(df_dates, format="%d-%m-%Y"),
        columns=pd.MultiIndex.from_tuples(
            [
                ("HEIA.AS", "Open"),
                ("HEIA.AS", "High"),
                ("HEIA.AS", "Low"),
                ("HEIA.AS", "Close"),
                ("HEIA.AS", "Volume"),
            ],
            names=["Ticker", "Price"],
        ),
    )

    data_cur_stock.index.name = "Date"

    all_dates = [
            "02-01-2023", "03-01-2023", "04-01-2023", "05-01-2023", "06-01-2023", 
            "07-01-2023", "08-01-2023", "09-01-2023", "10-01-2023", "11-01-2023", "12-01-2023", 
            "13-01-2023"
        ]

    result = insert_all_dates_stock_df(data_cur_stock, all_dates)
    result_dates = np.array(result.index)
    result_dates_same_format = all_dates = pd.to_datetime(result_dates).strftime("%d-%m-%Y").tolist()
    
    assert result_dates_same_format == all_dates

    expected_close = [81.662491, 82.905983, 85.374413, 85.560013, 85.986893, 85.986893, 85.986893, 85.355873, 83.722610,
        84.632042, 85.114586, 85.337296]

    assert all(np.array(result["HEIA.AS"]["Close"].values) == np.array(expected_close))

def test_insert_all_dates_stock_df_10_no_first_date():
    # 
    df_dates = [
        "02-01-2023", "03-01-2023", "04-01-2023", "05-01-2023", "06-01-2023", 
        "09-01-2023", "10-01-2023", "11-01-2023", "12-01-2023", "13-01-2023"
    ]

    data_cur_stock = pd.DataFrame(
        [
            [81.903768, 81.903768, 81.254176, 81.662491, 201270],
            [81.996564, 83.499898, 81.606813, 82.905983, 414342],
            [84.242272, 85.597126, 83.518447, 85.374413, 765973],
            [85.875531, 86.079688, 85.058908, 85.560013, 586993],
            [85.856969, 86.413764, 85.504338, 85.986893, 384049],
            [86.172496, 86.172496, 85.151716, 85.355873, 362283],
            [84.836187, 85.003224, 83.537010, 83.722610, 434879],
            [83.555585, 85.225950, 83.462789, 84.632042, 505179],
            [84.724835, 85.578577, 84.539234, 85.114586, 518858],
            [84.724831, 85.337296, 84.427876, 85.337296, 378350],
        ],
        index=pd.to_datetime(df_dates, format="%d-%m-%Y"),
        columns=pd.MultiIndex.from_tuples(
            [
                ("HEIA.AS", "Open"),
                ("HEIA.AS", "High"),
                ("HEIA.AS", "Low"),
                ("HEIA.AS", "Close"),
                ("HEIA.AS", "Volume"),
            ],
            names=["Ticker", "Price"],
        ),
    )

    data_cur_stock.index.name = "Date"

    all_dates = [
            "01-01-2023", "02-01-2023", "03-01-2023", "04-01-2023", "05-01-2023", "06-01-2023", 
            "07-01-2023", "08-01-2023", "09-01-2023", "10-01-2023", "11-01-2023", "12-01-2023", 
            "13-01-2023"
        ]

    result = insert_all_dates_stock_df(data_cur_stock, all_dates)
    result_dates = np.array(result.index)
    result_dates_same_format = all_dates = pd.to_datetime(result_dates).strftime("%d-%m-%Y").tolist()
    
    assert result_dates_same_format == all_dates

    expected_close = [81.662491, 81.662491, 82.905983, 85.374413, 85.560013, 85.986893, 85.986893, 85.986893, 85.355873, 83.722610,
        84.632042, 85.114586, 85.337296]

    assert all(np.array(result["HEIA.AS"]["Close"].values) == np.array(expected_close))

def test_insert_all_dates_stock_df_empty():
    df = pd.DataFrame()
    df_dates = []
    result = insert_all_dates_stock_df(df, df_dates)
    assert result.empty

def test_find_start_date_port_2():
    df = pd.DataFrame({
        "Product": ["HEIA.AS", "BFIT.AS"],
        "Datum": pd.to_datetime(["02-01-2024", "04-01-2024"], format="%d-%m-%Y"),
        "Aantal": [10, 10]
    })

    result = find_start_date_port(df)
    expected = pd.to_datetime(["02-01-2024"], format="%d-%m-%Y")
    assert (type(result) == pd.Timestamp)
    assert pd.to_datetime([result], format="%d-%m-%Y") == expected

def test_find_start_date_port_unordered_4():
    df = pd.DataFrame({
        "Product": ["HEIA.AS", "BFIT.AS", "HEIA.AS", "VISA"],
        "Datum": pd.to_datetime(["02-01-2025", "10-01-2024", "02-01-2024", "04-01-2024"], format="%d-%m-%Y"),
        "Aantal": [10, 10, 6, 8]
    })

    result = find_start_date_port(df)
    expected = pd.to_datetime(["02-01-2024"], format="%d-%m-%Y")
    assert (type(result) == pd.Timestamp)
    assert pd.to_datetime([result], format="%d-%m-%Y") == expected

def test_find_num_dates_10d():
    today = "02-03-2026"
    start_date = pd.to_datetime(["01-01-2026"], format="%d-%m-%Y")

    result = find_num_dates(today, start_date)
    expected = 61
    print(result, expected)

    assert result == expected

def test_find_num_dates_1d():
    today = "01-01-2026"
    start_date = pd.to_datetime(["01-01-2026"], format="%d-%m-%Y")

    result = find_num_dates(today, start_date)
    expected = 1
    print(result, expected)

    assert result == expected

if __name__ == "__main__":
    test_find_num_dates_1d()