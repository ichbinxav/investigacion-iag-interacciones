"""Corrige FILAS_COGNITION_ZERO.csv segun REGLA_CORRECCION.md. Uso: python -I corregir.py CARPETA [--escribe]
Parte siempre de FILAS_antes_de_corregir.csv (se crea la primera vez) y deja CAMBIOS.csv."""
import csv,sys,os,shutil,collections
D=sys.argv[1]; F=os.path.join(D,'FILAS_COGNITION_ZERO.csv'); A=os.path.join(D,'FILAS_antes_de_corregir.csv')
if not os.path.exists(A): shutil.copy2(F,A)
lee=lambda p:list(csv.DictReader(open(p,encoding='utf-8-sig'),delimiter=';'))
R=lee(A); N=len(R); assert N==199
V=[x['Versión'] for x in R]; assert len(set(V))==N,[v for v,c in collections.Counter(V).items() if c>1]
I={v:i for i,v in enumerate(V)}
C={}
def c(v,rep=None,signo=None,limite=None,nota=None,quita=None,**campos):
    """rep: que se repitio (pasa a reproducido). nota: comprobado sin cambiar el estado. limite: se anade."""
    assert 'CZ '+v in I,v; assert v not in C,v; C[v]=dict(rep=rep,signo=signo,limite=limite,nota=nota,quita=quita,campos=campos)
fav,neu,des='favorable','neutral','desfavorable'
a,b,d1,e,f,g,h,k,ref='cz_h65_h66','cz_h74','cz_h75_h82','cz_h90_h100','cz_h101_h115','cz_h110_h120','cz_h116','cz_h130_h140','cz_refutar'
# H65-H66
c('H65 (coste total)',(a,'540 de 540 filas iguales, sin contar tiempos'),neu,'El rival tenía que construir de golpe todas sus entradas, y eso infla el ahorro. Frente a un índice fijo bien calibrado, en 40 mundos nuevos por tamaño, queda en 9,62, 12,16 y 15,50 %. Las tablas por bloques de H66-B empatan con 7 elementos (1.581 frente a 1.576 operaciones) y ganan con 8 (1.926 frente a 3.726) y 9 (2.958 frente a 9.975), pero dan rutas más largas y pierden ventaja si cada solución se ejecuta varias veces.')
c('H65 (tramo final y tiempo)',(a,'composiciones iguales en 540 de 540 filas; los tiempos solo se han leído'))
c('H66-A (recorrido)',signo=neu,nota=(a,'operaciones iguales en 540 de 540 filas; los tiempos publicados solo se han leído'),limite='Empata con rivales sencillos, en 40 mundos nuevos por tamaño. Si a la búsqueda normal se le prohíbe deshacer el último paso, el ahorro de operaciones es −0,29, 2,96 y 1,95 %. Si además se le quita la tabla de repetidos, el de tiempo es −2,88, 1,35 y 2,25 %, con el cero dentro del intervalo.')
c('H66-A (recompensa)',(a,'resultado idéntico byte a byte'),limite='Apenas había qué elegir: acertar siempre ahorraría un 0,18 %. No deshacer el último paso ahorra un 16,57 % sin aprender nada.')
c('H66-B (teorema)',nota=(a,'demostración releída, correcta; 0 fallos en 274 mundos de 7 familias de grupos'),limite='Técnica conocida (Schreier-Sims). Si no se llega a n! productos, eso no prueba que falte algo.')
c('H66-B (tablas por bloques)',nota=(a,'2.400 de 2.400 filas del motor iguales; los tiempos publicados son de otra máquina'),limite='El rival estaba recortado. Con un índice mayor, en 100 mundos nuevos por tamaño, el ahorro final baja a 16,57, 49,55 y 80,42 % y sigue ganando. Frente a la técnica clásica de bloques de una posición mejora en total entre un 16 y un 43 %.')
c('H66-B (dónde pierde)',nota=(a,'los 3.834.360 pares de mundo y estado, correctos; mismo signo en otra máquina al recorrer todos los estados: −88,09, 30,59 y 60,98 %; los tiempos de esta fila solo se han leído'))
# H67-H74
c('H67',(b,'longitudes iguales; los tiempos solo se han leído'),limite='Un índice de 3.000 estados gana a la vez en longitud y en tiempo total con 7, 8 y 9 elementos.')
c('H70 (ensayo)',(b,'expansiones y longitudes iguales; los tiempos solo se han leído'),limite='La búsqueda en los dos sentidos es 17,8 veces más rápida en mapas y 7,2 en rejillas de 5×5. Es la idea clásica de las anticadenas.')
c('H71 (teorema)',limite='Muy frágil: con una sola transición cambiada de 4.096, la mediana pasa de 16 clases a 1.024, es decir, sin compresión.')
c('H71 (ensayo)',signo=des,nota=(b,'recalculado desde fastquot_final.csv, del ZIP original; al ejecutarlo en otra máquina salió −77,9, −20,1, +28,0 y +66,1 % en mapas y −115,2, −45,5, +17,3 y +60,2 % en rejillas; las cifras contra la versión lenta solo se han leído'),limite='Con las 50 consultas del ensayo, la búsqueda directa gana en los ocho casos.',
  Hallazgo='Precalcular en clases equivalentes solo gana a precalcular el espacio original si hay muchos duplicados; las cifras publicadas usaban un rival lento.',
  Comparador='Precalcular en el espacio original, con la versión lenta (la publicada) y con la comprimida CSR (la que el Traspaso dice haber usado).',
  Resultado='Contra la comprimida, con 4, 16, 64 y 256 copias: −111,78, −113,37, −79,34 y +21,16 % en mapas; −143,47, −120,38, −37,71 y +23,00 % en rejillas. Pierde en 6 de 8 casos con los datos del autor y en 4 de 8 al repetirlo en otra máquina. Publicado, contra la lenta: 1,50, 21,99, 46,58 y 60,32 % en mapas; 18,87, 30,98, 52,75 y 64,82 % en rejillas.')
