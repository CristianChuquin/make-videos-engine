#!/bin/bash
# bash monta.sh CARPETA_PNG sonido.wav SEGUNDOS "salida.mp4" [cuadros por segundo] [megabits]
set -e; F=${5:-24}; B=${6:-24}
ffmpeg -y -v error -framerate $F -i "$1/%04d.png" -i "$2" -vf "scale=out_color_matrix=bt709:out_range=tv" -c:v libx264 -preset veryfast -b:v ${B}M -maxrate $((B*4/3))M -bufsize $((B*2))M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -t $3 "$4"
python3 "$(dirname "$0")/revisa.py" video "$4" $((F*$3))
