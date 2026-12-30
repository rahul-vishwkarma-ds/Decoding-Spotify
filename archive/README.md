# Archive

The original analysis of the course project (February 2026), as it was handed in. Nothing here is needed to use the
project; the regression tests compare the package with it.

| File | What it is |
|---|---|
| `Report___CS_2___Spotify__1_.pdf` | The project report by Rahul Vishwkarma |
| `README_original.md` | The first README of the repository |
| `EDA_viz.ipynb` | Copied playlists, missing values, standardized features; songs shared between genres; PCA plot |
| `drfit_analysis.ipynb` | The results of the report: drift from the start songs, regression per genre, Breusch-Pagan test |
| `analysis.ipynb` | An earlier version of it, with all 89 accounts (before the copies were removed). It reads `played_out_imputed.csv`, which was never in the repository |
| `played_out_cleaned.csv` | The cleaned data, written by `EDA_viz.ipynb`; the package gives the same table |
| `combine_reg.png` | Figure with the regression lines of all genres |

The raw data is in [`data/raw/`](../data/raw/README.md). The notebooks look for the CSV files in their own folder and have
Windows paths.

## What is wrong or missing in the report

1. **The trend in Electronic & Beat-Based comes from missing data.** Songs without audio features have the median of the genre,
   so they seem close to the start songs. In Electronic they are 3.7 % of the first and 9.3 % of the second half of the
   playlists. Without them, the slope is not significant (p = 0.498 instead of 0.0045).
2. **The trend in Roots, Jazz & Classical comes from the popularity of one start song.** Popularity is one of the ten features, but
   says nothing about the sound. The start song "I've Got You Under My Skin", a remaster of 2024, has a popularity of 7, the
   recommended songs have a median of 63 and become less popular along the playlist. Without popularity, the slope is not
   significant (p = 0.654 instead of 0.0006).
3. **PCA was not used for the drift.** The report calls the six components the foundation of the drift analysis (sections
   6.2 and 7), but the notebook computes the drift from the ten features.
4. **"21.02 % of all recommended songs appear in playlists originating from multiple genres" is wrong.** It is 66 of 681
   songs, 9.7 %. The 21.02 % is the mean of the five shares per genre.
5. **The p-value for Electronic & Beat-Based is 0.0045**, not 0.0020 (section 6.4). 0.0020 is the standard error of the slope.
   Figure 6 has the right value.
6. **Key and mode are not compared as the formula says.** Equation 9 is for one-hot encoded values (14 bits); the notebook
   compares the two values directly.
7. **The regression uses positions 2 to 51**, not 2 to 49.
8. **Gender and age were varied in the experiment, but never tested.**
9. **The data quality is described too well.** The order of the songs is not guaranteed, the start songs were added
   afterwards, and two of the ten start songs have no audio features.
10. **One of the removed accounts is not a copy.** `3c2742f8ee5b44b2bdeda3778259a80b_Maike` shares one song with the account it
   was taken for, the last one of its session and the first one of the next. The other copies share 48 to 50 songs. The
   package keeps the 79 accounts of the report as main data and repeats everything with 80 accounts.
11. **Genre and start songs cannot be separated.** Every genre has only one pair of start songs.
12. **The rule for the start songs is broken in Roots, Jazz & Classical.** Song 1 should be the more popular one (Table 4), but the
    remaster has a popularity of 7 and the "Moonlight" sonata 70.
13. **A playlist has 48 to 50 recommended songs**, not always 48 (section 3.1).

The report names everynoise.com as the source of the 15 main genres and 5,680 subgenres. The
[slides](../docs/research-presentation-1.html) name another source and list everynoise.com as the alternative that was not
used.
