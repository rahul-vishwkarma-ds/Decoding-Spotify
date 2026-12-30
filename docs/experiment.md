# From the question to the data

How the experiment was planned, how the data was collected, and what went differently than planned. Sources: the
[slides](research-presentation-1.html) of the planning phase, the
[report of the course](../archive/Report___CS_2___Spotify__1_.pdf), the
[description of the data](data_description.pdf) and the raw data itself. Conclusions drawn from the data are marked as such.

## 1. Choosing the questions

A question had to fit the core of a recommendation system, and it had to be possible to collect the data with test accounts and
an API. Five candidates were compared:

| What may change the recommendations | Decision | Reason in the slides |
|---|---|---|
| First songs | **question 1** | the system has to guess the taste from the first input |
| Age and gender of the user | **question 2** | can be set in test accounts |
| Device, and free or premium account | dropped | collection by hand, no money for premium accounts |
| Time of day, weekday, special occasions | dropped | more factors that cannot be controlled, short collection period |
| Friends and their listening | dropped | needs many more accounts, friendships between test accounts are not real |

## 2. From the questions to hypotheses

The slides ask open questions. To be tested, each one needs a measure and a statement that the data can contradict:

| | Question 1 | Question 2 |
|---|---|---|
| Question in the slides | How does the genre or audio features of the first selected songs affect the recommended songs' genres? | How does user information such as age and gender affect the recommended songs? |
| Problem | the data has no genre for the recommended songs | "the recommended songs" can mean their sound or the songs themselves |
| Measure | drift: distance of the features of a song to the two start songs | drift, and the share of songs that two accounts have in common |
| Hypothesis | within a playlist, the songs move closer to the start songs | gender and age change the recommended songs |
| Null hypothesis | the slope of the drift over the position is 0, for each genre | the mean drift is the same in all groups; accounts of the same group have no more songs in common than others |
| Limit | 0.05 / 5 genres = 0.01 | 0.05 / 4 tests = 0.0125 |
| Written down | the test comes from the report of the course | after the course, before the tests were applied |

The hypotheses and all runs are in [`experiments/`](../experiments), one `hypothesis.yaml` per question.

## 3. The design

Three factors, every combination: **2 genders × 3 ages × 5 genres = 30 conditions**, with three accounts each, 90 in total.
With several accounts per condition, differences between accounts can be told apart from effects of the factors.

**Ages** are set by the date of birth in the account: 1 January 2005 (20 years), 1985 (40) and 1965 (60).

**Genres.** A list of 15 main genres with 5,680 subgenres was joined to five groups. It has no numbers for how similar two genres
are, so this was done by hand, by sound and by how people listen:

| Group | Main genres | Subgenres |
|---|---|---:|
| Pop & Mainstream | Pop, Easy listening, New age, Latin | 1,747 |
| Urban & Contemporary | Hip Hop, R&B | 619 |
| Electronic & Beat-Based | Electronic | 525 |
| Rock & Heavy | Rock, Metal | 1,342 |
| Roots, Jazz & Classical | Country, Folk/Acoustic, Blues, Jazz, Classical, World/Traditional | 1,447 |

**Start songs.** All accounts of a genre start with the same two songs: one new and popular (after 2020), one old and less popular
(before 2010). This should balance the effects of popularity and release date. In brackets: the popularity in the data, from
0 to 100.

| Group | New, more popular | Old, less popular | Rule kept? |
|---|---|---|---|
| Pop & Mainstream | As It Was (88) | Breathe on Me (56) | yes |
| Urban & Contemporary | INDUSTRY BABY (74) | Kick, Push (64) | yes |
| Electronic & Beat-Based | I'm Good (Blue) (85) | Subzero (45) | yes |
| Rock & Heavy | I WANNA BE YOUR SLAVE (83) | Tear Away (67) | yes |
| Roots, Jazz & Classical | I've Got You Under My Skin, 2024 remaster (**7**) | "Moonlight" sonata (**70**) | **no, reversed** |

The remaster of an old song is new as a release, but hardly anyone plays this version. This one choice is behind the trend that
the report found in Roots, Jazz & Classical ([results](../README.md#results)).

## 4. Collecting the data

25 participants of the course made the accounts and recorded the songs between 17 November 2025 and 16 January 2026.

1. **Account.** Create a new Spotify account with the gender and date of birth of the condition.
2. **Listening.** Play the two start songs, then let Spotify continue. Half of the playlists were recorded within an hour.
3. **History.** Read the songs with the Spotify Web API: an app registered at Spotify for Developers, login of every account with
   OAuth, requests with the Python library Spotipy. The result has the name, artists, length, popularity and time of playing of
   each song.
4. **Audio features.** The slides planned to take them from Spotify, too. Spotify
   [closed this function for new apps](https://developer.spotify.com/blog/2024-11-27-changes-to-the-web-api) on 27 November 2024.
   They come from the ReccoBeats API instead.
5. **Merging.** One group of the course joined the files of all participants, removed columns, sorted the songs by time, and
   replaced the start songs in every playlist, because some were missing. The result is
   [`data/raw/played_out.csv`](../data/raw/README.md).

**Why there are 48 to 50 recommended songs.** Spotify returns
[at most 50 songs](https://developer.spotify.com/documentation/web-api/reference/get-recently-played) of the listening history.
If both start songs are among them, 48 recommended songs are left (19 accounts), with one of them 49 (19 accounts), with none 50
(51 accounts). This is a conclusion from the numbers; it fits the start songs that were missing before the merging. In the last
case, the first recommended songs may be missing as well, so position 2 is not certain to be the first recommendation.

The scripts of steps 3 and 4 are not in this repository. It starts with the merged file.

## 5. What went wrong, and what it changed

| Problem | Cause | Effect | What was done |
|---|---|---|---|
| 9 accounts are copies of others | Spotipy keeps the login in a file, `.cache`. If it is not deleted, the next account gets the history of the last one | a tenth of the accounts is lost; 1 to 4 per condition instead of 3 | removed, see `configs/cleaning.yaml` |
| 89 accounts instead of 90 | 27 conditions have three accounts, two have 2, one has 4 | small | none needed |
| 273 of 4572 rows have no audio features | probably no entry at ReccoBeats; two start songs are among them | filled-in values cause the trend in Electronic | tests repeated without these songs |
| The start songs of Roots break the rule | popularity of the remaster | causes the trend in Roots | tests repeated without popularity |
| The order of the songs is not guaranteed | wrong times for some participants | a trend over the positions is harder to see | stated as a limit |
| Playlists were recorded on different days | the time was dropped as a question, but not kept constant | playlists recorded within a day of each other share 65 % of their songs, others 37 %, a larger difference than between genders or ages | checked in question 2 |

## 6. What a next experiment should do differently

- **Several pairs of start songs per genre.** Now a result for a genre is a result for two songs.
- **Check the start songs before the collection**: audio features exist, popularity follows the rule.
- **Keep the time constant**: every participant records all ages and genders on the same day, in random order.
- **Read the history more than once per playlist**, so that no song falls out of the last 50, and compare the account name in the
  answer with the planned account, so that no copy is saved.
- **Write down hypotheses, tests and limits before the collection.**
