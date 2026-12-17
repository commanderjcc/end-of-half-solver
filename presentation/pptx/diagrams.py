"""Matplotlib diagrams for slides 10 to 12 of the talk deck (empirical, lookahead-play, lookahead-drive).

The ball mixes on slide 10 and the numbers on slide 11 are illustrative. The bucket edges on
slide 10 are the real ones from football_transition.transition.empirical_policy.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Rectangle

INK, MUTED, RULE = "#1B1F24", "#5F6265", "#DCDDDC"
ORANGE, ORANGE_SOFT = "#BB5300", "#FBF0E8"
CALLS = {"run": "#007A5A", "screen": "#CC79A7", "short": "#0072B2", "deep": "#BB5300"}
FOURTH = {"go": INK, "punt": "#A7ADA8", "FG": "#E69F00"}
plt.rcParams.update({"font.family": "Arial", "font.size": 13})


def _canvas(w: float, h: float):
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    return fig, ax


def _save(fig, path: Path) -> Path:
    fig.savefig(path, dpi=300, transparent=True)
    plt.close(fig)
    return path


def _balls(mix: dict[str, float], n: int = 10) -> list[str]:
    """Largest-remainder rounding of a mix to n balls, in the mix's order."""
    raw = {k: v * n for k, v in mix.items()}
    counts = {k: int(v) for k, v in raw.items()}
    for k in sorted(raw, key=lambda k: raw[k] - counts[k], reverse=True)[: n - sum(counts.values())]:
        counts[k] += 1
    return [k for k in mix for _ in range(counts[k])]


def _box(ax, x, y, w, h, fc="white", ec=RULE, lw=1.2, r=0.06):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw))


def _arrow(ax, a, b, color=MUTED, lw=1.6, rad=0.0):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=14, color=color, lw=lw,
                                 connectionstyle=f"arc3,rad={rad}", shrinkA=0, shrinkB=0))


# ------------------------------------------------------------------ slide 10
# Illustrative call mixes (run, screen, short, deep) by down and the real distance buckets.
DISTANCES = ("≤1", "2–3", "4–6", "7–10", "11+")
CALL_MIX = {
    "1st": [(.70, .02, .20, .08), (.60, .04, .26, .10), (.50, .06, .30, .14), (.45, .08, .30, .17), (.30, .12, .38, .20)],
    "2nd": [(.65, .03, .22, .10), (.55, .05, .28, .12), (.45, .07, .33, .15), (.38, .10, .35, .17), (.25, .13, .40, .22)],
    "3rd": [(.60, .02, .30, .08), (.30, .05, .50, .15), (.12, .08, .60, .20), (.08, .10, .55, .27), (.10, .15, .45, .30)],
}
# Illustrative 4th-and-4-to-6 mixes (go, punt, FG) by the real 10-yard field buckets, own goal line on the left.
FIELD_MIX = [(.03, .97, 0), (.04, .96, 0), (.08, .92, 0), (.20, .75, .05),
             (.30, .25, .45), (.25, .02, .73), (.25, 0, .75), (.35, 0, .65)]


