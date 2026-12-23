# WeightLab 6 · Antecedentes científicos y patentes

**Nota técnica privada · 20 de diciembre de 2026**

## Dictamen de investigación

La contribución que merece contrastarse es **acotar la diferencia entre la KL de una cabeza de salida comprimida y la mejor KL posible dentro de un catálogo finito de bloques, con el presupuesto medido en bytes**. El interés dependerá del tamaño de esa diferencia, del tiempo necesario para obtenerla y de su utilidad en datos distintos de los de calibración. El resultado matemático se refiere a distribuciones calculadas con estados ocultos congelados. La calidad del modelo completo exige pruebas aparte.

Hay antecedentes directos para la asignación de precisión, las comparaciones de modelos por KL, la protección de subespacios principales, el centrado de la cabeza y el algoritmo abstracto de ordenación usado para las claves en WeightLab 5. La revisión no identificó un artículo que reuniera exactamente todos los pasos de la variante de salida examinada. Esa observación es insuficiente para afirmar prioridad científica, patentabilidad o libertad de operación.

## 1. Qué había antes

Las referencias con enlace a arXiv se tratan como prepublicaciones salvo cuando se indica la conferencia. Las comparaciones siguientes se refieren a los métodos descritos. Los resultados de terceros no se reprodujeron para esta nota.

