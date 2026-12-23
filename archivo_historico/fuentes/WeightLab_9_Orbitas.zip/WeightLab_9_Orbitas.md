# WeightLab 9 · Órbitas
## Cuándo el error de una capa engaña sobre la calidad de una IA

**20 de diciembre de 2026 · Cuaderno privado de investigación**

**En Qwen2.5‑1.5B, la nueva representación de las 28 salidas de MLP consigue 2,4851 bits por parámetro y una perplejidad de 37,63.** La perplejidad baja un 4,48 % frente a la variante de baja precisión de WeightLab 7. Aun así supera en un 66,18 % la de nuestra referencia de cuatro bits. Los dos objetivos simultáneos siguen pendientes.

En el modelo de 494 millones de parámetros, la sustitución de todas las capas subió la perplejidad un 5,02 % respecto a la versión comprimida anterior. La opción más favorable en inglés fue conservar el interior y proteger parte del vocabulario compartido. Hay archivos completos verificados de ambos modelos. La prueba de 7B solo evalúa una proyección en el segundo bloque.

**Decisión científica.** Merece la pena conservar el método como candidato experimental para Qwen2.5‑1.5B. Descartaría la regla que lo impone a todas las arquitecturas. La novedad técnica y la superioridad frente a los mejores métodos siguen sin acreditar. No se ha presentado una solicitud ni publicado los resultados.

## 1. Comparación de los modelos completos

Se tomaron las referencias históricas con menor perplejidad disponible cerca de cuatro bits para cada tamaño. Son implementaciones locales E8 de WeightLab. No se ejecutó una competición contra todas las técnicas industriales ni se regeneraron esos dos controles de WikiText desde BF16. Se verificaron los archivos de resultados por ventana. El control de cuatro bits del modelo pequeño sí se volvió a ejecutar en la prueba multilingüe.

| Qwen2.5 | Bits efectivos | MB de archivo | PPL ↓ | Cambio vs. 4 bits | Acierto top 1 |
|---|---:|---:|---:|---:|---:|
| 0.5B · BF16 | 16 nominales | — | 21,15 | — | 41,54 % |
| 0.5B · referencia E8 | 3,9843 | 246,05 | 23,56 | — | 39,68 % |
| 0.5B · anterior | 2,4966 | 154,17 | 36,22 | +53,75 % | 34,31 % |
| 0.5B · 650 filas, interior conservado | 2,4997 | 154,36 | 36,21 | +53,70 % | 34,29 % |
| 0.5B · cinco capas, 650 filas | 2,4991 | 154,33 | 36,70 | +55,78 % | 34,04 % |
| 0.5B · todas, 1.435 filas | 2,4948 | 154,06 | 38,04 | +61,46 % | 34,19 % |
| 1.5B · BF16 | 16 nominales | — | 20,24 | — | 43,95 % |
| 1.5B · referencia E8 | 3,9793 | 767,87 | 22,65 | — | 42,45 % |
| 1.5B · anterior | 2,4809 | 478,73 | 39,40 | +73,98 % | 35,45 % |
| 1.5B · 1.435 filas, interior conservado | 2,4902 | 480,52 | 39,40 | +73,98 % | 35,45 % |
| 1.5B · cuatro capas, 1.435 filas | 2,4895 | 480,39 | 37,74 | +66,65 % | 35,81 % |
| **1.5B · todas, 1.435 filas** | **2,4851** | **479,54** | **37,63** | **+66,18 %** | **35,94 %** |

Un MB son 1.000.000 bytes. El tamaño corresponde al flujo de despliegue. Los archivos ZIP de distribución incluyen licencia y documentación. Las filas de BF16 sirven como referencia de calidad. La tabla de resultados y el cálculo de bits usan los parámetros únicos, de modo que la tabla de entrada y salida compartida se cuenta una sola vez. La variante de 1.5B con todas las capas ahorra un 37,55 % respecto a la referencia de cuatro bits en disco. Ocupa 811.199 bytes más que el archivo de baja precisión original. Frente al control con la misma protección de vocabulario, ahorra 983.979 bytes.

