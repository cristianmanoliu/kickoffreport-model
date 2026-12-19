# Kickoff Report prediction model: method, backtest and full record

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25423846.svg)](https://doi.org/10.5281/zenodo.25423846)

This repository shows how the football predictions on [kickoffreport.com](https://kickoffreport.com/) are made, and how good they are.

- **Live record:** https://kickoffreport.com/prediction-results/
- **Data file (CSV):** https://kickoffreport.com/wp-content/uploads/2026/12/kickoffreport-predictions-2026-12-18.csv
- **How the model works:** https://kickoffreport.com/how-our-predictions-work/
- **Season forecasts:** for example https://kickoffreport.com/premier-league-2026-27-predicted-table/

I built the site and the model. The model is close to the bookmakers. It does not beat them. This repository says so with numbers.

## The record

Every prediction was public before kickoff. Every result is listed next to it. The misses stay in.

Snapshot of 18 December 2026: [`data/predictions-2026-12-18.csv`](data/predictions-2026-12-18.csv). Every number in this section comes from that file. The earlier 17 December snapshot stays in `data/` too.

The git commit proves what the file said from the commit date onward. It does not prove when the older predictions were made: all these matches were already played. The site still publishes new AI match previews (model v3). The site itself stays online.

| Measure | Value |
|---|---|
| Public predictions with a final result | 1,253 (13 June to 18 December 2026, 10 competitions) |
| Correct result (home win, draw or away win) | 52.6% |
| Always picking the home team, same matches | 44.3% |
| Ranked probability score (RPS), lower is better | 0.2074 |
| RPS of a forecast that gives each outcome one third | 0.2384 |

Calibration matters more than accuracy. When the model gave its favourite this chance, the favourite won this often:

| Favourite's chance | Stated (average) | Happened | Matches |
|---|---|---|---|
| under 40% | 37.8% | 37.4% | 195 |
| 40% to 50% | 44.7% | 46.8% | 442 |
| 50% to 60% | 54.5% | 55.9% | 306 |
| 60% to 70% | 64.3% | 61.9% | 168 |
| 70% to 80% | 74.3% | 75.0% | 88 |
| 80% and over | 84.5% | 70.4% | 54 |

The last row is too confident. A known data problem explains some early errors (see "Known problems"). I have not shown that it explains the whole gap.

By competition:

| Competition | Matches | Correct | RPS |
|---|---|---|---|
| FIFA World Cup | 92 | 65.2% | 0.1709 |
| Primeira Liga | 102 | 57.8% | 0.1866 |
| La Liga | 139 | 48.9% | 0.1908 |
| Serie A | 138 | 62.3% | 0.1936 |
| Bundesliga | 101 | 56.4% | 0.2059 |
| UEFA Champions League | 86 | 58.1% | 0.2068 |
| Eredivisie | 123 | 48.0% | 0.2152 |
| Premier League | 134 | 45.5% | 0.2171 |
| Ligue 1 | 112 | 55.4% | 0.2298 |
| Championship | 226 | 42.9% | 0.2299 |

## The model

1. Each team has an Elo rating.
2. The rating gap, plus a home bonus of 65 points, gives expected goals for both teams.
3. A Poisson model with the Dixon-Coles correction gives a chance for every scoreline.
4. The scoreline chances add up to home win, draw and away win.
5. Recent form is only a fallback. Head to head results are a 10% adjustment.

There is no neural network. Every step can be explained.

## The backtest

Five seasons of the five big European leagues. Season 2025/26 was held out: 1,751 matches that the model never saw.

| Forecast | RPS |
|---|---|
| Bookmakers (Bet365 closing odds, margin removed) | 0.1978 |
| This model | 0.2029 |
| League average rates | 0.2290 |
| The old form-only model | 0.2434 |

The full report is in [`docs/backtest-report-2026-06.md`](docs/backtest-report-2026-06.md).

The live RPS (0.2074) is worse than the backtest RPS (0.2029). The two cover different competitions and matches, so they are not a like for like comparison.

## Three things I measured and did not expect

**1. An old rating costs almost nothing. A missing rating is a disaster.**
The ratings feed (ClubElo) stopped working on 1 September 2026. I replayed the 1,751 held-out matches with older and older ratings.

| Age of the rating | RPS |
|---|---|
| 1 day | 0.2029 |
| 60 days | 0.2035 |
| 180 days | 0.2061 |
| 365 days | 0.2083 |
| No rating at all | 0.2505 |

My code threw ratings away after 30 days. That rule would have switched the model off without a warning.

**2. A simple Elo of my own replaced the feed at almost no cost.**
I start from the last ClubElo values. Then I update them from match results only. K is 25. There is no goal margin weighting: I tested it, and it was worse. After a full season alone, the RPS is 0.2033. With the live feed it is 0.2029.

**3. A season forecast with fixed ratings is too sure of itself.**
The season forecasts play each league 10,000 times. My first version kept the ratings fixed inside each simulated season. It gave Arsenal an 85% title chance after four rounds. I tested both versions on 25 past league seasons, after round 5, against the real final tables.

| Market | Brier score, fixed ratings | Brier score, moving ratings |
|---|---|---|
| Title | 0.0268 | 0.0260 |
| Top four | 0.0774 | 0.0753 |
| Bottom three | 0.0962 | 0.0936 |

With fixed ratings, clubs with a stated top four chance of 98% or more made it 92.9% of the time. With moving ratings, a stated 40.2% happened 40.5% of the time. The site now uses moving ratings.

## Known problems

- Predictions for AS Monaco between late August and 17 September 2026 used a wrong rating. The club received the rating of the country Monaco, about 800 points too low. One prediction gave Monaco a 1% chance at home. Monaco won. Three rows, tagged `monaco_rating_bug`.
- Two promoted clubs, Lincoln City and Académico de Viseu, had no rating until 18 September 2026. Their matches used a crude fallback. Eight rows, tagged `fallback_no_rating`.
- 86 rows from June and July 2026 have no predicted scoreline because the previews predate that field. The columns are blank and tagged `no_predicted_score`.
- The weakest competitions by RPS are the Championship, Ligue 1 and the Premier League. The samples are small.
- No market odds snapshot is stored with a prediction. The CSV has `published_utc` and `kickoff_utc`, but no odds or odds-timestamp column. Closing odds were used only in the held-out backtest, so the live record cannot yet compare the model with opening or closing prices over time.

All of these predictions stay in the record. No rows were removed.

## The data file

The CSV file has one row per prediction. The [results page](https://kickoffreport.com/prediction-results/) offers the same data for download.

| Column | Meaning |
|---|---|
| `date` | Match date (UTC) |
| `competition`, `home_team`, `away_team` | The match |
| `p_home`, `p_draw`, `p_away` | The chances the model gave |
| `predicted_home_goals`, `predicted_away_goals` | The predicted scoreline, if there was one |
| `home_goals`, `away_goals` | The score when play ended, without shootout penalties |
| `ended` | `regular`, `extra_time` or `penalties` |
| `result_90` | The 90 minute result: `H`, `D` or `A`. Extra time or penalties count as `D` |
| `pick` | The outcome the model rated most likely |
| `correct` | `1` if `pick` equals `result_90` |
| `preview_url` | The page where the prediction was published |

The 18 December snapshot adds nine fields: `prediction_id` (stable row id), `kickoff_utc`, `published_utc`, `season`, `competition_code`, `model_version`, `rps` (row RPS, 4 decimals), `notes` (known-issue tag) and `source_match_id` (football-data.org match id where available). The full data dictionary is on the [results page](https://kickoffreport.com/prediction-results/#data).

Only predictions that were generated before kickoff, and whose page was public, are in the file.

## Evaluate the numbers

[`evaluate.py`](evaluate.py) recomputes the record from the CSV using only the Python standard library:

```bash
python3 evaluate.py data/predictions-2026-12-18.csv
```

It prints the hit rate, RPS, the always-home and one-in-three baselines, the exact-score rate and the calibration table.

## Cite this dataset

Manoliu, C. (2026). *Kickoff Report football prediction record, snapshot 2026-12-18* (Versions 2026-12-18) [Dataset]. Zenodo. https://doi.org/10.5281/zenodo.25423846

All versions share the concept DOI https://doi.org/10.5281/zenodo.25423845. The live record is https://kickoffreport.com/prediction-results/ (dataset, CC BY 4.0).

## What this is not

This is not betting advice. The numbers are estimates from a statistical model.

## License

You may reuse the text of this repository, the data file and the data on the results page under CC BY 4.0, with a link to https://kickoffreport.com/prediction-results/ as the source. See [`LICENSE.md`](LICENSE.md).

Match scores come from football-data.org and keep their own terms: "Football data provided by the Football-Data.org API".
