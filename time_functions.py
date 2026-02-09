import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from get_portfolio import create_df

## Helper functions for the rest of everything

#TODO check if functions are useful and used
def datestr_to_correct_format(string: str) -> str:
    """TODO add description"""
    return datetime.strptime(string, "%d-%m-%Y").strftime("%Y-%m-%d")

def date_with_time_to_str(string: str) -> str:
    """TODO add description
    
    Note: this one is used"""
    # Parse the string into a datetime object
    dt = datetime.strptime(string, "%Y-%m-%d %H:%M:%S")

    # Format it to the desired output
    formatted_date = dt.strftime("%d-%m-%Y")

    return formatted_date

def to_datetime(string: str):
    """TODO add description"""
    return datetime.strptime(string, "%d-%m-%Y")

def get_all_dates(df) -> list:
    """Returns all the dates that are between the start date of the
    df and the end date. Assumes that the index of the df is a date"""
    if type(df.index[0]) != pd._libs.tslibs.timestamps.Timestamp:
        print("Wrong input")
        return
    start_date = df.index[0]
    end_date = df.index[-1]
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    dates_list = list(dates)

    #check if the first and last date of the dates are correct
    assert(dates[0] == start_date)
    assert(dates[-1] == end_date)
    
    return dates_list

def insert_all_dates_stock_df(stock_df: pd.DataFrame, all_dates: list) -> pd.DataFrame:
    """
    Reindex a stock DataFrame (from yf.download) to include all dates in `all_dates`.
    Missing dates will be added, and values will be forward-filled.
    """
    stock_df = stock_df.copy()
    
    # Ensure index is datetime
    if not isinstance(stock_df.index, pd.DatetimeIndex):
        stock_df.index = pd.to_datetime(stock_df.index)

    stock_df = stock_df.sort_index()

    # Convert all_dates to datetime, day first
    full_index = pd.to_datetime(all_dates, dayfirst=True)

    full_df = stock_df.reindex(full_index)

    full_df = full_df.ffill()

    #full_df = full_df.rename_axis('date').reset_index()

    # test
    assert len(full_df) == len(all_dates)

    return full_df

def decide_ytd(current_date: datetime) -> datetime:
    """Retunrs the first day of the current year. This function is used to determine the
    startdate of the ytd option. Currently used in function decide_start_date."""
    year = current_date.year
    return datetime(year, 1, 1)

def decide_start_date(time: str, port_start_date: str) -> str:
    """Returns a date that is used as start date. This is used for example to determine
    how long the figures shoudl be. E.g. All, 1Y, 1 month
    
    all = start date becomes start date of porotofolio. So the day the first transaction was made
    tyd = year to date, start date is 1 januaru of current year
    
    """

    # controle if input is correct
    all_options = ['all', '5 year', '1 year', 'ytd', '1 month', '1 week', '1 day']
    if time not in all_options:
        print("Time not found")
        return
    
    current_date = str(datetime.today() + timedelta(days=-3)).split()[0]
    current_date = datetime.strptime(current_date, '%Y-%m-%d')

    port_start_date = datetime.strptime(port_start_date, "%Y-%m-%d")
    time_change_all = timedelta((current_date - port_start_date).days)
    ytd_date = decide_ytd(current_date)
    time_change_ytd = (current_date - ytd_date).days
    assert time_change_ytd <= 366
    time_change_ytd = timedelta(time_change_ytd)

    # TODO keep track of schrikkeljaar
    time_change = {'all': time_change_all, '5 year': timedelta(365 * 5), '1 year': timedelta(365), 'ytd': time_change_ytd, '1 month': timedelta(31), '1 week': timedelta(7), '1 day': timedelta(1)}
    assert all_options == list(time_change.keys())

    chosen_change = time_change[time]
    start_date = current_date - chosen_change
    return start_date.strftime('%Y-%m-%d')

def find_today() -> str:
    today = str(datetime.today() + timedelta(days=-3)).split()[0]
    return today

def find_tommorow() -> str:
    tomorrow = str(datetime.today() + timedelta(days=1)).split()[0]
    return tomorrow

def find_start_date_port(df: pd.core.frame.DataFrame) -> datetime:
    """
    precondition: df is the generated df get_porfolio. So a trasnaction file of deGiro

    returns the first date of the transctions dataframe. This is the start day of the
        portfolio
    """
    #TODO: Make test at start that controls if this is the case
    if 'Datum' not in df.columns:
        print("Wrong df input")
    start_date = df['Datum'][0]
    start_date_datatimetype = datetime.strptime(start_date, '%d-%m-%Y')
    start_date = start_date_datatimetype.strftime('%Y-%m-%d')
    return start_date

def find_num_dates(today: str, start_date: datetime) -> int:
    num_of_dates = (datetime.strptime(today, '%Y-%m-%d')- datetime.strptime(start_date, '%Y-%m-%d')).days
    return num_of_dates

def find_all_dates(num_of_dates: int, start_date: str) -> list:
    """Retunrs a list of all the dates between the start date and today"""
    start_date_datatimetype = datetime.strptime(start_date, '%Y-%m-%d')
    all_dates = [date_with_time_to_str(str(start_date_datatimetype + timedelta(days=i))) for i in range(num_of_dates)]
    assert(len(all_dates) == num_of_dates)
    return all_dates

if __name__ == "__main__":
    print("Running time.py")
    print("__________________")

    df = create_df("C:/Introgreen/Nuttig/Programming For fun/Transactions.csv")
    today = find_today()
    tomorrow = find_tommorow()
    start_date_port = find_start_date_port(df)
    start_date = decide_start_date('all', start_date_port)
    num_of_dates = find_num_dates(today, start_date)
    all_dates = find_all_dates(num_of_dates, start_date)

    print(today, tomorrow, start_date_port, start_date, num_of_dates, all_dates[:5])
    assert(decide_start_date('all', start_date_port) == start_date_port)
    for option in ['all', '5 year', '1 year', 'ytd', '1 month', '1 week', '1 day']:
        print(f"{option} = {decide_start_date(option, start_date_port)}")
