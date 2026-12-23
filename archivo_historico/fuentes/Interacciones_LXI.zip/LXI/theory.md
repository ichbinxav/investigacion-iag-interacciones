# Certificación LX y revisión de prioridad

## Reznik

En [Reznik, DCC 2011, proposición 2, ecuación 18](https://reznik.org/papers/DCC11_quantization_of_distributions.pdf) el radio L1 es 2a(m−a)/(mN) con a=floor(m/2) y N denominador. Para errores e de d coordenadas, extender por −Σe lleva al hiperplano de suma cero. La mitad de la norma L1 extendida es max(suma de excesos, suma de defectos), exactamente el peor error de una suma de subconjunto. Con m=d+1, multiplicar el radio por NH/2 da H floor((d+1)^2/4)/(d+1). Se puede incrustar la celda unidad de d coordenadas en el simplex dividiendo por un N entero ≥d y completando con la masa sobrante. Redondear al múltiplo entero vecino hacia la celda nunca empeora el objetivo. La distancia mínima en esta representación coincide con la irrestricta, pues todos los vértices 0/1 completan una distribución válida. El extremo de fracciones iguales de Base_redondeo.md muestra que la celda alcanza el radio. Elegir N grande evita atribuir al simplex de baja resolución una propiedad innecesaria.

Conclusión de prioridad. Retiramos la fórmula básica de la lista de novedades. El radio con recorte, su uso para optimizar niveles, la prueba de 78 y la extensión siguiente son candidatos para revisión, sin prioridad acreditada.

## Cómo aceptar con 78 sin optimizar la cardinalidad

Base_LIX.md contiene la prueba anterior. El cambio esencial es fijar un techo K al tamaño de la respuesta devuelta. El tamaño verdadero s sigue siendo desconocido entre 0 y 15. Para cada s incluir todas las alternativas con t bajas, 0≤t≤s, y w altas, 0≤w≤K−s+t, excepto t=w=0. Si t=0, redondear al menos una alta para garantizar anticoncentración. Así se incluyen soportes estrictamente mayores que el verdadero, motivo por el que ya no hay que demostrar minimalidad. Se permite rechazar.

Para cada soporte rival, sobre las m−8 filas comunes que tienen que existir, el residuo entre explicaciones es ≤2. Muestrear j filas aleatorias permite acotar la probabilidad del evento completo por la del evento relajado multiplicada por C(m,8)/C(m−j,8), por conteo de subconjuntos buenos. Antes de condicionar a que sean buenas las j filas siguen siendo independientes. Ordenar las w altas por índice y redondear las primeras b en g celdas iguales por signo. Quedan r=s−t+w−b columnas libres. El error permitido pasa a D=2+20b/g. Tomando g=1+floor(20b(r+1)/(40−2(r+1))) garantiza 2(r+1)D<80. Las columnas libres incluyen las comunes. Condicionar a ellas, fijar los redondeos y elegir pivotes de volumen máximo como en Base_LIX.md. Cada fila restante tiene coeficientes de interpolación de módulo ≤1. Por tanto las sumas de h=t+b variables de coeficientes conocidos de módulo ≥80 deben caer en intervalos de ancho inferior a 80. Al cambiar los signos y aplicar el conteo por anticadenas la probabilidad por fila es ≤p=C(h,floor(h/2))/2^h. Hay al menos j−r filas independientes tras fijar los valores pivote. La contribución es

    C(s,t) C(256−s,w) min_{b,j} (2g)^b p^(j−r) C(m,8)/C(m−j,8).

La suma define U(m,s,K) en cap.py. Cada mínimo se toma sobre cotas del mismo evento. No hay selección retrospectiva de un candidato concreto en el argumento. Para K=9 y m=78 la cota máxima es 0,000056524. Para K=10 la expresión supera 0,004, lo cual no prueba imposibilidad. Una alternativa de soporte grande queda pendiente de más información.

## Regla implementada

1. Intentar un testigo de tamaño ≤1 sobre 56 filas, admitiendo cuatro excepciones y error de 1.
2. Si falla, intentar un testigo de tamaño ≤9 sobre 78 filas con esas tolerancias.
3. En caso contrario, pasar a 100 y exigir el testigo de LVIII de cinco niveles por signo, hasta 15 entradas, residuo ≤38,5 en al menos 96 filas. Si no se encuentra, abstenerse.

Los prefijos se extraen de 100 filas Bernoulli iid. No se reinicia el presupuesto de fallos. Cada comprobación final de residuos usa fracciones exactas sobre los valores binarios de coma flotante suministrados. La búsqueda numérica solo propone. Para el tercer nivel, cualquier testigo falso de la rejilla requiere residuo frente a la verdad ≤39,5 en al menos 92 filas. Se aplica el argumento de anticadenas a las coordenadas perdidas, añadidas o con signo opuesto y la cola binomial del número de filas malas. sense.bound suma sobre soportes, signos y niveles. La existencia de un testigo correcto se sigue del radio de la rejilla original de paso 9 y extremos recortados en 2.

Por unión, max_s[U(56,s,1)+U(78,s,9)] + 0,000583721048 < 0,000678. No hace falta independencia entre etapas. Es una cota por señal fijada antes del diseño, para emitir un soporte falso. No es una probabilidad condicionada a la aceptación. No cubre amplitudes exactas ni una señal elegida tras conocer la matriz. Cambios ±[80,120], tamaño hasta 15 en 256 posiciones, sumas cuantitativas, ruido total ≤1 por fila válida y cuatro resultados arbitrarios como máximo. Múltiples ejecuciones requieren presupuestar el riesgo acumulado.

En adaptive.csv hay 90 señales distintas y cinco modos por señal. Las filas corruptas se sortean entre 100, por lo que algunas no llegan a consultarse. Los casos con inversión o supresión pueden no alterar la respuesta. Simulación de prefijos con respuestas precalculadas. Media 78 solo para la mezcla evaluada. Cero abstenciones observadas no prueba que el buscador encuentre siempre un testigo. Esta extensión no resuelve 15 cambios en 78 lecturas garantizadas.
