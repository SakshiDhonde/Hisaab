from db import get_connection


def create_group(group_name, created_by, member_ids):
    if not member_ids:
        raise ValueError("Group must have at least one member")

    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO expense_groups (group_name, created_by)
            VALUES (%s, %s)
            """,
            (group_name, created_by)
        )

        group_id = cursor.lastrowid

        for member_id in set(member_ids):
            cursor.execute(
                """
                INSERT INTO group_members (group_id, member_id)
                VALUES (%s, %s)
                """,
                (group_id, member_id)
            )

        connection.commit()
        return group_id

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()


def get_all_groups():
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT group_id, group_name, created_by, created_at
            FROM expense_groups
            ORDER BY group_id
            """
        )
        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


def get_group_members(group_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT m.member_id, m.name, m.phone
            FROM members m
            JOIN group_members gm
                ON m.member_id = gm.member_id
            WHERE gm.group_id = %s
            ORDER BY m.member_id
            """,
            (group_id,)
        )
        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()