# Interacciones XXV | Adquisición adaptativa en sistemas de variables diferentes

**Actualización del 21 de diciembre de 2026 con Interacciones_XXI_Comparativa.zip.** Experimentos reproducibles, sujetos a validación externa. Este apartado presenta la versión general con relaciones aprendidas entre pares. El estudio posterior de la cadena espectral conserva el desarrollo matemático y las pruebas preliminares. Las cifras de los dos protocolos deben mantenerse separadas.

## Qué se ha conseguido

En las mismas 80 muestras por tres instrumentos de la comparativa, la versión con cuatro anclas y relaciones entre todos los pares empleó 2.434 lecturas para resolver 168.000 decisiones de umbral. La variante adaptive_cost_4 del archivo de partida empleó 3.861 y la de varianza integrada, 4.116. Las tres reprodujeron las decisiones sin errores en esta prueba. La diferencia es del 36,96 % frente a la variante anterior y del 40,86 % frente a varianza integrada.

La tarea es decidir para cada componente si alcanza el percentil 90 del conjunto de ajuste. Aquí «misma respuesta» significa coincidencia de esas etiquetas frente a las obtenidas leyendo todo. El sistema recibe un conjunto previo de vectores completos para aprender y calibrarse. No infiere leyes causales ni reconstruye todas las magnitudes. Se cuentan lecturas individuales nuevas durante la prueba. No se contabilizan como ahorro los costes de obtención de entrenamiento, cómputo, almacenamiento ni verificación física.

## Algoritmo y uso

La interfaz general está en XXV/general/adquisicion.py. Las entradas son matrices de ajuste y calibración independientes con las mismas columnas y unidades. El lector devuelve solo la coordenada que se le pide. Las decisiones son booleanas y los índices empiezan en cero.

```python
from adquisicion import Adquisicion
modelo = Adquisicion(ajuste, calibracion)
salida = modelo.evaluar(leer_coordenada)
print(salida["indices"], salida["decisiones"])
print(salida["k"], salida["k_estimado"], salida["primera_alarma"])
```

1. Se eligen cuatro anclas equiespaciadas en 64 y 700 variables, dos en 10 y 13. El orden inicial de columnas puede influir en esas anclas. Los pesos de regresión se ajustan solo con entrenamiento.
2. En los residuos de exclusión individual R, se estima la distancia entre i y j mediante el máximo sobre las muestras de |R_i−R_j|. Dos coordenadas con errores parecidos se pueden verificar mutuamente aunque estén lejos en el archivo. Se usa suelo de 10 elevado a −6 fuera de la diagonal. La distancia satisface la desigualdad triangular. Se probó también una variante de árbol de expansión mínima que propaga distancias por caminos.
3. Se calibran simultáneamente los límites de amplitud y de diferencias de residuos mediante la puntuación máxima normalizada de cada vector. Se toma el estadístico de orden techo(0,95(m+1)), limitado a m muestras de calibración. Con 24 o más y muestras intercambiables esto da cobertura marginal de al menos el 95 % para un nuevo vector. Con nueve se obtiene solo el 90 %. El orden adaptativo de lectura no necesita otra corrección para la misma envolvente simultánea. No hay garantía uniforme al elegir la mejor variante después de evaluar varias ni ante cambio de población.
4. Cada lectura contrae los intervalos de las demás coordenadas por desigualdades triangulares. Si se observa una contradicción se mide el resto. Si los intervalos ya determinan todas las etiquetas se para. Si quedan dudas se lee la coordenada ambigua con umbral más cercano al centro de su intervalo en proporción a su anchura.
5. Se ordenan los posibles errores iniciales por distancia relativa al umbral y se aprende k como el máximo de los márgenes de calibración. El motor dispara una alarma cuando una corrección ya forzosa está precedida por más de k aciertos forzosos. También verifica el margen al finalizar. La alarma no reemplaza los intervalos como regla de parada. Se puede fallar en una etiqueta aunque k siga siendo válido.

El modelo completo necesita memoria cuadrática en el número de variables. Las distancias se aprenden de observaciones anteriores. Una excepción que transgreda esas distancias en una coordenada nunca pedida puede pasar inadvertida. La versión de árbol ensayada también materializa la matriz de caminos.

