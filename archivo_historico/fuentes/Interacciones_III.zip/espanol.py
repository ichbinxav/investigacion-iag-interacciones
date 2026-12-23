"""Generate the Spanish reading guide and pixel frequency map from the certified tables."""
from pathlib import Path
import csv,json
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
p=Path(__file__).parent
for f,fam,pre,style in [('DM','dm-sans','DMSans','400Regular'),('DMB','dm-sans','DMSans','700Bold'),('Lo','lora','Lora','400Regular'),('LoB','lora','Lora','700Bold')]:
    pdfmetrics.registerFont(TTFont(f,str(p/f'fuentes/{fam}/{pre}_{style}.ttf')))
pdfmetrics.registerFontFamily('DM',normal='DM',bold='DMB')
pdfmetrics.registerFontFamily('Lo',normal='Lo',bold='LoB')
D=p/'resultados';a=json.loads((D/'digitos.json').read_text());q=json.loads((D/'comparacion.json').read_text())
freq={int(x['pixel']):int(x['presencias_de_99']) for x in csv.DictReader(open(D/'frecuencias.csv',encoding='utf-8'))}
one=a['41'];core=set(one['core']);needed=set(a['unbudgeted']);opt=set(one['possible'])-core
assert needed<=core and (len(needed),len(core-needed),len(opt))==(13,19,13)
assert len(core)==q['core_size']==32 and q['options']==715 and q['groups']['train+test+cal']['count']==49
W,H=A4;M=43;L=W-2*M
dest=p/'output/pdf';dest.mkdir(parents=True,exist_ok=True)
c=Canvas(str(dest/'Interacciones_III.pdf'),pagesize=A4,invariant=1)
c.setTitle('Qué información es imprescindible · Interacciones III')
c.setAuthor('Nota de investigación con asistencia de IA')
ink='#10333B';body='#233F45';teal='#00786B';green='#168575';pale='#E5F3EE';gold='#EDBE70';cream='#FBF2DD';soft='#ECF0F1';mist='#DCE5E4';white='#FFFFFF';muted='#4D666C'
def box(x,y,w,h,color,r=0):
    c.setFillColor(HexColor(color));c.roundRect(x,H-y-h,w,h,r,fill=1,stroke=0)
def rule(y,x=M,w=L,color=mist):
    box(x,y,w,.85,color)
def txt(x,y,t,font='DM',size=11,color=ink,align='left',maxw=None):
    if maxw: assert pdfmetrics.stringWidth(t,font,size)<=maxw,(t,pdfmetrics.stringWidth(t,font,size))
    c.setFillColor(HexColor(color));c.setFont(font,size)
    {'left':c.drawString,'center':c.drawCentredString,'right':c.drawRightString}[align](x,H-y,t)
def par(x,y,w,t,size=11.4,leading=16.5,col=body,font='DM',maxh=None):
    P=Paragraph(t,ParagraphStyle('p',fontName=font,fontSize=size,textColor=HexColor(col),leading=leading,splitLongWords=False))
    h=P.wrap(w,700)[1]
    if maxh and h>maxh+.1:print('HEIGHT',y,t[:44],h,'>',maxh)
    P.drawOn(c,x,H-y-h);return y+h
def header(pg,title):
    txt(M,34,'INTERACCIONES   /   III', 'DMB',9,teal)
    txt(W-M,34,title.upper()+'     /     21 DIC 2026','DMB',8.4,muted,'right')
    rule(45,color=teal);rule(790)
    txt(M,810,'BORRADOR DE INVESTIGACIÓN     /     SIN REVISIÓN POR PARES','DMB',8.2,muted)
    txt(W-M,810,f'{pg:02}    /    04','DMB',9,teal,'right')
def h(x,y,text,size=16):
    txt(x,y,text,'LoB',size,ink,maxw=W-M-x)
def cap(x,y,text):txt(x,y,text,'DMB',9.4,teal)
def grid(y,columns,data,hi=-1,step=27):
    for j,row in enumerate(data):
        z=y+j*step
        box(M,z,L,step,ink if not j else (pale if j==hi else (soft if j%2 else white)))
        for ii,(x,t) in enumerate(zip(columns,row)):
            txt(M+x,z+step/2+3.4,t,'DMB' if not j or j==hi else 'DM',9.9 if not j else 10.65,white if not j else ink,'left' if not ii else 'right')
    rule(y+step*len(data))
