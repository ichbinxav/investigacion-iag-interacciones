#set document(title:"Qué información hace falta para decidir",keywords:("interacciones","certificados","mediciones"))
#let ink=rgb("#123238")
#let teal=rgb("#006a63")
#let gray=rgb("#435c66")
#let sand=rgb("#e9f3f0")
#let amber=rgb("#fbefd6")
#let sans="DejaVu Sans"
#set page(paper:"a4",margin:(x:21mm,top:21mm,bottom:21mm),
 header:context [#set text(font:sans,size:8pt,fill:gray)
  INTERACCIONES IV #h(1fr) NOTA DE INVESTIGACIÓN #h(8pt) / #h(8pt) 21 DIC 2026
  #v(3pt)#line(length:100%,stroke:0.6pt+teal)],
 footer:context [#set text(font:sans,size:8pt,fill:gray)
 #line(length:100%,stroke:0.4pt+rgb("#a4b9ba"))#v(3pt)
 ESTUDIO EXPLORATORIO #h(6pt) / #h(6pt) SIN REVISIÓN POR PARES #h(1fr) #counter(page).display("1")])
#set text(font:"Libertinus Serif",size:11.7pt,lang:"es",fill:ink)
#set par(justify:false,leading:0.58em,spacing:0.88em)
#show heading.where(level:1):it=>block(above:1pt,below:10pt)[#text(size:22pt,fill:ink,weight:"bold",it.body)]
#show heading.where(level:2):it=>block(above:8pt,below:5pt)[#text(font:sans,size:10.4pt,fill:teal,weight:"bold",it.body)]
#show link:it=>text(fill:teal,it)
#let boxnote(body,color:sand)=block(width:100%,fill:color,inset:10pt,radius:3pt,above:8pt,below:8pt,body)
#let cap(body)=text(size:9.6pt,fill:gray,body)
#let tag(body)=text(font:sans,size:8.6pt,fill:teal,weight:"bold",body)
#let th(..xs)=table.header(..xs.pos().map(x=>text(fill:white,weight:"bold",x)))
#let tab(cols,..xs)=block(above:7pt,below:8pt)[#set text(size:10.5pt)
#table(columns:cols,align:(left,right,right,right,right),stroke:none,inset:(x:5.5pt,y:5.5pt),fill:(x,y)=>if y==0 {ink} else if calc.odd(y){sand} else {white},..xs)]
#tag[RESULTADO Y APLICACIÓN]
#v(8pt)
#text(size:28pt,weight:"bold")[Qué información hace falta#linebreak()para decidir]
#v(7pt)
#text(size:14.5pt,fill:teal)[Cómo detectar el orden de las interacciones y cuándo se puede dejar de medir con una garantía matemática]
#v(6pt)
#boxnote[*Conclusión.* La cantidad de información necesaria depende de lo que queremos conservar. En una prueba con 101 árboles de decisión leímos un 28,3 % menos de píxeles distintos y mantuvimos las 360 respuestas del clasificador original. Una segunda prueba con redes neuronales ahorró parámetros con una pequeña pérdida media de precisión. Las garantías son distintas.]

== Dos preguntas diferentes

*¿Cuántas piezas intervienen juntas?* Definimos el orden de una interacción como el número de piezas distintas que requiere. En el bosque, cada recorrido por un árbol necesita ciertos píxeles. En ambas muestras, el orden mínimo que cubrió al menos el 95 % de los recorridos fue *11*. El algoritmo lo identificó sin conocer antes los recorridos individuales, consultando una función que devuelve el número de recorridos completos para cada selección.

*¿Cuántas piezas necesito leer ahora?* Distintos árboles piden distintos píxeles. Para decidir el dígito final, el programa consultó entre 27 y 51 píxeles de los 64. Detuvo la lectura cuando el peor reparto posible de los votos pendientes ya no podía cambiar el resultado.

#tab((2.3fr,1.3fr,1.3fr,1.2fr),
 th([Clasificador],[Píxeles leídos],[Acuerdo],[Aciertos]),
 [Bosque completo],[50,44],[100 %],[351/360],
 [Bosque con parada certificada],[36,16],[100 %],[351/360],
 [Ocho redes completas],[64],[100 %],[97,08 %],
 [Redes con selección de 41],[41],[99,55 %],[96,98 %])
#cap[El acuerdo compara cada método con su propio modelo completo. La exactitud compara con las etiquetas reales. Las ocho redes usan las mismas imágenes de prueba.]

#boxnote(color:amber)[*Límite universal.* Si solo se puede observar una función binaria arbitraria en puntos elegidos, una entrada sin examinar puede distinguir la función siempre nula de una con un único uno. Cualquier estimación común se equivoca en al menos 0,5 en uno de esos dos mundos. Las garantías que siguen aprovechan una estructura verificable.]

#pagebreak()
= 1. Qué error puede garantizarse

Sea $N$ un conjunto de $n$ piezas. Cada grupo $T subset.eq N$ tiene un peso $w_T >= 0$, con masa total $W>0$. La consulta devuelve $F(S)$, la suma de las masas de los grupos completamente incluidos en $S$. La puntuación y el error de truncar al orden $d$ se definen como
$ R(S)=1/W sum_(T subset.eq S) w_T, quad
  H_d=1/W sum_(abs(T)>d) w_T. $
Denotemos por $R_(<=d)$ la misma puntuación al omitir los grupos de tamaño mayor que $d$, manteniendo el denominador original.

#boxnote[*Proposición 1. Error uniforme exacto.*
$ max_(S subset.eq N) abs(R(S)-R_(<=d)(S))=H_d. $
*Demostración.* La diferencia es la masa de los grupos omitidos contenidos en $S$, dividida por $W$. Está entre cero y $H_d$. Al tomar $S=N$ alcanza el límite. Por tanto, el menor orden admisible con tolerancia $epsilon$ es el menor $d$ con $H_d <= epsilon$.]

