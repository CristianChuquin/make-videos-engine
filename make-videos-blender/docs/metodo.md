# Método: de una imagen a una escena 3D

## Índice
1. Archivos · 2. Medir la cámara · 3. Capas y relleno · 4. El suelo · 5. Colocar en 3D · 6. Gente y autos · 7. Luz, niebla y reflejos · 8. Render · 9. Acabado · 10. Sonido · 11. Giro de 360° · 12. Tiempos medidos · 13. Fallos conocidos

## 1. Archivos del motor (`motor/`, con `PYTHONPATH` apuntando ahí)
| Archivo | Para qué |
|---|---|
| `camara.py` | rejilla para medir, punto de fuga, altura de cámara, vista de planta |
| `frames.py` | ficha de una carpeta de frames; comparar color; calco de bordes |
| `relleno.py` (+ `pm.c`) | reconstruye lo que tapaba un objeto |
| `sr.py` | amplía ×2,5 con nitidez |
| `bl.py` | escena de Blender: capas, muros, suelo mojado, luz, niebla, cercas, cámara, render reanudable |
| `gente.py`, `multitud.py` | peatones con marcha real; muchedumbre sin choques; tráfico con faros y reflejos |
| `auto.py` | sedán y cupé de los 70 |
| `humo.py` | columnas de humo simuladas |
| `acabado.py` | humo, neblina, balizas, resplandor, grano |
| `sonido.py` | ambiente, pasos y autos sincronizados |
| `revisa.py`, `monta.sh` | control de calidad con números; video final |

## 2. Medir la cámara (de esto depende todo)
La cámara está en `(0,0,HC)` y mira a +Y: `x = VX + X·F/Y`, `y = VY + (HC−Z)·F/Y`.
1. `camara.py rejilla` amplía y aclara zonas con coordenadas. Se leen puntos de ahí, nunca a ojo.
2. `fuga([...])` con 3 o más rectas paralelas en la realidad (bordillo, baranda, juntas) da `VX, VY`.
3. **Horizonte y altura:** con gente de pie, `por_personas([(pies, cabeza), ...])`. Sin gente, un objeto de medida conocida (puerta 2,1 m, mesa 0,75 m, escalón 0,17 m).
4. `F`: entre 1,2 y 1,8 veces el ancho para fotos normales. Un error de `F` solo estira la profundidad, no descuadra la imagen.
5. **La prueba:** `camara.py planta`. Visto desde arriba, el suelo debe dar juntas paralelas y losas de tamaño creíble, y las personas, estelas inclinadas. Si las juntas se abren o se curvan, se corrige antes de seguir.
Rampas: tienen otro punto de fuga; pendiente = (VY del llano − VY de la rampa) / F. Va en `altura(Y)`.

## 3. Capas y relleno
- Una capa por **grupo de profundidad**, no por objeto. La ciudad usó ocho: fondo, viaducto, estribo, pilar, casas, follaje, baranda y piso.
- Contornos con polígonos leídos en la rejilla. En lo que se borra (gente, autos) el polígono es generoso: incluye pies, sombra y reflejo.
- Todo lo que se vaya a mover en 3D **se borra de la imagen**; si no, queda un doble quieto.
- `rellena(img, hueco, bad=prohibido, plano=26, kd, ky, ener)`. `plano` separa la luz suave del detalle; `kd` y `ky` castigan copiar desde lejos en horizontal o vertical. `membrana` sirve para rellenar liso.
- Solo hace falta rellenar una banda alrededor del borde: lo que se destapa es `recorrido × distancia al punto de fuga / profundidad`, unos 30-70 píxeles.
- Cada capa se amplía con `sr.amplia` **después** de rellenar.

## 4. El suelo
Es lo que más se ve en movimiento. El relleno automático sale borroso en un suelo con mucha gente encima. Lo que funcionó (`ejemplos/ciudad/suelo.py`):
luz suave ajustada a la imagen × juntas, grano, charcos y líneas pintadas **calculados en metros reales**, y la imagen original donde está limpia. Las juntas nuevas se alinean con las viejas usando la vista de planta.

## 5. Colocar en 3D (`bl.py`)
- `plano(nombre, archivo, D, caja)`: capa a una profundidad, o `D(px,py)` si va en fuga. En una pieza recta que se aleja, `1/profundidad` crece en línea recta por la imagen.
- `muro(nombre, archivo, X, z0, z1, Y0, Y1)`: barandas y muros paralelos a la mirada.
- `piso(archivo, X0, X1, Y0, Y1, mojado, altura, desvio)`.
- Dos capas pegadas a la misma profundidad parpadean en cuadros negros: se separan unos metros.
- Una capa plana se corta en línea recta donde cruza un muro: se dobla con `D(px,py)`.
- **Primera prueba:** rendir el cuadro donde la cámara está en el encuadre original y pasar `revisa.py encuadre`.

