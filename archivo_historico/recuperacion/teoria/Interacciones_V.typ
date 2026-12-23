#set document(title:"La información mínima para conservar una respuesta",keywords:("interacciones","certificados","mediciones"))
#let ink=rgb("#123238")
#let teal=rgb("#006a63")
#let gray=rgb("#435c66")
#let sand=rgb("#e9f3f0")
#let amber=rgb("#fbefd6")
#let sans="DejaVu Sans"
#set page(paper:"a4",margin:(x:21mm,top:21mm,bottom:21mm),
 header:context [#set text(font:sans,size:8pt,fill:gray)
  INTERACCIONES V #h(1fr) NOTA DE INVESTIGACIÓN #h(8pt) / #h(8pt) 21 DIC 2026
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

#tag[01   /   RESULTADO Y USO INMEDIATO]
#v(8pt)
#text(size:31pt,weight:"bold")[¿Qué podemos dejar de medir?]
#v(4pt)
#text(size:15pt,fill:gray)[Información mínima para conservar una respuesta cuando los efectos se refuerzan, se cancelan o cambian de signo.]
#v(6pt)
Una central eléctrica registra temperatura, vacío de escape, presión atmosférica y humedad. Supongamos que queremos reproducir la predicción de un modelo aunque falten varias lecturas. ¿Qué sensores tendrían que seguir disponibles?
#boxnote[
#tag[UNA DECISIÓN QUE SE PUEDE AUDITAR]\
Aceptamos una diferencia máxima de *4,549 MW* respecto al modelo completo. Bastan la *temperatura ambiente y el vacío de escape*. El peor cambio posible en el modelo estudiado es de *3,5171 MW*. Con una sola variable, incluso la mejor deja un error inevitable de al menos *6,62615 MW*.
]
La prueba contiene dos piezas. Primero construimos una regla que funciona con dos variables. Después mostramos, para cada alternativa con una sola variable, dos situaciones que parecen iguales y necesitan predicciones demasiado diferentes. Ningún algoritmo al que se entregue solo esa variable puede acertar en ambas dentro del margen.
== Qué se gana y qué se pierde
En 1.912 registros reservados, la desviación media absoluta frente a la producción real subió de 3,77 a 4,03 MW. El resultado permite comparar el ahorro de mediciones con los 0,27 MW adicionales de error medio, redondeados. No hemos medido ahorro económico ni probado una instalación física.
#tab((1.7fr,1fr,1fr),th([Prueba],[Resultado],[Alcance]),
 [Modelos de seis campos],[48 → 34 entradas],[6 mínimos],
 [Selecciones evaluadas],[44 de 3.344],[6 búsquedas],
 [Vivienda de ocho zonas],[5 sensores + 3 bits],[1 fallo total],
 [Controles por optimización],[850 de 850],[Coincidencias])
