"""
measure.py
==========
Measures one run and writes it into a run folder (spotify_drift.experiments.Run): the drift of every
recommended song, or the shared songs of every pair of accounts with the same start songs.

    python scripts/measure.py --name ten_features   # -> experiments/r01_ten_features/
    python scripts/measure.py --name one_hot --set categorical=one_hot
    python scripts/measure.py --name songs --measure shared_songs

Settings of the drift: configs/drift.yaml, changed with --set. All runs of a plan: scripts/run_hypothesis.py.
"""

import argparse
from datetime import datetime
from pathlib import Path

from spotify_drift.config import Paths, parse_key_values
from spotify_drift.data import DATA_FILE, file_hash, load_playlists
from spotify_drift.drift import DriftConfig, DriftMetric
from spotify_drift.experiments import (
    MEASURES,
    Run,
    git_describe,
    package_versions,
    relative_to_project,
    write_json,
)
from spotify_drift.overlap import shared_songs


def measure_run(run, data_dir, measure="drift", changes=None):
    """Measure the data set and write the run folder."""
    playlists = load_playlists(data_dir)
    run.dir.mkdir(parents=True, exist_ok=True)
    details = {}
    if measure == "drift":
        cfg = DriftConfig.from_yaml(**(changes or {}))
        metric = DriftMetric(cfg).fit(playlists)
        measurements = metric.measure(playlists)
        cfg.to_yaml(run.dir / "drift.yaml")
        details = {"components": metric.n_components, "explained_variance": metric.explained_variance}
    else:
        measurements = shared_songs(playlists)
    measurements.to_csv(run.measurements_path, index=False)
    write_json(run.dir / "run_info.json", {
        "created": f"{datetime.now():%Y-%m-%dT%H:%M:%S}", "measure": measure,
        "data_dir": relative_to_project(data_dir), "playlists_sha256": file_hash(Path(data_dir) / DATA_FILE),
        "rows": len(measurements), **details, "git": git_describe(), "versions": package_versions()})
    print(f"{run.dir}: {measure}, {len(measurements)} rows")


def parse_args(argv=None):
    p = argparse.ArgumentParser(description="Measure the drift or the shared songs.")
    p.add_argument("--name", required=True, help="new folder experiments/r<NN>_<name>/")
    p.add_argument("--data-dir", type=Path, default=Paths.from_yaml().playlists,
                   help="cleaned data set (default: data/processed/79_accounts)")
    p.add_argument("--measure", choices=MEASURES, default="drift")
    p.add_argument("--set", action="append", metavar="KEY=VALUE", dest="changes",
                   help="change one setting of the drift, e.g. pca_variance=0.9; repeatable")
    return p.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    run = Run.create(Paths.from_yaml().experiments_dir, args.name)
    measure_run(run, args.data_dir, args.measure, parse_key_values(args.changes))


if __name__ == "__main__":
    main()
