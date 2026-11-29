
from pathlib import Path

import pandas as pd


SUPPORTED_EXPORT_FORMATS = {"csv", "xlsx"}


def export_cleaned_dataset(
    df: pd.DataFrame,
    output_path: str | Path,
    file_format: str,
) -> Path:
    """
    Export a cleaned DataFrame to CSV or Excel.

    The original DataFrame is not modified.
    """

    normalized_format = file_format.lower().strip()

    if normalized_format not in SUPPORTED_EXPORT_FORMATS:
        raise ValueError(
            "Unsupported export format. Choose CSV or XLSX."
        )

    output_path = Path(output_path)

    expected_extension = f".{normalized_format}"

    if output_path.suffix.lower() != expected_extension:
        raise ValueError(
            f"Output filename must end with {expected_extension}."
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        if normalized_format == "csv":
            df.to_csv(output_path, index=False, encoding="utf-8-sig")

        elif normalized_format == "xlsx":
            df.to_excel(output_path, index=False, engine="openpyxl")

    except (OSError, ValueError, ImportError) as exc:
        output_path.unlink(missing_ok=True)
        raise ValueError(
            f"Unable to export cleaned dataset: {exc}"
        ) from exc

    return output_path
