# Interacciones LIX · Informe privado

## 1. Medir

La nota Teoria.md reduce el presupuesto suficiente de 100 a 78 sumas con el techo del 0,1 % por señal fija. Con 79 ya baja al 0,02395 %, por debajo del 0,05837 % reportado en LVIII. Cambia la regla de decodificación. La nueva garantía sin abstención presupone resolver la minimización o justificar que el candidato tiene como máximo tantas entradas como la verdad. El buscador rápido no lo demuestra en general. minimum.py es la formulación mixta, con límite de cuatro segundos por ejemplo. Terminó para n=12, k=3 y n=256, k=1. Agotó el plazo en los ejemplos de 8 y 15 sin aportar testigo. Ni ese plazo ni la aritmética flotante certifican optimalidad.

## 2. Inferir y certificar

Simulación. Cada semilla y tamaño comparte señal y matriz entre cinco modos. Los modos de retry son limpio, cuatro respuestas 2000, perturbación uniforme ±120 en cuatro filas, supresión de una contribución en cuatro filas e inversión de signo en cuatro filas. Puede haber perturbaciones nulas. No son cinco muestras independientes. Ruido ordinario uniforme ±1. Se comprueba la igualdad de posiciones, sin exigir amplitudes exactas.

| Variante | Casos resueltos | Con 15 | Soporte falso devuelto |
|---|---:|---:|---:|
| fast 56+24 |347/750|6/250|0|
| fast 67+24 |423/750|41/250|0|
| lp80 56+24 |124/225|8/75|0|
| compatible 80 |357/375|107/125|0|
| retry 80 |438/450|138/150|0|
| retry78 |438/450|138/150|0|

Los dos primeros controles utilizan el protocolo inicial. Los restantes son exploratorios. En las variantes con comprobación separada el quinto modo sustituye cuatro verificaciones por 2000. Las variantes conjuntas prueban una propuesta voraz, programación lineal y, desde retry, intercambios en soportes prometedores. Comprueban factibilidad aproximada en las filas con menores residuos con tolerancia numérica de 1e−7. Para s conocido igual a 15 la restricción de cardinalidad es automática, pero falta una validación de factibilidad exacta. La mediana de retry78 es 8,32 ms y el percentil 99 alcanza 1,15 s. Las muestras a 78 y 80 usan semillas distintas. No se puede atribuir causalmente una mejora de velocidad. Las abstenciones exigen otra vía o intervención externa que no está incluida en 78.

## 3. Compute

transformer.py entrena desde cero un bloque pequeño con atención de una cabeza, conexiones residuales y capa de avance sobre dígitos manuscritos de sklearn. Entrena con 1.400 y evalúa 397, con 86,15 % de acierto antes de cuantizar. Se extraen tres multiplicaciones reales. La cuarta es sintética de 1024 por 1024. Ensayo CPU de valores enteros redondeados a escala 127 almacenados en FP64. No mide inferencia completa, GPU, FP16, BF16 ni núcleos INT8. No había GPU expuesta.

Medianas en ms, 12 repeticiones por cinco modos por tarea y método, orden aleatorio. Los modos pesan igual y no representan incidencias productivas. Se excluyen preparación, copia común y producto inicial. El comparador full reemplaza el resultado. Los demás pueden corregirlo en memoria.

| Operación | Repetir | Freivalds por filas | Por columnas | 16 binarias |
|---|---:|---:|---:|---:|
| Q |0,174|0,077|0,268|0,364|
| FF1 |0,362|0,100|0,398|0,570|
| FF2 |0,521|0,232|0,619|0,711|
| HPC |65,902|3,280|4,660|9,006|

La proyección por filas gana las cuatro medianas agregadas. Detectar y recalcular todo pierde ante reparar por filas en agregado. Hay cambios por modo, véase stats.log. Los momentos constantes y lineales dejan pasar los 48 casos de tripletas (1,−2,1) porque anulan ambas sumas. Los demás métodos dejan cero resultados erróneos en las 240 pruebas de cada uno. Fallos inyectados tras la multiplicación, verificador y reparación fiables.

