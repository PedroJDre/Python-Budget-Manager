"""Command-line interaction: menu, prompts and printing."""

from pathlib import Path

from budget_manager.services import BudgetService
from budget_manager.storage import load, save
from budget_manager.validation import ValidationError, parse_transaction

DATA_FILE = Path("data") / "transactions.csv"

MENU = """
Budget Manager
  1. Add transaction
  2. List transactions
  3. Report
  4. Undo last
  5. Exit
"""


def action_report(service):
    """Print income, expenses, balance and spending per category."""
    data = service.report()
    print(f"\nTransactions: {data['count']}")
    print(f"Income:   {data['income']:>10.2f}")
    print(f"Expenses: {data['expenses']:>10.2f}")
    print(f"Balance:  {data['balance']:>10.2f}")
    if data["by_category"]:
        print("\nSpending by category:")
        for category, total in data["by_category"].items():
            print(f"  {category:<10} {total:>10.2f}")


def action_list(service):
    """Print transactions, optionally filtered by month or category."""
    month = input("Month (YYYY-MM, blank for all): ").strip()
    category = input("Category (blank for all): ").strip()
    items = service.list(month=month or None, category=category or None)
    if not items:
        print("No transactions.")
        return
    print(f"\n{'ID':<6} {'Date':<12} {'Kind':<8} {'Category':<10} {'Amount':>10}")
    for t in items:
        print(
            f"{t.id:<6} {t.date.isoformat():<12} {t.kind.value:<8} "
            f"{t.category:<10} {t.signed_amount:>10.2f}"
        )


def action_add(service):
    """Prompt for a transaction, validate it, and persist it."""
    raw = {
        "id": service.next_id(),
        "date": input("Date (YYYY-MM-DD): "),
        "kind": input("Kind (income/expense): "),
        "category": input("Category: "),
        "amount": input("Amount: "),
        "currency": "EUR",
    }
    try:
        transaction = parse_transaction(raw)
    except ValidationError as exc:
        print(f"Not added. {exc}")
        return
    service.add(transaction)
    save(DATA_FILE, service.transactions)
    print(f"Added {transaction.id}.")


def action_undo(service):
    """Remove the last transaction and persist the new state."""
    removed = service.undo_last()
    if removed is None:
        print("Nothing to undo.")
        return
    save(DATA_FILE, service.transactions)
    print(f"Undone {removed.id}: {removed.category} {removed.amount:.2f}")


def main():
    """Run the menu loop until the user exits."""
    transactions, errors = load(DATA_FILE)
    for error in errors:
        print(error)
    service = BudgetService(transactions)

    while True:
        print(MENU)
        choice = input("Choose an option: ").strip()
        if choice == "1":
            action_add(service)
        elif choice == "2":
            action_list(service)
        elif choice == "3":
            action_report(service)
        elif choice == "4":
            action_undo(service)
        elif choice == "5":
            print("Bye.")
            return 0
        else:
            print("Invalid option.")


if __name__ == "__main__":
    main()
