#!/bin/bash
# instala Blender como módulo de Python (≈5 min la primera vez, sin GPU) y compila el simulador de tela. Uso: bash setup.sh
set -e; cd "$(dirname "$0")"; P="bpy==5.3.1 numpy scipy scikit-image opencv-python-headless OpenEXR pycairo fonttools soundfile sherpa-onnx"
if python3 -c "import bpy,skimage,cv2,OpenEXR,soundfile" 2>/dev/null; then echo "listo: python3"
elif python3 -c "import sys;sys.exit(sys.version_info[:2]!=(3,13))"; then pip install -q --break-system-packages $P; echo "listo: python3"
else command -v uv >/dev/null || pip install -q --break-system-packages uv; [ -x env/bin/python ] || uv venv -q --python 3.13 env; uv pip install -q --python env/bin/python $P; echo "listo: $PWD/env/bin/python"; fi
gcc -O3 -march=native -ffast-math -shared -fPIC tela.c -o libtela.so -lm && echo "tela lista"