| Frente | Fuente primaria | Coincidencia y diferencia que debe medir WeightLab |
|---|---|---|
| Presupuesto discreto | [Pisinger, 1995](https://www.sciencedirect.com/science/article/abs/pii/037722179500015I) y [GAMMA, 2026](https://arxiv.org/abs/2605.18475) | Elegir una alternativa por grupo bajo una restricción de capacidad es la mochila de elección múltiple. GAMMA proyecta preferencias de precisión en una asignación discreta factible con programación entera. Hay que separar el límite de bits nominales del tamaño final verificado. |
| Mezcla de formatos | [Q-Palette, NeurIPS 2025](https://arxiv.org/abs/2509.20214) y [EntroPack, 2026](https://arxiv.org/abs/2609.34185), secciones 3.5 y 3.6 y apéndice A.5 | Q-Palette combina cuantizadores escalares, vectoriales y de rejilla de estados. EntroPack combina E8, rANS, estimación de tamaño, selección de escalas por fila y recuento final con metadatos. La diferencia que se busca aquí es medir el tamaño de cada bloque ya codificado y acotar directamente el efecto conjunto sobre la distribución de salida. |
| Pérdida funcional | [CASA, 2026](https://arxiv.org/abs/2609.25916) y [SelfQuant, 2026](https://arxiv.org/abs/2611.40586) | CASA combina sensibilidad a las activaciones, mochila y búsqueda local con la pérdida final. SelfQuant exporta candidatos bajo un tope medido en bytes y evalúa su KL frente al modelo BF16. Atribuir novedad al simple uso conjunto de bytes y KL sería insostenible. |
| Vocabulario y frecuencia | [GroupReduce, NeurIPS 2018](https://papers.nips.cc/paper_files/paper/2018/hash/a2b8a85a29b2d64ad6f47275bf1360c6-Abstract.html) | Ya agrupaba palabras por frecuencia para aproximar matrices por bloques con rangos distintos. Conviene comparar la ordenación por frecuencia con una permutación fija independiente y publicar por separado los resultados de tokens raros. |
| Dirección de activaciones | [ResQ, ICML 2025](https://proceedings.mlr.press/v267/saxena25b.html) y [CoQuant, 2026](https://arxiv.org/abs/2604.26378) | ResQ reserva mayor precisión para direcciones de activaciones con gran varianza. CoQuant considera covarianzas de pesos y activaciones conjuntamente. La prueba relevante es cuánto gana la proyección a igual coste total frente a no proteger direcciones o usar otras bases. |
| Cabeza de salida | [ARCHead, 2026](https://arxiv.org/abs/2608.02703) y [Softmax Reparameterization, 2026](https://arxiv.org/abs/2609.31291) | ARCHead usa un núcleo de rango bajo, residuos INT4 y una corrección calibrada con activaciones. El segundo trabajo centra filas del vocabulario mediante un coeficiente seleccionado por KL y estudia la corrección para transformaciones no lineales. Es preciso separar cuánto aporta cada operación. |

## 2. Alcance verificable de la selección de bloques

**Identidad funcional.** Sean \(p_t=\operatorname{softmax}(z_t)\) las probabilidades del modelo original en el contexto \(t\). Para una fila de vocabulario \(v\) del bloque \(b\) y el formato \(j\), sea \(e_{tvj}=z'_{tvj}-z_{tv}\) la perturbación del logit. Los candidatos tienen que calcularse sobre los mismos estados de entrada para cada plan. Si las filas de distintos bloques son disjuntas, se pueden precalcular

\[
Z_{tbj}=\sum_{v\in b}p_{tv}\exp(e_{tvj}),\qquad
H_{tbj}=\sum_{v\in b}p_{tv} e_{tvj}.
\]

Con una elección \(j_b\) por bloque se obtiene exactamente

\[
R_t=\sum_b Z_{tbj_b},\qquad
D_{\mathrm{KL}}(p_t\parallel p'_t)=\log R_t-\sum_b H_{tbj_b}.
\]

La igualdad se deduce de \(p'_{tv}=p_{tv}\exp(e_{tvj_b})/R_t\). El logaritmo del normalizador acopla los bloques. Sumar KL calculadas de manera aislada puede cambiar el orden de los candidatos. Se usan logaritmos naturales y promedios por contexto.

**Cota del error de optimización.** Defínanse \(l_t=\sum_b\min_j Z_{tbj}\) y \(u_t=\sum_b\max_j Z_{tbj}\). Para \(0<l_t<u_t\), la pendiente de la secante es \(m_t=\log(u_t/l_t)/(u_t-l_t)\). Si coinciden, se toma \(m_t=1/l_t\). Por concavidad, la secante y la tangente paralela dan

\[
m_t R_t+\log l_t-m_t l_t\le\log R_t\le m_t R_t-1-\log m_t.
\]

Las dos expresiones inducen el mismo coste aditivo por candidato, \(\operatorname{media}_t(m_t Z_{tbj}-H_{tbj})\). Si se optimiza exactamente ese coste bajo el mismo límite de bytes, el exceso de KL media del plan elegido sobre el óptimo del catálogo queda acotado por la media de \(m_t l_t-1-\log(m_t l_t)\). Esta anchura coincide con el logaritmo de la [razón de Specht, ecuaciones 2.3–2.4](https://www.osaka-kyoiku.ac.jp/~yukis/study/mathPDF/S-2012-TheAri.pdf). Con un solucionador interrumpido hay que incluir la brecha de optimización o usar una cota inferior válida independiente.

**Cota posterior.** Para el coste aditivo \(c_{bj}\), tamaños \(n_{bj}\), presupuesto \(B\) y cualquier \(\lambda\ge0\), se cumple

\[
\sum_b\min_j(c_{bj}+\lambda n_{bj})-\lambda B
\le \min_{\sum_b n_{bj_b}\le B}\sum_b c_{bj_b}.
\]

Basta añadir la constante de la secante para acotar la KL por abajo. Una segunda cota puede construirse ordenando por contexto las masas de cada bloque, descomponiéndolas en incrementos no negativos y sumando los incrementos marginales del logaritmo a lo largo de una permutación. Por rendimientos decrecientes, esos incrementos subestiman la ganancia de cualquier subconjunto. Si se colocan primero los incrementos activos, hay igualdad en la selección de referencia. Es la construcción clásica de cotas modulares para funciones submodulares, véase [Iyer y Bilmes](https://arxiv.org/pdf/1408.2051). Para cualquier plan factible, la diferencia entre su KL calculada y la mayor cota inferior válida, incluida cero, acota el exceso sobre el mejor plan de ese catálogo. Repetir la optimización con una tangente en la selección actual sigue el esquema conocido de [mayorización y minimización](https://www.haowulab.org/teaching/statcomp/papers/mmtutorial.pdf). Reducir la KL en cada paso por sí solo no demuestra optimalidad global.

**Restricciones que cambian la interpretación.**

- La garantía se refiere al catálogo, al presupuesto aditivo de bloques y a los contextos usados para calcular las tablas. Si se reserva espacio para un índice comprimido de longitud variable, hay que contar los bytes del archivo terminado y distinguir el óptimo del presupuesto reservado del óptimo entre todos los archivos posibles.
- Cambiar las representaciones de entrada o el cuerpo cambia los estados ocultos. Cada plan distinto necesita sus propias tablas. Si una matriz se comparte entre entrada y salida, cambiar una fila puede afectar a otras filas a través del cuerpo. La garantía condicional no se traslada automáticamente a esa configuración.
- Con columnas ortonormales de \(U\), la reconstrucción \(\widehat W=Q+(WU-QU)U^\top\) cumple \(\widehat WU=WU\) en aritmética exacta. Esto preserva la acción sobre ese subespacio. Una base almacenada en FP16 puede perder ortogonalidad. Conviene medir \(\|\widehat WU-WU\|\) tras decodificar. Restar la misma fila a toda la matriz conserva softmax con entrada fija y logits lineales, pero puede afectar a una matriz compartida al leerla como entrada.
- La brecha numérica depende de la precisión de las operaciones, los límites del solucionador y cómo se tratan masas casi iguales. Una cota analítica junto con una comprobación en coma flotante no equivale a una verificación mediante aritmética de intervalos.

## 3. Claves de atención de WeightLab 5

[KIVI](https://arxiv.org/abs/2402.02750) ya asigna cuantización por canal a las claves y por token a los valores. [KVTuner, ICML 2025](https://proceedings.mlr.press/v267/li25dd.html) busca precisiones diferentes por capa. [Attention-Aware Transform Coding](https://arxiv.org/abs/2608.14191) optimiza una aproximación al efecto en la atención. [ReadKV](https://arxiv.org/abs/2610.11245) ajusta la lectura según la consulta y deja intactos los códigos almacenados. En WL5 se modifican los códigos al terminar el prefijo y se reutilizan para consultas posteriores. Son presupuestos de almacenamiento y lectura distintos.

**Antecedente matemático directo.** [Alvarez-Melis, Jaakkola y Jegelka, *Structured Optimal Transport*, AISTATS 2018, suplemento, algoritmo 3](https://proceedings.mlr.press/v84/alvarez-melis18a/alvarez-melis18a-supp.pdf) resuelven una función cóncava de una suma de pesos más un término aditivo mediante ordenación y evaluación de prefijos. Para ver la correspondencia, después de orientar el paso de forma que \(\alpha>0\), represéntese cada incremento de código \(j\to j+1\) en la posición \(i\) por

\[
w_{ij}=\operatorname{softmax}(b)_i e^{\alpha j}(e^\alpha-1),\qquad
g_{ij}=\alpha p_i-\lambda[2(j-c_i)+1].
\]

El cambio de KL penalizada de elegir los incrementos de un conjunto válido \(A\) es \(\log(1+\sum_A w_{ij})-\sum_A g_{ij}\). Los incrementos con \(g_{ij}\le0\) se descartan. Para una misma posición, \(w_{ij}\) aumenta y \(g_{ij}\) no aumenta al crecer \(j\). Ordenar los cocientes positivos \(g_{ij}/w_{ij}\) de mayor a menor respeta automáticamente la precedencia entre niveles. Se inspecciona también el prefijo vacío. Esta reducción concreta explica por qué funciona la ordenación en el canal de claves.

El algoritmo abstracto de ordenación ya estaba publicado. El punto comprobable de WL5 es la adaptación a la escritura de claves y cómo se transfiere el ajuste de una consulta a otras. El mínimo por coordenada no equivale al mínimo sobre todas las coordenadas. La KL de atención, el error de salida después de multiplicar por los valores y la perplejidad posterior pueden moverse en sentidos distintos. Hacen falta comparaciones con iguales bytes para claves, valores, escalas y códigos auxiliares, además de tiempo de escritura y lectura. El ahorro de las claves de un prefijo no mide el ahorro de los pesos del modelo.

## 4. Documentos de patente que conviene cotejar

La fecha de la tabla es la de publicación del documento consultado. Se revisó el texto de las reivindicaciones indicadas mediante Google Patents, con traducción automática para textos chinos y coreanos. Las solicitudes publicadas se distinguen de los documentos de concesión B2. La tabla describe elementos técnicos para orientar una revisión posterior. No establece el alcance vigente de derechos, su validez ni si un producto concreto los infringiría.

| Documento y fecha de publicación | Reivindicaciones y elementos observados | Punto de contraste técnico |
|---|---|---|
| [EP4835741A1](https://patents.google.com/patent/EP4835741A1/en) · 04/11/2026 y [US20260350378A1](https://patents.google.com/patent/US20260350378A1/en) · 05/11/2026 | EP 1, 5 y 7. US 16, 20, 22 y 26. Combinaciones de métodos y tasas para cada capa, evaluación de pérdida y coste, política global de compresión y optimización restringida. La descripción estadounidense menciona expresamente la mochila de elección múltiple. | Primera comparación para el catálogo. Verificar qué unidades se tratan como capas, si se prueban todas las combinaciones y cómo se incorporan los costes. La variante de salida trabaja con bloques de filas de una sola matriz y un normalizador compartido. |
| [US20220129736A1](https://patents.google.com/patent/US20220129736A1/en) · 28/04/2022 | 1 y 8. Cuantizar la capa y su entrada, deshacer la cuantización de su salida, propagar y comparar la salida final. Una opción de la función objetivo es KL. | La evaluación por KL de la sensibilidad a un cambio de precisión ya estaba descrita. Conviene distinguir las perturbaciones por capa y la selección conjunta de filas con estados fijos. |
| [US20240004952A1](https://patents.google.com/patent/US20240004952A1/en) · 04/01/2024 | 1 y 2. Agrupación de convoluciones por hardware, sensibilidad de activaciones y programación lineal entera. | Hay un antecedente para la selección discreta bajo restricciones. Los elementos específicos de convolución y ejecución importan. |
| [WO2025041872A1](https://patents.google.com/patent/WO2025041872A1/en) · 27/02/2025 | 1. Selección de bits por capa, cuantización por etapas y restricción que incorpora tanto pesos como activaciones. | Distinguir el coste del archivo del pico de memoria durante inferencia. |
| [WO2025025198A1](https://patents.google.com/patent/WO2025025198A1/en) · 06/02/2025 | 1 y 2. Separar las filas con valores atípicos para cuantizar dos subconjuntos de forma diferente. | El criterio de partición y la selección concreta de esquemas son relevantes. |
| [CN120851020A](https://patents.google.com/patent/CN120851020A/en) · 28/10/2025 | 1. Descomponer una matriz de representaciones de palabras con SVD, fijar precisiones por bloques según máximos espectrales, cuantizar y transmitir. | Cotejar el origen de la base, la regla de asignación y si la implementación incluye la transmisión descrita. |
| [US10691886B2](https://patents.google.com/patent/US10691886B2/en) · 23/06/2020 | 1. Factorizar las matrices de entrada y softmax de una red recurrente mediante una matriz común y actualizar los factores durante entrenamiento. | Distinguir la factorización compartida entrenada de la corrección por proyección después del entrenamiento. |
| [EP4738200A1](https://patents.google.com/patent/EP4738200A1/en) · 06/05/2026 | 1. Calcular importancia de páginas KV a partir de atención, elegir precisión, recuperar la página a ese nivel y almacenarla en un bloque. | Prioridad de revisión para una integración en memoria paginada. En WL5 se ajustan códigos con la precisión ya fijada. |
| [CN119396995A](https://patents.google.com/patent/CN119396995A/en) · 07/02/2025 | 1. Acumular información de las últimas consultas y usar una operación lógica para eliminar entradas. La ficha enlaza una versión B posterior cuyo texto no se pudo contrastar. | La selección de entradas a descartar difiere del ajuste de códigos que conserva posiciones. |
| [US20260244860A1](https://patents.google.com/patent/US20260244860A1/en) · 20/08/2026 | 1 y 4. Compresión multicabeza de KV y descompresión parcial durante la generación, con descarte opcional por atención acumulada en la reivindicación dependiente. | Antes de implementar una ruta de lectura directa hay que precisar en qué fase se comprime y qué se reconstruye. |

## 5. Qué resolver antes de presentar el trabajo

1. **Validación matemática.** Enumerar catálogos pequeños completos, verificar la identidad de KL contra softmax directo, comprobar que el óptimo cae entre las cotas y registrar casos de masas iguales. Comparar secante, cota submodular y ambas juntas. Informar de brechas absolutas en nats, tiempos y tolerancias.
2. **Comparación empírica.** Fijar primero los presupuestos. Usar idéntico catálogo para asignación por frecuencia, error de pesos, error de logits, KL aproximada y KL conjunta. Aislar el efecto del centrado y de proteger direcciones. Medir el archivo completo, tokens raros y frecuentes, evaluación externa y al menos otra arquitectura. La pérdida de calibración no sustituye al ensayo con textos independientes.
3. **Comprobación de sistemas.** Distinguir almacenamiento, memoria máxima, bytes transferidos por token y latencia. Para claves, comparar a igual presupuesto y contexto, con y sin corrección, incluyendo valores y costes de escritura. Comprobar si la mejora por consulta se mantiene cuando cambia la distribución de consultas.
4. **Antes de divulgar.** Si se considera protección europea, revisar el expediente y las familias con un profesional antes de difundir detalles. El [artículo 54 del Convenio sobre la Patente Europea](https://www.epo.org/en/legal/epc/2020/a54.html) incluye en el estado de la técnica lo divulgado públicamente antes de la fecha pertinente. Las [directrices de la OEP sobre programas de ordenador](https://www.epo.org/en/legal/guidelines-epc/2026/g_ii_3_6.html) explican el efecto técnico adicional. Un resultado matemático de optimización y un mecanismo concreto de gestión de memoria requieren análisis distintos.

**Cobertura.** Se utilizaron búsquedas temáticas generales en publicaciones científicas y textos de patentes de varias jurisdicciones. Se consultaron las fuentes enlazadas, incluidas versiones indexadas de prepublicaciones. Se excluyeron los resultados retirados como evidencia de rendimiento. No se usaron nombres internos ni datos experimentales privados en las consultas. Quedan fuera una búsqueda exhaustiva por familias, clasificación y citas, el análisis de expedientes y traducciones oficiales, y cualquier dictamen jurídico. La ausencia de una coincidencia en esta muestra no permite inferir exclusividad.
