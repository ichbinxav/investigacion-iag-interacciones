# Interacciones LIV · Informe privado

## Resultado de decisión

Recomiendo probar el detector binario en banco antes de negociar una licencia. Mantendría potencia y QR como controles. No hay prueba de ahorro neto industrial, primacía científica ni patente lista. La enumeración excluye 26 puntos en la familia Walsh estudiada. Los archivos históricos se conservan dentro del paquete, con sus conclusiones originales.

## Localizar cambios de ambos signos

El experimento final usa 160 mapas nuevos generados por semilla, diez por cardinalidad de 0 a 15, sobre 256 posiciones. Cada mapa pasa por cinco escenarios y ambos métodos. El soporte queda oculto al algoritmo. Las amplitudes tienen módulo entre 80 y 120. Cada suma diferencial de un subconjunto tiene ruido de módulo máximo 1 salvo hasta cuatro respuestas arbitrarias en todo el episodio. Las pruebas generan ruido uniforme y fallos específicos, sin simular todas las estrategias adversarias. Modos 0 a 4 en final.py corresponden a limpio, alteraciones iniciales aleatorias, supresión durante búsqueda, supresión en verificación y alteración durante confirmación individual. Algunos ataques no llegan a activarse. Los métodos comparten mapas y reglas de ataque, con secuencias de lecturas distintas.

El control explora individualmente. LIV empieza por ocho bloques de 32, divide los que muestran señal y deduce el segundo hijo por resta, sumando los márgenes de ruido. Ambos reciben diez intentos de buscar omisiones por máscaras aleatorias, confirmación individual, dos oportunidades de certificar y barrido robusto si ambas fallan. Se conserva cada voto resuelto. Las cancelaciones y errores de búsqueda solo afectan a las propuestas.

|Indicador|Individual con reparación|Bloques de 32|
|---|---:|---:|
|Lecturas medias|335,78|133,99625|
|Máximo observado|389|1.339|
|Segundas rondas|4|28|
|Barridos robustos finales|0|9|
|Errores de soporte observados|0/800|0/800|

Reducción media del 60,09 %. Intervalo descriptivo de bootstrap del 95 % entre 57,4 y 62,5 %, remuestreando mapas enteros con sus cinco modos. Solo describe la mezcla ensayada. No se estiman amplitudes ni se consigue el objetivo de 56. La primera variante fair.py perdió en modo 1, con 365,99 frente a 345,90. La segunda oportunidad se introdujo después y se probó en semillas distintas. binary.py, mixed.py y fair.py son exploratorios. protocol.md solo cubre la comparación retrospectiva de óptica e imagen.

### Prueba de riesgo

Clasificar una lectura individual como activa si su módulo supera 40 es exacto fuera de fallo. Cinco votos coincidentes incluyen uno válido. Por tanto no se acepta ningún falso positivo. Si se confirman 15 posiciones, el límite de cardinalidad cierra el soporte. Si quedan omisiones, fijar una de ellas antes de verificar. En cada máscara Bernoulli independiente sobre el complemento, al fijar los otros bits las dos sumas ideales difieren en al menos 80. Como máximo una tiene módulo menor o igual a 2. La otra genera alarma incluso con ruido de módulo 1. Para que pasen 25 comprobaciones deben existir como máximo cuatro alarmas ideales inevitables. Su probabilidad se acota por (1+25+300+2300+12650)/2^25 = 0,00045526 aproximadamente. Condicionando en el pasado y sumando los dos riesgos se obtiene como máximo 0,09106 % por mapa. Si falla la segunda tanda, la votación exhaustiva resuelve el resto. El límite es teórico para máscaras frescas e independientes del objeto, que permanece fijo. El generador de semillas simula esa independencia. No cubre deriva, saturación, fallos persistentes fuera del presupuesto, errores de referencia compartidos que violen la cota, ni muchos mapas con un único presupuesto de riesgo.

### Economía

