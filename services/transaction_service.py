
import sqlite3
from auth import DB_PATH


def initialize_transaction_table():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                description TEXT NOT NULL,
                transaction_type TEXT NOT NULL,
                amount REAL NOT NULL,
                status TEXT DEFAULT 'Successful',
                transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        conn.commit()


def create_demo_transactions(user_id):
    initialize_transaction_table()
    demo_transactions = [
    ("Grocery Shopping", "Debit", 1250.00, "Successful"),
    ("Salary Credit", "Credit", 25000.00, "Successful"),
    ("Electricity Bill", "Debit", 850.00, "Pending"),
    ("Online Shopping", "Debit", 2199.00, "Failed"),
    ("UPI Payment", "Debit", 450.00, "Successful"),
    ]

    with sqlite3.connect(DB_PATH) as conn:
        existing = conn.execute(
            "SELECT COUNT(*) FROM transactions WHERE user_id = ?",
            (user_id,)
        ).fetchone()[0]

        if existing > 0:
            return

        for description, transaction_type, amount, status in demo_transactions:
            conn.execute("""
                INSERT INTO transactions (
                    user_id, description, transaction_type, amount, status
                )
                VALUES (?, ?, ?, ?, ?)
            """, (user_id, description, transaction_type, amount, status))

        conn.commit()


def get_transactions(user_id):
    initialize_transaction_table()

    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row

        rows = conn.execute("""
            SELECT description, transaction_type, amount,
                   status, transaction_date
            FROM transactions
            WHERE user_id = ?
            ORDER BY id DESC
        """, (user_id,)).fetchall()

        return [dict(row) for row in rows]
