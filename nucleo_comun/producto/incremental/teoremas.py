# Comprueba los teoremas 1 y 2 en casos pequenos
import numpy as np, json, math
g=np.random.default_rng(5)
# T2, una dimension: perezoso contra el recubrimiento optimo clarividente (bolas encogidas)
viol=0; peor={}
for it in range(3000):
    N=60; pts=np.unique(g.integers(0,2000,N)); N=len(pts)
    ceros=g.integers(0,2000,g.integers(1,4)); f=np.abs(pts[:,None]-ceros).min(1).astype(float)  # 1-Lipschitz; radio=f
    orden=g.permutation(N) if it%2 else np.argsort(f)
    ev=[]
    for i in orden:
        if not any(abs(pts[i]-pts[j])<f[j] or i==j for j in ev): ev.append(i)
    for al in (.5,.25,.1,.02):
        L=pts-(1-al)*f; R=pts+(1-al)*f; i=0; opt=0
        while i<N:
            fin=R[(L<=pts[i]+1e-9)&(R>=pts[i]-1e-9)].max(); opt+=1
            while i<N and pts[i]<=fin+1e-9: i+=1
        cota=2*(1+math.floor(math.log2(1/al)+1e-12)); q=len(ev)/opt; peor[al]=max(peor.get(al,0),q); viol+=q>cota
print('T2 violaciones',viol,'peor cociente',peor,'cotas',{a:2*(1+math.floor(math.log2(1/a)+1e-12)) for a in peor})
# T1: suficiencia y necesidad de la regla cruzada, y cuantas veces certifica mas que la de bolas
mal=nec=cr=bo=tot=0
for _ in range(5000):
    k,m,D=3,4,2; L=1.0; A=g.normal(size=(k,D)); c=g.normal(size=(6,m,D)); h=g.normal(size=(6,m))*.7
    s=lambda x: (h+np.linalg.norm(x-c,axis=2)).min(0)   # cada componente es 1-Lipschitz
    V=np.array([s(a) for a in A]); x=A.mean(0)+.4*g.normal(size=D); dd=np.linalg.norm(A-x,axis=1)
    lo=(V-dd[:,None]).max(0); hi=(V+dd[:,None]).min(0); w=int(lo.argmax()); tot+=1
    ok=lo[w]>np.delete(hi,w).max(); cr+=ok; o=np.sort(V,1); b=((o[:,-1]-o[:,-2])/2>dd).any(); bo+=b
    mal+= (ok and s(x).argmax()!=w) or (b and not ok)
    if not ok:  # para cada candidata hay dos extensiones L-Lipschitz que la desmienten
        for q in range(m):
            j=max((z for z in range(m) if z!=q),key=lambda z:hi[z])
            inf=lambda z:(V[:,q]-np.linalg.norm(A-z,axis=1)).max(); sup=lambda z:(V[:,j]+np.linalg.norm(A-z,axis=1)).min()
            nec+= not(all(abs(inf(A[i])-V[i,q])<1e-9 and abs(sup(A[i])-V[i,j])<1e-9 for i in range(k)) and inf(x)<=sup(x)+1e-12)
print('T1 errores',mal,'contraejemplos que fallan',nec,'certifica cruzada',cr/tot,'bolas',bo/tot)
