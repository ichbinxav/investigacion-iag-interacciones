"""Monta PHI_RECOVERY con lo que hay hoy. No inventa nada: copia archivos, calcula huellas y genera inventario y lista de lo que falta."""
import os, shutil, hashlib, csv, json, re, sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D=R+'/PHI_RECOVERY'; H=os.path.expanduser('~/Downloads'); Z=sys.argv[1]
if os.path.isdir(D): shutil.rmtree(D)      # la crea este mismo programa
for s in ('archivos_originales','codigo_python/IAG-Q_originales','codigo_python/reconstruido_por_ChatGPT','codigo_python/reconstruido_en_esta_revision','resultados_IAG-Q'): os.makedirs(f'{D}/{s}')
INV=[]
def copia(a,b,o): shutil.copyfile(a,f'{D}/{b}'); INV.append((b,o))
for f in ('phi.docx','PHI_Maestro.docx','PHI_Maestro.zip','PHI_RESEARCH.zip'): copia(f'{H}/{f}',f'archivos_originales/{f}','Descargas')
for f in sorted(os.listdir(Z+'/archives')):
    if f!='PHI_Maestro.zip': copia(f'{Z}/archives/{f}',f'archivos_originales/{f}','dentro de PHI_RESEARCH.zip')
copia(f'{Z}/docs/PHI_Maestro.md','archivos_originales/PHI_Maestro.md','dentro de PHI_RESEARCH.zip')
for f in sorted(os.listdir(Z+'/originals')):
    if f.endswith('.py'): copia(f'{Z}/originals/{f}',f'codigo_python/IAG-Q_originales/{f}','programa original de IAG-Q')
    else: copia(f'{Z}/originals/{f}',f'resultados_IAG-Q/{f}','resultado original de IAG-Q')
copia(f'{Z}/reconstructed/bench.py','codigo_python/reconstruido_por_ChatGPT/bench.py','4 experimentos reconstruidos por ChatGPT')
for f in ('run_all.py','run_originals.py','tests/test_bench.py','results/reconstructed.json','coverage.csv','MANIFEST.json','README.md','requirements.txt'): copia(f'{Z}/{f}','codigo_python/reconstruido_por_ChatGPT/'+os.path.basename(f),'dentro de PHI_RESEARCH.zip')
for f in ('HISTORIA_IAG-Q_y_PHI_segun_ChatGPT.md','PLAN_PHI_CORE_segun_ChatGPT.md','VEINTE_PROBLEMAS_segun_ChatGPT.md'): copia(f'{R}/phi/{f}',f,'texto que pegaste')
for d,_,fs in os.walk(R+'/phi'):
    for f in sorted(fs):
        if f.endswith('.py') and f!='monta_recovery.py':
            rel=os.path.relpath(f'{d}/{f}',R+'/phi'); os.makedirs(os.path.dirname(f'{D}/codigo_python/reconstruido_en_esta_revision/{rel}'),exist_ok=True)
            copia(f'{d}/{f}',f'codigo_python/reconstruido_en_esta_revision/{rel}','programa nuestro del 23-12-2026, NO es el original')
# chat
md=open(R+'/phi/CHAT_IAG_y_PHI.md',encoding='utf8').read(); open(D+'/PHI_CHAT_PARCIAL.md','w',encoding='utf8').write(md); INV.append(('PHI_CHAT_PARCIAL.md','texto que pegaste'))
def exps(c):
    o=[]
    for a,b in re.findall(r'IAG-Q(\d+)(?:–Q(\d+))?',c): o+=[f'IAG-Q{n:02d}' for n in range(int(a),int(b or a)+1)]
    if 'I-150 UNIVERSE' in c: o=[f'PHI-{n}' for n in range(150,154)]
    if 'Q13 —' in c: o.append('IAG-Q14')
    if 'Q19 —' in c: o.append('IAG-Q20')
    if c.startswith('## IAG-Q —'): o=['IAG-Q01']
    return o
