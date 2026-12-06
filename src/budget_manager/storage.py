"""Load and save transactions. File I/O lives here and nowhere else."""

import csv
import os
import tempfile
from pathlib import Path

from budget_manager.validation import ValidationError, parse_transaction

FIELDNAMES = ["id", "date", "kind", "category", "amount", "currency"]


def load(path):
    """Read transactions from a CSV file.

    Returns (transactions, errors). Invalid rows are skipped and
    reported; valid ones are loaded.
    """
    path = Path(path)
    transactions = []
    errors = []
    if not path.exists():
        return transactions, errors
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        for row_number, row in enumerate(reader, start=2):
            try:
                transactions.append(parse_transaction(row, row=row_number))
            except ValidationError as exc:
                errors.append(str(exc))
    return transactions, errors


def save(path, transactions):
    """Write all transactions to the file, atomically."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDNAMES)
            writer.writeheader()
            for t in transactions:
                writer.writerow(
                    {
                        "id": t.id,
                        "date": t.date.isoformat(),
                        "kind": t.kind.value,
                        "category": t.category,
                        "amount": f"{t.amount:.2f}",
                        "currency": t.currency,
                    }
                )
        os.replace(tmp_name, path)
    except BaseException:
        os.unlink(tmp_name)
        raise
