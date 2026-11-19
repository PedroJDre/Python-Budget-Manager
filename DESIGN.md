# Design

## The decision: loading returns errors instead of raising them

The interesting choice in this release is what `storage.load()` does when it
meets a row it cannot accept.

The obvious implementation raises on the first bad row. It is shorter, and it
is what most file readers do. I chose instead to return two lists, the
transactions that loaded and the errors that did not, so the caller gets both
at once.

The reason is the user. The sample file has six broken rows. If loading
stopped at the first one, someone fixing that file would correct a row, run
the app again, discover the next error, and repeat six times. Returning both
lists means they see all six problems in one pass, and they still get a
working report from the six valid rows while they fix the rest.

What I gave up is simplicity at the call site. Every caller now has to unpack
a tuple and decide what to do with the errors, even when it does not care
about them. `cli.py` prints them at startup; the tests assert on them. That
is one extra line in each place, which was worth paying for an error report
the user can act on in a single run.

## Layering

Dependencies point inward, toward the business logic:

```
cli.py  ->  services.py  ->  models.py
cli.py  ->  storage.py   ->  validation.py  ->  models.py
```

`models.py` imports nothing from the project. `services.py` never touches a
file or reads the keyboard. `cli.py` contains no arithmetic at all: every
number it prints comes from `services.report()` already calculated.

The payoff shows up in the tests. Three of the four need no files, no
temporary directories and no simulated input, because the functions they test
only take values and return values.

Validation happens once, at the boundary. `parse_transaction()` is the only
way a `Transaction` gets built from raw input, and the dataclass is frozen, so
once an object exists it is known to be valid. Nothing downstream re-checks a
rule, and there is not a single `if amount > 0` outside `validation.py`.

## Exit ticket

**What did I verify?** That the six valid rows of the sample produce a balance
of exactly 1625.60, asserted in `test_report_on_sample_data`, and that each of
the six invalid rows is reported with the right line number, asserted in
`test_invalid_rows_are_reported_with_their_row_number`. The latter pins down
an off-by-one: the CSV header is line 1, so data rows are counted from 2.

**Which boundary changed my design?** Adding a transaction silently deleted
the six invalid rows from the working file. Loading drops them, so saving
writes them out of existence. That contradicts the rule about never changing
data silently. For Release 1 I documented it as a known limitation rather than
rewriting storage, but it is the clearest example of a decision in one layer
having a consequence two layers away.

**What would I refactor in Release 2?** `action_add` in `cli.py`. It asks four
questions and only then validates, so a single mistake discards all four
answers. Prompting field by field, with a retry on each, would use the same
validators and fix the worst part of the user experience.