def link(x,y,t,href):
    txt(x,y,t,'DMB',9.3,teal)
    c.linkURL(href,(x,H-y-3,x+pdfmetrics.stringWidth(t,'DMB',9.3),H-y+11),relative=0,thickness=0)
def end():c.showPage()
header(1,'La pregunta')
h(M,93,'¿Qué información',32)
h(M,132,'es imprescindible?',32)
par(M,154,L,'Imagina dos copias idénticas de una foto. Puedes borrar cualquiera de las dos y conservar la imagen. Si borras las dos, la pierdes. Ninguna copia es obligatoria por sí sola, aunque necesitas guardar al menos una.',13.1,18.3,body,maxh=74)
box(M,235,L,102,ink,8)
for i,(v,s1,s2) in enumerate([('41','píxeles hacen falta','como mínimo'),('32','aparecen en todas','las soluciones mínimas'),('99','selecciones distintas','cumplen el objetivo')]):
    x=M+18+i*169
    txt(x,277,v,'LoB',30,gold if i==1 else white)
    txt(x,298,s1,'DMB',10.8,white);txt(x,314,s2,'DM',10.5,white)
    if i:box(x-18,253,.7,65,'#527677')
par(M,347,L,'Resultado del experimento con imágenes de dígitos. El objetivo fue conservar el 95 % de una medida de covarianza entre píxeles. La página siguiente muestra qué mide y qué queda fuera.',10.1,14.4,muted,maxh=44)
h(M,416,'La pregunta cambia al limitar el espacio')
par(M,429,L,'Una pieza es <b>imprescindible</b> si aparece en todas las selecciones que cumplen el objetivo. Un conjunto es <b>suficiente</b> si lo alcanza. Hay que fijar primero el objetivo, el margen de pérdida aceptable y el número máximo de piezas.',maxh=54)
cap(M,506,'SIN LÍMITE DE ESPACIO')
par(M,516,L,'Si siempre puedes ignorar una pieza adicional, basta quitar cada pieza por separado. Cuando el resto falla, cualquier subconjunto del resto también falla. Si el resto cumple, acabas de encontrar una solución que prescinde de ella. Es el criterio clásico del jugador con veto [10].',maxh=70)
cap(M,609,'CON LÍMITE DE ESPACIO')
par(M,619,L,'Si solo caben 15 de 30, que funcionen las otras 29 al quitar una pieza no resuelve la duda. Hay que encontrar 15 que funcionen sin ella, o demostrar que ninguna selección así puede funcionar.',maxh=53)
box(M,690,L,78,cream,6)
par(M+14,701,L-28,'<b>Por qué falla una receta universal.</b> Dos cajas dan cero en todas las entradas binarias probadas. Queda una. Si la primera también da cero, ninguna variable importa. Si la segunda da uno, cambiar cualquier bit de esa entrada altera el resultado. Solo la última prueba permite distinguirlas.',10.7,14.2,ink,maxh=57)
end()