## Comparación auditada y sensibilidad

Se conservaron los cinco pliegues 2026 y el reparto interno del archivo proporcionado, con semilla 202600 más el número de pliegue. Los datos de maíz coinciden por SHA-256. Se volvieron a ejecutar adaptive.py y stress.py y se comprobaron las 1.138 filas de selección, excepto el cuantil auxiliar, y las 960 filas de ruido. Las restantes políticas se comparan con los CSV recibidos, sin afirmar que se hayan reimplementado todas las publicaciones. El archivo pareado.csv incluye todas las variantes de maíz.

| Método en maíz | Media | Mediana | Máximo | FN | FP |
|---|---:|---:|---:|---:|---:|
| XXI empírico | 16,88 | 8 | 449 | 0 | 1 |
| QR empírico | 15,48 | 8 | 513 | 7 | 0 |
| Varianza integrada | 17,15 | 8 | 538 | 0 | 0 |
| Coste adaptativo con 4 anclas | 16,09 | 4 | 700 | 0 | 0 |
| Árbol de relaciones, 4 anclas | 11,27 | 4 | 273 | 0 | 0 |
| Todos los pares, 4 anclas | 10,14 | 4 | 263 | 0 | 0 |

El remuestreo pareado de 10.000 réplicas agrupa los tres instrumentos por muestra. Diferencia de medias frente al coste adaptativo, −5,95 lecturas, intervalo percentil exploratorio del 95 % de −13,06 a −0,55. Frente a varianza integrada, −7,01, intervalo de −11,12 a −3,89. Los modelos comparten entrenamiento y se ha seleccionado una variante tras comparar. El intervalo no demuestra superioridad externa. Frente a la anterior, el nuevo método gana en 9 muestras, empata en 45 y pierde en 26. Las muestras 19, 14 y 34 concentran 1.256 de las 1.427 lecturas netas evitadas. La mejora se concentra en la cola del coste.

| Dominio | Vectores | Variables | Lecturas medias | FN | FP | Fallos de k detectados |
|---|---:|---:|---:|---:|---:|---:|
| Maíz | 240 | 700 | 10,14 | 0 | 0 | 7 de 7 |
| Vino | 178 | 13 | 12,45 | 0 | 0 | 3 de 3 |
| Dígitos | 240 | 64 | 63,50 | 0 | 1 | 1 de 1 |
| Tabla numérica adicional | 442 | 10 | 9,67 | 1 | 0 | 0 de 0 |

En vino la selección por umbral de la comparativa ya hacía 11,80 con cero errores. En dígitos, usar solo el hecho de que los píxeles son no negativos permite resolver directamente los umbrales iguales a cero y medir el resto, 48,00 lecturas de media con cero errores. Esa condición está dada por el dominio. La tabla adicional son los atributos de load_diabetes sin usar la variable clínica objetivo. No es un experimento de diagnóstico.

La interfaz reprodujo las 1.100 filas de la variante seleccionada con un lector por índice. Las 11 alarmas corresponden a violaciones de k verificadas. Siete fueron anticipadas, las siete en maíz. El falso positivo en dígitos y el falso negativo tabular ocurrieron sin violar k. Es evidencia directa de que vigilar k por sí solo resulta insuficiente.

### Transferencia del mismo algoritmo con cuatro anclas

Se reutilizan los cortes de Coffee, Meat y Beef descritos en el estudio espectral. Se contrastan con varianza integrada, cuatro anclas y doce consultas adaptativas antes de la verificación final. En electricidad se toman 440 bloques de 120 observaciones completas consecutivas en el archivo de XV, con comienzos equiespaciados, en orden temporal. Se usan 160 para ajuste, 40 para calibración y 240 para prueba. Son los valores del indicador de tensión e intensidad, no la detección de picos de XXIV. Se cambia de dominio, manteniendo la tarea de identificar umbrales por coordenada.

| Base | Todas | Grafo | Errores | Varianza integrada | Errores |
|---|---:|---:|---:|---:|---:|
| Beef | 14.100 | 5.091 | 0 | 5.362 | 0 |
| Coffee | 8.008 | 6.391 | 1 | 7.573 | 2 |
| Meat | 26.880 | 22.400 | 0 | 17.094 | 0 |
| Electricidad | 28.800 | 28.452 | 0 | 28.690 | 0 |

