"""Refutacion 46: rival fuerte. Recorrer con una mascara de 48 bits por color en vez de punto a punto."""
import sys,os,time,numpy as np
import importlib.util as iu
s=iu.spec_from_file_location('m46',os.path.join(os.path.dirname(os.path.abspath(__file__)),'46_miradores.py')); M=iu.module_from_spec(s); s.loader.exec_module(M)
tipo,N,k=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); r=np.random.default_rng(1046); V=M.biblioteca(tipo,N,k,48,r); N=len(V)
t=time.perf_counter(); X=M.tabla_rasgos(V,range(48),k); tc=time.perf_counter()-t
def recorre(g):
    G=np.int64(sum(int(b)<<i for i,b in enumerate(g))); I=None
    for c in range(k):
        m=X[c] if I is None else X[c][I]; a=m&G; ok=np.flatnonzero((a==0)|(a==m)); I=ok if I is None else I[ok]
    return I
W=[]
for _ in range(40): p=r.integers(N); h=r.permutation(k)%2; W.append((p,h[V[p]]))
t=time.perf_counter(); R=[recorre(g) for _,g in W]; a=(time.perf_counter()-t)/40
t=time.perf_counter(); Q=[np.flatnonzero(M.compatible(V,g)) for _,g in W[:2]]; b=(time.perf_counter()-t)/2
print(tipo,N,'k',k,'preparar mascaras s %.2f | recorrer mascaras ms %.2f | recorrer del autor ms %.1f'%(tc,1e3*a,1e3*b),'| iguales',all(np.array_equal(x,y) for x,y in zip(R,Q)),'perdidas',sum(p not in x for x,(p,_) in zip(R,W)))