## 6. Gente y autos
- `Persona`: el pie apoyado queda fijo en el suelo y la rodilla se resuelve desde ahí; gira sobre el talón, luego el tobillo, luego el antepié. Abrigos, sombreros, mochila, maletín, bolso.
- `llena(P, n, carriles, profundidades, segundos)` reparte peatones sin que se crucen en toda la toma. **Los que pasan cerca se colocan a mano** y se define dónde terminan.
- Los primeros planos entran cortados por el borde: silueta fuerte, poco detalle.
- `Trafico`: todos los autos de un carril comparten la misma variación de velocidad, así no se alcanzan.
- El modelo es para siluetas. Si la imagen exige verlos de cerca, se vuelve al catálogo.

## 7. Luz, niebla y reflejos
- La imagen va como **emisión pura**: no necesita luces y no tiene ruido. La luz solo ilumina lo nuevo.
- `mundo()`: claro arriba y al frente, oscuro detrás de la cámara. Por eso quien va de espaldas queda en silueta.
- Niebla por distancia en cada material: `NIE = [color, distancia, forma]`. El color se toma de la imagen, en la zona lejana. Si lo cercano se ve lechoso, sube la distancia.
- Los faros **no se reflejan de verdad** en el piso: ensucian con ruido. Se usan `mancha(..., raya=True)`.
- Sombra de contacto bajo cada persona y auto. Sin ella flotan.

## 8. Render
- EXR de medio rango: el resplandor necesita valores por encima de 1.
- **Por franjas:** la parte sin gente ni autos con 7 muestras; la que se mueve, con 14-18 y `DN=1`.
- `rinde()` salta los cuadros hechos: si la máquina se reinicia, se lanza la misma orden.
- Un solo proceso. Dos a la vez tardan más que uno.
- Se rinden primero los cuadros pares: a mitad del tiempo ya hay un borrador completo a 12 por segundo.
- `DEV=OPTIX` rinde en GPU, solo en la máquina alquilada (`gpu.md`).

## 9. Acabado
Va después del render y se rehace en minutos. Orden: neblina, humo, balizas, resplandor, grano. El resplandor usa la luz real del cuadro, así que un faro que sale de pantalla apagaba su halo de golpe: `cierra(o, f, fuera)` lo sigue dibujando.

## 10. Sonido
`Pista`: rumor, pasos en cada apoyo real, autos con su posición, clic. Pico por debajo de −6 dB: un interruptor a −6 sobre una sala en silencio asusta.

## 11. Giro de 360° (interior)
Ejemplo completo en `ejemplos/habitacion`. Lo que la imagen muestra se proyecta; las otras tres paredes, el resto de los muebles y lo que se ve por la ventana se construyen.
- **Texturas con la mano de la imagen** (`pintura.py`): `acua` pinta acuarela con el grano medido en la imagen; `rect` endereza una tela de la imagen y `nitida` la redibuja con borde limpio.
- **Contorno de tinta** en todo lo nuevo, con temblor, igual al de la imagen.
- Luz calculada una vez por vértice y pasada por una rampa de pocos tonos: queda pintada, no 3D.
- La cámara gira y además se desplaza en un círculo de unos 40 cm: sin eso parece una foto esférica.
- El giro dura al menos 14 s. Más rápido no se disfruta.
- Encender o apagar: dos versiones de cada textura y una mezcla que cambia en 3 cuadros. Al apagar, entra la luz de la ventana con la sombra de los objetos.

## 12. Tiempos medidos (2 núcleos, sin GPU)
| Trabajo | Ajuste | Tiempo |
|---|---|---|
| Ampliar una capa | 816×1456 → ×2,5 | 50 s |
| Capas de la ciudad, todas | | 7 min |
| Ciudad, franja de abajo (gente, autos, piso) | 1080×910, 18 muestras, `DN=1` | 27-32 s por cuadro |
| Ciudad, franja de arriba | 1080×1040, 7 muestras | 4 s por cuadro |
| Habitación | 1080×1434, 16-24 muestras | 13 s; 17-21 s en el tramo final |
| Acabado | 1080×1920 | 0,5 s por cuadro |
| **Ciudad completa** | 20 s, 480 cuadros | **5 h** (45 min de construcción, 4 h de render) |
| **Habitación completa** | 18 s, 432 cuadros | **4 h** |

Regla para el aviso: **cada 10 segundos de video son unas 2 h de render, más 1-2 h de construcción por imagen distinta.**

## 13. Fallos conocidos
- **Fundir el color con enteros:** `foto+3` en 8 bits da la vuelta en los blancos y arruina el ajuste. Siempre a decimales primero.
- El relleno por parches elige trozos lisos: subir `ener`.
- Barandas con restos de la persona que tapaban: borrar también esa franja.
- Peatón que camina fuera de su plataforma: comprobar el último cuadro, no solo el primero.
- `MB=0` en la habitación no apaga el desenfoque: cualquier valor lo enciende. Para apagarlo, no se define.
- `Error opening the library` de CUEW: inofensivo.
