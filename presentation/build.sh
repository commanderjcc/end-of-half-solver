#!/bin/sh
# Build the deck with Tectonic and render every page to PNG for inspection.
#   ./build.sh          -> presentation/main.pdf
#   ./build.sh render   -> also presentation/render/page-NN.png
set -e
cd "$(dirname "$0")"
PATH="$HOME/.local/bin:$PATH" tectonic --keep-logs main.tex
if [ "$1" = render ]; then
  mkdir -p render
  uv run --no-project --with pymupdf python -c 'import pymupdf; d=pymupdf.open("main.pdf"); [p.get_pixmap(matrix=pymupdf.Matrix(1.5,1.5)).save(f"render/page-{i+1:02d}.png") for i,p in enumerate(d)]; print(len(d), "pages")'
fi
