import sqlite3
from vars import *
from contextlib import closing

DB_CONFIG = {
    'host': 'localhost',
    'user': DB_LOGIN,
    'password': DB_PASSWORD,
    'database': 'database'
}

class Database:
    def __init__(self, db_name="database/database.db"):
        self.db_name = db_name

    def connect(self):
        return sqlite3.connect(self.db_name)

    def create_tables(self):
        with self.connect() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Users (
                    chat_id INTEGER PRIMARY KEY,
                    phone_number TEXT,
                    email TEXT,
                    full_name TEXT,
                    address TEXT,
                    account_status TEXT
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS DigitalCards (
                    card_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    owned_by_id INTEGER,
                    card_status TEXT,
                    card_number TEXT UNIQUE,
                    expire_date TEXT,
                    CVV TEXT,
                    balance TEXT,
                    colour TEXT
                )
            """)
            cursor.execute("""
                            CREATE TABLE IF NOT EXISTS History (
                                id INTEGER PRIMARY KEY AUTOINCREMENT,
                                by_chat_id INTEGER,
                                action_card_id INTEGER,
                                action TEXT,
                                time TEXT
                            )
                        """)
            cursor.execute("""
                            CREATE TABLE IF NOT EXISTS Notifications (
                                id INTEGER PRIMARY KEY AUTOINCREMENT,
                                for_user_id INTEGER,
                                notification TEXT,
                                seen TEXT,
                                time TEXT
                            )
                        """)
            cursor.execute("""
                            CREATE TABLE IF NOT EXISTS Requests (
                                id INTEGER PRIMARY KEY AUTOINCREMENT,
                                user_id INTEGER,
                                card_id INTEGER,
                                type TEXT,
                                time TEXT
                            )
                        """)
            cursor.execute("""
                            CREATE TABLE IF NOT EXISTS Invoices (
                                order_id TEXT PRIMARY KEY,
                                uuid TEXT,
                                user_id INTEGER,
                                card_id INTEGER,
                                amount REAL,
                                status TEXT,
                                expired_at TIMESTAMP,
                                created_at TEXT
                            )
                        """)
            conn.commit()

    def add(self, table, **kwargs):
        with self.connect() as conn:
            cursor = conn.cursor()
            columns = ", ".join(kwargs.keys())
            placeholders = ", ".join("?" for _ in kwargs)
            query = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"
            cursor.execute(query, tuple(kwargs.values()))
            conn.commit()
            return cursor.lastrowid

    def get(self, table, **filters):
        with self.connect() as conn:
            cursor = conn.cursor()
            if filters:
                conditions = " AND ".join(f"{key} = ?" for key in filters)
                query = f"SELECT * FROM {table} WHERE {conditions}"
                cursor.execute(query, tuple(filters.values()))
            else:
                query = f"SELECT * FROM {table}"
                cursor.execute(query)
            return cursor.fetchall()

    def update(self, table, updates, **filters):
        with self.connect() as conn:
            cursor = conn.cursor()
            set_clause = ", ".join(f"{key} = ?" for key in updates)
            conditions = " AND ".join(f"{key} = ?" for key in filters)
            query = f"UPDATE {table} SET {set_clause} WHERE {conditions}"
            cursor.execute(query, tuple(updates.values()) + tuple(filters.values()))
            conn.commit()

    def remove(self, table, **filters):
        with self.connect() as conn:
            cursor = conn.cursor()
            conditions = " AND ".join(f"{key} = ?" for key in filters)
            query = f"DELETE FROM {table} WHERE {conditions}"
            cursor.execute(query, tuple(filters.values()))
            conn.commit()


db = Database()
db.create_tables()

if __name__ == "__main__":
    db.add("Users", chat_id=12345, phone_number="1234567890", email="user@example.com",
           full_name="John Doe", address="123 Main St", account_status="active", digital_cards_ids="")
    db.add("DigitalCards", card_status="Pending", card_number="1234567890123456", expire_date="12/25", CVV="123", balance=1000.0, colour_id=1)
    db.add("Transactions", amount=500.0, crypto_code="BTC", crypto_network="Bitcoin", time="2024-11-19T12:00:00")
    users = db.get("Users")
    db.update("Users", updates={"phone_number": "0987654321"}, chat_id=12345)
    db.remove("Users", chat_id=12345)