Para un error fijo antes de proyectar, fijar todos los coeficientes salvo uno asociado a una entrada errónea deja como máximo un valor que anula la diferencia. Con sorteo uniforme entre 65536 valores, por unión sobre ≤32 filas erróneas el riesgo es ≤32/65536. Para 16 proyecciones binarias independientes el mismo límite sigue de 2^−16 por fila. Requiere aritmética exacta, aleatoriedad independiente y ausencia de errores en el verificador. En los tamaños y magnitudes del ensayo incluso 3176×1024×128²×65535 queda bajo 2^53. No extrapolar a tensores flotantes generales.

## 4. Descubrir, verificar y reparar

Comparar el coste incremental de repetir R con V + E[P] + H/N + E[L], donde V es verificar, P la reparación y las escaladas, H la integración para N operaciones y L la pérdida residual. Si el margen R−V−E[P]−E[L] es positivo, el equilibrio exige N≥H/margen. Usar idénticas unidades y comparar también con el verificador rival. Si ambos parten de un producto ya disponible, su coste inicial se cancela. Para velocidad extremo a extremo debe incluirse. No hay tarifas, consumos medidos, prevalencia real ni ventaja frente a Freivalds que justifiquen euros ahorrados. Para Sensing, 78 lecturas cuestan menos que 100 solo si los 22 costes evitados superan el extra de búsqueda, integración, validación y escalada. Una máscara matemática puede requerir varias exposiciones.

## 5. Originalidad y protección

La candidata a nota de investigación es la cota finita que combina una malla parcial, interpolación por determinante máximo, anticoncentración y submuestreo de filas. La técnica de anticadenas, los pivotes de volumen máximo y el conteo por bolas son conocidos. Se requiere revisión independiente de la combinación, comparación de constantes y búsqueda de prioridad. Los cálculos de fracciones comprueban la expresión, no la prueba lógica. No se ha presentado ni publicado nada.

Antecedentes y alcance de la búsqueda preliminar

- [Abdalla, recuperación robusta con matrices Bernoulli dispersas](https://arxiv.org/abs/2112.14148). Contexto de recuperación, sin equivalencia acreditada con nuestra cota.
- [Gąsieniec y colaboradores, corrección de productos](https://arxiv.org/abs/1602.00435). Impide presentar la idea general de reparar productos como propia.
- [WO2024065794A1](https://patents.google.com/patent/WO2024065794A1/en) trata de fallos en transformers. [US20110107164A1](https://patents.google.com/patent/US20110107164A1/en) trata de mediciones de signo, diferentes de nuestras sumas cuantitativas.
- [Directrices europeas G-II 3.3](https://www.epo.org/en/legal/guidelines-epc/2026/g_ii_3_3.html). Una posible vía técnica sería el control de un equipo específico con tratamiento de saturaciones y asignación del presupuesto de exposición. Falta demostrar un efecto diferencial y revisar reivindicaciones y familias por jurisdicción. No hay dictamen de patentabilidad ni libertad de explotación. Revisar antes de divulgar.

## Reproducción

Extraer en carpeta privada y ejecutar en una copia, pues se regeneran CSV y pesos. Python con requirements.txt, OPENBLAS_NUM_THREADS=1 y OMP_NUM_THREADS=1. Ejecutar python checksubset.py, python independent.py y python resumen.py para verificar cuentas y resumir. Para repetir los ensayos ejecutar con Python fast.py, lp80.py, compatible.py, retry.py, retry78.py, extra.py, minimum.py, transformer.py y stats.py. Los tiempos dependen del equipo. protocol.sha256 identifica el protocolo inicial local, sin sellado externo. LVIII se conserva como ZIP de procedencia. No se ha reauditado todo su historial.
