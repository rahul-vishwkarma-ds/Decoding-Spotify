import numpy as np
import pandas as pd
import pytest

from spotify_drift.data import GENRES
from spotify_drift.evaluation import EvaluationConfig
from spotify_drift.trends import account_test, position_means, trend_metrics

CONFIG = EvaluationConfig.from_yaml()


def drift_table(slopes, accounts=12, noise=0.2):
    """Accounts with songs at positions 2 to 51; slopes: {genre: slope of the drift}, 0 for the others."""
    rng = np.random.default_rng(0)
    positions = np.arange(2, 52)
    return pd.concat([
        pd.DataFrame({"user": f"{genre}-{i}", "genre": genre, "position": positions,
                      "drift": 3 + slope * positions + rng.normal(0, noise, len(positions))})
        for genre, slope in (dict.fromkeys(GENRES, 0.0) | slopes).items() for i in range(accounts)],
        ignore_index=True)


def test_position_means_by_hand():
    drift = pd.DataFrame({"user": ["a", "b", "a"], "genre": 1, "position": [2, 2, 3], "drift": [1., 3., 5.]})
    means = position_means(drift)
    assert means[["genre", "position", "mean", "n"]].to_numpy().tolist() == [[1, 2, 2, 2], [1, 3, 5, 1]]


def test_both_tests_find_a_slope_and_only_where_there_is_one():
    metrics = trend_metrics(drift_table({2: -0.01}), CONFIG)
    assert metrics["limit"] == 0.05 / 5
    flat, falling = metrics["genres"]["1"], metrics["genres"]["2"]
    for test in ("position_test", "account_test"):
        assert falling[test]["slope"] == pytest.approx(-0.01, abs=0.001)
        assert falling[test]["result"] == "closer"
        assert flat[test]["result"] == "no trend"
    assert falling["account_test"]["low"] < -0.01 < falling["account_test"]["high"]


def test_a_rising_drift_is_called_away():
    assert trend_metrics(drift_table({1: 0.01}), CONFIG)["genres"]["1"]["position_test"]["result"] == "away"


def test_the_account_test_by_hand():
    slopes = pd.Series([-1.0, -2.0, -3.0, -6.0])   # mean -3, SD sqrt(14 / 3), t = -3 / (SD / 2) = -2.777
    test = account_test(slopes, limit=0.05, interval_level=0.95)
    assert (test["slope"], test["sd"]) == (-3, pytest.approx((14 / 3) ** 0.5))
    assert test["p"] == pytest.approx(0.0692, abs=1e-4)
    assert test["result"] == "no trend"


def test_a_genre_with_one_account_is_an_error():
    drift = drift_table({})
    with pytest.raises(ValueError, match="Rock & Heavy.*1 account"):
        trend_metrics(drift[(drift.genre != 4) | (drift.user == "4-0")], CONFIG)


def test_a_genre_without_accounts_is_an_error():
    drift = drift_table({})
    with pytest.raises(ValueError, match="Rock & Heavy"):   # not a larger limit for the other four
        trend_metrics(drift[drift.genre != 4], CONFIG)


def test_an_account_with_one_song_is_an_error():
    drift = drift_table({})
    with pytest.raises(ValueError, match="2-3"):   # no slope, so not "closer" or "away"
        trend_metrics(drift[(drift.user != "2-3") | (drift.position == 7)], CONFIG)
