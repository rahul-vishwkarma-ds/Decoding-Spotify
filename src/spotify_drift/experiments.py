"""
experiments.py
==============
A plan lists the runs that answer a question, a run folder keeps everything about one of them.

    plan = HypothesisPlan.from_folder("experiments/01_first_song_effect")   # hypothesis.yaml
    plan.runs["r02_six_components"].drift    # {"pca_variance": 0.9}

    run = Run("experiments/01_first_song_effect/r01_ten_features")
    run.info, run.metrics                    # the recorded files
    run.measurements                         # drift of every song
"""

import json
import platform
import re
import subprocess
from dataclasses import dataclass, field
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

import pandas as pd
import yaml

from spotify_drift.config import PROJECT_ROOT, Paths
from spotify_drift.data import DATA_FILE, INFO_FILE, CleaningConfig, file_hash
from spotify_drift.drift import DriftConfig
from spotify_drift.evaluation import EvaluationConfig

TESTS = {"position_trend": ("drift",), "groups": ("drift", "shared_songs")}   # test: measures it can use
MEASURES = ("drift", "shared_songs")
PACKAGES = ("numpy", "pandas", "scipy", "scikit-learn", "statsmodels")
RUN_LABEL = re.compile(r"r\d\d_\w+")


@dataclass(frozen=True)
class DataPlan:
    """One cleaned data set, data/processed/<name>/."""

    name: str
    cleaning: dict   # changes to configs/cleaning.yaml

    @property
    def dir(self):
        return Paths.from_yaml().playlists.parent / self.name

    @property
    def info(self):
        """preparation_info.json, or None if the data set does not exist."""
        path = self.dir / INFO_FILE
        return read_json(path) if path.exists() else None

    def check(self, info):
        """Stop if the existing data set (its info) was made in another way, or was changed afterwards."""
        for key, value in CleaningConfig.from_yaml(**self.cleaning).to_dict().items():
            if info["cleaning"].get(key) != value:
                raise ValueError(f"{self.dir} was made with other settings: {key} is not as in the plan and "
                                 "configs/cleaning.yaml. Delete the folder to make it again")
        if info["raw_sha256"] != file_hash(Paths.from_yaml().raw_data):
            raise ValueError(f"{self.dir} was made from another raw file. Delete the folder to make it again")
        if info["playlists_sha256"] != file_hash(self.dir / DATA_FILE):
            raise ValueError(f"{self.dir / DATA_FILE} was changed after it was made")


@dataclass(frozen=True)
class RunPlan:
    """One run: what is measured, on which data, with which changes to configs/drift.yaml."""

    data: str
    measure: str = "drift"
    drift: dict = field(default_factory=dict)


@dataclass(frozen=True)
class HypothesisPlan:
    """experiments/<plan>/hypothesis.yaml: a statement, the test for it, data sets and runs."""

    folder: Path
    statement: str
    test: str
    data: dict[str, DataPlan]
    runs: dict[str, RunPlan]

    def __post_init__(self):
        if self.test not in TESTS:
            raise ValueError(f"unknown test {self.test!r}, known: {tuple(TESTS)}")
        for label, run in self.runs.items():
            if not RUN_LABEL.fullmatch(label):
                raise ValueError(f"run label must look like r01_ten_features, got {label!r}")
            if run.data not in self.data:
                raise ValueError(f"{label}: unknown data set {run.data!r}, known: {tuple(self.data)}")
            if run.measure not in MEASURES:
                raise ValueError(f"{label}: unknown measure {run.measure!r}, known: {MEASURES}")
            if run.measure not in TESTS[self.test]:
                raise ValueError(f"{label}: the test {self.test} cannot use the measure {run.measure}")

    @classmethod
    def from_folder(cls, folder):
        """Read <folder>/hypothesis.yaml. A run without data uses the first data set. Unknown or missing keys
        raise a TypeError."""
        folder = Path(folder)
        raw = yaml.safe_load((folder / "hypothesis.yaml").read_text())
        data = {name: DataPlan(name, changes or {}) for name, changes in raw.pop("data").items()}
        runs = {label: RunPlan(**{"data": next(iter(data)), **(changes or {})})
                for label, changes in raw.pop("runs").items()}
        return cls(folder=folder, data=data, runs=runs, **raw)

    def check_run(self, label, run):
        """Stop if this existing run was made with other data or settings than the plan and configs/ have."""
        plan, info = self.runs[label], run.info
        data = self.data[plan.data]
        problem = None
        if (found := Path(info["data_dir"]).name) != data.name:
            problem = f"it used the data set {found}, the plan has {data.name}"
        elif info["measure"] != plan.measure:
            problem = f"it measured {info['measure']}, the plan has {plan.measure}"
        elif info["playlists_sha256"] != file_hash(data.dir / DATA_FILE):
            problem = "it was made from other data"
        elif plan.measure == "drift":
            problem = difference(DriftConfig.from_yaml(run.dir / "drift.yaml"),
                                 DriftConfig.from_yaml(**plan.drift))
        if not problem and run.is_evaluated:
            if (test := read_json(run.evaluation_dir / "evaluation_info.json")["test"]) != self.test:
                problem = f"its test is {test}, the plan has {self.test}"
        if not problem and run.is_evaluated:
            problem = difference(EvaluationConfig.from_yaml(run.evaluation_dir / "evaluation.yaml"),
                                 EvaluationConfig.from_yaml())
        if problem:
            raise ValueError(f"{label} does not fit the plan: {problem}. Use another folder (--out)")


