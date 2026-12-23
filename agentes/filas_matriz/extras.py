"""Contradicciones, repetidos del Traspaso sin fila nueva y cobertura H1-H140. Cada cifra citada se busca en la linea indicada."""
import sys,csv,re,zipfile,os
B=sys.argv[1];D=B+'/agentes/filas_matriz';C=B+'/cognition_zero/';W=os.path.expanduser('~')+'/Downloads/'
R=lambda p:open(p,encoding='utf-8').read().split('\n')
S={'T':R(C+'COGNITION_ZERO_Traspaso_Maestro.md'),'E':R(C+'chats/existencia_de_la_IAG.txt'),'P':R(C+'chats/teoria_de_probabilidades_H121_H140.txt'),'I':R(W+'COGNITION_ZERO_H140_Informe.md'),
'V':zipfile.ZipFile(W+'COGNITION_ZERO_H118_V2.zip').read('COGNITION_ZERO_H118_V2/README.md').decode().split('\n'),'C':R(C+'cognition_01/RESULTADO.md'),'M':['']+R(B+'/MATRIZ_INTERACCIONES.csv')[1:]}
NOM={'T':'Traspaso','E':'chat Existencia de la IAG','P':'chat Teoría de probabilidades','I':'informe H140','V':'README de H118 V2','C':'cognition_01/RESULTADO.md','M':'MATRIZ_INTERACCIONES.csv'}
def ver(ref):
    k,l,t=ref[0],ref[1:].split(':',1)[0],ref.split(':',1)[1];a,*b=map(int,l.split('-'));z='\n'.join(S[k][a-1:(b or [a])[0]])
    for x in t.split('~'):assert x in z,(ref,x)
    return f"{NOM[k]}, línea {l}"
G=[ # gravedad, que choca, lado A, lado B, como queda
('contradicción','COGNITION-01: el híbrido con memoria se presenta como mejora (519 frente a 435), pero una búsqueda bidireccional sin memoria acierta 1.388.','T202:435 a 519','C1-29:1.388','Fila «CZ h01 COGNITION-01 (fragmentos)» marcada desfavorable.'),
('contradicción','H50: el mismo chat da 6.240 consultas coincidentes y luego lo corrige a 5.280.','E4670-4743:6.240','E4836:5.280~6.240','La fila usa 5.280.'),
('sin resolver','H37–H47: la búsqueda conjunta con caché figura con 12.530 composiciones para los 11 últimos problemas y también para los 50.','E4211-4236:12.530','E4237-4254:12.530','Una de las dos etiquetas parece errónea; el código no está en los ZIP recibidos. El signo no cambia: gana la caché.'),
('omisión','H118 V2: el chat anuncia que supera a la caché completa y reconoce que un especialista es más rápido; no dice que en otra carga pierde un 92,66 % (0 de 9).','E5748-5820:67,99','V104-111:−92,66~Ganó al agente en las cuatro cargas','Fila marcada desfavorable.'),
('omisión','H118_lab: el chat da un −31,61 % frente a construir la tabla; el Traspaso añade que con la tabla ya caliente la fórmula pierde (4,598 frente a 2,324 ms).','E5702-5703:31,61','T932-935:2,324~4,598','Los dos datos están en la fila.'),
('omisión','H140: el chat da 79,60 % sin explicar la cuenta; las fases que publica no bastan para reproducirlo. El informe trae la columna que falta (28.204 frente a 138.240).','P486-511:79,60','I49-57:28.204~138.240','Aclarado: la cifra es correcta.'),
('omisión','Traspaso, XXX: da 90.038 frente a 119.950 a favor de la comprobación cruzada, pero no cuenta que con dos fallos persistentes gana la doble lectura (matriz, línea 152).','T1069:90.038~119.950','M152:63.573~60.022','La matriz es más completa: no tocarla.'),
('omisión','Traspaso, LV: da 97,44 frente a 151,91; la matriz (línea 235) añade que una división sencilla con el mismo certificado gasta 97,14.','T1081:97,44~151,91','M235:97,14','La ventaja del 35,86 % no es del método propio.'),
('omisión','Traspaso, 1.600 casos: «57,4 % en la cascada» es la variante conservadora (919 aciertos), que gasta un 18,71 % más. La cascada principal acertó 1.264, el 79,0 %.','T1804:57,4 %','M54:1.264','Ver también la línea 56 de la matriz (919 aciertos, +18,71 %).'),
('desfase','Traspaso, fórmula de ventanas: la da por documentada para anchos de 3 a 10; la matriz (línea 315) ya llega a 11.','T1061:anchos de 3 a 10','M315:ancho 11','Vale la matriz.'),
('desfase','Rondas falsas: la frase «abierto para f ≥ 3» quedó superada por la fórmula general.','T1085:abierto para f ≥ 3','T1098-1143:575','Lo reconoce el propio Traspaso.'),
('numeración','El mismo número nombra cosas distintas: H31, H38, H45, H49, H72, H75, H110, H117 y H118 cambian de significado según la rama.','T231:(n-k)!','T122:H31' if False else 'T122:| 31 |','Citar siempre rama y número; así están las filas.'),
]
Q=[ # repetidos: secciones del Traspaso ya recogidas en la matriz
('XXX: 59.975, 62.305, 53.830 y 90.038 consultas','T1069:59.975~62.305~53.830~90.038','M151:59.975~62.305~53.830~90.038'),
('XXX: 76.956 escenarios con una vía averiada','T1069:76.956','M150:76.956'),
('XXX: fórmula del exceso para anchos de 3 a 10','T1061:anchos de 3 a 10','M312:anchos de 3 a 10'),
('LII: cota con distribución Beta','T1073-1079:Beta','M116:Beta'),
('LV: 97,44 frente a 151,91','T1081:97,44~151,91','M235:97,44~151,91'),
('LXII: 99,53 % de evidencia en 5.076 preguntas','T1804:99,53~5.076','M38:99,53~5.076'),
('LXII: 50,80 % menos de tokens','T1804:50,80','M40:50,80'),
('LXII: 42,55 % menos de CPU','T1804:42,55','M51:42,55'),
('LXIII: prompt corto 88,0 % y largo 57,0 % (1.408 y 912 de 1.600)','T1804:57,0~88,0','M53:1.408~912'),
]
def esc(n,cab,f):
    with open(D+'/'+n,'w',encoding='utf-8-sig',newline='') as h:
        w=csv.writer(h,delimiter=';',lineterminator='\r\n');w.writerow(cab);w.writerows(f)
