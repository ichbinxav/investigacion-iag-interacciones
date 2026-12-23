# Órbitas 11 · Antecedentes y propiedad industrial

Revisión documental dirigida del 20 de diciembre de 2026. **GLQ es el antecedente práctico más cercano.** Ya documenta cuantización E8, realimentación de error y asignación mixta por sensibilidad para tasas fraccionarias en el intervalo estudiado. La documentación disponible no respalda una reivindicación de novedad tan amplia. Queda por aislar qué decisión específica mejora la frontera de tamaño y calidad.

## Matriz de comparación

| Fuente pública | Qué anticipa | Diferencia que hay que comprobar |
|---|---|---|
| [QuIP#, ICML 2024](https://arxiv.org/pdf/2402.04396), §§4.1–4.3 | Rotación de Hadamard, realimentación por bloques BlockLDLQ y diccionario E8P de 2 bits. Añade etapas residuales para 3 y 4 bits. | Aislar el efecto de variar la tasa manteniendo el mismo diccionario y la misma propagación. |
| [GLQ 0.8.44](https://pypi.org/project/glq/0.8.44/) y [guía de precisión mixta](https://github.com/cnygaard/glq/blob/main/examples/quantize_mixed_precision.md) | Diccionarios e8p o e8_shell, LDLQ y dos pasadas. Estima la reducción de error ponderado por la hessiana por bit adicional y eleva la precisión por capa. Propone medias de 2,5–3 y 3,5 bits mezclando tasas enteras. | Comparar a iguales bytes la unidad de reparto y la medida de importancia. La guía describe software público. Sus resultados de calidad no se reprodujeron aquí. |
| [Radio, ICML 2025](https://proceedings.mlr.press/v267/young25b.html) y [algoritmo 1](https://arxiv.org/pdf/2505.03031) | Optimización de tasa y distorsión para un tamaño o calidad deseados. Usa sensibilidad y dispersión del peso. El algoritmo publicado recibe una tasa objetivo. | Distinguir la distorsión modelada de una cota sobre la pérdida medida del modelo decodificado. |
| [WaterSIC, ICML 2026](https://proceedings.mlr.press/v306/lifar26a.html) y [PolyQ, §§3.1–3.2](https://arxiv.org/html/2607.14618v1) | WaterSIC asigna tasas por columna y compensa sucesivamente. PolyQ pondera el error por la energía de las activaciones y prioriza la ganancia marginal por bit. | La garantía teórica de WaterSIC concierne a la capa lineal bajo sus hipótesis. No certifica una perplejidad final. |
| [GAMMA, §3 y figura 3](https://arxiv.org/html/2605.18475v1) | Reutiliza preferencias aprendidas y resuelve una asignación entera para diferentes presupuestos entre 2 y 4 bits. | Su presupuesto abarca siete proyecciones por bloque. Contrastar con el archivo que también contiene vocabulario y metadatos. |
| [EntroPack, apéndice A y tabla 9](https://arxiv.org/html/2609.34185v2) | Red E8, tasas fraccionarias y codificación entrópica. Cuenta tablas, escalas y metadatos de decodificación. | Excluye expresamente las matrices de entrada y salida del vocabulario en las pruebas de lenguaje. |
| [Informe técnico en rStation, 21/11/2026](https://rstation.ai/problems/post_training_quantization/papers/9) | Optimiza por bytes el reparto entre cuerpo y vocabulario, con sensibilidad de Fisher, BlockLDLQ y códigos BW16. | Precedente para el cómputo conjunto. La exactitud de la mochila se limita al criterio aproximado. Resultados sin verificación independiente en esta revisión. |

## Documentos de patente

Fechas de publicación de los documentos citados. Se distinguen las solicitudes A1 de las concesiones B2. El análisis compara elementos técnicos y deja abierta la cobertura jurídica.

| Documento | Elementos relevantes y límites |
|---|---|
| [US12205011B2](https://patents.justia.com/patent/12205011), 21/01/2025, reivindicación 19, y [solicitud](https://patents.google.com/patent/US20230385645A1/en) | Al caer la precisión bajo un umbral, aumenta los bits de la capa con mayor desviación cuadrática de activaciones. La secuencia de elevar capas difiere de comparar archivos completos ya construidos. |
| [US20240004952A1](https://patents.google.com/patent/US20240004952A1/en), MediaTek, 04/01/2024, reivindicaciones 1–3 y 6 | Sensibilidad de grupos, programación entera bajo restricciones y reducción de bits con un criterio de precisión. El texto se refiere a convoluciones agrupadas para una plataforma concreta. |
| [WO2025165452A1](https://patents.google.com/patent/WO2025165452A1/en), Qualcomm, 07/08/2025, reivindicaciones 1–3, 7–8 y 15–16 | Tasa vinculada a diccionario, dimensión y grupos. Incluye asignación de centroides por error de salida, hessiana y actualización de pesos pendientes. Cotejar el recorrido por columnas y el uso de diccionarios fijos. |
| [EP4835741A1](https://patents.google.com/patent/EP4835741A1/en), NXP, 04/11/2026, reivindicaciones 1, 2, 5 y 7 | Evalúa varios métodos y ratios por capa, costes y pérdidas para un ratio global. Interesa distinguir la elección entre varios métodos del barrido de tasas de un solo codificador. |

**Cobertura.** Se examinaron textos en Google Patents y la concesión estadounidense en Justia. Las consultas en [Espacenet](https://worldwide.espacenet.com/publicationDetails/biblio?CC=EP&FT=D&KC=A1&NR=4835741A1), [Registro Europeo](https://register.epo.org/espacenet/application?number=EP25173785), [PATENTSCOPE](https://patentscope.wipo.int/search/en/WO2025165452) y [USPTO](https://ppubs.uspto.gov/dirsearch-public/print/downloadPdf/12205011) no dieron expedientes legibles para confirmar enmiendas, fases nacionales ni vigencia. Según la [OMPI](https://www.wipo.int/en/web/pct-system/faqs/faqs), la concesión tras una solicitud PCT corresponde a oficinas nacionales o regionales. Un documento extranjero puede contar como antecedente sin conferir derechos en Francia. Esta revisión no establece libertad de explotación.

## Qué se puede demostrar y publicar

Para candidatos efectivamente evaluados \(C\), bytes totales \(B(c)\) y aumento de pérdida por token \(\Delta L(c)\), el mínimo observado es

\[
B_{\mathrm{obs}}(\varepsilon)=\min_{c\in C:\,\Delta L(c)<\varepsilon}B(c).
\]

Si ningún candidato cumple, se informa de ello. Con el mismo texto y tokenización, un incremento relativo máximo de perplejidad \(\delta\) equivale a \(\varepsilon=\ln(1+\delta)\) para pérdidas en nats. El mínimo solo cubre la cuadrícula ensayada. No cabe descartar configuraciones intermedias ni asumir monotonía. Seleccionar en validación, confirmar con texto reservado y medir \(8B/N\) incluyendo cabeceras, tablas, escalas, correcciones y matrices compartidas una sola vez. Informar por separado del pico de memoria en ejecución.

**Francia y Europa.** El [INPI](https://www.inpi.fr/realiser-demarches/propriete-intellectuelle/cas-particulier-logiciels) exige una invención con efecto técnico y recomienda [confidencialidad antes del depósito](https://www.inpi.fr/realiser-demarches/propriete-intellectuelle/criteres-de-brevetabilite). La [OEP, G‑II 3.3](https://www.epo.org/en/legal/guidelines-epc/2026/g_ii_3_3.html), contempla la codificación y decodificación para uso eficiente del almacenamiento. Habría que vincular operaciones concretas a un ahorro técnico medido y acreditar [novedad](https://www.epo.org/en/legal/epc/2020/a54.html) y [actividad inventiva](https://www.epo.org/en/legal/epc/2020/a56.html). Si el solicitante reside o tiene su establecimiento principal en Francia, consultar la [regla de presentación europea por el INPI y su excepción por prioridad francesa](https://www.epo.org/en/legal/national-law/2024/ii/fr.html). Antes de divulgar una implementación candidata conviene revisar con un especialista la prioridad, las reivindicaciones y las autorizaciones aplicables.

## Revisión específica tras el cambio de prioridad de dos bloques

[MorphServe, apéndice B.2 y tabla 6](https://juncheng.seas.harvard.edu/papers/mlsys26-morphserve.pdf#page=16) analiza distintos órdenes de sustitución de capas y su efecto en perplejidad. [FlexQuant](https://arxiv.org/abs/2501.07139) construye una familia de modelos con distintas restricciones de almacenamiento. Esta evidencia se suma a GAMMA. Permutar el orden para invertir unos bytes en otra parte de la red tiene antecedentes conceptuales claros. No se verificó que estas fuentes describan cada detalle del formato de Órbitas.

El efecto observado a igualdad aproximada de bytes es un dato experimental de Qwen. Una futura evaluación de protección necesitaría precisar qué operación computacional específica hay que proteger, cuáles son sus diferencias de implementación, cómo se determina la prioridad en un modelo desconocido sin consultar las etiquetas de prueba y qué reducción de recursos consigue frente al procedimiento ya disponible más próximo. La elección manual de los bloques después de ver una curva no aporta aún ese procedimiento de selección.

Conviene mantener en privado el código, los registros previos y las decisiones técnicas humanas fechadas. Para una consulta profesional se dispone del esquema de codificación en math11.md, sus controles en contraste.md y supplement.md, los registros de lectura y las mediciones del informe. Evaluar contribuciones humanas y titularidad con un profesional de propiedad industrial antes de redactar reivindicaciones.
