# Decoding Spotify: What Shapes the Recommended Songs?

Course project (Case Studies II), TU Dortmund University, winter term 2025/26.
Anirudh Parameswaran, Rahul Vishwkarma and Harsh Yadav.

When the chosen songs of a playlist are over, Spotify continues with songs of its own choice. How much do the first songs, and
the gender and age of the account, shape what comes next? In a course experiment, 25 participants created new Spotify
accounts with a given gender (F, M) and age (20, 40, 60), played two start songs of one of five genres, and recorded the 48 to
50 songs that Spotify recommended. This project measures the *drift* of every recommended song: the distance of its features to
the two start songs. The features are nine audio features, such as energy and tempo, and the popularity of the song.

**In short:** the sound of the recommended songs shows no reliable trend towards the start songs or away from them, and gender
and age make no visible difference. The report of the course found a trend in two genres; both have another cause.

![Mean drift at each position of the playlist](report/figures/trends.png)

*Each point is the mean drift of all accounts at one position. Blue: significant slope, the songs move closer to the start
songs. Top: all songs, as in the report. Middle: without songs whose audio features are missing. Bottom: without popularity.*

## The experiment

| Step | What was done |
|---|---|
| Questions | five candidates compared; the first songs, and gender and age, were kept, because test accounts and an API are enough to study them |
| Design | 2 genders × 3 ages × 5 genres = 30 conditions, three accounts each |
| Genres | 15 main genres with 5,680 subgenres, joined to five groups |
| Start songs | the same two for all accounts of a genre: one new and popular, one old and less popular |
| Collection | 25 participants, November 2025 to January 2026: listening history from the Spotify Web API (OAuth, Spotipy), audio features from the ReccoBeats API |
| Result | 89 accounts, 4572 rows; 79 accounts after removing copies |

Two decisions of this phase explain the results below: one start song breaks the rule for popularity, and the time of the
recording was not kept constant. How the questions became hypotheses, what went wrong in the collection, and what a next experiment
should change: [`docs/experiment.md`](docs/experiment.md).

## Results

### 1. Do the recommended songs move closer to the first songs?

Two tests for every genre, both for the slope of the drift over the position in the playlist. The first one is the test of the
course report: one line through the 50 mean drifts. The same accounts are behind all 50 points, so the second test fits one
line per account. The table shows both p-values, *first test / second test*; bold: below the limit of 0.01 (0.05, divided
by five genres).

| Genre of the start songs | Mean drift | Slope per song | All songs, as in the report | Measured songs only | Without popularity |
|---|---:|---:|---:|---:|---:|
| Pop & Mainstream | 3.345 | +0.0003 | 0.872 / 0.742 | 0.531 / 0.227 | 0.436 / 0.121 |
| Urban & Contemporary | 3.418 | −0.0020 | 0.585 / 0.442 | 0.423 / 0.284 | 0.490 / 0.365 |
| Electronic & Beat-Based | 3.452 | −0.0059 | **0.0045** / **0.0091** | 0.498 / 0.515 | 0.094 / 0.088 |
| Rock & Heavy | 3.195 | −0.0017 | 0.653 / 0.471 | 0.887 / 0.700 | 0.680 / 0.527 |
| Roots, Jazz & Classical | 3.785 | −0.0068 | **0.0006** / **0.0008** | **0.0058** / **0.0081** | 0.654 / 0.610 |

- **Electronic & Beat-Based: the trend comes from missing data.** 249 of 4057 rows have no audio features, and the report
  filled them in with the median of the genre. A median is never extreme, so these songs seem close to the start songs. In
  Electronic they are 3.7 % of the first half of the playlists and 9.3 % of the second. Without them, the trend is gone.
- **Roots, Jazz & Classical: the trend comes from the popularity of one start song.** Popularity says nothing about the sound.
  The start song "I've Got You Under My Skin", in a remaster of 2024, has a popularity of 7; the recommended songs have a
  median of 63. They become less popular along the playlist, so they come closer to this low value. Without popularity,
  the trend is gone. Leaving out any other single feature keeps it.
