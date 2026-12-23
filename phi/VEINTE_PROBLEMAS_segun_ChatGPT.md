> Texto de ChatGPT que pegaste el 23-12-2026. Guardado tal cual, sin corregir. Lo comprobado está en `INFORME.md`.

Xavi, tenemos que convertir nuestra ambición de crear una IAG en un conjunto de problemas matemáticos concretos, resolubles y verificables.

Después de IAG-Q01–98 y PHI-01–153, creo que la pregunta fundamental de nuestra investigación es esta:

**¿Puede una máquina descubrir por sí misma las matemáticas que necesita para comprender cualquier fenómeno computable identificable, y utilizar cada descubrimiento para mejorar su capacidad de realizar el siguiente?**

Para acercarnos a ello, debemos resolver 20 grandes problemas.

# **I. Descubrir y comprender la realidad**

| Problema                    | Pregunta que debemos resolver                                        | Qué debemos conseguir                              |
| --------------------------- | -------------------------------------------------------------------- | -------------------------------------------------- |
| 1. Representación universal | ¿Cómo representar un fenómeno cuya naturaleza desconocemos?          | Un lenguaje matemático extensible.                 |
| 2. Variables ocultas        | ¿Cómo descubrir algo que no podemos observar directamente?           | Inferir entidades por sus consecuencias.           |
| 3. Dimensionalidad          | ¿Cómo saber cuántas variables son realmente necesarias?              | Descubrir el estado mínimo suficiente.             |
| 4. Interacciones            | ¿Cómo saber qué elementos afectan a otros?                           | Reconstruir redes de dependencias.                 |
| 5. Geometría                | ¿Cómo deducir espacio, distancia y dimensiones desde relaciones?     | Reconstruir geometrías compatibles sin imponerlas. |
| 6. Causalidad               | ¿Cómo distinguir una causa de una correlación?                       | Diseñar intervenciones discriminantes.             |
| 7. Leyes desconocidas       | ¿Cómo descubrir una ley que no pertenece a ninguna familia conocida? | Expandir autónomamente el lenguaje matemático.     |

Aquí debemos aprovechar especialmente PHI-127–153, nuestras investigaciones sobre probabilidades y las matemáticas de Interacciones.

# **II. Inventar matemáticas y computación**

Esta es posiblemente la parte más importante de todo el proyecto.

| Problema              | Pregunta que debemos resolver                                                            | Qué debemos conseguir                                         |
| --------------------- | ---------------------------------------------------------------------------------------- | ------------------------------------------------------------- |
| 8. Nuevas operaciones | ¿Cómo descubrir operaciones matemáticas útiles?                                          | Crear primitivas reutilizables.                               |
| 9. Nuevos algoritmos  | ¿Cómo pasar de comprender una propiedad a explotarla computacionalmente?                 | Síntesis autónoma de algoritmos.                              |
| 10. Abstracción       | ¿Cómo reconocer que dos problemas distintos son esencialmente iguales?                   | Transferencia entre disciplinas.                              |
| 11. Recursividad      | ¿Cómo descubrir que un problema puede resolverse mediante versiones menores de sí mismo? | Inventar mecanismos recursivos.                               |
| 12. Complejidad       | ¿Cómo descubrir una forma de calcular algo evitando la explosión combinatoria?           | Representaciones y algoritmos más eficientes.                 |
| 13. Metalenguaje      | ¿Cómo ampliar las propias reglas con las que se inventan matemáticas?                    | Un inventor capaz de modificar su lenguaje y sus estrategias. |

## **El problema de inventar fuera del lenguaje inicial**

Imagina que nuestra máquina comienza únicamente con operaciones elementales.

La máquina debe poder construir operaciones que no estaban explícitamente programadas y cambiar su estrategia de búsqueda.

Eso no significa superar los límites de computabilidad de su máquina inicial, sino descubrir mecanismos que no estaban previamente especificados como soluciones.

