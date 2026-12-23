# Cierre de «Llevarlo a la práctica» (23-12-2026)

Todo lo marcado **[R]** está **reparado, sin segunda revisión**.

## Respuestas finales

1. **Mercado.** Agua de consumo sigue siendo la primera candidata para *preguntar*, no para construir. El ahorro no exige quitar un paquete entero: basta bajar de tramo de precio. Pero un año limpio no son los tres que pide la ley, y no hay ninguna factura real.
2. **Piloto.** La regla 3+2 vale, pero **16 pares no bastan si también se juzga el plazo**: hacen falta unos **27 pares (5.400 casos)**. El plazo debe medirse por caso; medido al cierre del lote, un piloto por rondas suspende casi seguro.
3. **Datos.** Empezar por Galaxy Zoo, con 92.960 galaxias y de 20 a 70 votos, no «99.000 con 40 o más». MuSiQue sirve si se separa por piezas o se usa su parte «dev».
4. **Cuatro brazos.** Hacerlo con la parte «dev» de MuSiQue y un brazo más. Leyendo los pesos originales a memoria harían falta 1,8 GB libres, no 4,9 (sin probar).

**Común a los cuatro:** no hay cliente, factura ni ahorro real demostrado, y ninguna de estas piezas es matemática nueva.

---

## 1. Mercado

**Se mantiene:** la cota de zonas limpias, la ley, las facturas públicas y las cifras de la agencia de EE. UU.

### Paquetes: lo que decía el teorema 2 era demasiado estrecho [R]
**Enunciado (DEMOSTRADO).** Cada grupo g de parámetros cuesta f_g(n) si se piden n de ellos, con f_g no decreciente y f_g(0) = 0. La visita cuesta c₀. Si se dejan de pedir r_g de los n_g, el ahorro es Σ_g [f_g(n_g) − f_g(n_g − r_g)], más c₀ si no queda nada.
**Prueba.** El coste antes es c₀ + Σ f_g(n_g); después, Σ f_g(n_g − r_g), más c₀ si queda algo. Se restan. ∎
Con f_g constante para n ≥ 1 sale el teorema anterior: solo ahorran los paquetes enteros. Con tramos, ahorra también cruzar un escalón.

