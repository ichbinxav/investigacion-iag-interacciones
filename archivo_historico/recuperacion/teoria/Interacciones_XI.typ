#set document(title:"Qué se puede dejar de medir sin contadores colectivos",keywords:("interacciones","certificados","mediciones"))
#let ink=rgb("#123238")
#let teal=rgb("#006a63")
#let gray=rgb("#435c66")
#let sand=rgb("#e9f3f0")
#let amber=rgb("#fbefd6")
#let sans="DejaVu Sans"
#set page(paper:"a4",margin:(x:21mm,top:21mm,bottom:21mm),
 header:context [#set text(font:sans,size:8pt,fill:gray)
  INTERACCIONES XI #h(1fr) NOTA DE INVESTIGACIÓN #h(8pt) / #h(8pt) 21 DIC 2026
  #v(3pt)#line(length:100%,stroke:0.6pt+teal)],
 footer:context [#set text(font:sans,size:8pt,fill:gray)
 #line(length:100%,stroke:0.4pt+rgb("#a4b9ba"))#v(3pt)
 ESTUDIO EXPLORATORIO #h(6pt) / #h(6pt) SIN REVISIÓN POR PARES #h(1fr) #counter(page).display("1")])
#set text(font:"Libertinus Serif",size:12.1pt,lang:"es",fill:ink)
#set par(justify:false,leading:0.73em,spacing:0.88em)
#show heading.where(level:1):it=>block(above:1pt,below:10pt)[#text(size:22pt,fill:ink,weight:"bold",it.body)]
#show heading.where(level:2):it=>block(above:13pt,below:7pt)[#text(font:sans,size:10.4pt,fill:teal,weight:"bold",it.body)]
#show link:it=>text(fill:teal,it)
#let boxnote(body,color:sand)=block(width:100%,fill:color,inset:10pt,radius:3pt,above:8pt,below:8pt,body)
#let cap(body)=text(size:9.6pt,fill:gray,body)
#let tag(body)=text(font:sans,size:8.6pt,fill:teal,weight:"bold",body)
#let th(..xs)=table.header(..xs.pos().map(x=>text(fill:white,weight:"bold",x)))
#let tab(cols,..xs)=block(above:7pt,below:8pt)[#set text(size:10.5pt)
#table(columns:cols,align:(left,right,right,right,right),stroke:none,inset:(x:5.5pt,y:5.5pt),fill:(x,y)=>if y==0 {ink} else if calc.odd(y){sand} else {white},..xs)]

#let sub(t)=[#tag[#t]#v(10pt)]
#sub[01    /    RESULTADO]
#text(size:27pt,weight:"bold")[Qué podemos dejar de medir sin perder excepciones]
#v(6pt)
#text(size:14pt,fill:gray)[Búsqueda de reglas con señales individuales, pruebas de transferencia y límites de la garantía.]
#boxnote[*Prueba en otra estación.* En Saaleaue, el algoritmo localizó las 3.731 observaciones con presión de vapor de al menos 22 mbar entre 471.485 registros válidos de 2017 a 2025. Consultó la presión de vapor de 135 filas. En todas las filas conocía otras tres señales meteorológicas.]
== Qué cambió respecto al estudio anterior
En cada consulta se pidió un valor o una etiqueta de un único registro. Nunca se preguntó cuántos positivos había en un intervalo. El algoritmo puede leer, ordenar y comparar todas las variables auxiliares. Al terminar se abrió la columna completa reservada para evaluar errores.
La clasificación exacta exige que se cumpla una relación estructural. Si una sola observación excepcional puede violar todas las reglas sin alterar las señales visibles, omitirla no deja ninguna pista. Esa imposibilidad también afecta a un algoritmo que aprende las reglas por sí mismo.
#tab((1.7fr,1.22fr,1.3fr),th([Archivo],[Filas válidas],[Uso]),
[Chicago T3 de 2019],[1.640.718],[Descubrimiento],
[Chicago T2 de 2019],[1.108.163],[Transferencia],
[Jena 2009–2016],[420.551],[Descubrimiento],
[Beutenberg 2017–2025],[473.342],[Prueba temporal],
[Saaleaue 2017–2025],[471.485],[Otra estación],
[Electricidad doméstica],[2.049.280],[Sensibilidad],
[Vuelos de Nueva York],[327.346],[Abstención],
[*Total*],[*6.490.885*],[Cuatro ámbitos])
#cap[Se cuentan filas, una vez por archivo. Los umbrales, semillas y controles repetidos no multiplican el tamaño de la muestra. Los éxitos sobre campos derivados miden la reducción de consultas a esos campos. No miden energía, latencia ni ahorro físico de sensores.]
#pagebreak()
#sub[02    /    PRUEBA DE TRANSFERENCIA]
= La excepción del 10 de julio
El objetivo fue clasificar la presión de vapor real con observaciones meteorológicas de Jena. En 2009–2016, la búsqueda entre 102 expresiones seleccionó el producto de la humedad relativa por la presión de vapor de saturación. Es una relación meteorológica conocida. Se aprende el orden y la zona donde el redondeo obliga a consultar.
En Beutenberg, el 10 de julio de 2024 a las 10:20, el archivo registra 88,86 % de humedad y 24,51 mbar de presión de saturación. Su producto, dividido por cien, da 21,779586 mbar. El valor archivado es 22,04 mbar. La regla aprendida habría descartado esa fila. El archivo por sí solo no permite identificar la causa de la discrepancia.
== Reparación y prueba separada
Después de ver el fallo, se permitió una segunda fórmula basada en otras columnas. El selector eligió el punto de rocío entre las alternativas ofrecidas. Se usaron solo datos de 2009–2016 para ajustar los límites de esta señal. La regla conjunta pide la etiqueta ante una discrepancia o una duda en cualquiera de las dos vías.
#tab((1.35fr,1.1fr,.87fr,.92fr,.9fr),th([Estación],[Método],[Consultas],[Omisiones],[Falsos +]),
[Beutenberg],[Producto],[108],[1],[0],
[473.342 filas],[Rocío],[66],[0],[0],
[2.234 casos],[Ambos],[109],[0],[0],
[Saaleaue],[Producto],[135],[0],[0],
[471.485 filas],[Rocío],[97],[0],[0],
[3.731 casos],[Ambos],[135],[0],[0])
#cap[Umbral de 22 mbar. En Saaleaue se congelaron ambas reglas antes de evaluar sus resultados. A 24 y 25 mbar hubo 961 y 382 casos allí. La doble comprobación necesitó 57 y 38 consultas respectivamente, sin errores.]
#boxnote([*Qué respalda este resultado.* Si al menos una vía que se pronuncia es correcta en cada fila con acuerdo, la decisión es exacta. La coincidencia no demuestra por sí sola la condición. Las señales pueden proceder del mismo instrumento o del mismo cálculo. El punto de rocío solo fue más económico en ambos archivos.],color:amber)
#pagebreak()
#sub[03    /    DESCUBRIMIENTO]
= Qué eligió el algoritmo
Se indican de antemano el evento buscado, las columnas disponibles y la resolución de cada una. Se generan variables individuales, sumas, diferencias y productos por pares en ambos sentidos de orden. Los nombres de las columnas permiten interpretar el resultado. La búsqueda utiliza sus valores. Ningún ajuste estadístico convierte por sí solo una fórmula en ley física.
== Procedimiento con margen fijo
En una primera variante se leen las etiquetas de los registros extremos de cada propuesta. Se rechazan fórmulas que no admiten un umbral compatible y se interroga la zona dudosa de las supervivientes. Si dos fórmulas completas discrepan, se pregunta por una fila en la que difieren. Si no queda ninguna, se inspecciona el resto. El margen básico de un producto es $max abs(x) Delta_y+max abs(y) Delta_x+Delta_x Delta_y$, con resoluciones elegidas por el investigador. Para una suma o resta se añaden ambas resoluciones.
#tab((1.38fr,.95fr,1.05fr,.96fr,.8fr),th([Objetivo],[Casos],[Consultas],[Mínimo],[Errores]),
[Chicago ≥ 1 h],[88.397],[345],[292],[0],
[Chicago ≥ 2 h],[24.114],[118],[55],[0],
[Chicago ≥ 4 h],[4.296],[65],[6],[0],
[Jena ≥ 22 mbar],[897],[146],[51],[0],
[Jena ≥ 24 mbar],[203],[89],[11],[0],
[Jena ≥ 25 mbar],[117],[70],[9],[0])
#cap[El mínimo se obtiene después de conocer la respuesta completa y solo dentro de la familia declarada. Las consultas cuentan toda la búsqueda adaptativa con margen fijo. Los cálculos de la página 4 usan otro protocolo.]
== Comprobación en otro trimestre
En Chicago se ofrecieron ambos instantes, el identificador de bicicleta y dos identificadores de estación. Entre 70 propuestas sobrevivió la resta del inicio al final. Al llevar los márgenes de T3 a T2 sin reajuste se consultaron 30 duraciones para clasificar 1.108.163 viajes con umbral de dos horas. Coincidieron los 12.582 positivos y todos los negativos.
Con umbrales de una y cuatro horas se necesitaron 184 y dos consultas, respectivamente. Veinte duraciones de T2 diferían en más de un segundo de la resta. Ninguna produjo un error final. Es una prueba entre periodos en orden retrospectivo.
#pagebreak()
#sub[04    /    ELECCIÓN DEL MARGEN]
= Qué ocurre al aprender la tolerancia
Un margen pequeño puede rechazar la fórmula adecuada y dejar viva otra que falla sin avisar. En las 2.049.280 lecturas de un hogar, la primera variante a 7 kW consultó solo 101 etiquetas y dejó escapar 106 casos. A 6 kW omitió 1.402. A 8 kW agotó las hipótesis y tuvo que abrir toda la columna.
== Segunda variante · Muestra inicial individual
En cada ejecución se eligen al azar 1.024 valores numéricos del objetivo. Para cada puntuación $z$, el programa busca la mayor inversión $G=max(0,max_(y_i<y_j)(z_i-z_j))$ en la muestra. Las puntuaciones se expresan como enteros. El radio es el mayor entre el margen básico y $G+1$. Se escoge la expresión con menor radio dividido por su rango observado. Si ese cociente supera 0,10 o se descubre una contradicción, se completa el censo.
La constante de 0,10, el tamaño inicial y la familia de expresiones son decisiones de diseño. Se probaron diez semillas de 413 a 422. Se excluyeron en una comprobación adicional las sumas y restas eléctricas, pues el ajuste libre mezclaba unidades que no se pueden interpretar como una magnitud física.
#tab((1.4fr,1fr,1fr,1.05fr,.8fr),th([Objetivo],[Casos],[Semilla 413],[Censos / 10],[Errores]),
[Potencia ≥ 8 kW],[367],[2.066],[1],[0],
[Potencia ≥ 7 kW],[1.623],[4.042],[1],[0],
[Potencia ≥ 6 kW],[5.489],[9.608],[1],[0],
[Vuelos ≥ 180 min],[3.897],[327.346],[10],[0])
#cap[Las consultas de la semilla 413 incluyen los 1.024 valores iniciales. La columna de errores incluye todas las semillas. La versión eléctrica restringida eligió intensidad en siete semillas y voltaje por intensidad en tres. Los vuelos usaron la búsqueda general.]
#boxnote([*Coste de la cautela.* En los vuelos, ninguno de los tres umbrales dio lugar a ahorro en la segunda variante. En electricidad, una semilla de las diez activó el censo para todos los umbrales. Las repeticiones comparten registros y no equivalen a diez hogares distintos.],color:amber)

