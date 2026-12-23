# ¿Cuánto puede influir lo que aún desconocemos?

Interacciones VIII · Nota de investigación · 21 de diciembre de 2026

## Resultado en una frase

Para un predictor eléctrico con interacciones triples, al exigir que el error por ocultar datos no supere 300 W en al menos el 99 % de los contextos históricos, se pueden ocultar dos de diez lecturas candidatas. Se certificó mediante una muestra aleatoria del 1 % y se comprobó después en el resto. El umbral es ilustrativo, elegido durante la exploración. El resultado depende del modelo, del objetivo y de qué datos se permite ocultar.

## 1. Qué cantidad estamos midiendo

Sea F la salida completa y x un contexto. H es el conjunto de entradas ocultas. La fibra de x contiene todas las entradas que coinciden con x fuera de H. Para cada contexto definimos

    R_H(x) = [máximo de F en la fibra − mínimo de F en la fibra] / 2.

Es el menor error absoluto máximo posible si hay que responder con un único número a todas las posibilidades de esa fibra. Los dos extremos obligan a errar al menos R_H y su punto medio lo consigue. La diferencia máxima entre respuestas completas es 2R_H. La expresión se vuelve mayor o igual al ocultar más posiciones. Esto permite descartar todas las selecciones mayores si ninguna de un tamaño dado cumple.

La garantía exige cubrir cualquier valor binario de las entradas faltantes en cada contexto aceptado. Incluye combinaciones que pueden ser físicamente improbables. No estima el efecto de modificar causalmente un aparato. El error real de pronóstico se estudió aparte.

## 2. Información sin observar y límite de imposibilidad

Una sola entrada jamás consultada puede esconder una respuesta arbitrariamente grande. Sin límites sobre el sistema, dos funciones que coinciden en toda la muestra pueden tener máximos tan diferentes como se quiera. Si se sabe que toda salida está entre a y b, la incertidumbre de una respuesta sin más datos puede ser (b−a)/2. Una muestra muy grande no elimina la excepción.

Es distinto conocer una regla y no ver algunas entradas, ignorar términos de la regla o no conocer la distribución de los casos futuros. Se necesitan tres garantías diferentes.

### Con una cota sobre la complejidad de la regla

Fijadas las variables visibles, codificamos las h ocultas mediante ceros y unos. Si el grado de interacción entre ellas es como máximo d, escribimos

    F(S) = suma de c_T para T contenido en S y |T| ≤ d.

S es el conjunto de posiciones activas. La inversión de Möbius da

    c_T = suma para A contenido en T de (−1)^(|T|−|A|) F(A).

Al sustituir, las contribuciones de cada subconjunto propio se anulan por el binomio de Newton. Solo sobrevive el coeficiente buscado. Por tanto se requieren como máximo Σ C(h,i) consultas, desde i=0 hasta d. Para recuperar toda función de esta clase se requieren también al menos tantas evaluaciones exactas en el peor caso. Con menos restricciones lineales queda un polinomio no nulo que se anula en los puntos consultados, incluso si se escogen adaptativamente siguiendo la función cero. Esta necesidad se refiere a recuperar la función completa.

Para diez entradas hay 1.024 combinaciones. Bastan 56 consultas para grado dos y 176 para grado tres por contexto. Es una garantía sobre evaluaciones de la función. Calcular sus extremos todavía puede costar tiempo exponencial. Se reconstruyeron tablas locales para contrastar el resultado y también se implementó una búsqueda que evita muchas hojas usando cotas sobre los términos sin resolver.

### Con interacciones de orden desconocido

Sea P la interpolación sobre la bola |S|≤d. Si hay términos de mayor orden con suma de magnitudes como máximo B en la base de ceros y unos anclada en cero, una salida individual puede diferir en B. Se puede precisar el efecto sobre el semirrango. Para dos puntos S y T, cada monomio omitido toma valores cero o uno. Su diferencia vale a lo sumo uno en magnitud. Por tanto

    |R_H(F) − R_H(P)| ≤ B / 2.

Esta mejora de un factor dos frente a acotar por separado ambos extremos requiere la base indicada y el presupuesto conjunto. En la base de signos ±1 no se puede usar directamente. Más precisamente, si U es la familia permitida de monomios omitidos y m(S) su vector de valores,

    máximo sobre colas admisibles de 2 R_H(F)
    = máximo sobre S,T de [P(S)−P(T)+B · maxᵤ |mᵤ(S)−mᵤ(T)|].

Se intercambian dos máximos. Para cada pareja basta asignar todo el presupuesto a un monomio que la distinga, con signo apropiado. Si ninguno la distingue, la contribución es cero. La identidad es exacta para la clase indicada. Describe el peor semirrango cuando el decodificador se puede adaptar a la función verdadera.