== Cuándo se puede ignorar una parte de la entrada

Supongamos que solo se observa $S inter P$, con $P subset.eq N$. Para $A=S inter P$ y $Q=N without P$ el valor verdadero está entre $R(A)$ y $R(A union Q)$. Los dos extremos son alcanzables. La anchura es máxima en $A=P$, pues la suma de los pesos de grupos que tocan $Q$ y cuyas piezas de $P$ están disponibles solo puede crecer al ampliar $A$.

El mejor estimador para el error máximo absoluto, entre todas las funciones del dato $A$, es el punto medio de esos extremos. Su error máximo es $(1-R(P))/2$. Ningún otro puede mejorarlo porque las selecciones $P$ y $N$ se observan igual. Si además se exige una estimación que nunca sobrevalore la puntuación, $R(A)$ logra el error óptimo $1-R(P)$.

== Dos recortes simultáneos

Si se retienen solo los grupos de hasta $d$ piezas contenidos en $P$, el error máximo vuelve a alcanzarse en $N$ y vale
$ 1-1/W sum_(T subset.eq P,abs(T)<=d) w_T. $
Para los 49 primeros píxeles del orden aprendido en calibración y $d=11$, este error fue 4,396 puntos porcentuales en calibración y 4,774 en prueba. Se recalculó la distribución de rutas en cada muestra manteniendo fija la selección de píxeles.

#boxnote(color:amber)[*Alcance.* El resultado controla la puntuación de todas las selecciones en una distribución fija. Un margen pequeño entre clases permite que una variación pequeña cambie una predicción. Para la etiqueta de una imagen individual se necesita otra garantía.]

#pagebreak()
= 2. Cómo estimar el orden desconocido

Se conocen las puntuaciones exactas que se piden al sistema. La no negatividad es una hipótesis del modelo. El algoritmo desconoce los pesos, el tamaño máximo de los grupos y su número. Primero mide $F(N)$, $F(nothing)$ y cada $F(N without {i})$. Ordena las piezas por su incidencia $I_i=F(N)-F(N without {i})$, de mayor a menor, con desempate por índice.

== Separar los grupos sin enumerarlos

Sea $P$ el prefijo observado, $Q=N without P$, $q=abs(Q)$. Para cada subconjunto activo $A subset.eq P$ se guardan dos cantidades.
$ p_A=sum_(T inter P=A) w_T, quad a_A=w_A. $
La masa $h_A=p_A-a_A$ requiere al menos una pieza adicional. Si $p_A=0$ no queda nada que dividir. Esto depende de la no negatividad.

Al incorporar $i in Q$, ponemos $Q'=Q without {i}$. Para cada $A$ activo, por orden creciente de tamaño, calculamos la parte que omite $i$ y su complemento
$ p'_A= F(A union Q')-sum_(B subset.neq A) p'_B, quad
 p'_(A union {i})=p_A-p'_A. $
La identidad se obtiene al separar cada grupo contado en la primera consulta según su intersección exacta con el nuevo prefijo. Si $a_A=p_A$, la primera cantidad ya es conocida. Cada grupo activo nuevo $C=A union {i}$ tiene masa propia $a_C=F(C)-sum_(B subset.neq C) a_B$. Toda masa propia positiva figura en una celda activa. El caso inicial es $p_nothing=W$ y $a_nothing=F(nothing)$.

