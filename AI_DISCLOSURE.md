# AI disclosure

## Release 2

### 1. Tool and what it produced

I used **Claude Code** (Anthropic, model Claude Opus 5.5) inside VS Code, as a
step-by-step tutor.

| File | How it was made |
|------|-----------------|
| `src/budget_manager/loader.py`, `quality.py`, `analysis.py`, `export.py`, `report.py` | Claude proposed each function, one at a time, with an explanation; I typed every line, ran it and checked the output before moving on |
| `tests/test_analysis.py` | proposed by Claude with the expected values; I typed it and ran it |
| `data/transactions_valid.csv`, `data/transactions_invalid.csv` | created by Claude, to the requirements of the assignment |
| `models.py` (USD added), `data/sample_transactions.csv` (USD changed to GBP) | changed by me, following Claude's explanation |
| `README.md`, `DESIGN.md`, this file | first drafts by Claude, using the real outputs of the commands; reviewed and edited by me |
| Formatting and lint fixes | `ruff check --fix` and `ruff format` |

### 2. Why I used it and what I did myself

I used it to learn pandas while building the practice, not to skip it: I asked
for one small step at a time and an explanation of each line before writing it.
I typed all the Python code myself, ran every step in the terminal, and fixed the
errors I hit (an indentation error in `report.py`, a line break lost in the
sample CSV, a `return` joined to the line above it).

Decisions I took part in: keeping Release 1 working alongside Release 2,
accepting USD so currency separation can be shown, marking **both** duplicate
rows as invalid, rejecting ambiguous dates, and adding `ruff` to the project.

### 3. Two AI outputs I checked

**Example 1: invalid rows when every row is valid (bug found and corrected)**

- **Input:** `split_valid_invalid()` on `data/transactions_valid.csv`, where all 25 rows are valid.
- **Expected:** 25 valid rows and **0** invalid rows.
- **Actual:** the overview was right, but the program printed "25 invalid row(s)", each with `id nan` and no reason.
- **Cause:** the first version was `df[~is_valid].assign(row=clean["row"], problems=problems)`. When `df[~is_valid]` has no rows, pandas takes the index of the Series passed to `assign`, so the empty table was filled with 25 rows.
- **Correction:** pass only the invalid part: `assign(row=clean.loc[~is_valid, "row"], problems=problems[~is_valid])`. After the fix: 0 invalid rows for the valid file and 14 for the invalid file. It was found by running the program on the second sample, not by the Release 1 sample, where some rows were always invalid.

**Example 2: overview cross-checked against Release 1**

- **Input:** `overview()` on `data/sample_transactions.csv`.
- **Expected:** the totals that the Release 1 code (plain Python loops, written before this release) gives and that the Release 1 README documents: income 2650.00, expenses 1024.40, balance 1625.60.
- **Actual:** EUR, 6 transactions, income 2650.0, expenses 1024.4, balance 1625.6.
- **Correction:** none needed. Two independent implementations agree.

A third check showed a side effect: after adding USD to `models.py`, two Release 1
tests failed (`assert 7 == 6`) because the Release 1 sample used USD as its example
of an unsupported currency. I changed that row to GBP so it still tests the rule.

### 4. In my own words

**How the monthly grouping works:**

Every transaction recieves a month colummn extracted from its date and the amount goes in the income or expenses column, depending on the type. Then group by groups by currency and month, and the balance is income - expenses.

**How the category percentage works:**

I add up how much was spent in each category, separately for each currency. Then I calculate the total expenses of that currency, which is the denominator, and write it next to each row in `currency_total_expenses`. The share is the category total divided by that denominator, times 100. If a currency has no expenses, the denominator is 0, so before dividing I turn it into an empty value: the result is empty too and is shown as N/A instead of dividing by zero.

**How invalid rows are handled:**

First every column is converted to its type, and a value that cannot be converted (like "abc" as an amount or the ambiguous date 04/09/2026) becomes empty. Then each rule is checked on the whole column, and for every row I keep the names of the rules it breaks. Rows with no problems go to the valid table; the others go to the invalid table with their line number and the reasons. If an id appears twice, both rows are marked invalid because I cannot know which one is right. The original file is only read, never written.

## Release 1

AI was used as a complementary tutor when writing the code: explaining each .py
structure in `src`, correcting spelling errors, mainly to clear doubts and
understand what each file contributes to the repository. Mainly used in the
`src` files `models.py`, `services.py`, `storage.py` and `validation.py`.
