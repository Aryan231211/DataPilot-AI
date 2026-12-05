
from datetime import datetime, timezone


def generate_analysis_report(
    df,
    eda_report: dict,
    quality_report: dict,
) -> dict:
    """Generate a structured, analyst-style dataset report."""

    rows, columns = df.shape

    numerical_analysis = eda_report.get(
        "numerical_analysis", {}
    )
    categorical_analysis = eda_report.get(
        "categorical_analysis", {}
    )
    insights = eda_report.get("insights", [])
    warnings = quality_report.get("warnings", [])

    # 1. Executive summary
    missing_percentage = quality_report.get(
        "missing_percentage", 0.0
    )
    duplicate_rows = quality_report.get(
        "duplicate_rows", 0
    )
    warning_count = quality_report.get(
        "warning_count", 0
    )

    quality_score = quality_report.get("quality_score", 100.0)
    quality_status = quality_report.get(
        "quality_status", "Excellent"
    )
    score_breakdown = quality_report.get(
        "score_breakdown", {}
    )

    executive_summary = (
        f"The dataset contains {rows} rows and {columns} columns. "
        f"It has {len(numerical_analysis)} numerical columns and "
        f"{len(categorical_analysis)} categorical columns. "
        f"The analysis identified {len(insights)} statistical insights "
        f"and {warning_count} data-quality findings. "
        f"Overall data-quality status: {quality_status}."
    )

    # 2. Numerical findings
    numerical_findings = []

    for column, statistics in numerical_analysis.items():
        numerical_findings.append({
            "column": column,
            "mean": statistics["mean"],
            "median": statistics["median"],
            "minimum": statistics["minimum"],
            "maximum": statistics["maximum"],
            "standard_deviation": statistics[
                "standard_deviation"
            ],
        })

    # 3. Categorical findings
    categorical_findings = []

    for column, statistics in categorical_analysis.items():
        categorical_findings.append({
            "column": column,
            "unique_values": statistics["unique_values"],
            "top_values": statistics["top_values"],
        })

    # 4. Recommendations based on detected findings
    recommendations = []

    if missing_percentage > 0:
        recommendations.append(
            "Review missing values and choose an appropriate "
            "imputation or removal strategy."
        )

    if duplicate_rows > 0:
        recommendations.append(
            "Review duplicate records before removing them."
        )

    if quality_report.get("potential_outliers"):
        recommendations.append(
            "Investigate potential outliers before deciding "
            "whether they should be retained or treated."
        )

    if quality_report.get("constant_columns"):
        recommendations.append(
            "Review constant columns to determine whether "
            "they provide useful information."
        )

    if quality_report.get("high_cardinality_columns"):
        recommendations.append(
            "Review high-cardinality columns to identify "
            "possible identifiers."
        )

    if not recommendations:
        recommendations.append(
            "No major automated data-quality recommendations "
            "were identified. Review the dataset before analysis."
        )

    # 5. Final report
    return {
        "report_title": "DataPilot AI - Dataset Analysis Report",
        "generated_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "executive_summary": executive_summary,
        "dataset_overview": {
            "rows": int(rows),
            "columns": int(columns),
            "numerical_columns": len(numerical_analysis),
            "categorical_columns": len(categorical_analysis),
        },
        "data_quality": {
            "status": quality_status,
            "quality_score": quality_score,
            "score_breakdown": score_breakdown,
            "score_scale": "0-100",
            "missing_cells": quality_report.get(
                "missing_cells", 0
            ),
            "missing_percentage": missing_percentage,
            "duplicate_rows": duplicate_rows,
            "warning_count": warning_count,
            "warnings": warnings,
        },
        "numerical_findings": numerical_findings,
        "categorical_findings": categorical_findings,
        "statistical_insights": insights,
        "recommendations": recommendations,
        "limitations": [
            "Statistical correlations do not establish causation.",
            "Potential outliers require contextual review.",
            "Automated findings should be validated before "
            "making business decisions.",
        ],
    }
