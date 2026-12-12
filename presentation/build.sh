#!/bin/sh
# The talk deck is main.pptx (speaker notes included), built by pptx/build_pptx.py:
#   ./build.sh pptx     -> presentation/main.pptx, then scans it for dashes, semicolons and Lindsey
#   ./pptx/render_pptx.sh -> presentation/render-pptx/slide-NN.png via Microsoft PowerPoint on macOS
# The Beamer version mirrors the talk deck and hides notes in the PDF:
#   ./build.sh          -> presentation/main.pdf
#   ./build.sh render   -> also presentation/render/page-NN.png
set -e
cd "$(dirname "$0")"
if [ "$1" = pptx ]; then
  PATH="$HOME/.local/bin:$PATH" uv run --no-project --with python-pptx --with pymupdf --with matplotlib python pptx/build_pptx.py
  uv run --no-project --with python-pptx python pptx/scan.py main.pptx
  exit 0
fi
python3 pptx/extract_backgrounds.py
PATH="$HOME/.local/bin:$PATH" tectonic --keep-logs main.tex
if [ "$1" = render ]; then
  mkdir -p render
  uv run --no-project --with pymupdf python -c 'import pymupdf; d=pymupdf.open("main.pdf"); [p.get_pixmap(matrix=pymupdf.Matrix(1.5,1.5)).save(f"render/page-{i+1:02d}.png") for i,p in enumerate(d)]; print(len(d), "pages")'
fi
