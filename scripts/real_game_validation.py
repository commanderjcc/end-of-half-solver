"""Do real end-of-half play calls that agree with ``half`` go better? (opt-in, needs solved tables)

Stage 1 (``score``) reads every real offensive snap with two minutes or less left in Q2 or Q4,
looks up ``half``'s equilibrium at that exact state and scores the observed call:

* ``regret``: win probability the call gives up against ``half``'s equilibrium defense,
  V* - u(call, sigma_D*). It is 0 for any call in the equilibrium support and never negative.
  Soft offense labels are averaged over their label probabilities.
* ``agree``: the probability ``half``'s offense mixture puts on the call.

Stage 2 (``analyze``) relates regret to the realized nflverse win-probability change. The primary test
regresses each play's WP change on its regret with pre-snap state controls and game-clustered errors: if
``half`` is right, a point of regret should cost about a point of real WP. Drive-level, placebo and
baseball-style paired comparisons are robustness checks.

    uv run python scripts/real_game_validation.py score     # on ORC: reads the cached half tables
    uv run --with matplotlib python scripts/real_game_validation.py analyze
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

SEASONS = (2021, 2022, 2023, 2024, 2025)
OFFENSE = ("run", "screen", "short", "deep")
SPECIAL = {"qb_kneel": "kneel", "qb_spike": "spike", "field_goal": "field_goal", "punt": "punt"}
ACTIONS = (*OFFENSE, "kneel", "spike", "field_goal", "punt")
STATE = ["clock", "yardline_100", "down", "distance", "own", "opp"]
CAP = {2: 14, 4: 16}
PBP = ["game_id", "play_id", "season_type", "qtr", "quarter_seconds_remaining", "posteam", "defteam",
       "home_team", "away_team", "home_opening_kickoff", "play_type", "down", "ydstogo", "yardline_100",
       "score_differential", "posteam_timeouts_remaining", "defteam_timeouts_remaining", "fixed_drive",
       "home_wp", "home_wp_post", "result", "spread_line"]


# --------------------------------------------------------------------------- stage 1: score snaps

def real_snaps(dataset: Path, raw_root: Path, seasons: tuple[int, ...]) -> tuple[pd.DataFrame, dict]:
    """In-scope offensive snaps with an observed call distribution over ``ACTIONS``."""
    labels = pd.read_parquet(dataset, columns=["game_id", "play_id", *[f"p_{c}" for c in OFFENSE]])
    frames, counts = [], {}
    for season in seasons:
        pbp = pd.read_parquet(raw_root / f"play_by_play_{season}.parquet", columns=PBP)
        pbp = pbp[pbp.season_type.eq("REG")]
        late = pbp[pbp.qtr.isin([2, 4]) & pbp.quarter_seconds_remaining.between(1, 120)
                   & pbp.play_type.isin(["run", "pass", *SPECIAL]) & pbp.down.isin([1, 2, 3, 4])
                   & pbp.posteam.notna()].copy()
        late["season"] = season
        frames.append(late)
    snaps = pd.concat(frames, ignore_index=True)
    counts["plays_in_window"] = len(snaps)
    snaps = snaps.merge(labels, on=["game_id", "play_id"], how="left", validate="one_to_one")
    scrimmage = snaps.play_type.isin(["run", "pass"])
    counts["run_pass_without_label"] = int((scrimmage & snaps.p_run.isna()).sum())
    snaps = snaps[~scrimmage | snaps.p_run.notna()].copy()
    for action in ACTIONS[4:]:
        snaps[f"p_{action}"] = 0.0
    for play_type, action in SPECIAL.items():
        snaps.loc[snaps.play_type.eq(play_type), f"p_{action}"] = 1.0
    snaps.loc[~snaps.play_type.isin(["run", "pass"]), [f"p_{c}" for c in OFFENSE]] = 0.0
    home = snaps.posteam.eq(snaps.home_team)
    snaps["receives"] = snaps.qtr.eq(2) & (home.to_numpy() != snaps.home_opening_kickoff.eq(1).to_numpy())
    snaps = snaps.rename(columns={"qtr": "quarter", "quarter_seconds_remaining": "clock", "ydstogo": "distance",
                                  "score_differential": "margin", "posteam_timeouts_remaining": "own",
                                  "defteam_timeouts_remaining": "opp"})
    ok = (snaps.yardline_100.between(1, 99) & snaps.distance.gt(0) & snaps.own.between(0, 3)
          & snaps.opp.between(0, 3) & snaps.margin.abs().le(snaps.quarter.map(CAP)))
    counts["outside_solver_scope"] = int((~ok).sum())
    snaps = snaps[ok].copy()
    for col in ["quarter", "down", "own", "opp", "margin"]:
        snaps[col] = snaps[col].astype(int)
    counts["scored_snaps"] = len(snaps)
    return snaps.reset_index(drop=True), counts


def equilibrium(snaps: pd.DataFrame, planner) -> pd.DataFrame:
    """``half``'s value, offense mixture and per-action regret at every distinct snap state."""
    keys = ["quarter", "margin", "receives", *STATE]
    out = []
    for (quarter, margin, receives), rows in snaps.groupby(["quarter", "margin", "receives"]):
        game, tables = planner.tables("half", quarter, margin, receives)
        for state in rows[STATE].drop_duplicates().itertuples(index=False, name=None):
            d = game.snap_decision(tables, *state)
            versus = d.payoff.astype(float) @ d.defense  # each call against half's equilibrium defense
            payoff = np.concatenate([versus, np.where(np.isfinite(d.special), d.special, np.nan)])
            out.append((quarter, margin, receives, *state, d.value, *d.offense, *(d.value - payoff)))
        print(f"Q{quarter} margin {margin:+} receives {receives}: {len(rows)} snaps", flush=True)
    return pd.DataFrame(out, columns=[*keys, "value", *[f"pi_{a}" for a in ACTIONS],
                                      *[f"regret_{a}" for a in ACTIONS]])


