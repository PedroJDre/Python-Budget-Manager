"""Boundary checks with clear, actionable error messages."""

from datetime import date

from budget_manager.models import (
    ALLOWED_CATEGORIES,
    SUPPORTED_CURRENCIES,
    Transaction,
    TransactionKind,
)


class ValidationError(ValueError):
    """Raised when input cannot become a valid Transaction."""


def parse_amount(raw: str) -> float:
    """Return a positive amount. Rejects zero, negatives and non-numbers."""
    text = str(raw).strip()
    try:
        value = float(text)
    except ValueError:
        raise ValidationError(f"amount must be a number, got '{raw}'")
    if value <= 0:
        raise ValidationError(f"amount must be > 0, got {value}")
    return round(value, 2)


def parse_date(raw: str) -> date:
    """Parse an ISO date (YYYY-MM-DD). Other formats are rejected."""
    text = str(raw).strip()
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise ValidationError(f"date must be YYYY-MM-DD, got '{raw}'")


def parse_category(raw: str) -> str:
    """Return a category from the controlled vocabulary."""
    text = str(raw).strip().lower()
    if text not in ALLOWED_CATEGORIES:
        allowed = ", ".join(ALLOWED_CATEGORIES)
        raise ValidationError(f"category '{raw}' is not allowed; use one of: {allowed}")
    return text


def parse_currency(raw: str) -> str:
    """Return a supported currency code."""
    text = str(raw).strip().upper()
    if text not in SUPPORTED_CURRENCIES:
        allowed = ", ".join(SUPPORTED_CURRENCIES)
        raise ValidationError(
            f"currency '{raw}' is not supported; use one of: {allowed}"
        )
    return text


def parse_kind(raw: str) -> TransactionKind:
    """Return the TransactionKind for 'income' or 'expense'."""
    text = str(raw).strip().lower()
    try:
        return TransactionKind(text)
    except ValueError:
        allowed = ", ".join(k.value for k in TransactionKind)
        raise ValidationError(f"kind '{raw}' is not valid; use one of: {allowed}")


def parse_id(raw: str) -> str:
    """Return a non-empty transaction id."""
    text = str(raw).strip()
    if not text:
        raise ValidationError("id is required")
    return text


def parse_transaction(raw: dict, row: int | None = None) -> Transaction:
    """Build a Transaction from one raw row, or raise ValidationError."""
    try:
        return Transaction(
            id=parse_id(raw.get("id", "")),
            date=parse_date(raw.get("date", "")),
            kind=parse_kind(raw.get("kind", "")),
            category=parse_category(raw.get("category", "")),
            amount=parse_amount(raw.get("amount", "")),
            currency=parse_currency(raw.get("currency", "")),
        )
    except ValidationError as exc:
        if row is None:
            raise
        raise ValidationError(f"Row {row}: {exc}") from exc
