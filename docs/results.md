# On-time delivery results (synthetic data)

3,770 deliveries from 145 stores, 26 weeks, two DCs. On time means arriving inside the two-hour window, or up to 30 minutes early. Target 95%.

## Status counts

| dc_code   |   Early |   Late |   Missed |   On time |
|:----------|--------:|-------:|---------:|----------:|
| DC02      |      42 |    201 |       10 |      1957 |
| DC05      |      35 |    170 |        9 |      1346 |

## OTD by half

| dc_code   | Weeks 1-13   | Weeks 14-26   |
|:----------|:-------------|:--------------|
| DC02      | 89.7%        | 87.4%         |
| DC05      | 91.2%        | 81.4%         |

- DC05 late deliveries from week 15: 113, of which **54% coded Late dispatch**.
- Worst route: **201** (DC02) at 82.3%.
- Stores on the watch list (3+ misses in the last 6 weeks): **11**.

## Late reasons

| dc_code   | reason           |   late_deliveries |
|:----------|:-----------------|------------------:|
| DC02      | Traffic          |                49 |
| DC02      | Weather          |                45 |
| DC02      | Loading delay    |                33 |
| DC02      | Prior stop delay |                27 |
| DC02      | Not coded        |                20 |
| DC02      | Driver hours     |                14 |
| DC02      | Late dispatch    |                13 |
| DC02      | Store closed     |                10 |
| DC05      | Late dispatch    |                72 |
| DC05      | Traffic          |                32 |
| DC05      | Weather          |                19 |
| DC05      | Loading delay    |                16 |
| DC05      | Not coded        |                16 |
| DC05      | Prior stop delay |                10 |
| DC05      | Store closed     |                 9 |
| DC05      | Driver hours     |                 5 |

## Worst 8 routes

| dc_code   |   route |   deliveries | otd   |   avg_minutes_late |
|:----------|--------:|-------------:|:------|-------------------:|
| DC02      |     201 |          130 | 82.3% |              103.9 |
| DC05      |     504 |          130 | 82.3% |               94.5 |
| DC02      |     204 |          130 | 83.1% |               72.4 |
| DC05      |     502 |          130 | 83.8% |               65.2 |
| DC05      |     505 |          130 | 83.8% |               62.3 |
| DC05      |     503 |          130 | 84.6% |               55.3 |
| DC05      |     511 |          130 | 84.6% |               69.9 |
| DC02      |     207 |          130 | 85.4% |               67.3 |
