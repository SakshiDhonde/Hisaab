from db import get_connection
from decimal import Decimal


def get_group_balances(group_id):
    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT
                m.member_id,
                m.name,
                COALESCE(p.paid, 0) AS total_paid,
                COALESCE(s.owed, 0) AS total_share
            FROM group_members gm
            JOIN members m ON gm.member_id = m.member_id
            LEFT JOIN (
                SELECT paid_by, SUM(total_amount) AS paid
                FROM expenses
                WHERE group_id = %s
                GROUP BY paid_by
            ) p ON m.member_id = p.paid_by
            LEFT JOIN (
                SELECT es.member_id, SUM(es.share_amount) AS owed
                FROM expense_splits es
                JOIN expenses e ON es.expense_id = e.expense_id
                WHERE e.group_id = %s
                GROUP BY es.member_id
            ) s ON m.member_id = s.member_id
            WHERE gm.group_id = %s
            ORDER BY m.member_id
            """,
            (group_id, group_id, group_id)
        )

        results = cursor.fetchall()
        balances = []

        for row in results:
            paid = Decimal(str(row["total_paid"]))
            share = Decimal(str(row["total_share"]))

            balances.append({
                "member_id": row["member_id"],
                "name": row["name"],
                "total_paid": paid,
                "total_share": share,
                "balance": paid - share
            })

        return balances

    finally:
        cursor.close()
        connection.close()


def get_settle_up(group_id):
    balances = get_group_balances(group_id)

    creditors = []
    debtors = []

    for member in balances:
        balance = member["balance"]

        if balance > 0:
            creditors.append({
                "member_id": member["member_id"],
                "name": member["name"],
                "amount": balance
            })

        elif balance < 0:
            debtors.append({
                "member_id": member["member_id"],
                "name": member["name"],
                "amount": abs(balance)
            })

    transactions = []
    i = 0
    j = 0

    while i < len(debtors) and j < len(creditors):
        amount = min(
            debtors[i]["amount"],
            creditors[j]["amount"]
        )

        transactions.append({
            "from_member": debtors[i]["name"],
            "to_member": creditors[j]["name"],
            "amount": amount
        })

        debtors[i]["amount"] -= amount
        creditors[j]["amount"] -= amount

        if debtors[i]["amount"] == 0:
            i += 1

        if creditors[j]["amount"] == 0:
            j += 1

    return transactions