# Interacciones XXIX · Cuánto cuesta verificar una detección

21 de diciembre de 2026 · Nota técnica reproducible, sin revisión externa

## Dictamen

La selección automática mejoró en consultas. La prueba científica más defendible de esta edición es un resultado exacto sobre confirmaciones adicionales con capacidad limitada. Se separa de la conjetura de ventanas de XXVIII, aún abierta para umbrales intermedios. No se ha certificado prioridad ni se ha medido el ahorro en un instrumento físico.

## 1. Un problema de verificación con solución exacta

Una prueba OR sobre un conjunto devuelve uno si contiene al menos un positivo. Consideremos una lista candidata P de positivos entre n elementos y una historia de respuestas totalmente compatible con P. Se admiten hasta e respuestas falsas en toda la historia, incluidas las futuras. Las nuevas pruebas pueden repetirse, cuestan una unidad y admiten cualquier grupo de hasta B elementos, con B≥1. Queremos certificar P si todas las nuevas respuestas concuerdan. Si hay contradicción se requiere recuperación aparte.

Para cada positivo i, contar en rᵢ las consultas anteriores cuyo único positivo según P es i. Para cada negativo j, contar en rⱼ las consultas anteriores negativas que lo contienen. Definir dᵢ = max(0, e+1−rᵢ). Sea N el complemento de P y máximo vacío igual a cero.

**Teorema.** Sobre la rama de confirmación, el número mínimo exacto de consultas adicionales es

M = Σ(i en P) dᵢ + max{ max(j en N) dⱼ, techo[Σ(j en N) dⱼ / B] }.

**Necesidad.** Si se quita un único positivo, solo cambian las consultas que lo aislaban. Si se añade un único negativo como positivo, solo cambian las negativas que lo contenían. Con e discrepancias o menos cualquiera de esas alternativas podría simular el historial observado. Cada positivo requiere sus propias consultas adicionales porque una prueba solo puede aislar a uno. Tales pruebas no cubren la necesidad de ningún negativo. Para negativos, cada consulta cubre a lo sumo B demandas y una por elemento. De ahí las tres cotas incluso con adaptación.

**Suficiencia.** Hacer dᵢ consultas unitarias por positivo. Crear tantos grupos negativos como indica el máximo en la fórmula. Asignar las dⱼ copias de cada elemento consecutivamente a los grupos en orden circular, continuando donde terminó el anterior. Ningún elemento se duplica dentro del mismo grupo y las cargas difieren a lo sumo en uno. Si no hay demanda no se abre ningún grupo. Cualquier alternativa que añade un positivo contradice al menos e+1 resultados negativos. Si solo elimina positivos, contradice al menos e+1 resultados que aislaban a uno eliminado. Esto descarta también las alternativas que cambian muchos elementos. El mínimo queda probado.

**Recuperación.** En caso de contradicción se descarta la ronda y se reduce en uno el presupuesto restante de errores. En el código, si el historial de búsqueda contradice la reconstrucción, también se reinicia. Una ronda sin errores siempre reconstruye correctamente con estas políticas, así que cada reinicio consume al menos un error. Por inducción, con hasta e inversiones se recupera el conjunto exacto. No se exige independencia para esta parte. La optimalidad de M solo cubre la confirmación concordante, no el coste global ni el de reiniciar. El ensayo principal admite B=128 y 128 elementos por bloque. Para B menor el plan de búsqueda inicial debe respetar igualmente la capacidad.

certificate.py contrasta la fórmula con optimización exhaustiva independiente sobre todas las alternativas para n=3, B=1,2,3, e=0,1,2 e historiales de hasta cuatro pruebas con repetición. Las 13.800 comparaciones coincidieron. optimal.py aplica el caso de capacidad completa.

## 2. La conjetura distinta de las ventanas

Para los n−w+1 intervalos de ancho w se pregunta si hay al menos k positivos. Solo se leen bits individuales y exactos. El objetivo es minimizar el máximo exceso sobre el menor certificado retrospectivo de cada entrada. La regla elige la posición libre más reciente de la primera ventana pendiente. Para k=1 o w se mantiene la prueba de XXVIII de (w−1) suelo((n+1)/(w+1)). Para 1<k<w, si d=max(w−k,k−1) y n−w=q(w+1)+r, la candidata es d(1+q)+min(d,max(0,r−2)). Véase informe.md para el argumento parcial y el modelo.

