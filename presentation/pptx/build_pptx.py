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
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION, XL_MARKER_STYLE
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

import diagrams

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
# Use quieter field markings.
FIELD_BASE, FIELD_ALT, FIELD_ENDZONE = "#203D24", "#223F26", "#16301A"
FIELD_MARK = "304F34"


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

    def slide(self, title, bg: Path, notes: str, hidden=False, background_y=0):
        s = self.prs.slides.add_slide(self.layout)
        if hidden:
            s._element.set("show", "0")
        add_pic(s, bg, 0, background_y, W, H)
        if title is not None:
            add_rect(s, 0, 0, W, 0.9, DKGREEN)
            add_text(s, 0.5, 0, W - 1, 0.9, [title], size=28, color=WHITE, bold=True,
                     anchor=MSO_ANCHOR.MIDDLE)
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


def score_bug(s, x, y, *, ball, down, spot, quarter=None, clock=None, our_to=None, their_to=None, extra=None):
    """TV-style score bug that sets the scene: teams with timeouts left, possession, clock, down and spot."""
    h, x0 = 0.5, x
    dark, pip_on, pip_off = "111418", "F2C14E", "3A4048"

    def seg(w, fill, text, color=WHITE, size=16, bold=True, mono=False):
        nonlocal x
        add_rect(s, x, y, w, h, fill)
        add_text(s, x, y, w, h, [[(text, {"mono": mono})]], size=size, color=color, bold=bold,
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, space=0)
        x += w

    for team, fill, timeouts in (("US", DKGREEN, our_to), ("THEM", "4A5058", their_to)):
        w = 1.25
        add_rect(s, x, y, w, h, fill)
        has_ball = ball == team
        add_text(s, x + 0.1, y, w, h * 0.7 if timeouts is not None else h, [team], size=15, color=WHITE,
                 bold=True, anchor=MSO_ANCHOR.MIDDLE, space=0)
        if has_ball:  # a football marks possession
            add_rect(s, x + w - 0.36, y + 0.12, 0.24, 0.14, "8B5A2B", MSO_SHAPE.OVAL)
        if timeouts is not None:
            for k in range(3):
                add_rect(s, x + 0.14 + k * 0.3, y + h - 0.13, 0.24, 0.06, pip_on if k < timeouts else pip_off)
        x += w
    if quarter:
        seg(0.7, dark, quarter)
    if clock:
        seg(0.95, dark, clock, color="F2C14E")
    seg(1.45, "E8EBE7", down, color=INK)
    seg(1.6, WHITE, spot, color=INK, bold=False)
    if extra:
        seg(1.9, KERNTXT, extra)
    return x0, x


def wp_chart(s, x, y, w, h, with_half: bool):
    """Q4 WP at a possession change by our lead, from the leaf alone or also from half (PR #13)."""
    data = CategoryChartData()
    data.categories = ["up 1", "up 2", "up 3", "up 4"]
    data.add_series("lookahead-drive leaf", (0.427, 0.676, 0.719, 0.783))
    if with_half:
        data.add_series("half", (0.522, 0.523, 0.724, 0.806))
    chart = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, Inches(x), Inches(y), Inches(w), Inches(h), data).chart
    chart.font.name, chart.font.size, chart.font.color.rgb = FONT, Pt(16), rgb(INK)
    va = chart.value_axis
    va.minimum_scale, va.maximum_scale, va.major_unit = 0.3, 0.9, 0.1
    va.tick_labels.number_format, va.tick_labels.number_format_is_linked = "0%", False
    va.major_gridlines.format.line.color.rgb = rgb("E3E5E3")
    va.format.line.fill.background()
    va.has_title = True
    va.axis_title.text_frame.text = "our win probability"
    va.axis_title.text_frame.paragraphs[0].runs[0].font.size = Pt(14)
    va.axis_title.text_frame.paragraphs[0].runs[0].font.bold = False
    chart.category_axis.format.line.color.rgb = rgb("9AA19B")
    chart.category_axis.tick_labels.font.size = Pt(17)
    chart.category_axis.tick_labels.font.bold = True
    chart.has_title = False
    chart.has_legend = True
    chart.legend.position, chart.legend.include_in_layout = XL_LEGEND_POSITION.BOTTOM, False
    chart.legend.font.size = Pt(15)
    for series, color in zip(chart.plots[0].series, (BLUE, KERNTXT)):
        series.smooth = False
        line = series.format.line
        line.color.rgb, line.width = rgb(color), Pt(4)
        series.marker.style, series.marker.size = XL_MARKER_STYLE.CIRCLE, 11
        series.marker.format.fill.solid()
        series.marker.format.fill.fore_color.rgb = rgb(color)
        series.marker.format.line.color.rgb = rgb(WHITE)
        labels = series.data_labels
        labels.show_value = True
        labels.number_format, labels.number_format_is_linked = "0.0%", False
        labels.position = XL_LABEL_POSITION.BELOW if with_half and color == BLUE else XL_LABEL_POSITION.ABOVE
        labels.font.size, labels.font.bold = Pt(15), True
        labels.font.color.rgb = rgb(color)
    return chart


