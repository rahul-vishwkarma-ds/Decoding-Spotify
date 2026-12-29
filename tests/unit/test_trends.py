import numpy as np
import pandas as pd
import pytest

from spotify_drift.evaluation import EvaluationConfig
from spotify_drift.trends import position_means, trend_metrics

CONFIG = EvaluationConfig.from_yaml()


def drift_table(slopes, accounts=12, noise=0.2):
    """Accounts with songs at positions 2 to 51; slopes: {genre: slope of the drift}."""
    rng = np.random.default_rng(0)
    positions = np.arange(2, 52)
    return pd.concat([
        pd.DataFrame({"user": f"{genre}-{i}", "genre": genre, "position": positions,
                      "drift": 3 + slope * positions + rng.normal(0, noise, len(positions))})
        for genre, slope in slopes.items() for i in range(accounts)], ignore_index=True)


def test_position_means_by_hand():
    drift = pd.DataFrame({"user": ["a", "b", "a"], "genre": 1, "position": [2, 2, 3], "drift": [1., 3., 5.]})
    means = position_means(drift)
    assert means[["genre", "position", "mean", "n"]].to_numpy().tolist() == [[1, 2, 2, 2], [1, 3, 5, 1]]


def test_both_tests_find_a_slope_and_only_where_there_is_one():
    metrics = trend_metrics(drift_table({1: 0.0, 2: -0.01}), CONFIG)
    assert metrics["limit"] == 0.05 / 2
    flat, falling = metrics["genres"]["1"], metrics["genres"]["2"]
    for test in ("position_test", "account_test"):
        assert falling[test]["slope"] == pytest.approx(-0.01, abs=0.001)
        assert falling[test]["result"] == "closer"
        assert flat[test]["result"] == "no trend"
    assert falling["account_test"]["low"] < -0.01 < falling["account_test"]["high"]


def test_a_rising_drift_is_called_away():
    assert trend_metrics(drift_table({1: 0.01}), CONFIG)["genres"]["1"]["position_test"]["result"] == "away"


def test_a_genre_with_one_account_is_an_error():
    with pytest.raises(ValueError, match="Rock & Heavy.*1 account"):
        trend_metrics(drift_table({4: 0.0}, accounts=1), CONFIG)
