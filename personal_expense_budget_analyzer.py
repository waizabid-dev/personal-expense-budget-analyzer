"""Personal Expense and Budget Analyzer

Bennett University - Computational Thinking and Programming
Course Code: 2026CSAE100

Run with:
    python personal_expense_budget_analyzer.py

The program stores its data in a 'data' folder beside this Python file:
    data/expenses.csv
    data/budgets.csv

Only Python's standard library is used.
"""

import csv
from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path


# Keep the CSV files beside this script so the program works from VS Code
# regardless of the terminal's current working directory.
DATA_DIR = Path(__file__).resolve().parent / "data"
EXPENSES_FILE = DATA_DIR / "expenses.csv"
BUDGETS_FILE = DATA_DIR / "budgets.csv"

MONEY_PLACES = Decimal("0.01")


def format_money(amount):
    """Format a Decimal amount as currency with two decimal places."""
    return f"${amount:,.2f}"


def normalize_category(category):
    """Remove extra spaces and make category names consistent."""
    return " ".join(category.strip().split()).title()


def parse_positive_amount(raw_value):
    """Convert input to a positive Decimal amount rounded to two decimals."""
    try:
        amount = Decimal(raw_value.strip())
    except (InvalidOperation, AttributeError):
        raise ValueError("Amount must be a number greater than 0.")

    if not amount.is_finite() or amount <= 0:
        raise ValueError("Amount must be a number greater than 0.")

    try:
        amount = amount.quantize(MONEY_PLACES, rounding=ROUND_HALF_UP)
    except InvalidOperation:
        raise ValueError("Please enter a valid amount.")

    # A very small positive value (for example, 0.001) can round to 0.00.
    if amount <= 0:
        raise ValueError("Amount must be at least 0.01.")

    return amount


def load_expenses():
    """Read valid expense records from expenses.csv."""
    expenses = []

    if not EXPENSES_FILE.exists():
        return expenses

    skipped_rows = 0
    try:
        with EXPENSES_FILE.open("r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            for row in reader:
                try:
                    expense_date = date.fromisoformat(row.get("date", "").strip())
                    description = row.get("description", "").strip()
                    category = normalize_category(row.get("category", ""))
                    amount = parse_positive_amount(row.get("amount", ""))

                    if not description or not category:
                        raise ValueError("Description or category is missing.")

                    expenses.append(
                        {
                            "date": expense_date.isoformat(),
                            "description": description,
                            "category": category,
                            "amount": amount,
                        }
                    )
                except (ValueError, AttributeError):
                    skipped_rows += 1

    except (OSError, csv.Error) as error: