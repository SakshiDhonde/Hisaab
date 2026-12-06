
import mysql.connector
import hashlib
import secrets

from db import get_connection


def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        200000
    ).hex()

    return f"{salt}${password_hash}"


def register_user(username, password):
    username = username.strip()

    if not username or not password:
        raise ValueError("Username and password are required")

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "SELECT user_id FROM users WHERE username = %s",
            (username,)
        )

        if cursor.fetchone():
            raise ValueError("Username already exists")

        password_hash = hash_password(password)

        cursor.execute(
            """
            INSERT INTO users (username, password_hash)
            VALUES (%s, %s)
            """,
            (username, password_hash)
        )

        connection.commit()
        return True

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def authenticate_user(username, password):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM users WHERE username = %s",
            (username.strip(),)
        )

        user = cursor.fetchone()

        if not user:
            return None

        stored_salt, stored_hash = user["password_hash"].split("$")

        entered_hash = hash_password(password, stored_salt).split("$")[1]

        if secrets.compare_digest(entered_hash, stored_hash):
            return user

        return None

    finally:
        cursor.close()
        connection.close()
