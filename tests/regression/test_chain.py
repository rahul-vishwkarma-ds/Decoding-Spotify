"""Both plans, run again into an empty folder, give the committed metrics."""

import shutil

import pytest
import run_hypothesis

from spotify_drift.config import PROJECT_ROOT
from spotify_drift.experiments import HypothesisPlan, Run, write_json


def flat(value, prefix=""):
    if isinstance(value, dict):
        return {k: v for key, item in value.items() for k, v in flat(item, f"{prefix}/{key}").items()}
    return {prefix: value}


@pytest.mark.parametrize("name", ["01_first_song_effect", "02_user_personalization"])
def test_a_plan_gives_the_committed_metrics(name, tmp_path, capsys):
    folder = PROJECT_ROOT / "experiments" / name
    run_hypothesis.main([str(folder), "--out", str(tmp_path)])
    for label in HypothesisPlan.from_folder(folder).runs:
        repeated, committed = Run(tmp_path / label), Run(folder / label)
        old, new = flat(committed.metrics), flat(repeated.metrics)
        assert new.keys() == old.keys()
        for key, value in old.items():
            expected = value if isinstance(value, str) else pytest.approx(value, rel=1e-6, abs=1e-9)
            assert new[key] == expected, key
        assert list(repeated.evaluation_dir.glob("*.png"))

    capsys.readouterr()
    run_hypothesis.main([str(folder), "--out", str(tmp_path)])
    assert "nothing to do" in capsys.readouterr().out


def run_copy(run, folder):
    shutil.copytree(run.dir, folder)
    return Run(folder)


def test_results_of_other_settings_or_data_stop_the_plan(tmp_path):
    folder = PROJECT_ROOT / "experiments/01_first_song_effect"
    plan = HypothesisPlan.from_folder(folder)
    run = Run(folder / "r01_ten_features")
    plan.check_run("r01_ten_features", run)
    with pytest.raises(ValueError, match="pca_variance"):
        plan.check_run("r02_six_components", run)
    with pytest.raises(ValueError, match="80_accounts"):
        plan.check_run("r04_80_accounts", run)
    write_json(run_copy(run, tmp_path / "groups").evaluation_dir / "evaluation_info.json", {"test": "groups"})
    with pytest.raises(ValueError, match="test.*groups"):
        plan.check_run("r01_ten_features", Run(tmp_path / "groups"))
    copy = Run(tmp_path)
    (tmp_path / "drift.yaml").write_text((run.dir / "drift.yaml").read_text())
    write_json(tmp_path / "run_info.json", run.info | {"playlists_sha256": "0"})
    with pytest.raises(ValueError, match="other data"):
        plan.check_run("r01_ten_features", copy)
