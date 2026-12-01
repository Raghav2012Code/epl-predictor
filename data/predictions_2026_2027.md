# Premier League 2026/2027 Season Match Predictions

Generated on: 2026-12-01 21:00:20
Primary Prediction Engine: **Stacked**

## Model Performance Benchmark Summary

| Model         | Accuracy   |   Macro F1 |   Log Loss |   Goal MAE | Within 1 Goal Acc   |   Scoreline KL | Variety   |
|---------------|------------|------------|------------|------------|---------------------|----------------|-----------|
| Random Forest | 51.3%      |      0.477 |      1.031 |       0.89 | 61.4%               |         7.1321 | 26.6%     |
| XGBoost       | 51.3%      |      0.48  |      1.041 |       0.87 | 60.8%               |        10.1555 | 20.9%     |
| Stacked       | 49.4%      |      0.457 |      1.029 |       0.87 | 60.8%               |         8.4514 | 24.7%     |

Scoreline quality is measured on the held-out evaluation tail: KL divergence (natural log, 6x6 grid capped at 5 goals, lower is better) between empirical and predicted scoreline distributions, plus argmax-variety (share of argmax picks outside the four most frequent predicted scorelines, higher means more varied). Production (Stacked): KL 8.4514, variety 24.7% over 158 matches.

---

## Season Fixtures and Forecasts

### Gameweek 1

| Date       | Home              | Most likely   | Away              | Top 3                                       | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-------------------|---------------------------------------------|----------|----------|----------|---------------|----------|
| 2026-08-21 | Arsenal           | 2 - 0         | Coventry          | 2 - 0 (12.1%), 1 - 0 (10.1%), 2 - 1 (9.5%)  | 80.4%    | 12.7%    | 6.9%     | Home Win      | Played   |
| 2026-08-22 | Hull              | 0 - 2         | Manchester United | 0 - 2 (11.7%), 0 - 1 (11.3%), 1 - 1 (10.6%) | 10.2%    | 18.7%    | 71.1%    | Away Win      | Played   |
| 2026-08-22 | Ipswich           | 0 - 1         | Sunderland        | 1 - 1 (12.7%), 0 - 1 (9.7%), 1 - 2 (9.3%)   | 27.6%    | 26.9%    | 45.5%    | Away Win      | Played   |
| 2026-08-22 | Nottingham Forest | 1 - 1         | Leeds             | 1 - 1 (13.4%), 1 - 0 (9.4%), 0 - 1 (8.9%)   | 39.3%    | 28.4%    | 32.3%    | Draw          | Played   |
| 2026-08-22 | Everton           | 1 - 1         | Crystal Palace    | 1 - 1 (13.2%), 0 - 1 (8.9%), 1 - 0 (8.7%)   | 39.7%    | 26.7%    | 33.6%    | Draw          | Played   |
| 2026-08-22 | Brentford         | 1 - 0         | Tottenham         | 1 - 1 (12.5%), 1 - 0 (9.6%), 2 - 1 (9.4%)   | 49.6%    | 25.9%    | 24.5%    | Home Win      | Played   |
| 2026-08-23 | Manchester City   | 2 - 1         | Bournemouth       | 2 - 1 (10.0%), 1 - 1 (10.6%), 2 - 0 (9.6%)  | 67.1%    | 18.9%    | 14.0%    | Home Win      | Played   |
| 2026-08-23 | Brighton          | 1 - 0         | Aston Villa       | 1 - 1 (12.9%), 1 - 0 (9.4%), 2 - 1 (9.0%)   | 45.6%    | 25.7%    | 28.7%    | Home Win      | Played   |
| 2026-08-23 | Newcastle         | 0 - 1         | Liverpool         | 1 - 1 (13.2%), 0 - 1 (10.0%), 1 - 2 (8.9%)  | 25.8%    | 24.6%    | 49.6%    | Away Win      | Played   |
| 2026-08-24 | Fulham            | 1 - 1         | Chelsea           | 1 - 1 (13.6%), 0 - 1 (9.7%), 1 - 0 (9.4%)   | 30.9%    | 26.2%    | 42.9%    | Draw          | Played   |

### Gameweek 2

| Date       | Home              | Most likely   | Away              | Top 3                                       | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-------------------|---------------------------------------------|----------|----------|----------|---------------|----------|
| 2026-08-28 | Crystal Palace    | 0 - 1         | Manchester City   | 1 - 1 (11.9%), 0 - 1 (10.5%), 1 - 2 (9.8%)  | 16.5%    | 22.0%    | 61.5%    | Away Win      | Played   |
| 2026-08-29 | Liverpool         | 2 - 1         | Nottingham Forest | 1 - 1 (10.7%), 2 - 1 (9.8%), 2 - 0 (8.4%)   | 62.1%    | 21.1%    | 16.8%    | Home Win      | Played   |
| 2026-08-29 | Bournemouth       | 1 - 0         | Everton           | 1 - 1 (12.6%), 1 - 0 (10.0%), 2 - 1 (9.4%)  | 48.8%    | 25.7%    | 25.5%    | Home Win      | Played   |
| 2026-08-29 | Coventry          | 2 - 1         | Hull              | 1 - 1 (11.7%), 2 - 1 (9.1%), 1 - 2 (7.6%)   | 48.9%    | 25.1%    | 26.0%    | Home Win      | Played   |
| 2026-08-29 | Tottenham         | 1 - 0         | Newcastle         | 1 - 1 (12.7%), 1 - 0 (9.9%), 2 - 1 (9.3%)   | 44.6%    | 24.7%    | 30.7%    | Home Win      | Played   |
| 2026-08-30 | Sunderland        | 1 - 1         | Fulham            | 1 - 1 (13.3%), 1 - 0 (9.8%), 2 - 1 (8.7%)   | 40.1%    | 27.0%    | 32.9%    | Draw          | Played   |
| 2026-08-30 | Chelsea           | 2 - 1         | Brighton          | 1 - 1 (12.4%), 2 - 1 (9.0%), 1 - 0 (8.3%)   | 46.6%    | 24.8%    | 28.6%    | Home Win      | Played   |
| 2026-08-30 | Leeds             | 1 - 1         | Brentford         | 1 - 1 (13.1%), 1 - 0 (8.6%), 0 - 1 (8.5%)   | 35.7%    | 27.3%    | 37.0%    | Draw          | Played   |
| 2026-08-30 | Manchester United | 2 - 0         | Ipswich           | 2 - 0 (11.5%), 1 - 0 (10.5%), 1 - 1 (10.0%) | 72.4%    | 16.7%    | 10.9%    | Home Win      | Played   |
| 2026-08-31 | Aston Villa       | 1 - 2         | Arsenal           | 1 - 1 (11.8%), 1 - 2 (9.7%), 0 - 1 (9.4%)   | 15.8%    | 23.0%    | 61.2%    | Away Win      | Played   |

### Gameweek 3

| Date       | Home              | Most likely   | Away              | Top 3                                      | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-------------------|--------------------------------------------|----------|----------|----------|---------------|----------|
| 2026-09-04 | Ipswich           | 1 - 2         | Liverpool         | 1 - 2 (9.7%), 0 - 2 (9.3%), 1 - 1 (8.8%)   | 14.2%    | 19.2%    | 66.6%    | Away Win      | Played   |
| 2026-09-05 | Newcastle         | 2 - 1         | Bournemouth       | 1 - 1 (12.2%), 2 - 1 (9.4%), 1 - 0 (8.7%)  | 45.2%    | 26.3%    | 28.5%    | Home Win      | Played   |
| 2026-09-05 | Nottingham Forest | 1 - 1         | Tottenham         | 1 - 1 (13.0%), 1 - 0 (9.0%), 2 - 1 (8.7%)  | 40.3%    | 26.3%    | 33.4%    | Draw          | Played   |
| 2026-09-05 | Manchester City   | 2 - 0         | Coventry          | 2 - 0 (12.2%), 3 - 0 (10.3%), 1 - 0 (9.3%) | 81.7%    | 12.0%    | 6.3%     | Home Win      | Played   |
| 2026-09-05 | Brighton          | 2 - 1         | Leeds             | 1 - 1 (12.0%), 2 - 1 (9.7%), 1 - 0 (9.4%)  | 51.6%    | 24.8%    | 23.6%    | Home Win      | Played   |
| 2026-09-05 | Brentford         | 2 - 1         | Sunderland        | 1 - 1 (11.7%), 2 - 1 (9.8%), 1 - 0 (9.7%)  | 57.6%    | 24.1%    | 18.3%    | Home Win      | Played   |
| 2026-09-05 | Fulham            | 1 - 0         | Crystal Palace    | 1 - 1 (12.7%), 1 - 0 (9.9%), 2 - 1 (9.3%)  | 48.2%    | 25.7%    | 26.1%    | Home Win      | Played   |
| 2026-09-05 | Hull              | 1 - 2         | Aston Villa       | 1 - 1 (12.2%), 1 - 2 (9.1%), 0 - 1 (8.1%)  | 26.2%    | 26.3%    | 47.5%    | Away Win      | Played   |
| 2026-09-06 | Everton           | 0 - 1         | Manchester United | 1 - 1 (13.5%), 0 - 1 (10.6%), 0 - 0 (9.0%) | 26.5%    | 25.5%    | 48.0%    | Away Win      | Played   |
| 2026-09-06 | Arsenal           | 2 - 0         | Chelsea           | 1 - 1 (9.8%), 2 - 0 (10.6%), 2 - 1 (9.9%)  | 62.1%    | 21.4%    | 16.5%    | Home Win      | Played   |

### Gameweek 4

| Date       | Home              | Most likely   | Away              | Top 3                                       | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-------------------|---------------------------------------------|----------|----------|----------|---------------|----------|
| 2026-09-12 | Crystal Palace    | 2 - 1         | Ipswich           | 1 - 1 (11.6%), 2 - 1 (9.8%), 1 - 0 (9.5%)   | 62.8%    | 20.8%    | 16.4%    | Home Win      | Played   |
| 2026-09-12 | Liverpool         | 1 - 0         | Fulham            | 1 - 1 (11.7%), 1 - 0 (10.8%), 2 - 0 (10.2%) | 62.3%    | 21.1%    | 16.6%    | Home Win      | Played   |
| 2026-09-12 | Aston Villa       | 2 - 1         | Nottingham Forest | 1 - 1 (12.2%), 2 - 1 (9.5%), 1 - 0 (9.4%)   | 48.4%    | 23.8%    | 27.8%    | Home Win      | Played   |
| 2026-09-12 | Bournemouth       | 1 - 0         | Brentford         | 1 - 1 (12.7%), 1 - 0 (9.4%), 2 - 1 (9.2%)   | 46.4%    | 25.9%    | 27.7%    | Home Win      | Played   |
| 2026-09-12 | Chelsea           | 2 - 1         | Hull              | 1 - 1 (11.4%), 2 - 1 (9.9%), 1 - 0 (9.8%)   | 63.9%    | 20.5%    | 15.6%    | Home Win      | Played   |
| 2026-09-12 | Tottenham         | 1 - 0         | Everton           | 1 - 1 (12.7%), 1 - 0 (9.6%), 2 - 1 (9.3%)   | 45.6%    | 23.5%    | 30.9%    | Home Win      | Played   |
| 2026-09-12 | Sunderland        | 1 - 2         | Arsenal           | 1 - 1 (12.2%), 1 - 2 (9.5%), 0 - 1 (9.0%)   | 22.3%    | 22.4%    | 55.3%    | Away Win      | Played   |
| 2026-09-13 | Coventry          | 1 - 2         | Brighton          | 1 - 1 (10.7%), 1 - 2 (9.8%), 0 - 2 (8.4%)   | 16.0%    | 22.9%    | 61.1%    | Away Win      | Played   |
| 2026-09-13 | Manchester United | 1 - 1         | Manchester City   | 1 - 1 (12.2%), 2 - 1 (8.7%), 1 - 2 (8.1%)   | 35.5%    | 23.0%    | 41.5%    | Draw          | Played   |
| 2026-09-14 | Leeds             | 1 - 1         | Newcastle         | 1 - 1 (13.4%), 1 - 0 (9.4%), 0 - 1 (9.0%)   | 35.6%    | 24.6%    | 39.8%    | Draw          | Played   |

### Gameweek 5

