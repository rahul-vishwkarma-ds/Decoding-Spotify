import numpy as np
import pandas as pd
import pytest

from spotify_drift.config import Paths
from spotify_drift.data import MIN_COPIED, CleaningConfig, clean, load_playlists, load_raw, shared_time_stamps

RAW = load_raw()
CONFIG = CleaningConfig.from_yaml()
PLAYLISTS, _ = clean(RAW, CONFIG)


def test_a_missing_column_is_named(tmp_path):
    pd.read_csv(Paths.from_yaml().raw_data, index_col=0).drop(columns="tempo").to_csv(tmp_path / "raw.csv")
    with pytest.raises(ValueError, match="tempo"):
        load_raw(tmp_path / "raw.csv")


def test_the_copied_playlists_are_found():
    shared = shared_time_stamps(RAW)
    copies = shared[shared.songs >= MIN_COPIED]
    accounts = {name.split(" (")[0] for name in (*copies.playlist_a, *copies.playlist_b)}
    assert accounts == {user for entry in CONFIG.remove_accounts for user in entry.values()}
    assert copies.songs.min() == 48
    assert shared.songs[shared.songs < MIN_COPIED].tolist() == [1, 1, 1]


def test_the_account_that_the_report_removed_is_not_a_copy():
    """Its session ends with the song that starts the next one; its other 48 songs were played earlier."""
    (user,) = CONFIG.remove_as_in_report
    shared = shared_time_stamps(RAW)
    pairs = shared[shared.playlist_a.str.startswith(user) | shared.playlist_b.str.startswith(user)]
    assert pairs.songs.max() == 1
    playlists, info = clean(RAW, CleaningConfig.from_yaml(remove_as_in_report=[]))
    assert info["accounts"] == 80
    assert (playlists.user == user).sum() == 51


def test_a_copy_that_is_not_on_the_list_stops_the_cleaning():
    incomplete = CleaningConfig.from_yaml(remove_accounts=list(CONFIG.remove_accounts[:-1]))
    with pytest.raises(ValueError, match="Thomas.*Daniel|Daniel.*Thomas"):
        clean(RAW, incomplete)


def test_an_account_on_the_list_that_does_not_exist_is_an_error():
    wrong = CleaningConfig.from_yaml(remove_as_in_report=["nobody"])
    with pytest.raises(ValueError, match="nobody"):
        clean(RAW, wrong)


def test_start_songs_have_no_time():
    """Their times in the raw file were invented when the start songs were added again."""
    assert PLAYLISTS.played_at.isna().equals(PLAYLISTS.position < 2)


def test_songs_with_filled_in_features_are_marked():
    raw = load_raw()
    missing = set(raw.loc[raw.energy.isna(), "track_id"])
    assert (~PLAYLISTS.measured).equals(PLAYLISTS.track_id.isin(missing))
    assert (~PLAYLISTS.measured).sum() == 249


def test_missing_values_become_the_median_of_the_genre():
    genre = PLAYLISTS[PLAYLISTS.first_genre == 2]
    kick_push = genre[genre.track_name == "Kick, Push"]
    known = genre[~genre.track_id.isin(RAW.track_id[RAW.energy.isna()])]
    assert np.allclose(kick_push.energy, known.energy.median())
    assert (kick_push.key == known.key.mode()[0]).all()


def test_the_saved_playlists_are_the_cleaned_raw_data():
    pd.testing.assert_frame_equal(load_playlists(), PLAYLISTS)
