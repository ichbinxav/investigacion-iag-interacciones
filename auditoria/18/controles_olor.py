"""Interacciones I: controles que faltaban para 'los angulos no caben en un espacio' y para la recta ganadora.
Uso: python controles_olor.py COPIA_DE_Interacciones"""
import sys,json,csv,numpy as np
sys.path.insert(0,sys.argv[1])
import analisis as A
P,g=A.groups_ma();m=np.array([np.mean([z[2:] for z in v],axis=0) for v in g]);c=A.cosine(m);sets,E=A.complete(P)
print('coseno medio',c.mean(),'dt',c.std())
f=lambda c:{k:(v['imposibles'],v['total']) for k,v in A.audit(c,sets,E).items()}
print('real',f(c));print('todas las parejas con el coseno medio',f(np.full(len(c),c.mean())))
rng=np.random.default_rng(18);print('cosenos barajados entre parejas, media de 200',np.mean([[v[0] for v in f(rng.permutation(c)).values()] for _ in range(200)],axis=0))
s=json.load(open(sys.argv[1]+'/resultados/resumen.json'))
for k,v in s['predicciones'].items():print(k,v)
print('retest',s['retest_rmse'])
r=list(csv.DictReader(open(sys.argv[1]+'/resultados/predicciones_ma.csv')))
y=np.array([float(a['IAB']) for a in r]);q={k:(np.array([float(a[k]) for a in r])-y)**2 for k in s['predicciones']}
ing=sorted({i for a in r for i in(a['A'],a['B'])});ix={x:i for i,x in enumerate(ing)};a=np.array([[ix[z['A']],ix[z['B']]] for z in r])
for rival in ['maximo','VEC','norma_p','recta_media']:   # remuestreo por ingrediente, no por pareja
    o=[]
    for _ in range(4000):
        n=np.bincount(rng.integers(0,72,72),minlength=72);w=n[a[:,0]]*n[a[:,1]];o.append(np.sqrt((w*q['recta_media_diferencia']).sum()/w.sum())-np.sqrt((w*q[rival]).sum()/w.sum()))
    print('RMSE recta_media_diferencia -',rival,'(2,5 / 50 / 97,5 %)',np.quantile(o,[.025,.5,.975]).round(4))
