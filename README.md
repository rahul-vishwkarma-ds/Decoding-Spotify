# Decoding Spotify: What Shapes the Recommended Songs?

Course project (Case Studies II), TU Dortmund University, winter term 2025/26.
Anirudh Parameswaran, Rahul Vishwkarma and Harsh Yadav.

When the chosen songs of a playlist are over, Spotify continues with songs of its own choice. How much do the first songs, and
the gender and age of the account, shape what comes next? In a course experiment, 25 participants created new Spotify
accounts with a given gender (F, M) and age (20, 40, 60), played two start songs of one of five genres, and recorded the 50
songs that Spotify recommended. This project measures the *drift* of every recommended song, which is the distance of its
audio features to the two start songs, and tests what changes it.

![Mean drift at each position of the playlist](report/figures/trends.png)

*Each point is the mean drift of all accounts at one position. Blue: significant slope, which means that the songs move closer
to the start songs. Bottom row: only songs whose audio features were measured, not filled in.*

## Results

### 1. Do the recommended songs move closer to the first songs?

In four of five genres there is no reliable sign of it. In Roots, Jazz & Classical they do, by a small amount.

| Genre of the start songs | Mean drift | Slope per song | p, positions | p, accounts | Measured songs only: slope | p, positions | p, accounts |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pop & Mainstream | 3.345 | +0.0003 | 0.872 | 0.742 | +0.0012 | 0.531 | 0.227 |
| Urban & Contemporary | 3.418 | −0.0020 | 0.585 | 0.442 | −0.0028 | 0.423 | 0.284 |
| Electronic & Beat-Based | 3.452 | −0.0059 | **0.0045** | **0.0091** | −0.0015 | 0.498 | 0.515 |
| Rock & Heavy | 3.195 | −0.0017 | 0.653 | 0.471 | −0.0005 | 0.887 | 0.700 |
| Roots, Jazz & Classical | 3.785 | −0.0068 | **0.0006** | **0.0008** | −0.0051 | **0.0058** | **0.0081** |

Bold: below the limit of 0.01 (0.05, divided by five genres). The test per position is the one of the course report, a line
through the 50 mean drifts. The same accounts are behind all positions, so a second test, with one line per account, stands
next to it.

- **Roots, Jazz & Classical moves closer to its start songs.** From the first to the last recommended song, the line falls by
  0.33, which is 0.4 standard deviations of the drift of single songs. With another definition of the drift (six principal
  components), the trend misses the limit (p = 0.033 and 0.0101).
- **The trend in Electronic & Beat-Based comes from missing data.** 249 of 4057 rows have no audio features, and the report
  filled them in with the median of the genre. A median is never extreme, so these songs seem close to the start songs. In
  Electronic they are 3.7 % of the first half of the playlists and 9.3 % of the second. Without them, the trend is gone, in
  every definition of the drift.
- **Few songs appear in more than one genre**: 66 of 681 (9.7 %). Roots, Jazz & Classical shares none with the others.

### 2. Do gender and age change the recommendations?

No difference was found, neither in the drift nor in the songs themselves. Limit for each of the four tests: 0.0125.

| Measure | Gender | Age |
|---|---|---|
| Mean drift per account | F 3.45, M 3.45; p = 0.965 | 20: 3.47, 40: 3.46, 60: 3.42; p = 0.379 |
| Songs that two accounts have in common | same gender 40.1 %, different 40.1 %; p = 0.592 | same age 38.0 %, different 41.0 %; p > 0.999 |

- **The data also limit how large an effect could be**: in the mean drift, the 95 % intervals allow at most 0.05 between the
  genders and 0.11 between two ages.
- **The time of the recording matters more.** Playlists recorded within a day of each other share 65 % of their songs, others
  37 %. Most of the close pairs have different ages, probably because one participant recorded several accounts in a row. This
  is the likely reason why accounts of the same age share *fewer* songs. It was not planned, but found when the results were
  known.

### What limits these results

- Every genre has only one pair of start songs, so genre and start songs cannot be separated.
- Two of the ten start songs, "Kick, Push" (Urban) and the "Moonlight" sonata (Roots), have no audio features. With only the
  other start song as the reference, the trend in Roots is still there (p < 0.0001).
- The order of the songs comes from the times of playing and is not guaranteed.
- The accounts were new, and songs were played for 25 seconds (median). A long listening history may change the picture.
- Several accounts belong to the same participant, so they are not fully independent.

On two pages each: [the effect of the first songs](report/01_first_song_effect/01_first_song_effect_report.pdf)
([Markdown](report/01_first_song_effect/01_first_song_effect_report.md)) and
[the effect of gender and age](report/02_user_personalization/02_user_personalization_report.pdf)
([Markdown](report/02_user_personalization/02_user_personalization_report.md)).
All tables and figures: [`notebooks/01_data.ipynb`](notebooks/01_data.ipynb) and
[`notebooks/02_results.ipynb`](notebooks/02_results.ipynb).

### Changes since the report

