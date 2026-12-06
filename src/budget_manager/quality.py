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


def find_problems(clean):
    """Return a Series with the reasons each row is invalid ('' if valid)."""
    missing_id = clean["id"].isna() | (clean["id"] == "")
    amount = clean["amount"]
    checks = pd.DataFrame(
        {
            "id is missing": missing_id,
            "id is duplicated": clean["id"].duplicated(keep=False) & ~missing_id,
            "date must be a real date as YYYY-MM-DD": clean["date"].isna(),
            "kind must be one of: " + ", ".join(ALLOWED_KINDS): ~clean["kind"].isin(
                ALLOWED_KINDS
            ),
            "category must be one of: " + ", ".join(ALLOWED_CATEGORIES): ~clean[
                "category"
            ].isin(ALLOWED_CATEGORIES),
            "amount must be a positive finite number": ~(
                (amount > 0) & (amount < float("inf"))
            ),
            "currency must be one of: " + ", ".join(SUPPORTED_CURRENCIES): ~clean[
                "currency"
            ].isin(SUPPORTED_CURRENCIES),
        }
    )
    return checks.apply(lambda row: "; ".join(row.index[row]), axis=1)


def split_valid_invalid(df):
    """Split the raw DataFrame into (valid, invalid).

    valid has clean, typed values ready for analysis.
    invalid keeps the original text of each bad row, plus its row
    number and the reasons it was rejected. Nothing is dropped:
    every input row ends up in exactly one of the two.
    """
    clean = normalise(df)
    problems = find_problems(clean)
    is_valid = problems == ""
    valid = clean[is_valid]
    invalid = df[~is_valid].assign(
        row=clean.loc[~is_valid, "row"], problems=problems[~is_valid]
    )
    return valid, invalid
