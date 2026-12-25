# Estilos: qué hace muy bien Blender y qué hace mal

Para decidir, con la imagen delante, si Blender es la herramienta. Los dos primeros estilos se ven en `estilos.jpg`.

**Marcas:** ✅ probado en un video completo · 🟡 sirve con condiciones · 🧪 sin probar, buen pronóstico · ⛔ no usar

## El fuerte absoluto: escenarios y estructuras
Ciudades, puentes, viaductos, interiores, calles, fachadas, ruinas, fábricas, torres. Aquí Blender destaca mucho, por cinco razones:
1. **Son geometría dura.** Un muro no cambia de forma: se mide, se coloca y se queda quieto.
2. **La perspectiva se puede medir** en la imagen, así que la cámara 3D coincide con la original casi al píxel.
3. **La cámara se mueve de verdad.** Lo cercano se desplaza más que lo lejano, sin que nada se derrita ni cambie entre cuadros.
4. **Todo es un número**: la lámpara se apaga en el segundo 16,15, la cámara retrocede 5 metros.
5. **No se parece a un video de difusión**, y no cuesta créditos.

## Lo que Blender hace mal: lo orgánico
Un animal o un rostro vive de piel, músculo, pelo y miles de microgestos. Modelado por código parece un muñeco, y la imagen proyectada se estira en cuanto se mueve. Se probó y se descartó.

## Catálogo
| Estilo | | Lo que gana | Lo que flojea | Cámara |
|---|---|---|---|---|
| **Escenario cinematográfico realista** (ciudad de noche, puente, niebla, lluvia) | ✅ | La niebla esconde las uniones; luces, reflejo en mojado y siluetas dan vida | De cerca se nota la textura. El sol duro es más difícil: su sombra ya viene pintada y no se mueve | Retroceso, avance corto, grúa, lateral |
| **Interior ilustrado** (acuarela, gouache, tinta) | ✅ | El trazo a mano perdona; se puede dar la vuelta entera y encender o apagar luces | Hay que inventar lo que la imagen no muestra. Estampados repetidos en espejo | Hasta 360° |
| **Arquitectura** legendaria, antigua o de fantasía | ✅ motor · 🧪 video entero | Piedra, madera, agua y clima reales; medidas de verdad | Con materiales escaneados, cada cuadro final tarda 6-14 min sin GPU | Libre. Ver `arquitectura.md` |
| **Miniatura** de fieltro, plastilina o juguete, un solo sujeto de frente | 🟡 | Un movimiento algo rígido se lee como juguete | Solo gira unos 10-15°. Pelaje largo, no | Casi fija, con paralaje |
| **Gente en silueta**: de espaldas, a contraluz, lejos | 🟡 | Marcha con apoyo real, sin pies que resbalan; cientos a la vez | Más de 400 píxeles de alto y se ve el maniquí. Nunca la cara | La que pida el escenario |
| **Vehículos** que pasan, de noche o a media distancia | 🟡 | Chapa, faros y reflejos salen muy bien | El modelo incluido es un sedán o cupé de los 70 sin logotipos; otro coche hay que modelarlo | Que no se queden en primer plano |
| **Maqueta o diorama**, isométrico, low-poly | 🧪 | Todo es geometría simple y luz | El detalle se modela pieza a pieza | Libre |
| **Teatro de papel**, collage por capas | 🧪 | Es el método de capas en su forma más pura | Los personajes se mueven como recortes | Lateral, avance |
| **Interior realista** (loft, fábrica, biblioteca) | 🧪 | Mismo método que la habitación | Sin trazo que disimule: exige más resolución y menos giro | Avance, giro corto |
| **Paisaje** con niebla, montaña, desierto | 🧪 | Capas muy lejanas: casi no hay uniones | Bosque o hierba de cerca | Grúa, lateral lento |
| **Nave, tren, barco**, máquina enorme en su lugar | 🧪 | Superficie dura, luces, humo | Mar en primer plano pide GPU | Libre |
| **Objeto por dentro**, cómo funciona | ✅ | Ver [`make-video-experimental-blender`](../../make-video-experimental-blender/README.md) | | |
| **Animal vivo**, criatura realista | ⛔ | | Parece un muñeco | |
| **Persona de cerca**, rostro, manos, labios | ⛔ | | Maniquí | |
| **Personaje de anime** que actúa | ⛔ | | Rígido | Ver [`anime`](../../anime/README.md) |
| **Fuego, ola o tela** como protagonista en primer plano | ⛔ sin GPU | | Cada cuadro tarda demasiado para verse bien | |

**Mezcla** 🧪: el escenario en Blender y el personaje en un clip de difusión, con un cuadro del render como inicio y otro como final.

## Leer la imagen antes de prometer
| Pregunta | Si la respuesta es mala |
|---|---|
| ¿Se ven líneas rectas que huyen a un punto? | Sin eso no hay calibración: movimiento mínimo, solo paralaje |
| ¿El protagonista es estructura o ser vivo? | Si es vivo, ⛔ |
| ¿Qué tapa cada cosa cercana? | Lo tapado hay que inventarlo: menos recorrido de cámara |
| ¿Cuánta gente hay y a qué tamaño? | Los que pasan de 400 píxeles se quitan, se alejan o entran cortados por el borde |
| ¿Mide al menos 1.000 píxeles por lado? | Se amplía ×2,5 aquí; se pide el original si existe |
| ¿Qué movimiento pide? | Retroceder o terminar en el encuadre original es lo más seguro. Girar obliga a inventar |

## Cuánto puede moverse la cámara
- **Hacia atrás, terminando en el encuadre de la imagen:** lo mejor. Todo lo que se ve ya estaba en la imagen y el último cuadro usa su máxima nitidez. En la ciudad fueron 5 m con lo más cercano a 9 m.
- **Hacia adelante:** igual, pero la nitidez baja. No acercarse más de un 30 % a lo que esté en primer plano.
- **Lateral o grúa:** hasta un 5-8 % de la distancia al objeto principal; más, y aparecen huecos.
- **360°:** solo en interiores, construyendo las otras tres paredes. En una ciudad habría que inventarla casi entera.
