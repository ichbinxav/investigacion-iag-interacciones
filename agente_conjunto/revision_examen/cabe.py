"""Para cada accion ajena del examen: hay en la biblioteca del agente una explicacion EXACTA (0 fallos en datos sin ruido)?"""
import sys,pickle,glob,json,collections as C,warnings; Q=sys.argv[1]; warnings.filterwarnings('ignore')
sys.path[:0]=[Q+'/examen',Q+'/agente',Q+'/piezas',Q+'/comun']
import numpy as np
from hipotesis import *; from hipotesis import _vtodas
import examen_ajeno as E
lp0=np.full(NL,-LN); par,tot=int(sys.argv[2]),int(sys.argv[3])
W={}
for p in sorted(glob.glob(Q+'/mundos_*.pkl')): W.update(pickle.load(open(p,'rb')))
out=[]
for v in sorted(W):
    if not (par<=v<tot): continue
    for k,it in enumerate(W[v]):
        if not it['ajena'] or it['tipo'] not in ('F4','F6','F9'): continue
        m=it['mundo']; r=np.random.default_rng([5,v,k]); H=Hist()
        for _ in range(110):
            s,h=m.inicio(r); H.corta()
            for _ in range(14):
                a=int(r.integers(A)); s2,h2=m.dinamica(s,a,h); H.mete(idx(s),a,idx(tuple(int(x) for x in s2))); s,h=tuple(int(x) for x in s2),h2
        T=H.todo(); res={}
        for a in it['acciones_ajenas']:
            F=T[T[:,3]==a]; vs=E.objetivos(m.fam,*m.ajenas[a]); fam_ok=[]
            for i in vs:
                if not (S[F[:,2],i]!=S[F[:,4],i]).any(): fam_ok.append(['nada']); continue
                X=Ajenas(F,i,lp0); n=X.n; y=X.y; si=X.si; ok=[]
                R=(y[None]-BV[:,si])%K; c=max(int((R==q).sum(1).max()) for q in range(K))
                if c==n: ok.append('func')
                if (X.K1.max(0)+X.K0.max(0)).max()>=n-.1: ok.append('puerta')
                U=_vtodas(X.v,si); mm=U>=0; Xo=(y[None]-U)%K; cc=np.stack([((Xo==q)&mm).sum(1) for q in range(K)],1); nv=mm.sum(1)[:,None]
                if ((cc==nv)&(nv>.7*n)).any(): ok.append('pasado')
                def tab(cel,rr):
                    M_=np.zeros((cel.max()+1,K),int); np.add.at(M_,(cel,rr),1); return (M_>0).sum(1).max()==1
                if any(tab(CELV[q][si],X.res[r0]) for q,r0 in TV if len(SUBV[q])<=2): ok.append('tabla<=2')
                if any(tab(CELV[q][si],X.res[r0]) for q,r0 in TV if len(SUBV[q])==3): ok.append('tabla3')
                if any(tab(X.v[CONO[q]],X.res[r0]) for q,r0 in TC): ok.append('tctx')
                if any(tab(X.cx[q],X.res[0]) for q in range(len(X.cx))): ok.append('tcx')
                rd=[(X.res[r0]-(mm_*X.v[kk] if kk else 0))%K for kk,mm_ in DER for r0 in range(len(RES))]
                if any(tab(X.ep,z) for z in rd): ok.append('desfase')
                X.profundiza()
                if any(int(x[4])>=n for x in X.co): ok.append('comp')
                best=max(float((a1.max(0)+a0.max(0)).max()+ot.max()) for a1,a0,ot,_ in X.ar)
                if best>=n-.1: ok.append('arbol')
                O=X.ll['oculta'][:,0]; 
                if O.max()>=n*LQ[0]-40: ok.append('oculta?')
                fam_ok.append(ok)
            res[a]=fam_ok
        out.append((v,k,it['tipo'],len(it['acciones_ajenas']),{str(a):x for a,x in res.items()},repr({a:m.ajenas[a] for a in res})))
json.dump(out,open(f'{Q}/cabeB_{par}.json','w'))
print(len(out))
