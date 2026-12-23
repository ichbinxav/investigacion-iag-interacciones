# WeightLab · Precisión de los tokens que dividen caracteres UTF-8

Revisión de antecedentes públicos y verificación del vocabulario local, 20 de diciembre de 2026.

**La hipótesis que merece probarse es asimétrica.** Al leer un token que deja un carácter a medias, se conserva con mayor precisión su vector de entrada. Al predecir el siguiente token, se reserva precisión para las filas de salida que empiezan con bytes de continuación. La selección depende de los bytes del vocabulario y puede calcularse sin corpus de calibración. El resto del proceso de compresión puede seguir necesitando calibración.

La bibliografía ya distingue esos dos tipos de token, asigna precisión desigual a las filas y estudia la pérdida multilingüe y la validez UTF-8. En las fuentes consultadas no encontré una publicación que usara exactamente **esa asignación direccional de precisión de los pesos basada en las fronteras de UTF-8**. La búsqueda deja abierta la prioridad de la combinación. Para sostener una contribución haría falta mostrar que supera controles adecuados y que la mejora se reproduce.

## 1. Qué se comprobó en el vocabulario

Se recuperaron los bytes originales invirtiendo el alfabeto ByteLevel del archivo local de Pythia. Para cada entrada se contaron los bytes consecutivos de continuación al principio. Se decodificó estrictamente el resto y se registraron los bytes pendientes si el último carácter quedaba truncado. Se contrastó con la decodificación estricta del token entero. Los 484 tokens que fallan de forma aislada coinciden con la unión de ambos grupos.

| Clase en el vocabulario local | Filas | Desglose |
|---|---:|---|
| Acaban con un prefijo de carácter incompleto | 409 | A 380 les falta un byte, a 24 les faltan dos y a 5 les faltan tres |
| Empiezan con bytes de continuación | 75 | 64 empiezan con uno y 11 con dos |
| Pertenecen a las dos clases | 0 | Resultado específico de este vocabulario |
| Total de filas candidatas entre las dos matrices | 484 | 409 de entrada y 75 de salida |

