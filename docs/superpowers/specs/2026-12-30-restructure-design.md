# Restructure of Decoding Spotify: design

Date: 2026-12-30. Branch: `restructure`. Status: approved by the owner on 2026-12-30.

Items marked **(my call)** were decided by Claude while writing, not by the owner.

## Intent

The repository holds a finished course project (Case Studies II, TU Dortmund): how do the first two songs of a
playlist shape what Spotify recommends next? The work is in three notebooks with Windows paths, one of which reads a
file that is not in the repository. The owner wants the structure of `Estimating-Cosmological-Parameters`
(`cosmo_abi`) and `Surrogate-Modeling` (`sunsail_uq`), following the class notes, the slides and the report.

Assumed readers: people who arrive from the owner's portfolio page. They should see within a minute what was done and
what came out, and be able to run it.

## Goals

1. Same structure and conventions as `sunsail_uq`: `src/` package, YAML configs read into frozen dataclasses, thin
   scripts, experiment plans with run folders, unit and regression tests, `archive/`.
2. One experiment per research question of the slides.
3. The numbers of the report are reproduced from the raw data, by tests. What was wrong in its text is corrected.
4. One command repeats each experiment, from the raw data to the metrics.

## Non-goals

- New data, other recommendation systems, a model of the algorithm.
- A new long course report. Each experiment gets a two-page report, as in the other repositories.
- Changes to `main`, pushing, rewriting the history, the portfolio page. The owner pushes and merges.

## Anti-goals

- Numbers in the README that no script produces.
- Presenting the checks as if they agreed when they do not.
- More machinery than the sun sail project has.

## Decided by the owner (2026-12-30)

- The drift of the original code (ten standardized features) is the main result; six PCA components are a check.
- Key and mode are compared directly, as in the code. The one-hot formula of the report is a third run.
- The report's test decides (line through the position means). The test per account stands next to it everywhere.
- Gender and age become the second experiment, with drift and shared songs.
- The account names stay in the public data.
- The README gives the 15 main genres and 5,680 subgenres without a source, because report and slides disagree.

## What the course material says

- **Slides (Group C, week 3).** Question 1: how do genre or audio features of the first songs affect the recommended
  songs? Question 2: how do age and gender affect them? The report answers only the first.
- **Class notes.** Order of work: variables, flaws of the data, cleaning and imputation, *discussion of data quality*,
  descriptive plots, research questions, methods. `01_data.ipynb` follows this order.
- **Description of the data (`README.pdf`).** `position` comes from sorting by `played_at`, and the true order is not
  guaranteed. The start songs were removed and added again for every account, with invented times. Playlists have 50 to
  52 songs. Some accounts have the same song twice, for unknown reasons.
- **Guidelines for reports.** Check assumptions, discuss data quality, warn against misinterpretation, give an outlook;
  numbered figures and tables with captions, same axes for figures that are compared, software cited. The two-page
  reports keep to this.

## What is wrong or missing in the report

1. **PCA was not used for the drift.** The report calls it the foundation of the drift analysis; the code uses the ten
   features.
2. **"21.02 % of all recommended songs appear in several genres" is wrong.** It is 66 of 681 songs, 9.7 %. The 21.02 %
   is the mean of the five shares per genre.
3. **The p-value for Electronic is 0.0045**, not 0.0020, which is the standard error of the slope.
4. **The formula for key and mode** is not the one in the code.
5. **Positions**: the text says 2 to 49, the code uses 2 to 51.
6. **Gender and age** were varied, but never tested.
7. **Data quality**: nothing about the uncertain order or the added start songs. Two of the ten start songs, "Kick,
   Push" (Urban) and the "Moonlight" sonata (Roots/Jazz/Classical), have no audio features; their values are medians of
   the genre.
8. **Genre and start songs cannot be separated**: every genre has one pair of start songs.

## Feasibility: checked

Run in throwaway scripts on 2026-12-30, from the two CSV files.

