# Interacciones Cero IV · 23 de diciembre de 2026

Pruebas privadas para continuar con Claude. Esta versión lleva el selector al recorrido completo de Pythia-70M safe de WeightLab 7, estudia decisiones con varios niveles de información y comparte mediciones entre alarmas. No se usaron exámenes reservados. El objetivo en lenguaje es conservar el índice de máximo logit, con desempate por menor índice. Las pruebas no miden perplejidad, calidad del texto ni muestreo probabilístico.

## Reproducción

Desde la raíz ejecutar `bash interacciones_cero_iv/reproducir.sh` en una copia de trabajo. Se requieren Linux x86-64, CPU con AVX512VNNI, g++ con OpenMP, unzip, sha256sum, Python 3.12, NumPy 2.3.5, SciPy 1.17 y zstandard 0.25.0. No desactivar las aserciones. Con `--sin-pesos` se ejecutan solamente el control matemático y las alarmas. Los programas regeneran las tablas. Los tiempos dependen del equipo. Las pruebas se ejecutaron por componentes y no se validó el lanzador completo en otra máquina.

Las dependencias se recuperan de las carpetas históricas de esta rama. Se conservan las licencias y avisos de Cero II y III. Pythia-70M de EleutherAI bajo Apache 2.0, modificado en WeightLab y de nuevo en este experimento. Los archivos audit.npy y fresh.npy son extractos tokenizados históricos de WikiText-2 raw v1 de Merity et al., Pointer Sentinel Mixture Models, 2016, CC BY-SA 3.0, https://creativecommons.org/licenses/by-sa/3.0/ y https://huggingface.co/datasets/Salesforce/wikitext . Se extrajeron del paquete privado WeightLab_7.zip, véase NOTICE.txt. No son datos inéditos ni una validación independiente. No hay acceso en este entorno a GPU o Leonardo. No extrapolar a 7B.

## 1. Cuánta información hace falta con varias etapas

Sean n candidatos independientes. En la etapa 0 de cada uno se conoce un intervalo de puntuaciones. Cada paso individual revela el intervalo siguiente, contenido en el anterior. El último revela la puntuación exacta. Cada apertura cuesta una unidad y para llegar a la etapa j hay que pagar las j anteriores. Solo se puede inferir lo que implican las cotas independientes. Se ordenan los extremos por la pareja (valor, −índice).

**Regla de prioridad.** Si un límite inferior gana a todos los superiores rivales, parar. En caso contrario, abrir el nivel siguiente del mayor extremo superior y actualizar. Acotar los niveles sucesivos por la intersección con el nivel anterior.

**Proposición.** Sean C el mínimo retrospectivo de pasos para el ganador g y d_g la profundidad final de g. El coste Q satisface

    C ≤ Q ≤ C + d_g.

Prueba. Cuando se abre un rival de g, su cota superior supera la puntuación real de g, pues la cota superior actual de g la alcanza o supera. Con un prefijo de ese rival que termine allí o antes todavía podría ganar aun si se revelara todo lo demás. Por independencia, ese paso es obligatorio en cualquier certificado. Los únicos pasos potencialmente sobrantes pertenecen al ganador. Hay a lo sumo d_g de ellos. El algoritmo solo para con certificado, lo que da la otra desigualdad. Para costes positivos por etapa, el mismo argumento acota el exceso por la suma de los costes de los niveles del ganador.

**Cálculo exacto de C para auditar.** Para cada profundidad j de g, formar el límite inferior L_g(j). Cada rival i cuesta el primer nivel r con U_i(r) inferior a L_g(j), usando el desempate. Si alguno no existe se descarta j. Minimizar j más la suma de esos costes. Se obtiene una cota necesaria por independencia y suficiente por separación. Si incluso el límite inferior del penúltimo nivel de g pierde contra un rival real, el ganador debe llegar al último nivel y la regla alcanza el mínimo. Esta proposición es una derivación interna. No se acredita prioridad científica.

El límite puede alcanzarse. Considerar A con intervalos [0,5], [1,4], [2,2] y B con [1,3], [1,1], [1,1], dando a A preferencia en empates. La regla abre A dos veces y B una. Una sola apertura de B no bastaría con el cero inicial de A. Para obtener un exceso de dos, cambiar el extremo inferior inicial de A a 1. Con [1,5], [1,4], [2,2], una sola apertura de B certifica A.

niveles.py comprueba 9.261 entradas de tres candidatos con dos pasos posibles, valores enteros de 0 a 2 y empates. Compara contra todos los planes de profundidad. En 8.073 casos obtiene C, en 795 obtiene C+1 y en 393 obtiene C+2. No hay errores. Como en Cero III, la garantía no cubre correlaciones que permitan extraer información adicional de otros candidatos.

