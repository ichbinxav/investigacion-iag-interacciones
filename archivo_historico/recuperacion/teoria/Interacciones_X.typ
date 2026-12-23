#set document(title:"Aprender cuándo dejar de consultar",keywords:("interacciones","certificados","mediciones"))
#let ink=rgb("#123238")
#let teal=rgb("#006a63")
#let gray=rgb("#435c66")
#let sand=rgb("#e9f3f0")
#let amber=rgb("#fbefd6")
#let sans="DejaVu Sans"
#set page(paper:"a4",margin:(x:21mm,top:21mm,bottom:21mm),
 header:context [#set text(font:sans,size:8pt,fill:gray)
  INTERACCIONES X #h(1fr) NOTA DE INVESTIGACIÓN #h(8pt) / #h(8pt) 21 DIC 2026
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
#sub[01    /    HALLAZGO]
#text(size:28pt,weight:"bold")[Aprender cuándo dejar de consultar]
#v(6pt)
#text(size:14pt,fill:gray)[Qué reglas merece la pena buscar, cómo verificar las excepciones y cuánto cuesta equivocarse al priorizar.]
#boxnote[*Un caso que cambió la decisión.* El 1 de noviembre de 2013, el vuelo VX 399 de JFK a Los Ángeles salió dos minutos antes del horario previsto y llegó 194 minutos tarde. Un límite aprendido de los datos anteriores situaba su retraso máximo en unos 179 minutos. Habríamos omitido ese vuelo al buscar llegadas con al menos tres horas de retraso.]
== Qué ha resuelto el ensayo
Un algoritmo selecciona relaciones entre columnas, la manera de ordenar los registros y hasta dónde subdividir los grupos. Para detenerse con garantía necesita algo verificable sobre el lote actual. Sirven, por ejemplo, una identidad contable o el número exacto de casos buscados dentro de un grupo.
#tab((1.24fr,2.1fr),th([Tipo de evidencia],[Lo que permite concluir]),
[Regla aprendida],[Prioriza qué consultar. Puede fallar mañana.],
[Relación por definición],[Permite descartar casos si los datos respetan la definición.],
[Recuento exacto],[Determina cuándo las etiquetas restantes son forzosamente iguales.],
[Información insuficiente],[Una excepción oculta sigue siendo posible.])
En cuatro archivos se utilizaron 2.975.017 filas válidas. De ellas, 1.783.318 quedaron en la parte de prueba. Cada fila cuenta una vez aunque se ensayen varios umbrales. El estudio es retrospectivo. Los archivos ya se habían recogido y algunos se habían explorado en trabajos anteriores.
#boxnote([*Límite decisivo.* Solo el ensayo de bicicletas usa directamente los totales horarios y diarios publicados para cerrar el problema. Los recuentos de excepciones por grupo en electricidad, bosque y aviación se calcularon sobre las etiquetas completas para simular una fuente exacta. Esta parte mide consultas bajo una condición, sin demostrar ahorro de captación.],color:amber)
#pagebreak()
#sub[02    /    DESCUBRIMIENTO AUTOMÁTICO]
= Qué aprendió a buscar
Para definir la tarea se indican la variable objetivo, el umbral y qué otras columnas están disponibles. El programa explora familias de restricciones programadas de antemano. Se reservan los valores del objetivo en la parte de prueba para responder consultas y evaluar el resultado. En todos los casos se asume acceso a las variables auxiliares de todas las filas.
== Primera búsqueda · Las identidades de un registro
En Bike Sharing se ocultó el número horario de alquileres de usuarios registrados y la categoría complementaria. Con 8.645 horas de 2011 el programa comparó 14 columnas horarias como cotas superiores y 15 columnas diarias como posibles sumas. Solo sobrevivieron el total horario de alquileres y el total diario de registrados, respectivamente.
Las definiciones de las categorías respaldan ambas relaciones. Ninguna hora de 2011 superó 567 alquileres registrados. En las 8.734 horas disponibles de 2012 se llegó a 886. Los dos vínculos contables se cumplieron también en prueba.
#tab((1.22fr,1fr,1fr,1fr,1fr),th([Umbral],[Casos 2011],[Casos 2012],[Solo cota],[Cota y suma]),
[400],[289],[995],[1.752],[1.744],
[500],[55],[625],[1.116],[1.116],
[600],[0],[383],[648],[648],
[700],[0],[174],[322],[322])
#cap[Las dos últimas columnas miden los desgloses horarios consultados en 2012. Cero falsos positivos y cero omisiones en las ocho combinaciones. Se verificaron también cuatro recorridos con la suma sola.]
== Cuándo se detiene
Si $x_i$ es el número de alquileres registrados y $u_i$ el total de alquileres en esa hora, $0<=x_i<=u_i$. Llamemos $S$ al total diario de registrados pendiente de asignar y $B$ a la suma de las cotas horarias pendientes. Entonces
$ max(0,S-B+u_i)<= x_i <= min(u_i,S). $
Los extremos son alcanzables distribuyendo el resto entre las demás horas hasta sus capacidades. Si todo el intervalo está a un lado del umbral, se conoce la etiqueta. Se consultó primero la hora de mayor capacidad aún sin resolver.
#boxnote[*Implicación.* Para 700 bastaba el total horario. Se evitaron 8.412 consultas del desglose, un 96,31 %. Construir o conocer los totales sigue teniendo un coste.]
#pagebreak()
#sub[03    /    GENERALIZACIÓN]
= Una regla histórica puede fallar
En los otros tres archivos se reservó el primer 20 % para entrenar, el siguiente 20 % para seleccionar y el resto para probar, con redondeo hacia abajo en las dos primeras partes. Se mantuvo la cronología en electricidad y vuelos. En Covertype se usó una permutación con semilla 413. Este último ensayo no evalúa una región geográfica nueva.
== Segunda búsqueda · Una desigualdad aprendida
Se ensayaron cotas $y<=a z+b$ donde $z$ es una columna auxiliar o el producto de dos. En bosque, las parejas se restringieron a las primeras diez columnas. La pendiente se estima por mínimos cuadrados en entrenamiento. El desplazamiento cubre exactamente el mayor residuo observado en entrenamiento y selección. Se elige la cota con menor media en selección. Esta elección empírica no confiere validez universal.
#tab((1.25fr,1.25fr,.91fr,.81fr,.83fr),th([Tarea],[Indicador],[Consultas],[Fallos cota],[Omitidos]),
[8 kW],[Voltaje × corriente],[180],[9],[0],
[7 kW],[Voltaje × corriente],[690],[9],[0],
[6 kW],[Voltaje × corriente],[2.594],[9],[0],
[Bosque, clase 4],[Zona 4],[22.104],[0],[0],
[Vuelo ≥ 180 min],[Demora al salir],[98.513],[1],[1],
[Vuelo ≥ 120 min],[Demora al salir],[196.408],[1],[0],
[Vuelo ≥ 240 min],[Demora al salir],[16.537],[1],[0])
#cap[Los fallos de la cota se repiten al cambiar el umbral sobre el mismo archivo. Una cota puede fallar sin desplazar la observación al otro lado de un umbral concreto.]
En electricidad el ajuste produjo $P<=1.00388148 V I+40.5604$ en vatios. Hubo nueve violaciones de hasta 2,674 W. Es un ajuste entre lecturas por minuto. En el vuelo VX 399, el máximo previsto por la fórmula $1.00135422 x + 181.00270844$ quedó 15 minutos por debajo del retraso real. El caso procede de la fila 55.986 del archivo de vuelos.
#boxnote([*Decisión segura.* Una cota inferida solo por ajuste puede ordenar la búsqueda. Si no existen restricciones certificadas adicionales, la opción de garantía total sigue siendo consultar cada etiqueta pendiente.],color:amber)
#pagebreak()
#sub[04    /    RECUENTOS Y PARADA]
= De una pista a una prueba
Sea una lista ordenada de $n$ casos binarios. Una consulta colectiva devuelve la cantidad exacta $k$ de positivos de un intervalo. Una consulta individual revela su etiqueta. Se cobra una unidad por consulta individual y $c=64$ por recuento en el ensayo principal. El precio es un supuesto para comparar políticas. No es una medición de latencia.
== Tercera búsqueda · Orden y particiones
El selector compara el orden de entrada, la mejor columna individual orientada por su discriminación en entrenamiento, un árbol con hasta 32 hojas y un conjunto de 40 árboles aleatorizados. Evalúa en la segunda parte cuánto costaría cada orden con una partición optimizada. Los cortes se transfieren por percentiles. Los empates conservan el orden anterior. El umbral del evento se fija externamente.
== Proposición 1 · Parada exacta
Si $k=0$ se descarta el grupo. Si $k=n$ se aceptan todos. En los demás casos, cualquier posición podría ser positiva o negativa por permutación si solo se conoce el recuento. Al consultar una etiqueta $v$ se sustituyen $n,k$ por $n-1,k-v$. Al dividir un grupo se pregunta por una mitad y se resta su respuesta del total para obtener la otra. Por inducción, cada parada clasifica correctamente todas las etiquetas cubiertas. Un ranking incluso invertido mantiene la exactitud.
Para grupos pequeños se consulta desde el extremo más prometedor si $2k<=n$ y desde el opuesto en otro caso. La dirección permanece fija. Las consultas terminan justo antes de la última racha de etiquetas iguales en el sentido del recorrido.
== Por qué falta una condición en el problema universal
Si solo se observan respuestas individuales, dos archivos pueden coincidir en todos los datos consultados y diferir en una posición pendiente. El algoritmo recibe la misma evidencia y debería dar dos respuestas distintas. Por ello, sin restricciones externas y sin aceptar errores, se necesita el censo en el peor caso. Un futuro sin restricciones admite asimismo una excepción después de cualquier instante de parada.
#boxnote([*Prueba negativa.* Al informar de 153 picos cuando había 154, el recorrido directo omitió uno. Con 155 se produjo un falso positivo. Se presupone integridad de las consultas. Para una fuente sin esa garantía hace falta verificarla o renunciar al cierre exacto.],color:amber)
#pagebreak()
#sub[05    /    OPTIMIZACIÓN]
= Aprender dónde pedir recuentos
La primera variante permite particiones contiguas de un orden fijo. Se considera una rejilla de cortes que incluye 0 y $n$. El precio $c$ se paga una vez por intervalo. Dentro de cada intervalo se aplica el recorrido de la página anterior. La partición de menor coste se aprende en la lista de selección etiquetada.
== Proposición 2 · Optimización en tiempo casi lineal
Con $g$ puntos de corte candidatos, se puede calcular el óptimo empírico de esta clase en tiempo $O(n+g log g)$ y memoria $O(n+g)$. La búsqueda comprueba los cuatro órdenes por separado.
*Demostración.* Sea $D_j$ el coste mínimo de cubrir las primeras $j$ posiciones. Definimos $W_j$ como el doble del total positivo de esas posiciones menos $j$. Para el intervalo de índices $[i,j)$, la condición de empezar por la izquierda equivale a $W_i >= W_j$. Sea $L_j$ el inicio de la racha final de ese prefijo y $R_i$ el límite derecho exclusivo de la racha que empieza en $i$ o que contiene a $i$.
El intervalo es puro si $i>=L_j$. Si es mixto, el coste individual vale $L_j-i$ desde la izquierda o $j-R_i$ desde la derecha. Por tanto $D_0=0$ y $D_j$ es $c$ más el menor de estos tres valores, omitiendo los conjuntos vacíos y restringiendo $i<j$ a cortes permitidos.
$ min_(i>=L_j) D_i $
$ L_j + min_(i<L_j, W_i>=W_j) (D_i-i) $
$ j + min_(i<L_j, W_i<W_j) (D_i-R_i) $
Al avanzar $j$, $L_j$ nunca disminuye. Mantenemos el mínimo de la racha actual y pasamos las posiciones anteriores una sola vez a dos árboles de Fenwick de mínimos, con rangos de $W$ comprimidos y ordenados en sentidos opuestos. Cada inserción y consulta cuesta $O(log g)$. La recurrencia considera todas las elecciones del último intervalo. $square$
#boxnote[*Control.* Se contrastó el resultado con una programación dinámica cuadrática que prueba todos los cortes admisibles en 4.092 configuraciones pequeñas. Coincidieron los costes y las etiquetas. La optimalidad se limita a la muestra de selección, la rejilla y la política descrita.]

