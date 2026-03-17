import sqlite3

DATABASE_FILE = "expenses.db"


def get_db_connection():
    conn = sqlite3.connect(DATABASE_FILE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            description TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT NOT NULL UNIQUE,
            monthly_limit REAL NOT NULL
        )
    """)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    print(f"Database {DATABASE_FILE} initialized successfully.")


def get_budgets():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT category, monthly_limit FROM budgets")
    rows = cursor.fetchall()
    conn.close()
    return {r[0]: r[1] for r in rows}


def set_budget(category, monthly_limit):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT OR REPLACE INTO budgets (category, monthly_limit) VALUES (?, ?)",
        (category.title(), monthly_limit)
    )
    conn.commit()
    conn.close()


def get_spent_this_month():
    from datetime import datetime
    conn = get_db_connection()
    cursor = conn.cursor()
    current_month = datetime.now().strftime("%Y-%m")
    cursor.execute(
        "SELECT category, SUM(amount) FROM expenses WHERE timestamp LIKE ? GROUP BY category",
        (current_month + "%",)
    )
    rows = cursor.fetchall()
    conn.close()
    return {r[0]: r[1] for r in rows}


def delete_expense(expense_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    conn.commit()
    conn.close()


def update_expense(expense_id, description, amount, category):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE expenses SET description = ?, amount = ?, category = ? WHERE id = ?",
        (description, amount, category.title(), expense_id)
    )
    conn.commit()
    conn.close()
