"""
personalization.py
==================
Question 2: do gender and age of the account change the recommended songs?

    drift_metrics(drift, cfg)         # do the groups differ in their mean drift?
    shared_song_metrics(pairs, cfg)   # do accounts of the same group get more songs in common?

Each table answers for gender and for age: four tests, each with the limit alpha / 4. The tests were written
before they were applied to the data.
"""

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.stats.anova import anova_lm

from spotify_drift.trends import plain

FACTORS = ("gender", "age")
MEASURES = ("drift", "shared_songs")
N_TESTS = len(FACTORS) * len(MEASURES)
SAME_TIME = 1   # days between two recordings


def account_means(drift):
    """One row per account: user, genre, gender, age, drift (mean over its songs)."""
    return drift.groupby(["user", "genre", "gender", "age"], as_index=False)["drift"].mean()


def drift_metrics(drift, cfg):
    """Analysis of variance of the account means with genre, gender and age (type II: the conditions have
    different numbers of accounts), and the differences between the groups with intervals.

    p_robust allows a different variance in every condition (HC3)."""
    accounts, limit = account_means(drift), cfg.limit(N_TESTS)
    model = smf.ols("drift ~ C(genre) + C(gender) + C(age)", accounts).fit()
    table, robust = anova_lm(model, typ=2), anova_lm(model, typ=2, robust="hc3")
    factors = {name: {"f": table.loc[f"C({name})", "F"], "df": int(table.loc[f"C({name})", "df"]),
                      "p": table.loc[f"C({name})", "PR(>F)"], "p_robust": robust.loc[f"C({name})", "PR(>F)"]}
               for name in ("genre", *FACTORS)}
    for name in FACTORS:
        factors[name]["significant"] = factors[name]["p"] < limit
        groups = {str(level): group for level, group in accounts.groupby(name)["drift"]}
        factors[name]["levene_p"] = stats.levene(*groups.values()).pvalue
        factors[name]["means"] = {level: group.mean() for level, group in groups.items()}
    differences = {}
    for name in FACTORS:
        levels = sorted(accounts[name].unique())
        for i, low in enumerate(levels):
            for high in levels[i + 1:]:
                differences[f"{high} - {low}"] = contrast(model, name, high, low, cfg.interval_level)
    return plain({"limit": limit, "accounts": len(accounts), "df_residual": int(model.df_resid),
                  "factors": factors, "differences": differences})


def contrast(model, factor, high, low, level):
    """Difference between two groups, with the other factors held constant."""
    weights = pd.Series(0.0, index=model.params.index)
    for group, sign in ((high, 1), (low, -1)):
        name = f"C({factor})[T.{group}]"
        if name in weights:   # the first group is the reference and has no parameter
            weights[name] = sign
    test = model.t_test(weights.to_numpy())
    (low_end, high_end), = test.conf_int(alpha=1 - level)
    return {"difference": test.effect.item(), "low": low_end, "high": high_end}


def permutation_test(pairs, factor, cfg):
    """(observed, permuted): mean similarity of pairs in the same group minus pairs in different groups.

    The similarity is taken relative to the mean of the genre. The permutations move the labels only between
    accounts with the same genre and the same value of the other factor."""
    other = FACTORS[1 - FACTORS.index(factor)]
    rng = np.random.default_rng(cfg.seed)
    # sum and number of the similarities of same pairs, of different pairs; column 0: the observed labels
    totals = np.zeros((4, cfg.permutations + 1))
    for _, genre in pairs.groupby("genre"):
        accounts = pd.concat([genre[[f"{name}_{end}" for name in ("user", *FACTORS)]].set_axis(
            ["user", *FACTORS], axis=1) for end in "ab"]).drop_duplicates("user").set_index("user")
        labels = np.tile(pd.factorize(accounts[factor])[0], (cfg.permutations + 1, 1))
        for value in accounts[other].unique():
            stratum = np.flatnonzero(accounts[other] == value)
            labels[1:, stratum] = rng.permuted(labels[1:, stratum], axis=1)
        a, b = accounts.index.get_indexer(genre["user_a"]), accounts.index.get_indexer(genre["user_b"])
        same = labels[:, a] == labels[:, b]
        similarity = (genre["similarity"] - genre["similarity"].mean()).to_numpy()
        totals += [same @ similarity, same.sum(axis=1), ~same @ similarity, (~same).sum(axis=1)]
    differences = totals[0] / totals[1] - totals[2] / totals[3]
    return differences[0], differences[1:]


def shared_song_metrics(pairs, cfg):
    """Permutation test for gender and age. One-sided: the question is whether the same group shares more."""
    limit, overall = cfg.limit(N_TESTS), pairs["similarity"].mean()
    relative = pairs["similarity"] - pairs.groupby("genre")["similarity"].transform("mean")
    tail = (1 - cfg.interval_level) / 2
    factors = {}
    for factor in FACTORS:
        observed, permuted = permutation_test(pairs, factor, cfg)
        same = pairs[f"{factor}_a"] == pairs[f"{factor}_b"]
        p, p_fewer = ((1 + np.sum(sign * permuted >= sign * observed - 1e-12)) / (1 + len(permuted))
                      for sign in (1, -1))
        low, high = np.quantile(permuted, [tail, 1 - tail])
        factors[factor] = {"same": overall + relative[same].mean(),
                           "different": overall + relative[~same].mean(),
                           "difference": observed, "p": p, "p_fewer": p_fewer, "significant": p < limit,
                           "pairs_same": int(same.sum()), "pairs_different": int((~same).sum()),
                           "permuted_low": low, "permuted_high": high}
    return plain({"limit": limit, "pairs": len(pairs), "similarity": overall,
                  "per_genre": {str(genre): mean for genre, mean in
                                pairs.groupby("genre")["similarity"].mean().items()},
                  "factors": factors, "recorded": recording_times(pairs)})


def recording_times(pairs):
    """Not planned, added after the results were known: how similar are playlists that were recorded within a
    day of each other, and what is left of the group differences if they are kept apart?

    One participant often recorded several accounts in a row, mostly with different ages."""
    relative = pairs["similarity"] - pairs.groupby("genre")["similarity"].transform("mean")
    near, result = pairs["days_apart"] <= SAME_TIME, {}
    for name, rows in (("within_a_day", near), ("later", ~near)):
        result[name] = {"pairs": rows.sum(), "similarity": pairs["similarity"].mean() + relative[rows].mean()}
        for factor in FACTORS:
            same = pairs[f"{factor}_a"] == pairs[f"{factor}_b"]
            result[name][f"different_{factor}"] = (rows & ~same).sum()
            result[name][f"{factor}_difference"] = (relative[rows & same].mean()
                                                    - relative[rows & ~same].mean())
    return result
