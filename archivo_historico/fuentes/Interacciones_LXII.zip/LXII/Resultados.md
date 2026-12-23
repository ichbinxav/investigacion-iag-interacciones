# Evidencia y evaluación competitiva

## Lectura correcta del ensayo

Una pregunta conserva la evidencia si todos sus títulos anotados siguen en la selección. Los textos ya están disponibles en memoria. Se cuentan instrucciones, pregunta, documentos, saltos y token final con el tokenizador de FLAN-T5. Medir títulos presentes resulta útil para diagnosticar ausencias. Para comprobar la calidad final hay que generar la respuesta. Esta métrica no informa de veracidad, exhaustividad ni atribución de cada afirmación.

El banco de validación de 2Wiki se usa como laboratorio. Índices desde cero. Se ajustan los clasificadores en [0,2500), calibración [2500,4000), prueba principal [5500,7500). No se usaron como variables la respuesta, el tipo de pregunta, el ID ni los títulos etiquetados como necesarios. Los modelos sí explotan relaciones de los títulos y textos que podrían reflejar cómo se construyó el banco. No hay división temporal ni independencia garantizada entre artículos. No aparecen preguntas normalizadas repetidas en la prueba principal respecto a las primeras 4.000. El corte conformal es por pregunta. El experimento es interno y los protocolos locales no equivalen a un prerregistro público.

| Selección, 2.000 preguntas | Títulos completos | Tokens | Reducción |
|---|---:|---:|---:|
| Todos | 2.000 | 2.041.568 | 0 % |
| Dos documentos | 1.503 | 735.891 | 63,96 % |
| Individual calibrado | 1.993 | 1.212.210 | 40,62 % |
| Parejas calibrado | 1.987 | 961.181 | 52,92 % |
| Individual con límite de LXII | 1.988 | 990.442 | 51,49 % |
| Híbrido principal | 1.991 | 990.570 | 51,48 % |

Se añadieron 2.031 documentos en 841 consultas y se conservaron los diez en 74. Del total de 497 preguntas incompletas tras seleccionar dos documentos, se rescataron 488. En 473 de esos rescates se evitó enviar los diez. De las preguntas con cuatro apoyos, 445/447 quedaron completas, y 1.546/1.553 de las de dos. Hay nueve fallos y no sabemos identificarlos todos en producción. Las dos primeras posiciones por sí solas fallan siempre que hacen falta cuatro. No usar la mejora frente a ese control débil como argumento de superioridad.

La lectura más relevante para producto es que en 1.992/2.000 casos el clasificador sencillo recibió el presupuesto individual exacto del híbrido y terminó enviando los mismos documentos. En 99/100 de la prueba generativa principal ocurrió lo mismo. La comparación a presupuesto igualado depende del límite que decide el híbrido, así que no representa un sistema autónomo de menor coste. Sí muestra que gran parte de la investigación puede centrarse en cuánto contexto asignar. La diferencia de cobertura son tres victorias sin derrotas, p bilateral exacta 0,25. El método individual con umbral propio obtiene dos casos adicionales y usa un 22,4 % más de entrada. El clasificador de parejas aislado ahorra más y supera también el 99 % de cobertura. Ninguna arquitectura es indispensable según estos datos.

## Transferencia y sensibilidad

El selector congelado desde HotpotQA obtuvo 1.966/2.000 y 1.279.718 tokens. Recalibrar solamente su umbral obtuvo 1.984/2.000 con 1.467.460 tokens. Para alcanzar las dos metas simultáneas en este ensayo se usó ajuste local. Sin datos del cliente no hay promesa de igual rendimiento.

Con la política principal inalterada sobre [5500,10576), el conjunto descriptivo de 5.076 preguntas distintas dio 5.052 completas (99,53 %) y 5.222.281 → 2.567.574 tokens (50,83 %). En 2.281 de las 5.076 se utilizó más de la mitad del prompt. Incluye las primeras 2.000, la repetición del SDK en las siguientes 2.000 y las últimas 1.076 de aps.py. No sumar los resultados de otras políticas sobre estas mismas preguntas. No hay 5.076 inferencias generativas.

En [7500,9500), la política de coste que se eligió entre 15 candidatas usó probabilidad de parejas dividida por la raíz cuadrada de la longitud. Cubrió 1.994 casos con reducción del 50,10 %. El control individual con ese mismo límite cubrió 1.995 con reducción del 50,16 %. La política optimizada perdió por un caso y consumió más. La fila mix en frontier.csv tiene otra calibración y no coincide con la repetición del SDK.

En [9500,10576), el control de masa APS sobre el híbrido conservó 1.071/1.076 al reducir 50,83 %. El híbrido normal obtuvo 1.070 con 50,47 %. La envolvente de coste obtuvo 1.073 con 41,63 %, inferior a APS por documento que consiguió 1.073 con 43,78 %. No es un resultado favorable frente al mejor control. Ver stats.log para todas las alternativas.

En HotpotQA histórico se reprodujeron exactamente las 1.201 preguntas completas y 754.915 tokens del control supervisado de la auditoría. El híbrido calibrado obtuvo 1.202 y 748.909, ventaja de un caso y 0,80 % de tokens. Se usó el contador anterior sin instrucciones para comparar con la auditoría. Es una evaluación retrospectiva.

El ciclo completo incluye selección, inferencia generativa, comprobación de cobertura y sensibilidad económica. La elección de dos documentos iniciales y la expansión ocurren en memoria. La falta de un título crítico se conoce al evaluar con etiquetas humanas. El motor propone una ampliación por puntuación, sin acceder a esas etiquetas en uso. No hay aún una prueba de suficiencia individual ni garantía sobre documentos que ni siquiera llegaron al selector.
