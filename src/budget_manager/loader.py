"""Load a transactions CSV into a pandas DataFrame, with clear errors."""

from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = ["id", "date", "kind", "category", "amount", "currency"]


class DataLoadError(Exception):
    """The file cannot be analysed: it is missing, empty or has wrong columns."""


def load_transactions(path):
    """Read the CSV at path and return a DataFrame with every value as text.

    Raises DataLoadError with a message the user can act on.
    """
    path = Path(path)
    if not path.exists():
        raise DataLoadError(f"File not found: {path}. Check the path and try again.")

    try:
        df = pd.read_csv(path, dtype=str, encoding="utf-8-sig")
    except pd.errors.EmptyDataError:
        raise DataLoadError(
            f"File is empty: {path}. It needs at least the header row: "
            + ", ".join(REQUIRED_COLUMNS)
        )

    missing = [column for column in REQUIRED_COLUMNS if column not in df.columns]
    if missing:
        raise DataLoadError(
            f"Missing column(s) in {path}: {', '.join(missing)}. "
            f"Expected: {', '.join(REQUIRED_COLUMNS)}"
        )

    if df.empty:
        raise DataLoadError(f"No transactions in {path}: the file only has a header.")

    return df
