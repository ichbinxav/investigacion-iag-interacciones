# Evaluación compartida de configuraciones de cuantización

Revisión privada dirigida del 20 de diciembre de 2026. **El precedente más directo es Nautilus.** Fusiona cálculos idénticos entre modelos candidatos. La pregunta experimental es cuánto ahorra aplicar esa técnica a una secuencia ordenada de presupuestos, manteniendo las salidas que daría cada candidato por separado.

## Tres clases de reutilización

En el diseño analizado, cada franja de 512 admite dos códigos. Los 16 candidatos incorporan cambios según un mismo orden. Las franjas que ya pasaron a la segunda opción se mantienen. Esto anida los conjuntos de decisiones. Para llamar anidado al archivo habría que demostrar además que de la representación de mayor precisión se puede extraer la menor. La ejecución compartida requiere una tercera propiedad, la identidad de todos los cálculos que producen una activación. Aquí el prefijo es una secuencia de operaciones del modelo sobre los mismos datos. La caché de palabras iniciales entre peticiones resuelve un problema distinto.

| Antecedente | Qué se comparte y hasta dónde llega la analogía |
|---|---|
| [Nautilus, SIGMOD 2022, definiciones 4.1–4.4 y §4.3](https://adalabucsd.github.io/papers/2022_Nautilus_SIGMOD.pdf) | Construye un grafo de varios candidatos para selección de modelos por transferencia. Fusiona expresiones que coinciden en estructura, configuración y parámetros de todos sus antecesores. Estudia cuándo guardar activaciones y cuándo fusionar modelos bajo restricciones de memoria. |
| [Mainstream, USENIX ATC 2018](https://www.usenix.org/conference/atc18/presentation/jiang) y [artículo, figura 3](https://wonglkd.fi-de.net/papers/2018-ATC-Mainstream.pdf) | En inferencia sobre vídeo calcula una vez las capas iniciales comunes y distribuye sus salidas a las ramas especializadas. [PRETZEL, OSDI 2018](https://www.usenix.org/system/files/osdi18-lee.pdf) también elimina ramas redundantes y fusiona etapas con transformaciones iguales. |
| [MixQuant](https://arxiv.org/abs/2607.23047), [GAMMA](https://arxiv.org/html/2605.18475v1) y [GLQ](https://github.com/cnygaard/glq/blob/main/examples/quantize_mixed_precision.md) | Reutilizan calibración o sensibilidades al asignar bits. MixQuant propone asignación voraz para distintos presupuestos. GAMMA resuelve un programa entero por presupuesto. GLQ prioriza mejoras por bit. Reutilizar puntuaciones permite ahorrar la búsqueda inicial, mientras que medir cada candidato aún requiere obtener sus salidas. |
| [TileQuant](https://arxiv.org/abs/2611.07217) | Ordena bloques bidimensionales por sensibilidad y conserva los mejor clasificados a 16 bits en lugar de 8. Es afín a la promoción de grupos entre dos precisiones. |
| [MatGPTQ](https://arxiv.org/abs/2602.03537), [RRQ](https://arxiv.org/abs/2608.04048) y [Drop-by-Drop](https://arxiv.org/abs/2606.12876) | Sirven varias precisiones desde un único modelo mediante selección de bits, adición de correcciones residuales o subconjuntos ordenados de diccionarios. Un archivo progresivo puede contener matrices distintas desde la primera operación y ofrecer poca reutilización del cómputo. |

## Cuenta exacta del trabajo reutilizable

Para una cadena de operaciones deterministas y \(m\) configuraciones ordenadas, sea \(\tau_j\) la primera operación con cambio efectivo de configuración entre los candidatos \(j\) y \(j+1\), o infinito si coinciden. Si cada promoción persiste y cada operación conserva en su identidad todas las decisiones que la afectan, los candidatos con un mismo prefijo forman un intervalo contiguo. Cada frontera con \(\tau_j\leq\ell\) divide ese intervalo al obtener la salida de la etapa \(\ell\). Por tanto, si se ejecuta una vez cada prefijo distinto y cada evaluación de la etapa cuesta \(c_\ell\),

\[
u_\ell=1+\sum_{j=1}^{m-1}\mathbf 1\{\tau_j\leq\ell\},
\qquad C_{\rm separado}-C_{\rm compartido}
=\sum_{\ell}(m-u_\ell)c_\ell
=\sum_{j=1}^{m-1}\sum_{\ell<\tau_j}c_\ell.
\]

Es una identidad de conteo. En ramas paralelas se consideran únicamente los antecesores del nodo. Una matriz idéntica tras una bifurcación puede recibir activaciones distintas. Si cambian las escalas anteriores por recalibración, hay que recalcular las fronteras. Comparar las salidas y pérdidas por token de cada candidato con su ejecución independiente, con los mismos datos y precisión. Medir aparte tiempo total y memoria máxima, incluyendo copias, caché y planificación. El ahorro al evaluar el conjunto no acredita menor latencia ni menos bytes para el modelo elegido.

## Documentos de patente próximos

- [US20180157972A1](https://patents.google.com/patent/US20180157972A1/en), Apple, reivindicaciones 1–2. Red con parte común y ramas compartidas por subconjuntos de tareas diferentes. Aquí se evalúan variantes de una misma tarea.
- [WO2022256110A1](https://patents.google.com/patent/WO2022256110A1/en), Microsoft, reivindicación 1. Selección de capas por consumo de memoria, fusión en una instancia y transmisión del modelo combinado a un servidor periférico. Coincidir en forma y tamaño resulta insuficiente para asegurar equivalencia numérica.
- [WO2026165461A1](https://patents.google.com/patent/WO2026165461A1/en), GDM Holding, reivindicación 1, y [US12443829B2](https://patents.google.com/patent/US12443829B2/en), Samsung, reivindicación 1. Describen procedimientos de entrenamiento con precisiones anidadas. El primero extrae bits significativos y ajusta un objetivo de dos salidas. El segundo actualiza pesos mediante estadísticas de gradientes y comparte bits entre representaciones.

**Límites.** Se consultaron publicaciones y resúmenes de autores. Las reivindicaciones proceden de Google Patents. No se pudieron contrastar los expedientes en [PATENTSCOPE](https://patentscope.wipo.int/search/en/WO2026165461) ni [USPTO](https://patentcenter.uspto.gov/applications/16537752). No se localizó en la muestra una evaluación idéntica de todo el barrido. Esto no establece prioridad ni libertad de explotación. Una contribución defendible requeriría comparar la planificación especializada con la eliminación genérica de cálculos comunes y con ejecuciones independientes.