| Date       | Home              | Most likely   | Away              | Top 3                                       | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-------------------|---------------------------------------------|----------|----------|----------|---------------|----------|
| 2026-09-18 | Brentford         | 1 - 1         | Chelsea           | 1 - 1 (13.1%), 1 - 0 (9.6%), 2 - 1 (8.9%)   | 40.9%    | 25.5%    | 33.6%    | Draw          | Played   |
| 2026-09-19 | Tottenham         | 1 - 1         | Aston Villa       | 1 - 1 (12.9%), 1 - 0 (9.2%), 2 - 1 (9.0%)   | 41.5%    | 24.2%    | 34.3%    | Draw          | Played   |
| 2026-09-19 | Everton           | 1 - 0         | Ipswich           | 1 - 1 (11.4%), 1 - 0 (10.4%), 2 - 0 (10.1%) | 66.5%    | 18.4%    | 15.1%    | Home Win      | Played   |
| 2026-09-19 | Leeds             | 2 - 1         | Crystal Palace    | 1 - 1 (12.1%), 2 - 1 (9.6%), 1 - 0 (9.2%)   | 53.6%    | 23.5%    | 22.9%    | Home Win      | Played   |
| 2026-09-19 | Brighton          | 1 - 2         | Arsenal           | 1 - 1 (12.4%), 1 - 2 (8.7%), 2 - 1 (8.0%)   | 26.8%    | 24.0%    | 49.2%    | Away Win      | Played   |
| 2026-09-19 | Newcastle         | 2 - 0         | Hull              | 1 - 1 (10.9%), 2 - 0 (10.1%), 2 - 1 (9.9%)  | 65.1%    | 19.7%    | 15.2%    | Home Win      | Played   |
| 2026-09-19 | Nottingham Forest | 1 - 0         | Coventry          | 1 - 1 (11.2%), 1 - 0 (10.7%), 2 - 0 (10.6%) | 70.4%    | 17.6%    | 12.0%    | Home Win      | Played   |
| 2026-09-20 | Bournemouth       | 1 - 1         | Liverpool         | 1 - 1 (12.8%), 2 - 1 (8.8%), 1 - 0 (8.8%)   | 40.3%    | 26.0%    | 33.7%    | Draw          | Played   |
| 2026-09-20 | Manchester City   | 2 - 0         | Sunderland        | 2 - 0 (11.9%), 1 - 0 (10.3%), 2 - 1 (9.7%)  | 75.6%    | 15.2%    | 9.2%     | Home Win      | Played   |
| 2026-09-20 | Fulham            | 0 - 1         | Manchester United | 1 - 1 (13.4%), 1 - 0 (9.2%), 0 - 1 (8.9%)   | 31.7%    | 24.6%    | 43.7%    | Away Win      | Played   |

### Gameweek 6

| Date       | Home              | Most likely   | Away              | Top 3                                      | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-------------------|--------------------------------------------|----------|----------|----------|---------------|----------|
| 2026-10-10 | Arsenal           | 2 - 0         | Leeds             | 1 - 1 (10.0%), 2 - 0 (10.0%), 2 - 1 (9.9%) | 71.7%    | 17.0%    | 11.3%    | Home Win      | Played   |
| 2026-10-10 | Sunderland        | 1 - 2         | Brighton          | 1 - 1 (12.4%), 1 - 2 (8.7%), 2 - 1 (8.1%)  | 29.4%    | 23.1%    | 47.5%    | Away Win      | Played   |
| 2026-10-10 | Chelsea           | 1 - 1         | Bournemouth       | 1 - 1 (13.2%), 1 - 0 (9.1%), 2 - 1 (8.5%)  | 35.0%    | 24.9%    | 40.1%    | Draw          | Played   |
| 2026-10-10 | Ipswich           | 0 - 1         | Fulham            | 1 - 1 (13.0%), 0 - 1 (9.6%), 1 - 2 (9.0%)  | 22.5%    | 22.3%    | 55.2%    | Away Win      | Played   |
| 2026-10-10 | Aston Villa       | 1 - 1         | Brentford         | 1 - 1 (12.0%), 2 - 1 (8.7%), 1 - 2 (8.0%)  | 41.8%    | 25.0%    | 33.2%    | Draw          | Played   |
| 2026-10-10 | Manchester United | 2 - 1         | Tottenham         | 1 - 1 (11.7%), 2 - 1 (9.7%), 1 - 0 (9.0%)  | 56.9%    | 21.8%    | 21.3%    | Home Win      | Played   |
| 2026-10-11 | Hull              | 1 - 1         | Everton           | 1 - 1 (13.1%), 0 - 1 (9.2%), 1 - 2 (8.6%)  | 31.8%    | 27.7%    | 40.5%    | Draw          | Played   |
| 2026-10-11 | Crystal Palace    | 1 - 1         | Nottingham Forest | 1 - 1 (13.3%), 0 - 1 (9.1%), 1 - 0 (8.5%)  | 31.9%    | 26.8%    | 41.3%    | Draw          | Played   |
| 2026-10-11 | Liverpool         | 1 - 1         | Manchester City   | 1 - 1 (12.5%), 2 - 1 (8.4%), 1 - 2 (8.3%)  | 32.5%    | 24.8%    | 42.7%    | Draw          | Played   |
| 2026-10-12 | Coventry          | 1 - 2         | Newcastle         | 1 - 1 (10.9%), 1 - 2 (9.9%), 0 - 2 (8.8%)  | 16.1%    | 22.3%    | 61.6%    | Away Win      | Played   |

### Gameweek 7

| Date       | Home              | Most likely   | Away              | Top 3                                      | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-------------------|--------------------------------------------|----------|----------|----------|---------------|----------|
| 2026-10-17 | Everton           | 1 - 1         | Chelsea           | 1 - 1 (12.8%), 1 - 0 (9.3%), 2 - 1 (9.0%)  | 41.7%    | 25.5%    | 32.8%    | Draw          | Played   |
| 2026-10-17 | Fulham            | 2 - 1         | Hull              | 1 - 1 (11.5%), 2 - 1 (9.9%), 1 - 0 (9.8%)  | 62.2%    | 19.5%    | 18.3%    | Home Win      | Played   |
| 2026-10-17 | Manchester City   | 2 - 0         | Ipswich           | 2 - 0 (11.2%), 3 - 0 (9.4%), 2 - 1 (9.3%)  | 79.5%    | 13.7%    | 6.8%     | Home Win      | Played   |
| 2026-10-17 | Brentford         | 1 - 1         | Liverpool         | 1 - 1 (12.9%), 1 - 0 (9.0%), 2 - 1 (8.9%)  | 39.7%    | 26.3%    | 34.0%    | Draw          | Played   |
| 2026-10-17 | Newcastle         | 1 - 1         | Aston Villa       | 1 - 1 (12.5%), 2 - 1 (9.0%), 1 - 0 (8.5%)  | 41.3%    | 26.4%    | 32.3%    | Draw          | Played   |
| 2026-10-18 | Bournemouth       | 2 - 1         | Sunderland        | 1 - 1 (11.7%), 2 - 1 (9.7%), 1 - 0 (9.1%)  | 58.5%    | 22.4%    | 19.1%    | Home Win      | Played   |
| 2026-10-18 | Leeds             | 1 - 1         | Manchester United | 1 - 1 (13.1%), 1 - 0 (8.8%), 2 - 1 (8.4%)  | 34.3%    | 24.6%    | 41.1%    | Draw          | Played   |
| 2026-10-18 | Brighton          | 1 - 0         | Crystal Palace    | 1 - 1 (11.6%), 1 - 0 (10.1%), 2 - 1 (9.9%) | 59.6%    | 21.2%    | 19.2%    | Home Win      | Played   |
| 2026-10-18 | Nottingham Forest | 0 - 1         | Arsenal           | 1 - 1 (12.5%), 0 - 1 (9.4%), 1 - 2 (9.3%)  | 22.4%    | 24.8%    | 52.8%    | Away Win      | Played   |
| 2026-10-19 | Tottenham         | 1 - 0         | Coventry          | 1 - 1 (11.5%), 1 - 0 (10.2%), 2 - 0 (9.9%) | 66.2%    | 19.0%    | 14.8%    | Home Win      | Played   |

### Gameweek 8

| Date       | Home              | Most likely   | Away              | Top 3                                       | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-------------------|---------------------------------------------|----------|----------|----------|---------------|----------|
| 2026-10-23 | Ipswich           | 1 - 2         | Nottingham Forest | 1 - 1 (12.3%), 1 - 2 (8.4%), 2 - 1 (8.3%)   | 31.2%    | 24.5%    | 44.3%    | Away Win      | Played   |
| 2026-10-24 | Aston Villa       | 1 - 2         | Manchester City   | 1 - 1 (11.8%), 1 - 2 (8.6%), 2 - 1 (8.2%)   | 29.9%    | 25.4%    | 44.7%    | Away Win      | Played   |
| 2026-10-24 | Liverpool         | 2 - 1         | Brighton          | 1 - 1 (10.9%), 2 - 1 (9.6%), 2 - 0 (7.7%)   | 53.5%    | 22.4%    | 24.1%    | Home Win      | Played   |
| 2026-10-24 | Arsenal           | 2 - 0         | Everton           | 1 - 1 (10.4%), 2 - 0 (10.1%), 2 - 1 (10.0%) | 69.3%    | 19.1%    | 11.6%    | Home Win      | Played   |
| 2026-10-24 | Coventry          | 1 - 2         | Fulham            | 1 - 1 (12.1%), 1 - 2 (9.2%), 0 - 1 (8.3%)   | 24.1%    | 26.2%    | 49.7%    | Away Win      | Played   |
| 2026-10-24 | Chelsea           | 1 - 0         | Tottenham         | 1 - 1 (11.8%), 1 - 0 (10.3%), 2 - 1 (9.8%)  | 59.2%    | 20.4%    | 20.4%    | Home Win      | Played   |
| 2026-10-25 | Crystal Palace    | 1 - 1         | Newcastle         | 1 - 1 (12.1%), 2 - 1 (8.9%), 1 - 2 (7.8%)   | 38.7%    | 28.1%    | 33.2%    | Draw          | Played   |
| 2026-10-25 | Manchester United | 2 - 1         | Bournemouth       | 1 - 1 (11.9%), 2 - 1 (9.6%), 1 - 0 (8.9%)   | 49.6%    | 23.1%    | 27.3%    | Home Win      | Played   |
| 2026-10-25 | Hull              | 1 - 2         | Brentford         | 1 - 1 (12.7%), 1 - 2 (9.0%), 0 - 1 (9.0%)   | 26.7%    | 26.2%    | 47.1%    | Away Win      | Played   |
| 2026-10-25 | Sunderland        | 0 - 1         | Leeds             | 1 - 1 (13.2%), 1 - 0 (8.7%), 0 - 1 (8.5%)   | 31.7%    | 23.4%    | 44.9%    | Away Win      | Played   |

### Gameweek 9

| Date       | Home            | Most likely   | Away              | Top 3                                      | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-----------------|---------------|-------------------|--------------------------------------------|----------|----------|----------|---------------|----------|
| 2026-10-31 | Chelsea         | 1 - 0         | Manchester United | 1 - 1 (12.6%), 1 - 0 (9.3%), 2 - 1 (9.2%)  | 47.4%    | 24.6%    | 28.0%    | Home Win      | Played   |
| 2026-10-31 | Manchester City | 2 - 1         | Brighton          | 1 - 1 (10.2%), 2 - 1 (9.9%), 2 - 0 (9.4%)  | 66.9%    | 18.4%    | 14.7%    | Home Win      | Played   |
| 2026-10-31 | Bournemouth     | 1 - 0         | Leeds             | 1 - 1 (12.0%), 1 - 0 (9.8%), 2 - 1 (9.7%)  | 55.6%    | 21.9%    | 22.5%    | Home Win      | Played   |
| 2026-10-31 | Coventry        | 1 - 1         | Sunderland        | 1 - 1 (12.5%), 1 - 2 (8.7%), 2 - 1 (8.0%)  | 32.7%    | 25.2%    | 42.1%    | Draw          | Played   |
| 2026-10-31 | Hull            | 1 - 0         | Ipswich           | 1 - 1 (12.9%), 1 - 0 (9.9%), 2 - 1 (9.2%)  | 49.0%    | 26.2%    | 24.8%    | Home Win      | Played   |
| 2026-10-31 | Brentford       | 1 - 0         | Nottingham Forest | 1 - 1 (12.4%), 1 - 0 (9.6%), 2 - 1 (9.5%)  | 50.0%    | 24.3%    | 25.7%    | Home Win      | Played   |
| 2026-10-31 | Tottenham       | 1 - 0         | Crystal Palace    | 1 - 1 (12.6%), 1 - 0 (10.1%), 2 - 1 (9.4%) | 52.3%    | 24.7%    | 23.0%    | Home Win      | Played   |
| 2026-11-01 | Aston Villa     | 2 - 1         | Fulham            | 1 - 1 (11.7%), 2 - 1 (9.8%), 1 - 0 (9.5%)  | 59.9%    | 22.3%    | 17.8%    | Home Win      | Played   |
| 2026-11-01 | Liverpool       | 1 - 1         | Arsenal           | 1 - 1 (11.9%), 2 - 1 (8.9%), 1 - 2 (7.8%)  | 40.9%    | 24.5%    | 34.6%    | Draw          | Played   |
| 2026-11-02 | Newcastle       | 2 - 1         | Everton           | 1 - 1 (12.4%), 2 - 1 (9.0%), 1 - 0 (8.2%)  | 44.2%    | 25.4%    | 30.4%    | Home Win      | Played   |

### Gameweek 10

