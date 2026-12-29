"""The numbers of the report and of archive/drfit_analysis.ipynb."""

import pytest

from spotify_drift.data import load_playlists
from spotify_drift.drift import DriftConfig, DriftMetric
from spotify_drift.evaluation import EvaluationConfig
from spotify_drift.overlap import genre_combinations, genre_overlap
from spotify_drift.trends import trend_metrics

PLAYLISTS = load_playlists()
DRIFT = DriftMetric(DriftConfig.from_yaml()).fit(PLAYLISTS).measure(PLAYLISTS)


def test_table_1_songs_per_genre():
    table = genre_overlap(PLAYLISTS)
    assert table.songs.tolist() == [131, 159, 175, 138, 167]
    assert table.exclusive.tolist() == [93, 114, 146, 95, 167]


def test_figure_1_songs_shared_between_genres():
    combinations = genre_combinations(PLAYLISTS)
    shared = {genres: n for genres, n in combinations.items() if len(genres) > 1}
    assert shared == {(2, 3): 4, (3, 4): 5, (2, 4): 15, (1, 3): 5, (1, 2): 8, (1, 4): 10, (2, 3, 4): 4,
                      (1, 2, 3): 6, (1, 3, 4): 1, (1, 2, 4): 4, (1, 2, 3, 4): 4}
    assert (sum(shared.values()), sum(combinations.values())) == (66, 681)   # 9.7 %, not 21 %


def test_table_2_drift_per_genre():
    table = DRIFT.groupby("genre").drift.agg(["mean", "std", "count"]).round(3)
    assert table["mean"].tolist() == [3.345, 3.418, 3.452, 3.195, 3.785]
    assert table["std"].tolist() == [0.750, 1.285, 0.864, 1.035, 0.805]
    assert table["count"].tolist() == [697, 836, 682, 793, 891]


def test_six_components_keep_90_7_percent_of_the_variance():
    metric = DriftMetric(DriftConfig.from_yaml(pca_variance=0.9)).fit(PLAYLISTS)
    assert (metric.n_components, round(metric.explained_variance, 3)) == (6, 0.907)
    assert metric.explained_variance == pytest.approx(0.9067, abs=1e-4)


def test_regression_per_genre():
    metrics = trend_metrics(DRIFT, EvaluationConfig.from_yaml())
    assert metrics["limit"] == pytest.approx(0.01)
    tests = [genre["position_test"] for genre in metrics["genres"].values()]
    assert [round(test["slope"], 4) for test in tests] == [0.0003, -0.0020, -0.0059, -0.0017, -0.0068]
    assert [round(test["se"], 4) for test in tests] == [0.0019, 0.0036, 0.0020, 0.0038, 0.0019]
    assert [round(test["p"], 4) for test in tests] == [0.8720, 0.5849, 0.0045, 0.6532, 0.0006]
    assert [round(test["r2"], 4) for test in tests] == [0.0005, 0.0063, 0.1562, 0.0042, 0.2195]
    assert [round(test["breusch_pagan"], 4) for test in tests] == [0.7561, 3.9031, 0.0227, 3.2351, 2.3521]
    assert [round(test["breusch_pagan_p"], 4) for test in tests] == [0.3845, 0.0482, 0.8803, 0.0721, 0.1251]
    assert [test["result"] for test in tests] == ["no trend", "no trend", "closer", "no trend", "closer"]
