# Órbitas de representaciones equivalentes en Pythia

Esta nota distingue tres cuestiones. La primera es qué transformaciones preservan exactamente la red en aritmética real. La segunda es cuándo la representación transformada reduce el error de una rama después de cuantizar. La tercera es qué experimento permite atribuir una mejora a la selección en calibración. La tercera parte propone controles y no presupone que se hayan ejecutado.

## 1. Convención y alcance

Los ejemplos son filas de $X$. Los pesos se almacenan como en PyTorch, con la salida en el primer eje. Una proyección es $XW^\top+\mathbf1 b^\top$. Operamos en modo evaluación. Las transformaciones se absorben en los pesos y sesgos antes de cuantizar. Se llama órbita al conjunto de parametrizaciones obtenido al aplicar un grupo de simetrías. La búsqueda suele explorar solo una lista finita de esa órbita.

Cuando el formato almacena directamente los pesos transformados, el decodificador ejecuta la misma arquitectura. No tiene que reconstruir la parametrización original. Si necesita una tabla, semilla, índice o rotación explícita, su coste se incluye en el archivo y en la medición del tiempo. Dos representaciones con la misma función en precisión infinita pueden tener distintos errores al redondear a FP16, BF16 o formatos de pocos bits.

## 2. Simetría de las neuronas intermedias de una MLP con GELU

Sea $f$ la GELU aplicada por coordenadas. Escribamos la rama como

$$
H=f(XW_1^\top+\mathbf1 b_1^\top),\qquad
Y=HW_2^\top+\mathbf1 b_2^\top.
$$

Para cualquier matriz de permutación $P$ de las neuronas intermedias, tomamos

$$
W'_1=PW_1,\quad b'_1=Pb_1,\quad W'_2=W_2P^\top,\quad b'_2=b_2.
$$

**Proposición 1.** La salida $Y$ se conserva para toda entrada.

