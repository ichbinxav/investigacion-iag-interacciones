# Velocidad y memoria de la salida WL28 frente a Q5_K y Q6_K

> **Corregido tras la revisión (23-12-2026).** Manda este recuadro si contradice al texto.
> - El 39 % más lento solo sale **alternando formatos**. Con un solo formato por proceso no se ve una diferencia clara (mediana 1,04, muy ruidosa). No se ha demostrado que WL28 sea más rápida que Q5_K en GPU.
> - Sin torch y con 16 entradas alternadas, WL28 también es entre un 5 y un 7 % más lenta que Q6_K.
> - El criterio de memoria falla tal como se escribió (34,9 frente a 35 MB), pero unos 2 MB son restos del programa de medida: el ahorro frente a Q5_K ronda 37 MB.

23 de diciembre de 2026 · Apple M5, 24 GB · todo lo de aquí está **medido** en esta máquina, salvo lo marcado como supuesto.

## En corto

- **En GPU, con una entrada (generar palabra a palabra), WL28 tarda más que nuestro Q5_K:** 9,7 ms frente a 6,9 ms, un 39 % más [33 %, 43 %].
- En CPU tarda lo mismo que Q5_K.
- Ocupa unos 35 MB menos que Q5_K y 107 MB menos que Q6_K. Con torch en GPU ese ahorro **no se ve**, porque torch reserva un bloque de 1 GiB sea cual sea el formato.
- Frente a Q6_K es más rápida con una entrada: un 26 % en GPU y un 5 % en CPU. Con 16 no se demuestra diferencia.

**Q5_K y Q6_K son reimplementación nuestra, no llama.cpp.** Tienen los mismos bytes por bloque, pero los programas de cálculo son propios. Los tiempos de llama.cpp pueden ser otros, y la comparación podría cambiar.

## Veredicto de los criterios escritos antes de medir

| Criterio | Resultado |
|---|---|
| C0. Mismos logits que el descodificador de referencia | **Cumple.** Error máximo 0,00001; misma primera palabra en 16 de 16 |
| C1 (principal). No ser más lento que Q5_K (+5 % como mucho) en las cuatro condiciones | **No cumple.** Falla en GPU con 1 entrada. En GPU con 16 no queda demostrado |
| C2. Más rápido que Q6_K en las cuatro | **No demostrado.** Sí con 1 entrada; con 16, no |
| C3. Al menos 35 MB menos que Q5_K y 105 menos que Q6_K, en CPU y GPU | **No cumple.** CPU: 34,9 y 107,3 MB (falla por 0,1). GPU con torch: sin ahorro visible |

Predicción fallada: escribí que en GPU con 1 entrada WL28 sería un 10 % más rápida que Q5_K. Es al revés.

## Tiempos

Milisegundos por llamada completa: mediana (percentil 10 – percentil 90).

| | WL28 | Q5_K | Q6_K |
|---|---:|---:|---:|
| GPU, 1 entrada | 9,7 (8,2–12,5) | **6,9** (6,0–8,6) | 13,2 (11,0–17,4) |
| GPU, 16 entradas | 54,5 (45–66) | 51,8 (42–66) | 55,3 (45–81) |
| CPU exacta, 1 entrada | 211 (119–366) | 212 (121–353) | 218 (125–379) |
| CPU exacta, 16 entradas | 1.738 (947–2.477) | 1.619 (938–2.559) | 1.683 (956–2.578) |
| CPU con entrada en int8, 1 | **33** (19–61) | 44 (25–70) | 45 (27–73) |
| CPU con entrada en int8, 16 | 391 (239–599) | 403 (237–616) | 438 (255–733) |

Razones emparejadas por ronda, con intervalo del 95 %. Por debajo de 1, WL28 es más rápida.

| | WL28 / Q5_K | WL28 / Q6_K |
|---|---:|---:|
| GPU, 1 | **1,39 [1,33; 1,43]** | 0,74 [0,72; 0,76] |
| GPU, 16 | 1,04 [0,99; 1,08] | 0,96 [0,86; 1,10] |
| CPU exacta, 1 | 0,98 [0,96; 1,04] | 0,95 [0,94; 0,97] |
| CPU exacta, 16 | 1,01 [0,99; 1,04] | 0,99 [0,97; 1,01] |
| CPU int8, 1 (secundaria) | 0,78 [0,69; 0,85] | 0,76 [0,67; 0,82] |
| CPU int8, 16 (secundaria) | 0,98 [0,97; 1,01] | 0,92 [0,90; 0,96] |

La CPU usa 2 hilos. «Exacta» usa la entrada en coma flotante. «Int8» la redondea por bloques, al estilo de llama.cpp: es entre 4 y 6 veces más rápida, pero mueve los logits hasta 0,66. La primera palabra no cambió en WL28 ni en Q5_K (16 de 16) y cambió en 1 de 16 en Q6_K.

