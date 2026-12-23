# Cuánto puede reducirse el tamaño en una rejilla de 16 modelos

La pregunta principal del barrido es qué modelo completo ocupa menos y mantiene la degradación de perplejidad **por debajo del 2 %** frente al mejor control de cuatro bits válido. Hay tres resultados distintos que conviene publicar juntos.

- El **mínimo observado** es el coste más bajo que cumple en las ventanas medidas.
- El **mínimo con respaldo simultáneo** usa un límite superior de incertidumbre que considera la selección entre las 16 tasas y los controles. Puede no existir en la rejilla.
- El **compromiso** es el punto más cercano al ideal de menor tamaño y menor pérdida con las escalas y pesos descritos en el protocolo. Se calcula también entre los candidatos que cumplen el umbral.

Una pérdida pequeña en una muestra concreta no delimita el mínimo que podría lograr otro cuantizador. El análisis compara los modelos medidos y se refiere al almacenamiento. No mide memoria de ejecución, velocidad ni equivalencia general de capacidades.

## 1. Unidad de medida y costes

Cada fila de la matriz de candidatos contiene la NLL media en nats de cada ventana, con las etiquetas del token siguiente. Los controles se puntúan sobre exactamente las mismas entradas y etiquetas, en el mismo orden y con el vocabulario completo. La puntuación de un control histórico solo es comparable si se ha verificado esa alineación. Las tasas declaradas por el fabricante pueden excluir tablas FP16 u otros datos. Hay que declarar la variante de cada control y su tamaño efectivo.

Sea $B_i$ el número de bytes del candidato $i$ ya serializado, con índices, escalas, tablas, correcciones, cabeceras, configuración y tokenizador. Para $N$ parámetros aprendidos únicos originales, la tasa es $b_i=8B_i/N$. Ordenar por bytes o por tasa efectiva produce el mismo orden si $N$ es común. El tope asignado a cada candidato sirve para verificar que no se ha excedido su presupuesto. La selección usa el tamaño efectivo, sin redondear a la etiqueta nominal. El barrido se refiere a 16 candidatos válidos. Si falta uno, no se lo sustituye por una réplica ni se afirma haber medido los 16.

Sean $\ell_{it}$ y $r_{ct}$ las NLL por ventana del candidato $i$ y del control $c$. Usamos pesos $w_t>0$ con suma uno. Para comparar perplejidad por token, se pondera por número de predicciones válidas. Las ventanas de 128 predicciones de este protocolo reciben el mismo peso. Definimos

$$
\widehat L_i=\sum_t w_t\ell_{it},\quad
\widehat R_c=\sum_t w_tr_{ct},\quad
\widehat D_{ic}=\sum_t w_t(\ell_{it}-r_{ct}).
$$

La PPL estimada es $\exp(\widehat L_i)$ y el cambio porcentual frente al control es $100[\exp(\widehat D_{ic})-1]$. Se promedian pérdidas antes de exponenciar. El signo negativo favorece al candidato.

## 2. Qué significa «frente al mejor control»

El control global observado es $\hat c=\arg\min_c\widehat R_c$. Se usa el primero en el orden de entrada si hay empate. La identidad

$$
\widehat D_i=\widehat L_i-\min_c\widehat R_c
=\max_c\widehat D_{ic}=\widehat D_{i\hat c}
$$

prueba que, **puntualmente**, cumplir frente al mejor control global equivale a cumplir frente a todos. Los contrastes individuales permiten saber qué referencia limita cada conclusión. BF16 se puede presentar por separado. Incluirlo en la matriz de controles cambiaría la pregunta principal.

En población el control mejor puntuado puede ser otro. Por ello se construyen límites simultáneos para todos los pares $i,c$ y luego se toma el máximo por candidato. Si $D_{ic}\le U_{ic}$ simultáneamente, entonces

$$
D_i=L_i-\min_cR_c=\max_c D_{ic}\le \max_c U_{ic}=U_i .
$$

No hay que suponer que el ganador empírico sea el ganador poblacional ni diferenciar el máximo en un empate. El límite $U_{i\hat c}$ responde solo a la comparación con el ganador observado. El límite $U_i$ cubre la comparación con todos y puede ser mayor. Los controles deben fijarse antes de elegir el resultado favorable. Un control que no supera la validación técnica se documenta y se excluye por ese motivo.

Como diagnóstico más exigente, un selector que pudiera elegir un control distinto tras conocer cada ventana obtendría $\sum_t w_t\min_c r_{ct}\le\min_c\widehat R_c$. La diferencia frente a este selector se informa por separado. No representa la ejecución de un único modelo fijo. Tampoco se seleccionan referencias distintas por token.