## Mínimo computable una vez conocida la respuesta

En cualquier métrica, los conjuntos de testigos del apartado matemático siguiente siguen siendo válidos. En un grafo pueden dejar de ser intervalos. Para cada decisión inicialmente ambigua hay que seleccionar al menos un punto que la fuerce. Se minimiza la suma de indicadores binarios de lectura sujeto a esas restricciones. Es cobertura de conjuntos y puede ser costosa. Se mantuvieron fijas las anclas, el ajuste, los umbrales y las cotas. certificado_grafo.py resuelve el problema entero con brecha solicitada cero y verifica la cobertura de la solución.

En los 227 espectros de maíz compatibles con la envolvente, el algoritmo realizó 2.377 lecturas y el mínimo de certificación con el espectro ya conocido sumó 2.067. En vino las cifras son 2.164 y 2.133 en 174 vectores. En dígitos, 14.668 y 14.651 en 231 vectores. En la tabla adicional, 4.080 y 4.038 en 422 vectores. No se incluyen los vectores que incumplen el modelo. En particular, 13 de los 240 espectros de maíz quedaron fuera de los límites aunque sus etiquetas resultasen correctas. Este mínimo describe qué lecturas prueban una respuesta y no el menor coste de descubrirla.

## Ruido y decisiones pendientes

Se reprodujo el ruido gaussiano de la comparativa sobre maíz. Una realización por muestra y nivel, compartida entre instrumentos por identificador. Se usa la verdad sin ruido como referencia. El modo prudente considera un error de hasta 4,5 veces la desviación estándar declarada, amplía los intervalos por el error transmitido desde las anclas y retiene como pendientes las decisiones que siguen ambiguas tras medir. Una gaussiana no está acotada. En esta simulación no se excedió el margen de ruido, pero el supuesto sobre residuos sigue fallando en 13 espectros.

| Desviación | Errores grafo directo | Errores al medir todo con ruido | Lecturas prudentes | Decisiones pendientes | Errores emitidos |
|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 0 | 2.434 | 0 | 0 |
| 0,001 | 7 | 7 | 3.019 | 134 | 0 |
| 0,005 | 61 | 63 | 5.860 | 797 | 0 |
| 0,020 | 274 | 275 | 16.268 | 3.403 | 0 |

Las pendientes requieren una medida de mejor calidad o una decisión explícita de abstención. No equivalen a aciertos ni se han imputado sus costes. La garantía depende simultáneamente de la cota de ruido y de la validez del modelo de residuos.

## Originalidad y decisión de investigación

