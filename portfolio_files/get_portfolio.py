import pandas as pd
import json
from .time_functions import str_to_datetime
from portfolio_tracker.database.database import get_connection, initialize_database
from pathlib import Path
import sqlite3

BASE_DIR = Path(__file__).resolve().parent  # folder this .py file lives in
STOCK_TRANSLATIONS_PATH = BASE_DIR / "stock_translations.json"

def load_stock_translations() -> dict:
    with open(STOCK_TRANSLATIONS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)

def rename_columns_df(df: pd.core.frame.DataFrame) -> pd.core.frame.DataFrame:
    """Renames some of the column names when the column name is unclear
    
    Input: pandas dataframe of transactions
    Output: pandas dataframe with better column names"""
    if 'Waarde EUR' in df.columns:
        df = df.rename(columns = {'Unnamed: 8': 'Currency', 'Waarde EUR': 'Waarde'})
    else:
        df = df.rename(columns = {'Unnamed: 8': 'Currency'})

    return df

def remove_columns_df(df: pd.core.frame.DataFrame) -> pd.core.frame.DataFrame:
    """When whished or needed, this function can remove columns of the pandas dataframe
    
    Currently not used
    
    Input: pandas dataframe of transactions
    Output: pandas dataframe with less columns"""
    return df

def read_transactions(name_file: str) -> pd.core.frame.DataFrame:
    """Function reads the path of the transaction csv and creates a pandas Dataframe
    
    Input: a string of the path (entire path) to the deGiro transations csv
    output: pandas dataframe of the tarnsactions in good format
    """
    transaction_data = pd.read_csv(name_file)
    transaction_data = rename_columns_df(transaction_data)
    return transaction_data

def change_names_to_abbrivations(df: pd.core.frame.DataFrame) -> pd.core.frame.DataFrame:
    """Change the names so the Yahoo api and the transaction data have the same names.
    TODO: Make less hard coded somehow
    
    Input: pandas dataframe of the tarnsactions
    output: pandas dataframe of the tarnsactions in good format
    """
    stock_translation_dict = load_stock_translations()

    df["Product"] = df["Product"].replace(stock_translation_dict)
    return df

def prepare_transacions(df: pd.core.frame.DataFrame) -> pd.core.frame.DataFrame:
    """Sets the pandas DataFrame in good format
    
    Input: pandas dataframe of the tarnsactions
    output: pandas dataframe of the tarnsactions in good format"""

    # the following is done so the column 'Waarde' can be converted to a float
    waarde_to_correct_format = [waarde.replace(',', '.') for waarde in df['Waarde']]
    waarde_to_correct_format = pd.to_numeric(waarde_to_correct_format)
    aantal_to_correct_format = pd.to_numeric(df['Aantal'], downcast='integer')
    df['Waarde'] = waarde_to_correct_format
    df['Aantal'] = aantal_to_correct_format

    return df

def date_to_date_type(df: pd.DataFrame) -> pd.DataFrame:
    """"""
    df["Datum"] = pd.to_datetime(df['Datum'], format="%d-%m-%Y")
    return df

def create_df(name_file: str) -> pd.DataFrame:
    """This function gives directly the pandas dataframe in the format needed for the rest of
    the python functions. 
    
    Input: a string of the path (entire path) to the deGiro transations csv
    output: pandas dataframe of the tarnsactions in good format"""
    df = read_transactions(name_file)
    df = prepare_transacions(df)
    df = change_names_to_abbrivations(df)
    df = date_to_date_type(df)
    df = df.sort_values(by='Datum')
    df = df.reset_index(drop=True)
    return df

def prepare_transacions_db(df: pd.core.frame.DataFrame) -> pd.core.frame.DataFrame:
    """Sets the pandas DataFrame in good format
    
    Input: pandas dataframe of the tarnsactions
    output: pandas dataframe of the tarnsactions in good format"""

    # the following is done so the column 'Waarde' can be converted to a float
    #waarde_to_correct_format = [waarde.replace(',', '.') for waarde in df['Waarde EUR']]
    #waarde_to_correct_format = pd.to_numeric(waarde_to_correct_format)
    aantal_to_correct_format = pd.to_numeric(df['Aantal'], downcast='integer')
    #AutoFX_Kosten_t_c_f = pd.to_numeric
    #df['Waarde'] = waarde_to_correct_format
    df['Aantal'] = aantal_to_correct_format

    return df

def create_df_from_db():
    connection = get_connection()
    df = pd.read_sql_query(
        """
        SELECT
            t.*,
            s.isin AS ISIN,
            s.name AS Product,
            s.currency AS currency
        FROM transactions AS t
        JOIN securities AS s
            ON t.security_id = s.id
        """,
        connection
    )
    connection.close()

    df =  df.rename(columns = {'Lokale valuta': 'Currency', 'Waarde EUR': 'Waarde'})
    df = change_names_to_abbrivations(df)
    df = date_to_date_type(df)
    df = df.sort_values(by='Datum')
    df = df.reset_index(drop=True)
    # print(df["Datum"])
    return df

if __name__ == "__main__":
    print("Running get_portfilio.py")
    print("_________________________")
    # df = create_df(r"C:\Users\Mikev\Personal\Nuttig\Beleggen\transactions\Transactions_10-9-26.csv")
    # print(df.head())
    initialize_database()
    
    # df = create_df_from_db()
    # print(df)
    # print(df.columns)
    # for column in df.columns:
    #     print(f"{column}: {type(df[column][0])}")
    #     print(f"{column}: {type(df[column].iloc[-1])}")

    # df2 = df[df["Product"] == "VUSA.AS"]
    # print(sum(df2["Aantal"]))

    # connection = get_connection()
    # connection.execute("DROP TABLE IF EXISTS transactions")
    # connection.execute("DROP TABLE IF EXISTS securities")
    # connection.close()