**Prueba.** La preactivación se convierte en $(XW_1^\top+\mathbf1 b_1^\top)P^\top$. Aplicar la misma función a cada coordenada conmuta con reordenarlas. Por tanto $H'=HP^\top$ y $H'(W'_2)^\top=HP^\top PW_2^\top=HW_2^\top$. El sesgo final no cambia. En GPT-NeoX esto significa mover las filas y sesgos de «dense_h_to_4h» y las columnas correspondientes de «dense_4h_to_h» con la misma permutación.

La demostración admite cualquier activación idéntica por coordenada. Una rotación ortogonal arbitraria no conmuta en general con GELU. Tampoco se pueden invertir signos libremente, ya que GELU no es impar. Una compensación por escalado positivo tampoco es en general exacta, porque GELU no es homogénea de grado uno.

## 3. Simetría de las proyecciones de valores y salida de atención

En cada cabeza $h$ de dimensión $d_h$, sean $Q_h,K_h,V_h$ las proyecciones con sus sesgos. Sean $\mathcal R$ las rotaciones posicionales de las consultas y claves, incluido el caso de rotación parcial, y $M$ la máscara. Con softmax por filas,

$$
A_h=\operatorname{softmax}\!\left(\mathcal R(Q_h)\mathcal R(K_h)^\top/\sqrt{d_h}+M\right),
\quad V_h=XW_{V,h}^\top+\mathbf1 b_{V,h}^\top,\quad H_h=A_h V_h .
$$

Escribimos $H=[H_1\,\cdots\,H_m]$ y $Y=HW_O^\top+\mathbf1 b_O^\top$. Sea $R=\operatorname{diag}(R_1,\ldots,R_m)$, con $R_h^\top R_h=I$. Transformamos únicamente

$$
W'_{V,h}=R_hW_{V,h},\quad b'_{V,h}=R_h b_{V,h},\quad
W'_O=W_OR^\top,\quad b'_O=b_O.
$$

**Proposición 2.** La atención de Pythia conserva su salida y sus pesos de atención.

**Prueba.** Las consultas y claves, incluidos sus sesgos, se dejan intactas. En GPT-NeoX, RoPE opera sobre consultas y claves, sin actuar sobre los valores, por lo que $A'_h=A_h$. No se necesita que $R_h$ conmute con RoPE. Además $V'_h=V_hR_h^\top$, de modo que $H'_h=A_hV_hR_h^\top=H_hR_h^\top$. Al concatenar se tiene $H'=HR^\top$. La salida es $HR^\top RW_O^\top+\mathbf1 b_O^\top=Y$.

La prueba funciona con matrices de atención distintas por cabeza. Una rotación general que mezcle las dimensiones de cabezas diferentes no disfruta de esa garantía. El caso de claves y valores agrupados necesita aplicar una misma rotación de valores a todas las cabezas de consulta que compartan esos valores y compensarla en cada bloque de salida.

**Detalle de implementación.** En GPT-NeoX la salida fusionada de «query_key_value» se interpreta por cabeza con campos consecutivos Q, K, V dentro de cada cabeza. Con $h$ desde cero, las filas V son $[3hd_h+2d_h,\,3(h+1)d_h)$ y las columnas de «attention.dense» son $[hd_h,\,(h+1)d_h)$. Se rota también el segmento V del sesgo fusionado. Extraer el último tercio de todas las filas como si contuviera todos los valores sería incorrecto para este diseño. La caché de valores debe generarse en la misma base, rotarse o descartarse. Las claves no cambian. Si un cuantizador comparte escalas entre Q, K y V, cambiar V puede modificar los Q y K decodificados incluso si los originales permanecen iguales.

**Compatibilidad con el bloque residual.** Como ambas ramas conservan sus salidas sin alterar el espacio residual, no es preciso mover LayerNorm ni los embeddings. Esto vale para la suma paralela de Pythia y también para composición secuencial de ramas que individualmente preservan sus funciones. En coma flotante se debe comprobar la diferencia antes de cuantizar, por ejemplo en las salidas de rama y en los logits, porque el orden de sumación puede cambiar.

## 4. Qué cambia realmente al cuantizar

Utilizamos $S=P$ para la MLP y $S=R$ para la atención. En ambos casos $H'=HS^\top$ y $W'_2=W_2S^\top$, donde en la atención $W_2=W_O$. Sea $\widehat H'_S$ el estado que **realmente** alcanza la segunda proyección al ejecutar la versión cuantizada. Puede incluir estados de entrada ya perturbados, cuantización de la primera matriz, sesgos, activaciones o caché y cambios de Q y K. Comparar coordenadas directamente con $H$ confundiría el cambio de base con error. Para el análisis alineamos

$$
\widetilde H_S=\widehat H'_S S,\qquad
\widetilde W_S=\widehat W'_{2,S}S,\qquad
D_S=\widetilde H_S-H,\qquad E_S=\widetilde W_S-W_2.
$$

La alineación no requiere una operación durante la inferencia. Como $SS^\top=I$, la salida real antes de cualquier redondeo posterior equivale a $\widetilde H_S\widetilde W_S^\top+\mathbf1\widehat b_{2,S}^\top$. Para $\Delta b_S=\widehat b_{2,S}-b_2$ se obtiene la identidad exacta

$$
\widehat Y_S-Y
=\underbrace{D_SW_2^\top}_{U_S}
+\underbrace{\widetilde H_SE_S^\top+\mathbf1\Delta b_S^\top}_{V_S}
=D_SW_2^\top+HE_S^\top+D_SE_S^\top+\mathbf1\Delta b_S^\top.
$$

$U_S$ representa la perturbación del estado propagada por la proyección exacta. $V_S$ mide el efecto adicional de redondear la segunda matriz y su sesgo **con ese estado perturbado**. Sustituir $\widetilde H_S$ por $H$ en $V_S$ omite el producto cruzado $D_SE_S^\top$. Si el acumulador, la multiplicación o la salida introducen otro redondeo, se añade su residuo medido a $V_S$ o se informa como tercer término.

En una MLP se puede precisar la primera perturbación. Sea $\widehat X=X+\Delta X$, $F_S=S^\top\widehat W'_{1,S}-W_1$ y $e_S=S^\top\widehat b'_{1,S}-b_1$. Con $Z=XW_1^\top+\mathbf1 b_1^\top$, la perturbación de preactivación alineada es

$$
\Delta Z=\Delta X W_1^\top+\widehat X F_S^\top+\mathbf1 e_S^\top .
$$

Sin otro redondeo de activaciones, $D_S=f(Z+\Delta Z)-f(Z)$. Coordenada a coordenada es $\Delta Z$ por la pendiente secante correspondiente, o la derivada si la diferencia es cero. Para la GELU exacta $f(x)=x\Phi(x)$ se cumple $|f'(x)|\le \Phi(\sqrt{2})+\sqrt{2}\,\varphi(\sqrt{2})<1,129$, porque $f''(x)=(2-x^2)\varphi(x)$, donde $\Phi,\varphi$ son la distribución y la densidad normal estándar. Así $\|D_S\|_F\le1,129\|\Delta Z\|_F$. La constante se refiere a la GELU exacta.

En atención, llamando $\widetilde V_h$ a los valores cuantizados ya alineados y $\widehat A_h$ a los pesos efectivamente usados, se tiene

$$
D_{S,h}=(\widehat A_h-A_h)V_h+\widehat A_h(\widetilde V_h-V_h).
$$

Esta expresión distingue el error de las puntuaciones de atención del error de los valores. Con entrada común, Q y K idénticas y aritmética idéntica del softmax, desaparece el primer término. Una medición de toda la red no debe suponerlo sin comprobarlo.

## 5. Compensación y criterio por canal

Sean $u_j,v_j$ las columnas $j$ de $U_S,V_S$ y $r_j=u_j+v_j$. Las normas pueden ponderar las posiciones multiplicando cada fila por la raíz del peso de calibración. Para cada canal de salida,

$$
\|r_j\|^2=\|u_j\|^2+\|v_j\|^2+2\langle u_j,v_j\rangle .
$$

El último término es la compensación firmada entre los dos errores. Un producto interno negativo reduce la suma de energías. Para que la segunda perturbación mejore incluso la salida que usaría la segunda proyección exacta con el estado ya perturbado, es necesario y suficiente que $2\langle u_j,v_j\rangle<-\|v_j\|^2$. No se presupone independencia entre errores de redondeo.

**Criterio exacto de sustitución.** Comparemos dos representaciones $S$ y $T$ calculadas contra el mismo objetivo $Y$. Para $d_j=\widehat Y_{T,:,j}-\widehat Y_{S,:,j}$,

$$
\|r_j(T)\|^2-\|r_j(S)\|^2
=2\langle r_j(S),d_j\rangle+\|d_j\|^2.
$$

Por tanto $T$ mejora ese canal si y solo si el miembro derecho es negativo. Para una mejora total en error de Frobenius, basta y es necesario que la suma sobre canales sea negativa. La identidad permite que cambien las dos matrices. No autoriza a mezclar filas de varias bases cuando comparten el mismo estado intermedio.

**Uso local con estado fijo.** Si solo se modifica la fila $j$ de la segunda proyección y su sesgo, sea $Z_c=[\widetilde H_S,\mathbf1]$ y $\Delta\theta_j$ el ajuste de pesos y sesgo, como columna. Con $d_j=Z_c\Delta\theta_j$, la condición es

$$
2\Delta\theta_j^\top Z_c^\top r_j+\Delta\theta_j^\top Z_c^\top Z_c\Delta\theta_j<0.
$$

Si el sesgo no cambia, se retira la columna de unos. Para una dirección $d_j$ no nula y un factor libre $\lambda$, el mejor factor es $-\langle r_j,d_j\rangle/\|d_j\|^2$. En una rejilla escalar, el mejor factor permitido es el más próximo a ese valor si el efecto sigue siendo afín. Para una recuantización no lineal hay que comparar las salidas decodificadas.

**Límite de compensación.** En el problema continuo sin restricciones de la segunda matriz, minimizar $\|u_j+Z_c\theta_j\|^2$ da residuo $(I-Z_cZ_c^+)u_j$, donde $Z_c^+$ es la pseudoinversa. Solo la componente proyectada en el espacio de columnas de $Z_c$ puede cancelarse. Si hay pocas observaciones respecto a la anchura, interpolar la calibración puede ser trivial. No se deduce que exista una solución cuantizada con ese error ni que la corrección se transfiera.

**Caso de control nulo.** Si el cuantizador de la primera proyección y el del estado son equivariantes al cambio de base y el de la segunda proyección también lo es, entonces $\widehat H'_S=\widehat H_I S^\top$ y $\widehat W'_{2,S}=\widehat W'_{2,I}S^\top$. Con igual sesgo de salida el resultado coincide con el de la identidad. Una mejora requiere romper esa equivariancia, por ejemplo al cambiar qué columnas comparten una escala. En una permutación de neuronas, un cuantizador que trabaja independientemente por fila puede conmutar con la primera matriz y dejar de conmutar con la segunda por su agrupación contigua.

## 6. Método de bandas para la proyección descendente de la MLP

En esta sección $X\in\mathbb R^{n\times h}$ denota la **activación posterior a GELU obtenida del cuerpo comprimido**. La matriz descendente original es $W\in\mathbb R^{d\times h}$. Se mantienen fijos los estados y las demás ramas de la capa durante cada ajuste. Se permutan conjuntamente las filas y sesgos de la proyección ascendente cuantizada y las columnas de la descendente. La sección 2 permite integrar este orden en el archivo. Lo que cambia la función es la nueva aproximación de los pesos o el ajuste del sesgo.

### 6.1. Orden y reparto de bits bajo un modelo explícito de distorsión

Definamos $a_j=\|X_{:j}\|_2/\sqrt n$, $b_j=\|W_{:j}\|_2/\sqrt d$, $s_j=a_jb_j$. El canal $j$ contribuye a la salida sin sesgo con el producto exterior $X_{:j}W_{:j}^\top$. Su RMS sobre las $nd$ entradas es **exactamente** $s_j$. La implementación aplica un suelo numérico a $a_j$. Para una banda $G_g$ de $w=h/B$ canales, escribimos $S_g^2=w^{-1}\sum_{j\in G_g}s_j^2$.

Supongamos provisionalmente que los errores de cuantización $e_j=\widehat W_{:j}-W_{:j}$ cumplen, condicionando en $X,W$ y el reparto,

$$
\mathbb E[e_i^\top e_j]=0 \quad(i\ne j),\qquad
\mathbb E\|e_j\|_2^2=d\,\kappa b_j^2\,2^{-2r_g}\quad (j\in G_g),
$$

con $\kappa>0$ común. Al expandir la norma, los términos cruzados se anulan en esperanza y queda

$$
\frac{\mathbb E\|X(\widehat W-W)^\top\|_F^2}{nd}
=\kappa\sum_g\sum_{j\in G_g}s_j^2\,2^{-2r_g}
=\kappa w\sum_g S_g^2\,2^{-2r_g}.
$$

La ley $2^{-2r}$ modela una separación lineal entre niveles proporcional a $2^{-r}$. Es una aproximación de alta resolución que puede fallar a tasas bajas, con escalas compartidas, realimentación, códigos de longitud variable o errores correlacionados con el residual. La identidad del producto exterior no requiere estos supuestos. La expresión de distorsión esperada sí los requiere o necesita hipótesis equivalentes.

**Proposición 3.** Para el modelo anterior, con bandas de igual tamaño, tasas continuas en $[r_{\min},r_{\max}]$ y presupuesto medio factible $\bar r$, existe un óptimo conjunto de partición y tasas que agrupa los $s_j$ en orden descendente y, para $S_g>0$, usa

$$
r_g=\operatorname{clip}\!\left(c+\log_2 S_g,\,r_{\min},\,r_{\max}\right),\qquad
\sum_g r_g=B\bar r .
$$

**Prueba.** Ordenemos las bandas por tasa descendente. Si $s_i^2>s_j^2$ pero $i$ está en una banda de menor tasa $r_l$ que la banda de $j$ con tasa $r_h$, el intercambio reduce la distorsión en

$$
\kappa(s_i^2-s_j^2)(2^{-2r_l}-2^{-2r_h})>0.
$$

Si las tasas coinciden, intercambiar no cuesta nada. Cualquier reparto puede ordenarse de este modo sin aumentar el objetivo. Para las bandas ordenadas queda una suma convexa separable. En una tasa interior, la condición de estacionariedad con multiplicador común $\nu$ es $2\log(2)\,\kappa w S_g^2 2^{-2r_g}=\nu$. Despejando se obtiene la fórmula. En los extremos la condición unilateral da el recorte. Estas condiciones bastan por convexidad. La suma es continua y no decreciente en $c$, apta para bisección. Si alguna banda tiene energía cero se le da la tasa mínima hasta saturar las demás y se distribuye allí el excedente, si lo hay. El suelo numérico antes del logaritmo sustituye esas energías nulas por valores positivos diminutos.

En el caso sin recortes y con energías positivas, cada banda aporta el mismo término $S_g^2 2^{-2r_g}$. El cociente entre la distorsión propuesta y la de tasa uniforme bajo este modelo es la media geométrica de los $S_g^2$ dividida por su media aritmética. Es menor o igual que uno. Con recortes sigue siendo cierto que la solución optimizada no empeora el objetivo aproximado, pues la asignación uniforme es factible.

**Presupuesto físico.** En la versión examinada se usan ocho bandas, tasas de 1,55 a 5,75 bits por peso y límites por banda de $\lfloor r_gdw/8\rfloor$ bytes. El presupuesto medio descuenta cabeceras y una reserva. Los límites incluyen escalas y datos codificados, de modo que la tasa efectiva de símbolos difiere de $r_g$. Reordenar filas ascendentes puede cambiar la longitud de su flujo comprimido aunque conserve los mismos símbolos. La prueba de tamaño consiste en contar el archivo completo, con índices, sesgos y metadatos. El óptimo continuo no certifica el tamaño ni la optimalidad discreta.

### 6.2. Compensación del residual entre bandas

Sea $T$ la salida de referencia de la capa completa y $O$ la suma comprimida de las otras contribuciones, incluida la conexión residual. Para el sesgo descendente actual $b$, definamos $Y_*=T-O-\mathbf1b^\top$. Iniciamos $R=Y_*-XW^\top$. En esta sección el signo de $R$ es **objetivo menos salida**, el opuesto al de $r_j$ de la sección 5. Mientras se recorre el conjunto de bandas, la salida actual usa los pesos ya decodificados en las bandas procesadas y los pesos originales en las restantes. Por ello, si la banda $g$ pasa de $W_g$ a $V_g$, la actualización exacta es

$$
R^+=R+X_g(W_g-V_g)^\top .
$$

Con el objetivo local alternativo $Y_*=XW^\top$ se empieza con $R=0$ y solo se arrastran los errores creados al procesar esta proyección. La diferencia entre los objetivos mide el uso de errores previos, siempre que se igualen sesgo, presupuesto y regla de aceptación.

Sean $C=I-\mathbf1\mathbf1^\top/n$, $A=CX_g$, $D=\operatorname{diag}(a_j:j\in G_g)$ con el mismo suelo positivo de la implementación, y $\rho>0$. El ajuste continuo resuelve

$$
\min_\Delta\left\{J(\Delta)=\|CR-A\Delta^\top\|_F^2+\rho\|\Delta D\|_F^2\right\}.
$$

Derivando y usando $CA=A$ se obtiene la solución única

$$
\Delta_* = R^\top A(A^\top A+\rho D^2)^{-1}
=R^\top Z(Z^\top Z+\rho I)^{-1}D^{-1},\qquad Z=AD^{-1}.
$$

La segunda igualdad se obtiene factorizando $D$ a ambos lados de la matriz normal. Es la forma empleada con $\rho=0{,}55n$ y $\lambda=0{,}22$ en la dirección positiva. Si se omite la normalización por RMS, se usa $D=I$. La propuesta antes de cuantizar es $W_g+\lambda\Delta_*$. No hace falta centrar explícitamente $R$ en el producto porque $R^\top A=(CR)^\top A$.

**Proposición 4.** Para $0\le\lambda\le1$ la corrección continua nunca aumenta $J$ y tampoco aumenta el error centrado sin penalización. En efecto, sea $L=A\Delta_*^\top$. Las ecuaciones normales dan $\langle CR,L\rangle_F=\|L\|_F^2+\rho\|\Delta_*D\|_F^2=:q$. Al expandir,

$$
J(0)-J(\lambda\Delta_*)=\lambda(2-\lambda)q,\qquad
\|CR\|_F^2-\|CR-\lambda L\|_F^2
=\lambda(2-\lambda)\|L\|_F^2+2\lambda\rho\|\Delta_*D\|_F^2 .
$$

Esto explica el control de signo inverso. Antes de cuantizar y para $\lambda<0$ el error centrado aumenta estrictamente si $q>0$. Tras cuantizar pueden cambiar la celda, las escalas y las decisiones posteriores.

**Certificado después del redondeo.** Escribamos $E=V_g-(W_g+\lambda\Delta_*)$ y $F=AE^\top$. La ganancia centrada real es la ganancia continua anterior **más** $2\langle CR-\lambda L,F\rangle_F-\|F\|_F^2$. Basta que $\|F\|_F<\|CR\|_F-\|CR-\lambda L\|_F$ para obtener mejora estricta por desigualdad triangular. Sin esta condición aún puede haber mejora por compensación. Para el error sin centrar, la prueba necesaria y suficiente es $2\langle R,P_g\rangle_F>\|P_g\|_F^2$ con $P_g=X_g(V_g-W_g)^\top$. Ninguna de estas garantías se transfiere automáticamente a otra capa o a la pérdida de lenguaje.

**Media y sesgo.** El error total se descompone en $\|CR\|_F^2+n\|\overline R\|_2^2$, donde $\overline R$ es la media por columna. Una corrección del sesgo $b\leftarrow b+\beta\overline R$ reduce el segundo término por el factor multiplicativo $(1-\beta)^2$ en aritmética exacta, sin tocar el primero. Para $\beta=1/2$ queda una cuarta parte. Debe volver a medirse después de almacenar el sesgo en FP16. El centrado del ajuste evita penalizar la media, pero el cambio de pesos también cambia la media de la salida. Esta es otra razón para controlar el error final sin centrar.

### 6.3. Realimentación triangular dentro de una banda

La regresión previa y el redondeo triangular cumplen funciones distintas. Para el segundo, sea $H=A^\top A/n+\delta I$ con $\delta=0{,}12\operatorname{tr}(A^\top A/n)/w$ en la versión examinada. Si la banda es constante y $\delta=0$, hace falta un suelo positivo o una ruta alternativa. Sea $U$ triangular superior tal que $H=UU^\top$. Para una fila de error de pesos $e$ se tiene $eHe^\top=\|eU\|_2^2$. Si se multiplican las columnas de pesos por una diagonal positiva $M$ antes de redondear, se sustituye $e$ por $eM$ y $U$ por $M^{-1}U$. La energía se conserva. Una escala escalar adicional por fila introduce un factor cuadrático común para esa fila.

En las coordenadas normalizadas, llamemos $U_0=M^{-1}U$, $J_0$ a su diagonal por bloques de ocho y $F_0=U_0J_0^{-1}$. Entonces $F_0$ es triangular superior por bloques con identidad en la diagonal. Para la fila objetivo normalizada $z$ y la reconstruida $y$,

$$
\|(z-y)U_0\|_2^2
=\sum_k\left\|\left[z_k+\sum_{i<k}(z_i-y_i)(F_0)_{ik}-y_k\right](J_0)_{kk}\right\|_2^2.
$$

Por tanto los errores ya cometidos trasladan el punto al que se redondea el bloque $k$. Si $u=(z-y)F_0$ recoge los residuos locales, la misma recurrencia se escribe $u=z-y+u(I-F_0^{-1})$. Esta forma permite la actualización triangular que usa residuos locales. Redondear al punto euclídeo más próximo de $E_8$ minimiza exactamente el término actual si $(J_0)_{kk}(J_0)_{kk}^\top$ es un múltiplo de la identidad. En general, si el bloque es invertible, la razón de energías frente al mejor punto para **ese único término y el mismo prefijo** está acotada por $\operatorname{cond}_2((J_0)_{kk})^2$, pues la norma ponderada queda entre las normas euclídeas multiplicadas por los valores singulares extremos. Esta comparación presupone la misma escala y conjunto de puntos factibles. No optimiza los términos futuros ni el coste del flujo de entropía.

La regularización de esta factorización y la de la regresión previa son diferentes. La primera pondera el error frente al objetivo ya corregido, la segunda limita la magnitud de la corrección. La actualización entre bandas vuelve a usar la salida decodificada real. Incluso una aceptación final por capa solo garantiza que esa propuesta no empeoró la referencia local en esas entradas de calibración frente a la alternativa probada.

## 7. Control experimental que distingue representación y selección

1. **Fijar el protocolo.** Predefinir la lista de $K$ transformaciones, incluyendo la identidad, las semillas, el presupuesto total de bytes, el cuantizador, el criterio y el tratamiento de empates. Si se ajustan escalas o se aprenden transformaciones, hacerlo en un conjunto de ajuste. Reservar otro para seleccionar y un tercero independiente para la evaluación final. Mantener el mismo preprocesamiento y el mismo cuerpo anterior al comparar alternativas locales.
2. **Comprobar la simetría.** Antes de comprimir, medir desviaciones contra la identidad con la misma precisión de referencia. Verificar sesgos, orientación, índices QKV y caché. Un control de permutación y despermuta antes del cuantizador y otro de permutación que conserve los grupos ayudan a detectar errores de implementación. Un control que conserve los grupos solo es nulo si el cuantizador es invariante al orden interno.
3. **Medir el selector.** Sobre el mismo menú, comparar identidad, una elección uniforme independiente de la calibración y el ganador del criterio calibrado. Si se pueden evaluar todas las alternativas bloqueadas de antemano, usar el promedio de sus pérdidas de test como esperanza exacta de la elección uniforme. Con pérdidas menores mejores, la mejora del ganador sobre la identidad se descompone en

$$
L_{\rm test}(I)-L_{\rm test}(S^*)=
[L_{\rm test}(I)-\overline L_{\rm test}]
+[\overline L_{\rm test}-L_{\rm test}(S^*)].
$$

El primer sumando mide el efecto medio de elegir del menú. El segundo mide la ventaja de selección en ese menú. No se debe cambiar $S^*$ tras observar test. Para perplejidad, hacer esta descomposición sobre la pérdida logarítmica media y después convertir diferencias en cocientes. Cuando las decisiones se encadenan por capa, usar réplicas completas con selección aleatoria en cada capa, con la misma política de propagación, y declarar la incertidumbre de esa estimación.

4. **Igualar el esfuerzo de búsqueda.** Comparar además un ganador sobre $K$ configuraciones de escala o redondeo en la base original, con cómputo y bytes comparables. Evaluar por separado solo P, solo R y ambas. Sobre cada menú fijo comparar selectores por error de pesos, por $\|U\|_F^2+\|V\|_F^2$ y por $\|U+V\|_F^2$. Los dos últimos aíslan el uso del término de compensación si todo lo demás coincide. Guardar errores por canal, término cruzado, pérdida de calibración y pérdida de test. Reportar todo el menú o sus estadísticas predefinidas, incluidos los resultados desfavorables.
5. **Verificar el archivo.** Decodificar desde los bytes finales y repetir la evaluación sin acceso a los pesos originales salvo para puntuar la referencia. Informar por separado el coste de buscar transformaciones y el de inferir. Comparar pérdida de token, perplejidad, aciertos y tareas independientes, además del error local. Si se elige una representación distinta por canal de salida, justificar que existe un único estado intermedio compatible o contar los cálculos y metadatos adicionales.

Para las bandas, comparar el orden original, uno aleatorio y el orden por $s_j$ con tasa uniforme. Comparar después las tasas optimizadas manteniendo el orden. Para aislar la compensación, igualar las tasas, el ajuste del sesgo, la política de rechazo y el orden en los controles de $\lambda=0$, objetivo local, objetivo conjunto e inversión del signo. Si solo la variante conjunta puede conservar la capa de partida, su diferencia frente a las demás mezcla compensación con selección. Conviene informar también del sesgo por separado y del número de rechazos.

## 8. Generalización y prioridad

Si los $K$ candidatos están fijados antes de la selección y la pérdida por documento está acotada de antemano en $[0,M]$, para $n$ documentos independientes con la misma distribución, Hoeffding y una unión sobre candidatos dan, con probabilidad al menos $1-\eta$,

$$
\max_{S}|\widehat L(S)-L(S)|\le
M\sqrt{\frac{\log(2K/\eta)}{2n}}=\epsilon.
$$

El ganador empírico tiene entonces pérdida poblacional a lo sumo $\min_S L(S)+2\epsilon$, por aplicar la desigualdad al ganador y al óptimo. La conclusión es para esa misma pérdida. Si se selecciona con error de capa, esta cota no se convierte en garantía de perplejidad. Ni NLL ni MSE poseen automáticamente un límite universal. El máximo observado no sirve como límite previo. Recortar pérdidas cambia el objetivo. Ventanas contiguas de un texto no deben contarse como documentos independientes.

Si se eligen $K$ variantes en cada una de $d$ capas con la misma calibración, la familia completa podría tener hasta $K^d$ redes si todas están fijadas de antemano. Usar solo $K$ en la unión para toda la red no está justificado. Si el mismo conjunto también ajusta parámetros continuos, hace falta una validación independiente o un control específico de complejidad. Un intervalo emparejado por documentos en un corpus de test informa sobre esa población. No cubre automáticamente otros tamaños, idiomas ni tareas.

Las permutaciones de canales y las rotaciones equivalentes tienen antecedentes. La identidad de compensación es una expansión del error cuadrático. Una posible aportación experimental requeriría demostrar un criterio de selección o una construcción concreta que aporte valor adicional frente a controles de igual presupuesto. Estas pruebas por sí solas no establecen prioridad.

### Referencias útiles

- [GPT-NeoX en Transformers 4.55.4](https://github.com/huggingface/transformers/blob/v4.55.4/src/transformers/models/gpt_neox/modeling_gpt_neox.py), disposición QKV, RoPE y MLP.
- [RPTQ](https://arxiv.org/abs/2304.01089), reordenación de canales para cuantizar.
- [QuaRot](https://arxiv.org/abs/2404.00456) y [SpinQuant](https://arxiv.org/abs/2405.16406), invariancias y selección o aprendizaje de rotaciones.
- [Qronos](https://arxiv.org/abs/2505.11695), compensación de errores al cuantizar.
- [Output-Aware Rotation for INT2 KV-Cache Quantization](https://arxiv.org/abs/2608.02691), antecedente relacionado con la influencia de la proyección de salida en la cuantización de caché.
