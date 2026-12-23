# Cuantización con momentos de activación inciertos

**Resultado principal.** Si el segundo momento verdadero puede diferir del estimado hasta un radio conocido en norma de operador, la peor energía de error de una proyección lineal se obtiene sumando ese radio a la diagonal del momento estimado. Esta identidad es exacta para cualquier matriz de error ya decodificada. El reparto de bits necesita una hipótesis adicional sobre cómo varía el error de los pesos con la tasa. El paso a perplejidad exige además conocer cómo afectan esos errores al resto de la red.

La variante «pooled» usa dos contracciones distintas. La primera mezcla a partes iguales el segundo momento de cada canal y la media global. La segunda equivale, salvo escala, a mezclar un tercio de la covarianza centrada de cada banda con dos tercios de una matriz isotrópica. Esta nota deriva ambas expresiones, propone cómo estimar la contracción y explica qué se puede comprobar en los archivos comprimidos.

## 1. Riesgo exacto de una proyección

Sea $W\in\mathbb R^{m\times d}$ la proyección original y $\widehat W$ la reconstruida, ambas expresadas en el mismo orden de canales. Para una entrada columna $x$ y error $E=\widehat W-W$, la energía de error por observación es

$$
L_M(E)=\mathbb E\|Ex\|_2^2=\operatorname{tr}(E M E^\top),
\qquad M=\mathbb E[xx^\top].
$$

Se obtiene expandiendo el cuadrado y usando la linealidad de la esperanza. La fórmula vale también para una distribución empírica. Si $\mu=\mathbb E[x]$ y $C=M-\mu\mu^\top$, al añadir un cambio de sesgo $b$ queda

$$
\mathbb E\|Ex+b\|_2^2=\operatorname{tr}(ECE^\top)+\|E\mu+b\|_2^2 .
$$

Así, la covarianza centrada basta si se compensa exactamente la media, $b=-E\mu$. Sin cambio de sesgo importa el segundo momento sin centrar. Con un sesgo fijado en calibración, una desviación de media en prueba también contribuye. En particular, si $\|\mu-\widehat\mu\|_2\le u$, el término de media se acota por $(\|E\widehat\mu+b\|_2+u\|E\|_{\rm op})^2$ por desigualdad triangular.

### Teorema 1. Carga diagonal como peor caso exacto

Para $H\succeq 0$ y un radio $\rho\ge0$, definamos

$$
\mathcal U(H,\rho)=\{M\succeq0:\ \|M-H\|_{\rm op}\le\rho\}.
$$

Entonces, simultáneamente para todas las matrices de error,

$$
\boxed{\quad\sup_{M\in\mathcal U(H,\rho)}L_M(E)
=L_H(E)+\rho\|E\|_F^2=L_{H+\rho I}(E).\quad}
$$

**Demostración.** La condición espectral implica $M\preceq H+\rho I$. Por tanto $E(H+\rho I-M)E^\top$ es semidefinida positiva y su traza es no negativa. La matriz $H+\rho I$ pertenece al conjunto y consigue igualdad para cualquier $E$. En particular, la igualdad sigue siendo válida si el codificador eligió $E$ usando $H$. La afirmación estadística de que el momento futuro pertenece al conjunto necesita una justificación independiente.

Para un candidato dado, cualquier $M$ factible tal que $(H+\rho I-M)E^\top=0$ también consigue el máximo. La condición es necesaria porque la diferencia de riesgos es la norma de Frobenius al cuadrado de $(H+\rho I-M)^{1/2}E^\top$. El resultado no requiere ruido de redondeo independiente ni pesos aleatorios.

**Cuándo cambia el resultado.** Si la traza verdadera se fija en $\operatorname{tr}H$, la matriz extrema anterior deja de ser factible para $\rho>0$. La misma fórmula sigue siendo una cota superior, pero puede ser estricta. Por ejemplo, si $E^\top E=I$, la energía es la traza y permanece constante. Con una bola de Frobenius de radio $\rho$, el peor incremento exacto sería $\rho\|E^\top E\|_F$, por Cauchy–Schwarz y la perturbación positiva proporcional a $E^\top E$ cuando $E\ne0$. El tipo de incertidumbre importa.

### Comparación robusta de dos archivos

Que una alternativa tenga menor peor caso individual no implica que gane para **cada** momento admisible. Para comparar candidatos A y B con las mismas entradas y el mismo objetivo, sean

$$
D=E_A^\top E_A-E_B^\top E_B,\qquad
\Delta_H=\operatorname{tr}(HD).
$$

