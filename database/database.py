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

def input_db_security_single(connection, transaction_info: dict):
    security = {key: transaction_info[key] for key in ["ISIN", "Product", "Koers_valuta"]}

    connection.execute(
        """
        INSERT OR IGNORE INTO securities (isin, name, currency)
        VALUES (?, ?, ?)
        """,
        (security["ISIN"], security["Product"], security["Koers_valuta"])
    )

    connection.commit()

def fix_types(df: pd.DataFrame) -> pd.DataFrame:
    waarde_to_correct_format = [waarde.replace(',', '.') for waarde in df['Waarde EUR']]
    waarde_to_correct_format = pd.to_numeric(waarde_to_correct_format)
    aantal_to_correct_format = pd.to_numeric(df['Aantal'], downcast='integer')
    df['Waarde EUR'] = waarde_to_correct_format
    df['Aantal'] = aantal_to_correct_format

    tran_column = "Transactiekosten en/of kosten van derden EUR"
    df[tran_column] = df[tran_column].fillna(value=0.0)
    tran_value = [str(value).replace(",", ".") for value in df[tran_column]]
    df[tran_column] = pd.to_numeric(tran_value, downcast='float')

    auto_fx = [str(value).replace(',', '.') for value in df['AutoFX Kosten']]
    df["AutoFX Kosten"] = pd.to_numeric(auto_fx, downcast='float')

    return df

def prepare_df(df, connection):
    df["security_id"] = df["ISIN"].map(
    lambda isin: connection.execute(
        "SELECT id FROM securities WHERE isin = ?",
        (isin,)
        ).fetchone()[0]
    )
    df = df.drop(columns=["ISIN", "Product"])

    df = fix_types(df)

    return df 

def prepare_dict(transaction_info: dict, connection):
    transaction_info["security_id"] = connection.execute(
        "SELECT id FROM securities WHERE isin = ?",
        (transaction_info["ISIN"],)
        ).fetchone()[0]
    
    del transaction_info["ISIN"]
    del transaction_info["Product"]

    return transaction_info 

def load_csv_in_db(csv_file_path: str) -> bool:
    connection = get_connection()
    df = pd.read_csv(csv_file_path)
    df = rename_df(df)

    cursor = connection.execute("SELECT * FROM transactions LIMIT 5")
    columns = [description[0] for description in cursor.description]
    
    # TODO: The things don't come through the if, probably because of securities table
    # if set(df.columns) not in columns:
    #         connection.close()
    #         return False
    
    input_db_securities(connection, df)
    df = prepare_df(df, connection)

    try:
        df.to_sql("transactions", connection, if_exists="append", index=False)
        print("Insert successful")
        connection.close()
        return True
    except Exception as e:
        print("Insert failed:", e)
        connection.close()
        return True

def insert_dict(connection, table_name, item_dict):
    columns = list(item_dict.keys())

    column_sql = ", ".join(f'"{col}"' for col in columns)
    placeholders = ", ".join("?" for _ in columns)

    query = f"""
        INSERT INTO {table_name} ({column_sql})
        VALUES ({placeholders})
    """

    connection.execute(
        query,
        list(item_dict.values())
    )
    connection.commit()

def load_single_transaction_to_db(transaction_info: dict) -> bool:
    transaction_info_copy = transaction_info.copy()

    connection = get_connection()
    cursor = connection.execute("SELECT * FROM transactions LIMIT 5")
    columns = [description[0] for description in cursor.description]

    # TODO: The things don't come through the if, probably because of securities table
    # if set(transaction_info.keys()) not in columns:
    #     connection.close()
    #     return False

    input_db_security_single(connection, transaction_info_copy)
    transaction_info_copy = prepare_dict(transaction_info_copy, connection)

    try:
        insert_dict(connection, "transactions", transaction_info_copy)
        print("Insert successful")
        connection.close()
        return True
    except Exception as e:
        print("Insert failed:", e)
        connection.close()
        return True

def check_and_print(item_dict: dict):
    connection = get_connection()

    cursor = connection.execute(
        """
        SELECT *
        FROM transactions
        WHERE security_id = (
            SELECT id
            FROM securities
            WHERE isin = ?
        )
        """,
        (item_dict["ISIN"],)
    )
    
    columns = [description[0] for description in cursor.description]
    rows = cursor.fetchall()
    print(columns)
    print(rows)
    
    connection.close()

def remove_all_positions(connection):
    connection.execute("DROP TABLE IF EXISTS transactions")
    connection.execute("DROP TABLE IF EXISTS securities")
    connection.commit()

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
    