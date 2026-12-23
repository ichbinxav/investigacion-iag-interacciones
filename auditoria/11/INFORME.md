# Auditoría 11: Cognition Zero H75 a H90

## Veredicto
Las cifras publicadas que he recalculado salen de sus datos. El trabajo original declara casi todos sus límites. Fallan dos conclusiones de nuestras revisiones: "con 16 lecturas no falla ninguno" (H90) y el sondeo diagonal como sustituto del publicado (rama h82). He programado un sondeo mejor para H90 y uno parcialmente mejor para la rama h82.

## Comprobado
**Ejecutado ahora**
- Desde los JSON del ZIP: H80 (15,469 frente a 16,125; +4,24 % [2,55; 5,97]), H77 (5,69 % y 6,58 %), H81 (68,58 %; 18,12 % con aprendizaje) y H82 (19,68 %; −0,57 %; 109 falsos). Todo cuadra.
- H90: los resúmenes `discover` y `matched` se regeneran idénticos desde sus CSV. Las lecturas de planificación (37.742, 81.066 y 56.732) también se repiten.
- Óptimo por acción de H80: 4,661 (binario) y 2,978 (ternario), exactos. El binario no cabe en una orden corta; `arbol_binario_por_tramos.py` lo termina en dos tramos.

**Solo leído:** la demostración de H77 y la cota n² de H90. Las veo correctas con sus premisas.

## Fallos

**Grave. "Con 16 lecturas extra, ninguno falla" (`agentes/cz_h90_h100/INFORME.md`, H90; repetido en `IAG_TODO_LO_UTIL.md`, línea 46).**
`e5_plan.py`, línea 17, pone cuatro acciones defectuosas en cada mundo, y basta detectar una para dar el mundo por avisado. Con una sola acción defectuosa (`e5_una_accion.py`, 1.000 mundos):

| Lecturas extra por acción | 0 | 4 | 8 | 16 |
|---|---:|---:|---:|---:|
| Fallo en silencio publicado (4 defectos por mundo) | 20 % | 6 % | 3 % | 0 % |
| Fallo en silencio con 1 defecto | 68,5 % | 53,2 % | 41,4 % | 22,6 % |

**Medio. El sondeo diagonal pierde toda la protección (`agentes/cz_h75_h82/INFORME.md`, apartado 5).**
El informe dice que "pierde esa redundancia", sin medirlo. Si una acción depende de otra coordenada, el diagonal devuelve una regla falsa sin avisar en el 99,8–100 % de los casos. El publicado lo hace en el 0–19,5 %. El ahorro de 171 a 63 solo vale si la independencia está garantizada.

**Leve**
- H82: la memoria se paga a partir de 16 operaciones, no 15 (15,525 / 1,015 = 15,3).
- H90 sensores: 3,18 consultas activas no es el mínimo. Dos palabras de 20 bits cubren los 32 patrones (comprobado). H100 ya lo usa.
- H90 sensores: los intervalos tratan 90 semillas como independientes, pero son 30 funciones por tres. El autor lo declara.

## Mejoras medidas (`sondeos.py`)

### 1. H90: matriz ortogonal, confirmada
Se leen n² estados donde cada par de coordenadas ve cada par de valores una vez. Si hay dependencia, se busca la coordenada por mitades y se confirma con dos lecturas.

| Exceso sobre la cota n² (120 mundos publicados) | Antes | Después |
|---|---:|---:|
| 3 × 7 | 0,68 % | 0 % |
| 4 × 5 | 1,47 % | 0 % |
| Parejas | 8,50 % | 2,71 % |
| Cadena | 11,10 % | 3,83 % |

Reconstruye todas las transiciones en esos 120 mundos y en 240 nuevos. Fallo en silencio por acción (400 por clase y tamaño; rango de los tres tamaños):

