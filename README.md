# Kickoff Report prediction model: method, backtest and full record

This repository shows how the football predictions on [kickoffreport.com](https://kickoffreport.com/) are made, and how good they are.

- **Live record:** https://kickoffreport.com/prediction-results/
- **How the model works:** https://kickoffreport.com/how-our-prediction-model-works/
- **Season forecasts:** for example https://kickoffreport.com/premier-league-2026-27-predicted-table/

I built the site and the model. The model is close to the bookmakers. It does not beat them. This repository says so with numbers.

## The record

Every prediction is public before kickoff. Every result is listed next to it. The misses stay in.

Snapshot of 18 September 2026 (the live page has the current numbers):

| Measure | Value |
|---|---|
| Public predictions with a final result | 387 (13 June to 16 September 2026) |
| Correct result (home win, draw or away win) | 53.7% |
| Always picking the home team, same matches | 43.2% |
| Ranked probability score (RPS), lower is better | 0.2022 |
| RPS of a forecast that gives each outcome one third | 0.2377 |

You can download the full record as a CSV file from the live page. Use the button "Download every prediction as CSV".

Calibration matters more than accuracy. When the model gave its favourite this chance, the favourite won this often:

| Stated | Happened | Matches |
|---|---|---|
| 37.7% | 39.7% | 63 |
| 44.9% | 43.2% | 125 |
| 54.6% | 60.0% | 95 |
| 64.4% | 68.8% | 48 |
| 74.6% | 77.4% | 31 |
| 83.7% | 65.2% | 23 |

The last row is too confident. Part of the reason is a data problem. See "Known problems".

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

The live RPS (0.2022) is close to the backtest RPS (0.2029). The backtest was not a lucky fit.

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

- Predictions for AS Monaco between late August and 17 September 2026 used a wrong rating. The club received the rating of the country Monaco, about 800 points too low. One prediction gave Monaco a 1% chance at home. Monaco won.
- Two promoted clubs, Lincoln City and Académico de Viseu, had no rating until 18 September 2026. Their matches used a crude fallback.
- The weakest competitions so far are the Championship, Ligue 1 and the Premier League. The samples are small.

All of these predictions stay in the record.

## The data file

The CSV file from the live page has one row per prediction:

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

Only predictions that were generated before kickoff, and whose page was public, are in the file.

## What this is not

This is not betting advice. The numbers are estimates from a statistical model.

## License

You may reuse the text of this repository, and the data on the results page, with a link to https://kickoffreport.com/prediction-results/ as the source. See [`LICENSE.md`](LICENSE.md).
