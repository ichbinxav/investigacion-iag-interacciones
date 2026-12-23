# Interacciones LII · Cuándo dejar de medir

**Informe técnico privado · 21 de diciembre de 2026**

| Afirmación | Veredicto | Alcance |
|---|---|---|
| Parar antes conservando un umbral de error | Sí bajo hipótesis | En 45.032 imágenes reales con mediciones simuladas, cero errores RMSE mayores de 0,05. Se usaron 54,14 % menos coeficientes que en el barrido completo. |
| Igualar la precisión completa o conservar cualquier anomalía | No | El error medio sube y hubo 284 omisiones de una alarma de brillo sin comprobación adicional. |
| Corregir esa alarma concreta | Sí en el archivo | Con lectura directa adicional desaparecieron los 284 fallos y 461 falsas alarmas. Queda un 16,46 % de ahorro de operaciones si todas cuestan lo mismo. |
| Transferir el resultado a un instrumento | Pendiente | En Glasgow existe un escenario favorable escogido retrospectivamente. En CAVE el control de cinco bandas no protege la calidad de cada banda. |
| Localizar 15 cambios en 56 sumas | Parcial | 372 mapas correctos aceptados en 500 simulaciones conocidas y 1.238 en otras 2.500 nuevas con diferente mezcla de averías. Se rechazó el resto. |
| Demostrar ahorro económico neto industrial | No | Hay umbrales de rentabilidad y costes históricos de tareas digitales. Faltan transacciones evitadas y costes de operación del controlador. |
| Invento patentable | Sin determinar | Antecedentes cercanos en control secuencial, validación y parada óptica. |

## Resultado principal

LII reutiliza las lecturas destinadas a comprobar la calidad. Si la comprobación indica que hace falta más información, el controlador elige direcciones nuevas que no repitan ninguna de las anteriores. Con las operaciones lineales admitidas se puede completar la imagen sin superar 1.024 coeficientes para 1.024 posiciones. Conservar una alarma de pico exige una operación adicional y puede superar ese tope.

La distinción comercial es importante. Un contrato que pida un RMSE máximo de 0,05 sobre intensidades en [0,1] permite una imagen menos precisa que la completa. Ese valor es una tolerancia de investigación elegida aquí, sin aprobación de un cliente. El objetivo estricto de LI exigía que ninguna salida fuera peor que la completa en los dos canales. Se conserva ese criterio en Glasgow y se mide por separado.

## 1. Seis vías ejecutadas

| Vía | Trabajo | Resultado |
|---|---|---|
| 1 · Certificado residual | Cota de energía pendiente con distribución beta, ruido acotado y control simultáneo en cada etapa | Se puede parar mirando solo lecturas disponibles. Teoría y contraejemplo en Teoria.md. |
| 2 · Comprobaciones independientes | 64 proyecciones aleatorias por etapa, conservadas en la reconstrucción y en las siguientes adquisiciones | 13,38 % menos lecturas que el contraste que descarta las comprobaciones fallidas con calendario equivalente. |
| 3 · Calibración y parada secuencial | Se ensayaron estimación interna del residuo, calendario elegido en 1.000 imágenes, calibración conformal, cuatro controles dañados y corte por bandas | El método principal no necesita imágenes de calibración. Sí necesita una cota válida del error instrumental. |
| 4 · Transferencia | Aplicación sin reajuste en SVHN y replay de dos instrumentos ópticos con métodos adaptados | El rendimiento depende fuertemente del tipo de señal. El controlador de proyecciones no se ejecutó en esas cámaras. |
| 5 · Localización | Agrupación adaptativa de 47 sumas, 9 comprobaciones y abstención | Se recuperan algunas configuraciones de 15 cambios. La cobertura cae a cero en un modo de fallo. |
| 6 · Economía y orden de adquisición | Calendarios, rutas de lectura, coste por tipo, amortización, mayoría y compra por lotes | Se cuantifica cuándo dejaría de compensar. No hay evidencia de rentabilidad garantizada. |

El presupuesto de riesgo en el ensayo principal es de 0,005 repartido sobre hasta 50.000 casos y cuatro instantes. Se obtuvo una banda de confianza simultánea para esos tiempos discretos por reparto de riesgo. No es una secuencia válida para ampliar ilimitadamente el número de intentos ni una tasa condicional de error entre paradas. No se presupone una distribución de señales, pero deben permanecer fijas e independientes del diseño aleatorio. El error aditivo de cada coeficiente firmado se limitó a ±0,002. Las capturas reales pueden incumplir estas condiciones.

## 2. Imágenes reales con nuevas lecturas simuladas