| Date       | Home              | Most likely   | Away            | Top 3                                      | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-----------------|--------------------------------------------|----------|----------|----------|---------------|----------|
| 2026-11-07 | Arsenal           | 2 - 0         | Hull            | 2 - 0 (10.8%), 2 - 1 (9.7%), 1 - 1 (8.8%)  | 77.5%    | 14.4%    | 8.1%     | Home Win      | Played   |
| 2026-11-07 | Nottingham Forest | 1 - 2         | Manchester City | 1 - 1 (11.5%), 1 - 2 (9.7%), 0 - 1 (8.4%)  | 17.1%    | 21.7%    | 61.2%    | Away Win      | Played   |
| 2026-11-07 | Leeds             | 2 - 1         | Tottenham       | 1 - 1 (12.7%), 2 - 1 (8.9%), 1 - 0 (8.8%)  | 44.7%    | 25.6%    | 29.7%    | Home Win      | Played   |
| 2026-11-07 | Fulham            | 1 - 0         | Newcastle       | 1 - 1 (12.6%), 1 - 0 (9.7%), 2 - 1 (9.3%)  | 48.6%    | 24.6%    | 26.8%    | Home Win      | Played   |
| 2026-11-07 | Everton           | 2 - 1         | Coventry        | 1 - 1 (10.8%), 2 - 1 (10.0%), 2 - 0 (9.8%) | 65.9%    | 20.3%    | 13.8%    | Home Win      | Played   |
| 2026-11-07 | Crystal Palace    | 1 - 2         | Liverpool       | 1 - 1 (12.8%), 1 - 2 (8.8%), 0 - 1 (8.8%)  | 25.8%    | 24.8%    | 49.4%    | Away Win      | Played   |
| 2026-11-07 | Sunderland        | 1 - 1         | Chelsea         | 1 - 1 (12.1%), 2 - 1 (8.4%), 1 - 2 (8.4%)  | 34.6%    | 24.5%    | 40.9%    | Draw          | Played   |
| 2026-11-07 | Ipswich           | 1 - 2         | Bournemouth     | 1 - 1 (12.0%), 1 - 2 (9.1%), 0 - 1 (7.8%)  | 24.1%    | 22.2%    | 53.7%    | Away Win      | Played   |
| 2026-11-07 | Brighton          | 2 - 1         | Brentford       | 1 - 1 (11.9%), 2 - 1 (9.6%), 1 - 0 (9.0%)  | 54.5%    | 22.1%    | 23.4%    | Home Win      | Played   |
| 2026-11-07 | Manchester United | 2 - 1         | Aston Villa     | 1 - 1 (12.3%), 2 - 1 (9.1%), 1 - 0 (8.4%)  | 44.7%    | 24.2%    | 31.1%    | Home Win      | Played   |

### Gameweek 11

| Date       | Home            | Most likely   | Away              | Top 3                                       | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-----------------|---------------|-------------------|---------------------------------------------|----------|----------|----------|---------------|----------|
| 2026-11-21 | Chelsea         | 1 - 0         | Leeds             | 1 - 1 (12.6%), 1 - 0 (9.5%), 2 - 1 (9.3%)   | 46.9%    | 24.7%    | 28.4%    | Home Win      | Played   |
| 2026-11-21 | Manchester City | 2 - 1         | Fulham            | 1 - 1 (10.8%), 2 - 1 (9.9%), 2 - 0 (9.8%)   | 67.0%    | 19.0%    | 14.0%    | Home Win      | Played   |
| 2026-11-21 | Aston Villa     | 1 - 0         | Sunderland        | 1 - 1 (12.1%), 1 - 0 (10.8%), 2 - 0 (9.7%)  | 60.6%    | 22.6%    | 16.8%    | Home Win      | Played   |
| 2026-11-21 | Liverpool       | 1 - 0         | Manchester United | 1 - 1 (12.1%), 1 - 0 (10.2%), 2 - 1 (9.7%)  | 60.7%    | 20.0%    | 19.3%    | Home Win      | Played   |
| 2026-11-21 | Hull            | 1 - 2         | Brighton          | 1 - 1 (12.5%), 1 - 2 (9.3%), 0 - 1 (9.3%)   | 23.8%    | 24.3%    | 51.9%    | Away Win      | Played   |
| 2026-11-21 | Bournemouth     | 1 - 0         | Nottingham Forest | 1 - 1 (12.4%), 1 - 0 (11.1%), 2 - 0 (9.6%)  | 54.5%    | 22.4%    | 23.1%    | Home Win      | Played   |
| 2026-11-21 | Tottenham       | 1 - 0         | Ipswich           | 1 - 1 (12.4%), 1 - 0 (11.5%), 2 - 0 (10.0%) | 63.0%    | 21.1%    | 15.9%    | Home Win      | Played   |
| 2026-11-21 | Brentford       | 1 - 0         | Everton           | 1 - 1 (12.9%), 1 - 0 (9.6%), 2 - 1 (9.0%)   | 45.1%    | 25.4%    | 29.5%    | Home Win      | Played   |
| 2026-11-21 | Coventry        | 1 - 1         | Crystal Palace    | 1 - 1 (12.7%), 1 - 2 (8.6%), 0 - 1 (8.2%)   | 34.7%    | 26.5%    | 38.8%    | Draw          | Played   |
| 2026-11-21 | Newcastle       | 1 - 2         | Arsenal           | 1 - 1 (12.0%), 1 - 2 (9.2%), 0 - 1 (8.0%)   | 26.2%    | 23.6%    | 50.2%    | Away Win      | Played   |

### Gameweek 12

| Date       | Home              | Most likely   | Away            | Top 3                                      | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-----------------|--------------------------------------------|----------|----------|----------|---------------|----------|
| 2026-11-28 | Leeds             | 1 - 0         | Coventry        | 1 - 1 (11.6%), 1 - 0 (10.2%), 2 - 1 (9.9%) | 64.0%    | 21.4%    | 14.6%    | Home Win      | Played   |
| 2026-11-28 | Ipswich           | 1 - 2         | Aston Villa     | 1 - 1 (12.1%), 1 - 2 (9.4%), 0 - 1 (8.8%)  | 20.4%    | 21.8%    | 57.8%    | Away Win      | Played   |
| 2026-11-28 | Arsenal           | 2 - 1         | Manchester City | 1 - 1 (11.7%), 2 - 1 (9.8%), 1 - 0 (9.4%)  | 56.0%    | 22.0%    | 22.0%    | Home Win      | Played   |
| 2026-11-28 | Manchester United | 1 - 1         | Brentford       | 1 - 1 (12.1%), 2 - 1 (8.6%), 1 - 2 (8.1%)  | 38.5%    | 26.8%    | 34.7%    | Draw          | Played   |
| 2026-11-28 | Everton           | 0 - 1         | Liverpool       | 1 - 1 (13.1%), 0 - 1 (9.0%), 1 - 2 (8.6%)  | 26.1%    | 23.8%    | 50.1%    | Away Win      | Played   |
| 2026-11-28 | Fulham            | 1 - 1         | Bournemouth     | 1 - 1 (13.3%), 1 - 0 (9.0%), 0 - 1 (8.9%)  | 36.6%    | 27.0%    | 36.4%    | Draw          | Played   |
| 2026-11-28 | Nottingham Forest | 1 - 0         | Chelsea         | 1 - 1 (13.2%), 1 - 0 (9.4%), 2 - 1 (8.7%)  | 41.3%    | 28.1%    | 30.6%    | Home Win      | Played   |
| 2026-11-28 | Brighton          | 2 - 1         | Newcastle       | 1 - 1 (11.6%), 2 - 1 (9.8%), 1 - 0 (9.5%)  | 57.0%    | 21.9%    | 21.1%    | Home Win      | Played   |
| 2026-11-28 | Sunderland        | 1 - 1         | Tottenham       | 1 - 1 (12.8%), 2 - 1 (8.6%), 1 - 0 (8.4%)  | 38.8%    | 25.9%    | 35.3%    | Draw          | Played   |
| 2026-11-28 | Crystal Palace    | 2 - 1         | Hull            | 1 - 1 (11.8%), 2 - 1 (9.6%), 1 - 0 (8.7%)  | 55.0%    | 20.9%    | 24.1%    | Home Win      | Played   |

### Gameweek 13

| Date       | Home            | Most likely   | Away              | Top 3                                       | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-----------------|---------------|-------------------|---------------------------------------------|----------|----------|----------|---------------|----------|
| 2026-12-02 | Tottenham       | 1 - 0         | Fulham            | 1 - 1 (12.6%), 1 - 0 (9.3%), 2 - 1 (9.2%)   | 46.2%    | 26.2%    | 27.6%    | Home Win      | Upcoming |
| 2026-12-02 | Liverpool       | 2 - 0         | Sunderland        | 1 - 1 (10.6%), 2 - 0 (10.7%), 1 - 0 (10.3%) | 69.4%    | 18.8%    | 11.8%    | Home Win      | Upcoming |
| 2026-12-02 | Hull            | 1 - 1         | Nottingham Forest | 1 - 1 (12.8%), 2 - 1 (8.6%), 1 - 0 (8.4%)   | 36.0%    | 26.1%    | 37.9%    | Draw          | Upcoming |
| 2026-12-02 | Chelsea         | 2 - 1         | Crystal Palace    | 1 - 1 (12.0%), 2 - 1 (9.6%), 1 - 0 (9.0%)   | 55.8%    | 23.4%    | 20.8%    | Home Win      | Upcoming |
| 2026-12-02 | Aston Villa     | 1 - 0         | Everton           | 1 - 1 (12.2%), 1 - 0 (9.8%), 2 - 1 (9.6%)   | 54.7%    | 23.6%    | 21.7%    | Home Win      | Upcoming |
| 2026-12-02 | Brentford       | 1 - 1         | Arsenal           | 1 - 1 (12.1%), 2 - 1 (8.7%), 1 - 2 (8.1%)   | 34.2%    | 23.5%    | 42.3%    | Draw          | Upcoming |
| 2026-12-02 | Coventry        | 1 - 0         | Ipswich           | 1 - 1 (12.9%), 1 - 0 (9.4%), 2 - 1 (9.0%)   | 43.7%    | 25.0%    | 31.3%    | Home Win      | Upcoming |
| 2026-12-02 | Manchester City | 2 - 1         | Leeds             | 1 - 1 (10.6%), 2 - 1 (9.9%), 2 - 0 (9.4%)   | 65.0%    | 19.7%    | 15.3%    | Home Win      | Upcoming |
| 2026-12-02 | Newcastle       | 1 - 0         | Manchester United | 1 - 1 (12.8%), 1 - 0 (10.8%), 2 - 1 (9.4%)  | 51.9%    | 24.8%    | 23.3%    | Home Win      | Upcoming |
| 2026-12-02 | Bournemouth     | 2 - 1         | Brighton          | 1 - 1 (12.0%), 2 - 1 (9.5%), 1 - 0 (8.8%)   | 50.6%    | 24.9%    | 24.5%    | Home Win      | Upcoming |

### Gameweek 14

| Date       | Home              | Most likely   | Away            | Top 3                                       | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-----------------|---------------------------------------------|----------|----------|----------|---------------|----------|
| 2026-12-05 | Tottenham         | 1 - 2         | Arsenal         | 1 - 1 (12.2%), 1 - 2 (9.0%), 0 - 1 (8.0%)   | 26.1%    | 23.6%    | 50.3%    | Away Win      | Upcoming |
| 2026-12-05 | Manchester United | 2 - 1         | Coventry        | 1 - 1 (11.2%), 2 - 1 (9.9%), 2 - 0 (9.2%)   | 65.3%    | 21.1%    | 13.6%    | Home Win      | Upcoming |
| 2026-12-05 | Leeds             | 1 - 0         | Ipswich         | 1 - 1 (11.2%), 1 - 0 (10.5%), 2 - 0 (10.5%) | 67.5%    | 19.2%    | 13.3%    | Home Win      | Upcoming |
| 2026-12-05 | Newcastle         | 1 - 0         | Sunderland      | 1 - 1 (12.3%), 1 - 0 (10.6%), 2 - 1 (9.6%)  | 57.7%    | 22.9%    | 19.4%    | Home Win      | Upcoming |
| 2026-12-05 | Chelsea           | 1 - 1         | Liverpool       | 1 - 1 (12.6%), 2 - 1 (8.6%), 1 - 2 (8.1%)   | 34.1%    | 24.4%    | 41.5%    | Draw          | Upcoming |
| 2026-12-05 | Brentford         | 1 - 1         | Manchester City | 1 - 1 (12.2%), 2 - 1 (9.0%), 1 - 0 (8.0%)   | 37.4%    | 23.6%    | 39.0%    | Draw          | Upcoming |
| 2026-12-05 | Bournemouth       | 2 - 0         | Hull            | 1 - 1 (10.6%), 2 - 0 (10.3%), 2 - 1 (10.0%) | 68.4%    | 18.4%    | 13.2%    | Home Win      | Upcoming |
| 2026-12-05 | Aston Villa       | 1 - 0         | Crystal Palace  | 1 - 1 (11.4%), 1 - 0 (10.0%), 2 - 1 (9.9%)  | 63.2%    | 21.3%    | 15.5%    | Home Win      | Upcoming |
| 2026-12-05 | Nottingham Forest | 1 - 1         | Brighton        | 1 - 1 (13.0%), 1 - 0 (8.7%), 2 - 1 (8.5%)   | 36.9%    | 28.1%    | 35.0%    | Draw          | Upcoming |
| 2026-12-05 | Everton           | 1 - 0         | Fulham          | 1 - 1 (13.1%), 1 - 0 (9.8%), 2 - 1 (9.0%)   | 46.0%    | 26.3%    | 27.7%    | Home Win      | Upcoming |

### Gameweek 15

