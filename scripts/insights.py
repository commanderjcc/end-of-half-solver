"""Compare the half solver with 2025 snap labels and the possession maps."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from football_transition.core.dataset import DEFENSE, OFFENSE
from football_transition.kernel.data import BIN_OF_GAIN, GAIN_GRID, SPLITS, band_of, load
from football_transition.kernel.sampler import ScrimmageKernel
from football_transition.transition import Models

from end_of_half.coaches import Planner
from end_of_half.laws import PlanningLaws
from end_of_half.matrix import solve_games
from end_of_half.possession import ACTIONS, GAME_TOLERANCE
from end_of_half.value import DEFAULT_PATH, WinProbability, receives_second_half

SEASON = 2025
CALLS_WITHOUT_PREVENT = tuple(call for call in DEFENSE if call != "prevent")
PREVENT = DEFENSE.index("prevent")
OFF_LABELS = [f"p_{call}" for call in OFFENSE]
MIX = [*OFFENSE, "special"]
CLOCK = ("91–120 s", "61–90 s", "31–60 s", "1–30 s")
MARGIN = ("Down 9+", "Down 4–8", "Down 1–3", "Tied", "Up 1–3", "Up 4–8", "Up 9+")
FIELD = ("Own 1–39", "Between the 40s", "Opp. 1–39")
STATE = ["clock", "yardline_100", "down", "distance", "own", "opp"]


def observed_states(dataset: pd.DataFrame, raw_root: Path) -> pd.DataFrame:
    """Clean run/dropback states with both teams' timeouts and the Q2 kickoff receiver."""
    late = dataset[
        dataset.season.eq(SEASON) & dataset.season_type.eq("REG") & dataset.quarter.isin([2, 4])
        & dataset.quarter_seconds_remaining.between(1, 120) & dataset.yardline_100.between(1, 99)
        & dataset.down.isin([1, 2, 3, 4]) & dataset.distance.gt(0)
        & dataset.posteam_timeouts_remaining.between(0, 3) & dataset.defteam_timeouts_remaining.between(0, 3)
        & dataset.score_differential.abs().le(dataset.quarter.map(Planner.MARGIN_CAP))
    ].copy()
    pbp = pd.read_parquet(raw_root / f"play_by_play_{SEASON}.parquet",
                          columns=["game_id", "play_id", "posteam", "home_team", "home_opening_kickoff"])
    pbp["receives"] = receives_second_half(pbp).astype(bool)
    late = late.merge(pbp[["game_id", "play_id", "receives"]], on=["game_id", "play_id"],
                      how="left", validate="one_to_one")
    if late.receives.isna().any():
        raise ValueError("Some classified snaps are missing from the raw play-by-play")
    late["receives"] = late.quarter.eq(2) & late.receives
    late = late.rename(columns={"quarter_seconds_remaining": "clock", "score_differential": "margin",
                                "posteam_timeouts_remaining": "own", "defteam_timeouts_remaining": "opp"})
    late["clock_bin"] = pd.cut(late.clock, [0, 30, 60, 90, 120], labels=CLOCK[::-1])
    late["margin_bin"] = pd.cut(late.margin, [-np.inf, -9, -4, -1, 0, 3, 8, np.inf], labels=MARGIN)
    late["field_bin"] = pd.cut(late.yardline_100, [0, 39, 60, 99], labels=FIELD[::-1])
    return late


def snap_rows(states: pd.DataFrame, full: Planner, restricted: Planner) -> pd.DataFrame:
    out = []
    for (quarter, margin, receives), rows in states.groupby(["quarter", "margin", "receives"]):
        game, tables = full.tables("half", quarter, margin, receives)
        other = restricted.half(quarter)
        other_snap = other.snaps[other.key(margin, receives)]
        for state in rows[STATE].drop_duplicates().itertuples(index=False, name=None):
            clock, y, down, distance, own, opp = state
            snap = game.snap_decision(tables, *state)
            # For the whole-half ablation, use the cached equilibrium value at the same snap.
            index = (int(clock), game.index(y, down, distance), int(own), int(opp))
            delta = float(other_snap[index]) - float(tables.snap[index])
            # Remove just this defense column, leaving all continuation play unchanged.
            local = solve_games(snap.payoff[:, np.arange(len(DEFENSE)) != PREVENT][None],
                                tolerance=GAME_TOLERANCE)[0][0]
            local = max(0.0, max(float(local), float(snap.special.max())) - snap.value)
            prevent = float(snap.defense[PREVENT]) if snap.offense[:len(OFFENSE)].sum() > 0 else np.nan
            out.append((quarter, margin, receives, *state, *snap.offense[:len(OFFENSE)],
                        snap.offense[len(OFFENSE):].sum(), prevent, delta, local))
    keys = ["quarter", "margin", "receives", *STATE]
    values = pd.DataFrame(out, columns=[*keys, *MIX, "prevent", "half_delta", "snap_delta"])
    return states.merge(values, on=keys, validate="many_to_one")


