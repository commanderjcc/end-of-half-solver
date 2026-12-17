"""Build presentation/main.pptx, the talk deck with speaker notes.

Run from the repo root:
  uv run --no-project --with python-pptx --with pymupdf --with matplotlib python presentation/pptx/build_pptx.py

Inputs: figures/*.pdf (matplotlib vector figures, rasterized here at 300 dpi) and
pptx/graphics.pdf (TikZ diagrams and score strips, built from pptx/graphics.tex with
Tectonic when tectonic is on PATH or in ~/.local/bin). Backgrounds are drawn with
matplotlib into pptx/build/ (not committed). Numbers: see SOURCES.md.
"""
from __future__ import annotations

import shutil
import subprocess
from copy import deepcopy
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pymupdf
from matplotlib.patches import Ellipse, Polygon, Rectangle
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
PRES = HERE.parent
BUILD = HERE / "build"
BUILD.mkdir(exist_ok=True)

W, H = 13.333, 7.5
FONT, MONO = "Arial", "Courier New"

INK, MUTED, GREY = "1B1F24", "5F6265", "6B7075"
DKGREEN, GOOD, BLUE = "1B4A1E", "007A5A", "0072B2"
KERNTXT, GOODSOFT = "BB5300", "EEF3EA"
WHITE = "FFFFFF"
# Use quieter field markings and a separate, legible slide-number color.
FIELD_BASE, FIELD_ALT, FIELD_ENDZONE = "#203D24", "#223F26", "#16301A"
FIELD_MARK, SLIDE_NUMBER = "304F34", "91AE90"


# ------------------------------------------------------------------ assets
def tikz_pngs() -> list[Path]:
    tex = HERE / "graphics.tex"
    pdf = HERE / "graphics.pdf"
    tectonic = shutil.which("tectonic") or str(Path.home() / ".local/bin/tectonic")
    if Path(tectonic).exists():
        subprocess.run([tectonic, "-o", str(HERE), str(tex)], check=True, capture_output=True)
    doc = pymupdf.open(pdf)
    out = []
    for i, page in enumerate(doc):
        p = BUILD / f"g{i + 1:02d}.png"
        page.get_pixmap(dpi=300).save(p)
        out.append(p)
    return out


def figure_png(name: str) -> Path:
    p = BUILD / f"{name}.png"
    pymupdf.open(PRES / "figures" / f"{name}.pdf")[0].get_pixmap(dpi=300).save(p)
    return p


def _yard_numbers(ax, x0, x1, y, size, color, yd_per_in, flip=False, arrows=True):
    for n in range(1, 10):
        x = 10 + 10 * n
        if not x0 - 6 < x < x1 + 6:
            continue
        label = str(min(n, 10 - n) * 10)
        rot = 180 if flip else 0
        ax.text(x, y, f"{label[0]} {label[1]}", ha="center", va="center", fontsize=size,
                fontweight="bold", color=color, rotation=rot, family="DejaVu Sans")
        if arrows and n != 5:  # direction arrow points at the nearer goal line
            hy = size / 72 * yd_per_in  # glyph height in yards
            d = -1 if n < 5 else 1
            tip, base = x + d * hy * 1.55, x + d * hy * 1.2
            ay = y + hy * 0.22 * (1 if flip else -1) + (0 if flip else hy * 0.22)
            ax.add_patch(Polygon([[tip, ay], [base, ay + hy * 0.16], [base, ay - hy * 0.16]], color=color))


def field_background(center: float, path: Path, width_yd: float = 28.0) -> None:
    """Zoomed, dark field. x in yards from the back of the left end zone (goal lines at 10 and 110)."""
    fig = plt.figure(figsize=(W, H), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1])
    x0, x1 = center - width_yd / 2, center + width_yd / 2
    h = width_yd * H / W
    ax.set_xlim(x0, x1)
    ax.set_ylim(0, h)
    ax.axis("off")
    mark = "#" + FIELD_MARK
    ax.add_patch(Rectangle((x0 - 1, 0), width_yd + 2, h, color=FIELD_BASE))
    for s in range(10, 110, 10):
        ax.add_patch(Rectangle((s, 0), 5, h, color=FIELD_ALT))
    for ez in (0, 110):
        ax.add_patch(Rectangle((ez, 0), 10, h, color=FIELD_ENDZONE))
    for x in range(10, 115, 5):
        ax.plot([x, x], [0, h], color=mark, lw=4 if x in (10, 110) else 2.5, solid_capstyle="butt")
    ax.plot([120, 120], [0, h], color=mark, lw=2.5)
    _yard_numbers(ax, x0, x1, h * 0.10, 56, mark, width_yd / W)
    fig.savefig(path, dpi=200)
    plt.close(fig)


def title_background(path: Path) -> None:
    """Full field, bright as on the poster, no hash marks, midfield logo plate."""
    fig = plt.figure(figsize=(W, H), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 120)
    h = 120 * H / W
    ax.set_ylim(0, h)
    ax.axis("off")
    line, num = "#589454", "#63995F"
    ax.add_patch(Rectangle((0, 0), 120, h, color="#3E8939"))
    for s in range(10, 110, 10):
        ax.add_patch(Rectangle((s, 0), 5, h, color="#357930"))
    for ez in (0, 110):
        ax.add_patch(Rectangle((ez, 0), 10, h, color="#2F6B2B"))
    for x in range(10, 115, 5):
        ax.plot([x, x], [0, h], color=line, lw=3.2 if x in (10, 110) else 2.0)
    _yard_numbers(ax, 0, 120, h * 0.12, 30, num, 120 / W, arrows=False)
    _yard_numbers(ax, 0, 120, h * 0.88, 30, num, 120 / W, flip=True, arrows=False)
    ax.add_patch(Ellipse((60, h / 2), 74, 30, facecolor="#1B4A1E", edgecolor="white", lw=4, zorder=5))
    fig.savefig(path, dpi=200)
    plt.close(fig)


# ------------------------------------------------------------------ pptx helpers
def rgb(h: str) -> RGBColor:
    return RGBColor.from_string(h)


def add_rect(slide, x, y, w, h, fill, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = rgb(fill)
    s.line.fill.background()
    s.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = min(0.06, 0.12 / min(w, h))
    return s


def _runs(p, spec, size, color, bold=False):
    """spec: str or list of str / (text, dict(b=, c=, mono=, i=, size=)) runs."""
    if isinstance(spec, (str, tuple)):
        spec = [spec]
    previous_properties = None
    for item in spec:
        text, o = (item, {}) if isinstance(item, str) else item
        for i, line in enumerate(text.split("\v")):
            if i:
                # PowerPoint uses the break's font when sizing the line it ends.
                p._p.add_br().append(deepcopy(previous_properties))
            if line or previous_properties is None:
                r = p.add_run()
                r.text = line
                f = r.font
                f.name = MONO if o.get("mono") else FONT
                f.size = Pt(o.get("size", size))
                f.bold = o.get("b", bold)
                f.italic = o.get("i", False)
                f.color.rgb = rgb(o.get("c", color))
                previous_properties = r._r.get_or_add_rPr()


def add_text(slide, x, y, w, h, paras, size=16, color=INK, bold=False, align=PP_ALIGN.LEFT,
             anchor=MSO_ANCHOR.TOP, space=4):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for m in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, m, Inches(0.04))
    if isinstance(paras, str):
        paras = [paras]
    for i, spec in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space)
        _runs(p, spec, size, color, bold)
    return tb


def add_pic(slide, png, x, y, w=None, h=None):
    return slide.shapes.add_picture(str(png), Inches(x), Inches(y),
                                    Inches(w) if w else None, Inches(h) if h else None)


def pic_fit(slide, png, x, y, w, h):
    """Picture centred in the box (x, y, w, h), aspect kept."""
    import PIL.Image

    iw, ih = PIL.Image.open(png).size
    s = min(w / iw, h / ih)
    pw, ph = iw * s, ih * s
    return add_pic(slide, png, x + (w - pw) / 2, y + (h - ph) / 2, pw, ph)