c('H68/H74 (rutas y sufijos)',nota=(b,'mejora final repetida en otra máquina: entre 34 y 56 %'),limite='Los 11 aciertos finales no miden aprendizaje: solo hay tres metas y todas aparecen antes.')
c('H74 (política por demanda)',nota=(b,'mismo signo en otra máquina frente a la caché original con 256 copias: 54,3 y 60,3 %'),limite='Según los datos publicados, cuesta en total entre 12,6 y 59 veces lo que la búsqueda directa.')
c('H72 (transferencia)',(b,'5.000 aceptadas y 5.000 rechazadas, igual; los tiempos solo se han leído'),limite='Con semillas nuevas aceptó 134 de 5.000 solicitudes en pares alterados, todas correctas. En pares equivalentes, la búsqueda directa tarda 1,17 ms frente a 10,17.')
c('H72 (datos reales)',(b,'reducción de lecturas igual en los tres casos; los tiempos solo se han leído'))
# H75-H82
c('H77 (teorema)',nota=(d1,'demostración releída, correcta; 0 violaciones al repetir el ensayo'),limite='Exige que la regla verdadera esté en el catálogo, respuestas sin error y reinicio libre.')
c('H77 (ensayo)',(d1,'0 violaciones de inclusión al repetirlo; los dos porcentajes se recalcularon desde los datos del ZIP'),des,'En esos mismos lotes, identificar entera cada regla la primera vez que se usa gasta menos que refinar: 30,84 frente a 32,21 en denso y 15,47 frente a 16,69 en disperso.')
c('H79/H80 (dos lotes finales)',nota=(d1,'iguales 636 de 640 ejecuciones en disperso y 619 de 640 en denso; las 25 diferencias son del redondeo en los empates; ocho políticas no se repitieron'),limite='Identificar la regla entera deja de compensar con pocas tareas: con 8 o menos sobra entre un 12 y un 68 %.')
c('H81',(d1,'200 de 200 filas iguales; las 12.000 secuencias solo se han leído'),neu,'Cobrando el aprendizaje previo, un rival sin práctica que sabe que el grupo tiene cuatro reglas gasta menos: 22,06 frente a 24,94 en mundos nuevos. Si supone cinco o seis, gana la transferencia (24,84 frente a 26,20 y 26,75). Si las cuatro reglas ya estaban aprendidas, la memoria ahorra un 57 %.')
c('H82 (ensayo)',(d1,'400 de 400 operaciones iguales'),limite='Con composiciones de fuera de la clase cuesta un 3,93 % más. Hacen falta unas 15 operaciones de dentro de la clase para pagar lo aprendido.')
c('h82·H75',nota=(d1,'en otra máquina el ahorro total frente a la versión anterior es del 21, 15, 26 y 16 %; la búsqueda directa sigue ganando, por entre 4,8 y 11,5 veces'),
  Resultado='En total, entre 60,85 % y 63,16 % menos que la versión anterior. En el tramo final gasta entre 8,99 % y 38,42 % más. La búsqueda directa gana en los 4 casos.')
