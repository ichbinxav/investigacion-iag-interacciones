# Cuándo una corrección de rango bajo cancela el error entre bloques

**Resultado.** En calibración, la regresión ridge de rango reducido tiene una garantía exacta para el error acumulado ponderado por la escala de cada fila, antes del redondeo. Si se ajusta solo el incremento de error del último bloque, la garantía sobre el acumulado depende de un producto escalar con el error heredado. En prueba se puede medir esa interacción sin asumir independencia de los errores. Ninguna de las dos garantías ordena necesariamente las perplejidades.

El profesor de este ensayo es Qwen2.5-7B-Instruct GPTQ-Int4 con los pesos reconstruidos para operar en FP32. Todas las diferencias se refieren a ese profesor. No equivalen a medir la distancia al modelo original antes de GPTQ.

## 1. Estado que se corrige y pérdida que se ajusta

En el bloque $b$, $T_b$ es la salida del profesor. El modelo comprimido recibe el estado $Y_{b-1}$, que ya incluye las correcciones anteriores, y produce $X_b$ antes de la corrección actual. Las matrices tienen $n$ filas de posiciones y $d$ columnas de canales. Para un solo bloque omitimos el subíndice. Sean

$$
E=T-X,\quad S_{ii}=\sqrt{\|X_{i:}\|_2^2/d+10^{-6}},\quad
Z=S^{-1}X,\quad R=S^{-1}E .
$$

$S$ es diagonal positiva. Se ajusta $W=UV$, con $U\in\mathbb R^{d\times r}$ y $V\in\mathbb R^{r\times d}$, para minimizar

$$
J(W)=\|R-ZW\|_F^2+\lambda\|W\|_F^2,\qquad
\operatorname{rango}(W)\le r,\qquad
\lambda=0{,}25\,\operatorname{tr}(ZZ^\top)/n .
$$

Se usa la suma de cuadrados, no su media. Si se divide toda la pérdida por $n$, se debe dividir también la penalización por $n$. El protocolo fija $r=24$ y ganancia $\alpha=0{,}5$. La demostración supone $Z\ne0$, de modo que $\lambda>0$. Si $Z=0$, ninguna matriz lineal puede producir una corrección distinta de cero y basta elegir $W=0$.

La actualización en aritmética real cumple

$$
\boxed{Y=X+\alpha S(ZU)V=X+\alpha XUV.}
$$

La restauración de la escala cancela la normalización en la función aplicada. Durante el ajuste la escala sí importa, pues $\|R-ZW\|_F^2=\sum_i\|E_{i:}-X_{i:}W\|_2^2/S_{ii}^2$. También afecta a $\lambda$. Si se quiere ajustar el error sin ponderar, se toma $S=I$ desde el principio. Normalizar solo la entrada y no restituir su escala daría otra función.

## 2. Solución exacta del problema restringido

Sean $K=ZZ^\top$, $A=Z^\top Z+\lambda I$ y $C=A^{-1/2}Z^\top R$. La raíz de $A$ es la simétrica positiva. Se construye $V$ con filas ortonormales que son las $r$ direcciones propias principales de

$$
C^\top C=R^\top K(K+\lambda I)^{-1}R.
$$

Entonces una solución es

$$
U=Z^\top(K+\lambda I)^{-1}RV^\top,\qquad W_*=UV.
$$

Para calcular estas expresiones basta resolver sistemas. Si hay empates en el corte, puede haber varios óptimos. Si el rango efectivo es menor que $r$, las direcciones de valor singular cero son prescindibles.

**Demostración.** Completando el cuadrado,

$$
J(W)=\|R\|_F^2-\|C\|_F^2+\|A^{1/2}W-C\|_F^2 .
$$

Multiplicar por $A^{1/2}$ conserva el rango. Para una base de filas ortonormal $V$ fijada, la mejor aproximación a $C$ con filas en su subespacio es $CV^\top V$ por proyección ortogonal. La energía capturada es $\operatorname{tr}(VC^\top CV^\top)$. En la base propia de $C^\top C$ esta traza es una suma de autovalores con coeficientes entre cero y uno que suman $r$. El máximo se alcanza eligiendo los $r$ mayores. Así $W_*=A^{-1}Z^\top RV^\top V$. La identidad $AZ^\top=Z^\top(K+\lambda I)$ da la fórmula dual anunciada. El ahorro en la pérdida penalizada es