| Date       | Home            | Most likely   | Away              | Top 3                                     | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-----------------|---------------|-------------------|-------------------------------------------|----------|----------|----------|---------------|----------|
| 2026-12-12 | Sunderland      | 1 - 1         | Nottingham Forest | 1 - 1 (13.3%), 0 - 1 (9.0%), 1 - 0 (8.9%) | 33.5%    | 25.3%    | 41.2%    | Draw          | Upcoming |
| 2026-12-12 | Crystal Palace  | 1 - 2         | Manchester United | 1 - 1 (12.7%), 1 - 2 (8.8%), 0 - 1 (8.4%) | 31.5%    | 24.6%    | 43.9%    | Away Win      | Upcoming |
| 2026-12-12 | Hull            | 1 - 1         | Tottenham         | 1 - 1 (13.1%), 0 - 1 (9.2%), 1 - 2 (8.6%) | 32.3%    | 27.6%    | 40.1%    | Draw          | Upcoming |
| 2026-12-12 | Brighton        | 2 - 1         | Everton           | 1 - 1 (12.0%), 2 - 1 (9.7%), 1 - 0 (9.6%) | 58.3%    | 21.6%    | 20.1%    | Home Win      | Upcoming |
| 2026-12-12 | Ipswich         | 1 - 2         | Newcastle         | 1 - 1 (12.9%), 1 - 2 (8.4%), 0 - 1 (8.4%) | 31.6%    | 22.8%    | 45.6%    | Away Win      | Upcoming |
| 2026-12-12 | Coventry        | 1 - 2         | Aston Villa       | 1 - 1 (12.1%), 1 - 2 (9.5%), 0 - 1 (8.9%) | 18.6%    | 21.4%    | 60.0%    | Away Win      | Upcoming |
| 2026-12-12 | Arsenal         | 2 - 1         | Bournemouth       | 1 - 1 (11.0%), 2 - 1 (9.9%), 2 - 0 (9.2%) | 65.7%    | 19.2%    | 15.1%    | Home Win      | Upcoming |
| 2026-12-12 | Manchester City | 2 - 1         | Chelsea           | 1 - 1 (11.7%), 2 - 1 (9.7%), 1 - 0 (9.2%) | 62.7%    | 21.5%    | 15.8%    | Home Win      | Upcoming |
| 2026-12-12 | Liverpool       | 2 - 1         | Leeds             | 1 - 1 (11.8%), 2 - 1 (9.8%), 1 - 0 (9.5%) | 60.2%    | 21.3%    | 18.5%    | Home Win      | Upcoming |
| 2026-12-12 | Fulham          | 1 - 1         | Brentford         | 1 - 1 (13.3%), 1 - 0 (9.0%), 0 - 1 (8.9%) | 36.1%    | 25.0%    | 38.9%    | Draw          | Upcoming |

### Gameweek 16

| Date       | Home              | Most likely   | Away              | Top 3                                       | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-------------------|---------------------------------------------|----------|----------|----------|---------------|----------|
| 2026-12-19 | Leeds             | 1 - 0         | Fulham            | 1 - 1 (12.9%), 1 - 0 (9.8%), 2 - 1 (9.2%)   | 48.7%    | 26.0%    | 25.3%    | Home Win      | Upcoming |
| 2026-12-19 | Brighton          | 1 - 0         | Ipswich           | 1 - 1 (11.3%), 1 - 0 (10.0%), 2 - 0 (10.0%) | 69.1%    | 17.7%    | 13.2%    | Home Win      | Upcoming |
| 2026-12-19 | Nottingham Forest | 1 - 0         | Everton           | 1 - 1 (13.5%), 1 - 0 (10.2%), 0 - 0 (8.9%)  | 44.5%    | 26.6%    | 28.9%    | Home Win      | Upcoming |
| 2026-12-19 | Brentford         | 2 - 1         | Newcastle         | 1 - 1 (11.7%), 2 - 1 (9.7%), 1 - 0 (8.9%)   | 55.5%    | 21.9%    | 22.6%    | Home Win      | Upcoming |
| 2026-12-19 | Manchester City   | 2 - 1         | Hull              | 2 - 1 (9.9%), 1 - 1 (9.7%), 2 - 0 (9.7%)    | 72.6%    | 16.5%    | 10.9%    | Home Win      | Upcoming |
| 2026-12-19 | Sunderland        | 1 - 0         | Crystal Palace    | 1 - 1 (12.9%), 1 - 0 (9.7%), 2 - 1 (9.1%)   | 49.0%    | 24.7%    | 26.3%    | Home Win      | Upcoming |
| 2026-12-19 | Bournemouth       | 1 - 0         | Coventry          | 1 - 1 (11.2%), 1 - 0 (11.1%), 2 - 0 (10.9%) | 71.9%    | 17.2%    | 10.9%    | Home Win      | Upcoming |
| 2026-12-19 | Arsenal           | 1 - 0         | Manchester United | 1 - 1 (11.6%), 1 - 0 (11.2%), 2 - 0 (10.7%) | 68.0%    | 19.3%    | 12.7%    | Home Win      | Upcoming |
| 2026-12-19 | Liverpool         | 2 - 1         | Tottenham         | 1 - 1 (11.6%), 2 - 1 (9.8%), 1 - 0 (9.4%)   | 62.8%    | 21.2%    | 16.0%    | Home Win      | Upcoming |
| 2026-12-19 | Chelsea           | 1 - 1         | Aston Villa       | 1 - 1 (12.8%), 2 - 1 (8.6%), 1 - 0 (8.4%)   | 37.5%    | 24.3%    | 38.2%    | Draw          | Upcoming |

### Gameweek 17

| Date       | Home              | Most likely   | Away              | Top 3                                      | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-------------------|--------------------------------------------|----------|----------|----------|---------------|----------|
| 2026-12-26 | Aston Villa       | 2 - 1         | Leeds             | 1 - 1 (12.1%), 2 - 1 (9.4%), 1 - 0 (8.6%)  | 52.0%    | 22.6%    | 25.4%    | Home Win      | Upcoming |
| 2026-12-26 | Manchester United | 1 - 1         | Nottingham Forest | 1 - 1 (12.6%), 2 - 1 (8.7%), 1 - 0 (8.1%)  | 42.0%    | 26.1%    | 31.9%    | Draw          | Upcoming |
| 2026-12-26 | Crystal Palace    | 1 - 2         | Arsenal           | 1 - 1 (11.6%), 1 - 2 (9.7%), 0 - 1 (8.9%)  | 14.9%    | 18.7%    | 66.4%    | Away Win      | Upcoming |
| 2026-12-26 | Everton           | 1 - 0         | Sunderland        | 1 - 1 (12.9%), 1 - 0 (11.2%), 2 - 1 (9.4%) | 56.1%    | 23.4%    | 20.5%    | Home Win      | Upcoming |
| 2026-12-26 | Coventry          | 1 - 2         | Chelsea           | 1 - 1 (12.5%), 1 - 2 (9.0%), 0 - 1 (8.4%)  | 25.7%    | 25.6%    | 48.7%    | Away Win      | Upcoming |
| 2026-12-26 | Newcastle         | 0 - 1         | Manchester City   | 1 - 1 (13.2%), 0 - 1 (9.0%), 1 - 0 (8.5%)  | 29.2%    | 24.0%    | 46.8%    | Away Win      | Upcoming |
| 2026-12-26 | Fulham            | 1 - 1         | Brighton          | 1 - 1 (13.4%), 0 - 1 (9.3%), 1 - 0 (9.0%)  | 34.2%    | 27.5%    | 38.3%    | Draw          | Upcoming |
| 2026-12-26 | Tottenham         | 1 - 1         | Bournemouth       | 1 - 1 (12.8%), 1 - 2 (8.4%), 2 - 1 (8.3%)  | 36.9%    | 26.3%    | 36.8%    | Draw          | Upcoming |
| 2026-12-26 | Hull              | 1 - 2         | Liverpool         | 1 - 1 (12.4%), 1 - 2 (9.3%), 0 - 1 (9.2%)  | 21.3%    | 22.9%    | 55.8%    | Away Win      | Upcoming |
| 2026-12-26 | Ipswich           | 1 - 2         | Brentford         | 1 - 1 (12.3%), 1 - 2 (9.3%), 0 - 1 (8.9%)  | 21.4%    | 20.9%    | 57.7%    | Away Win      | Upcoming |

### Gameweek 18

| Date       | Home              | Most likely   | Away              | Top 3                                      | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-------------------|--------------------------------------------|----------|----------|----------|---------------|----------|
| 2026-12-30 | Fulham            | 0 - 1         | Arsenal           | 1 - 1 (12.9%), 0 - 1 (10.3%), 1 - 2 (9.3%) | 20.9%    | 22.8%    | 56.3%    | Away Win      | Upcoming |
| 2026-12-30 | Coventry          | 1 - 2         | Brentford         | 1 - 1 (12.1%), 1 - 2 (9.5%), 0 - 1 (8.9%)  | 18.4%    | 20.8%    | 60.8%    | Away Win      | Upcoming |
| 2026-12-30 | Aston Villa       | 1 - 1         | Liverpool         | 1 - 1 (12.7%), 2 - 1 (8.7%), 1 - 0 (8.3%)  | 38.8%    | 22.7%    | 38.5%    | Draw          | Upcoming |
| 2026-12-30 | Newcastle         | 1 - 0         | Nottingham Forest | 1 - 1 (13.0%), 1 - 0 (10.7%), 2 - 1 (9.2%) | 50.3%    | 24.2%    | 25.5%    | Home Win      | Upcoming |
| 2026-12-30 | Hull              | 0 - 1         | Leeds             | 1 - 1 (12.9%), 0 - 1 (8.9%), 1 - 2 (8.8%)  | 29.5%    | 25.6%    | 44.9%    | Away Win      | Upcoming |
| 2026-12-30 | Manchester United | 2 - 1         | Sunderland        | 1 - 1 (12.2%), 2 - 1 (9.5%), 1 - 0 (9.2%)  | 55.4%    | 24.2%    | 20.4%    | Home Win      | Upcoming |
| 2026-12-30 | Ipswich           | 0 - 1         | Chelsea           | 1 - 1 (13.1%), 0 - 1 (9.2%), 1 - 2 (8.7%)  | 29.9%    | 24.7%    | 45.4%    | Away Win      | Upcoming |
| 2026-12-30 | Tottenham         | 1 - 1         | Brighton          | 1 - 1 (13.2%), 1 - 0 (9.0%), 0 - 1 (8.4%)  | 37.1%    | 27.5%    | 35.4%    | Draw          | Upcoming |
| 2026-12-30 | Everton           | 0 - 1         | Manchester City   | 1 - 1 (12.8%), 0 - 1 (9.6%), 1 - 2 (9.1%)  | 22.8%    | 22.7%    | 54.5%    | Away Win      | Upcoming |
| 2026-12-30 | Crystal Palace    | 1 - 2         | Bournemouth       | 1 - 1 (12.1%), 1 - 2 (9.3%), 0 - 1 (8.3%)  | 24.1%    | 23.3%    | 52.6%    | Away Win      | Upcoming |

### Gameweek 19

| Date       | Home              | Most likely   | Away              | Top 3                                       | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-------------------|---------------------------------------------|----------|----------|----------|---------------|----------|
| 2027-01-02 | Bournemouth       | 1 - 0         | Aston Villa       | 1 - 1 (12.7%), 1 - 0 (10.1%), 2 - 1 (9.4%)  | 49.9%    | 23.5%    | 26.6%    | Home Win      | Upcoming |
| 2027-01-02 | Brentford         | 1 - 0         | Crystal Palace    | 1 - 1 (11.9%), 1 - 0 (10.9%), 2 - 0 (10.0%) | 63.3%    | 20.7%    | 16.0%    | Home Win      | Upcoming |
| 2027-01-02 | Leeds             | 1 - 0         | Everton           | 1 - 1 (13.0%), 1 - 0 (10.0%), 2 - 1 (9.1%)  | 47.3%    | 26.5%    | 26.2%    | Home Win      | Upcoming |
| 2027-01-02 | Arsenal           | 2 - 0         | Ipswich           | 2 - 0 (11.5%), 1 - 0 (10.0%), 2 - 1 (9.8%)  | 77.6%    | 14.7%    | 7.7%     | Home Win      | Upcoming |
| 2027-01-02 | Sunderland        | 2 - 1         | Hull              | 1 - 1 (12.0%), 2 - 1 (9.4%), 1 - 0 (8.6%)   | 49.8%    | 22.7%    | 27.5%    | Home Win      | Upcoming |
| 2027-01-02 | Liverpool         | 2 - 0         | Coventry          | 2 - 0 (11.0%), 1 - 1 (10.5%), 1 - 0 (10.4%) | 75.2%    | 15.9%    | 8.9%     | Home Win      | Upcoming |
| 2027-01-02 | Chelsea           | 2 - 1         | Newcastle         | 1 - 1 (12.2%), 2 - 1 (9.2%), 1 - 0 (8.2%)   | 46.9%    | 23.6%    | 29.5%    | Home Win      | Upcoming |
| 2027-01-02 | Nottingham Forest | 1 - 0         | Fulham            | 1 - 1 (13.4%), 1 - 0 (10.0%), 0 - 0 (8.7%)  | 42.5%    | 26.8%    | 30.7%    | Home Win      | Upcoming |
| 2027-01-02 | Brighton          | 1 - 0         | Manchester United | 1 - 1 (12.4%), 1 - 0 (9.6%), 2 - 1 (9.5%)   | 55.6%    | 22.5%    | 21.9%    | Home Win      | Upcoming |
| 2027-01-02 | Manchester City   | 2 - 1         | Tottenham         | 1 - 1 (10.7%), 2 - 1 (9.9%), 2 - 0 (8.8%)   | 65.6%    | 19.7%    | 14.7%    | Home Win      | Upcoming |

