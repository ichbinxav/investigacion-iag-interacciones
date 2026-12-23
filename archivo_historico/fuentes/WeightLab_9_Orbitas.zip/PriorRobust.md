# WeightLab · Calibración con pocos datos y protección de pesos compartidos

Revisión de fuentes públicas a 20 de diciembre de 2026. El informe compara antecedentes y propone controles para interpretar los experimentos. No contiene resultados de ejecución del proyecto ni establece prioridad científica o jurídica.

**El control más importante es comparar la combinación de regularizadores con cada componente bien ajustado, manteniendo el mismo presupuesto de datos y de bytes.** DASH-Q ya estudia la contracción hacia la diagonal, TTQ describe la mezcla con una identidad escalada y NanoQuant suaviza las diagonales hacia su media. También se han publicado las permutaciones de las tres matrices de SwiGLU, la asignación de precisión por energía y la protección selectiva de filas en vocabularios compartidos.

## 1. Qué se regulariza y qué se puede demostrar

Sea \(X\in\mathbb R^{d\times n}\) la matriz de activaciones con un token por columna. Definimos \(H=XX^\top/n\), \(D=\operatorname{diag}(H_{11},\ldots,H_{dd})\) y \(\mu=\operatorname{tr}(H)/d\). Si los datos no están centrados, \(H\) es un segundo momento. Al restar la media se obtendría otra matriz y se eliminaría parte del error de salida que puede importar en una capa sin sesgo.

Como referencia para comparar métodos, considérese la familia

\[
G=aH+bD+c\mu I,\qquad a,b,c\ge 0,\qquad a+b+c=1.
\]

Esta expresión separa tres decisiones. El coeficiente \(a\) controla cuánto se conserva de las correlaciones entre canales. La diagonal queda en \((1-c)H_{jj}+c\mu\). La traza se conserva. Si \(c\mu>0\), para cualquier vector \(v\),

\[
v^\top Gv\ge c\mu\|v\|_2^2,\qquad
\kappa_2(G)\le
\frac{a\lambda_{\max}(H)+b\max_j H_{jj}+c\mu}{c\mu}.
\]

La desigualdad se deduce de la semidefinitud de \(H\) y \(D\) y del cociente de Rayleigh. Garantiza invertibilidad en aritmética exacta bajo la condición indicada. La contracción exclusiva hacia \(D\) puede dejar direcciones singulares cuando existen canales de energía nula. Si todas las activaciones son nulas, también \(\mu=0\).

Para el error de pesos \(E=\widehat W-W\) y la misma entrada en ambas redes,

\[
\operatorname{tr}(EGE^\top)=
a\|EX\|_F^2/n+
b\sum_j H_{jj}\|E_{:,j}\|_2^2+
c\mu\|E\|_F^2.
\]

Así se combinan el error empírico de salida, la aproximación sin correlaciones y el error de pesos. El mejor condicionamiento de la matriz no garantiza menor perplejidad o mayor precisión en tareas nuevas.

**Dos equivalencias evitan atribuir dos veces la misma mejora.** Si \(a>0\), en un objetivo cuadrático homogéneo es equivalente usar \(G/a=H+(b/a)D+(c/a)\mu I\). En particular, la mezcla exclusiva con la identidad es la amortiguación escalar de GPTQ tras reparametrizar el coeficiente. Si los canales se han normalizado para tener la misma energía, \(D=\mu I\), los dos objetivos diagonales coinciden. Al añadir costes de tasa o penalizaciones fijas se debe reescalar el resto del objetivo para mantener la equivalencia. La mezcla de matrices antes de invertirlas tampoco equivale a mezclar sus inversas.

Con entradas distintas conviene derivar el objetivo completo. Para reconstruir una salida de referencia \(Y\) con activaciones cuantizadas \(\widehat X\), la solución continua de

\[
\min_A \|A\widehat X-Y\|_F^2/n+
\operatorname{tr}((A-W)R(A-W)^\top)
\]

satisface \(A(\widehat X\widehat X^\top/n+R)=Y\widehat X^\top/n+WR\), con \(R\) simétrica semidefinida positiva. Sumar \(R\) únicamente a la izquierda sin el término \(WR\) de la derecha penalizaría el tamaño de \(A\) en vez de su desplazamiento respecto a \(W\). Al resolver directamente para \(A-W\), la forma del término derecho cambia. Es una distinción importante para auditar correcciones acumuladas.

