import json
from database import get_db_connection

EXPENSES_JSON = "expenses.json"


def migrate():
    conn = get_db_connection()
    cursor = conn.cursor()

    existing = cursor.execute("SELECT COUNT(*) FROM expenses").fetchone()[0]
    if existing > 0:
        print("Already migrated, skipping.")
        conn.close()
        return

    try:
        with open(EXPENSES_JSON, "r") as f:
            expenses = json.load(f)
    except FileNotFoundError:
        print(f"Error: {EXPENSES_JSON} not found.")
        return
    except json.JSONDecodeError:
        print(f"Error: {EXPENSES_JSON} is corrupted.")
        return

    for expense in expenses:
        cursor.execute(
            "INSERT INTO expenses (description, amount, category, timestamp) VALUES (?, ?, ?, ?)",
            (expense["description"], expense["amount"], expense["category"], expense["timestamp"])
        )

    conn.commit()
    count = cursor.execute("SELECT COUNT(*) FROM expenses").fetchone()[0]
    conn.close()

    print(f"Migration complete. Imported {len(expenses)} expenses into database.")
    print(f"Total expenses in database: {count}")


if __name__ == "__main__":
    migrate()
