-- On-time delivery views. DuckDB syntax over output/fact_delivery.csv; in a warehouse the
-- first view would point at the delivery table instead.

-- V1: base view with the status rule (same rule as otd/rules.py)
CREATE OR REPLACE VIEW v_delivery AS
SELECT *,
       CASE WHEN arrived IS NULL THEN 'Missed'
            WHEN arrived < window_start - INTERVAL 30 MINUTE THEN 'Early'
            WHEN arrived > window_end THEN 'Late'
            ELSE 'On time' END AS status_sql
FROM read_csv_auto('output/fact_delivery.csv', types = {'route': 'VARCHAR'});

-- Q1: weekly OTD by DC with a 4-week rolling rate
SELECT dc_code, week_start,
       COUNT(*) AS deliveries,
       AVG(CASE WHEN status_sql = 'On time' THEN 1.0 ELSE 0 END) AS otd,
       SUM(SUM(CASE WHEN status_sql = 'On time' THEN 1 ELSE 0 END)) OVER w4 * 1.0 / SUM(COUNT(*)) OVER w4 AS otd_4wk
FROM v_delivery
GROUP BY dc_code, week_start
WINDOW w4 AS (PARTITION BY dc_code ORDER BY week_start ROWS BETWEEN 3 PRECEDING AND CURRENT ROW)
ORDER BY dc_code, week_start;

-- Q2: late reasons Pareto by DC, with cumulative share
SELECT dc_code, reason, COUNT(*) AS late_deliveries,
       SUM(COUNT(*)) OVER (PARTITION BY dc_code ORDER BY COUNT(*) DESC, reason) * 1.0
         / SUM(COUNT(*)) OVER (PARTITION BY dc_code) AS cumulative_share
FROM v_delivery
WHERE status_sql IN ('Late', 'Missed')
GROUP BY dc_code, reason
ORDER BY dc_code, late_deliveries DESC;

-- Q3: does OTD fall with stop position? Later stops inherit earlier delays
SELECT stop_seq, COUNT(*) AS deliveries,
       ROUND(AVG(CASE WHEN status_sql = 'On time' THEN 1.0 ELSE 0 END), 3) AS otd
FROM v_delivery
GROUP BY stop_seq
ORDER BY stop_seq;