$$
J(0)-J(W_*)=\sum_{i=1}^{r}\sigma_i(C)^2.
$$

**Implementación en el espacio de observaciones.** La función «fit» de «blocks.py» diagonaliza $K=P\operatorname{diag}(k)P^\top$ y forma $H=\operatorname{diag}(\sqrt{k/(k+\lambda)})P^\top R$. Como $H^\top H=C^\top C$, para cada autovector unitario $f_i$ de $HH^\top$ con autovalor positivo $\nu_i$, la fila $f_i^\top H/\sqrt{\nu_i}$ proporciona la dirección de salida buscada. Así se diagonalizan matrices de $n\times n$ con $n=768$ en vez de $d\times d$ con $d=3584$. En el código, la normalización inicial se calcula en FP32 antes de convertir a FP64 para resolver. Los recortes numéricos de los autovalores cerca de cero y las normas cerca de cero pueden apartar el resultado del óptimo ideal.

**Qué truncamiento es válido.** La SVD se trunca después de transformar la métrica. Truncar directamente $A^{-1}Z^\top R$ puede dar otra respuesta. Con $Z=\operatorname{diag}(3,1)$, $R=\operatorname{diag}(10/3,4)$, $\lambda=1$ y rango uno, el ridge sin restricción es $\operatorname{diag}(1,2)$. Su truncamiento conserva el segundo eje y ahorra 8 unidades de pérdida penalizada. La solución de rango reducido conserva el primero y ahorra 10. Este ejemplo usa una penalización ilustrativa.

Si se fijan direcciones de entrada y salida de columnas ortonormales $P,Q$ y solo se admite $W=PMQ^\top$, las ecuaciones normales dan $M=(P^\top A P)^{-1}P^\top Z^\top RQ$. Esta variante resuelve exactamente el problema en esos subespacios. Su ahorro no puede superar al del mejor subespacio del mismo rango.

### Reducción en calibración con ganancia amortiguada

Escribamos $P_*=ZW_*$ y usemos $\langle A,B\rangle=\operatorname{tr}(A^\top B)$. La curva $tW_*$ sigue siendo factible y su pérdida es mínima en $t=1$. Derivando se obtiene

$$
\langle R,P_*\rangle=\|P_*\|_F^2+\lambda\|W_*\|_F^2 .
$$

Por expansión del cuadrado, la mejora en error ponderado, sin contar la penalización, es

$$
\boxed{\|R\|_F^2-\|R-\alpha P_*\|_F^2
=\alpha(2-\alpha)\|P_*\|_F^2+2\alpha\lambda\|W_*\|_F^2.}
$$

Con $\alpha=1/2$ el resultado es $0{,}75\|P_*\|_F^2+\lambda\|W_*\|_F^2$. La mejora es estricta si $W_*\ne0$. También vale para el ajuste en direcciones fijas porque la misma curva es factible. La optimalidad de $W_*$ para $J$ no implica que $\alpha W_*$ minimice $J$.

**Contraejemplo de ponderación.** Con una columna, $X=(1,10)^\top$ y $E=(1,0)^\top$, la regla del protocolo de rango uno produce $W_*\simeq4/9$. Con $\alpha=1/2$ el error cuadrático ponderado baja de aproximadamente 1 a 0,654321, mientras que el error cuadrático bruto sube de 1 a 5,543205. Por eso se debe indicar la métrica al informar de una mejora.

## 3. Cancelación entre bloques

Definamos el error anterior $e_{b-1}=T_{b-1}-Y_{b-1}$, los errores antes y después de corregir $e_b^-=T_b-X_b$, $e_b^+=T_b-Y_b$ y la actualización efectiva $c_b=Y_b-X_b$. La diferencia de incrementos es

