
import pandas as pd


def analyze_data_quality(df: pd.DataFrame) -> dict:
    """Analyze dataset quality and return structured findings."""

    rows, columns = df.shape
    total_cells = rows * columns

    missing_by_column = df.isna().sum()
    missing_cells = int(missing_by_column.sum())

    duplicate_rows = int(df.duplicated().sum())

    constant_columns = []
    high_cardinality_columns = []
    outlier_details = []

    warnings = []

    # 1. Missing values
    for column, count in missing_by_column.items():
        if count > 0:
            percentage = (int(count) / rows * 100) if rows else 0

            warnings.append({
                "code": "MISSING_VALUES",
                "severity": "warning",
                "column": str(column),
                "message": (
                    f"{int(count)} missing values "
                    f"({percentage:.2f}%) in '{column}'."
                ),
            })

    # 2. Duplicate records
    if duplicate_rows > 0:
        warnings.append({
            "code": "DUPLICATE_ROWS",
            "severity": "warning",
            "column": None,
            "message": f"{duplicate_rows} duplicate rows detected.",
        })

    # 3. Constant columns
    for column in df.columns:
        non_null = df[column].dropna()

        if len(non_null) > 0 and non_null.nunique() == 1:
            constant_columns.append(str(column))

            warnings.append({
                "code": "CONSTANT_COLUMN",
                "severity": "warning",
                "column": str(column),
                "message": (
                    f"Column '{column}' contains only one distinct value."
                ),
            })

    # 4. High-cardinality categorical columns
    categorical = df.select_dtypes(
        include=["object", "category", "string"]
    )

    for column in categorical.columns:
        unique_count = int(df[column].nunique())
        non_null_count = int(df[column].notna().sum())

        if (
            unique_count >= 20
            and non_null_count > 0
            and unique_count / non_null_count >= 0.90
        ):
            high_cardinality_columns.append(str(column))

            warnings.append({
                "code": "HIGH_CARDINALITY",
                "severity": "info",
                "column": str(column),
                "message": (
                    f"Column '{column}' has many distinct values. "
                    "Check whether it is an identifier."
                ),
            })

    # 5. Numerical outlier detection using the IQR method
    numeric = df.select_dtypes(include="number")

    for column in numeric.columns:
        values = numeric[column].dropna()

        # Avoid unstable outlier detection on very small samples.
        if len(values) < 8:
            continue

        q1 = values.quantile(0.25)
        q3 = values.quantile(0.75)
        iqr = q3 - q1

        if iqr == 0:
            continue

        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 1.5 * iqr

        outlier_count = int(
            ((values < lower_bound) | (values > upper_bound)).sum()
        )

        if outlier_count > 0:
            outlier_details.append({
                "column": str(column),
                "count": outlier_count,
                "lower_bound": float(lower_bound),
                "upper_bound": float(upper_bound),
            })

            warnings.append({
                "code": "POTENTIAL_OUTLIERS",
                "severity": "info",
                "column": str(column),
                "message": (
                    f"{outlier_count} potential outliers detected "
                    f"in '{column}' using the IQR method."
                ),
            })

    missing_percentage = (
        round(missing_cells / total_cells * 100, 2)
        if total_cells else 0.0
    )

    duplicate_percentage = (
        round(duplicate_rows / rows * 100, 2)
        if rows else 0.0
    )

    return {
        "rows": int(rows),
        "columns": int(columns),
        "missing_cells": missing_cells,
        "missing_percentage": missing_percentage,
        "duplicate_rows": duplicate_rows,
        "duplicate_percentage": duplicate_percentage,
        "constant_columns": constant_columns,
        "high_cardinality_columns": high_cardinality_columns,
        "potential_outliers": outlier_details,
        "warning_count": len(warnings),
        "warnings": warnings,
    }
