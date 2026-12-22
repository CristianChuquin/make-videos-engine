#!/bin/bash
# paquete.sh <carpeta de trabajo> <salida.tgz> — motor + escenas + frases.json + cachés .npz en una sola carpeta plana
set -e; A="$(cd "$(dirname "$0")" && pwd)"; T=$(mktemp -d); M="${MEC:-$A/../mec}"; cp "$M"/*.py "$M"/*.c "$A"/arranca.sh "$A"/trabajo.py "$T"; cp "$1"/*.py "$1"/frases.json "$T"; cp "$1"/*.npz "$T" 2>/dev/null || true; chmod +x "$T"/arranca.sh; tar czf "$2" -C "$T" .; sha256sum "$2"; ls -la "$2"
