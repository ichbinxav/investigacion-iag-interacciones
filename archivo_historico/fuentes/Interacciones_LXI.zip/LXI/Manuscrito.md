# Selección de evidencia mediante puntuación de parejas y calibración por pregunta

Borrador interno de Interacciones LXI. Texto y experimentos desarrollados con asistencia de IA. Sin revisión independiente ni depósito público.

## Problema

Un sistema recibe la pregunta q y documentos candidatos D. El coste que optimizamos aquí es la longitud del texto enviado al lector con la pregunta una vez. Todos los candidatos se leen localmente. Un título de apoyo ausente en D no se puede recuperar con este procedimiento. Sea G el conjunto de títulos necesarios, anotado solo para desarrollo y evaluación. El evento de interés es G contenido en los títulos elegidos. Esto puede conservar evidencia irrelevante, omitir otra evidencia válida o fallar como indicador de calidad.

## Método

Ajustamos un clasificador de árboles a las parejas no ordenadas de documentos. La etiqueta de una pareja es 1 cuando ambos títulos pertenecen a G. Las variables incluyen BM25 dentro del conjunto, coincidencias léxicas, enlaces de títulos y cobertura conjunta. Ordenamos componentes de una pareja por afinidad. Los empates y el orden de los candidatos pueden influir. Para cada documento sumamos los pesos positivos de sus parejas incidentes y dividimos por la suma de pesos sobre todas las parejas. Los valores suman dos. Si cada pregunta tuviera exactamente dos apoyos y las puntuaciones fueran las probabilidades conjuntas correctas, la suma incidente sería una probabilidad marginal. El clasificador ajustado no asegura esa interpretación. En cuatro apoyos, la suma dos tampoco permite interpretar estos valores como cuatro certezas. La formación de parejas cuesta O(d²) para d documentos, antes de contar el análisis de texto.

## Proposición de cobertura

Con modelo y regla fijados independientemente de los n ejemplos de calibración y del siguiente ejemplo, supónganse intercambiables sus n+1 puntuaciones mínimas M, cada una calculada sobre todos los apoyos verdaderos presentes. Se exige que todos estén presentes. Calcular r = floor((n+1)α) y seleccionar todos los documentos con puntuación al menos igual al r-ésimo mínimo de calibración. Con r=0, seleccionar todos.

La probabilidad marginal de perder algún apoyo es como máximo r/(n+1). En efecto, una omisión exige que el mínimo futuro sea estrictamente inferior al umbral. Con desempates aleatorios uniformes, su rango entre los n+1 mínimos debe ser como máximo r. Por simetría ese rango es uniforme y los empates solo pueden hacer más conservadora la regla inclusiva. Seleccionar todos en casos dudosos solo amplía el conjunto. Imponer después un tope fijo de tokens puede invalidar la prueba. Con dos apoyos de 30 tokens entre 100, ni siquiera un oráculo puede conservar ambos documentos enteros con 50 tokens.

Esta es una aplicación de calibración conformal dividida. No garantiza una respuesta correcta ni una tasa condicional para una pregunta o segmento. Elegir retrospectivamente entre muchos modelos usando la calibración compromete la prueba. LXI reutiliza particiones de desarrollo y usa el banco de validación como laboratorio, por lo que la interpretación experimental es exploratoria. El rango r=5 sobre 1.000 ilustra el procedimiento, sin garantía contractual. La cifra de cobertura es una frecuencia. Los intervalos binomiales de metrics.log suponen preguntas independientes, lo que los temas compartidos pueden incumplir.

## Resultados y controles

La clasificación individual inicial sobre 2.000 preguntas conservó los apoyos en 1.932 al recortar 53,63 %. Con el umbral c99, conservó 1.985 al recortar 45,41 %. Ninguno cumplió las dos metas. Tras estos resultados se fijó hold.md para otras 1.205. Se entrenó en las primeras 3.200 y calibró en las siguientes 1.000. El tramo histórico LX 0–1.299 pertenece al desarrollo. En el tramo final no se observó ninguna pregunta duplicada normalizada respecto del ajuste y la calibración. Entre las 591 preguntas sin ningún título compartido con ellos, 586 mantuvieron todos los apoyos. Los cinco fallos están en esta subpoblación y son preguntas puente. El criterio de títulos es menos exigente que comprobar que el lector usa correctamente cada hecho. El filtro conserva documentos completos.

| Variante | Títulos completos / 1.205 | Tokens de entrada |
|---|---:|---:|
| Todos | 1.205 | 1.711.692 |
| BM25 | 801 | 807.526 |
| LX enlaces | 1.087 | 805.052 |
| Tres mejores | 1.138 | 456.109 |
| p99 principal | 1.190 | 540.421 |
| p995 secundario | 1.200 | 774.661 |

p99 quedó por debajo del 99 %. p995 rescató 116 casos de LX y perdió tres que LX conservaba. En 431 preguntas p995 consumió más de la mitad del contexto. BM25 y LX tenían un límite individual, p995 un objetivo agregado. Son restricciones distintas. El lector compara puntuaciones de fragmentos por documento almacenadas y filtra después. Esta repetición contrafactual es válida para un lector independiente por documento. No mide tiempo ahorrado de inferencia. Las ventanas tienen hasta 512 piezas y la respuesta hasta 16. La normalización es propia. No se resuelven adecuadamente preguntas sí/no ni síntesis de hechos. No se generó texto con Qwen.

## Contexto científico

[HotpotQA](https://arxiv.org/abs/1809.09600), [2Wiki](https://aclanthology.org/2020.coling-main.580/), [PromptRank](https://aclanthology.org/2023.acl-long.885/), [LLMLingua-2](https://arxiv.org/abs/2403.12968), [Adaptive-RAG](https://arxiv.org/abs/2403.14403), [CAS](https://arxiv.org/abs/2608.20771) y [control conformal multietapa](https://arxiv.org/abs/2609.38222) delimitan la aportación. La prueba de rango y la idea de puntuar rutas tienen antecedentes. La hipótesis de interés es si un modelo pequeño de parejas, calibrado sobre el apoyo peor puntuado, conserva evidencia a menor coste total bajo cambios de dominio. El resultado actual no acredita prioridad. Antes de someter a revisión hacen falta nuevos datos ciegos, comparación oficial, análisis de sensibilidad al orden, varios generadores y evaluación de respuestas y citas.
