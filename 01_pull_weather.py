"""
Pull daily historical weather for several cities from Open-Meteo (free, no API key).
Output: weather.csv  ->  city, country, date, temp_mean, precip_mm, wind_max

Setup:  pip install requests pandas
Run:    python 01_pull_weather.py
"""
import time
import requests
import pandas as pd

# city, country (must match the "region" names in your Spotify charts dataset), lat, lon
CITIES = [
    ("London",    "United Kingdom", 51.51,  -0.13),
    ("Mumbai",    "India",          19.08,  72.88),
    ("Sydney",    "Australia",     -33.87, 151.21),
    ("New York",  "United States",  40.71, -74.01),
    ("Mexico City","Mexico",        19.43, -99.13),
    ("Berlin",    "Germany",        52.52,  13.41),
    ("Sao Paulo", "Brazil",        -23.55, -46.63),
    ("Tokyo",     "Japan",          35.68, 139.69),
]

# Match this to the date range of your charts dataset
START_DATE = "2017-01-01"
END_DATE   = "2019-12-31"

URL = "https://archive-api.open-meteo.com/v1/archive"


def fetch_city(city, country, lat, lon):
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": START_DATE,
        "end_date": END_DATE,
        "daily": "temperature_2m_mean,precipitation_sum,wind_speed_10m_max",
        "timezone": "auto",
    }
    r = requests.get(URL, params=params, timeout=60)
    r.raise_for_status()
    d = r.json()["daily"]
    df = pd.DataFrame({
        "date": d["time"],
        "temp_mean": d["temperature_2m_mean"],
        "precip_mm": d["precipitation_sum"],
        "wind_max": d["wind_speed_10m_max"],
    })
    df.insert(0, "country", country)
    df.insert(0, "city", city)
    return df


def main():
    frames = []
    for city, country, lat, lon in CITIES:
        print(f"Fetching {city}...")
        frames.append(fetch_city(city, country, lat, lon))
        time.sleep(1)  # be polite to the free API

    weather = pd.concat(frames, ignore_index=True)
    weather["date"] = pd.to_datetime(weather["date"]).dt.strftime("%Y-%m-%d")
    weather.to_csv("weather.csv", index=False)
    print(f"Saved weather.csv with {len(weather):,} rows")
    print(weather.isna().sum())  # quick missing-value check


if __name__ == "__main__":
    main()