## 3. Mínimos puntuales y mínimos con incertidumbre

Para una tolerancia $p$ expresada en porcentaje, sea $a_p=\log(1+p/100)$. En $p=0$ se acepta $D\le0$. Para $p=0{,}5$, $1$, $2$ y $5$ se exige $D<a_p$. En particular, el umbral del 2 % es aproximadamente 0,01980263 nats. Las decisiones se toman en nats, en precisión doble, sin redondear porcentajes impresos ni añadir una tolerancia numérica oculta.

Denotemos por $m_p(d)$ el candidato de menor coste entre los que pasan con valores $d_i$. En empates de coste se prefiere la menor NLL observada y, a igualdad completa, el índice original. Si nadie pasa se devuelve «null». El mínimo observado es $m_p(\widehat D)$ y el mínimo con respaldo simultáneo unilateral es $m_p(U)$. Se examinan los 16 puntos, sin asumir que una tasa mayor mejore siempre ni interpolar entre ellos.

**Garantía condicional a la cobertura.** En el suceso $D_{ic}\le U_{ic}$ para todos los pares, cualquier candidato que supere el criterio con $U_i$ lo cumple en población, incluso si se escogió después de mirar toda la rejilla. La misma banda permite evaluar los cinco umbrales, pues el suceso de cobertura es común. Esto demuestra suficiencia para un candidato. No demuestra que todos los más baratos fallen.

Para acotar también el **coste del mínimo verdadero en la rejilla**, usamos una banda bilateral conjunta $[A_{ic},B_{ic}]$. Sean $A_i=\max_c A_{ic}$ y $B_i=\max_c B_{ic}$. Por monotonía del criterio,

$$
\operatorname{coste}(m_p(A))
\ \le\ \operatorname{coste}(m_p(D))
\ \le\ \operatorname{coste}(m_p(B)).
$$

La desigualdad se entiende con coste infinito para el conjunto vacío. La primera elección es la más barata aún posible y la segunda la más barata suficiente según la banda bilateral. Si ambas tienen igual coste finito, el mínimo queda identificado en ese suceso de cobertura. Si ningún candidato pasa ni con $A$, todos quedan excluidos para ese umbral en ese suceso. Si ninguno pasa con $B$ pero alguno pasa con $A$, el resultado es inconcluso. Una cota unilateral al 95 % y una banda bilateral al 95 % son procedimientos separados. Para afirmar identificación se usan ambos extremos de la **misma banda bilateral**.

## 4. Bootstrap emparejado simultáneo

Los tokens de una ventana comparten contexto. El remuestreo conserva la ventana entera y el emparejamiento entre modelos. Si varias ventanas proceden de una unidad dependiente identificable, se recomienda agruparlas por documento o tramo y remuestrear el grupo completo. Sean $G$ los grupos, $a_g$ su masa de pesos y $d_{g,ic}$ la diferencia media ponderada dentro del grupo. Entonces $\widehat D_{ic}=\sum_g a_g d_{g,ic}$.

El programa obtiene una escala de cada contraste con

$$
s_{ic}^2=\frac{G}{G-1}\sum_g a_g^2(d_{g,ic}-\widehat D_{ic})^2 .
$$

Con grupos de igual peso equivale a la varianza muestral de los contrastes por grupo dividida por $G$. Con tamaños diferentes es una escala de linealización para la media ponderada. La cantidad $1/\sum_g a_g^2$ describe la concentración de los pesos. No mide por sí sola la dependencia temporal.

En cada réplica se extraen $G$ grupos con reposición, con igual probabilidad por grupo, y se usa el mismo vector de recuentos $N_g^*$ para todos los modelos. El peso de cada grupo se conserva al repetirlo. La diferencia bootstrap es

$$
\widehat D_{ic}^*=\frac{\sum_g N_g^*a_g d_{g,ic}}{\sum_g N_g^*a_g}.
$$

El valor por defecto es de 20.000 réplicas con semilla 20261220. Se usan cuantiles empíricos con redondeo al estadístico de orden superior de NumPy. Para los contrastes de escala positiva se calculan

$$
T_+^*=\max_{i,c}\frac{\widehat D_{ic}-\widehat D_{ic}^*}{s_{ic}},
\qquad
T_\pm^*=\max_{i,c}\frac{|\widehat D_{ic}^*-\widehat D_{ic}|}{s_{ic}}.
$$

