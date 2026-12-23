"""H130 con mundos nuevos y predictores clasicos. uso: rivales_h130.py CARPETA_H130 ini n salida.csv"""
import sys,csv,random
import numpy as np
sys.path.insert(0,sys.argv[1])
import agent,instrument
from holdout.worlds import build
s0,n,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
B=np.array([[(x>>i)&1 for i in range(6)] for x in range(64)])
S=2*B-1
F1=np.column_stack([np.ones(64)]+[S[:,i] for i in range(6)])
F2=np.column_stack([F1]+[S[:,i]*S[:,j] for i in range(6) for j in range(i)])
def arbol(ids,y,x):
    v=y[ids]
    if len(set(v))==1:return int(v[0])
    best=None
    for i in range(6):
        a=ids[B[ids,i]==1];b=ids[B[ids,i]==0]
        if len(a) and len(b):
            g=sum(min(y[t].sum(),len(t)-y[t].sum()) for t in (a,b));h=sum(len(t)*(y[t].mean()*(1-y[t].mean())) for t in (a,b))
            if best is None or (h,g)<best[0]:best=((h,g),i,a,b)
    return arbol(best[2] if B[x,best[1]] else best[3],y,x)
_pi={}
def lineal(F,ids,y,donde=slice(None)):
    # norma minima; einsum evita los avisos falsos de matmul en macOS
    k=(F.shape[1],ids.tobytes())
    if k not in _pi:
        if len(_pi)>200:_pi.clear()
        _pi[k]=np.linalg.pinv(F[ids])
    w=np.einsum('ij,j->i',_pi[k],2.*y[ids]-1);assert np.isfinite(w).all()
    return (np.einsum('ij,j->i',F[donde],w)>1e-9).astype(int)
def lin_o_simple(ids,y):
    """Eleccion clasica por validacion dejando uno fuera entre arbol, grado 1 y grado 2."""
    e=[]
    for nom in ('l1','l2','ar'):
        def g(i,q,nom=nom):
            return [arbol(i,y,x) for x in q] if nom=='ar' else lineal(F1 if nom=='l1' else F2,i,y,q)
        e.append((sum(g(np.delete(ids,k),[ids[k]])[0]!=y[ids[k]] for k in range(len(ids))),g))
    return np.array(min(e,key=lambda t:t[0])[1](ids,list(range(64))))
rows=[]
def nota(seed,met,t,P,Y,ids,**k):
    h=[x for x in range(64) if x not in set(ids)];P=P.copy();P[ids]=Y[ids]
    rows.append(dict(seed=seed,familia=seed%3,metodo=met,t=t,bits=int((P[h]==Y[h]).sum()),exactas=int((P==Y).all(0).sum()),recuentos=k.get('rec','')))
for seed in range(s0,s0+n):
    tab,_=build(seed);Y=np.array([[(v>>j)&1 for j in range(6)] for v in tab])
    q0=list(range(64));random.Random(seed+51000).shuffle(q0)
    for pol in ('active','primary','random','geometry'):
        br=agent.Scientist(depth=0 if pol!='active' else 2);q=q0.copy();seen=[]
        for t in range(1,33):
            x=q[0] if t<=4 or pol=='random' else br.choose(q,'active' if pol=='primary' else pol)[1]
            q.remove(x);br.observe(x,int(tab[x]));seen.append(x)
            if t in (4,8,12,16,24,32):
                P=np.array([[(v>>j)&1 for j in range(6)] for v in (br.predict(z) for z in range(64))])
                h=[z for z in range(64) if z not in br.data]
                c,_,_=instrument.check([br.predict(z) for z in h],[int(tab[z]) for z in h],0,seed)
                nota(seed,pol,t,P,Y,seen,rec=t+c['calls'])
                if t==16 and pol!='active':
                    ids=np.array(seen)
                    for nom,g in (('arbol',lambda y:np.array([arbol(ids,y,z) for z in range(64)])),('lineal1',lambda y:lineal(F1,ids,y)),('lineal2',lambda y:lineal(F2,ids,y)),('elige_LOO',lambda y:lin_o_simple(ids,y))):
                        P=np.stack([g(Y[:,j]) for j in range(6)],1);P[ids]=Y[ids]
                        gu=[int(sum(int(P[z,j])<<j for j in range(6))) for z in h]
                        c,_,_=instrument.check(gu,[int(tab[z]) for z in h],0,seed)
                        nota(seed,pol+'+'+nom,16,P,Y,seen,rec=16+c['calls'])
    c,_,_=instrument.check([0]*64,[int(v) for v in tab],0,seed);rows.append(dict(seed=seed,familia=seed%3,metodo='sin_prefijo',t=0,bits='',exactas='',recuentos=c['calls']))
    c,_,_=instrument.check([0]*64,[int(v) for v in tab],0,seed,'cold');rows.append(dict(seed=seed,familia=seed%3,metodo='sin_prefijo_cold',t=0,bits='',exactas='',recuentos=c['calls']))
with open(out,'w',newline='') as f:w=csv.DictWriter(f,rows[0]);w.writeheader();w.writerows(rows)
