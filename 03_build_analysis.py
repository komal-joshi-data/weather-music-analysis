"""
Build analysis.csv: one row per city per day, with weather and the music mood of that day.

Inputs (put them in the same folder as this script):
  weather.csv                          from 01_pull_weather.py
  charts_small.csv, charts_lookup.csv  from 02_shrink_charts_kaggle.py
  SpotifyAudioFeaturesNov2018.csv, SpotifyAudioFeaturesApril2019.csv   (Kaggle: Spotify Audio Features)

Why match by title + artist? The track IDs in the charts file did not line up with the audio
features file (only 20% of chart rows matched). Matching on cleaned title + first artist
raised it to about 44% overall, and about 65% for Apr 2018 - Mar 2019, which is the window used.
"""
import re
import unicodedata
import numpy as np
import pandas as pd

START, END = "2018-04-01", "2019-03-31"
MIN_TRACKS = 75            # drop days with fewer matched songs than this

def clean(s):
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode())

def norm_title(s):
    s = str(s).lower()
    s = re.sub(r"\(.*?\)|\[.*?\]", "", s)      # remove (feat. ...) and [remix] parts
    s = re.sub(r" - .*$", "", s)                # remove " - Remastered" style endings
    s = re.sub(r"feat\.?.*$|ft\.?.*$", "", s)
    return clean(s)

def norm_artist(s):
    return clean(str(s).lower().split(",")[0])  # first listed artist only

# 1. audio features: combine both files, one row per song
audio = (pd.concat([pd.read_csv("SpotifyAudioFeaturesApril2019.csv"),
                    pd.read_csv("SpotifyAudioFeaturesNov2018.csv")])
         .drop_duplicates("track_id"))
audio["key"] = audio["track_name"].map(norm_title) + "|" + audio["artist_name"].map(norm_artist)
audio = (audio.sort_values("popularity", ascending=False)
              .drop_duplicates("key")[["key", "valence", "energy", "tempo"]])

# 2. charts: attach audio features through the song-name key
lookup = pd.read_csv("charts_lookup.csv")
lookup["key"] = lookup["title"].map(norm_title) + "|" + lookup["artist"].map(norm_artist)
lookup = lookup.merge(audio, on="key", how="left")[["track_id", "valence", "energy", "tempo"]]
lookup = lookup.drop_duplicates("track_id")

charts = pd.read_csv("charts_small.csv")
charts = charts[(charts["date"] >= START) & (charts["date"] <= END)]
m = charts.merge(lookup, on="track_id", how="inner")
m = m[m["tempo"] > 0]                            # tempo = 0 is a bad measurement
m["w"] = 201 - m["rank"]                          # rank 1 counts most, rank 200 least

# 3. one row per country per day: rank-weighted average mood
def daily(g):
    return pd.Series({"avg_valence": np.average(g["valence"], weights=g["w"]),
                      "avg_energy":  np.average(g["energy"],  weights=g["w"]),
                      "avg_tempo":   np.average(g["tempo"],   weights=g["w"]),
                      "tracks_matched": len(g)})
d = (m.groupby(["region", "date"]).apply(daily).reset_index()
      .rename(columns={"region": "country"}))

# 4. join with weather, add flags and lags
w = pd.read_csv("weather.csv")
w = w[w["city"] != "Mumbai"]                      # India chart starts too late
a = w.merge(d, on=["country", "date"], how="inner")
a = a[a["tracks_matched"] >= MIN_TRACKS].copy()
a["is_rainy"] = (a["precip_mm"] >= 1).astype(int)
a["is_weekend"] = pd.to_datetime(a["date"]).dt.dayofweek.isin([5, 6]).astype(int)
a["month"] = pd.to_datetime(a["date"]).dt.month
a = a.sort_values(["city", "date"])
a["precip_lag1"] = a.groupby("city")["precip_mm"].shift(1)
a["temp_lag1"] = a.groupby("city")["temp_mean"].shift(1)

a.to_csv("analysis.csv", index=False)
print(a.shape)