Sea r el coste de una suma colectiva dividido por el individual. Contando consultas vacías como individuales y sin costes auxiliares, LIV cuesta 63,3325 + 70,66375 r y el control 298,67 + 37,11 r. La ventaja desaparece en r ≈ 7,014. Del margen 235,3375 − 33,55375 r hay que descontar la diferencia de calibración, cambios de patrón, cómputo, almacenamiento, riesgo y latencia en esas mismas unidades. El umbral solo compara estos dos procedimientos. Una cámara que capture todo de golpe invalida la comparación por píxel.

## Prueba óptica decisiva

[Glasgow 1215](https://researchdata.gla.ac.uk/1215/) aporta mediciones anteriores del mismo objeto. En 12 calibraciones por 74 condiciones, las 56 filas por potencia ya cumplen distancia 9, por lo que reparar no cambia ninguna. La regla fija empeora al menos un canal en 675 de 888 comparaciones frente a 256 filas. El filtro de banda con retorno a adquisición completa empeora 56 de 130 paradas. No lo usaría para certificar. El coste nominal por caso pasa de 5.120 a 1.120 segundos si se para, más 10.240 por pareja de calibración reutilizada. Las comparaciones no son independientes.

En otra tarea, detectar una excursión en los propios coeficientes, basta observar un testigo positivo o agotar los 255. No se garantiza detectar un defecto en un píxel. Con diez pares por fila, tiempos proyectados en segundos para 74 condiciones, añadir 128.000 a cada columna por calibración común.

|Cuantil|Cobertura LIV|Potencia|Natural|
|---|---:|---:|---:|
|25 %|133620|133900|130400|
|50 %|177000|176720|177260|
|75 %|266740|267680|269420|

Una victoria frente al mejor de ambos, dos derrotas. Los 940 segundos favorables en el último caso no justifican elegir a posteriori ese umbral.

## Protección de máximos

[CAVE](https://cave.cs.columbia.edu/repository/Multispectral), 29 escenas históricas, cada vez 28 para formar el prior. QR con ridge usa 21 bandas. Si un píxel medido alcanza 0,90 ya existe un pico, en otro caso se sigue hasta encontrarlo o agotar las bandas. Esto requiere leer los píxeles de cada banda adquirida y protege existencia, no posición de todos los picos ni máximos de la escena sin ruido. En 25 escenas se detuvo en 21 y en cuatro necesitó 31. Los tres órdenes empatan en 649 de 899 bandas, un 27,81 % menos. El RMSE medio pasa de 0,002290 con 609 bandas a 0,002106 con 649. Cuatro escenas aún exceden 0,01 en alguna banda. El control interno de cuatro bandas cuesta 719 y deja dos incumplimientos. Si hubiera que adquirir 868 bandas de entrenamiento desde cero harían falta 101 escenas similares para amortizarlas frente a barrido completo, ignorando otros costes. Un orden sencillo iguala a LIV.

## Competencia y transferencia

Al explorar otros tamaños sobre las mismas semillas, los bloques de 8, 16, 64 y 256 consumieron 133,57, 125,13, 137,92 y 138,61 lecturas. El bloque 16 ganó retrospectivamente. Se reserva una réplica separada. No se reivindica superioridad frente a todas las bisecciones ni frente a métodos especializados.

### Propiedad intelectual y prueba física

[CN111968032B](https://patents.google.com/patent/CN111968032B/en) aborda adquisición adaptativa de píxel único. [CN114820283A](https://patents.google.com/patent/CN114820283A/en) es otra referencia de orden de muestreo que debe cotejarse reivindicación por reivindicación. La selección adaptativa genérica es una mala base de exclusividad. Como hipótesis de trabajo, estudiar una secuencia concreta de control de máscaras, conservación de votos válidos entre rondas, redistribución del riesgo y conmutación al barrido ante saturación. El prototipo aún no detecta saturación automáticamente. No se ha establecido novedad de la combinación, actividad inventiva ni libertad de explotación. Conservar confidencial hasta revisión especializada.

El [TI DLPLCR4500EVM](https://www.ti.com/product/DLPLCR4500EVM/part-details/DLPLCR4500EVM) permite patrones binarios. Para un piloto hacen falta también detector, óptica, sincronización y referencia diferencial. Validar primero linealidad con máscaras densas y dispersas y comprobar la cota de ruido en todo el rango. Una lectura diferencial puede exigir dos exposiciones. Registrar cambios de patrón, integración, transferencia, consumo y tiempo de recuperación. Si la cota falla se suspende la garantía. Comparar por objeto aleatorizando orden contra barrido, bisección sencilla y selección por potencia para sus respectivas tareas. Exigir margen neto positivo con incertidumbre y límite de cola aceptado por el cliente. No se ha verificado un máximo físico barato por bloque.

### Borrador de contacto · sin enviar

Dear Glasgow imaging team, would you be interested in a blinded comparison of binary adaptive acquisition and fixed controls on unseen objects? We would like to measure end-to-end acquisition time, calibration overhead, saturation and missed changes, including every fallback scan. We can first agree on a non-confidential protocol and instrument limits before exchanging implementation details.

## Reproducción

Ejecutar en LIV con Python, NumPy, pandas, SciPy y scikit-image. Ejecutar python final.py, python resumen.py, python simple.py y python replica.py. Para óptica ejecutar python prueba.py RUTA_photons.zip y python cubos.py DIRECTORIO_CAVE con los archivos originales. Los hashes verifican las entradas. El archivo moments.npz contiene estadísticos derivados. Usar python certify.py y python verify.py para los testigos matemáticos. Seguir Walsh.md para la enumeración. Las notas históricas mantienen el estado de su fecha. No se envió material a terceros.

## Réplica en mapas nuevos

Semillas 56000 a 56159 con cinco escenarios por mapa. Control individual 335,75875, bloque 16 con 129,69125 y bloque 32 con 135,80750. Cero errores observados en los tres. El bloque 16 ahorra 61,37 % sobre el control y 4,50 % frente al de 32, pero pierde en cuatro modos de cinco frente al de 32. Los cuatro barridos finales del bloque 16 contribuyen a elevar el máximo a 1341 frente a 386 del control. El coste del bloque 16 es 55,475 + 74,21625 r frente a 65,16375 + 70,64375 r para 32. Por encima de r ≈ 2,71 conviene 32 entre ambos, manteniendo la mezcla y sin otros gastos. Ambos son variantes sencillas del mismo algoritmo. No se demuestra una ventaja exclusiva.

## Control matemático

La rutina certify.py reproduce 26 − 2√57 y la cota suficiente 8,817222 ε redondeada al alza. Se retiran ocho filas para cubrir cuatro fallos y cuatro discrepancias. Una pareja de cambios opuestos en la misma clase módulo 16 puede ser invisible. El radio no es universal. El testigo de 27 tiene pesos entre 9 y 18. El problema de 26 requiere además la palabra de unos y puntos distintos. La rama 4 repite exactamente los conteos de LIII y la rama 8 termina sin solución tras 886555 prefijos a profundidad seis.

**Cierre computacional de LIV.** La rama 6 completa produjo 1.903.114 prefijos a profundidad seis antes de la poda y ninguna extensión completa. Las tres ramas dan NO. Por la reducción de Walsh.md y la cota externa para longitud 25, el mínimo en esta familia es 27. Aunque el enumerador permite repeticiones en B, excluir el conjunto más amplio basta. Los grupos de permutaciones de cada profundidad se incluyen en el grupo final y preservan el prefijo correspondiente. Por tanto el máximo lexicográfico global del vector de pesos en orden de caracteres nunca se elimina. El orden monótono solo elige un representante de cada permutación de columnas idénticas hasta ese momento. Se trata de una prueba por enumeración sujeta a revisión de código, no de un certificado formal independiente ni de una exclusión de todos los códigos de longitud 26 sin la condición de unos. El último apartado de Walsh.md relata LIII y queda actualizado por este cierre. No se ha establecido prioridad bibliográfica.

La réplica arroja intervalos descriptivos de ahorro del 95 % de 59,34 a 63,31 % frente a individual y de −0,19 a 9,82 % frente a 32. Se usaron 10.000 remuestreos de 160 medias por mapa con reemplazo, semilla 42 de default_rng. La segunda diferencia es inconcluyente.
