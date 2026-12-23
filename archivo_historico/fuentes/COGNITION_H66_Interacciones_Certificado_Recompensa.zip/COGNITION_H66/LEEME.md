# COGNITION H66 — Interacciones, certificado y recompensa
Xavier Martínez Contero · 22/12/2026

## Alcance
Continuación del experimento de rutas reversibles H65 (COGNITION_ZERO_H65.zip) y conexión conceptual con Interacciones AI, en particular su auditoría LXVI (control marginal de regresiones bajo intercambiabilidad). No se usan transformers, LLM, pesos neuronales, GPU ni código de WeightLab. Ejecutado en Linux, no en el Mac de Xavier. No es una demostración de IAG, novedad científica ni patentabilidad.

## Certificado algebraico
Sea G un grupo, T una meta y K una biblioteca de transformaciones con rutas válidas. Examinamos u en K, calculamos x=T·u y buscamos x en K. Si existe, T=x·u^{-1}. Cada ruta de x y de u es una secuencia en generadores conocidos; la inversa de una ruta invierte el orden e invierte cada movimiento. Por asociatividad e inversibilidad, la concatenación de la ruta de x y la inversa de la de u alcanza T. Si no se encuentra pareja, se utiliza búsqueda inversa ordinaria. Esta demostración es exacta para permutaciones con generadores invertibles; no garantiza una ruta mínima ni se puede aplicar sin cambios a operaciones irreversibles o inferencias semánticas. Si h de las |K| elecciones de u producen intersección, m sorteos uniformes independientes con reemplazo tienen probabilidad 1-(1-h/|K|)^m de hallar pareja; no implica rentabilidad. El piloto aleatorio fue generalmente desfavorable. El método principal recorre claves ordenadas por construcción inicial y realiza una composición por candidato. La prueba cronometrada incluye siempre reproducir completamente la solución.

Controles: H65-style learned (aprender todas las ramas hasta tarea 39), equal (caché estática con el mismo número exacto de entradas, conoce antes la cuota final), equal_bytes (caché estática con límite del payload ASCII de claves y rutas aprendido). Las tres políticas usan BFS o scan:1024. La caché estática resuelve las 39 primeras tareas sin cambiarse, y todas congelan sus entradas en las últimas 11. El control de bytes mide la suma de caracteres de la representación, NO uso de heap/RAM real. No se iguala memoria transitoria ni se mide energía.

## Resultados principales
90 mundos (30 semillas por tamaño 7, 8, 9; mismos generadores entre variantes), 50 objetivos por mundo, 990 instancias de evaluación del tramo 40–50, 5940 resoluciones evaluadas por las seis configuraciones (y 21 repeticiones cronometradas por configuración/mundo, más calentamiento). Cada ruta fue reproducida y comprobada por el programa. Las semillas 180000+101*i son nuevas frente al piloto. El límite 1024 se seleccionó en piloto de seis semillas por tamaño; se conserva el piloto con resultados negativos. Después de una ejecución interrumpida por el límite de memoria se cambió la ejecución a lotes de 10 y se compartió la caché congelada en modo lectura para no copiarla; se reejecutó toda la validación. Los tiempos de cada tramo son medianas de 21 repeticiones y orden de métodos mezclado tras calentamiento. Resoluciones ultracortas: latencia de infraestructura podría dominar en despliegue. Cómputo proxy = composición de permutaciones + inversas calculadas + pasos de replay; no incluye equivalencia física de mapas, copias, inversión de palabras ni todas las operaciones elementales.

| Tamaño | H65-style learned BFS, ms | Learned scan ms | Ahorro de tiempo relativo | Ahorro de operaciones | Static scan, mismas entradas ms | Static scan, payload comparable ms |
|---|---:|---:|---:|---:|---:|---:|
|7|0.0766|0.0618|19.33%|6.74%|0.0494|0.0391|
|8|0.1547|0.1070|30.81%|10.76%|0.1018|0.0834|
|9|0.7315|0.4479|38.76%|14.36%|0.4790|0.3228|

Bootstrap pareado por mundo, 5000 remuestreos, intervalos percentiles de ahorro temporal vs learned BFS: [12.44,24.56], [24.61,35.98], [25.48,48.73]%. En la comparación con mejor control estático por payload el método aprendido pierde para todos los tamaños. Incluyendo las primeras 39 tareas y construcción, learned scan reduce el proxy total vs equal scan en 20.53%,24.89%,26.58%; vs equal_bytes scan, 34.70%,35.02%,45.68%. NO son ahorros de tiempo completos: el tiempo repetido se mide solo en tramo final; prep_ms se mide una vez y no avala la superioridad final. La solución aprendida suele requerir más movimientos de ejecución. No se demostró superioridad sobre la mejor caché.