### Gameweek 20

| Date       | Home              | Most likely   | Away            | Top 3                                      | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-----------------|--------------------------------------------|----------|----------|----------|---------------|----------|
| 2027-01-06 | Arsenal           | 2 - 1         | Brentford       | 1 - 1 (11.1%), 2 - 1 (9.9%), 2 - 0 (9.6%)  | 66.3%    | 18.2%    | 15.5%    | Home Win      | Upcoming |
| 2027-01-06 | Leeds             | 1 - 2         | Manchester City | 1 - 1 (12.9%), 1 - 2 (8.5%), 0 - 1 (8.4%)  | 29.7%    | 23.7%    | 46.6%    | Away Win      | Upcoming |
| 2027-01-06 | Manchester United | 1 - 1         | Newcastle       | 1 - 1 (12.2%), 1 - 2 (8.6%), 2 - 1 (8.2%)  | 39.1%    | 26.7%    | 34.2%    | Draw          | Upcoming |
| 2027-01-06 | Brighton          | 2 - 1         | Bournemouth     | 1 - 1 (12.0%), 2 - 1 (9.1%), 1 - 0 (7.9%)  | 45.0%    | 24.7%    | 30.3%    | Home Win      | Upcoming |
| 2027-01-06 | Nottingham Forest | 1 - 0         | Hull            | 1 - 1 (12.3%), 1 - 0 (10.1%), 2 - 1 (9.6%) | 58.6%    | 22.1%    | 19.3%    | Home Win      | Upcoming |
| 2027-01-06 | Fulham            | 1 - 1         | Tottenham       | 1 - 1 (13.3%), 1 - 0 (9.4%), 0 - 1 (8.5%)  | 41.3%    | 26.7%    | 32.0%    | Draw          | Upcoming |
| 2027-01-06 | Everton           | 1 - 1         | Aston Villa     | 1 - 1 (13.7%), 1 - 0 (9.8%), 0 - 1 (9.7%)  | 36.1%    | 25.4%    | 38.5%    | Draw          | Upcoming |
| 2027-01-06 | Sunderland        | 1 - 2         | Liverpool       | 1 - 1 (12.0%), 1 - 2 (9.6%), 0 - 1 (9.1%)  | 19.0%    | 21.6%    | 59.4%    | Away Win      | Upcoming |
| 2027-01-06 | Crystal Palace    | 1 - 2         | Chelsea         | 1 - 1 (12.3%), 1 - 2 (9.2%), 0 - 1 (8.4%)  | 26.6%    | 24.7%    | 48.7%    | Away Win      | Upcoming |
| 2027-01-06 | Ipswich           | 1 - 0         | Coventry        | 1 - 1 (13.2%), 1 - 0 (10.7%), 2 - 1 (9.0%) | 51.2%    | 23.3%    | 25.5%    | Home Win      | Upcoming |

### Gameweek 21

| Date       | Home            | Most likely   | Away              | Top 3                                       | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-----------------|---------------|-------------------|---------------------------------------------|----------|----------|----------|---------------|----------|
| 2027-01-16 | Bournemouth     | 1 - 0         | Ipswich           | 1 - 1 (11.3%), 1 - 0 (11.4%), 2 - 0 (11.0%) | 71.4%    | 17.3%    | 11.3%    | Home Win      | Upcoming |
| 2027-01-16 | Manchester City | 2 - 1         | Nottingham Forest | 1 - 1 (11.0%), 2 - 1 (9.9%), 2 - 0 (9.4%)   | 64.1%    | 19.6%    | 16.3%    | Home Win      | Upcoming |
| 2027-01-16 | Chelsea         | 2 - 1         | Sunderland        | 1 - 1 (11.8%), 2 - 1 (9.7%), 1 - 0 (9.3%)   | 58.1%    | 22.4%    | 19.5%    | Home Win      | Upcoming |
| 2027-01-16 | Brentford       | 2 - 1         | Brighton          | 1 - 1 (12.5%), 2 - 1 (9.1%), 1 - 0 (8.7%)   | 44.3%    | 25.8%    | 29.9%    | Home Win      | Upcoming |
| 2027-01-16 | Aston Villa     | 1 - 0         | Manchester United | 1 - 1 (12.7%), 1 - 0 (10.3%), 2 - 1 (9.4%)  | 52.8%    | 23.0%    | 24.2%    | Home Win      | Upcoming |
| 2027-01-16 | Tottenham       | 2 - 1         | Leeds             | 1 - 1 (12.1%), 2 - 1 (8.9%), 1 - 2 (7.8%)   | 44.3%    | 26.1%    | 29.6%    | Home Win      | Upcoming |
| 2027-01-16 | Coventry        | 0 - 1         | Everton           | 1 - 1 (12.8%), 0 - 1 (9.1%), 1 - 2 (9.0%)   | 25.0%    | 24.8%    | 50.2%    | Away Win      | Upcoming |
| 2027-01-16 | Liverpool       | 1 - 0         | Crystal Palace    | 1 - 1 (11.4%), 1 - 0 (11.0%), 2 - 0 (10.7%) | 69.6%    | 19.0%    | 11.4%    | Home Win      | Upcoming |
| 2027-01-16 | Hull            | 1 - 2         | Arsenal           | 1 - 1 (11.8%), 1 - 2 (9.6%), 0 - 1 (8.9%)   | 17.6%    | 21.6%    | 60.8%    | Away Win      | Upcoming |
| 2027-01-16 | Newcastle       | 1 - 0         | Fulham            | 1 - 1 (12.6%), 1 - 0 (9.9%), 2 - 1 (9.4%)   | 50.4%    | 25.0%    | 24.6%    | Home Win      | Upcoming |

### Gameweek 22

| Date       | Home              | Most likely   | Away            | Top 3                                       | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-----------------|---------------------------------------------|----------|----------|----------|---------------|----------|
| 2027-01-23 | Ipswich           | 1 - 1         | Hull            | 1 - 1 (12.9%), 1 - 0 (8.9%), 2 - 1 (8.8%)   | 43.4%    | 22.5%    | 34.1%    | Draw          | Upcoming |
| 2027-01-23 | Everton           | 1 - 1         | Brentford       | 1 - 1 (13.0%), 1 - 0 (8.5%), 0 - 1 (8.4%)   | 38.2%    | 24.7%    | 37.1%    | Draw          | Upcoming |
| 2027-01-23 | Sunderland        | 1 - 0         | Coventry        | 1 - 1 (12.3%), 1 - 0 (10.4%), 2 - 1 (9.6%)  | 61.5%    | 20.4%    | 18.1%    | Home Win      | Upcoming |
| 2027-01-23 | Nottingham Forest | 1 - 1         | Bournemouth     | 1 - 1 (13.1%), 0 - 1 (9.1%), 1 - 2 (8.6%)   | 33.3%    | 27.1%    | 39.6%    | Draw          | Upcoming |
| 2027-01-23 | Arsenal           | 2 - 0         | Newcastle       | 1 - 1 (10.5%), 2 - 0 (10.0%), 2 - 1 (10.0%) | 70.5%    | 17.5%    | 12.0%    | Home Win      | Upcoming |
| 2027-01-23 | Leeds             | 1 - 0         | Chelsea         | 1 - 1 (12.9%), 1 - 0 (10.4%), 2 - 1 (9.3%)  | 52.4%    | 24.6%    | 23.0%    | Home Win      | Upcoming |
| 2027-01-23 | Fulham            | 1 - 1         | Aston Villa     | 1 - 1 (13.7%), 1 - 0 (9.8%), 0 - 1 (9.6%)   | 36.0%    | 25.8%    | 38.2%    | Draw          | Upcoming |
| 2027-01-23 | Manchester United | 1 - 2         | Liverpool       | 1 - 1 (12.6%), 1 - 2 (9.0%), 0 - 1 (8.6%)   | 27.6%    | 25.2%    | 47.2%    | Away Win      | Upcoming |
| 2027-01-23 | Brighton          | 1 - 1         | Manchester City | 1 - 1 (12.6%), 2 - 1 (8.4%), 1 - 2 (8.3%)   | 35.3%    | 23.4%    | 41.3%    | Draw          | Upcoming |
| 2027-01-23 | Crystal Palace    | 1 - 2         | Tottenham       | 1 - 1 (12.7%), 1 - 2 (8.7%), 0 - 1 (8.4%)   | 31.8%    | 24.1%    | 44.1%    | Away Win      | Upcoming |

### Gameweek 23

| Date       | Home            | Most likely   | Away              | Top 3                                       | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-----------------|---------------|-------------------|---------------------------------------------|----------|----------|----------|---------------|----------|
| 2027-01-30 | Tottenham       | 1 - 0         | Sunderland        | 1 - 1 (12.6%), 1 - 0 (11.0%), 2 - 1 (9.5%)  | 57.8%    | 22.9%    | 19.3%    | Home Win      | Upcoming |
| 2027-01-30 | Brentford       | 1 - 0         | Manchester United | 1 - 1 (12.5%), 1 - 0 (10.5%), 2 - 1 (9.6%)  | 56.2%    | 22.2%    | 21.6%    | Home Win      | Upcoming |
| 2027-01-30 | Newcastle       | 2 - 1         | Brighton          | 1 - 1 (12.6%), 2 - 1 (8.9%), 1 - 0 (8.6%)   | 43.6%    | 26.6%    | 29.8%    | Home Win      | Upcoming |
| 2027-01-30 | Hull            | 1 - 0         | Crystal Palace    | 1 - 1 (13.2%), 1 - 0 (10.1%), 2 - 1 (8.9%)  | 46.3%    | 27.0%    | 26.7%    | Home Win      | Upcoming |
| 2027-01-30 | Coventry        | 1 - 2         | Leeds             | 1 - 1 (12.3%), 1 - 2 (9.2%), 0 - 1 (8.5%)   | 22.0%    | 23.0%    | 55.0%    | Away Win      | Upcoming |
| 2027-01-30 | Bournemouth     | 1 - 0         | Fulham            | 1 - 1 (12.4%), 1 - 0 (10.9%), 2 - 1 (9.6%)  | 58.7%    | 22.0%    | 19.3%    | Home Win      | Upcoming |
| 2027-01-30 | Chelsea         | 2 - 1         | Nottingham Forest | 1 - 1 (12.7%), 2 - 1 (9.1%), 1 - 0 (9.0%)   | 45.4%    | 24.2%    | 30.4%    | Home Win      | Upcoming |
| 2027-01-30 | Liverpool       | 1 - 0         | Everton           | 1 - 1 (12.2%), 1 - 0 (11.0%), 2 - 0 (9.8%)  | 61.6%    | 21.6%    | 16.8%    | Home Win      | Upcoming |
| 2027-01-30 | Manchester City | 1 - 1         | Arsenal           | 1 - 1 (12.4%), 2 - 1 (8.9%), 1 - 0 (8.0%)   | 41.2%    | 23.8%    | 35.0%    | Draw          | Upcoming |
| 2027-01-30 | Aston Villa     | 1 - 0         | Ipswich           | 1 - 1 (11.5%), 1 - 0 (10.5%), 2 - 0 (10.1%) | 67.5%    | 18.6%    | 13.9%    | Home Win      | Upcoming |

### Gameweek 24

| Date       | Home              | Most likely   | Away            | Top 3                                     | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-----------------|-------------------------------------------|----------|----------|----------|---------------|----------|
| 2027-02-06 | Arsenal           | 2 - 1         | Liverpool       | 1 - 1 (11.4%), 2 - 1 (9.8%), 1 - 0 (9.2%) | 62.2%    | 19.5%    | 18.3%    | Home Win      | Upcoming |
| 2027-02-06 | Brighton          | 2 - 1         | Hull            | 1 - 1 (10.6%), 2 - 1 (9.9%), 2 - 0 (9.1%) | 66.8%    | 18.8%    | 14.4%    | Home Win      | Upcoming |
| 2027-02-06 | Sunderland        | 0 - 1         | Aston Villa     | 1 - 1 (12.9%), 0 - 1 (9.4%), 1 - 2 (9.0%) | 26.0%    | 24.0%    | 50.0%    | Away Win      | Upcoming |
| 2027-02-06 | Crystal Palace    | 2 - 1         | Coventry        | 1 - 1 (11.7%), 2 - 1 (9.6%), 1 - 0 (8.5%) | 58.6%    | 21.0%    | 20.4%    | Home Win      | Upcoming |
| 2027-02-06 | Ipswich           | 0 - 1         | Tottenham       | 1 - 1 (13.2%), 0 - 1 (9.6%), 1 - 2 (8.7%) | 27.3%    | 23.6%    | 49.1%    | Away Win      | Upcoming |
| 2027-02-06 | Everton           | 1 - 0         | Newcastle       | 1 - 1 (13.2%), 1 - 0 (9.4%), 2 - 1 (8.7%) | 43.3%    | 24.9%    | 31.8%    | Home Win      | Upcoming |
| 2027-02-06 | Fulham            | 0 - 1         | Manchester City | 1 - 1 (12.7%), 0 - 1 (9.5%), 1 - 2 (9.2%) | 23.5%    | 23.4%    | 53.1%    | Away Win      | Upcoming |
| 2027-02-06 | Leeds             | 2 - 1         | Bournemouth     | 1 - 1 (12.3%), 2 - 1 (8.7%), 1 - 2 (8.1%) | 42.8%    | 25.0%    | 32.2%    | Home Win      | Upcoming |
| 2027-02-06 | Manchester United | 1 - 1         | Chelsea         | 1 - 1 (12.4%), 1 - 2 (8.6%), 2 - 1 (8.2%) | 38.6%    | 29.4%    | 32.0%    | Draw          | Upcoming |
| 2027-02-06 | Nottingham Forest | 1 - 1         | Brentford       | 1 - 1 (13.1%), 0 - 1 (8.9%), 1 - 2 (8.4%) | 34.6%    | 25.7%    | 39.7%    | Draw          | Upcoming |

