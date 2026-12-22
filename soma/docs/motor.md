# Soma — cómo se programa una escena

## Índice
1. Lienzo y cámara · 2. Cuerpos (`body`) · 3. Materiales · 4. Líneas, puntos, fondo · 5. Escenas y tiempo · 6. Crear una pieza nueva · 7. Errores conocidos

## 1. Lienzo y cámara
`Stage` es 1920×1080. El **mundo** tiene el origen en el centro de la cámara, x→derecha, y→abajo. `st.cam(x,y,zoom)` mueve la cámara; `keys(t,[(t0,x,y,z),…])` la interpola con suavidad. Los textos van en **píxeles de pantalla** (0-1920, 0-1080) y no se mueven con la cámara; `label` ancla en el mundo. `st.P(x,y)` pasa de mundo a píxeles (divide entre `st.k`).
`st.alpha` atenúa todo lo que se dibuje a continuación (devuélvelo a 1).

## 2. Cuerpos
`st.body(primitivas, material, at=(x,y), ang=0, op=1, scl=tamaño, T=grosor, seed=n, blur=0, **cambios_de_material)`
Las primitivas se funden entre sí: `(tipo, operación, k, …)`, con operación 0 = suma, 1 = resta, y `k` = radio de fusión (grande → gota, pequeño → arista).
| tipo | parámetros |
|---|---|
| `'e'` elipse | cx, cy, rx, ry, ángulo |
| `'b'` caja redondeada | cx, cy, semiancho, semialto, ángulo, radio |
| `'c'` cápsula cónica | x1, y1, r1, x2, y2, r2 |
| `'p'` polígono convexo | cx, cy, [(x,y)…], redondeo |

Una célula que se divide son dos elipses con `k` alto que se separan. `scl` es la escala de textura y luz: ponlo al tamaño del objeto completo. `mode=1`: solo suma luz (halo, velo); `mode=2`: mancha plana.

## 3. Materiales
`M(deep=sombra, base=color, rim=borde de luz, ac=opacidad en el centro, ae=en el borde, rimk, sss, spec, tex, gran, bump, halo, halor, stripe…)`.
Listos: `STEM` naranja, `REST` ámbar, `PROG` verde, `TERM` magenta, `NUC`, `MITO`, `CHROM`, `RBC`, `WBCM`, `PLT`, `NEU`, `MUS`, `EPI`, `PIG`, `BONE`, `DER`, `ECT` azul, `MES` rojo, `END` amarillo, `LEAF`, `BARK`, `ENA`, `DEN`, `PUL`… **El color significa siempre lo mismo** en todo el video.
Translúcido y vivo: `ac` .5, `ae` .93. Hueso, diente, madera: `ac` 1. Textura visible: `tex` .2-.45.

## 4. Líneas, puntos, fondo
`st.line([(x,y[,ancho[,intensidad]])…], color, w=, inten=, halo=, alpha=)` luz; `alpha` alto la hace sólida. `st.dots([(x,y,r,desenfoque,r,g,b,alfa,modo)…])` en luz lineal (usa `lin('#hex')`).
`bgd(st, DARK|PLUM|TEAL|WARM|GREEN)` pone fondo y polvo vivo: el ambiente de citoplasma. Cambia de paleta entre secciones y según el tema (sangre → `WARM`, planta → `GREEN`).
Ayudas: `arrow, ring, curl, cross, check, tbar, rays, scrim, bilayer, actin, mol, regs`.

## 5. Escenas y tiempo
Cada escena son dos funciones: `x1(st,t)` dibuja y `o1(st,t)` escribe. `t` es el **segundo absoluto de la voz**, así que no hay que sincronizar después.
```python
from piezas import *
import c17_1 as ant                       # el módulo anterior
def b1(st,t):
    st.cam(*keys(t,[(210,0,0,1),(214,120,0,1.4)])); bgd(st,TEAL)
    blast(st,0,0,260*back(t,210.3,211.1),t,1.,yaw=t*.2)
def o1(st,t): T(st,'Blastocyst',960,1000,130,t,211.0,214.6)
SC=[(200.4,ant.b9,ant.o9),(210.0,b1,o1),(214.8,b2,o2)]     # (inicio, dibujo, texto); la primera repite la última del módulo anterior
render=play(SC)                                             # funde 0,6 s entre escenas en luz lineal
```
La primera entrada de `SC` repite la última escena del módulo anterior: así la unión entre tramos funde igual a los dos lados. El inicio de la segunda va **≥ 0,35 s después** de la frontera del módulo; si no, hay un salto.
Movimiento: `eo` (frena), `eio` (arranca y frena), `back` (se pasa y vuelve), `ss`, `ramp`, `wob(t,i)` (temblor vivo), `h1(i,s)` (azar fijo). Nada depende del fotograma anterior: todo es función de `t`.

## 6. Crear una pieza nueva
1. Mira la figura de la clase y haz el inventario de sus partes, posiciones y colores.
2. Escribe `def pieza(st,x,y,s,t,op=1.)` con cuerpos de atrás hacia delante: sombra → cuerpo → interior → detalle → brillo. Mide 200-400 px de mundo con `s=1`.
3. Dale vida: respiración con `wob`, partes que se mueven, contenido que circula. Una pieza quieta parece un sticker.
4. Hazla construible: parámetro `g` (0→1) o `g(nombre)` por capa, como `tooth`.
5. Comprueba con `herr.py hoja` a 1:1 y compárala con la figura original. Verdad anatómica primero.
6. Si salió buena, añádela a `piezas.py` y a `catalogo.py`.

## 7. Errores conocidos
- **Pliegues rectos o esquinas de luz dentro de un cuerpo grande** (varias formas fundidas): baja `T`, el grosor donde se curva la superficie, a un 40-60 % del semigrosor de la parte más fina. Es lo que más delata una pieza hecha con prisa.
- Un rótulo a la izquierda necesita ≈ 400 px libres: comprueba con el zoom final de la cámara, no con el inicial.
- `from X import *` no exporta `_c`: escribe `from soma import _c`.
- No reutilices como variable los nombres `n, t, st, W, T, M, L` dentro de bucles con piezas.
- Rótulos cortados: el ancho real sale de `twidth(txt,tamaño,'s'|'d',peso)`; nada pasa de x = 1860 ni empieza antes de 60.
- Tejidos completos (`gut`, `skin`) cuestan ≈ 0,5 s por fotograma; el resto, 0,15-0,3 s.
- Puntos en masa con modo 0 suman luz y queman: baja el color o usa modo 1.
