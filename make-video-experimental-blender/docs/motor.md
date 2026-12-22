# Motor mecánico — cómo se construye una escena (mec3d, Blender 5.3 como módulo de Python)

## Índice
1. Cómo funciona · 2. Esqueleto · 3. Piezas · 4. Mandos por pieza · 5. Materiales y luz · 6. Cámara · 7. Física · 8. Tela y agua · 9. Revelado, capas y texto · 10. Medidas · 11. Fallos conocidos

## 1. Cómo funciona
`bpy` 5.3.1 en Python 3.13, render con Cycles. **Metros reales, diafragmas reales, Z arriba, frente hacia −Y.** Todo es función pura de `t` (segundo de la voz): se puede parar, reanudar y repartir entre procesos.
Cadena: `escX.py` → EXR + JSON → `revela.py` (color) → `rotula.py` (transiciones y texto) → voz.

## 2. Esqueleto
```python
import sys,os; sys.path[:0]=[os.environ.get('MEC','../../mec'),os.path.dirname(os.path.abspath(__file__))]
from mec3d import *; from estado import *                 # estado.py: el reloj físico único del objeto
ac=mat('acero','#7f96a3',.35,coat=.3); g=obj('eng',*engranaje(36,.002,.012),ac)
estudio((0,0,.1),.12); PISO=suelo(.6)
C=Cam([(T0,(-.3,-.5,.3),(0,0,.1),None,46,6),(T1,(.2,-.45,.2),(0,0,.1),None,50,6)])
def frame(t):
    mtx(g,(0,0,.1),Rx(math.pi/2)@Rz(th(t))); C(t)
    if quieto(): return                                    # llamadas auxiliares del desenfoque: solo posiciones
    P(g,acento=pulso(t,V(5,'engranaje')-.1,V(6)))
    return dict(eng=C.pj((0,0,.1)))                         # puntos en pantalla para las etiquetas
if __name__=='__main__': run(frame,[(T0,T1)])
```
Uso: `python3 esc.py carpeta paso desfase`. Variables: `FR` segundos sueltos · `PC` % de 1080p · `SPP` muestras · `OBT` obturador (.5 = 180°, 0 sin desenfoque) · `DEV` CPU u OPTIX · `SUB` suavizado de la tela.
**El motor llama a `frame` tres veces por cuadro** (antes, después y en el centro). Las posiciones van con `mtx`; las mallas que cambian de forma, después de `if quieto(): return`.

## 3. Piezas (devuelven `(V,F)`; `obj(nombre,V,F,material)` las crea)
| Función | Para |
|---|---|
| `torno(perfil,n)` + `redondea(perfil,r)` | todo lo que es de revolución: ejes, poleas, carcasas, vidrio, botellas |
| `placa(contorno,huecos,h,bisel)` | chapas y soportes con agujeros. `circ`, `rect` dan contornos |
| `barra(perfil,h,bisel)` | perfiles con puntas agudas, donde `placa` saca picos |
| `caja(dx,dy,dz,bisel)` · `tornillo(d,h)` | bloques · tornillos hexagonales |
| `tubo(camino,r)` + `curva(puntos)` | mangueras, tubos, cables, chorros |
| `helice(p0,p1,R,vueltas)` | eje de un resorte; se recalcula cada cuadro con `pos(o,tubo(...)[0])` |
| `engranaje(Z,m,ancho)` | dientes de evolvente. Dos engranan si comparten módulo y distan `m(Z1+Z2)/2` |
| `banda(c1,r1,c2,r2,ancho,esp)` | correa abierta con costillas y largo real |
| `perforado(R,y0,y1,paso,rh)` | tambor con agujeros de verdad |
`une([...])` junta piezas, `mueve(VF,d,eje,grados)` las coloca, `solidifica` da espesor, `suaviza` subdivide. Padres: `vacio(nombre,padre)`.
**Mide siempre** (`V.min(0), V.max(0)`): una pieza mal girada se descubre en segundos.

## 4. Mandos por pieza: `P(obj, …)`
| Mando | Efecto |
|---|---|
| `acento` · `ac2` | tiñe de naranja (lo que se explica) o turquesa (agua, respuesta) |
| `brillo` | la pieza emite un poco de luz: .05-.35 |
| `fan` + `rim` | se desvanece; `rim` deja solo el borde, como rayos X (.3-.6) |
| `malla` | alambre |
| `barr=1, bar=z` | barrido: lo que está por encima de `z` desaparece, con filo naranja y alambre debajo |