### Gameweek 25

| Date       | Home              | Most likely   | Away              | Top 3                                      | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-------------------|--------------------------------------------|----------|----------|----------|---------------|----------|
| 2027-02-10 | Everton           | 1 - 1         | Leeds             | 1 - 1 (13.0%), 1 - 0 (8.8%), 2 - 1 (8.5%)  | 40.9%    | 25.4%    | 33.7%    | Draw          | Upcoming |
| 2027-02-10 | Coventry          | 1 - 2         | Liverpool         | 1 - 1 (12.1%), 1 - 2 (9.6%), 0 - 1 (9.4%)  | 15.0%    | 19.4%    | 65.6%    | Away Win      | Upcoming |
| 2027-02-10 | Hull              | 1 - 0         | Sunderland        | 1 - 1 (13.3%), 1 - 0 (10.0%), 2 - 1 (8.7%) | 43.3%    | 26.4%    | 30.3%    | Home Win      | Upcoming |
| 2027-02-10 | Aston Villa       | 2 - 1         | Bournemouth       | 1 - 1 (12.3%), 2 - 1 (9.2%), 1 - 0 (8.4%)  | 45.9%    | 23.8%    | 30.3%    | Home Win      | Upcoming |
| 2027-02-10 | Crystal Palace    | 1 - 2         | Brentford         | 1 - 1 (12.3%), 1 - 2 (9.1%), 0 - 1 (8.3%)  | 24.5%    | 21.8%    | 53.7%    | Away Win      | Upcoming |
| 2027-02-10 | Newcastle         | 1 - 0         | Chelsea           | 1 - 1 (12.8%), 1 - 0 (10.5%), 2 - 1 (9.4%) | 53.6%    | 24.2%    | 22.2%    | Home Win      | Upcoming |
| 2027-02-10 | Fulham            | 1 - 0         | Nottingham Forest | 1 - 1 (13.4%), 1 - 0 (10.6%), 0 - 0 (8.9%) | 46.2%    | 25.1%    | 28.7%    | Home Win      | Upcoming |
| 2027-02-10 | Tottenham         | 1 - 2         | Manchester City   | 1 - 1 (12.7%), 1 - 2 (8.7%), 0 - 1 (8.4%)  | 29.2%    | 24.3%    | 46.5%    | Away Win      | Upcoming |
| 2027-02-10 | Manchester United | 1 - 1         | Brighton          | 1 - 1 (12.4%), 1 - 2 (8.9%), 0 - 1 (8.1%)  | 33.2%    | 28.9%    | 37.9%    | Draw          | Upcoming |
| 2027-02-10 | Ipswich           | 0 - 1         | Arsenal           | 1 - 1 (12.0%), 0 - 1 (10.0%), 1 - 2 (9.7%) | 13.5%    | 17.8%    | 68.7%    | Away Win      | Upcoming |

### Gameweek 26

| Date       | Home              | Most likely   | Away              | Top 3                                       | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-------------------|---------------------------------------------|----------|----------|----------|---------------|----------|
| 2027-02-20 | Manchester City   | 2 - 1         | Newcastle         | 1 - 1 (10.8%), 2 - 1 (9.9%), 2 - 0 (9.0%)   | 64.8%    | 19.1%    | 16.1%    | Home Win      | Upcoming |
| 2027-02-20 | Bournemouth       | 1 - 0         | Crystal Palace    | 1 - 1 (11.8%), 1 - 0 (10.9%), 2 - 0 (10.2%) | 66.8%    | 19.3%    | 13.9%    | Home Win      | Upcoming |
| 2027-02-20 | Brentford         | 1 - 0         | Coventry          | 1 - 1 (11.2%), 1 - 0 (10.8%), 2 - 0 (10.7%) | 69.7%    | 18.2%    | 12.1%    | Home Win      | Upcoming |
| 2027-02-20 | Chelsea           | 2 - 1         | Ipswich           | 1 - 1 (11.3%), 2 - 1 (9.8%), 1 - 0 (9.1%)   | 63.5%    | 19.9%    | 16.6%    | Home Win      | Upcoming |
| 2027-02-20 | Liverpool         | 2 - 0         | Hull              | 1 - 1 (10.6%), 2 - 0 (10.1%), 2 - 1 (10.0%) | 71.4%    | 17.2%    | 11.4%    | Home Win      | Upcoming |
| 2027-02-20 | Arsenal           | 1 - 0         | Fulham            | 1 - 1 (11.3%), 1 - 0 (10.8%), 2 - 0 (10.6%) | 67.7%    | 19.0%    | 13.3%    | Home Win      | Upcoming |
| 2027-02-20 | Nottingham Forest | 1 - 0         | Manchester United | 1 - 1 (13.4%), 1 - 0 (10.5%), 0 - 0 (8.9%)  | 45.3%    | 25.8%    | 28.9%    | Home Win      | Upcoming |
| 2027-02-20 | Brighton          | 2 - 1         | Tottenham         | 1 - 1 (11.4%), 2 - 1 (9.8%), 1 - 0 (8.6%)   | 57.8%    | 21.1%    | 21.1%    | Home Win      | Upcoming |
| 2027-02-20 | Sunderland        | 1 - 1         | Everton           | 1 - 1 (13.5%), 0 - 1 (9.4%), 1 - 0 (9.2%)   | 35.1%    | 25.4%    | 39.5%    | Draw          | Upcoming |
| 2027-02-20 | Leeds             | 1 - 1         | Aston Villa       | 1 - 1 (13.0%), 1 - 0 (9.2%), 2 - 1 (8.8%)   | 41.5%    | 25.2%    | 33.3%    | Draw          | Upcoming |

### Gameweek 27

| Date       | Home              | Most likely   | Away              | Top 3                                      | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-------------------|--------------------------------------------|----------|----------|----------|---------------|----------|
| 2027-02-27 | Crystal Palace    | 2 - 1         | Sunderland        | 1 - 1 (12.0%), 2 - 1 (9.0%), 1 - 2 (7.8%)  | 44.1%    | 25.1%    | 30.8%    | Home Win      | Upcoming |
| 2027-02-27 | Manchester United | 1 - 2         | Arsenal           | 1 - 1 (12.2%), 1 - 2 (9.5%), 0 - 1 (9.0%)  | 21.2%    | 24.6%    | 54.2%    | Away Win      | Upcoming |
| 2027-02-27 | Ipswich           | 0 - 1         | Brighton          | 1 - 1 (12.4%), 0 - 1 (9.5%), 1 - 2 (9.4%)  | 20.3%    | 23.1%    | 56.6%    | Away Win      | Upcoming |
| 2027-02-27 | Coventry          | 1 - 2         | Bournemouth       | 1 - 1 (11.9%), 1 - 2 (9.6%), 0 - 1 (8.7%)  | 19.0%    | 22.2%    | 58.8%    | Away Win      | Upcoming |
| 2027-02-27 | Everton           | 1 - 0         | Nottingham Forest | 1 - 1 (13.4%), 1 - 0 (10.7%), 2 - 1 (8.9%) | 47.6%    | 24.3%    | 28.1%    | Home Win      | Upcoming |
| 2027-02-27 | Fulham            | 1 - 1         | Leeds             | 1 - 1 (13.0%), 1 - 0 (8.6%), 2 - 1 (8.5%)  | 41.3%    | 26.4%    | 32.3%    | Draw          | Upcoming |
| 2027-02-27 | Aston Villa       | 1 - 0         | Chelsea           | 1 - 1 (12.6%), 1 - 0 (10.2%), 2 - 1 (9.5%) | 54.5%    | 23.5%    | 22.0%    | Home Win      | Upcoming |
| 2027-02-27 | Tottenham         | 1 - 1         | Liverpool         | 1 - 1 (12.7%), 1 - 2 (8.4%), 2 - 1 (8.2%)  | 33.5%    | 25.0%    | 41.5%    | Draw          | Upcoming |
| 2027-02-27 | Newcastle         | 2 - 1         | Brentford         | 1 - 1 (12.3%), 2 - 1 (9.0%), 1 - 0 (8.2%)  | 43.2%    | 24.9%    | 31.9%    | Home Win      | Upcoming |
| 2027-02-27 | Hull              | 1 - 2         | Manchester City   | 1 - 1 (12.2%), 1 - 2 (9.4%), 0 - 1 (8.9%)  | 19.7%    | 21.2%    | 59.1%    | Away Win      | Upcoming |

### Gameweek 28

| Date       | Home              | Most likely   | Away              | Top 3                                       | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-------------------|---------------------------------------------|----------|----------|----------|---------------|----------|
| 2027-03-03 | Nottingham Forest | 1 - 1         | Newcastle         | 1 - 1 (13.2%), 1 - 0 (9.1%), 0 - 1 (8.5%)   | 40.1%    | 25.9%    | 34.0%    | Draw          | Upcoming |
| 2027-03-03 | Bournemouth       | 2 - 1         | Tottenham         | 1 - 1 (12.1%), 2 - 1 (9.6%), 1 - 0 (9.5%)   | 56.5%    | 23.0%    | 20.5%    | Home Win      | Upcoming |
| 2027-03-03 | Manchester City   | 2 - 1         | Everton           | 1 - 1 (11.1%), 2 - 1 (9.9%), 2 - 0 (9.0%)   | 64.3%    | 20.0%    | 15.7%    | Home Win      | Upcoming |
| 2027-03-03 | Arsenal           | 2 - 0         | Crystal Palace    | 2 - 0 (11.1%), 1 - 0 (10.3%), 1 - 1 (10.3%) | 74.2%    | 16.7%    | 9.1%     | Home Win      | Upcoming |
| 2027-03-03 | Leeds             | 1 - 0         | Hull              | 1 - 1 (12.0%), 1 - 0 (10.4%), 2 - 1 (9.8%)  | 61.8%    | 20.8%    | 17.4%    | Home Win      | Upcoming |
| 2027-03-03 | Sunderland        | 1 - 1         | Manchester United | 1 - 1 (13.3%), 0 - 1 (8.9%), 1 - 0 (8.7%)   | 35.0%    | 24.7%    | 40.3%    | Draw          | Upcoming |
| 2027-03-03 | Liverpool         | 1 - 0         | Aston Villa       | 1 - 1 (12.4%), 1 - 0 (10.4%), 2 - 1 (9.6%)  | 57.2%    | 21.7%    | 21.1%    | Home Win      | Upcoming |
| 2027-03-03 | Brighton          | 2 - 1         | Fulham            | 1 - 1 (12.1%), 2 - 1 (9.6%), 1 - 0 (9.6%)   | 56.4%    | 21.4%    | 22.2%    | Home Win      | Upcoming |
| 2027-03-03 | Brentford         | 1 - 0         | Ipswich           | 1 - 1 (11.4%), 1 - 0 (11.2%), 2 - 0 (10.8%) | 68.9%    | 18.2%    | 12.9%    | Home Win      | Upcoming |
| 2027-03-03 | Chelsea           | 2 - 1         | Coventry          | 1 - 1 (11.2%), 2 - 1 (9.9%), 1 - 0 (9.5%)   | 66.9%    | 19.3%    | 13.8%    | Home Win      | Upcoming |

### Gameweek 29

