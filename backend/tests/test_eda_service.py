import pandas as pd

from app.services.eda_service import analyze_dataset


def test_numerical_analysis_includes_advanced_statistics():
    df = pd.DataFrame({
        "salary": [10, 11, 12, 13, 14, 15, 16, 100]
    })

    result = analyze_dataset(df)
    stats = result["numerical_analysis"]["salary"]

    assert stats["sample_size"] == 8
    assert stats["q1"] == 11.75
    assert stats["q3"] == 15.25
    assert stats["iqr"] == 3.5
    assert stats["variance"] == df["salary"].var()
    assert stats["coefficient_of_variation"] is not None
    assert stats["outlier_count"] == 1
    assert stats["outlier_percentage"] == 12.5


def test_numerical_analysis_ignores_missing_values():
    df = pd.DataFrame({
        "salary": [10, 11, 12, 13, 14, 15, 16, 100, None]
    })

    result = analyze_dataset(df)
    stats = result["numerical_analysis"]["salary"]

    assert stats["sample_size"] == 8
    assert stats["outlier_count"] == 1
    assert stats["outlier_percentage"] == 12.5


def test_constant_column_has_zero_variance_and_no_outliers():
    df = pd.DataFrame({
        "score": [10, 10, 10, 10, 10, 10, 10, 10]
    })

    result = analyze_dataset(df)
    stats = result["numerical_analysis"]["score"]

    assert stats["variance"] == 0.0
    assert stats["iqr"] == 0.0
    assert stats["outlier_count"] == 0
    assert stats["outlier_percentage"] == 0.0


def test_small_sample_skips_outlier_detection():
    df = pd.DataFrame({
        "salary": [10, 11, 12, 13, 100]
    })

    result = analyze_dataset(df)
    stats = result["numerical_analysis"]["salary"]

    assert stats["sample_size"] == 5
    assert stats["outlier_count"] == 0
    assert stats["outlier_percentage"] == 0.0


def test_zero_mean_has_undefined_coefficient_of_variation():
    df = pd.DataFrame({
        "measurement": [-2, -1, 0, 0, 0, 1, 2]
    })

    result = analyze_dataset(df)
    stats = result["numerical_analysis"]["measurement"]

    assert stats["mean"] == 0.0
    assert stats["coefficient_of_variation"] is None