## 2. Cómo funciona el formato operativo

Se usa IC03 como origen. Los coeficientes enteros q de la matriz de salida se recortan a [−32,31] y se conservan todas las diferencias en una lista por fila. Tres bytes almacenan cuatro valores desplazados de seis bits. En la cabeza de salida hay 4.081 excepciones entre 25.755.648 coeficientes. empaquetar.py reconstruye la matriz completa de códigos y exige igualdad exacta. El archivo IC03 en disco no se ha reducido.

Se aproxima x con una escala común y un entero z entre −32.000 y 32.000. Se escribe z = 256h + l con dígitos con signo. La primera pasada solo usa h. La segunda incorpora l. Para cada aproximación y de x se utiliza el centro sᵢ qᵢ·y + dᵢ u·x de Cero III y un radio

    ||x||₂ ||eᵢ||₂ + ||x−y||₂ ||sᵢqᵢ||₂ + 0,0001.

El último término es una holgura numérica experimental. La desigualdad matemática previa al redondeo procede de Cauchy-Schwarz. La recuperación final reconstruye la fila original y usa el mismo producto acumulado en FP64 que la referencia directa. No hay prueba formal del redondeo en todas las CPU. El vector exactamente nulo se resuelve por desempate antes de realizar productos.

- cascada.cpp prioriza completar la lectura barata de los supervivientes antes de abrir filas exactas.
- prioridad.cpp emplea una cola por límite superior que intercala pasos baratos y caros, y mantiene intersecciones. Es la versión a la que se aplica la proposición de coste unitario.
- En 1.536 estados históricos, la cascada hizo 51.424 segundas lecturas y 37 reconstrucciones. Prioridad hizo 31.860 y 410. La suma bajó de 51.461 a 32.270 pasos, frente al mínimo posterior de 32.135. Prioridad alcanzó el mínimo en 1.401 estados y en los 135 restantes necesitó uno más. No hubo errores frente a la salida directa. Los 77.266.944 primeros productos siguen siendo necesarios para esta implementación.
- Si una reconstrucción cuesta más de 19.564/373 ≈ 52,45 segundas lecturas, la cascada tiene menor coste ponderado para estos recuentos. Esta cuenta excluye las colas, las diferencias de acceso y la primera pasada. No inferir velocidad a partir de ella.

## 3. Modelo completo y comparadores

modelo.py implementa inferencia autorregresiva incremental con caché de claves y valores, seis capas y cabeza de 50.304 filas. Los cuatro métodos reciben los mismos prefijos de 16 tokens, eligen por máximo y realimentan sus respuestas para generar 32 tokens por prefijo. Los tiempos incluyen la lectura de los prefijos por la red. Se usó un hilo. El formato y el programa son específicos de esta referencia.

En inicial.json se conservan las cuatro rondas rotando el orden, 31 prefijos y 992 tokens por método y ronda. Medianas con pesos preparados, en segundos: directa FP64 11,886, NumPy BLAS FP32 15,240, Cero III compacto 8,680 y IV cascada 8,572. Las cuatro rutas generaron los mismos tokens. La diferencia de 0,108 s frente a III es pequeña, cambia de signo entre rondas y no acredita una mejora estable. El índice de salida sí pasó de 27.568.640 a 21.363.596 bytes, un 22,51 % menos. El ensayo inicial precede al atajo para el vector nulo. El archivo de reproducción generacion.json se actualiza al repetir con el atajo. El caso de estrés nulo antes abría 50.304 filas. empate.json confirma que ahora abre cero, incluyendo control con otros cien vectores.

recorrido.py mide la preparación y la generación por separado sin conservar otra cabeza en el mismo camino. Alterna el orden entre los dos conjuntos. En fresh se generaron 1.024 tokens y en audit 992. Todos coincidieron mediante SHA-256 con la referencia incremental. Los tiempos totales por conjunto, en segundos, fueron 12,904 y 13,370 en directa, 10,029 y 9,893 en cascada, 9,889 y 9,539 en prioridad. Son observaciones locales con variabilidad por caché y carga del equipo. El cálculo directo incluye la construcción de la matriz completa. La ruta de IV parte del archivo IC03 existente. Se excluyen compilación y fabricación inicial de ese archivo.

## 4. Compresión de entrada y salida

entrada.py usa el mismo esquema de seis bits y correcciones en la tabla de entrada. Se despliega una fila por token. integrado.py coteja todas las filas reconstruidas byte a byte con la entrada de WL7 y reproduce las dos huellas de generación. La variante integrada prioriza memoria. No confundir sus tiempos con los de recorrido.py.