La adquisición activa de variables ya tiene una [revisión de métodos en IJCAI 2026](https://ijcai.org/proceedings/2026/860). La [selección de longitudes de onda de Huang y Gutierrez-Osuna](https://doi.org/10.1016/j.snb.2014.10.094) y las [políticas de adquisición basadas en ordenación](https://proceedings.mlr.press/v267/guney25a.html) son antecedentes. La comparación empírica no acredita superioridad frente a todas esas técnicas. La vía con más interés es la caracterización del margen de fallo admisible y la distancia al certificado mínimo, acompañadas de una prueba de cuándo las alarmas son insuficientes. El siguiente ensayo confirmatorio debe congelar la variante antes de recoger datos nuevos, analizar la cola del coste, registrar omisiones y abstenciones y preservar los grupos de muestras relacionadas. No hay demostración de prioridad ni de universalidad.

---
# Interacciones XXV | Aprender el margen y saber cuándo falla

**Nota de investigación reproducible · 21 de diciembre de 2026 · Sin revisión por pares**

Se puede aprender un margen de ordenación k, detectar determinadas violaciones durante la medición y reconstruir decisiones binarias exactas si se dispone de una segunda restricción válida. Si pueden fallar libremente todas las restricciones y solo se puede leer un punto cada vez, una excepción en un punto sin leer es indistinguible. Esa imposibilidad también afecta a un algoritmo que actualice k en tiempo real.

## 1. Resultado central

En cuatro colecciones de espectros, la selección por cercanía al umbral con límites de amplitud y variación local hizo 39.975 lecturas de 216.988 posibles. Coincidieron las 216.988 decisiones binarias. De ellas, 24.605 superaron o igualaron el umbral. El algoritmo identificó los 11 espectros donde k se quedó corto, nueve antes de terminar. En un espectro de maíz el margen era 2, el real fue 74, la alarma llegó en la novena lectura y la clasificación terminó en la 122. Una contradicción en Meat obligó a leer un espectro completo. Son resultados retrospectivos. El objetivo fue clasificar cada canal frente a su propio percentil 90 de entrenamiento. El experimento no reconstruye amplitudes exactas ni valida la composición o la identidad del alimento.

El principal hallazgo negativo afecta a la garantía. Siete de los 358 espectros incumplían la envolvente de verificación al mirar la respuesta completa. Las decisiones en esos siete fueron correctas por observación, sin cobertura de la prueba. En 357 ensayos adicionales se alteró artificialmente un canal omitido de cada espectro de lectura parcial. El algoritmo recibió las mismas lecturas y no observó ninguna de esas 357 alteraciones. En 347 casos el cambio hizo que k resultara insuficiente sin que la alarma lo indicase. Es una prueba adversa construida, no una frecuencia estimada de fallo.

## 2. Qué aprende el programa

Se obtienen ocho canales equiespaciados, incluidos los extremos. Se estandariza cada canal con estadísticas de entrenamiento y se estima el resto por regresión ridge con penalización 0,01. El pronóstico h es exacto en los ocho canales leídos. Para cada canal j hay un umbral θ_j. Llamamos residuo a r_j = valor real estandarizado − h_j y t_j = θ_j − h_j. La decisión verdadera es 1 si r_j ≥ t_j. La inicial usa r_j=0.

Se ordenan los canales todavía no observados de menor a mayor distancia al umbral dividida por el máximo error absoluto de entrenamiento por exclusión individual. En esta lista un evento raro es una **corrección necesaria**, tanto una subida como una bajada. El margen real K es el mayor número de pronósticos correctos que preceden a algún error. Si no hay errores usamos K=−1 para distinguirlo de un error al principio. Es una convención más fina que el cero de XXIV para lotes vacíos. El algoritmo aprende k como el máximo K de calibración. Al confiar solo en k se deja de medir al ver k+1 pronósticos correctos. Si k=−1 se confía en los ocho canales iniciales. Esta variante perdió casos.

La segunda comprobación usa dos magnitudes por espectro, la amplitud de su residuo y el cambio entre residuos vecinos. Con los residuos de exclusión individual se calculan A_j, máximo de amplitud por canal, y L_j, máximo del valor absoluto de la diferencia entre j y j+1. Se usa suelo 10 elevado a −10 salvo en las ocho anclas, cuyo residuo es cero. En cada muestra de calibración se evalúa el máximo entre todos los cocientes |r_j|/A_j fuera de las anclas y |r_{j+1}−r_j|/L_j. El mayor de esos máximos es F. La hipótesis de verificación es

    |r_j| ≤ F A_j           |r_{j+1} − r_j| ≤ F L_j.

La condición admite errores del modelo inicial y de k. La elección de este tipo de continuidad es una hipótesis de diseño. Se aprende su escala. Si 19 espectros de calibración y uno nuevo son intercambiables dado el ajuste previo, la probabilidad marginal de que el nuevo exceda el máximo de los 19 es a lo sumo 1/20. Con nueve es 1/10. El mismo argumento se aplica al máximo de K por separado. No se multiplican las coberturas ni se obtiene cobertura conjunta de toda una campaña. Con deriva o réplicas dependientes la simetría puede fallar. La validez de la clasificación depende de la envolvente incluso cuando k es insuficiente.

## 3. Dos resultados matemáticos sobre el detector

### 3.1 Intervalos exactos y margen máximo posible

Sea s_j la suma de F L en el camino desde el primer canal hasta j y d(i,j)=|s_i−s_j|. En cada canal se parte de límites a_i=−F A_i y b_i=F A_i, sustituidos ambos por el residuo real cuando se lee. Definimos

    l_j = max_i (a_i − d(i,j))
    u_j = min_i (b_i + d(i,j)).

Si l supera a u en un canal, la clase ha sido refutada y se activa lectura completa. En otro caso l y u son realizaciones admisibles, ya que cada cono tiene variación acotada, sus máximos y mínimos la conservan y se respetan los límites propios. Cualquier realización queda entre ambos. Por tanto j está decidido si l_j ≥ t_j o u_j < t_j. Tras cada lectura basta incorporar dos conos nuevos. La implementación admite una tolerancia de redondeo de 10 elevado a −10 al detectar contradicciones.

**Proposición.** El máximo K compatible se obtiene considerando cada posible canal erróneo j, contando cuántos aciertos pueden precederlo al imponer ese error y tomando el mayor recuento. Si no es posible ningún error, el máximo es −1. Para cada j basta una propagación de su umbral.

**Prueba.** La función que recorta cero al intervalo [l_i,u_i] es admisible por estabilidad de mínimos y máximos. Es simultáneamente correcta en todos los canales que podrían serlo, dado que la predicción corresponde al cero. Si la predicción en j es negativa, forzar un error exige r_j ≥ t_j. Al incorporar el cono inferior t_j−d(i,j) aparecen exactamente las implicaciones hacia umbrales menores o iguales a ese valor. Para una predicción positiva se exige r_j < t_j. Se usa un cono superior t_j−ε+d(i,j) con ε positivo suficientemente pequeño. Al haber finitos canales, solo se fuerzan a negativo los umbrales mayores o iguales a t_j+d(i,j), además de lo ya forzado. El recorte de cero para los nuevos intervalos realiza todos los demás aciertos posibles. Maximizar sobre j da el extremo superior exacto. Implementación en detectar.py.

### 3.2 Margen mínimo y alarma exacta

El límite inferior rápido cuenta los aciertos ya forzosos antes de cada error forzoso. Para calcular el mínimo exacto, se representa la etiqueta positiva mediante una variable binaria por canal. Si t_i−d(i,j) ≥ t_j, la etiqueta positiva en i implica positiva en j. Hay además etiquetas fijas por los intervalos.

Estas condiciones son necesarias y suficientes. Dado un etiquetado que las respeta, tomar el máximo de l y los conos t_i−d desde todas las etiquetas positivas alcanza sus umbrales, no excede u y queda estrictamente por debajo del umbral en toda etiqueta negativa. Esto último usa la ausencia de una implicación violada y el hecho de que l no la fuerza positiva.

Si no hay error forzoso, recortar cero da K mínimo igual a −1. En otro caso se ensayan finales de prefijo j desde el último error forzoso. Se exige que todo lo posterior sea correcto y se minimiza el número de aciertos estrictamente anteriores a j. La posición j queda libre. Tomando el mejor coste se obtiene el mínimo de K. Para cada solución el último error cae a más tardar en j, así que K no supera el coste. A la inversa, elegir como j el último error de un minimizador de K da ese mismo coste. Basta ensayar el último error forzoso y las posiciones ambiguas posteriores.

El problema de coste se resuelve con un corte mínimo. Una arista de capacidad superior al número de canales representa cada implicación. Aristas terminales imponen los aciertos del sufijo o cobran una unidad por cada acierto del prefijo. Las etiquetas fijas se eliminan sumando sus costes constantes. Ver limites.py. El detector declara margen inválido si el mínimo supera k, válido si el máximo no supera k y pendiente en los demás casos. Para reconstruir todas las decisiones todavía puede hacer falta medir aunque se conozca el estado de k.

Se verificaron los extremos contra todos los patrones de decisión en 1.750 problemas generados con 2–8 coordenadas. El límite inferior rápido fue conservador en ocho casos. Los dos extremos exactos coincidieron siempre. La corrección exacta no adelantó las once alarmas observadas. exacto.py reconstruye la primera alarma por búsqueda binaria sobre el historial de consultas cuando el modelo sigue siendo compatible. En caso de contradicción se adopta la respuesta de lectura completa. motor.py permite la comprobación exacta en cada paso mediante exact=True. El corte puede costar más cálculo que la comprobación rápida.

## 4. Mínimo de lecturas con la respuesta conocida

Se fijan las ocho anclas, el predictor y las restricciones del apartado 2. Consideramos solo espectros que satisfacen la envolvente. Para cada j todavía ambiguo tras las anclas, si su decisión verdadera es positiva, el conjunto de lecturas que la prueban es

    W_j = {i con r_i − d(i,j) ≥ t_j}.

Para una negativa se usa r_i+d(i,j) < t_j. Basta leer un miembro de W_j. También es necesario porque el extremo correspondiente es un máximo o mínimo de los conos de las lecturas y del límite inicial que no bastaba.

En la cadena espectral, cada W_j es un intervalo que contiene j. Al alejarse de j en cualquier dirección, el residuo no puede crecer más que la distancia recorrida, y tampoco decrecer más. Por tanto, si un punto sirve de testigo también sirven todos los intermedios. El menor número de lecturas adicionales es el mínimo número de puntos que tocan todos esos intervalos. Se escoge el extremo derecho del intervalo que acaba primero y se eliminan los que toca. Se repite. Los intervalos que motivan cada elección son disjuntos, así que dan la misma cota inferior. La optimalidad es exacta para ese modelo y ese espectro conocido, no para el coste de descubrirlo a ciegas.

En 351 espectros admisibles, la suma mínima con las anclas es 38.476 frente a 39.475 de la estrategia por cercanía, un exceso del 2,60 %. Se alcanzó el mínimo individual 208 veces. Los siete espectros fuera de los límites no entran en la comparación. minimo.py aporta índices de lecturas y los intervalos que justifican la cota. pruebas.py contrasta el cálculo con conjuntos de tamaño inferior en problemas pequeños.

## 5. Comparación algorítmica

Se comparan las estrategias con los mismos datos, umbrales, ocho anclas y comprobaciones. Se cuentan canales distintos. Cada conjunto usa su propia calibración. El nombre XXV en los CSV corresponde a la propuesta ponderada inicial. La opción de uso recomendada después de comparar es cercania. La selección de la ganadora fue retrospectiva.

| Política | Lecturas | Falsos negativos | Falsos positivos |
|---|---:|---:|---:|
| Todos | 216.988 | 0 | 0 |
| Banda fija calibrada, sin vecinos | 50.352 | 0 | 0 |
| Solo k | 37.505 | 91 | 8 |
| Orden inicial de riesgo con intervalos | 40.218 | 0 | 0 |
| Mitad del tramo ambiguo más largo | 40.104 | 0 | 0 |
| Mayor anchura del intervalo | 40.071 | 0 | 0 |
| XXV, ganancia prevista ponderada con k | 40.038 | 0 | 0 |
| Ganancia prevista sin ponderar | 40.011 | 0 | 0 |
| Cercanía relativa al umbral | 39.975 | 0 | 0 |

La cercanía minimiza la distancia del umbral al centro del intervalo dividida por la anchura. La ganancia estima cuántos canales resolvería una lectura, entre hasta 36 candidatos, con tres valores posibles. La ponderación aumenta un 25 % el peso de posiciones cuya posición ordinal en la lista, desde cero, supera k. Es una heurística. No ha superado a la variante más sencilla. La reducción agregada fue del 81,58 % frente a la tabla completa y del 20,61 % frente a la banda fija. La distancia de 63 consultas entre dos políticas no prueba una ventaja general.

| Prueba | Espectros | Canales totales | Cercanía | Banda fija | Fallos de k detectados |
|---|---:|---:|---:|---:|---:|
| Corn | 240 | 168.000 | 2.490 | 5.889 | 8 de 8 |
| Coffee | 28 | 8.008 | 6.801 | 7.265 | 0 de 0 |
| Beef | 30 | 14.100 | 6.430 | 10.715 | 0 de 0 |
| Meat | 60 | 26.880 | 24.254 | 26.483 | 3 de 3 |

Corn domina el resultado agregado. Los 240 espectros son 80 muestras por tres instrumentos. Se usaron cinco pliegues por muestra, semilla 21, separados por instrumento, con 45 muestras de ajuste y 19 de calibración por pliegue. Las bases UCR usan los conjuntos oficiales TRAIN y TEST sin utilizar la etiqueta alimentaria. Coffee y Beef reservan nueve espectros de calibración y Meat, 19. Meat incluye adquisiciones duplicadas. Las series distribuidas pueden tener preprocesamiento de espectro completo. Se ocultan valores ya registrados, sin demostrar acceso físico selectivo ni ahorro neto. Las mediciones completas para entrenar y calibrar están fuera de la cifra de prueba.

**Control de XXI.** En el protocolo anterior sin separar 19 muestras de calibración se reprodujeron las 3.037 lecturas originales y se contrastaron 720 filas de los factores 1, 2 y 4. Con factor 1, la propuesta ponderada hizo 2.164 frente a 3.037 en los pliegues iniciales y 3.423 frente a 2.449 al cambiar a semilla 2026. Dos lecturas completas invirtieron el resultado. Los umbrales del experimento calibrado son distintos porque cambia el conjunto de ajuste. No debe calcularse la ventaja de ese experimento frente a las 3.037 lecturas antiguas.

## 6. Si falla cualquier restricción de orden

En el historial de XXIV se puede simular una consulta adicional que devuelva si existe algún positivo en el resto del lote. Un resultado negativo permite cerrar. Un positivo exige dividir el resto y repetir hasta aislar los casos. Con una respuesta colectiva exacta se recupera toda la lista, se calcula K y puede actualizarse k con los últimos 19 lotes terminados. Por inducción, se descartan solo subconjuntos vacíos de positivos y toda rama positiva acaba en una posición comprobada. Es una prueba de grupo clásica.

En electricidad, el margen congelado permitió 836 comprobaciones individuales, con una omisión. Una auditoría aleatoria del 1 % subió el coste a 20.557 y siguió perdiendo el pico. La versión con k móvil y consulta colectiva usó 856 comprobaciones individuales y 502 grupales, sin omisiones. Las consultas grupales abarcaron 1.977.497 posiciones contando repeticiones. Se simularon sobre las etiquetas completas. Si hay que abrir todas esas posiciones para responder, desaparece la ventaja. El resumen incluye acero y semiconductores en resumen_auditoria.csv. El experimento espectral anterior no utiliza ese oráculo.

## 7. Qué podría publicarse

Hay precedentes claros en [aprendizaje activo de conjuntos de nivel](https://ijcai.org/proceedings/2013/202), [aproximación Lipschitz](https://www.sciencedirect.com/science/article/abs/pii/S0305054802000825), [predicción conforme](https://arxiv.org/abs/2107.07511), [adaptación a deriva](https://arxiv.org/abs/2106.00170), [cierre por corte mínimo](https://doi.org/10.1287/mnsc.22.11.1268), [pruebas de grupo](https://doi.org/10.1561/0100000099) y [reglas de parada para recuperación exhaustiva](https://arxiv.org/abs/2108.12746).

La contribución candidata es el cálculo de los dos extremos del margen compatible durante la adquisición, junto al mínimo de lecturas mediante intervalos de testigos. La búsqueda temática en estos campos no estableció prioridad. La dificultad central para publicación es separar resultados específicos de consecuencias breves de técnicas conocidas. Conviene preparar una nota teórica, obtener revisión matemática independiente, enfrentarla a implementaciones publicadas de estimación activa de conjuntos de nivel y congelar los parámetros antes de evaluar un instrumento o campaña nuevos. No se ha presentado ni publicado un artículo.

## 8. Datos, paquete e interfaz

Datos [Corn de Cargill y Eigenvector](https://software.eigenvector.com/Data/Corn/index.html) y [archivo UCR de series temporales](https://www.timeseriesclassification.com/). Los archivos de origen y las referencias de cada colección se documentan en el paquete. La carpeta XXV contiene el motor, los experimentos, las tablas y las pruebas. Las carpetas XXIII y XXIV incorporan las demostraciones y resultados anteriores. Véase LEEME.md en la raíz.

Ejemplo de uso desde la carpeta XXV, con matrices de espectros de ajuste y calibración independientes y un lector que devuelve el valor de un canal por índice, desde cero.

```python
from motor import Motor
modelo = Motor(ajuste, calibracion)
resultado = modelo.inspect(leer_canal, exact=True)
print(resultado["k"], resultado["k_estimado"], resultado["alarma"])
print(len(resultado["canales"]), resultado["primera_decision"])
```

La primera decisión informa cuándo el margen quedó clasificado bajo los supuestos. El motor continúa hasta determinar todas las etiquetas. Si se observa una contradicción con la envolvente, lee el resto y usa los valores efectivos. Una infracción en una posición no leída puede ser invisible.
