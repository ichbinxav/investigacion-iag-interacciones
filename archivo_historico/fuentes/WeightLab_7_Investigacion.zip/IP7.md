# WeightLab 7 · Antecedentes y alcance de la contribución

Revisión de publicaciones y patentes públicas al 20 de diciembre de 2026. La comparación distingue la investigación sobre Pythia de las pruebas de codificación y de las propuestas de diccionarios. Las citas de preprints remiten a versiones públicas que pueden cambiar. Las fechas de patentes corresponden a publicaciones, sin inferir su prioridad o vigencia.

## 1. Resultado de la búsqueda

**La línea que merece aislarse experimentalmente es la corrección conjunta de dos ramas de salida paralelas con el coste de almacenamiento ya fijado.** Existen métodos de regresión afín por canal, compensación del error de capas previas, ajuste de escalas y selección discreta. En las fuentes examinadas no identifiqué una descripción inequívoca que reúna, para esas dos ramas, la regresión del residuo acumulado del profesor, el reajuste de tres campos ya presentes y la aceptación por canal tras redondeo. La ausencia de una coincidencia en esta muestra deja abierta la cuestión de novedad.

[GPT-NeoX-20B, §2.1.2](https://arxiv.org/pdf/2204.06745) describe el cálculo paralelo de atención y MLP. Las configuraciones de [Pythia-70M](https://huggingface.co/EleutherAI/pythia-70m/blob/main/config.json) y [Pythia-1B](https://huggingface.co/EleutherAI/pythia-1b/blob/main/config.json) activan esa opción. Al cambiar las escalas finales de ambas ramas, sus entradas al mismo bloque permanecen fijas. En un bloque secuencial, cambiar la atención modifica la entrada del MLP. Allí haría falta recalcular la segunda rama o cuantificar el error de aproximación.

### Antecedentes directos de la calibración

| Trabajo y pasaje | Qué comparte | Diferencia que conviene comprobar |
|---|---|---|
| [QwT-v2, §§3.3–3.4, ecs. 3–5](https://arxiv.org/html/2505.20932v1) | Regresión afín por canal entre las salidas original y cuantizada, con integración en la inferencia. | Una sola señal explicativa frente a dos ramas. Aplicar una ganancia a toda la salida modifica también el camino identidad. Aplicarla a la suma de ramas permite un control más próximo. |
| [LoaQ, §4.2, ecs. 11–12](https://arxiv.org/pdf/2509.06297) | Incluye el error acumulado del camino residual en el objetivo de reconstrucción. | Ajusta pesos de la proyección de un subbloque antes de cuantizar con GPTQ. Evalúese por separado la ventaja de corregir las dos ramas con índices congelados. |
| [WaterSIC, ecs. 15 y 18](https://arxiv.org/pdf/2603.04956) y [actas de ICML](https://proceedings.mlr.press/v306/lifar26a.html) | Compensa la desviación del flujo residual y usa regularización y factores diagonales por filas y columnas. | El ajuste condicional de factores es un antecedente cercano. La estructura específica que interesa aquí es la covarianza entre las dos contribuciones de salida del mismo canal. |
| [GPTAQ](https://arxiv.org/abs/2504.02692) y [Qronos](https://arxiv.org/abs/2505.11695) | Usan información de la red original y de la trayectoria cuantizada para corregir errores previos. | Modifican la optimización de los pesos durante la cuantización. La corrección posterior con los códigos fijados admite otra comparación de coste. |
| [BRECQ](https://arxiv.org/abs/2102.05426), [CBQ](https://arxiv.org/abs/2312.07950) y [LPCD](https://arxiv.org/abs/2512.01546) | Amplían la reconstrucción desde una sola capa hacia bloques u otros submódulos. | Usar una salida de bloque como objetivo ya tiene precedentes. Medir resolución, memoria y tiempo frente a las alternativas más flexibles. |
| [Cross-Layer Error Compensation](https://arxiv.org/abs/2607.14630) | Propaga el residuo entre capas mediante diferencias finitas y ajusta estadísticas, códigos y escalas. | El reajuste restringido a campos existentes con códigos fijos tiene menor libertad. |
| [Bias correction](https://arxiv.org/abs/1906.03193), [BC](https://arxiv.org/abs/2404.01892) y [TAME](https://arxiv.org/abs/2612.18973) | Corrección de sesgos de salida y, en TAME, regresión regularizada de ganancias y sesgos para GEMM aproximada. | Separar cuánto aporta la media y cuánto queda para cada rama. TAME trata errores de hardware de cálculo aproximado. |

### Qué se puede demostrar localmente

Sea \(E\) la salida del bloque original menos la salida del bloque cuantizado en su trayectoria de calibración. Sean \(A,B\) las contribuciones de atención y MLP de un canal, excluidos los sesgos. Las medias y covarianzas se toman sobre los tokens de calibración. El cambio relativo de cada escala es \(u,v\) y el incremento de un sesgo es \(w\). Con la regularización implementada, el objetivo es

\[
J=\overline{(E-uA-vB-w)^2}+
(0.25\operatorname{Var} A+\epsilon)u^2+
(0.25\operatorname{Var} B+\epsilon)v^2,\qquad \epsilon=10^{-10}.
\]

Al minimizar en \(w\) se obtiene \(w^*=\bar E-u\bar A-v\bar B\). Escribamos \(P=1.25\operatorname{Var} A+\epsilon\), \(Q=1.25\operatorname{Var} B+\epsilon\), \(C=\operatorname{Cov}(A,B)\),

\[
H=\begin{pmatrix}P&C\\ C&Q\end{pmatrix},\qquad
g=\begin{pmatrix}\operatorname{Cov}(A,E)\\ \operatorname{Cov}(B,E)\end{pmatrix}.
\]

Por Cauchy–Schwarz y la regularización positiva, \(H\) es definida positiva. Con \(z=(u,v)^T\), el objetivo perfilado es \(\operatorname{Var}E-2g^Tz+z^THz\). Su mínimo se alcanza en \(z^*=H^{-1}g\). Para una ganancia común, \(u=v=t\), se obtiene \(t^*=(g_1+g_2)/(P+Q+2C)\). Al restar los mínimos y sustituir \(g=Hz^*\),

\[
J^*_{\mathrm{común}}-J^*_{\mathrm{dos}}
=g^TH^{-1}g-\frac{(g_1+g_2)^2}{P+Q+2C}
=\frac{\det H}{P+Q+2C}(u^*-v^*)^2\geq 0.
\]

Esta identidad de mínimos cuadrados indica cuándo dos ganancias aportan capacidad adicional. El término se anula si coinciden. Es una explicación del control experimental en el problema continuo. La identidad por sí sola tiene escaso valor como reivindicación de originalidad.

La implementación limita cada dirección a ±0,4, ensaya pasos de 0,25, 0,5, 0,75 y 1, redondea los campos a FP16 e incluye la opción original. Conserva el candidato con menor objetivo y revierte canales si sube su error cuadrático sin penalizar en la simulación local. Así, con valores finitos, el error observado de esa simulación queda acotado por el original para la misma entrada. La selección discreta conjunta y el control de ganancia común exploran conjuntos distintos. Para garantizar dominancia local sobre ese control habría que incluir también sus candidatos y comparar la misma métrica. Hace falta verificar aparte el cálculo tras decodificar el fichero, los siguientes bloques, la pérdida en texto independiente y otras arquitecturas.

Sobrescribir escalas y sesgos de longitud fija conserva exactamente los bytes si los índices, las cabeceras y los demás campos permanecen iguales. Si el despliegue necesita un parche separado debe contarse. Al recodificar metadatos de longitud variable hay que medir otra vez. La prueba local por sí sola no acredita una reducción de 100 GB a 25 GB.

## 2. Ganancias, tasas y diccionarios

| Variante | Solapamiento verificado | Consecuencia |
|---|---|---|
| Corrección de media y varianza | [Banner et al., NeurIPS 2019, ecs. 12–13](https://proceedings.neurips.cc/paper/2019/file/c0a62e133894cdce435bcb4a5df1db2d-Paper.pdf) ajustan la media y el cociente de normas centradas de pesos por canal. [KBVQ-MoE, §4.2 y tabla 15](https://openreview.net/pdf?id=veFs5UfYq9) ajusta media y varianza de salidas tras cuantización vectorial. | Igualar normas sin centrar conserva el segundo momento. Solo equivale a igualar varianzas bajo condiciones adicionales sobre las medias. |
| Retículas y ganancia por fila | [EntroPack, §3.5, ec. 13](https://arxiv.org/abs/2609.34185) combina E8, presupuesto de tasa, rANS y proyección escalar por fila con códigos fijos. [Leech Lattice Vector Quantization, apéndice I, ec. 17](https://arxiv.org/pdf/2603.11021) iguala normas por fila de bloque en Spherical GPTQ. | Comparar a bytes idénticos y distinguir si la ganancia interviene antes de realimentar el error o después de fijar los códigos. |
| Tasa por grupos | [GLVQ](https://papers.neurips.cc/paper_files/paper/2025/hash/a0183ad2088503d707669e1d222bc8c4-Abstract-Conference.html) cambia generadores por grupo. [HyperQuant](https://arxiv.org/abs/2606.23406) usa transformadas por teselas, E8 y codificación Rice. | Medir el flujo completo, incluidos identificadores de modo, tablas, alineación y parámetros auxiliares. |
| Interpolación según los datos | [CoreQ, apéndices A.1–2](https://arxiv.org/pdf/2602.05902) interpola objetivos según la energía explicable. [MARR](https://arxiv.org/abs/2605.17997) ajusta el residuo por módulo con realimentación. [PiSO](https://arxiv.org/abs/2606.10890) y [SchurQuant](https://arxiv.org/abs/2608.15567) optimizan escalas de cuantización. | El ingrediente potencialmente diferenciador sería el criterio particular para escoger el ajuste y su ventaja generalizable. |
| Diccionario residual | [QuIP#, p. 6](https://arxiv.org/pdf/2402.04396) reutiliza E8P en cuantización residual. [VPTQ](https://arxiv.org/pdf/2409.17066) aprende centroides residuales. [AQLM](https://arxiv.org/abs/2401.06118) combina varios diccionarios aditivos. | Separar el efecto del segundo código del aprendizaje y de compartir sus entradas. |
| Compartición entre capas | [Share Your Attention](https://arxiv.org/abs/2508.04581) comparte diccionarios de atención. [DictLLM](https://arxiv.org/abs/2611.08082) combina diccionarios compartidos y coeficientes dispersos. | Comparar diccionarios de residuos por capa, por tipo de proyección y globales, cobrando tablas, índices y escalas. |

Otro antecedente especialmente próximo es [Fix the Code, Tune the Gain, lema 1](https://arxiv.org/abs/2612.17676), sobre recuperación mediante vectores. Para una dirección unitaria fijada, longitud original \(r\) y coseno \(0<c<1\), su familia \(g(\lambda)=rc/[c^2+\lambda(1-c^2)]\) contiene tanto la proyección \(rc\) como la norma \(r\), al elegir respectivamente \(\lambda=1\) y \(\lambda=c/(1+c)\). Una interpolación escalar entre ambos valores pertenece a esa familia para algún parámetro dependiente del vector. Su aplicación original difiere de la cuantización de pesos de un modelo de lenguaje.

## 3. Patentes y solicitudes publicadas

Se revisaron las reivindicaciones indicadas como referencias técnicas. Una reivindicación incorpora condiciones adicionales que se omiten en este resumen. Las traducciones automáticas y las bases agregadas requieren contraste con los registros oficiales de cada jurisdicción.

| Documento y fecha de publicación | Pasaje y solapamiento técnico |
|---|---|
| [US11604987B2](https://patents.google.com/patent/US11604987B2/en), 14/03/2023 | Reiv. 1. Compensación del error de salida esperado mediante el sesgo en un procesador con restricciones. |
| [CN118608793A](https://patents.google.com/patent/CN118608793A/en), 06/09/2024 | Reiv. 1–2. Vectores de corrección por capa derivados de salidas originales y cuantizadas en calibración. |
| [KR20230089555A](https://patents.google.com/patent/KR20230089555A/en), 20/06/2023 | Reiv. 1, 4 y 5. Corrección con medias y desviaciones de parámetros. La ficha menciona KR103024155B1 de 28/09/2026. No se verificó aquí el texto concedido. |
| [US12792869B2](https://patents.justia.com/patent/12792869), 10/11/2026 | Reiv. 1 y 5–7. Selección de modos y ejes de cuantización con pérdida de salida y dependencia de la salida cuantizada anterior. |
| [EP4835741A1](https://patents.google.com/patent/EP4835741A1/en), 04/11/2026 y [US20260350378A1](https://patents.google.com/patent/US20260350378A1/en), 05/11/2026 | Reiv. europeas 1, 5 y 7 y estadounidenses 16, 20 y 22. Métodos o tasas por capa bajo objetivo global. La descripción estadounidense considera mochila de elección múltiple. |
| [WO2025165452A1](https://patents.google.com/patent/WO2025165452A1/en), 07/08/2025 y [US20260111732A1](https://patents.google.com/patent/US20260111732A1/en), 23/04/2026 | Reiv. 1–3 y 6 del primer documento y 1 del segundo. Ratios y cuantización vectorial por grupos, selección de diccionarios, escalas e índices. |
| [US11321609B2](https://patents.google.com/patent/US11321609B2/en), 03/05/2022 y [CN114781639A](https://patents.google.com/patent/CN114781639A/en), 22/07/2022 | Reiv. 1 de ambos. Agrupación de pesos multicapa ponderada por Hessiana o diccionario común con poda y reentrenamiento. |
| [US20230104491A1](https://patents.google.com/patent/US20230104491A1/en), 06/04/2023 y [US12725022B2](https://patents.google.com/patent/US12725022B2/en), 01/09/2026 | Reiv. 1 de ambos. Diccionario compartido en atención y, en el segundo documento, cuantización recursiva del error con restricciones de latencia y pérdida. |

La búsqueda es selectiva y puede omitir documentos sin indexar o todavía inéditos. No establece patentabilidad, vigencia ni libertad de explotación. Si se estudia protección en Europa, conviene valorar la divulgación antes de publicar conforme al [art. 54 del Convenio sobre la Patente Europea](https://www.epo.org/en/legal/epc/2020/a54.html) y revisar las [directrices sobre programas informáticos](https://www.epo.org/en/legal/guidelines-epc/2026/g_ii_3_6.html).

## 4. Prueba que justificaría una publicación

1. Congelar la codificación y comparar, con la misma muestra y la misma rejilla de pasos, el original cuantizado, solo sesgo, ganancia común de ambas ramas, ajuste diagonal y ajuste conjunto. Añadir una regresión afín de toda la salida como control de calidad aunque requiera otro formato.
2. Separar mediante ablación el efecto de usar el profesor completo frente a pasar por el bloque original la entrada ya cuantizada. Así se identifica el valor de corregir el error acumulado.
3. Medir con el fichero final recargado los bytes, coste de calibración y latencia. Publicar diferencias pareadas de pérdida por documento, intervalos de confianza, perplejidad, tareas y resultados en varios tamaños y corpus. Fijar antes de la prueba el margen de pérdida aceptable.
4. Si el ajuste conjunto no supera a la ganancia común y al ajuste diagonal de forma reproducible, limitar la conclusión al mejor control observado. Una reducción local del error no basta para justificar una ventaja práctica ni una reivindicación amplia de novedad.
