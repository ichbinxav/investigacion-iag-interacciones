# Interacciones XXVII | Selección de estrategias con certificados compartidos

21 de diciembre de 2026. Ejecución retrospectiva. El resultado más sólido es que el criterio de parada puede garantizar las alertas aunque el método que elige la siguiente medida se equivoque. No existe una estrategia que siempre mida el mínimo posible para cada entrada arbitraria.

## Qué devuelve la máquina

Una prueba abre un bit exacto. Para una ventana de w posiciones que pide al menos k positivos se guardan k testigos positivos o w−k+1 negativos. En el primer caso el umbral está alcanzado y en el segundo ya no puede alcanzarse. Cada lectura se reutiliza sin coste en todas las ventanas que la contengan. El coste es el número de bits distintos consultados. Clasificar bien una ventana no identifica todos sus eventos. Las etiquetas ruidosas requieren otra garantía.

La interfaz es Selector(k) en maquina.py. Una instancia por tarea y fuente, conservada entre bloques. El método resolver(auxiliar, leer) toma los indicadores disponibles y una función que devuelve un bit exacto por índice. Devuelve estrategia, lecturas y decisiones con los índices de sus testigos. Se admite k=1 para ventanas 16, 32 y 64 o k=2 para 16. Los índices empiezan en cero. Longitudes mayores se incluyen solo si caben. Para OR, cada ventana larga se cubre por las cortas. Cada respuesta final conserva sus propios testigos.

## Seleccionar sin conocer la ley

El selector parte de cero por base y tarea. Las seis alternativas son recorrer cada ventana desde el final, desde el principio, por indicador descendente, ascendente y dos órdenes por residuos módulo 16. Todos procesan primero la ventana pendiente de inicio más bajo. El selector usa las lecturas efectivamente obtenidas para simular los costes de las seis órdenes en cada bloque terminado. Rellena provisionalmente con cero lo desconocido y elige para el bloque siguiente el menor coste acumulado. Los empates favorecen al primer método. La imputación nunca sirve como prueba. El coste simulado es exacto si el método simulado pide solo lecturas disponibles. En caso contrario puede estar sesgado. Esta regla no tiene garantía de optimalidad. La referencia EXP3 observa solo el coste del método ejecutado. Se simularon 1.000 trayectorias por tarea y fuente, semilla 27.

## Datos y resultados

Se recuperaron los indicadores y etiquetas de XV–XVI. Se eligieron hasta 120 bloques completos disjuntos equiespaciados de 128 registros por fuente en orden de archivo. El banco consta de 1.025 bloques y 131.200 filas de acero, agricultura, aviación, banca, electricidad, cubierta forestal, inmobiliario, joyería, meteorología y vino. No todas son series cronológicas. Los indicadores y su coste quedan fuera del recuento. Las ventanas son tareas experimentales construidas sobre observaciones reales. En cada base se reinicia el aprendizaje. Los datos se habían utilizado en el desarrollo del proyecto, por lo que la prueba no es externa.

| Coste en consultas | OR | Al menos dos |
|---|---:|---:|
| Barrido total | 131.200 | 131.200 |
| Desde el final | 117.864 | 127.764 |
| Indicador descendente | 117.006 | 127.643 |
| Selector por simulación parcial | 117.299 | 127.545 |
| EXP3 media | 121.475,85 | 128.957,90 |
| Mejor orden fijo por base a posteriori | 116.874 | 127.498 |
| Mejor de seis por bloque a posteriori | 116.402 | 127.245 |
| Certificado mínimo conocido | 114.716 | 120.090 |

Se verificaron los índices y la verdad de 281.875 alertas OR y 115.825 de dos positivos, sin errores. Son dos ensayos separados sobre las mismas filas. Entre los 4.041 eventos positivos quedaron sin consultar 1.445 y 674 respectivamente. Para k=2 el ejecutor puede leer de más en ventanas negativas porque termina el barrido si no encuentra dos positivos. No se atribuye toda la diferencia a la elección de orden.

## Tres demostraciones y sus límites

**Imposibilidad individual.** Para el OR de dos bits, si el primer bit consultado es cero y el otro es uno, se necesitan dos lecturas. Una política que empezara por el otro usaría una. Para cualquier primera elección existe el caso contrario. Si se exige localizar cada evento, una alteración en una posición sin consultar conserva el historial y cambia la lista exacta. La aleatorización no garantiza evitarlo en cada ejecución.

