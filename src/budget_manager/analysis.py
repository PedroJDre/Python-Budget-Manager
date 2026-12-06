"""Summaries of valid transactions with pandas. Every total is per currency."""

import pandas as pd


def add_derived_columns(valid):
    """Return a copy with month, income and expenses columns added.

    month is the year-month as text, like "2026-09".
    income holds the amount for income rows and 0 otherwise;
    expenses holds the amount for expense rows and 0 otherwise.
    """
    return valid.assign(
        month=valid["date"].dt.strftime("%Y-%m"),
        income=valid["amount"].where(valid["kind"] == "income", 0.0),
        expenses=valid["amount"].where(valid["kind"] == "expense", 0.0),
    )

def summarise(valid, by):
    """Count, income, expenses and balance for each group in `by`."""
    data = add_derived_columns(valid)
    result = data.groupby(by).agg(
        transactions=("id", "count"),
        income=("income", "sum"),
        expenses=("expenses", "sum"),
    )
    result["balance"] = result["income"] - result["expenses"]
    return result.round(2).reset_index()


def overview(valid):
    """One row per currency: transactions, income, expenses and balance."""
    return summarise(valid, ["currency"])


def monthly_summary(valid):
    """One row per currency and year-month."""
    return summarise(valid, ["currency", "month"]).sort_values(["currency", "month"])