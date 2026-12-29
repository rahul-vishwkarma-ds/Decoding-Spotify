"""
run_hypothesis.py
=================
Makes the data sets of a plan (experiments/<plan>/hypothesis.yaml) if they do not exist yet, then measures and
evaluates every run. Finished steps are skipped; data and runs made with other settings than the plan stop it.

    python scripts/run_hypothesis.py experiments/01_first_song_effect --dry-run            # show only
    python scripts/run_hypothesis.py experiments/01_first_song_effect --out /tmp/repeat    # run again
"""

import argparse
from pathlib import Path

from evaluate import evaluate_run
from measure import measure_run
from prepare_data import prepare

from spotify_drift.experiments import HypothesisPlan, Run


def steps(plan, out_dir):
    """(description, function) of everything still to do, in order."""
    todo, new_data = [], set()
    for data in plan.data.values():
        if info := data.info:
            data.check(info)
        else:
            new_data.add(data.name)
            todo.append((f"prepare {data.dir}", lambda data=data: prepare(data.dir, data.cleaning)))
    for label, run_plan in plan.runs.items():
        run, data = Run(out_dir / label), plan.data[run_plan.data]
        if run.is_measured and data.name in new_data:   # can only be checked when the data is there
            todo.append((f"check {run.dir}", lambda label=label, run=run: plan.check_run(label, run)))
        elif run.is_measured:
            plan.check_run(label, run)
        else:
            todo.append((f"measure {run.dir}", lambda run=run, data=data, run_plan=run_plan: measure_run(
                run, data.dir, run_plan.measure, run_plan.drift)))
        if not (run.is_measured and run.is_evaluated):   # new measurements need a new evaluation
            todo.append((f"evaluate {run.dir}", lambda run=run: evaluate_run(run, plan.test)))
    return todo


def parse_args(argv=None):
    p = argparse.ArgumentParser(description="Measure and evaluate the runs of a plan.")
    p.add_argument("folder", type=Path, help="experiments/<plan>")
    p.add_argument("--out", type=Path, help="write the run folders here instead of into the plan folder")
    p.add_argument("--dry-run", action="store_true", help="only show the steps")
    return p.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    plan = HypothesisPlan.from_folder(args.folder)
    todo = steps(plan, (args.out or plan.folder).resolve())
    if not todo:
        print("nothing to do: every run is measured and evaluated")
    for description, step in todo:
        if args.dry_run:
            print(description)
        else:
            step()


if __name__ == "__main__":
    main()