Los ciclos de procesador, que dependen menos de la carga, dan lo mismo en CPU: 0,98 y 1,00 en la exacta; 0,79 y 1,02 en int8.

## Memoria

MB añadidos por la capa en un proceso limpio, tablas y salidas incluidas. Tres procesos por caso, con diferencias menores de 1 MB. El pico coincidió con el valor final.

| | WL28 | Q5_K | Q6_K |
|---|---:|---:|---:|
| Archivo o bytes del formato | 337,3 | 374,7 | 447,1 |
| CPU | 349,8 | 384,7 | 457,1 |
| GPU con torch, memoria real del proceso | 1.121 | 1.127 | 1.116 |
| GPU con torch, solo tensores | 345,1 | 377,5 | 453,0 |
| GPU sin torch (añadida después) | 369,8 | 405,9 | 478,3 |

Sin torch, el ahorro en GPU aparece: 36 MB frente a Q5_K y 108 frente a Q6_K.

## Por qué pierde en GPU, y qué se probó

Q6_K tarda casi el doble que Q5_K en GPU con una entrada, y WL28 lleva un 22 % de filas Q6_K. Esas filas parecen el origen del retraso, aunque no se midieron por separado.

Todo esto se decidió **después** de ver el resultado y no cambia el veredicto:

| Prueba con 1 entrada en GPU | WL28 / Q5_K |
|---|---:|
| Lectura alineada de los bytes, en los tres formatos | 1,33 [1,25; 1,38] |
| Metal sin torch, matemática segura | 1,34 [1,27; 1,41] |
| Metal sin torch, matemática rápida | 1,37 [1,32; 1,42] |
| El mismo formato 5 veces seguidas, segura | 1,02 [0,89; 1,29] |
| El mismo formato 5 veces seguidas, rápida | 0,99 [0,80; 1,21] |

- Al repetir seguido, la diferencia deja de estar demostrada, pero los tiempos son muy ruidosos.
- Con un solo formato por proceso, la primera pasada tardó 11,5 ms (WL28), 9,7 (Q5_K) y 14,0 (Q6_K). El mejor tiempo suelto fue 4,5, 4,3 y 5,3.
- Es posible que el ritmo de reloj de la GPU cambie la razón. Es una **suposición**: no se midió el reloj.
- **En ninguna prueba de GPU se demostró que WL28 sea más rápida que Q5_K.**
- Sin torch y con 16 entradas, WL28 sale más lenta que Q5_K: entre un 9 % y un 24 %.
- Elegir el formato con un `if` por fila es peor que hacer dos pasadas: un 10 % más lento con 1 entrada y un 70 % con 16.

## Límites

- **La máquina estaba muy ocupada:** carga entre 9 y 47 sobre 10 núcleos. Los milisegundos de CPU son mucho peores que en reposo; valen más las razones. La dispersión entre series pasó de 0,10 y se hicieron las 3 series extra previstas (8 en total). Se publican todas.
- **Los Q5_K y Q6_K medidos salen de los pesos de WL28 ya comprimidos**, porque los originales no están en el disco y no se podían descargar. Sirven para tiempo y memoria, no para calidad.
- Solo se mide la capa de salida, no el modelo entero. No se sabe cuánto pesa este retraso en palabras por segundo.
- Los programas con 16 entradas son sencillos. Un producto de matrices optimizado podría cambiar esas filas.
- La primera serie de CPU se cortó por durar demasiado. Está guardada en `tiempos_cpu_serie1_cortada.jsonl` y no cuenta.
- Tras congelar cambiaron dos archivos: a `PREREGISTRO.md` se le añadieron las anotaciones con hora (los criterios no se tocaron) y `analiza.py` lee más series. `construye.py` se tocó antes de congelar, pero después de usarlo, para que escribiera sus huellas; se calcularon aparte en `huellas.json`. Los programas de las medidas preregistradas no cambiaron.
- No se han buscado antecedentes y no se declara nada nuevo.

## Archivos

- `PREREGISTRO.md`: criterios y ampliaciones, con hora. `CONGELADO.sha256`: huellas antes de medir. `SHA256SUMS`: huellas finales.
- `nucleo.c`, `nucleo.metal`, `nucleo2.metal`: cálculo en CPU y GPU. `comun.py`: carga.
- `construye.py`, `huellas.json`: Q5_K, Q6_K y referencia. `valida*.txt`: puerta C0.
- `tiempos*.jsonl`, `memoria*.jsonl`, `aislado.jsonl`: datos en bruto, con la carga en cada línea de tiempos. `resumen.json`, `analisis.txt`: resultados.

Repetir: `construye.py` (GPU) → `valida.py cpu|gpu` → `memoria.py cpu|gpu` → `mide.py cpu|gpu serie rondas` → `analiza.py`. Los bytes de Q5_K y Q6_K viven en memoria compartida (nombres `vsal_*`), ya liberada.
