"""Coherencia de los tres formatos y con lo recuperado. Uso: python -I -B comprueba.py CARPETA_MATRIZ CARPETA_16 ZIP_TRASPASO   (solo lee)"""
import sys,json,csv,re,collections,zipfile,io
P,A,Zp=sys.argv[1:4];D=json.load(open(P+'/MATRIZ_INTERACCIONES.json',encoding='utf-8'));F=D['filas'];X=D['cruce'];T=open(P+'/MATRIZ_INTERACCIONES.md',encoding='utf-8').read()
V=list(csv.DictReader(open(P+'/MATRIZ_INTERACCIONES.csv',encoding='utf-8-sig',newline=''),delimiter=';'))
K=dict(version='Versión',tipo='Tipo',hallazgo='Hallazgo',hipotesis='Hipótesis',comparador='Comparador',resultado='Resultado',respaldo='Respaldo',estado='Estado',como_se_comprobo='Cómo se comprobó',signo='Signo',limites='Límites')
print('1. celdas JSON distintas del CSV:',sum(a[k]!=b[c] for a,b in zip(F,V) for k,c in K.items())+sum(' | '.join(a['archivos'])!=b['Archivos'] for a,b in zip(F,V))+abs(len(F)-len(V)),'de',len(F)*12)
n=lambda s:re.sub(r'\s+',' ',s).strip();md=[]
for l in T.split('\n'):
    c=[n(x).replace('\\|','|') for x in re.split(r'(?<!\\)\|',l)[1:-1]]
    if len(c)==6 and c[3] in('documentado','reproducido','coherente','pendiente','refutado'):md.append(tuple(c))
esp=collections.Counter((f['version'],n(f['hallazgo']),n(f['resultado']),f['estado'],f['respaldo'].replace('_',' '),f['signo']) for f in F)
print('2. filas del texto que no coinciden con el JSON:',sum((collections.Counter(md)-esp).values()),'de',len(md))
q=n(T).replace('\\|','|');m=0
for tab,ks in(('arrastradas',('cifra','origen','problema','accion')),('contradicciones',('magnitud','explicacion','estado')),('cobertura',('material','rastro')),('evolucion',('idea','trayectoria','desenlace','nota'))):
    for r in X[tab]:
        g=[k for k in ks if n(str(r[k])) not in q];m+=bool(g)
        if g:print('   difiere',tab,list(r.values())[0],g)
print('3. entradas de cruce del JSON distintas del texto:',m)
print('4. experimento 5 marcado como hecho en el JSON:',any('hecho' in e for e in X['experimentos']))
R=json.load(open(A+'/recalculo.json'))['archivos_por_version'];b=[c['version'] for c in X['cobertura'] if c['material']!='paquete' and (R.get(c['version'],[0])[0] or c['version'] in('XXIII','XXIV'))]
print('5. versiones dadas por ausentes o solo texto que ya tienen archivos:',len(b),b)
Z=zipfile.ZipFile(Zp);B='CAMBRA_Traspaso_Claude_2026-12-23/';NL=set(Z.namelist());M=list(csv.DictReader(io.StringIO(Z.read(B+'02_FUENTES/MAPA_ARCHIVOS.csv').decode())))
hay={re.split('[/!]',x['logical_path'])[-1] for x in M if x['status']=='incluido' and B+x['stored_path'] in NL};G=[]
for i,f in enumerate(F[:338]):
    if f['estado']=='reproducido':continue
    for s in re.findall(r'[^.;:]*(?:\.\w+[^.;:]*)*no (?:est[áa]n?|encontrad\w+) en la entrega',f['como_se_comprobo']):
        z=[a for a in re.findall(r'[\w-]+\.(?:py|csv|log|json|cpp|go|npz|npy|bin)\b',s) if a in hay]
        if z:G.append((i,f['version'],z))
print('6. filas sin reproducir por un archivo «que no está» y cuyo nombre sí aparece ya (candidatas):',len(G),G)
print('7. filas de Interacciones por estado:',dict(collections.Counter(f['estado'] for f in F[:338])))