Se añadieron 55 juegos de tamaño 14 y 63 de tamaño 15, omitiendo los simétricos por complemento. Sumados a 442 previos son 560 juegos exactos, sin discrepancias. La enumeración hasta 19 ya realizada en XXVIII compara regla y fórmula, sin optimizar el resto de árboles. Falta demostrar para todo tamaño la cota superior de la regla y la inferior contra todo árbol para los umbrales intermedios. El teorema de confirmaciones no cubre esa laguna.

## 3. Comparación de métodos

En cada fuente se empieza sin historial. La versión anterior elegía entre 15 planes y empezaba midiendo individualmente. Ahora se prueban 27, con desempate inicial a favor de dividir un grupo de 128 ordenado por la señal. Se incorporan barridos de positivos consecutivos y cambios a pruebas individuales cuando una mitad resulta densa, en ambos sentidos y con ambos órdenes. Se selecciona por coste acumulado de bloques previos de esa fuente. Después de reconstruir un bloque se simulan las demás políticas con la reconstrucción. El indicador está disponible sin coste en el modelo. Los ensayos con ruido reproducen la secuencia de planes del ensayo limpio para aislar la verificación. No simulan la deriva de un selector entrenado sobre errores.

| Muestra | Elementos | Positivos | XXVIII | XXIX | Fijo ordenado de 128 | Mejor plan por bloque con futuro |
|---|---:|---:|---:|---:|---:|---:|
| Diez fuentes anteriores | 124.800 | 3.707 | 17.696 | 15.959 | 17.052 | 14.864 |
| Imagen China | 273.280 | 13.961 | 34.527 | 23.815 | 34.377 | 20.964 |
| Imagen Flower | 273.280 | 1.038 | 8.012 | 7.872 | 7.864 | 6.726 |
| Jacksboro | 138.624 | 3.814 | 12.222 | 9.597 | 12.123 | 8.528 |
| Topobatimetría | 10.880 | 1.134 | 3.727 | 3.332 | 3.622 | 2.898 |
| Nuevas | 696.064 | 19.947 | 58.488 | 44.616 | 57.986 | 39.116 |

Todas las etiquetas se recuperaron en el ensayo limpio. En Flower gana el orden fijo por ocho consultas. También se ensayó Dorfman en dos etapas y búsqueda binaria del primer positivo con reinicio sobre el resto, ordenando por indicador, para tamaños 2,4,8,16,32,64,128. Las mejores sumas retrospectivas por banco fueron 27.800 y 19.661 en el anterior, 83.544 y 117.435 en el nuevo. Son implementaciones de referencia y no cubren todas las técnicas publicadas. El cambio inicial y el aumento de candidatos están mezclados en la comparación.

El banco adicional toma todos los bloques completos de 128 píxeles consecutivos de dos fotografías de sklearn.datasets.load_sample_image (China y Flower, rojo ≥245, verde auxiliar) y dos mallas de Matplotlib (jacksboro_fault_dem, elevación ≥900, y topobathy, valor ≥1000, columna auxiliar). Se regeneran desde las distribuciones instaladas. Son cuatro fuentes nuevas respecto al banco de XXVIII en dos modalidades espaciales, no cuatro industrias ni cientos de miles de observaciones independientes. Se corrigió una consulta de grupo vacío tras una primera ejecución parcial de China y se volvió a ejecutar el conjunto. Es una evaluación exploratoria interna.

La reducción de llamadas frente a XXVIII es 9,82 % en las anteriores y 23,72 % en las nuevas. Las participaciones en grupos aumentaron de 185.898 a 199.211 en el banco anterior. Si cada llamada cuesta F y cada inclusión cuesta V, XXIX mejora frente a XXVIII en ese banco cuando 1.737 F > 13.313 V, sin otros costes. No sumar estas reducciones a las obtenidas frente a lectura exhaustiva.

## 4. Ruido y fallos

Una consulta lógica puede decidirse por mayoría de tres lecturas, parando al reunir dos votos. Con inversiones independientes de probabilidad p su probabilidad de error es 3p²−2p³. Para p=0,01 da 0,000298. El verificador final tolera hasta dos errores lógicos por bloque. Un número ilimitado de errores o una ceguera sistemática quedan fuera de la garantía.

Se repitieron diez veces los 6.413 bloques con inversiones independientes del 1 % por lectura. Mismas etiquetas, distintas realizaciones. Los costes incluyen votos y reinicios. Comparación de políticas fijas sobre los planes limpios con diferentes secuencias pseudoaleatorias.