The [report of the course](archive/Report___CS_2___Spotify__1_.pdf) and the original notebooks are in
[`archive/`](archive/README.md). The package gives the same cleaned data, slopes and p-values as the notebooks. What is
different now:

1. **The trend in Electronic is no longer a result**, see above.
2. **The drift never used principal components.** The report calls them the basis of the analysis, but the code uses the ten
   features. Its formula for key and mode is not the one in the code either. Both variants are now separate runs.
3. **9.7 % of the songs appear in several genres, not 21.02 %.** The report gives the mean of the five shares per genre.
4. **One account was removed by mistake.** It shares one song with the account it was taken for; real copies share 48 to 50.
   The main results keep the 79 accounts of the report, and every experiment is repeated with 80. Only one of the results
   above changes: the test per account in Electronic then misses the limit (p = 0.0102).
5. **Question 2 is new.** The experiment varied gender and age, but the report did not test them.

The full list is in [`archive/README.md`](archive/README.md).

## Method

| Step | Choice | Settings |
|---|---|---|
| Data | 89 accounts, 4572 rows; songs from the Spotify Web API, audio features from the ReccoBeats API | [`data/raw/README.md`](data/raw/README.md) |
| Genres | 15 main genres with 5,680 subgenres, joined to five groups | |
| Cleaning | copied playlists removed, ten features standardized, missing values filled in with the median of the genre (key and mode: most frequent value) | `configs/cleaning.yaml` |
| Drift | Euclidean distance of the ten features to the mean of the two start songs, plus the share of key and mode that differ | `configs/drift.yaml` |
| Question 1 | slope of the drift over the positions, one test per genre; decides: the test of the report | `configs/evaluation.yaml` |
| Question 2 | drift: analysis of variance with genre, gender and age; shared songs: 10 000 random permutations of the labels | `configs/evaluation.yaml` |
| Check runs | six principal components, one-hot coding of key and mode, 80 accounts, measured features only | `experiments/*/hypothesis.yaml` |

The tests of question 2 were written and committed before they were applied; only the mean drift per group was known. The runs
with measured features only were added when the other results were known.

## Setup

Python 3.12, with the exact package versions of the results:

```bash
python3.12 -m venv .venv
.venv/bin/python -m pip install -e ".[dev]" -c requirements-lock.txt
source .venv/bin/activate
```

## Use the drift

```python
from spotify_drift.data import load_playlists
from spotify_drift.drift import DriftConfig, DriftMetric

playlists = load_playlists()                               # 79 accounts, cleaned
metric = DriftMetric(DriftConfig.from_yaml()).fit(playlists)
drift = metric.measure(playlists)                          # one row per recommended song
drift.groupby("genre")["drift"].mean()                     # 3.345, 3.418, 3.452, 3.195, 3.785
```

## Reproduce

```bash
# every run of a question again, into a new folder (seconds)
python scripts/run_hypothesis.py experiments/01_first_song_effect --out repeat/01
python scripts/run_hypothesis.py experiments/02_user_personalization --out repeat/02

# one run with other settings, here with principal components that keep 95 % of the variance
python scripts/measure.py --name components_95 --set pca_variance=0.95
python scripts/evaluate.py experiments/r01_components_95 position_trend

# the cleaned data and the two reports (the PDFs need pdflatex)
python scripts/prepare_data.py
python scripts/make_report.py
```

`run_hypothesis.py` makes the data sets of a plan if they are missing and skips every finished step. It stops if existing data
or runs were made with other settings than the plan. Every run folder holds its settings, measurements, metrics, plots, git
commit and package versions.

## Repository

```
src/spotify_drift/   the package
  config.py            YamlConfig: YAML files <-> read-only config objects; Paths
  data.py              raw file -> cleaned playlists, and a record of what was done
  drift.py             DriftMetric: distance of every song to the start songs
  overlap.py           songs shared between genres, and between accounts
  trends.py            question 1: drift and position, both tests
  personalization.py   question 2: analysis of variance, permutation test
  evaluation.py        limits and settings of the tests
  experiments.py       HypothesisPlan, Run, records
  plotting.py          all figures
configs/             default settings, one file per section
scripts/             prepare_data.py, measure.py, evaluate.py, run_hypothesis.py (all three), make_report.py
experiments/         one folder per question (hypothesis.yaml), one run folder per variant
notebooks/           01 data, 02 results
tests/               unit tests; regression tests against the original notebooks and the report
data/                raw/: the file of the course; processed/: cleaned, with 79 and with 80 accounts
report/              one short report per question; figures/: the figures of this page and the reports
docs/                class notes, guidelines for reports, slides of the group, description of the data
archive/             the original notebooks, cleaned data and report
```

A variant is a change on the command line or in a plan, not a new file: `--set KEY=VALUE`.

## Tests

```bash
python -m pytest
ruff check
```

## Next steps

The first question needs more than one pair of start songs per genre, to separate the genre from the songs. For the second
one, every participant should record all ages and genders on the same day.

## Credits

The data was collected by all participants of the course. Course: Prof. Dr. Katja Ickstadt, Dr. Henrike Weinert, Yassine Talleb
and Carmen van Meegen, TU Dortmund University.