**Ejemplo real (CONOCIDO, leído).** [Tarifa 2026 de IMDEA Agua](https://agua.imdea.org/wp-content/uploads/2026/02/Tarifas-de-analisis-2026.pdf), metales disueltos por ICP-MS, sin IVA, primera columna de precios: 1 elemento, 30 €; de 2 a 6, 42 €; de 6 a 12, 67 €.
- Pasar de 8 metales a 7 ahorra **0 €**.
- Pasar de 8 a 5 ahorra 25 € de 67 (**37 %**). Con 6 no está claro: la tarifa pone el 6 en los dos tramos.

Es un centro de investigación, no el contrato de un operador. Demuestra que existen tarifas por tramos, no cuánto ahorraría un cliente.

### Varios metales a la vez
La cota de la revisión es correcta (la rehíce): las zonas con algún exceso son como mucho la suma de los excesos.

| Metales | Zonas sin exceso medido en ninguno, como mínimo |
|---|---:|
| Mercurio y selenio | 7.772 − 293 = 7.479 (96,2 %) |
| Seis, sin arsénico ni plomo | 6.324 (81,4 %) |
| Los ocho | 4.134 (53,2 %) |

Se refiere a las 7.772 zonas que midieron mercurio en 2024. «Sin exceso medido» incluye no haber medido ese metal. El corte es el 50 % del límite (cadmio, 20 %): sirve para bajar la frecuencia, no para eliminar, que pide el 30 %.

### ¿Estaban limpias también en 2022 y 2023?
**No se puede contestar con los informes que pude abrir; sí hay un límite nuevo (DEDUCIDO).** El [tomo de tablas de 2023](https://www.sanidad.gob.es/areas/sanidadAmbiental/calidadAguas/aguasConsumoHumano/publicaciones/docs/2023_INFORME_ANUAL_AGUAS_DE_CONSUMO_TABLAS.pdf), tabla 141, solo compara con el límite legal, no con el 50 %. En mercurio: 6.344 zonas conformes, 2 no conformes y 4.498 que no lo controlaron.
- Por tanto, al menos 7.772 − 6.346 = **1.426 zonas (18,3 %)** de las que lo midieron en 2024 no lo habían controlado en 2023, si las dos tablas cuentan zonas igual.
- No es necesariamente un incumplimiento: a una zona pequeña puede no tocarle cada año.

**Pista para cerrarlo:** la [página del Ministerio](https://www.sanidad.gob.es/areas/sanidadAmbiental/calidadAguas/aguasConsumoHumano/publicaciones/home.htm) enlaza bases anuales de 2022 y 2023 ("INFORMACION_CIUDADANO_2022.zip" y "INFORMACION_CIUDADANO_2023.zip"). No las descargué, por la regla de no bajar datos. No sé si traen valores por zona y parámetro.

### Competencia y precio
- «Poca competencia» queda en «encontré pocos productos en una búsqueda corta» (CONJETURA). [Florida](https://floridadep.gov/water/source-drinking-water/content/monitoring-reduction-program) ya concede exenciones revisando historial y vulnerabilidad, aunque solo para orgánicos sintéticos y por tres años como máximo.
- Según la revisión, la factura de Taibilla salió por la mitad de lo estimado, con 3 o 4 ofertas por lote, y las reducciones ya autorizadas siguieron valiendo tres años. Ambas cosas reducen el ahorro disponible. No las releí.
- La cifra británica se retira como argumento: nadie ha podido abrir el documento.

**Siguiente paso:** pedir a un operador su tarifa por tramos, tres años de resultados y las reducciones ya concedidas. Seguir solo si el ahorro neto llega al 10 %.

---

## 2. Piloto

**Se mantiene:** parar con 3 votos iguales de 5 no cambia el ganador; el techo del 50 %; las tablas de calidad; parar solo para suspender.

### El rival que faltaba: 3+1+1 [R]
Tras tres votos no unánimes se compra el cuarto, y el quinto solo si aún puede cambiar el ganador.

**Enunciado (DEMOSTRADO).** Con los mismos votos en el mismo orden, sea q la proporción de casos con los tres primeros no iguales y s ≤ q la de casos que aún necesitan el quinto. Entonces:
(a) ninguna de las dos reglas cambia el ganador;
(b) 3+2 usa 3 + 2q votos y 1 + q rondas; 3+1+1 usa 3 + q + s votos y 1 + q + s rondas;
(c) si s > 0, 3+1+1 es más barata exactamente cuando una ronda extra cuesta menos de (q − s)/s votos;
(d) el registro de 3+2 contiene todo lo necesario para calcular los votos de 3+1+1.
**Prueba.** (a) Ambas paran con el ganador ya decidido o con los cinco votos. (b) Se cuentan los casos que llegan a cada ronda. (c) Se ahorran q − s votos y se añaden s rondas. (d) Si 3+2 para en tres, 3+1+1 también; si no, 3+2 ha comprado los cinco. ∎

**MEDIDO** (5.145 imágenes de desarrollo ya usadas; 0 cambios):

| | q | s | Votos 3+2 | Votos 3+1+1 | 3+1+1 compensa si una ronda cuesta menos de |
|---|---:|---:|---:|---:|---:|
| Todas | 0,115 | 0,024 | 3,231 | 3,139 | 3,8 votos |
| 311 difíciles | 0,662 | 0,283 | 4,325 | 3,945 | 1,3 votos |

Con una tarifa fija por lanzamiento, un lote de 100 necesita la tercera ronda el 91 % de las veces y ahorra 9,1 votos: compensa si lanzarla cuesta menos de unos 10 votos.

**Decisión.** Pilotar 3+2 y calcular 3+1+1 con el mismo registro, sin tercer brazo ni compras extra. Pasar a 3+1+1 si la ronda es barata y el plazo no aprieta. Esto da sus votos; el precio y el tiempo de sus rondas hay que preguntarlos.

### El plazo, sin calcular hasta ahora [R]
**El criterio original era casi imposible (DEDUCIDO).** En un lote de 100, la probabilidad de necesitar una segunda ronda es 1 − (1 − 0,115)^100 = 99,9995 %. Si las rondas duran parecido, el cierre del lote se retrasa un 100 %, muy por encima del 25 % admitido.

**Reparación:** medir el **tiempo medio por caso** y entregar cada caso al decidirse. Con rondas iguales, 3+2 lo alarga un 11,5 % y 3+1+1 un 13,9 %. Si el cliente necesita el lote entero, no debe usar parada por rondas salvo que la segunda dure menos de un cuarto de la primera.

**Pares para pasar dinero y plazo a la vez con al menos el 90 %** (t de una cola al 5 %, ruido normal, 10 % de gestión, la misma variación en factura y tiempo: todo supuesto):

| Variación entre lotes | 3+2: garantía con 16 pares | 3+2: pares | 3+1+1: pares |
|---:|---:|---:|---:|
| 10 % | 99,8 % | 8 (yo no bajaría de 10) | 11 |
| **20 %** | **66 %** | **27** | 38 |
| 30 % | 11 % | 58 | 83 |

«Garantía» = 1 menos la suma de las probabilidades de suspender cada prueba; no supone independencia. El 92 % anterior era **solo del dinero**. El 82 % de la revisión suponía un 90 % en el plazo; calculado, es el 73 %. Si salen más de 40 pares, se cancela, como ya decía el protocolo.

### Otras correcciones [R]
- **Rival.** «Suspende si un rival sencillo ahorra lo mismo» era contradictorio: 3+2 *es* una regla sencilla. Queda así: el piloto juzga si el **servicio** (regla, integración, medición y garantía) ahorra más del 10 % neto frente a lo que se hace hoy. No se puede atribuir a un algoritmo propio nada que no supere también a 3+1+1. Si el cliente puede ponerlo solo, no hay producto.
- **Modo B.** La revisión acierta: si en los casos auditados se entrega la respuesta de cinco votos, el riesgo efectivo es 0,8 × 1 % y el umbral sube de 44 a 0,44/0,008 = 55 votos. Frente a 3+1+1 vuelve a unos 44 (0,35/0,008). Se sigue recomendando el modo A.
- **Recuperar la instalación.** El beneficio mínimo de T7 es **esperado**, no seguro en N casos concretos.

---

## 3. Datos

### Galaxy Zoo [R]
**Retirado:** «99.000 galaxias con 40 votos o más». Son 92.960, de 20 a 70 votos, mediana 38. En desarrollo llega a 40 el 36,3 %.

**Retirado:** «barajar es legítimo porque el número de votos no dependía de las respuestas». El [artículo](https://ar5iv.labs.arxiv.org/html/2102.08414) confirma que se quitó a voluntarios con más de la mitad de respuestas «artefacto» y al menos 150 clasificaciones: el 11 % de los votos.

**Lo que sí vale (DEMOSTRADO).** *Hipótesis:* los recuentos guardados son fijos, vengan de donde vengan, y se barajan con un sorteo uniforme e independiente. *Enunciado:* la regla que va leyendo los votos barajados se comporta exactamente como la que saca votos al azar, sin repetir, del archivo; su media sobre sorteos mide sin sesgo el coste y la discrepancia con la ganadora **del archivo**.
*Prueba.* Dados los recuentos, el orden uniforme es por definición la extracción sin reemplazo. La media de una muestra de sorteos tiene como esperanza la media sobre todos ellos. ∎
No dice nada del riesgo al pedir votos a personas nuevas. Los empates (1,1 %) se resuelven con una regla fijada antes.

### MuSiQue: la revisión acierta en el riesgo, pero «no está limpio» necesita matiz [R]
**Enunciado (DEMOSTRADO).** Un conjunto fijo de preguntas se reparte al azar, sin mirar el contenido. Para cualquier regla ajustada en desarrollo, el riesgo medio esperado en el examen es el de una pregunta al azar de las que no están en desarrollo.
*Prueba.* Dado desarrollo, y con el tamaño del examen fijado, cada pregunta restante tiene la misma probabilidad de estar en el examen; se toma la media. ∎
Compartir piezas **no** rompe eso. Lo que rompe es extenderlo a preguntas con piezas nuevas. *Contraejemplo:* una regla que memoriza piezas y falla solo con las nuevas. Si el 93,3 % comparte alguna y con eso acierta, el examen da como mucho un 6,7 % de fallos aunque falle siempre en lo nuevo.

**Dos salidas:**

| Salida | Tamaño | Precio |
|---|---|---|
| **«dev» oficial** | 2.417 | Más difícil (52/31/17 % de 2, 3 y 4 pasos). La garantía de «mismo origen» no se traslada. Según la revisión, los autores quitaron el solape con entrenamiento |
| **Separar por piezas** | Unas 4.200 de cada 10.000 | Más fácil: 85–86 % son de 2 pasos |

**Separar por piezas (DEMOSTRADO).** Cada pieza va a un lado por moneda independiente y solo se conservan las preguntas con todas sus piezas en el mismo lado. Ninguna pieza aparece en ambos. Una pregunta de k piezas distintas sobrevive con probabilidad 2·2^(−k) = 2^(1−k).
*Prueba.* Todas a un lado: 2^(−k); hay dos lados. Si una pieza estuviera en los dos, tendría dos asignaciones. ∎
MEDIDO en desarrollo: 2.078 y 2.137 preguntas (se esperaban unas 4.180 en total). Para usarlo, desarrollo se queda solo con su lado y el examen con el otro.

**Repartir por grupos conectados**, como pedía la revisión, también es viable: hay 911 grupos y el mayor tiene 435 de 9.901 preguntas (4,4 %). Está medido solo en desarrollo; con las dos mitades juntas los grupos pueden ser mayores.

En todos los casos: remuestrear por grupos y publicar el resultado por número de pasos. Separar piezas no impide compartir párrafos.

### Tamaños: ¿manda el riesgo o el coste? [R]
**Retirado:** «el riesgo exige más casos en general». **Regla correcta (DEDUCIDO):** el riesgo pide unos c/r casos, con r el riesgo prometido y c = 25,5 si el real es la mitad o 9,1 si es la cuarta parte. Detectar un ahorro del 5 % pide n_c. Manda el riesgo cuando r < c/n_c.

| | n_c | Manda el riesgo si la promesa es menor de |
|---|---:|---:|
| Votos | 291 | 8,7 % (mitad) o 3,1 % (cuarta parte) |
| Documentos | 570 | 4,5 % (mitad) o 1,6 % (cuarta parte) |

Tamaños exactos para riesgos del 1, 2 y 5 %: 2.546, 1.271 y 506 (antes 2.550, 1.275 y 510).

### Los otros dos bancos
NHANES y Building Data Genome 2 siguen como tercera y cuarta opción, **sin comprobar** más allá de lo citado en el primer informe. El uso comercial de NHANES está sin aclarar. Que el núcleo no gane con claridad en dos sectores sigue siendo CONJETURA.

---

## 4. Cuatro brazos

**Se mantiene:** hay que comparar «las dos» también con «solo Interacciones»; las fichas y los bytes no tienen interacción; Qwen2.5-1.5B.

### La trampa ya aparece en datos publicados
Mistral-Nemo 12B en 2Wiki, F1 ([tablas 5 y 7](https://arxiv.org/html/2508.00305v1), leídas con extracción automática): base 14,44; 4 bits 12,79; texto comprimido 24,98; ambas 18,89.
- «Ambas» **gana 4,45 puntos** a la base y a la vez **pierde 6,09** frente a comprimir solo el texto. Mirando solo la base se elegiría mal.
- Interacción: −4,44. La revisión tenía razón: el informe la omitió. El artículo no da intervalos, así que no prueba que exista en general.

### Preguntas [R]
Se cambia el examen de 1.700 por el **«dev» oficial (2.417)**. Aquí se comparan brazos sobre las mismas preguntas, así que no hace falta que tenga la dificultad de entrenamiento. Separar por piezas no basta: solo deja unas 640 preguntas independientes entre sí.

| Preguntas efectivas | Potencia si discrepa el 20 % | Si discrepa el 25 % |
|---:|---:|---:|
| 2.417 (sin pérdida por agrupación) | 95 % | 90 % |
| 1.611 (pérdida de 1,5) | 85 % | 78 % |
| 640 | 52 % | 45 % |

DEDUCIDO: margen de 3 puntos, diferencia real cero, aproximación normal, una sola puerta. Para el 80 % con el 20 % de discrepancia, la agrupación puede inflar la varianza hasta 1,76 veces; está **sin medir** en «dev».

**Interacción:** con 1.700 preguntas independientes se vería desde 4,3 puntos si las discordancias son del 20 % y las dos diferencias son independientes, y desde 6,1 en el peor caso. Ver 4,44 puntos en ese peor caso pediría unas 3.200.

**Conflicto:** ese «dev» está reservado para probar el aviso de cambios de la versión 2. Hay que congelar ambas cosas y abrirlo una sola vez.

### Un brazo más [R]
El control BB cambia pesos y selector a la vez. Se añade **C1 = GPTQ + nuestro selector**. Como Δ(11,BB) = Δ(11,C1) + Δ(C1,BB), el primer término mide nuestros pesos y el segundo nuestro selector (DEMOSTRADO: suma telescópica). Son seis brazos.

### Tres veredictos, no dos [R]
Con el intervalo de dos lados del 90 % (5 % por lado) de la diferencia y margen de 3 puntos:
- **aguanta** si el intervalo entero está por encima de −3;
- **daña** si entero está por debajo de −3;
- **no demostrado** en otro caso.

**DEMOSTRADO:** si cada límite falla con probabilidad ≤ 5 %, declarar «aguanta» cuando la pérdida es de 3 o más, o «daña» cuando es de 3 o menos, ocurre con probabilidad ≤ 5 %. *Prueba.* Cada error exige que un límite quede al lado equivocado del valor real. ∎ En la práctica ese 5 % es aproximado, por la normal.

| Resultado | Decisión |
|---|---|
| 11 aguanta frente a 00, 01 y 10, ahorra ≥ 20 % de fichas y supera a BB | Seguir con lo propio; repetir en el 7B |
| Igual, pero sin superar a BB | Combinar con GPTQ y la regla sencilla. C1 dice qué pieza propia no aporta |
| 11 **daña** frente a 01 | No comprimir a 4 bits, aunque iguale a la base |
| 11 **daña** frente a 10 | Quitar el selector |
| Cualquier «no demostrado» decisivo | No decidir en contra ni a favor, y no añadir preguntas |

En bytes, nuestros pesos solo ocupan un 0,6 % menos que GPTQ. Solo podrían justificarse por acierto.

### Disco [R, sin probar]
Al medirlo quedaban 1,0 GB libres. El plan anterior (4,9 GB) pediría liberar 3,9. **Alternativa:** leer el original de internet a memoria, como ya se preveía para el GPTQ. En disco quedarían 676 MB de pesos propios y 100 MB de resultados: 0,78 GB, o **1,8 GB con la reserva**. Faltarían unos 0,8.
- Los 3,1 GB del original caben en los 24 GB de memoria.
- Si el proceso se corta, hay que volver a leerlo; y si el Mac usa memoria de intercambio, gastará disco.
- Tiempos sin medir: de 3 a 6 horas para comprimir. Las 5 horas de respuestas pasarían a unas 8 o 9 con seis brazos y 2.417 preguntas.
- Leer 3,1 + 1,15 GB necesita permiso del dueño. No he descargado nada.

---

## 5. Veredicto sobre la revisión
**Acierta** en Galaxy Zoo, la interacción omitida, la regla 3+1+1, la cota de paquetes, el control mezclado, el «pierde» ambiguo y los tamaños de riesgo.
**Matizo dos cosas:**
- El examen de MuSiQue no es inválido para el riesgo medio de ese banco; no sirve para prometer sobre preguntas con piezas nuevas.
- El 82 % del piloto era un supuesto. Calculado es el 66 %, y con el plazo medido al cierre del lote sería casi cero.

## 6. Qué queda abierto
1. Una factura de agua desglosada, con tramos y reducciones ya concedidas. **Decide el mercado.**
2. Si las bases públicas de 2022 y 2023 traen valores por zona. Requiere permiso para bajarlas.
3. Votos por caso, precio y duración de cada ronda y variación entre lotes en un cliente real.
4. Techo de ahorro en los cuatro bancos, antes de abrir exámenes.
5. Agrupación en el «dev» de MuSiQue; acierto y discordancia del 1.5B.
6. Quién abre ese «dev» y cuándo, y permiso para leer los modelos.
7. Uso comercial de NHANES, y si algún contador de energía responde máximos por intervalo.

## 7. Cálculo
Un solo proceso, con turno: "cierre.py" y "cierre.txt"; "lanza.sh" lo lanza. Solo mitades de desarrollo; ningún examen abierto. A mano: potencias de cuatro brazos, cruce entre riesgo y coste, zonas y tarifas. No se repitieron las simulaciones del piloto ni las respuestas de los modelos. Los PDF leídos quedaron en las carpetas temporales de la herramienta.
