import sys
from datetime import datetime

from database import get_db_connection


def load_expenses():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT description, amount, category, timestamp FROM expenses ORDER BY id")
    rows = cursor.fetchall()
    conn.close()
    return [{"description": r[0], "amount": r[1], "category": r[2], "timestamp": r[3]} for r in rows]


def format_timestamp(iso_string):
    dt = datetime.fromisoformat(iso_string)
    return dt.strftime("%d %b %Y %H:%M")


def add_expense(description, amount, category):
    if not description.strip():
        print("Error: Description cannot be empty.")
        sys.exit(1)
    if not category.strip():
        print("Error: Category cannot be empty.")
        sys.exit(1)
    
    try:
        amount = float(amount)
    except ValueError:
        print("Error: Amount must be a valid number.")
        sys.exit(1)
    
    if amount <= 0:
        print("Error: Amount must be positive.")
        sys.exit(1)
    
    conn = get_db_connection()
    cursor = conn.cursor()
    timestamp = datetime.now().isoformat()
    cursor.execute(
        "INSERT INTO expenses (description, amount, category, timestamp) VALUES (?, ?, ?, ?)",
        (description, amount, category.title(), timestamp)
    )
    conn.commit()
    conn.close()
    print(f"Added expense: {description} - Rs{amount:.2f} ({category.title()})")


def view_expenses():
    expenses = load_expenses()
    if not expenses:
        print("No expenses found.")
        return
    
    print(f"{'#':<4} {'Description':<20} {'Amount':<15} {'Category':<12} {'Timestamp'}")
    print("-" * 75)
    for idx, expense in enumerate(expenses, 1):
        print(f"{idx:<4} {expense['description']:<20} Rs{expense['amount']:<12.2f} {expense['category']:<12} {format_timestamp(expense['timestamp'])}")


def summary_expenses():
    expenses = load_expenses()
    if not expenses:
        print("No expenses found.")
        return
    
    total_amount = sum(expense["amount"] for expense in expenses)
    total_count = len(expenses)
    
    category_totals = {}
    for expense in expenses:
        cat = expense["category"]
        category_totals[cat] = category_totals.get(cat, 0) + expense["amount"]
    
    print(f"Total Expenses: {total_count}")
    print(f"Total Amount: Rs{total_amount:.2f}")
    print("\nBy Category:")
    for cat, amt in category_totals.items():
        print(f"  {cat}: Rs{amt:.2f}")
    print(f"\nDate Range: {format_timestamp(expenses[0]['timestamp'])} to {format_timestamp(expenses[-1]['timestamp'])}")


def filter_expenses(category):
    expenses = load_expenses()
    category = category.title()
    filtered = [e for e in expenses if e["category"] == category]
    
    if not filtered:
        print(f"No expenses found in category: {category}")
        return
    
    print(f"Expenses in category: {category}")
    print(f"{'#':<4} {'Description':<20} {'Amount':<15} {'Timestamp'}")
    print("-" * 60)
    for idx, expense in enumerate(filtered, 1):
        print(f"{idx:<4} {expense['description']:<20} Rs{expense['amount']:<12.2f} {format_timestamp(expense['timestamp'])}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python tracker.py <command> [arguments]")
        print("Commands:")
        print("  add <description> <amount> <category>")
        print("  view")
        print("  summary")
        print("  filter <category>")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "add":
        if len(sys.argv) != 5:
            print("Usage: python tracker.py add <description> <amount> <category>")
            sys.exit(1)
        add_expense(sys.argv[2], sys.argv[3], sys.argv[4])
    elif command == "view":
        view_expenses()
    elif command == "summary":
        summary_expenses()
    elif command == "filter":
        if len(sys.argv) != 3:
            print("Usage: python tracker.py filter <category>")
            sys.exit(1)
        filter_expenses(sys.argv[2])
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)
