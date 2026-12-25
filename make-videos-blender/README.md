# make-videos-blender — una imagen convertida en un lugar 3D

![La ciudad y la habitación: imagen de partida y cuadros del render](docs/estilos.jpg)

Motor para tomar **una imagen fija** (una ilustración, un frame de Midjourney, un concept art) y volverla una escena de Blender con cámara que se mueve de verdad: gente que camina, autos con faros, humo, luces y sonido. Todo con Python y Cycles, sin modelos descargados y sin video de difusión.

**Su fuerte son los escenarios y las estructuras:** ciudades, puentes, interiores, calles, edificios. **Lo orgánico sale mal:** animales, rostros, manos. El [catálogo de estilos](docs/estilos.md) dice qué esperar de cada uno.

Arriba: 20 s en los que la cámara retrocede 5 m por un puente con unas 130 personas y 20 autos. Abajo: 18 s de giro completo dentro de una acuarela, con la lámpara que se apaga al final.

## Qué hay
| Carpeta | Qué es |
|---|---|
| `motor/` | **de imagen a 3D**: calibrar la cámara, separar y rellenar capas, ampliar, escena de Blender, multitud, tráfico, humo, acabado, sonido y control de calidad |
| `arq/` | motor de arquitectura `arq3d`: muros con aparejo real, arcos, torres, tejados, mar, cascadas, lluvia, vegetación y cielos. `camfoto.py` lo casa con la cámara de un frame |
| `plantilla/` | escena mínima para empezar |
| `ejemplos/` | la ciudad, la habitación y terrazas de arquitectura |
| `gpu/` | paquete y reparto para una GPU alquilada (opcional) |

## Uso
```bash
git clone --depth 1 https://github.com/CristianChuquin/make-videos-engine
cd make-videos-engine/make-videos-blender && bash motor/setup.sh       # Blender como módulo de Python 3.13 (≈ 5 min)
export MOTOR=$PWD/motor PYTHONPATH=$PWD/motor
mkdir -p ~/toma && cp plantilla/escena.py ~/toma && cd ~/toma          # y pon ahí tu foto.png
python3 $MOTOR/camara.py rejilla foto.png r.jpg 0 700 816 1456 2 50    # coordenadas para medir la perspectiva
python3 $MOTOR/camara.py planta foto.png planta.jpg -20 -3 11 42       # el suelo desde arriba: la prueba de que está bien medida
FMT=PNG PC=40 SPP=8 python3 escena.py ver 0,119                        # dos cuadros de prueba
SPP=18 DN=1 python3 escena.py R 0-120                                  # final; reanudable
```
Variables: `SPP` muestras · `DN=1` limpia ruido · `PC` porcentaje del tamaño · `FMT` EXR o PNG · `DEV` CPU u OPTIX.

## Control de calidad
`motor/revisa.py` mide y dice si pasa: `encuadre` (contra la imagen original), `parpadeo`, `saltos`, `video` y `hoja`.

## Guías
[Método completo](docs/metodo.md) · [Estilos](docs/estilos.md) · [Arquitectura con frames](docs/arquitectura.md) · [Motor `arq3d`](docs/motor-arquitectura.md) · [Materiales CC0](docs/materiales.md) · [GPU](docs/gpu.md)

Rendimiento con 2 núcleos y sin GPU: 27-32 s por cuadro en la parte con gente y autos, unas 2 h por cada 10 s de video.

## Licencia
Código MIT. Las imágenes de `docs/` son muestras del resultado y no van bajo esa licencia; las de origen no están en el repositorio. Blender (`bpy`) se instala aparte y es GPL. La ampliación usa los pesos de [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) (BSD-3), que `setup.sh` descarga. Los materiales de Poly Haven son CC0.
