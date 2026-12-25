#!/bin/bash
# arranca.sh — en la máquina alquilada: instala Blender y las bibliotecas; después corre trabajo.py. Todo queda en boot.log y trabajo.log
# VIG=segundos hasta que el vigilante detiene todo · NOAPT=1 si no hay permisos de administrador · el resto de variables las lee trabajo.py
W="$(cd "$(dirname "$0")" && pwd)"; cd "$W"; exec > boot.log 2>&1; S=$(date +%s); e(){ echo "[$(( $(date +%s)-S ))s] $*"; }
( sleep ${VIG:-3600}; pkill -f "$W/env/bin/python" ) & V=$!
nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv,noheader; nproc; free -g | sed -n 2p; ldconfig -p | grep -E "nvoptix"
if [ "$(id -u)" = 0 ] && [ -z "$NOAPT" ]; then (apt-get update -qq; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends libgl1 libegl1 libxi6 libxxf86vm1 libxfixes3 libxrender1 libxkbcommon0 libsm6 libice6 libgomp1 libx11-6 curl ffmpeg) >apt.log 2>&1; fi; e apt
command -v uv >/dev/null || python3 -m pip install -q --break-system-packages uv 2>/dev/null || python3 -m pip install -q uv
export UV_PYTHON_INSTALL_DIR="$W/py" UV_CACHE_DIR=/tmp/uvc UV_LINK_MODE=copy OPTIX_CACHE_PATH="$W/.optix"; mkdir -p .optix
[ -x env/bin/python ] || uv venv -q --python 3.13 env; uv pip install -q --python env/bin/python bpy==5.3.1 numpy scipy scikit-image opencv-python-headless OpenEXR; e instalado
"$W/env/bin/python" -c "import bpy;print('bpy',bpy.app.version_string)"; command -v ffmpeg
"$W/env/bin/python" trabajo.py > trabajo.log 2>&1; e hecho; kill $V; echo TERMINADO