c('h82·H76/H78/H81',(d1,'171 y 204 llamadas, igual'),limite='No es el mínimo: con las mismas premisas bastan m·n, es decir, 63 y 60.')
c('h82·H79/H80',nota=('filas_matriz/repeticiones','el rival se midió dos veces el 23-12-2026; la comparación con la memoria por coordenada y con el precálculo solo se ha leído'),signo=des,limite='Una fórmula sin memoria (el camino más corto entre avanzar, retroceder y reiniciar) da las mismas longitudes y es más rápida: 233 frente a 279 µs y 236 frente a 259 en total; 39 frente a 45 y 42 frente a 46 al final.')
c('h82·H82 (memoria)',(d1,'3.120, 880 y 871, igual'))
c('h82·H82 (alteración)',(d1,'80 de 80, igual'))
# H83-H100
c('h90·H83–H90 (consultas)',nota=(e,'el caso con lotes igualados (3,18 frente a 8,73) se repitió en 30 de las 90 semillas, con las mismas consultas: 3,03 frente a 9,13 en esas 30; 6,13 y 6,08 solo se han leído'),signo=des,limite='Con la misma información, dos palabras fijas certifican cualquier regla de este tipo (fila h100·H96). El método solo gana al azar.')
c('h90·H83–H90 (tiempo)',nota=(e,'mismo signo en otra máquina: −91, +26, +75 y +76 %, sin la variante AVX2, que allí no se puede ejecutar'))
c('h90 (planificación, consultas)',(e,'37.742, 81.066 y 56.732 lecturas, igual'),limite='Está cerca del mínimo demostrado de n² por acción (entre 0,7 y 11,1 % por encima). Si la acción depende de tres coordenadas, falla sin avisar en 20 de 100 mundos.')
c('h90·H87',(e,'salida idéntica'))
c('h100·H91/H93/H94',(e,'salida idéntica del programa'),limite='Ocho palabras extra al azar casi nunca verían una excepción así: hay 1.048.576 palabras posibles. Sí ayudan si la regla falla en muchas entradas: los certificados falsos bajan del 100 % a entre 0 y 4,8 % en los tres tipos probados.')
c('h100·H92/H97/H99',(e,'salida idéntica del programa'))
c('h100·H95/H98',(e,'salida idéntica del programa'),limite='Con una sola intervención se aceptan 74 de 338 leyes ajenas (21,9 %). Con dos puntos más, ninguna.')
c('h100·H96',(e,'cota releída y salida idéntica del programa, también la media al azar; el 23-12-2026 se contaron los 32 patrones, sin repetir ninguno'),limite='Sin repeticiones no puede notar que la hipótesis falla. Para distinguir solo las 30 reglas del catálogo basta una palabra.')
c('h100·H100 (encadenado)',nota=(e,'en otra máquina, construyéndolo todo, ahorra un 78,3 % frente a la mejor tabla y un 69,9 % frente a un rival general nuevo'),limite='Solo cubre 30 reglas escritas a mano.')
c('h100·H100 (otros patrones)',nota=(e,'en otra máquina, con tablas hechas y entradas reaprovechadas, pierde un 22,3 % frente a la tabla global, y un 31,4 % con once entradas repetidas'))
c('H91–H94 (relacionados)',nota=(e,'muestra de 168 de 1.120 filas, todas iguales'),limite='Falta medir en este mismo banco una búsqueda en los dos sentidos sin memoria. En tareas parecidas de H97 resolvió el 100 %.')
c('H91–H94 (no relacionados)',nota=(e,'muestra de 168 de 1.120 filas, todas iguales'))
c('H95/H96',(e,'400 de 400 filas iguales'))
c('H97 (teorema)',(e,'10.816 parejas y 500 negativos, igual'),quita='No reejecutado aquí.')
c('H97 (relacionados)',signo=neu,nota=(e,'muestra de 56 de 280 filas, todas iguales'),limite='Una búsqueda en los dos sentidos sin memoria empata: 100 % frente a 99,79 % en 480 tareas nuevas. La memoria responde antes: 2,4 ms frente a 14,0. Ese rival sabe que bastan siete instrucciones y prepara unas 16.000 aplicaciones por dominio.')
c('H97 (desplazados)',nota=(e,'muestra de 56 de 280 filas, todas iguales'),limite='Una búsqueda en los dos sentidos sin memoria resuelve el 100 %, frente al 76,46 % de la unión con memoria, en 480 tareas nuevas. Ese rival sabe que bastan siete instrucciones.')
c('H98 (ensayo)',(e,'1.440 de 1.440 filas iguales'),limite='Dieciséis lecturas extra al azar bajan los falsos fuera del catálogo del 65,9 al 2,6 %. Eso solo vale si el programa falso se equivoca en al menos un 17 % de las entradas.')
c('H99 (relacionados)',(e,'1.800 de 1.800 filas iguales'),neu,'Contando la tarea inicial, un aprendiz moderno sin memoria hace menos preguntas: 199,8 frente a 266,8. Una memoria mejor hecha ahorra un 27,8 %, pero solo si preguntar «¿es esta la máquina?» no sale casi gratis. Sin docente perfecto, el ahorro baja o desaparece.')
c('H99 (grafo distinto)',(e,'1.800 de 1.800 filas iguales'))
# H101-H115
c('H102 (máquinas expansivas)',(f,'400 exactas y 94,40 consultas, igual'),limite='La referencia de un estado falla siempre por construcción.')
c('H102 (activación rara)',(f,'29 de 200, igual'),limite='Una sola palabra larga que contiene todos los patrones de 16 bits las arregla todas, con unas 340 veces más bits.')
c('H105 (teorema)',(ref,'demostración releída y 0 excepciones entre 8,7 millones de funciones'))
c('H105 (biblioteca)',(f,'349 y 338, igual'),limite='Los 51 casos sin conclusión ya están resueltos: sí se pueden escribir en el lenguaje anterior, así que no son instrucciones nuevas.')
c('H106/H107',(f,'3.325 frente a 6.077, igual'),neu,'Depende de qué se cuente. Una palabra al azar de 20 bits usa 1,02 preguntas por tarea, frente a 3,21 del método. En bits gana el método: 8.623 frente a 20.720 del azar y 11.560 del rival publicado.')
c('H109 (ensayo)',(f,'550 de 550 certificados y 33.000 de 33.000 pruebas, igual'))
c('H110 (un fallo)',nota=(f,'demostración releída, correcta con respuestas de un bit y una sola ronda corrupta'),limite='Si el aparato deja escribir marcas distintas, bastan dos rondas y una tercera si discrepan.')
c('H110 (ensayo)',(f,'550 configuraciones, 378 en 3 rondas y 172 en 4, igual; el programa que cuenta los 44.368 vectores se repitió sin diferencias'))
c('H111 (ensayo)',(f,'120 de 120 y 0 de 50, igual'))
c('H112',(f,'96 certificados y 24 abstenciones, igual'))
c('H113',(f,'10.500 de 10.500, igual'))
c('H114',(f,'58 y 80 de 80, igual'))
c('H115 (prueba ciega)',(f,'68 y 99 de 100, y las consultas, igual; los 99 programas son idénticos'),neu,'Probar más sí ayuda (99 frente a 68) y aguanta mundos nuevos: 58 de 60. Pero con una rutina clásica de aprendizaje y las mismas pruebas salen los mismos certificados con entre un 6,4 y un 9,3 % menos de preguntas. Contar aciertos engaña: responder siempre vacío acierta entre un 39 y un 48 %.')
c('H115 (expresividad)',(f,'demostración releída, correcta con lectura de izquierda a derecha y salida que no se borra; los programas dan 89 y 10, igual'),quita=' Los testigos no se han visto aquí.')
c('H115 (palabra secreta)',(f,'0 y 40 de 40, y las consultas, igual'),limite='Si se conocen la longitud (9 o 10 letras) y la instrucción sospechosa, y esta quita la primera celda, se puede hallar sin docente: 16 de 16.')
# H110-H120
c('h110·H106/H107 (mínimo)',nota=(g,'cota releída, correcta'))
c('h110 (grupos estables)',(g,'consultas iguales en 432 de 432 secuencias; los tiempos solo se han leído'),limite='Un rival clásico (Lindström) recupera cualquier matriz con 27 preguntas. Aquí sigue ganando la memoria: 55 frente a 297 al final.')
c('h110 (cambio o azar)',(g,'consultas iguales en 432 de 432 secuencias; los tiempos solo se han leído'),limite='El rival clásico de 27 preguntas gasta 297 en todos los casos. Combinar ambos métodos baja el gasto total un 38 % cuando los grupos cambian y un 58 % al azar, pero lo sube un 19 % en dos grupos y mezclas.')
c('h110·H109/H110',(g,'704, 704 y 639, igual'),limite='Un método clásico de 27 preguntas por matriz gastaría 297 en los tres casos.')
c('h120 (orden aprendido)',(g,'evaluaciones iguales; los tiempos publicados no se han repetido, y con otro programa también tarda más: 1.589 frente a 434 ms'),limite='Un orden sin memoria que aprovecha el signo del error evalúa aún menos: 28.602.197, un 7,21 % de ahorro.')
c('h120 (cobrando el aprendizaje)',(g,'30.234.144, igual'))
c('h120 (con fallos)',(g,'tabla de rondas igual'))
c('h118_lab (preguntas)',(g,'mismo diario de preguntas, con 6 mediciones; la mediana de 19 también sale con 400 semillas nuevas (de 8 a 51)'),limite='Con un azar justo, que no repite preguntas inútiles, la mediana es 10 en total (de 7 a 14), frente a 6. Seis es el mínimo posible.')
c('h118_lab (representación)',(g,'el verificador acepta las 7.020 familias y los 10.767 planes; 726 familias revisadas con otro programa'),limite='Contar canales con repetición equivale a un problema dual conocido.')
c('h118_lab (140 episodios)',nota=(g,'mismo orden en 4.000 episodios nuevos: 8,30 rondas con mundos compatibles y 8,68 la regla; sin plan inicial, 8,24'))
c('H118 V2 (lenguajes)',(g,'20 y 23 estados, 39 y 45 símbolos, con programa propio'),limite='Un método clásico (L*) llega a lo mismo con unos 900 sondeos, entre 7 y 9 veces menos.')
c('H118 V2 (caché)',nota=(g,'recalculado desde los datos del autor: 20 de 21, 24,48 y 16,95 %; al repetirlo en este Mac no se confirma: gana 7 y 5 de 21; las cargas de 40.961 entradas y de 32 y 128 MiB solo se han leído'),limite='La ventaja de la carga original no se traslada a este Mac.')
c('H118 V2 (once familias)',(g,'165 costes sin diferencias, con otro programa; el verificador acepta las once tablas y rechaza 77 alteraciones'),quita='; el certificado solo se ha leído',limite='Las familias se eligieron por fallar: no dicen con qué frecuencia falla la regla.')
c('H118 V2 (excepciones)',(g,'falla en 40 de 40, igual; las 60 pequeñas solo se han leído'))
# H121-H130
s='funciones y bits iguales al repetir el programa'
c('h130·H121–H125 (leyes ocultas)',(k,s),limite='En 600 mundos nuevos se confirma: 2.693 funciones con preguntas directas, 2.675 con preguntas sobre efectos y 2.534 al azar, de 3.600.')
c('h130·H124/H125 (preguntas propias)',(k,'2.752 y 183, igual, y el archivo con el efecto de quitarlas es idéntico'))
c('h130·H121–H125 (excepción oculta)',(k,'tablas de resultados idénticas'))
c('h130·H126',(k,'tablas de resultados idénticas'),neu,'Depende de qué se cuente. En 600 mundos nuevos ahorra un 36,7 % de consultas frente a leer una a una y un 7,0 % frente al azar, y empata con las preguntas directas (40,49 y 40,46 por mundo). En posiciones tocadas pierde: 15.787 frente a 3.840.')
c('h130·H130 (vecinos)',(k,'tablas de resultados idénticas'))
c('h130·H130 (campos variados)',(k,'tablas idénticas; el 23-12-2026 se volvieron a sumar las 47.003 lecturas'),limite='Un rival que mide primero la celda que resuelve más cruces ahorra más: 24,22 frente a 20,24 % en campos con un 10 % de activación nuevos.')
c('h130·H130 (ley equivocada)',(k,'tablas idénticas; el 23-12-2026 se volvieron a sumar las 11.118'))
# H116-H125
t='archivos de resultados vueltos a generar, idénticos (40 de 40)'
c('H116 (argumento indivisible)',signo=neu,nota=(h,'demostración releída, correcta para esas cuatro plantillas'),limite='La diferencia está en cómo se trocea la entrada: una de esas plantillas, si recibe las letras separadas, sí las invierte. No es un salto de capacidad.')
c('H117/H118 (editores)',(h,t)); c('H121 (profesor)',(h,t)); c('H122 (corregirse solo)',(h,t))
c('H123 (cierre compacto)',(h,t+'; un comprobador propio acepta los 800 certificados'),des,'Contra un rival clásico de pruebas de autómatas (método H) gasta más: 173.174 frente a 160.506 consultas en 400 mundos nuevos; el rival gana en 268, empata en 132 y no pierde en ninguno. Si el cierre anterior comparte prefijos, el ahorro es del 50,4 %. En otros 1.000 autómatas gasta un 9,0 % más que el método Wp con un aprendiz moderno (TTT), y casi lo mismo que W.',quita='Rival propio: falta comparar con los métodos W y Wp.')
c('H119 (certificado con cota)',nota=(h,'demostración releída, correcta'),limite='Se parece mucho a los métodos W y HSI.')
c('H123 (certificado compacto)',nota=(h,'demostración releída, correcta, también la minimalidad'),limite='Exige historial fiel y una cota verdadera. Con una cota de 6 y programas alterados de hasta 7 estados se escapan 435 de 1.656.')
c('H119 (número de estados)',(h,t))
c('H125 (fallo de registro)',nota=(h,'el archivo de este resultado no lo genera ningún programa entregado, así que los dos fallos no se han podido repetir'))
c('H125 (dos lecturas falsas)',(h,t),limite='Es la cuenta 3L+2 frente a 5L: no depende de los programas.')
c('H125 (guardar el generador)',(h,'5.234 historiales y 1.000 episodios, igual'),limite='En un lote nuevo, con un resumen de comprobación fiable guardado aparte, bastan 87.986 rondas frente a 112.768 del método. Hay que suponer que ese resumen no se daña.')
c('H125 (cota de cancelación)',(h,'demostración releída; con programa propio, 1.327 historias sin errores'),limite='En los casos pequeños probados, el peor historial alcanza la cota.')
c('H124 (traslado local)',(h,t)); c('H124 (memoria no local)',(h,t),limite='Una tabla completa de 64 firmas resuelve las mismas 16.')
# H131-H140, ya reproducidas
c('H132 (qué experimento hacer)',signo=des,limite='Un plan fijo de dos experimentos basta y es el mínimo demostrado. En 200 redes nuevas usa 2 intervenciones y 32 lecturas por red, frente a 3,84 y 46,4 del método.')
c('H133 (coste total)',signo=des,limite='En redes nuevas ahorra un 79,54 %. Sin hacer experimentos, solo leyendo lo dudoso, se ahorra más: 83,22 % en esas mismas redes. En otro lote llega al 84,43 % si además se elige qué trayectoria leer. Si la ley no está en el catálogo, da por buena una falsa entre el 10 y el 100 % de las veces.')
c('H131 (redes)',limite='Los 983.040 aciertos son consecuencia de haber identificado la ley, no pruebas separadas.')