Una condición suficiente para que A gane estrictamente en todo el conjunto es

$$
\boxed{\quad\Delta_H+\rho\|D\|_*<0,\quad}
$$

donde $\|D\|_*$ es la suma de valores absolutos de sus autovalores. En la base propia de $D$, cada término diagonal de $M-H$ está entre $-\rho$ y $\rho$. Multiplicar por los autovalores y sumar prueba la cota. Se alcanza si $H+\rho\,\operatorname{sign}(D)\succeq0$, en particular si $H\succeq\rho I$. En ese caso el criterio también es necesario. Si $D=0$, ambos tienen el mismo riesgo para todo $M$. Para $D\ne0$ y $\Delta_H<0$, el cociente $-\Delta_H/\|D\|_*$ da un radio de victoria estricta por debajo del cual la comparación está certificada.

En bandas con pocas muestras $H$ puede ser singular. Una segunda cota útil se obtiene con $K=H+\rho I$ y $A=K^{1/2}DK^{1/2}$,

$$
\sup_{M\in\mathcal U}\operatorname{tr}(MD)
\le \min\left\{\Delta_H+\rho\|D\|_*,\,\operatorname{tr}(A_+)\right\},
$$

donde $A_+$ conserva solo los autovalores positivos. En efecto, relajar el conjunto a $0\preceq M\preceq K$ permite escribir $M=K^{1/2} P K^{1/2}$ con $0\preceq P\preceq I$ en el soporte de $K$. El proyector sobre los autovectores positivos de $A$ maximiza la traza en ese conjunto. Si $H\preceq\rho I$, la restricción inferior $M\succeq H-\rho I$ es redundante y la segunda cota es exacta. Este diagnóstico requiere errores decodificados y alineados, sin depender de un modelo de tasa.

## 2. Dos usos diferentes de la contracción

Escribamos $\bar h=\operatorname{tr}(H)/d$. Para $\tau\ge0$ se cumple

$$
H+\tau\bar h I=(1+\tau)\left[(1-\alpha)H+\alpha\bar h I\right],
\qquad \alpha=\frac{\tau}{1+\tau}.
$$

El factor exterior no cambia el mínimo de una pérdida cuadrática aislada. Para convertir una pérdida normalizada en una cota numérica del peor caso hay que restituirlo. El promedio de la diagonal solo fija la unidad del radio. Por sí solo no contiene información sobre la probabilidad de cobertura.

| Operación en el prototipo | Momento utilizado | $\tau$ | $\alpha$ |
|---|---|---:|---:|
| Importancia de canales en «pooled» | Diagonal sin centrar, media de toda la proyección | 1 | $1/2$ |
| Realimentación de «pooled» y «shrink» | Gram centrado de cada banda | 2 | $2/3$ |
| Realimentación de «plain» y «water» | Gram centrado de cada banda | 0,12 | $3/28$ |

### 2.1. Reparto de tasa

Para las filas de activaciones de calibración $X$, sea $\widehat q_j=n^{-1}\sum_i X_{ij}^2$, $\bar q=d^{-1}\sum_j\widehat q_j$ y $b_j^2=m^{-1}\|W_{:j}\|_2^2$. La variante «pooled» usa

$$
s_j^2=(\widehat q_j+\bar q)/2,\qquad
I_j=b_js_j,\qquad S_g^2=|G_g|^{-1}\sum_{j\in G_g} I_j^2 .
$$

Para ver el vínculo con el teorema, supongamos un modelo condicional de error con $\mathbb E_{\rm cod}(E^\top E)$ diagonal y entradas $m\kappa b_j^2 2^{-2r_g}$ en cada banda $G_g$, con $\kappa>0$ común. Supongamos además que esta ley de error se mantiene al variar el momento futuro en la bola. El peor caso de la energía media por salida, usando $H=X^\top X/n$ y $\rho=\bar q$, es

$$
\sup_{M\in\mathcal U}\frac1m\mathbb E_{\rm cod} L_M(E)
=\kappa\sum_g\sum_{j\in G_g}b_j^2(\widehat q_j+\bar q)2^{-2r_g}
=2\kappa\sum_g |G_g| S_g^2\,2^{-2r_g}.
$$

La misma expresión se obtiene si cada segundo momento puede aumentar como máximo $\bar q$ y todos pueden alcanzar ese límite simultáneamente. La matriz extrema del teorema 1 es común a todos los errores. Por ello, en este modelo, el orden entre esperanza y supremo no afecta al resultado.

Para bandas iguales y tasas continuas con media fijada en el intervalo permitido, existe un óptimo que ordena por $I_j$ descendente y usa

