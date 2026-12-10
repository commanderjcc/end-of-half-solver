"""Do real end-of-half play calls that agree with ``half`` go better? (opt-in, needs solved tables)

Stage 1 (``score``) reads every real offensive snap with two minutes or less left in Q2 or Q4,
looks up ``half``'s equilibrium at that exact state and scores the observed call:

* ``regret``: win probability the call gives up against ``half``'s equilibrium defense,
  V* - u(call, sigma_D*). It is 0, up to float16 table precision, for any call in the equilibrium
  support. Soft offense labels are averaged over their label probabilities.
* ``agree``: the probability ``half``'s offense mixture puts on the call.

Stage 2 (``table``) joins the scored snaps with nflverse outcomes into one compact artifact and a
manifest of the fitted inputs. Stage 3 (``analyze``) reads only that artifact. It regresses each play's
nflverse WP change on its regret with pre-snap state controls and game-clustered errors, then runs the
label, decision-set, outcome-proxy, placebo, drive and paired sensitivities.

    uv run python scripts/real_game_validation.py score     # on ORC: reads the cached half tables
    uv run python scripts/real_game_validation.py table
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
    counts["in_scope_snaps"] = len(snaps)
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
    counts["scored_snaps"] = len(snaps)
    counts["table_fingerprint"] = planner.cache_dir.name if planner.cache_dir else None
    p, regret = p[~unavailable], np.nan_to_num(regret[~unavailable])
    snaps["regret"] = (p * regret).sum(axis=1)
    snaps["agree"] = (p * snaps[[f"pi_{a}" for a in ACTIONS]].to_numpy()).sum(axis=1)
    args.snaps.parent.mkdir(parents=True, exist_ok=True)
    snaps.to_parquet(args.snaps, index=False)
    (args.snaps.parent / "score_counts.json").write_text(json.dumps(counts, indent=2) + "\n")
    print(counts)


# --------------------------------------------------------------------------- stage 2: analysis table

EXPLICIT = ("designed_run", "ftn_screen", "known_rpo")  # call labels charted or defined before the snap
EDGES = (-1, 1e-4, 0.0025, 0.005, 0.01, 0.02, 0.04, 1)
BIN_LABELS = ("0", "0–0.25", "0.25–0.5", "0.5–1", "1–2", "2–4", "4+")


def sha256(path: Path) -> str:
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def manifest(args: argparse.Namespace, seasons: tuple[int, ...], counts: dict) -> dict:
    """Fitted inputs behind the scored snaps: fit seasons, cache fingerprint and file hashes."""
    import subprocess
    import tomllib

    import joblib
    from football_transition.kernel.data import SPLITS

    pyproject = tomllib.loads(Path("pyproject.toml").read_text())
    files = [*sorted(args.kernel_dir.glob("*.npz")), args.leaf, args.dataset, args.snaps,
             *[args.raw_root / f"play_by_play_{s}.parquet" for s in seasons]]
    return {
        "table_built_at_commit": subprocess.run(["git", "rev-parse", "HEAD"], check=True, capture_output=True,
                                                text=True).stdout.strip(),
        "football_mdp_rev": pyproject["tool"]["uv"]["sources"]["football-transition"]["rev"],
        "half_table_fingerprint": counts.get("table_fingerprint"),
        "half_settings": {"defense_calls": "all four", "max_to_go": 20, "horizon": 120, "margin_cap": CAP},
        "kernel_fit_seasons": list(SPLITS["train"]),
        "leaf_fit_seasons": list(joblib.load(args.leaf)["seasons"]),
        "scored_seasons": list(seasons),
        "score_run": ("BYU ORC Slurm job 16258319 (CPU, account dg77); its kernel, leaf and dataset copies "
                      "had the same contents as the hashed files below"),
        "sha256": {("scored snaps (stage 1 output, not committed)" if p == args.snaps else str(p)): sha256(p)
                   for p in files},
    }


def outcomes(raw_root: Path, seasons: tuple[int, ...]) -> pd.DataFrame:
    """Per play: home WP after it (nflverse and spread-informed), the previous snap, the drive's closing WP.

    Rows keep nflverse source order. nflverse leaves the post-play WP empty on kneels only; those
    take the next row's pre-play WP. The game result stays missing when nflverse has none.
    """
    out = []
    cols = list(dict.fromkeys([*PBP, "vegas_home_wp", "vegas_home_wpa"]))
    for season in seasons:
        pbp = pd.read_parquet(raw_root / f"play_by_play_{season}.parquet", columns=cols)
        pbp = pbp[pbp.season_type.eq("REG")].reset_index(drop=True)  # source order
        game = pbp.groupby("game_id", sort=False)
        kneel = pbp.play_type.eq("qb_kneel")
        pbp["after"] = pbp.home_wp_post.mask(kneel & pbp.home_wp_post.isna(), game.home_wp.shift(-1))
        vegas = pbp.vegas_home_wp + pbp.vegas_home_wpa
        pbp["vegas_after"] = vegas.mask(kneel & vegas.isna(), game.vegas_home_wp.shift(-1))
        snap = pbp.play_type.isin(["run", "pass", *SPECIAL]) & pbp.down.notna()
        pbp["prev_snap_id"] = pbp.play_id[snap].groupby(pbp.game_id[snap]).shift(1)  # NaN off snaps
        ends = pbp[pbp.fixed_drive.notna() & pbp.after.notna()].groupby(["game_id", "fixed_drive"]).after.last()
        pbp = pbp.merge(ends.rename("drive_after").reset_index(), on=["game_id", "fixed_drive"], how="left")
        pbp["home_result"] = np.sign(pbp.result.astype(float)) * 0.5 + 0.5
        out.append(pbp[["game_id", "play_id", "after", "vegas_home_wp", "vegas_after", "prev_snap_id",
                        "drive_after", "home_result"]])
    return pd.concat(out, ignore_index=True)


def table(args: argparse.Namespace) -> None:
    """Join scored snaps with nflverse outcomes into one compact, analysis-ready artifact."""
    snaps = pd.read_parquet(args.snaps)
    seasons = tuple(int(x) for x in sorted(snaps.season.unique()))
    s = snaps.merge(outcomes(args.raw_root, seasons), on=["game_id", "play_id"], how="left", validate="one_to_one")
    source = pd.read_parquet(args.dataset, columns=["game_id", "play_id", "offense_label_source"])
    s = s.merge(source, on=["game_id", "play_id"], how="left", validate="many_to_one")
    s["offense_label_source"] = s.offense_label_source.fillna(s.play_type)
    home = s.posteam.eq(s.home_team).to_numpy()

    def offense(home_value: pd.Series) -> np.ndarray:
        return np.where(home, home_value, 1 - home_value)

    s["wp"], s["wp_post"] = offense(s.home_wp), offense(s["after"])
    s["vegas_wp"], s["vegas_wp_post"] = offense(s.vegas_home_wp), offense(s.vegas_after)
    s["drive_end_wp"], s["game_result"] = offense(s.drive_after), offense(s.home_result)
    s["spread"] = np.where(home, s.spread_line, -s.spread_line)  # + = offense favoured
    keep = ["game_id", "play_id", "prev_snap_id", "season", "quarter", "posteam", "fixed_drive", "play_type",
            "offense_label_source", "clock", "yardline_100", "down", "distance", "own", "opp", "margin",
            "receives", "spread", "wp", "wp_post", "vegas_wp", "vegas_wp_post", "drive_end_wp", "game_result",
            "value", *[f"p_{a}" for a in ACTIONS], *[f"pi_{a}" for a in ACTIONS],
            *[f"regret_{a}" for a in ACTIONS], "regret", "agree"]
    args.output.mkdir(parents=True, exist_ok=True)
    s[keep].round(6).to_csv(args.output / "snaps.csv.gz", index=False)
    counts_path = args.snaps.parent / "score_counts.json"
    counts = json.loads(counts_path.read_text()) if counts_path.exists() else {}
    (args.output / "manifest.json").write_text(json.dumps(manifest(args, seasons, counts), indent=2) + "\n")
    print(f"{len(s)} snaps -> {args.output / 'snaps.csv.gz'}")


# --------------------------------------------------------------------------- stage 3: analysis

def ols(y: np.ndarray, x: np.ndarray, groups: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Coefficients and CR1 game-clustered standard errors (degrees of freedom from the design rank)."""
    xtx = np.linalg.pinv(x.T @ x)
    beta = xtx @ x.T @ y
    resid = y - x @ beta
    codes, g = np.unique(groups, return_inverse=True)
    n, k, m = len(y), np.linalg.matrix_rank(x), len(codes)
    if m < 2 or n <= k:
        return beta, np.full_like(beta, np.nan)
    scores = np.zeros((m, x.shape[1]))
    np.add.at(scores, g, x * resid[:, None])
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


