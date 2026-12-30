"""
trends.py
=========
Question 1: do the recommended songs move closer to the start songs, or away from them?

    trend_metrics(drift, EvaluationConfig.from_yaml())   # drift: table of DriftMetric.measure

Two tests per genre for the slope of the drift over the position in the playlist:

    position_test   the test of the report, which decides: average all accounts at each position and fit one
                    line through the averages. It treats the averages as independent, although the same
                    accounts are behind all of them.
    account_test    one line per account, t-test for the mean slope. The account is what the experiment
                    repeated.
"""

import numpy as np
from scipy import stats
from statsmodels.regression.linear_model import OLS
from statsmodels.stats.diagnostic import het_breuschpagan

from spotify_drift.data import GENRES


def position_means(drift):
    """genre, position, mean, sd, n: the drift of all accounts of a genre at each position."""
    return drift.groupby(["genre", "position"])["drift"].agg(mean="mean", sd="std", n="count").reset_index()


def account_slopes(drift):
    """Slope of the line through the drifts of each account."""
    songs = drift.groupby("user")["position"].nunique()
    if len(few := songs[songs < 2]):
        raise ValueError(f"accounts with only one recommended song have no slope: {list(few.index)}")
    return drift.groupby("user")[["position", "drift"]].apply(
        lambda songs: stats.linregress(songs["position"], songs["drift"]).slope)


def result(slope, p, limit):
    """"closer" to the start songs, "away" from them, or "no trend"."""
    return "no trend" if p >= limit else "closer" if slope < 0 else "away"


def position_test(means, limit):
    """Line through the means per position, and the Breusch-Pagan test for a constant variance around it."""
    line = stats.linregress(means["position"], means["mean"])
    design = np.column_stack([np.ones(len(means)), means["position"]])
    residuals = OLS(means["mean"].to_numpy(), design).fit().resid
    breusch_pagan, breusch_pagan_p, _, _ = het_breuschpagan(residuals, design)
    first, last = line.intercept + line.slope * means["position"].agg(["min", "max"]).to_numpy()
    return {"slope": line.slope, "se": line.stderr, "p": line.pvalue, "r2": line.rvalue**2,
            "result": result(line.slope, line.pvalue, limit), "positions": len(means),
            "fitted_first": first, "fitted_last": last,
            "breusch_pagan": breusch_pagan, "breusch_pagan_p": breusch_pagan_p}


def account_test(slopes, limit, interval_level):
    test = stats.ttest_1samp(slopes, 0)
    low, high = test.confidence_interval(interval_level)
    return {"slope": slopes.mean(), "sd": slopes.std(), "p": test.pvalue, "low": low, "high": high,
            "result": result(slopes.mean(), test.pvalue, limit)}


def trend_metrics(drift, cfg):
    """Mean, SD and both tests for every genre; plain numbers, for metrics.json."""
    if missing := sorted(set(GENRES) - set(drift["genre"])):
        raise ValueError(f"no accounts for {[GENRES[genre] for genre in missing]}; the limit is for all")
    limit = cfg.limit(len(GENRES))
    metrics = {}
    for genre in GENRES:
        songs = drift[drift["genre"] == genre]
        slopes = account_slopes(songs)
        if len(slopes) < 2:
            raise ValueError(f"{GENRES[genre]} has only {len(slopes)} account: no test possible")
        metrics[str(genre)] = {
            "name": GENRES[genre], "accounts": len(slopes), "songs": len(songs),
            "mean": songs["drift"].mean(), "sd": songs["drift"].std(),
            "position_test": position_test(position_means(songs), limit),
            "account_test": account_test(slopes, limit, cfg.interval_level)}
    return plain({"limit": limit, "genres": metrics})


def plain(value):
    """numpy numbers -> Python numbers, in nested dictionaries."""
    if isinstance(value, dict):
        return {key: plain(item) for key, item in value.items()}
    return value.item() if isinstance(value, np.generic) else value
