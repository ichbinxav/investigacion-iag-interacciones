# COGNITION-01 — Cognición funcional y aprendizaje acumulativo
**Xavier M. Contero · investigación experimental · 22/12/2026**

## Alcance
Primer prototipo de mecanismos funcionales inspirados en la cognición humana, no un cerebro biológico, no una IAG, ni un algoritmo patentable demostrado. Ejecutado en un entorno de trabajo Linux, no en el Mac de Xavier. Python 3, biblioteca estándar, sin GPU, modelos neuronales, red ni entrenamiento de pesos.

## Reproducción
Desde la carpeta del proyecto, en Mac o Linux:
```bash
python3 -m unittest -v test_experiment.py
python3 experiment_v1.py --seeds 6 --budgets 500 2000 --out reproducir_desarrollo
python3 experiment.py --seeds 10 --budgets 500 2000 --seed-offset 3000 --out reproducir_validacion
python3 causality.py --out reproducir_causalidad.json
```
Los tiempos varían según hardware y carga. Los resultados completos originales están en results/, validation/ y causality_results.json. Hay dos implementaciones porque después de observar el piloto se diseñó el portfolio híbrido y se evaluó con semillas nuevas.

## Protocolo de aprendizaje
Tres DSL discretos de transformaciones: grid49, bits64 y trits27. Los operadores básicos son conocidos; las composiciones objetivo son ocultas. Ocho tareas iniciales, 32 recombinaciones de motivos latentes, 16 tareas de distribución alternativa sin motivos explícitos, ocho repeticiones de retención. Las 56 transformaciones objetivo no repetidas son únicas dentro de cada mundo/semilla, pero pueden coincidir entre semillas. Los 16 puntos de entrada/salida de cada tarea se dividen en ocho para búsqueda y ocho para verificación. La puntuación se obtiene en los restantes puntos sin dar retroalimentación al agente. El agente no recibe el programa objetivo ni la etiqueta de fase.

Controles: cold (búsqueda sin memoria), replay (soluciones previas), placebo (fragmentos aleatorios), library (fragmentos construidos de programas que superan ambos grupos de pruebas), hybrid (portfolio fijo: primero reserva un cuarto del presupuesto a la búsqueda básica, después intercala ambas búsquedas; no aprende aún la política de control). La memoria de experiencias tiene hasta 64 entradas para replay o 48 para library/placebo/hybrid; biblioteca activa de 16 macros con hasta 128 contadores de propuestas. No es igualdad estricta en bytes de memoria. El presupuesto limita expansiones y comprobaciones de candidatos; la construcción de macros se contabiliza aparte. El proxy de trabajo suma ambas operaciones, sin equivalencia exacta en coste computacional. El tiempo mide solve+learn, no generación de tareas.

Desarrollo: 3 dominios × 6 semillas × 56 tareas no repetidas = 1008 instancias, 144 retenciones, 9216 intentos con 4 métodos y 2 presupuestos.
Validación: 3 dominios × 10 semillas nuevas × 56 = 1680 instancias, 240 retenciones y 19200 intentos con 5 métodos y 2 presupuestos.

### Validación, presupuesto 2000
| Fase | N por método | Cold | Replay | Placebo | Library | Hybrid |
|---|---:|---:|---:|---:|---:|---:|
| Adquisición | 240 | 100,0% | 100,0% | 72,9% | 86,7% | 100,0% |
| Recombinación | 960 | 20,5% | 20,5% | 11,0% | 32,5% | 34,0% |
| Novedad | 480 | 49,6% | 49,6% | 21,2% | 14,0% | 40,2% |
| Retención | 240 | 100,0% | 100,0% | 72,9% | 89,2% | 100,0% |

Novedad significa composición sin los motivos explícitos del currículo, no tareas fuera de la DSL. Se conserva aprendizaje online durante todas las fases.
Combinando las 1440 tareas de transferencia y novedad, cold: 435 aciertos (30,21%) y hybrid: 519 (36,04%), diferencia +5,83 puntos. Bootstrap descriptivo agrupado por dominio/semilla: intervalo percentil 95% [4,10, 7,57] puntos. No demuestra validez fuera de este generador. El híbrido tiene 3 respuestas erróneas en held-out y muchas abstenciones; no confundir precisión de respuestas con tasa total de acierto.
Coste proxy por acierto (candidate_checks + macro_build_ops): cold 5374,3, hybrid 4289,5 (-20,2%); pero tiempo CPU agregado de los tramos solve+learn: 7,31s vs 8,95s (+22,6%), en esta ejecución. No existe demostración de ahorro de tiempo o energía. En novedad el híbrido pierde 9,38 puntos. La biblioteca aislada reduce claramente la flexibilidad y el placebo empeora, mostrando que no basta aumentar el lenguaje. La selección de la mezcla se hizo después del piloto; el nuevo conjunto sigue empleando el mismo generador.

## Causalidad
Dos hipótesis de un mundo binario: X causa Y (Y=X XOR N) o Y causa X (X=Y XOR N), con raíz uniforme y ruido Bernoulli independiente. Ambas tienen idéntica distribución observacional; con priori equiprobable no es posible superar 50% esperado sin otra información. Una intervención sobre X rompe la simetría. Se comparan observación sola (desempate aleatorio bajo esa simetría) y mitad observaciones/mitad intervenciones balanceadas; la orientación se estima por el efecto observado con umbral basado en ruido estimado. 500 mundos por combinación (3 niveles de ruido, 2 presupuestos). No hay otras causas, confusión, ciclos ni errores de intervención; las condiciones reales son más complejas.

