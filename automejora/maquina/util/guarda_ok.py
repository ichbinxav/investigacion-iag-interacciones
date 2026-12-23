"""En cada mundo: que ley era de verdad, que creyo la maquina y si la pieza guardada es la operacion verdadera. Uso: guarda_ok.py vida n [maquina]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import numpy as np, mundos_practica as W, examinador as X, motor as N
v=int(sys.argv[1]); n=int(sys.argv[2]); r=np.random.default_rng([77,v]); L=W.biblioteca(r); m=N.Maquina(sys.argv[3] if len(sys.argv)>3 else 'inventora',v); ref=N.Maquina('inventora',0)
def par(p):
    b=(0,None)
    for k,t in enumerate(L):
        if t.ndim!=p.n: continue
        z=N.Pieza(np.where(np.arange(5)==t[...,None],0.,-3.)); g,e=ref._alinea(z.L,p.L); q=ref._viste(p.L,e); s=q.max(-1)-np.sort(q,-1)[...,-2]>1; b=max(b,((q.argmax(-1)==t)[s].mean() if s.any() else 0,k),key=lambda x:x[0])
    return f'{b[0]:.2f}=op{b[1]}'
if __name__=='__main__':
    for k in range(n):
        op=int(r.integers(6)); dentro=int(r.integers(2)); w=W.mundo_con(r,lambda r:(lambda f: W.mete(f,r) if dentro else f)(W.solo(L[op],r)),'x',1); a=len(m.lib); u=[(p,p.usos) for p in m.lib]
        x,m=X.mundo(m,w,(v,k),vive=True); print(k,f'op{op}',f'n{L[op].ndim}','dentro' if dentro else 'sola',w['mundo'].eps,round(x['coste']),[(h[0][1],round(h[0][0],2)) for t_,h in m.H.items() if t_[0] in w['acciones_ajenas'] and h[0][1]!='cat'],'nuevas',[(p.n,round(p.sabe(),2),par(p)) for p in m.lib if not any(p is q for q,_ in u)],'usadas',[(round(p.usos-q,1),p.n,round(p.sabe(),2),par(p)) for p,q in u if p.usos!=q],flush=True)
