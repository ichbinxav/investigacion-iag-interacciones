# Reparto de bits en varias rondas

Qwen2.5-0.5B-Instruct, archivo completo de unos 3 bits por peso. 22 de diciembre de 2026.

**Repetir la medida y el intercambio mejora el reparto de una ronda. En 512 ventanas de examen, la perplejidad baja de 44,40 a 42,92: −3,3 % (IC 95 %: −3,7 a −2,9), con 114.688 bytes menos.** También mejora al mejor reparto de una sola pasada, 43,98: −2,4 % (−2,8 a −2,1). Se cumplen los dos criterios fijados antes de medir. El modelo sigue lejos del original: 42,92 frente a 23,86, un 80 % peor.

## Resultados del examen

| Reparto | Bytes | Bits por peso | Perplejidad | Frente al sencillo (IC 95 %) |
|---|---|---|---|---|
| Original BF16 | – | 16 | 23,86 | – |
| Partida | 185.250.503 | 2,9998 | 49,77 | – |
| Sencillo, una ronda | 185.236.167 | 2,9996 | 44,40 | referencia |
| Una ronda nueva, con 64 ventanas | 185.227.975 | 2,9994 | 44,22 | −0,4 % (−0,8 a +0,0) |
| Una pasada, varios bits extrapolados | 185.227.975 | 2,9994 | 44,57 | +0,4 % (−0,1 a +0,9) |
| Una pasada, varios bits medidos (control principal) | 185.227.975 | 2,9994 | 43,98 | −0,9 % (−1,4 a −0,5) |
| **Varias rondas** | **185.121.479** | **2,9977** | **42,92** | **−3,3 % (−3,7 a −2,9)** |

- Varias rondas frente a la partida: −13,8 % (−14,3 a −13,2). Mejora en 506 de 512 ventanas.
- Varias rondas frente al sencillo: mejora en 392 de 512. Frente al control principal: en 373 de 512.
- El sencillo repite su ventaja sobre la partida en textos nuevos: −10,8 % (−11,2 a −10,3). En su examen original fue −10,2 %.
- Estas perplejidades no se comparan con 43,32 y 38,89, que son de otras ventanas. Este código repite aquellas dos cifras, con una diferencia máxima de 0,0000014 en la pérdida de cada ventana.

## Cómo convergió

| Ronda | Cambios | Calibración | Validación (IC 95 %) | ¿Aceptada? |
|---|---|---|---|---|
| 1 | 12 | −3,8 % | −2,9 % (−3,4 a −2,4) | Sí |
| 2 | 8 | −0,3 % | −0,1 % (−0,6 a +0,4) | No |
| 3, todo medido de nuevo | 2 | −0,4 % | −0,5 % (−0,6 a −0,3) | Sí |
| 4 | 0 | – | – | No |
| 5, todo medido de nuevo | 3 | −0,2 % | −0,2 % (−0,3 a −0,0) | Sí |
| 6 | 0 | – | – | No |
| 7, todo medido de nuevo | 0 | – | – | Parada |

- **Casi toda la mejora llega en la primera ronda adicional.** En validación, la perplejidad pasa de 45,59 a 44,25 en la primera y a 43,99 al final.
- **Las prioridades solo cambian donde se tocan los bits.** Al volver a medir con otro reparto, la correlación entre medida vieja y nueva es 0,63 en los grupos cambiados, 0,996 en los contiguos y 0,999 en los lejanos. Medir los vecinos en cada ronda aportó poco aquí. Las dos medidas usan las mismas ventanas y comparten ruido, así que esas correlaciones salen algo infladas.
- **La suma de efectos ya no predice tan bien.** En los controles, la mejora real en calibración fue entre el 66 % y el 76 % de la prevista. Eso puede deberse a interacciones o a elegir medidas favorecidas por el ruido; este ensayo no lo separa.

## Qué grupos ganan y pierden, de la partida al final

La atención pasa de 14,69 a 18,81 MB y las redes internas de 99,72 a 95,47 MB (contando solo los códigos).

