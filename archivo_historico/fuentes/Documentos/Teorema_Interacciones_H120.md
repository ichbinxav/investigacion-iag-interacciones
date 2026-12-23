# Interacciones H120 · Recuperación adaptativa ante dos rondas defectuosas

Nota de investigación, 23 de diciembre de 2026. Resultado propuesto con prueba y comprobaciones computacionales. Su novedad bibliográfica queda abierta.

## Modelo exacto

Hay m ≥ 1 incógnitas binarias independientes, fijas durante el episodio. Cualquier combinación de valores es posible. Una pregunta elige un conjunto permitido de incógnitas y devuelve sus valores simultáneamente. En hasta f rondas, el vector entero puede sustituirse por uno arbitrario. La familia de preguntas es fija, permite repetir y cubre todas las incógnitas. El coste es una unidad por ronda. El algoritmo es determinista y ha de acertar en el peor caso.

En el modelo de sensores H110, cada arista es una incógnita que designa cuál de dos entradas sigue un canal. Activar un subconjunto de entradas informa sobre todas las aristas que cruzan el corte. Se normaliza el sentido del bit con el orden de los extremos. Los bits correspondientes a aristas no cortadas tienen valor conocido y pueden ignorarse. La cota inferior sigue siendo válida porque el adversario puede conservarlos intactos.

Sea Cᵣ el mínimo número de preguntas prefijadas, con repeticiones, que cubren cada incógnita al menos r veces. Denótese por Q_f el mínimo de rondas adaptativas en el peor caso.

## Proposición

Para toda familia de preguntas de este modelo,

- Q₀ = C₁.
- Q₁ = C₂ + 1.
- **Q₂ = C₃ + 2.**
- Para f arbitrario, C_{f+1} + f ≤ Q_f ≤ C_{2f+1}.

El último extremo es el óptimo no adaptativo. No se afirma igualdad con el inferior para f ≥ 3.

### Demostración de las cotas generales

Siga una ejecución limpia. Cada incógnita debe consultarse al menos f+1 veces, pues de lo contrario cambiar solo esa incógnita y mentir en todas sus apariciones produciría el mismo historial. Sea t el primer instante de la trayectoria limpia en que todas cumplen f+1 votos. Entonces t ≥ C_{f+1}. Hay una incógnita i que acaba de recibir su voto número f+1.

Para f ≥ 1, se mantienen intactas las primeras t−1 respuestas. Desde la ronda t, durante f rondas contando la t, se responde como si solo i estuviera invertida. La configuración original explica el historial con hasta f fallos al final. La configuración invertida lo explica con exactamente f fallos anteriores a t. Todas las decisiones adaptativas coinciden porque el historial es común. Tampoco se puede parar en un prefijo ambiguo. Se necesitan al menos t+f rondas en alguna ejecución. Para f=0 basta cubrir una vez.

Con preguntas fijas, 2f+1 votos por incógnita bastan por mayoría. Si una incógnita se consulta como máximo 2f veces, se reparten sus respuestas discrepantes entre dos configuraciones que solo difieren ahí, con a lo sumo f alteraciones en cada una. La lista fija no podría distinguirlas.

### Un fallo

Tras una doble cobertura, cada unanimidad es fiable. Si hay discrepancias, todas están contenidas en una misma pregunta anterior, la defectuosa. Cualquier pregunta de la lista que las cubra conjuntamente puede repetirse una vez con seguridad porque se ha agotado el fallo. Esto da C₂ + 1.

### Dos fallos

Ejecutar una triple cobertura mínima. Las unanimidades son fiables. Sea D el conjunto de incógnitas con votos contradictorios. Si está vacío, terminar.

**Caso A. Alguna pregunta inicial contiene D.** Repetirla una vez. Ahora cada incógnita de D tiene al menos cuatro votos. Una mayoría estricta de al menos tres es correcta. Solo puede quedar un empate 2 a 2. Si hay alguno, en esas respuestas ya ocurrieron necesariamente dos rondas con error. Repetir la misma pregunta una vez más resuelve todos los empates con certeza. Si no hay empates, terminar directamente.

**Caso B. Ninguna pregunta inicial contiene D.** Un solo fallo inicial sería imposible, pues la pregunta afectada contendría todas las discrepancias. Los dos fallos se han consumido y D está contenido en la unión de las dos preguntas afectadas. Por inspección de la lista inicial, elegir cualquier par de preguntas cuya unión cubra D y repetir ambas. Sus respuestas son fiables. No hace falta identificar qué preguntas originales estaban dañadas.

Ambos casos usan como máximo C₃ + 2. La cota inferior general alcanza ese número.

## Comprobaciones

| Grafo | Q₁ | C₃ | Q₂ | Plan fijo para dos fallos, C₅ |
|---|---:|---:|---:|---:|
| K₂ | 3 | 3 | 5 | 5 |
| K₃ | 4 | 5 | 7 | 8 |
| C₄ | 3 | 3 | 5 | 5 |
| C₅ | 4 | 4 | 6 | 7 |
| C₆ | 3 | 3 | 5 | 5 |
| C₇ | 4 | 4 | 6 | 6 |
| K₄ | 4 | 5 | 7 | 8 |

robust.py obtiene las coberturas mínimas por programación dinámica. Verifica 384.518 patrones de ubicación y alteración de hasta dos rondas, incluidas las de rescate, en siete grafos. Se usa el vector verdadero cero por simetría. Invertir todos los votos de cualquier incógnita conserva las discrepancias, empates y preguntas seleccionadas, e invierte el resultado de esa incógnita. La enumeración incluye patrones equivalentes que afectan posiciones no observadas o posteriores a la parada.

Una segunda búsqueda minimax, sin usar la fórmula para decidir, enumeró las 115 familias de subconjuntos no vacíos que cubren de una a tres incógnitas y ambos presupuestos de fallo. Las 230 comparaciones coincidieron. monitor.py prueba además respuestas ligadas a costes de imágenes reales con fallos simulados. Las comparaciones entre predictores pueden ser dependientes, de modo que se comprueba la suficiencia del método y no su optimalidad en ese ejercicio.

## Alcance y antecedentes

No se permiten cambios del vector verdadero, más rondas defectuosas de las previstas ni costes heterogéneos. La búsqueda exacta de las coberturas puede volverse cara. La fórmula cuenta rondas, no tiempo de cálculo. La prueba no establece prioridad ni patentabilidad.

La consulta bibliográfica preliminar incluyó cubiertas múltiples por cortes, sistemas separadores, test cover, búsquedas con mentiras, juegos de Rényi–Ulam y diagnóstico de sensores. Se identificaron antecedentes para los ingredientes. No se localizó en la revisión la misma igualdad adaptativa para la familia de subconjuntos con corrupción compartida de toda la ronda. Es posible que exista bajo otra formulación. Faltan revisión especializada, rastreo de citas y búsqueda exhaustiva de anterioridades.

- R. Šámal, [Cubical coloring — fractional covering by cuts and semidefinite programming](https://arxiv.org/abs/0911.2589).
- A. Pelc, [Searching games with errors—fifty years of coping with liars](https://www.sciencedirect.com/science/article/pii/S0304397501003036).
- [Two-batch liar games on a general bounded channel](https://www.sciencedirect.com/science/article/pii/S0097316509000508).
- [Improved Adaptive Group Testing Algorithms with Applications to Multiple Access Channels and Dead Sensor Diagnosis](https://arxiv.org/abs/0905.1906).