#boxnote[*Coste de consultas.* Si existen $m$ grupos con peso positivo, siempre hay a lo sumo $m$ celdas activas. Bastan $n+2+2n m$ consultas escalares, contando incluso las que la caché evita. El algoritmo puede detenerse antes. Si hay muchos grupos o medir es caro, la vía directa puede ser preferible. El código de referencia recorre submáscaras para las restas y puede necesitar tiempo exponencial en el mayor orden.]

== Primer intervalo y regla de parada

Agreguemos las masas $a_A$ y $h_A$ según $r=abs(A)$ y llamémoslas $a_r$ y $h_r$. Cada elemento pendiente tiene un tamaño entre $r+1$ y $r+q$. Por tanto,
$ sum_(r>d)a_r + sum_(r>=d)h_r <= W H_d <=
  sum_(r>d)a_r + sum_(r+q>d)h_r. $
Se certifica $d$ si el extremo superior para $d$ no supera la tolerancia por $W$ y el inferior para $d-1$ la supera. A continuación se aprovechan las incidencias ya medidas para estrechar ambos extremos.

#pagebreak()
= 3. Cómo aprovechar las mediciones previas

La cantidad $G=sum_(i in Q) I_i$ cuenta cuántas piezas faltan en total, ponderadas por masa. Un grupo pendiente de tamaño observado $r$ aporta entre una y $q$ piezas por unidad de masa. Si $q=0$, toda la masa se conoce. Para $q>0$ sean
$ B=sum_(r>d) a_r + sum_(r>=d) h_r, quad
  J={r : r+1<=d<r+q}. $
La masa $B$ supera el orden $d$ con seguridad. Solo los grupos en $J$ pueden cambiar de lado. Denotemos por $z_r$ la parte de $h_r$ que lo supera, entre cero y $h_r$.

== Proposición 2. Cotas con la incidencia restante

*Extremo superior.* Demos una pieza a cada unidad pendiente. Queda $G-sum_r h_r$ para hacer subir de orden a las celdas dudosas. Hacer que una unidad de $r$ supere $d$ cuesta $d-r$ piezas más. Maximizar $sum_(r in J)z_r$ con ese presupuesto se consigue llenando primero las celdas de mayor $r$.

*Extremo inferior.* Se asignan hasta $q$ piezas a los grupos ya forzados a superar $d$ y hasta $min(q,d-r)$ al resto para que permanezcan por debajo o en $d$. La capacidad resultante es
$ C=q sum_(r>=d) h_r + sum_(r<d) min(q,d-r)h_r. $
Si $G>C$, se debe absorber al menos $G-C$ de exceso. Cada unidad de $z_r$ añade capacidad $q-d+r$. Para minimizar la masa que sube se empieza también por el mayor $r$. Los extremos buscados son $B+sum_(r in J) z_r$ en cada problema.

*Justificación.* Para cualquier elección de las masas que cruzan, el conjunto de incidencias posibles es exactamente el intervalo entre el mínimo y el máximo descritos. Se obtiene cualquier punto intermedio repartiendo masa entre los extremos de tamaño. Para el máximo, si han sobrado piezas tras hacer cruzar a todos los candidatos, se distribuyen sin cambiar el conteo. Para el mínimo, si hay déficit, el último incremento agota exactamente el exceso con masas reales. En ambas optimizaciones un intercambio que favorezca el mayor $r$ nunca perjudica el objetivo.

#boxnote[*Precisión de la afirmación.* Los extremos son óptimos para el resumen formado por las masas agregadas, $q$ y $G$, con pesos reales. Otras consultas individuales pueden excluir distribuciones que este resumen permite. En los experimentos los conteos son enteros, por lo que se redondeó hacia arriba la cota inferior y hacia abajo la superior.]

La implementación contrastó los redondeos con 27.180 casos pequeños de asignación entera. Es una comprobación de apoyo. La validez de las cotas se obtiene del argumento anterior.

#pagebreak()
= 4. Prueba sin revelar las interacciones

Usamos los 1.797 dígitos de ocho por ocho píxeles de UCI [1]. La partición, fijada en el estudio anterior, contiene 1.221 imágenes de entrenamiento, 216 de calibración y 360 de prueba. Se ajustaron 101 árboles. Cada árbol emite un voto por su clase favorita. La decisión es la clase con más votos, con preferencia por el índice menor en caso de empate. Esta votación se implementó explícitamente.

