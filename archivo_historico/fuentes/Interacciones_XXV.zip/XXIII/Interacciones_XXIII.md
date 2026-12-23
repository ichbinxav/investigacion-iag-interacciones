# Interacciones XXIII | Descubrir las restricciones y comprobarlas

Nota de investigación exploratoria, 21 de diciembre de 2026. La garantía depende de la familia admitida. En una tabla sin restricciones, cambiar solo una respuesta no consultada deja las consultas intactas. Interacciones XXII usaba esta idea para las variables esenciales. Aquí la aplicamos a reglas y excepciones.

## 1. Direcciones que dependen del contexto

Usamos [Car Evaluation, Bohanec, UCI](https://archive.ics.uci.edu/dataset/19/car+evaluation), CC BY 4.0, DOI 10.24432/C5JP48. Sus 1.728 respuestas proceden de una jerarquía de decisión, sin ensayos físicos de coches. La salida ordenada es unacc, acc, good, vgood. Por cada variable y cada par de niveles, comparamos todas las parejas que solo difieren ahí. Un tipo de comparación es conflictivo si a veces aumenta y a veces reduce la nota. B limita el número de tipos conflictivos. Se inspeccionó la tabla para formular la hipótesis B=1. La recuperación posterior con etiquetas ocultas es retrospectiva.

El programa no recibe el sentido de cada comparación. Empieza por 12 configuraciones aleatorias y sus vecinas a distancia de una variable. Registra aumentos y descensos estrictos. Si C tipos ya tienen ambos signos, se descartan sus restricciones. Se prueban las formas de retirar hasta B−C de los tipos con un solo signo observado. Basta retirar el máximo posible porque retirar más solo ensancha el conjunto compatible. Los pares sin signo quedan libres. Para cada hipótesis, el cierre transitivo propaga máximos de predecesores y mínimos de sucesores. Se descartan contradicciones. El intervalo final abarca todos los restantes. Cada tabla admisible está contenida en alguna hipótesis porque puede retirarse cada tipo realmente conflictivo. Si los extremos coinciden, la etiqueta queda forzada. Se consultan tandas de hasta 16, ponderadas por la anchura del intervalo. Se recorren las posiciones de la cuadrícula para el cálculo, aunque solo se pide una parte de las respuestas.

En 11 semillas, B=1 necesitó 450–592 respuestas, media 534,73. B=2 necesitó 684–799. Cero errores en los 22 ensayos. Con B=0 se rechazaron 10 ejecuciones y una devolvió 18 errores. La semilla 23 con B=1 consultó 577 registros y recuperó las 65 etiquetas vgood. En restricciones.csv figuran los 27 tipos, sus recuentos en la tabla inferida y ejemplos observados.

- Encarecer compra o mantenimiento nunca mejora la valoración. Aumentar seguridad o maletero nunca la empeora. Cuatro puertas y cinco o más son equivalentes en 432 comparaciones.
- De cuatro plazas a más, la nota sube 16 veces con tres puertas y maletero mediano, baja 18 con dos puertas y maletero pequeño y no cambia 542 veces. Los requisitos restantes de precio y seguridad están en cambios_plazas.csv. Las condiciones indicadas son necesarias, por sí solas no bastan.
- reglas.py evalúa las 60 particiones de las variables en pareja, trío y variable libre. Agrupa dos configuraciones de un bloque exactamente cuando tienen idénticas salidas para todo contexto de los otros bloques. Cualquier codificación sin pérdida dentro de este esquema debe separar perfiles distintos. El mínimo único entre esas particiones usa 16 entradas para precio, 36 para confort y 36 para la decisión final con seguridad. Las 88 entradas reproducen la tabla entera. Se cuentan celdas, sin equipararlas a bits o consultas. Ver mapa_P.csv, mapa_C.csv, decisiones.csv y particiones.csv. El esquema está inspirado en la jerarquía original, que ya recuperaba HINT según car.names y [Zupan y otros, 1997](https://file.biolab.si/biolab/blaz/papers/1997icml.pdf).

## 2. Mínimo exacto al ampliar la familia

Los identificadores parten de cero y siguen el orden cartesiano de adaptive.py. El registro 14 tiene compra y mantenimiento bajos, dos puertas, cuatro plazas, maletero mediano y seguridad alta. Sustituir solo good por vgood genera una tabla compatible con las mismas 577 respuestas bajo B=2. Aparece un segundo conflicto al pasar de dos a tres puertas. Bajo B=1 toda la tabla es única.

El verificador representa cada salida con tres umbrales booleanos ordenados. Cada par de niveles debe respetar una de las dos direcciones débiles o consumir un permiso de conflicto. Se fija un subconjunto de etiquetas y se exige que alguna respuesta difiera de la candidata. La insatisfacibilidad acredita suficiencia. Si una sola etiqueta puede variar manteniendo todas las demás, cualquier certificado tiene que incluirla. En esta tabla esas etiquetas por sí solas bastan. Una segunda implementación comprueba cada sustitución y propaga todas las orientaciones posibles hasta converger, sin SAT. En B=1 se exploraron 3.008 configuraciones y en B=2, 196. Es verificación por otro código sobre la misma base, sin revisión externa.

| Familia | Mínimo para certificar la tabla conocida | Descubrimiento directo con semilla 23 |
|---|---:|---:|
| B=1 | 137 | 577 |
| B=2 | 329 | 737 |

blindaje.py parte solo de las 577 respuestas. Bajo B=2 quedan 167 posiciones ambiguas y bajo B=3 quedan 384. Calcula sobre la candidata las 86 etiquetas obligatorias de B=2 que faltan. Hay 112 mutaciones de una sola etiqueta en esas 86 posiciones. Se obtienen las 86 respuestas y SAT confirma unicidad. El mínimo adicional para este historial y esta tabla es 86, total 663. Si alguna respuesta discrepa, debe reabrirse la búsqueda. Los certificados de 137 y 329 se eligieron con la tabla conocida. El mínimo para aprender desde cero puede ser mayor.

## 3. Proposición sobre excepciones en grafos

Esta sección cuenta aristas individuales 1→0 en un grafo acíclico orientado fijo. Es una unidad distinta de B. Una etiqueta binaria f tiene d caídas y se admite hasta b ≥ d. En cada vértice x, h cuenta las caídas incidentes. Si f(x)=0, c cuenta sucesores directos con 0. Si f(x)=1, c cuenta predecesores directos con 1. Sea M el conjunto de vértices donde c−h ≤ b−d y E los extremos de las caídas de f.

**Afirmación.** El mínimo de etiquetas para distinguir f de toda alternativa admisible está entre |M| y |M∪E| ≤ |M|+2d. Si d=0, es |M|. En el cubo booleano orientado al añadir un bit, también es |M| cuando 2d ≤ b+2.

**Prueba.** Invertir x deja d+c−h caídas. Así, cada x de M es indispensable. Una alternativa que coincida sobre M∪E mantiene las d caídas. Entre sus cambios 0 a 1, si existen, tómese uno maximal en el orden de alcanzabilidad. Sus c sucesores originalmente a cero no cambian. Aparecen c > b−d caídas nuevas. Si hay cambios 1 a 0, se usa uno minimal y sus predecesores. Ambas posibilidades contradicen el límite.

En el cubo, para un cero con h predecesores a uno y c sucesores a cero, cada pareja forma un cuadrado. El camino de dos aristas por el cuarto vértice contiene otra caída. Esos hc caminos no comparten aristas entre sí ni incidentes en x, pues los dos índices de bit determinan de forma única el cuarto vértice. Por dualidad vale para un uno. Por tanto d ≥ h(1+c). Un extremo fuera de M tendría h ≥ 1 y c ≥ b−d+2. Se deduciría 2d ≥ b+3. Bajo la condición del enunciado E queda dentro de M.

El umbral no se puede ampliar uniformemente en una unidad. Con tres bits, b=d=3 y f positiva solo en 000, M contiene 000 y 111. Otra función positiva en todos los puntos excepto 111 cumple el mismo límite y coincide en M.

verifica_cubo.py recorrió 590.887 pares de función y presupuesto en dimensiones 1–4, incluidos 245.378 bajo la condición suficiente. Se detectaron 1.900 casos en que M solo era insuficiente, todos fuera de esa condición. Los recuentos son comprobaciones de la demostración.

## 4. Rareza extrema en simulación

Para una candidata monótona, M contiene los vértices con c ≤ b. Si un cero queda a distancia j de un cero maximal superior, el subcubo intermedio aporta al menos j sucesores cero. El argumento dual vale para los unos. Basta generar hasta b capas desde la frontera y filtrar por c. cubo.py encuentra la frontera con consultas adaptativas y cláusulas que bloquean regiones ya resueltas. Es posible que la frontera sea exponencial. Se presupone el sentido creciente de las coordenadas.

En 100 bits se probaron diez permutaciones por familia. AND100 es la misma función en las diez. Con monotonicidad, AND12 exigió 112–113 consultas, AND20 exigió 118–121 y tres términos de 20 variables con 16 comunes exigieron 379–380. Verificar además la candidata frente a rivales con hasta una caída elevó los totales a 1.254–1.256, 1.797–1.800 y 6.567–6.569. Si la verificación falla, el código de simulación se detiene y no certifica.

Si el vértice superior es negativo y b=1, las 100 posiciones inmediatamente inferiores y el superior bastan. Desde un positivo a distancia j ≥ 2 hay j caminos ascendentes disjuntos en aristas, obtenidos por rotaciones de los bits ausentes. Cada uno necesitaría una caída. Se ensayaron los 100 posibles positivos aislados y el control sin positivos. Un único positivo en el fondo viola el límite con 100 caídas y resulta invisible a esos 101 puntos.

## Antecedentes y reproducción

La idea de un conjunto de enseñanza y la identificación de fronteras tienen precedentes. Véanse [Bioch e Ibaraki](https://www.sciencedirect.com/science/article/pii/S0890540185711571), [Guillory y Bilmes](https://proceedings.mlr.press/r9/guillory11a.html) y [Dasarathy y otros](https://proceedings.mlr.press/v40/Dasarathy15.html). El umbral para el cubo merece revisión específica. No se acredita prioridad.

Ejecutar en esta carpeta, en orden, adaptive.py, reglas.py, minimum.py, exact.py, verifica.py, blindaje.py, cubo.py y verifica_cubo.py con Python y las dependencias de la carpeta principal. Los archivos certificado1.csv y certificado2.csv son cotas del primer método. Los mínimos están en minimo1.csv y minimo2.csv.