def effect(d: pd.DataFrame, x: str = "regret", y: str = "dwp") -> dict:
    """Signed coefficient on ``x`` with state controls: WP change per WP point of regret, and per SD."""
    d = d.dropna(subset=[x, y, "wp"])
    design = pd.concat([d[[x]].astype(float), controls(d)], axis=1).to_numpy(float)
    beta, se = ols(d[y].to_numpy(float), design, d.game_id.to_numpy())
    b, s, sd = float(beta[0]), float(se[0]), float(d[x].std())
    return {"n": len(d), "n_games": int(d.game_id.nunique()), "slope": b, "ci": [b - 1.96 * s, b + 1.96 * s],
            "z": b / s, "sd": sd, "per_sd_pp": 100 * b * sd,
            "per_sd_ci_pp": [100 * (b - 1.96 * s) * sd, 100 * (b + 1.96 * s) * sd]}


def covariance_share(d: pd.DataFrame, masks: dict[str, pd.Series]) -> dict:
    """Share of the state-residualized regret × WP-change covariance contributed by each subset."""
    c = controls(d).to_numpy(float)
    xy = d[["regret", "dwp"]].to_numpy(float)
    r = xy - c @ np.linalg.lstsq(c, xy, rcond=None)[0]
    prod = r[:, 0] * r[:, 1]
    return {k: {"snap_share": float(m.mean()), "covariance_share": float(prod[m.to_numpy()].sum() / prod.sum())}
            for k, m in masks.items()}


