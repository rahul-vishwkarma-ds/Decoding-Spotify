"""
data.py
=======
From the raw file of the course to the cleaned playlists.

    playlists, info = clean(load_raw(), CleaningConfig.from_yaml())   # what scripts/prepare_data.py does
    playlists = load_playlists()                                      # data/processed/79_accounts

Cleaning: remove the copied playlists, standardize the ten features (mean 0, SD 1 over all rows), fill missing
values with the median of the genre (key and mode: the most frequent value).
"""

import ast
import hashlib
from dataclasses import dataclass
from pathlib import Path
from typing import ClassVar

import pandas as pd
from sklearn.preprocessing import StandardScaler

from spotify_drift.config import CONFIG_DIR, Paths, YamlConfig

GENRES = {1: "Pop & Mainstream", 2: "Urban & Contemporary", 3: "Electronic & Beat-Based", 4: "Rock & Heavy",
          5: "Roots, Jazz & Classical"}
FEATURES = ("popularity", "acousticness", "danceability", "energy", "instrumentalness", "liveness",
            "loudness", "speechiness", "tempo", "valence")
CATEGORICAL = ("key", "mode")
CONDITION = ["user", "gender", "age", "first_genre"]   # one playlist
START_POSITIONS = (0, 1)
SHORT_GAP = 5   # seconds; a song that starts this soon after the one before was hardly listened to
MIN_COPIED = 10   # songs at the same second that make a playlist a copy; copies share 48 or more, others 1
DATA_FILE, INFO_FILE = "playlists.csv", "preparation_info.json"

RAW_COLUMNS = {   # raw name -> name in the project; the other columns are not used
    "position": "position", "played_at": "played_at", "track.artists": "artist",
    "track.duration_ms": "duration_ms", "track.id": "track_id", "track.name": "track_name",
    "track.popularity": "popularity",
    "first_genre": "first_genre", "user": "user", "gender": "gender", "age": "age",
    "accousticness": "acousticness", **{name: name for name in (*FEATURES[2:], *CATEGORICAL)}}
COLUMNS = ["position", "user", "first_genre", "genre_label", "track_name", "track_id", "artist",
           "duration_ms", "gender", "age", *FEATURES, *CATEGORICAL, "played_at",
           "measured"]


@dataclass(frozen=True)
class CleaningConfig(YamlConfig):
    """configs/cleaning.yaml: the copied playlists."""

    default_path: ClassVar[Path] = CONFIG_DIR / "cleaning.yaml"

    remove_accounts: tuple[dict, ...]      # {user, copy_of}
    remove_playlists: tuple[dict, ...]     # {user, gender, age, first_genre}
    remove_as_in_report: tuple[str, ...]   # accounts that are no copies, but are missing in the report


def load_raw(path=None):
    """The raw file with the column names of the project."""
    path = Path(path or Paths.from_yaml().raw_data)
    raw = pd.read_csv(path, index_col=0)
    if missing := sorted(set(RAW_COLUMNS) - set(raw.columns)):
        raise ValueError(f"{path}: missing columns {missing}")
    return raw[list(RAW_COLUMNS)].rename(columns=RAW_COLUMNS)


def load_playlists(folder=None):
    """The cleaned playlists of a data set (default: the accounts of the report), by account and position."""
    path = Path(folder or Paths.from_yaml().playlists) / DATA_FILE
    if not path.exists():
        raise FileNotFoundError(f"{path} does not exist: run python scripts/prepare_data.py")
    return pd.read_csv(path)


def is_start_song(playlists):
    return playlists["position"].isin(START_POSITIONS)


def played_at(recommended):
    """Time stamps in whole seconds. Only for recommended songs: start songs have invented times."""
    return pd.to_datetime(recommended["played_at"], format="ISO8601", utc=True).dt.floor("s")


def shared_time_stamps(raw):
    """Pairs of playlists with the same songs at the same second: playlist_a, playlist_b, songs."""
    songs = raw[~is_start_song(raw)]
    names = [f"{user} ({gender} {age}, genre {genre})"
             for user, gender, age, genre in songs[CONDITION].itertuples(index=False)]
    songs = pd.DataFrame({"playlist": names, "time": played_at(songs), "track_id": songs["track_id"]})
    pairs = songs.merge(songs, on=["time", "track_id"], suffixes=("_a", "_b"))
    pairs = pairs[pairs["playlist_a"] < pairs["playlist_b"]]
    return pairs.groupby(["playlist_a", "playlist_b"]).size().rename("songs").reset_index()


