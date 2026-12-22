#!/bin/bash
# Consume jobs.txt (una línea = módulo t0 t1). Lanzar dos desde la carpeta del video:
#   nohup bash <motor>/worker.sh >/dev/null 2>&1 &     Termina cuando existe el archivo `stop` y la cola está vacía.
M="$(cd "$(dirname "$0")" && pwd)"; mkdir -p out; touch lock
while true; do
  line=$( flock lock bash -c 'l=$(head -n1 jobs.txt 2>/dev/null); [ -n "$l" ] && sed -i 1d jobs.txt; echo "$l"' )
  if [ -z "$line" ]; then [ -e stop ] && exit; sleep 3; continue; fi
  set -- $line; echo "$(date +%T) $line" >> work.log
  if python3 "$M/herr.py" film $1 $2 $3 out/tmp_$2.mp4 > out/$2.log 2>&1; then mv out/tmp_$2.mp4 out/$2.mp4; else echo "FALLO $line" >> work.log; fi
done