def presnap_mix_regret(t: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """Regret with each dropback's screen/short/deep label replaced by a pre-snap estimate.

    Rows, the run/dropback split and special calls stay fixed. Pass-subtype weights come from a
    random forest on pre-snap state fitted on the other seasons (``state``), or their mean (``constant``).
    """
    from sklearn.ensemble import RandomForestRegressor

    features = t[["clock", "yardline_100", "down", "distance", "own", "opp", "margin", "spread", "quarter",
                  "receives", "wp", "value"]].astype(float).fillna(0).to_numpy()
    p = t[[f"p_{a}" for a in ACTIONS]].to_numpy(float)
    regret = np.nan_to_num(t[[f"regret_{a}" for a in ACTIONS]].to_numpy(float))
    dropback = (t.play_type.isin(["run", "pass"]) & ~t.offense_label_source.isin(["designed_run", "known_rpo"])).to_numpy()
    state, constant = p.copy(), p.copy()
    for season in t.season.unique():
        target = dropback & t.season.eq(season).to_numpy()
        train = dropback & ~t.season.eq(season).to_numpy()
        forest = RandomForestRegressor(n_estimators=100, min_samples_leaf=150, random_state=28, n_jobs=-1)
        forest.fit(features[train], p[train, 1:4])
        state[target, 1:4] = forest.predict(features[target])
        constant[target, 1:4] = p[train, 1:4].mean(axis=0)
    return (state * regret).sum(axis=1), (constant * regret).sum(axis=1)


def binom(k: int, n: int) -> dict | None:
    if n == 0:
        return None
    from scipy.stats import binomtest
    test = binomtest(k, n, 0.5)
    ci = test.proportion_ci(method="wilson")
    return {"n": n, "share": k / n, "ci": [ci.low, ci.high], "p_two_sided": test.pvalue}


def paired(s: pd.DataFrame) -> dict:
    """Baseball-style comparison within game-halves where both teams ran in-scope scrimmage snaps.

    Each team's agreement is its mean regret over non-kneel snaps. ``adjusted`` compares the WP each
    team gained beyond what its pre-snap states predict (summed controls-only residuals); ``raw``
    compares Q4 wins, as in the baseball paper, and is confounded by game state. Games without a
    recorded result and tied games drop out of ``raw``.
    """
    s = s.copy()
    c = controls(s).to_numpy(float)
    s["resid"] = s.dwp - c @ np.linalg.lstsq(c, s.dwp.to_numpy(float), rcond=None)[0]
    t = s[~s.kneel].groupby(["game_id", "quarter", "posteam"]).agg(
        regret=("regret", "mean"), resid=("resid", "sum"), won=("game_result", "first"),
        scrimmage=("scrimmage", "sum")).reset_index()
    t = t[t.scrimmage.gt(0)]
    t = t[t.groupby(["game_id", "quarter"]).posteam.transform("size").eq(2)]
    if t.empty:
        return {}
    t = t.sort_values(["game_id", "quarter", "regret"])
    a = t.groupby(["game_id", "quarter"]).nth(0).set_index(["game_id", "quarter"])  # closer to half
    b = t.groupby(["game_id", "quarter"]).nth(1).set_index(["game_id", "quarter"]).loc[a.index]
    pair = pd.DataFrame({"gap": b.regret - a.regret, "adjusted": a.resid - b.resid, "won": a.won})
    pair = pair[pair.gap.gt(1e-6)].reset_index()
    out = {}
    for name, g in (("Q2", pair[pair.quarter.eq(2)]), ("Q4", pair[pair.quarter.eq(4)]), ("all", pair)):
        adj = g[g.adjusted.ne(0)]
        out[name] = {"adjusted_closer_outgained": binom(int(adj.adjusted.gt(0).sum()), len(adj)),
                     "adjusted_mean_pp": 100 * float(adj.adjusted.mean()) if len(adj) else None}
    out["all"]["note"] = "a game can contribute a Q2 and a Q4 pair; the pooled interval treats them as independent"
    q4 = pair[pair.quarter.eq(4) & pair.won.notna() & pair.won.ne(0.5)]
    out["Q4"]["raw_closer_won"] = binom(int(q4.won.eq(1).sum()), len(q4))
    return out


def analyze(args: argparse.Namespace) -> None:
    t = pd.read_csv(args.output / "snaps.csv.gz")
    t["dwp"] = t.wp_post - t.wp
    t["vegas_dwp"] = t.vegas_wp_post - t.vegas_wp
    t["scrimmage"] = t.play_type.isin(["run", "pass"])
    t["kneel"] = t.play_type.eq("qb_kneel")
    t["explicit"] = ~t.scrimmage | t.offense_label_source.isin(EXPLICIT)
    s = t[t.wp.notna() & t.wp_post.notna()].reset_index(drop=True)
    counts = json.loads((args.output / "score_counts.json").read_text())
    high = s.regret.gt(0.04)
    results = {
        "counts": {**counts, "with_nflverse_wp": len(s)},
        "seasons": [int(x) for x in sorted(s.season.unique())], "snaps": len(s), "games": int(s.game_id.nunique()),
        "snap_regret_mean_pp": 100 * float(s.regret.mean()),
        "snap_regret_mean_pp_by_quarter": {f"Q{q}": 100 * float(g.regret.mean()) for q, g in s.groupby("quarter")},
        "snap_regret_min": float(s.regret.min()),
        "snap_zero_regret_share": float(s.regret.lt(1e-4).mean()),
        "snap_regret_quantiles_pp": (100 * s.regret.quantile([0.5, 0.75, 0.9, 0.99])).round(4).tolist(),
        "snap_agree_mean": float(s.agree.mean()),
        "regret_above_4pp": {"n": int(high.sum()), "fourth_down": int((high & s.down.eq(4)).sum()),
                             "play_types": s[high].play_type.value_counts().to_dict()},
        "distance_above_20_clipped_by_solver": int(s.distance.gt(20).sum()),
    }
    q4 = s.quarter.eq(4)
    results["main"] = {
        "all snaps": effect(s), "Q2": effect(s[~q4]), "Q4": effect(s[q4]),
        "contested (WP 10-90%)": effect(s[s.wp.between(0.1, 0.9)]),
        "2025 seasons only": effect(s[s.season.eq(2025)]),
    }
    results["decision_set"] = {
        "no kneels": effect(s[~s.kneel]),
        "no field goals or punts": effect(s[~s.play_type.isin(["field_goal", "punt"])]),
        "downs 1-3 only": effect(s[s.down.ne(4)]),
        "run/pass only": effect(s[s.scrimmage]),
        "covariance": covariance_share(s, {"4th down": s.down.eq(4), "not run/pass": ~s.scrimmage,
                                           "kneels": s.kneel}),
    }
    s["state_mix_regret"], s["constant_mix_regret"] = presnap_mix_regret(s)
    early = s.scrimmage & s.down.ne(4)
    y25 = s.season.eq(2025)
    labels = {"all (published labels)": effect(s),
              "explicit labels plus kicks and clock calls": effect(s[s.explicit]),
              "explicit labels, run/pass only": effect(s[s.explicit & s.scrimmage])}
    for name, mask in (("run/pass", s.scrimmage), ("downs 1-3 run/pass", early), ("2025 all", y25),
                       ("2025 run/pass", y25 & s.scrimmage)):
        labels[f"{name}: published labels"] = effect(s[mask])
        labels[f"{name}: pre-snap pass-subtype mix"] = effect(s[mask], "state_mix_regret")
    labels["downs 1-3 run/pass: constant pass-subtype mix"] = effect(s[early], "constant_mix_regret")
    results["label_sensitivity"] = labels
    results["outcome_proxy"] = {
        "spread-informed nflverse WPA, all": effect(s.assign(dwp=s.vegas_dwp, wp=s.vegas_wp)),
        "spread-informed nflverse WPA, 2025": effect(s[y25].assign(dwp=s.vegas_dwp, wp=s.vegas_wp)),
        "spread-informed nflverse WPA, run/pass": effect(s[s.scrimmage].assign(dwp=s.vegas_dwp, wp=s.vegas_wp)),
    }
    results["agree"] = effect(s, "agree")
    # Placebo: the snap just before on the same drive, which the current call cannot change.
    prev = s[["game_id", "play_id", "fixed_drive", "posteam", "dwp"]].rename(
        columns={"play_id": "prev_snap_id", "dwp": "prev_dwp", "fixed_drive": "prev_drive", "posteam": "prev_team"})
    lag = s.merge(prev, on=["game_id", "prev_snap_id"], how="inner")
    lag = lag[lag.prev_drive.eq(lag.fixed_drive) & lag.prev_team.eq(lag.posteam)]
    results["placebo_adjacent_previous_snap"] = effect(lag.assign(dwp=lag.prev_dwp))
    d = s.sort_values(["game_id", "quarter", "clock", "play_id"], ascending=[True, True, False, True]) \
        .groupby(["game_id", "quarter", "posteam", "fixed_drive"], sort=False)
    drives = d.first()[["season", "wp", "value", "clock", "yardline_100", "down", "distance", "own", "opp",
                        "margin", "spread", "drive_end_wp"]]
    drives["regret"] = d.regret.mean()
    drives = drives.reset_index()
    results["drive"] = effect(drives.assign(dwp=drives.drive_end_wp - drives.wp))
    results["paired"] = paired(s)
    results["figure_bins"] = bins(s)
    (args.output / "summary.json").write_text(json.dumps(results, indent=2) + "\n")
    plot(results, args.output / "regret_vs_wp.png")
    print(json.dumps(results, indent=2))


def bins(s: pd.DataFrame) -> list[dict]:
    """Regret-bin effects relative to the zero-regret bin, estimated jointly with the state controls."""
    b = pd.cut(s.regret, list(EDGES), labels=list(BIN_LABELS))
    dummies = pd.get_dummies(b, drop_first=True, dtype=float)
    x = pd.concat([dummies, controls(s)], axis=1).to_numpy(float)
    beta, se = ols(s.dwp.to_numpy(float), x, s.game_id.to_numpy())
    g = s.groupby(b, observed=True).regret.agg(["size", "mean"])
    coef, half_width = np.r_[0, beta[: len(dummies.columns)]], np.r_[0, 1.96 * se[: len(dummies.columns)]]
    return [{"bin_pp": lab, "n": int(g.loc[lab, "size"]), "mean_regret_pp": 100 * float(g.loc[lab, "mean"]),
             "effect_pp": 100 * float(c), "ci_pp": [100 * float(c - h), 100 * float(c + h)],
             "one_for_one_pp": -100 * float(g.loc[lab, "mean"] - g["mean"].iloc[0])}
            for lab, c, h in zip(BIN_LABELS, coef, half_width, strict=True)]


def plot(results: dict, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    rows = results["figure_bins"]
    x = np.arange(len(rows))
    y = np.array([r["effect_pp"] for r in rows])
    lo, hi = np.array([r["ci_pp"] for r in rows]).T
    ref = np.array([r["one_for_one_pp"] for r in rows])
    r = results["main"]["all snaps"]
    ink, accent, muted = "#25344a", "#235789", "#8a94a3"
    plt.rcParams.update({"font.size": 12, "axes.spines.top": False, "axes.spines.right": False})
    fig, ax = plt.subplots(figsize=(9, 4.8), layout="constrained")
    ax.axhline(0, color=muted, linewidth=0.8)
    ax.scatter(x, ref, marker="_", s=500, linewidths=2, color=muted, zorder=2,
               label="One-for-one benchmark (not expected, see README)")
    ax.errorbar(x, y, yerr=[y - lo, hi - y], fmt="o", color=accent, elinewidth=1.4, capsize=0, markersize=8,
                zorder=3, label="Real plays, game-clustered 95% CI")
    ax.set_xticks(x, [f"{row['bin_pp']}\n{row['n']:,} plays" for row in rows], fontsize=10)
    ax.set_xlabel("Regret of the real call against half's equilibrium (WP points)", color=ink)
    ax.set_ylabel("nflverse WP change vs zero-regret plays,\nsame game state (points)", color=ink)
    ax.set_title(f"Each point of regret: {r['slope']:+.2f} [{r['ci'][0]:+.2f}, {r['ci'][1]:+.2f}] points of "
                 f"nflverse WP change", color=ink, fontsize=13, loc="left")
    ax.legend(frameon=False, loc="lower left", fontsize=10)
    ax.grid(axis="y", alpha=0.2)
    fig.savefig(path, dpi=160, facecolor="white")
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("stage", choices=("score", "table", "analyze"))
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
    {"score": score, "table": table, "analyze": analyze}[args.stage](args)


if __name__ == "__main__":
    main()
