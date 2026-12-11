"""Write the weekly OTD report workbook that goes to DC and transportation managers.

    python analysis/build_report.py
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
HEAD, FILL = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="257DE0")
RED = PatternFill("solid", fgColor="FBD5D5")
TARGET = 0.95


def table(ws, df: pd.DataFrame, row: int, pct_cols=()) -> int:
    for j, c in enumerate(df.columns, 1):
        cell = ws.cell(row=row, column=j, value=c)
        cell.font, cell.fill = HEAD, FILL
        ws.column_dimensions[get_column_letter(j)].width = max(ws.column_dimensions[get_column_letter(j)].width or 0, len(str(c)) + 4, 14)
    for i, r in enumerate(df.itertuples(index=False), row + 1):
        for j, v in enumerate(r, 1):
            cell = ws.cell(row=i, column=j, value=v)
            if df.columns[j - 1] in pct_cols:
                cell.number_format = "0.0%"
    return row + len(df) + 1


def main() -> None:
    weekly = pd.read_csv(OUT / "weekly_otd.csv")
    reasons = pd.read_csv(OUT / "late_reasons.csv")
    route = pd.read_csv(OUT / "route_otd.csv", dtype={"route": str})
    watch = pd.read_csv(OUT / "store_watchlist.csv")
    last = weekly.week_start.max()

    wb = Workbook()
    ws = wb.active
    ws.title = "Summary"
    ws["A1"], ws["A1"].font = f"On-Time Delivery - week of {last}", Font(bold=True, size=14)
    ws["A2"] = f"Target {TARGET:.0%}. On time = inside the delivery window or up to 30 minutes early. Synthetic data."
    piv = weekly.pivot(index="week_start", columns="dc_code", values="otd").reset_index()
    piv["Target"] = TARGET
    end = table(ws, piv, 4, pct_cols=("DC02", "DC05", "Target"))
    ws.conditional_formatting.add(f"B5:C{end - 1}", CellIsRule(operator="lessThan", formula=[str(TARGET)], fill=RED))
    chart = LineChart()
    chart.title, chart.y_axis.title, chart.height, chart.width = "Weekly OTD", "OTD", 8, 18
    chart.y_axis.number_format = "0%"
    chart.add_data(Reference(ws, min_col=2, max_col=4, min_row=4, max_row=end - 1), titles_from_data=True)
    chart.set_categories(Reference(ws, min_col=1, min_row=5, max_row=end - 1))
    ws.add_chart(chart, "F4")

    ws2 = wb.create_sheet("Late reasons")
    table(ws2, reasons, 1)
    ws3 = wb.create_sheet("Routes")
    table(ws3, route.round(1), 1, pct_cols=("otd",))
    ws4 = wb.create_sheet("Store watch list")
    ws4["A1"] = "Stores with 3 or more missed windows in the last 6 weeks"
    table(ws4, watch, 3)
    for s in wb.worksheets:
        s.freeze_panes = s["A2"] if s.title in ("Late reasons", "Routes") else None
    path = ROOT / "reports" / f"OTD_weekly_report_{last}.xlsx"
    for old in path.parent.glob("OTD_weekly_report_*.xlsx"):
        old.unlink()
    wb.save(path)
    print(f"wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
