import yfinance as yf
import numpy as np
import pandas as pd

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

    stock_split = ticker.splits
    return {"type": type, "sector": sector, "industry": industry, 
            "country": country, "currency": currency, "stock_splits": stock_split}

def get_information_all(positions_dict: list) -> dict:
    """Retrievs all the info for the different pie plots for all the stocks"""
    all_positions = [pos for pos, size in positions_dict.items() if size > 0.01]

    all_info = dict()
    for pos in all_positions:
        all_info[pos] = get_information(pos)

    assert(len(all_info) == len(all_positions))
    return all_info

def add_stock_split_to_num(all_info: dict, df: pd.DataFrame, sorted_pos_dict: dict):
    """ This function multiplies the sorted_pos_dict with the stock splits, so
    the current value can be calculated correctly with stocks splits.
    
    all_info is the output of the above get_information_all.
    df is the pd.dataframe of the porftolio, retrieved fromt the database
    sorted_pos_dict is the dict of all the positions and their current sizes, 
        currently without stock splits taken into account
    """
    all_positons = [] # placeholder
    for pos in all_positons:
        print(pos)
    pass

if __name__ == "__main__":
    print("Running load stock date")
    print("______________________________________")