bl=[]; parte=None
for t in re.split(r'(?m)^(?=#{1,2} )',md):
    if not t.strip(): continue
    c,_,cu=t.partition('\n')
    if c.startswith('# Parte'): parte=c[2:]
    if parte: bl.append(dict(parte=parte,titulo=c.lstrip('# '),experimentos=exps(c),incluye=('todos los mensajes tuyos de Q27 a PHI-149, sin separar' if 'Q26 —' in c else ''),texto=cu.strip()))
json.dump(dict(completo=False,aviso='El texto pegado no marca quien escribe cada linea; por eso no hay campo de autor. Faltan las respuestas de Q27 a Q98 y de PHI-01 a 149. Un tramo del principio viene repetido.',bloques=bl),open(D+'/PHI_CHAT_PARCIAL.json','w',encoding='utf8'),ensure_ascii=False,indent=1); INV.append(('PHI_CHAT_PARCIAL.json','mismo texto, por bloques'))
# estado de PHI. A: cifras reproducidas con receta deducida; B: compatible; C: no se puede comprobar; P: propuesta o sin cifras
T=[(1,2,'P','',''),(3,3,'C','6.360 / 8.007 / 28.259 consultas',''),(4,10,'P','',''),
(11,20,'A','930 estados, 2.790 y 5.580 expansiones (el 34,11 % y el 104,38 % solo son compatibles)','busqueda_circuitos/a1_mapa930.py'),
(21,21,'A','1.396.119 y 26.058 evaluaciones','busqueda_circuitos/a8_confirma21.py'),
(22,26,'A','fórmula 2^(n−r); no hay más cifras','busqueda_circuitos/e2_restricciones.py'),(27,33,'P','',''),
(34,35,'B','200/200 recurrencias: el método funciona','memoria_economia/07_recurrencias.py'),(36,36,'B','120/120 leyes','dinamica/10_varios.py'),(37,40,'P','',''),
(41,42,'B','1.347 a 903 instrucciones; 2.790 y 5.580 sí salen exactas','busqueda_circuitos/a1_mapa930.py'),(43,48,'P','',''),
(49,50,'B','19.188, 38.376 y 25.584 cuadran como 3, 6 y 4 veces 6.396','busqueda_circuitos/a7_tres_modulos.py'),
(51,52,'C','−46,86 % de operaciones, −6,80 % de tiempo','memoria_economia/14_programas_afines.py'),(53,55,'C','11.006 frente a 70.058','memoria_economia/04_orbitas.py'),
(56,58,'B','30.903 frente a 30.300','matematicas/a_certificados.py'),(59,64,'A','2.548 composiciones y coordenadas (las 7.873 firmas, no)','memoria_economia/13_algebra_y_macros.py'),
(65,67,'C','1.119 a 556','memoria_economia/13_algebra_y_macros.py'),(68,70,'C','29.672 a 71.744 (+141,79 %)','memoria_economia/13_algebra_y_macros.py'),(71,73,'B','protección 4:1, +24,75 %','matematicas/f_economia.py'),(74,76,'C','78.408 / 97.977 / 86.289','matematicas/f_economia.py'),
(77,78,'B','111,28 / 60,39 / 58,64 ms','memoria_economia/11_caches.py'),(79,81,'B','322.093 frente a 369.695','memoria_economia/12_criterios_cache.py'),(82,84,'B','4.167.467 a 3.217.644','memoria_economia/10_descarte_criterios.py'),
(85,87,'B','1.024.000 a 2.008 consultas; sumas acumuladas','memoria_economia/08_politicas.py'),(88,91,'C','1.015.333 actualizaciones',''),(92,94,'C','400 / 249 / 221 consultas','memoria_economia/09_certificado.py'),
(95,98,'A','812, 579, 241.920 y 330.504','busqueda_circuitos/b1_gauss.py y b4_semilla_bidir.py'),(99,101,'A','128.904 y 40.824 transiciones','busqueda_circuitos/b3_coincidencia.py'),
(102,103,'C','28.800 a 3.330 (los 9.300 estados sí salen)','busqueda_circuitos/c3_cinco_bits.py'),(104,107,'C','155 cotas mejoradas de 600','busqueda_circuitos/b6_cotas.py'),
(108,110,'A','mapa de 52.277 estados (las 40 distancias, no)','busqueda_circuitos/c1_esferas.py'),(111,113,'C','826.836 a 129.348','busqueda_circuitos/e1_reversibles.py'),
(114,118,'B','2.709.030 a 3.234; 1.656.608 a 5.808','memoria_economia/05_potencias.py'),(119,120,'B','186.065 a 172.831','memoria_economia/05_potencias.py'),(121,123,'B','fórmulas correctas; el coste no se puede comprobar','dinamica/02_discreto.py'),
(124,126,'B','761 leyes, 435 frente a 3.020 (salen 436 y 3.081)','matematicas/b_leyes761.py'),(127,129,'B','60/60 leyes','dinamica/02_discreto.py'),(130,132,'C','4.994 consultas','dinamica/03_automatas.py'),(133,135,'C','14/36 frente a 12/36','refutar_2/r6_varios.py'),
(136,138,'B','error 0,0569 %','dinamica/04_henon_campo.py'),(139,145,'B','Hénon, campo y el 0,349247; el 409 frente a 599 no se puede comprobar','dinamica/04_henon_campo.py y reconstruido/phi140_146.py'),(146,149,'B','1.440 conexiones (salen las 1.440, sin falsas)','reconstruido/phi140_146.py'),
(150,153,'B','19/30 estructuras (salen 74 de 100), avisos 30/30','reconstruido/phi150_153.py')]
N={'A':'Cifra o fórmula principal reproducida','B':'Compatible, no idéntico','C':'No se puede comprobar','P':'Propuesta o sin cifras'}
assert [n for a,b,*_ in T for n in range(a,b+1)]==list(range(1,154))
for *_,p in T:
    for q in re.findall(r'[\w/]+\.py',p): assert os.path.exists(f'{R}/phi/{q}') or os.path.exists(f"{R}/phi/busqueda_circuitos/{q}"),q
