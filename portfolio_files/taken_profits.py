import pandas as pd

from .get_portfolio import create_df
from .positions import find_all_positions

def calc_profit_pos(df, pos_name: str) -> float:
    """Calculates the realized profit or loss on a position, if
    anything has sold"""
    df_pos = df[df['Product'] == pos_name]
    if len(df_pos) == 0:
        return 0.0

    # varibles to keep track of things
    total_value_buy = 0.0
    num_stocks = 0
    taken_profit = 0.0

    for i, _ in df_pos.sort_values(["Datum"]).iterrows():
        num_transaction = df_pos['Aantal'][i]
        print(num_transaction, df_pos['Waarde'][i])
        if num_transaction > 0:
            total_value_buy += -(df_pos['Waarde'][i])
            num_stocks += num_transaction
        elif num_transaction < 0:
            if num_stocks == 0:
                print("Error in num_stocks calc_profit_pos")
                return
            avg_order = total_value_buy / num_stocks

            # num transactions are a negative values. To substract it with the average order
            # it has to be cobverted to a positive
            taken_profit += (df_pos['Waarde'][i] - avg_order * (- num_transaction))
            num_stocks += num_transaction
            total_value_buy += avg_order * num_transaction
    
    assert(num_stocks >= 0 and total_value_buy >= 0)
    return taken_profit

def calc_profit_total(df, all_positions) -> float:
    all_profits = [calc_profit_pos(df, pos) for pos in all_positions]
    total_profit = sum(all_profits)
    return total_profit

# Result of calc_profit_total is pretty close:
#   It gives 794 (at 1-12-2025), where in reality it's 630.67, but that includes the minus 192,95 of Multiplan
#   Overview: Realitly  Portofolio
#   Zalando:  +€36.16    36.16
#   Alibaba: +€129.93    129.89
#   Ahold:   +€87.67     87.67
#   BTI:     +259.36     259.5
#   VUSA:    €313.92     281.45
#   Only mistake at VUSA (can be a mistake in getquin by me), so code appears to be correct

def calc_tranasaction_costs(df: pd.DataFrame) -> float:
    """Calculates the made costs from transactions, like the transaction cost
    itself and the aut_fx costs. It returns a flaot, which is always negative (or 0)"""
    column_transact = df["Transactiekosten en/of kosten van derden EUR"]
    column_transact = column_transact.fillna(0)
    transaction_costs = sum(column_transact)
    autofx_cost = sum(df["AutoFX Kosten"])
    
    assert(transaction_costs <= 0 and autofx_cost <= 0)
    return transaction_costs + autofx_cost

if __name__ == '__main__':
    print("Running profits.py")
    print("________________________")
    transaction_data = create_df(r"C:\Users\Mikev\Personal\Nuttig\Beleggen\transactions\Transactions_10-9-26.csv")
    all_positions = find_all_positions(transaction_data)
    for pos in all_positions:
        print(pos, calc_profit_pos(transaction_data, pos))

    total_profit = calc_profit_total(transaction_data, all_positions)
    print(f"total taken profit/lose of my portfolio = {total_profit}")
    print(f"total taken profit/lose of my portfolio minus multiplan = {total_profit - 192.81}")