#pagebreak()
#sub[06    /    ROBUSTEZ]
= Cuánto cuesta una excepción nueva
La partición plana de 8 kW consumió 189 lecturas individuales y dos recuentos. Al añadir un único positivo en la última posición pasó a 1.229.471 lecturas. El árbol alternativo divide por mitades los intervalos mixtos de tamaño superior a $B$. En intervalos menores usa el recorrido dirigido. La elección de $B$ tiene en cuenta lo que pasaría si aparecieran excepciones nuevas.
== Proposición 3 · Peor coste exacto con hasta H cambios
Fijamos el orden, la lista etiquetada, el precio y el árbol. Se permite convertir como máximo $H$ ceros en unos, sin reordenar. Los contadores se actualizan fielmente. En cada nodo $v$ llamamos $F_v(h)$ al coste máximo adicional, conocido su recuento, con exactamente $h$ conversiones admisibles en ese nodo. Si el resultado es puro, el coste es cero. En los nodos internos mixtos con hijos $a,b$,
$ F_v(h)=c+ max_(i+j=h) (F_a(i)+F_b(j)). $
Solo se usan repartos posibles. La respuesta global es el precio del primer contador más el mayor $F$ de la raíz para $0<=h<=H$ factible.
*Demostración.* Cada patrón de cambios se reparte entre dos hijos disjuntos. Los patrones que alcanzan sus máximos se pueden unir. Un nodo mixto pide un único recuento adicional. La igualdad se deduce por inducción desde las hojas.
== Resolución de las hojas
Con cero cambios se resta al tamaño $n$ la longitud de la racha final según la dirección elegida. Con $h>0$ y resultado mixto, se orienta la lista usando el nuevo recuento. Si había $t$ unos consecutivos al final en esa orientación antes de modificar la lista, el máximo coste individual es
$ n-max(1,t). $
Si $t>0$, esos unos no se pueden borrar y podemos conservar el último cero. Si $t=0$ y los dos últimos son ceros, podemos cambiar el último y conservar el penúltimo. Si terminaba en uno y cero, conservamos el cero y repartimos los cambios antes. La condición de mezcla garantiza capacidad en todos los casos. Un elemento final siempre se infiere. $square$
#cap[Para $M$ nodos y $H>=1$, con sumas prefijas el cálculo cuesta $O(n+M H^2)$ para el árbol fijo. El código vuelve a sumar cada nodo para simplificar. Se validó en 4.088 pares de árbol y lista de hasta nueve elementos, enumerando 118.092 modificaciones, incluida la identidad. No cubre cambios en las variables que alteren el orden.]
#pagebreak()
#sub[07    /    PRUEBA RETROSPECTIVA]
= Qué resultados se reprodujeron
Se compararon once tamaños de hoja en selección. Se eligió el de menor coste máximo con hasta una nueva excepción, desempatando por el coste base y luego por el menor tamaño. El orden venía de la primera variante. Las etiquetas de prueba quedaron fuera de estas elecciones algorítmicas. El diseño de la variante respondió a fallos ya vistos, por lo que queda pendiente una réplica confirmatoria con nuevos datos.
#tab((1.28fr,1.08fr,.9fr,.9fr,.78fr),th([Tarea],[Prueba],[Casos],[Lecturas],[Conteos]),
[8 kW],[1.229.568],[154],[87],[14],
[7 kW],[1.229.568],[626],[309],[16],
[6 kW],[1.229.568],[2.342],[1.393],[19],
[Bosque, clase 4],[348.608],[1.613],[4.667],[186],
[Vuelos ≥ 180 min],[196.408],[2.488],[11.211],[59],
[Vuelos ≥ 120 min],[196.408],[6.426],[22.012],[376],
[Vuelos ≥ 240 min],[196.408],[1.022],[2.341],[60])
#cap[En cada fila se verificaron todas las etiquetas frente al archivo. Cero discrepancias condicionales a los recuentos exactos simulados. Una lectura puede revelar también la última etiqueta pendiente por deducción.]
== Comparación de costes
Una columna muestra el árbol aplicado sin reordenación por riesgo. La siguiente emplea el orden aprendido con tamaño fijo 128. Después se muestran el tamaño elegido automáticamente y el peor coste exacto si aparece hasta un positivo adicional sin alterar el orden.
#tab((1.28fr,1.05fr,1fr,1fr,1fr),th([Tarea],[Sin ordenar],[Fijo 128],[Elegido],[Peor +1]),
[8 kW],[18.263],[1.111],[983],[1.901],
[7 kW],[48.102],[1.479],[1.333],[2.251],
[6 kW],[121.110],[3.493],[2.609],[3.613],
[Bosque],[245.023],[16.571],[16.571],[17.232],
[Vuelos ≥ 180],[133.366],[16.483],[14.987],[15.818],
[Vuelos ≥ 120],[181.920],[50.923],[46.076],[46.587],
[Vuelos ≥ 240],[91.443],[6.181],[6.181],[6.916])
#boxnote[*Lo que más ayudó fue el orden.* Frente a hojas fijas de 128, el selector redujo el coste en cinco tareas y empató en dos. Cuando los datos fueron favorables bastó un recuento y 183 lecturas en 8 kW, a coste 247. Esa estrategia era vulnerable al último caso.]
#pagebreak()
#sub[08    /    ALCANCE Y VALIDACIÓN]
= Qué haría falta para usarlo
== Sensibilidad a más cambios
Para no cambiar de algoritmo entre columnas, mantenemos el tamaño elegido con una excepción adicional. Se muestran los máximos exactos del coste en la lista de prueba, manteniendo fijas las características auxiliares y la posición de cada registro.
#tab((1.27fr,1fr,1fr,1fr,1fr),th([Tarea],[Base],[Hasta 1],[Hasta 4],[Hasta 16]),
[8 kW],[983],[1.901],[4.399],[13.239],
[7 kW],[1.333],[2.251],[4.749],[13.589],
[6 kW],[2.609],[3.613],[6.369],[16.241],
[Bosque],[16.571],[17.232],[19.087],[25.675],
[Vuelos ≥ 180],[14.987],[15.818],[18.183],[26.555],
[Vuelos ≥ 120],[46.076],[46.587],[48.120],[53.484],
[Vuelos ≥ 240],[6.181],[6.916],[8.865],[15.509])
El cálculo usa una lista de referencia ya etiquetada. Transfiere una garantía a otro lote solo si existe una correspondencia fija y se cumple el límite de modificaciones. Sirve para evaluar fragilidad en el histórico incluso si no se pueden prometer esas condiciones para mañana.
== Decisión de implantación
+ Definir qué cuenta como evento. Un minuto de potencia media alta y una avería son fenómenos distintos. Los huecos requieren seguimiento propio.
+ Verificar el origen de cada total, su fecha, la alineación con las filas y qué tipos de consulta admite. Un total diario no responde automáticamente por cualquier grupo ordenado por riesgo.
+ Cobrar el coste completo de crear, mantener y consultar esos datos, de obtener las variables auxiliares y de ordenar registros. Si el contador lee todas las etiquetas, no se ahorra su medición. Si hay un índice de posiciones positivas disponible, consultarlo directamente es una referencia necesaria.
+ Si faltan garantías, seguir midiendo o definir un riesgo estadístico aceptable por separado. Una pausa en un archivo cerrado nunca garantiza que el próximo lote sea igual.
#boxnote([*Límite experimental.* Estos resultados son una comparación de consultas. La unidad de 64 es hipotética. No se midieron tiempo de producción, energía, coste de sensores ni rendimiento en vivo. Los ensayos con 8 y 512 unidades para particiones planas están en el archivo de reproducción.],color:amber)
#pagebreak()
#sub[09    /    ORIGINALIDAD]
= Qué merece revisión científica
#boxnote[*Hipótesis de contribución.* Calcular el coste exacto de una política de inspección ordenada frente a nuevas excepciones, combinando una fórmula para el extremo de cada hoja y una recurrencia sobre recuentos. El segundo candidato es el algoritmo rápido de segmentación de la página 5.]
== Qué existía antes
- #link("https://arxiv.org/abs/2003.01289")[Conformance Constraint Discovery] estudia cómo inferir relaciones entre variables y detectar desviaciones en datos nuevos.
- #link("https://arxiv.org/abs/2006.16393")[COAX] aprovecha correlaciones entre atributos para indexar y consultar datos.
- #link("https://arxiv.org/abs/1407.2283")[Wang, Zhao y Chuah] tratan planes anidados óptimos para pruebas cuantitativas de grupos. Ya existían resultados minimax anteriores a su trabajo.
- #link("https://doi.org/10.1186/s13643-020-01521-4")[Callaghan y Müller-Hansen] estudian cuándo detener una revisión con aprendizaje activo y una garantía estadística.
La búsqueda dirigida no ha confirmado la prioridad de las proposiciones 2 y 3. La composición de subproblemas por presupuesto es una técnica estándar. El posible aporte se limita al objetivo concreto, la expresión de las hojas y la optimización asociada. Antes de someter un artículo convendría comparar con protocolos cuantitativos óptimos bajo iguales precios y validar el coste total sobre un sistema con contadores reales. Este informe no ha sido enviado a ninguna revista.
== Datos y reproducción
- #link("https://archive.ics.uci.edu/dataset/235/individual+household+electric+power+consumption")[UCI, consumo de un hogar]. 2.049.280 minutos completos. Se excluyeron 25.979 filas ausentes. Un hogar no representa toda la red.
- #link("https://archive.ics.uci.edu/dataset/31/covertype")[UCI, Covertype]. 581.012 parcelas. Se buscó la clase 4, álamos y sauces.
- #link("https://nycflights13.tidyverse.org/reference/flights.html")[Bureau of Transportation Statistics, nycflights13]. 327.346 de 336.776 vuelos con retrasos de salida y llegada disponibles. No se evaluaron los otros 9.430.
- #link("https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset")[UCI, Bike Sharing]. 17.379 horas, con totales diarios auxiliares.
#cap[El ZIP incluye el código, comprobaciones, listas binarias para reproducir los recorridos y huellas de las fuentes. Ejecutar #raw("python3 comprobar.py") con NumPy en la carpeta descomprimida para repetir la verificación sin descargar los archivos originales.]