Si se debe estimar sin conocer tampoco la cola, se requiere un centro común entre funciones. Definiendo b(S)=B si algún monomio permitido vale uno en S y cero si ninguno lo hace, la solución exacta sobre la fibra es

    [max_S (P(S)+b(S)) − min_T (P(T)−b(T))] / 2.

Cada extremo es alcanzable aunque requiera una función distinta. El centro es el punto medio de ambos extremos. En general no se puede obtener B de las consultas de orden bajo. El término B multiplicado por el producto de d+1 entradas se anula en todas ellas para cualquier B. En el ensayo que ocultó los términos cúbicos, las sumas absolutas fueron muy conservadoras. A una hora el presupuesto anclado fue 13.587,584 W frente a una desviación puntual máxima observada de 1.997,552 W en los contextos muestreados. Estas magnitudes se calcularon después de revelar la función completa.

### Con contextos históricos sin inspeccionar

Fijar primero el modelo y las reglas de puntuación. Tomar n filas uniformes sin reemplazo de una población de N filas ya definida. Se permiten puntuaciones dependientes entre instantes. No se presupone que los instantes sean independientes, porque la fuente del azar es el sorteo de índices. Sea M=N−n. Para acotar por arriba el percentil 99 del resto, marcar los K=⌊0,01M⌋+1 mayores valores de la población, con desempate fijo. El número X de marcas sorteadas tiene distribución hipergeométrica (N,K,n).

Elegir j con Pr(X≤j)≤α. El límite superior es el valor de rango j+1 de la muestra en orden descendente. Si más de un 1 % de las filas restantes lo superara, las K marcas estarían estrictamente por encima del límite y a lo sumo j habrían entrado en la muestra. Así se prueba la cobertura. Para la cota inferior se marcan los ⌈0,99M⌉ menores y se procede en orden ascendente. Los empates conservan la validez.

Para m reglas se usa α=0,05/(2m) en cada extremo. La desigualdad de la unión permite elegir la regla tras ver los resultados. El 95 % es una garantía de cobertura simultánea ante sorteos repetidos para cada familia por separado. El 99 % es la proporción objetivo del archivo restante. Ninguna de las dos cifras es una garantía para mañana.

## 3. Protocolo con datos reales