#cap[Los 48 campos son la suma de seis problemas distintos. Cada modelo usa un margen propio. La vivienda emplea otro criterio, de 4,5 °C, elegido con fines ilustrativos. Las mediciones de temperatura consumen información adicional a los tres bits.]
== Hasta dónde llega la demostración
La regla general cubre respuestas reales bien definidas. La fórmula explícita para un sistema aún desconocido requiere cotas entre sus posibles respuestas. Separamos ambas afirmaciones de las pruebas empíricas y de la cuestión abierta de la originalidad.
#pagebreak()
#tag[02   /   PRINCIPIO GENERAL]
#v(10pt)
= Dos casos indistinguibles
Sea $omega$ una situación admisible. Puede incluir condiciones iniciales, una historia o incluso el sistema desconocido. Fijemos la respuesta $F(omega)$ que se quiere conservar. Puede ser un número o un vector de números reales, por ejemplo una trayectoria en tiempos prefijados. Medimos el mayor error absoluto entre coordenadas.
Para una selección fija $J$ de mediciones, $Y_J (omega)$ reúne todos los informes que podríamos recibir en esa situación. Se incluyen ruido y averías admisibles. Permitimos cualquier estimación real por coordenada. El error uniforme óptimo se obtiene buscando el mejor estimador para el peor caso sobre todas las situaciones y todos los informes admisibles.
#boxnote[
*Proposición 1 · Radio de la información.* Si las salidas están acotadas, el menor error posible satisface
$ E^* (J) = 1/2 sup_(omega,omega' : Y_J(omega) inter Y_J(omega') != emptyset) norm(F(omega)-F(omega'))_infinity . $
]
*Prueba.* Si dos situaciones producen el mismo informe, el estimador debe devolver el mismo número para ambas en cada coordenada. La desigualdad triangular obliga a cometer al menos la mitad de la separación en alguna de ellas. Recíprocamente, para cada informe posible y cada coordenada, devuélvase el punto medio entre el ínfimo y el supremo de las respuestas compatibles. El error no supera la mitad de su amplitud. Tomar el supremo sobre los informes prueba la igualdad. $square$
La caracterización vale también con supremos infinitos, interpretando el error como extendido. Si la salida debe ser una trayectoria físicamente realizable o se usa otra métrica, hay que calcular el radio con los centros permitidos. La mitad del diámetro puede quedarse corta.
== Cuánto cuesta conservar una respuesta
En observaciones exactas, cada par con separación estrictamente mayor que $2 epsilon$ exige al menos una medición que lo distinga. Se minimiza la suma de costes de las mediciones elegidas. Con coste uno se obtiene el número mínimo. Una variable es imprescindible entre los óptimos si pertenece a todos ellos. Si hace falta en toda solución factible, prohibirla hace el problema inviable.
== Variables y bits responden a preguntas distintas
Con dos interruptores, $F(x,y)=x+y-2x y$ vale uno cuando solo uno está activo. El efecto de activar $x$ pasa de $+1$ a $-1$ según $y$. Hay que leer las dos entradas para calcular la respuesta exacta. Quien ya las conoce puede enviar el resultado en un bit. El mínimo depende de quién observa qué y de cuánto cuesta comunicarlo.
#pagebreak()
#tag[03   /   DISEÑO ANTES DE RECIBIR LAS LECTURAS]
#v(10pt)
= Dos tipos de medición y un fallo común
Sea $X$ un conjunto finito de estados y $f$ una respuesta escalar desconocida. Antes de medir sabemos únicamente que, para todo $x,y$, se cumple
$ f(x)-f(y) <= D(x,y), quad D(x,x)=0, quad D(x,y)<=D(x,z)+D(z,y). $
Se admiten cotas dirigidas finitas, incluso negativas. Puede añadirse un punto fijo $o$ con $f(o)=0$, sujeto a las mismas reglas. Las desigualdades definen la clase completa. Si la realidad obedece restricciones adicionales, el diseño podría ser conservador.
== Qué recibe el estimador
+ Un conjunto $I$ de canales sobre el estado. Un canal sano $i$ entrega algún símbolo del conjunto no vacío $V_i(x)$. Puede ser una etiqueta o una medida imprecisa.
+ Un conjunto $A$ de referencias. Cada una mide el valor de la misma función en un punto $a$ conocido y entrega $z_a$ con $abs(z_a-f(a))<=eta_a$. Cada $eta_a$ es no negativo.
Los canales sanos admiten cualquier combinación de sus lecturas permitidas. Hasta $t$ canales en total pueden entregar valores arbitrarios desconocidos. Elegimos los canales de antemano y buscamos $f(x)$ sin conocer $x$ ni $f$. Las réplicas cuentan por separado cuando pueden fallar por separado.
Para cada par *ordenado*, incluidos los pares $x=y$, definimos
$ s(x,y) = sum_(i in I) bold(1)[V_i(x) inter V_i(y)=emptyset], quad g_a(x,y)=D(x,a)+2 eta_a+D(a,y). $
Sea $g_o=D(x,o)+D(o,y)$ si existe referencia fija e infalible, e infinito en su ausencia. La referencia fija nunca cuenta entre los canales seleccionables.
#boxnote[
*Teorema 2 · Criterio exacto de diseño.* Existe un estimador con error máximo $epsilon$ si y solo si, para todo par con $g_o>2 epsilon$,
$ s(x,y)+sum_(a in A) bold(1)[g_a(x,y)<=2 epsilon] >= 2t+1 . $
]
Cuando un estado se confunde con otro necesitamos suficiente información para distinguirlos o para limitar sus respuestas. Si $x=y$, las etiquetas no aportan nada. Este caso impide que una etiqueta muy precisa sustituya indebidamente las mediciones de la función desconocida.
== Fórmula para un diseño dado
Ordenemos los $g_a$ de menor a mayor y escribamos $g_((j))=infinity$ si faltan referencias. El doble del error óptimo es
$ 2 E^* = max_(x,y : s(x,y)<=2t) min(g_o, g_((2t+1-s(x,y)))) . $
#pagebreak()
#tag[04   /   DEMOSTRACIÓN]
#v(10pt)
= Por qué el criterio es necesario y suficiente
== Suficiencia
Consideremos dos situaciones $(f,x)$ y $(h,y)$ que producen el mismo informe. Si fallan los conjuntos $B$ y $B'$ de canales respectivamente, a lo sumo $2t$ canales caen en su unión. Todo canal de estado que distingue $x$ de $y$ debe estar ahí. Para cada referencia intacta en las dos situaciones,
$ f(x)-h(y) <= D(x,a)+f(a)-h(a)+D(a,y) <= g_a(x,y). $
También se cumple la cota $g_o$. Si esta última supera $2 epsilon$, entre los $2t+1$ canales exigidos queda al menos una referencia intacta que da la cota deseada. Repitiendo con el par invertido se acota el valor absoluto. La proposición 1 termina la prueba de suficiencia.
== Necesidad
Si falla la condición para $x,y$, distribuimos todos sus canales separadores y todas las referencias con $g_a<=2 epsilon$ entre dos conjuntos de fallos de tamaño máximo $t$. Tomemos $M$ igual al mínimo de $g_o$ y de los $g_a$ de las referencias restantes. Entonces $M>2 epsilon$ y $M>=D(x,y)$ por la desigualdad triangular. Si el mínimo es infinito, elegimos cualquier $M$ finito con estas dos propiedades.
Sea $c=D(o,y)$ cuando existe $o$, y cero en otro caso. Construimos dos funciones
$ h(z)=D(z,y)-c, quad f(z)=max{h(z), M-D(x,z)-c}. $
Cada término cumple las desigualdades dirigidas por la propiedad triangular y el máximo también las cumple. Con un origen fijo, $M<=g_o$ garantiza $f(o)=h(o)=0$. Además, $f(x)-h(y)=M$. En cada referencia intacta en ambos escenarios,
$ 0 <= f(a)-h(a)=max{0,M-D(x,a)-D(a,y)} <= 2 eta_a . $
Sus intervalos se solapan. Los demás canales intactos de estado admiten un símbolo común. En cada canal averiado se usa la lectura del escenario sano, si existe. El mismo informe oculta una diferencia mayor que $2 epsilon$. Por la proposición 1, ninguna regla alcanza la tolerancia. $square$
#boxnote[
*Fallos correlacionados.* Si existe una familia conocida de conjuntos de fallos admisibles, se sustituye el conteo por una condición. Para cada par sin protección de $o$, ningún par $B,B'$ admisible puede cubrir con $B union B'$ todos los separadores y todas las referencias cortas. La misma construcción prueba ambas direcciones.
]
#cap[La fórmula ordenada de la página anterior resulta de hallar el menor umbral que satisface a todos los pares. El requisito se cumple por igualdad en el borde.]

