# Registro de decisiones para continuar

| Pregunta | Estado | Criterio y decisión |
|---|---|---|
| ¿Hay un fondo aditivo común? | Refutado para los predictores ensayados | El promedio de otras capas da más error que cero. No restarlo antes de codificar |
| ¿El corte tensorial propuesto domina? | Refutado en los tres bloques iniciales | Probar permutaciones aprendidas solo descontando su coste y validando en capas nuevas |
| ¿Los grados de libertad proyectados bastan? | Demostrado en un subespacio lineal | Medir rango funcional fuera de calibración y estabilidad |
| ¿El modelo completo alcanza el objetivo? | Fallo experimental | Mantener V4C como control a 2,5. Eliminar bloques nulos del optimizador |
| ¿El mínimo discreto local existe y se encuentra por ordenación? | Demostrado bajo hipótesis | Prueba en Teoria.md y verificación exhaustiva pequeña |
| ¿La ganancia de atención se transfiere? | Parcial e inconcluso | Replicar sin elegir capas sobre la evaluación final |
| ¿La decodificación compensa el coste? | Fallo de velocidad frente a matriz residente | Probar tablas de acceso aleatorio. Abandonar si no mejora memoria útil o latencia |
| ¿Hay novedad protegible? | Inconcluso | Búsqueda profesional centrada en escritura de caché con normalización discreta |
| ¿Validación independiente? | Pendiente | Una réplica por terceros sigue siendo necesaria |

## Protocolo siguiente, antes de tocar datos nuevos

Fijar modelos, revisiones, tokenizadores y la mejor referencia de cuatro bits mediante validación. Separar corpus por documento y registrar huellas. Exigir tasa completa ≤2,5 y extremo superior del IC pareado bilateral al 95 % inferior a +2 % para PPL en cada familia. Para acierto medir caída relativa por tarea con el mismo umbral, incluyendo subgrupos de frecuencia y lengua, y corregir multiplicidad con Holm para las pruebas de no inferioridad. Evitar razones con acierto basal próximo a cero. Publicar también errores absolutos, calibración, KL y desacuerdos. Estimar potencia y fijar el tamaño antes del test a partir del piloto, con remuestreo por documento y al menos tres semillas de calibración. No reutilizar como confirmatorios los datos de este paquete.

Prioridad inmediata. Comparar asignación de bits por coste real discreto con un mínimo de precisión residual obligatorio. Construir curvas por bloque con y sin corrección usando distorsión en logits y frecuencia balanceada. Resolver la mochila de bytes, recalibrar contra errores entre capas y evaluar frente a V4C, GPTQ, AWQ, QuIP#, AQLM y EntroPack bajo condiciones compatibles. Para las claves añadir control de cuantización por token, KIVI completo, grupos más cortos, rotaciones y escalas robustas. Probar si múltiples consultas pasadas sirven mejor que una. El mínimo por umbrales de una consulta no se extiende automáticamente a varias.

Escalar de Pythia a SmolLM2, Qwen 0.5B y 1.5B, luego 7–8B en una segunda familia con licencia compatible, después 14B, 32B y 70B si se superan las puertas. Evaluar MMLU, GSM8K, MATH, HumanEval y MBPP aislados, comprensión, instrucciones, idiomas y recuperación en contexto largo con conjuntos no vistos. Diferir MoE y multimodal hasta obtener evidencia en modelos densos. Ejecutar gpu_reference.py solo como base para snapshots compatibles con PyTorch y Transformers instalados aparte. No implementa el códec en GPU. Medir potencia con telemetría sincronizada, descontar reposo e informar julios por token, lotes y longitud. No inferir energía de los bytes.

Líneas abiertas, sin resultados experimentales. Redes de árboles, MERA y PEPS compiten con la SVD si mejoran el error por byte incluyendo índices y contracciones. MPS, MPO y Schmidt son álgebra clásica en este contexto. No se usaron qubits. Modelos de Ising para redondeos acoplados, aproximaciones de Laplace con Fisher, priors jerárquicos, procesos gaussianos, topología persistente, compresión generativa y corrección de errores requieren comparadores simples antes de invertir en ellos. No hay evidencia aquí de transiciones de fase ni de una ley física universal.
