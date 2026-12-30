from itertools import combinations, product

import numpy as np
import pandas as pd
import pytest

from spotify_drift.evaluation import EvaluationConfig
from spotify_drift.personalization import N_TESTS, drift_metrics, permutation_test, shared_song_metrics

CONFIG = EvaluationConfig.from_yaml(permutations=2000)
CELLS = list(product((1, 2, 3), "FM", (20, 40, 60), range(3)))   # genre, gender, age, number


def drift_table(gender_effect):
    """Three accounts per condition with two songs each; M accounts get a larger drift."""
    rng = np.random.default_rng(0)
    return pd.DataFrame([
        {"user": f"{genre}{gender}{age}{i}", "genre": genre, "gender": gender, "age": age,
         "position": position, "drift": genre + gender_effect * (gender == "M") + noise}
        for genre, gender, age, i in CELLS for noise in [rng.normal(0, 0.1)] for position in (2, 3)])


def pair_table(gender_effect, cells=CELLS):
    """Similarity of all pairs in a genre; pairs of the same gender are more similar."""
    rng = np.random.default_rng(0)
    return pd.DataFrame([
        {"genre": a[0], "user_a": str(a), "user_b": str(b), "gender_a": a[1], "gender_b": b[1], "age_a": a[2],
         "age_b": b[2], "days_apart": 0.5 if a[3] == b[3] else 3,
         "similarity": 0.1 * a[0] + gender_effect * (a[1] == b[1]) + rng.normal(0, 0.05)}
        for a, b in combinations(cells, 2) if a[0] == b[0]])


def test_the_analysis_of_variance_finds_the_effect_and_its_size():
    metrics = drift_metrics(drift_table(0.3), CONFIG)
    assert (metrics["accounts"], metrics["limit"]) == (54, 0.05 / N_TESTS)
    assert metrics["factors"]["gender"]["significant"]
    assert not metrics["factors"]["age"]["significant"]
    difference = metrics["differences"]["M - F"]
    assert difference["low"] < 0.3 < difference["high"]
    assert set(metrics["differences"]) == {"M - F", "40 - 20", "60 - 20", "60 - 40"}


def test_unequal_groups_are_compared_with_the_other_factors_held_constant():
    """F of gender by hand: how much worse does the model fit without gender? (type II)"""
    drift = drift_table(0.1)
    drift = drift[~drift.user.str.fullmatch("1M20.|1M40[01]|2F60.|3F40[12]")]   # genre and gender now related
    accounts = drift.groupby(["user", "genre", "gender", "age"], as_index=False).drift.mean()

    def misfit(*factors):
        groups = pd.get_dummies(accounts[list(factors)].astype(str), drop_first=True)
        design = groups.assign(one=1).to_numpy(float)
        return np.linalg.lstsq(design, accounts.drift.to_numpy())[1].item(), len(design) - design.shape[1]

    full, df = misfit("genre", "gender", "age")
    without, _ = misfit("genre", "age")
    gender = drift_metrics(drift, CONFIG)["factors"]["gender"]
    assert gender["f"] == pytest.approx((without - full) / (full / df))


def test_genres_with_more_common_songs_are_no_effect():
    # genre 1: high similarity, mostly F, so most of its pairs have the same gender
    cells = [cell for cell in CELLS if cell[0] == 2 or (cell[0] == 1 and (cell[1] == "F" or cell[3] == 0))]
    pairs = pair_table(0.0, cells)
    pairs["similarity"] = pairs.genre.map({1: 0.9, 2: 0.1})
    assert shared_song_metrics(pairs, CONFIG)["factors"]["gender"]["difference"] == pytest.approx(0)


def test_differences_agree_with_the_means_of_a_balanced_table():
    drift = drift_table(0.0)
    means = drift.groupby("age").drift.mean()
    differences = drift_metrics(drift, CONFIG)["differences"]
    assert differences["60 - 40"]["difference"] == pytest.approx(means[60] - means[40])


def test_the_permutation_test_finds_the_effect_and_only_there():
    metrics = shared_song_metrics(pair_table(0.1), CONFIG)
    gender, age = metrics["factors"]["gender"], metrics["factors"]["age"]
    assert gender["difference"] == pytest.approx(0.1, abs=0.02)
    assert gender["same"] - gender["different"] == pytest.approx(gender["difference"])
    assert (gender["significant"], age["significant"]) == (True, False)
    assert gender["p"] == pytest.approx(1 / 2001)   # no permutation reaches the observed difference


def test_the_same_seed_gives_the_same_p():
    pairs = pair_table(0.0)
    assert shared_song_metrics(pairs, CONFIG) == shared_song_metrics(pairs, CONFIG)


def test_labels_move_only_between_accounts_that_share_genre_and_the_other_factor():
    # here the age of an account follows from its gender: no other arrangement of the labels is possible
    cells = [cell for cell in CELLS if (cell[1], cell[2]) in (("F", 20), ("M", 60))]
    observed, permuted = permutation_test(pair_table(0.1, cells), "gender", CONFIG)
    assert np.allclose(permuted, observed)
    assert shared_song_metrics(pair_table(0.1, cells), CONFIG)["factors"]["gender"]["p"] == 1


def test_pairs_recorded_within_a_day_are_compared_separately():
    pairs = pair_table(0.0)
    near = pairs.days_apart <= 1
    pairs.loc[near, "similarity"] += 0.3   # recorded at the same time: more similar, whatever the group
    metrics = shared_song_metrics(pairs, CONFIG)
    recorded = metrics["recorded"]
    assert (recorded["within_a_day"]["pairs"], recorded["later"]["pairs"]) == (near.sum(), (~near).sum())
    extra = recorded["within_a_day"]["similarity"] - recorded["later"]["similarity"]
    assert extra == pytest.approx(0.3, abs=0.03)
    assert recorded["within_a_day"]["different_age"] == (near & (pairs.age_a != pairs.age_b)).sum()
    assert abs(recorded["later"]["age_difference"]) < 0.02
