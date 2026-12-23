#set document(title:"Cuándo dejar de medir sin perder excepciones",keywords:("interacciones","certificados","mediciones"))
#let ink=rgb("#123238")
#let teal=rgb("#006a63")
#let gray=rgb("#435c66")
#let sand=rgb("#e9f3f0")
#let amber=rgb("#fbefd6")
#let sans="DejaVu Sans"
#set page(paper:"a4",margin:(x:21mm,top:21mm,bottom:21mm),
 header:context [#set text(font:sans,size:8pt,fill:gray)
  INTERACCIONES IX #h(1fr) NOTA DE INVESTIGACIÓN #h(8pt) / #h(8pt) 21 DIC 2026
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
#sub[01   /   DECISIÓN]
#text(size:29pt,weight:"bold")[Cuándo dejar de medir sin perder excepciones]
#v(8pt)
#text(size:14pt,fill:gray)[Qué puede certificar una muestra, qué añaden dos resúmenes numéricos y qué sigue siendo desconocido.]
#v(6pt)
#boxnote[*Caso principal.* En una serie de 2.049.280 minutos válidos identificamos los 367 minutos de al menos 8 kW. Usando resúmenes exactos de bloques de quince minutos, el verificador necesitó 4.971 valores individuales, sus posiciones y el mapa de ausencias. El conjunto de posiciones coincidió exactamente con el del archivo completo.]
La persona que prepara esa prueba ve primero todos los valores. Otra persona puede comprobar la clasificación sin volver a leerlos. Si los resúmenes ya existen y los valores se consultan en orden temporal, bastaron 9.666 lecturas individuales en el mismo ejemplo. La primera cifra es un mínimo retrospectivo. La segunda mide lo que ocurrió al consultar sin mirar adelante.
== Las seis preguntas investigadas
#tab((1.1fr,2.4fr),th([Vía],[Resultado y alcance]),
[Incertidumbre],[Máximo exacto de excepciones aún posibles por bloque.],
[Muestreo adaptativo],[Búsqueda dirigida y auditoría aleatoria en 581.012 parcelas.],
[Excepciones raras],[Comprobación de cada posición en doce escenarios eléctricos.],
[Cambio temporal],[Un periodo sin picos fue seguido por otro con 31.],
[Causalidad],[Efecto medio acotado en un experimento de 64.000 clientes.],
[Parada óptima],[Primer momento seguro y mínimo de valores revelados a posteriori.])
== Cómo interpretar una orden de parada
Se puede parar con certeza si todos los sistemas compatibles con la evidencia dan la misma clasificación para todas las posiciones. Con información insuficiente queda la posibilidad de acotar el riesgo de una declaración errónea mediante un muestreo controlado. Una afirmación sobre un archivo cerrado no garantiza lo que ocurrirá mañana.
#boxnote([*Límite práctico.* Los 25.979 minutos sin dato en origen siguen siendo desconocidos. Las conclusiones eléctricas se restringen a lecturas disponibles. Tampoco detectan sucesos más breves que la resolución de un minuto.],color:amber)
#pagebreak()
#sub[02   /   INCERTIDUMBRE ESTRUCTURAL]
= Qué sigue siendo posible
Consideramos un bloque con $m$ valores reales no negativos aún ocultos, suma exacta $S$ y suma exacta de cuadrados $Q$. El umbral $T>0$ define un caso positivo cuando $x>=T$. Suponemos compatibles los resúmenes y conocidas las posiciones válidas. Cuando se lee $v$, se actualiza $(m,S,Q)$ a $(m-1,S-v,Q-v^2)$.
== Teorema 1 · Intervalo extremo y parada
Para $m>=1$ definimos $D=(m-1)(m Q-S^2)$. Los valores extremos posibles en cualquier posición pendiente son
$ L=max(0,(S-sqrt(D))/m), quad U=(S+sqrt(D))/m . $
Se puede parar cuando $m=0$, $U<T$ o $L>=T$. Si $L<T<=U$ existe al menos una clasificación ambigua. Con una secuencia prefijada de lecturas, la primera vez que se satisface la regla es el primer instante seguro.
*Demostración.* Para $m=1$ el valor es $S$. En otro caso, al fijar $x$ en una posición, Cauchy–Schwarz exige $(S-x)^2 <= (m-1)(Q-x^2)$. Las raíces dan la expresión anterior. En cada raíz no negativa se alcanza la igualdad tomando las otras entradas iguales. La superior no supera $S$ porque $Q<=S^2$. Si la inferior es negativa, $S^2/(m-1)<=Q<=S^2$ permite poner un cero y distribuir el resto desde el reparto uniforme hasta la concentración completa, por continuidad. La permutación permite llevar ambos extremos a cualquier índice. $square$
La desigualdad clásica de Samuelson ya da estos límites antes de imponer no negatividad. Usamos enteros y comparaciones de cuadrados para no redondear umbrales.
== Cuántas excepciones pueden quedar
Para que al menos $k$ entradas alcancen $T$, con $1<=k<=m$, se necesita $S>=k T$. El máximo de $Q$ compatible con esa restricción es
$ Q_"max"=(S-(k-1)T)^2+(k-1)T^2 . $
El mínimo es $S^2/m$ cuando $S>=m T$ y, en caso contrario, $k T^2+(S-k T)^2/(m-k)$. El primero concentra el exceso en una entrada ya positiva. El segundo iguala cuanto es posible. Fijadas las $k$ posiciones, la región admisible es convexa y compacta. Por continuidad se alcanzan todos los valores intermedios. El mayor $k$ factible, o cero si no existe, es el máximo exacto de positivos pendientes. Las capacidades de bloques independientes se suman.
#boxnote[*Un cálculo a mano.* Tres lecturas suman 9 y sus cuadrados suman 41. Con umbral 4, el máximo compatible supera 6. Si se revela un 6, las otras dos suman 3 y sus cuadrados suman 5. El máximo posible baja a 2. Ya podemos parar.]
#pagebreak()
#sub[03   /   CONTRIBUCIÓN CANDIDATA]
= El certificado de tamaño mínimo
Un preparador conoce el bloque completo. El verificador conoce $m,S,Q$ y recibe ciertos pares de posición y valor. Verifica las etiquetas únicamente con esos datos. No interpreta la selección de los índices como un código adicional. Cada par tiene coste uno. No se minimiza la longitud total en bits.
== Teorema 2 · Una ventana en los datos ordenados
Entre todos los conjuntos de entradas que se pueden mantener ocultas, uno de tamaño máximo es una ventana consecutiva al ordenar las distancias $d_i=abs(x_i-T)$ de un solo lado del umbral. Se busca la ventana más larga de ambos lados. Si su longitud es $r^*$, hacen falta exactamente $m-r^*$ revelaciones.
Para una ventana de $r$ elementos sean $A=sum d_i$ y $B=sum d_i^2$. El criterio es
$ A^2>(r-1)B quad "si todos están por debajo", $
$ A^2>=(r-1)B quad "si todos alcanzan el umbral". $
*Prueba.* Si quedan dos elementos de clases distintas, intercambiarlos hace imposible verificar sus posiciones. Por tanto se oculta un solo lado. Al sustituir $x_i=T plus.minus d_i$ en el teorema 1 se obtienen las condiciones, con desigualdad estricta para clasificar por debajo. Si $B=0$ todas las distancias son cero y la ventana es positiva. En otro caso
$ min_(z>=0) sum_i (1-z d_i)^2 = r - A^2/B . $
La condición equivale a que el mínimo sea menor que uno o a lo sumo uno, según el lado. Para un conjunto factible con $B>0$, el óptimo $z=A/B$ es positivo. Con ese mismo $z$, las $r$ menores pérdidas corresponden a las distancias más cercanas a $1/z$. Se pueden elegir consecutivas en la lista ordenada. Su pérdida no aumenta, de modo que también forman una ventana factible. En el caso de todos ceros se eligen ceros consecutivos. $square$
== Coste del cálculo
Toda subventana de una ventana admisible sigue siendo admisible, ya que cada pérdida es no negativa. Una vez ordenada cada lista, se desplaza el extremo derecho e incrementa el izquierdo solo mientras falle el criterio. Se actualizan $A$ y $B$ en tiempo constante. Cada índice entra y sale como máximo una vez. Tiempo total $O(m log m)$ con ordenación por comparación y memoria $O(m)$. No hace falta probar $2^m$ subconjuntos.
#pagebreak()
#sub[04   /   LÍMITES Y CASOS RAROS]
= Cuándo es imposible parar antes
== Consultas sin mirar adelante
Conocemos las sumas de un bloque ambiguo, pero el orden de sus valores es desconocido. En el peor caso, un procedimiento determinista que siempre acierta necesita $m-1$ lecturas. El último valor se obtiene restando a la suma.
*Prueba de necesidad.* Si la media está por debajo del umbral, una realización que alcanza $U>=T$ contiene necesariamente otro valor por debajo. Si la media alcanza el umbral, una realización con $L<T$ contiene otro valor por encima. Se reservan dos valores de distinta clase y se contestan las primeras $m-2$ consultas con el resto, incluso si los índices se eligen de manera adaptativa. Los dos órdenes finales producen informes idénticos y etiquetas distintas. Esta construcción no depende de la rapidez del algoritmo. $square$
Con bloques disjuntos sin restricciones comunes, se suman los costes por bloque. Para el ensayo de 8 kW a quince minutos, el peor caso determinado por los resúmenes es 26.974 consultas. El orden cronológico requirió 9.666 con los valores reales. Un preparador con acceso al archivo completo puede demostrar el resultado revelando 4.971.
== Sin resúmenes ni restricciones
Si en un archivo de $N$ posiciones todas las respuestas consultadas son negativas, una posición no visitada puede esconder una excepción. Para saber con certeza que no queda ninguna, se requieren las $N$ comprobaciones en el peor caso.
Si se exige *detectar mediante consulta* una única excepción sin importar dónde esté con probabilidad al menos $1-delta$, la probabilidad de consultar cada posición en el recorrido sin aciertos debe ser al menos $1-delta$. Sumar da un coste esperado mínimo de $(1-delta)N$ en ese recorrido. Un sorteo uniforme sin reemplazo de $ceil((1-delta)N)$ índices alcanza la garantía para una excepción.
#boxnote([*Detectar alguna y encontrar todas son objetivos distintos.* Con $K$ positivas y una muestra uniforme de tamaño $n$, la probabilidad de no hallar ninguna es $binom(N-K,n)/binom(N,n)$. La de hallarlas todas es $binom(n,K)/binom(N,K)$. En ambos casos los coeficientes imposibles valen cero.],color:amber)
Estas garantías presuponen una población cerrada y lecturas correctas. Un flujo ilimitado admite un caso excepcional inmediatamente después de cualquier parada finita si no se restringe su evolución.


