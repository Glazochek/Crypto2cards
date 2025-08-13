import mysql.connector
from vars import *


class Database:
    def __init__(self):
        self.db_config = {
            'host': 'localhost',
            'user': DB_LOGIN,
            'password': DB_PASSWORD,
            'database': 'database'
        }

    def connect(self):
        return mysql.connector.connect(**self.db_config)

    def create_tables(self):
        with self.connect() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Users (
                    chat_id INT PRIMARY KEY,
                    phone_number VARCHAR(255),
                    email VARCHAR(255),
                    full_name VARCHAR(255),
                    address TEXT,
                    account_status VARCHAR(50)
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS DigitalCards (
                    card_id INT AUTO_INCREMENT PRIMARY KEY,
                    owned_by_id INT,
                    card_status VARCHAR(50),
                    card_number VARCHAR(255) UNIQUE,
                    expire_date TEXT,
                    CVV VARCHAR(10),
                    balance DECIMAL(10, 2),
                    colour VARCHAR(50)
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS History (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    by_chat_id INT,
                    action_card_id INT,
                    action TEXT,
                    time TEXT
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Notifications (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    for_user_id INT,
                    notification TEXT,
                    seen TEXT,
                    time TEXT
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Requests (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT,
                    card_id INT,
                    type VARCHAR(255),
                    time TEXT
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS Invoices (
                    order_id VARCHAR(255) PRIMARY KEY,
                    uuid TEXT,
                    user_id INT,
                    card_id INT,
                    amount DECIMAL(10, 2),
                    status VARCHAR(50),
                    expired_at TIMESTAMP,
                    created_at TEXT
                )
            """)
            conn.commit()

    def add(self, table, **kwargs):
        with self.connect() as conn:
            cursor = conn.cursor()
            columns = ", ".join(kwargs.keys())
            placeholders = ", ".join(["%s"] * len(kwargs))
            query = "INSERT INTO {} ({}) VALUES ({})".format(table, columns, placeholders)
            cursor.execute(query, tuple(kwargs.values()))
            conn.commit()
            return cursor.lastrowid

    def get(self, table, **filters):
        with self.connect() as conn:
            cursor = conn.cursor(dictionary=True)
            if filters:
                conditions = " AND ".join(["{} = %s".format(key) for key in filters])
                query = "SELECT * FROM {} WHERE {}".format(table, conditions)
                cursor.execute(query, tuple(filters.values()))
            else:
                query = "SELECT * FROM {}".format(table)
                cursor.execute(query)
            return cursor.fetchall()

    def update(self, table, updates, **filters):
        with self.connect() as conn:
            cursor = conn.cursor()
            set_clause = ", ".join(["{} = %s".format(key) for key in updates])
            conditions = " AND ".join(["{} = %s".format(key) for key in filters])
            query = "UPDATE {} SET {} WHERE {}".format(table, set_clause, conditions)
            cursor.execute(query, tuple(updates.values()) + tuple(filters.values()))
            conn.commit()

    def remove(self, table, **filters):
        with self.connect() as conn:
            cursor = conn.cursor()
            conditions = " AND ".join(["{} = %s".format(key) for key in filters])
            query = "DELETE FROM {} WHERE {}".format(table, conditions)
            cursor.execute(query, tuple(filters.values()))
            conn.commit()


db = Database()
db.create_tables()