def half_planning_horizon(s):
    take(s, [["After a punt, ", code("half"), " solves the drive that starts where the punt lands."]])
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
        (2.85, [code("lookahead-drive")], [(3.20, 2.60, "our possession", offense)]),
        (3.62, [code("half")], [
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

    add_text(s, 5.88, 2.85, 6.67, 0.42, "estimated win probability", size=14, bold=True, color=KERNTXT,
             anchor=MSO_ANCHOR.MIDDLE, space=0)
    add_text(s, 10.28, 3.5, 2.27, 0.66, ["Q4: win, tie or loss", "Q2: halftime WP"],
             size=12, bold=True, color=DKGREEN, anchor=MSO_ANCHOR.MIDDLE, space=0)

    for x, title, paragraphs in [
        (0.6, "One game per score", [
            "Every margin within ±16 (Q4) or ±14 (Q2). Bigger margins are planned at the cap.",
            "In Q2 it also tracks who receives the second-half kickoff.",
        ]),
        (4.7, "Solved backward by the second", [
            "Every play takes at least a second, so the next snap and the opponent's next possession are already solved.",
            "A turnover sends us to the other team’s table.",
        ]),
        (8.8, "Plays the equilibrium", [
            "Each snap is the 4×4 call game, solved exactly. Timeouts, tempo, tries and onside kicks use the same values.",
            "The opponent can choose its best reply.",
        ]),
    ]:
        add_text(s, *card(s, x, 4.6, 3.9, 2.35, title), paragraphs, size=15, space=6)


# ------------------------------------------------------------------ deck
def build() -> Path:
    g = tikz_pngs()
    fig = {n: figure_png(n) for n in ("label_sources", "recovery_slopes", "easy_scorecard")}
    dia = {f.__name__: f(BUILD / f"{f.__name__}.png")
           for f in (diagrams.empirical, diagrams.lookahead_play, diagrams.lookahead_drive)}
    n_backgrounds = 24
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
    s = d.slide(None, tbg, NOTES[1])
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
    take(s, "The hierarchical Bayesian ANOVA model helps deal with call sparsity", y=5.4)

    # Keep the original field positions when moving the defense labels slide.
    defense_labels_bg = next(bg)

    # 7 calibration
    s = d.slide("Components Match Held-Out Rates", next(bg), NOTES[7], hidden=True)
    cx, cy, cw, ch = card(s, 0.6, 1.25, 8.2, 5.5)
    pic_fit(s, fig["easy_scorecard"], cx, cy, cw, ch)
    cx, cy, cw, ch = card(s, 9.1, 1.25, 3.6, 1.9, "Between-play clock")
    add_text(s, cx, cy, cw, ch, [[("CRPS ", {}), ("2.92 s", {"b": True, "c": KERNTXT})],
                                 [("vs 6.08 s for a 30-second placeholder", {"size": 14})]], size=20)

    # 8 simultaneous
    s = d.slide("Football is not Baseball", next(bg), NOTES[8])
    card(s, 1.833, 1.175, 9.699, 5.031)
    add_pic(s, g[3], 1.980, 1.325, w=9.373, h=4.850)

    # 9 size
    s = d.slide("Football has a lot of States", next(bg), NOTES[9])
    cx, cy, cw, ch = card(s, 0.6, 1.3, 12.1, 3.159)
    table(s, cx, cy, cw, [
        ["Baseball", "Football end of half"],
        ["discrete plate appearances", "continuous clock"],
        ["3 outs end a half-inning", "TD and try, FG, punt, turnover, kickoff or time"],
        ["substitutions, walks", "tempo and timeouts at running-clock dead balls, spikes, kneels, onside kicks, two-point tries"],
    ], [3.6, 8.2], size=17, row_h=0.72, align=["l", "l"])
    take(s, "One possession table: 127k states × 121 clock values", y=4.559)

    # 10 empirical
    s = d.slide(["The Baseline Coach: ", code("empirical")], next(bg), NOTES[10], background_y=0.2014)
    take(s, "Sample a call from what NFL teams called in the same bucket.")
    cx, cy, cw, ch = card(s, 0.6, 1.75, 12.1, 4.45)
    pic_fit(s, dia["empirical"], cx, cy, cw, ch)
    take(s, "Score and clock never change the call. They only set tempo and timeouts.", y=6.35)

    # 11 one-play lookahead
    s = d.slide([code("lookahead-play"), ": Look One Play Ahead"], next(bg), NOTES[11])
    take(s, "For each pair of calls, we ask how likely we are to win after the next play.")
    cx, cy, cw, ch = card(s, 0.6, 1.75, 12.1, 3.75)
    pic_fit(s, dia["lookahead_play"], cx, cy, cw, ch)
    add_text(s, *card(s, 0.6, 5.7, 12.1, 1.3, "Where the WP comes from"),
             ["A fitted win probability (WP) model scores each outcome from the score, field position, clock and timeouts."], size=18)

    # 12 Then We Planned the Whole Drive
    s = d.slide([code("lookahead-drive"), ": Plan the Whole Drive"], next(bg), NOTES[12])
    take(s, "Backward induction from every change of possession to the current snap.")
    cx, cy, cw, ch = card(s, 0.6, 1.75, 12.1, 3.55)
    pic_fit(s, dia["lookahead_drive"], cx, cy, cw, ch)
    add_text(s, *card(s, 0.6, 5.5, 12.1, 1.45, "When the ball changes hands"),
             ["We only estimate win probability where the drive ends. That estimate is the leaf. Every snap before it is solved exactly."], size=18)

    # 13 one-play and drive results
    s = d.slide(["Looking Ahead Beat ", code("empirical")], next(bg), NOTES[13])
    cx, cy, cw, ch = card(s, 0.6, 1.85, 12.1, 3.1)
    pic_fit(s, g[5], cx, cy, cw, 2.4)
    fine(s, cx, cy + 2.45, cw, "100 starts per quarter, 4 repetitions in both roles. Bars show 95% confidence intervals. An even matchup scores 0.50.")

    # 14 tree-search results
    s = d.slide("Tree Search Found No Clear Edge", next(bg), NOTES[14])
    card(s, 0.6, 1.85, 12.1, 3.1)
    add_pic(s, g[6], 0.6357, 1.9653, w=12.0039, h=2.5903)
    fine(s, 0.75, 4.5556, 11.8, "60 starts per quarter, 2 repetitions in both roles. Bars show 95% confidence intervals. An even matchup scores 0.50.")

    # 15 How Much Is a Two-Point Lead Worth?
    s = d.slide("The Fitted Estimate Overvalues a Two-Point Lead", next(bg), NOTES[15])
    score_bug(s, 0.6, 1.1, ball="THEM", quarter="Q4", clock="1:00", our_to=2, their_to=2,
              down="1st & 10", spot="their 35")
    cx, cy, cw, ch = card(s, 0.6, 1.85, 12.1, 4.3)
    wp_chart(s, cx, cy, cw, ch, with_half=False)
    take(s, "Up 1 to up 2 adds 25 points of WP, yet a field goal still beats us either way.", y=6.35)

    # 16 planning horizon
    s = d.slide([code("half"), " Plans Until the Clock Runs Out"], next(bg), NOTES[16])
    half_planning_horizon(s)

    # 17 A Three-Point Lead Changes the Game
    s = d.slide([code("half"), " Puts the Jump at a Three-Point Lead"], next(bg), NOTES[17])
    score_bug(s, 0.6, 1.1, ball="THEM", quarter="Q4", clock="1:00", our_to=2, their_to=2,
              down="1st & 10", spot="their 35")
    cx, cy, cw, ch = card(s, 0.6, 1.85, 12.1, 4.3)
    wp_chart(s, cx, cy, cw, ch, with_half=True)
    take(s, "Up one or two, a field goal beats us. Up three, it only ties.", y=6.35)

    # 18 split clocks and full-game results
    s = d.slide(["Can We Beat ", code("half"), "?"], next(bg), NOTES[18])
    add_text(s, *card(s, 0.6, 1.85, 5.9, 2.2, "Split the clock model by quarter"),
             [["We fitted play duration and out-of-bounds rates separately for Q2 and Q4. Against ", code("half"), ", ",
               code("half_quarter_clock"), " scored 0.501 in Q2 and 0.498 in Q4."]], size=18)
    add_text(s, *card(s, 6.8, 1.85, 5.9, 2.2, "Plan all four quarters"),
             [[code("game"), " plays through halftime using the solved second half. Against ", code("half"),
               " in the last two minutes of Q4, it scored 0.500."]], size=18)
    add_text(s, *card(s, 0.6, 4.45, 12.1, 1.85, "Starting earlier in the game"),
             [["Against ", code("empirical"), ", ", code("game"), " scored 0.750 from the opening kickoff and 0.642 from the second-half kickoff. Both scores come from simulated games."]], size=18)

    # 19 first-call examples
    s = d.slide([code("half"), " Produces Reasonable Strategies"], next(bg), NOTES[19])
    score_bug(s, 0.6, 1.1, ball="US", quarter="Q4", our_to=2, their_to=3, down="1st & 10", spot="our 25")
    cx, cy, cw, ch = card(s, 0.6, 1.85, 12.1, 4.5)
    pic_fit(s, g[9], cx, cy + 0.1, cw, 3.4)
    add_text(s, cx, cy + 3.65, cw, 0.5, [["At 1:30, ", code("half"), " throws short down three, goes deep down seven and runs up three."]],
             size=17, align=PP_ALIGN.CENTER)

    # 20 Why Risk a Deep Pass?
    s = d.slide("Deep Passes Trade Sacks for Big Gains", next(bg), NOTES[20])
    take(s, "Against Prevent, deep passes yield more big gains and more sacks.")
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

    # 21 How Often Should We Play Prevent?
    s = d.slide("Prevent Adds Little Value for the Defense", next(bg), NOTES[21])
    take(s, "Removing Prevent costs the defense less than 0.4 percentage points on average.")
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

    # 22 accuracy
    s = d.slide("Defense Labels Add Little", defense_labels_bg, NOTES[22])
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

    # 23 Do the Recommendations Hold Up in Real Games?
    s = d.slide("Real Games Partly Back the Recommendations", next(bg), NOTES[23], hidden=True)
    take(s, [["Calls that ", code("half"), " rated poorly also tended to fare worse on the field."]])
    cx, cy, cw, ch = card(s, 0.6, 1.8, 7.4, 4.95, "nflverse WP change by regret, 20,521 real snaps")
    pic_fit(s, g[11], cx, cy, cw, ch)
    cx, cy, cw, ch = card(s, 8.3, 1.8, 4.4, 1.55, "Per WP point of regret")
    add_text(s, cx, cy, cw, ch, [[("0.47", {"b": True, "c": KERNTXT}), " [0.32, 0.62] smaller WP change"],
                                 [("2021 to 2025, last 2:00 of Q2 and Q4", {"size": 12, "c": MUTED})]], size=16, space=2)
    cx, cy, cw, ch = card(s, 8.3, 3.5, 4.4, 1.55, "Fourth Downs")
    add_text(s, cx, cy, cw, ch, ["11% of snaps, 50% of the measured association."], size=16)
    cx, cy, cw, ch = card(s, 8.3, 5.2, 4.4, 1.55, "Run vs pass: weak")
    add_text(s, cx, cy, cw, ch, [["explicit labels: ", ("−0.08", {"b": True}), " [−0.23, +0.08]"]], size=16)

    # 24 What Can They Do With the Time Left?
    s = d.slide("Ask What They Can Do With the Time Left", next(bg), NOTES[24], hidden=True)
    take(s, "Up two, a field goal beats us. Up three, it only ties us.")
    add_text(s, *card(s, 0.6, 1.95, 12.1, 1.55, "In simulation"),
             [["In simulation, ", code("half"), " scored 0.543 in Q2 and 0.580 in Q4 against ", code("empirical"), ". Most of that edge came from planning the first drive."]], size=18)
    add_text(s, *card(s, 0.6, 3.85, 5.9, 2.2, "Before the snap"),
             ["At our 25 with 1:30 left, do we need a field goal or a touchdown? That changes the opening pass from short to deep."], size=18)
    add_text(s, *card(s, 6.8, 3.85, 5.9, 2.2, "Next, study fourth downs"),
             ["Fourth downs accounted for half the link between model advice and real outcomes. The evidence for run versus pass was weak."], size=18)

    # 25 thank you
    s = d.slide(None, tbg, NOTES[25])
    add_text(s, 2.2, 3.05, 8.93, 1.0, ["Thank you"], size=50, color=WHITE, bold=True,
             align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
    add_text(s, 2.2, 3.95, 8.93, 0.5, ["Questions?"], size=22, color="D3E3D2", align=PP_ALIGN.CENTER)

    out = PRES / "main.pptx"
    d.prs.save(out)
    return out


NOTES = {
    1: (
        "Two coaches call plays at the same time, and a simulator trained on NFL data plays out what happens next. "
        "What would each coach call if they could plan all the way to the end of the half?\n\n"
        "The end of a half as a game between two head coaches. Each one is trying to win, and chance is a play-by-"
        "play simulator I learned from NFL data. The question: what does solved coaching look like, and how much does"
        " it gain over what NFL coaches actually do?\n"
        "Headline: half, the coach no tested coach clearly beats head to head, against empirical, a fitted NFL policy, on "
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
        "The components mostly match the held-out rates. Late in the half, we predict too few incompletions, and in "
        "Q2 we also predict too few out-of-bounds plays.\n\n"
        "Blue and green are the simple components, orange is the kernel. The clock number is over all 2025 running- "
        "and ready-restart snaps.\n"
        "One known weakness: the kernel never sees the clock. In the last 2:00 it predicts 2 to 4 points too few "
        "incompletions, and in Q2 too few out-of-bounds plays. Those misses can make the simulated clock run a little "
        "long where hurry-up offenses play. I come back to this at the end."
    ),
    8: (
        "In football the coaches call at the same time, so neither sees the other's choice. We solve the four-by-four "
        "scrimmage game exactly and handle kneels, spikes, field goals and punts separately.\n\n"
        "If we wrote football as alternating nodes like baseball, one coach would get to see the other's call. The "
        "four scrimmage calls on each side form a zero-sum matrix game. The offense can also kneel, spike, kick a "
        "field goal or punt without depending on the defense's call."
    ),
    9: (
        "In baseball, the plate appearances come one at a time. In football, plays, timeouts and runoff all "
        "take time, so the solver needs to track the clock.\n\nPlays, timeouts and runoff all take random "
        "time, hence the 1-second grid. The 127k is per football possession table. The baseball paper gives "
        "no comparable count, so the number only shows how the clock multiplies states. The 121 is clock "
        "values, 0:00 through 2:00 on the 1-second grid. There's no overtime in this model, so a Q4 tie is "
        "worth a half. The original two-coach benchmark solved 182 of these tables, across margins and "
        "halftime receivers, in about 4 CPU-hours."
    ),
    10: (
        "Our first coach copies what teams tend to do. We call it empirical. The play call depends only on "
        "down and yards to go: five distance buckets for each down, offense and defense both. On fourth down "
        "the go, punt or field goal choice also looks at field position in 10-yard bands. Score and clock "
        "never change the call. They only drive tempo and timeouts. It kneels when it can run out the clock, "
        "and it never spikes, goes for two or kicks onside, so it is an imperfect stand-in for a real staff. "
        "The ball mixes on the slide are illustrative, but the buckets are the real ones. Calls are fit on "
        "2021 to 2023 snaps.\n\nWe play each start from both sides. That way the coach "
        "who inherits the lead does not get all the credit for it. An average score of 0.50 is even. Our "
        "first attempt to beat it, lookahead-play, looked one play ahead."
    ),
    11: (
        "This is lookahead-play. Suppose we throw short against zone. We could gain six yards and keep the clock running, go out of bounds or "
        "throw an incompletion. We average the estimated win probability across those outcomes, including "
        "the clock decision before the next snap.\n\nThat gives us a value for every pair of calls. We solve "
        "the simultaneous game, make a call and repeat at the next decision. The numbers on the slide are "
        "illustrative."
    ),
    12: (
        "This is lookahead-drive, and it is backward induction. Start with every way the drive can end: "
        "touchdown, field goal, punt, turnover, or the clock running out. A fitted model estimates our win probability, or WP, when "
        "the other team takes over. We call that estimate the leaf. We also account for situations where the "
        "team with the ball can kneel out the clock.\n\nNow move back one second. For every pair of calls, "
        "average over where the ball and clock could end up. We already know the values of those later "
        "states, so we can solve the simultaneous play call and keep working backward."
    ),
    13: (
        "These are scores against empirical in our first tournament. We also put the "
        "two lookahead coaches directly against each other. lookahead-drive scored 0.517 in Q2, with a 95% interval from "
        "0.509 to 0.524. In Q4 it scored 0.506, with an interval from 0.487 to 0.526.\n\nlookahead-drive still "
        "needs an estimate when possession changes, so next we tried simulating past that point."
    ),
    14: (
        "At each decision we build a tree of possible plays in the simulator. MCTS-WP samples random "
        "continuations, called rollouts, and scores the depth cutoff with the WP leaf. MCTS-EPA scores "
        "a new position using the score margin plus "
        "expected points. It also changes how we choose which branches to explore.\n\nMCTS-WP lost "
        "to empirical. Both intervals for MCTS-EPA include 0.50. At this budget, searching did "
        "not give us a clear edge. So we went back to lookahead-drive and looked for where its estimate "
        "goes wrong."
    ),
    15: (
        "Ask the room which extra point they would rather have. A field goal beats us if we lead by one or "
        "two. It only ties us if we lead by three.\n\nThe leaf that lookahead-drive uses jumps almost 25 percentage points "
        "from one to two, then barely moves from two to three. It predicts well on average, yet a coach "
        "protecting a lead needs this boundary right. To get it right, the planner has to let the opponent "
        "try to score."
    ),
    16: (
        "We called this coach half because it plans every possession left in the half. We still work "
        "backward by the second. Now we keep a table for each score margin. After a punt or turnover we "
        "switch teams and look up the resulting first down with less time left.\n\nWe cap margins at 16 in Q4 "
        "and 14 in Q2, and yards to go at 20. The simulator includes penalties that the planner omits. In Q2 "
        "we track who gets the second-half kickoff and use estimated win probability at halftime. In Q4 we "
        "use the result at the end of regulation."
    ),
    17: (
        "Back to the same spot. The opponent gets the ball at its 35 with two timeouts. Our chance of "
        "winning barely changes from up one to up two. Up three, a field goal can only tie us. The estimate "
        "jumps from 52.3% to 72.4%.\n\nThis is one state in the model. In the large tournament, half beat "
        "lookahead-drive slightly head to head, 0.511 in Q2 and 0.506 in Q4, and gained a little against "
        "empirical: 0.543 and 0.580 versus 0.537 and 0.576. Most of the gain came from planning one drive."
    ),
    18: (
        "First, half_quarter_clock: we fitted play duration and the chance of going out of bounds separately for the final two "
        "minutes of Q2 and Q4. We kept the simulator fixed. Against half, both 95% intervals include 0.50. "
        "We used 240 Q2 starts and 193 Q4 starts, eight repetitions and both roles.\n\nThen we solved the "
        "second half from the final whistle back to kickoff. That gave us the value of receiving the "
        "second-half kickoff, so we could solve the first half without estimating win probability at "
        "halftime. That coach, game, scored 0.500 against half in late Q4. We did not test that matchup in "
        "late Q2.\n\nThe kickoff scores use a different opponent and more time to make decisions. For the last "
        "two minutes we kept half, and the next slides show what it calls."
    ),
    19: (
        "Read down the 1:30 column. Down three, a field goal ties it and half opens short. Down seven, we "
        "need a touchdown and it goes deep. Up three, it runs. Each column starts a fresh drive at the same "
        "yard line.\n\nNow read across the top row. With only a minute left, even the team down three goes "
        "deep."
    ),
    20: (
        "Short and deep passes average almost the same yards here. If we need a big gain before time runs "
        "out, we care about the chance of gaining 20. Going deep raises that chance from 5.6% to 16.1%. The "
        "sack risk rises from 0.8% to 15.4%.\n\nThis comparison holds the defense fixed at Prevent, which is "
        "also the defense with the least training data."
    ),
    21: (
        "The dots show how often half chooses Prevent across 16 draws of the play outcome model. The rates "
        "vary from about 12% to 91%. Prevent accounts for less than one percent of training snaps, and many "
        "defensive labels are inferred.\n\nThe more stable result is the average value of having that option. "
        "Even the largest estimate across these draws is only 0.38 percentage points. I would be cautious "
        "about prescribing a frequency."
    ),
    22: (
        "The offense labels explain more than the defense labels, although the offense labels use information from "
        "the play. In a simulated check, the defense labels recovered only part of the effect I planted.\n\n"
        "34,242 and 33,873 held-out snaps. The offense gain is optimistic, because short vs deep uses realized pass "
        "depth, a play outcome. The defense gain is small, but that is a statement about the inferred labels, not "
        "proof that defense calls don't matter. On the right: a simulated test. I plant a known defense effect, refit"
        " with soft labels, and the soft labels recover only 53 to 76% of it."
    ),
    23: (
        "Regret measures how much win probability the offense gives up in our model by choosing the observed "
        "call. We then check the actual play with a separate win probability model from nflverse.\n\nEach "
        "point of regret was associated with a 0.47 point smaller change in win probability. Fourth downs "
        "account for half the association. The run versus pass result is weak. These are observed games, so "
        "we never see what a different call would have done."
    ),
    24: (
        "We started with a coach that copies NFL tendencies. Planning one drive earned most of the gain. "
        "Solving the other team's response fixed the value of that third point and gave us a small "
        "additional edge.\n\n On the sideline, I would ask what the opponent can still do with the time we "
        "leave. The simulations back that habit. The real games point us to fourth downs, although observed "
        "games cannot show that a different call would have won."
    ),
    25: "Thank you. Happy to take questions.",
}


if __name__ == "__main__":
    print(build())