**Mínimo de certificación conocido.** Resolver separadamente las ventanas verdaderas y falsas, ya que las primeras necesitan unos y las segundas ceros. Por extremo derecho creciente, añadir los testigos adecuados más a la derecha que falten hasta cubrir la demanda. Para probarlo, mantener un óptimo que contenga las elecciones previas. En la primera ventana insatisfecha, ese óptimo debe aportar al menos las posiciones requeridas. Las que no coincidan con las elegidas pueden sustituirse por posiciones elegidas situadas más a la derecha. Las anteriores ya estaban cubiertas y toda ventana posterior que contenía la posición reemplazada contiene la sustituta. Se conserva el coste unitario y se concluye por inducción. Es una cota retrospectiva, no el coste alcanzable de antemano.

**Mejor estrategia determinista frente al peor exceso de consultas.** Se conoce la familia de decisiones pero no la distribución. El estado s fija algunos bits. Si todos los resultados están certificados, el valor es el número de consultas de s menos el menor certificado óptimo entre las entradas completas compatibles. Si faltan decisiones, el valor es el mínimo sobre índices sin medir del máximo de los dos valores sucesores. Las consultas previas se cuentan en el valor terminal. La recurrencia es exacta por inducción sobre los bits libres, pues toda estrategia debe elegir una primera consulta y resolver ambas ramas. Se admite cualquier índice libre. Se han verificado 46 configuraciones con n de 4 a 9, anchos de 2 a min(5,n) y k de 1 y 2, evaluando todas las entradas. En las 46 la regla de empezar por el final empató en peor exceso con el óptimo. No se demuestra la igualdad para todo tamaño. Hasta 3 elevado a n estados. El óptimo del peor exceso no minimiza necesariamente la media.

**Aprendizaje acumulado.** Para K políticas y T bloques prefijados, pérdida entre 0 y 1 igual a lecturas divididas por 128, EXP3 actualiza el peso de la elegida multiplicándolo por exp(−η pérdida/probabilidad). Por insesgadez de la pérdida estimada y aplicando exp(−x) ≤ 1−x+x²/2 al potencial suma de pesos, el exceso esperado sobre la mejor política fija es a lo sumo log(K)/η + η KT/2. En efecto, el segundo momento ponderado esperado es la suma de las pérdidas cuadradas de las K políticas, como máximo K. Comparar el potencial con el peso de la mejor y elegir η=raíz(2 log(K)/(KT)) da raíz(2KT log(K)). Es una garantía clásica para esa alternativa, no para el selector por simulación parcial ni para la mejor política cambiante.

## Integración con XXVI y control de agua

En 598 vectores de Corn, Beef, Coffee, Meat y Digits se convierten las variables en bits al percentil 90 de ajuste de XXVI. Se piden OR solapados y se contabilizan las anclas de predicción. El modelo guía el orden, sin certificar por predicción. De 232.348 variables, las tres estrategias usaron 193.437 desde el final, 228.115 desde el inicio y 200.640 guiadas por XXVI. El certificado mínimo sumó 192.701. Un selector adicional que prueba una vez cada orden por partición y después elige la menor media observada gastó 202.245. Se verifica el coste de explorar y la ventaja de la regla simple en este banco. La tarea difiere de reconstruir etiquetas con supuestos estadísticos. En maíz, empezar al final alcanzó exactamente las 148.851 lecturas del certificado.

El control de UCI Water Treatment Plant reproduce las 8.655 decisiones de XX. Se leyeron 606 de 684 bits frente a 587 del certificado óptimo. Había 63 eventos y quedaron sin abrir 24. Las antiguas tarifas de prueba de 5, 20, 20 y 10 USD se conservan solo para reproducir XX. No se demuestra ahorro monetario.

## Novedad y reproducción

La evaluación booleana estocástica, la complejidad por instancia, las carteras de algoritmos y EXP3 son precedentes directos. Referencias https://arxiv.org/abs/1303.0726 , https://arxiv.org/abs/2309.15026 , https://www.sciencedirect.com/science/article/pii/S0004370200000813 y https://doi.org/10.1137/S0097539701398375 . La búsqueda no demuestra prioridad. La igualdad observada en 46 casos es una conjetura de interés para ventanas de ancho fijo y coste uniforme. Para justificar un artículo teórico faltaría demostrarla o caracterizar contraejemplos. Un informe experimental debe especificar las tareas artificiales y repetir con fuentes independientes.

Python 3.12 y requirements.txt. Ejecutar python banco.py, python elegir.py, python maquina.py, python exacto.py, python integrar.py, python integrado_auto.py y python ventanas.py desde la carpeta descomprimida. Los módulos de previo y modelos.csv son las dependencias de XXVI. Datos históricos y definiciones en procedencia_XV.md, que describe XV y no el protocolo de esta ejecución. Corn de Cargill/Eigenvector, series de UCR de timeseriesclassification.com y dígitos de scikit-learn. Agua de https://archive.ics.uci.edu/dataset/106/water+treatment+plant . Comprobar condiciones de redistribución de cada fuente antes de publicar archivos de terceros.
