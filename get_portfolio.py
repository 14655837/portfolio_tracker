import pandas as pd

def rename_columns_df(df: pd.core.frame.DataFrame) -> pd.core.frame.DataFrame:
    """Renames some of the column names when the column name is unclear
    
    Input: pandas dataframe of transactions
    Output: pandas dataframe with better column names"""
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
    df["Product"] = df["Product"].str.replace("ADR ON BRITISH AMERICAN TOBACCO PLC", "BTI", regex=False)
    df["Product"] = df["Product"].str.replace("VANGUARD S&P500", "VUSA.AS", regex=False)
    df["Product"] = df["Product"].str.replace("AHOLD DELHAIZE", "AD.AS", regex=False)
    df["Product"] = df["Product"].str.replace("VANGUARD FTSE AW", "VWRL.AS", regex=False)
    df["Product"] = df["Product"].str.replace("ADR ON ALIBABA GROUP HOLDING", "BABA", regex=False)
    df["Product"] = df["Product"].str.replace("MICROSOFT CORPORATION", "MSFT", regex=False)
    df["Product"] = df["Product"].str.replace("REALTY INCOME CORPORAT", "O", regex=False)
    df["Product"] = df["Product"].str.replace("MULTIPLAN CORPORATION CLASS A COMMON STOCK", "CTEV", regex=False)
    df["Product"] = df["Product"].str.replace("ZALANDO SE", "ZAL.DE", regex=False)
    df["Product"] = df["Product"].str.replace("AMAZON.COM INC. - COM", "AMZN", regex=False)
    df["Product"] = df["Product"].str.replace("BASIC-FIT N.V.", "BFIT.AS", regex=False)
    df["Product"] = df["Product"].str.replace("VICI PROPERTIES INC. C", "VICI", regex=False)
    df["Product"] = df["Product"].str.replace("ISHARES CHINA LARGE CAP UCITS ETF USD (DIST)", "FXC.AS", regex=False)
    df["Product"] = df["Product"].str.replace("HEINEKEN", "HEIA.AS", regex=False)

    return df

def prepare_transacions(df: pd.core.frame.DataFrame) -> pd.core.frame.DataFrame:
    """Sets the pandas DataFrame in good format
    
    Input: pandas dataframe of the tarnsactions
    output: pandas dataframe of the tarnsactions in good format"""
    # make column 8 in df betetr readable, by giving it a name that is understandable
    df = df.rename(columns = {'Unnamed: 8': 'Currency'})

    # the following is done so the column 'Waarde' can be converted to a float
    waarde_to_coorect_format = [waarde.replace(',', '.') for waarde in df['Waarde']]
    waarde_to_correct_format = pd.to_numeric(waarde_to_coorect_format)
    aantal_to_correct_format = pd.to_numeric(df['Aantal'], downcast='integer')
    df['Waarde'] = waarde_to_correct_format
    df['Aantal'] = aantal_to_correct_format

    # Row 10 doesn't work for some reason (probably because a stock split)
    # For now it's dropped
    df = df.drop(10)
    # puts index back to normal, since the previous line index 10 didn't exists
    df.reset_index(drop=True, inplace=True)

    # reverse transaction data, to get it chronical from least recent to most recent
    df = df.iloc[::-1].reset_index(drop=True)

    return df

def create_df(name_file: str) -> pd.core.frame.DataFrame:
    """This function gives directly the pandas dataframe in the format needed for the rest of
    the python functions. 
    
    Input: a string of the path (entire path) to the deGiro transations csv
    output: pandas dataframe of the tarnsactions in good format"""
    df = read_transactions(name_file)
    df = prepare_transacions(df)
    df = change_names_to_abbrivations(df)
    return df

if __name__ == "__main__":
    print("Running get_portfilio.py")
    print("_________________________")
    df = create_df("C:/Introgreen/Nuttig/Programming For fun/Transactions.csv")
    print(df.head())