| Date       | Home              | Most likely   | Away              | Top 3                                       | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-------------------|---------------------------------------------|----------|----------|----------|---------------|----------|
| 2027-03-13 | Leeds             | 2 - 1         | Brighton          | 1 - 1 (12.5%), 2 - 1 (8.8%), 1 - 0 (8.2%)   | 42.0%    | 26.9%    | 31.1%    | Home Win      | Upcoming |
| 2027-03-13 | Tottenham         | 1 - 0         | Nottingham Forest | 1 - 1 (12.9%), 1 - 0 (9.6%), 2 - 1 (9.1%)   | 44.9%    | 25.8%    | 29.3%    | Home Win      | Upcoming |
| 2027-03-13 | Crystal Palace    | 1 - 2         | Fulham            | 1 - 1 (12.5%), 1 - 2 (8.8%), 0 - 1 (8.2%)   | 30.4%    | 24.2%    | 45.4%    | Away Win      | Upcoming |
| 2027-03-13 | Liverpool         | 2 - 0         | Ipswich           | 2 - 0 (11.2%), 1 - 0 (10.4%), 1 - 1 (10.2%) | 75.3%    | 15.7%    | 9.0%     | Home Win      | Upcoming |
| 2027-03-13 | Coventry          | 1 - 2         | Manchester City   | 1 - 1 (11.0%), 1 - 2 (9.8%), 0 - 2 (8.6%)   | 12.3%    | 17.3%    | 70.4%    | Away Win      | Upcoming |
| 2027-03-13 | Bournemouth       | 1 - 0         | Newcastle         | 1 - 1 (12.0%), 1 - 0 (9.8%), 2 - 1 (9.7%)   | 57.5%    | 21.9%    | 20.6%    | Home Win      | Upcoming |
| 2027-03-13 | Chelsea           | 1 - 2         | Arsenal           | 1 - 1 (12.6%), 1 - 2 (9.0%), 0 - 1 (8.7%)   | 22.5%    | 22.0%    | 55.5%    | Away Win      | Upcoming |
| 2027-03-13 | Aston Villa       | 2 - 1         | Hull              | 1 - 1 (11.0%), 2 - 1 (9.9%), 2 - 0 (9.4%)   | 65.8%    | 18.8%    | 15.4%    | Home Win      | Upcoming |
| 2027-03-13 | Manchester United | 2 - 1         | Everton           | 1 - 1 (12.7%), 2 - 1 (8.7%), 1 - 0 (8.3%)   | 43.2%    | 26.9%    | 29.9%    | Home Win      | Upcoming |
| 2027-03-13 | Sunderland        | 1 - 2         | Brentford         | 1 - 1 (12.3%), 1 - 2 (8.9%), 0 - 1 (7.8%)   | 28.7%    | 23.8%    | 47.5%    | Away Win      | Upcoming |

### Gameweek 30

| Date       | Home              | Most likely   | Away              | Top 3                                       | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-------------------|---------------------------------------------|----------|----------|----------|---------------|----------|
| 2027-03-20 | Brentford         | 2 - 1         | Bournemouth       | 1 - 1 (12.0%), 2 - 1 (9.2%), 1 - 0 (8.0%)   | 45.5%    | 23.8%    | 30.7%    | Home Win      | Upcoming |
| 2027-03-20 | Brighton          | 2 - 0         | Coventry          | 2 - 0 (10.2%), 1 - 1 (10.5%), 2 - 1 (10.0%) | 72.2%    | 16.7%    | 11.1%    | Home Win      | Upcoming |
| 2027-03-20 | Manchester City   | 2 - 1         | Manchester United | 1 - 1 (11.8%), 2 - 1 (9.7%), 1 - 0 (9.3%)   | 61.0%    | 21.0%    | 18.0%    | Home Win      | Upcoming |
| 2027-03-20 | Ipswich           | 1 - 1         | Crystal Palace    | 1 - 1 (13.3%), 1 - 0 (9.6%), 2 - 1 (8.6%)   | 38.9%    | 25.6%    | 35.5%    | Draw          | Upcoming |
| 2027-03-20 | Arsenal           | 2 - 0         | Sunderland        | 2 - 0 (11.1%), 1 - 0 (10.4%), 1 - 1 (10.3%) | 73.8%    | 16.8%    | 9.4%     | Home Win      | Upcoming |
| 2027-03-20 | Fulham            | 0 - 1         | Liverpool         | 1 - 1 (13.3%), 0 - 1 (9.3%), 1 - 2 (8.5%)   | 30.2%    | 24.9%    | 44.9%    | Away Win      | Upcoming |
| 2027-03-20 | Hull              | 1 - 1         | Chelsea           | 1 - 1 (13.1%), 1 - 0 (8.5%), 0 - 1 (8.4%)   | 36.7%    | 26.9%    | 36.4%    | Draw          | Upcoming |
| 2027-03-20 | Nottingham Forest | 1 - 1         | Aston Villa       | 1 - 1 (13.6%), 1 - 0 (9.8%), 0 - 1 (9.3%)   | 36.8%    | 25.4%    | 37.8%    | Draw          | Upcoming |
| 2027-03-20 | Everton           | 1 - 0         | Tottenham         | 1 - 1 (13.1%), 1 - 0 (9.0%), 2 - 1 (8.6%)   | 43.5%    | 26.7%    | 29.8%    | Home Win      | Upcoming |
| 2027-03-20 | Newcastle         | 1 - 1         | Leeds             | 1 - 1 (12.7%), 2 - 1 (8.7%), 1 - 0 (8.4%)   | 41.7%    | 26.4%    | 31.9%    | Draw          | Upcoming |

### Gameweek 31

| Date       | Home              | Most likely   | Away              | Top 3                                      | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-------------------|--------------------------------------------|----------|----------|----------|---------------|----------|
| 2027-04-10 | Sunderland        | 1 - 0         | Ipswich           | 1 - 1 (12.5%), 1 - 0 (10.1%), 2 - 1 (9.5%) | 58.7%    | 20.6%    | 20.7%    | Home Win      | Upcoming |
| 2027-04-10 | Leeds             | 1 - 0         | Nottingham Forest | 1 - 1 (12.9%), 1 - 0 (10.2%), 2 - 1 (9.3%) | 47.8%    | 25.3%    | 26.9%    | Home Win      | Upcoming |
| 2027-04-10 | Manchester United | 2 - 1         | Hull              | 1 - 1 (11.7%), 2 - 1 (9.7%), 1 - 0 (8.7%)  | 58.9%    | 22.2%    | 18.9%    | Home Win      | Upcoming |
| 2027-04-10 | Chelsea           | 2 - 1         | Fulham            | 1 - 1 (12.6%), 2 - 1 (9.0%), 1 - 0 (8.6%)  | 44.1%    | 24.7%    | 31.2%    | Home Win      | Upcoming |
| 2027-04-10 | Liverpool         | 1 - 0         | Newcastle         | 1 - 1 (12.0%), 1 - 0 (10.0%), 2 - 1 (9.7%) | 60.9%    | 21.1%    | 18.0%    | Home Win      | Upcoming |
| 2027-04-10 | Coventry          | 1 - 2         | Arsenal           | 1 - 1 (11.6%), 1 - 2 (9.8%), 0 - 1 (9.3%)  | 12.1%    | 17.5%    | 70.4%    | Away Win      | Upcoming |
| 2027-04-10 | Bournemouth       | 1 - 1         | Manchester City   | 1 - 1 (12.7%), 2 - 1 (8.9%), 1 - 0 (8.6%)  | 39.0%    | 23.8%    | 37.2%    | Draw          | Upcoming |
| 2027-04-10 | Crystal Palace    | 1 - 1         | Everton           | 1 - 1 (12.4%), 1 - 2 (8.7%), 2 - 1 (8.0%)  | 33.1%    | 25.2%    | 41.7%    | Draw          | Upcoming |
| 2027-04-10 | Tottenham         | 1 - 1         | Brentford         | 1 - 1 (12.7%), 2 - 1 (8.6%), 1 - 0 (8.1%)  | 38.7%    | 24.9%    | 36.4%    | Draw          | Upcoming |
| 2027-04-10 | Aston Villa       | 2 - 1         | Brighton          | 1 - 1 (12.8%), 2 - 1 (8.8%), 1 - 0 (8.7%)  | 43.3%    | 26.1%    | 30.6%    | Home Win      | Upcoming |

### Gameweek 32

| Date       | Home              | Most likely   | Away              | Top 3                                      | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-------------------|--------------------------------------------|----------|----------|----------|---------------|----------|
| 2027-04-17 | Brighton          | 1 - 0         | Chelsea           | 1 - 1 (12.5%), 1 - 0 (10.1%), 2 - 1 (9.5%) | 55.9%    | 22.6%    | 21.5%    | Home Win      | Upcoming |
| 2027-04-17 | Fulham            | 1 - 0         | Sunderland        | 1 - 1 (12.6%), 1 - 0 (11.4%), 2 - 0 (9.7%) | 59.5%    | 22.3%    | 18.2%    | Home Win      | Upcoming |
| 2027-04-17 | Brentford         | 2 - 1         | Leeds             | 1 - 1 (12.0%), 2 - 1 (9.4%), 1 - 0 (8.5%)  | 52.8%    | 22.6%    | 24.6%    | Home Win      | Upcoming |
| 2027-04-17 | Nottingham Forest | 0 - 1         | Liverpool         | 1 - 1 (13.4%), 0 - 1 (9.7%), 1 - 2 (8.6%)  | 28.3%    | 24.6%    | 47.1%    | Away Win      | Upcoming |
| 2027-04-17 | Hull              | 1 - 0         | Coventry          | 1 - 1 (12.8%), 1 - 0 (10.9%), 2 - 1 (9.4%) | 56.1%    | 23.9%    | 20.0%    | Home Win      | Upcoming |
| 2027-04-17 | Arsenal           | 1 - 0         | Aston Villa       | 1 - 1 (11.7%), 1 - 0 (10.1%), 2 - 1 (9.8%) | 62.8%    | 20.6%    | 16.6%    | Home Win      | Upcoming |
| 2027-04-17 | Ipswich           | 0 - 1         | Manchester United | 1 - 1 (13.0%), 0 - 1 (9.0%), 1 - 2 (8.7%)  | 29.8%    | 24.0%    | 46.2%    | Away Win      | Upcoming |
| 2027-04-17 | Manchester City   | 2 - 1         | Crystal Palace    | 1 - 1 (10.8%), 2 - 1 (9.9%), 2 - 0 (9.4%)  | 69.3%    | 19.2%    | 11.5%    | Home Win      | Upcoming |
| 2027-04-17 | Newcastle         | 1 - 0         | Tottenham         | 1 - 1 (12.6%), 1 - 0 (9.5%), 2 - 1 (9.3%)  | 50.4%    | 25.3%    | 24.3%    | Home Win      | Upcoming |
| 2027-04-17 | Everton           | 1 - 1         | Bournemouth       | 1 - 1 (13.1%), 1 - 0 (8.5%), 0 - 1 (8.4%)  | 37.4%    | 26.1%    | 36.5%    | Draw          | Upcoming |

### Gameweek 33

| Date       | Home              | Most likely   | Away            | Top 3                                       | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-----------------|---------------------------------------------|----------|----------|----------|---------------|----------|
| 2027-04-24 | Chelsea           | 1 - 2         | Manchester City | 1 - 1 (12.5%), 1 - 2 (9.1%), 0 - 1 (8.8%)   | 23.1%    | 22.8%    | 54.1%    | Away Win      | Upcoming |
| 2027-04-24 | Bournemouth       | 1 - 1         | Arsenal         | 1 - 1 (12.8%), 1 - 2 (8.3%), 2 - 1 (8.3%)   | 33.9%    | 24.7%    | 41.4%    | Draw          | Upcoming |
| 2027-04-24 | Tottenham         | 1 - 0         | Hull            | 1 - 1 (12.0%), 1 - 0 (10.2%), 2 - 1 (9.7%)  | 60.6%    | 21.7%    | 17.7%    | Home Win      | Upcoming |
| 2027-04-24 | Manchester United | 2 - 1         | Crystal Palace  | 1 - 1 (12.4%), 2 - 1 (9.3%), 1 - 0 (9.0%)   | 54.7%    | 25.0%    | 20.3%    | Home Win      | Upcoming |
| 2027-04-24 | Everton           | 1 - 1         | Brighton        | 1 - 1 (13.3%), 1 - 0 (9.0%), 0 - 1 (8.8%)   | 38.2%    | 27.1%    | 34.7%    | Draw          | Upcoming |
| 2027-04-24 | Nottingham Forest | 1 - 0         | Sunderland      | 1 - 1 (12.8%), 1 - 0 (11.4%), 2 - 0 (9.4%)  | 56.5%    | 23.7%    | 19.8%    | Home Win      | Upcoming |
| 2027-04-24 | Newcastle         | 1 - 0         | Ipswich         | 1 - 1 (11.7%), 1 - 0 (11.5%), 2 - 0 (10.8%) | 67.1%    | 19.5%    | 13.4%    | Home Win      | Upcoming |
| 2027-04-24 | Aston Villa       | 1 - 0         | Coventry        | 1 - 1 (11.3%), 1 - 0 (10.3%), 2 - 0 (10.2%) | 69.4%    | 18.3%    | 12.3%    | Home Win      | Upcoming |
| 2027-04-24 | Brentford         | 1 - 0         | Fulham          | 1 - 1 (12.4%), 1 - 0 (10.6%), 2 - 1 (9.6%)  | 54.1%    | 22.4%    | 23.5%    | Home Win      | Upcoming |
| 2027-04-24 | Leeds             | 1 - 1         | Liverpool       | 1 - 1 (12.9%), 1 - 2 (8.5%), 0 - 1 (8.3%)   | 33.3%    | 24.8%    | 41.9%    | Draw          | Upcoming |

### Gameweek 34

