# Genera casos.csv e INFORME.md. Aborta si un texto citado no esta, literal, en su linea.
import csv,sys,collections
B=sys.argv[1]; D=B+'/agentes/contradicciones/'
L=open(B+'/AUDITORIA_WEIGHTLAB.md',encoding='utf-8').read().split('\n')
V,T,N='datos','texto','no comprobable'
G=[('1. Lo que hay que corregir primero',[
(1302,'No hay ni un solo modelo completo medido entre 2,5 y 3,483 bits','A','Falso. Órbitas 11 midió nueve modelos completos de 7B entre 2,6 y 3,4 bits. A 3,0 bits: PPL 24,26, +16,0 % frente a GPTQ. La propia línea 660 cita tres. Vale solo para Órbitas 12.',V,'grid.csv de Órbitas 11'),
(924,'Nunca se puso a prueba un 7B a 3 bits con un control justo.','A','Sí se probó: Órbitas 11, 3,0 bits, +16,0 % frente al GPTQ oficial. Tampoco es cierto que WL20 sea el único 7B con control externo. Escribir: «a 3 bits se probó y no cumple; a 3,498 bits, WL20 da +3,97 % [−0,15; +8,46]».',V,'grid.csv; verdict20.txt'),
(1235,'La horquilla honesta es del 10 al 19 % en latencia por token','B','Medido en la sección 61: con una conversación no hay diferencia demostrada (192 ms frente a 199) y con 16 sale un 8 % más lenta. Era un cálculo teórico. Afecta también a 1227 y 1237 («responde un 15 % más rápido»): retirarlas como reclamo.',V,'servir.jsonl y sección 61'),
(273,'midiendo error de reconstrucción de pesos','A','No son pesos. El código mide el error de la salida de cada capa con entradas reales (`ref=x@W.T`). Cambiar aquí, en 292 («Error de pesos»), 288, 297 y 932.',V,'WeightLab_CPU_4bit/trial.py, líneas 25 y 38; README_ES'),
(297,'Es la refutación empírica directa','C','La diferencia es +0,10 % [−0,77; +1,00] en 8 ventanas, y 5 de 8 mejoran. No refuta nada: «el error baja y no se detecta cambio de perplejidad». En 932, quitar «empeora».',V,'ppl.txt, c2_historico.txt'),
(626,'La correlación de rangos es **exactamente −1**','C','Solo en el lote A. En el B es −0,6, y con los dos juntos −0,9. Son cinco puntos y casi todas las diferencias caben en el ruido. Cambiar también 935; «invalida de hecho» es excesivo.',V,'windows12.csv'),
(592,'**+1,0045 %**','A','Ese coste se midió con el resto del modelo en 16 bits (19,563 a 19,760). El +0,72 % de WL27 se midió sobre GPTQ. No son la misma prueba: añadirlo a la tabla. Sobre cuerpos comprimidos propios, Órbitas 11 da entre +1,00 y +1,28 %.',V,'WeightLab_11_Orbitas.md, sección 6'),
(920,'medido en una muestra optimista en un factor 1,6 a 2','B','El examen de 102.400 predicciones en inglés da a WL27 +0,41 % [0,35; 0,47], menos que el +0,72 %. El factor no se confirma. Cambiar también 595. «Órbitas 11 ya tenía una cabeza mejor» no está demostrado: nunca se compararon.',V,'analisis_nuevos.txt'),
(691,'**Comprimir las tablas de vocabulario sale casi gratis y el coste está en el cuerpo.**','A','Contradice las secciones 51, 57 y 61. En el 0,5B la tabla a 3 bits cuesta +14,6 % (reparto uniforme) y a 4 bits +4,6 %; en el 7B, la salida a 4 bits sencilla cuesta +3,33 % en inglés. Decir: «puede salir barato con bastantes bits, calibración o buen reparto». Igual en 905.',V,'analisis_grid.md; analisis_nuevos.txt'),
(907,'**El trellis es el mecanismo decisivo**','A','Lo desmienten 568 (el interruptor cambia tres cosas a la vez), 1543 («ninguno domina») y 3140. Sin ese interruptor el rival es un redondeo ingenuo. Igual en 560, 1067 y 1773 («es puro códec»).',V,'analisis_r.txt'),
(1752,'más que el salto entero de 2,5 a 2,75 bits, que son 14,7 MB','D','Al revés: 10,96 es menos que 14,72 (el 74 %).',V,'c3_barrido.txt'),
(2583,'**Por debajo de 3 bits falta sobre todo presupuesto,** no calidad del códec.','B','La sección 67 lo desmiente: a 2 bits y con los mismos bytes, mejorar el códec baja la perplejidad un 52,9 %.',V,'compensacion_05B/analisis.txt'),
(2764,'**El vocabulario por frecuencia sigue siendo candidato a diferenciarse:**','B','La línea 2869 ya cita VBQ (bits por fila según frecuencia) y SoftWater (por sensibilidad). Escribir: «ya publicado; no es una ventaja propia». Ajustar 717, que habla de protección por fila.',T,'líneas 2869 y 2995'),
(3127,'Nada frente a EXL3.','B','Ya hay examen (23 de diciembre, en `exl3_05B/`): NO GANAMOS. A 3 bits la razón de KL es 0,969 [0,953; 0,986] y a 4 bits 1,007 [0,986; 1,029], gastando 2,5–3,3 % más de bytes. Falta como sección nueva; 3087 aún cita el borrador.',V,'exl3_05B/resultados/analisis.txt y verifica.txt'),
]),
('2. Conclusiones anuladas o resueltas después, sin aviso en su sitio',[
(3,'nada de lo que afirma el traspaso sobre WL27 se ha podido comprobar','B','Añadir: «WL27 se recuperó y se comprobó; ver 48 y 61».',T,'48, 61'),
(53,'## 4. El mejor resultado del proyecto','B','F es indistinguible de GPTQ (juntando lotes, −0,85 % [−3,5; +2,1]) y se eligió entre cinco tras ver los resultados. Remitir a 19.5 y 28.6. En 68, cambiar «con mejor perplejidad en un lote».',V,'windows12.csv'),
(99,'No hay ni una sola medición de tokens de salida sobre el banco','B','Era cierto en los paquetes. La campaña local sí la tiene: 73.338 frente a 75.321 en 3.205 preguntas. Igual en 100 («lo único generativo»).',V,'full.jsonl, E.jsonl'),
(150,'No hay llama.cpp instalado','B','Se instaló (sección 34). Toda la sección 8 es una foto antigua: 149 y 152 («sigue en marcha») también caducaron.',T,'545, 1687'),
(271,'El códec propio pierde contra llama.cpp en las seis matrices','B','Es un cuantizador antiguo. Remitir a 1555 y a la sección 57.',T,'1555'),
(495,'no es la misma calidad','B','56 de las 70 pérdidas contienen la respuesta. Remitir a la sección 23; 510 y 944 piden un análisis que ya está hecho.',V,'c4_interacciones.txt'),
(923,'Conserva **46 de 116** aciertos.','B','Con «contiene la respuesta» conserva 825 de 968. Dar las dos cifras.',V,'c4_interacciones.txt (966 con otra normalización)'),
(554,'la métrica del objetivo ni siquiera se puede calcular','B','Calculada en la sección 54: +276,69 %.',V,'campana_4bits/test'),
(1760,'**Ahora mismo ese número es incalculable.**','B','Igual que la anterior; afecta a 1754–1762.',V,'campana_4bits/test'),
(601,'Órbitas 12 nunca bajó de 3,09 bits','B','Corregido en 1302: el modelo completo más pequeño fue de 3,483 bits. También 603.',T,'1302'),
(612,'la cifra de F no se puede leer como avance del método','B','Resuelto en la sección 28: 85 % del salto es el menú. Marcar como hecho el punto 5 de 945.',T,'1283'),
(630,'La hipótesis de cancelación entre capas es falsa','A','Lo falso es que el error conserve su dirección. La compensación entre bloques sí existe y es débil: 24 de 27 fronteras (secciones 36 y 52).',V,'blocks.csv de Órbitas 10'),
(663,'es la prueba más directa de que el criterio de asignación','B','La sección 28.2 mostró que Órbitas 11 no usaba criterio de calidad, sino un orden fijo. No prueba nada sobre criterios.',T,'1264'),
(1208,'**nunca se ha comparado con Q5_K ni con GPTQ int4 en la misma capa y el mismo evaluador**','B','Hecho en la sección 61: empata con Q5_K en inglés (−0,07 % [−0,17; +0,04]) y pierde en cuatro de los otros cinco idiomas. El rival de 4 bits es propio, no GPTQ. Cerrar también 27.6.',V,'analisis_nuevos.txt'),
(1210,'El formato no entra en ningún kernel existente','B','Corregido en 48 y 61: se sirve comprimido en la GPU de Apple, con un programa propio, y ahorra 738 MB. Sigue sin probarse en vLLM. Igual en 1586 y 1590.',V,'servir.jsonl'),
(2056,'**La búsqueda de precedentes no encontró nada','B','Remitir a la sección 49: correcto, pero el segundo candidato queda a 0,00000006 nats y gana el 53 % de los remuestreos. Quitar «Ya está en auditoría» (2058).',T,'2482'),
(2143,'**La parte de 7B no cabe en este Mac.**','B','La campaña completa no cabe. La capa de salida del 7B sí se examinó después (61 y 66). Matizar también 866 y 947.',T,'61, 66, 3089'),
(2142,'**GGUF no se puede evaluar en absoluto**','A','Es cierto para ese banco. La sección 34 lo evaluó convirtiendo los pesos y coincidió al 0,011 %.',T,'1677'),
(2354,'Mientras no aparezca la fuente, la cifra citable es 157.','B','La sección 59 no reproduce ni 157 ni 203. Citable: 18 encargos con cinco rondas y 136 con cincuenta eligiendo encargos.',V,'votos_cifar10h/registro.log'),
(2472,'La diferencia **no es concluyente** con 6 ventanas','B','Resuelto en la 61: la de 4 bits es claramente peor en inglés (+3,33 % frente a +0,41 %).',V,'analisis_nuevos.txt'),
(2510,'Es la idea más prometedora encontrada para esta tabla.','B','La sección 63 la mide en tres idiomas: calibrada solo en inglés, +0,8 % de media; en tres idiomas, −12,9 %. Añadir la condición.',V,'combinado_05B/analisis.txt'),
(2864,'el error es un 37 % menor que con Q5_K','B','Ese Q5_K no estaba calibrado. La sección 64 retiró esa comparación por injusta.',T,'2918–2927'),
(3026,'Un 7,3 % mejor que el GPTQ oficial de 4 bits','B','Solo en WikiText. En Wikipedia, con la misma calibración, sale un 2,2 % peor (sección 70).',V,'textos_nuevos/analisis.txt'),
(3027,'así que ese empate podría volverse derrota','B','Se volvió: 3 bits pierden por 1,90 % calibrando en inglés y por 0,78 % en tres idiomas. Afecta a 3055.',V,'textos_nuevos/analisis_f.txt'),
(3034,'**Pendiente:** la misma comparación en Wikipedia y noticias','B','Hecha: sección 70. También está resuelto «Falta la perplejidad» (3053).',V,'textos_nuevos/analisis_f.txt'),
(3126,'No está separado: ensayo en marcha','B','Ya está: 70.2.',V,'analisis_r.txt'),
]),
('3. Frases que dicen más de lo medido',[
(229,'el óptimo certificado empeora la prueba externa','C','25 aciertos frente a 26 y 28, de 512. Sin intervalo no se puede decir que empeore. Igual en 199, 210 y 933; la 2482 dice que queda «casi igual».',T,'203–208; WeightLab_7_Informe.md'),
(539,'Ningún método de 4 bits cumple el «menos del 2 %» aquí.','C','Solo se midieron dos. Después, compn4 da +1,49 % [0,99; 1,97] en los textos en inglés, comprimiendo solo capas internas como ellos. La media de tres idiomas es +4,54 %. Tampoco está probado que el umbral «solo tenga sentido» en 7B.',V,'textos_nuevos/analisis.txt'),
(597,'**3,988 bits por parámetro, un 31,90 % de ahorro**','C','Es solo tamaño calculado: nadie midió la calidad de esa combinación.',T,'597'),
(652,'**Domina a G en los dos lotes con 13,8 MB menos.**','C','Las diferencias son de 0,2 % y 0,02 % en 8 ventanas por lote. Decir «ocupa menos y no se detecta pérdida». Rebajar 946.',V,'WeightLab_12_Orbitas.md, tabla 23/27'),
(686,'es de tres órdenes de magnitud','C','Pythia-70M: 3.119 veces. Qwen 0,5B: 8 veces. Igual en 948.',T,'683–684'),
(825,'**+3,97 %** sobre el control justo','C','Añadir el intervalo: [−0,15; +8,46]. Omite además lo favorable: ese modelo mejora a AWQ un 9,0 % [4,1; 13,8].',V,'verdict20.txt'),
(831,'Comprimir no puede mejorar un modelo. Es ruido.','C','No es una ley: en una muestra puede bajar. Y el 2,27 % es solo la muestra histórica de 144; en la adicional la diferencia es −0,07 %.',V,'audit19.txt, verdict20.txt'),
(937,'no predicen la calidad final.','C','La evidencia no llega a tanto. En 2633 el error de pesos «ordena casi igual que la perplejidad», y 1885 dice que no queda invalidado. Mejor: «ninguno garantiza la calidad final». El título de 926 dice tres; la tabla, cuatro.',T,'1885, 2633'),
(1002,'**Esto convierte a Interacciones en el resultado más sólido del proyecto**','C','Un modelo de 0,5B, banco de desarrollo, y la referencia es mala: el contexto completo lo confunde. Las secciones 46 y 53 no ven ventaja sobre un filtro sencillo. A favor: la mejora aguanta exigiendo la palabra entera y no es azar.',V,'c4_interacciones.txt'),
(1530,'**se recuperan subiendo los estados del trellis**','C','Solo una parte. 0,125 bits son la escala de cada grupo, que los estados no tocan. A 3 bits, 64 estados mejoraron la perplejidad un 4,3 %.',V,'sección 68'),
(1736,'**1,30 MB repartidos entre los 6 mejores grupos','C','No consta que los seis grupos se eligieran en ventanas distintas de las que los miden. Si fueron las mismas, la cifra está inflada. Decirlo.',N,'no encontré los datos de la sección 35'),
(1811,'**contradice el encuadre acumulativo de toda la literatura**','C','El error acumulado solo baja en 1 frontera: sigue acumulándose. Un modelo y una calibración no contradicen «toda la literatura».',V,'blocks.csv'),
(1821,'hacerlo resulta peor que no corregir','C','Peor en error interno (+14,7 %). En perplejidad, +0,53 % [−0,54; +1,48]: no demostrado.',V,'windows_main.csv'),
(1944,'**El rescate es la única capa que aguanta.**','C','Frente al umbral fijo de la línea 1940 gana 4 y pierde 0: p = 0,125, no demostrado. Los otros contrastes usan otra referencia; decir cuál.',V,'c1_lxix.txt'),
(2084,'**se reproduce exactamente**','C','Lo medido es ±8,03 o ±14,53 puntos; el segundo queda fuera de «6 a 9».',T,'2084'),
(2102,'La cifra que resume todo el problema del proyecto','C','Esas ventanas son para comparar sin emparejar, y el proyecto sí emparejaba (2086). Emparejado hacen falta de 16 a 589. Quitar «la distancia exacta» (2108).',T,'2086, 2114–2119'),
(2129,'**Dos mediciones independientes coinciden**','C','Es la misma suma de los mismos archivos de tokenizador: 0,1860 bits. No es confirmación independiente.',V,'c3_barrido.txt'),
(3129,'a 4 bits, unos dos tercios de la ventaja son de la rotación y los niveles','C','Vale para perplejidad y frente a gptqf4. Frente al original, en el examen de EXL3, quitar la rejilla sube la KL de 0,042 a 0,075: la rejilla sí pesa a 4 bits.',V,'exl3_05B/resultados/analisis.txt'),
]),
('4. Cuentas y rótulos que no cuadran',[
(504,'se penaliza por añadir','D','','' ,''),
(539,'un +20,4 % y un +20,3 %','D','GPTQ es +20,5 % (20,567 / 17,064).',V,'gptq-dev.json'),
(827,'Ninguno baja de 3,5 bits','D','La tabla de encima pone 3,497 y 3,498. Escribir «ninguno baja de 3,49».',V,'audit19.txt, pack de WL20'),
(1355,'**Tu +4 o +5 % a 3 bits ya es alto**','A','Esa cifra es de 3,498 bits (WL20). A 3,0 bits, el 7B medido da +16 % y el 0,5B duplica la perplejidad.',V,'verdict20.txt, grid.csv'),
(1545,'A 4 bits los efectos sueltos suman 56 % y el total es 46 %','D','No sale de la tabla de encima: suma 51,9 % y el producto da 61,5 %. Quitar la conclusión de independencia hasta recuperar los datos.',N,'c5_cuentas.txt'),
(1555,'WL22 está un 4,6 % por detrás de Q4_K','D','Con las cifras de 1490 y 1496 (0,07764 y 0,0740) es 4,9 %.',T,'c5_cuentas.txt'),
(1711,'son los `ffn_down` de los bloques 2 a 23','D','Serían 22, no 21. Probablemente 3 a 23: los tres Q4_K serían los bloques 0 a 2.',N,'no hay GGUF para verificar'),
(1748,'Diez megas y medio de tokenizador','D','Son 10,96: casi once.',V,'c3_barrido.txt'),
(1828,'un cuerpo que está un 39 % por encima de la referencia','D','Frente al GPTQ oficial citado ahí es un 45,4 %. El 39 % es contra otro control. Y el 0,87 % no está demostrado: [−2,07; +0,60].',V,'windows_main.csv'),
(1940,'con +32/−15 a su favor (p = 0,0186)','A','Mezcla dos puertas. La de 3.157 es la lineal: +25/−14, p = 0,11, no demostrado. El +32/−15 es de la de árbol, con 3.151.',V,'c1_lxix.txt'),
(2098,'**Emparejar divide la dispersión entre 9 y 62.**','D','Entre 3,3 y 62: falta la fila de 3 bits de su propia tabla.',T,'2096'),
(2167,'son los dos únicos donde el método pierde','A','La línea 2203 cuenta cuatro derrotas. Además son dos versiones de un mismo ensayo.',T,'2163, 2203'),
(2178,'se compran cinco veces el ruido','D','Cinco veces frente a una lectura simple; frente al par con que se compara, 2,47.',T,'2175–2176'),
(2221,'**es el único que no se ha tocado**','A','La frase siguiente dice que es el régimen de Glasgow, y Glasgow sí se ensayó (2163–2164).',T,'2163'),
(2578,'250 MB','D','La sección 54 usa MiB y el resto MB. En MB: 988, 262, 247 y 154. Igual en la sección 35.',V,'campana_4bits/test'),
(2582,'el códec actual no admite más de 4 bits por peso','A','Las secciones 51 y 57 lo usan a 5 y 6 bits. El límite es del programa de la campaña.',V,'analisis_grid.md'),
(3026,'con un 24 % menos de bytes internos','D','Es un 25,2 %, como dice 3123.',V,'compensacion_05B/analisis.txt'),
]),]
G[3][1][0]=(508,'se penaliza por añadir cuatro palabras','D','Son seis palabras, y así cuadra el F1 de 0,50.',V,'c4_interacciones.txt')
rows=[];o=[]
for t,cs in G:
    o.append('\n## '+t+'\n\n| Línea | Tipo | Dice | Corrección propuesta | Comprobado en |\n|---:|:-:|---|---|---|')
    for l,s,k,c,e,d in sorted(cs,key=lambda x:x[0]) if not t.startswith('1') else cs:
        assert s in L[l-1],(l,s,L[l-1][:300])
        rows.append((l,k,s,c,e,d)); o.append('| %d | %s | %s | %s | %s: %s |'%(l,k,s.replace('**','').replace('|','/').lstrip('# '),c,e,d))
with open(D+'casos.csv','w',newline='',encoding='utf-8') as f:
    w=csv.writer(f); w.writerow('linea tipo texto_actual correccion estado evidencia'.split()); w.writerows(sorted(rows))
print(len(rows),collections.Counter(r[1] for r in rows),collections.Counter(r[4] for r in rows))
open(D+'tablas_casos.md','w',encoding='utf-8').write('\n'.join(o)+'\n')
