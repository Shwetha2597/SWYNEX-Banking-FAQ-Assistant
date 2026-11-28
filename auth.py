
import sqlite3
import hashlib
import secrets
import hmac
import re
from pathlib import Path

# Database location
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "swynex_users.db"


# ----------------------------------
# CREATE USER DATABASE
# ----------------------------------

def initialize_database():

    with sqlite3.connect(DB_PATH) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                phone TEXT NOT NULL,
                user_id TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL
            )
        """)

        conn.commit()


# ----------------------------------
# PASSWORD HASHING
# ----------------------------------

def hash_password(password, salt=None):

    if salt is None:
        salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        310000
    ).hex()

    return password_hash, salt


# ----------------------------------
# USER REGISTRATION
# ----------------------------------

def register_user(full_name, email, phone, user_id, password):

    full_name = full_name.strip()
    email = email.strip().lower()
    phone = phone.strip()
    user_id = user_id.strip()

    if not all([full_name, email, phone, user_id, password]):
        return False, "Please fill in all fields."

    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return False, "Please enter a valid email address."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    password_hash, salt = hash_password(password)

    try:

        with sqlite3.connect(DB_PATH) as conn:

            conn.execute("""
                INSERT INTO users
                (full_name, email, phone, user_id, password_hash, salt)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                full_name,
                email,
                phone,
                user_id,
                password_hash,
                salt
            ))

            conn.commit()

        return True, "Your SWYNEX account has been created."

    except sqlite3.IntegrityError:

        return False, "Email or User ID is already registered."


# ----------------------------------
# USER LOGIN
# ----------------------------------

def authenticate_user(identifier, password):

    identifier = identifier.strip()

    if not identifier or not password:
        return None

    with sqlite3.connect(DB_PATH) as conn:

        user = conn.execute("""
            SELECT id, full_name, email, user_id,
                   password_hash, salt
            FROM users
            WHERE email = ? COLLATE NOCASE
               OR user_id = ? COLLATE NOCASE
        """, (identifier, identifier)).fetchone()

    if user is None:
        return None

    stored_hash = user[4]
    salt = user[5]

    entered_hash, _ = hash_password(password, salt)

    if hmac.compare_digest(stored_hash, entered_hash):

        return {
            "id": user[0],
            "full_name": user[1],
            "email": user[2],
            "user_id": user[3]
        }

    return None


# ----------------------------------
# INITIALIZE DATABASE
# ----------------------------------

initialize_database()
