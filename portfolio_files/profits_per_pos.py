import numpy as np
import pandas as pd
import yfinance as yf
# The following is only used for tests, so not dependend on
from .get_portfolio import create_df
from .time_functions import find_num_dates, find_all_dates, find_start_date_port, find_today, find_tommorow
from .currency import find_all_eur_usd, give_ticker_eur_usd, decide_usd_eur
from .positions import find_all_positions, give_sorted_pos_dict

def index_of_pos_transaction(df, pos) -> list[int]:
    """"""
    if len(df) == 0:
        return []
    
    return list(np.where(np.array(df['Product']) == pos)[0])

def make_dict_index_tran_per_pos(df: pd.core.frame.DataFrame, all_positions: list) -> dict:
    i_trans_df_per_pod = {pos: index_of_pos_transaction(df, pos) for pos in all_positions}
    return i_trans_df_per_pod

def average_order_price(df, index_per_pos: dict):
    """Calculates the average buy price per position (in euros), and the total buys price to be 
    able to compare the current price with it and see the profit/lose per positon"""
    indexes = list(index_per_pos.values())
    pos = list(index_per_pos.keys())
    order_price_dict = dict()
    total_buy_price = dict()

    for i in range(len(index_per_pos)):
        pos_transactions = [] #list with tuples
        neg_transactions = [] #list with tuples

        for j in indexes[i]:
            # The minus before df['Waarde] is there because the
            # Waarde is about the value of the bank account in deGiro, not the position 
            change = -float(df['Waarde'][j])
            num_stock = df['Aantal'][j]
            if change > 0:
                pos_transactions.append((change, num_stock))
            else:
                neg_transactions.append((change, num_stock))
        num_bought_stocks = sum([trans[1] for trans in pos_transactions])
        avg_stock_price = sum([trans[0] for trans in pos_transactions]) / num_bought_stocks if num_bought_stocks != 0 else 0
        # num_sold_stocks is changed to pos, to make it more natural to work with
        #   originally it was minus, because the change of number of stock was negative, since it was sold
        num_sold_stocks = -sum([trans[1] for trans in neg_transactions])

        order_price_dict[pos[i]] = avg_stock_price
        total_buy_price[pos[i]] = (num_bought_stocks - num_sold_stocks) * avg_stock_price

    return order_price_dict, total_buy_price

def print_profit(current_price: float, total_buy, name: str) -> None:
    """"""
    profit = current_price - total_buy
    if total_buy == 0:
        procentual = 0
    else:
        procentual = profit / total_buy * 100
    print(f"Profit {name} = € {profit:.2f}")
    print(f"Procentual profit {name} = {procentual:.2f} %")
    print("-------------------------------------------------")

def print_all_profits(pos_dict_sorted: dict, total_buy_price: dict, all_positions: list) -> None:
    """"""
    print("Profits in euros:")
    for pos in all_positions:
        print_profit(pos_dict_sorted[pos], total_buy_price[pos], pos)
    return

def prepare_insights(df):
    all_positions = find_all_positions(df)
    today = find_today()
    tomorrow = find_tommorow()
    ticker_uds_eur = give_ticker_eur_usd()
    usd_eur = decide_usd_eur(ticker_uds_eur)
    sorted_pos_dict = give_sorted_pos_dict(df, all_positions, start_date = today, end_date = tomorrow, usd_to_eur = usd_eur)

    transaction_per_pos = make_dict_index_tran_per_pos(df, all_positions)
    _, total_buy_price = average_order_price(df, transaction_per_pos)
    return sorted_pos_dict, total_buy_price

def give_insights(pos_dict_sorted: dict, total_buy_price: dict):
    """Gives a dict with all the positions and its profit in percentages"""
    df = pd.DataFrame()
    df['Positions'] = list(pos_dict_sorted.keys())
    df['Profit'] = [pos_dict_sorted[pos] - total_buy_price[pos] for pos in df['Positions']]
    df['Procentual profit'] = [df['Profit'][df['Positions'] == pos].item() / total_buy_price[pos] if total_buy_price[pos] > 0 else 0 for pos in df['Positions']]
    df['Procentual profit'] = df['Procentual profit'] * 100
    return df

if __name__ == '__main__':
    print("Running profits_per_pos.py")
    print("___________________________")

    df = create_df(r"C:\Users\Mikev\Personal\Nuttig\Beleggen\transactions\Transactions_10-9-26.csv")
    all_positions = find_all_positions(df)
    today = find_today()
    tomorrow = find_tommorow()
    ticker_uds_eur = give_ticker_eur_usd()
    usd_eur = decide_usd_eur(ticker_uds_eur)
    sorted_pos_dict = give_sorted_pos_dict(df, all_positions, start_date = today, end_date = tomorrow, usd_to_eur = usd_eur)

    transaction_per_pos = make_dict_index_tran_per_pos(df, all_positions)
    order_price_dict, total_buy_price = average_order_price(df, transaction_per_pos)
    print_all_profits(sorted_pos_dict, total_buy_price, all_positions)

    # print("Profits in euros:")
    # print_profit(pos_dict_sorted['BABA'], total_buy_price['BABA'], "Alibaba")
    # print_profit(pos_dict_sorted['AMZN'], total_buy_price['AMZN'], "Amazon")
    # print_profit(pos_dict_sorted['BFIT.AS'], total_buy_price['BFIT.AS'], "Basic Fit")
    # print_profit(pos_dict_sorted['HEIA.AS'], total_buy_price['HEIA.AS'], "Heineken")
    # print_profit(pos_dict_sorted['MSFT'], total_buy_price['MSFT'], "Microsoft")
    # print_profit(pos_dict_sorted['O'], total_buy_price['O'], "Realty Income")
    # print_profit(pos_dict_sorted['VICI'], total_buy_price['VICI'], "Vici")
    # print_profit(pos_dict_sorted['VUSA.AS'], total_buy_price['VUSA.AS'], "S&P 500")
    # print_profit(pos_dict_sorted['VWRL.AS'], total_buy_price['VWRL.AS'], "Wanguard All wordl")
    # print_profit(pos_dict_sorted['FXC.AS'], total_buy_price['FXC.AS'], "China ETF")
