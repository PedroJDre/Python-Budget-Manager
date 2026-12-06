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


def category_ranking(valid):
    """Total spent per currency and category, highest first."""
    data = add_derived_columns(valid)
    ranking = data.groupby(["currency", "category"], as_index=False).agg(
        total_spent=("expenses", "sum"),
    )
    return ranking.sort_values(
        ["currency", "total_spent", "category"], ascending=[True, False, True]
    ).round(2)


def category_shares(valid):
    """Ranking plus each category's share of its currency's total expenses.

    Denominator: total expenses of the same currency.
    If that total is zero the share is missing, shown as N/A.
    """
    ranking = category_ranking(valid)
    total = ranking.groupby("currency")["total_spent"].transform("sum")
    ranking["currency_total_expenses"] = total
    ranking["share_of_expenses_pct"] = (
        ranking["total_spent"] / total.where(total > 0) * 100
    ).round(2)
    return ranking


def filter_transactions(valid, month=None, category=None):
    """Return the valid rows for a year-month and/or a category.

    month is text like "2026-09"; None means every month.
    category is matched case-insensitively; None means every category.
    """
    keep = pd.Series(True, index=valid.index)
    if month:
        keep = keep & (valid["date"].dt.strftime("%Y-%m") == month)
    if category:
        keep = keep & (valid["category"] == category.strip().lower())
    return valid[keep].sort_values(["date", "id"])