## 2. Antecedentes sobre calibración escasa

| Fuente | Relación precisa con el experimento |
|---|---|
| [Ledoit y Wolf, 2004](https://www.sciencedirect.com/science/article/pii/S0047259X03000964) y [Bartz et al., Multi-Target Shrinkage](https://arxiv.org/abs/1412.2041) | La combinación de una matriz muestral con una identidad escalada y la contracción hacia varios objetivos pertenecen a la estadística clásica. Usar coeficientes fijos o elegidos por validación no equivale a implementar los estimadores de esos autores. |
| [GPTQ, p. 5 y algoritmo 1](https://arxiv.org/pdf/2210.17323) y [TTQ, apéndice, ecs. 13–17, 2026](https://www.merl.com/publications/docs/TR2026-044.pdf) | GPTQ suma una fracción de la media diagonal antes de la factorización. TTQ demuestra la equivalencia de la mezcla isotrópica con una penalización del error de pesos y con la suma de una identidad escalada. |
| [Kim et al., DASH-Q, EuroMLSys 2026, §§4–5](https://arxiv.org/html/2604.13806v1) · [Actas](https://doi.org/10.1145/3805621.3807619) | Analiza explícitamente \(D+\rho(H-D)\) al variar la muestra de calibración. Su procedimiento final usa la diagonal para ajustar escalas y desplazamientos por mínimos cuadrados ponderados. La familia ya incluye contracciones intermedias. |
| [NanoQuant, ec. 3, 2026](https://arxiv.org/html/2602.06694v1) | Contrae las componentes diagonales de precondicionadores de activación y gradiente hacia su media. Lo aplica en una factorización binaria de bajo rango. La matriz sobre la que opera es relevante para comparar los coeficientes. |
| [WaterSIC, ICML 2026, pp. 17–18](https://arxiv.org/pdf/2603.04956) y [CoreQ, 2026](https://arxiv.org/abs/2602.05902) | WaterSIC distingue los segundos momentos y términos cruzados al regularizar la discrepancia entre redes. CoreQ interpola los objetivos de calibración simétrica y asimétrica. La fiabilidad del profesor y la estimación de las correlaciones son problemas distintos. |
| [MaCa, 2026](https://arxiv.org/abs/2602.07465) y [CMPQ, noviembre de 2026](https://arxiv.org/abs/2611.39190) | MaCa considera varias longitudes de secuencia. CMPQ estima la incertidumbre a partir de la diferencia entre entradas originales y cuantizadas. Sirven para distinguir escasez de muestras, cambio de distribución y error heredado. |
| [DRQ, 2026](https://arxiv.org/abs/2610.11226) | Estudia discrepancias entre reconstrucción local y calidad del modelo y refina la cuantización frente a cambios de distribución. Una mezcla fija carece de una garantía de peor caso salvo demostración adicional. |
| [ReSC-Q, ficha pública](https://acceptodds.com/papers/iclr2027-24335) · [Registro original](https://openreview.net/forum?id=xYATh2U73h) | El resumen reproducido describe reducción de correlaciones entre grupos con ponderación residual interna. Es un antecedente provisional. El acceso directo al manuscrito solicitó verificación del navegador, por lo que aquí no se atribuyen fórmulas ni resultados a ese documento. |

El [informe técnico de rStation sobre optimismo de la calibración](https://rstation.ai/problems/post_training_quantization/papers/4/v2) estima la discrepancia entre error de ajuste y de validación con dos matrices de segundo momento y supuestos sobre el ruido de redondeo. Su [experimento posterior](https://rstation.ai/r/post_training_quantization/posts/37) compara selección de la amortiguación con valores fijos y presupuesto de datos controlado. Son informes públicos de una plataforma de investigación con agentes y requieren reproducción independiente. Sus resultados motivan ensayar varios tamaños de muestra y separar ajuste, selección y prueba.

## 3. Permutación en SwiGLU y reparto de tasa

Para una red con vectores columna,

\[
f(x)=W_d\left[\operatorname{SiLU}(W_gx)\odot W_ux\right].
\]

Con una permutación \(P\), reemplazar \(W_g,W_u,W_d\) por \(PW_g,PW_u,W_dP^\top\) conserva \(f\) porque la función elemento a elemento y el producto componente a componente conmutan con una permutación común. Si existen sesgos ascendentes también se permutan. La demostración no cubre rotaciones ortogonales arbitrarias dentro de la compuerta. En una matriz fusionada hay que respetar cómo se intercalan las dos ramas.

[Horoi et al., 2025, ec. 3](https://arxiv.org/abs/2511.10850) describen precisamente esta simetría para alinear modelos. En cuantización, [PQF, CVPR 2021](https://arxiv.org/abs/2010.15703) ya usa permutaciones compatibles entre capas para formar subvectores. [MFCP, 2026, §4.2](https://link.springer.com/article/10.1007/s44443-026-00541-9) identifica la proyección descendente de las MLP de tipo LLaMA como candidata a absorción fuera de línea. La permutación conserva la función original y puede modificar la agrupación del códec. Conviene verificar ambos efectos por separado.

| Método | Estadístico y decisión |
|---|---|
| [PermuQuant, ec. 9](https://arxiv.org/html/2605.09503v1) | La media geométrica ponderada de segundos momentos de activaciones y pesos contiene el producto de sus valores RMS con pesos iguales. Este criterio ordena canales en modelos de difusión. |
| [PolyQ, §§3.1–3.2, 2026](https://arxiv.org/html/2607.14618v1) | Multiplica la energía de activación por el error de reconstrucción de los pesos de cada canal. Prioriza la reducción de error por bit adicional y ajusta la disposición a las restricciones del procesador. |
| [WaterSIC, ICML 2026](https://proceedings.mlr.press/v306/lifar26a.html) | Asigna tasas por columna teniendo en cuenta la estructura del segundo momento y la compensación sucesiva. Su garantía teórica depende del modelo de cuantización utilizado. |
| [SAGE, §§3.2–3.3, 2026](https://arxiv.org/abs/2610.14745) | Intercala canales de estratos de energía diferentes en cada subvector. Es un control directo frente a formar grupos de energías similares. |

Para una distorsión separable \(\sum_g n_g c_g 2^{-2r_g}\) y un presupuesto \(\sum_g n_g r_g\le B\), las condiciones de optimalidad dan \(r_g=[\tfrac12\log_2(c_g/\tau)]_+\), con \(\tau\) ajustada al presupuesto. El reparto por energía es exacto para ese objetivo continuo cuando \(c_g\) representa correctamente la distorsión de cada grupo. En la práctica, el producto de energías de activación y peso mide la contribución aislada de un canal. El criterio de PolyQ incorpora el error efectivo del cuantizador. Ninguno de los dos incluye automáticamente las interacciones entre canales. Las tasas discretas y el coste de cabeceras, tablas, escalas y flujos entrópicos exigen medición final.

## 4. Protección de filas con tabla compartida

Cuando \(W\) sirve como tabla de entrada y proyección de salida, el mismo cambio de fila puede alterar el estado oculto \(h\) y los logits \(z=Wh\). Para \(\widehat W=W+E\) y \(\widehat h=h+\delta h\),

\[
\widehat z-z=Eh+W\delta h+E\delta h.
\]

Conservar dos filas preserva su diferencia de logits para un estado fijo y aritmética idéntica. Si se altera la entrada, el término \(W\delta h\) puede cambiar incluso su orden relativo. La probabilidad absoluta de una fila conservada también depende de todas las demás por el denominador de softmax. Restar un vector común a cada fila deja la distribución de salida intacta con \(h\) fijo, pero altera el uso del mismo tensor como entrada salvo que la reconstrucción lo compense.

[SoftWater, 2026](https://arxiv.org/abs/2608.12026) combina la curvatura de softmax por clase y las estadísticas de características para repartir tasa, e incluye un modelo con pesos compartidos. [EMNLP 2020, §3.1](https://aclanthology.org/2020.findings-emnlp.433/) ya asignaba bits por frecuencia. [Jang et al., EMNLP 2025, figura 2](https://aclanthology.org/2025.emnlp-main.919.pdf) distinguen los tokens que dejan un carácter UTF-8 incompleto y los que aportan sus continuaciones. Si se desea proteger ambos usos sin duplicar la tabla, se contabiliza la unión de filas. Cualquier excepción específica de una sola función exige cargar sus índices y datos en el presupuesto.

Los siguientes informes técnicos públicos de rStation describen controles particularmente próximos. No se han reproducido aquí.

- [Selección de filas por probabilidad del profesor](https://rstation.ai/problems/post_training_quantization/papers/5) transfiere un mapa de precisión desde una salida independiente a una tabla compartida de Qwen3.
- [Calibración breve de vocabularios](https://rstation.ai/problems/post_training_quantization/papers/6) separa los efectos de leer la tabla como entrada y emplearla al puntuar candidatos.
- [Intercambio de bytes entre cuerpo y vocabulario](https://rstation.ai/problems/post_training_quantization/papers/8) evalúa si compensa reducir precisión en otras matrices para financiar más filas protegidas.
- [Selección entre filas ausentes de calibración, diciembre de 2026](https://rstation.ai/problems/post_training_quantization/papers/19) compara la escala de la fila con criterios basados en la curvatura y la probabilidad del profesor, a tamaño fijo.

## 5. Documentos de patente

Las fechas indican publicación del documento enlazado. La tabla resume rasgos técnicos de reivindicaciones concretas, que dependen de otras condiciones del texto completo.

| Documento | Pasaje y límite de la comparación |
|---|---|
| [CN119576488A](https://patents.google.com/patent/CN119576488A/en), 07/03/2025 | Reivindicación 1. Sistema multitarea con término de identidad para estabilizar una inversión mediante Cholesky y actualización por bloques. |
| [WO2025165452A1](https://patents.google.com/patent/WO2025165452A1/en), 07/08/2025 | Reivindicaciones 1–3 y 7. Cuantización vectorial por grupos de columnas, tasa según dimensiones y diccionario e información de Hessiana. |
| [US12450476B2](https://patents.google.com/patent/US12450476B2/en), 21/10/2025 | Reivindicaciones 7–8 y 16. Permutaciones para optimizar un determinante de covarianza. Las independientes incluyen aprendizaje de centroides y códigos y despliegue en vehículo autónomo. |
| [US20260350378A1](https://patents.google.com/patent/US20260350378A1/en), 05/11/2026 | Reivindicaciones 16, 20 y 22. Métodos y tasas por capa según coste y pérdida para alcanzar una compresión global. |
| [US12792960B2](https://patents.google.com/patent/US12792960B2/en), 10/11/2026 | Reivindicaciones 1, 4 y 5. Puntuación aprendida de filas, separación de subconjuntos y representación comprimida de uno de ellos. El aprendizaje iterativo es una condición relevante al compararlo con una selección estática. |
| [US20260387580A1](https://patents.google.com/patent/US20260387580A1/en), 03/12/2026 | Reivindicaciones 1–3. Preescalado vectorial según error ponderado por Hessiana y construcción de diccionario con agrupamiento ponderado. |

Esta búsqueda selectiva no establece patentabilidad, vigencia de las familias o libertad de explotación. En particular, una solicitud publicada puede sufrir cambios y las traducciones automáticas merecen contraste con los originales.

## 6. Pruebas que distinguen las hipótesis

1. Comparar segundo momento amortiguado, diagonal, contracción parcial a la diagonal, contracción isotrópica y combinación de ambas. Ajustar los hiperparámetros con las mismas oportunidades de selección. Repetir con varias muestras independientes y longitudes de secuencia.
2. Mantener el orden y las tasas fijos al probar la regularización. Después variar por separado la permutación y la asignación. Comparar energía nominal con reducción de error medida por byte. Verificar la equivalencia de SwiGLU antes de cuantizar.
3. En vocabulario compartido, comparar protección uniforme, frecuencia real, probabilidad del profesor, sensibilidad y estructura de bytes. Emparejar el presupuesto efectivo. Usar entrada y salida intercambiadas solo como diagnóstico y recargar la tabla realmente compartida para el resultado principal.
4. Informar tamaño completo, recursos de calibración, pérdida por documento, divergencia frente al original, tareas y validez de bytes en texto multilingüe reservado. Separar incertidumbre por documentos de la variabilidad entre ajustes. Si la mejora desaparece al aumentar los datos o al cambiar el corpus, indicar ese límite.
