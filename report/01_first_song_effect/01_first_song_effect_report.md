# Decoding Spotify: The Effect of the First Songs

Rahul Vishwkarma · Course project with Anirudh Parameswaran and Harsh Yadav, TU Dortmund · 30 December 2026

PDF: [01_first_song_effect_report.pdf](01_first_song_effect_report.pdf). Made by `scripts/make_report.py`.

## Question

When the chosen songs are over, Spotify continues with songs of its own choice. How much do the first songs shape what comes next? In a course experiment, new accounts played two start songs of one genre and then 48 to 50 songs that Spotify recommended. The drift of a song is the distance of its features to the mean of the two start songs. **Hypothesis:** within a playlist, the recommended songs move closer to the start songs, so the drift falls with the position. As in the report of the course, a line through the mean drift per position decides, for each genre, with the limit p < 0.01.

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
| Drift | Euclidean distance of the ten features to the mean of the start songs, plus the share of key and mode that differ (0, 0.5 or 1) |
| Test per position | line through the mean drift at the positions 2 to 51, two-sided test of its slope |
| Test per account | one line per account, t-test of the mean slope; stands next to the first test, because the same accounts are behind all positions |
| Limit | 0.01: 0.05, divided by five genres (Bonferroni) |

## Results

| Genre | Accounts | Mean | SD | Slope | p pos. (all songs, as in the report) | p acc. (all songs, as in the report) | p pos. (measured songs only) | p acc. (measured songs only) | p pos. (without popularity) | p acc. (without popularity) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Pop & Mainstream | 14 | 3.345 | 0.750 | +0.0003 | 0.872 | 0.742 | 0.531 | 0.227 | 0.436 | 0.121 |
| Urban & Contemporary | 17 | 3.418 | 1.285 | −0.0020 | 0.585 | 0.442 | 0.423 | 0.284 | 0.490 | 0.365 |
| Electronic & Beat-Based | 14 | 3.452 | 0.864 | −0.0059 | **0.0045** | **0.0091** | 0.498 | 0.515 | 0.094 | 0.088 |
| Rock & Heavy | 16 | 3.195 | 1.035 | −0.0017 | 0.653 | 0.471 | 0.887 | 0.700 | 0.680 | 0.527 |
| Roots, Jazz & Classical | 18 | 3.785 | 0.805 | −0.0068 | **0.0006** | **0.0008** | **0.0058** | **0.0081** | 0.654 | 0.610 |

Mean and SD of the drift of single songs; slope: change of the drift per song; p pos. and p acc.: tests per position and per account; bold: below the limit. Measured songs: those with audio features.

![Mean drift of all accounts at each position. Blue: slope significant in the test per position.](../figures/trends.png)

Mean drift of all accounts at each position. Blue: slope significant in the test per position.

## Findings

**The sound of the recommended songs shows no reliable trend in any genre.** The report found that the songs move closer to the start songs in Electronic and in Roots. Both trends have another cause.

**Electronic & Beat-Based: missing data.** Songs without audio features were filled in with the median of the genre. A median is never extreme, so these songs seem close to the start songs: their mean drift is 2.26, that of measured songs 3.53. They are 3.7 % of the songs up to position 26 and 9.3 % after it. Without them, the slope falls from −0.0059 to −0.0015 (p = 0.498).

**Roots, Jazz & Classical: the popularity of one start song.** Popularity is one of the ten features, but it says nothing about the sound. The start song “I've Got You Under My Skin”, in a remaster of 2024, has a popularity of 7; the recommended songs have a median of 63. They become less popular along the playlist (the line falls from 67 to 57), so they come closer to this low value. Without popularity the trend is gone (p = 0.654). Leaving out any other single feature keeps it (notebook 02).

# Checks, Shared Songs and Corrections

Does the answer depend on how the drift is measured?

## The same tests with other choices

