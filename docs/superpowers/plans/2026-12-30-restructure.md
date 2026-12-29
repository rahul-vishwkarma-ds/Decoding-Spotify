# Restructure Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Turn the three notebooks into a package with the structure of the sister projects, with one experiment per
research question of the slides and the originals in `archive/`.

**Architecture:** Package `spotify_drift`: raw file -> cleaned playlists -> measure (drift, or shared songs) -> tests. Thin scripts
around it; a plan (`hypothesis.yaml`) lists runs, a run folder keeps settings, measurements, metrics and records.

**Tech Stack:** Python 3.12, numpy, pandas >= 3.1, scipy, scikit-learn, statsmodels, matplotlib, pyyaml; pytest, ruff, nbclient.

**Spec:** `docs/superpowers/specs/2026-12-30-restructure-design.md`

## Global Constraints

- Work only on branch `restructure`; do not push; `main` stays as it is.
- Follow `sunsail_uq` (`../Surrogate-Modeling`): module docstring with usage, `YamlConfig` dataclasses, line length 110,
  ruff `E F W I B UP`.
- Main result: ten features, key and mode compared directly, the report's test. The test per account next to it.
- Limits: question 1 0.01 per genre (0.05 / 5); question 2 0.0125 per test (0.05 / 4).
- No `upsetplot`. No matriculation number outside `archive/`. Account names stay.
- Every number in README and reports comes from a committed record.

## Review Focus

- A raw file without an expected column: an error that names the column (Task 2).
- A copied playlist that is not on the removal list: stop, name the accounts (Task 2).
- An account without both start songs: an error, not a drift of NaN (Task 3).
- Fewer than two accounts in a genre: an error that names the genre, not a NaN in the metrics (Task 4).
- Existing data or runs made with other settings than the plan: stop, do not reuse (Task 6).

---

### Task 1: Archive, project files, config

**Files:** move the originals (spec, "Archive"; course files to `docs/`, `played_out.csv` to `data/raw/`); create `archive/README.md`,
`data/raw/README.md`, `pyproject.toml`, `.gitignore`, `src/spotify_drift/{__init__,config}.py`, `configs/paths.yaml`,
`tests/conftest.py`, `tests/unit/test_config.py`.

**Produces:** `PROJECT_ROOT`, `CONFIG_DIR`, `YamlConfig.from_yaml(path=None, **overrides)`, `.to_dict()`, `.to_yaml(path)`;
`Paths(raw_data, playlists, experiments_dir)`; `parse_key_values(items) -> dict`.

- [ ] `git mv` everything; commit alone, so that git shows pure renames
- [ ] Tests as in `sunsail_uq/tests/unit/test_config.py`: round trip, unknown and missing keys, `parse_key_values`, absolute paths
- [ ] Take over `config.py`; environment `.venv`; tests pass; commit

### Task 2: Data

**Files:** `src/spotify_drift/data.py`, `configs/cleaning.yaml`, `scripts/prepare_data.py`, `tests/unit/test_data.py`,
`tests/regression/test_original_data.py`.

**Produces:** `FEATURES` (10), `CATEGORICAL = ("key", "mode")`, `GENRES: dict[int, str]`;
`CleaningConfig(remove_accounts, remove_playlists)`; `load_raw(path=None) -> DataFrame`;
`shared_time_stamps(raw) -> DataFrame` (account, account, songs); `clean(raw, cfg) -> (playlists, info)`;
`load_playlists(path=None)`; `file_hash(path) -> str`.

- [ ] Tests: `clean(load_raw(), cfg)` equals `archive/played_out_cleaned.csv` (exact for text, 1e-12 for numbers); 79 accounts, 681
  songs, 4057 rows, 249 rows and 49 songs without features; the 16 accounts of the notebook share time stamps before
  cleaning, none after; an unlisted copy raises `ValueError` with both names; a missing column raises `ValueError` with its name
- [ ] Implement; `prepare_data.py` writes `data/processed/playlists.csv` and `preparation_info.json`; tests pass; commit

### Task 3: Drift and shared songs

**Files:** `src/spotify_drift/{drift,overlap}.py`, `configs/drift.yaml`, `tests/unit/{test_drift,test_overlap}.py`,
`tests/regression/test_original_drift.py`.