def remove_copies(raw, cfg):
    """Remove the playlists listed in the config; stop if a copy is left."""
    keep = pd.Series(True, index=raw.index)
    accounts = [entry["user"] for entry in cfg.remove_accounts] + list(cfg.remove_as_in_report)
    for entry in [{"user": user} for user in accounts] + list(cfg.remove_playlists):
        rows = (raw[list(entry)] == pd.Series(entry)).all(axis=1)
        if not rows.any():
            raise ValueError(f"nothing to remove for {entry}: check configs/cleaning.yaml")
        keep &= ~rows
    playlists = raw[keep]
    left = shared_time_stamps(playlists)
    if len(left := left[left["songs"] >= MIN_COPIED]):
        pairs = "; ".join(f"{a} and {b}" for a, b in zip(left["playlist_a"], left["playlist_b"], strict=True))
        raise ValueError(f"copied playlists that are not in configs/cleaning.yaml: {pairs}")
    return playlists


def clean(raw, cfg):
    """(cleaned playlists, info): info holds what was removed, filled in and noticed."""
    playlists = remove_copies(raw, cfg).copy()
    info = describe(raw, playlists)

    playlists["measured"] = playlists["energy"].notna()   # False: the audio features are filled in below
    features, categorical = list(FEATURES), list(CATEGORICAL)
    playlists[features] = StandardScaler().fit_transform(playlists[features])
    by_genre = playlists.groupby("first_genre")
    playlists[features] = playlists[features].fillna(by_genre[features].transform("median"))
    most_frequent = by_genre[categorical].agg(lambda values: values.mode()[0])
    for name in categorical:
        playlists[name] = playlists[name].fillna(playlists["first_genre"].map(most_frequent[name]))

    playlists["artist"] = [", ".join(artist["name"] for artist in ast.literal_eval(text))
                           for text in playlists["artist"]]
    playlists["genre_label"] = playlists["first_genre"].map(GENRES)
    playlists["played_at"] = playlists["played_at"].mask(is_start_song(playlists))   # invented times
    return playlists[COLUMNS].sort_values(["user", "position"]).reset_index(drop=True), info


def describe(raw, playlists):
    """Counts before the missing values are filled in; plain numbers, for preparation_info.json."""
    start = is_start_song(playlists)
    missing = playlists["energy"].isna()   # a song has all audio features or none
    lengths = playlists.groupby("user").size().value_counts().sort_index()
    accounts = playlists.drop_duplicates("user")
    conditions = accounts.groupby(["gender", "age", "first_genre"]).size()
    recommended = playlists[~start].sort_values(["user", "position"])
    gaps = played_at(recommended).groupby(recommended["user"]).diff().dt.total_seconds().dropna()
    return {
        "raw": {"rows": len(raw), "accounts": raw["user"].nunique()},
        "rows": len(playlists), "accounts": len(accounts), "songs": playlists["track_id"].nunique(),
        "recommended_rows": int((~start).sum()),
        "accounts_per_genre": {str(g): int(n) for g, n in accounts.groupby("first_genre").size().items()},
        "accounts_per_gender": {g: int(n) for g, n in accounts.groupby("gender").size().items()},
        "accounts_per_age": {str(a): int(n) for a, n in accounts.groupby("age").size().items()},
        "accounts_per_condition": {"conditions": len(conditions), "min": int(conditions.min()),
                                   "max": int(conditions.max())},
        "playlist_lengths": {str(length): int(n) for length, n in lengths.items()},
        "rows_without_features": int(missing.sum()),
        "songs_without_features": playlists.loc[missing, "track_id"].nunique(),
        "start_songs_without_features": sorted(playlists.loc[missing & start, "track_name"].unique()),
        "songs_twice_in_a_playlist": int(playlists.duplicated(["user", "track_id"]).sum()),
        "seconds_between_songs": {"median": float(gaps.median()), "limit": SHORT_GAP,
                                  "share_below_limit": float((gaps < SHORT_GAP).mean()),
                                  "negative": int((gaps < 0).sum())},
    }


def file_hash(path):
    """SHA-256 of a file, to see whether results belong to the current data."""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()
