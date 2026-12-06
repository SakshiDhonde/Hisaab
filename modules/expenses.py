 
from db import get_connection
from modules.splitting import split_equal, split_exact, split_percent


def add_expense(group_id, paid_by, description, total_amount,
                split_type="equal", split_data=None):

    if split_data is None:
        split_data = {}

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            SELECT member_id
            FROM group_members
            WHERE group_id = %s
            ORDER BY member_id
            """,
            (group_id,)
        )

        member_ids = [row[0] for row in cursor.fetchall()]

        if not member_ids:
            raise ValueError("Group has no members")

        if paid_by not in member_ids:
            raise ValueError("Payer must belong to the group")

        if split_type == "equal":
            shares = split_equal(total_amount, member_ids)

        elif split_type == "exact":
            shares = split_exact(total_amount, split_data)

        elif split_type == "percent":
            shares = split_percent(total_amount, split_data)

        else:
            raise ValueError("Invalid split type")

        if set(shares.keys()) != set(member_ids):
            raise ValueError("Every group member must have a share")

        cursor.execute(
            """
            INSERT INTO expenses
            (group_id, paid_by, description, total_amount,
             split_type, expense_date)
            VALUES (%s, %s, %s, %s, %s, CURDATE())
            """,
            (group_id, paid_by, description, total_amount, split_type)
        )

        expense_id = cursor.lastrowid

        for member_id, amount in shares.items():
            cursor.execute(
                """
                INSERT INTO expense_splits
                (expense_id, member_id, share_amount)
                VALUES (%s, %s, %s)
                """,
                (expense_id, member_id, amount)
            )

        connection.commit()
        return expense_id

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def get_group_expenses(group_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT e.*, m.name AS paid_by_name
            FROM expenses e
            JOIN members m ON e.paid_by = m.member_id
            WHERE e.group_id = %s
            ORDER BY e.expense_id DESC
            """,
            (group_id,)
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


def get_expense_splits(expense_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT es.member_id, m.name, es.share_amount
            FROM expense_splits es
            JOIN members m ON es.member_id = m.member_id
            WHERE es.expense_id = %s
            ORDER BY es.member_id
            """,
            (expense_id,)
        )

        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()
