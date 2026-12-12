import pandas as pd

from app.services.eda_service import analyze_dataset


def test_categorical_analysis_includes_frequency_statistics():
    df = pd.DataFrame({
        "department": [
            "IT", "IT", "IT", "HR", "HR",
            "Finance", "IT", "HR", "IT", "Finance"
        ]
    })

    result = analyze_dataset(df)
    stats = result["categorical_analysis"]["department"]

    assert stats["sample_size"] == 10
    assert stats["unique_values"] == 3
    assert stats["unique_value_ratio"] == 0.3
    assert stats["most_frequent_value"] == "IT"
    assert stats["most_frequent_percentage"] == 50.0


def test_categorical_analysis_ignores_missing_values_in_frequency():
    df = pd.DataFrame({
        "department": [
            "IT", "IT", "HR", None, "Finance", None
        ]
    })

    result = analyze_dataset(df)
    stats = result["categorical_analysis"]["department"]

    assert stats["sample_size"] == 4
    assert stats["unique_values"] == 3
    assert stats["most_frequent_value"] == "IT"
    assert stats["most_frequent_percentage"] == 50.0


def test_categorical_analysis_handles_empty_column():
    df = pd.DataFrame({
        "department": [None, None, None]
    })

    result = analyze_dataset(df)
    stats = result["categorical_analysis"]["department"]

    assert stats["sample_size"] == 0
    assert stats["unique_values"] == 0
    assert stats["unique_value_ratio"] == 0.0
    assert stats["most_frequent_value"] is None
    assert stats["most_frequent_percentage"] == 0.0


def test_categorical_analysis_preserves_existing_top_values():
    df = pd.DataFrame({
        "department": ["IT", "IT", "HR", "Finance"]
    })

    result = analyze_dataset(df)
    stats = result["categorical_analysis"]["department"]

    assert len(stats["top_values"]) == 3
    assert stats["top_values"][0]["value"] == "IT"
    assert stats["top_values"][0]["count"] == 2
