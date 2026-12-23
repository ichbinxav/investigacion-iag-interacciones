import json, math, sys, time, itertools
from fractions import Fraction as Fr
import numpy as np
sys.path.insert(0,'../..')
t0=time.time(); N=40; D=20; out={}
def f(A,B,m): return Fr(math.comb(A+B,A-m),math.comb(A+B,A)) if A>=m else Fr(0)
def cota(N,m): return max([f(N-B,B,m) if 2*B>=N else Fr(N-B,B)*f(B,B,m) for B in range(1,N)])
def margen(N,d): return next(m for m in range(1,N+1) if cota(N,m)<=d)
out['margenes']={str(n):{str(d):margen(n,Fr(d).limit_denominator()) for d in (.05,.01,.001)} for n in (8,16,40,64,128,512)}
# comprobación exhaustiva: formula, cota con 3 respuestas y certificado exacto
mal=0; casos=0
for n in range(2,9):
    P={}
    for v in itertools.product(range(3),repeat=n): P.setdefault(tuple(v.count(k) for k in range(3)),[]).append(v)
    for c,L in P.items():
        for m in range(1,n+1):
            toca=[0,0,0]; err=0; g=c.index(max(c))
            for v in L:
                s=[0]*3; hit=set(); par=None
                for x in v:
                    s[x]+=1; o=sorted(s)
                    if par is None and o[2]-o[1]>=m: par=s.index(o[2])
                    for a in range(3):
                        if s[a]-s[g]>=m: hit.add(a)
                for a in hit: toca[a]+=1
                err+= par is not None and par!=g
            casos+=1
            for a in range(3):
                if a!=g and Fr(toca[a],len(L))!=f(c[a],c[g],m): mal+=1
            if Fr(err,len(L))>cota(n,m): mal+=1
    for q in range(n+1):
        for v in itertools.product(range(3),repeat=q):
            s=[v.count(k) for k in range(3)]; r=n-q; a=s.index(max(s)); o=sorted(s); cert=o[2]-o[1]>r
            fin=set()
            for w in itertools.product(range(3),repeat=r) if r<=5 else []:
                z=[s[k]+w.count(k) for k in range(3)]; fin.add(z.index(max(z)) if z.count(max(z))==1 else -1)
            if r<=5: casos+=1; mal+= cert!=(len(fin)==1 and -1 not in fin)
out['exhaustiva']={'casos':casos,'discrepancias':mal}; print(out,round(time.time()-t0,1),flush=True)

rng=np.random.default_rng(20261223)
def sint(grupo,Q):
    if grupo=='empate': v=np.array([rng.permutation(np.repeat([0,1],20)) for _ in range(Q)])
    else:
        if grupo=='dificil': p=rng.uniform(.34,.42,Q); s=p-rng.uniform(0,.05,Q)
        else:
            p=rng.beta(*((9,1.2) if grupo=='facil' else (6,4)),Q); s=(1-p)*.6
        R=np.maximum(1-p-s,0); pr=np.stack([p,s]+[R/4]*4,1); pr/=pr.sum(1,keepdims=True)
        v=(rng.random((Q,N))[:,:,None]>pr.cumsum(1)[:,None,:]).sum(2).clip(0,5)
    L=np.round(np.exp(rng.normal(np.log(1000),.5,(Q,N)))*np.where(v==0,1,1.5)).clip(20)
    return v,L
def une(g): return np.concatenate([x[0] for x in g]),np.concatenate([x[1] for x in g])
def mezcla(Q): return une([sint('facil',int(.6*Q)),sint('media',int(.3*Q)),sint('dificil',int(.1*Q))])
LN=np.array([math.lgamma(i+1) for i in range(N+2)])
from scipy.stats import beta
def regla(nom,par=None):
    n=np.arange(1,N+1)
    def z(a,b):
        d=a-b; ex=d>N-n
        if nom=='exacta': r=ex
        elif nom=='todo': r=n==N
        elif nom=='fijo': r=n>=par
        elif nom=='margen': r=(d>=par)|ex
        elif nom=='ac': r=(beta.sf(.5,a+1,b+1)>=par)|ex
        elif nom=='ppr':
            k=a+b; r=(np.log(k+1)+LN[k]-LN[a]-LN[b]-k*np.log(2)<=np.log(par))|ex
        r=np.broadcast_to(r,d.shape).copy(); r[:,-1]=True; return r
    return z