header(2,'La prueba con imágenes')
h(M,89,'El mapa de los 64 píxeles',26)
par(M,105,L,'Usé 1.221 imágenes de dígitos de 8 × 8 píxeles [9]. Para cada par de posiciones medí cuánto variaban juntas. Elevé al cuadrado esas covarianzas e incluí las varianzas de cada posición. El objetivo fue conservar el 95 % de la suma total.',11.6,16.3,maxh=66)
cap(M,191,'APARICIONES EN LAS 99 SELECCIONES MÍNIMAS')
dx=29.3
for i in range(1,65):
    x=M+((i-1)%8)*dx;y=206+((i-1)//8)*dx
    col=ink if i in needed else green if i in core else gold if i in opt else mist
    box(x,y,dx-2,dx-2,col,3)
    txt(x+(dx-2)/2,y+17.6,str(freq[i]),'DMB',10.2,white if i in core else ink,'center')
x=301
for j,(co,title,t) in enumerate([(ink,'13 siempre necesarios','Lo siguen siendo aunque puedas conservar los demás píxeles.'),(green,'19 más al limitar a 41','Junto con los anteriores forman el grupo de 32 obligatorios.'),(gold,'13 intercambiables con límites','Hay que añadir nueve de estos. Funcionan 99 de 715 opciones.'),(mist,'19 ausentes','Ninguno aparece en las selecciones mínimas de esta muestra.')]):
    y=205+j*60
    box(x,y+3,10,10,co,2);txt(x+17,y+12,title,'DMB',10.75,ink,maxw=W-M-x-17)
    par(x+17,y+17,W-M-x-17,t,10.05,13.3,muted,maxh=40)
par(M,452,L,'Cada casilla ocupa la posición del píxel en la imagen. El número indica cuántas veces aparece. Los 32 obligatorios por sí solos conservan el <b>83,72 %</b> de la medida.',10.4,14.1,body,maxh=42)
grid(497,[11,262,388,496],[['Píxeles','Selecciones posibles','Cumplen el 95 %','Obligatorios'],['40','250.649.105.469.666.120','0','Inviable'],['41','146.721.427.591.999.680','99','32'],['42','80.347.448.443.237.920','2.377','28']],2,26)
h(M,633,'¿Qué pasó al cambiar de imágenes?',15.6)
par(M,645,L,'De las 99 selecciones, <b>66</b> alcanzaron el mismo objetivo en otras 360 imágenes y <b>55</b> en un tercer grupo de 216. Las <b>49</b> que pasaron en las tres muestras compartían <b>35</b> píxeles. Las posiciones 12, 13 y 63 se volvieron obligatorias al exigir éxito simultáneo.',11.1,15.4,maxh=62)
box(M,724,L,50,pale,6)
par(M+11,731,L-22,'El 95 % mide la fracción conservada de la suma de covarianzas al cuadrado. La prueba no evaluó reconocimiento de dígitos, parecido visual ni conservación de toda la información.',10.15,13.3,ink,maxh=40)
end()
header(3,'El método')
h(M,89,'Cuándo podemos ahorrar pruebas',24.7)
par(M,104,L,'Supón que cada pieza o grupo de piezas aporta valor solo al conservar todo el grupo. El valor de cada grupo es fijo, no negativo y puede ser desconocido. La puntuación suma las aportaciones de los grupos que se conservan completos.',11.4,16.3,maxh=66)
box(M,179,L,85,pale,6)
par(M+15,191,L-30,'<b>Ejemplo.</b> A aporta 40 puntos y B aporta 35. Juntas aportan otros 25. Si buscas 90 puntos, son obligatorias las dos. En un sistema grande, varias preguntas bien elegidas pueden revelar el valor de grupos que nunca hemos probado por separado.',11.1,15.4,ink,maxh=62)
h(M,298,'Una fórmula para contar las consultas',16.2)
par(M,312,L,'Cada medición es una ecuación sobre los valores desconocidos. Las ecuaciones que se deducen de las demás sobran. El teorema cuenta cuántas ecuaciones independientes faltan para conocer las puntuaciones relevantes. En el peor caso, decidir si una pieza es obligatoria cuesta tanto como recuperar las puntuaciones de todas las selecciones que la omiten.',11.25,15.9,maxh=80)
cap(M,421,'SI GUARDAMOS 5 DE 20 PIEZAS')
par(M,432,L,'Damos por conocidos el valor total de cada tamaño de grupo y el resultado de eliminar una o dos piezas de todas las formas posibles. Cada cifra cuenta consultas adicionales en el peor caso, con puntuaciones exactas, umbral variable y al menos una solución.',10.6,14.4,body,maxh=58)
grid(493,[10,375,495],[['Grupos que pueden aportar valor','Todas las piezas','Una pieza fija'],['Individuales y parejas','0','0'],['Solo tríos','950','950'],['Parejas y tríos','1.120','968'],['Individuales, parejas y tríos','1.139','969'],['Todos los tamaños del 1 al 20','15.503','11.628']],3,24.5)
par(M,654,L,'En la prueba con parejas y tríos, el programa usó 968 consultas para certificar que la pieza 20 era obligatoria. Con 1.120 identificó las tres piezas comunes a las 136 soluciones válidas. Eran la 1, la 2 y la 20. Si solo hay aportaciones individuales y parejas, ya podemos deducirlo todo.',11,15.2,body,maxh=61)
box(M,720,L,57,cream,6)
par(M+12,728,L-24,'<b>Qué cuenta el teorema.</b> Una consulta da la puntuación exacta de una selección. El cálculo posterior puede seguir siendo exponencial. Una medida ruidosa cerca del umbral puede impedir certificar la decisión.',10.1,13.4,ink,maxh=41)
end()
header(4,'Alcance y publicación')
h(M,88,'El mismo objetivo, dos costes',25)
par(M,103,L,'En ambos casos hay 30 piezas, caben 15 y se exige conservar el 95 %. Hay 155.117.520 selecciones de ese tamaño. La estructura de las interacciones cambia lo que se puede garantizar.',11.65,16.2,maxh=49)
for j,(v,sub,t,co) in enumerate([('434','consultas en el ejemplo diseñado','Con aportaciones individuales y por parejas, y totales por orden conocidos, bastaron siete nodos de búsqueda para identificar las piezas 4, 13 y 26.',pale),('77.558.759','consultas como mínimo en casos difíciles','La demostración permite grupos de hasta 29 piezas. El límite se mantiene incluso al conocer los totales y todas las eliminaciones de una y dos piezas.',cream)]):
    x=M+j*(L+12)/2;w=(L-12)/2
    box(x,172,w,157,co,6);txt(x+13,211,v,'LoB',23,ink)
    par(x+13,219,w-26,'<b>'+sub+'</b>',9.9,13,ink,maxh=26)
    par(x+13,248,w-26,t,10.05,13.4,body,maxh=68)
h(M,360,'Qué se ha comprobado',16.2)
par(M,374,L,'Las fórmulas coincidieron con el rango de matrices de enteros en <b>13.842 configuraciones</b>. Las dos implementaciones coincidieron con la enumeración completa en 138 y 224 pruebas pequeñas, respectivamente. En los dígitos, un segundo programa comprobó que las 242 ramas finales para 41 píxeles cubrían todas las opciones sin solaparse y verificó cada selección aceptada.',11.1,15.6,maxh=79)
h(M,486,'¿Hay material para publicar?',17.2)
par(M,499,L,'<b>Sí, como candidato a nota teórica.</b> Ya existen resultados sobre el jugador con veto, la reconstrucción de interacciones y los límites basados en el rango de matrices [3–6, 10]. Aksoy y colaboradores estudian un problema cercano de optimización. Para ese artículo pude contrastar el resumen y las descripciones del teorema 5.1.',11.1,15.4,maxh=78)
par(M,590,L,'<b>El posible aporte</b> es la fórmula exacta para decidir si una pieza concreta aparece en toda solución aceptable, incluso cuando faltan ciertos tamaños de interacción y ya se conocen todas las puntuaciones de algunos tamaños de selección. La prioridad sigue abierta. Conviene revisar esa diferencia con un especialista antes de enviar el manuscrito.',11.1,15.4,maxh=79)
rule(686)
cap(M,705,'LECTURAS Y MATERIALES')
link(M,723,'[3] Venkitesh','https://arxiv.org/abs/2111.06993')
link(M+89,723,'[4] Bshouty y Mazzawi','https://arxiv.org/abs/1001.0405')
link(M+214,723,'[5] Graur et al.','https://arxiv.org/abs/1911.06889')
link(M+304,723,'[6] Aksoy et al.','https://arxiv.org/abs/2610.17581')
link(M+394,723,'[9] UCI Digits','https://doi.org/10.24432/C50P49')
link(M,741,'[10] Juegos simples','https://homepages.cwi.nl/~apt/coop/simple.pdf')
txt(M+110,741,'La numeración corresponde a la bibliografía de Budgeted_Necessity.pdf.','DM',9.4,muted)
txt(M,762,'Interacciones_III.zip incluye los datos derivados, las pruebas, el código y los certificados.','DM',9.7,muted)
end()
c.save()
