# Prueba seria del 13 % de WeightLab 27

**Congelado el 22/12/2026 a las 07:37**, antes de evaluar los textos nuevos. Los hashes están en `wl27_prueba/CONGELADO.sha256`.

## Pregunta

Al cambiar solo la capa de salida del Qwen2.5-7B-Instruct GPTQ-Int4 oficial por el archivo de WeightLab 27:

1. ¿se mantiene la calidad en textos que nadie usó para elegir la configuración?
2. ¿ocupa menos memoria **mientras el modelo está sirviendo**, y no solo en disco?
3. ¿gana algo frente a las formas ya disponibles de comprimir esa misma capa?

## Lo que se congela

| Pieza | Identificación |
|---|---|
| Salida WL27 | 366.189.136 bytes; SHA-256 `7e620b037cd9841cc691591e6e6c3785eecefc73c6b6059e83782905944e5292` |
| Modelo base | Qwen/Qwen2.5-7B-Instruct-GPTQ-Int4, revisión `e9c932ac1893a49ae0fc497ad6e1e86e2e39af20`, leído por rangos sin guardarlo en disco |
| Textos | lista cerrada de documentos con su hash |
| Código | hash del evaluador |

No se recalibra ni se cambia ninguna precisión después de ver resultados.

## Brazos

El cuerpo del modelo es idéntico en todos. Se calcula una sola vez y se aplican las distintas salidas sobre los mismos estados finales, así que toda la diferencia procede de la capa de salida.

| Brazo | Salida | Tamaño |
|---|---|---:|
| Control | la oficial, FP16 | 1.089.994.752 bytes |
| **WL27** | archivo congelado | 366.189.136 bytes |
| **Rival principal** | la misma cuantización de WL27 con **todas** las filas a 4 bits | 281,0 MB |
| Rival 2 | Q5_K | unos 374,7 MB |

## Textos nuevos

400 artículos de Wikipedia **creados en noviembre o diciembre de 2026**, muy posteriores al modelo: 200 en inglés, 100 en español y 25 en cada uno de chino, coreano, árabe e hindi. Se toman los más recientes de cada idioma que lleguen a 513 tokens, sin elegir a mano, y se usan los 513 primeros: 204.800 predicciones, frente a las 144 originales.

- Inglés: **medida principal**.
- Los demás idiomas: medida de seguridad. WL27 asigna la precisión fila a fila, y un texto en inglés no puede detectar daños en filas que no usa.

La página es nueva, pero parte del texto puede proceder de fuentes o traducciones anteriores.

## Cálculo

Por documento se promedia la pérdida de sus 512 predicciones y se resta la del control. El cambio de perplejidad es la exponencial de la media de esas diferencias, menos uno. Intervalo del 95 % a dos caras remuestreando documentos: 20.000 repeticiones, semilla 7. Todo lo que no sea la medida principal se informa sin corregir por comparaciones múltiples.

La versión de 4 bits puros usa las 44 filas de cada 64 que WL27 ya guarda a 4 bits. Las 20 restantes se generan con el mismo código del proyecto, calibrado solo con los estados del GPTQ porque los de AWQ no vienen en el paquete. Q5_K es una reimplementación del algoritmo de llama.cpp, no su binario. Q6_K se retira: ocupa más que WL27 y no compite.

## Criterios, fijados de antemano

| Resultado | Condición |
|---|---|
| **Calidad mantenida** | el límite superior del 95 % del aumento de perplejidad en inglés, emparejado por documento, queda **por debajo del 2 %** |
| **Sin daño oculto** | ese límite queda por debajo del 5 % en cada idioma restante |
| **Ahorro real** | la memoria máxima medida al servir baja **al menos 600 MB** de los 724 MB teóricos |
| **Producto propio** | WL27 tiene menor perplejidad que la versión de 4 bits puros y que Q5_K, con los dos intervalos emparejados excluyendo el cero |

También se publican aciertos ganados y perdidos, tokens por segundo y tiempo hasta el primer token.

**Cae** si falla la calidad, el daño oculto o el ahorro real. Si pasa todo menos «producto propio», el 13 % es cierto, pero conviene usar el formato estándar.

Si 400 documentos no bastan para resolver el 2 %, el resultado se publica como no concluyente. No se añaden textos después.

## Lo que ya se sabe antes de congelar

**El rival principal sale de los propios datos de WL27** (`hybrid_opt.json`, 144 predicciones, cuerpo GPTQ):

| Salida | Tamaño | Perplejidad | Cambio | IC 95 % por ventana | Aciertos |
|---|---:|---:|---:|---|---|
| Original FP16 | 1.090 MB | 76,893 | — | — | 36 |
| 4 bits puros | **281 MB** | **77,137** | +0,32 % | −4,2 a +5,3 | 39 (pierde 3, gana 6) |
| WL27, 20 de 64 filas a 8 bits | 366 MB | 77,447 | +0,72 % | −0,3 a +1,7 | 36 (pierde 0, gana 0) |

Con 6 ventanas no se puede decir cuál es mejor. WL27 es más estable; la de 4 bits ocupa 85 MB menos.

**El evaluador está validado.** Con el archivo congelado y el modelo oficial reproduce las cifras guardadas de WL27: 76,8927 (GPTQ) y 77,4465 (WL27), 36 aciertos en ambos casos y una diferencia máxima de 0,00009 por token.

La versión de 4 bits de esta prueba no es idéntica a la histórica: da 77,66 y 40 aciertos, frente a 77,14 y 39, porque 20 de cada 64 filas se recalibran solo con el GPTQ. Q5_K da 75,06 y 37 aciertos en esas 144 predicciones.

**Capa de salida aislada en este Mac** (`wl27_prueba/capa_aislada.py`, resultados brutos en `capa_aislada.jsonl`). Memoria unificada de Apple, sin contar el resto del modelo:

| Salida | Residente | Pico, carga incluida | Preparar | 1 entrada | 16 entradas |
|---|---:|---:|---:|---:|---:|
| Original FP16 | 1107 MB | 2190 MB | 11,1 s | 18,3 ms | 20,2 ms |
| WL27 | 370 MB | 1082 MB | 0,3 s | 10,2 ms | 78,0 ms |
| Todo a 4 bits | 286 MB | 1082 MB | 0,2 s | 6,7 ms | 52,4 ms |

Medianas de 3 rondas alternadas de 20 repeticiones, con otros trabajos en la máquina. El pico incluye las copias temporales de la carga, que se pueden reducir. «Preparar» en el caso FP16 incluye convertir los pesos en este programa: no es comparable con cargar un archivo FP16.

Descomprimir en cada token en lugar de multiplicar directamente también deja la memoria baja (372 MB), pero tarda unos 700 ms. Un segundo kernel se descartó por lento; sus datos se conservan.

## Límites

- Es un solo modelo y una sola capa.
- La configuración original se eligió tras ver la evaluación pequeña. Esta prueba lo corrige, porque usa textos nuevos y el archivo ya cerrado.
- La memoria medida es la unificada de Apple. Para afirmar «menos VRAM» en NVIDIA hay que repetirlo en una GPU de ese tipo.
- Los tamaños de los rivales están calculados; se sustituirán por los medidos.