#pagebreak()
#sub[05   /   PRUEBA ELÉCTRICA]
= Dos millones de minutos examinados
La serie UCI de una vivienda tiene 2.075.259 filas. Se convirtieron a vatios los valores de potencia activa media por minuto. Se conservaron las posiciones de las 25.979 ausencias. Los umbrales de 7, 8, 9 y 10 kW son ejemplos exploratorios, sin interpretación de seguridad. Dos minutos seguidos cuentan como dos observaciones, aunque correspondan al mismo episodio.
== Comparación con bloques de quince minutos
#tab((.85fr,.85fr,1.1fr,1.1fr,1fr),th([Umbral],[Positivos],[Orden temporal],[Mínimo posterior],[Con máximo]),
[7 kW],[1.623],[21.823],[10.952],[6.208],
[8 kW],[367],[9.666],[4.971],[1.784],
[9 kW],[75],[4.269],[2.152],[479],
[10 kW],[10],[1.721],[901],[90])
#cap[Las tres últimas columnas cuentan accesos o revelaciones individuales posteriores a la preparación. El orden temporal y el mínimo usan las dos sumas. La última columna usa el máximo del bloque y lee todas las posiciones válidas de los bloques que pueden tener picos.]
Con 8 kW y solo la suma, la regla que deja de consultar en cuanto el total restante cae por debajo del umbral necesitó 706.242 lecturas. Con las dos sumas, 1.927 bloques quedaron ambiguos al principio. El máximo compatible en todo el archivo era de 3.404 minutos positivos entre las lecturas válidas. El recuento final fue 367. El certificado mínimo revela 300 positivas e implica las otras 67 a partir de las restricciones.
== Sensibilidad al tamaño de bloque para 8 kW
#tab((1.05fr,1fr,1fr,1fr),th([Duración],[Orden temporal],[Mínimo posterior],[Con máximo]),
[5 minutos],[964],[634],[854],
[15 minutos],[9.666],[4.971],[1.784],
[60 minutos],[135.624],[46.285],[5.698])
Se verificaron todas las etiquetas en doce combinaciones de tamaño y umbral. El algoritmo del mínimo coincidió con enumeración exhaustiva de subconjuntos en 24.541 casos pequeños. El verificador separado recuperó exactamente los 367 índices, usando el certificado entregado sin leer las potencias originales.
#boxnote([*Coste real.* Formar los resúmenes obliga a procesar todas las mediciones. Con quince minutos hay 136.638 bloques no vacíos. Los 4.971 valores excluyen el coste de los resúmenes y los índices. Si solo se desean picos y se puede decidir qué guardar, el máximo por bloque es una referencia competitiva.],color:amber)
#pagebreak()
#sub[06   /   MUESTREO ADAPTATIVO]
= Encontrar y comprobar en un bosque
En las 581.012 parcelas de Covertype se eligió como excepción la clase 4, álamos y sauces. Hay 2.747 positivas. En el ensayo se ocultaron las etiquetas y se conservaron disponibles las otras 54 características de todas las parcelas.
== El último caso que la búsqueda dirigida no vio
#tab((1.5fr,1fr,1fr,1fr),th([Fase],[Consultadas],[Halladas],[Pendientes reales]),
[Muestra inicial],[5.810],[34],[2.713],
[Ronda dirigida 1],[11.620],[2.291],[456],
[Ronda dirigida 2],[17.430],[2.731],[16],
[Ronda dirigida 3],[23.240],[2.746],[1],
[Ronda dirigida 4],[29.050],[2.746],[1])
Un clasificador de 40 árboles aleatorizados se reajustó tras cada lote para priorizar las etiquetas restantes. En la última ronda no apareció ninguna positiva. Habría quedado una sin encontrar de habernos detenido allí. Con 29.050 etiquetas tomadas al azar se hallaron 145 positivas en la ejecución de comparación.
== Cómo certificar una parada con riesgo explícito
Se congela la fase dirigida y se sortea sin reemplazo el resto. Si quedan $M$ posiciones y $K$ positivas al empezar la auditoría, la cantidad $Z$ de positivas en las primeras $s$ inspecciones sigue una distribución hipergeométrica. Con $z$ observadas, el límite superior para $K$ es el mayor entero $k$ con $Pr_k(Z<=z)>alpha$. Se resta $z$ para acotar cuántas quedan. El límite se intersecta con los anteriores y con el número de posiciones sin leer.
Se fijaron 18 controles antes del censo por estrategia y se usó $alpha=0.01/36$ en cada uno. La desigualdad de la unión limita al 1 % el riesgo de que falle algún límite en las dos estrategias. Es válido elegir el momento de parada entre estos controles. No se asigna una probabilidad posterior al archivo.
#boxnote[La estrategia dirigida seguida de auditoría permitió certificar al menos el 99 % de los positivos tras 249.834 consultas, el 43,0 %. La comparación aleatoria necesitó 580.430 en los controles previstos. Se trata de una ejecución con semilla fija. Para obtener una cota estadística de cero pendientes la estrategia dirigida llegó a 580.956 consultas. La certeza incondicional sin estructura exige completar el censo.]
#cap[La última positiva ya se había encontrado al alcanzar las 84.246 consultas. Conocerlo retrospectivamente no permite parar de forma justificada en ese punto.]
#pagebreak()
#sub[07   /   CAMBIO TEMPORAL Y CAUSALIDAD]
= Lo que un archivo completo no revela
== Futuro · Una racha de ceros no cierra el problema
Se dividió el calendario eléctrico en doce tramos consecutivos de igual cantidad de filas salvo redondeo, sin reordenar el tiempo. En cada uno se contaron los minutos válidos con potencia de al menos 8 kW.
#tab((1fr,1fr,1fr,1fr),th([Tramo],[Válidos],[Positivos],[Por millón]),
[1],[172.930],[65],[375,9],
[2],[169.021],[0],[0,0],
[3],[172.932],[31],[179,3],
[4],[172.932],[90],[520,4])
El cuarto tramo superó todas las tasas anteriores. Con 10 kW, los tramos segundo y tercero registraron cero y el cuarto volvió a registrar un minuto. Es una comprobación descriptiva, sin asumir independencia entre minutos ni diagnosticar por qué cambió la serie. Para un flujo nuevo, conservar un monitor o un resumen de extremos evita depender de que el próximo tramo se parezca al anterior.
== Causas · Experimento aleatorizado de 64.000 clientes
En el experimento de Hillstrom se compararon dos campañas, de artículos para hombre y para mujer, con un control sin correo. Se usaron recuentos de visitas y compras durante dos semanas. Las compras fueron infrecuentes.
#tab((1.4fr,1fr,.9fr,1fr),th([Grupo],[Clientes],[Compras],[Conversión]),
[Sin correo],[21.306],[122],[0,573 %],
[Artículos para hombre],[21.307],[267],[1,253 %],
[Artículos para mujer],[21.387],[189],[0,884 %])
Con asignación aleatoria simple condicionada a los tamaños de grupo, respuestas potenciales fijas y sin interferencia, cada grupo es una muestra de los resultados potenciales que tendría toda la población con esa opción. Se invirtieron colas hipergeométricas con nivel 0,05/12 para las dos colas, los tres grupos y ambos resultados. Al restar los intervalos, el aumento medio de conversión de la primera campaña frente al control queda entre 0,402 y 0,959 puntos porcentuales, con cobertura simultánea de al menos 95 %.
#boxnote[La diferencia observada fue de 0,681 puntos. Incluso con todos los registros sigue sin saberse exactamente quién compró gracias al mensaje. Si $p_1$ y $p_0$ son las dos tasas potenciales, la proporción beneficiada está entre $max(0,p_1-p_0)$ y $min(p_1,1-p_0)$. Incorporar los intervalos anteriores da entre 0,402 % y 1,428 % para esa campaña.]
#pagebreak()
#sub[08   /   ORIGINALIDAD Y REPRODUCCIÓN]
= Qué merece una revisión científica
*Propuesta de título.* Minimum Disclosure for Exact Threshold Classification from Two Block Moments.
#boxnote[*Candidata a contribución.* Bajo resúmenes exactos y coste por valor revelado, reducir la prueba más corta de todas las etiquetas de umbral a la ventana admisible más larga en distancias ordenadas. El resultado diferencia un certificado posterior, el coste de una secuencia concreta y el peor caso inevitable antes de consultar.]
== Antecedentes localizados
- #link("https://doi.org/10.1080/00031305.1989.10475610")[Samuelson y sus extensiones] y #link("https://files.ele-math.com/articles/mia-09-57.pdf")[How deviant can you be? The complete solution]. Los extremos a partir de momentos y las cotas sobre estadísticos ordenados son conocidos.
- #link("https://www.sciencedirect.com/science/article/pii/016794739592697V")[Exact computation of the least trimmed squares estimate in simple linear regression]. La prueba del segundo teorema usa una reducción relacionada con mínimos cuadrados recortados.
- #link("https://doi.org/10.1186/s13643-020-01521-4")[Callaghan y Müller-Hansen] y #link("https://arxiv.org/abs/2006.04347")[Waudby-Smith y Ramdas]. Existen reglas estadísticas para finalizar revisiones y secuencias de confianza para muestreo sin reemplazo.
- #link("https://github.com/apache/parquet-format/blob/master/PageIndex.md")[Apache Parquet, Page Index]. Los índices de mínimos y máximos ya permiten saltar páginas. El método con momentos es de interés sobre todo cuando se dispone de esos resúmenes y faltan los extremos.
- #link("https://arxiv.org/abs/2104.13730")[Causes of Effects] aborda la diferencia entre efectos medios y respuestas individuales.
La búsqueda dirigida del 21 de diciembre de 2026 no certifica prioridad. La cercanía a técnicas anteriores exige revisar si el teorema 2 ya se sigue de una formulación conocida. El informe no ha sido enviado a ninguna revista. Faltan pruebas con resúmenes redondeados y medición de coste total en sistemas reales.
== Datos y verificación
#link("https://doi.org/10.24432/C58K54")[Hébrail y Bérard, UCI, consumo eléctrico] y #link("https://doi.org/10.24432/C50K5N")[Blackard, UCI, Covertype], con licencia #link("https://creativecommons.org/licenses/by/4.0/")[CC BY 4.0]. #link("https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html")[Hillstrom, MineThatData E-Mail Analytics Challenge]. Los detalles de descarga, transformaciones y comprobación figuran en el archivo de reproducción.
#cap[Para repetir la comprobación principal basta ejecutar #raw("python3 verificar.py") en la carpeta descomprimida, con NumPy instalado. El verificador presupone que los resúmenes y valores entregados son auténticos.]

