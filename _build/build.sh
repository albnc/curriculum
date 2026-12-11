#!/usr/bin/env bash
# Uso: _build/build.sh <arquivo.md> <saida.pdf> [estilo]   (estilo padrão: _build/style.tex)
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SRC="$(realpath "$1")"; OUT="$(realpath -m "$2")"; STYLE="${3:-}"
TMP="$(mktemp -d)"
# Data de atualização automática conforme o idioma (sufixo _PT ou _EN)
M=$(date +%-m); Y=$(date +%Y)
if [[ "$SRC" == *_EN.md ]]; then
  MES=(Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec); UPD="Updated ${MES[$((M-1))]} $Y"
else
  MES=(jan fev mar abr mai jun jul ago set out nov dez); UPD="Atualizado em ${MES[$((M-1))]}/$Y"
fi
pandoc "$SRC" --from markdown --to latex --standalone \
  --metadata date="$UPD" \
  --metadata-file "$ROOT/data/numbers.yaml" \
  --template "$ROOT/_build/cv.latex" \
  --include-in-header "$ROOT/_build/style${STYLE:+-$STYLE}.tex" \
  --lua-filter "$ROOT/_build/filters.lua" \
  --output "$TMP/doc.tex"
( cd "$TMP" && TEXINPUTS="$ROOT/_build//:" latexmk -xelatex -interaction=nonstopmode -halt-on-error -quiet doc.tex >/dev/null 2>&1 ) \
  || { grep -A3 '^!' "$TMP/doc.log" | head -20; exit 1; }
mkdir -p "$(dirname "$OUT")"; cp "$TMP/doc.pdf" "$OUT"
echo "ok: $OUT ($(pdfinfo "$OUT" | awk '/Pages/{print $2}') p.)"
