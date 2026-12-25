#!/bin/bash
# La ciudad entera, desde la imagen hasta el video. Con 2 nucleos: 5 min de capas y unas 4 h de render. Se puede cortar y volver a lanzar.
set -e; export MOTOR=${MOTOR:-$(cd ../../motor && pwd)}; export PYTHONPATH=$MOTOR:$PYTHONPATH
[ -f foto25.png ] || python3 $MOTOR/sr.py foto.png foto25.png; [ -f t_piso.png ] || python3 suelo.py; [ -f t_pared.png ] || python3 resto.py; [ -f m_aire.npy ] || python3 hoja.py; [ -f humo.npz ] || python3 $MOTOR/humo.py 482 -.22 -.12 -.30
[ "$1" = capas ] && exit 0
SPP=7 python3 escena.py A 0-480 0:1040
for p in $(seq -s, 0 2 479) $(seq -s, 1 2 479); do SPP=18 DN=1 python3 escena.py B $p 1010:1920; done     # pares primero: a la mitad ya hay borrador
python3 acaba.py F 0-480; python3 $MOTOR/revisa.py saltos F; python3 sonido_ciudad.py; bash $MOTOR/monta.sh F ambiente.wav 20 "ciudad.mp4"