#pagebreak()
#tag[05   /   ALGORITMOS]
#v(10pt)
= Cómo calcular el mínimo
== Reconstrucción con lecturas potencialmente erróneas
Dado un informe, sea $delta_x$ el número de canales de estado incompatibles con $x$. Descartamos los estados con $delta_x>t$. Para los demás queda un margen de $b_x=t-delta_x$ fallos en referencias. Formamos dos listas, con un valor por referencia,
$ z_a+eta_a+D(x,a) quad "y" quad z_a-eta_a-D(a,x). $
Sea $U_x$ el valor en la posición $b_x+1$ de la primera lista en orden creciente y $L_x$ el de igual posición de la segunda en orden decreciente. Las posiciones inexistentes valen $+infinity$ y $-infinity$, respectivamente. Si existe $o$, se reduce $U_x$ a lo sumo a $D(x,o)$ y se eleva $L_x$ al menos a $-D(o,x)$.
Para el estado verdadero, $L_x<=f(x)<=U_x$ porque como máximo $b_x$ referencias mienten. Para cualesquiera dos candidatos, $delta_x+delta_y>=s(x,y)$. Si el origen no basta, hay al menos $b_x+b_y+1$ referencias cortas. Una sobrevive a los dos recortes, luego $U_x-L_y<=2 epsilon$. Por ello sirve
$ hat(f) = (max_x U_x + min_x L_x)/2 . $
La garantía es previa a observar los datos. El intervalo para un informe particular puede admitir mejoras. Si las cotas reales se exceden a lo sumo en $gamma>=0$ por par, incluyendo el origen si existe, el mismo estimador tiene error a lo sumo $epsilon+gamma$. El intervalo del estado verdadero solo necesita ampliarse en $gamma$ a cada lado.
== Selección de canales y longitud del mensaje
Cada canal de pago aporta un cero o un uno a cada fila del teorema 2. Minimizamos el coste sumado de las columnas elegidas, sujeto a cubrir cada fila al menos $2t+1$ veces. Permitir cualquier bit de estado equivale a ofrecer cada partición binaria como columna, con repeticiones si los canales pueden fallar por separado.
Con un mensaje fiable, un emisor que solo conoce $x$ y referencias fijas en el receptor, conectamos dos estados si no pueden compartir mensaje según el criterio en algún sentido. Un bucle indica inviabilidad. Sin bucles, las clases de cada mensaje deben ser conjuntos independientes y todo coloreo sirve. Con $chi$ colores mínimos, la longitud mínima fija es $ceil(log_2 chi)$ bits, además de las referencias.
#boxnote[*Límite de cálculo.* Si una caja negra arbitraria devuelve cero en todas las consultas, aún podría devolver uno en el único punto sin visitar. Para distinguir una función constante de esa excepción hace falta, en el peor caso, evaluar todas las entradas. Ninguna regla basada solo en el signo de las interacciones elimina esta dificultad.]
#pagebreak()
#tag[06   /   PRUEBA EN SEIS CAMPOS]
#v(10pt)
= Cuánto se puede quitar en la práctica
Reunimos 41.097 registros reales. Usamos 32.881 para entrenar y 8.216 para evaluar. Fijamos una tolerancia ilustrativa igual al 10 % de la diferencia entre los percentiles 90 y 10 de la respuesta en entrenamiento. Es una distancia absoluta en las unidades de cada problema. Exigimos cumplirla en todas las entradas discretizadas del modelo.
#tab((1.45fr,.8fr,.88fr,.9fr,.9fr),th([Modelo],[Mínimo],[Margen],[Peor error],[Con una menos]),
 [Potencia · MW],[2 de 4],[4,549],[3,5171],[6,6262],
 [CO · mg/m³],[6 de 8],[0,35],[0,3217],[0,5057],
 [Hormigón · MPa],[6 de 8],[4,5736],[3,1991],[7,7440],
 [Vino · puntos],[9 de 11],[0,20],[0,1584],[0,2011],
 [Abulón · anillos],[5 de 8],[0,80],[0,4915],[0,9974],
 [Bicicletas/hora],[6 de 9],[40,50],[36,0431],[62,3301])
