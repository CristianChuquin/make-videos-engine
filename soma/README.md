# Soma — motor de biología viva por código

![Catálogo de piezas](docs/catalogo.jpg)

Motor de animación 2D con aspecto de volumen para videos de biología. No usa Manim, SVG, imágenes ni GPU: cada cuerpo es una **forma matemática** (campo de distancia) que se funde con las vecinas y se ilumina como materia blanda y translúcida. Por eso una célula puede estirarse, estrangularse y partirse en dos sin costuras.

- `eng.c` — render en C: cuerpos, luz, líneas, puntos, bloom, tono de cine y grano, en luz lineal.
- `soma.py` — lienzo, cámara, tipografía variable y salida a video.
- `letras.py` — texto con efectos (gotas, giro, caída, hojas…), con materia y luz. La lectura manda: `legible.py` comprueba que cada frase se lea en menos de 0,5 s.
- `bio2.py`, `kit.py`, `piezas.py` — materiales y 45 piezas: célula, mitosis, apoptosis, necrosis, intestino, piel, hueso, sangre, neurona, blastocisto, diente, cerebro…
- `voz.py` — segundo exacto de cada palabra de la narración (Parakeet + alineación con el guion).
- `herr.py`, `worker.sh` — hojas de contactos, cola de render en paralelo, montaje y comprobaciones.
- `ejemplos/clase16/` — un video completo de 23 minutos: nacimiento, linaje y muerte celular.

![Efectos de texto](docs/letras.jpg)

## Uso
```bash
git clone --depth 1 https://github.com/CristianChuquin/make-videos-engine && cd make-videos-engine/soma
bash setup.sh                                  # compila; ~1 min
python3 catalogo.py catalogo.jpg               # todas las piezas
cd ejemplos/clase16
python3 ../../herr.py hoja video 44,185,612,971 hoja.jpg 2     # cuadros sueltos
python3 ../../herr.py film video 40 50 gancho.mp4               # un tramo
```

```python
from piezas import *
def a(st,t):
    st.cam(0,0,1+.05*t); bgd(st,TEAL); dividing(st,0,-40,190,t,ramp(t,.5,5))
def o(st,t): T(st,'One cell becomes two',960,980,130,t,1.2,5.5,fx='membrane')
SC=[(0,a,o)]; render=play(SC)
```
Guárdalo como `mi_escena.py` y corre `python3 herr.py film mi_escena 0 6 salida.mp4`.

Guías: [cómo se programa una escena](docs/motor.md) · [catálogo y firmas](docs/piezas.md) · [texto](docs/letras.md).

Rendimiento con 2 núcleos y sin GPU: 0,15-0,5 s por fotograma a 1080p. Los audios se unen con `shared/master.py`.

## Licencia
Código MIT. Tipografías Fraunces y Geist con licencia SIL OFL (`fuentes/`).
