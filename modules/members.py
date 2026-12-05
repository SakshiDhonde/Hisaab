from db import get_connection


def add_member(name, phone):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "INSERT INTO members (name, phone) VALUES (%s, %s)",
            (name, phone)
        )
        connection.commit()
        return cursor.lastrowid

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def get_all_members():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM members ORDER BY member_id")
        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


def get_member_by_id(member_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM members WHERE member_id = %s",
            (member_id,)
        )
        return cursor.fetchone()

    finally:
        cursor.close()
        connection.close()