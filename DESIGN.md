# Design

## Release 2

### Cleaning decision: report ambiguous values, never guess them

The validation in `quality.py` separates two kinds of messy values.

**Normalised, because there is only one possible meaning:** surrounding spaces
and letter case. `" Income"` and `"income"` mean the same thing, so they are
stripped and lower-cased before checking.

**Rejected, because there is more than one possible meaning:** `04/09/2026`
could be 4 September or 9 April. Without `format="%Y-%m-%d"`, pandas would pick
one silently. With the format and `errors="coerce"`, it becomes `NaT` and the row
is reported. Duplicate ids follow the same rule: if `T103` appears twice, the
program cannot know which row is right, so **both** are marked invalid
(`duplicated(keep=False)`) instead of keeping the first.

Invalid rows are never deleted or corrected. `split_valid_invalid()` puts every
input row in exactly one of two tables, and the invalid table keeps the text
exactly as the user wrote it, plus the line number and the reasons. The input
file is only read, and a test checks that its bytes do not change.

What I gave up: a user with one typo in a date loses that row from the analysis
until they fix the file. I preferred a smaller correct report to a complete one
built on a guess.

### Architectural choice: a pipeline of small modules that return DataFrames

```
report.py (CLI)  ->  loader.py  ->  quality.py  ->  analysis.py
                 ->  export.py
```

| Module | Only responsibility |
|--------|--------------------|
| `loader.py` | read the CSV as text; missing file, empty file, missing columns |
| `quality.py` | type the values and decide which rows are invalid, and why |
| `analysis.py` | summaries, ranking, percentages and filters, always grouped by currency |
| `export.py` | write DataFrames to CSV, refusing to overwrite the input |
| `report.py` | read the command line, print and call the rest |

Every function except the ones in `report.py` takes a DataFrame and returns a
DataFrame, and none of them prints. The terminal output and the CSV export are
built from the same functions, so they cannot disagree, and the tests call the
functions directly without capturing the screen.

Errors are custom exceptions (`DataLoadError`, `ExportError`) raised where the
problem is detected and turned into a message and exit code 1 only in `report.py`.

Currency separation is not a check done at the end: `currency` is part of every
`groupby` key, so there is no code path where two currencies are summed.

The rules (allowed categories, kinds and currencies) still live only in
`models.py`, shared by Release 1 and Release 2. Adding USD in Release 2 was a
one-line change there.

## Release 1

### Loading returns errors instead of raising them

`storage.load()` returns two lists, the transactions that loaded and the errors,
instead of raising on the first bad row, so a user sees every problem in one
run. Release 2 keeps the same idea with DataFrames: valid and invalid rows are
returned together.

### Layering

```
cli.py  ->  services.py  ->  models.py
cli.py  ->  storage.py   ->  validation.py  ->  models.py
```

`services.py` never touches a file or reads the keyboard, and `cli.py` contains
no arithmetic.
