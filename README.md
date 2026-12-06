# Does the weather change what a city listens to?

I tested whether rain and temperature shift the mood of a city's Spotify Top 200 charts.
I used 7 cities, daily data, April 2018 to March 2019.

![Dashboard](images/dashboard.jpg)

## Findings

1. **Rain does not change song mood.** Comparing rainy and dry days inside each city, the
   gaps in valence (how happy songs sound, 0 to 1) are tiny and point in both directions.
   A simple comparison across all cities makes rain look significant (+0.0093, p = 0.002),
   but that is only because happier cities (Mexico City, Sao Paulo) also differ in rainfall.
   After controlling for city, month, weekends and temperature, the rain effect is +0.0007
   (p = 0.22).
2. **Weekends are slightly happier.** About +0.0056 valence after controls (p < 0.001), and
   the gap is positive in all 7 cities.
3. **Unusually hot or cold days show small shifts in song energy.** Comparing each city's
   hottest and coldest 10% of days within the same month: hot days about +0.0035 energy,
   cold days about -0.0043 (both p < 0.001). Cold days were also slightly less happy
   (-0.0036). These effects are small, roughly a quarter of a normal day-to-day swing.

## Limits (read these)

- **Only about 65% of chart rows had audio features** for the window used, and songs that
  stayed popular through late 2018 are over-represented. Early 2017 matched too poorly to use.
- **One year of data.** Season and weather overlap, so month controls are doing a lot of work.
- **About 20 tests were run** while exploring. A few small p-values can appear by chance, so
  treat the temperature result as promising, not proven.
- The dashboard cards and the hot/cold chart show simple averages, not the adjusted numbers above.

## Method

| Step | Tool | File |
|---|---|---|
| Daily weather for 8 cities from Open-Meteo | Python | `scripts/01_pull_weather.py` |
| Shrink the multi-GB Spotify Charts file | Python (Kaggle) | `scripts/02_shrink_charts_kaggle.py` |
| Match songs to audio features by title and artist, build the daily table | Python | `scripts/03_build_analysis.py` |
| Pivot table and rain vs dry chart | Excel | `excel/analysis.xlsx` |
| Plots and regression | R | `scripts/analysis.R` |
| Dashboard | Power BI | `dashboard/` |

Mumbai was dropped because India's Top 200 chart starts only near the end of the window.
Songs are weighted by chart rank (rank 1 counts 200x, rank 200 counts 1x).

## Data sources

- Weather: [Open-Meteo historical API](https://open-meteo.com/) (free, no key)
- Charts: Kaggle, "Spotify Charts" (dhruvildave)
- Audio features (valence, energy, tempo): Kaggle, "Spotify Audio Features" (tomigelo)

The raw files are large, so they are not in this repo. `data/analysis.csv` is the final table.

## Reproduce

1. Run `01_pull_weather.py` and save the result as `weather.csv`.
2. Run `02_shrink_charts_kaggle.py` in a Kaggle notebook and download both outputs.
3. Put those files, the two audio features CSVs and `weather.csv` in one folder, then run `03_build_analysis.py`.
4. Open `analysis.R` in RStudio and point it at `analysis.csv`.
