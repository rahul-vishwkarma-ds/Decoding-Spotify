"""
evaluate.py
===========
Applies a test to a measured run.

    python scripts/evaluate.py experiments/01_first_song_effect/r01_ten_features position_trend
    python scripts/evaluate.py experiments/02_user_personalization/r01_drift groups

position_trend: does the drift change with the position in the playlist? groups: do gender and age matter?
Writes <run>/evaluation/: metrics.json, figures, evaluation.yaml, evaluation_info.json (test, versions).
Settings: configs/evaluation.yaml. An existing evaluation is replaced.
"""

import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")   # save figures only, no windows
import matplotlib.pyplot as plt

from spotify_drift.evaluation import EvaluationConfig
from spotify_drift.experiments import TESTS, Run, git_describe, package_versions, write_json
from spotify_drift.personalization import drift_metrics, shared_song_metrics
from spotify_drift.plotting import (
    plot_drift_distribution,
    plot_group_drift,
    plot_permutations,
    plot_recording_times,
    plot_trends,
)
from spotify_drift.trends import trend_metrics


def evaluate_run(run, test):
    """Compute the metrics, draw the figures and write the evaluation folder."""
    cfg, measure, measurements = EvaluationConfig.from_yaml(), run.info["measure"], run.measurements
    if measure not in TESTS[test]:
        raise ValueError(f"{run.name} holds {measure}; the test {test} needs {' or '.join(TESTS[test])}")
    if test == "position_trend":
        metrics = trend_metrics(measurements, cfg)
        figures = {"trends": plot_trends(measurements, metrics),
                   "distribution": plot_drift_distribution(measurements)}
    elif measure == "drift":
        metrics = drift_metrics(measurements, cfg)
        figures = {"groups": plot_group_drift(measurements, metrics)}
    else:
        metrics = shared_song_metrics(measurements, cfg)
        figures = {"permutations": plot_permutations(measurements, cfg),
                   "recording_times": plot_recording_times(measurements)}

    run.evaluation_dir.mkdir(exist_ok=True)
    for name, figure in figures.items():
        figure.savefig(run.evaluation_dir / f"{name}.png")
        plt.close(figure)
    cfg.to_yaml(run.evaluation_dir / "evaluation.yaml")
    write_json(run.evaluation_dir / "evaluation_info.json",
               {"test": test, "git": git_describe(), "versions": package_versions()})
    write_json(run.evaluation_dir / "metrics.json", metrics)
    print(f"{run.dir}: {test} evaluated")


def parse_args(argv=None):
    p = argparse.ArgumentParser(description="Evaluate a measured run.")
    p.add_argument("run", type=Path, help="run folder")
    p.add_argument("test", choices=tuple(TESTS))
    return p.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    evaluate_run(Run(args.run), args.test)


if __name__ == "__main__":
    main()
