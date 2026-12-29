import pandas as pd
import pytest

from spotify_drift.overlap import genre_combinations, genre_overlap, shared_songs


def songs(user, genre, names, gender="F", age=20, day=1):
    times = [f"2025-12-{day:02d}T10:00:0{i}Z" for i in range(len(names))]
    return pd.DataFrame({"user": user, "first_genre": genre, "gender": gender, "age": age,
                         "track_id": ["s0", "s1", *names], "position": range(len(names) + 2),
                         "played_at": [None, None, *times]})


def test_songs_shared_between_genres():
    playlists = pd.DataFrame({"track_id": ["a", "b", "a", "b", "c", "a"], "first_genre": [1, 1, 2, 2, 2, 3]})
    table = genre_overlap(playlists)
    assert table.songs.to_dict() == {1: 2, 2: 3, 3: 1}
    assert table.exclusive.to_dict() == {1: 0, 2: 1, 3: 0}
    assert genre_combinations(playlists) == {(1, 2, 3): 1, (1, 2): 1, (2,): 1}


def test_similarity_of_two_accounts():
    pairs = shared_songs(pd.concat([songs("x", 1, "abc"), songs("y", 1, "bcd", gender="M", age=60, day=4)]))
    assert len(pairs) == 1
    pair = pairs.iloc[0]
    assert pair.similarity == pytest.approx(0.5)   # b, c of a, b, c, d; the start songs do not count
    assert (pair.genre, pair.gender_a, pair.gender_b, pair.age_a, pair.age_b) == (1, "F", "M", 20, 60)
    assert pair.days_apart == 3


def test_only_accounts_with_the_same_start_songs_are_compared():
    pairs = shared_songs(pd.concat([songs("x", 1, "abc"), songs("y", 2, "abc"), songs("z", 2, "abc")]))
    assert pairs[["user_a", "user_b", "similarity"]].to_numpy().tolist() == [["y", "z", 1.0]]
