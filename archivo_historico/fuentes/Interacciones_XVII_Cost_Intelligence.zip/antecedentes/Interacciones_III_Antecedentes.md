# Qué convendría contrastar antes de publicar

Búsqueda exploratoria del 21 de diciembre de 2026. La ausencia de una coincidencia en estas búsquedas no certifica originalidad. El manuscrito es una derivación para revisión.

## Resultado candidato

En un modelo de grupos con aportaciones no negativas, se entregan las masas totales por tamaño de grupo y las respuestas de todas las selecciones de ciertos tamaños. Hay una promesa de que alguna selección de hasta k piezas alcanza el umbral. Se pregunta por la intersección de las soluciones que pasan, o solo por la pertenencia de una pieza concreta a esa intersección.

La hipótesis de novedad que conviene evaluar es la coincidencia entre el coste exacto de la decisión y el rango restante de las puntuaciones de los conjuntos que omiten esa pieza, junto con su cálculo explícito cuando faltan órdenes de interacción o hay capas observadas. Para la intersección completa cambia el espacio de puntuaciones. El borrador presenta una demostración usando perturbaciones que mantienen la promesa y una construcción de consultas mediante sumas condicionales. Una identidad de rango para recuperar puntuaciones, por sí sola, proporciona una cota superior para decidir.

## Cotejo inicial

| Antecedente | Qué se debe reconocer | Diferencia que hay que verificar |
|---|---|---|
| [Juegos simples, cap. 6](https://homepages.cwi.nl/~apt/coop/simple.pdf) | El criterio sin límite de tamaño coincide exactamente con el del jugador con veto. | Con límite de tamaño, una coalición ganadora de tamaño n−1 puede quedar fuera de las opciones. |
| [Kohavi y John](https://doi.org/10.1016/S0004-3702(97)00043-X) y [Rodler](https://doi.org/10.1007/s10462-022-10149-w) | Relevancia fuerte, selección de variables y hallazgo de conjuntos minimales. | Hallar una solución minimal por inclusión y hallar la intersección de todas las soluciones factibles con presupuesto son objetivos diferentes. |
| [Bshouty y Mazzawi](https://arxiv.org/abs/1001.0405) | Consultas aditivas para reconstruir hipergrafos de rango acotado. | Una puntuación de tamaño fijo puede ser identificable aunque los pesos de todas las interacciones sigan indeterminados. |
| [Graur et al.](https://arxiv.org/abs/1911.06889) | Límites inferiores mediante dimensión de cortes y restricciones lineales. | Revisar hasta dónde llega el argumento dimensional general cuando la decisión se restringe a una coordenada y los totales se conocen. |
| [Aksoy, Friedman, Veldt y Young](https://arxiv.org/abs/2610.17581) | El trabajo más cercano localizado. El teorema 5.1 trata límites binomiales deterministas en optimización de subhipergrafos de tamaño fijo. | La tarea principal aquí es decidir pertenencia en toda solución por encima de un umbral. Se observan sumas internas de pesos. Se debe comparar formalmente con las consultas de corte y otros oráculos de ese trabajo. |
| [Gottlieb](https://doi.org/10.2307/2035716) y [Filmus y Mossel](https://arxiv.org/abs/1507.02713) | Rango clásico de inclusión y funciones armónicas sobre capas del cubo booleano. | Son herramientas del cálculo. El interés potencial está en la decisión con información previa y la proyección a la coordenada omitida. |
| [Bernasconi y Egidi](https://arpi.unipi.it/handle/11568/160555) y [Venkitesh](https://arxiv.org/abs/2111.06993) | Funciones de Hilbert y rangos de evaluación sobre uniones de capas. | Comparar en particular con la diferencia de rangos entre capas libres y objetivo, cuando faltan grados y la capa objetivo se restringe a una cara. |

## Alcance de la búsqueda

Se consultaron el buscador web y el índice de literatura, con variaciones en inglés sobre *query complexity*, *densest k-subhypergraph*, *linear queries*, *cut dimension*, *inclusion matrices*, *Hilbert function unions of layers*, *harmonic functions on the slice*, *veto player*, *backbone*, *feature relevance*, *minimal explanations* y *hypergraph reconstruction*. Se comprobaron fichas y pasajes disponibles. Para Aksoy y colaboradores se pudo consultar la ficha de arXiv y las síntesis indexadas del teorema y la prueba. El acceso directo al PDF y al HTML de ese artículo falló. El cotejo de ese antecedente es parcial.

## Recomendación editorial

Preparar el texto como nota de combinatoria y complejidad de consultas. La primera revisión externa debería abordar los teoremas 1 y 3 y la identificación de un antecedente más general que los implique. La sección 9.1 aporta una selección constructiva de las consultas. Los ejemplos de píxeles sirven para auditar el método. Las pruebas empíricas no acreditan novedad, validez universal, robustez al ruido ni rapidez en todo caso.

Antes de un envío conviene cotejar el artículo íntegro de Aksoy y colaboradores, documentar la comparación con las funciones de Hilbert, revisar las demostraciones con un especialista independiente y comprobar las normas editoriales sobre autoría y asistencia de IA. No se ha remitido ni publicado el texto.