esc('CONTRADICCIONES.csv',['Tipo','Qué pasa','Dónde A','Dónde B','Cómo queda'],[(t,q,ver(a),ver(b),z) for t,q,a,b,z in G])
esc('REPETIDOS_DEL_TRASPASO.csv',['Resultado ya recogido','Traspaso','Matriz'],[(q,ver(a),ver(b)) for q,a,b in Q])
F=list(csv.DictReader(open(D+'/FILAS_COGNITION_ZERO.csv',encoding='utf-8-sig'),delimiter=';'))
cub={}
for x in F:
    v=re.sub(r'^CZ (h\d+(_lab)?)[ ·]?','',x['Versión'])
    if x['Versión'].startswith('CZ h01'):continue
    if x['Versión'].startswith('CZ h120'):v='H111–H120'
    if x['Versión'].startswith('CZ h118_lab'):v='H118'
    v=v.replace('H118 V2','H118')
    if x['Versión']=='CZ h110 (grupos estables)':v='H101–H108'
    for a,b in re.findall(r'H(\d+)(?:–H(\d+))?',v):
        for n in range(int(a),int(b or a)+1):cub.setdefault(n,[]).append(x['Versión'])
falta=[n for n in range(1,141) if n not in cub]
MOT={140:'reproducción y alcance del paquete, sin resultado propio',4:'mismo ensayo que H1',7:'mismo ensayo que H2',18:'repite las tres equivalencias de H13',
21:'fórmula de objetivo, sin medida ni demostración',22:'garantía condicionada, sin prueba propia',23:'propuesta sin cifra',25:'propuesta sin cifra',26:'definición, sin resultado',27:'propuesta sin cifra',28:'propuesta sin cifra',35:'esquema, sin resultado',36:'propuesta sin cifra',48:'meta declarada abierta',51:'fórmula de objetivo, sin medida',55:'propuesta sin cifra propia',57:'clasificación de pruebas, sin resultado',58:'propuesta sin cifra propia',60:'definición de crecimiento, sin medida propia'}
print('sin fila',falta,'| sin motivo',[n for n in falta if n not in MOT],'| motivo sobrante',[n for n in MOT if n not in falta])
esc('HIPOTESIS_SIN_FILA.csv',['Hipótesis','Por qué no tiene fila'],[(f'H{n}',MOT.get(n,'')) for n in falta])
print(len(G),'choques',len(Q),'repetidos',len(falta),'sin fila')
