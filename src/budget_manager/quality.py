"""Data quality checks with pandas: find invalid rows and explain why."""

import pandas as pd

from budget_manager.models import (
    ALLOWED_CATEGORIES,
    SUPPORTED_CURRENCIES,
    TransactionKind,
)

ALLOWED_KINDS = [kind.value for kind in TransactionKind]


def normalise(df):
    """Return a new DataFrame with typed values.

    Text is stripped and lower/upper-cased, dates become datetimes and
    amounts become numbers. A value that cannot be converted becomes
    NaN (or NaT for dates) so the checks can find it. The input is not
    modified.
    """
    clean = pd.DataFrame(index=df.index)
    clean["row"] = df.index + 2
    clean["id"] = df["id"].str.strip()
    clean["date"] = pd.to_datetime(
        df["date"].str.strip(), format="%Y-%m-%d", errors="coerce"
    )
    clean["kind"] = df["kind"].str.strip().str.lower()
    clean["category"] = df["category"].str.strip().str.lower()
    clean["amount"] = pd.to_numeric(df["amount"].str.strip(), errors="coerce")
    clean["currency"] = df["currency"].str.strip().str.upper()
    return clean