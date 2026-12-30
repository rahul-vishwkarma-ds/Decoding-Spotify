# Raw data

`played_out.csv`: 4572 rows, one per song in a playlist, from 89 accounts. The whole course collected it in autumn and
winter 2025/26 (Case Studies II, TU Dortmund University); the group that merged the files describes it in
[`docs/data_description.pdf`](../../docs/data_description.pdf).

For every account, the two start songs of a genre were played, and then the songs that Spotify recommended. The histories come
from the Spotify Web API, the audio features from the ReccoBeats API. The whole way from the question to this file:
[`docs/experiment.md`](../../docs/experiment.md).

| Column | Meaning |
|---|---|
| `user` | account; the text after `_` is the name that the participant gave it |
| `gender`, `age` | profile of the account: F or M; 20, 40 or 60 years |
| `first_genre` | genre of the start songs: 1 Pop & Mainstream, 2 Urban & Contemporary, 3 Electronic & Beat-Based, 4 Rock & Heavy, 5 Roots, Jazz & Classical |
| `position` | 0 and 1 are the start songs, 2 to 51 the recommended songs |
| `played_at` | time of playing (UTC); invented for the start songs |
| `track.*` | name, artists, length and popularity (0 to 100) of the song |
| `accousticness` (sic) to `valence` | audio features: tempo in beats per minute, loudness in dB, `key` 0 to 11 (C to B), `mode` 0 minor or 1 major, the others 0 to 1 |

Known flaws:

- **The order is not guaranteed.** `position` comes from sorting by `played_at`, and some participants had wrong times.
- **The start songs were removed and added again** for every account, because some were missing. Playlists therefore have 50
  to 52 songs.
- **Some playlists are copies** of another account's playlist. `scripts/prepare_data.py` removes them
  (`configs/cleaning.yaml`).
- **273 rows have no audio features**, among them two start songs: "Kick, Push" (Urban) and the "Moonlight" sonata (Roots).
- Some accounts have the same song twice.
