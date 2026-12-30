import pandas as pd
import pytest

from spotify_drift.data import FEATURES
from spotify_drift.drift import DriftConfig, DriftMetric


def playlist(user="a", **columns):
    """Two start songs and one recommended song; everything 0 unless given."""
    values = dict.fromkeys((*FEATURES, "key", "mode"), [0, 0, 0]) | columns
    return pd.DataFrame({"user": user, "position": [0, 1, 2], "first_genre": 1, "gender": "F", "age": 20,
                         "measured": True, **values})


def config(**settings):
    return DriftConfig(**{"pca_variance": None, "categorical": "direct", "measured_only": None,
                          "leave_out": ()} | settings)


def drift(playlists, **settings):
    return DriftMetric(config(**settings)).fit(playlists).measure(playlists)


def test_distance_to_the_mean_of_the_start_songs():
    row = drift(playlist(energy=[0, 2, 4], tempo=[1, 1, 5])).iloc[0]
    assert (row.position, row.continuous, row.categorical, row.drift) == (2, 5, 0, 5)   # sqrt(3^2 + 4^2)


@pytest.mark.parametrize(("categorical", "one", "both"), [("direct", 0.5, 1), ("one_hot", 2 / 14, 4 / 14)])
def test_key_and_mode(categorical, one, both):
    other_key, other_key_and_mode = playlist(key=[3, 3, 5]), playlist(key=[3, 3, 5], mode=[1, 1, 0])
    assert drift(other_key, categorical=categorical).drift[0] == pytest.approx(one)
    assert drift(other_key_and_mode, categorical=categorical).drift[0] == pytest.approx(both)


def test_if_the_start_songs_differ_the_smaller_value_counts():
    assert drift(playlist(key=[7, 1, 1])).categorical[0] == 0
    assert drift(playlist(key=[7, 1, 7])).categorical[0] == 0.5


def test_components_keep_the_wanted_variance():
    songs = pd.concat([playlist(user, energy=[0, 1, i], loudness=[0, 1, i], tempo=[i % 3, 0, 1])
                       for i, user in enumerate("abcdef")])
    metric = DriftMetric(config(pca_variance=0.6)).fit(songs)
    assert metric.n_components == 1   # energy and loudness are the same, two thirds of the variance
    assert metric.explained_variance == pytest.approx(2 / 3, abs=0.05)


def test_songs_without_measured_features_can_be_left_out():
    songs = pd.concat([playlist("a", energy=[0, 2, 4], measured=[True, False, True]),
                       playlist("b", energy=[0, 2, 4], measured=[True, True, False])])
    assert drift(songs).drift.tolist() == [3, 3]
    assert drift(songs, measured_only="songs").set_index("user").drift.to_dict() == {"a": 3}
    assert drift(songs, measured_only="all").set_index("user").drift.to_dict() == {"a": 4}   # to 0, not to 1


def test_features_can_be_left_out():
    songs = playlist(energy=[0, 2, 4], popularity=[1, 1, 5])
    assert drift(songs).drift[0] == 5   # sqrt(3^2 + 4^2)
    assert drift(songs, leave_out=("popularity",)).drift[0] == 3


def test_components_ignore_the_features_that_are_left_out():
    songs = pd.concat([playlist(user, energy=[0, 1, i], tempo=[i % 3, 0, 1])
                       for i, user in enumerate("abcdef")])
    metric = DriftMetric(config(pca_variance=0.9, leave_out=("tempo",))).fit(songs)
    assert (metric.n_components, metric.explained_variance) == (1, pytest.approx(1))   # only energy is left


def test_a_playlist_without_a_measured_start_song_is_an_error():
    with pytest.raises(ValueError, match="measured start song.*'b'"):
        drift(pd.concat([playlist("a"), playlist("b", measured=[False, False, True])]), measured_only="all")


def test_a_missing_start_song_is_an_error():
    with pytest.raises(ValueError, match="start songs.*'b'"):
        drift(pd.concat([playlist("a"), playlist("b").iloc[1:]]))


def test_unknown_settings_are_errors():
    with pytest.raises(ValueError, match="hamming"):
        config(categorical="hamming")
    with pytest.raises(ValueError, match="pca_variance"):
        config(pca_variance=6)
    with pytest.raises(ValueError, match="everything"):
        config(measured_only="everything")
    with pytest.raises(ValueError, match="populartiy"):
        config(leave_out=("populartiy",))