#cap[La última columna da el mejor error uniforme alcanzable con una variable menos. La comparación usa enteros antes del redondeo. Si el margen se reduce a cero, los seis modelos requieren todas sus variables.]
== Qué pasó al comparar con la realidad
#tab((1.40fr,1fr,.9fr,.9fr,.95fr),th([Problema],[Prueba],[Completo],[Reducido],[Mín. máx.]),
 [Potencia],[1.912],[3,7673],[4,0340],[28,29],
 [CO],[1.469],[0,3902],[0,3970],[4,65],
 [Hormigón],[206],[5,5989],[5,8570],[18,0988],
 [Vino],[317],[0,5629],[0,5632],[1,50],
 [Abulón],[836],[1,7667],[1,7749],[11,00],
 [Bicicletas],[3.476],[86,9467],[87,3624],[318,50])
#cap[Completo y reducido son errores medios absolutos en la prueba reservada. La última columna mide otra cosa. Es el mínimo error máximo al reproducir las observaciones reales de la muestra completa con todas las entradas ya discretizadas. Se calcula a posteriori y no es una estimación de rendimiento futuro.]
#boxnote([*El límite de una buena compresión.* En los seis campos hay observaciones con idénticas entradas discretizadas y respuestas reales demasiado distintas para el margen elegido, incluso con todas las variables. Conservar la conducta de un modelo permite conservar también sus errores.],color:amber)
#pagebreak()
#tag[07   /   REPRODUCIBILIDAD Y SIGNOS]
#v(10pt)
= De 3.344 selecciones a 44 evaluaciones
Cada búsqueda empieza con cero variables. Si el modelo reducido supera el margen, elegimos dos entradas que concuerdan en lo observado y se separan en más de $2 epsilon$ en la salida. Intentamos igualar otras coordenadas una a una sin perder la violación. La pareja resultante demuestra que cualquier solución debe conservar al menos una coordenada en la que difieren.
Se añade esa restricción y se resuelve el problema entero de menor cardinalidad, con desempate por máscara numérica. Se repite hasta que el candidato pasa la prueba. Es óptimo porque toda solución válida cumple las restricciones acumuladas y el candidato ya satisface las restantes. Cada contraejemplo elimina al menos un candidato. La terminación es finita, aunque el peor caso puede ser exponencial.
#tab((1.4fr,1fr,1fr,1fr,1fr),th([Modelo],[Entradas],[Selecciones],[Sin ajuste],[Con ajuste]),
 [Potencia],[1.296],[16],[5],[3],
 [CO],[65.536],[256],[189],[7],
 [Hormigón],[49.152],[256],[75],[7],
 [Vino],[177.147],[2.048],[374],[14],
 [Abulón],[49.152],[256],[56],[6],
 [Bicicletas],[124.416],[512],[59],[7],
 [*Total*],[*466.699*],[*3.344*],[*758*],[*44*])
