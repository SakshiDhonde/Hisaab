
from db import get_connection

def insert_sample_data():
    connection = get_connection()
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO members (name, phone)
            VALUES
            ('Sakshi', '9876543210'),
            ('Rahul', '9876543211'),
            ('Priya', '9876543212')
        """)

        cursor.execute("""
            INSERT INTO expense_groups (group_name, created_by)
            VALUES ('Trip Group', 1)
        """)

        cursor.execute("""
            INSERT INTO group_members (group_id, member_id)
            VALUES (1, 1), (1, 2), (1, 3)
        """)

        connection.commit()
        print("Sample Data Inserted Successfully!")

    except Exception as e:
        connection.rollback()
        print("Error:", e)

    finally:
        cursor.close()
        connection.close()


if __name__ == "__main__":
    insert_sample_data()
