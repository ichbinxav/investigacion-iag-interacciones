"""Solo desarrollo: reglas (a,b) con el presupuesto del núcleo (45 %, delta/3) en 40 particiones; y comparaciones con lo ya guardado del examen."""
from finales import *; import random, collections
ad=B.app('votos'); D,_=B.reparto('votos',ad); pos={c:i for i,c in enumerate(D)}; A=matriz(ad,D); R={ab:corre(Tab(*ab),A) for ab in ((5,5),(4,4),(3,3),(2,5),(2,4),(2,3),(2,2))}
for nom,orden in (('una ventaja',[(5,5),(4,4),(3,3),(2,2)]),('dos ventajas',[(5,5),(4,4),(3,3),(2,5),(2,4),(2,3),(2,2)])):
    z=collections.Counter(); c=[]
    for s in range(40):
        X=list(D); random.Random(s).shuffle(X); i=np.array([pos[x] for x in X[int(.55*len(X)):]]); ok,_=recorre(((ab,R[ab][0][i],R[ab][1][i]) for ab in orden),.01,.05/3); z[ok]+=1; c.append(R[ok][0].mean() if ok else 51.4)
    print(nom,dict(z),'coste medio en desarrollo',round(float(np.mean(c)),3))
# comparaciones emparejadas en el examen con los costes ya guardados (rivales ya medidos antes)
ad=B.app('documentos'); D,E=B.reparto('documentos',ad); h=np.array([sum(ad.R[c]['tok'][j] for j in ad.R[c]['prior']) for c in E],float); u=N.mide(ad,B.regla(5,-1,.37,'enlace'),B.raices(ad,E)); print('umbral enlace',u[0].mean(),u[1].sum(),'histórico',h.mean())
for m in ('D1','D2'):
    g=np.load(os.path.join(AQUI,f'final_{m}_exa.npz'))['g']; print(m,'frente a enlace con umbral',np.round(B.razon(g,u[0]),3),'frente al histórico',np.round(B.razon(g,h),3))
print('Clopper-Pearson 95% en el examen:',{m:round(N.cota(int(np.load(os.path.join(AQUI,f'final_{m}_exa.npz'))['f'].sum()),n,.05),4) for m,n in (('V1',4855),('V2',4855),('D1',1632),('D2',1632),('S1',1632),('S2',1632))})