def difference(found, expected):
    """The first setting in which two configs differ, as text; None if they are equal."""
    for key, value in expected.to_dict().items():
        if (other := found.to_dict()[key]) != value:
            return f"{key} is {other}, the plan and configs/ have {value}"
    return None


class Run:
    """One run folder:

    measurements.csv   drift of every song, or shared songs of every pair of accounts
    drift.yaml         the settings used (only for the drift)
    run_info.json      measure, data, time, git commit, package versions
    evaluation/        metrics.json, figures and settings, written by scripts/evaluate.py
    """

    def __init__(self, folder):
        self.dir = Path(folder)
        self.name = self.dir.name

    def __repr__(self):
        return f"Run({str(self.dir)!r})"

    @classmethod
    def create(cls, base, name):
        """New folder base/r<NN>_<name>/ with the next free number."""
        base = Path(base)
        numbers = [int(d.name[1:3]) for d in base.glob("r[0-9][0-9]_*") if d.is_dir()]
        run = cls(base / f"r{max(numbers, default=0) + 1:02d}_{name}")
        run.dir.mkdir(parents=True)
        return run

    @property
    def measurements_path(self):
        return self.dir / "measurements.csv"

    @property
    def evaluation_dir(self):
        return self.dir / "evaluation"

    @property
    def is_measured(self):
        return self.measurements_path.exists() and (self.dir / "run_info.json").exists()

    @property
    def is_evaluated(self):
        return (self.evaluation_dir / "metrics.json").exists()

    @property
    def info(self):
        return read_json(self.dir / "run_info.json")

    @property
    def metrics(self):
        return read_json(self.evaluation_dir / "metrics.json")

    @property
    def measurements(self):
        return pd.read_csv(self.measurements_path)


def read_json(path):
    return json.loads(Path(path).read_text())


def write_json(path, value):
    Path(path).write_text(json.dumps(value, indent=2, allow_nan=False, ensure_ascii=False) + "\n")


def relative_to_project(path):
    """Paths in the records are relative to the project, so they mean the same on every computer."""
    path = Path(path).resolve()
    return str(path.relative_to(PROJECT_ROOT) if path.is_relative_to(PROJECT_ROOT) else path)


def git_describe():
    """Commit of the code, with '-dirty' if src/, scripts/ or configs/ have uncommitted changes."""
    def git(*args):
        return subprocess.run(["git", *args], cwd=PROJECT_ROOT, capture_output=True, text=True,
                              check=True).stdout.strip()

    try:
        changed = git("status", "--porcelain", "--", "src", "scripts", "configs")
        return git("rev-parse", "--short", "HEAD") + ("-dirty" if changed else "")
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def package_versions():
    """Python and key package versions, for the records. None: not installed."""
    versions = {"python": platform.python_version()}
    for name in PACKAGES:
        try:
            versions[name] = version(name)
        except PackageNotFoundError:
            versions[name] = None
    return versions
