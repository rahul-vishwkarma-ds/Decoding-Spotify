"""
spotify_drift
=============
How the first two songs of a playlist shape what Spotify recommends next.

    config           YAML files <-> read-only config objects, project folders
    data             raw file -> cleaned playlists
    drift            DriftMetric: distance of every recommended song to the two start songs
    overlap          songs shared between seed genres, and between accounts
    evaluation       settings of the tests
    trends           question 1: does the drift change with the position in the playlist?
    personalization  question 2: do gender and age change the recommended songs?
    experiments      HypothesisPlan and Run: plans, run folders and what is recorded in them
    plotting         all figures
"""

__version__ = "0.1.0"
