#!/bin/bash
# Prepara el motor. Uso: bash setup.sh   (unos 5 min la primera vez; sin GPU)
set -e; cd "$(dirname "$0")"; P="bpy==5.3.1 numpy scipy opencv-python-headless OpenEXR onnx onnxruntime"
if python3 -c "import bpy,cv2,scipy,OpenEXR,onnxruntime,onnx" 2>/dev/null; then echo "python: python3"
elif python3 -c "import sys;sys.exit(sys.version_info[:2]!=(3,13))"; then pip install -q --break-system-packages $P; echo "python: python3"
else command -v uv >/dev/null || pip install -q --break-system-packages uv; [ -x env/bin/python ] || uv venv -q --python 3.13 env; uv pip install -q --python env/bin/python $P; echo "python: $PWD/env/bin/python"; fi
gcc -O3 -march=native -ffast-math -shared -fPIC pm.c -o pm.so -lm && echo "relleno listo"
[ -s pesos_x4.pth ] || curl -sfL -m 120 -o pesos_x4.pth https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/realesr-general-x4v3.pth || { rm -f pesos_x4.pth; echo "AVISO: sin pesos de ampliacion; sr.py usara Lanczos (menos nitido)"; }
[ -s pesos_x4.pth ] && echo "ampliacion lista"; echo "nucleos: $(nproc)  memoria: $(free -g | awk '/Mem/{print $2}') GB"