#cap[Las dos últimas columnas cuentan evaluaciones completas de candidatos. El ajuste explora secciones de la tabla además de las evaluaciones. El recuento excluye el trabajo interno del optimizador. No es una medida de segundos ni de aceleración total.]
== Controles y comparaciones
La búsqueda y la enumeración completa coinciden en los seis tamaños mínimos. Los resultados de la página 6 usan, entre los conjuntos mínimos, el de menor error uniforme. En vino hay cuatro opciones mínimas y la búsqueda por cortes devuelve otra, con error 0,17705. En abulón hay dos. Hay 477 parejas guardadas que descartan cada selección con una variable menos.
Seleccionar las variables por importancia del bosque logró el mismo error uniforme en cinco casos. En aire, el criterio de importancia incluyó la humedad absoluta en lugar de S3. Con las mismas seis entradas, el error máximo bajó de 0,4914 a 0,3217 mg/m³ al recuperar S3. El límite era 0,35.
== ¿Dónde aparecen las interacciones positivas y negativas?
Calculamos la diferencia mixta en rectángulos adyacentes, $F_(11)-F_(10)-F_(01)+F_(00)$. En los 166 pares de ejes evaluados hubo valores positivos y negativos en distintos contextos. Se excluyeron los ejes sexo y estación. Es una propiedad de la tabla aprendida y de la discretización. No establece relaciones causales entre variables físicas.
#pagebreak()
#tag[08   /   EXPERIMENTO DIRECTO CON OCHO HABITACIONES]
#v(10pt)
= Cuando también puede fallar el mensaje
Tenemos 19.735 perfiles de temperatura de una vivienda, separados por diez minutos. Una persona pide la temperatura de una habitación y solo transmite una etiqueta binaria. El receptor dispone de algunas temperaturas simultáneas. Buscamos cuántos sensores y bits hacen falta para responder, con independencia de la habitación. Cada lectura es un número adicional.
Con los primeros 15.788 perfiles construimos $D(x,y)=max_t (T_t(x)-T_t(y))$. Esta matriz cumple la propiedad triangular y define una clase que incluye perfiles no observados. Las temperaturas se redondean a milésimas de grado. Tomamos $eta_a=0$ y un margen ilustrativo de *4,5 °C*, escogido para estudiar el intercambio de recursos. Sería demasiado amplio para muchas aplicaciones de climatización.
#tab((1.95fr,.72fr,.65fr,.76fr,.91fr),th([Canal que puede fallar],[Sensores],[Bits],[Cota °C],[Máx. prueba]),
 [Ninguno],[6],[1],[3,420],[3,300],
 [Una temperatura],[5],[2],[4,395],[4,870],
 [Un sensor o un bit],[5],[3],[4,395],[5,743],
 [Un sensor o un bit],[6],[2],[4,465],[5,743])