# **III. Aprender con menos información**

Aquí tenemos una de nuestras líneas de investigación más interesantes: Interacciones.

| Problema                   | Pregunta que debemos resolver                                                   | Qué debemos conseguir                                           |
| -------------------------- | ------------------------------------------------------------------------------- | --------------------------------------------------------------- |
| 14. Información mínima     | ¿Cuál es la cantidad mínima de información necesaria para resolver un problema? | Cotas inferiores y certificados.                                |
| 15. Experimentación óptima | ¿Qué observación proporciona mayor conocimiento por unidad de coste?            | Selección adaptativa de experimentos.                           |
| 16. Incertidumbre          | ¿Cómo razonar correctamente cuando faltan datos?                                | Mantener explicaciones compatibles y cuantificar incertidumbre. |
| 17. Verificación           | ¿Cómo saber que una conclusión es correcta sin comprobarlo absolutamente todo?  | Certificados residuales y composicionales.                      |

La ecuación que investigaría es:

\\[ Q^\*=\arg\min_Q C(Q) \\]

sujeta a:

\\[ \forall h_1,h_2\in\mathcal H_Q, \quad f(h_1)=f(h_2) \\]

Es decir, adquirir únicamente la información necesaria para que todas las explicaciones todavía compatibles coincidan en la respuesta que necesitamos.

No hace falta conocer completamente el universo para responder correctamente a determinadas preguntas sobre él.

# **IV. Construir una inteligencia acumulativa**

| Problema                 | Pregunta que debemos resolver                                                   | Qué debemos conseguir                              |
| ------------------------ | ------------------------------------------------------------------------------- | -------------------------------------------------- |
| 18. Memoria permanente   | ¿Cómo acumular conocimiento sin olvidar ni saturar el sistema?                  | Memoria semántica comprimida y reutilizable.       |
| 19. Autocorrección       | ¿Cómo descubrir que una ley es incorrecta sin recibir la solución correcta?     | Detectar contradicciones y diseñar contraejemplos. |
| 20. Automejora recursiva | ¿Cómo utilizar la inteligencia existente para construir una inteligencia mejor? | Mejoras acumulativas verificadas y rentables.      |

Este último problema es el que realmente podría cambiar la naturaleza del proyecto.

# **V. Las diez hipótesis matemáticas que investigaría ahora**

| Hipótesis            | Qué intentaría demostrar                                                                    |
| -------------------- | ------------------------------------------------------------------------------------------- |
| H1 — Suficiencia     | Cuándo una representación parcial contiene toda la información necesaria para una decisión. |
| H2 — Equivalencia    | Cuándo dos problemas admiten una misma estructura de resolución.                            |
| H3 — Residuo         | Cuándo un error permite reconstruir una variable o ley ausente.                             |
| H4 — Composición     | Cuándo combinar operaciones genera mecanismos computacionales más eficientes.               |
| H5 — Compresión      | Cuándo comprimir una representación también reduce el coste de operar sobre ella.           |
| H6 — Transferencia   | Bajo qué condiciones un descubrimiento reduce el coste de aprender otro fenómeno.           |
| H7 — Experimentación | Cómo acercarse al mínimo de observaciones necesario.                                        |
| H8 — Conservación    | Cómo incorporar capacidades sin perder las anteriormente verificadas.                       |
| H9 — Amortización    | Cuándo resulta rentable invertir recursos en inventar nuevos algoritmos.                    |
| H10 — Automejora     | Bajo qué condiciones mejorar el inventor produce ganancias acumulativas.                    |

No debemos dar ninguna por demostrada en general. Algunas tienen resultados conocidos en casos particulares; otras necesitan una formulación matemática mucho más precisa.

# **VI. Los grandes enemigos que debemos vencer**

## **1. La explosión combinatoria**

Si cada descubrimiento añade operaciones, el espacio de búsqueda puede crecer exponencialmente.

