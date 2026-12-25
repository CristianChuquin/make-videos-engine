# Motor de arquitectura (`arq3d`, sobre `mec3d`)

## Índice
1. Esqueleto · 2. Materiales · 3. Piezas · 4. Agua · 5. Clima y atmósfera · 6. Cielo y sol · 7. Vegetación y vida · 8. Cámara · 9. Textos · 10. Tiempos · 11. Fallos conocidos

`from arq3d import *` trae también todo `mec3d` ([guía del motor base](../../make-video-experimental-blender/docs/motor.md)). **Metros reales, Z arriba, frente hacia −Y, todo función pura de `t`.**

## 1. Esqueleto
```python
import sys,os; sys.path[:0]=['arq']
from arq3d import *
PI=pbr('sillar','large_sandstone_blocks_01',tam=6.,musgo=.25,chorreo=.5); LO=pbr('losa','cobblestone_floor_04',charco=1.,isla=False)
obj('muro',*mueve(muro(12,6,.8,huecos=[(-1.2,1.2,0,2.6,'medio')]),(0,0,0)),PI); obj('arco',*mueve(arco(2.4,.9,.55),(0,-.05,2.6)),PI)
obj('piso',[(-40,-40,0),(40,-40,0),(40,40,0),(-40,40,0)],[(0,1,2,3)],LO)
cielo('wasteland_clouds_puresky',.9,giro=60); s,d=sol(215,24,2.6,'#ffdcae',1.2)
C=CamA([(0,(-9,-14,1.7),(0,0,3),None,28,8),(10,(-6,-12,1.7),(0,0,3),None,28,8)],recta=True)
def frame(t):
    C(t)                                                       # y mar(t), gotas(t), aves(t)
    if quieto(): return                                        # llamadas del desenfoque: solo posiciones
    clima(t=t,mojado=1,lluvia=1,charco=1)                      # t SIEMPRE: mueve agua, anillos y cascadas
    return aire(C,t,niebla=.004,alto=25,sol_=d,halo=.4,lluvia=1,viento=(2,0),pts=dict(clave=(0,-.1,4.)))
if __name__=='__main__': run(frame,[(0,10)])
```
Variables de siempre: `FR`, `PC`, `SPP`, `OBT`, `DEV`; y `MATS` (carpeta de materiales).

## 2. Materiales: `pbr(nombre, id, …)`
| Mando | Efecto |
|---|---|
| `tam` | metros que ocupa la foto. Por defecto, su medida real |
| `eje='x'·'y'·'z'` | **madera**: dirección de la veta, con testa en los extremos |
| `tinte`, `sat`, `luz` | color de la obra |
| `var`, `rompe`, `isla` | tono distinto por bloque · rompe la repetición · cada bloque toma otro trozo. `isla=False` en terreno, estatuas y suelos de una pieza |
| `musgo`, `sucio`, `chorreo`, `canto` | desgaste, 0-1. Sigue la forma: hacia arriba, en juntas, en aristas |
| `charco` | 0-1, **solo en suelos**: cuesta tiempo en todo lo demás |
| `metal`, `oxido` | bronce con verdín |
| `real` | relieve verdadero en metros; exige malla densa |

## 3. Piezas (devuelven `(V,F)`; se colocan con `mueve`)
| Función | Notas |
|---|---|
| `muro(L,H,esp,hilada,largo,huecos,caida)` | sillares trabados, frente en y=0. Hueco recto `(x0,x1,z0,z1)`; con arco `(x0,x1,z0,imposta,'medio'·'apuntado')` y encima `arco` a la altura de la imposta. `caida(x)` hace ruinas |
| `arco(luz,prof,canto,n,forma)` | `medio`, `apuntado`, `herradura`, `rebajado`. `prof` = espesor del muro + 10 cm |
| `torre(r,h,…,talud,huecos)` · `cupula(r,esp,alto,ojo)` | sillares en anillo; hueco `(ángulo°, ancho, z0, z1)`; −90° mira al frente |
| `columna(h,r,orden)` · `escalera(n,ancho)` | `dorico`, `toscano`, `palma` · sube hacia +Y |
| `solado(L,W,lado)` · `tejado(L,W)` | losas, cara en z=0 · teja curva; se inclina con `mueve(…, d, 'x', 28)` |
| `tablas(L,W)` · `madero(nombre,a,b,sec,mat)` | tablas a lo largo de X con `eje='x'` · viga entre dos puntos, `eje='z'` siempre |
| `terreno(f,L,W)` + `fbm(x,y,…)` | relieve; `cresta=True` para montaña |
| `escultura(partes,res,suave,pliegues)` | funde conos, elipsoides y cajas en una sola piedra; `('menos',…)` resta. `res` = 1/150 de la altura, o menos cerca |
| `bloques(C,D,R)` | la base de todas: miles de sillares con bisel y golpes |