- **Atención:** suben 16 de 24 bloques, baja 1 y quedan igual 7. Suben dos bits los bloques 6, 12 y 17. Suben alrededor de uno los bloques 3, 4, 5, 7, 8, 9, 10, 14, 15, 18, 19 y 20, y medio el 1. Baja el 0.
- **Redes internas:** suben 2 (bloques 7 y 17), bajan 13 (0, 1, 4, 6, 8 a 15 y 18) y quedan igual 9. Las bajadas mayores son las de los bloques 1 (de 3,32 a 2,00 bits de media) y 15 (de 2,65 a 2,00).
- **Correcciones a la primera ronda:** la red interna del bloque 0 había subido y termina por debajo de la partida; la del 17 había bajado y termina por encima. La atención del bloque 0 también se invierte.
- **Anchuras finales de los pesos internos:** 53,5 % a 2 bits, 38,1 % a 3, 7,6 % a 4 y 0,7 % a 5. Ninguno a 6.

`resumen.py` imprime la tabla completa de los 48 grupos.

## Qué se ejecutó

- 354 repartos medidos en calibración para las rondas y 190 para los controles. Cinco turnos de GPU para medir y uno para el examen.
- Calibración: 64 ventanas. Validación: 256. Examen: 512, abierto una vez, con repartos y control principal ya congelados. Ninguna secuencia de 24 tokens se repite entre particiones.
- Cada tesela se codificó desde el peso original. Los bytes incluyen escalas, índices y cabeceras, y el tamaño de cada tesela se comprobó con el código realmente generado.

## Qué no se ejecutó

- **Reparto por tensor (168 grupos).** Decidido antes de abrir el examen: habría pedido otros 5 o 6 turnos de GPU.
- **Archivo final.** Los pesos se evaluaron descomprimidos en memoria; el tamaño sale del formato.
- **Combinación con el vocabulario por frecuencia**, que se prueba aparte. Aquí el vocabulario no cambia.

## Qué NO queda respaldado

- **Que la ventaja venga solo de iterar.** Las rondas gastaron casi el doble de medidas que el control principal, partieron del sencillo, eligieron entre dos candidatos y tuvieron filtro de validación. Los controles no tuvieron ni la regla prudente ni ese filtro. Lo demostrado es que el procedimiento completo gana a estas tres versiones de una pasada.
- **Que hagan falta muchas rondas.** Una ronda adicional capta la mayor parte; la quinta se aceptó con el intervalo rozando el cero.
- **Que este sea el mejor reparto posible.** La parada solo dice que no quedan cambios útiles de ±1 bit por grupo con 64 ventanas.
- **Que supere a IQ3, GPTQ u otro método, o que se acerque a los 4 bits.** No se comparó con ninguno.
- **Que funcione en otros idiomas, textos o modelos.** Todo es WikiText-2 en inglés y un modelo de 0,5B.

## Incidencias

- Cuatro ejecuciones pasaron del límite de 1,5 GB: la preparación (2,54 GB) y tres comprobaciones, que pararon solas a 2,71, 1,52 y 1,65 GB. La versión final no pasó de 1,39 GB. Ninguna había medido calibración, validación ni examen.
- Antes de esas medidas, la calibración se redujo de 128 a 64 ventanas y se quitó el nivel +3 en las redes internas, por la espera de GPU. Queda anotado en `CONGELADO.txt`.
- Análisis añadido después del examen: remuestreando tramos de 16 ventanas seguidas, los intervalos casi no cambian (−3,8 a −2,9 frente al sencillo; −2,8 a −2,0 frente al control).

## Archivos

`PROTOCOLO.md`, `SHA256SUMS` y `CONGELADO.txt` (criterios y huellas), `brazos.json` (repartos tesela a tesela), `examen.json` (pérdidas por ventana), `mediciones.jsonl` (todas las medidas, también las desfavorables), `historia.json` (rondas) y `controles.json`.
