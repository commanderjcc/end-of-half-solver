"""Scan every slide's text and speaker notes in main.pptx for dashes, semicolons and Lindsey."""
import sys

from pptx import Presentation

prs = Presentation(sys.argv[1] if len(sys.argv) > 1 else "presentation/main.pptx")
bad = {"em dash —": "—", "en dash –": "–", "semicolon ;": ";", "Lindsey": "lindsey"}
hits, chars = [], 0


def texts(shapes):
    for sh in shapes:
        if sh.has_text_frame:
            yield sh.text_frame.text
        if getattr(sh, "has_table", False) and sh.has_table:
            for row in sh.table.rows:
                for c in row.cells:
                    yield c.text


for i, s in enumerate(prs.slides, 1):
    parts = [("slide", t) for t in texts(s.shapes)]
    parts.append(("notes", s.notes_slide.notes_text_frame.text))
    for where, t in parts:
        chars += len(t)
        for name, pat in bad.items():
            if pat in t.lower() if pat == "lindsey" else pat in t:
                hits.append(f"slide {i} {where}: {name}: {t[:80]!r}")
print(f"{len(prs.slides)} slides, {chars} characters of slide text and notes scanned")
for name in bad:
    print(f"  {name}: {sum(name in h for h in hits)} hits")
print("\n".join(hits) or "no hits")