$$
r_g=\operatorname{clip}(c+\log_2 S_g,r_{\min},r_{\max}).
$$

En efecto, poner la importancia mayor en la tasa menor tiene una penalización proporcional a $(I_i^2-I_j^2)(2^{-2r_l}-2^{-2r_h})\ge0$ para $I_i\ge I_j$ y $r_l\le r_h$. Tras ordenar, el objetivo es convexo y las derivadas interiores igualan los $S_g^2 2^{-2r_g}$. El recorte impone los límites y $c$ equilibra el presupuesto. Una banda de energía cero recibe la tasa mínima salvo que sobre presupuesto después de saturar las demás.

La hipótesis diagonal y la ley exponencial son aproximaciones para el cuantizador real. Las correlaciones de redondeo, escalas compartidas, cabeceras, límites enteros de bytes y realimentación pueden cambiar tanto el orden óptimo como la tasa útil. El teorema 1 sigue siendo aplicable a la matriz reconstruida aunque falle ese modelo.

### 2.2. Realimentación dentro de una banda

En una banda de ancho $d_g$, se centra $X_g$ restando su media de calibración y se forma $H_g=X_{g,c}^\top X_{g,c}/n$. La llamada con carga 2 factoriza

$$
K_g=H_g+2\frac{\operatorname{tr}H_g}{d_g}I=U_gU_g^\top .
$$

Para una fila de error $e$ de esa banda, $eK_ge^\top=\|eU_g\|_2^2$ es exactamente la energía robusta de la parte centrada para el radio indicado. La factorización triangular traslada errores anteriores al objetivo de redondeo del bloque siguiente. Una carga positiva también evita la singularidad cuando $\operatorname{tr}H_g>0$, pues el menor autovalor de $K_g$ es al menos la carga. Si todas las columnas son constantes, la carga proporcional a la traza vale cero.

**Diferencias con una minimización exacta.** En «orbit/e8.py», la función de factorización recibe la carga como argumento. La elección 2 procede de «orbit/orbit.py». La factorización organiza el redondeo, pero el vecino de $E_8$ se escoge por distancia euclídea en coordenadas reescaladas. El bloque diagonal triangular puede inducir otra métrica. La decisión es secuencial y la escala se ajusta al flujo de entropía. La identidad robusta describe la métrica que inspira el procedimiento y permite evaluar el resultado. No demuestra que dicho algoritmo encuentre el mínimo discreto global.

La importancia implementada aplica un suelo de $10^{-7}$ al RMS antes de promediar y un suelo antes del logaritmo. «shrink» conserva orden y tasa uniformes, mientras que «pooled» cambia tanto la agrupación como las tasas. Ninguna de ambas variantes ajusta el sesgo en la versión examinada. «layer7.py» mide la salida **sin centrar** de la matriz completa de Qwen y suma 37 bandas de 512 canales. Por tanto, ni la media ni los términos entre bandas desaparecen de esa medición.

### 2.3. Qué se pierde al separar bandas

Sea $z_g=E_g(x_g-\mu_g)$ y supongamos que los momentos centrados de cada banda pertenecen a sus respectivas bolas. Con $B_g=\operatorname{tr}(E_gK_gE_g^\top)$ y sin imponer independencia,

$$
\mathbb E\Big\|\sum_g z_g\Big\|_2^2
\le \left(\sum_g\sqrt{B_g}\right)^2
\le G\sum_g B_g,
$$

donde $G$ es el número de bandas. La primera desigualdad sigue de Cauchy–Schwarz en cada producto cruzado. La segunda lo aplica a la suma de raíces. La primera puede ser exacta con una salida escalar y perturbaciones perfectamente alineadas. Con momentos cruzados nulos basta $\sum_g B_g$, y el máximo se alcanza con covarianza $\operatorname{diag}(K_1,\ldots,K_G)$. Para la salida sin centrar se añade $\|\sum_g E_g\mu_g+b\|_2^2$.

Una alternativa comprobable para **el archivo ya construido** es estimar el Gram de las salidas de error por banda, $G_{ij}^{\rm err}=\mathbb E[z_i^\top z_j]$, sobre documentos reservados. La suma de la diagonal mide el error que vería un análisis independiente. La suma de elementos fuera de ella cuantifica exactamente la compensación o amplificación omitida. Esta matriz solo requiere una fila y una columna por banda.

## 3. Elegir la contracción a partir de documentos independientes

