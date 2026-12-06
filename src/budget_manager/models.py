from dataclasses import dataclass
from datetime import date
from enum import Enum


class TransactionKind(str, Enum):
    INCOME = "income"
    EXPENSE = "expense"


ALLOWED_CATEGORIES = ("food", "transport", "housing", "leisure", "salary", "other")

SUPPORTED_CURRENCIES = ("EUR", "USD")


@dataclass(frozen=True)
class Transaction:
    id: str
    date: date
    kind: TransactionKind
    category: str
    amount: float
    currency: str

    @property
    def signed_amount(self) -> float:
        if self.kind is TransactionKind.INCOME:
            return self.amount
        return -self.amount