CAM=[]
for v,z in C.items():
    x=R[I['CZ '+v]]; y=dict(x)
    for q,t in z['campos'].items(): y[q]=t
    com=y['Cómo se comprobó']; no=' Hay código en los ZIP recibidos, pero aquí no se ha ejecutado.'
    par=z['rep'] or z['nota']
    if par:
        if z['campos'].get('Resultado'): com=com.replace('todas las cifras de Comparador y Resultado localizadas','todas las cifras publicadas localizadas')
        com=com.replace(no,'')+' Revisión del 23-12-2026 (agentes/%s): %s.'%par
    if z['rep']:
        assert x['Estado']=='documentado',v
        y['Estado']='reproducido'
    y['Cómo se comprobó']=com
    if z['signo']: assert z['signo']!=x['Signo'],v; y['Signo']=z['signo']
    L=x['Límites']
    if z['quita']: assert L.count(z['quita'])==1,(v,L); L=L.replace(z['quita'],'').strip()
    if z['quita'] or z['limite']: y['Límites']=(L.rstrip()+' '+(z['limite'] or '')).strip()
    for q in x:
        if x[q]!=y[q]: CAM.append((x['Versión'],q,x[q],y[q]))
    R[I['CZ '+v]]=y
P=lee(A)
print('filas',len(R),'tocadas',len({q[0] for q in CAM}),'cambios',len(CAM))
for q in('Estado','Signo'): print(q,dict(collections.Counter(x[q] for x in P)),'->',dict(collections.Counter(x[q] for x in R)))
for q in CAM:
    if q[1]=='Signo': print('  signo',q[0],q[2],'->',q[3])
if '--escribe' in sys.argv:
    def w(p,cab,fil):
        with open(p,'w',encoding='utf-8-sig',newline='') as o: s=csv.writer(o,delimiter=';',lineterminator='\r\n'); s.writerow(cab); s.writerows(fil)
    w(F,list(R[0]),[list(x.values()) for x in R]); w(os.path.join(D,'CAMBIOS.csv'),['Versión','Columna','Antes','Después'],CAM); print('escrito')
