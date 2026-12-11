"""Charts for the README. Run after run_pipeline.py."""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT, IMG = ROOT / "output", ROOT / "images"
INK, INK2, GRID, GRAY = "#191919", "#666666", "#e6e6e6", "#9c9c9c"
DC_COLORS = {"DC02": "#257de0", "DC05": "#f47230"}
plt.rcParams.update({"font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False})
TARGET = 0.95


def weekly() -> None:
    w = pd.read_csv(OUT / "weekly_otd.csv", parse_dates=["week_start"])
    fig, ax = plt.subplots(figsize=(10, 4.6))
    ax.axhline(TARGET, color=GRAY, lw=1.2, ls="--")
    ax.text(w.week_start.min(), TARGET + 0.004, "Target 95%", color=INK2, fontsize=9, va="bottom")
    for dc, g in w.groupby("dc_code"):
        g = g.sort_values("week_start")
        roll = g.set_index("week_start").on_time.rolling(4).sum() / g.set_index("week_start").deliveries.rolling(4).sum()
        ax.plot(g.week_start, g.otd, color=DC_COLORS[dc], lw=1, alpha=0.35, marker="o", ms=3)
        ax.plot(roll.index, roll.values, color=DC_COLORS[dc], lw=2.2, label=f"{dc} (4-week rolling)")
        ax.text(roll.index[-1], roll.values[-1], f"  {dc} {roll.values[-1]:.0%}", color=INK, va="center", fontsize=9)
    ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.set_ylim(0.60, 1.0)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_title("Weekly on-time delivery by DC: DC05 slips from mid-October, both dip in winter", loc="left", color=INK)
    ax.legend(frameon=False, loc="lower left")
    fig.tight_layout()
    fig.savefig(IMG / "weekly_otd.png", dpi=150)
    plt.close(fig)


def reasons() -> None:
    r = pd.read_csv(OUT / "late_reasons.csv")
    piv = r.pivot_table(index="reason", columns="dc_code", values="late_deliveries", aggfunc="sum", fill_value=0)
    piv = piv.loc[piv.sum(axis=1).sort_values().index]
    fig, ax = plt.subplots(figsize=(9, 4.6))
    left = pd.Series(0, index=piv.index, dtype=float)
    for dc in ["DC02", "DC05"]:
        ax.barh(piv.index, piv[dc], left=left, color=DC_COLORS[dc], height=0.62, label=dc, edgecolor="white", lw=2)
        left += piv[dc]
    for y, (name, tot) in enumerate(left.items()):
        ax.text(tot + 1, y, f"{int(tot)}", va="center", color=INK, fontsize=9)
    ax.set_xlabel("Late deliveries, 26 weeks")
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.set_title("Why deliveries were late", loc="left", color=INK)
    ax.legend(frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(IMG / "late_reasons.png", dpi=150)
    plt.close(fig)


def routes() -> None:
    rt = pd.read_csv(OUT / "route_otd.csv", dtype={"route": str}).sort_values("otd")
    fig, ax = plt.subplots(figsize=(10, 4.4))
    colors = [DC_COLORS[d] for d in rt.dc_code]
    ax.bar(rt.route, rt.otd, color=colors, width=0.7)
    ax.axhline(TARGET, color=GRAY, lw=1.2, ls="--")
    ax.yaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.set_ylim(0.75, 1.0)
    ax.set_xlabel("Route (worst first)")
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis="x", labelsize=8)
    handles = [plt.Rectangle((0, 0), 1, 1, color=c) for c in DC_COLORS.values()]
    ax.legend(handles, DC_COLORS.keys(), frameon=False, loc="upper left")
    ax.set_title("On-time rate by route, 26 weeks: no route meets the 95% target", loc="left", color=INK)
    fig.tight_layout()
    fig.savefig(IMG / "route_otd.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    IMG.mkdir(exist_ok=True)
    weekly(); reasons(); routes()
    print("charts written to images/")
