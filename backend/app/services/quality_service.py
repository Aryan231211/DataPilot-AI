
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

        outlier_mask = (values < lower_bound) | (values > upper_bound)
        outlier_values = values[outlier_mask]

        outlier_count = int(len(outlier_values))

        if outlier_count > 0:
            outlier_details.append({
                "column": str(column),
                "count": outlier_count,
                "values": outlier_values.tolist(),
                "percentage": round(
                    (outlier_count / len(values)) * 100, 2
                ),
                "sample_size": int(len(values)),
                "method": "IQR",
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
        # 6. Overall data quality score

    missing_penalty = min(
        (missing_percentage / 100) * 40,
        40,
    )

    duplicate_penalty = min(
        (duplicate_percentage / 100) * 25,
        25,
    )

    constant_penalty = (
        (len(constant_columns) / columns) * 15
        if columns else 0
    )

    cardinality_penalty = (
        (len(high_cardinality_columns) / columns) * 10
        if columns else 0
    )

    total_outliers = sum(
        item["count"] for item in outlier_details
    )

    numeric_column_count = len(numeric.columns)

    outlier_penalty = (
        min(
            (total_outliers / (rows * numeric_column_count)) * 10,
            10,
        )
        if rows and numeric_column_count else 0
    )

    score_breakdown = {
        "missing_values_penalty": round(missing_penalty, 2),
        "duplicate_records_penalty": round(duplicate_penalty, 2),
        "constant_columns_penalty": round(constant_penalty, 2),
        "high_cardinality_penalty": round(cardinality_penalty, 2),
        "potential_outliers_penalty": round(outlier_penalty, 2),
    }

    quality_score = round(
        max(0, 100 - sum(score_breakdown.values())),
        2,
    )

    if quality_score >= 90:
        quality_status = "Excellent"
    elif quality_score >= 75:
        quality_status = "Good"
    elif quality_score >= 50:
        quality_status = "Needs review"
    else:
        quality_status = "Poor"

    return {
        "rows": int(rows),
        "columns": int(columns),
        "quality_score": quality_score,
        "quality_status": quality_status,
        "score_breakdown": score_breakdown,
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
