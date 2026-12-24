# anime · v1.5

Dos motores para hacer un anime corto (60 a 120 s) con un modelo de video, desde la idea hasta el archivo final:

1. **`anime.py`: antes y durante la generación.** Un `plan.json` con los planos produce el guion, el storyboard en SVG, una animación previa con los tiempos reales y los prompts en inglés para Kling 4.5. Mide si un clip se mueve o quedó plano, iguala el color entre clips y los monta.
2. **`post/`: la postproducción.** Letras japonesas pintadas a pincel por código y metidas dentro de la escena: el personaje y las flores les pasan por delante. Suma papel encerado, fotogramas de impacto en tinta, cámara, partículas, color, grano y sonido.

No necesita GPU. Los clips de video los pones tú.

## Requisitos

Python 3 con `numpy scipy opencv-python-headless pillow pycairo fonttools`, `gcc`, `ffmpeg`, `rsvg-convert` y Noto Sans CJK. `python3 post/hacer.py preparar` instala las bibliotecas de Python que falten y compila el motor de texto.

## Preparar y montar

```bash
python3 anime.py check    ejemplo/plan.json
python3 anime.py guion    ejemplo/plan.json guion.md
python3 anime.py hoja     ejemplo/plan.json storyboard
python3 anime.py animatic ejemplo/plan.json animacion.mp4
python3 anime.py prompts  ejemplo/plan.json prompts
python3 anime.py medir    clip.mp4                       # % de fotogramas casi iguales al anterior; más de 40 % es plano
python3 anime.py laminas  ejemplo/plan.json laminas clip.mp4 densa
python3 anime.py lut      ejemplo/color.json color.cube
python3 anime.py montar   ejemplo/plan.json base.mp4 ejemplo/montaje.json   # con tus clips: aquí son c1.mp4 y c2.mp4
```

## Postproducción

```bash
python3 post/hacer.py preparar
python3 post/hacer.py golpes base.mp4                               # cortes y golpes reales
cp post/plantilla.py escenas.py                                     # cinco recetas; un bloque por plano
python3 post/hacer.py cola   base.mp4 base2.mov 7                   # alarga el final para el logotipo; desde aqui se usa base2.mov
python3 post/hacer.py ver    escenas.py base.mp4 hoja.jpg 1.2,3.8   # cuadros terminados
python3 post/hacer.py sonido escenas.py base.mp4 mezcla.wav
python3 post/hacer.py film   escenas.py base.mp4 final.mp4 mezcla.wav
python3 post/hacer.py tira   final.mp4 tira.jpg 24-60               # revisar cada efecto
```

`escenas.py` debe estar junto a `post/` o encontrar `post.py`; `hacer.py` ya lo pone en la ruta.

| Función de `post.py` | Qué hace |
|---|---|
| `capa(..., pinta=dict(grueso, seco, cont, corre))` | pinta una palabra a pincel. `seco` es cuánta tinta le falta, `cont` la mancha de debajo |
| `m_cielo`, `m_norojo`, `elipse` | máscaras: detrás del personaje, de lo rojo o de una cabeza |
| `papel` | papel encerado translúcido, con pliegues y borde rasgado |
| `suelo`, `sim` | palabra tumbada en el camino, o girada y escalada |
| `partida`, `tajo` | la palabra se parte de un corte |
| `impactos`, `sacude`, `lineas`, `aberra`, `zoomblur`, `dirblur` | golpe, temblor, líneas de manga y barridos |
| `petalos`, `motas` | partículas delante y detrás |
| `acabado` | color por tramo, halo, viñeta, grano y textura de papel |

`post/ejemplo_festival.py` es la postproducción completa de un video real, para copiar recetas (el video no se incluye).

### Logotipo

![Logotipos hechos con rotulo.py](post/referencia_logo.jpg)

`post/rotulo.py` dibuja el nombre de la serie como un logotipo: letras macizas propias (A-Z, Ñ, tildes, cifras), encajadas por su silueta, con contornos, volumen, una figura en el lugar de una letra y una cinta con el titulo japones. Cada letra entra como lo que dice el nombre: `petalo`, `hoja`, `pluma`, `copo`, `brasa`, `golpe` o `tinta`.

```bash
python3 post/rotulo.py "LUNA,ROTA" 壊れた月 pluma "#3c6ee0" 1,1:luna hoja.jpg 1080x1920
```

```python
from rotulo import Rotulo
LOGO=Rotulo(['LUNA','ROTA'],japones='壊れた月',simbolo=(1,1,'luna'),entrada='pluma',color='#3c6ee0')
fr,z,dx,dy,giro,ab=LOGO.cuadro(fr,t,A)      # A = segundo en que empieza
```

**Seguridad visual:** no pases de dos golpes con fotogramas de impacto por segundo.

## Licencias

El código es MIT. Las fuentes conservan la SIL Open Font License 1.1 (`OFL.txt` en cada carpeta). El texto usa una versión adaptada de [`soma`](../soma).