def card(slide, x, y, w, h, header=None):
    """White card. With a header: dark-green strip. Returns the inner (x, y, w, h)."""
    add_rect(slide, x, y, w, h, WHITE, MSO_SHAPE.ROUNDED_RECTANGLE)
    pad = 0.15
    if header is None:
        return x + pad, y + pad, w - 2 * pad, h - 2 * pad
    hh = 0.42
    add_rect(slide, x, y, w, hh, DKGREEN, MSO_SHAPE.ROUNDED_RECTANGLE)
    add_rect(slide, x, y + hh / 2, w, hh / 2, DKGREEN)  # square off the strip's bottom
    add_text(slide, x + 0.1, y, w - 0.2, hh, [header], size=15, color=WHITE, bold=True,
             anchor=MSO_ANCHOR.MIDDLE)
    return x + pad, y + hh + 0.1, w - 2 * pad, h - hh - 0.1 - pad


def table(slide, x, y, w, rows, col_w, size=14, row_h=0.36, header=True, align=None,
          bold_cells=(), colors=None, first_col_mono=False, header_fill=GOODSOFT):
    """Native table. rows: list of lists of str or run specs. colors: {(r, c): hex}."""
    nr, nc = len(rows), len(rows[0])
    gt = slide.shapes.add_table(nr, nc, Inches(x), Inches(y), Inches(w), Inches(row_h * nr))
    t = gt.table
    tblPr = gt._element.graphic.graphicData.tbl.tblPr
    tblPr.set("bandRow", "0")
    tblPr.set("firstRow", "0")
    for j, cw in enumerate(col_w):
        t.columns[j].width = Inches(cw)
    for i in range(nr):
        t.rows[i].height = Inches(row_h)
        for j in range(nc):
            c = t.cell(i, j)
            c.fill.solid()
            c.fill.fore_color.rgb = rgb(header_fill if header and i == 0 else WHITE)
            c.margin_left = c.margin_right = Inches(0.06)
            c.margin_top = c.margin_bottom = Inches(0.02)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf = c.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            a = (align or ["l"] + ["r"] * (nc - 1))[j]
            p.alignment = {"l": PP_ALIGN.LEFT, "r": PP_ALIGN.RIGHT, "c": PP_ALIGN.CENTER}[a]
            spec = rows[i][j]
            col = (colors or {}).get((i, j), INK)
            bold = (header and i == 0) or (i, j) in bold_cells
            if first_col_mono and j == 0 and i > 0 and isinstance(spec, str):
                spec = [(spec, {"mono": True})]
            _runs(p, spec, size, col, bold)
    return gt


class Deck:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width = Inches(W)
        self.prs.slide_height = Inches(H)
        sz = self.prs.part._element.find(
            "{http://schemas.openxmlformats.org/presentationml/2006/main}sldSz")
        if "type" in sz.attrib:  # the default template says 4:3, this deck is 16:9 widescreen
            del sz.attrib["type"]
        self.layout = self.prs.slide_layouts[6]
        self.n = 0

    def slide(self, title, bg: Path, notes: str, number=True, hidden=False):
        s = self.prs.slides.add_slide(self.layout)
        self.n += 1
        if hidden:
            s._element.set("show", "0")
        add_pic(s, bg, 0, 0, W, H)
        if title is not None:
            add_rect(s, 0, 0, W, 0.9, DKGREEN)
            add_text(s, 0.5, 0, W - 1, 0.9, [title], size=28, color=WHITE, bold=True,
                     anchor=MSO_ANCHOR.MIDDLE)
        if number:
            add_text(s, W - 1.1, H - 0.55, 0.8, 0.4, [str(self.n)], size=16, color=SLIDE_NUMBER,
                     bold=True, align=PP_ALIGN.RIGHT)
        s.notes_slide.notes_text_frame.text = notes
        return s


def take(s, text, y=1.1):
    """Bold white takeaway aligned with the content cards."""
    return add_text(s, 0.6, y, 12.1, 0.5, text, size=19, color=WHITE, bold=True,
                    anchor=MSO_ANCHOR.MIDDLE)


def code(t):
    return (t, {"mono": True})


def fine(s, x, y, w, text, h=0.3, size=12, color=MUTED, align=PP_ALIGN.LEFT):
    return add_text(s, x, y, w, h, [text], size=size, color=color, align=align)