def score(args: argparse.Namespace) -> None:
    from football_transition.kernel.sampler import ScrimmageKernel
    from football_transition.transition import Models

    from end_of_half.coaches import Planner
    from end_of_half.value import WinProbability

    snaps, counts = real_snaps(args.dataset, args.raw_root, args.seasons)
    leaf = WinProbability.load(args.leaf)
    planner = Planner(ScrimmageKernel.load(args.kernel_dir).params, Models.load(), leaf,
                      cache_dir=args.cache_dir, leaf_path=args.leaf, keep=1)
    snaps = snaps.merge(equilibrium(snaps, planner), on=["quarter", "margin", "receives", *STATE],
                        validate="many_to_one")
    p = snaps[[f"p_{a}" for a in ACTIONS]].to_numpy()
    regret = snaps[[f"regret_{a}" for a in ACTIONS]].to_numpy()
    unavailable = ((p > 0) & np.isnan(regret)).any(axis=1)  # e.g. a real spike the model rules out
    counts["observed_action_unavailable_in_model"] = int(unavailable.sum())
    snaps = snaps[~unavailable].copy()
    p, regret = p[~unavailable], np.nan_to_num(regret[~unavailable])
    snaps["regret"] = (p * regret).sum(axis=1)
    snaps["agree"] = (p * snaps[[f"pi_{a}" for a in ACTIONS]].to_numpy()).sum(axis=1)
    args.snaps.parent.mkdir(parents=True, exist_ok=True)
    snaps.to_parquet(args.snaps, index=False)
    (args.snaps.parent / "score_counts.json").write_text(json.dumps(counts, indent=2) + "\n")
    print(counts)


# --------------------------------------------------------------------------- stage 2: analysis

HARD = 0.99  # a label this confident counts as observed


