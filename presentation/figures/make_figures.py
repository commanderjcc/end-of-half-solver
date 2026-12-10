"""Redraw the solver figures in the deck palette from the saved report JSON (no solving).

    uv run --no-project --with matplotlib python presentation/figures/make_figures.py

Reads reports/strategy_maps.json and reports/insights/summary.json; writes
presentation/figures/drill_q4_offense.pdf and prevent_usage.pdf.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
# Poster palette (football-mdp poster): ink, grey, blue = short pass, orange = key result.
INK, MUTED, RULE, ACCENT, BLUE = "#1B1F24", "#8A8F96", "#DCDDDC", "#D55E00", "#0072B2"
# Darker shades for small text on white (at least 4.5:1).
MUTED_TXT, ACCENT_TXT = "#5F6265", "#BB5300"

# Use the deck's Source Sans Pro if Tectonic's bundle has it; otherwise matplotlib's default sans.
ssp = sorted(Path.home().glob(".cache/tectonic/bundles/data/*/SourceSansPro-Regular.otf"))
if ssp:
    for name in ("SourceSansPro-Regular.otf", "SourceSansPro-Semibold.otf"):
        path = ssp[0].with_name(name)
        if path.exists():
            font_manager.fontManager.addfont(str(path))
    plt.rcParams["font.family"] = "Source Sans Pro"
plt.rcParams.update({
    "font.size": 14, "savefig.transparent": False, "figure.facecolor": "white", "axes.spines.top": False, "axes.spines.right": False,
    "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED_TXT, "ytick.color": MUTED_TXT,
    "text.color": INK, "pdf.fonttype": 42,
})


def drill() -> None:
    maps = json.loads((ROOT / "reports/strategy_maps.json").read_text())
    full, no_prevent = maps["drill_q4_down3"], maps["drill_q4_down3_no_prevent"]
    t = full["clock"]
    value = [100 * v for v in full["value"]]
    deep = [row[3] > 0.5 for row in full["offense"]]
    switch = deep.index(True)  # first clock at which the pure call is deep

    fig, ax = plt.subplots(figsize=(5.6, 3.4), layout="constrained")
    ax.plot(t, [100 * v for v in no_prevent["value"]], color=MUTED, lw=1.6, ls=(0, (4, 3)))
    ax.plot(t[: switch + 1], value[: switch + 1], color=BLUE, lw=3.2, solid_capstyle="round")
    ax.plot(t[switch:], value[switch:], color=ACCENT, lw=3.2, solid_capstyle="round")
    ax.text(97, value[4] - 3.2, "short pass", color=BLUE, ha="center", va="top", fontsize=14, weight="semibold")
    ax.text(45, value[15] - 3.2, "deep pass", color=ACCENT_TXT, ha="center", va="top", fontsize=14, weight="semibold")
    ax.text(118, 100 * no_prevent["value"][0] + 1.2, "without Prevent (32.9%)", color=MUTED_TXT,
            ha="left", va="bottom", fontsize=13)
    ax.set(xlim=(122, 0), ylim=(0, 38), xlabel="seconds left at the snap",
           ylabel="offense win probability (%)")
    ax.set_xticks([120, 90, 60, 30, 0])
    ax.grid(axis="y", color=RULE, lw=0.6)
    fig.savefig(OUT / "drill_q4_offense.pdf")
    plt.close(fig)


def prevent_usage() -> None:
    s = json.loads((ROOT / "reports/insights/summary.json").read_text())
    bins = ("91–120 s", "61–90 s", "31–60 s", "1–30 s")
    fig, axes = plt.subplots(1, 2, figsize=(4.4, 3.2), layout="constrained", sharey=True)
    for ax, q in zip(axes, ("Q2", "Q4"), strict=True):
        cells = [s[q]["clock_bin"][b] for b in bins]
        x = range(len(bins))
        model = [100 * c["half_prevent"] for c in cells]
        nfl = [100 * c["matched_observed_prevent"] for c in cells]
        ax.bar([i - 0.19 for i in x], model, width=0.36, color=ACCENT)
        ax.bar([i + 0.19 for i in x], nfl, width=0.36, color=MUTED)
        for i in x:
            ax.text(i - 0.19, model[i] + 1.5, f"{model[i]:.0f}", ha="center", va="bottom", fontsize=12,
                    color=ACCENT_TXT)
            ax.text(i + 0.19, nfl[i] + 1.5, f"{nfl[i]:.0f}", ha="center", va="bottom", fontsize=12,
                    color=MUTED_TXT)
        ax.set_xticks(list(x), ["2:00", "1:30", "1:00", "0:30"], fontsize=12)
        ax.set_title(q, loc="left", fontsize=14, weight="semibold")
        ax.set_ylim(0, 100)
        ax.set_yticks([0, 50, 100])
        ax.tick_params(axis="x", length=0)
    axes[0].set_ylabel("Prevent share of snaps (%)")
    axes[0].text(-0.4, 92, "half", color=ACCENT_TXT, fontsize=12, weight="semibold")
    axes[0].text(-0.4, 82, "NFL labels", color=MUTED_TXT, fontsize=12, weight="semibold")
    fig.supxlabel("30-second window starting at", fontsize=12, color=INK)
    fig.savefig(OUT / "prevent_usage.pdf")
    plt.close(fig)


if __name__ == "__main__":
    drill()
    prevent_usage()
