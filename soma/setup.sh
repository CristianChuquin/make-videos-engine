#!/bin/bash
# Prepara Soma en una máquina limpia. Uso: bash setup.sh   (≈1 min; sin GPU)
set -e; cd "$(dirname "$0")"
command -v gcc >/dev/null && command -v ffmpeg >/dev/null || (apt-get update -qq && apt-get install -y -qq gcc ffmpeg)
python3 - <<'P' || pip install -q --break-system-packages numpy opencv-python-headless pycairo fonttools || (apt-get install -y -qq libcairo2-dev pkg-config python3-dev && pip install -q --break-system-packages numpy opencv-python-headless pycairo fonttools)
import numpy,cv2,cairo,fontTools
P
python3 -c "import sherpa_onnx" 2>/dev/null || pip install -q --break-system-packages sherpa-onnx || echo "AVISO: sin sherpa-onnx no hay tiempos por palabra"
gcc -O3 -march=native -mprefer-vector-width=256 -ffast-math -shared -fPIC -o eng.so eng.c -lm
python3 -c "import soma,letras; [soma.face('d',w) for w in (620,640,650,660,675)]; [soma.face('s',w) for w in (500,600,650,700)]; print('Soma listo')"