Se usaron imágenes de prueba [CIFAR-10](https://huggingface.co/datasets/uoft-cs/cifar10), [Fashion-MNIST](https://github.com/zalandoresearch/fashion-mnist) y [SVHN](https://huggingface.co/datasets/ufldl-stanford/svhn). Se convierte a luminancia, se representa en 32 × 32 y se rellena con ceros el borde de Fashion. La simulación calcula productos escalares sobre imágenes ya digitalizadas. Un producto escalar arbitrario de precisión real no necesariamente equivale a una exposición. El algoritmo consume únicamente las lecturas pedidas. El simulador dispone de la imagen para generarlas y un evaluador separado compara al final.

| Serie | Imágenes | Coste medio sobre 1.024 | Ahorro | Paradas antes de completar | RMSE medio | RMSE máximo |
|---|---:|---:|---:|---:|---:|---:|
| CIFAR-10 | 9.000 | 607,88 | 40,64 % | 9.000 | 0,01950 | 0,03437 |
| Fashion-MNIST | 10.000 | 938,58 | 8,34 % | 8.603 | 0,01629 | 0,03346 |
| SVHN | 26.032 | 241,62 | 76,40 % | 26.032 | 0,00966 | 0,03084 |
| Conjunto | 45.032 | 469,59 | 54,14 % | 43.635 | 0,01310 | 0,03437 |

El barrido completo simulado tuvo RMSE medio 0,00115. Se mantuvo la tolerancia contractual hipotética, pero se perdió precisión respecto a ese barrido. Ninguno de los 1.397 retornos a medición completa se contó como parada anticipada. La reducción agregada asigna más peso a SVHN. Si cada base pesa un tercio es 41,79 %. Al exigir RMSE ≤0,025 la reducción agregada baja a 43,62 % y en Fashion a 0,29 %. Con 0,075 la reducción agregada sube a 60,07 %. No se evaluó la exactitud de los dígitos, del color ni de clases de objetos en este ensayo.

Se seleccionó el diseño final tras observar los resultados de la primera versión en CIFAR y Fashion. El calendario de la extensión se fijó por escrito antes de evaluar SVHN, que era nuevo para este ensayo. No existe registro de tiempo externo. Las imágenes están agrupadas en bancos de máscaras y no se tratan como 45.032 ensayos estadísticamente independientes. Los tiempos medios por imagen dependen del lote. La generación de bases sumó unos 30,4 s, la lectura simulada y decisión unos 2,5 s y la síntesis en coordenadas DCT unos 3,7 s. No incluyen todas las conversiones, cambio de máscara, comunicaciones o tiempos del instrumento.

### Qué aporta frente a alternativas

- En el ensayo inicial sin reutilizar controles fallidos se redujo un 33,91 % en CIFAR y se gastó un 15,92 % de más en Fashion. Una regla sin corrección estadística incurrió en 368 y 402 incumplimientos respectivamente. La opción conformal produjo 1 y 0 incumplimientos, con ahorro del 39,41 % en CIFAR incluyendo la calibración y un sobrecoste del 0,11 % al transferirla a Fashion. La robustez ante cuatro borrados de control bajó el ahorro a 18,38 % en CIFAR y produjo sobrecoste de 23,67 % en Fashion. Este último ensayo protege solamente las filas de verificación.
- En la comparación posterior con el calendario de LII y controles nuevos que se descartan al continuar, se necesitan 542,14 lecturas de media frente a 469,59 con reutilización. Ambos cumplen el umbral en la muestra. Es una comparación entre políticas, con sorteos diferentes.
- Se calculó retrospectivamente el prefijo DCT fijo más corto que cumplía el umbral en cada archivo, bajo el ruido ensayado. Fueron 626, 997 y 370 lecturas en CIFAR, Fashion y SVHN respectivamente. LII consume un 16,20 % menos en conjunto que elegir esos tres presupuestos fijos con información retrospectiva. No es una cota frente al óptimo adaptativo.
- Una regla sencilla que extrapola la energía de las últimas 64 frecuencias consumió 436,39 lecturas y falló en 61 imágenes, todas de Fashion. Con márgenes ×2 y ×4 consumió 543,69 y 664,13, con 1 y 0 fallos respectivamente. LII usa un 29,29 % menos que la versión ×4. Si el comprador acepta menos de un 1 % empírico de fallos, la versión ×1 ya lo alcanza en estos archivos y gasta menos. No tiene la misma garantía frente a señales arbitrarias. En un contraejemplo de alta frecuencia su versión ×4 predice una cota de 0,00713 con error real 0,06.
- Usando el presupuesto variable elegido por LII como información adicional, truncar la DCT a ese número también cumplió el umbral en las imágenes probadas. Es un comparador que ya sabe cuándo parar. La evidencia apoya sobre todo la selección del presupuesto y la cota. No establece que la reconstrucción sea la mejor posible.

## 3. La prueba que cambia la conclusión industrial

Se añadió una decisión ilustrativa. ¿Hay al menos un píxel de valor ≥0,90? En los 1.024 casos sintéticos con un píxel blanco aislado, los 1.024 picos cayeron por debajo del umbral en las reconstrucciones aunque se cumplía el RMSE. Al comprobar directamente el candidato bastó un píxel extra en cada caso. Sobre los archivos reales, el coste fue mucho mayor.

| Archivo | Omisiones sin control | Falsas alarmas sin control | Errores tras comprobar | Operaciones medias con control |
|---|---:|---:|---:|---:|
| CIFAR | 151 | 294 | 0 | 981,40 |
| Fashion | 42 | 0 | 0 | 939,44 |
| SVHN | 91 | 167 | 0 | 779,67 |
| Total | 284 | 461 | 0 | 855,47 |

La comprobación funciona sobre el máximo de intensidad y requiere acceso exacto a píxeles individuales del original digital. No recupera necesariamente sus localizaciones completas ni preserva anomalías clínicas, químicas o industriales. Todas las imágenes de Fashion tienen un pico bajo esta definición. La prueba es exploratoria. En 14.319 imágenes se necesitaron más de 1.024 operaciones, con un máximo de 1.952. La garantía de no superar las 1.024 solo vale para el RMSE.

### Cuenta de equilibrio

La referencia directa cuesta 46.112.768 lecturas. El motor pide 21.146.432 proyecciones y la alarma otras 17.377.018 lecturas directas. Sean p el coste marginal evitable de un píxel, r el coste de una proyección en unidades de p y F todos los costes incrementales de la campaña. El saldo es

    (46.112.768 − 17.377.018 − 21.146.432 r) p − F.

Con F=0 y p positivo se requiere r < 1,35889. Sin alarma se requiere r < 2,18064. Si cada proyección cuesta el doble de una lectura directa, la tarea solo con RMSE ahorra 8,28 % y la tarea conjunta tiene un sobrecoste del 29,40 %. Si el sensor lee todos los píxeles simultáneamente o no admite estos patrones, este modelo no corresponde a la factura del instrumento. En el coste incremental hay que incluir calibración, cómputo, puesta en marcha, repeticiones, cambio de patrones, latencia, energía y coste del error, evitando dobles recuentos.

## 4. Mediciones físicas de archivo

**Glasgow.** Se reprodujeron los 227 fallos en 429 paradas de LI usando las doce parejas en las mismas 74 condiciones. Una regla de intervalo, escogida tras examinar resultados, logró 12 paradas sin pérdida de calidad en una selección favorable de dos calibraciones. Descontando ambas se ahorrarían 37.760 segundos de exposición, unas 10 h 29 min, 9,97 %. Con una auditoría de 32 coeficientes quedan 7 paradas y 3,51 % de saldo. Cambiando las calibraciones a las doce parejas originales se observan 56 fallos en 130 paradas y 32 en 80 con auditoría. Un único objeto y umbrales exploratorios impiden convertir el mejor caso en garantía. El [estudio de Glasgow](https://researchdata.gla.ac.uk/1215/) es histórico.

**Columbia CAVE.** Se recuperaron 30 archivos de escenas y se analizaron los 29 de 16 bits, con 31 bandas cada uno. Se propusieron bandas intermedias por interpolación y se verificaron cinco al azar. Las 29 escenas quedaron bajo el límite global del 1 % de escala con 729 de 899 bandas. En 12 de las 17 paradas alguna banda incumplió ese límite. La regla fija de 21 bandas fue más barata, con 609 bandas y cero fallos globales. En otra tarea, decidir si al menos dos bandas tienen un 1 % de píxeles sobre media escala, el barrido decreciente sencillo consumió solo 197 bandas, frente a 288 desde el centro. Ambos conservan la decisión exacta. Cada banda puede tener duración distinta. Véanse los [datos CAVE](https://cave.cs.columbia.edu/repository/Multispectral) y el método en externo.

No se accionaron físicamente los instrumentos. Ambos ensayos usan lecturas ya capturadas. No validan la disponibilidad de proyecciones ortogonales aleatorias ni el acceso exacto a píxeles. No se ha medido un ahorro de electricidad, tiempo de máquina ni euros en producción.

## 5. Localización y pruebas con pagos históricos

En el problema de 256 posiciones, 47 sumas adaptativas y 9 controles localizaron las 15 posiciones en 372 de 500 simulaciones previas, con abstención en 128. Se requiere que cada cambio tenga amplitud entre 80 y 120 veces el error acotado, siete niveles de peso y referencia compatible. La cota de aceptación con mapa erróneo es 0,453 % por intento bajo esas hipótesis, más débil que la de L. Con el antiguo reparto de 32+24 y riesgo más estricto no se obtuvo ninguna aceptación en la prueba de 15. En 2.500 señales nuevas se aceptaron 1.238 mapas sin fallos de ubicación observados. Cuatro picos durante la auditoría causaron 805 abstenciones de 805 en ese subgrupo. Las abstenciones exigen otra vía de inspección si el mapa es obligatorio. Detalles en localizar.

**Tarea de compra digital.** El estudio [CIFAR-10H](https://cocosci.princeton.edu/papers/humanuncertainty.pdf) documenta 1,50 USD por participante. En una tarea reducida a la clase más votada de cada imagen se mantuvieron las 10.000 decisiones comprando una media de 2.414 de 2.571 asignaciones en cinco rondas simuladas. El ahorro directo modelado es 235,50 USD, un 6,11 % sobre 3.856,50 USD, si los encargos aún no se han pagado y se pueden evitar. Es el máximo sobrecoste incremental medio admisible. En cinco órdenes la cifra mínima fue 217,50 USD. El método original investigaba distribuciones completas de opinión, que esta regla no conserva. No se alteró ningún pago real. En dos archivos de Snow con 1.262 decisiones y un gasto publicado de 21,86 USD, la expectativa prorrateada de remuneración evitable fue 6,09 USD. Los comparadores son reglas conocidas de mayoría. No justifican una patente por sí solos. Véanse datos y otra.

## 6. Qué merece un piloto y protección

La propuesta para evaluar es un controlador que acumule las comprobaciones como parte de la medida, limite el presupuesto de adquisición y cambie a inspección directa cuando una característica crítica quede sin resolver. El equipo candidato debe aceptar patrones reprogramables, dar acceso a la referencia y poder medir directamente las zonas dudosas. Antes de desarrollar una integración a medida conviene cronometrar una proyección y una lectura directa. Si la relación de costes supera 1,359 en esta mezcla de escenas y se exige la alarma, no se alcanza el equilibrio siquiera sin gastos fijos.

La búsqueda preliminar de antecedentes recoge cinco documentos de patente y ocho publicaciones en antecedentes.md. La parada secuencial, la validación con proyecciones y la selección adaptativa tienen antecedentes próximos. No está acreditada una invención patentable ni libertad de operación. La contribución candidata a revisión es la realización física del controlador y sus comparaciones, especialmente el coste de comprobar anomalías. No se presentó solicitud ni se difundió públicamente el prototipo. Mantener la documentación privada hasta revisar con un especialista la novedad, la actividad inventiva y cualquier divulgación previa.

**Criterio para avanzar.** Fijar primero un instrumento, un defecto físico y su coste de omisión. Medir costes en condiciones alternadas con lectura completa, regla de energía simple y LII, incluyendo todas las comprobaciones y abstenciones. Exigir que el límite inferior del ahorro neto sea positivo y el límite superior unilateral del riesgo entre paradas sea inferior al 1 % por población de interés. Con cero errores y ensayos independientes de probabilidad común se requieren al menos 299 paradas evaluadas para este último criterio al 95 %. Si se prueban varios defectos o reglas hay que presupuestar esa multiplicidad.

## Reproducción y alcance

- Dentro del ZIP, Teoria.md recoge las demostraciones y sus restricciones. core/recycle.py contiene el controlador y el simulador, core/bound.py el cálculo de las cotas, core/peak.py la inspección de picos y core/replay.py el ensayo inicial. Los CSV comprimidos incluyen las decisiones individuales. El código de cada estudio está en su subcarpeta. No incluye datos fuente de terceros ni el histórico anterior completo.
- En una copia limpia, usar Python 3.12 y las versiones de requirements.txt. Ejecutar python verificar.py para revisar las tablas existentes sin descargas. bash repeat.sh descarga con comprobación de huellas y regenera el núcleo y los ensayos digitales de CIFAR y localización. bash repeat.sh all añade Glasgow, CAVE y Snow. Los archivos originales deben seguir accesibles. Los tiempos varían por equipo. El script sobrescribe las tablas generadas en la copia. Los módulos se ejecutaron por separado durante el desarrollo. El lanzador conjunto se comprobó sintácticamente.
- La calculadora HTML es autónoma. Se comprobó su aritmética mediante Node con un DOM simulado, sin revisión visual en navegador. No se envían datos. Los cálculos de coste son escenarios.
- protocolo.md y el protocolo de reciclaje son documentos locales sin sello de tiempo independiente. Se identifican los análisis exploratorios. Investigación asistida por IA, sin revisor externo, sin certificación industrial y sin participación comercial de los autores de los datos.
