from db import get_connection
from decimal import Decimal


def get_group_report(group_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT
                COUNT(*) AS total_expenses,
                COALESCE(SUM(total_amount), 0) AS total_spent
            FROM expenses
            WHERE group_id = %s
            """,
            (group_id,)
        )

        summary = cursor.fetchone()

        cursor.execute(
            """
            SELECT
                m.name,
                COALESCE(SUM(e.total_amount), 0) AS total_paid
            FROM group_members gm
            JOIN members m ON gm.member_id = m.member_id
            LEFT JOIN expenses e
                ON e.paid_by = m.member_id
                AND e.group_id = gm.group_id
            WHERE gm.group_id = %s
            GROUP BY m.member_id, m.name
            ORDER BY m.member_id
            """,
            (group_id,)
        )

        member_report = cursor.fetchall()

        return {
            "total_expenses": summary["total_expenses"],
            "total_spent": Decimal(str(summary["total_spent"])),
            "members": member_report
        }

    finally:
        cursor.close()
        connection.close()