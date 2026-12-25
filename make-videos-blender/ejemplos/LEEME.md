# Ejemplos
| Carpeta | Qué hace | Orden |
|---|---|---|
| `ciudad` | 20 s, la cámara retrocede 5 m; gente, autos, humo | `bash todo.sh` · `todo.sh capas` se detiene antes del render |
| `habitacion` | 18 s, giro de 360° en acuarela; la lámpara se apaga. No usa `bl.py`: trae su propio motor de pintura | igual. La primera vez calcula la luz de cada vértice (unos 15 min) y la guarda |
| `arquitectura` | motor `arq3d`: terrazas, catálogo de piezas y guiones de texto | ver `docs/motor-arquitectura.md` |

Orden de la ciudad: `mascaras.py` (qué se borra) → `suelo.py` → `resto.py` → `hoja.py` → `escena.py` → `acaba.py` → `sonido_ciudad.py`. Las coordenadas son de esa imagen: en otra se miden de nuevo.

**Las imágenes de origen (`foto.png`) no van en el repositorio.** Los dos ejemplos sirven como código de referencia; para empezar con una imagen tuya, usa `plantilla/escena.py`.
