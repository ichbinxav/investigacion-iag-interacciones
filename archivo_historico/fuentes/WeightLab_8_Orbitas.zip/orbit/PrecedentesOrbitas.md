# WeightLab 8 · Órbitas y cuantización por bandas

Revisión de antecedentes públicos a 20 de diciembre de 2026. Se distinguen las identidades matemáticas, los métodos publicados y la hipótesis que se quiere probar. Las expresiones siguientes precisan el alcance de la comparación. Los resultados experimentales deben consultarse por separado.

## Conclusión para decidir qué publicar

**El producto de los dos valores RMS ya está incluido exactamente en una fórmula publicada.** La [ecuación 9 de PermuQuant](https://arxiv.org/html/2605.09503v1) ordena los canales por \(v_j=(\mathbb E a_j^2)^\alpha(\mathbb E w_j^2)^{1-\alpha}\). Con \(\alpha=1/2\) es el producto de la raíz del segundo momento de la activación y la del peso correspondiente. El artículo estudia modelos de difusión y su rejilla experimental de seis valores omite \(1/2\), pero la familia matemática lo incluye. También prueba la aceptación sobre datos de calibración y la integración de la permutación en módulos adyacentes.

La mejor pregunta para una publicación es **cuánto gana la compensación del error de salida entre bandas frente a procesarlas de forma independiente, a igualdad de bytes finales y coste de calibración comparable**. Hay precedentes sólidos de cada ingrediente. En las fuentes consultadas no encontré una coincidencia inequívoca que describa toda la secuencia de ordenación, tasas por bandas, ajuste regularizado secuencial, realimentación interna y codificación E8 con rANS. Eso deja abierta la prioridad de la combinación. Para sostener una contribución hay que demostrar qué aporta sobre los comparadores más cercanos.

## 1. Qué hace la permutación

Con vectores columna, sea \(f(x)=D\,\phi(Ux+b)+c\), donde \(U\) expande la dimensión, \(D\) la reduce y \(\phi\) aplica la misma función a cada componente. Para una matriz de permutación \(P\), hacemos \(U'=PU,\ b'=Pb,\ D'=DP^\top\). Como \(\phi(Pz)=P\phi(z)\), se obtiene \(D'\phi(U'x+b')+c=f(x)\). En una MLP con compuerta hay que permutar también las filas y sesgos de la otra rama que participa en el producto elemento a elemento. La identidad es exacta en aritmética real antes de cuantizar. El orden de suma puede afectar al redondeo numérico.

La utilidad aparece cuando cambia **qué columnas de \(D\) comparten un vector de ocho pesos, una escala o una tasa**. Permutar íntegramente grupos equivalentes e independientes puede dejar inalterada la distorsión. Si la permutación se incorpora a todos los pesos afectados, la red puede ejecutarse en ese orden sin guardar la permutación inversa. La restauración del orden original o el uso de adaptadores externos puede requerirla.

Sea \(A_{j,:}\) la activación del canal \(j\) en \(T\) tokens y \(D_{:,j}\) la columna que lo proyecta a \(m\) salidas. Se cumple

\[
s_j=\operatorname{RMS}(A_{j,:})\operatorname{RMS}(D_{:,j})
=\frac{\lVert D_{:,j} A_{j,:}\rVert_F}{\sqrt{mT}}.
\]

La igualdad resulta de la norma de un producto exterior. Mide la aportación aislada al bloque. No determina el error de recuantizar una agrupación. Si \(E_g\) es la diferencia entre la contribución original y la reconstruida de la banda \(g\), alineadas en las mismas coordenadas de salida,

\[
\left\|\sum_g E_g\right\|_F^2
=\sum_g\|E_g\|_F^2+2\sum_{g<h}\langle E_g,E_h\rangle_F.
\]

Los términos cruzados pueden amplificar o cancelar errores. Con activaciones alteradas por la cuantización de la proyección ascendente, la expresión adecuada es \(E_g=D_g A_g-\widehat D_g\widehat A_g\). Medir únicamente el cambio en \(D_g\) omite parte del efecto.

### Antecedentes más próximos

| Referencia | Qué estaba descrito | Diferencia que interesa medir |
|---|---|---|
| [Martínez et al., PQF, CVPR 2021, §§3–4](https://openaccess.thecvf.com/content/CVPR2021/papers/Martinez_Permute_Quantize_and_Fine-Tune_Efficient_Compression_of_Neural_Networks_CVPR_2021_paper.pdf) | Misma permutación en la salida de una capa y la entrada de la siguiente para formar subvectores fáciles de cuantizar. Búsqueda por intercambios con el determinante de la covarianza y centroides aprendidos. | Comparar su criterio de dispersión de pesos con el error de salida usando activaciones reales y una retícula fija. |
| [RPTQ](https://arxiv.org/abs/2304.01089) y [PermuQuant, §3.3](https://arxiv.org/html/2605.09503v1) | Reordenación de canales por estadísticas y absorción en capas contiguas. PermuQuant incluye el criterio RMS anterior. | Distinguir la mejora por ordenar de la obtenida al variar la tasa y corregir el residuo. |
| [SAGE, §§3.2–3.3](https://arxiv.org/abs/2610.14745) | Cuantización vectorial de pesos de modelos de lenguaje. Estratifica por energía y toma un canal de cada estrato por subvector. La selección de la división de bits aproxima el error ignorando correlaciones entre canales. | Contrastar esa mezcla de energías con bandas homogéneas y puntuar la salida completa. |
| [SliM-LLM](https://arxiv.org/pdf/2405.14917) y [CMPQ](https://arxiv.org/abs/2410.13056) | Precisión mixta por importancia de los grupos o por distribución de activaciones de los canales. | La asignación desigual de bits ya tiene precedentes. Medir el coste de todas las escalas e índices del formato concreto. |
| [Motion-Compensated Weight Compression](https://arxiv.org/abs/2605.24754) | Aprovecha permutaciones compatibles entre capas para reducir la entropía de los residuos de predicción a lo largo de la profundidad. | Aquí la ordenación afecta a los subvectores dentro de una proyección. |

## 2. Tasas, realimentación y compensación

[WaterSIC, ICML 2026](https://proceedings.mlr.press/v306/lifar26a.html) es el comparador clave. En sus [algoritmos 1–2 y §§3–4](https://arxiv.org/pdf/2603.04956) combina tasas variables por columna, descomposición de Cholesky, corrección sucesiva y codificación entrópica. [High-Rate Quantized Matrix Multiplication II](https://arxiv.org/abs/2605.13768) estudia el reparto de tasa en ese marco. El resultado teórico de WaterSIC depende de sus hipótesis y no se traslada automáticamente a bandas con E8 ni al tamaño del fichero.

Si la distorsión aproximada de una banda de \(n_g\) pesos es \(n_g c_g 2^{-2r_g}\) y hay un presupuesto \(\sum_g n_g r_g\le B\), las condiciones de optimalidad para tasas reales no negativas dan

\[
r_g=\max\{0,\tfrac12\log_2(c_g/\tau)\}.
\]

La derivada de la distorsión por bit adicional se iguala en todas las bandas activas y \(\tau\) ajusta el presupuesto. Se trata de la ley clásica de reparto de tasa para este modelo separable. Las tasas discretas, los términos cruzados y la longitud de los flujos reales requieren comprobación posterior.

Para entender el ajuste entre bandas, si \(R\) es el error de salida pendiente y \(X\) las activaciones utilizables por la banda actual, una corrección continua de sus pesos minimiza

\[
\|R-\Delta X\|_F^2+\rho\|\Delta\|_F^2,\qquad
\Delta^*=RX^\top(XX^\top+\rho I)^{-1},\quad \rho>0.
\]

La solución sigue al igualar a cero el gradiente. El objetivo mínimo queda acotado por \(\|R\|_F^2\) al admitir \(\Delta=0\). **La garantía termina antes de cuantizar de nuevo.** Si se desea no empeorar el error de calibración frente a la banda sin compensación, se deben comparar las dos opciones decodificadas bajo el mismo límite de bytes y conservar la mejor. Tampoco se garantiza la pérdida de lenguaje en datos nuevos.

| Familia | Antecedente y alcance |
|---|---|
| Seguimiento secuencial del error | [GPFQ](https://arxiv.org/abs/2201.11113) ya sigue el residuo de sumas parciales. [Qronos, p. 6](https://arxiv.org/pdf/2505.11695) explicita la relación entre GPFQ, entradas alteradas y corrección en pesos pendientes. Con una columna, sin penalización y con el objetivo correspondiente, la proyección del residuo coincide con el paso continuo de GPFQ. |
| Error de activación heredado | [GPTAQ, ecs. 5–9](https://arxiv.org/pdf/2504.02692) utiliza un objetivo asimétrico. [Rethinking Residual Errors](https://arxiv.org/abs/2604.07955) incluye la discrepancia creada por la compensación dentro de la propia capa. Comparar qué residuo se arrastra y si se corrige solo la próxima banda o todo el resto. |
| Realimentación triangular | [GPTQ, algoritmo 1](https://arxiv.org/pdf/2210.17323) ya usa Cholesky y actualizaciones por bloques. [QuIP#, §§4.1–4.2](https://arxiv.org/pdf/2402.04396) combina BlockLDLQ con E8P, un diccionario finito derivado de E8. El tamaño de una banda de realimentación y el de cada vector cuantizado son parámetros distintos. |
| Entropía y bytes | [Duda, ANS](https://arxiv.org/abs/1311.2540) y [EntroPack, §§3.5–3.6 y apéndice C.3](https://arxiv.org/html/2609.34185v2) documentan la base de codificación y, en el segundo caso, E8, ajuste por fila, optimización tasa–distorsión y rANS por teselas. Distinguir la tasa estimada de todos los bytes emitidos, incluidos estados, límites, tablas y escalas. |

## 3. Rotaciones de atención

Para cada cabeza \(h\) y una matriz ortogonal \(R_h\), se pueden sustituir \(V_h\) por \(R_hV_h\), su sesgo por \(R_h b_h\) y el bloque de columnas correspondiente de la proyección de salida \(O_h\) por \(O_hR_h^\top\). Con \(S_h\) la matriz que mezcla posiciones y \(Z_h\) los valores por columnas de tokens, la identidad es

\[
(O_hR_h^\top)(R_h Z_h)S_h=O_h Z_h S_h.
\]

Las consultas, las claves y su codificación rotatoria RoPE quedan intactas. Si varias cabezas comparten valores, se aplica una rotación compatible con cada grupo y se compensa en todas sus salidas. Una operación intermedia que distinga coordenadas puede invalidar la identidad.

[QuaRot, etapa 1c](https://arxiv.org/pdf/2404.00456) ya aplica Hadamard a valores y salida por cabeza. Su etapa 1d trata las claves aparte. [SpinQuant, p. 5](https://arxiv.org/pdf/2405.16406) incorpora y optimiza la rotación \(R_2\) en ese espacio. [OptR](https://arxiv.org/abs/2608.02691) selecciona rotaciones atendiendo al error tras la proyección de salida en la caché KV. Conviene distinguir la evaluación de pesos en disco de la evaluación de caché.

## 4. Patentes y solicitudes públicas

Las fechas indican la publicación enlazada. La comparación resume rasgos técnicos de reivindicaciones concretas, que dependen de otras condiciones del texto completo.

| Documento | Relevancia y límites |
|---|---|
| [US20220036184A1](https://patents.google.com/patent/US20220036184A1/en), 03/02/2022, y [US12450476B2](https://patents.google.com/patent/US12450476B2/en), 21/10/2025 | La concesión, reivindicaciones 7–8 y 16, cubre en su redacción permutaciones guiadas por determinante de covarianza. Las independientes 1 y 15 incluyen aprendizaje concurrente de centroides y códigos y despliegue en un vehículo autónomo. La solicitud y la concesión tienen alcances textuales diferentes. |
| [CN118036755B](https://patents.google.com/patent/CN118036755B/en), 18/06/2024 | Reivindicación 1. Ordenación previa a la cuantización por grupos en LLM, con producto de máximos absolutos de activaciones y pesos. El producto de RMS utiliza otros estadísticos. |
| [CN118378005B](https://patents.google.com/patent/CN118378005B/en), 22/10/2024 | Reivindicaciones 1–2. Reordena por importancia y agrupa bloques de pesos con precisiones distintas, incluidos pesos sin cuantizar. |
| [US12524655B2](https://patents.google.com/patent/US12524655), 13/01/2026 | Reivindicación 1. Cuantización vectorial de pesos sobre retículas con normalización, objetivo de activación, regularización dependiente de la distancia a la retícula e indexación. |
| [US20260127438A1](https://patents.google.com/patent/US20260127438A1/en), 07/05/2026 | Reivindicaciones 1–3 y 12–13. Rotaciones ortogonales, incluidas Hadamard o matrices por bloques, combinadas con ajuste de bajo rango. |
| [US9847791B2](https://patents.google.com/patent/US9847791B2/en), 19/12/2017 | Reivindicación 1. Modalidad de rANS con modelo de Markov y código de escape hacia una tabla secundaria. Es importante distinguir esa combinación de un codificador con tabla fija. |

Esta revisión selectiva puede omitir documentos pendientes de publicación, familias y traducciones. No establece prioridad, patentabilidad ni libertad de explotación. Para una decisión sobre protección en Europa, revisar la divulgación previa y el [artículo 54 del Convenio sobre la Patente Europea](https://www.epo.org/en/legal/epc/2020/a54.html) antes de difundir resultados.

## 5. Experimento decisivo

Mantener fijos el modelo, las muestras y el códec. Comparar orden original, aleatorio, energía de activación, producto RMS y mezcla de estratos. Sobre el mismo orden comparar tasa uniforme y variable, realimentación triangular aislada y con corrección entre bandas. Incluir la corrección secuencial sin ordenación para separar efectos. Probar las rotaciones V/O aparte.

Medir el error conjunto y sus términos cruzados, el archivo completo recargado, la memoria y tiempo de calibración, y en textos independientes la pérdida por documento con intervalos pareados. Si la referencia es un archivo de 100 GB, el objetivo estricto exige como máximo 25 GB en las mismas unidades. La equivalencia con cuatro bits por parámetro presupone una referencia de dieciséis bits por parámetro sin sobrecostes. La calidad final y el tamaño objetivo requieren mediciones independientes.