Para la imagen $x$ y el árbol $b$, sea $T_(x,b)$ el conjunto de píxeles distintos que encuentra al recorrer su ruta completa. Con un conjunto $S$ de píxeles disponibles medimos
$ F(S)=sum_(x,b) bold(1)[T_(x,b) subset.eq S]. $
La consulta devuelve un único conteo. Las rutas se precalcularon para simular el acceso a ese dato y comprobar después la solución. El algoritmo de recuperación solo recibe los conteos de las máscaras que elige. En una aplicación con acceso directo a las rutas sería más barato contarlas sin reconstruirlas.

#tab((2.3fr,1.15fr,1.15fr),
 th([Resultado],[Calibración],[Prueba]),
 [Imágenes],[216],[360],
 [Rutas],[21.816],[36.360],
 [Conjuntos distintos de píxeles],[6.330],[7.527],
 [Consultas hasta certificar el orden al 95 %],[132.207],[144.260],
 [Variables incorporadas al certificarlo],[45],[42],
 [Consultas hasta reconstruir todas las masas],[135.210],[154.050],
 [Mayor orden observado],[14],[16],
 [Orden mínimo al 95 %],[11],[11],
 [Orden mínimo al 99 %],[12],[12])
#cap[El espacio de 64 píxeles admite $2^64$ selecciones. Cada columna muestra una auditoría separada del algoritmo. La tabla de prueba se analizó después de fijar la clasificación y sus criterios.]

== El momento en que se pudo concluir

En calibración, los límites para el error al cortar en diez píxeles fueron 1.110 a 1.335 rutas de 21.816. Para once fueron 308 a 496. La tolerancia del 5 % equivale a 1.090,8 rutas. Así, incluso el extremo favorable para diez falla y el desfavorable para once cumple. La reconstrucción completa encontró 1.132 y 316, respectivamente.

#boxnote[*Lo que ahorra esta prueba.* Con el resumen de incidencias se pudo parar 3.003 consultas antes de reconstruir todo en calibración. El ahorro adicional fue del 2,22 %. El principal ahorro frente a recorrer todas las máscaras viene de la representación dispersa, ya estudiada [2].]

== Alternativa si se puede observar una ruta individual

Con 512 extracciones uniformes con reemplazo, se ordenan sus tamaños y se toman las posiciones 476 y 497, empezando en uno. El intervalo para el orden mínimo al 95 % fue de 10 a 11 en ambas muestras. Para cada muestra, la cobertura de este procedimiento es al menos del 95 % sobre el sorteo de rutas. Si $D$ es el cuantil buscado, la probabilidad de sacar un tamaño menor que $D$ es inferior a 0,95 y la de sacar uno menor o igual es al menos 0,95. Las dos colas binomiales en esos rangos suman a lo sumo 0,05. Esta vía requiere otro tipo de acceso al sistema.

#pagebreak()
= 5. Garantizar una decisión individual

Para cada imagen se guardan las lecturas realizadas. Cuando un árbol necesita un píxel desconocido, se detiene temporalmente. El método adaptativo consulta el píxel que bloquea a más árboles. En caso de empate, elige el de índice menor. En cada árbol se conoce el conjunto de etiquetas de las hojas que descienden del nodo actual.

Sea $L_c$ el número de árboles que ya solo pueden votar por $c$, y $U_c$ el número de árboles que todavía pueden votar por $c$, incluidos los primeros. El voto final $v_c$ satisface $L_c <= v_c <= U_c$. Los límites pueden ser conservadores porque varias rutas comparten píxeles.

#boxnote[*Certificado.* Se puede devolver $w$ si $L_w>U_c$ para cada $c<w$ y $L_w>=U_c$ para cada $c>w$. El primer grupo de desigualdades excluye incluso un empate perdido. El segundo admite los empates que gana $w$. El criterio vale para todos los valores de los píxeles aún sin leer de la entrada, dado el modelo fijo.]

En el primer dígito de prueba, el 6 tenía 39 votos seguros y su rival más peligroso podía conseguir como máximo 33. La decisión se volvió irreversible tras 30 lecturas. El certificado garantiza la etiqueta elegida, sin garantizar la misma distribución de votos. Los nueve errores del clasificador original se conservaron.

#tab((1.85fr,1fr,1fr,1.15fr),
 th([Regla],[Lecturas],[Árboles resueltos],[CPU en µs]),
 [Bosque completo],[50,44],[101,00],[14,10],
 [Parada por votos, orden fijo],[48,76],[63,76],[7,59],
 [Píxel más solicitado],[37,86],[64,72],[17,26],
 [Píxel y clases posibles],[36,16],[57,59],[39,67])
