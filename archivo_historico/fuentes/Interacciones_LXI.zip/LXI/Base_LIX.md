# LIX · Nota confidencial sobre localización con sumas binarias

## Proposición candidata

Fijar x real en 256 posiciones antes del sorteo. Tiene s entre 0 y 15 entradas no nulas, de módulo entre 80 y 120. Cada lectura es una suma con máscara de bits justos independientes entre sí y entre lecturas. El error total por suma válida es como máximo 1, incluida la cuantización. Hasta cuatro respuestas pueden cambiar arbitrariamente, incluso tras observar la matriz. No hay saturación en las demás.

Devolver el soporte de cualquier señal admisible con el menor número de entradas no nulas que discrepe en más de 1 en como máximo cuatro filas. Siempre existe una solución por factibilidad de x. La probabilidad sobre el diseño de localizar mal es inferior a 0,000892 con 78 lecturas y a 0,00006881 con 80. La afirmación vale por señal fija. No asegura una matriz universal, recuperación exacta de amplitudes ni un tiempo máximo de búsqueda. Un fallo persistente que contamine más de cuatro lecturas queda fuera.

## Demostración

Para s=0 es inmediato. Un soporte equivocado de tamaño a lo sumo s pierde t entre 1 y s entradas y añade w entre 0 y t. Hay C(s,t) C(256−s,w) opciones, donde C denota el binomio. Dos explicaciones compatibles coinciden dentro de 2 en al menos m−8 filas por desigualdad triangular. Fijemos el soporte alternativo.

Tomemos j filas uniformes sin reposición, independientemente de A, con j≤m−8. Si existe un testigo global equivocado, la probabilidad condicional de elegir solo filas en que ambas sumas difieren a lo sumo en 2 es al menos C(m−8,j)/C(m,j). Basta fijar un conjunto de m−8 filas buenas cuando hay varias posibilidades. Por tanto la probabilidad de existencia global se acota por la de existencia sobre j filas multiplicada por el cociente inverso. En esta última probabilidad se sortean filas sin condicionar a que sean buenas. Por simetría son j filas iid. Esta distinción preserva la independencia ante fallos elegidos después del sorteo.

Para cada b entre 0 y w, redondear las primeras b entradas añadidas por orden de índice a centros de g celdas iguales por signo en [80,120]. El precio son (2g)^b elecciones y un error de suma de hasta 20b/g. Quedan r=s−t+w−b columnas libres, incluidas todas las comunes. Para un redondeo fijo, condicionar a esas columnas. Es necesario que el vector Y de sumas de las t entradas perdidas y los b términos redondeados con signo opuesto diste a lo sumo D=2+20b/g en norma infinito del espacio generado por las libres. Hemos relajado todas las restricciones de los coeficientes libres. Las h=t+b contribuciones de Y por fila tienen módulos al menos 80.

Sea d≤r el rango libre. Escoger d columnas base y d filas pivote que maximicen el módulo del determinante en esas columnas, con desempate fijo. Cada otra fila es combinación de las pivote con coeficientes de módulo a lo sumo 1, pues sustituir una fila multiplica el determinante por el coeficiente correspondiente. Esto vale en todas las columnas libres por dependencia lineal. Para rango cero se usa la combinación vacía. Condicionar ahora a Y en las pivote. Cada Y restante debe distar de la misma combinación de valores pivote a lo sumo (d+1)D, sumando los errores de interpolación.

Elegir g=1+floor(20b(r+1)/(40−2(r+1))). Entonces 2(r+1)D<80. Al complementar bits de términos negativos queda una suma positiva más una constante. Los subconjuntos que caen en ese intervalo forman una anticadena, porque añadir un término aumenta la suma al menos 80. Una permutación uniforme contiene como prefijo cada subconjunto de tamaño a con probabilidad 1/C(h,a) y como máximo uno de la anticadena. Así su cardinal es a lo sumo C(h,floor(h/2)). La probabilidad por fila es como máximo p=C(h,floor(h/2))/2^h. Las filas restantes siguen independientes condicionalmente. Para j≥r el límite es p^(j−d)≤p^(j−r).

Uniendo redondeos y soportes obtenemos para cada s

    Σ_t Σ_w C(s,t) C(256−s,w) min_{b,j} (2g)^b p^(j−r) C(m,j)/C(m−8,j).

El mínimo es válido porque cada elección acota el mismo evento. Con l=m−j el factor combinatorio es C(m,8)/C(l,8). La razón al aumentar l en uno es (l+1−8)/(p(l+1)), de modo que sirve l=min(m−r,floor(8/(1−p))). El máximo sobre s se calcula en subset.py. checksubset.py recorre todos los j por separado con fracciones exactas. No es revisión externa. El caso j=m−8 da hybridbound.py. allsupport.py permite más entradas que en la verdad y su cota resulta vacua. No basta con devolver cualquier solución factible cuando s es desconocido.

## Límites

Con 77 la expresión da 0,0034531. No prueba imposibilidad. Una cota inferior para estas máscaras no adaptativas surge del subcaso de 15 entradas iguales a +100 sin ruido ordinario. Las respuestas tienen 16 valores. Para cada diseño, los soportes recuperables frente a toda sustitución de hasta cuatro símbolos requieren bolas de Hamming disjuntas. Si cada soporte es recuperable con probabilidad ≥0,999 frente a tales fallos, el número esperado de soportes buenos es ≥0,999 C(256,15). Luego 16^m ≥ 0,999 C(256,15) Σ_{i=0}^4 C(m,i)15^i. El primer entero que pasa es 28. Intervalo 28–78, lejos de acreditar un 5 %. Se exige éxito simultáneo ante las alteraciones para cada soporte bueno y diseño.

## Otra vía con abstención

fast.py congela un candidato con entradas no nulas de módulo al menos 80 antes de 24 comprobaciones frescas. Si el soporte es falso, condicionar a todos los bits salvo uno discrepante da probabilidad ≤1/2 de residual sin ruido ≤33 por fila. Aceptar con todos los residuales observados ≤32 exige al menos 20 coincidencias, incluso con cuatro fallos. Riesgo por intento ≤ Σ_{i=0}^4 C(24,i)/2^24, aproximadamente 0,0772 %. Esto exige que la propuesta y los errores previos no anticipen las 24 máscaras. No es riesgo condicionado a la aceptación.

El diseño pivote y submuestreo admite cambiar m, n y f sustituyendo 8 por 2f, y usar semiancho de amplitud en vez de 20. Se necesita 2(r+1) veces la tolerancia de diferencia estrictamente menor que el módulo mínimo para elegir la malla. No se reivindica optimalidad de esta condición.