El diccionario BPE base contiene 50.254 entradas. Al incluir las entradas añadidas hay 50.277 identificadores distintos, frente a 50.304 filas del modelo. Las 27 filas restantes carecen de token asociado. Deben auditarse por separado, igual que los identificadores especiales. Las configuraciones de [Pythia-70M](https://huggingface.co/EleutherAI/pythia-70m/blob/main/config.json) y [Pythia-1B](https://huggingface.co/EleutherAI/pythia-1b/blob/main/config.json) indican que las tablas de entrada y salida son independientes. En un modelo con pesos compartidos habría que proteger la unión o documentar y cobrar el coste de separarlas.

Un token puede resultar indescifrable por separado y ser correcto en su contexto. Los bytes hexadecimales C3 y A9, juntos, codifican «é». C3 deja pendiente un byte y A9 solo es admisible en el estado adecuado. Si el primer token contiene E2 y el segundo solo 82, el carácter aún está incompleto. El segundo token pertenece a las filas de salida seleccionadas, pero la regla de entrada que busca un byte inicial en el propio token no captura ese estado heredado.

La [RFC 3629, §4](https://www.rfc-editor.org/rfc/rfc3629#section-4) impone condiciones adicionales tras E0, ED, F0 y F4. Contar continuaciones basta para describir la clasificación anterior. Un validador completo debe comprobar también los rangos admisibles. Es necesario examinar los bytes antes de reemplazar errores por U+FFFD. Ese símbolo también puede aparecer legítimamente en el texto. Como referencia de implementación, [tiktoken](https://github.com/openai/tiktoken/blob/main/tiktoken/core.py) distingue la extracción de bytes de la conversión a texto con reemplazo.

## 2. Qué estaba publicado

| Antecedente | Qué aporta y qué queda por comprobar |
|---|---|
| [Jang et al., EMNLP 2025, figura 2 y §3](https://aclanthology.org/2025.emnlp-main.919.pdf) | Clasifican tokens incompletos en prefijos que necesitan bytes y sufijos que los aportan. Estudian la fragilidad de ciertas combinaciones. La clasificación ya tiene precedente explícito. |
| [UTF-8 Plumbing, COLM 2025](https://arxiv.org/abs/2511.05578) | Demuestra que un vocabulario con tokens mal formados permite secuencias inválidas y que decodificar fragmentos por separado puede cambiar el resultado. Esto ocurre incluso antes de comprimir. |
| [Moon et al., ICML 2026](https://proceedings.mlr.press/v306/moon26a.html) | Separan la validez de UTF-8 de la perplejidad en un modelo multilingüe de 355 millones de parámetros. Estudian la evolución durante el entrenamiento. Su experimento no atribuye fallos a la cuantización de pesos. |
| [Extremely Low Bit Transformer Quantization, EMNLP 2020, §3.1](https://aclanthology.org/2020.findings-emnlp.433/) | Asigna distintos números de bits por palabra según su frecuencia. Es un control directo frente a la selección basada en bytes. |
| [Frequency-aware Partial Sparse Coding, CoNLL 2024](https://aclanthology.org/2024.conll-1.29/) | Conserva los vectores frecuentes y reconstruye los raros a partir de ellos. Ya existía la protección selectiva de filas del vocabulario. |
| [Entropy-Weighted Vocabulary Rescue, 19/03/2026](https://golf.agustif.com/ideas/entropy-weighted-vocabulary-rescue) | Nota técnica pública que propone preservar con mayor precisión las filas de entrada y salida más sensibles. Es una propuesta exploratoria, sin validación experimental en esa página. |
| [How Does Quantization Affect Multilingual LLMs?, EMNLP 2024](https://aclanthology.org/2024.findings-emnlp.935/) | Encuentra deterioro desigual, especialmente en escrituras no latinas. La evaluación humana descubre pérdidas que algunas pruebas automáticas subestiman. Por sí solo, ese resultado no identifica un mecanismo ligado a UTF-8. |
| [Calibrating Beyond English, EACL 2026](https://aclanthology.org/2026.eacl-long.223/) y [Multilinguality after Quantization, AACL 2026](https://aclanthology.org/2026.findings-aacl.9/) | El idioma de calibración, los bits y la tarea influyen en la degradación. Una comparación debe mantener fija la calibración y comprobar el efecto de una muestra multilingüe. |
| [Language-Conditional Dequantization, preprint de 2026](https://arxiv.org/abs/2608.11786) | Estudia correcciones posteriores específicas por idioma en capas lineales. Es una explicación alternativa que afecta a las representaciones internas del modelo. |

La fragilidad por frecuencia, la escritura utilizada, la longitud de las secuencias tokenizadas y el sesgo hacia el corpus de calibración pueden coexistir. Un aumento de pérdida en tokens de continuación no basta para atribuir el problema a las filas de salida. Los estados ocultos también cambian al cuantizar la entrada y el resto de la red.

## 3. Cómo separar validez y calidad

Para un prefijo concreto, sea \(V\) el conjunto de tokens admisibles según el estado UTF-8, incluidos los que dejan un prefijo todavía completable. Sea \(p\) la distribución antes de aplicar restricciones y \(M_p=\sum_{v\in V}p(v)\). Para el token correcto \(y\in V\), con \(p(y)>0\),

\[
-\log p(y)=-\log M_p-\log p(y\mid V).
\]

La igualdad resulta de \(p(y)=M_p\,p(y\mid V)\). Con referencia original \(p\) y versión cuantizada \(q\), ambas sobre exactamente el mismo prefijo, el incremento de pérdida se descompone en

\[
\log\frac{p(y)}{q(y)}
=\log\frac{M_p}{M_q}+\log\frac{p(y\mid V)}{q(y\mid V)}.
\]

El primer sumando mide el cambio de masa admisible y el segundo la capacidad de elegir el token correcto entre las continuaciones permitidas. Ambos pueden tener signos distintos. Si la mayor parte del daño está en el segundo, forzar UTF-8 válido dejará sin resolver gran parte de la pérdida. Esta identidad es una aplicación de probabilidad condicional. La masa inadmisible local y la frecuencia de cadenas inválidas generadas son métricas diferentes.

[Efficient Guided Generation](https://arxiv.org/abs/2307.09702) propone indexar el vocabulario mediante autómatas. [XGrammar](https://arxiv.org/abs/2411.15100) aplica restricciones gramaticales, y [llama.cpp](https://github.com/ggml-org/llama.cpp/blob/master/src/llama-grammar.cpp) mantiene información de UTF-8 parcial al comprobar candidatos. Un control de inferencia puede impedir transiciones inválidas y admitir fin de secuencia solo cuando el carácter está completo. Debe prever también el límite de generación y los cortes externos. [Grammar-Aligned Decoding, NeurIPS 2024](https://arxiv.org/abs/2405.21047) explica por qué enmascarar y renormalizar paso a paso puede cambiar la distribución relativa de secuencias admisibles.

## 4. Patentes y solicitudes públicas

| Publicación | Solapamiento y límites de la comparación |
|---|---|
| [WO2018102204A1](https://patents.google.com/patent/WO2018102204A1/en), 07/06/2018 | Reivindicaciones 1–3 y 6–7. Representaciones de distinta longitud para elementos del vocabulario y uso en la predicción. Cambia la dimensión de los vectores. |
| [US12792960B2](https://patents.google.com/patent/US12792960B2/en), 10/11/2026 | Reivindicaciones 1, 4 y 5. Aprende puntuaciones de importancia y separa filas en tablas con y sin comprimir. Es el antecedente patentario más directo. La regla estudiada aquí se calcula a partir de bytes sin ese aprendizaje iterativo. |
| [CN114943338B](https://patents.google.com/patent/CN114943338B/en), 04/11/2025 | Reivindicación 1. Agrupa según frecuencia de acceso y asigna precisión por entropía de tabla en un acelerador de recomendación. Cambian la aplicación y la granularidad. |
| [US20250165711A1](https://patents.google.com/patent/US20250165711A1/en), 22/05/2025 | Reivindicaciones 1–2. Reduce o anula probabilidades incompatibles mediante una máscara dependiente del prefijo y una gramática. Opera en inferencia. |
| [KR20250154267A](https://patents.google.com/patent/KR20250154267A/en), 28/10/2025 | Describe un tokenizador para coreano y descomposición en bytes cuando falta una entrada. La ficha menciona una concesión posterior, KR103037537B1. Aquí se revisó el texto publicado de la solicitud. |

Se han resumido aspectos técnicos concretos. Las fechas corresponden a publicaciones. El estudio selectivo de bases públicas, con algunas traducciones automáticas, no acredita prioridad jurídica, patentabilidad ni libertad de explotación.

## 5. Qué exigir al experimento

1. **Atribución.** Comparar referencia, modelo comprimido sin protección, entrada sola, salida sola y ambas. Añadir la dirección inversa, el mismo número de filas aleatorias, filas emparejadas por frecuencia real y un selector por sensibilidad calibrada. Emparejar por tramos de rango solo aproxima el control por frecuencia.
2. **Presupuesto.** Comparar con el mismo límite de bytes y publicar los tamaños exactos. Incluir índices, parches, tablas, escalas y cabeceras. En una tabla de 2.048 componentes, añadir 484 filas completas en FP16 cuesta 1.982.464 bytes antes de índices. Si sustituyen filas ya almacenadas, calcular el incremento neto.
3. **Prueba independiente.** Si el fallo se descubrió en el conjunto de prueba, tratar ese resultado como exploratorio. Reservar documentos nuevos en varias escrituras, con acentos, caracteres de tres y cuatro bytes y suficiente número de fronteras. Comparar por idioma, documento, frecuencia, posición dentro del carácter y número de bytes pendientes. Informar tamaños de muestra e intervalos pareados por documento.
4. **Criterio de éxito.** Medir sin máscara la pérdida global, la pérdida por frontera, la masa inadmisible y la validez de generaciones completas. Separar truncamientos de secuencias mal formadas. Añadir tareas multilingües y un control con máscara aplicado por igual a ambas versiones. Si mejora solo el subconjunto seleccionado, limitar la conclusión a ese subconjunto.
