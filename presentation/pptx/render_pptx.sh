#!/bin/sh
# Render the canonical deck with Microsoft PowerPoint on macOS.
set -eu
cd "$(dirname "$0")/.."

# PowerPoint prompts for access to folders under macOS's default TMPDIR.
scratch=$(mktemp -d /tmp/eoh-powerpoint.XXXXXX)
trap 'rm -rf "$scratch"' EXIT
# Open a disposable copy so export cannot affect the source or an open editing session.
copy="$scratch/$(basename "$scratch").pptx"
cp main.pptx "$copy"
osascript - "$copy" "$scratch/slides.pdf" <<'APPLESCRIPT'
on run argv
    set inputFile to POSIX file (item 1 of argv) as alias
    set outputFile to POSIX file (item 2 of argv)
    with timeout of 180 seconds
        tell application id "com.microsoft.Powerpoint"
            open inputFile
            set deck to active presentation
            try
                save deck in outputFile as save as PDF
            on error messageText number errorNumber
                close deck
                error messageText number errorNumber
            end try
            close deck
        end tell
    end timeout
end run
APPLESCRIPT

uv run --no-project --with pymupdf python - "$scratch" <<'PY'
import sys
from pathlib import Path

import pymupdf

scratch = Path(sys.argv[1])
with pymupdf.open(scratch / "slides.pdf") as deck:
    for number, page in enumerate(deck, start=1):
        scale = 1600 / page.rect.width
        page.get_pixmap(matrix=pymupdf.Matrix(scale, scale)).save(scratch / f"slide-{number:02d}.png")
    print(f"Rendered {len(deck)} PowerPoint slides to render-pptx/")
PY
mkdir -p render-pptx
for page in render-pptx/slide-*.png; do
    if [ -f "$page" ]; then rm "$page"; fi
done
mv "$scratch"/slide-*.png render-pptx/