def summary(rows: pd.DataFrame) -> dict:
    if rows.empty:
        return {"n": 0}
    scrimmage = rows[rows.prevent.notna()]
    return {
        "n": len(rows),
        "n_half_scrimmage": len(scrimmage),
        "half_mix": rows[MIX].mean().round(7).to_list(),
        "observed_mix": [*rows[OFF_LABELS].mean().round(7).to_list(), 0.0],
        "observed_prevent": round(float(rows.p_prevent.mean()), 7),
        "matched_observed_prevent": (
            round(float(scrimmage.p_prevent.mean()), 7) if len(scrimmage) else None
        ),
        "half_prevent": round(float(scrimmage.prevent.mean()), 7) if len(scrimmage) else None,
        "whole_half_defense_wp_gain": round(float(rows.half_delta.mean()), 7),
        "current_snap_defense_wp_gain": round(float(rows.snap_delta.mean()), 7),
        "current_snap_gain_at_least_0_1pp_share": round(float(rows.snap_delta.ge(0.001).mean()), 7),
        "whole_half_defense_gain_quantiles": rows.half_delta.quantile([0.1, 0.5, 0.9]).round(7).to_list(),
    }


def grouped_summary(rows: pd.DataFrame) -> dict:
    groups = {"clock_bin": CLOCK, "margin_bin": MARGIN, "field_bin": FIELD}
    return {
        "all": summary(rows),
        **{name: {label: summary(rows[rows[name].eq(label)]) for label in labels}
           for name, labels in groups.items()},
        "joint": [
            {"clock": clock, "margin": margin, "field": field, **summary(group)}
            for (clock, margin, field), group in rows.groupby(list(groups), observed=True)
        ],
    }


def prevent_support(dataset: Path) -> dict:
    train = load(dataset, SPLITS["train"])
    cells = train.groupby("band").apply(
        lambda frame: frame[OFF_LABELS].multiply(frame.p_prevent, axis=0).sum(),
        include_groups=False,
    )
    return {
        "seasons": list(SPLITS["train"]),
        "snaps": len(train),
        "prevent_mass": float(train.p_prevent.sum()),
        "empty_cells": int(cells.eq(0).to_numpy().sum()),
        "cells_by_band": cells.round(3).to_dict(orient="index"),
    }


def kernel_profile(laws: PlanningLaws) -> dict:
    """Exact fitted ordinary-play stats at own 25, 1st-and-10, with enough time for the snap."""
    y = 75
    band = int(band_of(y))
    interior = (GAIN_GRID > y - 100) & (GAIN_GRID < y)
    out = {}
    for i, call in enumerate(OFFENSE):
        out[call] = {}
        for j, defense in enumerate(DEFENSE):
            normal, inc, sack, interception, fumble = laws.mech[i, j, band]
            gains = normal * laws.play[i, j, band]
            sacks = sack * laws.sack[i, j, band]
            yards = np.clip(GAIN_GRID, y - 100, y)
            out[call][defense] = {
                # Lost-ball mechanisms don't identify offensive gain before the change of possession.
                "yards_excluding_turnover_returns": round(float((gains + sacks) @ yards), 7),
                "first_down_or_td": round(float(gains[GAIN_GRID >= 10].sum()), 7),
                "gain_20_plus": round(float(gains[GAIN_GRID >= 20].sum()), 7),
                "turnover": round(float(interception + fumble), 7),
                "sack": round(float(sack), 7),
                "incomplete": round(float(inc), 7),
                "incomplete_or_oob": round(float(inc + gains[interior] @ laws.oob[i, BIN_OF_GAIN[interior]]), 7),
            }
    return out


def examples(full: Planner) -> dict:
    data = {}
    for q, margins in ((2, (0, -3)), (4, (-3, -7, 3))):
        for margin in margins:
            game, tables = full.tables("half", q, margin, False)
            data[f"Q{q} {margin:+}"] = {
                str(t): dict(zip(ACTIONS, game.snap_decision(tables, t, 75, 1, 10, 2, 3).offense, strict=True))
                for t in (120, 90, 60, 45, 30, 20, 10, 5)
            }
    return data


