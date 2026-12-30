"""
plotting.py
===========
All figures. Each function returns the figure.

    plot_genre_overlap(playlists)          # songs shared between genres (UpSet plot)
    plot_features(playlists)               # distribution of the ten features
    plot_correlations(playlists)           # correlation of the ten features
    plot_song_map(playlists)               # songs on the first two principal components, one panel per genre
    plot_trends(drift, metrics)            # question 1: drift against position, one panel per genre
    plot_trend_rows({name: (drift, metrics)})   # the same for several runs, one row each
    plot_drift_distribution(drift)         # question 1: box plot per genre
    plot_group_drift(drift, metrics)       # question 2: drift per gender and age
    plot_permutations(pairs, cfg)          # question 2: shared songs per gender and age
    plot_recording_times(pairs)            # question 2: shared songs and time between two recordings

Panels that are compared have the same axes.
"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from sklearn.decomposition import PCA

from spotify_drift.data import FEATURES, GENRES, is_start_song
from spotify_drift.overlap import genre_combinations, genre_overlap
from spotify_drift.personalization import FACTORS, account_means, permutation_test
from spotify_drift.trends import position_means

BLUE, ORANGE, INK, GRAY, GRID = "#257de0", "#f47230", "#191919", "#666666", "#e4e4e4"
LIGHT = "#c4c4c4"   # marks that are only there for comparison
CORRELATION_COLORS = LinearSegmentedColormap.from_list("correlation", [ORANGE, "#f2f2f2", BLUE])
FACTOR_NAMES = {"gender": "Gender", "age": "Age"}
STYLE = {
    "font.size": 10, "text.color": INK, "legend.frameon": False, "figure.facecolor": "white",
    "axes.titlesize": 11, "axes.titlelocation": "left", "axes.titlecolor": INK, "axes.labelcolor": GRAY,
    "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.axisbelow": True, "grid.color": GRID, "grid.linewidth": 0.6,
    "xtick.color": GRAY, "ytick.color": GRAY, "xtick.major.size": 0, "ytick.major.size": 0,
    "savefig.dpi": 160, "savefig.bbox": "tight",
}


def p_text(p):
    """Four decimals for small values, where they matter for the limit; never rounded to 0 or 1."""
    if p < 0.0001 or p > 0.999:
        return "p < 0.0001" if p < 0.5 else "p > 0.999"
    return f"p = {p:.4f}" if p < 0.02 else f"p = {p:.3f}"


@plt.rc_context(STYLE)
def plot_genre_overlap(playlists):
    """UpSet plot: every column is a combination of genres, the bar counts the songs that appear in exactly
    these genres."""
    found = sorted(genre_combinations(playlists).items(), key=lambda item: (len(item[0]) > 1, -item[1]))
    totals = genre_overlap(playlists)["songs"]
    figure, (bars, dots) = plt.subplots(2, 1, figsize=(9, 5), sharex=True, height_ratios=(3, 2),
                                        layout="constrained")
    for x, (genres, n) in enumerate(found):
        color = BLUE if len(genres) == 1 else ORANGE
        bars.bar(x, n, width=0.6, color=color)
        bars.annotate(str(n), (x, n), xytext=(0, 3), textcoords="offset points", ha="center", fontsize=9)
        dots.scatter([x] * len(GENRES), list(GENRES), s=42, color=GRID, zorder=2)
        dots.plot([x] * len(genres), genres, color=color, lw=2, marker="o", ms=6.5, zorder=3)
    bars.set(title="Songs that appear in one genre only (blue) or in several (orange)", ylabel="Songs")
    bars.grid(axis="x", visible=False)
    dots.set(yticks=list(GENRES), yticklabels=[f"{GENRES[g]} ({totals[g]})" for g in GENRES], xticks=[],
             ylim=(len(GENRES) + 0.5, 0.5))
    dots.tick_params(axis="y", labelcolor=INK)
    dots.grid(False)
    for spine in dots.spines.values():
        spine.set_visible(False)
    return figure


@plt.rc_context(STYLE)
def plot_features(playlists):
    """Histogram of every standardized feature over all songs, each song once."""
    songs = playlists.drop_duplicates("track_id")
    figure, axes = plt.subplots(2, 5, figsize=(13, 5), sharey=True, layout="constrained")
    for axis, name in zip(axes.flat, FEATURES, strict=True):
        axis.hist(songs[name], bins=30, color=BLUE, edgecolor="white", linewidth=0.5)
        axis.set_title(name.capitalize())
    figure.supxlabel("Standardized value", color=GRAY, fontsize=10)
    axes[0, 0].set_ylabel("Songs")
    axes[1, 0].set_ylabel("Songs")
    return figure


@plt.rc_context(STYLE)
def plot_correlations(playlists):
    """Correlation of the ten features over all rows, as in the report."""
    values = playlists[list(FEATURES)].corr().to_numpy()
    figure, axis = plt.subplots(figsize=(7.4, 6.4), layout="constrained")
    image = axis.imshow(values, cmap=CORRELATION_COLORS, vmin=-1, vmax=1)
    for (row, column), value in np.ndenumerate(values):
        axis.text(column, row, f"{value:.2f}".replace("-", "−"), ha="center", va="center", fontsize=8.5,
                  color="white" if abs(value) > 0.75 else INK)
    names = [name.capitalize() for name in FEATURES]
    axis.set_xticks(range(len(names)), names, rotation=45, ha="right")
    axis.set_yticks(range(len(names)), names)
    axis.grid(False)
    for spine in axis.spines.values():
        spine.set_visible(False)
    figure.colorbar(image, label="Correlation", shrink=0.7).outline.set_visible(False)
    return figure


@plt.rc_context(STYLE)
def plot_song_map(playlists):
    """Songs on the first two principal components of the features; each panel marks one genre."""
    songs = playlists.drop_duplicates(["track_id", "first_genre"])
    unique = playlists.drop_duplicates("track_id")
    pca = PCA(n_components=2).fit(unique[list(FEATURES)])
    everything = pca.transform(unique[list(FEATURES)])
    figure, axes = plt.subplots(1, 5, figsize=(15, 3.7), sharex=True, sharey=True, layout="constrained")
    for axis, (genre, name) in zip(axes, GENRES.items(), strict=True):
        group = songs[songs["first_genre"] == genre]
        points, start = pca.transform(group[list(FEATURES)]), is_start_song(group).to_numpy()
        axis.scatter(*everything.T, s=9, color=GRID, label="all songs")
        axis.scatter(*points[~start].T, s=14, color=BLUE, alpha=0.7, linewidths=0, label="songs of the genre")
        axis.scatter(*points[start].T, s=70, color=ORANGE, edgecolors="white", linewidths=1.5, zorder=3,
                     label="start songs")
        axis.set_title(name)
    shares = 100 * pca.explained_variance_ratio_
    axes[0].set_ylabel(f"Component 2 ({shares[1]:.0f} % of the variance)")
    figure.supxlabel(f"Component 1 ({shares[0]:.0f} % of the variance)", color=GRAY, fontsize=10)
    figure.legend(*axes[0].get_legend_handles_labels(), loc="outside upper right", ncols=3)
    return figure


def plot_trends(drift, metrics):
    """Mean drift of all accounts at each position, and the fitted line. metrics: from trend_metrics. Genres
    with a significant slope are blue."""
    return plot_trend_rows({"": (drift, metrics)})


@plt.rc_context(STYLE)
def plot_trend_rows(runs):
    """plot_trends for several runs, {name: (drift, metrics)}, one row per run."""
    genres = next(iter(runs.values()))[1]["genres"]
    figure, axes = plt.subplots(len(runs), len(genres), figsize=(3 * len(genres), 1.2 + 2.4 * len(runs)),
                                sharex=True, sharey=True, squeeze=False, layout="constrained")
    for row, (name, (drift, metrics)) in enumerate(runs.items()):
        means = position_means(drift)
        for axis, (genre, values) in zip(axes[row], metrics["genres"].items(), strict=True):
            points, test = means[means["genre"] == int(genre)], values["position_test"]
            found = test["result"] != "no trend"
            axis.scatter(points["position"], points["mean"], s=16, linewidths=0,
                         color=BLUE if found else LIGHT)
            axis.plot([points["position"].min(), points["position"].max()],
                      [test["fitted_first"], test["fitted_last"]], color=BLUE if found else GRAY, lw=2)
            slope = f"{test['slope']:+.4f} per song, {p_text(test['p'])}".replace("-", "−")
            axis.set_title(f"{values['name']}\n{slope}" if row == 0 else slope, fontsize=10)
        axes[row, 0].set_ylabel(f"{name}\nMean drift" if name else "Mean drift from the start songs")
    figure.supxlabel("Position in the playlist", color=GRAY, fontsize=10)
    return figure


@plt.rc_context(STYLE)
def plot_drift_distribution(drift):
    """Box plot of the drift of all songs per genre."""
    genres = sorted(drift["genre"].unique())
    figure, axis = plt.subplots(figsize=(8, 3.8), layout="constrained")
    axis.boxplot([drift.loc[drift["genre"] == genre, "drift"] for genre in genres], orientation="horizontal",
                 widths=0.55, patch_artist=True,
                 boxprops={"facecolor": BLUE, "alpha": 0.75, "edgecolor": BLUE},
                 medianprops={"color": INK, "linewidth": 1.5}, whiskerprops={"color": GRAY},
                 capprops={"color": GRAY},
                 flierprops={"marker": "o", "markersize": 3, "markerfacecolor": LIGHT, "markeredgewidth": 0})
    axis.set_yticks(range(1, len(genres) + 1), [GENRES[genre] for genre in genres])
    axis.tick_params(axis="y", labelcolor=INK)
    axis.invert_yaxis()
    axis.grid(axis="y", visible=False)
    axis.set_xlabel("Drift from the start songs")
    return figure


@plt.rc_context(STYLE)
def plot_group_drift(drift, metrics):
    """Mean drift of every account relative to its genre, by gender and age. metrics: from drift_metrics."""
    accounts = account_means(drift)
    accounts["relative"] = accounts["drift"] - accounts.groupby("genre")["drift"].transform("mean")
    jitter = np.random.default_rng(0)
    figure, axes = plt.subplots(1, 2, figsize=(9, 3.8), sharey=True, width_ratios=(2, 3),
                                layout="constrained")
    for axis, factor in zip(axes, FACTORS, strict=True):
        levels = sorted(accounts[factor].unique())
        for x, level in enumerate(levels):
            values = accounts.loc[accounts[factor] == level, "relative"]
            axis.scatter(x + jitter.uniform(-0.13, 0.13, len(values)), values, s=26, color=BLUE, alpha=0.6,
                         linewidths=0, label="one account" if x == 0 else None)
            axis.plot([x - 0.25, x + 0.25], [values.mean()] * 2, color=INK, lw=2,
                      label="mean of the group" if x == 0 else None)
        axis.axhline(0, color=GRAY, lw=1, ls="--")
        axis.set_xticks(range(len(levels)), levels)
        axis.set_xlim(-0.6, len(levels) - 0.4)
        axis.grid(axis="x", visible=False)
        axis.set_title(f"{FACTOR_NAMES[factor]}, {p_text(metrics['factors'][factor]['p'])}")
    axes[0].set_ylabel("Mean drift − mean of the genre")
    figure.legend(*axes[0].get_legend_handles_labels(), loc="outside lower center", ncols=2)
    return figure


@plt.rc_context(STYLE)
def plot_permutations(pairs, cfg):
    """How much more similar are playlists of the same group? The observed difference, and the differences
    after the labels were shuffled."""
    figure, axes = plt.subplots(1, 2, figsize=(9, 3.6), sharex=True, sharey=True, layout="constrained")
    for axis, factor in zip(axes, FACTORS, strict=True):
        observed, permuted = permutation_test(pairs, factor, cfg)
        axis.hist(permuted, bins=50, color=LIGHT, edgecolor="white", linewidth=0.3, label="labels shuffled")
        axis.axvline(observed, color=ORANGE, lw=2.5, label="observed")
        p = (1 + np.sum(permuted >= observed - 1e-12)) / (1 + len(permuted))
        axis.set_title(f"{FACTOR_NAMES[factor]}, {p_text(p)}")
        axis.set_yticks([])
        axis.grid(axis="y", visible=False)
    figure.supxlabel("Similarity of playlists: same group − different groups", color=GRAY, fontsize=10)
    figure.legend(*axes[0].get_legend_handles_labels(), loc="outside upper right", ncols=2)
    return figure


@plt.rc_context(STYLE)
def plot_recording_times(pairs):
    """Similarity of every pair of accounts against the time between their recordings."""
    figure, axis = plt.subplots(figsize=(7, 3.8), layout="constrained")
    days = pairs["days_apart"].clip(lower=0.01)
    for same, color, label in ((False, LIGHT, "different age"), (True, BLUE, "same age")):
        rows = (pairs["age_a"] == pairs["age_b"]) == same
        axis.scatter(days[rows], pairs.loc[rows, "similarity"], s=20, color=color, alpha=0.8, linewidths=0,
                     label=label)
    axis.axvline(1, color=GRAY, lw=1, ls="--")
    axis.set_xscale("log")
    axis.set_xticks([0.01, 0.1, 1, 10], ["≤ 15 min", "2 hours", "1 day", "10 days"])
    axis.minorticks_off()
    axis.set(xlabel="Time between the two recordings", ylabel="Share of common songs", ylim=(0, 1))
    figure.legend(*axis.get_legend_handles_labels(), loc="outside upper right", ncols=2)
    return figure