$$
D_b^-=(T_b-T_{b-1})-(X_b-Y_{b-1})=e_b^--e_{b-1},\qquad
D_b^+=D_b^--c_b=e_b^+-e_{b-1}.
$$

**Identidad de cancelación.** En cualquier conjunto de datos y con cualquier aritmética para producir los estados, al medirlos en una precisión común se cumple

$$
\|e_b^\pm\|_F^2-\|e_{b-1}\|_F^2
=\|D_b^\pm\|_F^2+2\langle e_{b-1},D_b^\pm\rangle .
$$

El producto escalar negativo representa cancelación parcial. Para que el error acumulado sea menor que al entrar en el bloque se necesita y basta que $2\langle e_{b-1},D_b^\pm\rangle<-\|D_b^\pm\|_F^2$. Un coseno negativo por sí solo no basta. Si ambas normas son positivas, el umbral del coseno es $-\|D_b^\pm\|_F/(2\|e_{b-1}\|_F)$. Si alguna norma es cero se usa el producto sin dividir. Invertir simultáneamente el signo de todos los errores no cambia el diagnóstico.

La ganancia inmediata de la corrección frente al **mismo bloque y la misma entrada** es

$$
\boxed{\|e_b^-\|_F^2-\|e_b^+\|_F^2
=2\langle e_{b-1},c_b\rangle+2\langle D_b^-,c_b\rangle-\|c_b\|_F^2.}
$$

El primer término mide alineación con el error heredado y el segundo con el cambio de error de este bloque. Ambos son observables fuera de muestra. Para una versión ponderada se multiplican **todos** los términos por la misma $S_b^{-1}$ antes de formar productos escalares. No se pueden restar directamente errores normalizados con escalas distintas. El incremento $D_b^-$ mezcla la perturbación de los pesos con el efecto de recibir una entrada ya alterada. Para medir solo la primera sobre la entrada del profesor se necesitaría ejecutar el bloque comprimido $Q_b$ también sobre $T_{b-1}$ y separar

$$
e_b^-=[T_b-Q_b(T_{b-1})]+[Q_b(T_{b-1})-Q_b(Y_{b-1})].
$$

**Cómo leer los diagnósticos.** La función «diagnostics» de «blocks.py» registra errores con el signo comprimido menos profesor. El producto del error previo por el incremento conserva su signo. Los productos de un error por la corrección cambian de signo respecto de esta nota. Para una fila $s$ de «stats» con columnas desde cero, se debe observar $s_5\simeq s_2+s_3+2s_4$ y $s_5-s_8\simeq-2s_6-s_7$. La contribución heredada a esa ganancia es $-2s_9$ y la del incremento es $-2(s_6-s_9)$. Las diferencias pequeñas incluyen redondeo de la suma de la corrección en FP32. La mejora ponderada observada es $s_{12}-s_{11}$. La rama 1 es el control sin corregir, la 2 ajusta el acumulado y la 3 el incremento. En bloques posteriores, las ramas 2 y 3 ya llegan con estados diferentes. Para la reducción inmediata se compara cada rama consigo misma antes y después de corregir.

### Por qué ajustar solo el incremento puede destruir una cancelación

Fijemos las mismas entradas y llamemos $B=S^{-1}e_{b-1}$, $L=S^{-1}D_b^-$, de modo que $R=B+L$. Sea $W_L$ el ajuste de rango reducido con objetivo $L$ y $P_L=ZW_L$. La identidad de la sección 2 aplicada a $L$, seguida de una expansión, da en calibración

$$
\|R\|_F^2-\|R-\alpha P_L\|_F^2
=\alpha(2-\alpha)\|P_L\|_F^2+2\alpha\lambda\|W_L\|_F^2
+2\alpha\langle B,P_L\rangle .
$$

Para $\alpha>0$, el ajuste local empeora el acumulado exactamente cuando

$$
\langle B,P_L\rangle<-(1-\alpha/2)\|P_L\|_F^2-\lambda\|W_L\|_F^2 .
$$

