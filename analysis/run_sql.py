"""Run sql/otd_views.sql in DuckDB and save the query results as markdown.

    python analysis/run_sql.py
"""
from __future__ import annotations

import os
import re
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]


def statements(text: str) -> list[tuple[str, str]]:
    out = []
    for block in re.split(r"\n(?=-- [VQ]\d)", text):
        title = re.match(r"-- ([VQ]\d.*)", block.strip())
        if title:
            sql = "\n".join(l for l in block.splitlines() if not l.strip().startswith("--")).strip().rstrip(";")
            out.append((title.group(1), sql))
    return out


def run(con: duckdb.DuckDBPyConnection) -> dict[str, object]:
    os.chdir(ROOT)
    results = {}
    for title, sql in statements((ROOT / "sql/otd_views.sql").read_text()):
        if title.startswith("V"):
            con.execute(sql)
        else:
            results[title] = con.execute(sql).df()
    return results


def main() -> None:
    res = run(duckdb.connect())
    md = ["# SQL query results", ""]
    for title, df in res.items():
        shown = df if len(df) <= 20 else df.tail(12)
        for c in shown.columns:
            if shown[c].dtype.kind in "iu" or c in ("stop_seq", "deliveries", "late_deliveries"):
                shown[c] = shown[c].astype(int).map("{:,}".format)
        md += [f"## {title}", "", shown.to_markdown(index=False, floatfmt=".3f", intfmt=","), ""]
    (ROOT / "docs/sql_results.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
