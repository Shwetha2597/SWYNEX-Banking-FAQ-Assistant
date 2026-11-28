
import sqlite3
import secrets

from auth import DB_PATH


def initialize_account_table():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA foreign_keys = ON")

        conn.execute("""
            CREATE TABLE IF NOT EXISTS bank_accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL UNIQUE,
                bank_name TEXT NOT NULL,
                account_number TEXT NOT NULL UNIQUE,
                account_type TEXT NOT NULL,
                ifsc_code TEXT NOT NULL,
                balance REAL NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
                    ON DELETE CASCADE
            )
        """)

        conn.commit()


def create_demo_account(user_id):
    initialize_account_table()

    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row

        existing = conn.execute(
            "SELECT * FROM bank_accounts WHERE user_id = ?",
            (user_id,)
        ).fetchone()

        if existing:
            return dict(existing)

        account_number = str(
            secrets.randbelow(900000000000) + 100000000000
        )

        conn.execute("""
            INSERT INTO bank_accounts (
                user_id,
                bank_name,
                account_number,
                account_type,
                ifsc_code,
                balance
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            user_id,
            "SWYNEX Demo Bank",
            account_number,
            "Savings",
            "SWYN0000001",
            24580.75
        ))

        conn.commit()

        account = conn.execute(
            "SELECT * FROM bank_accounts WHERE user_id = ?",
            (user_id,)
        ).fetchone()

        return dict(account)


def get_account_details(user_id):
    initialize_account_table()

    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row

        account = conn.execute(
            "SELECT * FROM bank_accounts WHERE user_id = ?",
            (user_id,)
        ).fetchone()

        if account is None:
            return None

        details = dict(account)

        # Show only the last four digits
        details["account_number_masked"] = (
            "XXXX XXXX " + details["account_number"][-4:]
        )

        return details