#cap[Las dos primeras filas usan etiquetas fiables y minimizan el error para ese presupuesto. Las dos últimas minimizan bits para ese número de sensores y después la cota. La última columna usa lecturas registradas sin introducir fallos adicionales.]
== Por qué hacen falta cinco sensores y tres bits
Con un fallo compartido, ningún grupo de cuatro sensores cubre tres veces todas las parejas diagonales. Hay 15 grupos de cinco que sí lo hacen. Para cada uno se descartaron los 16.384 códigos de dos bits posibles tras fijar la primera palabra en 00 por simetría. Un código válido de tres bits, en orden T1, T2, T3, T4, T5, T7, T8, T9, es *000, 001, 000, 111, 010, 010, 100, 010*. Las referencias son T1, T3, T5, T7 y T9.
== Qué ocurrió en los 3.947 momentos siguientes
En 3.601 perfiles se respetaron las cotas históricas. Con cinco sensores y tres bits el peor error observado, permitiendo un fallo, fue 4,15 °C en esos perfiles. Se comprobaron los bits invertidos y ambos extremos de sustitución de cada lectura. Bastan los extremos por monotonía del estimador en cada referencia.
#boxnote([En *346 perfiles* se rompió alguna cota histórica. Sin fallos añadidos, el diseño de cinco sensores y tres bits superó 4,5 °C en *104* de los 3.947 momentos. Con el peor fallo simulado para cada consulta los excesos llegaron a *199* y el máximo a *6,3085 °C*. La prueba retrospectiva no es una garantía incondicional sobre el futuro.],color:amber)