| Date       | Home            | Most likely   | Away              | Top 3                                      | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-----------------|---------------|-------------------|--------------------------------------------|----------|----------|----------|---------------|----------|
| 2027-05-01 | Sunderland      | 0 - 1         | Newcastle         | 1 - 1 (13.1%), 0 - 1 (9.2%), 1 - 2 (8.6%)  | 30.4%    | 24.0%    | 45.6%    | Away Win      | Upcoming |
| 2027-05-01 | Brighton        | 2 - 1         | Nottingham Forest | 1 - 1 (11.9%), 2 - 1 (9.7%), 1 - 0 (9.5%)  | 57.3%    | 21.9%    | 20.8%    | Home Win      | Upcoming |
| 2027-05-01 | Coventry        | 1 - 2         | Manchester United | 1 - 1 (12.5%), 1 - 2 (9.1%), 0 - 1 (8.6%)  | 25.7%    | 24.1%    | 50.2%    | Away Win      | Upcoming |
| 2027-05-01 | Hull            | 1 - 2         | Bournemouth       | 1 - 1 (12.4%), 1 - 2 (9.0%), 0 - 1 (8.2%)  | 29.7%    | 24.7%    | 45.6%    | Away Win      | Upcoming |
| 2027-05-01 | Manchester City | 2 - 1         | Brentford         | 1 - 1 (11.0%), 2 - 1 (9.9%), 2 - 0 (8.9%)  | 63.0%    | 19.2%    | 17.8%    | Home Win      | Upcoming |
| 2027-05-01 | Fulham          | 1 - 0         | Everton           | 1 - 1 (13.5%), 1 - 0 (10.2%), 0 - 0 (9.0%) | 45.0%    | 26.3%    | 28.7%    | Home Win      | Upcoming |
| 2027-05-01 | Liverpool       | 1 - 0         | Chelsea           | 1 - 1 (12.1%), 1 - 0 (10.8%), 2 - 0 (9.8%) | 63.8%    | 21.0%    | 15.2%    | Home Win      | Upcoming |
| 2027-05-01 | Arsenal         | 2 - 1         | Tottenham         | 1 - 1 (10.8%), 2 - 1 (9.9%), 2 - 0 (9.8%)  | 67.6%    | 19.2%    | 13.2%    | Home Win      | Upcoming |
| 2027-05-01 | Crystal Palace  | 1 - 2         | Aston Villa       | 1 - 1 (12.2%), 1 - 2 (9.2%), 0 - 1 (8.5%)  | 25.2%    | 23.3%    | 51.5%    | Away Win      | Upcoming |
| 2027-05-01 | Ipswich         | 0 - 1         | Leeds             | 1 - 1 (13.0%), 0 - 1 (9.2%), 1 - 2 (8.8%)  | 27.8%    | 23.6%    | 48.6%    | Away Win      | Upcoming |

### Gameweek 35

| Date       | Home              | Most likely   | Away              | Top 3                                       | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-------------------|---------------------------------------------|----------|----------|----------|---------------|----------|
| 2027-05-08 | Manchester City   | 2 - 1         | Liverpool         | 1 - 1 (11.3%), 2 - 1 (9.8%), 1 - 0 (8.8%)   | 56.8%    | 19.7%    | 23.5%    | Home Win      | Upcoming |
| 2027-05-08 | Leeds             | 1 - 2         | Arsenal           | 1 - 1 (12.6%), 1 - 2 (8.9%), 0 - 1 (8.4%)   | 28.3%    | 24.8%    | 46.9%    | Away Win      | Upcoming |
| 2027-05-08 | Fulham            | 1 - 0         | Ipswich           | 1 - 1 (12.3%), 1 - 0 (11.0%), 2 - 0 (9.6%)  | 63.3%    | 20.3%    | 16.4%    | Home Win      | Upcoming |
| 2027-05-08 | Nottingham Forest | 1 - 0         | Crystal Palace    | 1 - 1 (12.7%), 1 - 0 (10.9%), 2 - 1 (9.5%)  | 56.8%    | 24.2%    | 19.0%    | Home Win      | Upcoming |
| 2027-05-08 | Brentford         | 1 - 0         | Aston Villa       | 1 - 1 (12.6%), 1 - 0 (9.6%), 2 - 1 (9.3%)   | 48.2%    | 23.3%    | 28.5%    | Home Win      | Upcoming |
| 2027-05-08 | Newcastle         | 1 - 0         | Coventry          | 1 - 1 (11.8%), 1 - 0 (10.8%), 2 - 0 (10.1%) | 66.5%    | 20.5%    | 13.0%    | Home Win      | Upcoming |
| 2027-05-08 | Brighton          | 1 - 0         | Sunderland        | 1 - 1 (11.4%), 1 - 0 (10.1%), 2 - 1 (9.9%)  | 65.5%    | 19.9%    | 14.6%    | Home Win      | Upcoming |
| 2027-05-08 | Tottenham         | 1 - 0         | Chelsea           | 1 - 1 (12.9%), 1 - 0 (9.7%), 2 - 1 (9.1%)   | 47.1%    | 25.4%    | 27.5%    | Home Win      | Upcoming |
| 2027-05-08 | Everton           | 1 - 0         | Hull              | 1 - 1 (12.1%), 1 - 0 (10.3%), 2 - 1 (9.7%)  | 62.0%    | 20.1%    | 17.9%    | Home Win      | Upcoming |
| 2027-05-08 | Bournemouth       | 1 - 0         | Manchester United | 1 - 1 (12.4%), 1 - 0 (10.9%), 2 - 1 (9.6%)  | 60.9%    | 20.6%    | 18.5%    | Home Win      | Upcoming |

### Gameweek 36

| Date       | Home              | Most likely   | Away              | Top 3                                       | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-------------------|---------------------------------------------|----------|----------|----------|---------------|----------|
| 2027-05-15 | Hull              | 1 - 1         | Fulham            | 1 - 1 (13.3%), 0 - 1 (9.0%), 1 - 0 (8.8%)   | 33.0%    | 27.4%    | 39.6%    | Draw          | Upcoming |
| 2027-05-15 | Manchester United | 1 - 1         | Leeds             | 1 - 1 (12.4%), 1 - 2 (8.5%), 2 - 1 (8.3%)   | 38.9%    | 26.6%    | 34.5%    | Draw          | Upcoming |
| 2027-05-15 | Crystal Palace    | 1 - 2         | Brighton          | 1 - 1 (12.3%), 1 - 2 (9.3%), 0 - 1 (8.8%)   | 22.2%    | 24.0%    | 53.8%    | Away Win      | Upcoming |
| 2027-05-15 | Aston Villa       | 2 - 1         | Newcastle         | 1 - 1 (12.2%), 2 - 1 (9.5%), 1 - 0 (9.2%)   | 54.3%    | 21.7%    | 24.0%    | Home Win      | Upcoming |
| 2027-05-15 | Chelsea           | 2 - 1         | Everton           | 1 - 1 (12.7%), 2 - 1 (9.1%), 1 - 0 (9.0%)   | 46.7%    | 25.4%    | 27.9%    | Home Win      | Upcoming |
| 2027-05-15 | Coventry          | 0 - 1         | Tottenham         | 1 - 1 (12.8%), 0 - 1 (9.5%), 1 - 2 (9.1%)   | 23.6%    | 24.0%    | 52.4%    | Away Win      | Upcoming |
| 2027-05-15 | Sunderland        | 1 - 2         | Bournemouth       | 1 - 1 (12.2%), 1 - 2 (9.0%), 0 - 1 (8.0%)   | 27.8%    | 25.6%    | 46.6%    | Away Win      | Upcoming |
| 2027-05-15 | Liverpool         | 2 - 1         | Brentford         | 1 - 1 (12.1%), 2 - 1 (9.6%), 1 - 0 (9.4%)   | 58.9%    | 21.2%    | 19.9%    | Home Win      | Upcoming |
| 2027-05-15 | Ipswich           | 1 - 2         | Manchester City   | 1 - 1 (11.5%), 1 - 2 (9.7%), 0 - 1 (8.6%)   | 14.6%    | 18.1%    | 67.3%    | Away Win      | Upcoming |
| 2027-05-15 | Arsenal           | 2 - 0         | Nottingham Forest | 1 - 1 (10.9%), 2 - 0 (10.5%), 1 - 0 (10.2%) | 69.0%    | 18.4%    | 12.6%    | Home Win      | Upcoming |

### Gameweek 37

| Date       | Home              | Most likely   | Away              | Top 3                                       | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-------------------|---------------------------------------------|----------|----------|----------|---------------|----------|
| 2027-05-23 | Brentford         | 2 - 1         | Hull              | 1 - 1 (11.2%), 2 - 1 (9.9%), 1 - 0 (9.8%)   | 66.2%    | 18.6%    | 15.2%    | Home Win      | Upcoming |
| 2027-05-23 | Newcastle         | 1 - 0         | Crystal Palace    | 1 - 1 (12.2%), 1 - 0 (11.3%), 2 - 0 (10.1%) | 61.8%    | 22.1%    | 16.1%    | Home Win      | Upcoming |
| 2027-05-23 | Tottenham         | 1 - 0         | Manchester United | 1 - 1 (13.0%), 1 - 0 (10.0%), 2 - 1 (9.1%)  | 47.7%    | 25.4%    | 26.9%    | Home Win      | Upcoming |
| 2027-05-23 | Leeds             | 1 - 0         | Sunderland        | 1 - 1 (12.5%), 1 - 0 (11.1%), 2 - 0 (9.6%)  | 58.4%    | 22.3%    | 19.3%    | Home Win      | Upcoming |
| 2027-05-23 | Brighton          | 1 - 1         | Liverpool         | 1 - 1 (12.3%), 2 - 1 (9.0%), 1 - 0 (8.2%)   | 42.5%    | 23.7%    | 33.8%    | Draw          | Upcoming |
| 2027-05-23 | Nottingham Forest | 1 - 0         | Ipswich           | 1 - 1 (12.4%), 1 - 0 (11.6%), 2 - 0 (10.1%) | 63.1%    | 21.3%    | 15.6%    | Home Win      | Upcoming |
| 2027-05-23 | Bournemouth       | 1 - 0         | Chelsea           | 1 - 1 (12.3%), 1 - 0 (10.4%), 2 - 1 (9.6%)  | 59.1%    | 21.8%    | 19.1%    | Home Win      | Upcoming |
| 2027-05-23 | Fulham            | 1 - 0         | Coventry          | 1 - 1 (12.1%), 1 - 0 (11.1%), 2 - 0 (10.0%) | 66.6%    | 20.0%    | 13.4%    | Home Win      | Upcoming |
| 2027-05-23 | Everton           | 0 - 1         | Arsenal           | 1 - 1 (12.9%), 0 - 1 (10.0%), 1 - 2 (9.2%)  | 22.4%    | 23.8%    | 53.8%    | Away Win      | Upcoming |
| 2027-05-23 | Manchester City   | 2 - 1         | Aston Villa       | 1 - 1 (11.5%), 2 - 1 (9.7%), 1 - 0 (8.4%)   | 56.5%    | 21.6%    | 21.9%    | Home Win      | Upcoming |

### Gameweek 38

| Date       | Home              | Most likely   | Away              | Top 3                                     | Home %   | Draw %   | Away %   | Fav Outcome   | Status   |
|------------|-------------------|---------------|-------------------|-------------------------------------------|----------|----------|----------|---------------|----------|
| 2027-05-30 | Ipswich           | 0 - 1         | Everton           | 1 - 1 (13.1%), 0 - 1 (9.3%), 1 - 2 (8.7%) | 29.3%    | 24.8%    | 45.9%    | Away Win      | Upcoming |
| 2027-05-30 | Arsenal           | 1 - 0         | Brighton          | 1 - 1 (11.9%), 1 - 0 (9.9%), 2 - 1 (9.7%) | 59.6%    | 22.9%    | 17.5%    | Home Win      | Upcoming |
| 2027-05-30 | Liverpool         | 2 - 1         | Bournemouth       | 1 - 1 (11.7%), 2 - 1 (9.6%), 1 - 0 (8.6%) | 57.5%    | 22.0%    | 20.5%    | Home Win      | Upcoming |
| 2027-05-30 | Coventry          | 1 - 2         | Nottingham Forest | 1 - 1 (12.8%), 1 - 2 (8.7%), 0 - 1 (8.6%) | 24.9%    | 23.3%    | 51.8%    | Away Win      | Upcoming |
| 2027-05-30 | Aston Villa       | 2 - 1         | Tottenham         | 1 - 1 (12.0%), 2 - 1 (9.6%), 1 - 0 (9.0%) | 54.5%    | 22.6%    | 22.9%    | Home Win      | Upcoming |
| 2027-05-30 | Hull              | 0 - 1         | Newcastle         | 1 - 1 (13.2%), 0 - 1 (9.1%), 1 - 2 (8.5%) | 31.5%    | 25.1%    | 43.4%    | Away Win      | Upcoming |
| 2027-05-30 | Manchester United | 2 - 1         | Fulham            | 1 - 1 (12.6%), 2 - 1 (8.7%), 1 - 0 (8.2%) | 43.5%    | 27.4%    | 29.1%    | Home Win      | Upcoming |
| 2027-05-30 | Sunderland        | 1 - 2         | Manchester City   | 1 - 1 (11.3%), 1 - 2 (9.8%), 0 - 1 (8.7%) | 16.4%    | 19.5%    | 64.1%    | Away Win      | Upcoming |
| 2027-05-30 | Chelsea           | 1 - 1         | Brentford         | 1 - 1 (12.6%), 2 - 1 (8.4%), 1 - 2 (8.3%) | 34.7%    | 24.1%    | 41.2%    | Draw          | Upcoming |
| 2027-05-30 | Crystal Palace    | 1 - 2         | Leeds             | 1 - 1 (12.3%), 1 - 2 (8.9%), 0 - 1 (8.0%) | 30.3%    | 23.9%    | 45.8%    | Away Win      | Upcoming |

