"""Refutador B1. 26 contra un rival barato: intercambiar parejas de letras desde salidas al azar (mismos datos, misma medida)."""
import importlib.util, os, sys, time, numpy as np
s=importlib.util.spec_from_file_location('a26',os.path.join(os.path.dirname(os.path.abspath(__file__)),'26_analogia.py')); A=importlib.util.module_from_spec(s); s.loader.exec_module(A)
def err(T,D,h,n,m):
    C=[[0]*m for _ in range(n)]
    for o0,L in D:
        x=0; C[0][o0]+=1
        for a,o in L: x=T[x][h[a]]; C[x][o]+=1
    return sum(sum(c)-max(c) for c in C)
def sube(T,D,k,n,m,r,fin):
    me=(1e9,None)
    while time.process_time()<fin:
        h=r.permutation(k).tolist(); e=err(T,D,h,n,m); va=True
        while va and time.process_time()<fin:
            va=False
            for i in range(k):
                for j in range(i):
                    h[i],h[j]=h[j],h[i]; f=err(T,D,h,n,m)
                    if f<e: e=f; va=True
                    else: h[i],h[j]=h[j],h[i]
        if e<me[0]: me=(e,h[:])
        if e==0: break
    return me
# uso: mundos letras...
for k in map(int,sys.argv[2:]):
    X=[]; r=np.random.default_rng([99,k])
    for _ in range(int(sys.argv[1])):
        T,sal=A.mundo(r,6,k,3); p=r.permutation(k); B=[[f[p[u]] for u in range(k)] for f in T]; D=A.datos(r,B,sal,k,8,12,.05,3)
        t=time.process_time(); S,_,_=A.analogias(T,0,True,D,k,1,haz=40); dt=time.process_time()-t; h1=A.completa(S[0][1],k); e2,h2=sube(T,D,k,6,3,r,time.process_time()+dt); W=r.integers(0,k,(100,12)).tolist()
        ac=lambda h: np.mean([sal[x]==sal[y] for w in W for x,y in zip(A.corre(B,0,w),A.corre(T,0,[h[u] for u in w]))]); X.append((ac(h1),ac(h2),S[0][0],e2,dt))
    print('letras',k,'ruido .05 | acierto 26: %.3f rival: %.3f | error 26: %.1f rival: %.1f | seg de cada uno %.3f'%tuple(np.mean(X,0)),flush=True)
