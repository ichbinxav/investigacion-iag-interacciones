"""Uso: py prueba_cierre.py carpeta_LXIV_extraida carpeta_auditoria_21"""
import sys,time;sys.path[:0]=sys.argv[1:3]
import numpy as np
from fractions import Fraction
from closure64 import chain
from flow64 import solve
from cierre_exacto import criticos,desde_probabilidades
R=np.random.default_rng(21)
for z in (0.,.3,.6,.9):                       # fraccion de parejas con peso cero
    ok0=ok1=N=para=0
    for n in range(3,11):
        a,b=np.triu_indices(n,1)
        for _ in range(12):
            w=R.integers(1,1000,len(a))*(R.random(len(a))>=z)
            if not w.any():w[0]=1
            c=R.integers(1,100,n);N+=1
            m=np.arange(1<<n);B=((m[:,None]>>np.arange(n))&1).astype(np.int64);P=(B[:,a]&B[:,b])@w;K=B@c
            def bien(v):                       # optimo en cada valor critico y a mitad de camino, comprobado contra TODOS los conjuntos
                u=sorted(set(v));L=[x for x in u if x>0];L+=[(x+y)/2 for x,y in zip(L,L[1:])]
                for l in L:
                    S=sum(1<<j for j in range(n) if v[j]>=l);q,p=l.denominator,l.numerator
                    if (q*P-p*K).max()!=q*P[S]-p*K[S]:return False
                return True
            v,_=criticos(n,a,b,w,c);ok1+=bien(v)
            try:x=chain(w.astype(float),a,b,c)[0];ok0+=all(abs(x[j]*w.sum()-float(v[j]))<1e-6*max(1,float(v[j])) for j in range(n))
            except AssertionError:para+=1
    print(f'parejas a cero {z:.0%}: original correcto {ok0}/{N} (se para {para}), corregido {ok1}/{N}')
print('empate w=10, costes 5 y 5 (lambda=1): flow64 da',solve(2,[0],[1],[10],[5,5])[0],'; TEORIA dice el mayor optimo; corregido',criticos(2,[0],[1],[10],[5,5])[0])
for n in (10,15,20,30,50,80):
    a,b=np.triu_indices(n,1);w=R.uniform(.0001,1,len(a))**4;c=R.integers(20,400,n)
    t=time.process_time();r,k=criticos(n,a,b,np.rint(w/w.sum()*10**12).astype(np.int64),c);t1=time.process_time()-t
    t0=None
    if n<=15:
        t=time.process_time();y=chain(w,a,b,c)[0];t0=time.process_time()-t;assert np.allclose(y,desde_probabilidades(a,b,w,c),atol=1e-9)
    print(f'n={n}: corregido {t1*1000:.1f} ms CPU, {k} cortes; enumeracion original',f'{t0*1000:.1f} ms' if t0 else f'2^{n} conjuntos, no se ejecuta')