def corre(v,L,reg,w=N,llegada=False):
    Q=len(v); K=int(v.max())+1; ini=np.zeros((Q,N))
    for k in range(w,N,w): ini[:,k:k+w]=(ini+L)[:,k-w:k].max(1)[:,None]
    fin=ini+L; o=np.argsort(fin,1,kind='stable') if llegada else np.tile(np.arange(N),(Q,1))
    vo=np.take_along_axis(v,o,1); C=np.eye(K,dtype=np.int16)[vo].cumsum(1); S=np.sort(C,2)
    j=reg(S[:,:,-1].astype(int),S[:,:,-2].astype(int)).argmax(1); i=np.arange(Q)
    T=np.maximum.accumulate(np.take_along_axis(fin,o,1),1)[i,j]
    c=C[i,j]; tot=C[:,-1]; g=c.argmax(1); fallo=tot[i,g]<tot.max(1)      # empate final: vale cualquiera de las mas votadas
    if v is EMP[0]: fallo=g!=0
    vivo=fin>T[:,None]; tok=np.clip(T[:,None]-ini+D*(ini<T[:,None])*vivo,0,L).sum(1)
    return tok,fallo,T,j+1
EMP=sint('empate',4000)
from nucleo import cota as cp
aj=mezcla(4000); ex={'facil':sint('facil',3000),'media':sint('media',3000),'dificil':sint('dificil',3000),'empate':EMP}; mz=mezcla(4000)
z=np.load('../../datos/votos.npz'); ini=np.r_[0,np.cumsum(z['n'])[:-1]]; ok=np.flatnonzero(z['n']>=N); h=np.stack([z['voto'][ini[q]:ini[q]+N] for q in ok]).astype(int)
pz=rng.permutation(len(h)); H1,H2=h[pz[:len(h)//2]],h[pz[len(h)//2:]]; uno=lambda x:(x,np.ones(x.shape))
def ajusta(d,nom,ps):
    for p in ps:
        F=corre(*d,regla(nom,p),1)[1]
        if cp(int(F.sum()),len(F),.05)<=.01: return p
    return N
m=out['margenes']['40']['0.01']
for et,d,ee in (('S',aj,{**ex,'MEZCLA':mz}),('H',uno(H1),{'H':uno(H2)})):
    kf=ajusta(d,'fijo',range(1,N+1)); ma=ajusta(d,'margen',range(1,N+1)); out[et+'_ajuste']={'k':kf,'margen':ma}
    R={'todo':regla('todo'),'exacta':regla('exacta'),f'teorema m={m}':regla('margen',m),f'k fijo ajustado={kf}':regla('fijo',kf),f'margen ajustado={ma}':regla('margen',ma),'AC 0.95':regla('ac',.95),'AC 0.99':regla('ac',.99),'PPR 0.01':regla('ppr',.01)}
    for g,x in ee.items():
        for n,r in R.items():
            for w,lle in ([(1,False)] if et=='H' or g!='MEZCLA' else [(1,False),(5,False),(10,False),(40,False)])+([(40,True)] if n=='exacta' and et=='S' else []):
                t,F,T,j=corre(*x,r,w,lle); b=corre(*x,R['todo'],w)
                fila=dict(tokens=round(t.sum()/b[0].sum(),4),fallo=round(F.mean(),5),nf=int(F.sum()),n=len(F),votos=round(j.mean(),2),espera=round(T.mean()),espera_todo=round(b[2].mean()))
                out[f'{g}|{n}|w={w}|{"llegada" if lle else "orden"}']=fila; print(g,n,w,lle,fila,flush=True)
        json.dump(out,open('resultado.json','w'),indent=0)
# 5: orden de llegada, empate con la falsa corta
v=EMP[0]; L=np.where(v==1,500,1500)+rng.integers(0,200,v.shape).astype(float)
EMP=(v,L)
for lle in (False,True): out[f'contraejemplo|llegada={lle}']=round(float(corre(v,L,regla('margen',m),N,lle)[1].mean()),4)
# mismo margen a traves del nucleo congelado, sin aprender
import nucleo
from ad_cadenas import Cadenas
vv,LL=mz[0][::20],mz[1][::20]; ad=Cadenas(vv,LL); pol=nucleo.Politica(tipo='regla',rasgo=0,signo=1,umbral=m,accion='respuesta')
G,F,_=nucleo.mide(ad,pol,[nucleo.Nodo(ad,ad.inicio(c),0,0.0) for c in range(len(vv))]); t,F2,_,_=corre(vv,LL,regla('margen',m),1)
out['nucleo']={'iguales':bool(np.array_equal(G,t)),'n':len(G)}
out['segundos']=round(time.time()-t0,1); json.dump(out,open('resultado.json','w'),indent=0)
print(out['nucleo'],{k:x for k,x in out.items() if 'contra' in k or 'ajuste' in k},out['segundos'])
