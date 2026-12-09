import pandas as pd

from app.services.quality_service import analyze_data_quality


def test_detects_extreme_outlier():
    df = pd.DataFrame({
        "salary": [10, 11, 12, 13, 14, 15, 16, 100]
    })

    result = analyze_data_quality(df)

    assert len(result["potential_outliers"]) == 1

    outlier = result["potential_outliers"][0]

    assert outlier["column"] == "salary"
    assert outlier["count"] == 1
    assert outlier["lower_bound"] < 10
    assert outlier["upper_bound"] < 100


def test_skips_small_samples():
    df = pd.DataFrame({
        "salary": [10, 11, 12, 13, 100]
    })

    result = analyze_data_quality(df)

    assert result["potential_outliers"] == []


def test_skips_columns_with_zero_iqr():
    df = pd.DataFrame({
        "salary": [10, 10, 10, 10, 10, 10, 10, 100]
    })

    result = analyze_data_quality(df)

    assert result["potential_outliers"] == []


def test_ignores_missing_values_during_detection():
    df = pd.DataFrame({
        "salary": [10, 11, 12, 13, 14, 15, 16, 100, None]
    })

    result = analyze_data_quality(df)

    assert len(result["potential_outliers"]) == 1
    assert result["potential_outliers"][0]["count"] == 1


def test_outlier_details_include_values_and_statistics():
    df = pd.DataFrame({
        "salary": [10, 11, 12, 13, 14, 15, 16, 100]
    })

    result = analyze_data_quality(df)
    outlier = result["potential_outliers"][0]

    assert outlier["values"] == [100]
    assert outlier["percentage"] == 12.5
    assert outlier["sample_size"] == 8
    assert outlier["method"] == "IQR"
