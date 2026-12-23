# Cuánto puede corregir una intervención localizada

**Resultado matemático condicional y aplicación empírica.** Las identidades de probabilidad y la no negatividad de la pérdida son elementales. El interés es su uso para descartar soluciones parciales con los archivos medidos. Las fórmulas parten de puntuaciones en contexto verdadero y con la segmentación fijada. No se afirma prioridad matemática.

## 1. Partición verificable de la pérdida

Sea $A$ el conjunto de posiciones en las que el token leído acaba en un prefijo de un carácter UTF-8 que requiere al menos otro byte. Exigimos que el byte inicial del carácter esté en ese mismo token. Sea $C$ el conjunto de ID cuyo primer byte está en el intervalo hexadecimal 80–BF. El contexto y el siguiente token proceden de una secuencia válida, sin token especial intermedio. Por la [sintaxis de UTF-8](https://www.rfc-editor.org/rfc/rfc3629#section-4), si $t$ pertenece a $A$, su siguiente token $y_t$ pertenece a $C$. El programa comprueba esa implicación en todas las posiciones de cada muestra multilingüe. No exige la recíproca. Tampoco asegura que cada miembro de $C$ sea admisible tras un prefijo concreto.

Para un modelo $q$ de logits finitos, definimos $g_t=-\ln q_t(C)$ y $h_t=-\ln q_t(y_t\mid C)$ en $A$. Entonces

$$
T L_q = G+H+R,\quad G=\sum_{t\in A} g_t,\quad H=\sum_{t\in A}h_t,\quad
R=\sum_{t\notin A}-\ln q_t(y_t).
$$

**Prueba.** La regla del producto da $q_t(y_t)=q_t(C)q_t(y_t\mid C)$. Tomando logaritmos negativos y sumando se obtiene la identidad. El cálculo usa diferencias entre logaritmos de sumas de exponenciales. No hace falta formar explícitamente una probabilidad tan pequeña como $e^{-487}$ en precisión simple.

## 2. Dos límites para un modelo ya fijado

**Proposición.** Dejando intactas las predicciones fuera de $A$, cualquier método que solo pueda elevar todos los logits de $C$ por el mismo escalar en cada posición de $A$ alcanza como ínfimo de perplejidad $\exp((H+R)/T)$. Cualquier intervención que pueda cambiar arbitrariamente las distribuciones en $A$, con las demás fijas, tiene la cota más optimista $\exp(R/T)$.

**Prueba.** El desplazamiento $b_t$ conserva los cocientes dentro de $C$. La nueva masa del conjunto es $p e^{b_t}/(1-p+p e^{b_t})$ con $p=q_t(C)$. Al mandar $b_t$ a infinito la masa tiende a uno y desaparece $G$, mientras $H$ permanece. En el caso libre, cada término de pérdida es no negativo. Un oráculo que pusiera masa uno en cada etiqueta real de $A$ anularía $G+H$. Un modelo de logits finitos puede aproximar esa construcción en una tabla por posición, que es una relajación optimista y no un predictor desplegable. Si dos contextos idénticos tienen etiquetas diferentes, la tabla puede ser inalcanzable para una sola función del contexto. La desigualdad persiste.

Si $R/T\ge L_4+\ln(1{,}02)$, la segunda clase entera falla el criterio estricto sobre esa muestra. Si la desigualdad se invierte, el argumento deja abierta la viabilidad de un método real. Con $m=|A|<T$, la reducción media adicional imprescindible en las demás posiciones, aun dando por perfecta la parte marcada, tiene ínfimo

$$
\max\left(0,\frac{R-T(L_4+\ln(1{,}02))}{T-m}\right).
$$

Cuando $m=0$ la cota es la PPL actual y cuando $m=T$ la cota del oráculo es uno. Si se permite modificar representaciones internas o filas de salida para todos los contextos, también puede cambiar $R$. Precisamente por ello **esta prueba no acota a todo compresor de 2,5 bits**. La anotación por bytes orienta dónde intervenir, sin imponer que los efectos sean locales.

En UD A, Pythia-1B protegido y sin cambio de capas internas, $T=1024$, $m=140$. Se obtiene PPL 35,326, límite de desplazamiento 35,235 y límite de oráculo 26,446, con umbral 16,410. Aun resolviendo los 140 casos, hay que reducir la pérdida de las 884 posiciones restantes en más de 0,5527 nats por posición. En 70M el oráculo alcanza como mínimo 85,631 frente a 41,462 admisibles. Los números proceden de sumas en coma flotante. Las desigualdades formales no certifican el redondeo de cada multiplicación del modelo. Véanse lower.py y bounds.csv.

## 3. Efecto exacto de proteger una fila de salida

Fijado el estado oculto, al reemplazar filas $S$ se producen cambios $d_{tv}$ en sus logits, nulos fuera de $S$. La variación de pérdida en un token es

$$
\Delta\ell_t = \ln\left[1+\sum_{v\in S} q_t(v)(e^{d_{tv}}-1)\right]-d_{t y_t}.
$$

Se obtiene dividiendo las dos constantes de normalización y restando la variación del logit correcto. La condición necesaria y suficiente para mejorar esa predicción es que el incremento del logit correcto supere el primer término. Una fila puede perjudicar incluso si nunca se observa como respuesta. Esto justifica puntuar también textos sin caracteres partidos. Con dos grupos disjuntos y sumas respectivas $U,V$ dentro del logaritmo, la diferencia mixta en pérdida es $\ln[(1+U+V)/((1+U)(1+V))]$. El signo depende del producto $UV$ y la ganancia de dos reparaciones en general no es la suma de las individuales.

Un cambio en la entrada puede alterar todos los estados posteriores. Para medir su interacción con la salida se usan cuatro modelos físicos por separado. En UD A, Pythia-70M con bandas y vector compartido, estimamos $L_{ambas}-L_{entrada}-L_{salida}+L_{ninguna}=-0,01695$ nats por posición. El intervalo exploratorio por ventanas es [−0,02938, −0,00387]. Se compara la misma arquitectura con y sin los dos registros de reparación. No se ha ajustado por comparaciones múltiples.

## 4. Coste y condiciones de uso

Identificar las fronteras cuesta tiempo lineal en el número de bytes del vocabulario con un contador de hasta tres continuaciones pendientes. Para $m_i$ y $m_o$ filas en dos tablas independientes de dimensión $d$, los registros del prototipo 1B ocupan $2(d+1)(m_i+m_o)+10$ bytes. Hay dos prefijos de longitud de cuatro bytes, dos etiquetas de formato de un byte, índices de dos bytes y componentes FP16. El directorio comprimido se mide de nuevo al terminar. Para 409 y 75 filas y $d=2048$ se obtienen 1.983.442 bytes. Se guardó además el código anterior de las filas, que queda en el conteo. En 70M las filas se codifican con E8 y rANS y ocupan 186.378 bytes con sus índices. La posición máxima de fila debe caber en 16 bits. Con un vocabulario mayor hay que cambiar la codificación de índices y medir de nuevo.

La reutilización del vector de proyección evita repetirlo cincuenta veces. En 70M se redondean los coeficientes del vector compartido a FP16, una operación con pérdida que se aísla mediante el control compact. En 1B, straight conserva los coeficientes FP32. Por invariancia de softmax, restar la misma media vectorial a todas las filas no cambia ninguna probabilidad. Al sustituir solo algunas hay que mantener la misma convención de centrado que en las demás. El ensayo provisional 1000_utf omitió ese paso y se conserva como diagnóstico. El análisis compara 1000_utfc o 1000_straight, ambos corregidos.

Estas reparaciones pertenecen al archivo de pesos. El lector carga solo las filas reparadas y aplica sustituciones. La versión de referencia decodifica matrices por grupos. El prototipo de producto directo acumula los productos E8 sin formar la matriz completa, sobrescribe los logits de las filas reparadas y solo decodifica el bloque de entrada solicitado. Nunca consulta la etiqueta para decidir una corrección.
