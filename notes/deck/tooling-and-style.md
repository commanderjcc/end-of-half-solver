# Build

- Existing rootless engine: `/home/t3vm/.local/bin/tectonic`, Tectonic 0.17.0; ensure `~/.local/bin` is on `PATH`.
- Test source: `/tmp/beamer-test/test.tex`; it uses the plain Beamer theme, the requested PNG, booktabs, and TikZ. Output has 3 pages.
- Build: `tectonic --outdir /tmp/beamer-test /tmp/beamer-test/test.tex`
- Render page 1: `uv run --no-project --with pymupdf python -c 'import pymupdf; d=pymupdf.open("/tmp/beamer-test/test.pdf"); print("PyMuPDF", pymupdf.VersionBind, "pages", len(d)); d[0].get_pixmap(matrix=pymupdf.Matrix(2, 2)).save("/tmp/beamer-test/page-1.png")'`
- Render verified with PyMuPDF 2.2; `/tmp/beamer-test/page-1.png` opens correctly. `pdftoppm` was not available.
- Tectonic downloads missing TeX packages on first use, so the initial build needs network access; it warned that the absolute graphics path is not portable. Use a project-relative path for a portable deck.
- Metropolis was not tested; the test uses the plain default theme. Tectonic normally omits intermediate files; use `--keep-intermediates` if needed.

# Anti-slop checklist

1. Write a complete-sentence takeaway as each content slide title; read titles in sequence to check that they tell a coherent story.
2. Give each slide one idea and one primary piece of evidence; move detailed explanation to speaker notes.
3. Use bullet lists only for 3–5 genuinely parallel items; remove paragraphs and repetitive title-plus-bullets layouts.
4. Rotate purposeful layouts for evidence, comparisons, diagrams, and key numbers while keeping a consistent grid and margins.
5. End with a specific action or implication; remove empty agenda, introduction, and thank-you slides.
6. Choose one content-derived visual or narrative motif and use it consistently without adding competing decorative signatures.
7. Use a restrained neutral palette and one accent; inherit an existing brand where applicable, and ensure text has sufficient contrast on its actual background.
8. Make titles and body text readable at presentation distance; use clear size and weight hierarchy, and verify fonts are available.
9. Prefer directly labeled charts with a consistent data palette; remove 3D effects, shadows, heavy grids, gradients, and unnecessary legends.
10. Use real, sourced numbers; avoid fabricated precision, invented figures, or decorative statistics.
11. Keep tables open with horizontal rules, align numbers to the right, and highlight only the consequential row or cell.
12. Replace stock art, emoji bullets, default SmartArt, blue-gradient covers, and repeated card layouts with relevant evidence or simple original diagrams.
13. Remove generic phrases such as “unlock,” “seamless,” and “in today's world”; state the concrete finding and its implication.
14. Use cuts or short fades and only purposeful builds; verify every slide for legibility, clipping, and consistency.

Source files worth reading in full: `/tmp/anti-slop/skills/antislop-decks/SKILL.md`, `/tmp/anti-slop/skills/antislop-web/SKILL.md`, `/tmp/anti-slop/agents/presentation-architect.md`.
