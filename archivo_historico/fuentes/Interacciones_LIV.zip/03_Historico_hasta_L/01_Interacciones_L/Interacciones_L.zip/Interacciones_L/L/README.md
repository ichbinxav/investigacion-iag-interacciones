# Interacciones L | ¿Cuánto cuesta detectar un cambio con garantías?

**Decisión para Xavi.** Hay base para ensayar un controlador que avise de cambios y decida cuándo pedir una inspección completa. Todavía no hay evidencia de ahorro neto a calidad equivalente frente a una alternativa sencilla. La licencia comercial por rendimiento sería prematura.

| Vía de investigación | Resultado y estado |
|---|---|
| 1 · Señales continuas | 56 sumas binarias por estado en 256 posiciones. Detección determinista si los cambios ocupan clases distintas módulo 16 y la norma conjunta supera √135 ε. Demostración en la nota técnica. |
| 2 · Ruido, fallos y localización | Cuatro lecturas arbitrarias entre ambos estados y error restante ≤ ε. Con un diseño distinto, 27 coeficientes firmados detectan hasta tres cambios libres si alguno supera 2ε. Un cambio se puede localizar. |
| 3 · Cambios dispersos sin geometría | 56 sumas aleatorias de siete niveles. Riesgo por señal fija bajo hipótesis estrictas. Detectar 15 cambios fue posible en simulación. El localizador rechazó los 500 mapas de 15 cambios. |
| 4 · Competencia | En dos escenas reales a media información se ganó una y se perdió otra por precisión media. En óptica se empató con un método sencillo a 56 coeficientes. |
| 5 · Coste industrial | Sobre registros reales, 5 paradas en 74 condiciones. Tres degradaron la calidad. Con calibración adicional se proyectan 30 horas más de exposición. |
| 6 · Publicación y protección | Nota técnica y código para una revisión externa. La originalidad y la patentabilidad quedan pendientes. |

Las seis vías se han organizado según las prioridades del encargo. Se ha trabajado a partir del repositorio XLIX y de su historial. La carpeta L contiene los experimentos nuevos. No se repitió todo el historial. No se efectuaron capturas físicas nuevas, una revisión científica independiente ni una presentación de patente.

## 1. Qué puede certificar el motor

Se resta una referencia medida con las mismas máscaras. Cada suma cuenta una vez si el instrumento la produce en una operación. Sin referencia disponible hay que contar dos estados. ε es la cota del error de cada residual válido, incluyendo cuantización, ruido, deriva y error de pesos. Se permiten cuatro filas arbitrarias en total. Una desviación típica de ruido no es una cota. El criterio de alarma pide más de cuatro respuestas por encima de ε en valor absoluto.

**56 sumas binarias.** Si los cambios están en un tramo de hasta 16 posiciones seguidas, pueden tener amplitudes reales, signos opuestos y localización inicial desconocida. Cuando la raíz de la suma de sus cuadrados supera 11,619 veces ε se garantiza la alarma y bajo el modelo no hay falsas alarmas. Dos cambios +A y −A en las posiciones 0 y 16 se vuelven invisibles. Para convertir una clase en ubicación absoluta se necesita conocer el tramo. En 24.000 ensayos simulados que reutilizan las mismas señales con dos tipos de avería se detectaron los 12.064 casos sobre el umbral. Hubo 627 omisiones entre 20.000 ensayos con cambio, todas por debajo del umbral, y cero alarmas en 4.000 controles. En 1.920 intentos de reconstrucción se aceptaron 1.545 soluciones, se rechazaron 375 y se certificaron 4.943 posiciones individuales sin falsos positivos observados.