La escala de la muestra original permanece fija en las réplicas. El signo del primer estadístico corresponde al error **verdadero menos estimado**, que es el necesario para un límite superior. Si $q_+$ y $q_\pm$ son sus respectivos cuantiles de orden $1-\alpha$ y se reemplaza un eventual $q_+$ negativo por cero,

$$
U_{ic}=\widehat D_{ic}+q_+s_{ic},\qquad
[A_{ic},B_{ic}]=[\widehat D_{ic}-q_\pm s_{ic},\widehat D_{ic}+q_\pm s_{ic}].
$$

El nivel nominal predeterminado es del 95 %. Los intervalos puntuales del programa aplican el bootstrap básico al contraste individual y no ajustan por selección. Se informa también, como sensibilidad, el límite simultáneo sin dividir por $s_{ic}$. En esta variante el radio común es el cuantil de $\max_{i,c}(\widehat D_{ic}-\widehat D_{ic}^*)$, acotado inferiormente por cero. Una comparación muy variable puede ensanchar todas las cotas sin estandarizar.

**Alcance del nivel nominal.** No se supone normalidad exacta. La justificación del bootstrap es aproximada para grupos representativos e independientes, dimensión fija, momentos suficientes y escalas no degeneradas. Un contraste constante en todos los grupos observados obtiene anchura cero y se marca como degenerado. El remuestreo no puede descubrir una cola que nunca observó. El programa requiere dos unidades como mínimo, lo que no equivale a tener una muestra suficiente.

En el ensayo de ocho ventanas hay 1.024 predicciones, pero solo ocho unidades de remuestreo si cada ventana es una unidad. La selección determinista de ventanas, su posible dependencia documental y la reutilización del corpus en ensayos previos limitan la inferencia. Las bandas son exploratorias. Aumentar el número de réplicas reduce el ruido de Monte Carlo y no proporciona más documentos. Una evaluación adicional con candidatos congelados debe distinguirse del conjunto principal. Elegir después el mejor entre dos paneles o introducir nuevos candidatos no está cubierto por estas bandas.

## 5. Alternativa finita con hipótesis adicionales

Si antes de observar los datos se dispone de una cota $|d_{g,ic}|\le b$ casi segura para todos los grupos y contrastes, las masas son fijas y los grupos independientes, se puede obtener un límite no asintótico. El objetivo es entonces $D_{ic}=\sum_g a_g\mathbb E[d_{g,ic}]$. Hoeffding para variables acotadas da

$$
\Pr\{D_{ic}-\widehat D_{ic}\ge t\}
\le\exp\left(-\frac{t^2}{2b^2\sum_g a_g^2}\right)
$$

para $b>0$. Cada variable ponderada recorre un intervalo de longitud a lo sumo $2a_g b$. Aplicar la unión a los $16k$ contrastes da el radio común

$$
r=b\sqrt{2\sum_g a_g^2\log(16k/\alpha)} .
$$

Así, con probabilidad al menos $1-\alpha$, todos los candidatos cumplen $D_i\le\widehat D_i+r$. Para $b=0$ el resultado es inmediato. Este argumento no exige independencia entre candidatos ni entre controles. Si los tamaños de grupo son aleatorios hay que justificar el argumento condicionado a ellos o definir otro objetivo.

En lenguaje natural la NLL no tiene una cota universal útil. El máximo observado no sirve como límite previo. Recortar pérdidas cambia la pregunta. Por ello esta vía se activa solo si se suministra «bound» con una justificación externa a la muestra. El programa verifica además que cubra las diferencias observadas por ventana. No se asigna a la banda bootstrap la garantía finita de esta sección.

## 6. Pareto y compromiso de tamaño frente a calidad

Se dice que $j$ domina a $i$ si $b_j\le b_i$, $\widehat L_j\le\widehat L_i$ y al menos una desigualdad es estricta. El frente de Pareto contiene los candidatos no dominados. El orden sería el mismo usando PPL porque la exponencial es estrictamente creciente. Con empates completos se conservan ambos candidatos en el frente, aunque los mínimos usan la regla de desempate anterior.

Para la banda bilateral del apartado 3, restar la misma referencia global poblacional no altera la dominancia. Un candidato $j$ de coste no mayor domina con seguridad dentro de la banda a $i$ si $B_j\le A_i$ y alguna desigualdad de coste o pérdida es estricta. El frente «possible» elimina solo los dominados con ese criterio. El frente «certain» conserva aquellos para los que ni siquiera $A_j\le B_i$ con las demás condiciones permitiría un dominador. Son conjuntos conservadores porque algunos extremos podrían no ser simultáneamente alcanzables. Sus interpretaciones de cobertura dependen de la validez de la banda.