def oriented(snaps: pd.DataFrame, after: pd.DataFrame, dataset: Path) -> pd.DataFrame:
    """Offense-perspective WP before and after each snap, spread and label confidence."""
    s = snaps.merge(after, on=["game_id", "play_id"], how="left", validate="one_to_one")
    home = s.posteam.eq(s.home_team).to_numpy()
    s["wp"] = np.where(home, s.home_wp, 1 - s.home_wp)
    s["wp_post"] = np.where(home, s["after"], 1 - s["after"])
    s["dwp"] = s.wp_post - s.wp
    s["spread"] = np.where(home, s.spread_line, -s.spread_line)  # + = offense favoured
    s["scrimmage"] = s.play_type.isin(["run", "pass"])
    s["kneel"] = s.play_type.eq("qb_kneel")
    s["label_confidence"] = s[[f"p_{a}" for a in ACTIONS]].max(axis=1)
    source = pd.read_parquet(dataset, columns=["game_id", "play_id", "offense_label_source"])
    s = s.merge(source, on=["game_id", "play_id"], how="left", validate="many_to_one")
    return s[s.wp.notna() & s.wp_post.notna()].reset_index(drop=True)


def ols(y: np.ndarray, x: np.ndarray, groups: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Coefficients and CR1 game-clustered standard errors."""
    xtx = np.linalg.pinv(x.T @ x)
    beta = xtx @ x.T @ y
    resid = y - x @ beta
    codes, g = np.unique(groups, return_inverse=True)
    scores = np.zeros((len(codes), x.shape[1]))
    np.add.at(scores, g, x * resid[:, None])
    n, k, m = len(y), x.shape[1], len(codes)
    meat = scores.T @ scores * (m / (m - 1)) * ((n - 1) / (n - k))
    return beta, np.sqrt(np.diag(xtx @ meat @ xtx))


def controls(d: pd.DataFrame) -> pd.DataFrame:
    """Pre-snap state: both WP models (cubic), clock, field, down, distance, timeouts, margin, spread."""
    c = pd.DataFrame(index=d.index)
    for name in ("wp", "value"):
        z = d[name].astype(float) - 0.5
        c[name], c[f"{name}2"], c[f"{name}3"] = z, z**2, z**3
    c["q4"] = d.quarter.eq(4).astype(float)
    c["clock"] = d.clock / 120
    c["clock2"] = c.clock**2
    c["clock_q4"] = c.clock * c.q4
    c["yardline"] = d.yardline_100 / 100
    c["yardline2"] = c.yardline**2
    c["log_distance"] = np.log(d.distance.clip(1, 30).astype(float))
    for dn in (2, 3, 4):
        c[f"down{dn}"] = d.down.eq(dn).astype(float)
    for side in ("own", "opp"):
        for t in (0, 1, 2):
            c[f"{side}{t}"] = d[side].eq(t).astype(float)
    bins = pd.cut(d.margin, [-np.inf, -9, -4, -1, 0, 3, 8, np.inf])
    dummies = pd.get_dummies(bins, drop_first=True, dtype=float)
    dummies.columns = [f"margin_{i}" for i in range(dummies.shape[1])]
    c = pd.concat([c, dummies, dummies.mul(c.q4, axis=0).add_suffix("_q4")], axis=1)
    c["spread"] = d.spread.fillna(0).astype(float) / 10
    c["const"] = 1.0
    return c.loc[:, c.std().gt(0) | (c.columns == "const")]


def effect(d: pd.DataFrame, x: str, unit: str) -> dict:
    """Coefficient on ``x`` with state controls, per WP point of regret (or per unit) and per SD."""
    design = pd.concat([d[[x]].astype(float), controls(d)], axis=1).to_numpy(float)
    beta, se = ols(d.dwp.to_numpy(float), design, d.game_id.to_numpy())
    b, s, sd = float(beta[0]), float(se[0]), float(d[x].std())
    return {"n": len(d), "n_games": int(d.game_id.nunique()), "unit": unit,
            "slope": b, "ci": [b - 1.96 * s, b + 1.96 * s], "z": b / s,
            "sd": sd, "per_sd_pp": 100 * b * sd, "per_sd_ci_pp": [100 * (b - 1.96 * s) * sd, 100 * (b + 1.96 * s) * sd],
            "unadjusted_slope": float(np.polyfit(d[x].astype(float), d.dwp.astype(float), 1)[0])}


def drives(s: pd.DataFrame, ends: pd.DataFrame) -> pd.DataFrame:
    """Each in-scope drive: start state, mean regret over its snaps, WP change to the drive's last play."""
    g = s.sort_values(["game_id", "quarter", "clock", "play_id"], ascending=[True, True, False, True]) \
        .groupby(["game_id", "quarter", "posteam", "fixed_drive"], sort=False)
    d = g.first()[["season", "home_team", "wp", "value", "clock", "yardline_100", "down", "distance", "own",
                   "opp", "margin", "spread"]]
    d["regret"], d["agree"], d["snaps"] = g.regret.mean(), g.agree.mean(), g.size()
    d = d.reset_index().merge(ends, on=["game_id", "fixed_drive"], how="left", validate="many_to_one")
    d["end_wp"] = np.where(d.posteam.eq(d.home_team), d["after"], 1 - d["after"])
    d["dwp"] = d.end_wp - d.wp
    return d[d.dwp.notna()].reset_index(drop=True)


def outcomes(raw_root: Path, seasons: tuple[int, ...]) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Home WP after each play and after each drive's last play, and each game's result for the home team.

    nflverse leaves ``home_wp_post`` empty on kneels; those take the next row's ``home_wp``.
    """
    plays, drives_, results = [], [], []
    for season in seasons:
        pbp = pd.read_parquet(raw_root / f"play_by_play_{season}.parquet", columns=PBP)
        pbp = pbp[pbp.season_type.eq("REG")].reset_index(drop=True)
        pbp["after"] = pbp.home_wp_post.fillna(pbp.groupby("game_id").home_wp.shift(-1))
        plays.append(pbp[["game_id", "play_id", "after"]])
        last = pbp[pbp.fixed_drive.notna() & pbp.after.notna()].groupby(["game_id", "fixed_drive"]).tail(1)
        drives_.append(last[["game_id", "fixed_drive", "after"]])
        res = pbp.groupby("game_id").result.first()
        results.append(pd.DataFrame({"game_id": res.index, "home_result": np.sign(res.to_numpy()) * 0.5 + 0.5}))
    return tuple(pd.concat(f, ignore_index=True) for f in (plays, drives_, results))


def binom(k: int, n: int) -> dict:
    from scipy.stats import binomtest
    test = binomtest(k, n, 0.5)
    ci = test.proportion_ci(method="wilson")
    return {"n": n, "share": k / n, "ci": [ci.low, ci.high], "p_two_sided": test.pvalue}


def paired(s: pd.DataFrame, results: pd.DataFrame) -> dict:
    """Baseball-style comparison within game-halves where both teams ran in-scope scrimmage snaps.

    Each team's agreement is its mean regret over non-kneel snaps. ``adjusted`` compares the WP each
    team gained beyond what its pre-snap states predict (summed controls-only residuals); ``raw``
    compares Q4 wins, as in the baseball paper, and is confounded by game state.
    """
    s = s.copy()
    c = controls(s).to_numpy(float)
    s["resid"] = s.dwp - c @ np.linalg.lstsq(c, s.dwp.to_numpy(float), rcond=None)[0]
    t = s[~s.kneel].groupby(["game_id", "quarter", "posteam"]).agg(
        regret=("regret", "mean"), resid=("resid", "sum"), home_team=("home_team", "first"),
        scrimmage=("scrimmage", "sum")).reset_index()
    t = t[t.scrimmage.gt(0)]
    t = t[t.groupby(["game_id", "quarter"]).posteam.transform("size").eq(2)]
    t = t.merge(results, on="game_id", how="left")
    t["won"] = np.where(t.posteam.eq(t.home_team), t.home_result, 1 - t.home_result)
    t = t.sort_values(["game_id", "quarter", "regret"])
    a = t.groupby(["game_id", "quarter"]).nth(0).set_index(["game_id", "quarter"])  # closer to half
    b = t.groupby(["game_id", "quarter"]).nth(1).set_index(["game_id", "quarter"]).loc[a.index]
    pair = pd.DataFrame({"gap": b.regret - a.regret, "adjusted": a.resid - b.resid, "won": a.won})
    pair = pair[pair.gap.gt(1e-6)].reset_index()
    out = {}
    for name, g in (("Q2", pair[pair.quarter.eq(2)]), ("Q4", pair[pair.quarter.eq(4)]), ("all", pair)):
        adj = g[g.adjusted.ne(0)]
        out[name] = {"adjusted_closer_outgained": binom(int(adj.adjusted.gt(0).sum()), len(adj)),
                     "adjusted_mean_pp": 100 * float(adj.adjusted.mean())}
    q4 = pair[pair.quarter.eq(4) & pair.won.ne(0.5)]
    out["Q4"]["raw_closer_won"] = binom(int(q4.won.eq(1).sum()), len(q4))
    return out


def analyze(args: argparse.Namespace) -> None:
    snaps = pd.read_parquet(args.snaps)
    seasons = tuple(int(x) for x in sorted(snaps.season.unique()))
    after, ends, game_results = outcomes(args.raw_root, seasons)
    s = oriented(snaps, after, args.dataset)
    results = {
        "seasons": list(seasons),
        "snaps": len(s), "games": int(s.game_id.nunique()),
        "snap_regret_mean_pp": 100 * float(s.regret.mean()),
        "snap_zero_regret_share": float(s.regret.lt(1e-4).mean()),
        "snap_regret_quantiles_pp": (100 * s.regret.quantile([0.5, 0.75, 0.9, 0.99])).round(4).tolist(),
        "snap_agree_mean": float(s.agree.mean()),
        "hard_label_share": float(s.label_confidence.ge(HARD).mean()),
    }
    subsets = {
        "primary: all snaps": s,
        "Q2": s[s.quarter.eq(2)],
        "Q4": s[s.quarter.eq(4)],
        "run/pass calls only": s[s.scrimmage],
        "hard labels only": s[s.label_confidence.ge(HARD)],
        "contested (WP 10-90%)": s[s.wp.between(0.1, 0.9)],
        "2025 only (out of sample)": s[s.season.eq(2025)],
    }
    results["snap_regret"] = {k: effect(v, "regret", "WP per WP of regret") for k, v in subsets.items() if len(v)}
    # Placebo: a call cannot change the play before it (same team and drive), given the current state.
    order = s.sort_values(["game_id", "quarter", "clock", "play_id"], ascending=[True, True, False, True])
    prev = order.groupby(["game_id", "posteam", "fixed_drive"]).dwp.shift(1)
    placebo = s.assign(dwp=prev.reindex(s.index)).dropna(subset=["dwp"])
    results["placebo_previous_play"] = effect(placebo, "regret", "WP per WP of regret")
    results["snap_agree"] = {k: effect(v, "agree", "WP per unit probability") for k, v in subsets.items() if len(v)}
    d = drives(s, ends)
    results["drive_regret"] = effect(d, "regret", "WP per WP of mean regret")
    results["drive_agree"] = effect(d, "agree", "WP per unit probability")
    results["paired"] = paired(s, game_results)

    args.output.mkdir(parents=True, exist_ok=True)
    keep = ["game_id", "play_id", "season", "quarter", "posteam", "play_type", "clock", "yardline_100", "down",
            "distance", "own", "opp", "margin", "receives", "wp", "wp_post", "value", "label_confidence",
            *[f"pi_{a}" for a in ACTIONS], "regret", "agree"]
    s[keep].round(5).to_csv(args.output / "snaps.csv.gz", index=False)
    (args.output / "summary.json").write_text(json.dumps(results, indent=2) + "\n")
    plot(s, results, args.output / "regret_vs_wp.png")
    print(json.dumps(results, indent=2))


def plot(s: pd.DataFrame, results: dict, path: Path) -> None:
    """State-adjusted WP change on the play, binned by the call's regret against half."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    c = controls(s).to_numpy(float)
    y = s.dwp.to_numpy(float)
    y = y - c @ np.linalg.lstsq(c, y, rcond=None)[0]
    regret = s.regret.to_numpy(float)
    edges = [-1, 1e-4, 0.0025, 0.005, 0.01, 0.02, 0.04, 1]
    labels = ["0", "0–0.25", "0.25–0.5", "0.5–1", "1–2", "2–4", "4+"]
    b = pd.cut(regret, edges, labels=False)
    frame = pd.DataFrame({"x": 100 * regret, "y": 100 * y, "b": b})
    g = frame.groupby("b")
    mx, my, n = g.x.mean(), g.y.mean(), g.size()
    se = g.y.std() / np.sqrt(n)
    r = results["snap_regret"]["primary: all snaps"]
    ink, accent, muted = "#25344a", "#235789", "#8a94a3"
    plt.rcParams.update({"font.size": 12, "axes.spines.top": False, "axes.spines.right": False})
    fig, ax = plt.subplots(figsize=(9, 4.8), layout="constrained")
    x = np.arange(len(mx))
    ax.axhline(0, color=muted, linewidth=0.8)
    # Reference: the zero-regret bin's level minus each bin's mean regret (lost one-for-one).
    ax.scatter(x, my.iloc[0] - mx, marker="_", s=500, linewidths=2, color=muted, zorder=2,
               label="If regret were lost one-for-one")
    ax.errorbar(x, my, yerr=1.96 * se, fmt="o", color=accent, elinewidth=1.4, capsize=0, markersize=8,
                zorder=3, label="Real plays (95% CI)")
    ax.set_xticks(x, [f"{lab}\n{k:,} plays" for lab, k in zip(labels, n.to_numpy(), strict=False)], fontsize=10)
    ax.set_xlabel("Regret of the real call against half's equilibrium (WP points)", color=ink)
    ax.set_ylabel("WP change on the play,\nadjusted for game state (points)", color=ink)
    ax.set_title(f"Each WP point of regret costs {-r['slope']:.2f} [{-r['ci'][1]:.2f}, {-r['ci'][0]:.2f}] "
                 f"points of real WP", color=ink, fontsize=13, loc="left")
    ax.legend(frameon=False, loc="lower left", fontsize=10)
    ax.grid(axis="y", alpha=0.2)
    fig.savefig(path, dpi=160, facecolor="white")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("stage", choices=("score", "analyze"))
    parser.add_argument("--seasons", type=lambda s: tuple(int(x) for x in s.split(",")), default=SEASONS)
    parser.add_argument("--kernel-dir", type=Path, default=Path("data/kernel"))
    parser.add_argument("--dataset", type=Path, default=Path("data/dataset/scrimmage.parquet"))
    parser.add_argument("--raw-root", type=Path, default=Path("data/raw"))
    parser.add_argument("--leaf", type=Path, default=None)
    parser.add_argument("--cache-dir", type=Path, default=Path("data/game/tables"))
    parser.add_argument("--snaps", type=Path, default=Path("data/validation/snaps.parquet"))
    parser.add_argument("--output", type=Path, default=Path("reports/real-game-validation"))
    args = parser.parse_args()
    if args.leaf is None:
        from end_of_half.value import DEFAULT_PATH
        args.leaf = DEFAULT_PATH
    score(args) if args.stage == "score" else analyze(args)


if __name__ == "__main__":
    main()