#pagebreak()
#sub[05    /    DEMOSTRACIÓN]
= Qué observaciones son obligatorias
Sea $z_i$ la puntuación conocida de la fila $i$. Suponemos que existe un umbral común $theta$ y una perturbación propia de cada fila $e_i$ con $abs(e_i)<=r$, donde $r>0$ es conocido. Se observa una etiqueta si se pregunta por ella. El modelo permitido es
$ y_i=bold(1){z_i+e_i>=theta}. $
Se permiten todas las perturbaciones dentro del intervalo. Para las etiquetas ya consultadas, $q$ es la mayor puntuación negativa y $p$ la menor positiva. Si falta una de las clases, se usa respectivamente $-infinity$ o $+infinity$.
== Lema · Regla exacta de parada
Los umbrales compatibles satisfacen $q-r<theta<=p+r$. En efecto, cada negativo exige $theta>z_i-r$ y cada positivo exige $theta<=z_i+r$. Estas condiciones bastan porque los errores se eligen por separado. Una fila sin consultar es forzosamente negativa si $z_i<=q-2r$, y forzosamente positiva si $z_i>=p+2r$. Entre esos límites admite ambas etiquetas, posiblemente con umbrales distintos.
== Teorema 1 · Mínimo exacto a posteriori
Supongamos que la lista completa es compatible. Ahora $q$ y $p$ se calculan sobre toda la lista. El único conjunto mínimo de etiquetas que justifica todas las demás es
$ M={i:q-2r<z_i<p+2r}. $
*Necesidad.* Si una fila negativa está dentro de la banda, su puntuación más $r$ supera $q-r$. Puede hacerse positiva eligiendo un umbral suficientemente próximo a $q-r$ por arriba y respetando el resto. Si es positiva, su puntuación menos $r$ es inferior a $p+r$. El umbral $p+r$ permite hacerla negativa conservando las demás. Por tanto cada posición de $M$ es imprescindible.
*Suficiencia.* Los índices que alcanzan $q$ y $p$ pertenecen a la banda cuando existen. Al revelar $M$ ya se conocen los extremos necesarios para aplicar el lema al resto. Los mismos argumentos funcionan cuando solo hay una clase. $square$
#boxnote[*Importante.* El mínimo cuenta etiquetas acompañadas de sus posiciones. Las puntuaciones, la familia y los márgenes ya son conocidos. El verificador no interpreta la selección de los índices como un código.]
#pagebreak()
#sub[06    /    CONTRIBUCIÓN CANDIDATA]
= Una búsqueda desde ambos lados
Se conoce una puntuación válida y su radio. Las etiquetas pueden alternarse cerca del umbral. Sea $m$ el tamaño del conjunto obligatorio de la página anterior. Se puede identificar toda la lista con a lo sumo
$ min(n,2m+ceil(log_2(n+1))) $
consultas individuales. Esta cota excluye la selección de la puntuación entre varias fórmulas.
== Algoritmo
+ Ordenar por puntuación, con desempate fijo. Añadir a la izquierda un negativo virtual y a la derecha un positivo virtual. Consultar el punto medio y reemplazar el extremo de su clase hasta que ambos extremos sean vecinos. Se busca una transición local, no se presupone que todas las etiquetas estén ordenadas.
+ Desde esa pareja, recorrer por rondas una posición a la izquierda y una a la derecha. Mantener el máximo negativo y el mínimo positivo observados. Reutilizar las respuestas conocidas. Cerrar cada lado tan pronto como el lema clasifique todas sus posiciones restantes. Si se detecta una contradicción, el supuesto queda refutado.
== Prueba del límite
La primera etapa usa a lo sumo $ceil(log_2(n+1))$ preguntas porque en cada paso divide la distancia entre los extremos. Para la segunda, consideremos una posición izquierda visitada que no pertenece a $M$. Su puntuación no supera $q-2r$, pues está a la izquierda de un negativo. Para que el recorrido todavía la visite, el máximo negativo definitivo $q$ sigue sin descubrirse.
Ese máximo solo puede estar a la derecha del pivote positivo. La posición que toca visitar a la derecha está entre el positivo inicial y ese máximo. Pertenece a $M$, pues su puntuación es al menos $p$ y a lo sumo $q$. Ese lado sigue abierto porque la fila que alcanza $q$ todavía no se ha resuelto. El argumento simétrico vale para una visita derecha fuera de $M$.
Cada ronda con una visita innecesaria consume así una posición distinta de $M$ del lado opuesto, incluso si su etiqueta estaba en memoria. Si solo queda un lado abierto, no puede haber visitas innecesarias. A lo sumo se recorren $2m$ posiciones adicionales. $square$
#cap[Control exhaustivo en 75.768 combinaciones compatibles con puntuaciones ordenadas entre 0 y 4, hasta siete filas y radios 1 y 2. Se comprobaron tanto todas las etiquetas como la cota.]
#pagebreak()
#sub[07    /    VARIAS FÓRMULAS]
= Cuándo se pueden descartar rivales
Supongamos una lista finita de puntuaciones y radios. Al menos un modelo es válido. Para cada modelo compatible con toda la verdad, se calcula su banda obligatoria. Sea $U$ la unión de las bandas. Cada posición de $U$ es necesaria porque la familia incluye ese modelo.
Para cada fórmula incompatible $j$, una selección de etiquetas la excluye exactamente cuando contiene un negativo $a$ y un positivo $b$ que cumplen
$ z_(j,a)-z_(j,b)>=2r_j. $
Se deduce del intervalo vacío del lema. Si se conserva una fórmula incompatible, aún produce una clasificación completa que discrepa de la verdadera en alguna posición. Si se excluyen todas y se revela $U$, solo queda la clasificación verdadera. Esto caracteriza el certificado mínimo como $U$ más la menor cantidad de observaciones que aporten todos los pares necesarios.
Se verificó la equivalencia por enumeración de 593.604 subconjuntos, sobre 7.886 objetivos compatibles en 420 familias pequeñas. En 2.236 objetivos hizo falta alguna prueba adicional. En Chicago, a cuatro horas, eran obligatorias cinco etiquetas y hizo falta una sexta para excluir una diferencia de identificadores de estación.
== Cota adaptativa con una puntuación ya seleccionada
#tab((1.45fr,.8fr,.88fr,.9fr,1.1fr),th([Caso],[Mínimo],[Consultas],[Cota],[Banda inicial]),
[Chicago ≥ 2 h],[55],[68],[131],[63],
[Jena ≥ 25 mbar],[9],[24],[37],[9],
[Electricidad ≥ 8 kW],[617],[628],[1.255],[709],
[Electricidad ≥ 7 kW],[1.244],[1.253],[2.509],[1.955],
[Electricidad ≥ 6 kW],[4.260],[4.690],[8.541],[7.972])
#cap[La última columna cuenta filas en duda según los límites después de la bisección, incluidas las ya leídas. No es un coste adicional. En electricidad se usa voltaje por intensidad y un radio de 254,635 W, diez veces el básico, elegido como análisis de sensibilidad. Los mínimos de esta tabla son para una sola fórmula.]
#boxnote([*Límite universal.* Si las hipótesis permiten invertir una etiqueta oculta cualquiera, dos sistemas darán las mismas respuestas a todas las preguntas del algoritmo y exigirán decisiones opuestas. El código reproduce ese contraejemplo alterando una fila descartada.],color:amber)
#pagebreak()
#sub[08    /    PUBLICACIÓN Y FUENTES]
= Qué podría publicarse
*Posible título.* Adaptive threshold queries with bounded per-item uncertainty and unknown score choice.
#boxnote[*La parte que merece revisión* es la cota de consultas de la página 6 respecto al mínimo de esa misma lista, junto con la caracterización de los pares que eliminan fórmulas rivales. No se ha demostrado prioridad ni optimalidad del factor dos.]
== Antecedentes próximos
- #link("https://pmc.ncbi.nlm.nih.gov/articles/PMC7159912/")[Udrescu y Tegmark, AI Feynman]. La búsqueda de ecuaciones a partir de datos tiene antecedentes en regresión simbólica.
- #link("https://jmlr.org/papers/v11/el-yaniv10a.html")[El-Yaniv y Wiener, 2010]. La clasificación selectiva ya estudia cuándo se puede abstener un clasificador y evitar errores bajo supuestos de realizabilidad.
- #link("https://www.sciencedirect.com/science/article/pii/S0022000085710033")[On the Complexity of Teaching] y #link("https://proceedings.mlr.press/v76/lozin17a/lozin17a.pdf")[Lozin y colaboradores]. Los ejemplos mínimos que identifican un concepto y la función de los puntos extremos tienen una literatura propia.
- #link("https://www.sciencedirect.com/science/article/pii/S0304397521001675")[Query-competitive sorting with uncertainty]. Ya se han estudiado cotas competitivas para consultas de valores inciertos en tareas de ordenación.
La búsqueda dirigida del 21 de diciembre de 2026 no sustituye la revisión de especialistas en semiórdenes, clasificación monótona y aprendizaje activo. Los cálculos de humedad y duración son relaciones conocidas. No se ha enviado el manuscrito a una revista.
== Datos y reproducción
#link("https://divvybikes.com/system-data")[Divvy, Chicago], archivos T2 y T3 de 2019. #link("https://www.tensorflow.org/tutorials/structured_data/time_series")[Jena Climate, 2009–2016]. #link("https://weather.bgc-jena.mpg.de/weather_data.html")[Max Planck Institute for Biogeochemistry, Beutenberg y Saaleaue, 2017–2025], CC BY 4.0. #link("https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption")[UCI, consumo de un hogar]. #link("https://nycflights13.tidyverse.org/reference/flights.html")[Bureau of Transportation Statistics, nycflights13].
#cap[El ZIP documenta transformaciones, márgenes y condiciones. Con NumPy, ejecutar #raw("python3 verificar.py") tras descomprimir para repetir los seis resultados de doble señal. Los archivos meteorológicos reducidos conservan los campos en centésimas. Se excluyeron 222 filas de Saaleaue con datos auxiliares no válidos. En electricidad faltaban 25.979 minutos y en vuelos 9.430 registros carecían de algún retraso.]

