"""Write reports to CSV files without ever touching the input file."""

from pathlib import Path


class ExportError(Exception):
    """A report cannot be written safely."""


def export_reports(reports, out_dir, source):
    """Write each DataFrame in reports (name -> DataFrame) to out_dir/name.csv.

    Refuses to write anything if a target would overwrite the source file.
    Missing values are written as N/A. Returns the paths written.
    """
    out_dir = Path(out_dir)
    targets = {name: out_dir / f"{name}.csv" for name in reports}

    for target in targets.values():
        if target.resolve() == Path(source).resolve():
            raise ExportError(
                f"Refusing to overwrite the input file {source}. "
                "Choose another output folder."
            )

    out_dir.mkdir(parents=True, exist_ok=True)
    for name, target in targets.items():
        reports[name].to_csv(target, index=False, na_rep="N/A")
    return list(targets.values())
