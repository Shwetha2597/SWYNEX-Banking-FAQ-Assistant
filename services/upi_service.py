
import sqlite3
import uuid
from auth import DB_PATH


def initialize_upi_table():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS upi_profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL UNIQUE,
                upi_id TEXT NOT NULL UNIQUE,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS upi_payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                transaction_ref TEXT NOT NULL UNIQUE,
                receiver_upi TEXT NOT NULL,
                amount REAL NOT NULL,
                status TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        """)

        conn.commit()


def create_demo_upi(user_id, username):
    initialize_upi_table()

    safe_name = "".join(
        char.lower() for char in username
        if char.isalnum()
    )[:20]

    upi_id = f"{safe_name}{user_id}@swynex"

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            INSERT OR IGNORE INTO upi_profiles (user_id, upi_id)
            VALUES (?, ?)
        """, (user_id, upi_id))

        conn.commit()

        result = conn.execute("""
            SELECT upi_id FROM upi_profiles
            WHERE user_id = ?
        """, (user_id,)).fetchone()

        return result[0]


def get_demo_upi(user_id):
    initialize_upi_table()

    with sqlite3.connect(DB_PATH) as conn:
        result = conn.execute("""
            SELECT upi_id FROM upi_profiles
            WHERE user_id = ?
        """, (user_id,)).fetchone()

        return result[0] if result else None


def make_demo_payment(user_id, receiver_upi, amount):
    initialize_upi_table()

    if not receiver_upi or "@" not in receiver_upi:
        return False, "Enter a valid demo UPI ID."

    try:
        amount = float(amount)
    except (ValueError, TypeError):
        return False, "Enter a valid payment amount."

    if amount <= 0:
        return False, "Payment amount must be greater than zero."

    if amount > 100000:
        return False, "Demo payment limit is ₹1,00,000."

    reference = "SWX" + uuid.uuid4().hex[:12].upper()

    with sqlite3.connect(DB_PATH) as conn:
        account = conn.execute("""
            SELECT balance FROM bank_accounts
            WHERE user_id = ?
        """, (user_id,)).fetchone()

        if account is None:
            return False, "Demo bank account not found."

        if account[0] < amount:
            return False, "Insufficient demo account balance."

        conn.execute("""
            UPDATE bank_accounts
            SET balance = balance - ?
            WHERE user_id = ?
        """, (amount, user_id))

        conn.execute("""
            INSERT INTO upi_payments (
                user_id, transaction_ref, receiver_upi,
                amount, status
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            user_id, reference, receiver_upi,
            amount, "Successful (Demo)"
        ))

        conn.execute("""
            INSERT INTO transactions (
                user_id, description, transaction_type,
                amount, status
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            user_id,
            f"UPI payment to {receiver_upi}",
            "Debit",
            amount,
            "Successful (Demo)"
        ))

        conn.commit()

    return True, f"Demo payment successful. Reference: {reference}"


def get_upi_history(user_id):
    initialize_upi_table()

    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row

        rows = conn.execute("""
            SELECT transaction_ref, receiver_upi,
                   amount, status, created_at
            FROM upi_payments
            WHERE user_id = ?
            ORDER BY id DESC
        """, (user_id,)).fetchall()

        return [dict(row) for row in rows]
