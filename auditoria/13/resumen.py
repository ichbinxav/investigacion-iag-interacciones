"""Uso: resumen.py CARPETA_JSON SALIDA"""
import sys,json,glob,math
import numpy as np
D,sal=sys.argv[1:3];g=np.random.default_rng(13);o={}
def ic(d):
    d=np.array(d,float);b=d[g.integers(0,len(d),(10000,len(d)))].mean(1);return [round(float(x),1) for x in(d.mean(),*np.percentile(b,[2.5,97.5]))]
for f in('stable','exception','pair','mixture','drift','unstructured','cambia10'):
    R=[json.load(open(p))[f] for p in sorted(glob.glob(f'{D}/bx_{f}_*.json'),key=lambda p:int(p.rsplit('_',1)[1][:-5]))]
    T={k:{w:sum((r[k][w] for r in R),[]) for w in('total','final')} for k in R[0]}
    o[f]=dict(n=len(T['olvida']['total']),medias={k:[round(float(np.mean(v['total'])),1),round(float(np.mean(v['final'])),1),max(r[k]['peor'] for r in R)] for k,v in T.items()})
    for m in('olvida','olvida congelado'):
        for r in('h110','hibrido','hibrido+escribe','lindstrom'):o[f][f'{m} - {r} (total)']=ic(np.subtract(T[m]['total'],T[r]['total']))
    print(f,o[f]['n'],o[f]['medias']);print('   ',{k:v for k,v in o[f].items() if k.startswith('olvida - ')},o[f]['olvida congelado - hibrido (total)'])
def W(k,n):
    z=1.96;p=k/n;d=1+z*z/n;c=p+z*z/2/n;h=z*math.sqrt(p*(1-p)/n+z*z/4/n/n);return [round(100*(c-h)/d,1),round(100*(c+h)/d,1)]
for b in('D3','D1','0'):
    R=sum((json.load(open(p)) for p in sorted(glob.glob(f'{D}/cx_{b}*.json'))),[]);o['H115 '+b]={}
    for m in('original','profundo'):
        z=[r[m] for r in R];c=sum(x['cert'] for x in z);o['H115 '+b][m]=dict(n=len(z),entrega=sum(x['entrega'] for x in z),cert=c,ic95=W(c,len(z)),falsos=sum(x['entrega'] and not x['cert'] for x in z),aciertos=sum(x['ok'] for x in z),preguntas=round(np.mean([x['preg'] for x in z]),1),pasos=round(np.mean([x['pasos'] for x in z])))
    o['H115 '+b]['dif_preguntas']=ic([r['profundo']['preg']-r['original']['preg'] for r in R]);print(b,o['H115 '+b])
json.dump(o,open(sal,'w'),indent=1)
