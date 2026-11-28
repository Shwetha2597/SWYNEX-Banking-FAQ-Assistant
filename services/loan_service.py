
import sqlite3
from auth import DB_PATH


def initialize_loan_table():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS loans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                loan_type TEXT NOT NULL,
                loan_amount REAL NOT NULL,
                outstanding_amount REAL NOT NULL,
                interest_rate REAL NOT NULL,
                monthly_emi REAL NOT NULL,
                next_due_date TEXT NOT NULL,
                status TEXT DEFAULT 'Active',
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)
        conn.commit()


def create_demo_loans(user_id):
    initialize_loan_table()

    with sqlite3.connect(DB_PATH) as conn:
        existing = conn.execute(
            "SELECT COUNT(*) FROM loans WHERE user_id = ?",
            (user_id,)
        ).fetchone()[0]

        if existing > 0:
            return

        demo_loans = [
            (
                "Personal Loan",
                200000.00,
                145000.00,
                11.5,
                6500.00,
                "2026-12-05"
            ),
            (
                "Education Loan",
                500000.00,
                380000.00,
                9.0,
                8500.00,
                "2026-12-10"
            )
        ]

        for loan in demo_loans:
            conn.execute("""
                INSERT INTO loans (
                    user_id, loan_type, loan_amount,
                    outstanding_amount, interest_rate,
                    monthly_emi, next_due_date
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (user_id, *loan))

        conn.commit()


def get_loans(user_id):
    initialize_loan_table()

    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row

        rows = conn.execute("""
            SELECT loan_type, loan_amount, outstanding_amount,
                   interest_rate, monthly_emi, next_due_date, status
            FROM loans
            WHERE user_id = ?
            ORDER BY id DESC
        """, (user_id,)).fetchall()

        return [dict(row) for row in rows]