| Violación | Publicado | Publicado con igual gasto medio o mayor | Matriz | Matriz + 16 al azar |
|---|---:|---:|---:|---:|
| Doble puerta (si x_j=b y x_k=e) | 77–86 % | 66–84 % | **0 %** | 0 % |
| Suma de dos coordenadas | 18–69 % | 12–42 % | 0,8–18 % | 0 % |
| Tabla de tres al azar | 16–25 % | 5–11 % | 5–14 % | 0 % |
| Un solo estado distinto | 87–97 % | 87–97 % | 88–97 % | 84–95 % |

- La doble puerta de la tabla actúa sobre una acción que ya mueve algo. Si sin la puerta la acción no hace nada, el publicado falla solo el 2–6,5 %, pero gasta 39–96 lecturas frente a 19–51; la matriz da 0 %.
- Cada 0 % observado tiene cota superior 1 %.
- En "tabla de tres al azar" no hay ventaja clara a igual gasto.
- La confirmación es imprescindible: sin ella, la doble puerta falla en silencio el 100 %.
- **Por qué la doble puerta da 0 %.** La matriz contiene un único estado con x_j=b y x_k=e, así que la excepción aparece una vez. Los demás estados con el mismo x_i no comparten ningún otro valor con él. Por eso, cambiar una sola coordenada nunca reproduce la excepción: la confirmación falla y se avisa.
- Límites: necesita n primo o 4 y d ≤ n, y poder reiniciar en cualquier estado.

### 2. Rama h82: dos vueltas, mejora parcial
Dos bloques de esa matriz: 2·m·n lecturas.

| | Publicado | Diagonal | Dos vueltas |
|---|---:|---:|---:|
| Lecturas 3 × 7 / 4 × 5 | 171 / 204 | 63 / 60 | 126 / 120 |
| Silencio, una puerta | 16 / 20 % | 100 % | **0 %** |
| Silencio, suma de dos | 0 % | 100 % | 12 / 18 % |

- No cumple entera mi condición C: gasta menos y nunca pasa por alto una puerta simple, pero es peor con sumas.
- Con el mismo gasto que el publicado (análisis posterior al criterio), la doble puerta baja de 78 a 64 % y de 65 a 35 %. La suma sigue peor: 6 y 3 % frente a 0 %.

## Para la IAG (PHI CORE)
- **Ayuda:** elegir pruebas que cubran todos los pares de mandos y confirmar cada dependencia hallada. `nucleo.py`, línea 49, toma una de cada cuatro entradas al azar; con n² entradas al azar se ve solo cerca del 63 % de los pares (cálculo). **No lo he probado dentro de PHI CORE.**
- **Ayuda:** memoria que propone y clase amplia que certifica (H82); identificar solo lo que se pide (H80).
- **No ayuda:** contadores de sorpresa, valencia y curiosidad (gastan más que identificar a demanda) ni las tablas hash de H75.
- **Límite de fondo:** una excepción en un solo estado escapa a cualquier sondeo parcial. El certificado debe llevar escrita su hipótesis.

## Falta
- Corregir la línea 46 de `IAG_TODO_LO_UTIL.md` y los dos informes. No los he tocado.
- No he repetido: tiempos en C++, AVX2 y Python, H75 en C++, `macros.py`, `stress.py`, `external.py` ni los resúmenes `sensor` y `strong`.
- No he vuelto a ejecutar el rival conjunto de H81; he leído su código y sus resultados.
- De `cz_h90_h100` solo he auditado la parte de H90. H91 a H100 queda fuera de mi encargo.
- Novedad sin comprobar. Las matrices ortogonales son conocidas en diseño de experimentos.

## Repetir
`sondeos.py RUTA_H90 mundos`, `sondeos.py RUTA_H90 triple 400`, `sondeos.py RUTA_H90 unaria 400`, `e5_una_accion.py RUTA_H90`, `igual_gasto.py RUTA_H90 400 RUTA/sondeos.py`. RUTA_H90 es el ZIP de H90 extraído. `CRITERIO.txt` se escribió antes de ejecutar `sondeos.py`; `e5_una_accion.py` e `igual_gasto.py` son posteriores. Salidas en `resultados_*.txt`.
