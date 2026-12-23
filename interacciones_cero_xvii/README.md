# Interacciones Cero XVII — cuatro vías sin entrenamiento

23-12-2026. Continuidad exclusiva de Interacciones, no IAG. Objetivo: top-3 exacto del cabezal de WeightLab leyendo lo mínimo verificable. No se modifican los pesos ni se entrenan nuevos parámetros. Las cuatro vías están en PRUEBA.md. Esta versión no reemplaza todavía XV ni XVI para rendimiento general.

## Prueba real

WeightLab 7, Pythia-70M, archivo 70_safe.bin, SHA256 59206876ef8f666296622c33ab7af369d3562b055ffe2333fa3472f57cba1435. Matriz de salida de 50.304 × 512 = 25.755.648 valores binary32 reconstruidos por el lector de WL. 63 prefijos históricos de WikiText-2 de IV (32 fresh y 31 audit; son controles ya usados, no nuevos exámenes). Se procesan 16 tokens iniciales y 32 decisiones voraces por prefijo: 2.016 top-3. CPU, BLAS a un hilo, sin batch; no se empleó Leonardo. Repetición intercalada en prueba.py y generación independiente en generacion.py. Se comparó con XV individual, XVI A y XVI en modo directo exacto. Los 2.016 rankings coinciden entre los cuatro y con las huellas de IX; el tercero y desempates se certifican con XI. No son pruebas de perplejidad, ni de reducir bits del modelo completo, ni del comportamiento de otra implementación de redondeo de logits.

| Método | Construcción (s) | Solo selección (s) | Generación + construcción (s) |
|---|---:|---:|---:|
| XV | 0,655 | 2,003 | 18,350 |
| XVI A | 0,320 | 2,497 | 18,148 |
| XVII | 2,124 | 2,986 | 20,378 |
| Directo exacto | 0,320 | 10,651 | 27,170 |

Medición generacion.json: tiempos de pared, un recorrido por partición y método, orden invertido. Excluye la carga y decodificación comunes del modelo y la compilación, incluye preparación de cada índice a partir de W en memoria y todas las capas del modelo para los estados. El control directo usa la interfaz XVI que construye un índice innecesario para el barrido; si se le cobra cero preparación, su total es 26,850 s. XVII mejora ese total en 24,1 %, pero no supera XV ni XVI; se trata de un barrido **exacto** (no GEMV aproximada BLAS/GPU), no de una ventaja universal.

## Lecturas

Totales de 2.016 consultas. 101.412.864 filas posibles, incluidas las semillas.

| Medida | XV | XVI A | XVII |
|---|---:|---:|---:|
| Filas con código abierto (al menos primer grupo) | 99.829.248 | 99.948.720 | 99.393.795 |
| Componentes de código evaluadas | 51.112.574.976 | 51.173.744.640 | 28.478.820.096 |
| Productos completos con W | 167.650 | 2.045.965 | 146.424 |

XV usa int8, XVI empaqueta 4 bits, XVII usa int8 por grupo. Por tanto las componentes lógicas no equivalen a bytes físicos: solo códigos, XVII lee 28,479 GB lógicos, XV 51,113 y XVI 25,587. No son contadores de caché/DRAM. Los productos completos añaden 2.048 bytes por fila, independientemente de los códigos. Metadatos, búsquedas, transformaciones y construcción también cuestan. El tiempo total sí incluye esas operaciones.

XVII: 99.393.795 / 22.038.239 / 1.664.953 aperturas de los tres grupos; 146.424 filas verificadas (incluye 129.024 semillas). 1.582.560 resúmenes colectivos consultados, 100.502.720 metadatos de fila consultados, de 101.283.840 disponibles sin semillas: solo 0,77 % evitado por familias. Se lee aproximadamente el 55,72 % de las componentes de código de XV, con 12,66 % menos productos completos; respecto de XVI, 92,84 % menos productos completos, pero más bytes de código. No elimina el barrido inicial masivo. La construcción requiere leer todos los pesos y cuesta más que XV/XVI. No se afirma que el número de consultas alcanzado sea un mínimo.

## Diagnósticos de las cuatro vías

- Dominancia: certificado de tres pares disjuntos exactos y prueba de rechazo de un certificado incorrecto. No se buscaron exhaustivamente todas las combinaciones convexas de WeightLab.
- Certificados colectivos: familias de 64 con techo residual verificable, probadas en 4.096 filas sintéticas (63 familias descartadas, cero metadatos individuales y 64 semillas completas). En WL solo 0,77 % de metadatos evitados.
- Dependencias exactas: reducción de rectas con ancla común. En WL conservó las 50.304 filas; la búsqueda específica no detectó familias eliminables. En datos sintéticos exactos, 100.101 filas → 603 con 128 consultas idénticas al directo, 99,40 % menos filas; construcción 0,951 s, directo 0,392 s, reducido 0,006 s, por lo que a 128 consultas aún no amortiza el índice. No extrapolar a dependencias arbitrarias.
- Reducción dimensional: rango modular certificado 512/512, así que no hay una factorización lineal fija exacta de todas las diferencias de este cabezal a menor rango. Se usa una descomposición espectral exclusivamente de W, más un residuo acotado y lectura por bloques, no una proyección truncada que pierda precisión. Diagnóstico exploratorio de 32 estados con umbral final conocido: 320 componentes permitían descartar 92,93 % de filas; no representa un resultado en línea. El benchmark en línea utiliza grupos de 256,128,128 y su propio umbral.

adversarial.json: 165 comparaciones sintéticas contra enteros de Python, 162 vía acelerada y 3 fallback, sin discrepancias. Incluye empates, ceros, filas opuestas, subnormales y magnitudes extremas fuera de dominio. El sobrecoste de búsqueda de dominancia y del rango (0,183 y 0,611 s) se informa aparte; no son pasos necesarios para la factorización segura de XVII, y no se incluyen en su preparación. Si se ejecutan juntos como auditoría previa hay que sumar ambos (aprox. 0,794 s).

## Reproducir

En la rama completa, con el directorio de WeightLab 7 conteniendo model.py y 70_safe.bin, Python/NumPy, g++ y CPU compatible AVX512-VNNI:

    bash reproducir.sh /ruta/absoluta/WL7

Los datos y el eje históricos proceden de IV/III. El script recompila también los controles. universal.py agrega fallback entero de X para entradas finite binary32 fuera del dominio rápido, sin garantía de velocidad. Las demostraciones y las condiciones aritméticas se detallan en PRUEBA.md. No se garantiza mínimo absoluto, ni cero error universal de toda inferencia, ni aceleración en cualquier hardware.

## Siguiente versión

XVIII debería sustituir el primer barrido por un índice colectivo con varias proyecciones y techos condicionales; usar códigos de 4 bits para los primeros grupos; elegir un corte por coste verificable; comparar también contra el mejor GEMV exacto disponible. Medir bytes físicos si hay contadores, memoria máxima y punto de amortización. No entrenar ni abrir exámenes reservados. Mantener XV/XVI como controles y no sustituirlos hasta ganar en tiempo neto.