## Cancelación exacta (piloto posterior, NO validación)
Se cancelan adyacentes g*g^-1 en límites de programas al concatenar/invertir. Es una transformación demostrable que conserva el endpoint. Seis nuevas semillas por n (220000+101*i) dieron una reducción modesta del payload aprendido: n7 de 13565 a 13034 bytes, n8 35958 a 35071, n9 170601 a 164601. La ruta sigue siendo más larga que la estática; no superó el control fuerte. No se ha validado con otras semillas. Esta versión se conserva en h66.js. La que produjo la validación anterior se conserva en h66_scan_validated.js.

## Recompensa: un control contextual sin pesos
528 instancias de entrenamiento (12 mundos por cada tamaño 7,8 y densidad de caché profundidad 1,4) y 528 instancias de prueba con semillas nuevas (310000+101*i y 370000+101*i respectivamente). Mismos problemas para tres algoritmos y verificación exacta. Para evaluar contrafactuales se ejecutan y archivan los costes de los tres métodos; el agente de entrenamiento únicamente ve el coste de la opción que eligió. Señal R=-coste, delta=R-Q(contexto,acción), Q se actualiza mediante media incremental. Explora cada acción inicialmente, después epsilon-greedy 15%. Contexto visible: tamaño y profundidad del índice fijo. Prueba congelada: elegir mayor valor Q; comparación con los tres métodos fijos, oráculo retrospectivo y selector con información completa de todos los costes de entrenamiento. Cómputo sin gradientes ni entrenamiento de redes; aprendizaje tabular. No se midió tiempo/recompensa subjetiva, ni se incorpora deseo de autopreservación.

| Método | Proxy total de trabajo (528 problemas nuevos) |
|---|---:|
| BFS fijo | 1.594.436 |
| Scan64 fijo | 1.598.671 |
| Scan1024 fijo | 1.594.404 |
| Selector reforzado (solo su retroalimentación) | 1.595.814 |
| Selector con contrafactuales completos en entrenamiento | 1.592.941 |
| Oráculo retrospectivo | 1.591.421 |

El selector reforzado simple es 0,088% peor que el mejor fijo de este conjunto. El selector con información completa solo gana 0,092%; además paga el coste de evaluar todas las alternativas durante entrenamiento. Los costes de los casos de índice escaso dominan el agregado. El aprendizaje sin contrafactuales puede confundir dificultad y mérito del método; no es prueba de que recompensa sola aporte inteligencia. La siguiente política debe usar crédito relativo, control de incertidumbre y exploración con presupuesto (sin tocar certificados ni premiar resultados incorrectos). Un coste negativo representa penalización funcional, no dolor. El certificado permanece fuera del sistema de recompensas.

## Reproducción
Node.js 24 y Python 3, biblioteca estándar, sin instalaciones:
- node test_validated.js (verifica 576 relaciones algebraicas, replay de todas las rutas de 3 mundos, 99 soluciones de tramo, límite de payload, detección de ruta incorrecta).
- Reproducir cada archivo de validación: N_ONLY=7 node --expose-gc --max-old-space-size=256 h66_scan_validated.js validation 10 180000 21 scan:1024. Cambiar N_ONLY a 8 y 9; usar offsets 180000,181010,182020. Redirigir al fichero nN_K.json correspondiente de validation/. Ejecutar python3 summarize.py.
- node --expose-gc --max-old-space-size=256 h66.js validation 6 220000 11 scan:1024 (piloto de cancelación).
- node --expose-gc --max-old-space-size=256 reward.js > reward_results.json.

Se agotó el espacio del workspace al crear el último script; se trabajó en /tmp y se guardó este paquete completo. No se eliminaron archivos del usuario.

## Antecedentes
- Álgebra de grupos y búsqueda meet-in-the-middle: técnica baby-step giant-step para logaritmo discreto (https://crypto.stanford.edu/cs359c/17sp/notes/lec9a.pdf). No se reclama novedad de la inversión/composición.
- Angelopoulos et al. (2024), Conformal Risk Control (https://proceedings.iclr.cc/paper_files/paper/2024/hash/f3549ef9b5ff520a7e41ff3cc306ab2b-Abstract-Conference.html). LXVI utiliza un control marginal distinto de nuestro certificado algebraico; podría transferirse a sustituciones no verificables exactamente bajo hipótesis específicas, no garantiza verdad por caso.
- Condicionamiento operante: explicación veterinaria (https://www.merckvetmanual.com/behavior/behavioral-medicine-introduction/treatment-of-behavior-problems-in-animals). Refuerzo y castigo son mecanismos funcionales diferentes. No emular sufrimiento ni administrar castigos a animales; la prueba computacional usa un coste abstracto.