Un caso extremo es $X=1$, $e_{b-1}=1$ y $D_b^-=-1$. El error antes de corregir ya es cero. El ajuste acumulado propone cero. El ajuste local con la penalización del protocolo da $W_L=-0{,}8$ y, al aplicarlo con ganancia 0,5, introduce un error cuadrático bruto de 0,16. Este ejemplo prueba una posibilidad. El signo y tamaño del efecto en una red real deben medirse.

## 4. Condición exacta de transferencia y prueba de interacción

Con factores y ganancia congelados, en una muestra nueva definamos $P=ZW$ y el residual objetivo $R$ de esa muestra. La mejora ponderada es

$$
G(\alpha)=2\alpha\langle R,P\rangle-\alpha^2\|P\|_F^2 .
$$

Para $P\ne0$ y $\alpha>0$, la mejora es estricta si y solo si $\langle R,P\rangle>\alpha\|P\|_F^2/2$. La mejor ganancia escalar libre en esa muestra es $\langle R,P\rangle/\|P\|_F^2$, recortada al intervalo admisible si se impone uno. Para $P=0$ no hay cambio. Las mismas fórmulas sin ponderar usan $E$ y $XW$. Elegir la ganancia con la prueba convertiría esa muestra en ajuste. Una sola ganancia compartida entre bloques encadenados no se puede optimizar con este cociente si al cambiarla también cambian las entradas posteriores.

**Cota de transferencia.** Para el conjunto $j$ con $n_j$ posiciones definamos $C_j=Z_j^\top R_j/n_j$ y $H_j=Z_j^\top Z_j/n_j$. Sean $\Delta C$ y $\Delta H$ las diferencias de prueba menos calibración. La diferencia de mejoras medias para el mismo $W$ cumple

$$
\frac{G_{\rm prueba}}{n_{\rm prueba}}-\frac{G_{\rm cal}}{n_{\rm cal}}
=2\alpha\langle W,\Delta C\rangle-\alpha^2\operatorname{tr}(W^\top\Delta H W).
$$

Su valor absoluto se acota por

$$
2|\alpha|\|W\|_*\,\|\Delta C\|_{\rm op}
+\alpha^2\|W\|_F^2\,\|\Delta H\|_{\rm op}.
$$

La primera desigualdad se obtiene expandiendo $W$ en vectores singulares unitarios. La segunda aplica la cota espectral a cada columna. Aquí $\|W\|_*$ es la suma de valores singulares y es a lo sumo $\sqrt r\|W\|_F$. Si la mejora media de calibración supera esta cota, se conserva su signo. La identidad también permite sustituir momentos de prueba por momentos poblacionales si existen. Sin límites independientes sobre ambas diferencias no hay una garantía estadística. Estabilizar solo el Gram $H$ no controla la correlación con el residual $C$.

### Interacción con correcciones anteriores

Para distinguir el efecto de las correcciones anteriores del efecto de la actual se necesitan cuatro recorridos emparejados. Se fijan datos, pesos comprimidos y factores de corrección. El primer índice $i$ apaga o enciende las correcciones previas y el segundo $j$ la actual. Sea $X_i$ el estado antes de la actual, $E_i=T-X_i$, $P_i=X_iW$ y $L_{ij}=\|E_i-j\alpha P_i\|_F^2$. Definamos

$$
I=(L_{10}-L_{11})-(L_{00}-L_{01}).
$$

Un $I>0$ indica que la corrección actual aporta mayor reducción de error cuando están activas las previas. Para $H=X_1-X_0$, $\Delta P=P_1-P_0=HW$,

$$
I=-2\alpha\langle H,P_1\rangle
+2\alpha\langle E_0,\Delta P\rangle
-\alpha^2\langle P_1+P_0,\Delta P\rangle .
$$

Se obtiene sustituyendo $E_1=E_0-H$ en las dos ganancias. Si se congela artificialmente la predicción $P_1$ en ambas ramas solo queda el primer término. Esta intervención adicional aísla el cambio de residual. El producto escalar de la sección 3, disponible en un único recorrido, no sustituye al contraste de cuatro recorridos.

