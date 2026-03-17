# AGENTS.md - Developer Guidelines

## Project Overview
Two projects in this repository:

### 1. Expense Tracker (Flask)
- `app.py` - Flask web server
- `tracker.py` - CLI logic
- `database.py` - SQLite operations (expenses and budgets tables)
- `live_data.py` - USD/INR exchange rate (10-minute cache)
- `expenses.db` - SQLite database

### 2. News Digest Scraper
- `scraper.py` - Fetches top 50 Hacker News stories
- `digest.db` - SQLite database for scraped posts
- `/ideas` - Web page showing scraped content
- `/refresh-ideas` - Route to refresh scraped content

---

## Routes

### Expense Tracker
| Route | Method | Description |
|-------|--------|-------------|
| `/` | GET | Main expense list |
| `/add` | POST | Add new expense |
| `/delete/<id>` | POST | Delete expense by ID |
| `/edit/<id>` | POST | Update expense (description, amount, category) |
| `/filter/<category>` | GET | Filter expenses by category |
| `/budgets` | GET/POST | Manage monthly budgets |
| `/ideas` | GET | Content ideas from HN |
| `/refresh-ideas` | GET | Refresh scraped content |

---

## Build & Run Commands

### Expense Tracker
```bash
python app.py                           # Run web interface
python tracker.py add <desc> <amt> <cat>  # Add expense
python tracker.py view                  # View expenses
python tracker.py summary               # Show summary
python database.py                      # Initialize DB
```

### Scraper
```bash
python scraper.py                       # Run scraper
```

### Dependencies
```bash
pip install flask requests python-dotenv
pip install pytest                      # For testing
pip install pylint flake8               # For linting
```

### Linting
```bash
pylint tracker.py app.py database.py scraper.py live_data.py
flake8 tracker.py app.py database.py scraper.py live_data.py
```

### Testing
```bash
pytest                    # Run all tests
pytest tests/test_file.py # Run single test file
pytest tests/test_file.py::test_func_name  # Run single test
```

---

## Code Style Guidelines

### Imports
```python
import sys
from datetime import datetime

import requests
from flask import Flask, render_template

from tracker import add_expense
from database import get_db_connection
```
Order: stdlib → third-party → local

### Formatting
- 4 spaces indentation (no tabs)
- Max line length: 100 characters
- Blank lines between logical sections
- Spaces around operators: `amount = float(amount)`

### Type Hints
```python
def load_expenses() -> list[dict]:
    pass

def add_expense(description: str, amount: float, category: str) -> None:
    pass
```

### Naming Conventions
- **Variables/functions**: `snake_case` (e.g., `load_expenses`)
- **Constants**: `UPPER_SNAKE_CASE` (e.g., `DATABASE_FILE`)
- **Classes**: `PascalCase` (e.g., `ExpenseTracker`)
- **Files**: `snake_case` (e.g., `tracker.py`)

### Error Handling
- Use specific exception types
- Provide informative error messages
- Always close database connections in the same function

---

## Database Schema

### expenses table
| Column     | Type    | Description              |
|------------|---------|--------------------------|
| id         | INTEGER | Primary key              |
| description| TEXT    | Expense description      |
| amount     | REAL    | Amount in Rs             |
| category   | TEXT    | Expense category         |
| timestamp  | TEXT    | ISO timestamp            |

### budgets table
| Column      | Type    | Description              |
|-------------|---------|--------------------------|
| id          | INTEGER | Primary key              |
| category    | TEXT    | Budget category (unique) |
| monthly_limit| REAL   | Monthly spending limit  |

### posts table
| Column     | Type    | Description              |
|------------|---------|--------------------------|
| id         | INTEGER | Primary key              |
| title      | TEXT    | Story title              |
| score      | INTEGER | Story score              |
| url        | TEXT    | Story URL (unique)       |
| comments   | INTEGER | Comment count            |
| scraped_at | TEXT    | ISO timestamp            |

---

## Common Issues to Avoid

1. Don't hardcode database paths - use constants
2. Don't silently fail - print errors, use exit codes
3. Don't mix concerns - keep logic separate from routes
4. Don't skip input validation
5. Don't forget to close database connections

---

## OpenCode Agents

Custom agents exist in `.opencode/agents/`:
- `debugger.md` - Debugging agent
- `reviewer.md` - Code review agent

---

## Adding Features

### New Scraper Filter
Edit `KEYWORDS` list in `scraper.py`:
```python
KEYWORDS = ["finance", "money", "invest", "market", "startup", "ai", "india"]
```

### New Database Table
```python
def init_table():
    conn = get_db_connection()
    conn.execute("CREATE TABLE IF NOT EXISTS new_table (id INTEGER PRIMARY KEY, ...)")
    conn.commit()
    conn.close()
```
