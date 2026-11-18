import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
import yfinance as yf
from .positions import remove_empty_pos_dict
# The following imports is just for testing, so it's not depended
from .get_portfolio import create_df, create_df_from_db
from .time_functions import find_today, find_tommorow
from .currency import give_ticker_eur_usd, decide_usd_eur
from .positions import find_all_positions, calc_cur_pos_sizes, sort_positions_dict

PROJECT_DIR = str(Path(__file__).resolve().parent.parent)

def pie_plot_all(position_dict_sorted: dict) -> None:
    """Puts all the positions in a pie plot, the size of the slices are the reletive amount
    of money in each position. 
    
    precondition: a ordered dictionary with positions (str) and their amount of money (int),
        ordered on the amount of money"""
    #check input:
    first_key = next(iter(position_dict_sorted))
    if type(first_key) != str or type(position_dict_sorted[first_key]) not in [int, float, np.float64, np.float32]:
        print(first_key, type(position_dict_sorted[first_key]))
        print("Wrong input in pie_plot_all")
        return
    
    if 0 in position_dict_sorted.values():
        position_dict_sorted = remove_empty_pos_dict(position_dict_sorted)

    plt.figure(figsize=(8, 8))
    plt.pie(position_dict_sorted.values(), labels = position_dict_sorted.keys(), autopct= '%1.1f%%')
    plt.title("All positions plotted out")
    plt.savefig(PROJECT_DIR + '/figures/pie_figures/pie_plot_all.png', dpi=300, bbox_inches='tight')
    plt.close()

# Make a way to let the user decide what kind of strategy every position has.
# Possibilities: GARP (growth at reasonable price), dividend, growth / risk, compound, ETF, widespread (etf), Value, turnaround, other: namely

def give_strategy_dict() -> dict:
    """Currently used to give a dictionary of all the psoitions and what strategy they belong to. This
    function should be replaced by the application (and other functions), that let the user decide
    what the strategies he/she see uses for each position."""
    # dictionary for creator (for now) -> Still create some way to interact in ...
    strategy_dict = {'BABA': 'growth', 'FXC.AS': 'value', 'AMZN': 'compound', 'VICI': 'dividend', 'O': 'dividend', 'HEIA.AS': 'dividend', 
                    'BFIT.AS': 'growth', 'MSFT': 'compound', 'VWRL.AS': 'ETF', 'VUSA.AS': 'etf'}
    #ETF and etf are lower and upercase on purpose, to test if the to lowercase step works
    return strategy_dict

def create_stategy_dict(positions_dict: dict, strategy_dict: dict) -> dict:
    """Creates a pie diagram for the strategy that spread of the portofolio.
    What strategy every position has can be decided by the user, since people
    have different strategies with the same stocks/ positions
    
    precondition: a dictionary with positions (str) and their amount of money (int)
    """
    #check input:
    first_key = next(iter(positions_dict))
    if type(first_key) != str or type(positions_dict[first_key]) not in [int, float, np.float64, np.float32]:
        print("Wrong input in create_stategy_dict")
    #step 1: make all streategies lowercase, to remove input inequalities
    for key in strategy_dict:
        v = strategy_dict[key]
        if v != v.lower():
            strategy_dict[key] = v.lower()

    #steo 2: sum all strategies 
    new_strategy_dict = dict()
    for stock in strategy_dict:
        if strategy_dict[stock] in new_strategy_dict:
            new_strategy_dict[strategy_dict[stock]] += positions_dict[stock]
        else:
            new_strategy_dict[strategy_dict[stock]] = positions_dict[stock]

    return new_strategy_dict

def get_type_of_investment(info) -> str:
    type = info.get("typeDisp")
    if type == "Cryptocurrency":
        return "Crypto"
    elif type == "Equity":
        return "Stock"
    else:
        return type

def get_sector_or_industry(ticker, info_type: str) -> str:
    """"""
    info = ticker.info
    sector_or_industry = info.get(info_type)
    if sector_or_industry == None:
        equity_type = info.get("typeDisp")
        if equity_type == "Cryptocurrency":
            sector_or_industry = "Crypto"
        else:
            sector_or_industry = equity_type

    return sector_or_industry

def get_information(stock_name: str) -> dict:
    """Finds the sector, industry and country of a stock and saves 
    them in a dictionary"""
    ticker = yf.Ticker(stock_name)
    info = ticker.info
    type = get_type_of_investment(info)
    sector = get_sector_or_industry(ticker, "sector")

    #handling for ETFs
    if sector == "ETF":
        sector_weights = ticker.funds_data.sector_weightings
        sector = sector_weights

    industry = get_sector_or_industry(ticker, "industry")
    country = info.get("country")
    currency = info.get("currency")
    return {"type": type, "sector": sector, "industry": industry, 
            "country": country, "currency": currency}

def get_information_all(positions_dict: list) -> dict:
    """Retrievs all the info for the different pie plots for all the stocks"""
    all_positions = positions_dict.keys()
    all_info = dict()
    for pos in all_positions:
        all_info[pos] = get_information(pos)
    assert(len(all_info) == len(all_positions))
    return all_info