- **Pop depends on the formula.** If key and mode are compared with the formula in the report (one-hot coding), Pop moves
  *away* from its start songs. With all songs only the second test finds this (p = 0.0018), with measured songs and without
  popularity both do (p = 0.0053 and < 0.0001). The other definitions of the drift do not show it. It is one of many checks that
  were not planned, so it is not taken as a result.
- **Few songs appear in more than one genre**: 66 of 681 (9.7 %, start songs included). Roots, Jazz & Classical shares none
  with the others.

### 2. Do gender and age change the recommendations?

No difference was found in the drift, and accounts of the same gender or age do not have more songs in common. Limit for each of
the four tests: 0.0125.

| Measure | Gender | Age |
|---|---|---|
| Mean drift per account | F 3.45, M 3.45; p = 0.965 | 20: 3.47, 40: 3.46, 60: 3.42; p = 0.379 |
| Common songs of two accounts (songs in both playlists, divided by songs in at least one) | same gender 40.1 %, different 40.1 %; p = 0.592 | same age 38.0 %, different 41.0 %; p > 0.999 |

- **The data also limit how large an effect could be**: in the mean drift, the 95 % intervals allow at most 0.055 between the
  genders and 0.110 between two ages.
- **Accounts of the same age have fewer songs in common than chance allows.** The planned test asked only whether they have
  *more*, which gives p > 0.999. The opposite question, not planned, gives p = 0.0005.
- **The time of the recording is the likely reason.** Playlists recorded within a day of each other share 65 % of their songs,
  others 37 %. Of the 73 close pairs, 63 have different ages, which raises the similarity of different ages. Among the pairs
  recorded further apart, the difference is only −0.5 points instead of −2.9.

### What limits these results

- That no trend is found does not prove that there is none.
- Every genre has only one pair of start songs, so genre and start songs cannot be separated.
- Two of the ten start songs, "Kick, Push" (Urban) and the "Moonlight" sonata (Roots), have no audio features. For these
  genres, one half of the reference is a typical song of the genre.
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

1. **The trends in Electronic and in Roots are no longer results**, see above.
2. **The drift never used principal components.** The report calls them the basis of the analysis, but its code uses the ten
   features. The code also compares key and mode directly, while the report gives a formula for one-hot coding. Both variants
   are now separate runs. Without the filled-in songs, Electronic has no trend in any of them, and without popularity, Roots has
   none ([notebook 02](notebooks/02_results.ipynb)).
3. **9.7 % of the songs appear in several genres, not 21.02 %.** The report gives the mean of the five shares per genre.
4. **One account was removed by mistake.** It shares one song with the account it was taken for; real copies share 48 to 50.
   The main results keep the 79 accounts of the report, and every experiment is repeated with 80. Only one of the results
   above changes: the test per account in Electronic then misses the limit (p = 0.0102).
5. **Question 2 is new.** The experiment varied gender and age, but the report did not test them.

The full list is in [`archive/README.md`](archive/README.md).

## Method

| Step | Choice | Settings |
|---|---|---|
| Data | the merged file of the course, one row per song | [`data/raw/README.md`](data/raw/README.md) |
| Cleaning | copied playlists removed, ten features standardized, missing values filled in with the median of the genre (key and mode: most frequent value) | `configs/cleaning.yaml` |
| Drift | Euclidean distance of the ten features to the mean of the two start songs, plus the share of key and mode that differ from them | `configs/drift.yaml` |
| Question 1 | slope of the drift over the positions, two tests per genre; the one of the report decides | `configs/evaluation.yaml` |
| Question 2 | drift: analysis of variance with genre, gender and age; shared songs: 10 000 random permutations of the labels | `configs/evaluation.yaml` |
| Check runs | six principal components, one-hot coding of key and mode, 80 accounts, measured songs only, without popularity | `experiments/*/hypothesis.yaml` |

The tests of question 2 were written and committed before they were applied; only the mean drift per group was known. The runs
with measured songs only and without popularity were added when the other results were known.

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
docs/                experiment.md: from the question to the data; class notes, guidelines, slides, description of the data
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
