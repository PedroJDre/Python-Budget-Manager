"""Tests for the pandas analysis (Practice 2)."""

from pathlib import Path

import pandas as pd
import pytest

from budget_manager.analysis import category_shares, filter_transactions, overview
from budget_manager.export import ExportError, export_reports
from budget_manager.loader import DataLoadError, load_transactions
from budget_manager.quality import split_valid_invalid

DATA = Path(__file__).resolve().parent.parent / "data"
VALID = DATA / "transactions_valid.csv"
INVALID = DATA / "transactions_invalid.csv"


def load_valid(path):
    valid, _ = split_valid_invalid(load_transactions(path))
    return valid


def test_overview_is_calculated_per_currency():
    """Normal summary: EUR and USD are never added together."""
    result = overview(load_valid(VALID)).set_index("currency")

    assert result.loc["EUR", "transactions"] == 20
    assert result.loc["EUR", "income"] == pytest.approx(7650.00)
    assert result.loc["EUR", "expenses"] == pytest.approx(3803.60)
    assert result.loc["EUR", "balance"] == pytest.approx(3846.40)
    assert result.loc["USD", "transactions"] == 5
    assert result.loc["USD", "balance"] == pytest.approx(564.51)


def test_filter_by_month_and_category():
    """Filter: October food has exactly two transactions, 229.00 in total."""
    result = filter_transactions(load_valid(VALID), month="2026-10", category="Food")

    assert list(result["id"]) == ["T012", "T016"]
    assert result["amount"].sum() == pytest.approx(229.00)


def test_share_is_na_when_total_expenses_are_zero():
    """Boundary: with no expenses the denominator is 0, so shares are N/A."""
    valid = load_valid(VALID)
    only_income = valid[valid["kind"] == "income"]

    result = category_shares(only_income)

    assert (result["currency_total_expenses"] == 0).all()
    assert result["share_of_expenses_pct"].isna().all()


def test_invalid_rows_are_reported_and_file_is_not_changed():
    """Invalid data: 14 bad rows with reasons, duplicates both flagged."""
    before = INVALID.read_bytes()

    valid, invalid = split_valid_invalid(load_transactions(INVALID))

    assert list(valid["id"]) == ["T101", "T102"]
    assert len(invalid) == 14
    duplicated = invalid[invalid["id"] == "T103"]
    assert len(duplicated) == 2
    assert (duplicated["problems"] == "id is duplicated").all()
    assert invalid.loc[invalid["id"] == "T106", "problems"].item() == (
        "amount must be a positive finite number"
    )
    assert INVALID.read_bytes() == before


def test_export_and_read_back(tmp_path):
    """Export: the CSV read back has the same columns and values."""
    shares = category_shares(load_valid(VALID))

    export_reports({"category_ranking": shares}, tmp_path, VALID)
    read_back = pd.read_csv(tmp_path / "category_ranking.csv")

    assert list(read_back.columns) == list(shares.columns)
    assert read_back["total_spent"].tolist() == pytest.approx(
        shares["total_spent"].tolist()
    )
    assert read_back.loc[0, "category"] == "housing"


def test_export_refuses_to_overwrite_the_input(tmp_path):
    """Safety: a report can never replace the original transactions file."""
    source = tmp_path / "category_ranking.csv"
    source.write_text("original", encoding="utf-8")

    with pytest.raises(ExportError):
        export_reports({"category_ranking": pd.DataFrame()}, tmp_path, source)
    assert source.read_text(encoding="utf-8") == "original"


def test_missing_file_and_missing_columns(tmp_path):
    """Clear errors for a missing file and for a file without all columns."""
    with pytest.raises(DataLoadError, match="File not found"):
        load_transactions(tmp_path / "nope.csv")

    partial = tmp_path / "partial.csv"
    partial.write_text("id,date,kind\nT1,2026-09-01,income\n", encoding="utf-8")
    with pytest.raises(DataLoadError, match="category, amount, currency"):
        load_transactions(partial)
