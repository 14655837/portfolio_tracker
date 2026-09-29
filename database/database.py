import sqlite3
from pathlib import Path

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
        order_id TEXT,

        date TEXT NOT NULL,
        time TEXT,

        quantity REAL NOT NULL,
        price REAL NOT NULL,
        price_currency TEXT NOT NULL,

        local_value REAL,
        local_currency TEXT,

        exchange_rate REAL,

        autofx_cost REAL DEFAULT 0,
        transaction_cost REAL DEFAULT 0,
        total_eur REAL,

        FOREIGN KEY (security_id)
            REFERENCES securities(id)
    );"""
    )

    connection.commit()
    connection.close()

if __name__ == "__main__":
    print("Running database.py")