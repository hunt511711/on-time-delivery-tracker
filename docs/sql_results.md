# SQL query results

## Q1: weekly OTD by DC with a 4-week rolling rate

| dc_code   | week_start          |   deliveries |   otd |   otd_4wk |
|:----------|:--------------------|-------------:|------:|----------:|
| DC05      | 2025-10-05 00:00:00 |           60 | 0.850 |     0.846 |
| DC05      | 2025-10-12 00:00:00 |           60 | 0.700 |     0.821 |
| DC05      | 2025-10-19 00:00:00 |           60 | 0.867 |     0.812 |
| DC05      | 2025-10-26 00:00:00 |           60 | 0.917 |     0.833 |
| DC05      | 2025-11-02 00:00:00 |           60 | 0.900 |     0.846 |
| DC05      | 2025-11-09 00:00:00 |           60 | 0.850 |     0.883 |
| DC05      | 2025-11-16 00:00:00 |           60 | 0.700 |     0.842 |
| DC05      | 2025-11-23 00:00:00 |           60 | 0.783 |     0.808 |
| DC05      | 2025-11-30 00:00:00 |           60 | 0.800 |     0.783 |
| DC05      | 2025-12-07 00:00:00 |           60 | 0.733 |     0.754 |
| DC05      | 2025-12-14 00:00:00 |           60 | 0.817 |     0.783 |
| DC05      | 2025-12-21 00:00:00 |           60 | 0.833 |     0.796 |

## Q2: late reasons Pareto by DC, with cumulative share

| dc_code   | reason           |   late_deliveries |   cumulative_share |
|:----------|:-----------------|------------------:|-------------------:|
| DC02      | Traffic          |                49 |              0.232 |
| DC02      | Weather          |                45 |              0.445 |
| DC02      | Loading delay    |                33 |              0.602 |
| DC02      | Prior stop delay |                27 |              0.730 |
| DC02      | Not coded        |                20 |              0.825 |
| DC02      | Driver hours     |                14 |              0.891 |
| DC02      | Late dispatch    |                13 |              0.953 |
| DC02      | Store closed     |                10 |              1.000 |
| DC05      | Late dispatch    |                72 |              0.402 |
| DC05      | Traffic          |                32 |              0.581 |
| DC05      | Weather          |                19 |              0.687 |
| DC05      | Loading delay    |                16 |              0.777 |
| DC05      | Not coded        |                16 |              0.866 |
| DC05      | Prior stop delay |                10 |              0.922 |
| DC05      | Store closed     |                 9 |              0.972 |
| DC05      | Driver hours     |                 5 |              1.000 |

## Q3: does OTD fall with stop position? Later stops inherit earlier delays

|   stop_seq |   deliveries |   otd |
|-----------:|-------------:|------:|
|          1 |          754 | 0.898 |
|          2 |          754 | 0.894 |
|          3 |          754 | 0.894 |
|          4 |          754 | 0.854 |
|          5 |          754 | 0.841 |
