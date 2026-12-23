# Órbitas 10 · Antecedentes científicos y de patente

Revisión documental dirigida del 20 de diciembre de 2026. Alcance internacional para antecedentes, con atención a Francia y la vía europea para una posible solicitud. Este análisis técnico es preliminar. Tanto la patentabilidad como la libertad de explotación requieren estudiar reivindicaciones concretas, territorios y expedientes actualizados.

**Conclusión.** Existen antecedentes muy próximos para las cuatro operaciones consideradas. LoaQ y WaterSIC incluyen el error de la conexión residual en la salida que intentan reconstruir. SAES-SVD obtiene una solución de rango reducido que compensa errores acumulados. QERA calcula correcciones de rango reducido para pesos cuantizados. Hay solicitudes de patente sobre compensación con matrices, cuantización vectorial y selección del nivel de compresión por coste. Sería difícil defender como descubrimiento cualquiera de esas ideas generales. Queda por investigar si una implementación concreta logra una mejora reproducible frente a esos métodos con los mismos bytes y recursos de inferencia.

## 1. Qué se corrige realmente

Llamamos profesor al modelo original y estudiante al comprimido. Para una proyección lineal con suma residual, las columnas de cada matriz representan las mismas posiciones de calibración. El profesor produce \(Y_t=S_t+WX_t\), el estudiante produce \(Y_q=S_q+QX_q\). La resta se descompone exactamente como

\[
Y_t-Y_q=(W-Q)X_q+W(X_t-X_q)+(S_t-S_q).
\]

El primer sumando es el error local de los pesos a entrada fija. El segundo recoge el cambio en las activaciones que alimentan la proyección. El tercero recoge el desajuste que entra por la conexión de salto. Esta identidad explica por qué medir solo la reconstrucción de pesos no basta para atribuir una mejora. Si se evalúa tras una normalización o una no linealidad hay que medir la salida de esa operación directamente.

