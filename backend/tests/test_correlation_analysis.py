import pandas as pd

from app.services.eda_service import analyze_dataset


def test_detects_strong_positive_correlation():
    df = pd.DataFrame({
        "sales": [10, 20, 30, 40, 50, 60],
        "advertising": [15, 25, 35, 45, 55, 65],
    })

    result = analyze_dataset(df)

    correlation = result["correlation_analysis"]["sales vs advertising"]

    assert correlation == 1.0


def test_detects_strong_negative_correlation():
    df = pd.DataFrame({
        "sales": [10, 20, 30, 40, 50, 60],
        "returns": [60, 50, 40, 30, 20, 10],
    })

    result = analyze_dataset(df)

    correlation = result["correlation_analysis"]["sales vs returns"]

    assert correlation == -1.0


def test_handles_constant_columns():
    df = pd.DataFrame({
        "sales": [10, 20, 30, 40, 50],
        "constant": [5, 5, 5, 5, 5],
    })

    result = analyze_dataset(df)

    assert "sales vs constant" not in result["correlation_analysis"]


def test_handles_missing_values():
    df = pd.DataFrame({
        "sales": [10, 20, None, 40, 50, 60],
        "advertising": [15, 25, 35, 45, None, 65],
    })

    result = analyze_dataset(df)

    correlation = result["correlation_analysis"]["sales vs advertising"]

    assert correlation == 1.0


def test_skips_insufficient_valid_observations():
    df = pd.DataFrame({
        "sales": [10, 20, None, None],
        "advertising": [15, None, 35, None],
    })

    result = analyze_dataset(df)

    assert result["correlation_analysis"] == {}


def test_correlation_analysis_includes_spearman_method():
    df = pd.DataFrame({
        "sales": [1, 2, 3, 4, 5, 6],
        "advertising": [1, 4, 9, 16, 25, 36],
    })

    result = analyze_dataset(df)

    pair = "sales vs advertising"

    assert result["correlation_details"][pair]["spearman"] == 1.0
    assert (
    result["correlation_details"][pair]["pearson"]
    == result["correlation_analysis"][pair]
)


def test_correlation_analysis_includes_pair_sample_size():
    df = pd.DataFrame({
        "sales": [10, 20, 30, None, 50],
        "advertising": [15, 25, 35, 45, 55],
    })

    result = analyze_dataset(df)

    pair = "sales vs advertising"
    details = result["correlation_details"][pair]

    assert details["sample_size"] == 4
    assert details["pearson"] == 1.0
    assert result["correlation_analysis"][pair] == 1.0


def test_classifies_very_strong_correlation():
    df = pd.DataFrame({
        "sales": [1, 2, 3, 4, 5, 6],
        "advertising": [2, 4, 6, 8, 10, 12],
    })

    result = analyze_dataset(df)

    assert any(
        "very strong" in insight["message"].lower()
        for insight in result["insights"]
        if insight["type"] == "correlation"
    )