## Mapa de investigación de 12 capacidades
Cada fila identifica un mecanismo candidato y una prueba conductual. Las pruebas propuestas no se ejecutaron salvo las dos señaladas.

| Capacidad | Mecanismo biológico/funcional candidato | Implementación | Qué falsaría el progreso |
|---|---|---|---|
| Percepción | Integración sensorial y contextual según incertidumbre | Inferir estado latente, fusionar señales | No recupera objeto/estado con información parcial mejor que un control |
| Memoria | Codificación, recuperación, consolidación complementaria | Registros persistentes, reglas y habilidades | Olvida o no puede recuperar conocimiento relevante en pruebas nuevas |
| Predicción | Modelos de transición, expectativas y error | Distribución de estados futuros | No anticipa futuros desconocidos con calibración |
| Causalidad | Intervención y simulación contrafactual | Hipótesis causales y diseño de experimentos | No distingue modelos observacionalmente equivalentes (toy ejecutado) |
| Abstracción | Representación de relaciones y regularidades | Fragmentos/programas con invariantes | No comprime ni transfiere más que cache (toy ejecutado, resultados mixtos) |
| Generalización | Reutilizar estructuras en otros contextos | Pruebas nuevas, cambios de dominio y de símbolos | No supera búsqueda básica en contextos externos |
| Imaginación | Recombinación de elementos de memoria | Generar estados contrafactuales y simular | Escenarios inconsistentes, sin ventaja al actuar |
| Planificación | Coordinación de acciones orientadas a objetivos | Búsqueda sobre árbol de estados, subobjetivos, replanificar | No mejora objetivos con acciones fallidas y presupuesto limitado |
| Metacognición | Representar incertidumbre y autoevaluar | Calibrar éxito y asignar esfuerzo; política de abstención | Confianza sobreestimada, gasto peor que política fija |
| Aprendizaje | Actualizar conducta a partir de evidencia; plasticidad en humanos | Actualizar memoria, hipótesis y estrategias manteniendo pesos fijos | No crece rendimiento con experiencia, olvido |
| Cooperación | Comunicación, objetivos conjuntos y representación de conocimiento ajeno | Especialistas con evidencia compartida y conflictos de hipótesis | No mejora a un agente con presupuesto computacional equivalente |
| Innovación acumulativa | Transmisión fiel + modificación selectiva | Biblioteca versionada, dependencias, pruebas de regresión | No construye habilidades más complejas ni conserva las previas |

## Próxima iteración
1. Política metacognitiva para asignar presupuesto a búsqueda básica o reutilización usando solo observaciones y resultados pasados; control de igualdad de coste/bytes y prueba independiente congelada.
2. Pruebas causales con variables latentes, perturbaciones, ruido desconocido y múltiples DAGs.
3. Percepción bajo incertidumbre, modelos predictivos y planificación en mundos parcialmente observables.
4. Transferencia fuera del generador, sin proporcionar lenguaje de hipótesis específico; ejemplos textuales y visuales inéditos.
5. Conectar un LLM local congelado como generador de hipótesis, no como oráculo; comparar idéntico modelo con y sin memoria y verificación.
6. Repetir con métricas de tiempo, energía, memoria, cobertura y errores; revisión por terceros.

## Referencias científicas (no se reclama novedad de estas ideas)
- Noppeney (2021), *Perceptual Inference, Learning, and Attention in a Multisensory World*, https://doi.org/10.1146/annurev-neuro-100120-085519
- O'Reilly et al. (2014), *Complementary learning systems*, https://doi.org/10.1111/j.1551-6709.2011.01214.x
- Behrens et al. (2018), *What Is a Cognitive Map?*, https://doi.org/10.1016/j.neuron.2018.10.002
- *Counterfactual simulation in causal cognition*, https://pubmed.ncbi.nlm.nih.gov/38777661/
- *Envisioning the future*, https://www.sciencedirect.com/science/article/pii/S014976342300324X
- Fleming (2024), *Metacognition and Confidence*, https://doi.org/10.1146/annurev-psych-022423-032425
- Schultz y Dickinson (2000), *Neuronal Coding of Prediction Errors*, https://doi.org/10.1146/annurev.neuro.23.1.473
- Tomasello y Carpenter (2007), *Shared intentionality*, https://doi.org/10.1111/j.1467-7687.2006.00573.x
- *Human cumulative culture: a comparative perspective*, https://doi.org/10.1111/brv.12053
- Ellis et al. (2023), *DreamCoder*, https://doi.org/10.1098/rsta.2022.0050

## Advertencias
DreamCoder y muchos enfoques anteriores ya investigaron inducción de programas y adquisición de bibliotecas. La prueba es una implementación exploratoria pequeña, con un DSL diseñado de antemano y problemas favorables a la repetición estructural. No prueba inteligencia humana, conciencia, aprendizaje independiente en todos los dominios, novedad científica ni capacidad de mejorarse indefinidamente. No se usó el código ni los teoremas de WeightLab/Interacciones AI; se propone conectarlos posteriormente si sus resultados y código se auditan. La neurociencia no dispone de una explicación única y completa de ninguna arquitectura cognitiva general.