El radio de peor caso y la contracción que minimiza el error cuadrático de estimación responden a preguntas distintas. Los coeficientes fijos anteriores no constituyen intervalos de confianza. A continuación se proponen dos procedimientos que no forman parte del código examinado.

### 3.1. Contracción para estimar momentos

Sean $Y_1,\ldots,Y_N$ estadísticas independientes e idénticamente distribuidas, con segundo momento finito y media $\Theta$. Pueden ser vectores de segundos momentos por documento o matrices simétricas. Sea $\widehat\Theta$ su promedio. En vectores, $P$ sustituye todos los canales por su media. En matrices, $P(A)=(\operatorname{tr}A/d)I$. En ambos casos $P$ es una proyección ortogonal para la norma euclídea o de Frobenius. Sea $Q=I-P$ como operador sobre estadísticas.

Consideremos $\widehat\Theta_\alpha=P\widehat\Theta+(1-\alpha)Q\widehat\Theta$. Con $V=\mathbb E\|Q(\widehat\Theta-\Theta)\|^2$ y $S=\|Q\Theta\|^2$,

$$
\mathbb E\|\widehat\Theta_\alpha-\Theta\|^2
=\mathbb E\|P(\widehat\Theta-\Theta)\|^2+(1-\alpha)^2V+\alpha^2 S .
$$

La ortogonalidad separa las dos componentes y el término cruzado de la segunda se anula por insesgadez. Derivando para un $\alpha$ fijo se obtiene $\alpha_*=V/(V+S)$ si $V+S>0$. Si ambos son cero, todos los valores coinciden. En este criterio, $1/2$ corresponde a $V=S$ y $2/3$ a $V=2S$. No se ha comprobado que esas relaciones se cumplan en los modelos examinados.

Para $N\ge2$ pueden estimarse

$$
\widehat V=\frac{\sum_i\|Q(Y_i-\widehat\Theta)\|^2}{N(N-1)},\qquad
\widehat S=\max\{0,\|Q\widehat\Theta\|^2-\widehat V\}.
$$

La primera expresión es insesgada por la identidad de la varianza muestral. La segunda lo sería sin recorte. Sustituir estos valores en el cociente da una **regla estimada** que debe validarse, pues el cociente aleatorio no hereda automáticamente el riesgo óptimo de un coeficiente fijo. Una contracción de uno se interpreta como límite isotrópico. En ese límite se usa la métrica normalizada para evitar dividir por cero al convertir a carga.

Para estimar una covarianza con media desconocida se puede usar $Y_i=(x_i-x_i')(x_i-x_i')^\top/2$ con pares de observaciones independientes de la misma ley y pares mutuamente independientes. Su esperanza es la covarianza. Centrar con la misma muestra y dividir por $n$ como en la implementación no satisface literalmente esta construcción. Las ventanas correlacionadas de un texto tampoco se vuelven independientes por contarlas como muestras distintas. El número de documentos, la ponderación por longitud y la distribución de posiciones definen la población que se estima.

### 3.2. Un radio con cobertura bajo supuestos verificables

Si para las estadísticas matriciales anteriores se conoce de antemano un límite $\mathbb E\|Y_i-\Theta\|_F^2\le v$, entonces

$$
\Pr\left\{\|\widehat\Theta-\Theta\|_{\rm op}>
\sqrt{\frac{v}{N\eta}}\right\}\le\eta .
$$

La independencia da $\mathbb E\|\widehat\Theta-\Theta\|_F^2\le v/N$. Se usa que la norma de operador no excede la de Frobenius y se aplica Markov al cuadrado. Por ejemplo, $\|Y_i\|_F\le L$ casi seguramente permite tomar $v=L^2$. Esta cota elemental puede ser holgada. Usar el máximo observado como si fuera un límite previo no ofrece la misma garantía.

Si además el momento futuro se aleja del poblacional en norma de operador a lo sumo $\gamma$, basta sumar $\gamma$ al radio por desigualdad triangular. Con probabilidad al menos $1-\eta$ el teorema 1 queda entonces certificado de manera simultánea para todos los $E$ con esas entradas fijas. Para varias bandas predefinidas se pueden repartir los niveles de fallo de forma que sumen $\eta$. Si el orden de canales se decide con los mismos datos, se puede usar una cota sobre la matriz completa que vale también sobre cualquier submatriz principal, o reservar documentos para estimar el radio tras fijar el orden. Si cambia el cuerpo que produce $x$, hay que volver a justificar la distribución de esas entradas.

## 4. Por qué el error de capa y la perplejidad pueden moverse en sentidos opuestos