**Produces:** `DriftConfig(pca_variance: float | None, categorical: "direct" | "one_hot")`;
`DriftMetric(cfg).fit(playlists)`, `.measure(playlists) -> DataFrame[user, genre, gender, age, position, continuous, categorical,
drift]`, `.n_components`, `.explained_variance`; `genre_overlap(playlists) -> DataFrame[songs, exclusive]` (index genre);
`genre_combinations(playlists) -> dict[tuple[int, ...], int]`; `shared_songs(playlists) -> DataFrame[genre, user_a, user_b,
gender_a, gender_b, age_a, age_b, similarity]`.

- [ ] Tests, by hand: start songs at 0 and 2 in one feature, song at 4 -> continuous 3; key differs, mode equal -> 0.5 direct, 2/14 one-hot;
  start songs that differ -> the smaller key counts; a missing start song raises `ValueError` with the account; Jaccard of {a, b, c} and
  {b, c, d} is 0.5; start songs are not counted
- [ ] Regression: table 2 of the report (means 3.345, 3.418, 3.452, 3.195, 3.785; SDs 0.750, 1.285, 0.864, 1.035, 0.805); 6 components,
  0.907; table 1 (131/93, 159/114, 175/146, 138/95, 167/167); 66 of 681 songs in several genres; UpSet counts of figure 1
- [ ] Implement; tests pass; commit

### Task 4: Tests of question 1

**Files:** `src/spotify_drift/trends.py`, `configs/evaluation.yaml`, `tests/unit/test_trends.py`, regression in `test_original_drift.py`.

**Produces:** `EvaluationConfig(alpha, interval_level, permutations, seed)` in `experiments.py`-free module `evaluation.py`;
`position_means(drift) -> DataFrame[genre, position, mean, sd, n]`; `trend_metrics(drift, cfg) -> dict` with, per genre, `mean, sd, songs,
accounts, position_test {slope, se, p, r2, bp, bp_p}, account_test {slope, sd, p}` and `limit`.

- [ ] Tests: planted slope found by both tests; a genre with one account raises `ValueError` with its name; slopes, p-values and
  Breusch-Pagan values of the notebook to 4 decimals
- [ ] Implement; tests pass; commit

### Task 5: Tests of question 2

**Files:** `src/spotify_drift/personalization.py`, `tests/unit/test_personalization.py`.

**Produces:** `drift_metrics(drift, cfg) -> dict` (analysis of variance of the account means, type II: `f, df, p` for genre, gender, age;
differences between groups with intervals); `shared_song_metrics(pairs, cfg) -> dict` (per factor `same, different, difference, p`).

The similarity is taken relative to the mean of its genre. The permutation test is one-sided: the statement is that accounts of the
same group share more songs. `p = (1 + count(permuted >= observed)) / (1 + permutations)`.

- [ ] Tests: planted gender effect found in both, no age effect in the same data; same seed, same p; labels move only inside genre and other factor
- [ ] Implement; tests pass; commit **before** running it on the real data

### Task 6: Plans, runs, scripts, figures

**Files:** `src/spotify_drift/{experiments,plotting}.py`, `scripts/{measure,evaluate,run_hypothesis}.py`,
`experiments/{01_first_song_effect,02_user_personalization}/hypothesis.yaml`, `tests/unit/{test_experiments,test_scripts}.py`,
`tests/regression/test_chain.py`.

**Produces:** `RunPlan(measure, drift)`; `HypothesisPlan(folder, statement, test, runs)` with `check_run(label, run)`; `Run(folder)` with `info,
metrics, measurements, evaluation_dir, is_measured, is_evaluated`; `write_json, read_json, git_describe, package_versions`.

- [ ] Tests: both plans are valid; the runs of plan 1 are ten features, `pca_variance: 0.9`, `categorical: one_hot`; an unknown measure
  raises; finished steps are skipped; other settings or other data raise; the whole chain into a temporary folder gives the committed metrics
- [ ] Implement; tests pass; commit

### Task 7: Results, notebooks, reports, README

- [ ] Run both plans; commit data, runs and records
- [ ] `01_data.ipynb` (order of the class notes) and `02_results.ipynb`, executed; look at every figure
- [ ] `scripts/make_report.py`: two pages per experiment, md, tex and pdf; test that the committed reports are up to date
- [ ] README in the order of the spec; check every number against the records; commit

### Task 8: Final checks

- [ ] Fresh environment from `requirements-lock.txt`: `pytest`, `ruff check`; both plans with `--out` give the committed metrics
- [ ] Review of the whole branch by a fresh reviewer; fix what it finds
- [ ] Remove `docs/superpowers/`; commit; `git status` clean, `main` unchanged
