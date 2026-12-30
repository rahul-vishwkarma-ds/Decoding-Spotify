# Decoding Spotify: The Effect of Gender and Age

Rahul Vishwkarma · Course project with Anirudh Parameswaran and Harsh Yadav, TU Dortmund · 30 December 2026

PDF: [02_user_personalization_report.pdf](02_user_personalization_report.pdf). Made by `scripts/make_report.py`.

## Question

Does Spotify recommend other songs to a woman of 20 than to a man of 60, if both start with the same songs? In a course experiment, new accounts with a given gender and age played two start songs of one genre and then 48 to 50 songs that Spotify recommended. **Hypothesis:** gender and age of the account change the recommended songs. Two measures: the drift, which is the distance of the songs to the start songs in their features, and the share of songs that two playlists have in common. This gives four tests, each with the limit p < 0.0125 (0.05, divided by four). They were written before they were applied; only the mean drift per group was known.

## Setup

| Data |  |
| --- | --- |
| Accounts | 79 of 89, without copied playlists; 2 genders, 3 ages, 5 genres, 1 to 4 accounts per combination |
| Songs | 3,899 recommended; 681 different ones, with the start songs |
| Features | nine audio features (acousticness, danceability, energy, instrumentalness, liveness, loudness, speechiness, tempo, valence) and popularity, all standardised; key and mode |
| Missing | 249 rows without audio features; filled in with the median of the genre |
| Sources | Spotify Web API, ReccoBeats API |
| Software | statsmodels 0.15.0, Python 3.12.3 |

| Method |  |
| --- | --- |
| Drift | Euclidean distance of the ten features to the mean of the start songs, plus the share of key and mode that differ; one mean per account |
| Test of the drift | analysis of variance with genre, gender and age (type II) |
| Shared songs | 591 pairs of accounts with the same start songs: songs in both playlists, divided by songs in at least one |
| Test of the shared songs | are pairs of the same group more similar? 10,000 random permutations of the labels, only among accounts with the same genre and the same value of the other factor |

## Results

| Measure and factor | Groups | Difference | Range | p |
| --- | ---: | ---: | ---: | ---: |
| Mean drift, gender | F: 3.45, M: 3.45 | +0.001 (M − F) | −0.052 to 0.055 | 0.965 |
| Mean drift, age | 20: 3.47, 40: 3.46, 60: 3.42 | −0.045 (60 − 20) | −0.110 to 0.019 | 0.379 |
| Shared songs, gender | same: 40.1 %, different: 40.1 % | 0.0 points | −1.5 to 2.6 | 0.592 |
| Shared songs, age | same: 38.0 %, different: 41.0 % | −2.9 points | −1.9 to 2.3 | > 0.999 |

Difference: between groups (age: the largest one, adjusted for the genre and the gender), or between pairs of the same and of different groups. Range: 95 % confidence interval of the difference (drift), or 95 % of the differences with shuffled labels (shared songs).

![Mean drift of every account, relative to the mean of its genre.](../figures/groups.png)

Mean drift of every account, relative to the mean of its genre.

## Findings

**Neither gender nor age changes the drift visibly.** The 95 % intervals also limit how large an effect could be: at most 0.055 between the genders and 0.110 between two ages, while the mean drift is 3.45.

**Accounts of the same gender or age do not have more songs in common.** Two playlists with the same start songs share 40 % of their songs on average. Accounts of the same age share even fewer; page 2 shows the likely reason.

**The genres cannot be compared with this measure.** Their mean drifts differ (F = 58, p < 0.0001), but every genre has its own pair of start songs as the reference.

# Why Accounts of the Same Age Share Fewer Songs

Not planned: added when the results were known

## Shared songs

![Observed difference between pairs of the same and of different groups, and the differences with shuffled labels.](../figures/permutations.png)

Observed difference between pairs of the same and of different groups, and the differences with shuffled labels.

![Share of common songs of every pair of accounts, and the time between their recordings.](../figures/recording_times.png)

Share of common songs of every pair of accounts, and the time between their recordings.

| Pairs recorded | Pairs | Shared songs | of different age | Difference, age | Difference, gender |
| --- | ---: | ---: | ---: | ---: | ---: |
| within a day | 73 | 65 % | 63 | +2.7 points | +3.1 points |
| later | 518 | 37 % | 353 | −0.5 points | −0.1 points |

Shared songs: adjusted for the genre. Difference: pairs of the same group minus pairs of different groups.

## Findings

**Accounts of the same age share fewer songs than chance allows.** The difference is −2.9 points; 95 % of the shuffled labels give −1.9 to 2.3. A one-sided test, which was not planned, gives p = 0.0005. The planned test asked whether they share more.

**The time of the recording is the likely reason.** Playlists recorded within a day of each other share 65 % of their songs, others 37 %. Of these 73 close pairs, 63 have different ages, perhaps because participants recorded accounts of different ages in a row. Among the later pairs, the difference is only −0.5 points. The data cannot tell for sure whether the date or the participant makes the playlists similar.

**The checks agree.** With 80 accounts, one of which was removed by mistake in the course, the drift gives gender p = 0.982, age p = 0.347 and the shared songs gender p = 0.635, age p > 0.999. With measured songs only, the drift gives gender p = 0.898, age p = 0.326; without popularity, gender p = 0.625, age p = 0.734.

## What changed since the report of the course

The slides asked this question and the experiment varied gender and age, but the report did not test them. This analysis is new.

## Limits

The accounts were new, and songs were played for 25 seconds (median). Spotify knew little more about them than gender, age and the start songs; what it does with a long listening history is another question. There are only 1 to 4 accounts per combination of gender, age and genre, too few to see effects in single genres. Several accounts belong to the same participant, so they are not fully independent.
