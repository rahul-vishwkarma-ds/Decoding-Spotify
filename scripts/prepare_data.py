"""
prepare_data.py
===============
Cleans the raw file and records what was done.

    python scripts/prepare_data.py   # -> data/processed/79_accounts/: playlists.csv, preparation_info.json
    python scripts/prepare_data.py data/processed/80_accounts --set "remove_as_in_report=[]"

Settings: configs/cleaning.yaml, changed with --set. preparation_info.json holds the settings, the hashes of
both files and the counts used in the README and the reports (accounts, missing values, shared songs).
"""

import argparse
from pathlib import Path

from spotify_drift.config import Paths, parse_key_values
from spotify_drift.data import DATA_FILE, INFO_FILE, CleaningConfig, clean, file_hash, load_raw
from spotify_drift.experiments import git_describe, package_versions, relative_to_project, write_json
from spotify_drift.overlap import overlap_record


def prepare(folder, changes=None):
    """Clean the raw file with these changes to configs/cleaning.yaml and write the data set."""
    cfg = CleaningConfig.from_yaml(**(changes or {}))
    raw_file, data_file = Paths.from_yaml().raw_data, folder / DATA_FILE
    playlists, info = clean(load_raw(raw_file), cfg)
    folder.mkdir(parents=True, exist_ok=True)
    playlists.to_csv(data_file, index=False)
    write_json(folder / INFO_FILE, {
        "raw_file": relative_to_project(raw_file), "raw_sha256": file_hash(raw_file),
        "playlists_sha256": file_hash(data_file), "cleaning": cfg.to_dict(), **info,
        "genre_overlap": overlap_record(playlists),
        "git": git_describe(), "versions": package_versions()})
    print(f"{folder}: {info['rows']} rows, {info['accounts']} accounts, {info['songs']} songs")


def parse_args(argv=None):
    p = argparse.ArgumentParser(description="Clean the raw data.")
    p.add_argument("folder", type=Path, nargs="?", default=Paths.from_yaml().playlists,
                   help="folder of the data set (default: data/processed/79_accounts)")
    p.add_argument("--set", action="append", metavar="KEY=VALUE", dest="changes",
                   help="change one setting; repeatable")
    return p.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    prepare(args.folder, parse_key_values(args.changes))


if __name__ == "__main__":
    main()