## 4. Agua
- `Mar(viento,alto,lado,res,rep,z=…)`: océano espectral. **`alto` es la altura real de ola** (.5 calma, 1.4 agitado, 3 temporal). Llega hasta el horizonte. `m(t)` en cada cuadro.
- `agua_clara(color,ola,turbio,corre)` + `lamina(contorno,z,mat)`: estanques, canales, fuentes; se ve el fondo.
- `cascada(p0,p1,alto,v0,caudal,frente)`: el dibujo cae con la gravedad real. `Gotas(n,zona,vel,vida,r)`: salpicadura al pie, `g(t)`.
- El fondo del estanque existe (losas a −.9 m) y el terreno no puede asomar por encima del agua.

## 5. Clima y atmósfera
- `clima(t, mojado, lluvia, charco)` cambia toda la escena: la piedra se oscurece, brilla y forma charcos con anillos. Se puede animar: primero cae la lluvia, luego se moja el suelo, al final aparecen charcos.
- `aire(…)` va en el `return`: `niebla` (.002 bruma, .02 densa), `alto` (metros en que se disipa), `cn` color, `halo` hacia el sol, `lluvia` que cae en 3D y se oculta tras los muros, `viento`; y la gradación: `expo`, `contraste`, `sat`, `sombras`, `luces`, `vin`, `brillo`. Se aplica al revelar: **se ajusta sin volver a rendir** editando el `.json` del cuadro.

## 6. Cielo y sol
`cielo(id,f,giro)` ilumina y se ve; `cielo(None,alt=12,az=200)` es un cielo calculado, probado al atardecer. `sol(az,alt,W,col,ang)` manda la forma. **Sin sol la piedra sale gris y plana**: aun nublado, un sol suave de lado (`W` 1-2, `ang` 3-6). El sol y el punto claro del cielo tienen que coincidir: se gira el cielo. Los cielos `puresky` no traen suelo: la mitad de abajo se tapa con mar, terreno o niebla.

## 7. Vegetación y vida
`hoja_mat(nombre,c1,c2,seca)` · `mata`, `colgante`, `palma` (tronco y copa), `cipres`. Se modelan 3 o 4 distintas y `siembra(nombre,puntos,objetos,giro,esc)` reparte miles sin gastar memoria. `Aves(n,centro)`: bandada lejana, da escala.

## 8. Cámara
`CamA(llaves, recta=True)`: verticales paralelas, como en fotografía de arquitectura. Altura de ojo humano 1,6-1,7 m para que se sienta grande; focal 24-28 en general, 35-50 en detalle. Movimiento lento: menos de 1 m/s cerca. En contrapicado dramático, `recta=False`.

## 9. Textos (modo NARRADO)
| Función | Uso |
|---|---|
| `cuadro(st,t,a,b,título,[(seg,'idea'),…],x,y,w)` | placa de vidrio; las ideas entran una a una. Máximo 3, de 6 palabras |
| `flecha(st,t,punta,origen,a,b,texto,sub)` | crece hacia la parte y late. El rótulo va en la cola |
| `cota(st,t,p0,p1,a,b,'7 m',lado,sep)` | medida; con `CamA(recta=True)` la vertical sale vertical |
| `eti(st,t,texto,p,dx,dy,a,b,sub)` | etiqueta con guía |
| `lupa(im,p,r,z,q,a)` | en `compone()`: amplía un detalle (sin probar) |
`d['p']['nombre'][:2]` da el punto en pantalla. `ACENTO` se define en cada `guion.py`.

## 10. Tiempos (2 núcleos, sin GPU, escena `terrazas.py`)
| Ajuste | Plano general seco | Primer plano con lluvia, cascada y estanque |
|---|---|---|
| Foto de trabajo: `PC=30 SPP=8` | 7 s | ≈ 16 s |
| Borrador bueno: `PC=55 SPP=18` | 37 s | 91 s |
| **Final: `PC=100 SPP=48`** | **347 s** | **829 s** |

**Cuenta honesta.** 2:30 son 4.500 cuadros. A calidad final, aquí serían **430-1.040 horas**: no es viable. En borrador bueno, 45-115 horas. **Un video entero a calidad final necesita GPU.** Sin ella: menos duración, planos generales, o `PC=67 SPP=24`.
Lo que más cuesta: agua en primer plano, `charco` en suelos y hojas cerca de la cámara.

## 11. Fallos conocidos
- **Granos grises en el agua que cae**: la distancia media se ensucia en lo translúcido. Resuelto: se acota con el pase de profundidad. Si aparece en otro material, es lo mismo.
- Refracción en la cascada: lenta y ruidosa. No se usa.
- Anillos de lluvia con ruido 4D: 9 veces más lentos. Van en 2D.
- `viento` fuerte y `lado` corto: el mar se repite a la vista. Sube `lado`.
- Las verticales giran si `recta=False`: es correcto en contrapicado, no en fachada.
- `mueve(…,'z',90)` gira alrededor del origen: gira primero, coloca después.
- **Un archivo de la obra no puede llamarse `piezas.py`, `soma.py`, `kit.py` ni `letras.py`**: tapa al del motor de letras y `rotula.py` falla.
- Un cambio en un material obliga a rehacer los cuadros donde se ve.
