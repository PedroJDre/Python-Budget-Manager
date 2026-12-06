# Budget Manager

A command-line budget manager. Release 2 adds a pandas analysis: it loads a
transactions CSV, reports every invalid row with the reason, and calculates an
overview, a monthly summary, an expense ranking and category percentages, always
**separately for each currency**. The reports can be exported as CSV files.

Practice 2, Release 2. Master in Technology and Business, IE.

**Reviewed commit:** `<commit id>` (see [Submission](#submission)).

## Setup

Python 3.11 or newer.

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
$env:PYTHONPATH = "src"
```

`requirements.txt` installs pandas, pytest and ruff. On macOS or Linux, activate
with `source .venv/bin/activate` and set the path with `export PYTHONPATH=src`.

## Commands

All commands read the input file and never write to it.

**Analyse a file:**

```powershell
python -m budget_manager.report data/transactions_valid.csv
```

**Filter by year-month and/or category** (either option can be used alone):

```powershell
python -m budget_manager.report data/transactions_valid.csv --month 2026-10 --category food
```

**Export the reports** (monthly summary, category ranking and invalid rows) into a folder:

```powershell
python -m budget_manager.report data/transactions_valid.csv --export reports
```

**See the invalid-row report:**

```powershell
python -m budget_manager.report data/transactions_invalid.csv
```

`python -m budget_manager.report --help` lists every option. The command exits
with code 0 on success and 1 on an error (missing file, empty file, missing
columns, or an export that would overwrite the input).

The interactive menu from Release 1 still works with `python -m budget_manager.cli`.

## Examples

Filtering October food expenses:

```
All rows are valid.

== Filtered transactions ==
  id       date    kind category  amount currency
T012 2026-10-06 expense     food  132.75      EUR
T016 2026-10-22 expense     food   96.25      EUR

== Overview (per currency) ==
currency  transactions  income  expenses  balance
     EUR             2     0.0     229.0   -229.0
```

When filters are used, every table (including percentages) is calculated on the
filtered rows only.

The invalid sample is reported row by row; the file is not changed:

```
14 invalid row(s) left out of the analysis (the input file is not changed):
  Row 4 (id T103): id is duplicated
  Row 5 (id T103): id is duplicated
  Row 6 (id T104): date must be a real date as YYYY-MM-DD
  Row 7 (id T105): amount must be a positive finite number
  ...
```

Exported examples are committed in [reports/](reports/).

## Exported files

| File | Columns |
|------|---------|
| `monthly_summary.csv` | `currency, month, transactions, income, expenses, balance` |
| `category_ranking.csv` | `currency, category, total_spent, currency_total_expenses, share_of_expenses_pct` |
| `invalid_rows.csv` | the original six columns as written in the file, plus `row` and `problems` |

**Percentage denominator:** `share_of_expenses_pct = total_spent / currency_total_expenses * 100`,
where `currency_total_expenses` is the total expenses of the same currency. If it
is zero the share is written as `N/A` instead of dividing by zero.

Export refuses to write if any report would replace the input file.

## Data rules

| Column | Rule |
|--------|------|
| `id` | Required and unique. **Every** row that shares an id is invalid, because we cannot know which one is correct |
| `date` | A real calendar date written `YYYY-MM-DD`. `04/09/2026` is rejected because it is ambiguous; `2026-02-30` is rejected because it does not exist. A non-padded `2026-9-1` is accepted because year-first is not ambiguous |
| `kind` | `income` or `expense` (case-insensitive) |
| `category` | `food`, `transport`, `housing`, `leisure`, `salary`, `other` (case-insensitive) |
| `amount` | A number greater than zero and finite: `0`, negatives, text and `inf` are rejected |
| `currency` | `EUR` or `USD` (case-insensitive). Currencies are never added together |

Surrounding spaces and letter case are normalised because they are not
ambiguous. Anything else that is wrong is reported, not corrected. A missing
file, an empty file, a header-only file and missing columns each stop the
program with a clear message.

## Sample data

- `data/transactions_valid.csv`: 25 valid transactions, September to November 2026, in EUR and USD, income and expenses, six categories.
- `data/transactions_invalid.csv`: 2 valid and 14 invalid rows (duplicate id, impossible and ambiguous dates, negative, zero, text and infinite amounts, unknown kind, category and currency, missing id and category).
- `data/sample_transactions.csv`: the Release 1 sample, kept for the Release 1 tests.

## Tests

```powershell
python -m pytest -v
python -m ruff check src tests
```

11 tests pass: 4 from Release 1 and 7 in `tests/test_analysis.py`:

| Test | Expected result |
|------|-----------------|
| `test_overview_is_calculated_per_currency` (normal summary) | EUR income 7650.00, expenses 3803.60, balance 3846.40; USD balance 564.51 |
| `test_filter_by_month_and_category` (filter) | October + food gives exactly T012 and T016, 229.00 in total |
| `test_share_is_na_when_total_expenses_are_zero` (boundary) | with income only, the denominator is 0 and every share is N/A |
| `test_invalid_rows_are_reported_and_file_is_not_changed` (invalid data) | 2 valid and 14 invalid rows, both T103 rows flagged, the file's bytes unchanged |
| `test_export_and_read_back` (export) | the exported CSV read back with pandas has the same columns and values |
| `test_export_refuses_to_overwrite_the_input` | `ExportError`, and the input file keeps its content |
| `test_missing_file_and_missing_columns` | `DataLoadError` with a clear message for both cases |

## Interpretation

Based on `data/transactions_valid.csv`:

1. **Housing dominates spending.** In EUR, housing is 2700.00 of 3803.60 total
   expenses, **70.99%**. Food is second with 647.00 (17.01%). Leisure,
   transport and other add up to the remaining 12.00%.
2. **October was the most expensive month.** EUR expenses were 1396.30 in
   October against 1211.40 in September and 1195.90 in November, so October had
   the lowest EUR balance (1103.70), driven by leisure (140.00) and an extra
   75.00 in `other`.

**Limitation:** the data is a small sample of three months for one person, so
it shows a pattern, not a trend. EUR and USD cannot be compared or combined
because the program has no exchange rates: the USD balance (564.51) says nothing
about its weight next to the EUR balance.

## Known limitations

- **No currency conversion.** Totals are per currency only; there is no combined balance.
- **Percentages follow the filter.** With `--category food`, food is 100% of the selected expenses.
- **Income categories appear with 0 spent** in the category ranking. This is intentional: it is what lets the ranking show N/A when a currency has no expenses.
- **Duplicates are not resolved.** Both rows are excluded until the user fixes the file.
- **Amounts are floats,** rounded to two decimals in every report.
- **The Release 1 menu** still uses the Release 1 storage and drops invalid rows when it saves.

## Submission

Repository: https://github.com/PedroJDre/Python-Budget-Manager

The reviewed commit is the one recorded at the top of this file. The documented
commands and tests were run on that commit before submitting.