Para el compromiso previsto se normalizan coste y NLL por el rango observado en **toda la rejilla**. Definimos $c_i=(b_i-\min b)/(\max b-\min b)$ y $h_i=(\widehat L_i-\min\widehat L)/(\max\widehat L-\min\widehat L)$. Si un rango vale cero, su coordenada se fija en cero. Usamos

$$
d_i(\beta)=\sqrt{2\beta c_i^2+2(1-\beta)h_i^2},\qquad 0\le\beta\le1 .
$$

Con $\beta=1/2$ es la distancia euclídea al ideal. Se elige el menor valor y se desempata por menor tamaño. En el compromiso sujeto al umbral se filtran primero los candidatos que cumplen, manteniendo las escalas originales. Con pesos interiores, un punto dominado por otro candidato admisible no puede minimizar la distancia. El compromiso depende de las alternativas incluidas y no estima una preferencia universal.

La sensibilidad se presenta en $\beta=0{,}25$, $0{,}5$ y $0{,}75$. También se calcula para cada candidato el intervalo completo de pesos en que puede ser óptimo antes de desempatar. En efecto, $d_i^2/2=h_i^2+\beta(c_i^2-h_i^2)$ es afín en $\beta$. La intersección de las 15 desigualdades frente a los demás con $[0,1]$ es un intervalo cerrado o vacío.

## 7. Sensibilidad y lectura de la salida

El programa retira sucesivamente cada grupo y vuelve a elegir el mejor control global y el mínimo. La opción «worst_leave_one_out» exige que **el mismo candidato** cumpla tras retirar cualquiera de los grupos. En cada réplica bootstrap también se vuelve a seleccionar la referencia y el ganador puntual. Se cuentan todas las réplicas sin candidato válido. Estas frecuencias describen estabilidad en la muestra empírica y no son probabilidades posteriores de que un modelo sea el óptimo verdadero.

La llamada siguiente supone que «loss» tiene forma $(16,n)$, «reference» tiene forma $(k,n)$ y «bpw» contiene las 16 tasas efectivas sin redondear.

~~~python
from uncertainty import analyze

report = analyze(loss, reference, bpw, model_names=names, control_names=controls)
point = report["minima"]["2"]["point"]
simultaneous = report["minima"]["2"]["simultaneous"]
compromise = report["pareto"]["compromise"]
constrained = report["minima"]["2"]["compromise_point"]
~~~

| Campo | Interpretación |
|---|---|
| best_global | Control de menor NLL observada global |
| candidates[i].vs_best | Contraste con ese control observado |
| candidates[i].vs_controls | Resultados desglosados por referencia |
| candidates[i].vs_all | Efecto frente al mejor global y máximo de los límites por control |
| upper_pct | Límite superior unilateral simultáneo en porcentaje |
| simultaneous_ci_pct | Banda bilateral simultánea en porcentaje |
| minima[p].point | Mínimo observado para la tolerancia indicada |
| minima[p].simultaneous | Mínimo según el límite superior unilateral para todos los controles |
| minima[p].interval | Extremos posible y suficiente e identificación por banda bilateral |
| minima[p].finite | Mínimo por Hoeffding, solo al indicar un límite previo |
| minima[p].sensitivity | Omisión de grupos, variante aditiva, selector por ventana y recuentos bootstrap |
| pareto.lowest_nll | Candidato con la menor PPL observada |
| pareto.compromise | Compromiso libre de menor distancia normalizada |
| pareto.weight_ranges | Intervalos de pesos en los que cada punto listado es óptimo débil |

Las claves de tolerancia son «0», «0.5», «1», «2» y «5». Cada elección contiene «index» desde cero, «name» y «budget» en las unidades de entrada. Omitir los costes usa índices desde uno solo para pruebas de la interfaz. «groups» admite una etiqueta por ventana y «weights» pesos positivos. Una exponencial que desborde se representa por «null» y las decisiones se conservan en nats.

La prueba sintética se ejecuta desde la raíz con el siguiente comando.

~~~sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=$PWD/.deps python -B eleven/uncertainty.py
~~~

Comprueba controles cruzados, presupuestos desordenados, una curva no monótona, intervalos y mínimos, empates, márgenes estrictos, ponderación, equivalencia del remuestreo de grupos con la agregación previa, ausencia de candidatos y el cálculo de Pareto. No utiliza los resultados del barrido real.