cu={k:sum(1 for a,b,e,*_ in T if e==k) for k in N}
rng=lambda a,b:f'{a:02d}' if a==b else f'{a:02d}–{b:02d}'
his=open(R+'/phi/HISTORIA_IAG-Q_y_PHI_segun_ChatGPT.md',encoding='utf8').read(); IT={}
for a,b,t,r in re.findall(r'(?m)^\| (?:PHI-)?(\d+)(?:–(\d+))? +\| ([^|]+?) +\| ([^|]+?) +\|$',his.split('# **PARTE II —')[1].split('# **PARTE XI ')[0]):
    if t.strip().startswith(('168','20.160','9.999','20.158')) or int(a)>153 : continue
    for n in range(int(a),int(b or a)+1): IT.setdefault(n,(t,r))
assert sorted(IT)==list(range(1,154)),[n for n in range(1,154) if n not in IT]
cif=[n for n in range(22,154) if re.search(r'\d',re.sub(r'IAG|PHI-?\d+','',IT[n][1]))]; ncif=len(cif)
def est(n): return next((e,c,p) for a,b,e,c,p in T if a<=n<=b)
with open(D+'/INDICE_PHI_001-153.csv','w',newline='',encoding='utf8') as f:
    w=csv.writer(f); w.writerow(['PHI','tema segun la historia','resultado segun la historia','trae cifra','estado de su bloque','programa nuestro (no es el original)'])
    for n in range(1,154): e,c_,p=est(n); w.writerow([f'PHI-{n:03d}',IT[n][0],IT[n][1],'si' if re.search(r'\d',IT[n][1]) else 'no',N[e],p])
