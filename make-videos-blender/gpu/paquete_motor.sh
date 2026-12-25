#!/bin/bash
# paquete_motor.sh <carpeta del proyecto> <salida.tgz> : motor + escena + capas t_*.png ya hechas, en una carpeta plana. Para escenas de motor/bl.py
set -e; A="$(cd "$(dirname "$0")" && pwd)"; T=$(mktemp -d); cp "${MOTOR:-$A/../motor}"/*.py "$A"/arranca.sh "$T"; cp "$A/reparte.py" "$T/trabajo.py"; cp "$1"/*.py "$T"; cp "$1"/t_*.png "$1"/camara.json "$T" 2>/dev/null || true; chmod +x "$T/arranca.sh"; tar czf "$2" -C "$T" .; sha256sum "$2"; ls -la "$2"