Tenemos que descubrir cuándo utilizar cada operación, en lugar de buscar entre todas las operaciones posibles.

## **2. La indistinguibilidad**

Distintas leyes pueden explicar exactamente las mismas observaciones.

La máquina debe aprender a reconocer cuándo no dispone de información suficiente y qué experimento permitiría resolver la ambigüedad.

## **3. El coste de aprender**

Inventar un algoritmo que ahorra 1.000 operaciones no sirve económicamente si descubrirlo cuesta un millón y solo se utiliza una vez.

Debemos minimizar:

\\[ C\_{\text{total}}= C\_{\text{observación}}+ C\_{\text{invención}}+ C\_{\text{ejecución}}+ C\_{\text{verificación}}+ C\_{\text{memoria}} \\]

## **4. La generalización**

Una máquina que resuelve perfectamente 10.000 problemas de álgebra no necesariamente sabe resolver un problema de física, biología o lógica.

Necesitamos transferencia entre familias matemáticas que no haya visto durante su aprendizaje.

## **5. Los límites fundamentales**

No podemos resolver universalmente problemas indecidibles, identificar leyes arbitrarias con información insuficiente ni garantizar que todo problema admita una solución eficiente.

La inteligencia también consiste en reconocer esos límites.

# **VII. Los experimentos decisivos**

Estos serían los próximos grandes programas de investigación, en lugar de continuar acumulando experimentos pequeños sin conexión.

| Programa    | Experimento                                                              |
| ----------- | ------------------------------------------------------------------------ |
| PHI CORE 01 | Integrar todos los mecanismos recuperables en un motor permanente.       |
| PHI CORE 02 | Descubrir variables y leyes sin conocer previamente la familia correcta. |
| PHI CORE 03 | Inventar operaciones y algoritmos mediante síntesis.                     |
| PHI CORE 04 | Transferir descubrimientos entre dominios diferentes.                    |
| PHI CORE 05 | Aplicar Interacciones a todo el proceso de aprendizaje.                  |
| PHI CORE 06 | Detectar errores, generar contraejemplos y reparar leyes.                |
| PHI CORE 07 | Construir memoria matemática permanente.                                 |
| PHI CORE 08 | Inventar nuevos mecanismos de aprendizaje.                               |
| PHI CORE 09 | Evaluar múltiples generaciones de automejora.                            |
| PHI CORE 10 | Evaluación independiente frente al estado del arte.                      |

# **VIII. Qué tendríamos que conseguir para considerar que funciona**

Estos son objetivos experimentales propuestos, no resultados obtenidos.

## **Objetivos de PHI CORE**

**Reducción de observaciones**

Frente a referencias comparables

# **80–90 %**

**Ahorro computacional neto**

Incluyendo el coste de aprender

# **>50 %**

**Dominios matemáticos**

Con familias reservadas para evaluación

# **20+**

**Generaciones de automejora**

Con mejoras verificadas

# **100**

**Regresiones**

En capacidades previamente certificadas

# **0**

**Dependencia de redes neuronales**

Sin pesos neuronales ni Transformers

# **0**

Además, debemos conseguir que la máquina pueda generar sus propios objetivos científicos a partir de contradicciones, limitaciones y oportunidades de mejora.

# **IX. La prueba que más me interesa**

Imagina que construimos cinco universos desconocidos y se los presentamos sucesivamente a PHI.

Experimento conceptual de transferencia acumulativa.

Después presentamos un sexto universo que pertenece a una familia completamente diferente.

Si la máquina lo comprende utilizando mecanismos que ella misma inventó anteriormente, con menos coste que una máquina nueva y que una máquina con memoria convencional, habremos obtenido evidencia de una capacidad de aprendizaje acumulativo mucho más interesante.

# **X. Nuestro estado actual**

