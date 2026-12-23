# Auditoría 33: vectores_05B

23-12-2026. No se ha tocado nada de `vectores_05B/`. No he vuelto a medir perplejidad: las que cito salen de pérdidas ya guardadas.

## Veredicto
**Las cifras son correctas; la conclusión y la recomendación dicen de más.** Tabla del examen, intervalos y bytes se reproducen. Pero la mejora de 64 estados se midió contra un códec con una escala por columna mala. En las mismas 512 ventanas, el códec de 4 estados con la escala buena (dato guardado en `compensacion_05B`) **empata** con los 64 estados. Los 64 estados siguen bajando el error ponderado un 18–20 % cuando ambos llevan la escala buena; falta demostrarlo en perplejidad.

## Fallos
**Medios**
1. **Rival flojo** (`fase2.py:27`, regla `H^½` con recorte). Con los mismos bytes (`cruza.py`):

| Mismas 512 ventanas | 2 bits | 3 bits |
|---|---:|---:|
| Códec de 4 estados, solo cambiando la escala | −28,1 % | −5,9 % |
| 64 estados (escala vieja) frente a ese códec | +3,2 % [−0,1; 7,1] | +0,4 % [−0,2; 1,0] |
| 256 estados (escala vieja) frente a ese códec | −8,2 % [−9,3; −7,1] | −1,5 % [−2,1; −0,9] |
| 64 estados frente a 4 estados con compensación | +86,5 % | +8,5 % |

   Reserva: aquel brazo se calibró con otros textos de `cal` y en GPU. No lo favorece: el códec de allí sale peor que el de aquí. `INFORME.md` no menciona nada de esto; la sección 68 de `AUDITORIA_WEIGHTLAB.md` lo avisa en parte.
2. **El intervalo solo cubre las ventanas, no la suerte al cuantizar.** El mismo códec, ejecutado en los dos trabajos, difiere un −1,4 % [−1,9; −0,8] a 3 bits: un intervalo que excluye el cero sin que cambie el método. Por eso el −1,9 % de 256 frente a 64 estados a 3 bits no está asegurado. Con 8 juegos de signos del Hadamard, el error ponderado de una matriz varía un 4–8 % en `q_proj` 0 y un 3–6 % en `o_proj` 23. La fase 1 usó un solo juego.
3. **Las tablas de 256 estados quedaron a medio aprender.** `gauss.py` da 15 vueltas y 4.096 grupos si hay más de 512 valores. A 3 bits son 2.048 valores. La frase «0,0186 y 0,0185» esconde eso: ver mejora 1.

**Leves**
4. `SHA256SUMS` lista `captura.py`, que no está en la carpeta. La copia de `agentes/reproducibilidad/rescate/vectores/` tiene la huella correcta. Las otras 15 huellas cuadran.
5. «−11,1 %» de 256 frente a 64 estados a 2 bits depende de pocas ventanas: la mediana es −6,4 % y mejora en 344 de 512.
6. La memoria declarada (1,61 GB) es huella física; el máximo residente de los registros del examen es de 2,1 a 2,8 GB. El informe no dice cuál usa.
7. Las 512 ventanas son las mismas que usa `compensacion_05B`: no son dos confirmaciones independientes.

**Bien:** intervalos estables con bloques de 1, 8, 32 y 64 ventanas; ninguna ventana repetida; las tablas se aprenden sin ver pesos ni textos; guardarlas en FP16 cambia el error de media un 0,5 % o menos (hasta un 1,7 % en una matriz); «no queda respaldado» es honesto con AQLM y QuIP#.

## Mejoras medidas
**1. Tablas mejor aprendidas** (`entrena.py`, `tablas_nuevas_fp16.npz`): 40 vueltas más, 8.192 grupos nuevos en cada una. Mismos bytes y mismo decodificador.

| | Ruido gaussiano sin usar, antes → después | Error ponderado, 4 matrices × 8 signos |
|---|---:|---:|
| 64 estados, 2 bits | 0,07262 → 0,07242 (−0,3 %) | −0,3 % ± 0,7 |
| 256 estados, 2 bits | 0,07011 → 0,06972 (−0,6 %) | 0,0 % ± 1,1 |
| 64 estados, 3 bits | 0,01861 → 0,01839 (−1,2 %) | −2,3 % ± 0,7 |
| **256 estados, 3 bits** | 0,01849 → **0,01791 (−3,1 %)** | **−4,8 % ± 0,9** |

Con la escala buena, la ganancia de la última fila en error ponderado baja a −2,0 % ± 1,2: ahí no está demostrada. ± es error estándar entre signos.

**2. Prueba que faltaba: estados y escala juntos** (`mide.py`). Error ponderado con H reservada, 4 matrices × 8 signos:

| | 2 bits | 3 bits |
|---|---:|---:|
| Escala buena, 4 estados, frente al códec | −13,2 % | −19,7 % |
| 64 estados, escala vieja, frente al códec | −16,0 % | −18,8 % |
| **Las dos cosas, frente al códec** | **−28,5 %** | **−35,5 %** |
| 64 frente a 4 estados, ambos con escala buena | −17,6 % ± 1,2 | −19,7 % ± 0,9 |

En este error las dos mejoras se acumulan. **No es perplejidad**: `AUDITORIA_WEIGHTLAB.md` (sección 68) cita un ensayo de 16 ventanas con la escala buena donde 64 estados gana a 2 bits (−26,8 %) y no se ve a 3 (−0,3 % [−3,0; 2,5]).

**3. Texto propuesto para la respuesta:** «Dar más estados a la rejilla mejora el códec con la escala actual. Cambiar solo la escala mejora lo mismo sin tocar la rejilla. Primero hay que cambiar la escala; que los 64 estados sumen encima está visto en error ponderado, no en perplejidad.»

## Para PHI CORE
- **No ayuda directamente:** es compresión de pesos; no aporta memoria, planificación ni aprendizaje.
- **Ayuda como método:** (a) afinar el rival tanto como lo propio antes de comparar; (b) repetir con varias semillas de todo lo aleatorio, no solo remuestrear casos; (c) no fiarse de una medida intermedia: AQLM ganaba por matriz y perdió en el modelo.

## Lo que falta
- Examen de perplejidad con ventanas no abiertas: 4, 64 y 256 estados, todos con escala buena y compensación, y con dos o más juegos de signos.
- No he medido `gate_proj` 0 ni `down_proj` 12 (sí leído sus cifras); de `up_proj` 23 usé 1.200 filas. No he repetido AQLM, E8P, el ajuste BlockLDLQ ni la prueba de velocidad, ni contrastado las cifras de los artículos (sin red).
- No he comprobado solapes de `dev` con los textos de calibración, solo con 64 ventanas de `cal` (ninguno).

Reproducir: `recalc.py RAIZ`, `cruza.py RAIZ`, `resume.py mide.jsonl`. `entrena.py`, `mide.py` y `gauss33.py` piden una carpeta temporal con `lib/vq.py` y `lib/libvq.so`, compilada con `clang++ -O3 -mcpu=native -ffast-math -std=c++17 -shared -fPIC` desde `vectores_05B/lib/vq.cpp`. Con los signos originales, `mide.py` repite los valores guardados del códec, 64 y 256 estados en las tres matrices que mide enteras.
