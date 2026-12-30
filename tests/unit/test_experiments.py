import pytest
import yaml

from spotify_drift.config import PROJECT_ROOT
from spotify_drift.experiments import HypothesisPlan, Run, git_describe, read_json, write_json

EXPERIMENTS = PROJECT_ROOT / "experiments"


def write_plan(folder, **changes):
    plan = {"statement": "s", "test": "position_trend", "data": {"79_accounts": {}},
            "runs": {"r01_x": {}}, **changes}
    (folder / "hypothesis.yaml").write_text(yaml.safe_dump(plan))
    return folder


def test_the_runs_of_the_first_question():
    plan = HypothesisPlan.from_folder(EXPERIMENTS / "01_first_song_effect")
    assert plan.test == "position_trend"
    assert {label: (run.data, run.drift) for label, run in plan.runs.items()} == {
        "r01_ten_features": ("79_accounts", {}),
        "r02_six_components": ("79_accounts", {"pca_variance": 0.9}),
        "r03_one_hot": ("79_accounts", {"categorical": "one_hot"}),
        "r04_80_accounts": ("80_accounts", {}),
        "r05_measured_songs": ("79_accounts", {"measured_only": "songs"}),
        "r06_measured_start_songs": ("79_accounts", {"measured_only": "all"}),
        "r07_without_popularity": ("79_accounts", {"leave_out": ["popularity"]}),
        "r08_measured_sound": ("79_accounts", {"measured_only": "songs", "leave_out": ["popularity"]})}


def test_the_runs_of_the_second_question():
    plan = HypothesisPlan.from_folder(EXPERIMENTS / "02_user_personalization")
    assert plan.test == "groups"
    assert {label: (run.data, run.measure) for label, run in plan.runs.items()} == {
        "r01_drift": ("79_accounts", "drift"), "r02_shared_songs": ("79_accounts", "shared_songs"),
        "r03_drift_80_accounts": ("80_accounts", "drift"),
        "r04_shared_songs_80_accounts": ("80_accounts", "shared_songs"),
        "r05_drift_measured_songs": ("79_accounts", "drift"),
        "r06_drift_without_popularity": ("79_accounts", "drift")}


def test_wrong_plans_are_errors(tmp_path):
    for changes, message in ({"runs": {"x": {}}}, "r01_"), ({"test": "anova"}, "anova"), \
            ({"runs": {"r01_x": {"measure": "tempo"}}}, "tempo"), \
            ({"runs": {"r01_x": {"measure": "shared_songs"}}}, "position_trend"), \
            ({"runs": {"r01_x": {"data": "90_accounts"}}}, "90_accounts"):
        with pytest.raises(ValueError, match=message):
            HypothesisPlan.from_folder(write_plan(tmp_path, **changes))
    with pytest.raises(TypeError, match="sed"):
        HypothesisPlan.from_folder(write_plan(tmp_path, sed=1))


def test_data_made_with_other_settings_is_an_error():
    plan = HypothesisPlan.from_folder(EXPERIMENTS / "01_first_song_effect")
    report, all_accounts = plan.data["79_accounts"], plan.data["80_accounts"]
    report.check(report.info)
    with pytest.raises(ValueError, match="remove_as_in_report"):
        report.check(all_accounts.info)
    with pytest.raises(ValueError, match="raw file"):
        report.check(report.info | {"raw_sha256": "0"})
    with pytest.raises(ValueError, match="playlists.csv"):
        report.check(report.info | {"playlists_sha256": "0"})


def test_run_folders_are_numbered(tmp_path):
    assert Run.create(tmp_path, "a").name == "r01_a"
    assert Run.create(tmp_path, "b").name == "r02_b"


def test_records_must_be_valid_json(tmp_path):
    with pytest.raises(ValueError):
        write_json(tmp_path / "x.json", {"p": float("nan")})
    write_json(tmp_path / "x.json", {"name": "Ömer"})
    assert read_json(tmp_path / "x.json") == {"name": "Ömer"}


def test_git_describe_names_a_commit():
    assert git_describe() != "unknown"
