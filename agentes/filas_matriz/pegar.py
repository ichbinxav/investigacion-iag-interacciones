"""Anade las 199 filas corregidas de Cognition Zero a la matriz. Uso: python -I pegar.py CARPETA_RAIZ
Parte siempre de la copia de matriz_anterior/, asi que repetirlo no duplica nada."""
import csv,json,os,sys,shutil,hashlib,collections,io
R=sys.argv[1]; D=f'{R}/agentes/filas_matriz'; P=f'{D}/matriz_anterior'; os.makedirs(P,exist_ok=True)
E={'csv':'be796cd5bb6bf48e5c97a4cce6479c88effa7401e43f12461366b6dfd56c0a19','json':'40a47f3e571ff3e78734f75108ff095a442e3fbe7ea9f05d7252bcdcc1a165ac','md':'ef3a6daf8f21844562a8b2d65e2f728115579856427bcaddb9f0bc90f3c8a96e'}
for x,h in E.items():
    q=f'{P}/MATRIZ_INTERACCIONES.{x}'
    if not os.path.exists(q): shutil.copy2(f'{R}/MATRIZ_INTERACCIONES.{x}',q)
    assert hashlib.sha256(open(q,'rb').read()).hexdigest()==h,x
lee=lambda b:list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'),newline=''),delimiter=';'))
vb=open(f'{P}/MATRIZ_INTERACCIONES.csv','rb').read(); nb=open(f'{D}/FILAS_COGNITION_ZERO.csv','rb').read()
V,N=lee(vb),lee(nb); assert len(V)==338 and len(N)==199 and list(V[0])==list(N[0])
# CSV: los bytes antiguos quedan intactos y las filas nuevas van al final
cuerpo=nb.split(b'\r\n',1)[1]
open(f'{R}/MATRIZ_INTERACCIONES.csv','wb').write(vb+(b'' if vb.endswith(b'\n') else b'\r\n')+cuerpo)
# JSON
K={'Versión':'version','División':'division','Tipo':'tipo','Hallazgo':'hallazgo','Hipótesis':'hipotesis','Comparador':'comparador','Resultado':'resultado','Archivos':'archivos','Respaldo':'respaldo','Estado':'estado','Cómo se comprobó':'como_se_comprobo','Signo':'signo','Límites':'limites'}
DV={'1. IA':'ia','2. Imagen y fotónica':'imagen','4. Sensores y telemetría':'sensores','Fundamentos comunes':'fundamentos'}
J=json.load(open(f'{P}/MATRIZ_INTERACCIONES.json',encoding='utf-8')); assert set(J['filas'][0])==set(K.values()),set(J['filas'][0])^set(K.values())
for x in N:
    y={K[k]:v for k,v in x.items()}; y['division']=DV[x['División']]; y['archivos']=x['Archivos'].split(' | '); J['filas'].append(y)
json.dump(J,open(f'{R}/MATRIZ_INTERACCIONES.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
# Texto
T=open(f'{P}/MATRIZ_INTERACCIONES.md',encoding='utf-8').read()
cu=lambda k,f=N:collections.Counter(x[k] for x in f)
def una(a,b):
    global T
    assert T.count(a)==1,(T.count(a),a[:60]); T=T.replace(a,b)
es,si=cu('Estado'),cu('Signo')
una('# Matriz de Interacciones I–LXVII\n','# Matriz de Interacciones I–LXVII y Cognition Zero\n')
una('**338 resultados.** Leídos por rangos',f'**Actualizada el 23 de diciembre de 2026:** ahora tiene {len(V)+len(N)} resultados, {len(V)} de Interacciones y {len(N)} de [Cognition Zero](#cognition-zero-h1h140). Las cifras de este apartado y del siguiente son solo de Interacciones y no han cambiado.\n\n**338 resultados de Interacciones.** Leídos por rangos')
m=lambda s:s.replace('|','\\|').replace('\n',' ')
o=['## Cognition Zero (H1–H140)','',
 f'{len(N)} resultados de otro proyecto. Se cuentan aparte para no mezclar sus cifras con las de Interacciones. En el CSV y el JSON van al final y su versión empieza por «CZ».','',
 '**Cómo leerlos.** Casi todo son simulaciones o demostraciones con problemas creados por el propio proyecto. «Reproducido» significa que se volvió a ejecutar y salió la cifra principal, no que sirva fuera de ese banco. Varias mejoras publicadas desaparecen con un rival más fuerte; ese rival está en la columna Límites del CSV.','',
 '| División | Filas | Reproducidas | Favorables | Desfavorables | Neutrales |','|---|---:|---:|---:|---:|---:|']
for d in sorted(DV):
    f=[x for x in N if x['División']==d]; s=cu('Signo',f)
    o.append(f"| {d} | {len(f)} | {cu('Estado',f)['reproducido']} | {s['favorable']} | {s['desfavorable']} | {s['neutral']} |")
o.append(f"| **Total** | **{len(N)}** | **{es['reproducido']}** | **{si['favorable']}** | **{si['desfavorable']}** | **{si['neutral']}** |")
o+=['',f"Las {es['documentado']} restantes solo se han leído o se han repetido en parte. Cada cambio respecto a la primera versión está en [CAMBIOS.csv](agentes/filas_matriz/CAMBIOS.csv), con la [regla usada](agentes/filas_matriz/REGLA_CORRECCION.md). Los choques entre documentos están en [CONTRADICCIONES.csv](agentes/filas_matriz/CONTRADICCIONES.csv).",'']
for d in sorted(DV):
    o+=[f'### Cognition Zero · {d}','','| Versión | Resultado | Cifra | Estado | Respaldo | Signo |','|---|---|---|---|---|---|']
    o+=['| '+' | '.join(m(x[k]) for k in('Versión','Hallazgo','Resultado','Estado','Respaldo','Signo'))+' |' for x in N if x['División']==d]+['']
una('## Primer experimento decisivo de cada división\n','\n'.join(o)+'\n## Primer experimento decisivo de cada división\n')
open(f'{R}/MATRIZ_INTERACCIONES.md','w',encoding='utf-8').write(T)
print(len(V)+len(N),dict(es),dict(si))
