# Arquitectura con frames de referencia

Edificios y lugares que fueron, que se cuentan o que se inventan. Los frames mandan en forma, luz y color; el código construye.

## Tres rutas, por plano
| Ruta | Cuándo | Cómo | Tiempo por cuadro, 1080p sin GPU |
|---|---|---|---|
| **A · Proyección** | el frame ya es el plano y la cámara se mueve poco | [método](metodo.md) | ≈ 30 s |
| **B · Obra modelada** | la cámara recorre, rodea o entra | [`arq3d`](motor-arquitectura.md), con la cámara casada al frame | 6-14 min a calidad final |
| **C · Mixta** | un video de varios planos | A en los generales, B solo donde haga falta | según el plano |

## Papel de cada frame
`python3 motor/frames.py ficha CARPETA ficha.jpg` da una hoja numerada con tamaño, luz y paleta.
- **Plano:** es un encuadre del video. **Vista:** el mismo edificio desde otro lado. **Detalle:** material o pieza. **Ambiente:** luz, hora, clima.
- Los generadores de imágenes no conservan el edificio entre frames. Se elige un **frame maestro** y los demás se ajustan a él.

## Ruta B
1. Medir el frame con `camara.py` → `camara.json`; la vista de planta tiene que cuadrar.
2. `from camfoto import CamFoto; C=CamFoto('camara.json', lambda t:(0,0,0))`. El edificio va con el frente hacia −Y, a su distancia real. Los puntos caen a 1-2 píxeles.
3. Volúmenes grandes, luego aparejo, luego detalle. Tras cada etapa, `frames.py calco frame.png render.png calco.jpg`: los bordes del modelo en cian sobre el frame.
4. `frames.py compara` hasta que diga CERCA: primero la luz, luego el color, luego el contraste.
5. Recién entonces se suelta la cámara.

`arq3d` sale en 16:9. Para vertical, ruta A.

**Rigor:** separa lo documentado, lo discutido y lo imaginado, con medidas en metros. Lo que solo sale del frame es imaginado.

**Estado:** la ruta A tiene un video completo de un frame. La ruta B está probada en cuadros sueltos, no en un video entero.
