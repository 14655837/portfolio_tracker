import numpy as np
import pandas as pd
import yfinance as yf
from .time_functions import date_with_time_to_str, insert_all_dates_stock_df, find_today
# The following is only used for tests, so not dependend on
from .get_portfolio import create_df
from .time_functions import find_num_dates, find_all_dates, find_start_date_port
from .currency import find_all_eur_usd, give_ticker_eur_usd
from .positions import find_all_positions

# TODO: to make faster, make some sort of datastructure (dict with np.arrays) of the dates (in a seperate list) and a np.array with 
#   the number of stocks per position and also a np.array with the yf finance close of all dates. Those can be multiplied by each other,
#   and then the different positions can be + each other. Will probably be faster then current
#   The datasturcture should be made sepreatly, so it can also be used for other functions, so the yf. doesn't need to be
#   downloaded more often (longest part of this), and can then be saved.

def keep_track_of_num_stocks(tran_act: pd.core.frame.DataFrame, stock_name: str, num_dates: int, all_dates: list) -> np.array:
    """"""
    required_columns = {'Product', 'Datum', 'Aantal'}
    missing_columns = required_columns - set(tran_act.columns)
    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )
    
    transaction_cur_stock = tran_act[tran_act['Product'] == stock_name]
    if len(transaction_cur_stock) == 0:
        return np.array([0 for _ in range(num_dates)])

    if stock_name == "VUSA.AS":
        # print(transaction_cur_stock["Datum"], transaction_cur_stock["Aantal"], transaction_cur_stock["Waarde"])
        pass
    track_list_num = [0]

    all_dates = pd.to_datetime(all_dates, format="%d-%m-%Y")
    for date in all_dates:
        transaction = transaction_cur_stock[
            transaction_cur_stock["Datum"] == date
        ]
        if stock_name == "VUSA.AS" and sum(transaction['Aantal']) != 0:
            print(sum(transaction['Aantal']))
        track_list_num.append(track_list_num[-1] + sum(transaction['Aantal']))
    
    track_list_num = track_list_num[1:]

    assert(len(track_list_num) == num_dates)

    return np.array(track_list_num)

def keep_track_of_value_stocks(tran_act: pd.core.frame.DataFrame, stock_name: str, num_dates: int, all_dates: list, 
                               data_exchange: list, data_cur_stock: pd.core.frame.DataFrame) -> list:
    """
    This function keeps for a given stock (stock_name) track of the value in the portofolio

    tran_act is the df of the transactions, form the function create_df of get_portfolio
    stock_name is a name in the tran_act df, and is the abbrevation of a stock name.
    num_dates is the amount of dates since the start date
    all_dates is a list of all the dates since the start date
    data_exchange is a list of the eur_usd
    data_cur_stock is the date of the stock it's value
    """
    track_list_num = keep_track_of_num_stocks(tran_act, stock_name, num_dates, all_dates)
    print(stock_name, track_list_num[-1])
    dates_stock_trading = [date_with_time_to_str(str(string)) for string in list(data_cur_stock.index)]
    close_cur_stock = data_cur_stock['Close'][stock_name].values
    track_list_value = [0]

    j = 0
    for i in range(num_dates):
        if all_dates[i] in dates_stock_trading:
            # TODO: check if close_cur_stock is the correct_date for j
            track_list_value.append(track_list_num[i] * close_cur_stock[j])
            j += 1
        else:
            track_list_value.append(track_list_value[-1])
    track_list_value = track_list_value[1:]

    #if currency is USD< change it to euros to have the a consistent currency
    currency_cur_stock = tran_act[tran_act['Product'] == stock_name]['Currency'].values[0]
    if currency_cur_stock == 'USD':
        track_list_value = [track_list_value[i] / data_exchange[i] for i in range(len(track_list_value))]
    
    assert(len(data_exchange) == num_dates)
    assert(len(track_list_value) == num_dates)
        
    return track_list_value

# TODO: keep_track_of_original_input2 appears to be better than keep_track_of_original_input. Check this!
# SO currently is keep_track_of_input not used, but 2 is.

# def keep_track_of_original_input(tran_act: pd.core.frame.DataFrame, stock_name: str, num_dates: int, all_dates: list) -> list:
#     """"""
#     df_cur_stock = tran_act[tran_act['Product'] == stock_name]

#     track = [0]
#     i_df_cur_stock = 0
#     buy_price = 0
#     track_num_stocks = 0

#     dates = df_cur_stock["Datum"].dt.strftime("%d-%m-%Y").tolist()
#     for i in range(num_dates):
#         if all_dates[i] in dates:
#             num_stocks = df_cur_stock['Aantal'].values[i_df_cur_stock]

#             if num_stocks >= 0:
#                 value_of_buy = -df_cur_stock['Waarde'].values[i_df_cur_stock]

#                 track.append(track[-1] + value_of_buy)
#                 buy_price += value_of_buy
#                 track_num_stocks += num_stocks
#             else:
#                 avg_transaction = buy_price / track_num_stocks
#                 initial_value_sold = -(avg_transaction * num_stocks)

#                 track.append(track[-1] - initial_value_sold)
#                 track_num_stocks -= num_stocks
#                 buy_price -= initial_value_sold
#             i_df_cur_stock += 1
#         else:
#             track.append(track[-1])
#     track = track[1:]

