# Decoding Spotify: The Effect of the First Songs

Rahul Vishwkarma · Course project with Anirudh Parameswaran and Harsh Yadav, TU Dortmund · 30 December 2026

PDF: [01_first_song_effect_report.pdf](01_first_song_effect_report.pdf). Made by `scripts/make_report.py`.

## Question

When the chosen songs are over, Spotify continues with songs of its own choice. How much do the first songs shape what comes next? In a course experiment, new accounts played two start songs of one genre and then 50 songs that Spotify recommended. The drift of a song is the distance of its audio features to the mean of the two start songs. **Hypothesis:** within a playlist, the recommended songs move closer to the start songs, so the drift falls with the position. As in the report of the course, a line through the mean drift per position decides, for each genre, with the limit p < 0.01.

## Setup

| Data |  |
| --- | --- |
| Accounts | 79 of 89, without copied playlists; 2 genders, 3 ages, 5 genres, 1 to 4 accounts per combination |
| Songs | 3,899 recommended, 681 different ones |
| Features | popularity, acousticness, danceability, energy, instrumentalness, liveness, loudness, speechiness, tempo, valence (standardised); key and mode |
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

| Genre | Accounts | Mean | SD | Slope (all songs, as in the report) | p, positions (all songs, as in the report) | p, accounts (all songs, as in the report) | Slope (only songs with measured features) | p, positions (only songs with measured features) | p, accounts (only songs with measured features) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Pop & Mainstream | 14 | 3.345 | 0.750 | +0.0003 | 0.872 | 0.742 | +0.0012 | 0.531 | 0.227 |
| Urban & Contemporary | 17 | 3.418 | 1.285 | −0.0020 | 0.585 | 0.442 | −0.0028 | 0.423 | 0.284 |
| Electronic & Beat-Based | 14 | 3.452 | 0.864 | **−0.0059** | **0.0045** | **0.0091** | −0.0015 | 0.498 | 0.515 |
| Rock & Heavy | 16 | 3.195 | 1.035 | −0.0017 | 0.653 | 0.471 | −0.0005 | 0.887 | 0.700 |
| Roots, Jazz & Classical | 18 | 3.785 | 0.805 | **−0.0068** | **0.0006** | **0.0008** | **−0.0051** | **0.0058** | **0.0081** |

Mean and SD of the drift of single songs; slope: change of the drift per song; bold: both tests below the limit.

![Mean drift of all accounts at each position. Blue: slope significant in the test per position.](../figures/trends.png)

Mean drift of all accounts at each position. Blue: slope significant in the test per position.

## Findings

**Roots, Jazz & Classical moves closer to its start songs.** The change is small: from the first to the last recommended song, the line falls by 0.33, 0.4 standard deviations of the drift of single songs. The trend stays when only songs with measured features count (p = 0.0058 and 0.0081).

**The trend in Electronic & Beat-Based comes from missing data.** Songs without audio features were filled in with the median of the genre. A median is never extreme, so these songs seem close to the start songs: their mean drift is 2.26, that of measured songs 3.53. They are 3.7 % of the songs up to position 26 and 9.3 % after it. Without them, the slope falls from −0.0059 to −0.0015 (p = 0.498).

**Pop, Urban and Rock show no trend,** neither with all songs nor with the measured ones.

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

↓ closer to the start songs, ↑ away from them, p < 0.01. The last two rows were added when the results of the others were known. Without the filled-in songs, Electronic has no trend with six components or one-hot coding either (notebook 02).

**The trend in Roots does not hold everywhere.** With six principal components, which keep 90.7 % of the variance, it misses the limit (p = 0.033 and 0.0101), also without the filled-in songs (notebook 02). In all other rows, both tests find it.

**The two tests can disagree.** With one-hot coding, the test per account finds that Pop moves away from its start songs (p = 0.0018), the test per position does not (p = 0.098). No other definition shows this, so it is not taken as a result.

## Songs that appear in several genres

![Every column is a combination of genres; the bar counts the songs that appear in exactly these genres.](../figures/genre_overlap.png)

Every column is a combination of genres; the bar counts the songs that appear in exactly these genres.

Of 681 songs, 66 (9.7 %) appear after start songs of different genres. Pop, Urban, Electronic and Rock share songs in many combinations; Roots, Jazz & Classical shares none.

## What changed since the report of the course

**The trend in Electronic is no longer a result;** see page 1. All numbers of the report's table are reproduced; only the p-value in its text, 0.0020, was the standard error of the slope (p = 0.0045).

**The drift never used principal components.** The report calls them the basis of the analysis, but the code computes the distance from the ten features. Its formula for key and mode is not the one in the code either. Both variants are now check runs.

**Fewer songs are shared between genres.** The report says 21.02 % of all songs. This is the mean of the five shares per genre; of all songs it is 9.7 %.

**One account was removed by mistake.** It shares one song with the account it was taken for; real copies share 48 to 50. The main result keeps the 79 accounts of the report. With 80, the test per account misses the limit in Electronic (p = 0.0102); nothing else changes.

## Limits

Every genre has one pair of start songs, so genre and start songs cannot be separated. “Kick, Push” (Urban) and the “Moonlight” sonata (Roots) have no audio features; one half of the reference is then a typical song of the genre. The order of the songs comes from the times of playing and is not guaranteed. Songs were played for 25 seconds (median), so Spotify learned little about the accounts. Several accounts belong to the same participant.
