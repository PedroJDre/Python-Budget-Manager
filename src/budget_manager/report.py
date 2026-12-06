"""Terminal commands: analyse a transactions CSV and export the reports."""

import argparse
import sys

from budget_manager.analysis import (
    category_shares,
    filter_transactions,
    monthly_summary,
    overview,
)
from budget_manager.export import ExportError, export_reports
from budget_manager.loader import DataLoadError, load_transactions
from budget_manager.quality import split_valid_invalid


def print_table(title, table):
    """Print a DataFrame under a title, or a note if it has no rows."""
    print(f"\n== {title} ==")
    if table.empty:
        print("(nothing to show)")
    else:
        print(table.to_string(index=False, na_rep="N/A"))


def print_invalid(invalid):
    """List each invalid row with its line number and reasons."""
    if invalid.empty:
        print("All rows are valid.")
        return
    print(
        f"{len(invalid)} invalid row(s) left out of the analysis "
        "(the input file is not changed):"
    )
    for _, bad in invalid.iterrows():
        print(f"  Row {bad['row']} (id {bad['id']}): {bad['problems']}")


def build_parser():
    """Describe the command-line options."""
    parser = argparse.ArgumentParser(
        description="Analyse a transactions CSV with pandas."
    )
    parser.add_argument("file", help="CSV with id,date,kind,category,amount,currency")
    parser.add_argument("--month", help="only this year-month, e.g. 2026-09")
    parser.add_argument("--category", help="only this category, e.g. food")
    parser.add_argument(
        "--export",
        metavar="FOLDER",
        help="also write the reports as CSV files into FOLDER",
    )
    return parser


def main(argv=None):
    """Run the analysis. Returns 0 on success and 1 on error."""
    args = build_parser().parse_args(argv)

    try:
        raw = load_transactions(args.file)
    except DataLoadError as exc:
        print(f"Error: {exc}")
        return 1

    valid, invalid = split_valid_invalid(raw)
    print_invalid(invalid)

    selected = filter_transactions(valid, month=args.month, category=args.category)
    if selected.empty:
        print(
            "\nNo valid transactions match. Months are written as YYYY-MM, e.g. 2026-09."
        )
        return 0

    if args.month or args.category:
        columns = ["id", "date", "kind", "category", "amount", "currency"]
        print_table("Filtered transactions", selected[columns])
    print_table("Overview (per currency)", overview(selected))
    print_table("Monthly summary (per currency)", monthly_summary(selected))
    print_table(
        "Expenses by category (share = category / total expenses of its currency)",
        category_shares(selected),
    )

    if args.export:
        reports = {
            "monthly_summary": monthly_summary(selected),
            "category_ranking": category_shares(selected),
            "invalid_rows": invalid,
        }
        try:
            written = export_reports(reports, args.export, args.file)
        except ExportError as exc:
            print(f"Error: {exc}")
            return 1
        print()
        for path in written:
            print(f"Wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
