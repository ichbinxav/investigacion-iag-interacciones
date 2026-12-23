# Alarma global y mapas

Para detectar existencia de un valor ≥T en el archivo digital se puede pedir el máximo de cada bloque o un bit de umbral por bloque si el dispositivo lo soporta. Un positivo basta. Ante todos negativos se debe cubrir cada índice. Para un oráculo de máximo exacto de hasta b coordenadas sin información lateral, el peor caso óptimo es ceil(n/b). Si algún índice queda sin cubrir en el camino de todos ceros, un único pico en él es indistinguible. Particionar en bloques alcanza el límite. Este argumento no acota al controlador con proyecciones adicionales. Con error acotado se acepta positivo si el límite inferior del máximo alcanza T, se descarta un bloque si su límite superior es menor, y si queda incertidumbre sin positivo se abstiene. Con f respuestas adversarias, repetir 2f+1 veces cada máximo y tomar mediana recupera la cota de ruido si cada bloque tiene como máximo f fallos. No protege un comparador averiado permanentemente.

Para bloques independientes y exactos de probabilidades pᵢ y costes cᵢ, la recurrencia de coste restante es V(S)=minᵢ[cᵢ+(1−pᵢ)V(S sin i)] con V(vacío)=0. Intercambiar un par adyacente cambia el coste condicional en cᵢpⱼ−cⱼpᵢ. Por eso ordenar p/c decreciente es óptimo. No se aplica automáticamente a señales correlacionadas. Once controles aleatorios en el SDK comparan ambas soluciones.

Las filas históricas de imagen reutilizan las proyecciones y RMSE previos, recalculan alarmas exactas en los brutos y simulan el coste del prefijo. La rama de dígitos ejecuta todo el motor. Se calcula vectorialmente la tabla de máximos para el replay y se contrasta con llamadas secuenciales cada 53 objetos. La comparación directa de LII usaba también la reconstrucción, por lo que su coste no equivale al barrido en orden natural. Un máximo de todo el cuadro en una llamada gana si está disponible al mismo precio. No se atribuye invención de esta operación.

# LIII · Proteger la verificación limitando su rango físico

| Resultado | Alcance |
|---|---|
| 43 sumas de exploración y 13 controles dan una cota conjunta de aceptación incorrecta de 0,098913 % por intento | Demostración para una señal fija con hasta 15 cambios fuertes, cuatro averías arbitrarias y resto de errores acotados. No es el error condicionado a aceptación |
| En 1.200 señales adicionales de 15 cambios se aceptaron 552 soportes exactos, se rechazaron 648 y no se aceptó ninguno incorrecto | Simulación, 46 % de cobertura. El objetivo del 95 % queda lejos |
| Con cuatro sustituciones continuas dentro de rango al principio se aceptó 1 de 300 mapas en esa réplica | La garantía controla el riesgo de aceptar. No garantiza recuperar la información, ni aceptar a menudo |
| Menor coste industrial o novedad mundial | Sin demostrar |

## Modelo y prueba

Se mantiene el modelo de LII. En unidades de ε=1 se observa la diferencia estable x de 256 coordenadas con hasta 15 entradas no nulas, de módulo continuo entre 80 y 120. Los pesos admitidos están en {0,1/6,…,1}. Cada suma tiene error absoluto ≤1 salvo hasta cuatro respuestas arbitrarias en todo el ensayo. La primera parte toma el árbol de LII, 19 grupos y presupuesto 43. El filtro heurístico de picos >980 de la exploración no interviene en la prueba. Se congela una estimación v con componentes nulas o de módulo al menos 80. Solo entonces se sortean las 13 filas independientes de validación, con pesos por coordenada iid uniformes en {0,1/6,2/6,3/6}. Las averías de la primera fase no pueden anticipar el sorteo.

**Regla.** Marcar como borrada toda comprobación de módulo observado >901. Rechazar si hay más de cuatro borradas. En las demás exigir |zᵢ−Bᵢv| ≤5,6 sin excepción. Esta reducción deliberada del rango de pesos permite reconocer lecturas imposibles, porque cualquier respuesta válida está acotada por 15×120×0,5 + 1 = 901. Los borrados no cuestan una segunda lectura.

**Demostración.** Si el soporte es erróneo, alguna coordenada de w=x−v tiene módulo ≥80. Dados todos los otros pesos de una fila, las cuatro posibilidades de Bᵢw distan al menos 80/6 entre vecinas. A lo sumo una pertenece a [−6,6; 6,6], de longitud 13,2. Por tanto cada fila ideal cae fuera de esa banda con probabilidad ≥3/4. Fuera de la banda una lectura válida no se borra y su residual observado supera 5,6. Si se acepta un mapa equivocado como máximo cuatro filas ideales pudieron caer fuera, incluso si las averías de comprobación se eligen conociendo todos los pesos. Por independencia condicional, la probabilidad conjunta de aceptar con soporte erróneo es a lo sumo

    Σ(j=0…4) binom(13,j) 3^j / 4^13 = 66379/67108864 < 0,001.

