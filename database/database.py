import sqlite3
import csv
from pathlib import Path
import pandas as pd

DB_PATH = Path("data/portfolio.db")

def get_connection():
    DB_PATH.parent.mkdir(exist_ok=True)
    
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")

    return connection

def initialize_database():
    connection = get_connection()

    connection.execute("""CREATE TABLE IF NOT EXISTS securities (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        isin TEXT NOT NULL UNIQUE,
        name TEXT NOT NULL,
        currency TEXT
    );"""
    )

    connection.execute("""CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,

        security_id INTEGER NOT NULL,
        "Order ID" TEXT,

        Datum TEXT NOT NULL,
        Tijd TEXT,

        Aantal REAL NOT NULL,
        Koers REAL NOT NULL,
        Koers_valuta TEXT NOT NULL,

        "Lokale waarde" REAL,
        "Lokale valuta" TEXT,
        "Waarde EUR" REAL,

        Wisselkoers REAL,

        "Beurs" TEXT,
        "Uitvoeringsplaats" TEXT,
        "AutoFX Kosten" REAL DEFAULT 0,
        "Transactiekosten en/of kosten van derden EUR" REAL DEFAULT 0,
        "Totaal EUR" REAL,

        FOREIGN KEY (security_id)
            REFERENCES securities(id)
    );"""
    )

    connection.commit()
    connection.close()

def import_transaction_to_db(csv_filepath: str) -> bool:
    """Returns 1 if everything goed well and 0 if something goes wrong!"""
    if not csv_filepath.endswith(".csv"):
            print("Wrong type of file")
            return 0
    
    connection = get_connection()
    with open(csv_filepath,'r') as fin: # `with` statement available in 2.5+
        # csv.DictReader uses first line in file for column headings by default
        dr = csv.DictReader(fin) # comma is default delimiter
        to_db = [(i['col1'], i['col2']) for i in dr]

    connection.executemany("INSERT INTO t (col1, col2) VALUES (?, ?);", to_db)
    connection.commit()
    connection.close()

    return 1

def rename_df(df: pd.DataFrame) -> pd.DataFrame:
    df = df.rename(columns = {"Unnamed: 8": "Koers_valuta", "Unnamed: 10": "Lokale valuta"})
    return df

def input_db_securities(connection, df: pd.DataFrame):
    securities = df[["ISIN", "Product", "Koers_valuta"]].drop_duplicates()
    print(securities)

    for _, row in securities.iterrows():
        connection.execute(
            """
            INSERT OR IGNORE INTO securities (isin, name, currency)
            VALUES (?, ?, ?)
            """,
            (row["ISIN"], row["Product"], row["Koers_valuta"])
        )

    connection.commit()

def prepare_df(df, connection):
    df["security_id"] = df["ISIN"].map(
    lambda isin: connection.execute(
        "SELECT id FROM securities WHERE isin = ?",
        (isin,)
        ).fetchone()[0]
    )
    df = df.drop(columns=["ISIN", "Product"])
    return df 

def load_csv_in_db(csv_file_path: str) -> None:
    connection = get_connection()
    df = pd.read_csv(csv_file_path)
    df = rename_df(df)
    input_db_securities(connection, df)
    df = prepare_df(df, connection)
    df.to_sql("transactions", connection, if_exists="append", index=False)
    connection.close()

def add_transaction_to_db(transaction_info: dict) -> bool:
    connection = get_connection()
    cursor = connection.execute("SELECT * FROM transactions LIMIT 5")
    columns = [description[0] for description in cursor.description]
    if set(transaction_info.keys()) not in columns:
        connection.close()
        return False

    # TODO: Complete function
    connection.close()
    return True

if __name__ == "__main__":
    print("Running database.py")
    
    csvfile = r"C:\Users\Mikev\Personal\Nuttig\Beleggen\transactions\Transactions_10-9-26.csv"
    
    # perpare test (only run when the db in database.db is not important!)
    connection = get_connection()
    connection.execute("DROP TABLE IF EXISTS transactions")
    connection.execute("DROP TABLE IF EXISTS securities")
    connection.close()

    initialize_database()

    #function to test
    load_csv_in_db(csvfile)

    # print results
    connection = get_connection()
    cursor = connection.execute("SELECT * FROM transactions LIMIT 5")
    columns = [description[0] for description in cursor.description]
    rows = cursor.fetchall()
    print(columns)
    print(rows)

    connection.close()
    