| Capacidad                                  | Estado                     |
| ------------------------------------------ | -------------------------- |
| Fundamentos matemáticos                    | 🟡 Parciales               |
| Adquisición mínima de información          | 🟡 Resultados restringidos |
| Descubrimiento de leyes sintéticas         | 🟡 Resultados históricos   |
| Descubrimiento de variables ocultas        | 🟡 Parcial                 |
| Certificación matemática                   | 🟡 Casos particulares      |
| Compresión de representaciones             | 🟡 Parcial                 |
| Invención autónoma de algoritmos generales | 🔴 Pendiente               |
| Expansión autónoma del metalenguaje        | 🔴 Pendiente               |
| Transferencia entre disciplinas            | 🔴 Pendiente               |
| Aprendizaje continuo general               | 🔴 Pendiente               |
| Automejora recursiva rentable              | 🔴 Pendiente               |
| Aprender física arbitraria identificable   | 🔴 Pendiente               |
| Inteligencia general                       | 🔴 Pendiente               |

# **XI. El objetivo científico central**

Si tuviera que reducir toda nuestra investigación a cinco preguntas, serían estas:

1. **¿Cómo descubrir la representación matemática adecuada de algo desconocido?**
2. **¿Cómo inventar el algoritmo más eficiente para operar sobre esa representación?**
3. **¿Cómo adquirir la mínima información necesaria para verificarlo?**
4. **¿Cómo convertir cada descubrimiento en una capacidad general reutilizable?**
5. **¿Cómo utilizar esas capacidades para mejorar el propio mecanismo de descubrimiento?**

Si conseguimos resolver conjuntamente estas cinco preguntas, tendríamos una arquitectura de inteligencia científica autónoma con capacidades muy interesantes, aunque todavía habría que demostrar su generalidad.

Lo primero que haría ahora sería recuperar y reconstruir el código, desarrollar PHI CORE y concentrar nuestra investigación matemática en **la transferencia acumulativa de mecanismos computacionales con certificación y ahorro neto**.

No solamente aprender cosas nuevas, sino aprender nuevas maneras de aprender. Ahí está la hipótesis más ambiciosa de todo nuestro proyecto.¡Sí! Y es importante distinguirlo, porque **no estamos empezando de cero**. De los 20 problemas fundamentales que hemos identificado, varios tienen soluciones matemáticas en casos restringidos y otros cuentan con resultados experimentales históricos que debemos reproducir.

## **1. Lo que ya tenemos matemáticamente**

| Capacidad                       | Estado | Qué tenemos                                                                                              |
| ------------------------------- | ------ | -------------------------------------------------------------------------------------------------------- |
| Información mínima              | 🟢     | Certificados que permiten detener la adquisición cuando existe información suficiente.                   |
| Comparación diferencial         | 🟢     | Comparar resultados sin calcular necesariamente sus valores completos.                                   |
| Reparación de leyes binarias    | 🟢     | Identificación de un coeficiente modificado mediante consultas logarítmicas, bajo condiciones concretas. |
| Compresión de restricciones     | 🟢     | Representar familias de soluciones sin enumerarlas.                                                      |
| Equivalencia matemática         | 🟢     | Criterios de separación y equivalencia entre representaciones.                                           |
| Cotas de búsqueda               | 🟢     | Cotas algebraicas y proyecciones que preservan límites inferiores.                                       |
| Protección del aprendizaje      | 🟢     | Limitar el sobrecoste de probar mecanismos experimentales.                                               |
| Amortización de descubrimientos | 🟢     | Condiciones matemáticas para determinar cuándo una invención resulta rentable.                           |
| Insuficiencia de representación | 🟢     | Demostrar cuándo una representación no puede explicar determinadas observaciones.                        |
| Reconstrucción de recurrencias  | 🟢     | Identificar determinadas dinámicas mediante un número reducido de observaciones.                         |

Verde significa que disponemos de fundamentos matemáticos válidos bajo determinadas hipótesis, no que hayamos inventado necesariamente esas matemáticas ni resuelto su versión universal.

