"""The cleaned data is the table of the original notebook, archive/EDA_viz.ipynb."""

import pandas as pd

from spotify_drift.config import PROJECT_ROOT
from spotify_drift.data import CleaningConfig, clean, load_raw

PLAYLISTS, INFO = clean(load_raw(), CleaningConfig.from_yaml())


def test_the_cleaned_data_is_the_same():
    original = pd.read_csv(PROJECT_ROOT / "archive/played_out_cleaned.csv", index_col=0)
    original["genre_label"] = original.genre_label.str.removesuffix(" Traditions")
    ours = PLAYLISTS.drop(columns=["played_at", "measured"])
    pd.testing.assert_frame_equal(ours, original, rtol=0, atol=1e-12)


def test_the_numbers_of_the_report():
    assert (INFO["raw"]["rows"], INFO["raw"]["accounts"]) == (4572, 89)
    assert (INFO["rows"], INFO["accounts"], INFO["songs"]) == (4057, 79, 681)
    assert (INFO["rows_without_features"], INFO["songs_without_features"]) == (249, 49)
    assert INFO["accounts_per_genre"] == {"1": 14, "2": 17, "3": 14, "4": 16, "5": 18}


def test_the_flaws_the_report_does_not_mention():
    assert INFO["start_songs_without_features"] == [
        "Kick, Push", 'Piano Sonata No. 14 in C-Sharp Minor, Op. 27 No. 2 "Moonlight": I. Adagio sostenuto']
    assert INFO["songs_twice_in_a_playlist"] == 13
    assert INFO["accounts_per_condition"] == {"conditions": 30, "min": 1, "max": 4}


def test_the_numbers_of_the_experiment():
    """docs/experiment.md describes the design as it is in the raw data."""
    raw = load_raw()
    # one account has a single song under a second condition
    raw = raw[raw.groupby(["user", "gender"]).user.transform("size") > 1]
    accounts = raw.drop_duplicates("user").groupby(["gender", "age", "first_genre"]).size()
    assert accounts.value_counts().to_dict() == {3: 27, 2: 2, 4: 1}
    assert raw[raw.position >= 2].groupby("user").size().value_counts().to_dict() == {50: 51, 48: 19, 49: 19}
    start = raw[raw.position < 2].groupby(["first_genre", "position"])["popularity"].first().unstack()
    old_and_new = [[56, 88], [64, 74], [45, 85], [67, 83], [70, 7]]
    assert start.to_numpy().tolist() == old_and_new