| Datos operativos persistentes | Bytes |
|---|---:|
| Entrada | 19.721.548 |
| Capas intermedias | 75.661.312 |
| Salida | 21.363.596 |
| Total IV integrado | 116.746.456 |
| Total de parámetros desplegados FP32 | 281.706.496 |

El ahorro del 58,56 % es de arrays de pesos y sus índices frente al despliegue FP32. Se excluyen la caché KV de 6.291.456 bytes, activaciones, temporales de preparación, código y objetos de Python. No representa RAM máxima del proceso, compresión adicional del modelo ya guardado ni ahorro energético. El modelo original WL7 safe ya estaba comprimido. No se alteraron las capas intermedias. Las dos ejecuciones integradas tardaron 10,44 y 10,02 s con una preparación común de 1,31 s. Se ejecutaron con otras comprobaciones en marcha y no constituyen una comparación controlada de latencia.

## 5. Electricidad con tres alarmas simultáneas

alarmas.py reutiliza cada lectura en las tres decisiones a 7.000, 8.000 y 9.000 W. Con los momentos de IX, cada bloque tiene como información pública el mapa de ausencias, cuenta, suma y suma cuadrática. Se actualizan al medir. Se para solo si el intervalo residual decide todos los umbrales. El orden prioriza el umbral ambiguo más bajo y conserva la continuidad de III. El coste excluye producir estos resúmenes.

El verificador retrospectivo considera una sola banda por conjunto oculto. Si dos valores ocultos pertenecen a bandas diferentes, se podrían permutar sin cambiar los resúmenes y cambiarían las etiquetas. Dentro de cada banda se prueban subconjuntos de mayor a menor hasta que el criterio de momentos decide las tres alarmas. Esta enumeración es solo de auditoría en bloques de hasta 15. El modelo de incertidumbre de IX admite valores reales libres.

En 2.049.280 registros válidos se tomaron 6.147.840 decisiones binarias sin discrepancias. Las tres políticas de III por separado emplearon 32.019 lecturas. Una caché compartida entre esas políticas reduce el coste a 19.822. El orden conjunto de IV necesita 19.423, con 399 lecturas adicionales evitadas frente a la caché. El mínimo retrospectivo es 11.093. Se alcanzó en 1.402 de los 3.909 bloques ambiguos. Es una simulación histórica, sin dispositivo físico.

## 6. Auditoría de precisión y límites

- verificar.py compara la red original procesada por secuencia y la red incremental sobre 8.064 posiciones de WikiText-2 con entradas reales, no generadas. Con producto matricial FP32 por lote cambiaron cuatro índices. La diferencia máxima absoluta entre estados fue 0,01702. No hay equivalencia bit a bit entre las dos maneras de evaluar las capas. En aislar.json cada tripleta contiene los ganadores FP32 por lote, directo FP64 e IV para un mismo estado.
- todos.py verifica la cascada sobre los dos conjuntos de estados. Para cada uno de los 16.128 estados evaluados, coincide con la cabeza directa que acumula productos en FP64. Frente al producto matricial FP32 sobre esos mismos estados, la cascada difiere en dos posiciones de la vía por lotes y una de la vía incremental. Los dos recuentos se refieren a comparaciones distintas.
- fronteras.py construye 384 entradas casi empatadas proyectando 128 estados sobre el hiperplano entre dos filas y moviendo una componente al valor FP32 representable anterior o siguiente. Ambas implementaciones de IV coinciden con la referencia directa FP64 en las 384. BLAS FP32 y la referencia directa difieren en 221. Esta muestra es deliberadamente adversa y no estima una frecuencia en lenguaje natural.
- Para reproducir exactamente una referencia FP32 concreta hace falta fijar el orden de reducción, el tipo de dato y la biblioteca. Estas pruebas no demuestran una garantía universal en aritmética flotante. Las cuatro discrepancias iniciales no deben ocultarse ni imputarse todas al selector.
- Se ejecutaron los módulos de pesos en el entorno de trabajo y se comprobó el lanzador con --sin-pesos. Los cuatro recorridos temporizados iniciales están archivados en inicial.json. Repetir el lanzador con pesos genera además generacion.json con el atajo de desempate ya instalado. El módulo integrado reutiliza la huella de recorrido.json. La parte de pesos requiere el repositorio completo en la rama indicada, no solo el directorio de IV.

## Siguiente decisión de ingeniería

Usar III como control de velocidad, IV integrado como candidato de menor almacenamiento operativo y evaluar por separado la latencia cuando cambian el lote y la longitud de contexto. Antes de extrapolar a otra arquitectura hay que verificar que su tabla admita la factorización E8 usada aquí. Una mera conversión de Qwen 7B a este formato no está justificada por estos experimentos. No se ha demostrado prioridad científica ni patentabilidad.