## 5. Materiales y luz
- `mat(nombre,color,rugosidad,metal,coat,bump=(escala,fuerza,tipo))`; tipos: `ruido`, `cepillo`, `tela`, `concreto`. Vidrio: función `vidrio` de `ejemplos/lavadora/lavadora.py` (deja pasar la luz; el vidrio normal deja negro el interior).
- `estudio(centro,radio)`: principal arriba-izquierda, dos contraluces fríos, cenital y relleno cálido. Fondo azul petróleo casi negro. `suelo()` se funde con el fondo.
- Escena real: `mundo('interior',.2,ver=True,sat=.25)` (los entornos vienen dentro de Blender, CC0), **un sol que entra por una ventana con marco** y un relleno frío del lado de la ventana. Sin sol la imagen sale plana.
- Naranja y turquesa **reservados**: nada más en la escena puede tener esos colores.

## 6. Cámara
`Cam([(t,posición,objetivo,foco|None,focal,f)…])`. Movimiento continuo; un corte es otra `Cam`. La llave llega **antes** de la palabra, no después. Focal 42-54 en general, 60-70 en detalle. Deja aire a un lado para el texto.
Si el objeto gira a miles de rpm: cámara lenta declarada (`SLOW MOTION ×0.02`).

## 7. Física
Un solo archivo `estado.py` con: velocidad, escala de tiempo `ts(t)`, ángulo integrado, niveles, fuerzas. Todo sale de ahí: imagen, contadores y simulación. **Cada número que dice la voz se calcula en `estado.py` antes de generar la voz.** Los vaivenes reales suelen ser milimétricos: se exageran con rótulo (`MOTION ×8`).

## 8. Tela y agua
- `tela.c` + `tela.py`: prendas que chocan entre sí, contra el tambor y las aletas, en el sistema que gira (gravedad girada, centrífuga, Coriolis, agua). `ropa.py` guarda una caché `ropa.npz`; la escena la lee. 6.100 puntos ≈ 2 s de cálculo por segundo de video. **Carga ligera** (un tercio del tambor): con más ropa gira en bloque y no se ve la caída.
- Agua: malla con superficie de olas cortada por el recipiente (`_agua` en el ejemplo). Chorros: `tubo` con radio que tiembla. Gotas: trayectoria recta calculada.

## 9. Revelado, capas y texto
- `revela.py carpeta salida.mp4`: color final a 10 bits; si el cuadro trae `pases=True` (llama a `pases()` en la escena) guarda además alambre, color plano y reflejos.
- `rotula.py guion.py salida.mp4`: `FUENTES`, `PISTA`, `textos(st,t,d)` y `compone(...)`. Herramientas: `eti` (etiqueta con guía; se voltea sola si no cabe; **`fija=(x,y)` en piezas que giran**: el texto se queda quieto y solo la guía sigue a la pieza), `dato` (medidor en vivo), `tit`, `sub`, `num`, `banda_` (sombra bajo el texto), `franjas` (capas en diagonal), `panel` (imagen flotante).
- Las escenas real y de estudio **comparten las llaves de cámara** (`tomas.py`): por eso la transición casa.

## 10. Medidas (22-dic-2026)
| Dónde | Ajuste | Tiempo por cuadro |
|---|---|---|
| CPU de 2 núcleos | 33 %, 3 muestras | 4-16 s |
| CPU de 2 núcleos | 40 %, 5-8 muestras | 8-35 s |
| CPU de 2 núcleos | 1080p, 48 muestras | más de 14 min |
Con GPU, en [gpu.md](gpu.md).

## 11. Fallos conocidos
- Un módulo no puede llamarse igual que su biblioteca (`tela.py` y `tela.so`): la biblioteca es `libtela.so`.
- `placa` con esquinas muy agudas saca picos: usa `barra`.
- `hacia(dirección,'Y')` si la pieza se torneó (su eje es Y).
- Micro o macro: el desenfoque depende de la escala. Si todo sale borroso, sube `f` (en escenas de varios metros ficticios, .25-.35).
- La cámara microscópica debe apartar lo que pasa pegado al lente.
- Un cambio en la escena obliga a rehacer sus cuadros: borra solo esos.