Fuente de [Hébrail y Bérard, UCI](https://doi.org/10.24432/C58K54), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). De la serie original se extrajo potencia activa en W, con −1 para ausencias. Hubo 2.075.259 filas de una sola vivienda. Las ventanas se solapan. No son dos millones de experimentos independientes.

- Primer 20 % del calendario. Ajustamos sobre 40.953 ventanas sorteadas entre las válidas. Las entradas son 22 indicadores de si la potencia superó 1 kW entre 1 y 22 minutos antes. La potencia actual se conoce siempre. Se ajustó el cambio a 1, 15 y 60 minutos mediante regresión ridge con penalización 1.000, redondeando los coeficientes a 0,001 W.
- Tramo central del 60 %. Se conservaron 1.234.242 ventanas completas. Se sortearon 12.342 para la auditoría y se dejaron 1.221.900 para su comprobación. Se usó el fichero completo para preparar los índices válidos, entrenar en el primer tramo y comprobar resultados posteriormente. El 1 % se refiere solo a la selección de contextos de la auditoría.
- Último 20 %. Se comprobaron 399.653 ventanas posteriores válidas. El mismo archivo ya se había usado en investigaciones anteriores. Es una prueba cronológica exploratoria, sin réplica externa.

Las seis vías fueron un árbol binario, un ciclo, una red con las 231 parejas, la red anterior con 130 términos de tres entradas, la auditoría de información oculta y los tres horizontes temporales. Las estructuras fueron impuestas al ajustar los modelos. No se descubrió la topología física de una vivienda. Los tres horizontes incluyen el de una hora. No se estudió propagación recursiva ilimitada.

## 4. Resultados

### Familia A · 132 intervalos simultáneos

Se probaron cuatro modelos por tres horizontes, con diez cantidades de datos ocultos empezando por los más antiguos y, por separado, con el error de pronóstico real. El intervalo usa la observación 85 en orden descendente y la 12.040 en orden ascendente, numeradas desde uno. Los 132 intervalos incluyeron el percentil 99 del resto tras revelar las filas. El mayor porcentaje por encima de una cota fue 0,876 %. En la serie posterior, 11 de 132 límites superiores se superaron en más del 1 % de casos. El peor llegó al 1,188 %.

A una hora, si se ocultan las diez lecturas más antiguas, los semirrangos en vatios fueron los siguientes.

| Estructura | Intervalo para el percentil 99 | Percentil comprobado | Máximo comprobado |
|---|---:|---:|---:|
| Árbol | 212,110–216,416 | 216,416 | 229,480 |
| Ciclo | 373,582–373,582 | 373,582 | 373,582 |
| Densa | 766,726–796,093 | 788,771 | 1.028,673 |
| Densa con triples | 1.075,324–1.202,485 | 1.129,892 | 1.499,697 |

Cada modelo se ajustó por separado. Las diferencias no demuestran que añadir conexiones por sí solo cause más incertidumbre. Para la última fila, el percentil 99 del error real de pronóstico del modelo completo fue 3.708,861 W y su máximo 9.457,139 W. Son cantidades distintas del error por ocultar entradas.

### Familia B · Mínimo entre 1.024 selecciones

Se fijaron los 12 minutos más recientes como visibles y se permitió ocultar cualquier subconjunto de las diez posiciones restantes. Para el modelo con triples a una hora se calcularon límites simultáneos sobre las 1.024 selecciones. Los rangos muestrales fueron 80 descendente y 12.031 ascendente. Los límites son válidos para elegir el margen tras la auditoría de esta familia. La elección de estudiar este modelo es exploratoria. No reclamamos cobertura conjunta del 95 % sobre todos los análisis de las dos familias.

Con margen ilustrativo de 300 W, ocultar los minutos 19 y 21 obtuvo una cota superior de 282,263 W. La menor cota inferior de las 120 ternas fue 309,198 W. Toda selección que oculte aún más contiene una terna. Por monotonía, ocho lecturas de las diez candidatas son el mínimo para este criterio. En total quedan 20 lecturas históricas binarias y la medida actual. No se probaron todas las selecciones entre las 22 posiciones.

Un cálculo separado con los coeficientes completos y una transformada de Hadamard comprobó la pareja y todas las ternas. El percentil 99 de la pareja fue 282,087 W y su máximo 584,259 W. El 0,247 % superó 300 W. La mejor terna por tasa de excesos alcanzó el 3,100 %. En el periodo posterior las cifras fueron 0,278 % y 3,667 % respectivamente. La garantía describe el peor error frente al modelo completo en cada contexto. No implica que el consumo real se prediga con esa precisión.

### Coste de la comprobación

Las 12.342 filas de auditoría tenían 221 configuraciones distintas de los doce bits más recientes. Se utilizaron 12.376 consultas locales en los modelos de orden dos y 38.896 en el de triples por horizonte. La comprobación de referencia sí reconstruyó tablas completas. La búsqueda alternativa por ramificación usa los pesos conocidos. En la variante triple a una hora evaluó 4.129 hojas de 226.304, más el trabajo de cotas en los nodos internos y la preparación de coeficientes. El ensayo no mide aceleración total. La familia B sí examinó todas las máscaras candidatas.

En los doce pronósticos la referencia de persistencia superó a los modelos ajustados en error medio absoluto del tramo posterior. A una hora, fueron 586,27 W para persistencia y 621,89 W para el modelo con triples. Estos experimentos no validan un producto de predicción comercial.

## 5. Originalidad

La inversión en subconjuntos, la recuperación óptima, la identificación parcial y los intervalos de cuantiles de población finita son técnicas conocidas. La aportación que merece evaluar es el procedimiento que combina una auditoría simultánea con certificados de suficiencia e imposibilidad por monotonía, distinguiendo la ignorancia de valores de entrada de la ignorancia de la función. La cota anclada para términos omitidos es una consecuencia directa de la dualidad de normas. La búsqueda dirigida no demuestra prioridad y no hay base para anunciar una ley nueva.

Referencias de contraste

- [Outer and Inner Confidence Intervals for Finite Population Quantile Intervals](https://doi.org/10.1080/01621459.1987.10478420).
- [Design-based conformal prediction](https://arxiv.org/abs/2303.01422).
- [Partial identification with missing data](https://www.sciencedirect.com/science/article/pii/S0888613X04001124).
- [Optimal recovery with noisy data](https://foucart.github.io/publi/OR_L1Noise_v3.pdf).
- [What to Expect of Classifiers? Reasoning about Logistic Regression with Missing Features](https://ijcai.org/proceedings/2019/377).

Para un artículo aplicado faltan una segunda red de mediciones, una tolerancia fijada por el usuario industrial antes del ensayo y comparación con otros procedimientos de selección. No se ha presentado el trabajo.

## 6. Reproducción

Python 3.12, NumPy 2.3.5 y SciPy 1.17.0. Ejecutar desde la carpeta descomprimida, en este orden.

    python3 estudio.py
    python3 contrastar.py
    python3 seleccion.py
    python3 confirmar.py

Los ficheros CSV incluyen los resultados, pesos.json guarda los modelos y muestra.npz los índices. En resultados.csv el valor hidden=0 identifica el error real de pronóstico. En subconjuntos.csv el bit menos significativo de la máscara corresponde al minuto 13, y un bit a uno significa entrada oculta. Las dos últimas columnas están expresadas en W. Los registros TXT documentan las ejecuciones y no se sobrescriben automáticamente. La semilla de muestreo fue 20261221.