#     #tests
#     assert(len(track) == num_dates)
#     assert(track[-1] >= 0)

#     return track

def keep_track_of_original_input(tran_act: pd.core.frame.DataFrame, stock_name: str, 
                                  num_dates: int, all_dates: list, 
                                  eurusd_data: list, data_cur_stock: pd.core.frame.DataFrame) -> list:
    df_cur_stock = tran_act[tran_act['Product'] == stock_name]
    data_cur_stock = insert_all_dates_stock_df(data_cur_stock, all_dates)
    dates_stock_trading = [date_with_time_to_str(str(string)) for string in list(data_cur_stock.index)]
    close_cur_stock = data_cur_stock['Close'][stock_name].values

    track_list_value = [0]
    prev_num_stock = 0
    buy_price = 0

    assert(len(dates_stock_trading) == num_dates)

    dates = df_cur_stock["Datum"].dt.strftime("%d-%m-%Y").tolist()
    for i in range(num_dates):
        if dates_stock_trading[i] in dates:
            change_in_num = sum(df_cur_stock[np.array(dates) == dates_stock_trading[i]]['Aantal'])
            if change_in_num > 0:
                #value_of_buy = -sum(df_cur_stock[df_cur_stock["Datum"] == dates_stock_trading[i]]["Waarde"])#change_in_num * close_cur_stock[i]
                value_of_buy = -sum(
                    df_cur_stock[
                        np.array(dates) == dates_stock_trading[i]
                    ]["Waarde"]
                )
                track_list_value.append(track_list_value[-1] + value_of_buy)
                buy_price += value_of_buy
            elif change_in_num == 0:
                track_list_value.append(track_list_value[-1])
            else:
                if prev_num_stock == 0:
                    print("Shouldn't be able to sell!")
                    avg_transaction = 0
                else:
                    avg_transaction = buy_price / prev_num_stock
                initial_value_sold = -(avg_transaction * change_in_num)
                track_list_value.append(track_list_value[-1] - initial_value_sold)
                buy_price -= initial_value_sold
            prev_num_stock += change_in_num 
        else:
            track_list_value.append(track_list_value[-1])

    track_list_value = track_list_value[1:]

    #if currency is USD< change it to euros to have the a consistent currency
    # currency_cur_stock = df_cur_stock['Currency'].values[0]
    # if currency_cur_stock == 'USD':
    #     track_list_value = [track_list_value[i] / eurusd_data[i] for i in range(len(track_list_value))]
    
    assert(len(eurusd_data) == num_dates)
    assert(len(track_list_value) == num_dates)
        
    return track_list_value
    
def portfolio_input_and_value(df: pd.core.frame.DataFrame, all_positions: int, num_dates: int, all_dates: list, 
                              eurusd_data: list, start_date: str) -> np.array:
    """"""
    all_values_all_stocks = []
    original_input = []

    today = find_today()

    for stock in all_positions:
        data_cur_stock = yf.download(stock, start = start_date, end = today, auto_adjust = True)
        all_values_all_stocks += [keep_track_of_value_stocks(df, stock, num_dates, all_dates, eurusd_data, data_cur_stock)]
        original_input += [keep_track_of_original_input(df, stock, num_dates, all_dates, eurusd_data, data_cur_stock)]
    all_values_all_stocks = np.array(all_values_all_stocks)
    original_input = np.array(original_input)
    return all_values_all_stocks, original_input

def avg_array_axis0(some_array: np.array) -> np.array:
    """Assumes an array with multiple lists inside that are averaged on every index
    """
    return some_array.sum(axis = 0)

if __name__ == '__main__':
    print("Running performance.py")
    print("_______________________")

    df = create_df(r"C:\Users\Mikev\Personal\Nuttig\Beleggen\transactions\Transactions_10-9-26.csv")
    all_positons = find_all_positions(df)
    today = find_today()
    start_date = find_start_date_port(df)
    num_dates = find_num_dates(today, start_date)
    all_dates = find_all_dates(num_dates, start_date)
    ticker_currency = give_ticker_eur_usd()
    eurusd_data = find_all_eur_usd(ticker_currency, num_dates, start_date)

    cur_stock = "VUSA.AS"
    data_cur_stock = yf.download(cur_stock, start = start_date, end = today, auto_adjust = False)
    num_stocks = keep_track_of_num_stocks(df, cur_stock, num_dates, all_dates)
    print(num_stocks)
    org_input = keep_track_of_value_stocks(df, cur_stock, num_dates, all_dates, eurusd_data, data_cur_stock)
    print(org_input[-5:])
    # all_positons = find_all_positions(df)
    all_values_all_stocks, invested_amount_all_stocks = portfolio_input_and_value(df, all_positons, num_dates, all_dates, eurusd_data, start_date)
    averages_initial = avg_array_axis0(invested_amount_all_stocks)
    averages = avg_array_axis0(all_values_all_stocks)
    print(averages[-5:], len(averages), averages_initial[-5:], len(averages_initial))

    import matplotlib.pyplot as plt

    plt.plot(np.array(averages) - averages_initial)
    plt.show()
