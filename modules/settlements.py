from db import get_connection
from decimal import Decimal


def add_settlement(group_id, paid_by, received_by, amount):
    amount = Decimal(str(amount)).quantize(Decimal("0.01"))

    if amount <= 0:
        raise ValueError("Settlement amount must be positive")

    if paid_by == received_by:
        raise ValueError("Members must be different")

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            SELECT member_id
            FROM group_members
            WHERE group_id = %s
            """,
            (group_id,)
        )

        member_ids = {row[0] for row in cursor.fetchall()}

        if paid_by not in member_ids or received_by not in member_ids:
            raise ValueError("Both members must belong to the group")

        cursor.execute(
            """
            INSERT INTO settlements
            (group_id, paid_by, received_by, amount)
            VALUES (%s, %s, %s, %s)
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
                s.amount,
                s.settlement_date,
                payer.name AS paid_by_name,
                receiver.name AS received_by_name
            FROM settlements s
            JOIN members payer ON s.paid_by = payer.member_id
            JOIN members receiver ON s.received_by = receiver.member_id
            WHERE s.group_id = %s
            ORDER BY s.settlement_id DESC
            """,
            (group_id,)
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()