| Método | Llamadas físicas simuladas | Falsos negativos | Falsos positivos |
|---|---:|---:|---:|
| Sin protección | 606.995 | 8.239 | 2.976 |
| Mayoría de tres | 1.818.102 | 171 | 96 |
| Mayoría de tres y verificación sencilla e=1 | 2.746.767 | 4 | 0 |
| Mayoría secuencial y verificación mínima e=2 | 2.398.257 | 0 | 0 |

El último método cambia más de un componente. El ensayo no atribuye la mejora a uno solo. Se verificaron también 31.347 inyecciones de un error en la versión mínima con e=1, recorriendo cada punto posible del trayecto limpio antiguo y hasta tres puntos por bloque nuevo. Sin ruido el coste de confirmar contra dos errores lógicos fue 23.289 y 93.808 llamadas por banco, incluyendo búsqueda. Al ocultar sistemáticamente el primer positivo de cada bloque no vacío al propio sensor, se perdió uno en los 1.673 bloques afectados. Ninguna repetición del mismo dispositivo distingue ese escenario de una ausencia verdadera.

## 5. Ensayo de sistema y validación física pendiente

En Linux tmpfs se creó un archivo disperso con una página por etiqueta del banco antiguo y datos solo en las positivas. Se midió con reloj monotónico durante 12 rondas de orden rotatorio, sin contar la creación del archivo. Medianas de esta máquina compartida, sin garantía de reproducir tiempos.

| Método | Llamadas SEEK_DATA | Milisegundos |
|---|---:|---:|
| Consulta por página | 124.800 | 70,51 |
| División binaria en orden de archivo con presencia booleana | 22.866 | 14,18 |
| Uso directo del desplazamiento nativo | 3.708 | 2,54 |

La interfaz nativa da más información. Conviene usarla cuando esté disponible. La prueba mide una política binaria, no todo el selector, y no acredita ahorro en sensores, energía o dinero.

Para un ensayo instrumental se necesita un dispositivo con OR efectivo o una medición equivalente validada, capacidad máxima, segunda referencia independiente y acceso al coste marginal. Separar negativos, positivos únicos, mezclas densas y valores cerca del límite de detección. Aleatorizar el orden de métodos sobre entradas emparejadas, incluir preparación, repeticiones, señal auxiliar, cómputo, tiempo y energía. Registrar por separado falsos negativos y fallos comunes. Fijar antes del ensayo el riesgo aceptable y el coste objetivo. No desplegar como control crítico basándose en esta simulación.

## 6. Originalidad y reproducción

La literatura de evaluación competitiva y complejidad por instancia ya compara con certificados. Los artículos consultados consideran razones competitivas y problemas distintos del exceso aditivo de todas las ventanas. El uso de probabilidades previas, búsqueda adaptativa bajo ruido y pruebas con mentiras tiene antecedentes. El criterio de aislamiento se relaciona con elementos enmascarados en group testing. La fórmula de confirmación residual con capacidad limitada es una candidata a nota técnica, posiblemente un corolario de resultados previos. No se localizó una coincidencia exacta en la revisión dirigida. No es dictamen de prioridad, arbitraje ni búsqueda exhaustiva de patentes.

- https://rutcor.rutgers.edu/Milanic.pdf
- https://arxiv.org/abs/2309.15026
- https://arxiv.org/abs/1401.3667
- https://arxiv.org/abs/2106.12193
- https://ssa.cf.ac.uk/zhigljavsky/pdfs/search/Group%20testing%20lies.pdf
- https://arxiv.org/abs/1902.06002

Usar Python 3 con requirements29.txt. Ejecutar por orden external.py, experiment.py, noise.py, optimal.py, rivals.py, certificate.py, summary.py y check29.py. kernel.py requiere Linux y /tmp con SEEK_DATA que distinga huecos. Para ampliar los cálculos heredados compilar con g++ -O3 -march=native extra.cpp -o extra y ejecutar ./extra 14 14 > extra.csv. Repetir con extend.cpp y ./extend 15 15 > extend.csv. No aumentar las dimensiones sin revisar memoria y tipos. informe.md y procedencia_XV.md son antecedentes históricos. Las nuevas matrices se regeneran localmente con external.py. Los CSV conservan las métricas por bloque. Los códigos de noise.csv clean, verify1, verify2, majority, combined y single son respectivamente sin protección bajo ruido, verificación básica uno y dos, mayoría, combinación básica e inyección única. En optimal.csv c1 y c2 son llamadas limpias, y calls, fn, fp y bad corresponden a las diez repeticiones con ruido.
