
"""
PERSONAL EXPENSE AND BUDGET ANALYZER
Bennett University
Course Code: 2026CSAE100
"""

import csv
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path

# File paths
DATA_DIR = Path(__file__).resolve().parent / "data"
EXPENSES_FILE = DATA_DIR / "expenses.csv"
BUDGETS_FILE = DATA_DIR / "budgets.csv"

DATA_DIR.mkdir(exist_ok=True)


def load_csv(filename):
    """Load records from a CSV file."""
    if not filename.exists():
        return []

    try:
        with filename.open("r", newline="", encoding="utf-8") as file:
            return list(csv.DictReader(file))
    except (OSError, csv.Error):
        print("Error reading file.")
        return []


def save_csv(filename, records, fields):
    """Save records into a CSV file."""
    try:
        with filename.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()
            writer.writerows(records)
    except OSError as error:
        print(f"Error saving file: {error}")


def get_amount():
    """Validate expense or budget amount."""
    while True:
        raw = input("Amount: ").strip()

        try:
            amount = Decimal(raw)

            if not amount.is_finite() or amount <= 0:
                raise ValueError

            return amount.quantize(Decimal("0.01"))

        except (InvalidOperation, ValueError):
            print("Amount must be a number greater than 0.")
            print("Enter a numeric value without the currency symbol.")


def get_month():
    """Validate month format."""
    while True:
        month = input(
            f"Enter month (YYYY-MM) [{date.today().strftime('%Y-%m')}]: "
        ).strip()

        if not month:
            month = date.today().strftime("%Y-%m")

        try:
            date.fromisoformat(month + "-01")
            return month
        except ValueError:
            print("Invalid month. Use YYYY-MM format.")


def add_expense():
    """Add a new expense."""
    print("\n--- ADD AN EXPENSE ---")

    while True:
        expense_date = input(
            f"Date (YYYY-MM-DD) [{date.today()}]: "
        ).strip()

        if not expense_date:
            expense_date = date.today().isoformat()

        try:
            expense_date = date.fromisoformat(expense_date)
            break
        except ValueError:
            print("Invalid date. Please try again.")

    description = input("Description: ").strip()

    while not description:
        print("Description cannot be empty.")
        description = input("Description: ").strip()

    category = input("Category: ").strip()

    while not category:
        print("Category cannot be empty.")
        category = input("Category: ").strip()

    amount = get_amount()

    expenses = load_csv(EXPENSES_FILE)

    expenses.append({
        "date": expense_date.isoformat(),
        "description": description,
        "category": category.title(),
        "amount": str(amount)
    })

    save_csv(
        EXPENSES_FILE,
        expenses,
        ["date", "description", "category", "amount"]
    )

    print("\nExpense added successfully!")


def set_budget():
    """Set a monthly budget for a category."""
    print("\n--- SET MONTHLY CATEGORY BUDGET ---")

    month = get_month()

    category = input("Category: ").strip()

    if not category:
        print("Category cannot be empty.")
        return

    amount = get_amount()

    budgets = load_csv(BUDGETS_FILE)

    updated = False

    for budget in budgets:
        if (
            budget["month"] == month
            and budget["category"].lower() == category.lower()
        ):
            budget["amount"] = str(amount)
            updated = True
            break

    if not updated:
        budgets.append({
            "month": month,
            "category": category.title(),
            "amount": str(amount)
        })

    save_csv(
        BUDGETS_FILE,
        budgets,
        ["month", "category", "amount"]
    )

    print("\nMonthly budget saved successfully!")


def monthly_summary():
    """Display monthly expense summary."""
    print("\n--- MONTHLY EXPENSE SUMMARY ---")

    month = get_month()

    expenses = load_csv(EXPENSES_FILE)
    budgets = load_csv(BUDGETS_FILE)

    monthly_expenses = [
        expense for expense in expenses
        if expense["date"].startswith(month)
    ]

    total = Decimal("0.00")
    category_totals = {}

    for expense in monthly_expenses:
        amount = Decimal(expense["amount"])
        category = expense["category"]

        total += amount

        category_totals[category] = (
            category_totals.get(category, Decimal("0.00")) + amount
        )

    print("\nMONTHLY SUMMARY -", month)
    print("=" * 55)
    print(f"Total spending: ${total:.2f}")

    if not monthly_expenses:
        print("No expenses recorded for this month.")
    else:
        print("\nCategory-wise Spending:")

        for category, amount in category_totals.items():
            print(f"{category:<20} ${amount:.2f}")

    print("\nBUDGET STATUS")
    print("-" * 55)

    monthly_budgets = [
        budget for budget in budgets
        if budget["month"] == month
    ]

    if not monthly_budgets:
        print("No budgets set for this month.")

    for budget in monthly_budgets:
        category = budget["category"]
        budget_amount = Decimal(budget["amount"])

        spent = category_totals.get(
            category,
            Decimal("0.00")
        )

        remaining = budget_amount - spent

        print(f"\nCategory: {category}")
        print(f"Budget: ${budget_amount:.2f}")
        print(f"Spent: ${spent:.2f}")
        print(f"Remaining: ${remaining:.2f}")

        if remaining < 0:
            print("Status: Budget exceeded!")
        else:
            print("Status: Within budget")


def main():
    """Main program menu."""

    while True:
        print("\n" + "=" * 45)
        print("   PERSONAL EXPENSE AND BUDGET ANALYZER")
        print("=" * 45)

        print("1. Add an expense")
        print("2. Set a monthly category budget")
        print("3. View monthly summary")
        print("4. Exit")

        print("=" * 45)

        choice = input("Enter your choice (1-4): ").strip()

        if choice == "1":
            add_expense()

        elif choice == "2":
            set_budget()

        elif choice == "3":
            monthly_summary()

        elif choice == "4":
            print("\nThank you for using the Expense Analyzer!")
            print("Exiting program...")
            break

        else:
            print("Invalid choice. Please enter 1, 2, 3, or 4.")


if __name__ == "__main__":
    main()