Para medir interacción en pérdida final, se continúa desde cada estado con el mismo resto de la red, manteniendo fijas las decisiones posteriores, y se sustituyen los $L_{ij}$ por NLL. La definición de $I$ se conserva, pero la expansión cuadrática anterior deja de ser válida. Reajustar factores por separado compara procedimientos de entrenamiento y cambia la pregunta. En ambos casos conviene informar diferencias por secuencia y remuestrear unidades independientes. Este apartado propone un control y no presupone que se haya ejecutado en el modelo real.

## 5. Propagación hasta capas posteriores

Sea $A_b=I+\alpha_b W_b$, de modo que la rama corregida es $F_b(H)=Q_b(H)A_b$. Supongamos que entre las entradas comparadas $Q_b$ tiene constante de Lipschitz $K_b$ en norma de Frobenius, incluyendo toda la secuencia necesaria para la atención causal. Sea $\epsilon_b=\|T_b-F_b(T_{b-1})\|_F$. Añadiendo y restando $F_b(T_{b-1})$ y aplicando la desigualdad triangular,

$$
\|e_b^+\|_F\le\epsilon_b+k_b\|e_{b-1}\|_F,\qquad
k_b=K_b\|A_b\|_{\rm op}\le K_b(1+|\alpha_b|\|W_b\|_{\rm op}).
$$

Tras $B$ bloques,

$$
\|e_B^+\|_F\le
\|e_0\|_F\prod_{b=1}^{B}k_b+
\sum_{b=1}^{B}\epsilon_b\prod_{j=b+1}^{B} k_j .
$$

El error inicial puede incluir la tabla de entrada. Si se mide una discrepancia adicional de aritmética $\nu_b=\|Y_b-Q_b(Y_{b-1})A_b\|_F$, se suma a $\epsilon_b$. La cota puede ser muy holgada. En particular, si $r<d$ hay direcciones no nulas que $W_b$ anula al multiplicar por la derecha y que $A_b$ deja intactas. Así $\|A_b\|_{\rm op}\ge1$ y la corrección sola no puede ser una contracción estricta en todas las direcciones.

Una cota alternativa en una trayectoria observada usa $\gamma_b=\|e_b^+\|_F/\|e_b^-\|_F$ cuando el denominador es positivo. Con $\epsilon_b^0=\|T_b-Q_b(T_{b-1})\|_F$ se tiene $\|e_b^+\|_F\le\gamma_b(\epsilon_b^0+K_b\|e_{b-1}\|_F)$. Si el denominador es cero, el error de salida es $\|c_b\|_F$. Los $\gamma_b$ dependen de la trayectoria y no pueden extrapolarse sin validación.

## 6. Almacenamiento FP16 y cálculo FP32

Para una diagonal positiva $D$, los factores $U'=UD$ y $V'=D^{-1}V$ conservan el producto. Si ambas normas son positivas, elegir $D_{ii}=\sqrt{\|V_{i:}\|_2/\|U_{:i}\|_2}$ iguala las normas correspondientes y minimiza $D_{ii}^2\|U_{:i}\|_2^2+D_{ii}^{-2}\|V_{i:}\|_2^2$ por la desigualdad entre medias aritmética y geométrica. Un par con producto cero se puede anular. El reequilibrado no garantiza el menor error después de redondear.

Con $\widehat U=U'+\delta U$, $\widehat V=V'+\delta V$ ya leídos de FP16 y $\widehat W=\widehat U\widehat V$, para $Z$ fijo,

$$
\|Z(\widehat W-W)\|_F\le
\|Z\|_{\rm op}
\left(\|\delta U\|_F\|V'\|_{\rm op}
+\|\widehat U\|_{\rm op}\|\delta V\|_F\right).
$$

Se usa $\widehat W-W=\delta U V'+\widehat U\delta V$, que incluye el producto de errores. Si el redondeo binario FP16 es al más cercano, con subnormales y sin desbordamientos, cada entrada $v$ tiene error a lo sumo $2^{-11}|v|+2^{-25}$. Es preferible medir las diferencias de los factores decodificados y comprobar que son finitos.

