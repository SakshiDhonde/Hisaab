 
from db import get_connection


def add_settlement(group_id, paid_by, received_by, amount):
    connection = get_connection()
    cursor = connection.cursor()

    try:
        if paid_by == received_by:
            raise ValueError("Paid By and Received By must be different")

        if float(amount) <= 0:
            raise ValueError("Amount must be greater than zero")

        cursor.execute(
            """
            INSERT INTO settlements
            (group_id, paid_by, received_by, amount, settlement_date)
            VALUES (%s, %s, %s, %s, CURDATE())
            """,
            (group_id, paid_by, received_by, amount)
        )

        settlement_id = cursor.lastrowid
        connection.commit()
        return settlement_id

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def get_group_settlements(group_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT
                s.settlement_id,
                s.group_id,
                s.paid_by,
                s.received_by,
                s.amount,
                s.settlement_date,
                p.name AS paid_by_name,
                r.name AS received_by_name
            FROM settlements s
            JOIN members p ON s.paid_by = p.member_id
            JOIN members r ON s.received_by = r.member_id
            WHERE s.group_id = %s
            ORDER BY s.settlement_id DESC
            """,
            (group_id,)
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()