def create_info_dict(all_information: dict, position_sizes_dict: dict, info_type: str) -> dict:
    positions = list(all_information.keys())
    relevant_info = {pos: all_information[pos][info_type] for pos in positions}
    info_value = dict() #variable to save how much money is invested per sector
    for pos in positions:
        info = relevant_info[pos]
        #if a position is a etf, the data is saved in a dict instead of a string
        if type(info) == dict:
            position_size = position_sizes_dict[pos]
            for k, v in info.items():
                info_value[k] = info_value.get(k, 0) + v * position_size
        elif info not in info_value:
            info_value[info] = position_sizes_dict[pos]
        else:
            info_value[info] += position_sizes_dict[pos]
    if info_type in ["sector", "industry"] and None in info_value.keys(): 
        info_value["ETF"] = info_value.pop(None)
    return dict(sorted(info_value.items(), key=lambda item: item[1]))

def create_type_pie_plot(all_information: dict, position_sizes_dict: dict) -> None:
    type_value = create_info_dict(all_information, position_sizes_dict, "type")
    plt.figure(figsize=(8, 8))
    plt.pie(type_value.values(), labels = type_value.keys(), autopct= '%1.1f%%')
    plt.title("Investment type")
    plt.savefig(PROJECT_DIR + '/figures/pie_figures/pie_plot_type.png', dpi=300, bbox_inches='tight')
    plt.close()

def create_sector_pie_plot(all_information: dict, position_sizes_dict: dict) -> None:
    sector_value = create_info_dict(all_information, position_sizes_dict, "sector")
    plt.figure(figsize=(8, 8))
    plt.pie(sector_value.values(), labels = sector_value.keys(), autopct= '%1.1f%%')
    plt.title("Sectors")
    plt.savefig(PROJECT_DIR + '/figures/pie_figures/pie_plot_sectors.png', dpi=300, bbox_inches='tight')
    plt.close()

def create_industry_pie_plot(all_information: dict, position_sizes_dict: dict) -> None:
    industry_value = create_info_dict(all_information, position_sizes_dict, "industry")
    plt.figure(figsize=(8, 8))
    plt.pie(industry_value.values(), labels = industry_value.keys(), autopct= '%1.1f%%')
    plt.title("Industry")
    plt.savefig(PROJECT_DIR + '/figures/pie_figures/pie_plot_industry.png', dpi=300, bbox_inches='tight')
    plt.close()

def create_country_pie_plot(all_information: dict, position_sizes_dict: dict) -> None:
    country_value = create_info_dict(all_information, position_sizes_dict, "country")
    plt.figure(figsize=(8, 8))
    plt.pie(country_value.values(), labels = country_value.keys(), autopct= '%1.1f%%')
    plt.title("Country")
    plt.savefig(PROJECT_DIR + '/figures/pie_figures/pie_plot_country.png', dpi=300, bbox_inches='tight')
    plt.close()

def create_currency_pie_plot(all_information: dict, position_sizes_dict: dict) -> None:
    currency_value = create_info_dict(all_information, position_sizes_dict, "currency")
    plt.figure(figsize=(8, 8))
    plt.pie(currency_value.values(), labels = currency_value.keys(), autopct= '%1.1f%%')
    plt.title("Currency")
    plt.savefig(PROJECT_DIR + '/figures/pie_figures/pie_plot_currency.png', dpi=300, bbox_inches='tight')
    plt.close()

def create_stategy_plot(strat_dict: dict) -> None:
    """Creates a pie plot of the distribution of the strategies. The function
    expects a dictionary with as keys the strategy and as the values a number of
    euors invested in that strategy.
    
    The assumed input is the output of create_stategy_dict, so a dicttionary with
        a strategy as key and all the positions following the strategy as value. 
        The keys are strings and value are lists of strings"""
    #check if the there is no duplicate strategy
    assert(len(strat_dict) == len(np.unique(strat_dict.keys())[0]))

    plt.pie(strat_dict.values(), labels = strat_dict.keys(), autopct= '%1.1f%%')
    plt.title("Strategy distribution")
    plt.savefig(PROJECT_DIR + '/figures/pie_figures/strategies.png', dpi=300, bbox_inches='tight')
    plt.close()

def create_all_pie_plots(positions_sorted_dict: dict) -> None:
    positions_sorted_dict = remove_empty_pos_dict(positions_sorted_dict)
    all_info = get_information_all(positions_sorted_dict)

    pie_plot_all(positions_sorted_dict)
    create_type_pie_plot(all_info, positions_sorted_dict)
    create_sector_pie_plot(all_info, positions_sorted_dict)
    create_industry_pie_plot(all_info, positions_sorted_dict)
    create_country_pie_plot(all_info, positions_sorted_dict)
    create_currency_pie_plot(all_info, positions_sorted_dict)

if __name__ == "__main__":
    print("Running pie_visualization.py")
    print("_____________________________")

    # this list is used to see if a position is a etf, it should be expanded or there should be found an alternative database of some sort
    strategy_dict = give_strategy_dict()

    #use other files to create the data (pos_dict_sorted) needed to test
    #df = create_df(r"C:\Users\Mikev\Personal\Nuttig\Beleggen\transactions\Transactions_10-9-26.csv")
    df = create_df_from_db()
    all_positions = find_all_positions(df)
    today = find_today()
    tomorrow = find_tommorow()
    ticker_uds_eur = give_ticker_eur_usd()
    usd_eur = decide_usd_eur(ticker_uds_eur)

    pos_dict = calc_cur_pos_sizes(df, all_positions, start_date = today, end_date = tomorrow, usd_to_eur = usd_eur)
    pos_dict_sorted = sort_positions_dict(pos_dict)
    create_all_pie_plots(pos_dict_sorted)

