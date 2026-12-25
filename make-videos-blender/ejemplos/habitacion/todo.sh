#!/bin/bash
# La habitacion entera: giro de 360 grados en 18 s con la lampara que se apaga. Con 2 nucleos, unas 2 h de render. Reanudable.
set -e; [ -f capas.npz ] || python3 capas.py; [ "$1" = capas ] && exit 0
SPP=16 MB=1 python3 escena.py r 0-432; python3 sonido.py
bash ${MOTOR:-../../motor}/monta.sh r ambiente.wav 18 "habitacion.mp4"