- The ten features of `played_out_cleaned.csv` follow exactly from `played_out.csv`.
- Mean drifts, slopes and p-values equal those of `drfit_analysis.ipynb`; six components keep 90.67 % of the variance.
- All 30 conditions have accounts, 1 to 4 each (42 F, 37 M; 25, 25 and 29 accounts of age 20, 40 and 60).
- p-values of the slopes. Limit 0.01 (0.05, Bonferroni for five genres):

| Drift | Test | Pop | Urban | Electronic | Rock | Roots |
|---|---|---|---|---|---|---|
| ten features (main) | report | 0.872 | 0.585 | **0.0045** | 0.653 | **0.0006** |
| | per account | 0.742 | 0.442 | **0.0091** | 0.471 | **0.0008** |
| six components | report | 0.978 | 0.657 | **0.0042** | 0.598 | 0.0327 |
| | per account | 0.962 | 0.514 | 0.0115 | 0.377 | 0.0101 |
| one-hot | report | 0.098 | 0.446 | **0.0066** | 0.863 | **0.0005** |
| | per account | **0.0018** (away) | 0.282 | 0.0177 | 0.847 | **0.0004** |

So the main result depends on choices: no genre passes in all six rows. The README says this.

For question 2 only the mean drifts by gender (3.45 and 3.45) and age (3.47, 3.46, 3.42) were looked at. No test was
run, and shared songs were not compared between groups. The tests below were fixed before that.

**Found on the way (2026-12-30):** songs without audio features have the median of their genre and therefore a small drift.
In Electronic they are 3.7 % of the first and 9.3 % of the second half of the positions. Without them its slope is no
longer significant, in all definitions of the drift. Checks added: `measured_only` in `configs/drift.yaml`, r05 and r06 of
question 1, r05 of question 2. The main run stays as decided by the owner; README and reports name this next to it.

## Approaches

| | What | Trade-off |
|---|---|---|
| **A (chosen)** | Structure of the sister projects, one experiment per research question, one run per definition of the measure | Matches the other repositories and makes the checks comparable; more code than three notebooks |
| B | Package and scripts, but one `results/` folder without plans and run records | Less code, does not match |
| C | Clean the notebooks and fix the paths | Least work; not modular, no tests |

The owner chose A by asking for the structure of the two other projects.

## Structure

```
README.md  pyproject.toml  requirements-lock.txt  .gitignore  LICENSE
src/spotify_drift/
  config.py           YamlConfig, Paths, KEY=VALUE changes (as in sunsail_uq)
  data.py             raw file -> cleaned playlists; record of what was done
  drift.py            DriftConfig, DriftMetric: distance of every song to its start songs
  overlap.py          songs shared between genres, and between accounts
  trends.py           question 1: drift against position, both tests, Breusch-Pagan
  personalization.py  question 2: analysis of variance, permutation test
  experiments.py      HypothesisPlan, Run, records
  plotting.py         all figures
configs/              paths, cleaning, drift, evaluation (one YAML file each)
scripts/              prepare_data.py, measure.py, evaluate.py, run_hypothesis.py (all three), make_report.py
experiments/
  01_first_song_effect/     hypothesis.yaml, r01_ten_features/  r02_six_components/  r03_one_hot/
  02_user_personalization/  hypothesis.yaml, r01_drift/  r02_shared_songs/
data/raw/             played_out.csv and a README (columns, origin, flaws)
data/processed/       playlists.csv, preparation_info.json
notebooks/            01_data.ipynb, 02_results.ipynb
tests/unit/  tests/regression/
report/               01_first_song_effect/, 02_user_personalization/ (md, tex, pdf), figures/
docs/                 guidelines, class notes, slides of Group C, description of the data
archive/              the original notebooks, cleaned file, report, figure and README, with a README
```

## Behaviour