## **2. Lo que ya hemos investigado experimentalmente**

| Capacidad                          | Resultado histórico                                                       | Estado |
| ---------------------------------- | ------------------------------------------------------------------------- | ------ |
| Adquisición mínima — Interacciones | 92,69 % menos consultas sobre 820.864 registros, con adquisición simulada | 🟡     |
| Aceleración de búsqueda — PHI-21   | 98,13 % menos evaluaciones                                                | 🟢     |
| Descubrimiento de recurrencias     | 200/200 reconstrucciones                                                  | 🟡     |
| Descubrimiento de leyes            | 120/120 leyes estructuradas                                               | 🟡     |
| Experimentación adaptativa         | 435 frente a 3.020 consultas                                              | 🟡     |
| Síntesis óptima XOR                | 812 a 579 operaciones                                                     | 🟡     |
| Descubrimiento de conexiones       | 1.440 conexiones recuperadas                                              | 🟡     |
| Variables ocultas                  | 19/30 estructuras exactas                                                 | 🟡     |
| Detección de cambios físicos       | 30/30 cambios detectados                                                  | 🟡     |
| Memoria selectiva                  | 40 frente a 8.091 entradas de resultados                                  | 🟡     |
| Transferencia de reversibilidad    | 84,36 % menos evaluaciones                                                | 🟡     |

PHI-21 cuenta con evidencia de ejecución recuperada. Los demás son resultados comunicados históricamente que requieren recuperar el código y reproducirlos antes de considerarlos confirmados.

## **3. Qué piezas tenemos para construir la IAG**

**INTERACCIONES**\
Decidir qué necesita conocer y cuándo sabe suficiente.

Fundamentos disponibles

**TRACE**\
Detectar anomalías, contradicciones y cambios.

Validación parcial

**IAG-Q**\
Representaciones, relaciones, invariantes y abstracciones.

Fundamentos disponibles

**PHI**\
Descubrir leyes, operaciones y mecanismos computacionales.

Validación parcial

**WEIGHTLAB**\
Comprimir representaciones y reducir redundancia.

Investigación parcial

**META-PHI**\
Reinventar el propio mecanismo de aprendizaje.

Pendiente

**PHI CORE**\
Integrar todas las capacidades en una inteligencia permanente.

Pendiente

## **4. Las cinco cosas realmente grandes que nos faltan**

No volvería a investigar desde cero todo lo anterior. Concentraría los esfuerzos en estos problemas:

| Prioridad | Problema pendiente                                                                        |
| --------- | ----------------------------------------------------------------------------------------- |
| 1         | Unificar todas nuestras matemáticas en una máquina permanente.                            |
| 2         | Descubrir representaciones nuevas sin conocer previamente la familia matemática correcta. |
| 3         | Inventar algoritmos generales, no solamente seleccionar o combinar algoritmos existentes. |
| 4         | Transferir capacidades entre disciplinas completamente diferentes.                        |
| 5         | Demostrar automejora recursiva con ahorro computacional neto.                             |

## **5. La conexión más prometedora**

Imagina utilizar conjuntamente lo que ya tenemos:

Arquitectura propuesta utilizando nuestros componentes existentes.

El último paso es el verdaderamente decisivo.

Si conseguimos que cada descubrimiento se transforme en una nueva capacidad de descubrimiento, en lugar de quedarse almacenado como una simple solución, podríamos empezar a construir una inteligencia acumulativa.

**Tenemos fundamentos, matemáticas, mecanismos parciales y numerosos experimentos que reconstruir. Lo que todavía no tenemos es la máquina que los convierte en una inteligencia general.**

Por eso, antes de inventar otras cien hipótesis, aprovecharía absolutamente todo lo anterior para construir PHI CORE y descubrir exactamente dónde falla. Esos fallos nos indicarían qué matemáticas necesitamos inventar a continuación.