def tactics(planner: Planner, kind: str) -> dict:
    clocks = list(range(120, 0, -5))
    choices = {}
    for margin in (-3, 0, 3):
        game, tables = planner.tables(kind, 4, margin, False)
        row = []
        for clock in clocks:
            c = game.clock_options(tables, clock, 50, 2, 6, 2, 2)
            row.append("offense timeout" if c.offense_calls_timeout else
                       "defense timeout" if c.defense_calls_timeout else c.best_tempo)
        choices[margin] = row
    g, tables = planner.tables(kind, 2, 0, False)
    kneel = {}
    for y in (45, 55, 65, 75):
        kneel[y] = []
        for t in clocks:
            d = g.snap_decision(tables, t, y, 1, 10, 3, 3)
            kneel[y].append(round(float(max(0.0, d.value - d.special[0])), 7))
    cont = planner.continuation(kind, 4, False)
    tries = {}
    for m in (-14, -11, -10, -9, -8, -7, -6, -5, -4, -1, 0):
        v = cont.try_values(m)
        tries[m] = (v["two_point"][:, 2, 2] - v["extra_point"][:, 2, 2])[[*clocks, 0]].round(7).tolist()
    ts = np.array(clocks)
    onside = {}
    for m in (-10, -7, -3):
        gain = cont._kick_value(m, "onside", ts) - cont._kick_value(m, "standard", ts)
        onside[m] = {a: gain[:, a, 3].round(7).tolist() for a in (0, 3)}
    return {"clocks": clocks, "clock_choice": choices, "kneel_attack_gain": kneel,
            "two_point_gain": tries, "onside_gain": onside}


