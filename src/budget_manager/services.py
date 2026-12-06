"""Budget logic: add, filter and summarize transactions."""

from budget_manager.models import TransactionKind


class BudgetService:
    """Holds transactions in memory and answers questions about them."""

    def __init__(self, transactions=None):
        self._transactions = list(transactions) if transactions else []

    @property
    def transactions(self):
        """A copy of the current transactions."""
        return list(self._transactions)

    def next_id(self):
        """Return the next sequential id, like T013."""
        numbers = [int(t.id[1:]) for t in self._transactions if t.id[1:].isdigit()]
        return f"T{max(numbers, default=0) + 1:03d}"

    def add(self, transaction):
        """Add a transaction and return it."""
        self._transactions.append(transaction)
        return transaction

    def list(self, month=None, category=None):
        """Return transactions, optionally filtered.

        month is a string like "2026-09".
        """
        result = self._transactions
        if month:
            result = [t for t in result if t.date.strftime("%Y-%m") == month]
        if category:
            result = [t for t in result if t.category == category.strip().lower()]
        return sorted(result, key=lambda t: (t.date, t.id))

    def report(self, month=None):
        """Return income, expenses, balance and spending per category."""
        items = self.list(month=month)
        income = sum(t.amount for t in items if t.kind is TransactionKind.INCOME)
        expenses = sum(t.amount for t in items if t.kind is TransactionKind.EXPENSE)
        by_category = {}
        for t in items:
            if t.kind is TransactionKind.EXPENSE:
                by_category[t.category] = round(
                    by_category.get(t.category, 0) + t.amount, 2
                )
        return {
            "count": len(items),
            "income": round(income, 2),
            "expenses": round(expenses, 2),
            "balance": round(income - expenses, 2),
            "by_category": dict(sorted(by_category.items(), key=lambda kv: -kv[1])),
        }

    def undo_last(self):
        """Remove and return the most recent transaction, or None if empty."""
        if not self._transactions:
            return None
        return self._transactions.pop()