La cota anterior separa el almacenamiento y supone productos exactos. Para incluir FP32, sea $D_c=S^{-1}(Y_{\rm real}-X)-\alpha ZW$ la diferencia total de actualización en la métrica ponderada. Si $G_{\rm ideal}$ es la mejora sin redondeo,

$$
G_{\rm real}=G_{\rm ideal}+2\langle R-\alpha ZW,D_c\rangle-\|D_c\|_F^2.
$$

Basta $G_{\rm ideal}>2\|R-\alpha ZW\|_F\|D_c\|_F+\|D_c\|_F^2$ para conservar mejora estricta. Se puede medir $D_c$ en una muestra pequeña con referencia de mayor precisión. Para el error bruto se reemplazan $Z,R$ por $X,E$ y no se aplica $S^{-1}$ a la actualización. La equivalencia algebraica entre normalizar y restituir la escala y aplicar el producto directo no garantiza igualdad bit a bit en FP32.

Los dos factores FP16 cuestan $4dr$ bytes por bloque. Para $d=3584$ y $r=24$ son 344.064 bytes por bloque y 9.633.792 bytes en 28 bloques. A esta cifra deben añadirse cabeceras, índices y cualquier escala o ganancia serializada. Se debe contar el archivo íntegro al calcular bits por parámetro. El denominador usa los parámetros originales únicos, sin inflarlo con los coeficientes añadidos.

## 7. Un error oculto menor puede empeorar la pérdida de lenguaje

Para logits de referencia $z$, cambio $\delta$, $p=\operatorname{softmax}(z)$, $q=\operatorname{softmax}(z+\delta)$ y token observado $y$,

$$
-\log q_y+\log p_y=(p-e_y)^\top\delta+\operatorname{KL}(p\|q).
$$

Aquí $e_y$ es el vector indicador de la clase. La identidad se obtiene restando $\delta_y$ o $p^\top\delta$ del mismo cambio de logaritmo del normalizador. La pérdida observada depende del token y de la dirección del cambio en logits. Incluso si las etiquetas siguen exactamente a $p$ y el término lineal se anula en esperanza, la dirección del error oculto sigue importando.

**Ejemplo con la propia regla de ajuste.** Entrenemos con una fila $X=(0,1)$ y $E=(1{,}25,-2{,}5)$. Con rango uno y $\lambda=0{,}25\operatorname{tr}(ZZ^\top)$, la primera fila de $W_*$ es cero y la segunda es $(1,-2)$. En prueba, $X=(0,2)$ y $T=(0,0)$. Con ganancia $1/2$ se obtiene $Y=(1,0)$. El error cuadrático oculto baja de 4 a 1.

Tomemos como salida los logits $(10h_1+h_2,0)$. El profesor es uniforme. La primera puntuación sube de 2 a 10. La pérdida del segundo token, $\log(1+\exp(z_1))$, sube de 2,126928 a 10,000045 nats. La KL desde la distribución del profesor, $\log\cosh(z_1/2)$, sube de 0,433781 a 4,306898. La perplejidad es la exponencial de la NLL media, por lo que también empeora. Este contraejemplo no predice el resultado de Qwen. Muestra por qué se necesita medir la red completa frente al profesor y frente al mismo cuerpo sin correcciones.

## 8. Verificación reproducible

El programa «teoria_test.py» usa NumPy, datos sintéticos pequeños y una semilla fija. Compara la solución dual con una implementación independiente basada en Cholesky y SVD. Comprueba el rango 24, la ganancia amortiguada, la transferencia, la pérdida por redondeo, la interacción, la cota de propagación en cinco bloques y los contraejemplos. No carga pesos ni evalúa el modelo real.

Desde la raíz del proyecto se ejecuta con el siguiente comando.

~~~sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=$PWD/.deps python -B ten/teoria_test.py
~~~

El paso de estas comprobaciones verifica ejemplos numéricos de las identidades. Las afirmaciones generales descansan en las demostraciones y sus supuestos. La novedad, la calidad en datos externos y los tiempos de ejecución del modelo completo requieren evidencia adicional.
