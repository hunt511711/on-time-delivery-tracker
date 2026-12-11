"""One definition of on time, used by Python, SQL and the report."""
from __future__ import annotations

import numpy as np
import pandas as pd

EARLY_GRACE_MIN = 30   # arriving up to 30 minutes before the window still counts as on time
TARGET = 0.95


def classify(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    mins_from_start = (out.arrived - out.window_start).dt.total_seconds() / 60
    mins_after_end = (out.arrived - out.window_end).dt.total_seconds() / 60
    out["status"] = np.select(
        [out.arrived.isna(), mins_from_start < -EARLY_GRACE_MIN, mins_after_end > 0],
        ["Missed", "Early", "Late"], default="On time")
    out["minutes_late"] = np.where(out.status == "Late", mins_after_end.round(0), 0)
    out["on_time"] = (out.status == "On time").astype(int)
    out.loc[(out.status == "Late") & (out.reason == ""), "reason"] = "Not coded"
    return out
