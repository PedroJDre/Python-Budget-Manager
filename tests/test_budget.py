"""Tests for the budget manager."""

from pathlib import Path

import pytest

from budget_manager.services import BudgetService
from budget_manager.storage import load, save
from budget_manager.validation import ValidationError, parse_amount, parse_transaction

SAMPLE = Path(__file__).resolve().parent.parent / "data" / "sample_transactions.csv"


def test_report_on_sample_data():
    """Normal case: the 6 valid rows give a balance of 1625.60."""
    transactions, errors = load(SAMPLE)
    report = BudgetService(transactions).report()

    assert report["count"] == 6
    assert report["income"] == 2650.00
    assert report["expenses"] == 1024.40
    assert report["balance"] == 1625.60


def test_rejects_zero_and_negative_amounts():
    """Boundary: the rule is > 0, so zero itself must be rejected."""
    assert parse_amount("18.50") == 18.50

    with pytest.raises(ValidationError):
        parse_amount("0")

    with pytest.raises(ValidationError):
        parse_amount("-12.00")


def test_invalid_rows_are_reported_with_their_row_number():
    """Boundary: the 6 bad rows are reported, the 6 good ones still load."""
    transactions, errors = load(SAMPLE)

    assert len(transactions) == 6
    assert len(errors) == 6
    assert errors[0] == "Row 5: amount must be > 0, got -12.0"
    assert "category 'pizza' is not allowed" in errors[2]

def test_save_and_load_round_trip(tmp_path):
    """Saving and reloading gives back identical transactions."""
    original, _ = load(SAMPLE)
    target = tmp_path / "out.csv"

    save(target, original)
    reloaded, errors = load(target)

    assert errors == []
    assert reloaded == original
