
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

        sample_size = int(series.count())
        mean = float(series.mean())

        standard_deviation = (
            float(series.std()) if sample_size > 1 else 0.0
        )

        q1 = float(series.quantile(0.25))
        q3 = float(series.quantile(0.75))
        iqr = q3 - q1

        variance = (
            float(series.var()) if sample_size > 1 else 0.0
        )

        coefficient_of_variation = (
            float(standard_deviation / abs(mean) * 100)
            if mean != 0 else None
        )

        # Apply the same IQR detection rules as quality_service.py.
        outlier_count = 0

        if sample_size >= 8 and iqr > 0:
            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr

            outlier_mask = (
                (series < lower_bound) | (series > upper_bound)
            )
            outlier_count = int(outlier_mask.sum())

        outlier_percentage = (
            round(outlier_count / sample_size * 100, 2)
            if sample_size else 0.0
        )

        numerical_analysis[str(column)] = {
            "count": sample_size,
            "sample_size": sample_size,
            "mean": mean,
            "median": float(series.median()),
            "standard_deviation": standard_deviation,
            "variance": variance,
            "minimum": float(series.min()),
            "maximum": float(series.max()),
            "skewness": (
                float(series.skew())
                if sample_size >= 3 and series.nunique() > 1
                else None
            ),
            "q1": q1,
            "q3": q3,
            "iqr": iqr,
            "coefficient_of_variation": coefficient_of_variation,
            "outlier_count": outlier_count,
            "outlier_percentage": outlier_percentage,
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
        non_missing = series.dropna()

        sample_size = int(len(non_missing))
        unique_values = int(non_missing.nunique())

        unique_value_ratio = (
            round(unique_values / sample_size, 4)
            if sample_size else 0.0
        )

        value_counts = series.value_counts(
            dropna=False
        ).head(10)

        non_missing_counts = non_missing.value_counts()

        if not non_missing_counts.empty:
            most_frequent_value = str(non_missing_counts.index[0])
            most_frequent_count = int(non_missing_counts.iloc[0])

            most_frequent_percentage = round(
                most_frequent_count / sample_size * 100, 2
            )
        else:
            most_frequent_value = None
            most_frequent_percentage = 0.0

        categorical_analysis[str(column)] = {
            "sample_size": sample_size,
            "unique_values": unique_values,
            "unique_value_ratio": unique_value_ratio,
            "most_frequent_value": most_frequent_value,
            "most_frequent_percentage": most_frequent_percentage,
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

        if unique_values == 1:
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
