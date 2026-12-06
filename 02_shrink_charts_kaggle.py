"""
Shrink the huge Spotify Charts file (several GB) into two small files.
Run this inside a Kaggle notebook with the "Spotify Charts" dataset added as input.

Outputs:
  charts_small.csv   -> date, region, rank, track_id   (top200 only, 7 countries, Jan 2017 - Mar 2019)
  charts_lookup.csv  -> track_id, title, artist        (one row per unique song, used for name matching)

India is left out: its Top 200 chart only starts near the end of the window.
"""
import pandas as pd

CHARTS_PATH = "/kaggle/input/datasets/dhruvildave/spotify-charts/charts.csv"
countries = ["United Kingdom", "Australia", "United States",
             "Mexico", "Germany", "Brazil", "Japan"]

rows, songs = [], []
for chunk in pd.read_csv(CHARTS_PATH,
                         usecols=["title", "artist", "date", "rank", "region", "chart", "url"],
                         chunksize=500_000):
    chunk = chunk[(chunk["chart"] == "top200")
                  & (chunk["region"].isin(countries))
                  & (chunk["date"] >= "2017-01-01")
                  & (chunk["date"] <= "2019-03-31")].copy()
    chunk["track_id"] = chunk["url"].str.extract(r"track/(\w+)")
    rows.append(chunk[["date", "region", "rank", "track_id"]])
    songs.append(chunk[["track_id", "title", "artist"]].drop_duplicates())

pd.concat(rows, ignore_index=True).to_csv("charts_small.csv", index=False)
pd.concat(songs).drop_duplicates("track_id").to_csv("charts_lookup.csv", index=False)
print("done")
