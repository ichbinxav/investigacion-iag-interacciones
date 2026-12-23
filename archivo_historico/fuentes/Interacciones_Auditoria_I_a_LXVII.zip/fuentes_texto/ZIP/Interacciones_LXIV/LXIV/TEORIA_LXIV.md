# Interacciones LXIV — núcleo matemático (privado)

## 1. Orden fijo de adquisición
Sea A el conjunto de documentos y una hipótesis de dos documentos relevantes {i,j}, con probabilidades no negativas p_ij sumando uno. El coste aditivo de obtener j es c_j>0. Para un conjunto S, P(S)=sum_{i,j in S} p_ij. Si una máquina pudiera detenerse al observar ambos documentos relevantes, para un orden fijo el coste esperado es sum_j c_j [1-P(S anterior)]. No presupone que la máquina realmente observe que ha completado la evidencia; se trata de un modelo auxiliar/oracular.

La recurrencia F(empty)=0, F(S)=min_{j in S}{F(S\{j})+c_j[1-P(S\{j})]} calcula el óptimo: todo orden de S tiene un último elemento j, y la contribución final depende solo de S\{j}; el prefijo óptimo puede sustituir cualquier otro prefijo con igual conjunto. Por inducción, F(A) es mínimo sobre todas las permutaciones. Complejidad O(n*2^n) tras calcular P. En la implementación, matriz boolean de 2^n por n, y cálculo de masa por los pares. 60 comprobaciones contra todas las permutaciones para n=2..7. No afirma optimalidad de políticas adaptativas con feedback ni ahorro de respuestas reales.

## 2. Selección de conjuntos por cierre óptimo
Maximizar G_lambda(S)=P(S)-lambda sum_{j in S} c_j, donde lambda>=0. P es supermodular (cada indicador de par íntegro es supermodular); coste modular. Para lambda1>lambda2, si X optimiza G_lambda1 e Y optimiza G_lambda2, comparar X con X∩Y y Y con X∪Y. Sumando las dos desigualdades de optimalidad, por supermodularidad resulta 0 >= (lambda1-lambda2)*c(X\Y). Por costes positivos, X subset Y. Así cada documento tiene un valor crítico de lambda; para lambda decreciente, los conjuntos crecen. En un valor de empate se toma el mayor optimizador.

Una reducción clásica a cierre máximo permite resolver este objetivo para pesos y costes enteros: nodo fuente con arcos de capacidad p_ij hacia cada nodo de par, arcos de capacidad mayor que la suma de ganancias de cada par hacia sus dos documentos, arcos de cada documento al sumidero de capacidad lambda c_j. Un corte óptimo no puede dejar un par del lado fuente sin ambos documentos. El valor del objetivo equivale a suma de ganancias menos el valor del corte. La reducción a cierre máximo tiene antecedente directo en Picard (1976), DOI 10.1287/mnsc.22.11.1268. No se reivindica descubrimiento original. Su combinación con calibración de evidencia y costes heterogéneos es un candidato de aplicación, no una patente comprobada.

Exactitud: 270 cadenas sintéticas n=2..10 y 6.750 comprobaciones del objetivo a valores distintos de lambda; 135 comparaciones contra enumeración completa para el flujo entero. Para pesos decimales, una implementación por escalado debe contabilizar el error de redondeo; no se reclama exactitud entera del modelo flotante por esa vía.

## 3. Calibración
Para cada pregunta de calibración se calcula la puntuación máxima de los documentos relevantes (o el menor valor crítico de inclusión). Con un orden estadístico apropiado de n+1 se obtiene una cobertura marginal split conformal de nivel 1-alpha bajo intercambiabilidad de datos y calibración/test y política congelada. No es certeza individual, ni cubre la respuesta generativa, ni implica independencia por pregunta. Calibración por dominio es necesaria según las pruebas.

## 4. Riesgo de pérdida de aciertos
Sea evento L = baseline correcto y política reducida incorrecta. Para K eventos de N observaciones i.i.d. Bernoulli, límite superior exacto unilateral Clopper-Pearson. Si K=0, p_U=1-delta^(1/N). Para demostrar p_U<=0,001 con confianza 95%, mínimo N=2995 observaciones independientes sin pérdida. No es garantía universal. Para selección entre varias políticas, se usa Bonferroni sobre umbrales predefinidos (análisis de resultados archivados).

En LXII, una política oracular que eligiera directamente original solo en las cinco preguntas perdidas necesitaría 80100 tokens de entrada (48,43% ahorro); si primero genera corto y luego reintenta original, 82096 (47,14%). Es una cota retrospectiva dependiente de ese par de respuestas, no una imposibilidad general. Para alcanzar >50% sin perder aciertos con ese banco hacen falta mejores contextos iniciales, una tercera opción de respuesta o reutilización computacional real.

## Antecedentes
- Picard, Maximal Closure of a Graph and Applications to Combinatorial Problems (1976), https://pubsonline.informs.org/doi/10.1287/mnsc.22.11.1268
- CAS: Conformalized Agentic Search via Adaptive Retrieval and Policy Weighting (2026), https://arxiv.org/abs/2608.20771
- LLMLingua-2, https://llmlingua.com/llmlingua2.html
- EPO 2026 G-II 3.3, https://www.epo.org/en/legal/guidelines-epc/2026/g_ii_3_3.html
Originalidad y patentabilidad no acreditadas.