def empirical(path: Path) -> Path:
    W, H = 11.8, 4.05
    fig, ax = _canvas(W, H)
    r = 0.075

    # Left: downs 1 to 3, call mix by down and distance.
    ax.text(0.05, H - 0.2, "1st to 3rd down: the call depends on down and yards to go", fontsize=15,
            fontweight="bold", color=INK, va="center")
    x0, cw, ch, top = 0.75, 1.24, 0.82, H - 0.72
    for j, d in enumerate(DISTANCES):
        ax.text(x0 + j * cw + cw / 2 - 0.05, top, d, ha="center", va="center", color=MUTED, fontsize=13)
    ax.text(x0 + 2.5 * cw - 0.05, top + 0.27, "yards to go", ha="center", va="center", color=MUTED, fontsize=11)
    for i, (down, row) in enumerate(CALL_MIX.items()):
        y = top - 0.25 - (i + 1) * (ch + 0.08)
        ax.text(x0 - 0.12, y + ch / 2, down, ha="right", va="center", fontsize=14, fontweight="bold", color=INK)
        for j, mix in enumerate(row):
            bx = x0 + j * cw
            _box(ax, bx, y, cw - 0.1, ch, fc="#F5F7F4")
            for k, call in enumerate(_balls(dict(zip(CALLS, mix)))):
                cx = bx + 0.17 + (k % 5) * 0.2
                cy = y + ch - 0.24 - (k // 5) * 0.32
                ax.add_patch(Circle((cx, cy), r, fc=CALLS[call], ec="white", lw=0.6))

    # Right: 4th down, go / punt / FG by field bucket.
    fx0, fw, fy, fh = 7.15, 4.55, 0.95, 2.15
    ax.text(fx0, H - 0.2, "4th down: field position matters too", fontsize=15, fontweight="bold",
            color=INK, va="center")
    ax.text(fx0, H - 0.52, "4th and 4 to 6, by 10-yard band", fontsize=12, color=MUTED, va="center")
    bw = fw / 8
    for b, mix in enumerate(FIELD_MIX):
        bx = fx0 + b * bw
        ax.add_patch(Rectangle((bx, fy), bw, fh, fc="#3E8939" if b % 2 == 0 else "#357930", ec="none"))
        for k, call in enumerate(_balls(dict(zip(FOURTH, mix)))):
            cx = bx + bw / 2 + (-0.1 if k % 2 == 0 else 0.1)
            cy = fy + fh - 0.25 - (k // 2) * 0.4
            ax.add_patch(Circle((cx, cy), r, fc=FOURTH[call], ec="white", lw=0.6))
    for b in range(9):
        ax.plot([fx0 + b * bw] * 2, [fy, fy + fh], color="white", lw=1.6 if b in (0, 8) else 1.1)
    # Band edges sit on the 30, 40, 50, 40, 30, 20 and 10. The left band runs back to our goal line.
    for b, label in enumerate(["own 30", "40", "50", "40", "30", "20", "10"], start=1):
        ax.text(fx0 + b * bw, fy - 0.17, label, ha="center", va="center", fontsize=10.5, color=MUTED)
    ax.annotate("", xy=(fx0 + fw, fy - 0.42), xytext=(fx0, fy - 0.42),
                arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.2))
    ax.text(fx0 + fw / 2, fy - 0.6, "toward their end zone", ha="center", va="center", fontsize=10.5, color=MUTED)

    # Legend.
    lx = 0.75
    for name, c in [*CALLS.items(), (None, None), *FOURTH.items()]:
        if name is None:
            lx += 0.35
            continue
        ax.add_patch(Circle((lx, 0.2), r, fc=c, ec="white", lw=0.6))
        ax.text(lx + 0.13, 0.2, name, va="center", fontsize=12.5, color=INK)
        lx += 0.32 + 0.105 * len(name)
    ax.text(W - 0.05, 0.2, "mixes are illustrative", ha="right", va="center", fontsize=10.5, color=MUTED,
            style="italic")
    return _save(fig, path)


# ------------------------------------------------------------------ slide 11
OUTCOMES = [  # (outcome, probability, WP after), illustrative
    ("+6, in bounds, clock runs", .45, .31),
    ("+12, out of bounds", .15, .36),
    ("incomplete, clock stops", .32, .27),
    ("sack, −7", .05, .22),
    ("interception", .03, .05),
]


def lookahead_play(path: Path) -> Path:
    W, H = 11.8, 3.35
    fig, ax = _canvas(W, H)

    # 1. The 4x4 call game with one cell picked out.
    gx, gy, cell = 0.75, 0.45, 0.5
    ax.text(gx + 2 * cell, H - 0.2, "1. Every pair of calls", ha="center", va="center", fontsize=14,
            fontweight="bold", color=INK)
    for k, d in enumerate(("prev", "aggr", "man", "zone")):
        ax.text(gx + (k + 0.5) * cell, gy + 4 * cell + 0.15, d, ha="center", va="center", fontsize=10, color=MUTED)
    for k, o in enumerate(CALLS):
        ax.text(gx - 0.08, gy + (3.5 - k) * cell, o, ha="right", va="center", fontsize=10.5, color=CALLS[o],
                fontweight="bold")
        for m in range(4):
            hot = (k, m) == (2, 3)
            ax.add_patch(Rectangle((gx + m * cell, gy + (3 - k) * cell), cell, cell,
                                   fc=ORANGE_SOFT if hot else "white", ec=ORANGE if hot else RULE,
                                   lw=2.2 if hot else 1, zorder=3 if hot else 2))
    hot_xy = (gx + 4 * cell, gy + 1.5 * cell)

    # 2. Outcomes of short vs zone, each scored with the WP estimate.
    ox, ow = 3.85, 4.3
    ax.text(ox + ow / 2, H - 0.2, "2. Short vs zone: what can happen", ha="center", va="center", fontsize=14,
            fontweight="bold", color=INK)
    ax.text(ox + 2.95, H - 0.55, "chance", ha="center", va="center", fontsize=10.5, color=MUTED)
    ax.text(ox + 3.85, H - 0.55, "WP after", ha="center", va="center", fontsize=10.5, color=ORANGE)
    rows_top, rh = H - 0.85, 0.47
    for i, (label, p, wp) in enumerate(OUTCOMES):
        y = rows_top - i * rh
        _arrow(ax, (hot_xy[0] + 0.08, hot_xy[1]), (ox - 0.05, y), color=RULE, lw=1.1)
        _box(ax, ox, y - 0.18, ow, 0.36, fc="#F5F7F4", ec="none")
        ax.text(ox + 0.12, y, label, va="center", fontsize=12, color=INK)
        ax.text(ox + 2.95, y, f"{p:.0%}", ha="center", va="center", fontsize=12, color=INK)
        ax.text(ox + 3.85, y, f"{wp:.2f}", ha="center", va="center", fontsize=12, color=ORANGE, fontweight="bold")
    value = sum(p * wp for _, p, wp in OUTCOMES)

    # 3. Average back into the cell, then solve the game.
    ax_ = ox + ow + 0.3
    ax.text(ax_ + 1.6, H - 0.2, "3. Average, then solve", ha="center", va="center", fontsize=14,
            fontweight="bold", color=INK)
    _box(ax, ax_, 1.75, 3.2, 0.75, fc=ORANGE_SOFT, ec=ORANGE, lw=1.6)
    ax.text(ax_ + 1.6, 2.27, "short vs zone is worth", ha="center", va="center", fontsize=12, color=INK)
    ax.text(ax_ + 1.6, 1.95, f"{value:.2f} WP", ha="center", va="center", fontsize=16, color=ORANGE,
            fontweight="bold")
    _arrow(ax, (ox + ow + 0.05, 2.12), (ax_ - 0.05, 2.12), color=MUTED)
    _box(ax, ax_, 0.45, 3.2, 0.9, fc="white", ec=INK, lw=1.4)
    ax.text(ax_ + 1.6, 0.9, "Fill all 16 cells, solve the\n4×4 game, sample our call", ha="center",
            va="center", fontsize=12, color=INK, linespacing=1.4)
    _arrow(ax, (ax_ + 1.6, 1.72), (ax_ + 1.6, 1.38), color=MUTED)
    ax.text(W - 0.05, 0.12, "numbers are illustrative", ha="right", va="center", fontsize=10.5, color=MUTED,
            style="italic")
    return _save(fig, path)


# ------------------------------------------------------------------ slide 12
def lookahead_drive(path: Path) -> Path:
    W, H = 11.8, 3.25
    fig, ax = _canvas(W, H)
    x0, x1, n = 1.0, 9.7, 12
    xs = [x0 + (x1 - x0) * i / (n - 1) for i in range(n)]
    ys = [0.95, 1.3, 1.65, 2.0]
    current = 8

    # Possession changes: the base of the induction.
    _box(ax, 0.6, 2.45, W - 1.2, 0.68, fc=ORANGE_SOFT, ec=ORANGE, lw=1.6)
    ax.text(W / 2, 2.93, "The drive ends: touchdown, field goal, punt, turnover, or the clock hits 0:00",
            ha="center", va="center", fontsize=13.5, fontweight="bold", color=ORANGE)
    ax.text(W / 2, 2.63, "Score what follows with the WP leaf (at 0:00, the final result). We know these values before solving anything.",
            ha="center", va="center", fontsize=12, color=INK)

    for i, x in enumerate(xs):
        solved, hot = i > current, i == current
        for y in ys:
            ax.add_patch(Circle((x, y), 0.07 if not hot else 0.085,
                                fc=ORANGE if hot else INK if solved else RULE, ec="none", zorder=3))
    hx = xs[current]
    _box(ax, hx - 0.22, ys[0] - 0.22, 0.44, ys[-1] - ys[0] + 0.44, fc="none", ec=ORANGE, lw=1.8)
    # From the snap being solved: up to a possession change, or right to a later, solved snap.
    _arrow(ax, (hx, ys[-1] + 0.24), (hx, 2.42), color=ORANGE, lw=1.8)
    ax.text(hx - 0.12, 2.25, "drive ends", ha="right", va="center", fontsize=11.5, color=ORANGE)
    _arrow(ax, (hx + 0.24, 1.47), (xs[current + 1] - 0.12, 1.47), color=INK, lw=1.8)
    ax.text(xs[-1] + 0.25, 1.47, "drive continues:\nalready solved", ha="left", va="center", fontsize=11.5,
            color=INK, linespacing=1.15)

    ax.annotate("", xy=(x0 - 0.3, 0.45), xytext=(x1 + 0.3, 0.45),
                arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.3))
    ax.text(x0 - 0.3, 0.18, "2:00", ha="left", va="center", fontsize=11.5, color=MUTED)
    ax.text(x1 + 0.3, 0.18, "0:00", ha="right", va="center", fontsize=11.5, color=MUTED)
    ax.text((x0 + x1) / 2, 0.18, "solve backward, one clock second at a time", ha="center", va="center",
            fontsize=12, color=MUTED)
    return _save(fig, path)


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "build"
    out.mkdir(exist_ok=True)
    for f in (empirical, lookahead_play, lookahead_drive):
        print(f(out / f"{f.__name__}.png"))
