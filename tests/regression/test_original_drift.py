"""The numbers of the report and of archive/drfit_analysis.ipynb."""

import pytest

from spotify_drift.data import load_playlists
from spotify_drift.drift import DriftConfig, DriftMetric
from spotify_drift.overlap import genre_combinations, genre_overlap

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
