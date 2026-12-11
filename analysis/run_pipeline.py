"""Ingest the weekly files, classify deliveries, and write the tables the report and SQL use.

    python analysis/run_pipeline.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from otd.ingest import load_folder  # noqa: E402
from otd.rules import TARGET, classify  # noqa: E402

OUT, DOCS = ROOT / "output", ROOT / "docs"


def main() -> None:
    OUT.mkdir(exist_ok=True)
    d = classify(load_folder(ROOT / "data/raw"))
    d.to_csv(OUT / "fact_delivery.csv", index=False, date_format="%Y-%m-%d %H:%M")

    weekly = d.groupby(["dc_code", "week_start"]).agg(deliveries=("on_time", "size"), on_time=("on_time", "sum")).reset_index()
    weekly["otd"] = weekly.on_time / weekly.deliveries
    weekly.to_csv(OUT / "weekly_otd.csv", index=False, date_format="%Y-%m-%d")

    late = d[d.status.isin(["Late", "Missed"])]
    reasons = (late.groupby(["dc_code", "reason"]).size().rename("late_deliveries").reset_index()
               .sort_values(["dc_code", "late_deliveries"], ascending=[True, False]))
    reasons.to_csv(OUT / "late_reasons.csv", index=False)

    route = d.groupby(["dc_code", "route"]).agg(deliveries=("on_time", "size"), otd=("on_time", "mean"),
                                                 avg_minutes_late=("minutes_late", lambda s: s[s > 0].mean())).reset_index()
    route = route.sort_values("otd")
    route.to_csv(OUT / "route_otd.csv", index=False)

    # stores under target in at least 3 of the last 6 weeks they were served: rolling watch list
    last6 = d[d.week_start >= d.week_start.max() - pd.Timedelta(weeks=5)]
    st = last6.groupby(["dc_code", "store_id", "route"]).agg(deliveries=("on_time", "size"), misses=("on_time", lambda s: (1 - s).sum()))
    watch = st[st.misses >= 3].reset_index().sort_values("misses", ascending=False)
    watch.to_csv(OUT / "store_watchlist.csv", index=False)

    status = d.groupby(["dc_code", "status"]).size().unstack(fill_value=0)
    first, second = d.week_start.min() + pd.Timedelta(weeks=13), None
    halves = d.assign(half=(d.week_start >= first).map({False: "Weeks 1-13", True: "Weeks 14-26"})).groupby(
        ["dc_code", "half"]).on_time.mean().unstack()
    dc5_after = d[(d.dc_code == "DC05") & (d.week_start >= d.week_start.min() + pd.Timedelta(weeks=14))]
    dc5_late = dc5_after[dc5_after.status == "Late"]
    md = ["# On-time delivery results (synthetic data)", "",
          f"{len(d):,} deliveries from {d.store_id.nunique()} stores, 26 weeks, two DCs. On time means arriving inside "
          f"the two-hour window, or up to 30 minutes early. Target {TARGET:.0%}.", "",
          "## Status counts", "", status.to_markdown(), "",
          "## OTD by half", "", halves.map("{:.1%}".format).to_markdown(), "",
          f"- DC05 late deliveries from week 15: {len(dc5_late)}, of which **{(dc5_late.reason == 'Late dispatch').mean():.0%} coded Late dispatch**.",
          f"- Worst route: **{route.iloc[0].route}** ({route.iloc[0].dc_code}) at {route.iloc[0].otd:.1%}.",
          f"- Stores on the watch list (3+ misses in the last 6 weeks): **{len(watch)}**.", "",
          "## Late reasons", "", reasons.to_markdown(index=False), "",
          "## Worst 8 routes", "", route.head(8).assign(otd=route.otd.map("{:.1%}".format)).round(1).to_markdown(index=False), ""]
    (DOCS / "results.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
