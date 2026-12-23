"""Refutador 1, trabajo 02. sello: que certifica de verdad y contra rivales simples. vidas: DUELO contra bayes a igual tasa de fallo."""
import sys, os, io, contextlib, numpy as np
d=os.path.dirname(os.path.abspath(__file__)); modo=sys.argv[1]; sys.argv=['x','1','0']
def lee(f): return open(os.path.join(d,f)).read()
if modo=='sello':
    g={'__file__':os.path.join(d,'02_enchufe.py'),'__name__':'e'}; exec(lee('02_enchufe.py').split('S = int(sys.argv')[0],g); U,L,PS,PC,ex=g['U'],g['L'],g['PhiSellado'],g['PhiCore'],g['examina']
    class V(U):
        "k casillas de 25 desobedecen a la ley lineal"
        def __init__(s,k,sem): super().__init__('ruido 5%',sem); s.m=set(int(x) for x in s.r.choice(25,k,replace=False)); s.d=int(s.r.integers(1,5))
        def limpio(s,u): v=(s.a*s.x+s.c*u[0])%5; return ((v+(s.d if 5*s.x+u[0] in s.m else 0))%5,)
    class Pronto(PC):
        "rival: parar en el primer 'fiable' que se confirma en el ajuste siguiente"
        def explora(s,mundo,n):
            f=0
            while s.n<n:
                super().explora(mundo,min(12,n-s.n)); f=f+1 if s.estado=='fiable' else 0
                if f>=2: break
    N=14
    for k in (0,1,3,5,7,9):
        r=[]
        for C in (PC,PS,Pronto):
            q=[]
            for s in range(N):
                m=C([L()],semilla=s); a=ex(V(k,s),m)['acierto']; q.append((a,m.n,m.n<300))
            r.append(np.mean(q,0).round(3).tolist())
        print(f'{k}/25 casillas fuera de la ley | acierto, obs, paro: 300 fijas {r[0]} | sello {r[1]} | dos fiables seguidos {r[2]}',flush=True)
else:
    src=lee('02_vidas.py').split('t = time.time()')[0]; g={}; exec(src,g); np_=np; K,B,V,L,tipo=g['K'],g['B'],g['V'],g['L'],g['tipo']
    for reg in ('mismo','80%'):
        for m,fin in (('bayes',.99),('bayes',.97),('sello',.99),('sello',.997),('creida',.99),('creida',.997)):
            g['FIN']=fin; N=[]
            for v in range(500,520):
                r=np.random.default_rng([2,v]); M=g['mundo']('comunes',r); t0=r.integers(K); cont=np.zeros(K)
                for u in range(V):
                    y=int(r.integers(B)+B*(t0 if reg=='mismo' or r.random()<.8 else r.integers(K))); n,ok=g['vive'](M,y,np.random.default_rng([3,v,u]),m,cont); cont=cont*.95; cont[tipo[y]]+=1
                    if u: N.append((n,not ok))
            a=np.mean(N,0); print(reg,m,fin,f'obs {a[0]:.2f} fallo {100*a[1]:.2f}% (n={len(N)})',flush=True)
