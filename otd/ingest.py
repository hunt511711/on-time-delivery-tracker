"""Read both DCs' weekly files into one delivery table with the same columns and rules."""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

COLUMNS = ["dc_code", "week_start", "store_id", "route", "stop_seq", "window_start", "window_end",
           "arrived", "reason", "source_file"]
DC05_CODES = {"TRF": "Traffic", "DSP": "Late dispatch", "LDG": "Loading delay", "WX": "Weather",
              "HOS": "Driver hours", "PSD": "Prior stop delay", "CLS": "Store closed"}


def read_dc02(path: Path) -> pd.DataFrame:
    """Excel layout: two title rows and a blank row above the header, a footer line below the data."""
    raw = pd.read_excel(path, header=3, dtype={"Store #": str, "Route": str})
    raw = raw[raw["Store #"].astype(str).str.match(r"^S\d+$")]
    week = pd.to_datetime(re.search(r"(\d{8})", path.name).group(1), format="%Y%m%d")
    start = pd.to_datetime(raw["Sched Arrival"])
    arrived = pd.to_datetime(raw["Actual Arrival"].where(raw["Actual Arrival"] != "NO DELIVERY"), errors="coerce")
    return pd.DataFrame({
        "dc_code": "DC02", "week_start": week, "store_id": raw["Store #"], "route": raw["Route"],
        "stop_seq": raw["Stop"].astype(int), "window_start": start,
        "window_end": start + pd.to_timedelta(raw["Window (hrs)"].astype(float), unit="h"),
        "arrived": arrived, "reason": raw["Late Reason"].fillna(""), "source_file": path.name})


def read_dc05(path: Path) -> pd.DataFrame:
    """CSV layout: dates and times in separate columns, reasons as short codes."""
    raw = pd.read_csv(path, dtype=str, keep_default_na=False)
    week = pd.to_datetime(re.search(r"(\d{4}-\d{2}-\d{2})", path.name).group(1))
    arrived = pd.to_datetime((raw.arrival_date + " " + raw.arrival_time).str.strip(), errors="coerce")
    return pd.DataFrame({
        "dc_code": "DC05", "week_start": week, "store_id": raw.store_id, "route": raw.route_no,
        "stop_seq": raw.stop.astype(int),
        "window_start": pd.to_datetime(raw.window_date + " " + raw.window_from),
        "window_end": pd.to_datetime(raw.window_date + " " + raw.window_to),
        "arrived": arrived, "reason": raw.exception_code.map(DC05_CODES).fillna(""), "source_file": path.name})


def load_folder(folder: Path) -> pd.DataFrame:
    frames = [read_dc02(p) for p in sorted(folder.glob("DC02_service_*.xlsx"))]
    frames += [read_dc05(p) for p in sorted(folder.glob("dc05_otd_*.csv"))]
    df = pd.concat(frames, ignore_index=True)[COLUMNS]
    # DC05 reports to the minute; truncate DC02's seconds so both DCs are judged the same way
    df["arrived"] = df.arrived.dt.floor("min")
    return df
