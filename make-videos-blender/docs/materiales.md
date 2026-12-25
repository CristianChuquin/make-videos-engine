# Materiales y cielos de bibliotecas libres

**Regla:** solo licencia CC0 y descarga legítima. Se anota cada uno en `LICENCIAS.csv` (lo hace `baja.ps1`). Pixabay o Pexels sirven para una foto suelta, pero su licencia no es CC0 y no traen mapas de relieve ni de rugosidad: **un JPG suelto se ve plano**. Se prefieren materiales escaneados completos.

| Biblioteca | Qué tiene | Licencia |
|---|---|---|
| **Poly Haven** (polyhaven.com) | piedra, madera, roca, teja, metal, corteza; cielos reales de alto rango. Trae medida real en metros | CC0 · **la probada** |
| ambientCG (ambientcg.com) | miles de materiales con los mismos mapas | CC0 · sin probar aquí; hay que renombrar los mapas |

## Bajar (Windows, con `arq/baja.ps1`)
```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File baja.ps1 -Busca "marble,roof_tiles,sandstone"       # nombres disponibles
powershell -NoProfile -ExecutionPolicy Bypass -File baja.ps1 -Dest materiales -Mat "marble_01,weathered_planks" -Cielo "kloofendal_overcast_puresky" -Res 2k
```
El motor los busca en `arq/mat` o en la carpeta que indique la variable `MATS`.

Cada material son 5 mapas (`_col`, `_nor`, `_rug`, `_alt`, `_ao`) y `<id>.txt` con su medida.
**Resolución:** 2K para casi todo; **4K** para lo que llena la pantalla de cerca; **cielos 8K en el render final** (en 2K las nubes salen borrosas).

## Ya probados
| Para | Material |
|---|---|
| Sillares grandes | `large_sandstone_blocks_01` (`tam=6`: es una foto de muro y así aporta solo la piel de la piedra) |
| Muro ya aparejado, lejos | `medieval_blocks_05`, `white_sandstone_blocks_02`, `mossy_sandstone`, `castle_brick_07` |
| Roca, y piel de sillar o de estatua | `rock_face_03`, `cliff_side`; veteado: `marble_cliff_01` |
| Suelos | `cobblestone_floor_04`, `monastery_stone_floor`, `large_sandstone_blocks_01` |
| Madera modelada pieza a pieza | `rough_wood` (también `oak_veneer_01`) |
| Madera como superficie entera | `weathered_planks`, `dark_wooden_planks`: traen sus propias juntas, no van en tablas sueltas |
| Metal, tronco | `rusty_metal_02`, `bark_willow_02` |
| Bajados, sin usar aún | `marble_01`, `clay_roof_tiles_02` |
| Cielos | `kloofendal_overcast_puresky` (gris), `wasteland_clouds_puresky` (nubes con sol), `belfast_sunset_puresky` (ocaso), `kloofendal_48d_partly_cloudy_puresky`, `kloppenheim_07_puresky` |

## Que no se note la foto
- `tinte`, `sat` y `luz` llevan cada piedra a la paleta de **la obra**, no a la de la foto.
- El aparejo lo pone la geometría (`muro`, `arco`, `solado`); la foto pone poros y manchas.
- `var` cambia el tono de cada bloque, `rompe` evita la repetición, y musgo, chorreo y cantos gastados se calculan según la forma del edificio.
