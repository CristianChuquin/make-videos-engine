#!/bin/bash
# paquete.sh <carpeta de trabajo> <salida.tgz> — motor + escenas + frases.json + cachés .npz + SOLO los materiales que las escenas nombran, en una carpeta plana (materiales en mat/)
set -e; A="$(cd "$(dirname "$0")" && pwd)"; T=$(mktemp -d); M="${MEC:-$A/../arq}"; X="${MATS:-$A/../arq/mat}"; cp "$M"/*.py "$M"/*.c "$A"/arranca.sh "$A"/trabajo.py "$T"; cp "$1"/*.py "$T"; cp "$1"/frases.json "$1"/*.npz "$T" 2>/dev/null || true; mkdir "$T/mat"; n=0
for t in "$X"/*.txt "$X"/*.exr; do [ -e "$t" ] || continue; i=$(basename "$t"); i=${i%.*}; if grep -qF "'$i'" "$1"/*.py; then cp "$X/$i".* "$T/mat/" 2>/dev/null || true; cp "$X/${i}"_{col,nor,rug,alt,ao}.* "$T/mat/" 2>/dev/null || true; n=$((n+1)); fi; done
[ -f "$X/LICENCIAS.csv" ] && cp "$X/LICENCIAS.csv" "$T/mat/"; chmod +x "$T"/arranca.sh; tar czf "$2" -C "$T" .; echo "$n materiales y cielos"; sha256sum "$2"; ls -la "$2"
