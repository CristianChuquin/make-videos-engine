# Render en una GPU alquilada

Sirve cualquier máquina Linux con una tarjeta NVIDIA RTX (núcleos de trazado de rayos) y OptiX. Medido con una L40S.

## Antes de alquilar
Todo se prueba gratis en la CPU: escenas terminadas, fotos de todo el video revisadas y el paquete ensayado en una carpeta limpia. La GPU solo repite lo que ya funciona.

```bash
bash gpu/paquete.sh ejemplos/lavadora p.tgz          # motor + escenas + cachés en un solo archivo
mkdir ensayo && tar xzf p.tgz -C ensayo && cd ensayo
MODO=medir N=1 DEV=CPU PC=15 SPP=2 ESCENAS="escA.py:rA escB.py:rB escC.py:rC" FR_rA=6 FR_rB=50 FR_rC=77 ./arranca.sh
```
Debe terminar con `errores: []` y dejar `hoja.jpg`.

## En la máquina
1. **Medir** (≈ 3 min): `MODO=medir N=8 DEV=OPTIX PC=85 SPP=24 ESCENAS="…" FR_rA=… ./arranca.sh`. Da los segundos por cuadro; con eso se eligen tamaño y muestras.
2. **Una de cada 10**: `MODO=render SOLO_PASO=1 PASO=10 ESCENAS="escC.py:rC:32 escA.py:rA:40 escB.py:rB:24" env/bin/python trabajo.py`. El tercer número son las muestras. Se mira el video entero y se corrige.
3. **El resto**: lo mismo con `PASO=1` y sin `SOLO_PASO`. Es reanudable: solo rinde los cuadros que faltan.
4. **Empacar allí**: `nice -n 19 env/bin/python revela.py rB rB.mp4 2`. Queda un video de 10 bits y su `.json`; los EXR no se bajan.
5. **Apagar la máquina** en cuanto los archivos estén fuera y comprobados con SHA-256. El texto y la voz se ponen en la CPU.

## Medidas (L40S, 8 procesos, 1632 × 918 llevado a 1080p)
| Escena | Muestras | Cuadros | Segundos por cuadro |
|---|---|---|---|
| Habitación real (`escA`) | 40 | 618 | 1,19 |
| Microscópica (`escC`) | 32 | 496 | 1,13 |
| Estudio (`escB`) | 24 | 3.444 | 1,24 de media; hasta 2,0 con agua, ropa y cuba translúcida |

Un video de 2:30 pidió 1 h 45 min de máquina, con mediciones, correcciones y empaque incluidos.

## Trampas
- Muchos objetos transparentes apilados salen **negros** (se acaban los rebotes): se ocultan, no se desvanecen.
- Con pocos núcleos de CPU, más procesos no ayudan.
- Nunca `pkill -f` en una orden que contenga ese mismo nombre: se mata a sí misma.
- La hora de fin se calcula con el tramo más pesado, no con el más rápido.
- La escena larga se empaca por mitades mientras se rinde: así los textos avanzan en paralelo.
