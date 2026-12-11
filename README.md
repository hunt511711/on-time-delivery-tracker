# On-Time Delivery Tracker

Turn two DCs' weekly store-delivery reports, which arrive in two different formats, into one on-time delivery (OTD) table, a weekly report and a short list of routes and stores to fix. Everything runs on seeded synthetic data.

![Weekly OTD](images/weekly_otd.png)

## The problem

Stores complain about late trucks, but nobody can say how late, how often or why. Each DC sends its own weekly file:

- **DC02** emails an Excel export with a title block, its own column names, "NO DELIVERY" typed into the arrival column, a footer row and free-text late reasons.
- **DC05** drops a CSV with dates and times in separate columns and short exception codes (TRF, DSP, WX and so on).

Transportation wants one number per DC per week against a 95% target, the reasons behind the misses, and which routes and stores to look at first.

## Approach

1. **Synthetic files** (`generator/generate_data.py`, seed 8080). 145 stores on 29 routes, 26 weeks, 52 raw files in `data/raw/`. Built in: later stops run later, a few chronic routes, a dispatch problem at DC05 from mid-October and a winter weather dip at both DCs.
2. **Ingest** (`otd/ingest.py`). One reader per format maps both files to the same columns, drops title and footer rows, decodes reason codes and floors arrival times to the minute.
3. **One rule for on time** (`otd/rules.py`), used everywhere:
   - **Missed:** no arrival.
   - **Early:** more than 30 minutes before the window opens.
   - **Late:** after the window closes. A late delivery with no reason becomes "Not coded".
   - **On time:** everything else.
4. **Outputs** (`analysis/run_pipeline.py`): a delivery fact table, weekly OTD, a reasons Pareto, OTD by route and a store watch list (3 or more missed windows in the last 6 weeks).
5. **SQL** (`sql/otd_views.sql`, run in DuckDB by `analysis/run_sql.py`): the same status rule as a view, weekly OTD with a 4-week rolling rate, a reasons Pareto with cumulative share and OTD by stop position. A test checks SQL and Python agree on every row.
6. **Power Query** (`powerquery/fnLoadServiceReports.pq`): the same ingest and status rule in M, for a Power BI or Excel report that reads the folder of files directly.
7. **Weekly report** (`analysis/build_report.py`): an Excel workbook for DC and transportation managers with weekly OTD (red below target), a chart, reasons, routes and the watch list. See `reports/`.

## Results

Across 3,770 deliveries, OTD was **87.6%** against a 95% target (DC02 88.6%, DC05 86.3%).

| DC | Weeks 1-13 | Weeks 14-26 |
|:--|--:|--:|
| DC02 | 89.7% | 87.4% |
| DC05 | 91.2% | 81.4% |

- **DC05's drop is a dispatch problem.** From mid-October, 54% of DC05's 113 late deliveries are coded Late dispatch. Trucks leave the dock late, so the fix sits in the DC, not on the road.
- **Late dispatch and traffic are the two biggest reasons**, with 85 and 81 late deliveries over 26 weeks. 36 late deliveries had no reason at all, and coding them is the cheapest data fix.

![Late reasons](images/late_reasons.png)

- **No route meets the target.** Route 201 (DC02) and route 504 (DC05) are the worst at 82.3%.
- **Later stops run later.** OTD falls from 89.8% at the first stop to 84.1% at the fifth, because each delay carries forward.
- **11 stores** missed 3 or more windows in the last 6 weeks and are on the watch list.

![OTD by route](images/route_otd.png)

Full tables: [docs/results.md](docs/results.md) and [docs/sql_results.md](docs/sql_results.md).

## Recommendations

1. Put a dispatch-time check at DC05's dock and report trucks leaving more than 15 minutes late each morning.
2. Review the window and stop order on routes 201, 504 and 204 first.
3. Make the late reason a required field at both DCs, so "Not coded" goes to zero.
4. Send the weekly workbook to DC and transportation managers every Monday.

## Run it

```bash
pip install -r requirements.txt
python generator/generate_data.py      # writes data/raw/ and data/stores.csv
python analysis/run_pipeline.py        # output/ tables and docs/results.md
python analysis/run_sql.py             # docs/sql_results.md
python analysis/make_charts.py         # images/
python analysis/build_report.py        # reports/OTD_weekly_report_<week>.xlsx
pytest
```

## Repository layout

```
generator/    synthetic weekly files in two formats
otd/          ingest (one reader per format) and the on-time rule
analysis/     pipeline, SQL runner, charts and the Excel report
sql/          DuckDB views and queries
powerquery/   the same ingest in Power Query M
data/raw/     52 weekly files (26 per DC)
output/       delivery fact table and summary tables
reports/      weekly Excel report
docs/         results tables
tests/        format, rule, count and SQL-vs-Python checks
```

## Notes

All stores, routes, DCs, times and reasons are made up. The Power Query script was written to match the Python ingest but has not been run in Power BI here.

## License

MIT
