# make-video-experimental-blender — cómo funciona un objeto, en Blender y solo con código

![Cuadros del video de la lavadora](docs/lavadora.jpg)

Motor para videos que explican **cómo funciona una máquina o un objeto real**. Todo se modela, se anima y se ilumina con Python: ni modelos descargados ni imágenes generadas. El video empieza en el lugar cotidiano del objeto, casi fotográfico; la imagen se descompone en capas (reflejos, color plano, alambre), el objeto se abre en un estudio oscuro donde solo la pieza que se explica lleva color, y vuelve a la realidad.

- `mec/mec3d.py` — piezas paramétricas en metros reales (torneados, placas con agujeros, engranajes de evolvente, correas, resortes, tambores perforados), materiales, luz, cámara y desenfoque de movimiento. Cada pieza tiene mandos: acento, rayos X, alambre, barrido.
- `mec/tela.c`, `mec/tela.py` — simulador de ropa en C: prendas que chocan entre sí y contra un tambor que gira, con gravedad, centrífuga, Coriolis y agua.
- `mec/revela.py` — color final a 10 bits desde los EXR, más las capas.
- `mec/rotula.py` — transiciones, etiquetas con guía, contadores en vivo y títulos. Usa las letras de [`soma`](../soma/README.md).
- `mec/tiempos.py`, `mec/respira.py`, `mec/une.py` — segundo de cada palabra, pausas de la voz y unión final con comprobaciones.
- `mec/cola.py`, `mec/hoja.py` — cola de render reanudable y hojas de contactos.
- `gpu/` — paquete, instalador y reparto del trabajo para una GPU alquilada.
- `ejemplos/lavadora/` — un video completo de 2:30: guion, física, modelo, tres escenas y textos.

## Uso
```bash
git clone --depth 1 https://github.com/CristianChuquin/make-videos-engine
cd make-videos-engine && bash soma/setup.sh
cd make-video-experimental-blender && bash mec/setup.sh      # Blender como módulo de Python 3.13 (≈ 5 min) y el simulador
cd ejemplos/lavadora
python3 ropa.py                                              # simula la ropa → ropa.npz (≈ 4 min, 87 MB)
FR=20,50,88 PC=33 SPP=4 python3 escB.py fotos 1 0            # cuadros sueltos en los segundos 20, 50 y 88
python3 ../../mec/hoja.py fotos hoja.jpg 3
SB=fotos FR=50 python3 ../../mec/rotula.py guion.py texto.jpg    # el mismo cuadro con sus textos
```
Si `setup.sh` crea un entorno propio, usa el Python que indica al terminar (`mec/env/bin/python`).

Video completo: cada escena a su carpeta, revelado, rotulado y voz. La voz no va en el repositorio: genera la tuya con `narracion.txt` y ajusta `words.json` y `frases.json` a sus tiempos.
```bash
export LIM=999999                       # segundos por tanda; si se corta, se relanza y sigue donde iba
python3 ../../mec/cola.py escA.py rA && python3 ../../mec/cola.py escB.py rB && python3 ../../mec/cola.py escC.py rC
python3 ../../mec/rotula.py guion.py mudo.mp4
python3 ../../mec/une.py voz.m4a final.mp4 mudo.mp4
```

Variables: `PC` porcentaje de 1080p · `SPP` muestras · `FR` segundos sueltos · `DEV` CPU u OPTIX.

Guías: [cómo se programa una escena](docs/motor.md) · [render en GPU](docs/gpu.md).

Rendimiento: 4-35 s por cuadro en borrador con 2 núcleos; ≈ 1,2 s por cuadro final en una L40S.

## Licencia
Código MIT. Blender (`bpy`) se instala aparte y tiene licencia GPL; sus entornos de luz son CC0.