def half_planning_horizon(s):
    take(s, [["Other solvers stop when a possession ends and guess. ", code("half"), " plays the next one out."]])
    card(s, 0.6, 1.75, 12.1, 2.6, "How far each coach plans before it stops and scores the state")
    fine(s, 2.9, 2.25, 0.8, "now", align=PP_ALIGN.CENTER)
    fine(s, 9.4, 2.25, 1.6, "end of half", align=PP_ALIGN.CENTER)
    boundary = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(10.2), Inches(2.57),
                                      Inches(10.2), Inches(4.29))
    boundary.line.color.rgb = rgb("9AA19B")
    boundary.line.width = Pt(1.5)
    boundary.line.dash_style = MSO_LINE_DASH_STYLE.DASH

    offense, opponent = "2E6B33", "B9C2BA"
    for y, label, spans in [
        (2.62, "EPA one-snap", [(3.20, 0.75, "snap", offense)]),
        (3.22, "WP possession", [(3.20, 2.60, "our possession", offense)]),
        (3.82, [code("half")], [
            (3.23, 2.54, "ours", offense), (5.83, 1.94, "theirs", opponent),
            (7.83, 1.54, "ours", offense), (9.43, 0.74, "…", opponent),
        ]),
    ]:
        add_text(s, 0.75, y, 2.35, 0.42, [label], size=15, bold=True,
                 align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)
        for x, w, text, fill in spans:
            add_rect(s, x, y, w, 0.42, fill, MSO_SHAPE.ROUNDED_RECTANGLE)
            add_text(s, x, y, w, 0.42, text, size=13, color=WHITE if fill == offense else INK,
                     bold=True, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

    add_text(s, 4.03, 2.62, 8.52, 0.42, "margin + EP", size=14, bold=True, color=KERNTXT,
             anchor=MSO_ANCHOR.MIDDLE, space=0)
    add_text(s, 5.88, 3.22, 6.67, 0.42, "WP leaf guesses the rest", size=14, bold=True, color=KERNTXT,
             anchor=MSO_ANCHOR.MIDDLE, space=0)
    add_text(s, 10.28, 3.70, 2.27, 0.66, ["Q4: win, tie or loss", "Q2: halftime WP"],
             size=12, bold=True, color=DKGREEN, anchor=MSO_ANCHOR.MIDDLE, space=0)

    for x, title, paragraphs in [
        (0.6, "One game per score", [
            "Every margin within ±16 (Q4) or ±14 (Q2). Bigger margins are planned at the cap.",
            "In Q2 it also tracks who receives the second-half kickoff.",
        ]),
        (4.7, "Solved backward by the second", [
            "Every play takes at least a second, so the next snap and the opponent's next possession are already solved.",
            "Possession ends are valued by play, not by the leaf.",
        ]),
        (8.8, "Plays the equilibrium", [
            "Each snap is the 4×4 call game, solved exactly. Timeouts, tempo, tries and onside kicks use the same values.",
            "It assumes nothing about its opponent.",
        ]),
    ]:
        add_text(s, *card(s, x, 4.6, 3.9, 2.35, title), paragraphs, size=15, space=6)


# ------------------------------------------------------------------ deck
def build() -> Path:
    g = tikz_pngs()
    fig = {n: figure_png(n) for n in ("label_sources", "recovery_slopes", "easy_scorecard",
                                      "prevent_usage", "drill_q4_offense")}
    n_backgrounds = 24  # the reordered and new slides reuse the original field positions
    first, last = 20.0, 106.0  # field centre: own 10 to the far end zone
    bgs = []
    for k in range(n_backgrounds):
        c = min(last, first + (last - first) * k / 22)
        p = BUILD / f"bg{k + 2:02d}.png"
        field_background(c, p)
        bgs.append(p)
    tbg = BUILD / "bg01.png"
    title_background(tbg)
    bg = iter(bgs)
    d = Deck()

    # 1 title
    s = d.slide(None, tbg, NOTES[1], number=False)
    add_text(s, 2.2, 2.891, 8.93, 1.0, ["The Last Two Minutes"], size=50, color=WHITE, bold=True,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_text(s, 2.2, 3.72, 8.93, 0.5, ["as a game between two head coaches"], size=22,
             color="D3E3D2", align=PP_ALIGN.CENTER)
    add_text(s, 2.2, 4.28, 8.93, 0.333, ["Josh Christensen    December 10, 2026"], size=15,
             color="B9D1B7", align=PP_ALIGN.CENTER)

    # 2 baseball
    s = d.slide("Inspirations", next(bg), NOTES[2])
    card(s, 4.05, 1.257, 5.3, 5.5)
    add_pic(s, g[0], 4.1665, 1.717, w=5.0)

    # 3 problem
    s = d.slide("The End-of-Half Game", next(bg), NOTES[3])
    cx, cy, cw, ch = card(s, 0.6, 1.25, 3.9, 4.45, "Setup")
    add_text(s, cx, cy, cw, ch, [
        [("Players", {"b": True}), "\v  - Home team (random if neutral site)\v  - Away team"],
        [("State", {"b": True})],
        "  - clock\v  - score margin\v  - field position\v  - down and distance\v  - timeouts remaining",
        [("Payoffs", {"b": True})],
        "  - Zero-sum\vQ4: win = 1, tie = 0.5, loss = 0",
        "Q2: weighted by win probability",
    ], size=15)
    cx, cy, cw, ch = card(s, 4.8, 1.25, 7.9, 1.75, "Every snap, both coaches call")
    add_text(s, cx, cy, 1.1, ch, [[("Offense", {"b": True})], " ", [("Defense", {"b": True})]], size=16, space=2)
    add_text(s, cx + 1.1, cy, cw - 1.1, ch, [
        ["Run, screen, short, deep, ", ("(or kneel, spike, FG, punt)", {"c": MUTED})],
        "\vPrevent, aggressive, man, zone",
    ], size=16, space=2)
    cx, cy, cw, _ = card(s, 4.8, 3.2, 7.9, 1.15, "Every running-clock dead ball")
    add_text(s, cx, cy + 0.10, cw, 0.35, "Do you take a timeout? Or run hurry-up, normal, or drain", size=16)
    cx, cy, cw, _ = card(s, 4.8, 4.55, 7.9, 1.15, "Kicking")
    add_text(s, cx, cy + 0.09, cw, 0.35, "Kick the extra point or go for two? Standard kickoff or onside?", size=16)

    # 4 pipeline
    s = d.slide("Transition Model", next(bg), NOTES[4])
    cx, cy, cw, ch = card(s, 0.6, 1.4, 12.1, 4.4)
    pic_fit(s, g[1], cx, cy + 0.1, cw, 3.3)
    add_text(s, cx, cy + 3.5, cw, 0.5, [[("Blue", {"b": True, "c": BLUE}), ": rules and simple fitted models.   ",
                                          ("Orange", {"b": True, "c": KERNTXT}), ": the hard part."]],
             size=20, align=PP_ALIGN.CENTER)

    # 5 data
    s = d.slide("Inferred Calls", next(bg), NOTES[5])
    cx, cy, cw, ch = card(s, 0.6, 1.25, 7.3, 5.5)
    pic_fit(s, fig["label_sources"], cx, cy, cw, ch)
    add_text(s, 8.3, 1.6, 4.5, 4.0, [
        [("172,696", {"b": True}), " snaps from ", ("1,424", {"b": True}), " games, 2021 to 2025"],
        "Offense calls are easy to label.",
        ["Missing calls stay ", ("soft probabilities", {"b": True}), "."],
    ], size=22, color=WHITE, space=18)
    fine(s, 8.3, 5.2, 4.5, "Fit 2022 to 2023, validate 2024, test 2025", h=0.333, size=15, color="C9DCC8")

    # 6 kernel
    s = d.slide("Model Architecture", next(bg), NOTES[6])
    card(s, 0.6, 1.3, 12.1, 3.9)
    add_pic(s, g[2], 0.808, 1.456, w=11.684, h=3.588)
    take(s, "A hierarchical Bayesian ANOVA lets sparse call pairs borrow strength.", y=5.4)

    # 7 accuracy
    s = d.slide("Defense Labels Add Little", next(bg), NOTES[7])
    cx, cy, cw, ch = card(s, 0.6, 1.85, 6.2, 3.2, "Log score, nats per snap (higher is better)")
    table(s, cx, cy + 0.1, cw, [
        ["", "2024", "2025"],
        ["field position only", "−2.613", "−2.605"],
        ["+ offense call", "−2.321", "−2.346"],
        ["+ defense label (full)", "−2.317", "−2.341"],
        ["defense gain", "+0.004", "+0.005"],
    ], [3.3, 1.3, 1.3], size=16, row_h=0.46, bold_cells={(4, 0), (4, 1), (4, 2)},
        colors={(4, 1): KERNTXT, (4, 2): KERNTXT})
    cx, cy, cw, ch = card(s, 7.1, 1.85, 5.6, 4.9, "Soft labels recover 53 to 76%")
    pic_fit(s, fig["recovery_slopes"], cx, cy, cw, ch)

    # 8 calibration
    s = d.slide("Components Match Held-Out Rates", next(bg), NOTES[8], hidden=True)
    cx, cy, cw, ch = card(s, 0.6, 1.25, 8.2, 5.5)
    pic_fit(s, fig["easy_scorecard"], cx, cy, cw, ch)
    cx, cy, cw, ch = card(s, 9.1, 1.25, 3.6, 1.9, "Between-play clock")
    add_text(s, cx, cy, cw, ch, [[("CRPS ", {}), ("2.92 s", {"b": True, "c": KERNTXT})],
                                 [("vs 6.08 s for a 30-second placeholder", {"size": 14})]], size=20)

    # 9 simultaneous
    s = d.slide("Football is not Baseball", next(bg), NOTES[9])
    card(s, 1.833, 1.175, 9.699, 5.031)
    add_pic(s, g[3], 1.980, 1.325, w=9.373, h=4.850)

    # 10 size
    s = d.slide("Football has a lot of States", next(bg), NOTES[10])
    cx, cy, cw, ch = card(s, 0.6, 1.3, 12.1, 3.159)
    table(s, cx, cy, cw, [
        ["Baseball", "Football end of half"],
        ["discrete plate appearances", "continuous clock"],
        ["3 outs end a half-inning", "TD and try, FG, punt, turnover, kickoff or time"],
        ["substitutions, walks", "tempo and timeouts at running-clock dead balls, spikes, kneels, onside kicks, two-point tries"],
    ], [3.6, 8.2], size=17, row_h=0.72, align=["l", "l"])
    take(s, "One possession table: 127k states × 121 clock values", y=4.559)

    # 11 coaches (new)
    s = d.slide("The Coaches We Tested", next(bg), NOTES[11])
    cx, cy, cw, ch = card(s, 0.6, 1.1, 12.1, 5.95)
    asis = ("as ", {"c": MUTED}), code("half")
    hp = lambda t: [code("half"), t]
    table(s, cx, cy, cw, [
        ["Coach", "Plans over", "Maximizes", "Scores the cutoff with"],
        ["empirical", "none: fitted NFL call frequencies", "n/a", "none"],
        ["EPA one-snap", "the next snap", "EP", "margin + EP at next snap"],
        ["WP possession", "one possession", "WP", "WP leaf + kneel-out floor"],
        ["EPA possession", "one possession", "EP", "margin + EP at possession end"],
        ["MCTS, rollouts", "tree search in the simulator", "WP", "rollouts, then WP leaf"],
        ["MCTS-EPA", "tree search in the simulator", "EP", "margin + EP at new nodes"],
        [[code("half")], "the whole half, both teams", "WP", "Q4 result, Q2 halftime WP"],
        [[code("half_exploit")], hp(", best response to NFL calls"), "WP", list(asis)],
        ["no Prevent", hp(", planned without Prevent"), "WP", list(asis)],
        [[code("half_shrunk")], hp(", Prevent's laws shrunk"), "WP", list(asis)],
        [[code("half_robust")], hp(", offense ignores Prevent"), "WP", list(asis)],
        [[code("rl")], hp(" + learned offense overrides"), "WP", list(asis)],
    ], [2.25, 4.15, 1.45, 3.95], size=15, row_h=0.40, align=["l"] * 4,
        bold_cells={(i, 0) for i in range(1, 13)})
    fine(s, cx, cy + 13 * 0.40 + 0.12, cw,
         "WP = win probability. EP = expected points. The cutoff is where planning stops and the state is scored.",
         size=12)

    # Keep the original field artwork for reordered slides.
    backward_bg, lookahead_bg, leaf_bg, mcts_bg = (next(bg) for _ in range(4))

    # 12 MCTS
    s = d.slide("Tree Search Fell Short", mcts_bg, NOTES[15])
    take(s, [["Rollouts lost both. MCTS-EPA: no clear score gap vs NFL policy, a loss to ",
                                           code("half"), "."]])
    cx, cy, cw, ch = card(s, 0.6, 1.9, 12.1, 4.6)
    pic_fit(s, g[6], cx, cy, cw, 3.65)
    fine(s, cx, cy + 3.8, cw, "Final tournament, 60 scenarios × 2 reps per quarter. Arrow: CI runs below the axis.")

    # 13 possession vs empirical
    s = d.slide("Lookahead Beats NFL Habits", lookahead_bg, NOTES[13])
    take(s, "Solving one possession beats the default NFL distribution in simulation.")
    cx, cy, cw, ch = card(s, 0.6, 1.9, 12.1, 3.4)
    pic_fit(s, g[5], cx, cy, cw, 2.4)
    fine(s, cx, cy + 2.8, cw, "Large run: all 433 eligible 2024 starts × 24 reps.")

    # 14 leaf
    s = d.slide("The Leaf Misprices Close Leads", leaf_bg, NOTES[14])
    take(s, "A field goal beats a 2-point lead. The leaf still prices +2 almost like +3.")
    cx, cy, cw, ch = card(s, 0.6, 1.85, 7.0, 2.6, "Their ball at own 35, 1:00 left, 2 timeouts each")
    table(s, cx, cy + 0.1, cw, [
        ["win probability, %", "+1", "+2", "+3", "+4"],
        ["leaf + floor", "42.7", "67.6", "71.9", "78.3"],
        [[code("half")], "52.2", "52.3", "72.4", "80.6"],
    ], [2.7, 1.0, 1.0, 1.0, 1.0], size=17, row_h=0.5, bold_cells={(1, 2), (2, 3)},
        colors={(1, 2): KERNTXT, (2, 3): KERNTXT})
    cx, cy, cw, ch = card(s, 7.9, 1.85, 4.8, 2.6, "Kneel-out floor")
    add_text(s, cx, cy, cw, ch, [["The leaf never reaches 0 or 1. Even with the kneel-out floor, the leaf-based solver gave the trailing team up to ",
                                  ("20%", {"b": True}), " against an opponent who could kneel."]], size=16)

    # 15 backward
    s = d.slide("Solve Backward in Time", backward_bg, NOTES[12])
    card(s, 0.6, 1.25, 12.1, 4.45)
    add_pic(s, g[4], 0.938, 1.604, w=11.295, h=3.741)

    # 16 half's planning horizon
    s = d.slide([code("half"), " Plays Out Every Possession"], backward_bg, HALF_NOTES, number=False)
    half_planning_horizon(s)

    # 17 EPA
    s = d.slide("Expected Points Cost Q4 Wins", next(bg), NOTES[16])
    take(s, "Most Q4 points, but few kneels or clock drains with a lead.")
    cx, cy, cw, ch = card(s, 0.6, 1.85, 7.9, 3.25, "vs empirical")
    table(s, cx, cy + 0.1, cw, [
        ["", "Q2 score", "Q2 net pts", "Q4 score", "Q4 net pts"],
        ["EPA possession", "0.530", "+1.05", "0.540", "+1.34"],
        ["EPA one-snap", "0.527", "+0.89", "0.517", "+0.91"],
        ["WP possession", "0.537", "+1.04", "0.576", "+0.43"],
    ], [2.0, 1.4, 1.5, 1.3, 1.4], size=16, row_h=0.5, bold_cells={(1, 4), (3, 3)},
        colors={(3, 3): KERNTXT})
    fine(s, cx, cy + 2.2, cw, "EPA one-snap: final tournament. Others: large run.", size=12)
    cx, cy, cw, ch = card(s, 8.8, 1.85, 3.9, 3.25, ["Q4 vs ", code("half")])
    add_text(s, cx, cy, cw, ch, ["EPA possession scores", [("0.474", {"b": True}), " [0.453, 0.493]"],
                                 "while gaining 1.08 points per half.",
                                 [("Final tournament", {"size": 12, "c": MUTED})]], size=16)

    # 18 half
    s = d.slide([code("half"), " Holds Up Head to Head"], next(bg), NOTES[17])
    take(s, [["No tested coach clearly beats ", code("half"), " head to head."]])
    cx, cy, cw, ch = card(s, 0.6, 1.8, 12.1, 5.0)
    pic_fit(s, g[7], cx, cy, cw, 3.75)
    fine(s, cx, cy + 3.8, cw, ["Score vs the fitted NFL policy, 95% CI. Right: vs ", code("half"), ", a tie when the CI covers 0.50. Small: 0.494, a score loss under 0.01, no clear difference in net points."], size=12)
    fine(s, cx, cy + 4.08, cw, ["Large run: all 433 eligible 2024 starts × 24 reps. Final: 100 × 4 (MCTS 60 × 2). Both: vs empirical large, vs ", code("half"), " final."], size=12)
    fine(s, cx, cy + 4.36, cw, ["The edge over the NFL policy held in all 16 posterior kernel draws."], size=12, color=KERNTXT)

    # 19 half vs possession
    s = d.slide(["How ", code("half"), " and WP Possession Differ"], next(bg), NOTES[18], hidden=True)
    take(s, [["First Q4 offense calls seldom differ. In a separate Q4 sample, ",
                                        code("half"), " edged WP possession."]])
    cx, _, cw, _ = card(s, 0.6, 2.2, 5.9, 3.1, "Offense mix differs, 2024 draw")
    bar_x, bar_w = 1.62, 4.63
    for quarter, pct, y in (("Q2", 46, 3.0), ("Q4", 13, 3.65)):
        add_text(s, cx + 0.15, y, 0.63, 0.42, quarter, anchor=MSO_ANCHOR.MIDDLE)
        add_rect(s, bar_x, y, bar_w, 0.42, "DCDDDC")
        fill_w = bar_w * pct / 100
        add_rect(s, bar_x, y, fill_w, 0.42, KERNTXT)
        inside = pct == 46
        add_text(s, bar_x + (0.09 if inside else fill_w + 0.09), y, 0.82, 0.42,
                 f"{pct}%", color=WHITE if inside else KERNTXT, bold=True,
                 anchor=MSO_ANCHOR.MIDDLE)
    fine(s, cx, 4.52, cw, "2024 scenarios, total variation > 0.1", size=13, align=PP_ALIGN.CENTER)

    cx, _, cw, _ = card(s, 6.8, 2.2, 5.9, 3.1, "Either side differs at first snap")
    add_text(s, cx, 2.83, cw, 0.45, [[code("half"), " vs WP possession: ",
             ("0.507", {"b": True, "c": KERNTXT}), " [0.501, 0.512]"]], size=17, align=PP_ALIGN.CENTER)
    # Inches per unit of score, measured from the even-score reference.
    reference, scale = 7.78, 340
    lo, estimate, hi = (reference + (score - 0.50) * scale for score in (0.501, 0.507, 0.512))
    add_rect(s, reference - 0.0125, 3.43, 0.025, 0.55, MUTED)
    add_rect(s, lo, 3.69, hi - lo, 0.035, KERNTXT)
    for end in (lo, hi):
        add_rect(s, end - 0.0175, 3.63, 0.035, 0.155, KERNTXT)
    add_rect(s, estimate - 0.07, 3.6375, 0.14, 0.14, KERNTXT, MSO_SHAPE.OVAL)
    fine(s, reference - 0.35, 4.0, 0.7, "0.50", size=13, align=PP_ALIGN.CENTER)
    fine(s, cx, 4.52, cw,
         "Separate sample: 254 of 807 Q4 scenarios, 2022 to 2025 pools, 12 reps, both seats, 6,096 games",
         h=0.55, size=13, align=PP_ALIGN.CENTER)

    # 20 beat half
    s = d.slide(["Trying to Beat ", code("half")], next(bg), NOTES[19])
    take(s, [["Exploiting NFL habits gains a little. No variant clearly beats ", code("half"), " head to head."]])
    cx, cy, cw, ch = card(s, 0.6, 1.8, 12.1, 4.1)
    pic_fit(s, g[8], cx, cy, cw, 2.45)
    add_text(s, cx + 0.3, cy + 2.55, cw - 0.6, 1.9, [
        [("Exploit: ", {"b": True}), "0.548 vs the NFL policy in Q2, ", code("half"), " 0.543. Ties ", code("half"), " in both quarters."],
        [("No Prevent: ", {"b": True}), "a small Q2 loss to ", code("half"), ", a Q4 tie."],
        [code("rl"), (": ", {"b": True}), "one offensive RL update ties ", code("half"), " in both quarters."],
        [("Large run: all 433 eligible 2024 starts × 24 reps, same seeds for every coach.", {"size": 12, "c": MUTED})],
    ], size=15, space=3)

    # 21 drill
    s = d.slide("Down 3 Throws Short, Then Deep", next(bg), NOTES[20])
    take(s, [["Q4, 1st and 10 at own 25, offense 2, defense 3 timeouts. ", code("half"),
                                       "'s first call:"]])
    cx, cy, cw, ch = card(s, 0.6, 1.85, 12.1, 4.5)
    pic_fit(s, g[9], cx, cy + 0.1, cw, 3.4)
    add_text(s, cx, cy + 3.65, cw, 0.45, [["Every call is pure. Down 3 from 2:00, the drill is worth ",
                                           ("31.1%", {"b": True}), " to the offense."]], size=17, align=PP_ALIGN.CENTER)

    # 22 prevent
    s = d.slide("Prevent Is Worth Little", next(bg), NOTES[21], hidden=True)
    take(s, "Above NFL usage in every kernel draw, but the share itself is poorly pinned down.")
    cx, cy, cw, ch = card(s, 0.6, 1.8, 12.1, 3.05)
    pic_fit(s, g[10], cx, cy, cw, ch)
    cx, cy, cw, ch = card(s, 0.6, 5.05, 5.9, 1.75, "Mean value to the defense, WP points")
    add_text(s, cx, cy, cw, ch, [["fitted ", ("+0.15", {"b": True}), " (Q2), ", ("+0.35", {"b": True}), " (Q4)"],
                                 ["16 draws: at most ", ("0.38", {"b": True}), " (Q2), ", ("1.00", {"b": True}), " (Q4)"]],
             size=16, space=4)
    cx, cy, cw, ch = card(s, 6.8, 5.05, 5.9, 1.75, "Why the share moves")
    add_text(s, cx, cy, cw, ch, ["Prevent rests on 0.83% of training snaps.",
                                 [("Q4 labels need a lead and 25+ yards.", {"size": 12, "c": MUTED})]],
             size=16, space=4)

    # 23 passing
    s = d.slide("Deep Passes Trade Sacks for Gains", next(bg), NOTES[22], hidden=True)
    take(s, "Versus short passes, deep risks 15% sacks for nearly 3× the gains of 20+ yards.")
    cx, cy, cw, ch = card(s, 0.6, 1.8, 7.0, 4.95, "Fitted kernel vs Prevent, 1st and 10, own 25")
    table(s, cx, cy + 0.05, cw, [
        ["per call", "screen", "short", "deep"],
        ["yards", "6.2", "6.4", "6.6"],
        ["first down or TD", "24%", "27%", "30%"],
        ["gain 20+", "6.3%", "5.6%", "16.1%"],
        ["sack", "0.1%", "0.8%", "15.4%"],
        ["turnover", "2.0%", "3.4%", "4.6%"],
        ["incomplete", "19%", "36%", "35%"],
    ], [2.85, 1.3, 1.3, 1.25], size=16, row_h=0.48, bold_cells={(3, 3), (4, 3), (5, 1)},
        colors={(3, 3): KERNTXT, (5, 1): GOOD})
    fine(s, cx, cy + 3.55, cw, "Screen vs Prevent: only 13 weighted training snaps.", size=12)
    cx, cy, cw, ch = card(s, 7.9, 1.8, 4.8, 1.85, "Q2, 1:30 to 1:01 left")
    add_text(s, cx, cy, cw, ch, [[code("half"), " calls screens on ", ("26%", {"b": True}), " of snaps. NFL labels: 4%."]], size=16)
    cx, cy, cw, ch = card(s, 7.9, 3.85, 4.8, 1.85, "Q4, down 9+")
    add_text(s, cx, cy, cw, ch, [[code("half"), " throws deep on ", ("88%", {"b": True}), " of snaps. NFL labels: 31%."]], size=16)

    # 24 real games
    s = d.slide("A First Check on Real Games", next(bg), NOTES[23])
    take(s, [["Real calls that give up WP against ", code("half"), " go worse by nflverse's WP model."]])
    cx, cy, cw, ch = card(s, 0.6, 1.8, 7.4, 4.95, "nflverse WP change by regret, 20,521 real snaps")
    pic_fit(s, g[11], cx, cy, cw, ch)
    cx, cy, cw, ch = card(s, 8.3, 1.8, 4.4, 1.55, "Per WP point of regret")
    add_text(s, cx, cy, cw, ch, [[("0.47", {"b": True, "c": KERNTXT}), " [0.32, 0.62] smaller WP change"],
                                 [("2021 to 2025, last 2:00 of Q2 and Q4", {"size": 12, "c": MUTED})]], size=16, space=2)
    cx, cy, cw, ch = card(s, 8.3, 3.5, 4.4, 1.55, "Fourth Downs")
    add_text(s, cx, cy, cw, ch, ["11% of snaps, 50% of the measured association."], size=16)
    cx, cy, cw, ch = card(s, 8.3, 5.2, 4.4, 1.55, "Run vs pass: weak")
    add_text(s, cx, cy, cw, ch, [["explicit labels: ", ("−0.08", {"b": True}), " [−0.23, +0.08]"]], size=16)

    # 25 takeaways
    s = d.slide("Model the Late Clock", next(bg), NOTES[24])
    cx, cy, cw, ch = card(s, 0.6, 1.3, 12.1, 3.0)
    table(s, cx, cy, cw, [
        [("+4 to +8 pp", {"b": True, "c": KERNTXT}), [code("half"), " vs a fitted NFL policy in simulation. The edge holds in all 16 kernel draws."]],
        [("no clear gain", {"b": True, "c": MUTED}), ["for any tested coach head to head. Exploit, no Prevent and ", code("rl"), " tie on score at best."]],
        [("0.47", {"b": True}), ["smaller nflverse WP change per regret point. Fourth downs carry half the signal."]],
    ], [2.4, 9.4], size=17, row_h=0.85, header=False, align=["r", "l"])
    cx, cy, cw, ch = card(s, 0.6, 4.6, 12.1, 1.4, "Next: a clock-aware kernel")
    add_text(s, cx, cy, cw, ch, ["The kernel never sees the clock and misses 2 to 4 pp of incompletions in the last two minutes."], size=17)

    # 26 backup
    s = d.slide("WP Possession Drill (Backup)", next(bg), NOTES[25])
    cx, cy, cw, ch = card(s, 0.6, 1.25, 7.6, 5.5)
    pic_fit(s, fig["drill_q4_offense"], cx, cy, cw, ch)
    cx, cy, cw, ch = card(s, 8.5, 1.25, 4.2, 4.2, ["WP possession, not ", code("half")])
    add_text(s, cx, cy, cw, ch, [
        ["Q4, down 3, 1st and 10 at own 25, offense 2, defense 3 timeouts. Worth ", ("30.8%", {"b": True}), " from 2:00."],
        ["At every starting clock shown, the defense calls Prevent. Without Prevent the defense plays balanced man and the drill is worth ",
         ("32.9%", {"b": True}), "."],
    ], size=15, space=10)

    out = PRES / "main.pptx"
    d.prs.save(out)
    return out


HALF_NOTES = (
    "half is the coach the rest of the talk is about. The other solvers plan one possession and then ask the "
    "win-probability model who is ahead. half never asks. When a possession ends it plays the opponent's "
    "possession out, then ours again, all the way to the end of the half.\n\n"
    "How: one possession game for every score margin, plus or minus 16 in Q4 and 14 in Q2, with larger margins "
    "planned at the cap. In Q2 each table also knows who receives the second-half kickoff. All of them are "
    "solved together, backward one clock second at a time. A play takes at least one second, so when we solve "
    "second t, everything a snap can lead to is already known: the next snap, or the opponent's first down "
    "after a punt, turnover, kickoff or score.\n"
    "Each snap is the 4 by 4 call game, solved exactly, plus kneel, spike, field goal and punt. Timeouts, tempo, "
    "extra point or two and onside kicks are chosen from the same values. In Q4 the half ends in a win, tie or "
    "loss. In Q2 the only learned value left is halftime win probability, which prices the second-half kickoff.\n"
    "To play, half looks up the table for its margin and draws a call from the equilibrium mix. It assumes "
    "nothing about its opponent, so no opponent can do better against it than the game's value."
)


NOTES = {
    1: (
        "Two coaches call plays at the same time, and a simulator trained on NFL data plays out what happens next. "
        "What would each coach call if they could plan all the way to the end of the half?\n\n"
        "The end of a half as a game between two head coaches. Each one is trying to win, and chance is a play-by-"
        "play simulator I learned from NFL data. The question: what does solved coaching look like, and how much does"
        " it gain over what NFL coaches actually do?\n"
        "Headline: half, the coach no tested coach clearly beats head to head, against a fitted NFL policy on "
        "simulated 2024 situations. Half vs empirical scores Q2 0.543 [0.540, 0.546] and Q4 0.580 [0.570, 0.591]. "
        "Q2 is scored by modeled win probability at halftime. Q4 is scored 1 for a win, a "
        "half for a regulation tie. So 0.543 means about 4 points of win probability, 0.580 about 8. These are from "
        "the large run: all 433 eligible 2024 starts, 240 in Q2 and 193 in Q4, 24 reps, both seats, one seed. Coaches"
        " the large run did not include, MCTS, EPA one-snap and the Prevent-shrinking variants, keep their final "
        "tournament numbers: 100 scenarios per quarter, 4 reps, MCTS 60 scenarios and 2 reps.\n"
        "The fitted NFL policy (\"empirical\") plays observed call, tempo and timeout frequencies by situation. It "
        "never spikes, goes for two or kicks onside. Everything here is conditional on the fitted simulator."
    ),
    2: (
        "The idea comes from baseball. The batting manager moves first, the pitching manager responds, and a "
        "matchup model simulates the plate appearance.\n\n"
        "Credit: Will Melville, Tristan Mott and David Grimsman, with Christopher Archibald on the extensive-form "
        "paper and Caleb Bradshaw on the matchup paper. The game is stochastic, zero-sum, perfect information, "
        "utility 1 if the home team wins. Choices alternate: batter, then pitcher, then chance, which is the plate "
        "appearance.\n"
        "First paper: the game and the AI managers, with a matchup model at the chance nodes. Second paper: compares "
        "richer matchup models. In postseason simulations scaled to 162 games, a better matchup model is worth about "
        "one extra win. That assumes otherwise optimal play and treats the simulator as ground truth. Toy example: "
        "pinch hitting Sanchez (70% HR) for Thomas (30%) gives 0.7."
    ),
    3: (
        "The model tracks the clock, margin, field position, down and distance, timeouts, and who receives the "
        "second-half kickoff in Q2. In the fourth quarter we score a win, a tie worth half a win, or a loss, while in "
        "the second quarter we use win probability at the second-half kickoff. We start at the first snap with two "
        "minutes or less left.\n\n"
        "Kneel, spike, field goal and punt are calls the defense can't change. At a dead ball with the clock running,"
        " the offense decides on a timeout first, then the defense, then tempo."
    ),
    4: (
        "This is football-mdp. The kernel models yardage using only the two unobserved calls and field position. "
        "Down, distance, score and clock enter through the coaches' choices.\n\n"
        "Side models: field goals (logistic in distance), punts (a historical donor law, 8,261 punts), kickoffs "
        "including the 2025 dynamic rules and onside, Beta-Binomial tries, staged penalties, and a tempo-aware clock."
    ),
    5: (
        "We can infer defensive calls from personnel, formation and coverage. Prevent also depends on the "
        "late-half situation and how the defense lines up.\n\n"
        "nflverse play-by-play 2021 to 2025. Labels come from FTN charting, Big Data Bowl tracking and Next Gen "
        "Stats.\n"
        "Offense: a screen imputer, and short vs deep from a first-read depth model, which uses realized timing. "
        "Defense: a three-class imputer from personnel, formation and coverage. Prevent comes from late-half context "
        "plus alignment. I checked 40 selected plays on film: 82% precision, 74% recall."
    ),
    6: (
        "Some pairs of calls barely show up in the data. I fit them together so those sparse matchups can borrow "
        "information from the more common ones.\n\n"
        "Each play's result is one of five outcomes: ordinary, incomplete, sack, interception or lost fumble. Then "
        "the gain, then whether it reaches the goal line. Each snap adds weighted log-likelihoods over all 16 call "
        "pairs. The weight is the offense soft label times the defense soft label. Empty cells, like most of Prevent,"
        " shrink toward the main effects. That's regularization, not evidence. The touchdown tail is censored: a play"
        " scores when its gain reaches the goal line. Fit with NumPyro NUTS, 4 chains of 1,000 draws, no divergences."
    ),
    7: (
        "The offense labels explain more than the defense labels, although the offense labels use information from "
        "the play. In a simulated check, the defense labels recovered only part of the effect I planted.\n\n"
        "34,242 and 33,873 held-out snaps. The offense gain is optimistic, because short vs deep uses realized pass "
        "depth, a play outcome. The defense gain is small, but that is a statement about the inferred labels, not "
        "proof that defense calls don't matter. On the right: a simulated test. I plant a known defense effect, refit"
        " with soft labels, and the soft labels recover only 53 to 76% of it."
    ),
    8: (
        "The components mostly match the held-out rates. Late in the half, we predict too few incompletions, and in "
        "Q2 we also predict too few out-of-bounds plays.\n\n"
        "Blue and green are the simple components, orange is the kernel. The clock number is over all 2025 running- "
        "and ready-restart snaps.\n"
        "One known weakness: the kernel never sees the clock. In the last 2:00 it predicts 2 to 4 points too few "
        "incompletions, and in Q2 too few out-of-bounds plays. Those misses can make the simulated clock run a little "
        "long where hurry-up offenses play. I come back to this at the end."
    ),
    9: (
        "In football the coaches call at the same time, so neither sees the other's choice. We solve the four-by-four "
        "scrimmage game exactly and handle kneels, spikes, field goals and punts separately.\n\n"
        "If we wrote football as alternating nodes like baseball, one coach would get to see the other's call. The "
        "four scrimmage calls on each side form a zero-sum matrix game. The offense can also kneel, spike, kick a "
        "field goal or punt without depending on the defense's call."
    ),
    10: (
        "In baseball, the plate appearances come one at a time. In football, plays, timeouts and runoff all take "
        "time, so the solver needs to track the clock.\n\n"
        "Plays, timeouts and runoff all take random time, hence the 1-second grid. The 127k is per football "
        "possession table. The baseball paper gives no comparable count, so this is about why the clock multiplies "
        "states, not a size contest. The 121 is clock values, 0:00 through 2:00 on the 1-second grid. There's no "
        "overtime in this model, so a Q4 tie is worth a half. The original two-coach benchmark solved 182 of these "
        "tables, across margins and halftime receivers, in about 4 CPU-hours."
    ),
    11: (
        "These are the names on the next slides. WP means win probability, EP means expected points. Every coach "
        "plays the same simulator, and every table coach solves each snap's call matrix exactly.\n\n"
        "empirical: the fitted NFL policy. Observed calls, fourth-down choices, tempo and timeouts by situation. No "
        "planning.\n"
        "WP possession: exact backward induction over the current possession, maximizing win probability. When the "
        "possession ends it uses the learned win-probability leaf, with a kneel-out floor.\n"
        "EPA possession and EPA one-snap: the same solvers with points as the value, margin plus the possessing "
        "team's expected points. Possession plans to the end of the drive, one-snap scores the next snap. No win-"
        "probability leaf and no kneel-out floor. EPA possession scores the possession's end by margin plus EP, EPA "
        "one-snap scores the next snap the same way.\n"
        "MCTS, rollouts: tree search in the full simulator at decision time, 512 simulations and depth 80. New nodes "
        "are scored by a simple rollout policy, depth cutoffs by the win-probability leaf. MCTS-EPA: the same search "
        "scored by margin plus expected points, with UCB in place of Exp3.\n"
        "half: solves every margin's possession together, backward in time, and plays the opponent's possession out. "
        "In Q4 the half plays out to its result. In Q2 the leaf only values the second-half kickoff, so the cutoff is"
        " halftime win probability.\n"
        "half_exploit: half's tables, but its snap calls best-respond to the fitted NFL call mix.\n"
        "Prevent variants, all built on half: no Prevent (half_no_prevent) plans with three defensive calls for both "
        "sides and never calls Prevent itself, while its opponent, baseline half, keeps all four calls. half_shrunk "
        "moves Prevent's result, gain and sack laws halfway to the mean of the other three calls. half_robust plans "
        "its offense as if the defense had no Prevent, but its defense keeps the full tables.\n"
        "rl: half plus one round of learned overrides on offensive snap calls."
    ),
    12: (
        "We solve backward from the end, one second at a time. At each snap we solve the game between the two "
        "coaches using the values we already computed for later states.\n\n"
        "Approximations: a 1-second clock, yards to go capped at 20, margins capped at plus or minus 16 in Q4 and 14 "
        "in Q2. Penalties are simulated but not planned."
    ),
    13: (
        "Even solving just the current possession helps. In the simulator, that coach beats the fitted NFL policy "
        "in both quarters.\n\n"
        "WP possession solves the whole current possession and scores its end with the win-probability leaf. It's the"
        " football version of baseball's deeper AI managers. In simulation, against the fitted NFL policy, it scores "
        "0.537 in Q2 and 0.576 in Q4, and both intervals sit above 0.50. That is a claim about the fitted policy "
        "inside the fitted simulator, not about real NFL coaches. That row is the large run: all 433 eligible 2024 "
        "starts, 24 reps, both seats.\n"
        "In Q2, 0.55 is about 5 win-probability points above even. Score averages both seats. Q2 uses modeled win "
        "probability at halftime. Q4 scores a win as 1, a regulation tie as a half and a loss as 0. Bars show 95% "
        "scenario-bootstrap intervals with the same seeds in both seats. They are conditional on the fitted model: "
        "they don't include model uncertainty."
    ),
    14: (
        "A field goal beats a 1- or 2-point lead, only ties a 3-point lead, and leaves you behind at 4 or more. The "
        "leaf puts the big jump between +1 and +2. Playing the opponent's possession out, which is what half does, "
        "puts it at +3 where it belongs.\n\n"
        "The leaf itself is fine on average: 2025 holdout log loss 0.504 vs nflverse 0.501, and in the last 2:00, "
        "0.409 vs 0.413. The problem is using it as a terminal value inside a solver."
    ),
    15: (
        "Tree search with rollouts lost to both the fitted NFL policy and half. Using expected points in the search "
        "showed no clear score difference against the fitted NFL policy, and it still lost to half.\n\n"
        "MCTS searches the full simulator on demand. Random rollouts are noisy. MCTS-EPA changes two things: an "
        "expected-points frontier and UCB instead of Exp3. Both use 512 simulations per decision and depth 80 here. "
        "MCTS-EPA's score intervals against the fitted NFL policy cover 0.50 in both quarters. It lost both quarters "
        "to half. Baseball's rollout MCTS also failed to qualify. These rows are the final tournament, but MCTS is "
        "slow, so it played the first 60 of the same 100 scenarios, 2 reps each, so its intervals are wider. The "
        "arrow marks the rollout MCTS vs half Q4 interval running below the axis, to 0.344."
    ),
    16: (
        "The expected-points coach scores more points against half late in Q4 and still loses. It rarely kneels or "
        "drains the clock with a lead.\n\n"
        "In Q4 the EPA coach almost never kneels or drains the clock with a lead. Same solver, different payoff: "
        "margin plus expected points instead of win probability. Points are net points per half. EPA possession and "
        "WP possession rows are the large run. EPA one-snap was not in the large run, so its row is the final "
        "tournament, 100 scenarios times 4 reps. On the right, EPA possession against half in Q4, also the final "
        "tournament: it outscores half by 1.08 points per half and still loses, 0.474. In Q2 of the large run half "
        "itself nets +1.18 points, more than EPA possession's +1.05. Points and wins are not the same thing at the "
        "end of a game."
    ),
    17: (
        "No tested coach clearly beats half head to head. The version built to exploit the fitted NFL policy scores a "
        "little better against that policy and has a statistical tie on score with half.\n\n"
        "Two runs on this slide. The large run: all 433 eligible 2024 starts, 240 in Q2 and 193 in Q4, 24 reps, both "
        "seats, one seed for everyone, 207,840 games. It covers half, half_exploit and WP possession, and EPA "
        "possession against the NFL policy. The final tournament covers the rest: 100 scenarios per quarter, 4 reps, "
        "MCTS 60 scenarios and 2 reps. EPA possession's head to head with half is from the final tournament.\n"
        "half solves every margin's possession together, backward in time. A possession end hands the opponent its "
        "own solved series. No kneel-out floor needed, and in Q2 the leaf only values the second-half kickoff.\n"
        "Right side: each coach against half. half_exploit has a statistical tie on score with half in both quarters, "
        "Q2 0.498 [0.496, 0.500] and Q4 0.498 [0.493, 0.503]. WP possession loses Q2, 0.489. In Q4 it shows a small "
        "but detectable score loss with no clear difference in net points: 0.494 [0.490, 0.498], net points -0.01 "
        "[-0.05, +0.04]. The rest lose both quarters. So no tested coach clearly beats half head to head. That is the "
        "claim, not that half is the best coach on every measure.\n"
        "half_exploit has the highest scores against the fitted NFL policy, 0.548 and 0.582, because it is built to "
        "exploit exactly that policy. half scores 0.543 and 0.580. Don't rank coaches by tiny differences in the vs-"
        "empirical column.\n"
        "Kernel uncertainty: across 16 posterior worlds, the fitted policy retained its edge over the fixed fitted "
        "NFL policy. Every per-draw interval is above 0.50. Posterior-averaged score Q2 0.550 [0.543, 0.556], Q4 "
        "0.584 [0.564, 0.605], on the final tournament's scenarios. We detected no average gain from oracle re-"
        "planning."
    ),
    18: (
        "The two coaches seldom differ on their first offensive call in Q4. Where either side's calls do differ, half "
        "edges WP possession by a small margin.\n\n"
        "In the tournament scenarios their predicted values differ by 1.3 points on average. The left card is offense "
        "only, on the tournament's 2024 scenarios. The right card is a different sample: for a targeted run I took "
        "2022 to 2025 pools and kept the Q4 scenarios where either side's mix differs, offense or defense. Self-play "
        "gap, realized minus predicted value, is minus 0.026 plus or minus 0.030 in Q4, consistent with zero. Diluted "
        "over all Q4 scenarios the edge is about +0.002 in score, far inside a 100-scenario run's plus or minus "
        "0.012. That's why the 100-scenario tournament couldn't see it. The large run, all 193 Q4 starts times 24 "
        "reps, now detects a small Q4 score edge for half, 0.494 for possession, with no clear difference in net "
        "points. Source: PR 13."
    ),
    19: (
        "We tried exploiting NFL habits, taking away Prevent and learning offensive overrides. None of those "
        "variants clearly beats half head to head.\n\n"
        "All three rows are the large run: all 433 eligible 2024 starts times 24 reps, same seeds for every coach.\n"
        "half_exploit best-responds to the fitted NFL call mix. Against that policy it scores 0.548 in Q2 and 0.582 "
        "in Q4, slightly above half's 0.543 and 0.580. Head to head it has a statistical tie on score with half in "
        "both quarters: Q2 0.498 [0.496, 0.500], Q4 0.498 [0.493, 0.503]. On net points it shows a small Q2 loss, "
        "-0.08 [-0.13, -0.01], and a borderline Q4 one, -0.05 [-0.09, -0.001]. An earlier 4-rep draw showed a Q4 "
        "loss, 0.471. The larger run did not reproduce that Q4 loss. A separate paired run, all 2024 scenarios times "
        "12 reps, put its Q2 gain over half against the NFL policy at +0.8 points [+0.4, +1.2].\n"
        "half_no_prevent plans with three-call tables for both sides and never calls Prevent itself. Its opponent, "
        "baseline half, keeps all four calls. It loses Q2 to half, 0.496 [0.494, 0.498], with -0.12 net points. Q4 is "
        "a statistical tie on score, 0.498 [0.493, 0.502], with borderline points, about -0.04. It still beats the "
        "NFL policy, 0.545 and 0.575.\n"
        "half_shrunk moves Prevent's laws halfway to the other calls. It was not in the large run. In the final "
        "tournament draw it scored 0.503 [0.495, 0.510] in Q2 and 0.495 [0.479, 0.511] in Q4 vs half. Those were "
        "statistical ties on score. One full run (all scenarios times 6) showed a Q4 loss, 0.488 [0.480, 0.495].\n"
        "half_exploit plays the best pure call against the empirical policy's mix for that down and distance. Clock, "
        "tries and kickoffs stay half's. The exploited model is fit on 2021 to 2023 and the opponent plays 2024.\n"
        "rl: one round of approximate policy iteration on top of half. Against a fixed empirical opponent, half plays"
        " every snap except one random offensive snap per game. That gives Monte Carlo returns from the full "
        "simulator, penalties included, no caps, on real 2021 to 2023 starts: 437k games, 264,170 samples. Five "
        "bagged gradient-boosted models fit the gap between the return and half's planned value. rl leaves half's "
        "call only when all five agree another call is better by more than a margin of 0.01.\n"
        "In the large run rl has a statistical tie on score with half: Q2 0.500 [0.500, 0.500], Q4 0.498 [0.496, "
        "0.501]. The model was trained with tables planned to 10 yards to go. Here it scores decisions from the "
        "20-yard planner, like the other half-based coaches. Its own earlier evaluation used a different protocol and "
        "also found a statistical tie on score.\n"
        "What the Q model learned: half underrates its own win probability against empirical by 3.3 points, about the"
        " same for every action. The action-specific signal cuts held-out error only 3%. Caveat: this is one "
        "improvement step against a fixed training opponent, offensive snap calls only. It does not show the "
        "planner's shortcuts cost little in general."
    ),
    20: (
        "Down three, half opens with a short pass when there's more time and switches to deep as the clock runs "
        "down. These are the best first calls at each starting clock.\n\n"
        "All of these are 100% calls, no mixing. Under the possession solver the same drill is worth 30.8%, with the "
        "same first call. The possession solver's curve is in the backup slide. Source: "
        "reports/insights/summary.json, first_and_ten_own_25_timeouts_2_3. The 31.1% is from PR 13."
    ),
    21: (
        "The solver calls Prevent more often than the NFL labels suggest, and that frequency varies widely across "
        "plausible models. On average, having Prevent available is worth little.\n\n"
        "This slide changed after the kernel-uncertainty run. With the fitted kernel, half calls Prevent on 59.6% of "
        "scrimmage snaps in Q2 and 68.1% in Q4, on matched 2025 run and dropback states. NFL labels on the same "
        "states: 3.2% and 5.6%. But that share is not robust. Across 16 posterior kernel draws the selected "
        "equilibrium's mean share runs from 16% to 91% in Q2 and 12% to 89% in Q4. In every draw it is still above "
        "the NFL labels' 3 to 6%.\n"
        "Prevent's selected equilibrium share varied widely. Its mean value over the sampled 2025 states stayed below"
        " 0.4 WP points in Q2 and 1.0 in Q4. With the fitted kernel the values are +0.15 and +0.35. These are "
        "averages over states, not bounds for each state. Draws that call Prevent more are the draws where it is "
        "worth more.\n"
        "Why it moves: Prevent rests on 0.83% of training snaps, 579 of 69,545 weighted snaps, and 14 of 28 cells are"
        " empty. A review re-solved four draws and found equilibrium selection moves the share by at most about 1 "
        "point, so the swing is real sensitivity to the Prevent parameters, not a tie-break.\n"
        "NFL label rule: last 2:00, Q2 at least 35 yards to goal, Q4 at least 25 yards and the defense leads. So the "
        "label is confounded with late-half offense. With the fitted kernel, usage rises as the clock runs down: Q4 "
        "final 30 s, 77% vs 21% in labels. And from the beat-half slide: removing Prevent costs half a small amount "
        "in Q2 and nothing detectable in Q4."
    ),
    22: (
        "Against Prevent, deep passes get more big gains and take more sacks. Screens give up fewer turnovers.\n\n"
        "Source: reports/insights/summary.json. Yards exclude turnover returns, play shares use soft labels. Against "
        "Prevent, screens give fewer turnovers and deep passes give more 20-yard gains. Deep beating short for 10+ "
        "yards against Prevent holds across priors and labelings, that's on the poster.\n"
        "Other solver habits from the possession tournament: spikes (0.29 per Q2 half, 0.17 Q4) and two-point tries "
        "(0.13, 0.09) that the fitted NFL policy never makes. Under half, going for two when up 1 after a late TD "
        "from down 5 is worth +8.3 WP points over the PAT (possession solver: -9.4), because a conversion forces a "
        "field goal just to tie."
    ),
    23: (
        "Real calls that give up more win probability against half are associated with worse results by nflverse's "
        "model. About half of that signal comes from fourth downs.\n\n"
        "This is the football version of the baseball paper's real-game check. Take every real end-of-half snap from "
        "2021 to 2025 that the solver can score, 20,521 snaps from 1,288 games. 2021 to 2024 overlap the seasons the "
        "kernel (2022 to 2023) and the win-probability leaf (2021 to 2024) were fit on. 2025 alone, all calls, gives "
        "a similar slope, 0.49 [0.26, 0.72], though its labels come from the same pipeline. For each one, regret is the win "
        "probability the real call gives up against half's equilibrium. The outcome is nflverse's WP change on that "
        "play, a model, not ground truth.\n"
        "Each WP point of regret is associated with a 0.47 [0.32, 0.62]-point smaller nflverse WP change, controlling"
        " for the pre-snap state, with game-clustered intervals. That is an association, not a causal effect. A one-"
        "for-one slope is not expected, because nflverse values the next state under historical play, not half's "
        "optimized play to the end of the half.\n"
        "Fourth downs are 11% of snaps and carry half the residual covariance. The only scored clock calls are kneels "
        "and spikes, and kneels carry about 5%. For run and pass call types the evidence is weak and depends on how "
        "labels are built. With explicitly charted labels only, scrimmage plays give -0.075 [-0.227, +0.077].\n"
        "The baseball-style whole-game test is only suggestive: the team whose Q4 calls were closer to half won 54.1%"
        " [49.6, 58.4] of 492 games, p = 0.08. So this does not show that following half wins more games. It says the"
        " solver's game-management advice carries signal against nflverse's WP model, which shares the state inputs "
        "but was fit independently of the solver."
    ),
    24: (
        "In simulation, half beats the fitted NFL policy, and no tested coach clearly beats half head to head. In "
        "real games, calls with more regret go worse by nflverse's model. About half of that signal comes from fourth "
        "downs.\n\n"
        "The measured benchmark: half scores 0.543 in Q2 and 0.580 in Q4 against the fitted NFL policy in the large "
        "run, about 4 to 8 points. Across 16 posterior kernel draws the edge held, and no tested coach clearly beats "
        "it head to head. Exploit, no Prevent and rl have statistical ties on score at best. WP possession has a "
        "small Q4 score loss. On real games, regret against half goes with worse plays by nflverse's WP model, with "
        "half the measured association coming from fourth downs.\n"
        "The one next step: model the late clock, because that is where the kernel is weakest and where hurry-up "
        "offenses live. After that: test whether half adds signal beyond simple late-game rules of thumb on real "
        "games, and plan over posterior kernel draws instead of one fitted kernel, since Prevent depends on the draw."
        " The big caveat throughout: everything is conditional on the fitted simulator, and the defense effects in "
        "that simulator are weakly identified."
    ),
    25: (
        "The possession solver also switches from short to deep as time runs out. In this drill it faces Prevent "
        "at every starting clock.\n\n"
        "These are fixed first-and-10 states, one per starting clock in 5-second steps, not a played-out drive. At "
        "every starting clock shown, the defense calls Prevent. The switch from short to deep comes near 1:15. "
        "Without Prevent the offense's plan barely moves. Source: possession-solver tables, "
        "reports/strategy_maps.json. The offense call is pure at every clock shown."
    ),
}


if __name__ == "__main__":
    print(build())