Para un contexto fijo sean $z$ los logits de referencia, $p=\operatorname{softmax}(z)$, $q=\operatorname{softmax}(z+\delta)$ e $y$ el token real. La variación de pérdida logarítmica es exactamente

$$
\Delta\ell_y=-\log q_y+\log p_y
=(p-e_y)^\top\delta+\operatorname{KL}(p\|q).
$$

**Prueba.** La diferencia de logaritmos de normalizadores es $\log\sum_i p_i e^{\delta_i}$. Restarle $\delta_y$ da la variación de pérdida. Restarle $p^\top\delta$ da la KL. La diferencia entre ambas expresiones produce el término lineal.

Sea $\Pi$ la proyección ortogonal que elimina la media entre logits. Para una observación se tiene

$$
0\le \operatorname{KL}(p\|q)\le \tfrac14\|\Pi\delta\|_2^2 .
$$

En efecto, la segunda derivada de $t\mapsto\log\sum_i p_i e^{t\delta_i}$ es la varianza de $\delta_i$ bajo las probabilidades inclinadas en $t$. Esa varianza es a lo sumo un cuarto del cuadrado del rango, al evaluar el error cuadrático respecto al punto medio de los extremos. El rango al cuadrado no supera $2\|\Pi\delta\|_2^2$ por Cauchy–Schwarz. Integrar la segunda derivada con peso $1-t$ entre cero y uno prueba la cota.

Si el resto de la red es el mismo y satisface $\|\Pi\delta\|_2\le K\|\Delta h\|_2$ para las entradas comparadas, con $\mathcal E$ la media de $\|\Delta h\|_2^2$ por predicción, se deduce

$$
\log\frac{\mathrm{PPL}_{\rm nueva}}{\mathrm{PPL}_{\rm ref}}
\le \sqrt{2}\,K\sqrt{\mathcal E}+\frac{K^2}{4}\mathcal E .
$$

Se ha usado $\|p-e_y\|_2\le\sqrt2$ y Cauchy–Schwarz al promediar. Para atención causal, $\Delta h$ debe incluir todo el prefijo relevante o debe justificarse una desigualdad equivalente para secuencias completas. Si la etiqueta sigue exactamente la ley $p$ dado el contexto, el término lineal se anula en esperanza condicional. Esto no es automático en texto real. La cota es de una sola dirección y exige una constante válida del resto de la red. Una NMSE de capa por sí sola no determina $K$ ni la energía absoluta.

**Contraejemplo incluso con etiquetas del modelo de referencia.** Considérese una capa con estado original $h=(1,1)$, seguida por los dos logits $(10(h_1-1)+(h_2-1),0)$. El original predice uniformemente. La variante A suma $(-0{,}1,0)$ al estado. La B suma $(0,-0{,}2)$. El error cuadrático de A es $0{,}01$, cuatro veces menor que el de B, $0{,}04$. Las perturbaciones del primer logit son $-1$ y $-0{,}2$. Para etiquetas uniformes, el exceso medio de pérdida es $\log\cosh(1/2)$ en A y $\log\cosh(1/10)$ en B. Como $\cosh$ es creciente para argumentos positivos, **A tiene mayor perplejidad aunque su error de capa sea menor**. Con la primera clase como etiqueta real se conserva el mismo orden. No hace falta cambio de distribución ni sobreajuste para que ocurra.

## 5. Qué probar a continuación

1. Fijar primero un conjunto de documentos de ajuste, otro de selección y uno final de prueba. Mantener el mismo cuerpo anterior, coste de archivo, política de aceptación y tratamiento de sesgos entre alternativas.
2. Cruzar por separado la contracción de importancia, el orden, la tasa uniforme o variable y la carga intrabanda. Incluir la regla estimada y controles con los valores fijos. Comparar «plain» con «pooled» por sí solo no aísla ninguna de estas decisiones.
3. Medir con los bytes decodificados el error centrado, la contribución de la media, las interacciones entre bandas y, cuando se disponga de un radio defendible, la cota de comparación entre candidatos. La NMSE de dos candidatos con el mismo denominador positivo conserva el orden de sus energías de error en esa muestra.
4. Si se ejecuta la red completa, registrar por documento el término lineal de la pérdida y la KL, además de la PPL final. Así puede distinguirse una mejora local acompañada de mayor distorsión predictiva de un cambio de alineación con las etiquetas.

Estas derivaciones justifican una interpretación de los parámetros elegidos y describen pruebas posibles. No establecen que las cargas fijas sean óptimas para una población concreta, que la compresión preserve la calidad de una red completa ni que el procedimiento sea inédito.