Esto vale también para un error máximo de amplitud >79,2, demasiado grande para prometer reconstrucción fina. El umbral 901 dejaría de servir si aumentaran los cambios, la deriva, los errores de referencia o el máximo de amplitud. Para varias tentativas con nuevas máscaras, repartir el riesgo total. Una aceptación no prueba que cada amplitud sea correcta.

**Generalización.** Si ‖x‖₁≤M, el máximo peso no negativo es b y hay q niveles espaciados al menos Δ, se borra lo que supera bM+ε en módulo. Si un soporte falso fuerza ‖x−v‖∞≥a y Δa>2(h+ε), la cota con m controles de umbral h y f fallos es Σ(j=0…min(f,m)) binom(m,j)(q−1)^j/q^m. Se especializa el argumento de separación de LII. Identificar errores por límites de rango es elemental. La elección de escala y su evaluación son una variante candidata para contrastar, sin reivindicar novedad.

## Ensayos con cuatro mecanismos de fallo

En cada fila de la tabla hay 300 señales por modo. Se sortean posiciones sin reemplazo, amplitudes uniformes entre 80 y 120, signos aleatorios y ruido uniforme en [−1,1]. Modo 0, cuatro picos de 1.000 al principio. Modo 1, se reemplazan por la predicción las cuatro verificaciones de mayor discrepancia, mecanismo artificial que también favorece la aceptación de candidatos correctos. Modo 2, cuatro picos de 1.000 en la auditoría. Modo 3, cuatro lecturas iniciales sustituidas por valores continuos uniformes en [−100,100]. Se comparan las mismas x, con realizaciones de avería, máscaras y ruido que pueden cambiar por método.

| Diseño | Modo 0 | Modo 1 | Modo 2 | Modo 3 | Aceptados correctos / 1.200 | Cota por intento |
|---|---:|---:|---:|---:|---:|---:|
| LII 47+9 | 189 | 232 | 0 | 0 | 421 | 0,453 % |
| 45+11 | 160 | 229 | 0 | 2 | 391 | 0,02354 % |
| 43+13 tolerando 2 discrepancias | 93 | 213 | 0 | 0 | 306 | 0,09399 % |
| 40+16 tolerando 4 | 15 | 151 | 132 | 0 | 298 | 0,07592 % |
| LIII 43+13, borrado por rango | 93 | 213 | 209 | 0 | 515 | 0,09892 % |
| LIII en nuevas señales adicionales | 111 | 210 | 230 | 1 | 552 | 0,09892 % |

En todos estos ensayos, ningún mapa erróneo aceptado. La primera comparación de LIII contra 47+9 gana 214 y pierde 120 pares, diferencia de 7,83 puntos de aceptación. La p binomial bilateral de 3,03×10⁻⁷ sobre discrepancias sin estratificar es descriptiva, sin ajuste por selección de variantes y mezcla de modos. El beneficio se concentra por completo en ataques de pico en la auditoría. En la réplica nueva el error máximo por señal entre mapas aceptados tuvo media 1,166 y máximo 2,342 en unidades de ε. Incluso bajo una hipótesis IID de mezcla, cero errores en 552 aceptaciones solo darían un límite unilateral del 95 % de aproximadamente 0,54 % condicionado a aceptar.

Cinco controles con 40 sumas aleatorias de siete niveles y 16 validaciones de tolerancia 4, 60 señales por modo, dieron cero soportes exactos en 240 por algoritmo y por tanto abstención total. Se implementaron OMP, CoSaMP con reajuste, IHT, Lasso de scikit-learn y minimización de norma uno por LP con restricciones de error. Se les concede el tamaño de soporte 15 para refinar las amplitudes. El centrado reduce el rango. Los métodos sencillos y el LP no modelan explícitamente fallos arbitrarios de baja amplitud. Son controles básicos, no las mejores implementaciones mundiales ni una comparación aislada entre reconstructores sobre idéntica matriz. Ninguna conclusión sobre superioridad general. La alarma por separado no se evalúa aquí.

En una implementación por planos binarios, cada fila de siete niveles requiere a lo sumo tres subexposiciones y una de cuatro requiere dos. El diseño 43+13 podría requerir hasta 155 exposiciones en un estado, antes de referencia. Se necesitan pesos, estabilidad y precisión suficientes. Con dos estados el presupuesto puede duplicarse. El error tras combinar planos debe respetar el modelo. Un rechazo exigiría otra política de inspección y no cuenta como éxito.

## Reproducción

Python 3.12 con NumPy, pandas, SciPy y scikit-learn. Desde esta carpeta ejecutar bash repeat.sh en una copia. k en CSV es presupuesto de propuesta, t es tolerancia de discrepancias. prior.py es copia del código de LII. protocol y lock recogen la planificación local y el añadido de la variante de escala. No existe sello temporal externo. Las primeras señales de base 5301 se usaron en controles antes de la modificación. La serie extra usa una semilla distinta y el algoritmo congelado. Los tiempos dependen de la máquina y comprenden simulación y ajuste, sin adquisición real.
