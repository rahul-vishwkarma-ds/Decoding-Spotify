"""
drift.py
========
Drift: how far is a recommended song from the two start songs of its playlist?

    metric = DriftMetric(DriftConfig.from_yaml()).fit(playlists)
    drift = metric.measure(playlists)   # one row per recommended song

drift = continuous + categorical
    continuous    Euclidean distance of the ten standardized features (nine audio features and popularity), or
                  of their principal components, to the mean of the two start songs
    categorical   how much key and mode differ from the start songs
"""

from dataclasses import dataclass
from pathlib import Path
from typing import ClassVar

import numpy as np
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler

from spotify_drift.config import CONFIG_DIR, YamlConfig
from spotify_drift.data import CATEGORICAL, FEATURES, START_POSITIONS, is_start_song

CATEGORICAL_DISTANCES = ("direct", "one_hot")
MEASURED_ONLY = (None, "songs", "all")
ONE_HOT_BITS = 12 + 2   # keys and modes; a feature that differs changes two of them


@dataclass(frozen=True)
class DriftConfig(YamlConfig):
    """configs/drift.yaml: how the distance is computed."""

    default_path: ClassVar[Path] = CONFIG_DIR / "drift.yaml"

    pca_variance: float | None
    categorical: str
    measured_only: str | None
    leave_out: tuple[str, ...]

    def __post_init__(self):
        if unknown := sorted(set(self.leave_out) - set(FEATURES)):
            raise ValueError(f"leave_out: unknown features {unknown}, known: {FEATURES}")
        if self.categorical not in CATEGORICAL_DISTANCES:
            raise ValueError(f"unknown distance {self.categorical!r}, known: {CATEGORICAL_DISTANCES}")
        if self.measured_only not in MEASURED_ONLY:
            raise ValueError(f"measured_only is {self.measured_only!r}, known: {MEASURED_ONLY}")
        if self.pca_variance is not None and not 0 < self.pca_variance < 1:
            raise ValueError(f"pca_variance must be a share between 0 and 1, got {self.pca_variance}")


class DriftMetric:
    """fit learns the principal components (if the settings ask for them), measure computes the drift."""

    def __init__(self, cfg):
        self.cfg = cfg
        self.features = [name for name in FEATURES if name not in cfg.leave_out]
        self.n_components = None        # None: the features themselves
        self.explained_variance = None
        self._scaler = self._pca = None

    def fit(self, playlists):
        if self.cfg.pca_variance is not None:
            self._scaler = StandardScaler().fit(playlists[self.features])
            self._pca = PCA().fit(self._scaler.transform(playlists[self.features]))
            cumulated = np.cumsum(self._pca.explained_variance_ratio_)
            self.n_components = int(np.argmax(cumulated >= self.cfg.pca_variance)) + 1
            self.explained_variance = float(cumulated[self.n_components - 1])
        return self

    def coordinates(self, playlists):
        """The space in which the continuous distance is measured, one row per song."""
        if self.cfg.pca_variance is None:
            return playlists[self.features].to_numpy(float)
        if self._pca is None:
            raise RuntimeError("call fit first: the settings ask for principal components")
        return self._pca.transform(self._scaler.transform(playlists[self.features]))[:, :self.n_components]

    def measure(self, playlists):
        """user, genre, gender, age, position, continuous, categorical, drift for every recommended song
        (measured_only: for those with measured audio features)."""
        playlists = playlists.sort_values(["user", "position"]).reset_index(drop=True)
        start = is_start_song(playlists)
        check_start_songs(playlists, start)
        recommended, users = ~start, playlists["user"]
        if self.cfg.measured_only:
            recommended &= playlists["measured"]
        if self.cfg.measured_only == "all":
            start &= playlists["measured"]
            if without := sorted(set(users) - set(users[start])):
                raise ValueError(f"accounts without a measured start song: {without}")

        coordinates = self.coordinates(playlists)
        columns = [f"x{i}" for i in range(coordinates.shape[1])]
        songs = playlists[["user"]].assign(**dict(zip(columns, coordinates.T, strict=True)))
        center = songs[start].groupby("user")[columns].mean().loc[users].to_numpy()

        categorical = playlists[list(CATEGORICAL)]
        # the most frequent value of two songs: the common one or, if they differ, the smaller one
        reference = categorical[start].groupby(users[start]).min().loc[users].to_numpy()
        differ = (categorical.to_numpy() != reference).sum(axis=1)
        bits, size = (2, ONE_HOT_BITS) if self.cfg.categorical == "one_hot" else (1, len(CATEGORICAL))

        result = playlists[["user", "first_genre", "gender", "age", "position"]].rename(
            columns={"first_genre": "genre"})
        result["continuous"] = np.linalg.norm(coordinates - center, axis=1)
        result["categorical"] = differ * bits / size
        result["drift"] = result["continuous"] + result["categorical"]
        return result[recommended].reset_index(drop=True)


def check_start_songs(playlists, start):
    """Every account needs exactly the positions 0 and 1; without them there is no reference."""
    positions = playlists[start].groupby("user")["position"].agg(tuple)
    wrong = [user for user in playlists["user"].unique() if positions.get(user) != START_POSITIONS]
    if wrong:
        raise ValueError(f"accounts without both start songs (positions {START_POSITIONS}): {wrong}")
