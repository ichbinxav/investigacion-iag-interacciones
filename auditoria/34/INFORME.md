# Auditoría 34: `exl3_05B` (nuestro códec frente a EXL3)

23-12-2026. No he tocado ningún original.

## Veredicto

**El «no ganamos» es correcto.** El examen se congeló antes de medir, las cifras salen iguales al recalcularlas y no hay fuga de textos. **La desventaja tiene un arreglo barato:** guardamos una escala de 16 bits por cada 128 pesos y casi no hace falta. Sin ella ocupamos algo menos que EXL3 y el error sube un 3–5 %. Eso apunta a un empate, no a una victoria, y **falta medirlo en KL**.

## Lo que he comprobado (ejecutado)

- **Huellas:** cuadran las 17 de resultados y las 15 del experimento que siguen en disco. Las otras 4 están en el fallo 1.
- **Razón de KL**, remuestreo propio de 40.000 réplicas: 0,969 [0,953; 0,986] a 3 bits y 1,007 [0,986; 1,029] a 4.
- **A igual tamaño:** 1,112 y 1,155, como se publica. Con el factor por bit de nuestro códec (3,76 en vez de 3,91) sale 1,107 y 1,151: no depende de esa elección.
- **Fuga:** ningún texto del examen comparte 16 fichas seguidas con la calibración rehecha; 2 de 193 comparten 12.
- **Capa 0 rehecha** desde los pesos y las 250 × 2.048 fichas: q, k, v de `comps3` y `rot4`, y k, v de `comps4`. El error ponderado coincide a menos del 0,13 %. `comps3` y `rot4` no se habían revisado (`rehace_capa0.txt`; la línea de q de `comps3` es de la primera pasada y no quedó en el archivo).

## Fallos

**Graves:** ninguno.

**Medios**
1. **Ya no se puede repetir tal como está.** `brazo_x.py` (línea 5) y `comp64.py` (línea 3) cargan programas de una carpeta temporal que ya no existe; `CONGELADO.sha256` da 4 archivos ausentes. Hay copias con la misma huella en `compensacion_05B/lib`. Además, `codec.py`, `libwl22.so` y `weights.py`, que también se usan, nunca se sellaron.
2. **La calibración de EXL3 es una suposición.** Se declara, pero sigue sin comprobarse que los archivos públicos usaran el texto por defecto. «Calibración igualada» debería decir «supuesta».

**Leves**
3. `AUDITORIA_WEIGHTLAB.md`, línea 3324, y `DOS_PRUEBAS.md`, línea 156: el intervalo a 4 bits es [0,986; 1,029], no [0,987; 1,028].
4. El control previo es muy ancho (de la mitad al doble). Pasó, pero la KL de EXL3 sale 1,5 veces la de su ficha en los dos tamaños y no se explica.
5. A 4 bits nuestra perplejidad es peor que la de EXL3: +0,41 % [0,00; 0,82]. La sección 71 da los dos valores, pero no dice que la diferencia roza lo significativo. Tampoco nombra junto al veredicto los idiomas que empeoran (chino 1,053; inglés 1,009), como pedía el protocolo.
6. `verifica.txt`, de donde sale el «a igual tamaño», no está en `RESULTADOS.sha256`.

## Mejora: quitar la escala por grupo

`escala_corta.py` guarda una escala por fila y otra por columna de grupos, con 0 o 2 bits por grupo. La rejilla, la tabla y la compensación no cambian. Todo se mide decodificando desde los bytes. La opción se eligió solo con `0.q_proj` y se fijó antes de medir el resto (`ELECCION.txt`).

| Bytes internos | Antes | Después (0 bits) | EXL3 |
|---|---:|---:|---:|
| 3 bits | 139.776.000 | **134.798.400** | 135.284.736 |
| 4 bits | 184.504.320 | **179.526.720** | 180.013.056 |

| Error después / antes, 0 bits | 3 bits | 4 bits |
|---|---:|---:|
| Capa 0, compensado, puntuado en las ventanas de ensayo (5 matrices) | 1,046 | 1,029 |
| Capas 12 y 23, error simple sin compensar (14 matrices) | 1,037 | 1,035 |
| **A igual tamaño** (capa 0 / capas 12 y 23) | **0,904 / 0,891** | **0,889 / 0,889** |

- **Excepción:** `o_proj`. En la capa 23 el error sube un 26–27 % y no compensa. Con 2 bits por grupo sube un 10–11 % y sí compensa, por poco. Usar 2 bits solo ahí cuesta 37.632 bytes y sigue por debajo de EXL3.
- **Estimación, no medida:** si la KL sube como el error ponderado, la razón frente a EXL3 sería de 1,01 a 3 bits y 1,04 a 4, con algo menos de bytes. Hoy son 1,11 y 1,16 a igual tamaño.
- La idea ya estaba apuntada en la sección 71.2, con datos gaussianos y «cerca de un 1 %» de coste. **En pesos reales cuesta un 3–5 %.**
- `escala_corta.py` carga además el códec desde copias que sí existen, lo que resuelve en parte el fallo 1.

## Para la IAG (PHI CORE)

- **Ayuda** la forma del examen: sellar antes, y exigir más al que gasta más (umbral 0,87 en vez de 1). Sirve para comparar teorías con distinto número de parámetros.
- **No ayuda** el códec: comprime un modelo ya hecho; no aprende, no planifica ni descubre leyes.

## Lo que falta

- Medir la KL del formato nuevo en el modelo entero, con protocolo y textos nuevos. Este examen ya está gastado.
- No he mirado: los archivos de EXL3 (exigen red), `down_proj` compensado, las capas 1–23 compensadas, la velocidad ni el 7B. No he ejecutado los programas de `revision/`; solo los he leído. No he abierto `phi_core`.
- Las medidas nuevas usan 128 o 256 filas por matriz, no todas, y no llevan intervalo.

Archivos: `escala_corta.cpp`, `escala_corta.py`, `mide_escala.py`, `prueba.jsonl`, `resumen.txt`, `bytes_total.txt`, `rehace_capa0.py`.
