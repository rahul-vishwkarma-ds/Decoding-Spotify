"""
overlap.py
==========
Songs that appear in more than one place.

    genre_overlap(playlists)        # songs per genre of the start songs, and how many appear only there
    genre_combinations(playlists)   # {(1, 4): 10, ...}: songs that appear in exactly these genres
    shared_songs(playlists)         # one row per pair of accounts with the same start songs
"""

from itertools import combinations

import pandas as pd

from spotify_drift.data import is_start_song, played_at


def genre_combinations(playlists):
    """{genres: number of songs that appear in exactly these genres}, start songs included."""
    genres = playlists.groupby("track_id")["first_genre"].agg(lambda values: tuple(sorted(set(values))))
    return {key: int(n) for key, n in genres.value_counts().items()}


def genre_overlap(playlists):
    """Per genre: the number of songs, and of songs that appear in no other genre (exclusive)."""
    found = genre_combinations(playlists)
    genres = sorted(playlists["first_genre"].unique())
    return pd.DataFrame({"songs": [sum(n for key, n in found.items() if genre in key) for genre in genres],
                         "exclusive": [found.get((genre,), 0) for genre in genres]},
                        index=pd.Index(genres, name="genre"))


def overlap_record(playlists):
    """The overlap between genres as plain numbers, for preparation_info.json."""
    table, found = genre_overlap(playlists), genre_combinations(playlists)
    shared, songs = sum(n for key, n in found.items() if len(key) > 1), sum(found.values())
    return {"songs_in_several_genres": shared, "share_in_several_genres": shared / songs,
            "mean_share_per_genre": float((1 - table["exclusive"] / table["songs"]).mean()),
            "per_genre": {str(genre): {"songs": int(row.songs), "exclusive": int(row.exclusive)}
                          for genre, row in table.iterrows()},
            "combinations": {"+".join(map(str, key)): n for key, n in found.items()}}


def shared_songs(playlists):
    """Pairs of accounts with the same start songs. similarity: songs in both playlists divided by songs in at
    least one of them (Jaccard index), without the start songs. days_apart: time between the two recordings
    (median of the times of the songs)."""
    recommended = playlists[~is_start_song(playlists)]
    recorded = played_at(recommended).groupby(recommended["user"]).median()
    rows = []
    for genre, group in recommended.groupby("first_genre"):
        accounts = [(user, songs["gender"].iloc[0], int(songs["age"].iloc[0]), set(songs["track_id"]))
                    for user, songs in group.groupby("user")]
        for (user_a, gender_a, age_a, a), (user_b, gender_b, age_b, b) in combinations(accounts, 2):
            rows.append({"genre": int(genre), "user_a": user_a, "user_b": user_b, "gender_a": gender_a,
                         "gender_b": gender_b, "age_a": age_a, "age_b": age_b,
                         "days_apart": abs(recorded[user_a] - recorded[user_b]).total_seconds() / 86400,
                         "similarity": len(a & b) / len(a | b)})
    return pd.DataFrame(rows)