| Antecedente | Qué demuestra o propone | Comparación que conviene hacer |
|---|---|---|
| [GPTAQ, 2025](https://arxiv.org/abs/2504.02692), [Qronos, 2025](https://arxiv.org/abs/2505.11695) y [QEP, 2025](https://arxiv.org/abs/2504.09629) | Comparan la ejecución comprimida con la de referencia para corregir en capas posteriores errores ya acumulados. GPTAQ deriva una solución para calibración asimétrica. | Mantener la misma entrada del estudiante y variar únicamente el objetivo. Comparar la reconstrucción local con la salida lineal del profesor. |
| [LoaQ, §4.2 y algoritmo 1](https://arxiv.org/pdf/2509.06297), 2025, revisión de 2026 | Incorpora explícitamente la diferencia entre estados de la conexión de salto y el cambio en las entradas. Modula las contribuciones y ajusta los pesos de salida antes de cuantizarlos. | Es el control más directo para comprobar el valor de aprender del estado residual del profesor. Separar el efecto del objetivo, el momento del ajuste y el coste de guardarlo. |
| [WaterSIC, ecuaciones 15–18 y apéndices](https://arxiv.org/pdf/2603.04956), 2026 | Combina reparto de tasa por columna, compensación sucesiva, corrección de la deriva de activaciones y del estado residual en proyecciones de salida. Sus ablaciones distinguen ambos tipos de corrección. | Contrastar el sistema completo a tasa efectiva comparable. Una comparación exclusiva con GPTQ deja sin aislar el aporte de la redistribución. |
| [LQER, ICML 2024](https://proceedings.mlr.press/v235/zhang24j.html) y [QERA, ICLR 2025](https://proceedings.iclr.cc/paper_files/paper/2025/hash/21718991f6acf19a42376b5c7a8668c5-Abstract-Conference.html) | Reconstruyen mediante factores de bajo rango el error inducido por cuantizar los pesos. QERA proporciona una solución analítica orientada al error en activaciones. | Comparar a igual rango, representación de los factores y espacio total. Sustituir solo el objetivo local por el error observado tras la suma residual. |
| [SAES-SVD, ICLR 2026](https://openreview.net/pdf?id=KMAYsQO8pU) · [versión arXiv](https://arxiv.org/abs/2602.03051) | Combina reconstrucción local y compensación acumulada frente al modelo completo. Obtiene una solución cerrada de rango reducido mediante momentos de segundo orden y adapta la ponderación. | Comprime la propia capa por factorización. La distinción relevante es si se aproxima toda la matriz o se codifica una corrección sobre una base cuantizada. El principio de compensar error acumulado mediante rango limitado ya está documentado. |
| [QuIP#, §§4.1–4.2](https://arxiv.org/pdf/2402.04396) y [AQLM, §3.4](https://arxiv.org/abs/2401.06118), 2024 | QuIP# combina un diccionario vectorial finito basado en la red \(E_8\) con compensación por bloques. AQLM usa varios diccionarios aditivos y ajuste conjunto dentro del bloque del transformador. | Separar cuánto aporta el diccionario, cuánto la propagación de error entre pesos y cuánto la compensación entre capas. Medir índices, escalas y diccionarios realmente almacenados. |

## 2. Qué permite demostrar la regresión

La [regresión regularizada de rango reducido de Mukherjee y Zhu, 2011](https://pmc.ncbi.nlm.nih.gov/articles/PMC3444519/) aporta el precedente estadístico. Sean \(X\in\mathbb R^{d\times n}\) características fijas del estudiante, \(R\in\mathbb R^{m\times n}\) el error que se desea corregir y \(\lambda>0\). Consideremos la corrección lineal \(\Delta X\) con rango de \(\Delta\) a lo sumo \(r\). Definimos

\[
J(\Delta)=n^{-1}\|R-\Delta X\|_F^2+\lambda\|\Delta\|_F^2,\quad
H=XX^\top/n+\lambda I,\quad B=RX^\top/n.
\]

Como \(H\) es definida positiva, completar cuadrados da

\[
J(\Delta)=J(0)-\|BH^{-1/2}\|_F^2+
\|\Delta H^{1/2}-BH^{-1/2}\|_F^2.
\]

Multiplicar por \(H^{1/2}\) preserva el rango. Por el teorema de Eckart–Young–Mirsky, si \([A]_r\) denota una truncación de la descomposición en valores singulares,

\[
\Delta_*=[BH^{-1/2}]_rH^{-1/2},\qquad
J(0)-J(\Delta_*)=\sum_{i=1}^{r}\sigma_i^2(BH^{-1/2}).
\]

Esta es una garantía exacta para la regresión continua sobre las muestras fijadas. Permite calcular una referencia ideal y localizar lo perdido al codificar los factores. No garantiza una mejora en texto nuevo, en la perplejidad final ni después de redondear, fusionar o cambiar una capa precedente. Para conservar una garantía local tras la codificación, evaluar de nuevo los candidatos decodificados e incluir la corrección nula entre las opciones admisibles.

Dos factores densos a \(b\) bits por elemento consumen \(br(d+m)\) bits antes de escalas, cabeceras y alineación. La ganancia del siguiente valor singular por byte puede orientar una selección. Con costes discretos desiguales o interacciones entre bloques, elegir siempre el mayor cociente carece de garantía de optimalidad global. Una mochila de elección múltiple resuelve exactamente el problema tabulado si costes y pérdidas son aditivos y cada opción permanece fija. Los estados de un transformador cambian al modificar capas anteriores. Hay que volver a ejecutar el modelo resultante.

## 3. Solicitudes de patente próximas

Las fechas indican **publicación**. Se revisó el texto publicado mediante Google Patents, incluida la traducción automática inglesa para China. Las letras A y A1 identifican aquí publicaciones de solicitudes. Las reivindicaciones pueden cambiar durante la tramitación.

| Publicación | Elementos que merecen cotejo |
|---|---|
| [US20260044735A1](https://patents.google.com/patent/US20260044735A1/en), NVIDIA, 12/02/2026, relacionada con [WO2026036256A1](https://patents.google.com/patent/WO2026036256A1/en), 19/02/2026 | La reivindicación estadounidense 1 describe un procesador que utiliza matrices de compensación basadas en activaciones para descomprimir redes cuantizadas. La 4 detalla el error entre salidas de multiplicaciones matriciales, su descomposición en valores singulares y dos factores que corrigen los pesos después de la descuantización. Es esencial comprobar si el decodificador utiliza matrices adicionales o si toda la modificación se consume al codificar. La reivindicación 1 tiene una redacción más amplia que la 4. |
| [CN122414276A](https://patents.google.com/patent/CN122414276A/en), Universidad de Shandong, 17/07/2026 | Reivindicaciones 1–3 y 7. Agrupa capas en ventanas atendiendo a similitud y valores atípicos, transforma los pesos por canal y aprende matrices de bajo rango en capas lineales de la ventana para reconstruir su salida. La 7 añade un ajuste independiente de la última capa en función del error acumulado procedente de las anteriores. Es especialmente cercana a la compensación de varios bloques. Cotejar cómo se delimitan los grupos y si la actualización es conjunta o secuencial. |
| [WO2025165452A1](https://patents.google.com/patent/WO2025165452A1/en), Qualcomm, 07/08/2025 | Reivindicaciones 1–3, 7–8 y 15. Relaciona tasa con diccionario, dimensión y agrupación. Incluye cuantización por varias columnas, distancias ponderadas por información de la hessiana y actualización por error. La descripción, párrafos 92–93, explica la selección del centroide en función del error de salida. |
| [EP4835741A1](https://patents.google.com/patent/EP4835741A1/en), NXP, 04/11/2026, y [US20260350378A1](https://patents.google.com/patent/US20260350378A1/en), 05/11/2026 | La reivindicación europea 1 considera múltiples métodos y ratios por capa, costes, pérdidas y un objetivo global. La descripción estadounidense incluye una mochila de elección múltiple. Importa distinguir el reparto de bits dentro de un único método de una selección conjunta de métodos y niveles por capa. |

**Cobertura y límites.** Se buscaron términos publicados sobre cuantización, compensación de error, reconstrucción de salidas, matrices de rango reducido y políticas de compresión. Se intentó contrastar fichas en [Espacenet](https://worldwide.espacenet.com/publicationDetails/biblio?CC=EP&FT=D&KC=A1&NR=4835741A1), [Registro Europeo](https://register.epo.org/espacenet/application?number=EP25173785), [PATENTSCOPE de la OMPI](https://patentscope.wipo.int/search/en/WO2026036256), [USPTO Patent Center](https://patentcenter.uspto.gov/applications/18957452) y [USPTO Public Search](https://ppubs.uspto.gov/pubwebapp/). Esos accesos no devolvieron expedientes legibles en esta revisión. Las fechas y reivindicaciones proceden de Google Patents. Queda sin verificar el estado procesal, las modificaciones, la entrada en fases nacionales y la vigencia en cada territorio. Una publicación puede constituir antecedente aunque no genere un derecho en Francia. Pueden existir solicitudes anteriores todavía confidenciales.

## 4. Francia y Europa

- **Materia técnica.** El [INPI francés](https://www.inpi.fr/realiser-demarches/propriete-intellectuelle/cas-particulier-logiciels) explica la exclusión del programa de ordenador como tal. Las directrices 2026 de la OEP sobre [métodos matemáticos](https://www.epo.org/en/legal/guidelines-epc/2026/g_ii_3_3.html) y [aprendizaje automático](https://www.epo.org/en/legal/guidelines-epc/2026/g_ii_3_3_1.html) contemplan la codificación para almacenamiento o transmisión eficientes y la adaptación a características técnicas del sistema. Aplicarlo a pesos de IA requiere justificar la relación causal entre las operaciones y un efecto técnico concreto. La eficiencia matemática por sí sola resulta insuficiente.
- **Novedad y actividad inventiva.** El [artículo 54 del CPE](https://www.epo.org/en/legal/epc/2020/a54.html) y el [artículo 56](https://www.epo.org/en/legal/epc/2020/a56.html) exigen análisis distintos. Conviene preparar una tabla de elementos frente a cada documento individual y otra que examine si combinar las enseñanzas habría resultado evidente para una persona experta. La falta de una coincidencia textual exacta no acredita novedad.
- **Antes de publicar.** El [INPI advierte sobre la divulgación propia](https://www.inpi.fr/realiser-demarches/propriete-intellectuelle/criteres-de-brevetabilite). Si se quiere conservar la opción de patentar, mantener en privado el informe, el código y cualquier demostración habilitante hasta revisar el depósito y la autorización de divulgación que corresponda. Documentar las contribuciones inventivas de personas físicas según la [OEP, A‑III 5.1](https://www.epo.org/en/legal/guidelines-epc/2026/a_iii_5_1.html).
- **Vía francesa.** La [solicitud provisional del INPI](https://www.inpi.fr/realiser-demarches/propriete-intellectuelle/demande-provisoire-de-brevet) da 12 meses para regularizarla. La descripción inicial debe ser suficiente porque la regularización no permite añadir información técnica nueva. Para solicitantes con residencia o establecimiento principal en Francia, consultar las [reglas de presentación europea por el INPI](https://www.epo.org/en/legal/national-law/2024/ii/fr.html), incluida la excepción por prioridad francesa anterior. Confirmar con un profesional de propiedad industrial los requisitos aplicables antes de divulgar o presentar en otro país.

## 5. Prueba que ayudaría a decidir

1. Fijar modelo, muestras, partición de evaluación, recursos de calibración y presupuesto total. Comparar cuantización sola, corrección local, corrección con entradas del estudiante y salida lineal del profesor, y corrección tras la suma residual. Repetir con rango fijo y redistribuido.
2. Comparar a igual tamaño del archivo decodificable. Si se parte de 16 bits por parámetro, reducir a un cuarto exige como máximo 4 bits medios **incluido todo lo necesario para reconstruirlo**, bajo la hipótesis de que el original consiste en esos pesos sin otros costes. Medir memoria máxima y tráfico de memoria por separado. Descomprimir por completo a 16 bits puede anular el ahorro de memoria en ejecución.
3. Evaluar la variación de pérdida por token y perplejidad, tareas y dominios reservados, varias calibraciones e intervalos pareados por documento. Medir tiempo de carga y generación en el mismo equipo. Comunicar también los retrocesos.
4. Si persiste una ventaja, documentar qué cambio de codificación o ejecución la causa y comprobarlo suprimiendo ese cambio. Una mejora reproducible o un resultado negativo bien aislado pueden justificar un artículo. Decidir sobre una solicitud requiere además el análisis de reivindicaciones y efecto técnico indicado arriba.