#pagebreak()
#tag[09   /   PROTOCOLO DE VALIDACIÓN]
#v(10pt)
= Qué se comprobó y cómo repetirlo
== Datos, entrenamiento y redondeo
En aire y bicicletas se reservó el último 20 % cronológico. Para los demás conjuntos se apartó aproximadamente un 20 % de grupos con entradas originales idénticas, sin separar las copias de un mismo grupo. Se eligieron los cortes usando solo el entrenamiento. Se aplicaron seis intervalos por cuantiles en potencia, cuatro en aire, hormigón y abulón, y tres en vino y bicicletas. Los valores repetidos pueden reducir su número. Las categorías conservaron sus niveles.
Un bosque aleatorio de regresión de 101 árboles por problema, semilla 554 y hojas con al menos el 1 % del entrenamiento redondeado hacia arriba o cinco registros, el mayor de ambos, generó tablas en unidades de $10^(-4)$. Son esas tablas las que se certifican. Incluyen combinaciones de intervalos poco frecuentes o físicamente inviables. Restringir el dominio puede cambiar los mínimos. Las etiquetas de prueba no determinaron la elección de las variables.
== Si falla una variable
Con observaciones exactas, dos casos pueden producir un informe común después de un borrado conocido si difieren en una entrada medida como máximo. Si se permite una sustitución de ubicación desconocida, pueden diferir en dos. Por ello, para el error uniforme de una selección, basta maximizar el error sin fallos después de eliminar hasta una o dos columnas, respectivamente. Al margen inicial, ninguno de los seis modelos toleró un borrado arbitrario incluso incluyendo las variables completas.
== Verificación independiente de la fórmula
Se generaron 600 sistemas pequeños, con entre dos y seis estados de consulta y una referencia fija. En 574 hubo cotas dirigidas negativas. Para cada uno se enumeraron parejas de patrones de averías y se construyeron dos copias de las desigualdades. Se conectaron las referencias intactas con cotas de solapamiento de sus intervalos. La distancia mínima en este grafo da la máxima diferencia permitida entre las dos variables correspondientes.
Los 10.952 pares ordenados coincidieron con la fórmula. También se optimizaron 850 casos mediante programación lineal y se probaron 12.000 informes simulados en el estimador. Las verificaciones controlan errores de implementación. La validez general procede de la prueba de la página 4.
#boxnote[*Cómo reproducirlo.* El archivo comprimido incluye las tablas aprendidas, las particiones, los pares que descartan soluciones más pequeñas, los resultados y el código. Ejecutar #raw("python3 auditar.py") en la carpeta descomprimida permite revisar los certificados con NumPy y sin red.]
#pagebreak()
#tag[10   /   APLICACIONES]
#v(10pt)
= Qué decisión permite tomar hoy
#boxnote[*La pregunta operativa* es cuánto cuesta medir lo suficiente para mantener una respuesta dentro de un margen. Conviene especificar la respuesta, el dominio y el coste antes de elegir un algoritmo. Si importa una decisión binaria, hay que comprobar que se mantiene la decisión, incluso cerca del umbral.]
== Un ejemplo sencillo con datos de una central
Dos entradas del modelo, ambas con la temperatura por encima de 27,5 °C, dan 431,3418 y 444,5941 MW. La lectura de temperatura que conserva el modelo es el mismo intervalo. Cualquier regla basada en esa sola lectura devuelve el mismo número para ambas. El punto medio, 437,96795 MW, deja una diferencia de 6,62615 MW en cada extremo. Ninguna otra respuesta mejora ese peor caso.
Con temperatura y vacío de escape, para cada pareja de intervalos guardamos una predicción intermedia entre los dos extremos posibles. Bastan 36 predicciones para reemplazar la tabla de 1.296 entradas dentro del margen. Esta comparación de tamaños excluye los datos auxiliares y la memoria del programa.\n#boxnote[*Una predicción que se puede probar.* Con 20 °C y 50 cm Hg, el modelo completo da entre 453,4305 y 460,4647 MW según los otros dos datos. El reducido devuelve *456,9476 MW*. La desviación máxima queda fijada en 3,5171 MW. En la tabla original hay 561 registros con esa combinación de intervalos.]
== Otras decisiones que se podrían probar
- *Transporte.* ¿Qué contadores de paso basta consultar para mantener la previsión de ocupación por tramo? Reservar días festivos y cierres como prueba independiente.
- *Producción audiovisual.* ¿Qué vistas de cámara permiten reconstruir una trayectoria con menos de dos píxeles de desviación en los planos elegidos? Incluir oclusiones y comprobar tomas nuevas.
- *Educación.* ¿Qué preguntas pueden abreviar un cuestionario conservando su puntuación? Comparar en otros grupos y medir los errores por subgrupo antes de usarlo con personas.
- *Fabricación.* ¿Qué mediciones permiten conservar una estimación de dimensión de una pieza? Ponderar tiempo de inspección y comprobar por separado las decisiones cerca de tolerancias.
- *Medioambiente.* ¿Qué estaciones hacen falta para estimar la lluvia acumulada en cada zona? Validar con tormentas de otra estación y tratar juntas las averías de suministro compartido.
#cap[Estas cinco propuestas son hipótesis de aplicación. Ninguna se ha validado en este estudio. Para cambiar el propio sistema, por ejemplo retirar una pieza que modifica la dinámica, haría falta información causal o un modelo de la intervención.]
#pagebreak()
#tag[11   /   PUBLICACIÓN Y ANTECEDENTES]
#v(10pt)
= Qué merece investigar como novedad
#boxnote[*Posible título de una nota técnica.* Diseño conjunto de mediciones y mensajes con error máximo garantizado bajo fallos compartidos. El objeto defendible es el criterio necesario y suficiente de la página 3, junto con la construcción de casos indistinguibles y su validación. La prioridad científica sigue abierta.]
== Antecedentes localizados
- #link("https://par.nsf.gov/servlets/purl/10533991")[Binev et al., § 1.2] y #link("https://doi.org/10.1016/j.jco.2025.101981")[Foucart, Optimal prediction of vector-valued functions from point samples]. La recuperación óptima ya estudia centros y radios de conjuntos compatibles con mediciones.
- #link("https://ictp.acad.ro/jnaat/journal/article/view/2001-vol30-no1-art8/1581")[Mustăţa, Extensions of semi-Lipschitz functions on quasi-metric spaces]. Existen extensiones de funciones bajo cotas asimétricas. Restar una función admisible convierte los límites dirigidos en límites no negativos.
- #link("https://arxiv.org/abs/1507.07134")[Sela Perelman et al., Sensor placement for fault location identification in water networks] y #link("https://doi.org/10.1137/1.9781611973082.48")[Chandrasekaran et al., Algorithms for Implicit Hitting Set Problems]. La cobertura de pares y la generación de restricciones por contraejemplos tienen antecedentes directos.
- #link("https://arxiv.org/abs/1910.08276")[Functional Epsilon Entropy] y #link("https://arxiv.org/abs/2102.03094")[Lenz et al., Function-Correcting Codes]. La codificación orientada a una función y las distancias desiguales según el par también son conocidas.
- #link("https://proceedings.mlr.press/v167/awasthi22a.html")[Awasthi et al., Understanding Simultaneous Train and Test Robustness]. Hay trabajo anterior sobre la combinación de perturbaciones en aprendizaje y en inferencia.
- #link("https://arxiv.org/abs/2610.17381")[Blum y Nguyen, Robustly Reliable Learning for Regression]. Es el antecedente más próximo localizado para el recorte de cotas en regresión con datos corruptos. El resumen estudia el intervalo para un punto dado tras observar los datos. Aquí elegimos antes las referencias y la información del estado que se desconoce.
== Juicio de publicación
La búsqueda dirigida del 21 de diciembre de 2026 no acreditó prioridad. Se leyeron fuentes primarias y resúmenes, incluido el del último preprint. Sería preciso comparar las demostraciones completas y determinar si la condición conjunta se deduce de manera inmediata de resultados anteriores. Un estudio aplicado ganaría credibilidad con tolerancias fijadas de antemano y otra vivienda o red independiente.
#cap[Documento de trabajo sin revisión externa. No se ha enviado a ninguna revista ni depositado como prepublicación. Las referencias enlazadas permiten comprobar el alcance de la búsqueda.]
#pagebreak()
#tag[12   /   FUENTES Y UNIDADES]
#v(10pt)
= Procedencia de los siete conjuntos
Las fichas y los archivos originales son del UCI Machine Learning Repository. Los enlaces DOI identifican los datos. Las métricas, las transformaciones y los certificados de este trabajo son cálculos propios.
== Potencia y aire
#link("https://doi.org/10.24432/C5002N")[Tüfekci y Kaya (2014), Combined Cycle Power Plant]. Se usó la primera hoja, 9.568 registros. AT, V, AP y RH son la temperatura ambiente, el vacío de escape, la presión y la humedad. La respuesta es la potencia eléctrica en MW.
#link("https://doi.org/10.24432/C59K5F")[De Vito (2008), Air Quality]. Se conservaron 7.344 filas completas en ocho variables y CO de referencia. Se excluyeron los códigos de ausencia −200. Véase #link("https://www.sciencedirect.com/science/article/pii/S0925400507007691")[De Vito et al., Sensors and Actuators B, 129(2), 750–757]. La ficha incluye una mención expresa a uso exclusivo en investigación además de la licencia general. Este caso se proporciona para investigación.
== Materiales y evaluación sensorial
#link("https://doi.org/10.24432/C5PK67")[Yeh (1998), Concrete Compressive Strength]. 1.030 filas, composición y edad frente a resistencia a compresión en MPa. La selección conserva cemento, escoria, agua, superplastificante, árido fino y edad.
#link("https://doi.org/10.24432/C56S3T")[Cortez et al. (2009), Wine Quality]. 1.599 vinos tintos, once datos fisicoquímicos y una puntuación numérica. La solución de menor error entre las mínimas omite ácido cítrico y azúcar residual.
== Moluscos y movilidad
#link("https://doi.org/10.24432/C55C7W")[Nash et al. (1994), Abalone]. 4.177 ejemplares. Se estima el número de anillos con la categoría de sexo o inmadurez, diámetro, altura y pesos de carne y concha.
#link("https://doi.org/10.24432/C5W894")[Fanaee-T (2013), Bike Sharing]. 17.379 horas. Se excluyen identificadores y los dos recuentos que suman la respuesta. Se conservan estación, año, hora, indicador de laborable, temperatura y sensación térmica.
== Temperaturas
#link("https://doi.org/10.24432/C5VC8G")[Candanedo (2017), Appliances Energy Prediction]. T1 a T5 y T7 a T9 son cocina, salón, lavadero, despacho, baño, cuarto de plancha y dos dormitorios. Se excluyó T6, exterior. La prueba empieza el 30 de abril de 2016 a las 08:20 y termina el 27 de mayo de 2016 a las 18:00.
#cap[Las fichas indican #link("https://creativecommons.org/licenses/by/4.0/")[CC BY 4.0]. Se detallan en el archivo de reproducción los cambios a los datos y la advertencia específica para Air Quality.]