**Data** (`prepare_data.py`). Same steps as `EDA_viz.ipynb`: remove the copied playlists (list with reasons in
`configs/cleaning.yaml`), standardize the ten features, fill missing values with the median (key and mode: most
frequent value) of the genre. After removal, the script stops if two accounts still share songs with the same time
stamp. `preparation_info.json` holds the counts for README and reports: accounts, songs, missing values, songs per
genre and shared between genres, gaps between songs, start songs without features.

**Measures** (`measure.py`, one run each):

- *Drift* of a song at position 2 or later: Euclidean distance of its features to the mean of the two start songs, plus the
  share of key and mode that differ from the start songs. If the two start songs differ in key or mode, the smaller value
  counts, as in the original code. Settings: `pca_variance` (null, or 0.90 for six components) and
  `categorical` (`direct` or `one_hot`).
- *Shared songs* of two accounts with the same start songs: songs in both playlists divided by songs in at least one
  (Jaccard index), without the start songs.

**Question 1** (`trends.py`), per genre, two-sided, limit 0.01:

- the report's test: line through the 50 means per position; this one decides;
- one line per account, t-test of the mean slope; reported next to it;
- Breusch-Pagan test of the report's line, as in the notebook; mean and SD of the drift per genre.

**Question 2** (`personalization.py`), four tests, limit 0.0125 (0.05, Bonferroni) **(my call)**:

- *Drift*: one mean per account, analysis of variance with genre, gender and age (type II, because the cells are
  unequal); differences between the groups with 95 % intervals, so that "no effect" comes with a size.
- *Shared songs*: mean similarity of pairs in the same group minus pairs in different groups, within genres. The p-value
  comes from 10,000 seeded permutations of the labels, only among accounts with the same genre and the same value of the
  other factor.

Statements of the plans: 1. "Within a playlist, the recommended songs move closer to the two start songs." 2. "Gender and
age of the account change the recommended songs, with the same start songs."

**Records.** Every run folder holds its settings, measurements, metrics, plots, git commit and package versions.
`run_hypothesis.py` skips finished steps and stops if existing results were made with other settings; `--dry-run` and
`--out` as in the sister projects.

**Dependencies.** Python 3.12; numpy, pandas, scipy, scikit-learn, statsmodels, matplotlib, pyyaml. The UpSet plot is
drawn with matplotlib, about 30 lines, instead of the package `upsetplot` **(my call: one dependency less)**.

## README

Same order as the sister projects: one paragraph, one figure, results table, what the results mean, "Changes since the
report", method table, setup, reproduce, repository tree, tests, credits. The limits are next to the results: uncertain
order, one pair of start songs per genre, two start songs without features, several accounts per participant.

Credits: Anirudh Parameswaran, Rahul Vishwkarma, Harsh Yadav; data collected by the whole course (25 participants); the
lecturers. The README has no matriculation number; the archived report and README stay as they are.

## Archive

Moved with `git mv`: three notebooks, `played_out_cleaned.csv`, the report, `combine_reg.png`, the old `README.md` (as
`README_original.md`). `archive/README.md` lists each file and the errors above. Nothing is deleted.

## Tests

- Regression, against `archive/`: the cleaned data; tables 1 and 2 of the report; slopes, p-values and Breusch-Pagan
  values of the notebook; six components with 90.7 %.
- Unit: drift of a made-up playlist computed by hand, in all three definitions; the Jaccard index; the permutation test
  finds a planted effect and repeats with the same seed; configs, plans, run folders, skipping of finished steps.

## Done when

- `python -m pytest` and `ruff check` pass in a fresh environment from the lock file.
- `run_hypothesis.py --out <new folder>` gives the committed metrics again, for both experiments.
- Both notebooks run from top to bottom.
- Every number in README and reports is in a committed record.
- `git status` is clean, `main` is unchanged, nothing is pushed.

## Left to the builder

Names inside the modules, plot styling, order of the commits. This file and the plan are working notes; the last commit
removes them, as in the sun sail project.