**27 coeficientes firmados.** Dentro de selecciones de filas Walsh de orden 256, con cuatro errores y hasta tres cambios sin restricciones espaciales, el mínimo para la garantía está entre 26 y 27. Un testigo de 27 queda como máximo un 3,85 % por encima del mínimo de esta familia. La cota inferior depende de las [tablas de códigos lineales](https://www.codetables.de/BKLC/BKLC.php?k=9&n=25&q=2). Las 27 filas pueden exigir 54 exposiciones por estado. Este resultado no da la posición de tres cambios ni se extiende a 15. Incluso en el diseño óptico conjunto de 56 coeficientes un ejemplo de cuatro cambios se oculta con una sola avería.

**56 sumas de siete niveles con validación reservada.** Si las máscaras se sortean independientemente de una señal estable y algún cambio supera 24ε, la probabilidad teórica de omisión por señal es inferior a 1,16 × 10⁻³². Es una cota sobre el sorteo, sin incluir incumplimientos instrumentales. Para localizar se propone un mapa con 32 sumas y se comprueba con otras 24 independientes. La probabilidad conjunta de aceptarlo y errar más de 36ε en alguna posición es inferior a 7 × 10⁻⁹. La probabilidad condicionada a la aceptación puede ser mayor. Se marcan valores estimados superiores a 36ε en módulo. Fuera del evento de error se conservan todos los cambios mayores que 72ε en los mapas aceptados.

| Cambios reales simulados | Alarmas / 500 | Mapas aceptados / 500 | Posiciones comunicadas | Falsas observadas |
|---|---:|---:|---:|---:|
| 0 | 0 | 500 | 0 | 0 |
| 1 | 500 | 500 | 500 | 0 |
| 3 | 500 | 344 | 1.032 | 0 |
| 7 | 500 | 16 | 112 | 0 |
| 15 | 500 | 0 | 0 | 0 |

Las amplitudes eran grandes, entre 80ε y 120ε. Se probaron dos modos de avería. El riesgo se demuestra por cálculo, no por el tamaño del ensayo. La abstención obliga a adquirir más información cuando se necesita localizar. Queda abierta la detección determinista con sensibilidad útil a 15 cambios arbitrarios con 56 sumas, así como su localización general.

## 2. Prueba de coste con un instrumento real

Se reanalizaron los [registros de Glasgow](https://researchdata.gla.ac.uk/1215/) y el tiempo del [trabajo experimental](https://pure.strath.ac.uk/ws/portalfiles/portal/216504664/Johnson-etal-OC-2022-Single-pixel-imaging-with-heralded-single-photons.pdf). Hay 991 CSV, una clave duplicada, 99 condiciones únicas de ruido, diez repeticiones y dos canales simultáneos de un solo objeto. Se reservaron 25 condiciones para calibrar y 74 para comparar. El objeto ya se conocía de XLVIII. Se usó una sola selección compartida por los canales y el mismo filtro de variación total. Menor RMSE normalizado es mejor.

| Política fija | Coeficientes | Exposiciones por lote de 10 | RMSE canal 0 | RMSE canal 1 |
|---|---:|---:|---:|---:|
| Completa | 256 | 5.120 | 0,76552 | 0,59988 |
| Cake Cutting | 56 | 1.120 | 0,80604 | 0,65612 |
| Potencia de calibración | 56 | 1.120 | 0,73037 | 0,56871 |
| Interacciones con distancia mínima | 56 | 1.120 | 0,73037 | 0,56871 |
| Interacciones con distancia mínima | 41 | 820 | 0,75145 | 0,59898 |

**56 coeficientes ópticos son 112 exposiciones por repetición**, distintos de las 56 sumas binarias del primer diseño. Con un segundo por exposición se pasaría de 85 min 20 s a 18 min 40 s por lote. Es un 78,125 % potencial de exposición bruta. Se igualó o mejoró la calidad de ambos canales en solo 33 de 74 condiciones. El selector por potencia obtuvo las mismas máscaras a 56 y el mismo resultado. Como control, reproducir sin medir la imagen media de calibración da 0,403 y 0,368. Ese método sería ciego a cambios. El excelente resultado del control muestra por qué este ensayo estático no acredita utilidad ante defectos nuevos.

**Valor de imponer distancia.** A 41 coeficientes la selección por potencia tiene distancia 6 y la optimizada 9, suficiente para el certificado de tres cambios. Entre los presupuestos ensayados, 41 fue el menor con esa garantía y error medio en cada canal no superior al completo. La potencia simple llega a ambos requisitos en 46, una diferencia de 100 s por lote. Sin embargo, reparar la selección con intercambios voraces igualó la máscara optimizada en 11 de 12 presupuestos, incluido 41. No se demuestra una ventaja exclusiva del optimizador. Se eligieron estos presupuestos retrospectivamente.

**Ruido medido.** Al dividir las diez repeticiones en dos mitades, la cota empírica de calibración se superó en 3 de 74 condiciones por canal. En pruebas mixtas de ruido registrado y cambios artificiales de 2,01ε o 4ε, a 56 coeficientes se detectaron 888 de 888 casos. Solo 852 estaban dentro de la cota de ruido. A 0,5ε se detectaron 292 de 444. Los registros no aportan defectos reales etiquetados. La calibración observada no constituye una garantía industrial.

### Economía de la parada automática

La primera fase mide 56 coeficientes. La regla estima ruido y potencia con ellos. Si decide continuar, se reutilizan esas lecturas y se completa hasta 256. El control de calidad se calcula una vez tomada la decisión.

| Escenario en 74 lotes | Paradas | Empeoran en algún canal | Saldo de exposición tras calibrar |
|---|---:|---:|---:|
| Regla automática | 5 | 3 | −30 h |
| Saber de antemano qué lotes saldrán bien | 33 | 0 | +1 h 06 min 40 s |
| Parar siempre | 74 | 41 | +46 h 40 min |

El escenario intermedio exige conocer el futuro y solo informa del techo para esa selección fija y esos lotes. La regla automática ahorraría 20.000 segundos brutos, 5 h 33 min 20 s, un 5,28 %. Si la calibración se hace expresamente, requiere 25 × 5.120 = 128.000 segundos. El saldo es 20.000 − 128.000 = −108.000 segundos. Con calibración existente se evitaría ese cargo. Se necesitan 32 paradas para cubrir solo la calibración y 33 para mejorarla. El coste de errores, repeticiones, integración y mantenimiento empeoraría el saldo. La mediana observada de cálculo para reconstruir un canal fue 0,77 ms a 56 y 0,97 ms en adquisición completa, excluyendo diseño, carga y adquisición. Faltan latencias de hardware, potencia evitable, tiempos de preparación y costes unitarios. El calculador ofrece escenarios editables. Ninguna cifra en euros o kWh es una factura o una medición.

## 3. Competidores neuronales con la misma información

Se evaluaron dos escenas reales, recortando las mismas bandas alternas para todos en software. Se reutilizó el detector de XLVIII y se adaptaron a CPU las implementaciones de [DFAN-HAD](https://github.com/ChengXi-1217/DFAN-HAD) y [JLSAE](https://github.com/fan-jh/JLSAE). Se corrigió y repitió el entrenamiento de JLSAE en Salians tras detectar que la normalización original dependía de bandas descartadas. AP es precisión media sobre el ranking completo. A la derecha va el número de píxeles positivos entre el 1 % más prioritario.

| Método | HYDICE · AP | Encontrados de 19 | Salians · AP | Encontrados de 25 |
|---|---:|---:|---:|---:|
| Interacciones | 0,4723 | 16 | 0,9024 | 23 |
| Ledoit-Wolf con contraste | 0,4248 | 16 | 0,6854 | 21 |
| DFAN-HAD | 0,6919 | 19 | 0,6694 | 24 |
| JLSAE | 0,7516 | 18 | 0,8463 | 22 |

Con una sola semilla, Interacciones ganó por AP en Salians y perdió en HYDICE. DFAN-HAD encontró más positivos con el presupuesto de inspección del 1 % en las dos escenas. No se ha demostrado una ventaja sobre las mejores redes ni se ahorraron exposiciones reales en este ensayo.

## 4. Qué publicar, qué proteger y qué probar

**Artículo candidato.** Plantear la condición de distancia para cambios continuos, el intervalo de 26 a 27 y el coste de imponer la restricción a un instrumento. El borrador técnico reúne pruebas y contraejemplos. Existen antecedentes en marcos resistentes a borrados, diseño de máscaras y validación de reconstrucciones. Falta revisión matemática externa y comparación bibliográfica más amplia para atribuir novedad.

**Patente.** Revisar solo una integración concreta con control de exposiciones, comprobación del ruido y adquisición complementaria, si demuestra efecto técnico diferencial. En Metodos.md se documentan tres familias temáticas y la guía de la OEP. No consta una búsqueda profesional de reivindicaciones ni libertad de operación. Mantener el paquete privado hasta decidir con un especialista si interesa presentar una solicitud antes de difundirlo.

**Prueba de aceptación para licenciar.** Elegir un fabricante de imagen de píxel único con patrones reprogramables. Usar objetos nuevos, defectos de localización conocida y señales de referencia independientes. Cerrar antes del ensayo las amplitudes relevantes, el máximo de omisiones tolerable, el coste de abstenerse y el margen de calidad por canal. Alternar aleatoriamente adquisición completa, potencia con reparación e Interacciones en hardware. Registrar tiempos del controlador, julios de enchufe, exposición, calibración, repeticiones, falsos avisos y defectos perdidos. Exigir ahorro neto frente al mejor comparador con incertidumbre calculada por objeto, cumpliendo los límites de calidad. Como ejemplo de planificación, con cero omisiones se necesitan al menos 299 defectos independientes para situar por debajo del 1 % el límite binomial unilateral al 95 % bajo probabilidad común. No se puede contar cada píxel como defecto independiente.

## 5. Auditoría

El ZIP contiene el historial consolidado disponible, L/Metodos.md, L/Teoria_L.md, código, matrices, mapas de puntuación, CSV individuales y registros. L/repeat.sh descarga fuentes fijadas y vuelve a ejecutar los experimentos. L/validate.py y L/motor.py permiten controles locales. Las cifras de riesgo no cubren la deriva de la muestra, saturación, pesos mal calibrados o averías superiores al límite. La calculadora se verificó con un DOM simulado, sin revisión visual en navegador.
