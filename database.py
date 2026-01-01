import sqlite3
import os
from datetime import datetime
from config import DB_FILE, DATA_DIR, RECEIPTS_DIR

class DatabaseManager:
    def __init__(self):
        self._ensure_folders()
        self._init_db()

    def _ensure_folders(self):
        if not os.path.exists(DATA_DIR):
            os.makedirs(DATA_DIR)
        if not os.path.exists(RECEIPTS_DIR):
            os.makedirs(RECEIPTS_DIR)

    def _get_connection(self):
        return sqlite3.connect(DB_FILE)

    def _init_db(self):
        conn = self._get_connection()
        cursor = conn.cursor()
        
        # User Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL,
                balance REAL DEFAULT 0.0,
                registration_date TEXT
            )
        ''')

        # Inventory Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS inventory (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                quantity INTEGER DEFAULT 0,
                price REAL DEFAULT 0.0,
                cost_price REAL DEFAULT 0.0
            )
        ''')
        
        # Coupons Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS coupons (
                code TEXT PRIMARY KEY,
                discount_percent INTEGER
            )
        ''')

        # Orders Table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                items_details TEXT,
                total_amount REAL,
                order_date TEXT,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        ''')
        
        # Migration for cost_price
        cursor.execute("PRAGMA table_info(inventory)")
        cols = [c[1] for c in cursor.fetchall()]
        if 'cost_price' not in cols:
            try: cursor.execute("ALTER TABLE inventory ADD COLUMN cost_price REAL DEFAULT 0.0")
            except: pass

        conn.commit()
        
        # Seed Admin
        try:
            cursor.execute("SELECT * FROM users WHERE email = 'admin'")
            if not cursor.fetchone():
                now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                cursor.execute(
                    "INSERT INTO users (name, email, password, role, balance, registration_date) VALUES (?, ?, ?, ?, ?, ?)",
                    ("Administrator", "admin", "admin123", "Admin", 0.0, now)
                )
                conn.commit()
        except: pass
        
        conn.close()

    def fetch_all(self, query, params=()):
        with self._get_connection() as conn:
            return conn.execute(query, params).fetchall()

    def fetch_one(self, query, params=()):
        with self._get_connection() as conn:
            return conn.execute(query, params).fetchone()

    def execute_commit(self, query, params=()):
        try:
            with self._get_connection() as conn:
                conn.execute(query, params)
                conn.commit()
                return True, "Success"
        except sqlite3.Error as e:
            return False, str(e)
