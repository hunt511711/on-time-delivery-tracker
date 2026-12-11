from pathlib import Path

import duckdb
import pandas as pd
import pytest

from otd.ingest import COLUMNS, load_folder, read_dc02, read_dc05
from otd.rules import classify

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"


@pytest.fixture(scope="module")
def fact() -> pd.DataFrame:
    return classify(load_folder(RAW))


def test_both_formats_normalize_to_the_same_columns():
    a = read_dc02(sorted(RAW.glob("DC02_*.xlsx"))[0])
    b = read_dc05(sorted(RAW.glob("dc05_*.csv"))[0])
    assert list(a.columns) == COLUMNS == list(b.columns)
    assert not a.store_id.str.contains("Total|Report", case=False).any()  # footer and title rows are gone
    assert set(b.reason.unique()) - {""} <= {"Traffic", "Late dispatch", "Loading delay", "Weather",
                                           "Driver hours", "Prior stop delay", "Store closed"}


def test_row_counts(fact):
    assert len(fact) == 3770
    assert fact.groupby("dc_code").size().to_dict() == {"DC02": 85 * 26, "DC05": 60 * 26}
    assert not fact.duplicated(["dc_code", "store_id", "week_start"]).any()


def test_rules_on_hand_made_cases():
    t = pd.Timestamp("2025-07-01 08:00")
    df = pd.DataFrame({
        "window_start": [t] * 5,
        "window_end": [t + pd.Timedelta(hours=2)] * 5,
        "arrived": [pd.NaT, t - pd.Timedelta(minutes=31), t - pd.Timedelta(minutes=30),
                    t + pd.Timedelta(hours=2), t + pd.Timedelta(hours=2, minutes=1)],
        "reason": ["", "", "", "", ""],
    })
    out = classify(df)
    assert out.status.tolist() == ["Missed", "Early", "On time", "On time", "Late"]
    assert out.reason.iloc[4] == "Not coded"
    assert out.minutes_late.iloc[4] == 1


def test_sql_status_matches_python():
    con = duckdb.connect()
    sql = (ROOT / "sql" / "otd_views.sql").read_text().replace("output/", str(ROOT / "output") + "/")
    con.execute(sql.split("-- Q1")[0])
    mismatches = con.execute("SELECT COUNT(*) FROM v_delivery WHERE status_sql <> status").fetchone()[0]
    assert mismatches == 0
    sql_counts = dict(con.execute("SELECT status_sql, COUNT(*) FROM v_delivery GROUP BY 1").fetchall())
    py = pd.read_csv(ROOT / "output" / "fact_delivery.csv").status.value_counts().to_dict()
    assert sql_counts == py
    not_coded_sql = con.execute("SELECT COUNT(*) FROM v_delivery WHERE reason = 'Not coded'").fetchone()[0]
    assert not_coded_sql == (pd.read_csv(ROOT / "output" / "fact_delivery.csv").reason == "Not coded").sum()


def test_weekly_output_matches_fact(fact):
    w = pd.read_csv(ROOT / "output" / "weekly_otd.csv")
    assert w.deliveries.sum() == len(fact)
    assert w.on_time.sum() == fact.on_time.sum()


def test_dc05_dispatch_problem_is_visible(fact):
    late = fact[(fact.dc_code == "DC05") & (fact.status == "Late")]
    first, second = late[late.week_start < "2025-10-05"], late[late.week_start >= "2025-10-05"]
    share = lambda d: (d.reason == "Late dispatch").mean()
    assert share(second) > share(first) + 0.2
