# letras.py — texto con efectos de After Effects que no estorban la lectura

Mira primero `letras.jpg` (cada fila es un efecto a lo largo del tiempo).

**Dos reglas, en este orden de importancia:**
1. El efecto nunca compromete la lectura. La primera versión exageraba: desenfoques anchos, letras lejanas, glifos al azar y nubes de polvo.
2. Ninguna palabra aparece con un simple fundido y ningún titular queda plano.

El punto medio aprobado es **«Apoptosis»**: nace como gotas que se separan en letras (`membrane`), se queda quieta y legible, y solo al final cae como hojas (`leaf`). El lucimiento va en la salida o en la luz, cuando la palabra ya se leyó.

## La regla, medida
Una frase corta se lee entera en **menos de 0,50 s**. `python3 legible.py` lo mide para cada efecto y falla si alguno se pasa. Córrelo si tocas `letras.py`. Valores actuales: 0,23-0,48 s.
Si creas un efecto nuevo: recorrido ≤ 0,4 veces el tamaño, desenfoque ≤ 0,04, cada letra con su forma verdadera desde que aparece, brillo que no tape el contorno.

## Entradas (`fx=`) y salidas (`out=`)
| fx | Qué hace | Úsalo para | Salida pareja |
|---|---|---|---|
| `membrane` | gotas que se separan en letras | títulos, nacimiento, división (el más usado) | `melt` |
| `focus` | cierra de casi nítida a nítida | idea central, calma | `evaporate` |
| `flip` | las letras giran un poco en 3D | cambio, contraste | `evaporate` |
| `drop` | cae corto y rebota apenas | consecuencia, peso | `fall` |
| `slam` | llega algo grande y se asienta con un destello | «Watch out» | `through` |
| `slice` | letras alternas suben y bajan | listas, tejidos | `sink` |
| `trace` | una chispa recorre el contorno mientras se llena | solo números de sección y cifras | `evaporate` |
| `dust` | polvo que acompaña a la palabra | muy de vez en cuando | `evaporate` |
| `lumen` · `glide` · `scan` | texto pequeño: se enciende, desliza, bascula | rótulos · subtítulos · notas | automática |

`out='leaf'`: caída suelta de 2,5 s. Una o dos veces por video, en la palabra que significa caer, morir o soltarse.

Sin `fx`, la elección es automática y estable (misma frase y mismo segundo → mismo efecto en cualquier tramo del render). Pon `fx` a mano cuando el significado lo pida.

## Llamadas
```python
T(st,'Stem cells',960,520,220,t,34.5,36.1,w=640,fx='membrane')          # titular; x,y = línea base en px de 1920×1080
T(st,'Apoptosis',960,640,300,t,968.8,972.8,w=660,fx='membrane',out='leaf')
S_(st,'one cell, two futures',960,640,56,t,a,b,anchor='m')                 # secundario (Geist); alineado a la izquierda por defecto
card(st,t,3,['Embryonic','stem cells'],a,b)                                # tarjeta de sección
tagline(st,t,'key',['Fate narrows'],a,b,y=1000,size=110,at=[seg])          # KEY IDEA (focus) · 'warn' → WATCH OUT (slam)
label(st,'Trophoblast',wx,wy,dx,dy,t,a,b,sub='outer wall',plate=.6)        # etiqueta con guía, chispa y vidrio esmerilado
flare(st,x,y,ancho,color,intensidad); glass(st,x,y,w,h,r,a)                # destello y placa sueltos
```
`hl=(i0,i1,color)` colorea letras; `acc=` cambia el color de la luz; `dur` y `step` ajustan el ritmo.

## Materia
La letra grande tiene volumen suave iluminado desde la misma luz que las células, degradado, sombra teñida (nunca gris) y un barrido de luz al asentarse. Emite un poco de luz al entrar, y el bloom la recoge.

## Reglas de lectura
- Tamaños: titular 110-300, idea central 90-130, secundario 46-64, rótulos ≥ 40. Un video de clase se ve a 1270 px de ancho.
- `a` es el segundo en que la voz dice la palabra. El texto permanece quieto ≥ 1,2 s.
- Una sola entrada grande a la vez; máximo dos líneas de titular. Nada se escribe encima de letras que caen: el subtítulo sale antes.
- Sobre tejido denso: `plate=.55-.66` en `label`, o `scrim(st,y0,y1,.7)` bajo el texto.
- Fraunces no trae «→» ni letras griegas: escribe *becomes*, *Beta-catenin*. «≠», «·» y «–» sí funcionan.
