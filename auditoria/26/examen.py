"""Auditoria 26. Una sola pasada sobre las 7.000 imagenes que no se usaron para elegir nada en esta auditoria. 40 ordenes nuevos.
Pregunta: ¿cuantos votos fijos por imagen hacen falta para IGUALAR la calidad de cada regla? Referencia dentro = panel entero (contiene los votos de la regla);
fuera = ganador de los votos 26 a 50, que la regla no ve; oficial = etiqueta de CIFAR-10. Intervalos: 1.000 remuestreos de imagenes. Uso: examen.py votos.npz examen"""
import os,sys,numpy as np;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from parada import *
REG={'ventaja 3, uno a uno, tope 20':(range(1,21),(3,)*19+(0,)),'4 tandas (4,7,12,20), ventaja 4':((4,7,12,20),(4,4,4,0)),'nueva (4,6,10,15,20), ventajas 4,4,5,3':((4,6,10,15,20),(4,4,5,3,0))}
n=len(EX);r=np.arange(n);K=range(3,26);X={k:np.zeros((4,n)) for k in list(REG)+list(K)+['probabilidad H1, 5']};enc={k:[] for k in REG};S=range(500,540)
for s in S:
    pos=np.random.default_rng(s).permutation(NP);M=L[np.lexsort((pos[A],I))][ini[:,None]+np.arange(50)][EX]
    F=np.stack([(M[:,25:]==c).sum(1) for c in range(10)],1);v,g=traza_vent(M[:,:25])
    def pon(k,nv,h): X[k]+=np.stack([np.zeros(n)+nv,P[EX,h]!=mx[EX],F[r,h]!=F.max(1),h!=ver[EX]])/len(S)
    for k in K: pon(k,k,g[k-1])
    for k,(pt,u) in REG.items():
        pt=np.array(pt);ok=v[pt-1]>=np.array(u)[:,None];nv=pt[ok.argmax(0)];pon(k,nv,g[nv-1,r]);ant=0;e=0
        for p in pt: e+=(p-ant)*np.ceil((nv>=p).sum()/200);ant=p
        enc[k].append(e)
    pon('probabilidad H1, 5',*para(*traza_prob(M[:,:20],em(M[:,:4],1)),5,(4,7,12,20)))
def igual(q,w): # votos fijos que dan el mismo fallo, interpolando sobre la envolvente decreciente
    y=np.minimum.accumulate([X[k][q]@w for k in K]);x=X_[q]@w
    return np.nan if x<y[-1] else np.interp(-x,-y,list(K))
g=np.random.default_rng(3);W=[np.ones(n)/n]+[g.multinomial(n,np.ones(n)/n)/n for _ in range(1000)]
for k in list(REG)+['probabilidad H1, 5']:
    X_=X[k];print('\n'+k,'| votos por imagen %.2f'%X_[0].mean(),'| encargos de 200 para 7.000 imagenes %.0f'%np.mean(enc[k]) if k in enc else '')
    for q,nom in ((1,'dentro'),(2,'fuera'),(3,'oficial')):
        a=[igual(q,w) for w in W];h=[100*(1-(X_[0]@w)/e) for w,e in zip(W,a)];ci=np.nanpercentile(h[1:],[2.5,97.5])
        print('  %-8s falla %.2f %% | igualan %.1f votos fijos | ahorro a igual calidad %.1f %% (%.1f a %.1f); remuestreos fuera de rango %d'%(nom,100*X_[q].mean(),a[0],h[0],*ci,np.isnan(a[1:]).sum()))
a,b=(X[k] for k in list(REG)[1:]);print('\nnueva menos 4 tandas:');
for q,nom in ((0,'votos'),(1,'dentro %'),(2,'fuera %'),(3,'oficial %')):
    d=(b[q]-a[q])*(1 if q==0 else 100);print('  ',nom,'%.3f (%.3f a %.3f)'%(d.mean(),*np.percentile([d@w for w in W[1:]],[2.5,97.5])))
print('\nfijos:',{k:[round(100*X[k][q].mean(),2) for q in (1,2,3)] for k in (5,9,11,13,15,18,20,25)})
