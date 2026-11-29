
import math

import numpy as np
import pandas as pd


def analyze_dataset(df: pd.DataFrame) -> dict:
    """Generate exploratory data analysis results for a dataset."""

    numerical_analysis = {}
    categorical_analysis = {}
    distribution_analysis = {}
    correlation_analysis = {}
    insights = []

    # 1. Numerical analysis
    numeric_df = df.select_dtypes(include="number")

    for column in numeric_df.columns:
        series = numeric_df[column].dropna()

        if series.empty:
            continue

        numerical_analysis[str(column)] = {
            "count": int(series.count()),
            "mean": float(series.mean()),
            "median": float(series.median()),
            "standard_deviation": (
                float(series.std()) if len(series) > 1 else 0.0
            ),
            "minimum": float(series.min()),
            "maximum": float(series.max()),
            "skewness": (
                float(series.skew())
                if len(series) >= 3 and series.nunique() > 1
                else None
            ),
        }

        # 2. Distribution analysis
        counts, bin_edges = np.histogram(
            series.to_numpy(dtype=float),
            bins=min(10, max(1, series.nunique())),
        )

        distribution_analysis[str(column)] = {
            "histogram": [
                {
                    "bin_start": float(bin_edges[i]),
                    "bin_end": float(bin_edges[i + 1]),
                    "count": int(counts[i]),
                }
                for i in range(len(counts))
            ]
        }

        skewness = numerical_analysis[str(column)]["skewness"]

        if skewness is not None and abs(skewness) > 1:
            direction = "right" if skewness > 0 else "left"

            insights.append({
                "type": "distribution",
                "column": str(column),
                "message": (
                    f"'{column}' has a strongly {direction}-skewed "
                    "distribution."
                ),
            })

    # 3. Categorical analysis
    categorical_df = df.select_dtypes(
        include=["object", "category", "string", "bool"]
    )

    for column in categorical_df.columns:
        series = categorical_df[column]

        value_counts = series.value_counts(
            dropna=False
        ).head(10)

        categorical_analysis[str(column)] = {
            "unique_values": int(series.nunique()),
            "top_values": [
                {
                    "value": (
                        str(value) if not pd.isna(value) else "Missing"
                    ),
                    "count": int(count),
                }
                for value, count in value_counts.items()
            ],
        }

        if series.nunique() == 1 and series.notna().any():
            insights.append({
                "type": "categorical",
                "column": str(column),
                "message": (
                    f"'{column}' contains only one distinct value."
                ),
            })

    # 4. Correlation analysis
    if len(numeric_df.columns) >= 2:
        correlation_matrix = numeric_df.corr(method="pearson")

        for i, column_a in enumerate(correlation_matrix.columns):
            for column_b in correlation_matrix.columns[i + 1:]:
                correlation = correlation_matrix.loc[
                    column_a, column_b
                ]

                if pd.notna(correlation):
                    correlation_value = float(correlation)

                    correlation_analysis[
                        f"{column_a} vs {column_b}"
                    ] = correlation_value

                    if abs(correlation_value) >= 0.8:
                        direction = (
                            "positive"
                            if correlation_value > 0
                            else "negative"
                        )

                        insights.append({
                            "type": "correlation",
                            "columns": [
                                str(column_a),
                                str(column_b),
                            ],
                            "message": (
                                f"'{column_a}' and '{column_b}' "
                                f"have a strong {direction} correlation "
                                f"({correlation_value:.2f})."
                            ),
                        })

    # 5. Dataset overview
    return {
        "rows": int(df.shape[0]),
        "columns": int(df.shape[1]),
        "numerical_analysis": numerical_analysis,
        "categorical_analysis": categorical_analysis,
        "distribution_analysis": distribution_analysis,
        "correlation_analysis": correlation_analysis,
        "insights": insights,
        "insight_count": len(insights),
    }
