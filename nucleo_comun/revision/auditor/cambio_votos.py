# Criterio 5 en votos, recuento de avisos; rápido: precalcula coste y fallo por imagen (misma regla ventaja 3) y copia la apuesta del Ejecutor
import os,random,numpy as np
B=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import hashlib
z=np.load(B+'/datos/votos.npz'); V=np.split(z['voto'],np.cumsum(z['n'])[:-1])
E=[i for i in range(10000) if int(hashlib.sha256(f'nucleo-comun-20261223-img:{i}'.encode()).hexdigest(),16)%2]
f={};c={}
for i in E:
    k=[0]*10
    for t,x in enumerate(V[i],1):
        k[x]+=1; o=sorted(k)
        if o[-1]-o[-2]>=3: break
    b=np.bincount(V[i],minlength=10); f[i]=float(b[k.index(max(k))]!=b.max()); c[i]=t
dif=[i for i in E if np.bincount(V[i],minlength=10).max()/len(V[i])<.9]
r=.01; print('difíciles',len(dif),'riesgo en difíciles',np.mean([f[i] for i in dif]),'riesgo normal',np.mean([f[i] for i in E]))
def corre(orden,g,aud,W): 
    n=0
    for i in orden:
        n+=1
        if g.random()<aud:
            W[:]=[w*(1+b*(f[i]-r)) for w,b in zip(W,[q/r for q in(.1,.2,.4,.7)])]
            if sum(W)/4>=20: return n,True
    return n,False
for aud in (.05,.2,1.0):
    avis=0;L=[];falsas=0
    for s in range(200):
        g=random.Random(5000+s); o=E[:]; g.shuffle(o); W=[1.]*4; falsas+=corre(o,g,aud,[1.]*4)[1]
        a=corre(o[:len(o)//2],g,aud,W)
        if a[1]: continue
        n,ok=corre((g.choice(dif) for _ in range(5000)),g,aud,W); avis+=ok; L.append(n)
    print('auditoría',aud,'avisa en 5000 casos difíciles:',avis,'de',len(L),'mediana',np.median(L),'falsas en orden completo',falsas,'de 200','sobrecoste',aud*(np.mean([len(V[i]) for i in E])-np.mean([c[i] for i in E]))/np.mean([c[i] for i in E]))
