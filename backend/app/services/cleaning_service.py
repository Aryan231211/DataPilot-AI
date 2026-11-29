
import pandas as pd


def generate_cleaning_recommendations(df: pd.DataFrame) -> dict:
    """Analyze a dataset and suggest safe cleaning operations."""

    recommendations = []

    # 1. Missing values
    for column in df.columns:
        missing_count = int(df[column].isna().sum())

        if missing_count > 0:
            percentage = missing_count / len(df) * 100 if len(df) else 0

            if pd.api.types.is_numeric_dtype(df[column]):
                suggested_method = "median"
            else:
                suggested_method = "mode"

            recommendations.append({
                "operation": "handle_missing_values",
                "column": str(column),
                "affected_rows": missing_count,
                "missing_percentage": round(percentage, 2),
                "suggested_method": suggested_method,
                "description": (
                    f"Handle {missing_count} missing values in "
                    f"'{column}' using {suggested_method}."
                ),
                "requires_approval": True,
            })

    # 2. Duplicate rows
    duplicate_count = int(df.duplicated().sum())

    if duplicate_count > 0:
        recommendations.append({
            "operation": "remove_duplicates",
            "column": None,
            "affected_rows": duplicate_count,
            "suggested_method": "keep_first",
            "description": (
                f"Remove {duplicate_count} duplicate rows "
                "while keeping the first occurrence."
            ),
            "requires_approval": True,
        })

    # 3. Text whitespace
    text_columns = df.select_dtypes(
        include=["object", "string"]
    ).columns

    for column in text_columns:
        values = df[column].dropna()

        whitespace_count = int(
            values.astype(str).str.strip().ne(values.astype(str)).sum()
        )

        if whitespace_count > 0:
            recommendations.append({
                "operation": "trim_whitespace",
                "column": str(column),
                "affected_rows": whitespace_count,
                "suggested_method": "strip",
                "description": (
                    f"Remove leading and trailing whitespace "
                    f"from '{column}'."
                ),
                "requires_approval": True,
            })

    # 4. Constant columns
    for column in df.columns:
        non_null = df[column].dropna()

        if len(non_null) > 0 and non_null.nunique() == 1:
            recommendations.append({
                "operation": "review_constant_column",
                "column": str(column),
                "affected_rows": int(len(df)),
                "suggested_method": "manual_review",
                "description": (
                    f"'{column}' contains only one distinct value. "
                    "Review whether this column is useful."
                ),
                "requires_approval": True,
            })

    return {
        "total_recommendations": len(recommendations),
        "recommendations": recommendations,
    }

def apply_cleaning_operations(
    df: pd.DataFrame,
    operations: list[dict],
) -> dict:
    """Apply explicitly approved cleaning operations to a copy."""

    cleaned_df = df.copy(deep=True)
    applied_operations = []

    for operation in operations:
        operation_name = operation.get("operation")
        column = operation.get("column")
        method = operation.get("method")

        if operation_name == "handle_missing_values":
            if column not in cleaned_df.columns:
                raise ValueError(f"Unknown column: {column}")

            if method == "median":
                if not pd.api.types.is_numeric_dtype(cleaned_df[column]):
                    raise ValueError(
                        f"Median can only be used on numeric column '{column}'."
                    )

                fill_value = cleaned_df[column].median()

            elif method == "mean":
                if not pd.api.types.is_numeric_dtype(cleaned_df[column]):
                    raise ValueError(
                        f"Mean can only be used on numeric column '{column}'."
                    )

                fill_value = cleaned_df[column].mean()

            elif method == "mode":
                modes = cleaned_df[column].mode(dropna=True)

                if modes.empty:
                    raise ValueError(
                        f"Cannot calculate mode for '{column}'."
                    )

                fill_value = modes.iloc[0]

            elif method == "constant":
                if "value" not in operation:
                    raise ValueError("Constant method requires a value.")

                fill_value = operation["value"]

            else:
                raise ValueError(
                    f"Unsupported missing-value method: {method}"
                )

            affected_rows = int(cleaned_df[column].isna().sum())

            cleaned_df[column] = cleaned_df[column].fillna(fill_value)

            applied_operations.append({
                "operation": operation_name,
                "column": str(column),
                "method": method,
                "affected_rows": affected_rows,
            })

        elif operation_name == "remove_duplicates":
            before_count = len(cleaned_df)

            cleaned_df = cleaned_df.drop_duplicates(
                keep="first"
            ).reset_index(drop=True)

            affected_rows = before_count - len(cleaned_df)

            applied_operations.append({
                "operation": operation_name,
                "affected_rows": int(affected_rows),
            })

        elif operation_name == "trim_whitespace":
            if column not in cleaned_df.columns:
                raise ValueError(f"Unknown column: {column}")

            if not (
                pd.api.types.is_object_dtype(cleaned_df[column])
                or pd.api.types.is_string_dtype(cleaned_df[column])
            ):
                raise ValueError(
                    f"Column '{column}' is not a text column."
                )

            before = cleaned_df[column].copy()

            cleaned_df[column] = cleaned_df[column].map(
                lambda value: (
                    value.strip() if isinstance(value, str) else value
                )
            )

            affected_rows = int(
                (before != cleaned_df[column]).sum()
            )

            applied_operations.append({
                "operation": operation_name,
                "column": str(column),
                "affected_rows": affected_rows,
            })

        else:
            raise ValueError(
                f"Unsupported cleaning operation: {operation_name}"
            )

    return {
        "cleaned_dataframe": cleaned_df,
        "original_rows": int(len(df)),
        "cleaned_rows": int(len(cleaned_df)),
        "original_columns": int(len(df.columns)),
        "cleaned_columns": int(len(cleaned_df.columns)),
        "applied_operations": applied_operations,
        "total_operations": len(applied_operations),
    }
