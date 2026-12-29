import pytest

from spotify_drift.experiments import git_describe, write_json


def test_records_must_be_valid_json(tmp_path):
    with pytest.raises(ValueError):
        write_json(tmp_path / "x.json", {"p": float("nan")})


def test_git_describe_names_a_commit():
    assert git_describe() != "unknown"