def plot(results: dict, output: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter

    plt.rcParams.update({"font.size": 13, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.titleweight": "bold", "axes.labelcolor": "#25344a"})
    blue, orange, green, purple, gray = "#235789", "#d06b24", "#20856e", "#79559b", "#a1a8b0"
    mix_colors = [blue, green, orange, purple, gray]
    comparison_colors = [blue, orange]

    def save(fig, name: str) -> None:
        fig.savefig(output / f"{name}.png", dpi=160, facecolor="white")
        plt.close(fig)

    dimensions = (("clock_bin", CLOCK), ("margin_bin", MARGIN), ("field_bin", FIELD))
    fig, axes = plt.subplots(2, 3, figsize=(15, 7.4), layout="constrained")
    for row, quarter in zip(axes, ("Q2", "Q4"), strict=True):
        for ax, (dimension, labels) in zip(row, dimensions, strict=True):
            cells = [results[quarter][dimension][label] for label in labels]
            x = np.arange(len(cells))
            for i, (key, label) in enumerate((("half_prevent", "Selected half equilibrium"),
                                               ("matched_observed_prevent", "NFL labels, same states"))):
                ax.bar(x + (i - 0.5) * 0.36, [c.get(key) or 0 for c in cells], width=0.36,
                       color=comparison_colors[i], label=label)
            ax.set_xticks(x, labels, rotation=28, ha="right", fontsize=11)
            ax.set_ylim(0, 1.05)
            ax.set_yticks([0, 0.5, 1])
            ax.yaxis.set_major_formatter(PercentFormatter(1))
            ax.grid(axis="y", alpha=0.2)
        row[0].set_ylabel(f"{quarter} Prevent share")
    for ax, label in zip(axes[-1], ("Time remaining", "Offense score margin", "Offense field position"),
                         strict=True):
        ax.set_xlabel(label)
    axes[0, -1].legend(loc="upper right", fontsize=11, frameon=True)
    fig.suptitle("The half solver calls Prevent far more often than NFL labels indicate", fontsize=19)
    save(fig, "prevent_usage")

    fig, axes = plt.subplots(1, 2, figsize=(13.5, 4.2), layout="constrained", sharey=True)
    for ax, quarter in zip(axes, ("Q2", "Q4"), strict=True):
        cells = [results[quarter]["margin_bin"][label] for label in MARGIN]
        x = np.arange(len(MARGIN))
        for i, (key, label) in enumerate((("current_snap_defense_wp_gain", "Available on this snap"),
                                           ("whole_half_defense_wp_gain", "Available to both teams all half"))):
            ax.bar(x + (i - 0.5) * 0.36, [100 * c.get(key, 0) for c in cells], width=0.36,
                   color=comparison_colors[i], label=label)
        ax.axhline(0, color="#25344a", linewidth=0.8)
        ax.set_xticks(x, MARGIN, rotation=28, ha="right", fontsize=11)
        ax.set(title=quarter, xlabel="Offense score margin")
    axes[0].set_ylabel("Defense value gained (WP points)")
    axes[0].legend(fontsize=11, frameon=False)
    fig.suptitle("How much is it worth to have Prevent available?", fontsize=19)
    save(fig, "prevent_value")

    fig, axes = plt.subplots(2, 2, figsize=(13.5, 7), layout="constrained", sharey=True)
    for row, quarter in zip(axes, ("Q2", "Q4"), strict=True):
        for ax, (dimension, labels) in zip(row, dimensions[:2], strict=True):
            cells = [results[quarter][dimension][label] for label in labels]
            x = np.arange(len(cells))
            for i, key in enumerate(("half_mix", "observed_mix")):
                mix = np.array([c.get(key, [0] * len(MIX)) for c in cells])
                offset = x + (i - 0.5) * 0.38
                for k, (call, color) in enumerate(zip(MIX, mix_colors, strict=True)):
                    ax.bar(offset, mix[:, k], width=0.36, bottom=mix[:, :k].sum(axis=1),
                           color=color, label=call.capitalize() if i == 0 else None)
            ax.set_xticks(x, labels, rotation=23, ha="right", fontsize=11)
            ax.set_ylim(0, 1)
            ax.yaxis.set_major_formatter(PercentFormatter(1))
        row[0].set_ylabel(f"{quarter} call share")
    axes[-1, 0].set_xlabel("Time remaining")
    axes[-1, 1].set_xlabel("Offense score margin")
    handles, labels = axes[0, 0].get_legend_handles_labels()
    axes[0, 0].legend(handles, labels, bbox_to_anchor=(0, 1), loc="lower left",
                      ncol=5, frameon=False, fontsize=11, borderaxespad=0)
    fig.suptitle("Two-minute offense  |  Half equilibrium left, NFL labels right", fontsize=19)
    save(fig, "offense_mixtures")

    fig, axes = plt.subplots(2, 2, figsize=(13.5, 7), layout="constrained")
    clock_categories = ("hurry", "normal", "drain", "offense timeout", "defense timeout")
    for i, (kind, data) in enumerate(results["tactics"].items()):
        t = data["clocks"]
        label = kind.capitalize()
        style = "-" if kind == "half" else "--"
        color = comparison_colors[i]
        choices = data["clock_choice"][3]
        axes[0, 0].step(t, [clock_categories.index(c) for c in choices], where="mid",
                        linestyle=style, color=color, label=label)
        axes[0, 1].plot(t, np.array(data["kneel_attack_gain"][55]) * 100, style, color=color)
        axes[1, 0].plot([*t, 0], np.array(data["two_point_gain"][-5]) * 100, style, color=color)
        axes[1, 1].plot(t, np.array(data["onside_gain"][-3][3]) * 100, style, color=color)
    axes[0, 0].set(title="Q4 offense up 3 · 2nd & 6 at midfield", yticks=range(len(clock_categories)),
                   yticklabels=clock_categories, ylim=(-0.3, 4.3))
    axes[0, 0].legend(frameon=False, fontsize=11)
    axes[0, 1].set(title="Q2 tied · 1st & 10 at own 45", ylabel="Attack over kneel (WP points)")
    axes[1, 0].set(title="Q4 · trailed by 5 before touchdown", ylabel="Two-point over extra point (WP points)")
    axes[1, 1].set(title="Q4 down 3 · both teams have 3 timeouts", ylabel="Onside over standard (WP points)")
    for ax in axes.flat:
        ax.set(xlim=(120, 0), xlabel="Seconds left")
    for ax in (axes[1, 0], axes[1, 1]):
        ax.axhline(0, linewidth=0.8, color="#25344a")
    fig.suptitle("What changes when the solver plays out the next possession?", fontsize=19)
    save(fig, "game_management")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kernel-dir", type=Path, default=Path("data/kernel"))
    parser.add_argument("--dataset", type=Path, default=Path("data/dataset/scrimmage.parquet"))
    parser.add_argument("--raw-root", type=Path, default=Path("data/raw"))
    parser.add_argument("--leaf", type=Path, default=DEFAULT_PATH)
    parser.add_argument("--cache-dir", type=Path, default=Path("data/game/tables"))
    parser.add_argument("--output", type=Path, default=Path("reports/insights"))
    args = parser.parse_args()
    kernel, models, leaf = ScrimmageKernel.load(args.kernel_dir), Models.load(), WinProbability.load(args.leaf)

    def planner(calls: tuple[str, ...]) -> Planner:
        return Planner(kernel.params, models, leaf, cache_dir=args.cache_dir, leaf_path=args.leaf,
                       defense_calls=calls, keep=1)

    full = planner(DEFENSE)
    states = observed_states(pd.read_parquet(args.dataset), args.raw_root)
    results = {
        "season": SEASON,
        "mix_order": MIX,
        "prevent_support": prevent_support(args.dataset),
        "kernel_own_25": kernel_profile(full.laws(4)),
        "first_and_ten_own_25_timeouts_2_3": examples(full),
    }
    for q, cohort in states.groupby("quarter"):
        print(f"Q{q}: comparing {len(cohort)} observed snap states", flush=True)
        results[f"Q{q}"] = grouped_summary(snap_rows(cohort, full, planner(CALLS_WITHOUT_PREVENT)))
    results["tactics"] = {kind: tactics(full, kind) for kind in ("half", "possession")}
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "summary.json").write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")
    plot(results, args.output)


if __name__ == "__main__":
    main()