### Criterio y estimación de la incertidumbre

Se usa PPL = exp(NLL media). El cambio relativo se calcula como 100 × expm1(media de las diferencias de NLL por ventana). El umbral del 2 % equivale a menos de ln(1,02) = 0,019803 nats por predicción de diferencia media. Para 1.5B haría falta una PPL inferior a 23,0992 en este conjunto. El contraste usa 24 ventanas de 128 predicciones. Se repitieron 20.000 remuestreos emparejados de ventanas con semilla 20261220. La referencia de 0.5B utiliza 32 ventanas contiguas de 255 predicciones. Calibración y evaluación no comparten secuencias exactas de 24 tokens. Los conjuntos de los dos tamaños sí comparten 314 secuencias de esa longitud. El remuestreo no resuelve la dependencia entre ventanas ni corrige la selección de variantes.

| Contraste en 1.5B | Variación relativa de PPL | Intervalo descriptivo de 95 % | Ventanas favorables |
|---|---:|---:|---:|
| Todas vs. referencia de 4 bits | +66,18 % | +57,45 % a +75,64 % | 0/24 |
| Todas vs. modelo comprimido anterior | −4,48 % | −8,08 % a −0,84 % | 15/24 |
| Cuatro seleccionadas vs. todas | +0,28 % | −3,37 % a +3,90 % | 11/24 |
| Todas vs. anterior en extensión | −4,84 % | −8,43 % a −1,19 % | 11/16 |

El límite superior unilateral del 95 % para todas frente a cuatro bits es +74,06 %. El objetivo exige menos de +2 %. Para 0.5B con protección sola, el intervalo bilateral es +49,26 % a +58,47 %. La selección por menor error local no prueba que cuatro cambios sean equivalentes a 28.

**Extensión sin modificar los pesos.** Una vez visto el contraste principal se tomaron otras 16 ventanas de WikiText, después del carácter 500.000, sin secuencias de 24 tokens compartidas con las ventanas de las dos pruebas anteriores ni con cal7. Sobre 2.048 predicciones, la perplejidad de 1.5B pasó de 35,82 a 34,08. El acierto bajó del 37,21 % al 36,96 %. La diferencia de −0,24 puntos tuvo un intervalo de −1,07 a +0,54. La comparación adicional usó únicamente la base de baja precisión. Falta una validación independiente.

## 2. Por qué proteger el vocabulario importa

