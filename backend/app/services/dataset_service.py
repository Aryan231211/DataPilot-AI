
import pandas as pd
from pathlib import Path


SUPPORTED_EXTENSIONS = {".csv", ".xlsx", ".xls"}


def load_dataset(file_path: str) -> pd.DataFrame:
    """Load a supported dataset into a Pandas DataFrame."""

    path = Path(file_path)
    extension = path.suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError("Unsupported file format.")

    if extension == ".csv":
        return pd.read_csv(path)

    return pd.read_excel(path)


def profile_dataset(df: pd.DataFrame) -> dict:
    """Generate an initial statistical and data-quality profile."""

    missing_values = df.isnull().sum()

    numeric_columns = df.select_dtypes(include="number")
    categorical_columns = df.select_dtypes(
        include=["object", "category", "string", "bool"]
    )

    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "column_names": df.columns.tolist(),
        "data_types": {
            column: str(dtype)
            for column, dtype in df.dtypes.items()
        },
        "missing_values": {
            column: int(count)
            for column, count in missing_values.items()
        },
        "missing_percentage": {
            column: round(float(missing_values[column] / len(df) * 100), 2)
            if len(df) > 0 else 0.0
            for column in df.columns
        },
        "duplicate_rows": int(df.duplicated().sum()),
        "numeric_summary": numeric_columns.describe().to_dict(),
        "categorical_summary": {
            column: {
                "unique_values": int(df[column].nunique()),
                "most_frequent": (
                    str(df[column].mode().iloc[0])
                    if not df[column].mode().empty else None
                ),
            }
            for column in categorical_columns.columns
        },
    }