INV.append(('INDICE_PHI_001-153.csv','generado aquí con la historia pegada y esta revisión'))
L=['# Qué falta por recuperar de PHI','','> Estado a 23‑12‑2026, **antes** de poder abrir la conversación con tu cuenta.','',
'## En una línea','','No tengo el programa original de **ninguna** de las 153 iteraciones de PHI. Tengo los 23 programas de IAG‑Q y el resumen de PHI del documento.','',
'## Chat','','| Tramo | Respuestas de ChatGPT | Tus mensajes |','|---|---|---|','| IAG‑Q01 a Q26 | sí | sí |','| IAG‑Q27 a Q98 | **faltan** | sí, sin separar por experimento |','| PHI‑01 a 149 | **faltan**; hay un resumen de una línea | sí, sin separar por experimento |','| PHI‑150 a 153 y el final | sí | sí |','',
'El texto pegado no trae ningún bloque de programa en Python: solo los nombres de los archivos.','',
'## Resumen iteración a iteración','','La historia que pegaste el 23‑12 da una línea por cada PHI del 22 al 153. Es un **resumen** hecho por ChatGPT, no las respuestas originales. Está en `INDICE_PHI_001-153.csv`, junto al estado de cada una.','',f'**Muchas de las 153 no son programas.** La propia historia dice que muchas eran ideas, demostraciones o propuestas. De las 132 que describe una a una, solo {ncif} traen alguna cifra propia.','','## Programas','','| Bloque | Estado |','|---|---|','| IAG‑Q01 a Q30 | 23 archivos. Q20 no es un programa aparte: es la prueba de cambios que va dentro de Q19. Q14 necesita tener a Q13 en la misma carpeta |','| **IAG‑Q28** | **falta**, y existió: el chat nombra `iag_q28.py`. Según la historia, buscaba una «métrica cuadrática oculta» |','| IAG‑Q31 a Q98 | seguramente no hay programas que recuperar: la historia los describe como ideas y una fórmula |','| PHI‑01 a 153 | faltan todos los originales |','',
'## PHI, tramo a tramo','','«Programa» es código **nuestro** hecho en esta revisión; ninguno es el original. Está en `codigo_python/reconstruido_en_esta_revision/`. El documento da las cifras por bloques, así que cuento bloques y no iteraciones.','']
L+=[f'- **{N[k]}:** {cu[k]} bloques' for k in N]+['','| PHI | Estado | Cifra del documento | Programa |','|---|---|---|---|']
L+=[f"| {rng(a,b)} | {N[e]} | {c or '—'} | {('`'+p+'`') if p else '—'} |" for a,b,e,c,p in T]
L+=['','## Ojo con los temas de IAG‑Q en la historia','','La historia agrupa Q01 a Q25 por temas «aproximados», y varios **no** son lo que hacen los programas:','','| | La historia dice | El programa hace |','|---|---|---|','| Q07 a Q12 | álgebra y reducción de observaciones | física cuántica: Hamiltonianos, tiempo de medida, estado GHZ y circuito de Bell |','| Q16 a Q20 | sistemas cuánticos y correlaciones | operación mayoría, 14 clases de funciones equivalentes y reutilizar leyes |','| Q21 y Q22 | circuitos, equivalencias e invariantes | memoria de leyes con comprobación |','| Q23 a Q25 | circuitos, equivalencias e invariantes | elegir entre tres familias de leyes módulo 17 y rechazar las ajenas |','','Vale el programa, no la historia.','','## Cómo se completa','','1. Entrar en ChatGPT con la cuenta que tiene este chat y copiar la conversación entera.','2. Si los archivos ya no se pueden descargar, buscar el código dentro de los mensajes.','3. Lo que no aparezca se queda como «falta». No se rellena con código inventado.','']
open(D+'/INFORME_DE_LO_QUE_FALTA.md','w',encoding='utf8').write('\n'.join(L)); INV.append(('INFORME_DE_LO_QUE_FALTA.md','generado aquí'))
with open(D+'/INVENTARIO.csv','w',newline='',encoding='utf8') as f:
    w=csv.writer(f); w.writerow(['archivo','bytes','sha256','origen'])
    for a,o in INV: b=open(f'{D}/{a}','rb').read(); w.writerow([a,len(b),hashlib.sha256(b).hexdigest(),o])
m={hashlib.sha256(open(f'{Z}/originals/{f}','rb').read()).hexdigest() for f in os.listdir(Z+'/originals')}
print(len(INV),'archivos |',cu,'| bloques del chat',len(bl),'| programas IAG-Q',len(os.listdir(D+'/codigo_python/IAG-Q_originales')),'| nuestros',sum(o.startswith('programa nuestro') for _,o in INV))