| p, positions / p, accounts | Pop | Urban | Electronic | Rock | Roots |
| --- | ---: | ---: | ---: | ---: | ---: |
| Ten features (main result) | 0.872 / 0.742 | 0.585 / 0.442 | 0.0045 ↓ / 0.0091 ↓ | 0.653 / 0.471 | 0.0006 ↓ / 0.0008 ↓ |
| Six principal components | 0.978 / 0.962 | 0.657 / 0.513 | 0.0042 ↓ / 0.0115 | 0.598 / 0.377 | 0.033 / 0.0101 |
| Key and mode one-hot | 0.098 / 0.0018 ↑ | 0.446 / 0.282 | 0.0066 ↓ / 0.0177 | 0.863 / 0.847 | 0.0005 ↓ / 0.0004 ↓ |
| 80 accounts | 0.864 / 0.726 | 0.581 / 0.438 | 0.0040 ↓ / 0.0102 | 0.655 / 0.473 | 0.0007 ↓ / 0.0009 ↓ |
| Measured songs only | 0.531 / 0.227 | 0.423 / 0.284 | 0.498 / 0.515 | 0.887 / 0.700 | 0.0058 ↓ / 0.0081 ↓ |
| Measured songs and start songs only | 0.531 / 0.227 | 0.531 / 0.388 | 0.498 / 0.515 | 0.887 / 0.700 | < 0.0001 ↓ / < 0.0001 ↓ |
| Without popularity | 0.436 / 0.121 | 0.490 / 0.365 | 0.094 / 0.088 | 0.680 / 0.527 | 0.654 / 0.610 |
| Measured songs only, without popularity | 0.186 / 0.024 | 0.295 / 0.219 | 0.975 / 0.899 | 0.913 / 0.757 | 0.696 / 0.750 |

↓ closer to the start songs, ↑ away from them, p < 0.01. The last four rows were added when the results of the others were known. Electronic has no trend without the filled-in songs, and Roots none without popularity, also with principal components or one-hot coding (notebook 02).

**Principal components.** Six components keep 90.7 % of the variance. With them, Roots misses the limit even with popularity (p = 0.033 and 0.0101).

**Pop depends on the formula.** With one-hot coding of key and mode, Pop moves away from its start songs. With all songs only the test per account finds this (p = 0.0018); with measured songs and without popularity both tests do (p = 0.0053 and < 0.0001). The other definitions do not show it, and it is one of many unplanned checks, so it is not taken as a result.

**The remaster weighs even more as the only start song.** “Moonlight” has no audio features. If it is left out, the remaster is the only reference in Roots, and the trend looks stronger (p < 0.0001).

## Songs that appear in several genres

![Every column is a combination of genres; the bar counts the songs that appear in exactly these genres.](../figures/genre_overlap.png)

Every column is a combination of genres; the bar counts the songs that appear in exactly these genres.

Of 681 songs, 66 (9.7 %) appear after start songs of different genres. Pop, Urban, Electronic and Rock share songs in many combinations; Roots, Jazz & Classical shares none.

## What changed since the report of the course

**The trends in Electronic and Roots are no longer results;** see page 1. All numbers of the report's table are reproduced; only the p-value for Electronic in its text, 0.0020, was the standard error of the slope (p = 0.0045).

**The drift never used principal components.** The report calls them the basis of the analysis, but its code computes the distance from the ten features. The code also compares key and mode directly, while the report gives a formula for one-hot coding. Both variants are now check runs.

**Fewer songs are shared between genres.** The report says 21.02 % of all songs. This is the mean of the five shares per genre; of all songs it is 9.7 %.

**One account was removed by mistake.** It shares one song with the account it was taken for; real copies share 48 to 50. The main result keeps the 79 accounts of the report. With 80, the test per account misses the limit in Electronic (p = 0.0102); nothing else changes.

## Limits

That no trend is found does not prove that there is none. Every genre has one pair of start songs, so genre and start songs cannot be separated. “Kick, Push” (Urban) and the “Moonlight” sonata (Roots) have no audio features; one half of the reference is then a typical song of the genre. The order of the songs comes from the times of playing and is not guaranteed. Songs were played for 25 seconds (median), so Spotify learned little about the accounts. Several accounts belong to the same participant.