Se evaluaron 4.096 predicciones de 16 lenguas procedentes de [Universal Dependencies](https://universaldependencies.org/) r2.15. Cada lengua tiene dos ventanas de prueba, una de cada extremo del texto. Se agruparon por idioma para el remuestreo. La protección se obtiene del tokenizador y no necesita etiquetas lingüísticas.

| Modelo y cambio | PPL control | PPL modificada | Cambio relativo | IC descriptivo del 95 % |
|---|---:|---:|---:|---:|
| 0.5B · solo vocabulario, 650 filas | 232,94 | 220,85 | −5,19 % | −10,14 a −1,31 % |
| 0.5B · cinco capas sin protección | 232,94 | 246,52 | +5,83 % | −0,15 a +11,81 % |
| 0.5B · añadir protección a esas cinco capas | 246,52 | 231,70 | −6,01 % | −11,12 a −1,76 % |
| 1.5B · solo vocabulario, 1.435 filas | 51,54 | 49,45 | −4,06 % | −9,16 a −0,65 % |
| 1.5B · todas y vocabulario vs. anterior | 51,54 | 49,37 | −4,22 % | −9,97 a +0,77 % |
| 1.5B · todas vs. solo vocabulario | 49,45 | 49,37 | −0,17 % | −4,14 a +3,55 % |

**Control negativo importante.** La referencia de cuatro bits de 0.5B obtuvo PPL 28,94 y 33,94 % de aciertos en estas mismas muestras. La protección con interior conservado dio 220,85 y 15,28 %. En 1.5B el control de cuatro bits multilingüe sigue pendiente. La muestra es insuficiente para atribuir capacidad general a una lengua. En la variante de protección sola el cambio en tamil superó el 30 % en ambos tamaños y en español fue inferior al 0,02 % en valor absoluto.

### Aislar el efecto de entrada y salida

Para la salida se congeló el estado final original de cada ventana y se cambiaron solo las filas protegidas del clasificador. Sea z el vector de logits, Z su suma de exponenciales e y el objetivo. La identidad exacta ΔNLL = Δlog Z − Δzᵧ separa una parte de normalización y otra de la predicción correcta. Aunque una fila nunca sea objetivo, cambiarla puede afectar la pérdida mediante Z.

| Tamaño | PPL original comprimida | Solo salida | Entrada y salida | Objetivos protegidos |
|---|---:|---:|---:|---:|
| 0.5B | 232,94 | 229,16 | 220,85 | 363/4.096 |
| 1.5B | 51,54 | 50,83 | 49,45 | 409/4.096 |

En 0.5B, cambiar solo la salida redujo la pérdida en 0,01636 nats. El cambio medio en log Z fue −0,02555 y el término de clase fue +0,00919. En 1.5B los términos fueron −0,01293 y −0,00094. La diferencia restante al cambiar también la entrada incluye interacciones entre los dos usos de la tabla. Cambiar solo el clasificador explicaría cerca de un tercio de la reducción de NLL observada en ese orden de intervención. Para separar una interacción causal haría falta medir también la variante de entrada sola.

## 3. Qué se demostró matemáticamente

En una capa ℓ, X son sus activaciones tras SwiGLU, W es la proyección BF16 original y Q es la proyección decodificada. Se usó el error local normalizado e(Q) = ‖X(Q−W)ᵀ‖²_F / ‖XWᵀ‖²_F. Las dos proyecciones reciben exactamente la misma X, procedente de la trayectoria parcialmente comprimida de la candidata. Cada capa se mide con las entradas que recibió durante el experimento.

El control utiliza la proyección ya comprimida de WeightLab 6 en Qwen2.5‑0.5B y de WeightLab 7 en Qwen2.5‑1.5B. Ambas empleaban escalado por canal. El cociente q = e(nueva)/e(control) mide la variación local frente a esa referencia de baja precisión. La comparación final frente a cuatro bits exige otra prueba.

| Diagnóstico local | Qwen2.5‑0.5B | Qwen2.5‑1.5B |
|---|---:|---:|
| Proyecciones del MLP evaluadas | 24 | 28 |
| Mejoras | 5 | 4 |
| Retrocesos | 19 | 24 |
| Mediana de q | 1,175 | 1,245 |
| Cambio en suma de errores locales normalizados | +16,95 % | +24,13 % |

Los índices empiezan en cero. En el modelo pequeño mejoraron 2, 3, 21, 22 y 23. En el grande mejoraron 1, 2, 26 y 27. La recuperación de las dos ejecuciones permitió completar todas las filas. El primer recuento provisional se basaba en 44 pares. Este documento incorpora los 52 pares verificados.

**Un ejemplo del sesgo de las medias.** En las tres primeras proyecciones del modelo grande, la media de los tres cocientes indica una reducción cercana al 49,35 %. Sin embargo, la suma de errores normalizados pasa de 0,026631 a 0,029891. Empeora un 12,24 %. La mejora en dos capas de error muy bajo oculta la pérdida en otra cuando se promedian porcentajes.

### Cuánto podría ganar un selector perfecto

Denotemos por aᵢ y bᵢ los dos errores locales y por gᵢ = max(0, aᵢ−bᵢ) el ahorro de error por usar la alternativa solo si mejora. Para entradas fijas y pesos de importancia positivos wᵢ, la reducción relativa máxima en la suma ponderada es

**R(w) = Σ wᵢ gᵢ / Σ wᵢ aᵢ.**

Prueba. Elegir la alternativa en el conjunto S reduce la suma en Σᵢ∈S wᵢ(aᵢ−bᵢ). Cada sumando se puede aceptar independientemente en la relajación sin límite de bytes. Por tanto, se aceptan exactamente los positivos. Un presupuesto adicional solo puede recortar las opciones para esas entradas. Esta prueba deja fijas las X. Al ejecutar otro modelo las X cambian y los errores pueden compensarse o amplificarse.

| Todas las capas | 0.5B | 1.5B |
|---|---:|---:|
| Σ aᵢ | 0,478209 | 0,682725 |
| Σ bᵢ | 0,559270 | 0,847493 |
| Σ gᵢ | 0,004983 | 0,004162 |
| Mejora media de los porcentajes si se elige el menor error | 10,84 % | 9,14 % |
| Reducción de la suma de errores con la misma elección | 1,042 % | 0,610 % |

**El modelo de 1.500 millones contradice la hipótesis de que esa suma ordena bien las alternativas.** Aunque aumentó un 24,13 %, en WikiText la perplejidad bajó un 4,48 % frente a la variante con la misma protección del vocabulario. La suma usa estados fijos y desconoce la interacción posterior. Por eso su cota solo limita ese objetivo local.

### Cuándo merece la pena proteger una capa

Podrían importar mucho más las capas ganadoras. Para comprobar cuánto tendrían que importar, supongamos que los pesos de sensibilidad satisfacen 1 ≤ wᵢ ≤ K. Sea r una reducción deseada de la suma ponderada y hᵢ = gᵢ−r aᵢ. El umbral mínimo de K que permite R(w) ≥ r es

**K mínimo = max(1, Σ max(0,−hᵢ) / Σ max(0,hᵢ)).**

Prueba. R(w) ≥ r equivale a Σ wᵢ hᵢ ≥ 0, porque el denominador es positivo. El valor máximo se obtiene con K para cada hᵢ positivo y 1 para cada negativo. Despejando K se obtiene la fórmula. Si todos los hᵢ son cero, basta K = 1. Si no hay términos positivos y alguno es negativo, ningún K finito sirve.

Para reducir un 10 % esa suma, la relación entre las sensibilidades extremas tendría que alcanzar **11,71 veces en 0.5B y 18,77 veces en 1.5B**. Son condiciones necesarias bajo el modelo aditivo. La sensibilidad efectiva del modelo queda por medir.

El cálculo se contrastó por enumeración de los 32 y 16 patrones extremos de los bloques con ganancia. El cambio de un cociente por un problema paramétrico tiene antecedentes en [programación fraccionaria, Dinkelbach, 1967](https://ideas.repec.org/a/inm/ormnsc/v13y1967i7p492-498.html). La aplicación a esta comparación sirve como diagnóstico. La originalidad matemática no está establecida.

### Prueba de selección retrospectiva

Al elegir la nueva codificación solo donde aᵢ < 0,005, se aceptan 2, 3, 21 y 23 en el pequeño y 1, 2, 26 y 27 en el grande. Las ocho decisiones reducen el error local. En el pequeño se omite una mejora pequeña en la capa 22. El corte se escogió después de inspeccionar resultados. No se usó para la selección experimental que se evaluó de extremo a extremo.

### Robustez del segundo momento

El término de regularización tiene una interpretación precisa. Para el error matricial E y cualquier segundo momento C semidefinido positivo con ‖C−H‖₂ ≤ ρ, se cumple tr(ECEᵀ) ≤ tr(EHEᵀ) + ρ‖E‖²_F. La desigualdad resulta de C ≤ H+ρI en el orden semidefinido, y hay igualdad para C = H+ρI. Con ρ = 2μ se obtiene la carga aplicada. Esto no demuestra que la distribución real esté dentro de la bola ni que la cuantización alcance el mínimo.

Las demostraciones completas de la cota espectral, la comparación de dos cuantizaciones y un contraejemplo en que reducir el error de capa empeora la pérdida predictiva están en TeoriaRobust.md. La fórmula del umbral de sensibilidad se contrastó también por enumeración de los vértices relevantes. No se infiere un teorema sobre toda la red a partir de estas cuentas.

## 4. Ensayo de escala en Qwen2.5‑7B

En Qwen2.5‑7B se obtuvo la salida del bloque 0 original y se completó el bloque 1 con entradas propagadas desde el bloque precedente. En la segunda proyección de salida de MLP, el método usó 20.780.263 bytes frente a 20.907.098 del control. Redujo el error local un 19,57 % y ganó en 5 de 8 ventanas. El intervalo descriptivo de mejora [−0,53 %, +30,19 %] incluye cero. Su error fue 7,04 veces el de la referencia local de 4 bits.

| Técnica en la segunda proyección de salida de MLP | Bits efectivos locales | NMSE de prueba |
|---|---:|---:|
| Uniforme por bandas, 2,5 nominales | 2,4558 | 0,009111 |
| Escalado por canal en 37 bandas | 2,4589 | 0,006335 |
| Escalado por canal en un solo flujo | 2,4635 | 0,006186 |
| Órbitas con tope de bytes del flujo único | 2,4485 | 0,004975 |
| Órbitas con tope nominal de 2,5 | 2,4850 | 0,004551 |
| Bandas de 4 bits | 3,9703 | 0,000707 |

Se evaluaron 67.895.296 pesos de una sola proyección, con 256 tokens de calibración y 256 de prueba. Los estados de ambos bloques y sus rangos BF16 coincidieron en dos pasadas. Las ventanas se filtraron por identificadores bajos de vocabulario para reducir la descarga. El intervalo se obtuvo enumerando las 6.435 combinaciones de frecuencias de un remuestreo de ocho ventanas y ponderando por su multiplicidad. El resultado más favorable, −26,43 % de error frente al flujo único, gastó más bytes. Se prioriza la comparación con tope estricto.

**Otra rama del proyecto.** Se revisó el registro de WeightLab_12.zip sobre Qwen2.5‑7B‑Instruct‑GPTQ‑Int4. Esa rama distinta sí atravesó el modelo completo para 96 predicciones filtradas. La mejor PPL de sus seis variantes fue 36.871,95 frente a 69,83. El presupuesto de aproximadamente 2,44 bits era calculado y excluía el tokenizador. Es una advertencia sobre la recompresión de pesos ya cuantizados. No es una evaluación de Órbitas. Se incluye un extracto verificable en contrast12.json.

## 5. Método y control de integridad

Usar las cuatro primeras ventanas de 129 tokens de cal7.npy para el ajuste y las dos restantes para diagnóstico. Las seis proceden de validación de WikiText. Las referencias de otras rondas pudieron usar esas ventanas. Quedan fuera del contraste final. En cada bloque Qwen, conservar la atención y las proyecciones gate y up ya comprimidas. Propagar la nueva salida hacia el siguiente bloque. Usar W original en BF16 para recuantizar down y evaluar con acumulación FP32.

Por canal j, definir mⱼ como la media de Xⱼ². Ordenar por RMS(W[:,j]) multiplicada por la raíz de (mⱼ + media(m))/2. Usar 19 bandas de 256 canales en 0.5B y 20 de 448 en 1.5B. Para cada banda de importancia RMS s, fijar tasa a log₂(s) + λ, recortada entre 1,55 y 5,75. Resolver λ por bisección según el presupuesto real. Reservar por capa 24.000 bytes de la capacidad original en el modelo pequeño para pagar las filas protegidas. Mantener el límite original por capa en el grande.

En cada banda, con X centrada y H = XᵀX/n, usar H + 2μI con μ = tr(H)/d. Aplicar realimentación triangular, puntos E8 y rANS. La permutación ocupa dos bytes por canal. Al decodificar, permutar las columnas de la activación y sumar las salidas por bandas. Para la tabla de entrada y salida compartida, proteger la unión de 1.258 identificadores con UTF‑8 pendiente y 180 que empiezan en byte de continuación. Hay tres coincidencias. La variante de 650 conserva los 180 inicios y los primeros 470 pendientes restantes por identificador.

El recuento incluye configuración, tokenizador, matrices restantes, correctores, tablas rANS, permutaciones, índices, escalas y cabeceras. En 0.5B se eliminaron 134.400 bytes de escalas constantes para conservar el interior comprimido y proteger 650 filas dentro del presupuesto. Al comparar las variantes del modelo pequeño varía también la cobertura del vocabulario. Las tres del grande comparten las mismas filas.

Tras una interrupción de memoria, se recuperaron los pesos de partida y se repitió la descarga de los segmentos de 1.5B. Coincidieron los 28 hashes y el del segmento completo de vocabulario. Las dos variantes de 0.5B iniciales reprodujeron sus tamaños y hashes. Los flujos alternativos reconstruidos desde el paquete de pesos coinciden byte a byte con los candidatos evaluados.

Las dos ventanas de diagnóstico de 1.5B ya habían intervenido en la codificación de la base de WeightLab 7. El resultado no es independiente de aquella fase. Se comprobaron los productos por bandas frente a los densos en una entrada corta y se repitió la primera ventana con el lector portátil en cinco variantes. El cambio máximo de NLL fue menor que 0,000001 y el acierto coincidió. En el ensayo completo se usó CPU, por lotes en FP32. Se decodifican las proyecciones conforme se necesitan. No se ha demostrado una mejora de velocidad, consumo energético o memoria máxima de servicio.

## 6. Publicación y propiedad industrial

Evitar una solicitud amplia por ahora. [DASH‑Q](https://arxiv.org/html/2604.13806v1) y [TTQ](https://www.merl.com/publications/docs/TR2026-044.pdf) describen regularización de curvatura. [PolyQ](https://arxiv.org/html/2607.14618v1) distribuye precisión con información de activaciones. [SoftWater](https://arxiv.org/abs/2608.12026) estudia el reparto de tasa en las salidas. Las publicaciones [WO2025165452A1](https://patents.google.com/patent/WO2025165452A1/en), [US20260350378A1](https://patents.google.com/patent/US20260350378A1/en) y [US12792960B2](https://patents.google.com/patent/US12792960B2/en) cubren antecedentes próximos que requieren análisis reivindicación por reivindicación.

La revisión es preliminar. Quedan por establecer la [novedad](https://www.epo.org/en/legal/epc/2020/a54.html), la [actividad inventiva](https://www.epo.org/en/legal/epc/2020/a56.html) y la libertad de explotación. Se mantiene la confidencialidad. Una nota experimental negativa podría tener interés científico tras replicar el contraste de red completa con controles equivalentes.

La aportación defendible hoy es una comparación experimental reproducible de criterios locales y funcionales. El análisis documental ampliado está en PriorRobust.md. No se ha cerrado una búsqueda jurídica exhaustiva en Espacenet, PATENTSCOPE y USPTO ni un análisis de vigencia por países.

**Próximo experimento decisivo.** Congelar los archivos y medir en datos de calibración nuevos cuánto cambia la pérdida final al sustituir cada una de las 28 proyecciones por separado. Estimar después las interacciones por pares, manteniendo idénticas las filas protegidas y el presupuesto. Evaluar la política resultante en otra familia, con un control competitivo de cuatro bits, razonamiento, código, preguntas multilingües y contextos largos. Un criterio para abandonar el selector es que no supere a las 28 sustituciones en un contraste independiente con el mismo límite de bytes.