#cap[Media por imagen salvo el tiempo de CPU, mediana de 12 rondas de 2.880 inferencias en C++ después de dos rondas de calentamiento. Datos en memoria. Una rutina independiente comprobó los 360 certificados con acceso limitado a las posiciones de cada máscara. Los tiempos fluctuaron y son específicos del entorno.]

== ¿Compensa en la práctica?

En este equipo, la parada por votos resultó más rápida con datos en memoria. Si medir cada pieza añadiera un coste independiente y sucesivo de $c$ microsegundos, una estimación sería tiempo de CPU más $c$ por cada lectura. Según esas medianas, la regla del píxel más solicitado superaría a la parada por votos a partir de unos 0,89 µs adicionales por lectura. Este umbral es ilustrativo. Un sensor que capture todas las variables a la vez tendría otro coste.

#pagebreak()
= 6. Redes neuronales y datos de olor

Con las mismas imágenes se entrenaron ocho redes de dos capas ocultas de 128 neuronas. Para quitar una entrada se fijó su valor en la media de entrenamiento. En la primera capa se sumó su contribución constante al sesgo y se eliminó su fila de pesos. Se verificó que el modelo reducido reproduce las decisiones obtenidas sustituyendo las entradas por sus medias.

#tab((2.2fr,0.72fr,1fr,1fr),
 th([Criterio],[Píxeles],[Acierto],[Acuerdo]),
 [Red original],[64],[97,08 %],[100 %],
 [Máxima covarianza retenida],[41],[96,98 %],[99,55 %],
 [Mayor varianza individual],[41],[97,08 %],[99,58 %],
 [Ajuste a la salida en calibración],[41],[97,12 %],[99,48 %],
 [Azar, 99 selecciones por red],[41],[84,47 %],[85,15 %],
 [32 píxeles comunes del estudio III],[32],[94,90 %],[96,88 %])

Se eligió la selección de mayor covarianza retenida entre las 99 de tamaño mínimo que superaban el 95 % de esa medida en entrenamiento. En las 2.880 comparaciones cambió 13 predicciones. Se perdieron seis aciertos y se ganaron tres. Las 360 imágenes se repiten en las ocho redes. La reducción de 26.122 a 23.178 parámetros equivale al 11,27 %. La selección por varianza es un control sencillo y obtuvo un acierto medio ligeramente superior.

== Una comprobación para perfumería

En 51 de las 222 filas de mezclas binarias del estudio de Ma y colaboradores [4], la intensidad media de la mezcla fue inferior a la del componente aislado más intenso. Esas filas corresponden a 48 de las 198 parejas distintas. En cinco casos, la diferencia fue de al menos medio punto. Se trata de comparaciones de medias con posible ruido y observaciones repetidas. La intensidad sensorial en esa escala incumple la monotonía de la puntuación propuesta. Para evaluar ingredientes convendría medir directamente el error de una predicción frente al panel.

== Antecedentes y límites de originalidad

La recuperación por particiones extiende aquí un procedimiento conocido para funciones de cobertura [2]. La relación es $F(N)-F(N without S)=sum_(T inter S != nothing) w_T$. La parada anticipada por capacidad residual también cuenta con antecedentes [3]. La contribución específica a revisar es el uso de los dos límites de incidencia para certificar el orden durante la recuperación. No se ha establecido prioridad científica.

#block[#set text(size:9.5pt)
[1] E. Alpaydin y C. Kaynak (1998). #link("https://doi.org/10.24432/C50P49")[Optical Recognition of Handwritten Digits], UCI. #link("https://scikit-learn.org/stable/modules/generated/sklearn.datasets.load_digits.html")[Copia de scikit-learn]. \
[2] D. Chakrabarty y Z. Huang. #link("https://doi.org/10.1137/140964072")[Recognizing Coverage Functions]. #link("https://arxiv.org/abs/1205.1587")[Versión preliminar]. \
[3] #link("https://www.mdpi.com/2227-7390/14/13/2343")[Instance-Adaptive Lazy Inference for Tree Ensembles via Stability Surrogates and Residual-Capacity Certificates]. Mathematics 14 (2026), 2343. \
[4] Ma, Tang, Xu y Thomas-Danguin (2021). #link("https://doi.org/10.15454/51OVY6")[Datos de 222 mezclas]. #link("https://pmc.ncbi.nlm.nih.gov/articles/PMC8144660/")[Descripción de los ensayos].]
#cap[Documento preparado con asistencia de IA. La muestra de prueba ya se había utilizado en otros experimentos de esta serie y no constituye una validación externa.]

