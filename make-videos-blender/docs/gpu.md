# Render en una GPU alquilada

Es opcional: todo el motor corre en CPU. Sirve cualquier máquina Linux con una NVIDIA RTX y OptiX.

| | Escenas de `motor/bl.py` | Escenas de `arq3d` |
|---|---|---|
| Paquete | `bash gpu/paquete_motor.sh <proyecto> p.tgz` | `bash gpu/paquete.sh <trabajo> p.tgz` |
| Medir | `MODO=medir N=6 DEV=OPTIX TRABAJOS="A@0-480@0:1040@7 B@0-480@1010:1920@18@DN" ./arranca.sh` | `MODO=medir N=8 DEV=OPTIX ESCENAS="escA.py:rA" FR_rA=2,5,9 ./arranca.sh` |
| Rendir | lo mismo con `MODO=render`: primero 1 de cada 10 cuadros y luego el resto; reanudable | igual |

`TRABAJOS`: carpeta `@` cuadros `@` franja `y0:y1` o `todo` `@` muestras, y `@DN` si limpia ruido.

El reparto de `motor/bl.py` se ensayó en CPU con dos procesos; **en GPU no se ha medido**. Medidas reales de otra escena, orden de trabajo y trampas: [guía de make-video-experimental-blender](../../make-video-experimental-blender/docs/gpu.md).
