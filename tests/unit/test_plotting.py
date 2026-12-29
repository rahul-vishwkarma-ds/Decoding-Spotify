"""The figures show the right numbers; how they look was checked by eye."""

import matplotlib.pyplot as plt
import pytest

from spotify_drift.data import load_playlists
from spotify_drift.drift import DriftConfig, DriftMetric
from spotify_drift.evaluation import EvaluationConfig
from spotify_drift.plotting import p_text, plot_genre_overlap, plot_trend_rows, plot_trends
from spotify_drift.trends import trend_metrics

PLAYLISTS = load_playlists()


@pytest.fixture(autouse=True)
def close_figures():
    yield
    plt.close("all")


def test_the_bars_of_the_overlap_count_every_song_once():
    bars, dots = plot_genre_overlap(PLAYLISTS).axes
    heights = [bar.get_height() for bar in bars.patches]
    assert (sum(heights), sum(heights[5:])) == (681, 66)
    assert dots.get_yticklabels()[0].get_text() == "Pop & Mainstream (131)"


def test_the_trend_panels_are_named_and_share_their_axes():
    drift = DriftMetric(DriftConfig.from_yaml()).fit(PLAYLISTS).measure(PLAYLISTS)
    axes = plot_trends(drift, trend_metrics(drift, EvaluationConfig.from_yaml())).axes
    assert axes[2].get_title(loc="left") == "Electronic & Beat-Based\n−0.0059 per song, p = 0.0045"
    assert len({axis.get_ylim() for axis in axes}) == 1


def test_two_runs_can_be_compared_row_by_row():
    rows = {}
    for name, measured_only in {"All songs": None, "Measured songs": "songs"}.items():
        cfg = DriftConfig.from_yaml(measured_only=measured_only)
        drift = DriftMetric(cfg).fit(PLAYLISTS).measure(PLAYLISTS)
        rows[name] = drift, trend_metrics(drift, EvaluationConfig.from_yaml())
    axes = plot_trend_rows(rows).axes
    assert [axes[i].get_title(loc="left") for i in (2, 7)] == [
        "Electronic & Beat-Based\n−0.0059 per song, p = 0.0045", "−0.0015 per song, p = 0.498"]
    assert axes[5].get_ylabel().startswith("Measured songs")
    assert len({axis.get_ylim() for axis in axes}) == 1


def test_p_values_are_never_rounded_to_0_or_1():
    assert [p_text(p) for p in (0.00001, 0.00449, 0.592, 0.9996)] == [
        "p < 0.0001", "p = 0.0045", "p = 0.592", "p > 0.999"]
